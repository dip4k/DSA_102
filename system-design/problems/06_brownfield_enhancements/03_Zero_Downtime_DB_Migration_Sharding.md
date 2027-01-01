# 🔧 Brownfield Enhancement Practice Worksheet: Zero-Downtime Migration from Single-Node DB to Sharded / New DB

> **Category:** Brownfield Enhancements | **Difficulty:** Hard | **Timebox:** 45 Minutes
> **Primary Patterns:** Dual-Write / CDC, 4-Step Cutover, Parity Verification, Expand & Contract

> **Industry Precedents:** This architecture synthesizes battle-tested production patterns from **Figma** (Go `DBProxy` using **AST parsing**—breaking raw SQL strings into a structured syntax tree to inspect table names and `WHERE` clauses—to decouple logical Postgres views from physical RDS shards, cutting over multi-TB tables with ~10 seconds of partial primary availability), **Notion** (sharding billions of `blocks` into 480 logical shards by `space_id % 480` to relieve failing `VACUUM` runs), **Slack & Shopify** (`VTGate` / `VTTablet` proxy routing serving 2.3M peak QPS with 2 ms median and 11 ms `p99` overhead), and **Stripe** (the 4-Step Cutover with reverse-sync rollback for 100.000% financial parity).

---

## Mental Model in One Minute

Think of a **Virtual-to-Physical Shard Map** like **postal ZIP codes**. A tenant keeps the same permanent logical ZIP code (their virtual shard ID) forever, even when the post office reroutes delivery trucks to a brand-new, larger physical sorting center behind the scenes. Your application code never has to learn which physical server holds a customer's mail; only the sorting map changes when a database fills up and needs to be split or moved.

Similarly, think of PostgreSQL's **Transaction ID (`TXID`) wraparound** like a **car odometer about to roll over** back to zero. PostgreSQL stamps every row with a counter so it knows which transactions happened before or after another, and its background maintenance worker (`autovacuum`) periodically cleans up old, deleted row versions (**dead tuples**) and resets those counters. On a 5-billion-row table where maintenance takes 18+ hours and falls behind, the database eventually hits its odometer limit and refuses all new writes to prevent older data from suddenly looking like it came from the future.

With those two mental models in mind, the entire goal of this migration becomes clear. Instead of freezing customer traffic for hours or rewriting the monolith from scratch, we slip a thin routing layer in front of the database, copy history safely in the background while live updates stream across, and flip traffic only after we have proven both sides match down to the last row.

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

At the front door, clients pass through an L7 load balancer that distributes 45,000 sustained QPS (peaking at 85,000–120,000 QPS) across a stateless monolith API tier built on .NET 8 ASP.NET Core or Node.js/Rails. That application tier holds all of our domain logic and issues direct SQL or ORM queries with zero awareness of which tenant belongs on which physical shard. Because it sits behind a shared `PgBouncer` connection pool, thousands of application workers multiplex cleanly onto the database tier, yet every single tenant still funnels into one primary endpoint.

That single primary database—PostgreSQL 15 running on AWS RDS `db.r6i.8xlarge` / `16xlarge` (32–64 vCPUs, 256–512 GB RAM, 64,000 provisioned IOPS)—stores 4–8 TB of data, with the top two hot tables (`orders`, `ledger_entries`, or `blocks`) holding 2–5 billion rows and consuming 2.5+ TB each including their B-tree indexes. It absorbs 17,000–24,000 writes/sec, which accounts for roughly 20% of peak traffic. While the two or three asynchronous read replicas handle the remaining 80% of read-heavy and analytics workloads, they cannot relieve write saturation on the primary, clear row-lock contention, or keep up with primary Write-Ahead Log (WAL) and `autovacuum` pressure.

### Bottleneck Diagnosis & Constraints

| Dimension | Current Observation / Constraint | Impact |
| :--- | :--- | :--- |
| **Storage & IOPS Ceiling** | Provisioned IOPS (64,000) saturates during peak write bursts and checkpoint flushes; active B-tree indexes (~700 GB) exceed the 512 GB RAM/shared buffers. | Cache hit ratio drops below 92%, causing disk spills and spiking write `p99` latency from 8 ms to over 250 ms. |
| **Autovacuum & TXID Wraparound** | Multi-terabyte tables require 18+ hours for a single Postgres `VACUUM` pass (the cleanup job that reclaims space from old, overwritten or deleted row versions known as **dead tuples**). | Dead tuples accumulate, indexes bloat continuously, and the cluster risks an emergency Transaction ID (`TXID`) wraparound freeze—where the database stops accepting writes so its transaction counter does not roll over like a maxed-out odometer. |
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
| **Data Access / Routing Layer** | **EXTRACT** | Extract shard resolution out of ad-hoc application queries into a dedicated **Routing Proxy (`DBProxy` / `VTGate`)** that uses **AST parsing** (converting each SQL query into a structured syntax tree so it can read the `tenant_id` filter) or a **Shard-Aware DAL / Anti-Corruption Layer (ACL)**. Decouples logical shard keys from physical hosts, enabling zero-downtime shard splits and instant config-driven rollbacks. |
| **Cross-Shard Joins & Global Aggregations** | **EXTRACT / REDESIGN** | Move cross-tenant reporting and global admin searches to an **async CDC -> Data Warehouse / CQRS Read Model** (a separate, read-optimized copy of the data tailored specifically for complex search and reporting queries, keeping reads decoupled from live writes). Keeps OLTP queries strictly single-shard with predictable `p99` latency under 15 ms. |
| **Monolithic Domain Business Logic** | **KEEP (Strangler Boundary)** | Leave application business logic untouched inside the monolith. Isolating only the persistence boundary via the Strangler Fig pattern minimizes blast radius and ships the database migration months faster. |

Notice the guiding philosophy here: we keep every single line of domain business logic intact and change only the thin persistence seam beneath it. By isolating our blast radius to how SQL queries reach physical hardware, the engineering team ships a reliable sharded architecture months earlier than a simultaneous microservices rewrite would allow.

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

The new **Routing Proxy / ACL** sits transparently between our monolith API tier and the databases, playing the same role as `VTGate` for MySQL or a custom Go/C# proxy for Postgres. On every incoming request, it performs lightweight **AST parsing** (reading the query as a structured syntax tree rather than fragile regexes) to extract the `shard_key` such as `tenant_id` or `workspace_id`. It then looks up that key in a **Virtual-to-Physical Shard Map**—for example, mapping 256–1,024 permanent logical shards across 8–16 physical RDS instances—and forwards the query according to live feature flags (Legacy Primary, Shadow Read, Canary %, or Sharded Primary). Because tenants map to logical ZIP-code-style shards instead of hardcoded server IDs, we can relocate a noisy logical shard to a beefier machine later without ever rehashing customer keys.

During the migration, the **Legacy Single-Node DB** stays the single source of truth for all writes through Steps 1–3, then transitions into a warm standby fed by Reverse CDC for 7–14 days after cutover. **Debezium CDC** tails the database's built-in change log: in PostgreSQL, this uses **WAL logical replication (`pgoutput`)**, which streams clean, row-level insert, update, and delete events directly from the Write-Ahead Log; in MySQL, it reads the **binary log (binlog)**, which records committed data changes in exact execution order. Debezium publishes those row-level mutations to **Kafka**, strictly partitioned by `shard_key` so every update for a given tenant arrives in order. Downstream consumers then apply each event using an **idempotent versioned upsert**—meaning a write that can safely be replayed multiple times and only overwrites a row when the incoming version number is newer—into our independent **Sharded Target DBs**. Each target shard gets its own `PgBouncer` pool, dedicated IOPS, smaller B-tree indexes that fit comfortably inside RAM, and fast `VACUUM` cycles.

### Data Integration Strategy

For a zero-downtime DB-to-DB sharding migration, **Debezium CDC (WAL / Binlog Tailing)** is our recommended primary integration mechanism. Because Debezium reads changes directly from the database engine's durability log, it adds zero latency to live customer writes and automatically captures updates that bypass the application tier, such as cron jobs, data fixes, or backoffice scripts. By contrast, patterns that force the application itself to coordinate two writes introduce new failure modes right inside the critical user request path.

The table below compares all four common integration patterns so you can clearly articulate *when* to reach for each one in an interview. Notice how **Transactional Outbox + CDC** shines when you are extracting a brand-new microservice with a different schema, while an **ACL API** fits when a clear HTTP or gRPC domain contract matters more than minimizing the 1–3 ms network hop.

| Pattern | How It Works | Consistency & Latency | Operational Trade-Offs & When to Use |
| :--- | :--- | :--- | :--- |
| **Debezium CDC (WAL / Binlog Tailing)** *(Recommended)* | Debezium tails Postgres WAL (`pgoutput`) or MySQL binlog, streams row changes to Kafka partitioned by `shard_key`, and a sink writes idempotently to target shards. | **Near real-time (10–200 ms lag)**; adds zero latency to the live app write path; captures *all* writes (including cron/backoffice). | Requires managing Kafka Connect + Debezium and coordinating DDL to avoid schema drift. **Best default** for DB-to-DB sharding. |
| **Transactional Outbox + CDC** | App writes business row + `outbox` row in the **same local DB transaction**; Debezium tails the `outbox` table to publish events. | **Atomic local consistency**; avoids distributed 2PC and split-brain writes. | Requires adding an `outbox` table and editing every write path in app code. Best when extracting a **new domain service with a different data model**. |
| **App-Level Dual-Write** | Application code writes to both Legacy DB and Target Shard synchronously or asynchronously. | Sync dual-write doubles tail latency and halves availability; async dual-write risks **silent data loss** on pod crash. | Brittle under partial failures and lacks ordering guarantees under concurrent updates. **Avoid** as the primary sync mechanism. |
| **ACL API (Anti-Corruption Layer)** | Legacy app calls a new Storage/Domain gRPC/HTTP API instead of issuing SQL. | Strong contract boundary; isolates legacy schema from new sharded schema. | Adds 1–3 ms network hop overhead and requires rewriting call sites. Best when **extracting a bounded context** alongside sharding. |

> [!TIP]
> **Interview Talk-Track: Why Not App-Level Dual-Write?**
> *"When candidates suggest writing to both databases from the application layer, interviewers immediately probe partial failures: what happens when Write #1 succeeds and Write #2 times out, or when two threads update the same row in opposite orders on each DB? With app-level dual-write, you spend weeks building fragile reconciliation scripts and still risk silent divergence. By contrast, log-based CDC gives us a single ordered source of truth, lets us enforce a hard **`0 ms` CDC lag gate** during our **2–10 second write quiesce window**, and lets us pre-wire **Reverse-Sync CDC** (Target Shards -> Legacy DB) as a lossless rollback safety net. Even if we spot a bug three hours after cutover, we can quiesce for a few seconds, verify reverse lag is `0 ms`, and flip straight back to Legacy without losing a single committed write."*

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

We separate read migration from write migration so that every assumption about data parity and shard performance is validated under real production traffic before a single write leaves the legacy database. During the **dark launch (Shadow Reads)** phase, the Routing Proxy serves 100% of live user responses from the Legacy DB while firing a non-blocking, fire-and-forget copy of each read to the Target Shards. Background comparators diff both payloads and log any discrepancy before dropping the shadow response.

Once our shadow parity stays at a strict 100.000% match, we begin **canary traffic shifting** for live reads using a `tenant_id` allowlist and percentage feature flags. Traffic steps forward conservatively (`1% -> 5% -> 25% -> 100%`), and we hold at each stage to confirm that `p99` latency, error rates, and connection pool saturation stay within healthy bounds before widening the rollout.

### 2. Concrete 4-Step Data Migration & Cutover

**Step 1 — Continuous CDC Stream Setup.** We begin by deploying Debezium against a dedicated logical replication slot (or replica) on the Legacy Primary so it starts capturing live mutations before any historical copying begins. Every insert, update, and delete flows into Kafka topics partitioned strictly by `shard_key`, guaranteeing that all changes for a given tenant are replayed in exact chronological order.

**Step 2 — Throttled Snapshot Backfill.** Next, we copy historical rows from a read replica into the Target Shards using a Debezium incremental snapshot or parallel chunked workers, capping throughput (for example, at 20% replica CPU or 5,000 rows/sec) so live customer traffic never competes for disk IOPS. To ensure a slow historical backfill row can never clobber a newer live update that arrived via CDC, both backfill workers and CDC consumers execute **idempotent versioned upserts** (`INSERT INTO orders ... ON CONFLICT (id) DO UPDATE SET ... WHERE target.version < excluded.version`). That single version guard makes the entire sync pipeline safe to retry and immune to out-of-order delivery.

**Step 3 — Shadow Reads, Parity Verification & Canary Reads.** With both history and live mutations flowing into the Target Shards, automated verification jobs continuously compare row counts, table checksums, and field-level diffs across 1–5% of active keys plus 100% of high-value tenants. We run these checks alongside live Shadow Reads until the mismatch rate hits **0.000%**. Only after parity is proven do we shift live read traffic (`1% -> 5% -> 25% -> 100%`) onto the Target Shards while all writes remain safely anchored on the Legacy DB.

**Step 4 — Atomic Write Cutover & Reverse-Sync.** Before flipping writes, we pre-configure a **Reverse-Sync CDC** pipeline from the Target Shards back to the Legacy DB in a paused, ready-to-start state so our rollback path is tested and waiting. During a brief **2–10 second write quiesce**, the Routing Proxy pauses or rejects writes (returning `503 Retry-After: 2s` for non-idempotent requests) while draining the forward Debezium CDC lag all the way down to **0 ms**. Once the lag gate reads zero, we atomically update the proxy configuration to promote the Target Shards as the primary write and read owner, start the Reverse-Sync CDC stream, and resume traffic—keeping Reverse-Sync running continuously throughout a 7–14 day soak window.

### 3. Backward Compatibility (Expand & Contract)

To keep every deployment reversible and avoid breaking the running monolith, we execute schema and routing changes strictly in three phases. During **Expand**, we add the `shard_key` and monotonic `version` / `updated_at` columns to our tables and deploy the Routing Proxy and CDC pipelines in dark mode while existing queries run untouched. During **Migrate**, we execute Shadow Reads, Canary Reads, and the Atomic Write Cutover described above. Finally, during **Contract**—and only after **2–4 weeks** of zero-error production operation on the sharded cluster—we turn off Reverse-Sync, remove routing feature flags, drop compatibility columns or views, and safely decommission the legacy monolith database.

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
