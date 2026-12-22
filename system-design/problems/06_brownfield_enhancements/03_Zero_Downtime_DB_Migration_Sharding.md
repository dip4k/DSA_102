# 🔧 Brownfield Enhancement Practice Worksheet: Zero-Downtime Migration from Single-Node DB to Sharded / New DB

> **Category:** Brownfield Enhancements | **Difficulty:** Hard | **Timebox:** 45 Minutes
> **Primary Patterns:** Dual-Write / CDC, 4-Step Cutover, Parity Verification, Expand & Contract

> **Industry Precedents:** This architecture synthesizes battle-tested production patterns from **Figma** (Go `DBProxy` with AST parsing decoupling logical Postgres views from physical RDS shards, cutting over multi-TB tables with ~10 seconds of partial primary availability), **Notion** (sharding billions of `blocks` into 480 logical shards by `space_id % 480` to relieve failing `VACUUM` runs), **Slack & Shopify** (`VTGate` / `VTTablet` proxy routing serving 2.3M peak QPS with 2 ms median and 11 ms `p99` overhead), and **Stripe** (the 4-Step Cutover with reverse-sync rollback for 100.000% financial parity).

---

## 1. Audit & Bottlenecks (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Before proposing a distributed database or splitting our monolith into microservices, I need to map the exact physical topology we have today and prove where it is breaking. Right now, our compute tier scales horizontally just fine, while a single primary database instance is absorbing every write, lock, and `VACUUM` cycle for every tenant. Our hard constraint is zero user-facing downtime during the migration."*

### Current-State Architecture

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Client["📱 Clients"] --> LB["⚖️ L7 Load Balancer"]
    LB --> API["🏛️ Monolith API Tier<br/>(.NET 8 / Node.js)"]
    API --> Pool["🔌 Shared PgBouncer<br/>Connection Pool"]
    Pool -->|"Writes (~20%)"| Primary[("🗄️ Single Primary DB<br/>Postgres 15 (4-8 TB)")]
    Pool -->|"Reads (~80%)"| Replicas[("📚 Async Read Replicas<br/>(2-3 Nodes)")]

    style Primary fill:#ffebee,stroke:#c62828,color:#b71c1c
    style Pool fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style API fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
```

- **Block Explanation:**
  - **Clients & L7 Load Balancer:** Route 45,000 sustained QPS (peaking at 85,000–120,000 QPS) across stateless application servers.
  - **Monolith API Tier (.NET 8 ASP.NET Core or Node.js/Rails):** Houses all domain logic and issues direct SQL/ORM queries without any tenant-to-shard awareness.
  - **Shared PgBouncer Connection Pool:** Multiplexes thousands of API worker connections onto the database tier, but all tenants still funnel into a single primary endpoint.
  - **Single Primary DB (PostgreSQL 15 on AWS RDS `db.r6i.8xlarge` / `16xlarge`, 32–64 vCPUs, 256–512 GB RAM, 64,000 provisioned IOPS):** Holds 4–8 TB of data, with the top two hot tables (`orders`, `ledger_entries`, or `blocks`) containing 2–5 billion rows (2.5+ TB each including B-tree indexes). It processes 17,000–24,000 writes/sec (~20% of peak traffic).
  - **Async Read Replicas (2–3 Nodes):** Serve ~80% of read-heavy and analytics traffic, but they cannot relieve single-primary write saturation, lock contention, or primary WAL/autovacuum pressure.

### Bottleneck Diagnosis & Constraints

| Dimension | Current Observation / Constraint | Impact |
| :--- | :--- | :--- |
| **Storage & IOPS Ceiling** | Provisioned IOPS (64,000) saturates during peak write bursts and checkpoint flushes; active B-tree indexes (~700 GB) exceed the 512 GB RAM/shared buffers. | Cache hit ratio drops below 92%, causing disk spills and spiking write `p99` latency from 8 ms to over 250 ms. |
| **Autovacuum & TXID Wraparound** | Multi-terabyte tables require 18+ hours for a single Postgres `VACUUM` pass. | Dead tuples accumulate, indexes bloat continuously, and the cluster faces catastrophic Transaction ID (TXID) wraparound freezes. |
| **Connection & Lock Contention** | Hot-row updates (`UPDATE accounts SET balance = ...`) and schema `ALTER TABLE` locks queue inside `PgBouncer`. | Connection queues cascade backward into API thread-pool exhaustion and 503 timeouts. |
| **Shared Blast Radius** | Every tenant shares a single primary WAL, buffer pool, and disk I/O budget. | One noisy-neighbor tenant or runaway batch job degrades latency for 100% of customers. |
| **Downtime & Stack Constraint** | Zero-downtime migration required; team operates PostgreSQL/MySQL with deep SQL/ORM muscle memory. | Rules out multi-hour maintenance windows (`pg_dump` and restore) and risky rewrites to an unfamiliar NoSQL/NewSQL engine. |

---

## 2. Keep vs. Augment vs. Extract (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Changing our compute boundaries and our storage topology at the exact same time is a recipe for an outage. Instead of rewriting the monolith into 20 microservices or abandoning SQL, let's keep what works, augment our pooling for isolation, and extract only the database routing boundary."*

| Component / Layer | Decision | Concrete Action & Why (ROI & Risk) |
| :--- | :--- | :--- |
| **Database Engine (PostgreSQL / MySQL)** | **KEEP** | Stay on PostgreSQL (or MySQL via Vitess) across all target shards. Preserves ACID semantics, existing SQL/ORM queries, and team operational expertise—avoiding the massive risk of a distributed NoSQL/NewSQL rewrite. |
| **Connection Pooling (`PgBouncer`) & Read Replicas** | **AUGMENT** | Retain `PgBouncer` and read replicas, but deploy them **per physical shard** with strict bulkhead limits. Prevents a single degraded shard from exhausting global API connection pools. |
| **Data Access / Routing Layer** | **EXTRACT** | Extract shard resolution out of ad-hoc application queries into a dedicated **Routing Proxy (`DBProxy` / `VTGate`)** or **Shard-Aware DAL / Anti-Corruption Layer (ACL)**. Decouples logical shard keys from physical hosts, enabling zero-downtime shard splits and instant config-driven rollbacks. |
| **Cross-Shard Joins & Global Aggregations** | **EXTRACT / REDESIGN** | Move cross-tenant reporting and global admin searches to an **async CDC -> Data Warehouse / Read-Model** pipeline. Keeps OLTP queries strictly single-shard with predictable `p99` latency under 15 ms. |
| **Monolithic Domain Business Logic** | **KEEP (Strangler Boundary)** | Leave application business logic untouched inside the monolith. Isolating only the persistence boundary via the Strangler Fig pattern minimizes blast radius and ships the database migration months faster. |

---

## 3. Target Design & Data Integration (~10 minutes)

> 💭 **Thinking Out Loud:**
> *"Now let's design the minimal invasive delta. We will introduce a thin Routing Proxy between the app and our databases, choose a tenant-aligned shard key mapped through virtual shards, and stream changes from the legacy primary into the new sharded cluster using Debezium CDC—never letting the legacy app write directly to two databases in a brittle dual-write loop."*

### Target-State Architecture

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 14}}}%%
flowchart LR
    API["🏛️ Monolith API Tier"] --> Router["🧭 Routing Proxy / ACL<br/>(Feature Flagged)"]
    Router -->|"Primary (Pre-Cutover)<br/>& Reverse-Sync Target"| LegacyDB[("🗄️ Legacy Single-Node DB")]
    LegacyDB -->|"WAL / Binlog"| Debezium["🔄 Debezium CDC"]
    Debezium -->|"Partitioned by<br/>shard_key"| Kafka["📨 Kafka Event Bus"]
    Kafka -->|"Idempotent<br/>Versioned Upsert"| Shards[("🧩 Sharded Target DBs<br/>(Logical 0..N -> Physical 0..M)")]
    Router -.->|"Shadow Reads, Canary,<br/>& Post-Cutover Primary"| Shards

    style Router fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Shards fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Debezium fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
```

- **Block Explanation:**
  - **Routing Proxy / ACL (Feature Flagged):** Sits transparently between the API tier and the databases (similar to `VTGate` for MySQL or a custom Go/C# proxy for Postgres). It parses the `shard_key` (`tenant_id` or `workspace_id`), consults a **Virtual-to-Physical Shard Map** (e.g., 256–1,024 logical shards mapped to 8–16 physical RDS instances), and routes traffic based on feature flags (Legacy Primary, Shadow Read, Canary %, or Sharded Primary). Using virtual shards means we can later move a logical shard to a new physical server without ever rehashing keys.
  - **Legacy Single-Node DB:** Remains the single source of truth for writes during Steps 1–3, and becomes a warm standby synced via Reverse CDC for 7–14 days after Step 4.
  - **Debezium CDC & Kafka:** Debezium tails the PostgreSQL Write-Ahead Log (`pgoutput`) or MySQL binlog on the legacy DB and publishes row-level mutations to Kafka, strictly partitioned by `shard_key` so per-tenant write ordering is preserved.
  - **Sharded Target DBs (Logical `0..N` -> Physical `0..M`):** Independent PostgreSQL/MySQL instances, each with its own `PgBouncer` pool, dedicated IOPS, smaller B-tree indexes that fit comfortably in RAM, and fast `VACUUM` cycles.

### Data Integration Strategy

For a zero-downtime DB-to-DB sharding migration, **Debezium CDC (WAL / Binlog Tailing)** is our recommended primary integration mechanism. Let's compare the four common patterns to see why:

| Pattern | How It Works | Consistency & Latency | Operational Trade-Offs & When to Use |
| :--- | :--- | :--- | :--- |
| **Debezium CDC (WAL / Binlog Tailing)** *(Recommended)* | Debezium tails Postgres WAL (`pgoutput`) or MySQL binlog, streams row changes to Kafka partitioned by `shard_key`, and a sink writes idempotently to target shards. | **Near real-time (10–200 ms lag)**; adds zero latency to the live app write path; captures *all* writes (including cron/backoffice). | Requires managing Kafka Connect + Debezium and coordinating DDL to avoid schema drift. **Best default** for DB-to-DB sharding. |
| **Transactional Outbox + CDC** | App writes business row + `outbox` row in the **same local DB transaction**; Debezium tails the `outbox` table to publish events. | **Atomic local consistency**; avoids distributed 2PC and split-brain writes. | Requires adding an `outbox` table and editing every write path in app code. Best when extracting a **new domain service with a different data model**. |
| **App-Level Dual-Write** | Application code writes to both Legacy DB and Target Shard synchronously or asynchronously. | Sync dual-write doubles tail latency and halves availability; async dual-write risks **silent data loss** on pod crash. | Brittle under partial failures and lacks ordering guarantees under concurrent updates. **Avoid** as the primary sync mechanism. |
| **ACL API (Anti-Corruption Layer)** | Legacy app calls a new Storage/Domain gRPC/HTTP API instead of issuing SQL. | Strong contract boundary; isolates legacy schema from new sharded schema. | Adds 1–3 ms network hop overhead and requires rewriting call sites. Best when **extracting a bounded context** alongside sharding. |

---

## 4. Zero-Downtime Migration & Rollout Plan (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Drawing the target architecture is only half the interview. We need a deterministic cutover plan where historical backfill and live mutations never overwrite each other, reads are verified with 0.000% diff before shifting traffic, and our final write cutover takes seconds with a lossless reverse-sync safety net."*

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    S1["1. Start Debezium<br/>CDC Stream"] --> S2["2. Throttled Snapshot<br/>Backfill (Upserts)"]
    S2 --> S3["3. Shadow Reads &<br/>Parity Verification"]
    S3 --> S4["4. Canary Reads<br/>1% -> 25% -> 100%"]
    S4 --> S5["5. Write Quiesce (2-10s)<br/>& Atomic Flip + Reverse CDC"]
    S5 --> S6["6. Soak (7-14d) &<br/>Contract Legacy"]

    style S1 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style S3 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style S5 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

### 1. Traffic Migration (Shadow + Canary)
- **Dark Launch (Shadow Reads):** The Routing Proxy sends 100% of live reads to Legacy DB to serve the user response, while asynchronously firing a non-blocking copy to the Target Shards. We compare the two payloads in the background and drop the shadow response.
- **Canary Traffic Shifting:** Once parity hits 100.000%, we shift live read traffic by `tenant_id` allowlist/percentage flags: `1% -> 5% -> 25% -> 100%`, validating `p99` latency and error rates at each step before advancing.

### 2. Concrete 4-Step Data Migration & Cutover
1. **Step 1 — Continuous CDC Stream Setup:**
   - Deploy Debezium against a dedicated logical replication slot (or replica) on the Legacy Primary. Stream all live inserts, updates, and deletes into Kafka partitioned by `shard_key` so events for any given tenant arrive in strict order.
2. **Step 2 — Throttled Snapshot Backfill:**
   - Take a consistent point-in-time snapshot (via Debezium incremental snapshot or parallel chunked workers reading from a read replica) to copy historical rows into the Target Shards.
   - **Preventing Stale Overwrites:** Every write from both backfill workers and CDC consumers uses an **idempotent versioned upsert** (`INSERT INTO orders ... ON CONFLICT (id) DO UPDATE SET ... WHERE target.version < excluded.version`). That way, a slow historical backfill row can never overwrite a newer live CDC update.
   - **IOPS Protection:** Throttle backfill workers (e.g., max 20% replica CPU or 5,000 rows/sec) so live user traffic is never starved.
3. **Step 3 — Shadow Reads, Parity Verification & Canary Reads:**
   - Run continuous automated verification jobs (row counts, table checksums, and field-level diffs sampling 1–5% of active keys plus 100% of high-value tenants) alongside live Shadow Reads until the mismatch rate is **0.000%**.
   - Gradually shift live read traffic (`1% -> 5% -> 25% -> 100%`) to Target Shards while writes still land on Legacy DB.
4. **Step 4 — Atomic Write Cutover & Reverse-Sync:**
   - **Pre-Enable Reverse-Sync:** Configure a reverse Debezium CDC pipeline (Target Shards -> Legacy DB) in a paused/ready state so we have an immediate, lossless rollback path.
   - **Brief Write Quiesce (2–10 Seconds):** Flip the Routing Proxy to briefly buffer or reject writes (returning `503 Retry-After: 2s` for non-idempotent paths) while draining the forward Debezium CDC lag down to **0 ms**.
   - **Atomic Flip:** Update the Routing Proxy config to mark Target Shards as the primary write and read owner, start the Reverse-Sync CDC stream, and resume writes. Keep Reverse-Sync running for 7–14 days during the soak window.

### 3. Backward Compatibility (Expand & Contract)
- **Expand:** Add `shard_key` and monotonic `version` / `updated_at` columns to all target tables before migration begins. Deploy the Routing Proxy and CDC pipelines in dark mode while legacy queries continue to work unchanged.
- **Migrate:** Execute Shadow Reads, Canary Reads, and the Atomic Write Cutover.
- **Contract:** Only after **2–4 weeks** of zero-error production operation on the sharded cluster do we stop Reverse-Sync, remove routing feature flags, drop compatibility views/columns, and decommission the legacy monolith DB.

---

## 5. Rollback, Blast Radius & Observability (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"If a subtle bug surfaces 3 hours after cutover, we cannot afford a 4-hour restore from backup. Because we pre-wired Reverse-Sync CDC, our rollback is just as fast and lossless as our forward cutover."*

- **Instant & Lossless Rollback:**
  - **Pre-Cutover (Steps 1–3):** Instantaneous. Flip the Routing Proxy read/canary feature flag back to `0%` on Target Shards. Zero data is lost because Legacy DB is still the write source of truth.
  - **Post-Cutover (Step 4, within the 7–14 day soak window):** Because **Reverse-Sync CDC** continuously mirrors Target Shard writes back to Legacy DB, rolling back is a single **Routing Proxy config flip**: quiesce writes for 2–5 seconds, verify reverse CDC lag is `0 ms`, and route reads and writes back to Legacy DB.
- **Blast Radius Control (Circuit Breakers & Bulkheads):**
  - **Bulkheads:** Isolate `PgBouncer` connection pools **per physical shard** so saturation on Shard 3 cannot exhaust connections for Shards 1, 2, or 4. Separate backfill worker pools and read-replica endpoints from live OLTP traffic.
  - **Circuit Breakers:** Wrap Shadow Read and Dual-Read calls in non-blocking circuit breakers (`timeout = 50 ms`, `error_threshold = 1%` over 10s). If Target Shards slow down during dark launch, the breaker trips and drops shadow traffic immediately without impacting user latency. Add per-shard circuit breakers on the Routing Proxy to shed non-critical reads during a single-shard outage.
- **Observability (Golden Signals Comparison):**

| Golden Signal | What to Measure (Legacy vs. Target Shards) | Alert / Abort Threshold |
| :--- | :--- | :--- |
| **Latency** | `p50`, `p95`, `p99` query latency per shard; proxy routing overhead; **CDC replication lag (ms)**. | Abort cutover if `p99` exceeds 2x baseline or CDC lag exceeds 500 ms during soak. |
| **Traffic** | QPS per physical shard (read/write split); skew ratio (`max_shard_QPS / avg_shard_QPS`). | Alert if any single shard exceeds 2x average QPS (Hot Shard detection). |
| **Errors** | Failed queries, serialization errors, **Shadow Read Parity Mismatch Rate**, CDC Dead-Letter Queue (DLQ) count. | **Zero tolerance:** Abort canary/cutover if parity mismatch > 0.001% or DLQ > 0. |
| **Saturation** | CPU %, Provisioned IOPS %, `PgBouncer` active/waiting connections, Postgres `VACUUM` / WAL disk usage. | Throttle backfill immediately if replica CPU > 65% or IOPS > 75%. |

---

## 6. Failure Modes & Graceful Degradation

| Failure Scenario | Impact on Legacy & New Path | Mitigation / Rollback |
| :--- | :--- | :--- |
| **Replication Lag & Premature Cutover** | Flipping writes to Target Shards while Debezium still has 30 seconds of unapplied WAL events causes newly cut-over requests to miss recent writes or overwrite newer state. | Enforce an automated pre-cutover gate requiring `CDC lag == 0 ms` during the 2–10s write quiesce before the proxy flips ownership. |
| **Split-Brain / Out-of-Order Overwrites** | Concurrent updates from backfill workers and live CDC arrive out of order, or both DBs accept writes simultaneously without fencing. | Partition Kafka strictly by `shard_key`, enforce monotonic `version` / `updated_at` guards (`WHERE target.version < incoming.version`) on every upsert, and never allow two active write primaries. |
| **CDC Pipeline Crash Due to Schema Drift** | An uncoordinated `ALTER TABLE` on Legacy DB breaks Debezium's Avro/JSON schema or target column constraints, silently halting replication. | Freeze uncoordinated DDL during the migration window; enforce Expand-and-Contract DDL discipline and Schema Registry compatibility checks. |
| **Backfill IOPS Saturation** | Unthrottled snapshot workers saturate replica disk I/O, starving live read queries and causing API timeouts. | Cap backfill concurrency (e.g., max 20% replica CPU / 5,000 rows/sec), read from a dedicated non-serving replica, and auto-pause if `p99` rises. |

---

## 7. Common Follow-Up Curveballs ("What If?" Q&A)

1. **What if a single celebrity/enterprise tenant (`workspace_id = 42`) generates 35% of all writes—creating a Hot Shard?**
   - *Answer:* Because our Routing Proxy uses a **Virtual-to-Physical Shard Map** rather than a hardcoded `hash(id) % N` formula, we can isolate enterprise/whale tenants onto **dedicated physical shards** via a config lookup update. If a single tenant still overwhelms one physical primary, we sub-shard that tenant's hot tables by a composite key (e.g., `(workspace_id, bucket_id)`) and handle cross-bucket queries for that tenant via bounded async fan-out.
2. **What if your cutover succeeded 3 hours ago, and you now discover a subtle data corruption bug in one shard—how do you roll back without losing the last 3 hours of writes?**
   - *Answer:* We rely on the **Reverse-Sync CDC** stream (Target Shards -> Legacy DB) that was pre-enabled before cutover. We quiesce writes for 2–5 seconds, confirm reverse CDC lag is `0 ms`, flip the Routing Proxy back to Legacy DB so all traffic resumes safely, and then run targeted reconciliation on the single affected shard.
3. **What if a feature previously joined across two tenants (e.g., global admin search or cross-org reporting) once the DB is sharded?**
   - *Answer:* We never allow cross-shard scatter-gather joins on the live OLTP path, because tail latency degrades to the slowest shard (`O(N)` fan-out). Instead, we stream shard changes via CDC into a dedicated **CQRS Read Model** (such as Elasticsearch or ClickHouse/Data Warehouse) for global queries, or use bounded async fan-out with strict timeouts exclusively for low-QPS internal admin endpoints.

> [!TIP]
> **Senior Signals vs. Red Flags**
> - **✅ Senior Signal:** Separating **logical sharding** from **physical sharding** via a Routing Proxy and virtual shards; using **Debezium CDC + throttled snapshot backfill + versioned idempotent upserts**; and pre-wiring **Reverse-Sync CDC** with a `0 ms` lag gate so rollback is instant even *after* cutover.
> - **❌ Red Flag:** Proposing a "big-bang rewrite" to microservices/NoSQL, scheduling a 4-hour maintenance window for `pg_dump` and restore, hardcoding `hash(id) % 4` to physical servers (making rebalancing impossible), or dropping legacy tables immediately after switching traffic.
