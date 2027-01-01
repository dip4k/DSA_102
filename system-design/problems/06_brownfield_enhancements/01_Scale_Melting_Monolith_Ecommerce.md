# 🔧 Brownfield Enhancement Practice Worksheet: Scale a Melting E-Commerce Monolith (8M+ Hits/Day on a Single DB)

> **Category:** Brownfield Enhancements | **Difficulty:** Medium | **Timebox:** 45 Minutes
> **Primary Patterns:** CDN, Cache-Aside, Read Replicas, Connection Pooling, Strangler Fig

> [!NOTE]
> **Everyday Analogy & Intuitive Hook**
> Think of **PgBouncer transaction pooling** like a busy restaurant sharing 50 waiters across 500 seated guests instead of assigning a permanent dedicated waiter to every empty chair or diner quietly reading a menu. Waiters step in only while a guest is actively placing an order, then immediately return to the floor to serve someone else.
>
> In the same way, think of a **Strangler Fig migration** like building a new steel bridge lane alongside an aging bridge. Instead of closing the highway for a year to tear down the old bridge, you redirect traffic one lane at a time while keeping the old lane intact and ready to flip back instantly if a bolt rattles.

> [!TIP]
> **Interview Talk-Track: Order of Operations**
> Always lead with **cheap infrastructure relief first** (`CDN -> PgBouncer -> Redis -> Read Replicas`). These upgrades take **weeks**, cost little code churn, and typically remove 70–90% of load from a melting database. Only *after* the monolith stops burning should you propose a **Strangler Fig** extraction for the highest-contention Checkout and Order service.

---

## 1. Audit & Bottlenecks (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Before proposing any new microservices or sharding schemes, I want to map out how this monolith handles its 8M+ daily hits today, find out exactly where the single PostgreSQL instance is melting, and confirm our zero-downtime constraints."*

Because this e-commerce platform is already serving real shoppers and processing live revenue, we cannot pause traffic for a clean-sheet redesign. The diagram below captures the current request path and highlights a common trap in scaling monoliths: adding more stateless application servers actually makes the single PostgreSQL database fail faster unless we protect its connection limit and read capacity first.

### Current-State Architecture

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Client["📱 Shoppers & Admin<br/>8M+ Hits/Day"] --> LB["⚖️ L7 Load Balancer"]
    LB --> Mono["🏛️ E-Commerce Monolith<br/>6–12 App Instances"]
    Mono -->|"ORM Pools<br/>500–1,200+ Conns"| DB[("🗄️ Single Primary PostgreSQL<br/>32 vCPU / 128 GB RAM")]
    Mono -.->|"Sync Calls"| Ext["💳 Payment & Shipping APIs"]

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style LB fill:#ede7f6,stroke:#4527a0,color:#311b92
    style Mono fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style DB fill:#ffebee,stroke:#c62828,color:#b71c1c
    style Ext fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
```

#### Block Explanation
- **Shoppers & Admin (`Client`):** Generates over 8,000,000 requests per day. While the sustained average is roughly 93 RPS (`8,000,000 / 86,400`), daily lunch and evening peaks hit 5x–8x (`~500–750 RPS`), and flash sales surge 15x–25x (`~1,500–2,500+ RPS`). Roughly 85–90% of this traffic consists of reads (catalog browsing, product detail pages, cart views, order history), while 10–15% consists of writes (cart updates, checkout, inventory decrements, order status changes).
- **L7 Load Balancer (`LB`):** Distributes all incoming HTTP traffic—including static assets, public product pages, and transactional checkouts—directly to the application tier without edge caching or path-based isolation.
- **E-Commerce Monolith (`Mono`):** A stateless web/API application (e.g., ASP.NET Core, Rails, or Spring Boot) running on 6–12 VM or container instances. Every domain—Product Catalog, Search, Cart, User Auth, Pricing, Checkout, Orders, Inventory, and Admin Reporting—lives in a single deployable unit, and each instance maintains its own local ORM connection pool.
- **Single Primary PostgreSQL (`DB`):** One vertical-scaled database (`32 vCPU`, `128 GB RAM`, `max_connections = 500`, NVMe SSD) holding a single shared relational schema with cross-domain foreign keys and joins.
- **Payment & Shipping APIs (`Ext`):** External third-party services called synchronously inside checkout transactions while the monolith is still holding database row locks.

### Bottleneck Diagnosis & Constraints

| Dimension | Current Observation / Constraint | Impact |
| :--- | :--- | :--- |
| **Connection Exhaustion** | PostgreSQL spawns one OS process per connection. Each of the 6–12 app instances holds its own ORM pool; during traffic spikes or auto-scaling, active connections surge past `500–1,200+`. | Exhausts RAM, triggers OS context-switching storms, and causes cascading `503` connection-timeout failures. |
| **Read/Write Contention** | `85–90%` read `SELECT` traffic—including heavy unindexed catalog filters and admin reporting queries—runs against the same primary database as writes. | Saturates CPU, disk IOPS, and shared buffer cache, starving latency-sensitive checkout `INSERT` and `UPDATE` transactions. |
| **Hot-Row Lock Contention** | Checkout transactions hold row-level locks on `inventory` and `orders` while waiting on synchronous external payment/shipping APIs or multi-table joins. | Pushes checkout `p99` latency past `3,000 ms` and causes lock-wait timeouts during flash sales. |
| **Origin Saturation** | Identical public product pages, category listings, and static assets are rendered from origin on every request. | Wastes application CPU and database query capacity on traffic that rarely changes. |
| **Migration Constraints** | Zero-downtime required; cannot freeze feature delivery for a multi-quarter rewrite; team operates an existing relational stack. | Demands incremental, reversible enhancements that deliver immediate headroom before any service extraction. |

---

## 2. Keep vs. Augment vs. Extract (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Rewriting the whole monolith into 15 microservices would stall product delivery for a year and still leave the database melting today. Instead, I will keep the low-churn domains in the monolith, wrap the hot read and connection paths with cheap infrastructure wins first, and extract only the highest-contention bounded context."*

In a brownfield interview, **augmenting almost always beats a big-bang rewrite**. A full rewrite into microservices freezes feature delivery for 12 to 18 months, forces your team to build distributed tracing, deployment pipelines, and new failure handling before seeing a single speedup, and does nothing to stop the current database from crashing during next week's flash sale. By keeping stable features inside the monolith and wrapping hot traffic paths with proven infrastructure layers first, you buy massive headroom in weeks and reserve complex service extraction strictly for the one domain that truly fights for row locks.

| Component / Domain | Decision | Pattern / Action | Why (ROI & Risk) |
| :--- | :--- | :--- | :--- |
| **User Auth/Profiles, Admin/CMS, Order History UI, Low-Churn CRUD** | **KEEP** | Leave inside modular monolith | Low scaling pressure and tight relational coupling. Extracting these early adds distributed-systems tax (network hops, eventual consistency, operational overhead) with near-zero ROI. |
| **Static/Semi-Static Pages, DB Connections, Hot Reads, Read Scaling** | **AUGMENT** | **CDN** (`Stale-While-Revalidate`) + **PgBouncer** (`transaction` mode) + **Redis Cache-Aside** + **Async Read Replicas** | **Highest immediate ROI (weeks, not months).** Offloads 70–90% of read and asset traffic from the origin and primary database without altering core domain boundaries. |
| **Checkout / Order Management & Inventory Reservation** (and optionally **Catalog Search**) | **EXTRACT** | **Strangler Fig** via API Gateway + dedicated datastore + **Transactional Outbox / CDC** | Isolates the highest-risk write and lock-contention domain. Flash-sale checkout spikes or search bursts can no longer exhaust primary database connections or crash the storefront. |

---

## 3. Target Design & Data Integration (~10 minutes)

> 💭 **Thinking Out Loud:**
> *"Now let's design the minimal invasive target architecture. Notice how the CDN, Redis, PgBouncer, and Read Replicas immediately relieve the monolith's primary database, while the API Gateway creates a clean Strangler Fig seam for our extracted Checkout/Order service—which gets its own database and never touches the legacy schema directly."*

The target architecture below separates fast, low-risk relief from long-term domain isolation. Every shopper request hits a protective edge layer first, the monolith stops wasting database connections and CPU on repetitive reads, and the new Order & Inventory service sits behind an API Gateway seam so it can scale independently without touching the legacy schema.

### Target-State Architecture

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 14}}}%%
flowchart LR
    CDN["🌐 Global CDN<br/>8M+ Hits/Day Edge"] -->|"Origin Miss"| GW["🛡️ API Gateway<br/>Strangler Fig Seam"]
    GW -->|"Catalog / Auth / Admin"| Mono["🏛️ Hardened Monolith"]
    GW -->|"Checkout / Orders"| OrderSvc["⚡ Order & Inventory<br/>Service"]

    Mono -->|"Cache-Aside"| Redis[("⚡ Redis Cluster<br/>Hot Reads & Sessions")]
    Mono -->|"Transaction Pool"| PGB["🔌 PgBouncer<br/>50–100 Backend Conns"]
    PGB -->|"Writes / Reads"| DB[("🗄️ Primary PostgreSQL<br/>+ Read Replicas")]

    DB -.->|"Outbox + Debezium CDC"| Kafka["📨 Kafka"]
    Kafka --> OrderSvc
    OrderSvc --> OrderDB[("🗄️ Order Service DB")]

    style CDN fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style GW fill:#ede7f6,stroke:#4527a0,color:#311b92
    style Mono fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style OrderSvc fill:#e0f7fa,stroke:#00838f,color:#006064
    style Redis fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style PGB fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style DB fill:#fffde7,stroke:#f9a825,color:#f57f17
    style Kafka fill:#eceff1,stroke:#455a64,color:#263238
    style OrderDB fill:#e0f7fa,stroke:#00838f,color:#006064
```

#### Block Explanation
- **Global CDN (`CDN`):** Absorbs static assets and public catalog or product pages at the edge using `Cache-Control` with **Stale-While-Revalidate**. In plain English, Stale-While-Revalidate tells the CDN to serve a slightly older cached page instantaneously while quietly fetching a fresh copy in the background, so shoppers never stall waiting on a slow origin rebuild.
- **API Gateway (`GW`):** Acts as the Strangler Fig routing seam in front of the monolith. It routes catalog, auth, and admin traffic to the legacy monolith while progressively shifting checkout and order endpoints to the extracted service.
- **Redis Cluster (`Redis`):** Sits beside the monolith in a Cache-Aside pattern for hot catalog items, pricing, and user sessions, absorbing repetitive read bursts that miss the CDN.
- **PgBouncer (`PGB`):** Runs in **transaction pooling mode** between the monolith's app instances and PostgreSQL. Rather than letting idle app threads pin down expensive database processes, transaction pooling lends a real backend connection only for the brief duration of a single transaction (typically a few milliseconds) and immediately returns it to a capped pool of 50–100 connections. This eliminates process-per-connection RAM exhaustion.
- **Primary PostgreSQL + Read Replicas (`DB`):** The ORM splits reads and writes so the Primary instance handles mutations only, while asynchronous Read Replicas serve heavy read queries and admin reporting via WAL replication.
- **Order & Inventory Service (`OrderSvc` + `OrderDB`):** An isolated service with its own dedicated database, decoupling high-contention checkout transactions and inventory row locks from the monolith.
- **Kafka (`Kafka`):** Carries domain events asynchronously between the monolith and the extracted service via Log-Based CDC, keeping both bounded contexts decoupled.

### Data Integration Strategy

Keeping two databases in sync during a live migration requires avoiding fragile shortcuts. Before diving into the pipeline, here are the three core ideas in plain English: the **Dual-Write Problem** happens when application code updates a database and sends a Kafka message as two separate steps—if the process crashes in between, one system has the update and the other silently misses it. **Transactional Outbox + Debezium WAL CDC** solves this by saving the event into an `outbox` table inside the *same* database transaction as the business change, then letting Debezium read PostgreSQL's Write-Ahead Log (the database's built-in crash-recovery journal) and apply a **Single Message Transform (SMT)** to reshape each raw row into a clean business event for Kafka. Finally, an **Anti-Corruption Layer (ACL)** is simply a thin translation adapter that converts messy legacy field names and types into clean API contracts so old technical debt never leaks into the new service.

- **Why Naive Dual-Write Fails:** Having the monolith write to PostgreSQL and then publish to Kafka (or call the new service) in application code creates the **Dual-Write Problem**. If the process crashes or the network drops between the database commit and the Kafka publish, state drifts silently (for example, a customer is charged while inventory is never reserved). Two-Phase Commit (2PC/XA) is also avoided because it introduces severe latency and distributed lock amplification.
- **Asynchronous State Sync — Transactional Outbox + Log-Based CDC (Debezium):**
  - Within the *exact same local ACID transaction* as its business write, the monolith inserts a domain event into an `outbox` table.
  - **Debezium** (running on Kafka Connect) tails PostgreSQL's Write-Ahead Log (WAL) with sub-millisecond overhead and uses the Outbox Event Router Single Message Transform (SMT) to publish clean domain events to Kafka.
  - **Why Log-Based CDC over Tail-Polling:** Polling (`SELECT * FROM outbox WHERE processed = false`) adds constant query load and index bloat to an already stressed primary database. Tailing the WAL adds near-zero query overhead while preserving strict event ordering and replayability.
- **Synchronous Coexistence — Anti-Corruption Layer (ACL) API:**
  - Whenever the monolith and the extracted Order Service must communicate synchronously during the transition (for example, validating a promo code or fetching live cart pricing), an **Anti-Corruption Layer (ACL)** adapter sits between them.
  - The ACL translates legacy schema quirks and data types into clean bounded-context contracts so legacy technical debt never leaks into the new service's domain model.

---

## 4. Zero-Downtime Migration & Rollout Plan (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Drawing the target architecture is the easy part. To migrate live traffic without dropping a single order or corrupting inventory, we need to separate infrastructure augmentation from service extraction, verify data parity before switching reads or writes, and keep every schema change backward-compatible."*

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    S1["1. Harden Monolith<br/>CDN + PgBouncer + Redis + Replicas"] --> S2["2. Backfill & CDC<br/>Watermark ETL + Debezium"]
    S2 --> S3["3. Shadow & Verify<br/>Dark Launch + Parity Checks"]
    S3 --> S4["4. Canary Cutover<br/>1% -> 5% -> 25% -> 50% -> 100%"]
    S4 --> S5["5. Reverse Sync & Contract<br/>Burn-in Window -> Drop Legacy"]

    style S1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style S2 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style S3 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style S4 fill:#ede7f6,stroke:#4527a0,color:#311b92
    style S5 fill:#eceff1,stroke:#455a64,color:#263238
```

### 1. Traffic Migration (Strangler Fig + Shadow + Canary)
1. **Deploy the Edge Seam:** Place the API Gateway in front of the monolith routing `100%` of traffic to legacy endpoints while rolling out the CDN, PgBouncer, Redis Cache-Aside, and Read Replicas to stabilize the monolith immediately.
2. **Shadow Traffic (Dark Launch):** Duplicate live production checkout and read requests asynchronously from the API Gateway to the new Order Service. Drop the new service's response before returning to the user, and log payload diffs, `p99` latency, and error rates under real production load.
3. **Canary Release:** Shift live traffic incrementally (`1% -> 5% -> 25% -> 50% -> 100%`), gated automatically by SLO error budgets and latency thresholds.

### 2. Concrete 4-Step Data Migration Lifecycle

Think of this four-step sequence as moving into a new house without throwing out your furniture first. You copy everything that already exists up to a known point in time, keep a live stream running so new changes never get lost, double-check that both databases return identical answers, and only then hand the keys to the new service while keeping a reverse stream warm in case you need to move back.

1. **Step 1 — Backfill:** Run a throttled batch ETL job to copy historical order and inventory records up to a fixed watermark (PostgreSQL Log Sequence Number / LSN) into the new service's database without locking production tables.
2. **Step 2 — Dual Write / CDC Sync:** Enable the **Transactional Outbox + Debezium CDC** pipeline from that exact watermark onward so every new `INSERT`, `UPDATE`, and `DELETE` streams continuously to the new database.
3. **Step 3 — Shadow Read (Verification):** Serve live reads from the monolith while asynchronously reading from the new database and running automated parity comparisons until `100%` data consistency is sustained.
4. **Step 4 — Cutover:** Briefly drain or pause writes on the legacy checkout domain, flush the final WAL/CDC events so zero events remain in flight, flip the API Gateway write path to the new Order Service, and **reverse the CDC/Outbox flow** back to the monolith so legacy readers stay warm during the burn-in window.

Taken together, these four steps eliminate the classic "big weekend cutover" gamble. At every stage you can inspect real data parity under live load, and even after Step 4 completes, the reverse stream guarantees the legacy database stays current enough for a clean rollback throughout your burn-in window.

### 3. Backward Compatibility (Expand & Contract)
In plain English, **Expand & Contract DDL** (also called Parallel Change) is a "grow first, shrink later" approach to changing live database tables. Instead of renaming or deleting a column while older app servers still read it, you add the new shape safely alongside the old one, move traffic across gradually, and clean up the old shape only after the rollback window closes.

Whenever the database schema must evolve during rolling deployments, apply the **Expand & Contract (Parallel Change)** pattern:
1. **Expand:** Add new columns or tables as **nullable**, and create indexes using `CREATE INDEX CONCURRENTLY` so PostgreSQL never takes a blocking table write lock. Existing monolith instances continue running unchanged.
2. **Migrate / Dual-Write:** Deploy application code that writes to both old and new schemas, with read fallbacks to the old field whenever the new field is null.
3. **Cutover:** Switch application reads and writes exclusively to the new schema once all instances are updated.
4. **Contract:** Days or weeks later—after rollback windows close and metrics confirm zero legacy reads—safely drop the old columns or tables.

---

## 5. Rollback, Blast Radius & Observability (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"If latency spikes or inventory counts drift during the 25% canary, we cannot afford a war-room scramble. We need a sub-second rollback path, strict isolation between catalog and checkout pools, and Golden Signals watching both paths side by side."*

Good migration engineering assumes something *will* go sideways during a canary rollout and builds fast containment right into the architecture. Two protective patterns keep a localized glitch from turning into a site-wide outage: **Bulkheads** work like the watertight compartments inside a ship's hull so a flood in one slow feature cannot sink the whole app, and **Circuit Breakers** work like a home electrical breaker that moves from **Closed** (normal flow), to **Open** (failing fast so threads do not pile up on a dead dependency), to **Half-Open** (sending a few careful probe requests to test whether recovery is complete).

- **Instant Rollback:**
  - Because **Expand & Contract** keeps the schema backward-compatible and **reverse CDC** streams new-service writes back to the legacy monolith tables during the burn-in window, reverting a bad canary (`25% -> 0%`) is a sub-second API Gateway config change with zero data loss.
  - All write endpoints enforce **idempotency keys** so retries or failbacks never double-charge customers or double-decrement inventory.
- **Blast Radius Control (Bulkheads & Circuit Breakers):**
  - **Bulkheads:** Partition application thread pools, HTTP client pools, and PgBouncer connection pools by domain and criticality. Heavy catalog browsing or admin reporting queries cannot exhaust the connection pool reserved for `/checkout`.
  - **Circuit Breakers (`Closed -> Open -> Half-Open`):** Wrap calls to Redis, downstream services, and non-critical dependencies (such as recommendations or shipping estimates). When error rates or timeouts cross a threshold, the breaker trips **Open** to fail fast or serve stale cached data instead of queuing threads and saturating the database, then probes recovery in **Half-Open**.
- **Observability (Four Golden Signals Comparison):**
  1. **Latency:** Track `p50`, `p95`, and `p99` separately for successful vs. failed requests, segmented by critical path (`/checkout` vs. `/catalog`) across both legacy and canary routes.
  2. **Traffic:** Monitor RPS per endpoint, CDN edge cache-hit ratio (target `> 80%` on static/semi-static routes), and Redis cache-hit ratio.
  3. **Errors:** Alert on explicit `5xx` rates, implicit errors (`200 OK` responses containing error payloads), DB connection-pool timeouts, and Kafka/Debezium Dead-Letter Queue (DLQ) growth.
  4. **Saturation:** Watch Primary DB CPU/IOPS, PgBouncer active vs. waiting client counts, PostgreSQL `max_connections` headroom, read-replica replication lag (`ms`), WAL disk usage for Debezium slots, and bulkhead queue depth.

---

## 6. Failure Modes & Graceful Degradation

Even a well-tuned brownfield architecture hits predictable stress points during flash sales and rolling migrations. One subtle culprit is a cache stampede, which is best prevented with **singleflight request coalescing**: in plain English, if 1,000 shoppers request the exact same expired product page at the same instant, the application merges those duplicate lookups into one single database query and hands the fresh result to all 1,000 waiting callers.

| Failure Scenario | Impact on Legacy & New Path | Mitigation / Rollback |
| :--- | :--- | :--- |
| **Cache Stampede (Thundering Herd)** | A hot catalog or homepage key expires in Redis and thousands of concurrent requests miss simultaneously, hammering read replicas and the primary DB. | Use request coalescing / distributed mutexes (singleflight) so only one request recomputes the key, paired with probabilistic early expiration and jittered TTLs. |
| **Replication Lag ("Read-Your-Own-Writes" Anomaly)** | A shopper updates their cart or places an order on Primary, immediately refreshes, and hits a lagging Read Replica, seeing stale state. | Apply short sticky-primary routing (`N` seconds post-write per user/session) or route mutation-critical reads directly to Primary. |
| **CDC / Replication Slot WAL Bloat** | Debezium or Kafka Connect stalls while the PostgreSQL replication slot stays open, causing unconsumed WAL files to fill Primary's disk and crash it. | Alert aggressively on replication slot lag and WAL disk growth, enforce `max_slot_wal_keep_size` bounds in PostgreSQL, and keep consumers idempotent for safe replay. |

---

## 7. Common Follow-Up Curveballs ("What If?" Q&A)

1. **What if a flash sale sends 10x traffic to a single hot SKU and Redis goes down?**
   - *Answer:* First, a short **L1 in-process micro-cache** (`1–5s` TTL) on each application node absorbs the immediate spike for hot read keys. Second, a **Circuit Breaker** around Redis trips Open immediately so app threads do not pile up waiting on Redis timeouts. Third, edge rate-limiting and a virtual waiting-room queue protect the origin from raw burst volume, while **PgBouncer** caps physical database connections so PostgreSQL stays alive under degraded throughput rather than crashing.
2. **What if we need to roll back 2 hours AFTER cutover when writes have already occurred in the new Order Service?**
   - *Answer:* You cannot simply drop 2 hours of live orders. That is why Step 4 enables a **reverse Transactional Outbox + CDC pipeline** streaming new-service writes back into the legacy monolith tables throughout the burn-in window. Combined with **idempotency keys** on all write endpoints, the legacy database stays current and the API Gateway can flip traffic back to the monolith safely with zero lost orders.
3. **What if a stakeholder asks why we don't just shard the monolith database or rewrite everything into 15 microservices?**
   - *Answer:* Sharding a tightly coupled relational monolith forces you to rewrite cross-table foreign keys, joins, and distributed transactions across shards—a massive engineering effort. Likewise, a big-bang rewrite into 15 microservices stalls feature delivery for 12–18 months while the current site continues to melt. Augmenting with CDN, Redis, PgBouncer, and Read Replicas buys `10x–20x` headroom in weeks, while Strangler Fig lets us extract only the high-contention Checkout/Inventory bounded context safely.

> [!TIP]
> **Senior Signals vs. Red Flags**
> - **✅ Senior Signal:** Quantifying load upfront (`8M/day ~= 93 avg RPS`, `500–2,500 peak RPS`), separating read vs. write bottlenecks, sequencing cheap infrastructure wins (CDN, PgBouncer, Cache-Aside, Read Replicas) *before* service extraction, and explicitly solving Dual-Write safety (Transactional Outbox + WAL CDC), read-your-own-writes lag, Expand & Contract, reverse-sync rollback, Bulkheads, and Golden Signals.
> - **❌ Red Flag:** Proposing a "big-bang microservices rewrite" from scratch, recommending database sharding on day 1, ignoring PostgreSQL connection pooling while scaling app servers, or hand-waving data migration as "dual-write in app code" or "a weekend script."
