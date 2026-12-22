# 🔧 Brownfield Tactics & Zero-Downtime Migration Recipes

> **Goal:** Give you concrete, repeatable playbooks for **re-engineering live systems** without downtime—from your opening 5-minute bottleneck diagnosis to exact 4-step database cutovers, idempotent backfills, and backward-compatible schema changes.

---

## 1. 🔍 The First 5 Minutes: Opening Script & Bottleneck Triage

When an interviewer describes a struggling production system—for example, *"We have a monolith on 4 VMs and a single Postgres DB handling 8M hits/day, and checkout is timing out"*—resist the urge to immediately draw a dozen microservices. Senior and Staff engineers earn their level in the first five minutes by proving they can **stabilize a live system with minimal blast radius** before proposing a rewrite.

> **🧠 Mental Model: Triage the Bleeding Before Performing Surgery**
> Think of a brownfield monolith like an emergency room patient. You do not schedule reconstructive surgery (a microservices rewrite) while the patient is in cardiac arrest (connection pool exhaustion). First, stop the bleeding with high-ROI tactical fixes—caching, read replicas, connection multiplexing, and bulkheads—to buy months of headroom. Only then do you safely extract components along clean seams.

Start your response with this two-part structured diagnosis:

1. **Summarize the Current Flow:** *"Traffic enters through the Load Balancer into the monolith, where product browsing, search, and checkout all share the same application thread pool and PostgreSQL connection pool."*
2. **Isolate the Bottleneck Category:** Identify which resource is actually saturating before touching architecture.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart TD
    S["🚨 Symptom: High Latency / 504 Timeouts"] --> Q1{"❓ DB CPU > 80%?"}
    Q1 -->|"Yes: Mostly SELECTs"| F1["🛡️ Add CDN + Redis Cache-Aside + Read Replicas"]
    Q1 -->|"Yes: Lock Waits / Deadlocks"| F2["🔒 PgBouncer + Shorten Tx + Redis Atomic Holds"]
    Q1 -->|"No: DB CPU Idle"| Q2{"❓ App Threads / Pool Full?"}
    Q2 -->|"Yes: Slow 3rd-Party APIs"| F3["🧱 Bulkheads + Timeouts + Async Queue (SQS/Kafka)"]
    Q2 -->|"No: Full-Table Scans / Blobs"| F4["🔎 Offload Search (ES) or Blobs (S3 + CDN)"]

    style S fill:#ffebee,stroke:#c62828,color:#b71c1c
    style Q1 fill:#fff8e1,stroke:#f57f17,color:#e65100
    style Q2 fill:#fff8e1,stroke:#f57f17,color:#e65100
    style F1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style F2 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style F3 fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style F4 fill:#e0f7fa,stroke:#00838f,color:#006064
```

### Bottleneck Diagnosis & First High-ROI Fixes

| Bottleneck Type | Classic Symptoms in the Prompt | Internal Root Cause | First High-ROI Fix (Before Any Rewrite) |
| :--- | :--- | :--- | :--- |
| **Database Read Saturation** | High CPU on primary DB, slow `SELECT` queries, `80%+` reads. | Repeated disk/buffer-pool scans (`~10–50ms` per query) on hot catalog or session keys. | Put **CDN** in front of static/public assets -> add **Redis Cache-Aside** (`~1ms` RAM) -> add **Read Replicas**. |
| **Database Write / Lock Contention** | Deadlocks, `SELECT FOR UPDATE` timeouts, checkout slowing down catalog reads. | Row-level locks held across network calls or `ACCESS EXCLUSIVE` DDL queues starving the shared connection pool. | Separate read/write pools, add **PgBouncer**, shrink transaction scope, or front hot contention with **Redis atomic holds**. |
| **Thread Pool / Sync Coupling** | One slow third-party API (Stripe, email, PDF) causes the whole app to return `504 Gateway Timeout`. | Synchronous I/O blocks OS/runtime threads while waiting on external sockets, exhausting the global worker pool. | Add **Bulkheads** (separate thread/connection pools) + **Timeouts/Circuit Breakers** -> move slow work to **SQS/Kafka**. |
| **Wrong Storage Engine** | `LIKE '%keyword%'` full-table scans on Postgres or multi-MB blobs stored in DB `BYTEA`/`TEXT`. | B-Tree indexes cannot accelerate leading-wildcard substrings; large blobs evict hot index pages from `shared_buffers`. | Extract Search to **Elasticsearch** (synced via CDC) or move blobs to **Amazon S3 + CDN**. |
| **Geographic Latency** | Single `us-east` datacenter serving slow pages to EU/APAC users. | Speed-of-light RTT (`150–300ms` per TCP/TLS/API round trip) compounds across sequential waterfall requests. | Add global **Cloud CDN** for edge caching + regional read replicas for local reads. |

### Internal Mechanics: Connection Pool Saturation & PgBouncer Traps

In PostgreSQL, **every active client connection spawns a dedicated OS backend process** consuming roughly `5–10 MB` of RAM plus kernel context-switching overhead. Beyond `(CPU Cores * 2)` to `(CPU Cores * 4)` active concurrent queries—for example, **32 to 64 active backends on a 16-vCPU primary**—throughput degrades sharply due to CPU thrashing and lock manager contention.

To scale past a few hundred application instances, teams deploy **PgBouncer** in `pool_mode = transaction` (`max_client_conn = 10000`, `default_pool_size = 50`), which multiplexes thousands of idle client sockets onto a small pool of active server backends and returns the backend to the pool after every `COMMIT`. However, PgBouncer introduces two critical brownfield traps:

1. **Single-Thread CPU Ceiling:** PgBouncer runs on a single thread pinned to 1 CPU core. At tens of thousands of transactions per second, that single core saturates. Mitigate this by running multiple PgBouncer processes bound to the same port via `SO_REUSEPORT` or fronting them with HAProxy.
2. **Transaction Mode Breaks Session State & Migrations:** Because a client can get a different backend process on its next transaction, session-level `SET` statements, prepared statements (unless configured carefully), advisory locks, and temporary tables break. **Schema migration tools must bypass PgBouncer** and connect directly to the PostgreSQL primary.

> [!CAUTION]
> **The Lock-Queue Cascade Failure:** Never run an `ALTER TABLE` migration without a strict `lock_timeout`. Even if an `ALTER TABLE` only takes 5 milliseconds to execute, it requires an `ACCESS EXCLUSIVE` lock. If a 30-second analytics `SELECT` is currently running on that table, the `ALTER TABLE` waits in the lock queue. Every subsequent `SELECT`, `INSERT`, and `UPDATE` from your web tier then queues *behind* the `ALTER TABLE`. Within seconds, your entire application connection pool is exhausted and users see `504 Gateway Timeout`—even while database CPU sits near `0%`.

> [!TIP]
> **Senior Signal — Opening 5-Minute Script:**
> *"Before drawing new microservices, I want to isolate whether we are hitting DB read saturation, write lock contention, or synchronous thread-pool exhaustion. If 80% of traffic is reads on 4 VMs and one Postgres primary, adding a CDN, Redis cache-aside, and a read replica gives us an immediate 5–10x headroom without a risky rewrite. We will also put PgBouncer in transaction mode if our app pods are exhausting Postgres backend processes."*

---

## 2. 🔌 Data Integration Patterns: Never Share the Legacy DB

The #1 rule when extracting a new service from a monolith: **do not let the new service query the legacy database directly.** Direct cross-service SQL queries create hidden schema coupling, bypass domain invariants, and allow a noisy analytics or search query in the new service to take down the monolith's primary database.

> **🧠 Mental Model: The Transaction Log Is the Only Source of Truth**
> Never try to keep two systems in sync by writing to Postgres and then making a network call to Kafka or Elasticsearch from your application code. If Client A writes `"Alice"` to Postgres and pauses before calling Search, while Client B writes `"Bob"` to Postgres and immediately updates Search, Postgres ends up with `"Bob"` while Search permanently retains `"Alice"`. Tail the database's sequential transaction log instead—the log defines the exact total order of committed facts.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    M["🏢 Legacy Monolith"] -->|"ACID Tx"| DB[("🐘 Legacy DB<br/>(WAL / Binlog)")]
    DB -->|"1. CDC (Debezium)<br/>Tails WAL"| K1["📨 Kafka<br/>(Row Events)"]
    M -->|"2. Outbox Tx<br/>Entity + Event"| DB
    DB -->|"Outbox Router SMT"| K2["📨 Kafka<br/>(Domain Events)"]
    NS["✨ New Service"] -->|"3. ACL API<br/>REST / gRPC"| ACL["🛡️ Anti-Corruption<br/>Layer (Facade)"]
    ACL --> M

    style M fill:#eceff1,stroke:#455a64,color:#263238
    style DB fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style K1 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style K2 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style NS fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style ACL fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
```

### Integration Pattern Comparison

| Pattern | How It Works | Pros | Cons | Best For |
| :--- | :--- | :--- | :--- | :--- |
| **1. CDC (Change Data Capture / Debezium)** | Reads the legacy DB's sequential transaction log (Postgres WAL via logical replication slot / MySQL binlog) and streams row changes into Kafka. | Zero changes to legacy monolith code; captures every insert, update, and delete in exact commit order. | Couples downstream consumers to legacy table schemas and lacks *semantic intent* (why a row changed). | Syncing Search (Elasticsearch), OLAP warehouses, or a new derived Read Store. |
| **2. Transactional Outbox** | Legacy app writes business data + an `outbox_events` row inside the **same** local ACID transaction; a relay publishes to Kafka. | Clean, versioned domain events; atomic (eliminates dual-write race conditions between DB and Kafka). | Requires modifying the legacy monolith code to insert into `outbox_events` and pruning old rows. | Order checkout, Payments, and Notifications where explicit domain intent matters. |
| **3. Anti-Corruption Layer (ACL) + Strangler Fig** | An API Gateway / Facade routes traffic; the new service calls an internal REST/gRPC endpoint on the monolith and translates legacy models into clean domain contracts. | Protects new service from archaic schemas, SOAP/XML, and legacy status codes; easy to reason about. | Adds runtime network latency and read load onto the monolith. | Low-QPS synchronous lookups (permissions, billing status) during gradual Strangler Fig extraction. |

### Deep Dive: Polling Outbox vs. Debezium CDC Outbox

When implementing the Transactional Outbox, you have two ways to move rows from the `outbox_events` table to your message broker:

| Dimension | Polling Outbox (`FOR UPDATE SKIP LOCKED`) | CDC-Based Outbox (Debezium + Outbox Event Router SMT) |
| :--- | :--- | :--- |
| **Mechanism** | Background worker runs `SELECT ... WHERE published_at IS NULL ORDER BY id LIMIT 500 FOR UPDATE SKIP LOCKED` every `200ms`. | Debezium tails the Postgres WAL for `INSERT`s into `outbox_events` and uses the **Outbox Event Router** SMT to publish clean payloads to Kafka. |
| **End-to-End Latency** | `500ms – 1,000ms+` (bounded by polling interval and batch size). | `20ms – 150ms` (near-real-time log streaming). |
| **Primary DB Overhead** | High read/index scan load and dead-tuple vacuum pressure from constant polling and `UPDATE published_at` writes. | **Zero polling queries** against the table; reads sequential WAL disk buffers already written by Postgres. |
| **Operational Complexity** | Low (runs as a standard app worker; no extra cluster infrastructure). | High (requires Kafka, Kafka Connect, Debezium, and strict `pg_replication_slots` monitoring). |
| **When to Switch** | Default choice for `< 1,000 events/sec` or non-latency-critical workflows. | Switch when throughput exceeds `1,000–2,000 events/sec` or latency SLA is `< 200ms`. |

> [!CAUTION]
> **Stuck WAL Replication Slot = 100% Disk Full Outage:** In PostgreSQL, a logical replication slot acts as a durable cursor guaranteeing at-least-once delivery for Debezium. Postgres **refuses to recycle WAL segments** past the slot's confirmed Log Sequence Number (`pg_replication_slots`). If Debezium or Kafka Connect crashes over a weekend and nobody alerts on `pg_replication_slots.active = false` or `pg_wal_lsn_diff`, WAL files accumulate until the primary database disk hits `100%` and crashes. Always alert on slot lag and configure `max_slot_wal_keep_size` cautiously.

> [!TIP]
> **Senior Signal — Avoiding Dual Writes:**
> *"I will not dual-write to Postgres and Kafka or Elasticsearch from application code—under concurrent updates, out-of-order network delays cause permanent silent corruption. Instead, we will use the Transactional Outbox with Debezium tailing the WAL so the database transaction log remains our single source of truth."*

---

## 3. 🚀 The 4-Step Zero-Downtime Database Cutover

Whenever a brownfield prompt asks *"How do you move data from the old DB or monolith table to a new DB or sharded cluster without taking the site down?"*, walk through this exact 4-step sequence.

> **🧠 Mental Model: The Airplane Engine Swap in Mid-Flight**
> You cannot shut off the old engine to bolt on the new one. First, you mount the new engine and feed it the exact same fuel stream (Live CDC Sync). Second, you transfer the historical flight state slowly so you do not starve the active engine (Throttled Idempotent Backfill). Third, you verify both engines report identical telemetry (Parity Verification). Fourth, you route 1%, 10%, and finally 100% of thrust to the new engine while keeping the old engine warm in reverse-sync for an instant rollback.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    S1["1. Live CDC Sync<br/>(Old DB = Truth)"] --> S2["2. Throttled Backfill<br/>(Keyset + Lag Check)"]
    S2 --> S3["3. Parity Check<br/>(Counts + Checksums)"]
    S3 --> S4["4. Shadow -> Canary<br/>(1% -> 10% -> 100%)"]
    S4 --> S5["5. Flip Writes<br/>(Reverse-CDC 24-72h)"]

    style S1 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style S2 fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style S3 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style S4 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style S5 fill:#fce4ec,stroke:#c2185b,color:#880e4f
```

1. **Step 1 — Start Live Sync (CDC):** Turn on Debezium, AWS DMS, or binlog replication (treating the Old DB as the single source of truth) so every *new* mutation from this moment forward is streamed asynchronously to the New DB. Avoid synchronous dual-writes in application code.
2. **Step 2 — Throttled Historical Backfill:** Run a background worker to copy all historical rows created before Step 1. Read from a **read replica** if possible, paginate using **keyset/cursor ranges** (never `OFFSET`), sleep `50ms` between batches, and pause automatically if replica lag exceeds `1,500ms`. Crucially, make every write **idempotent with a freshness guard** so an older backfill row can never overwrite a newer live CDC update.
3. **Step 3 — Verify Data Parity:** Run an automated reconciliation job comparing row counts, batched range checksums (`BIT_XOR` or `MD5` over ID windows), and sampled records between Old DB and New DB until the mismatch rate is `0%`.
4. **Step 4 — Shadow, Canary, Cutover & Reverse-Sync:**
   - **Shadow Reads (Dark Launch):** Serve the response from the Old DB to the user, asynchronously query the New DB in the background, and log payload or latency diffs.
   - **Canary Reads:** Shift `1% -> 5% -> 25% -> 50% -> 100%` of live reads to the New DB via feature flags or weighted target groups.
   - **Flip Writes & Keep Reverse-Sync Warm:** Switch primary writes to the New DB while running **reverse-CDC back to the Old DB for 24–72 hours**. If an edge-case bug surfaces, you can flip the feature flag back to the Old DB instantaneously with zero data loss.

### Production Recipe: Throttled Idempotent Backfill (SQL + Pseudo-Code)

Never run `INSERT INTO new_table SELECT * FROM old_table`. On a 100M-row table, that single statement holds long-lived locks, bloats the WAL, saturates disk IOPS, and causes replica lag spikes. Use keyset batching with a `version` or `updated_at` guard:

```sql
-- Idempotent upsert batch executed by the backfill worker
-- Ensures a stale historical snapshot row NEVER overwrites a newer live CDC update
INSERT INTO new_orders (id, user_id, status, total_cents, version, updated_at)
VALUES (:id, :user_id, :status, :total_cents, :version, :updated_at)
ON CONFLICT (id) DO UPDATE
SET
    user_id     = EXCLUDED.user_id,
    status      = EXCLUDED.status,
    total_cents = EXCLUDED.total_cents,
    version     = EXCLUDED.version,
    updated_at  = EXCLUDED.updated_at
WHERE new_orders.version < EXCLUDED.version
   OR (new_orders.version = EXCLUDED.version AND new_orders.updated_at < EXCLUDED.updated_at);
```

```python
# Throttled Keyset Backfill Loop with Replica Lag Circuit Breaker
last_id = load_checkpoint("orders_backfill_cursor", default=0)
BATCH_SIZE = 2000

while True:
    # 1. Self-throttle if DB replica lag exceeds 1,500ms
    if get_replica_lag_ms(replica_conn) > 1500:
        time.sleep(1.0)
        continue

    # 2. Keyset pagination against READ REPLICA (zero OFFSET scan)
    rows = replica_conn.fetch_all(
        """
        SELECT id, user_id, status, total_cents, version, updated_at
        FROM old_orders
        WHERE id > %s AND id <= %s
        ORDER BY id ASC
        """,
        (last_id, last_id + BATCH_SIZE),
    )

    if not rows:
        # Check max(id) to confirm we reached the end rather than hitting a sparse ID gap
        if last_id >= get_max_id(replica_conn, "old_orders"):
            break
        last_id += BATCH_SIZE
        continue

    # 3. Execute idempotent batch upsert into New DB
    new_db_conn.execute_batch_upsert(rows)
    last_id = rows[-1]["id"]
    save_checkpoint("orders_backfill_cursor", last_id)

    # 4. Yield IOPS and WAL bandwidth between batches
    time.sleep(0.05)
```

> [!CAUTION]
> **Backfill Overwriting Live CDC Writes:** If your `ON CONFLICT (id) DO UPDATE` omits the `WHERE new_orders.updated_at < EXCLUDED.updated_at` (or `version`) guard, a slow backfill worker reading an older snapshot will silently clobber a newer live mutation that already arrived via CDC.

> [!TIP]
> **Senior Signal — Safe Backfills & Cutovers:**
> *"We will never run a single `INSERT INTO ... SELECT *` backfill. We will use keyset-paginated batches of 1,000–5,000 rows with a 50ms sleep, throttling automatically if replica lag crosses 1.5 seconds, and using `ON CONFLICT` with a version or `updated_at` guard so stale backfill rows never clobber live CDC updates."*

---

## 4. 🔄 Expand & Contract (Zero-Downtime Schema & API Changes)

You can never deploy a breaking database migration or API change in one step while old application servers and mobile clients are still running in production. During a rolling deployment, old and new pods run side by side against the same database. Always use the **3-Deploy Expand & Contract pattern**.

> **🧠 Mental Model: Never Pull Out the Old Bridge While Cars Are Still Driving On It**
> In a rolling deploy, v1 servers and v2 servers coexist for minutes or hours, and older mobile clients coexist for months. **Expand** builds a parallel lane (`full_name`) while keeping the old lane (`name`) open and synchronized. **Migrate** moves all traffic to the new lane and verifies the old lane is empty. **Contract** demolishes the old lane only after telemetry confirms zero traffic.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    D1["Deploy 1: EXPAND<br/>Add Nullable Col + Dual-Write<br/>Read Old"] --> BF["Backfill Historical<br/>Rows (Throttled)"]
    BF --> D2["Deploy 2: MIGRATE<br/>Dual-Write + Read New<br/>(Fallback Old if Null)"]
    D2 --> D3["Deploy 3: CONTRACT<br/>Stop Writing Old Col<br/>Monitor Reads = 0"]
    D3 --> DROP["Cleanup DDL<br/>DROP COLUMN Old"]

    style D1 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style BF fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style D2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style D3 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style DROP fill:#ffebee,stroke:#c62828,color:#b71c1c
```

### The 3-Deploy Expand & Contract Matrix

| Phase | Database Example (Renaming `name` -> `full_name`) | API Example (Changing field format) |
| :--- | :--- | :--- |
| **1. Expand** | Add nullable column `full_name` (and `CREATE INDEX CONCURRENTLY`); app writes to **both** `name` and `full_name`; backfill old rows. | Add `full_name` to JSON response while **keeping** `name` for older mobile clients. |
| **2. Migrate** | Switch all app reads to `full_name` (falling back to `name` if null) and deploy all servers; monitor old-column reads to `0`. | Upgrade clients and consumers to read `full_name`; monitor `name` usage until it hits `0`. |
| **3. Contract** | Deploy code that stops writing to `name`, verify zero traffic, then `DROP COLUMN name` in a final cleanup migration. | Deprecate and remove `name` from the API response (`v2` or after client SLA expires). |

### Production Recipe: Non-Blocking PostgreSQL DDL

Modern PostgreSQL (11+) can add a nullable column or a column with a **constant** default as an instant metadata-only operation. However, adding a **volatile** default (such as `DEFAULT random()`), creating a standard index, or adding a `NOT NULL` / `CHECK` constraint directly forces a full table rewrite or blocks writes under an `ACCESS EXCLUSIVE` lock. Use this safe sequence instead:

```sql
-- STEP 1 (Expand): Guard against lock-queue cascades and bypass PgBouncer
SET LOCAL lock_timeout = '2s';
SET LOCAL statement_timeout = '60s';

-- Instant metadata-only operation in Postgres 11+ (nullable, no volatile default)
ALTER TABLE users ADD COLUMN IF NOT EXISTS full_name TEXT;

-- STEP 2 (Non-Blocking Index): Must run OUTSIDE a transaction block!
-- Allows concurrent INSERT/UPDATE/DELETE while building the index
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_users_full_name ON users (full_name);

-- STEP 3 (Non-Blocking Constraint after backfill completes):
-- Phase A: Add constraint as NOT VALID (fast metadata lock, validates only new writes)
ALTER TABLE users
    ADD CONSTRAINT chk_users_full_name_not_null
    CHECK (full_name IS NOT NULL) NOT VALID;

-- Phase B: Validate existing rows in a separate transaction
-- Acquires SHARE UPDATE EXCLUSIVE (does NOT block reads or writes!)
ALTER TABLE users VALIDATE CONSTRAINT chk_users_full_name_not_null;
```

### Online Schema Change (OSC) Mechanisms Comparison

When you must rewrite a massive table (for example, changing a primary key from `INT` to `BIGINT` or altering column types in MySQL/Postgres) where native `ALTER TABLE` is too invasive, choose the right OSC mechanism:

| OSC Mechanism | Examples | How It Works | Pros | Cons / Risks |
| :--- | :--- | :--- | :--- | :--- |
| **Native Non-Blocking DDL** | `CREATE INDEX CONCURRENTLY`, `NOT VALID` constraints | Built-in engine commands that build indexes or validate constraints with lighter locks. | Zero extra infrastructure or external tooling required. | Cannot rewrite 100M-row table types (e.g., `INT` -> `BIGINT`) in-place without blocking. |
| **Trigger-Based OSC** | `pt-online-schema-change`, `pg_repack` | Creates a shadow table, attaches `INSERT/UPDATE/DELETE` triggers to sync live writes, backfills chunks, and swaps tables atomically. | Works across storage engines without replication log access. | Synchronous triggers add latency to every write and increase deadlock risk under high concurrency. |
| **Log-Based (Triggerless) OSC** | `gh-ost` (GitHub's MySQL OSC) | Tails the MySQL binlog asynchronously to sync a shadow table, backfills in chunks, and performs an atomic table swap. | Near-zero impact on primary write locks; supports `--max-lag-millis=1500` auto-pausing. | Requires row-based binlog enabled; MySQL-focused (Postgres teams use logical replication / `pg_repack`). |

> [!CAUTION]
> **Irreversible Contract Phase Too Early:** Running `ALTER TABLE users DROP COLUMN name` while an old mobile client, forgotten cron job, or canary pod still references `name` causes immediate `500` errors with no quick rollback other than point-in-time recovery. Always monitor old-column read/write metrics at `0` for `24–72 hours` before executing the `DROP COLUMN`.

> [!TIP]
> **Senior Signal — DDL & Expand-and-Contract:**
> *"Every DDL migration runs with `SET LOCAL lock_timeout = '2s'` outside PgBouncer transaction mode so a blocked `ALTER TABLE` fails fast instead of piling up app connections. Breaking renames always take 3 deploys: Expand, Migrate, Contract."*

---

## 5. 📊 Quantitative Thresholds & Inflection Points Reference

Use these concrete thresholds in interviews to justify *when* you introduce each brownfield pattern instead of guessing:

| Dimension | Threshold / Benchmark | Inflection Point / Action |
| :--- | :--- | :--- |
| **DB Read Latency** | Postgres disk fetch `~10–50ms` vs. Redis RAM `~1ms` | Add Redis Cache-Aside when hot-key read QPS saturates DB CPU (`80%+` reads). |
| **DB Connection Pool** | `(CPU Cores * 2)` to `(CPU Cores * 4)` active backends (`32–64` on 16 vCPU) | Introduce **PgBouncer** (`transaction` mode, `max_client_conn = 10000`, `default_pool_size = 50`) when app pods exceed ~100 connections. |
| **DDL Lock Timeout** | `lock_timeout = '2s'`, `statement_timeout = '60s'` | Fail fast and retry in a loop rather than queuing behind a 30s+ query and crashing the pool. |
| **Outbox Latency** | Polling (`200ms`) = `500ms–1,000ms+`; Debezium WAL = `20ms–150ms` | Switch from polling (`FOR UPDATE SKIP LOCKED`) to Debezium WAL-tailing past `~1,000–2,000 events/sec` or `< 200ms` SLA. |
| **Backfill Throttling** | `1,000–5,000` rows/batch, `50ms` sleep, pause if replica lag `> 1,500ms` | Prevents WAL bloat, IOPS exhaustion, and user-facing `SELECT` latency spikes. |
| **Cutover Rollback** | Keep reverse-CDC warm for `24–72 hours` | Enables instant feature-flag rollback without losing writes made on the New DB. |
| **Sharding Inflection** | Exhaust indexes, Redis, and Read Replicas first | Shard only when single-node storage (`> 2–4 TB`) or **write QPS** (`> 10k–20k writes/sec`) exceeds primary limits. |
