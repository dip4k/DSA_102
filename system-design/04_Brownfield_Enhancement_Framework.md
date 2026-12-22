# 🔧 Brownfield (Re-Engineering) System Enhancement Framework

> [!IMPORTANT]
> **Core Insight:** When an interviewer hands you an **existing live system** and asks you to scale, fix, or add a feature to it, **rewriting from scratch is almost always the wrong answer**. You are being tested on whether you can **diagnose true bottlenecks, respect legacy constraints, and evolve a live system safely with zero downtime**.

In a greenfield system design interview, you have a blank whiteboard and the freedom to pick ideal storage engines, clean service boundaries, and modern event buses from day one. In a **brownfield (re-engineering)** interview, you inherit production scars: a shared PostgreSQL primary running near saturation, synchronous third-party API calls blocking application worker threads, schema coupling across dozens of tables, and live users who cannot tolerate a maintenance window. Senior and Staff candidates differentiate themselves by treating the existing system as a **living organism**—measuring where it is actually hurting, changing the smallest possible surface area to unlock 10x headroom, and engineering an incremental, reversible migration path.

---

## 🗺️ The 5-Phase System Enhancement Arc

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 15}}}%%
flowchart LR
    P1["🔍 1. Audit &<br/>Bottlenecks (5 min)"] --> P2["⚖️ 2. Keep vs.<br/>Change (5 min)"]
    P2 --> P3["🏗️ 3. Target Design<br/>(10 min)"]
    P3 --> P4["🚀 4. Zero-Downtime<br/>Migration (15 min)"]
    P4 --> P5["🛡️ 5. Rollback &<br/>Guardrails (5 min)"]

    style P1 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style P2 fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style P3 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style P4 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style P5 fill:#fce4ec,stroke:#c2185b,color:#880e4f
```

---

## 🔍 Phase 1: Audit the Existing System & Find the True Bottleneck (~5 min)

> 🧠 **Mental Model: The Emergency Room Triage**
> You do not schedule elective surgery on a patient who is actively bleeding out. In a brownfield interview, the existing system is a live patient on the operating table. Your first five minutes are **triage**: measure vital signs (CPU utilization, active database connections, lock wait times, p99 tail latency, and replication lag), locate the exact failing organ, and stabilize it before proposing new architecture.

Before drawing a single new box on the whiteboard, systematically dissect the legacy system the interviewer placed in front of you:

1. **Map the Current Request & Data Flow:**
   Trace how a request enters and completes (`DNS -> Load Balancer -> App Tier -> Database / External API`). Identify where mutable state lives, which queries hold locks, and where synchronous network calls block application worker threads.
2. **Pinpoint the *Exact* Bottleneck (with Quantitative Inflection Points):**
   Avoid vague statements like *"the database is slow."* Diagnose the exact physical mechanism causing saturation:
   - **🔥 Compute & Thread-Pool Starvation:** Fixed application servers hitting `> 80%` CPU or exhausting their worker thread pools (Tomcat, Kestrel, Gunicorn) not because of CPU-bound math, but because slow downstream I/O holds threads open while new requests queue up.
   - **🗄️ Database Connection & Lock Contention:** PostgreSQL uses a **process-per-connection** architecture where every client connection spawns a dedicated OS backend process consuming `5–10 MB` of resident RAM (plus `work_mem` per active sort or hash operation). Beyond roughly `(CPU Cores * 2) + Effective Spindles` active queries—typically `32–40` active connections on a 16-core primary node—OS context-switching, CPU cache thrashing, and `LWLock` contention cause tail latency to spike exponentially. When teams horizontally scale application pods from `20` to `100` replicas without adjusting ORM/HikariCP pool sizes (`100 * 20 = 2,000` connections), they inadvertently DDoS their own database. Unindexed `ILIKE '%term%'` full-table scans, `VACUUM` wraparound pressure, and long-running transactions accelerate the collapse.
   - **🌊 Cache Stampede & Tail Latency Amplification:** When a hot Redis key expires (or Redis restarts cold), thousands of concurrent requests miss the cache simultaneously and slam the legacy database with identical expensive queries. Without **Singleflight (request coalescing)** or jittered TTLs, a single key expiration triggers a cascading database brownout.
   - **🌍 Network & Geography:** Users in EU or APAC hitting a single US-East origin suffer `150–300 ms` round-trip latency before a single byte of application code executes, while serving static images, JS bundles, and PDFs directly from application servers wastes origin bandwidth and worker threads.
   - **🔗 Synchronous Coupling & Noisy Neighbors:** A slow third-party payment gateway (`500 ms–3,000 ms` p99) or an unbounded `/admin/export-csv` endpoint holds database connections and worker threads hostage, starving unrelated `/catalog` and `/checkout` traffic.
3. **Clarify Enhancement Constraints Up Front:**
   - *"Can we take a brief maintenance window, or is strict zero-downtime required?"*
   - *"Are we constrained to the existing cloud provider, database engine, or language runtime, or can we introduce managed infrastructure like Redis, PgBouncer, Kafka/SQS, or a CDN?"*
   - *"What are our RPO (Recovery Point Objective) and RTO (Recovery Time Objective) budgets if a migration step fails mid-flight?"*

> [!TIP]
> **Interview Script / Senior Signal (Phase 1 — Say This Out Loud):**
> *"Before proposing any new services, let's diagnose why the current system is failing. Looking at the topology, our primary bottleneck isn't the application business logic—it's that read-heavy catalog traffic and write-heavy checkout transactions compete for the same single PostgreSQL connection pool, while static assets are served directly from the app tier. If we measure `pg_stat_activity` and cache hit ratios first, we can stop the bleeding in days rather than spending six months on a rewrite."*

### 🎙️ Phase 1 Script: What to Say vs. What NOT to Say

| ✅ What to Say (Senior Signal) | ❌ What NOT to Say (Red Flag) |
| :--- | :--- |
| *"Looking at the existing setup, our primary bottleneck isn't the application logic—it's that product reads and checkout writes compete for the same single database connection pool, and static assets are served directly from the app servers."* | *"This monolith is legacy and tightly coupled. Let's rewrite it into 12 microservices using Kubernetes and Kafka before we scale."* |
| *"Before adding read replicas or sharding, let's check our active connection count and cache hit ratio. If 85% of traffic is read-only catalog hits, a CDN + Redis cache-aside layer with singleflight coalescing will absorb most of the DB load without touching schema."* | *"Let's just shard the database by `user_id` right away so it scales infinitely."* |
| *"Notice that PostgreSQL spawns an OS process per connection (`5–10 MB` RAM each). Scaling app pods horizontally will multiply HikariCP pools and saturate the primary unless we put PgBouncer in transaction mode in front of it."* | *"We'll just bump `max_connections` in Postgres to `5,000` and scale up the app servers."* |

---

## ⚖️ Phase 2: The "Keep vs. Augment vs. Extract" Decision (~5 min)

> 🧠 **Mental Model: Surgical Precision Over Demolition**
> Every line of code you rewrite introduces new bugs, new deployment pipelines, and new operational failure modes. A Staff engineer's value is measured by **how little they change** to achieve a 10x improvement in reliability and throughput. You explicitly draw a boundary around what stays untouched (**KEEP**), what gets wrapped with protective infrastructure (**AUGMENT**), and what gets surgically removed (**EXTRACT**).

Explicitly state what you will **leave alone** and what you will **change**. Interviewers love hearing an engineer decline to over-engineer low-leverage components.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 15}}}%%
flowchart TD
    Start["🧩 Evaluate Existing<br/>Monolith Component"] --> Q1{"📈 Is it a current<br/>or near-term bottleneck?"}
    Q1 -->|"No (Low QPS / Stable)"| Keep["✅ KEEP<br/>Leave untouched in monolith"]
    Q1 -->|"Yes"| Q2{"🛠️ Can caching, pooling,<br/>CDN, or replicas fix it?"}
    Q2 -->|"Yes (Same data model)"| Augment["🛡️ AUGMENT (Wrap)<br/>Add CDN / Redis / PgBouncer / Replicas"]
    Q2 -->|"No (Different scale, lock,<br/>or storage engine needed)"| Extract["✂️ EXTRACT / REPLACE<br/>Strangler Fig + Dedicated Store"]

    style Start fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Q1 fill:#fff8e1,stroke:#f57f17,color:#e65100
    style Q2 fill:#fff8e1,stroke:#f57f17,color:#e65100
    style Keep fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Augment fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style Extract fill:#fce4ec,stroke:#c2185b,color:#880e4f
```

### 📊 Decision Matrix & Quantitative Thresholds

| 🏷️ Decision | 🎯 When to Use | 📏 Quantitative Inflection Point | 💡 Concrete Example |
| :--- | :--- | :--- | :--- |
| **✅ KEEP** | Components that work reliably, have stable schemas, and do not threaten p99 latency or DB saturation. | `< 5%` of total DB/CPU load; low QPS (`< 200 QPS`); low change velocity. | Keep internal admin dashboards, employee CMS, auth settings, and back-office CRUD inside the monolith—migrating them yields zero user-facing ROI. |
| **🛡️ AUGMENT (Wrap)** | Add protective or read-scaling layers *around* the existing system without rewriting core business logic. | Read-to-write ratio `>= 10:1`; static assets `> 40%` of egress bytes; active DB connections `> 80%` of `max_connections`. | Place a **CDN (CloudFront/Cloudflare)**, **API Gateway (Rate Limiting)**, **PgBouncer (`pool_mode = transaction`)**, **Redis Cache-Aside + Singleflight**, or **Read Replicas** in front of the monolith. |
| **✂️ EXTRACT / REPLACE** | Split out *only* the specific domain that is breaking, requires a different storage engine, or needs independent fault isolation. | Single endpoint drives `> 50%` of p99 latency spikes, requires full-text inverted indexes, or exceeds single-node write IOPS (`> 10k–20k` write QPS). | Extract **Full-Text Search** (needs Elasticsearch/OpenSearch), **Checkout/Inventory** (needs isolated row locking), or **Async Webhooks/Reports** (needs queue + worker isolation). |

### Deep-Dive Mechanics: How Augmentation Buys Immediate Headroom
When you choose **AUGMENT**, explain *why* the mechanics work:
- **PgBouncer (`pool_mode = transaction`):** Multiplexes up to `10,000` incoming client connections onto a small, fixed backend pool (for example, `default_pool_size = 40`, `reserve_pool_size = 5`). A PostgreSQL backend process is assigned to a client only for the duration of a single SQL transaction (`BEGIN ... COMMIT`) and immediately returned to the pool.
  - *Critical Caveat:* Transaction pooling breaks session-scoped state. You must verify the legacy app does not rely on session-level `SET` variables, temporary tables (`CREATE TEMP TABLE`), session advisory locks, or unconfigured client-side prepared statements (`max_prepared_statements > 0` must be configured in PgBouncer `1.21+`, or prepared statements disabled in JDBC/Npgsql).
- **HikariCP / App Pool Sizing:** Size each application pod's connection pool using `Target DB Connections / App Replicas`, and set a tight `connectionTimeout = 2500 ms` so requests fail fast rather than piling up indefinitely in memory.
- **Singleflight Request Coalescing:** Wrap Redis cache-aside misses in a `singleflight` group (in Go/C# `Lazy`/semaphore dictionary or Redis distributed lock with short lease) so 1,000 concurrent cache misses for `product:42` execute **one** SQL query against PostgreSQL and share the result across all waiting callers.

> [!TIP]
> **Interview Script / Senior Signal (Phase 2 — Say This Out Loud):**
> *"I am explicitly choosing to KEEP the admin, auth, and user-profile modules inside the monolith because they generate under 200 QPS and aren't failing. We will AUGMENT product reads with CloudFront, a Redis cache-aside layer protected by singleflight coalescing, and PgBouncer in transaction mode—and we will EXTRACT only full-text search into a sidecar service backed by Elasticsearch."*

### 🎙️ Phase 2 Script: What to Say vs. What NOT to Say

| ✅ What to Say (Senior Signal) | ❌ What NOT to Say (Red Flag) |
| :--- | :--- |
| *"I am explicitly choosing to KEEP the admin, auth, and user-profile modules inside the monolith because they generate under 200 QPS and aren't failing. We will AUGMENT product reads with CloudFront + Redis, and EXTRACT only full-text search into a sidecar service."* | *"For clean architecture, we should decouple every domain—Users, Auth, Billing, Catalog, Orders, Notifications—into separate services."* |
| *"Before extracting a microservice, we can augment the DB tier with PgBouncer in transaction mode (`default_pool_size = 40`) to multiplex 5,000 app connections down to 40 Postgres backends, buying us immediate headroom while we build the extraction."* | *"We should introduce a service mesh and split the database first so each team owns its own data."* |
| *"Note that PgBouncer in transaction mode breaks session-scoped temp tables and advisory locks, so we'll audit the legacy ORM for session state before flipping the connection string."* | *"Adding PgBouncer is completely transparent—just point the app at port 6432 and everything works."* |

---

## 🏗️ Phase 3: Design the Target Enhancement (~10 min)

> 🧠 **Mental Model: Two Houses Connected by a Mail Slot, Never a Shared Kitchen**
> If two services share the same database tables directly, you have built a **distributed monolith**—you inherit all the network latency and partial failure modes of microservices while keeping all the schema coupling and lock contention of a monolith. In Phase 3, you design a clean **Before -> After** delta where traffic enters through a single smart edge (**API Gateway**) and data crosses service boundaries strictly through **WAL-based CDC**, a **Transactional Outbox**, or an **Anti-Corruption Layer (ACL)**.

Show the **Before -> After** delta cleanly across edge routing, data integration, and multi-tenant isolation:

1. **Minimal Invasive Edge Routing (API Gateway / L7 Proxy):**
   - Place an L7 **API Gateway** (AWS API Gateway/ALB, Envoy, Azure APIM) in front of the monolith to intercept specific paths incrementally (e.g., `/api/search` routes to the new Search Service while `/api/admin` and `/api/users` remain on the monolith).
   - Enforce cross-cutting protections at the edge—**Redis Token Bucket Rate Limiting**, **WAF**, and **`Idempotency-Key` enforcement**—so legacy application servers never have to be rewritten to survive traffic spikes or client retry storms.
2. **Data Integration Patterns (Never Share a Database Across Services):**
   - **📡 WAL-Based Change Data Capture (Debezium + `pgoutput`):** Instead of modifying fragile legacy code to emit domain events, attach **Debezium** to a PostgreSQL **Logical Replication Slot** (`pgoutput`). Debezium reads committed changes sequentially from the Write-Ahead Log (`WAL`)—or MySQL `Binlog`—and streams them to Kafka or Azure Event Hubs with sub-second lag.
     - *Server-Side Filtering & WAL Guardrail:* Create a filtered PostgreSQL Publication (`CREATE PUBLICATION debezium_pub FOR TABLE public.products`)—or configure Debezium with `publication.autocreate.mode=filtered` and `table.include.list=public.products`—so `pgoutput` filters out unneeded tables inside Postgres before network serialization. Crucially, monitor retained WAL via `pg_replication_slots` by computing `pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)` (and checking `wal_status` / `safe_wal_size` in PG 13+): if Debezium or Kafka stalls, Postgres refuses to recycle WAL segments. Set a warning alert at `> 10 GB` retained WAL and a critical alert at `> 50 GB` (or `> 50%` of free disk) so a stalled consumer never fills `/pg_wal` to 100% and panics the primary database.
   - **📬 Transactional Outbox Pattern:** When the monolith or new service *must* emit an explicit domain event on a state change (such as `OrderPaid` or `WebhookQueued`), eliminate the application-level dual-write dilemma by writing the business entity row and an `outbox` row inside the **exact same local ACID transaction** (`BEGIN ... COMMIT`). A background relay or Debezium connector reads the `outbox` table and publishes to SQS/Kafka with **at-least-once delivery**, which requires downstream consumers to be **idempotent** (deduplicating via event ID or `Idempotency-Key`).
   - **🧱 Anti-Corruption Layer (ACL):** When a new service must call legacy RPC/REST endpoints or read legacy schemas during transition, wrap the legacy contract behind an ACL adapter that translates cryptic legacy column names and status codes into clean domain models. This prevents legacy technical debt from leaking into the new codebase.
3. **Noisy Neighbor & Multi-Tenant Isolation (When Applicable):**
   - In B2B SaaS brownfield upgrades, a single "whale" tenant running bulk imports can starve hundreds of smaller tenants. Introduce **Row-Level Security (RLS)** or tenant-scoped connection pools, apply **Shuffle Sharding** (assigning each tenant a virtual subset of `k` workers out of `N` so a noisy tenant only affects a tiny fraction of combinations), or graduate whale tenants into **VIP Silo Shards** with dedicated compute and storage.

### 📊 Data Integration Trade-Off Table

| 🔌 Pattern | ⚙️ Internal Mechanism | 👍 Pros | ⚠️ Pitfalls & Failure Modes |
| :--- | :--- | :--- | :--- |
| **📡 CDC (Debezium + WAL)** | Reads `WAL` / `Binlog` sequentially via `pgoutput`; emits row-level change events to Kafka. | Zero changes to legacy app code; captures *all* writes (including batch jobs and admin scripts). | Couples downstream consumers to legacy table schemas; a stalled replication slot causes `pg_wal` disk-full outages. |
| **📬 Transactional Outbox** | App inserts business row + `outbox` row in one local ACID `BEGIN...COMMIT`; relay publishes to broker. | Emits clean domain events (not raw DB columns); immune to partial dual-write failures. | Requires modifying the legacy write path; consumers must be **idempotent** due to at-least-once delivery. |
| **🔄 App-Level Dual-Write** | App writes to Old DB, then opens a network call to write to New DB or Kafka. | Simple to prototype on a whiteboard. | **Silent data drift guaranteed** when the app crashes or times out between the two writes; no distributed rollback without 2PC. |
| **🧱 Anti-Corruption Layer** | Adapter/Facade translates legacy REST/RPC payloads into clean new domain objects. | Isolates new service from legacy schema debt; enables incremental refactoring. | Adds `1–5 ms` extra network hop; legacy DB still absorbs read load unless fronted by a cache. |

> [!TIP]
> **Interview Script / Senior Signal (Phase 3 — Say This Out Loud):**
> *"We will not let the new Search Service query the monolith's PostgreSQL tables directly—that would create a distributed monolith. Instead, we'll attach Debezium to Postgres's `pgoutput` logical replication slot, filter strictly to `public.products` using a PostgreSQL Publication (`publication.autocreate.mode=filtered` and `table.include.list=public.products`), and stream committed changes into Kafka and Elasticsearch. And we'll alert on retained WAL via `pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)` at 10 GB and 50 GB so a stalled consumer can never fill `/pg_wal` and crash the primary."*

### 🎙️ Phase 3 Script: What to Say vs. What NOT to Say

| ✅ What to Say (Senior Signal) | ❌ What NOT to Say (Red Flag) |
| :--- | :--- |
| *"We will not let the new Search Service query the monolith's Postgres tables directly. Instead, we'll attach Debezium to Postgres's `pgoutput` logical replication slot, filter to only `public.products` via a PostgreSQL Publication (`table.include.list=public.products`), and stream changes into Kafka -> Elasticsearch."* | *"The new Search Service can just share the monolith's Postgres database for now, and we'll separate them later."* |
| *"For payment webhooks, we'll use the Transactional Outbox pattern: the monolith commits the order and an outbox row in one ACID transaction, and a relay publishes to SQS so we never lose an event if the broker blips."* | *"When an order is saved, the app will write to Postgres and then immediately call Kafka; if Kafka fails, we'll just log an error."* |
| *"To protect the legacy checkout API from client retry storms without rewriting the monolith's core handlers, we'll enforce `Idempotency-Key` and Redis Token Bucket rate limiting right at the API Gateway edge."* | *"We'll ask mobile clients to stop retrying failed requests so we don't get double charges."* |

---

## 🚀 Phase 4: Zero-Downtime Migration & Rollout Plan (~15 min)

> 🧠 **Mental Model: Changing the Jet Engine Mid-Flight**
> You cannot land the plane, swap the engine, and take off again—passengers are onboard. You mount the new engine under the wing (**Expand**), spin it up with fuel without engaging thrust (**Shadow Traffic**), slowly transfer thrust from the old engine to the new one while watching every gauge (**Canary `1% -> 10% -> 50% -> 100%`**), and only unbolt the old engine once the new one has flown safely across multiple traffic cycles (**Contract**).

**This phase is what separates Senior and Staff answers from Mid-level answers.** Never just draw the end state—walk the interviewer step by step through *how you get there safely* while live production traffic is still flowing.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 15}}}%%
flowchart LR
    Client["🌐 Live Clients"] --> GW["🚪 API Gateway /<br/>Weighted Router"]
    GW -->|"90–99% Live"| Mono["🏛️ Legacy Monolith"]
    GW -->|"Async Mirror<br/>(Shadow / Dark)"| NewSvc["⚡ Extracted Service"]
    GW -->|"1% -> 10% -> 50% -> 100%<br/>(Canary)"| NewSvc
    Mono -->|"ACID Write"| OldDB[("🗄️ Legacy DB")]
    OldDB -->|"WAL / CDC<br/>(Debezium)"| Bus["📨 Kafka / Relay"]
    Bus -->|"Sync + Backfill"| NewDB[("🚀 Target Store")]
    NewSvc --> NewDB
    GW -.->|"📊 Compare Golden<br/>Signals (p99, 5xx)"| Obs["📈 Observability &<br/>Parity Checker"]

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style GW fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style Mono fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style NewSvc fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style OldDB fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Bus fill:#e1f5fe,stroke:#0277bd,color:#01579b
    style NewDB fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Obs fill:#fce4ec,stroke:#c2185b,color:#880e4f
```

1. **Traffic Migration (Strangler Fig + Shadow Traffic + Canary Rollout):**
   - **Strangler Fig Routing:** Place an API Gateway or L7 Load Balancer (Envoy, AWS ALB, Azure APIM) in front of the legacy system so every route can be shifted independently without DNS TTL delays.
   - **Shadow Traffic (Dark Launch):** Before serving a single real user from the new service, configure the gateway to mirror live *read* requests asynchronously to the extracted service. Discard the shadowed response from the user's critical path and log diffs—comparing HTTP status codes, JSON payload parity, and p99 latency against the monolith. Never shadow non-idempotent *writes* unless the target environment is isolated in a dry-run sandbox.
   - **Canary Rollout:** Shift live traffic gradually (`1% -> 10% -> 50% -> 100%`) using weighted target groups, tenant allow-lists, or feature flags. Hold each stage long enough to observe a meaningful traffic cycle and verify that the 5xx error delta stays `< 0.1%` and p99 latency stays within SLA.
2. **Data Migration (The 4-Step Safe Cutover):**
   - **Step 1 — Dual-Write or CDC:** Stream ongoing writes from the old database to the new store via WAL-based CDC (preferred) or a Transactional Outbox.
   - **Step 2 — Throttled Historical Backfill:** Run a rate-limited background worker processing `1,000–5,000` rows per batch with a `50–100 ms` sleep between batches. Dynamically pause the backfill if primary CPU exceeds `70%` or read-replica lag exceeds `2–5 seconds`.
   - **Step 3 — Continuous Checksum Parity:** Run an automated reconciliation job comparing row counts and deterministic payload hashes (e.g., SHA-256 over canonical fields) between the old and new databases until drift reaches `0.000%`—non-negotiable for financial, ledger, or inventory systems.
   - **Step 4 — Cutover Reads -> Reverse Sync -> Deprecate Old Writes:** Flip reads to the new database behind a feature flag. Once writes also move to the new database, keep a **reverse-sync** CDC stream pushing writes back to the old database throughout a 24–72 hour bake window. That guarantees you can roll back instantaneously without losing newly created data. Only decommission the old table after the bake window passes cleanly.
3. **Backward-Compatible Schema & API Changes (Expand & Contract):**
   - During rolling deployments, **v1 and v2 application pods run concurrently**. Never rename a live column, drop a column, or break a mobile API contract in a single deploy.
   - **Expand:** Add the new column as *nullable* (or introduce `/v2/orders`), deploy dual-write logic, and backfill historical rows.
   - **Migrate:** Switch reads to the new column or `/v2` endpoint and monitor until all v1 pods and legacy clients drain.
   - **Contract:** Stop writing to the old column. When adding a `NOT NULL` constraint in PostgreSQL, never run a blocking `ALTER TABLE ... SET NOT NULL` that acquires an `ACCESS EXCLUSIVE` lock for a full table scan. Instead, run `ALTER TABLE ... ADD CONSTRAINT chk_col CHECK (col IS NOT NULL) NOT VALID;` (instant metadata lock), followed by `ALTER TABLE ... VALIDATE CONSTRAINT chk_col;` (acquires `SHARE UPDATE EXCLUSIVE`, allowing concurrent reads and writes), and finally drop the old column.

> [!TIP]
> **Interview Script / Senior Signal (Phase 4 — Say This Out Loud):**
> *"For the database cutover, we'll use the 4-Step Cutover with Expand & Contract: first add nullable columns and attach CDC, then run a throttled backfill of 2,000 rows per batch that pauses automatically if replica lag crosses 2 seconds, verify 0.000% checksum drift, and flip reads via a feature flag while keeping reverse-sync warm for instant rollback."*

### 🎙️ Phase 4 Script: What to Say vs. What NOT to Say

| ✅ What to Say (Senior Signal) | ❌ What NOT to Say (Red Flag) |
| :--- | :--- |
| *"For the database cutover, we'll use the 4-Step Cutover with Expand & Contract: add nullable columns and attach CDC, run a throttled backfill capped at 20% of DB IOPS, verify 100% checksum parity, and flip reads via a feature flag while keeping reverse-sync warm for instant rollback."* | *"We'll schedule a 2-hour Sunday night maintenance window, run `pg_dump` and `pg_restore`, rename the columns, and switch DNS."* |
| *"Before sending real users to the new service, we'll dark-launch read traffic via asynchronous shadowing at the API Gateway so we can compare p99 latency and response diffs with zero user impact."* | *"Once the new service passes unit tests in staging, we'll flip the load balancer to 100% and decommission the monolith."* |
| *"To enforce `NOT NULL` on a 500-million-row table without blocking checkout writes, we'll add a `CHECK ... NOT VALID` constraint first and run `VALIDATE CONSTRAINT` online."* | *"We'll just run `ALTER TABLE orders ALTER COLUMN status SET NOT NULL` during off-peak hours."* |

---

## 🛡️ Phase 5: Risk, Rollback & Guardrails (~5 min)

> 🧠 **Mental Model: Bulkheads on a Ship & Circuit Breakers in a Panel**
> A single flooded compartment must never sink the entire ship (**Bulkheads**), and a shorted appliance must trip its own breaker before burning down the house (**Circuit Breakers**). Every enhancement you ship in a brownfield system needs an automated **kill switch** that returns traffic to the proven legacy path in under 5 seconds without losing data.

Always close your design by demonstrating how you protect production when reality deviates from the happy path:

- **⚡ Instant Rollback (`< 5 Seconds`):** Because the API Gateway or feature flag controls routing and CDC/reverse-sync keeps the old database warm during the bake window, you can flip traffic `100% -> 0%` back to the legacy path in seconds if error rates or p99 latency spike—without losing writes committed on the new path and without waiting for a container redeploy or `git revert`.
- **📊 Side-by-Side Observability (The Four Golden Signals):** Dashboard the legacy path and the enhanced path side-by-side across **Latency (p50/p95/p99)**, **Traffic (QPS)**, **Errors (4xx/5xx)**, and **Saturation** (`pg_stat_activity` active connections, CPU, retained WAL from `pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)`, and Kafka consumer lag).
- **🚧 Blast Radius Control (Bulkheads, Timeouts & Circuit Breakers):**
  - **Bulkheads:** Isolate thread pools and database connection pools per endpoint or tenant—for example, cap `/reports` at `10` DB connections while reserving `30` dedicated connections for `/checkout`—so a slow analytical query can never starve revenue-critical transactions.
  - **Strict Timeouts & Circuit Breakers:** Enforce tight client timeouts (`connectionTimeout = 2500 ms` on HikariCP, `2–3 s` HTTP deadlines) and configure a circuit breaker to trip open if the failure rate exceeds `50%` over a `10 s` window, returning a graceful degraded response (cached stale data or legacy fallback) instead of piling up blocked threads.
  - **Tail Latency Protection:** Cap retries with exponential backoff + full jitter and retry budgets (`<= 10%` of total traffic) so a struggling downstream service is never amplified into a self-inflicted retry storm.

> [!TIP]
> **Interview Script / Senior Signal (Phase 5 — Say This Out Loud):**
> *"To keep the blast radius near zero, we'll isolate the new enhancement behind a bulkhead connection pool and a circuit breaker that trips at 50% failure over 10 seconds. If p99 latency crosses 250 ms or 5xx exceeds 1%, automated rollback flips the API Gateway weight back to 0% in under 5 seconds, and our reverse-sync stream ensures zero lost writes."*

### 🎙️ Phase 5 Script: What to Say vs. What NOT to Say

| ✅ What to Say (Senior Signal) | ❌ What NOT to Say (Red Flag) |
| :--- | :--- |
| *"To keep the blast radius near zero, we'll isolate the new enhancement behind a bulkhead connection pool and a circuit breaker. If p99 latency crosses 250 ms or 5xx exceeds 1%, automated rollback flips the gateway weight back to 0%, and our reverse-sync stream ensures zero lost writes."* | *"If something goes wrong in production, we'll just `git revert` and redeploy the old container."* |
| *"We'll dashboard p99 latency, 5xx rate, active DB connections, and retained WAL (`pg_wal_lsn_diff` from `restart_lsn`) side-by-side between the monolith and canary so we catch regressions before shifting past 10%."* | *"We'll check the logs after deployment to see if users report any issues."* |

---

## 📏 Quantitative Thresholds & Operational Inflection Points

Use these concrete numbers in interviews to justify *when* you pull each architectural lever:

| 🧭 Subsystem / Decision | 📐 Metric / Formula | 🚨 Threshold / Inflection Point | 🛠️ Operational Action |
| :--- | :--- | :--- | :--- |
| **PostgreSQL Active Concurrency** | `(CPU Cores * 2) + Effective Spindles` | `32–40` active connections on a 16-core node; `5–10 MB` RAM/conn | Cap Postgres `default_pool_size` via PgBouncer; size HikariCP as `Target DB Connections / App Replicas` (`connectionTimeout = 2500 ms`). |
| **PostgreSQL Saturation** | `pg_stat_activity` active connections | `> 80%` warn / `> 95%` critical | Inspect slow queries/locks; *lower* app pool size if OS context-switching spikes p99 latency. |
| **Debezium WAL Retention** | `pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)` on `pg_replication_slots` | `> 10 GB` warn / `> 50 GB` (or `> 50%` free disk) critical | Alert before `/pg_wal` hits 100% disk and panics Postgres; filter tables via PostgreSQL Publication + `table.include.list`. |
| **Keep vs. Augment vs. Extract** | Load share & Read/Write ratio | Keep: `< 5%` load; Augment: `>= 10:1` R/W or `> 40%` static bytes; Extract: `> 50%` p99 spikes or `> 10k–20k` write QPS | Keep low-QPS admin/CMS; Augment with CDN + Redis + Replicas; Extract Search/Checkout/Webhooks. |
| **Backfill & Canary Rollout** | Batch size, replica lag, error delta | Backfill: `1k–5k` rows/batch (`50–100 ms` sleep); pause if replica lag `> 2–5 s`; Canary: `1% -> 10% -> 50% -> 100%` (`< 0.1%` 5xx delta) | Automated rollback (`< 5 s`) via gateway weight flip if p99 or 5xx breaches SLA. |
| **Bulkheads & Circuit Breakers** | Pool isolation & failure window | e.g., `/reports` capped at `10` DB conns, `/checkout` `30` conns; trip CB at `> 50%` failure over `10 s` | Isolate slow third-party/report paths so catalog and checkout threads never starve. |

---

## ⚠️ Common Pitfalls & Failure Modes in Brownfield Systems

| 💥 Failure Mode | 🔬 Why It Happens | 🛡️ How to Prevent It |
| :--- | :--- | :--- |
| **DB Connection Pool Exhaustion** | Scaling app pods (`20 -> 100` pods) multiplies HikariCP/ORM pools (`100 * 20 = 2,000` connections), crashing Postgres. | Put **PgBouncer (`pool_mode = transaction`)** in front of Postgres; size app pools via `Target DB Connections / App Replicas`. |
| **WAL Disk-Full Outage** | Debezium connector or Kafka stalls while Postgres retains WAL for the replication slot (`pg_wal` hits 100% disk). | Alert on retained WAL via `pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)` (`> 10 GB` warn, `> 50 GB` crit); filter tables server-side with PostgreSQL Publications (`publication.autocreate.mode=filtered`, `table.include.list`). |
| **Table-Locking Schema Migration** | Running `ALTER TABLE ... ADD COLUMN ... NOT NULL` or `RENAME COLUMN` directly on a live multi-million-row table. | Always use **Expand & Contract**; add constraints as `NOT VALID` first, then `VALIDATE CONSTRAINT`. |
| **Backfill-Induced Outage** | Unthrottled `INSERT/UPDATE` backfill saturates disk IOPS and causes read-replica lag to spike to minutes. | Throttle backfill batches (`1k–5k` rows) and pause automatically if replica lag exceeds `2–5 s`. |
| **Dual-Write Silent Drift** | App writes to Old DB, then crashes before writing to New DB/Kafka, causing silent inconsistency. | Replace app-level dual-writes with **WAL-based CDC** or **Transactional Outbox** + idempotent consumers. |
| **Cache Stampede on Cold Keys** | Hot Redis keys expire simultaneously under high QPS, slamming the legacy DB with duplicate queries. | Use **Singleflight** request coalescing, jittered TTLs, and probabilistic early expiration. |

---

## ⚡ Quick Playbook & Cross-Links to All 8 Brownfield Scenarios

Practice applying the 5-Phase Enhancement Framework across all 8 canonical brownfield archetypes in [`system-design/problems/06_brownfield_enhancements/`](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/06_brownfield_enhancements/):

| 🎯 Existing System Scenario | 🚀 What to Do First (Highest ROI) | 📂 Practice Scenario Deep Dive |
| :--- | :--- | :--- |
| **1. Monolith DB melting under read traffic (8M+ hits/day)** | Add **CDN** -> add **Redis Cache** (Cache-Aside + Singleflight) -> add **PgBouncer + Read Replicas** (no code rewrite needed). | [01_Scale_Melting_Monolith_Ecommerce.md](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/06_brownfield_enhancements/01_Scale_Melting_Monolith_Ecommerce.md) |
| **2. Need to add a heavy new feature (Full-Text Search, Analytics)** | Do not bloat the monolith. Stream data out via **CDC (Debezium `pgoutput`) -> Kafka** to a dedicated sidecar service + **Elasticsearch**. | [02_Extract_Search_From_Legacy_SaaS.md](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/06_brownfield_enhancements/02_Extract_Search_From_Legacy_SaaS.md) |
| **3. Single-node DB hitting write/VACUUM limits; need sharding** | Execute **4-Step Cutover** (CDC + throttled backfill + `0.000%` checksum parity + reverse-sync) behind a routing proxy (`VTGate`/`DBProxy`). | [03_Zero_Downtime_DB_Migration_Sharding.md](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/06_brownfield_enhancements/03_Zero_Downtime_DB_Migration_Sharding.md) |
| **4. Legacy APIs tightly coupled to slow 3rd-party webhooks/jobs** | Isolate with **Bulkheads**, persist events via **Transactional Outbox**, and offload to **SQS/Kafka** + **Circuit Breakers** so user requests return immediately. | [04_Decouple_Sync_Third_Party_Payments_Webhooks.md](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/06_brownfield_enhancements/04_Decouple_Sync_Third_Party_Payments_Webhooks.md) |
| **5. On-prem data center cannot handle peaks or new regions** | **Hybrid burst** first: put **Cloud CDN + WAF** in front, lift-and-shift stateless app tier to cloud autoscaling, then replicate/migrate data regionally. | [05_Migrate_OnPrem_To_Cloud_Multi_Region.md](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/06_brownfield_enhancements/05_Migrate_OnPrem_To_Cloud_Multi_Region.md) |
| **6. High-traffic HTTP polling dashboard saturating app/DB** | Replace polling with **SSE / WebSockets** backed by **Redis Pub/Sub**, reusing existing payload builders with connection draining & canary rollout. | [06_Replace_Polling_With_Realtime_Updates.md](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/06_brownfield_enhancements/06_Replace_Polling_With_Realtime_Updates.md) |
| **7. Single-tenant B2B SaaS hitting cost/ops limits at scale** | Introduce **Multi-Tenancy** with **Row-Level Security (RLS)**, **VIP Silo Sharding** for whale tenants, **Shuffle Sharding**, and **Noisy Neighbor Rate Limiting**. | [07_Introduce_Multi_Tenancy_B2B_SaaS.md](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/06_brownfield_enhancements/07_Introduce_Multi_Tenancy_B2B_SaaS.md) |
| **8. Unprotected legacy API suffering traffic spikes & double charges** | Front with an **API Gateway**, enforce **Token Bucket Rate Limiting** in Redis, and add **`Idempotency-Key`** middleware via **Expand & Contract**. | [08_Harden_Legacy_API_Rate_Limit_Idempotency.md](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/06_brownfield_enhancements/08_Harden_Legacy_API_Rate_Limit_Idempotency.md) |
