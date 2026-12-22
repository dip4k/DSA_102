# 🔧 Migrate an On-Premises Single-Region App to Multi-Region Cloud

> **Category:** Brownfield Enhancements | **Difficulty:** Hard | **Timebox:** 45 Minutes
> **Primary Patterns:** Hybrid Burst, Cloud CDN + WAF, Geo-Routing, Regional Read Replicas, Active-Passive Failover

---

## 1. Audit & Bottlenecks (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Before proposing any cloud migration or rewriting modules, I want to understand how the on-premises system handles traffic today, where its fault domains and capacity limits are, and how we can migrate without dropping live checkout requests or violating our RPO/RTO targets."*

### Current-State Architecture

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Users["🌍 Global Users<br/>(US, EU, APAC)"] -->|"Direct Origin<br/>No CDN/WAF"| F5["⚖️ On-Prem F5 BIG-IP<br/>(dc-us-east-1)"]
    F5 -->|"Sticky Sessions"| App["🏛️ Monolith VMs (x24)<br/>(ASP.NET / Spring)"]
    App --> Redis[("⚡ Single On-Prem<br/>Redis")]
    App -->|"Sync Jobs"| MQ["📨 On-Prem RabbitMQ"]
    App -->|"12k Read / 2.2k Write QPS"| PrimaryDB[("🗄️ Primary DB (64 vCPU)<br/>(PostgreSQL 14)")]
    PrimaryDB -->|"Sync HA Only<br/>(Same DC)"| StandbyDB[("🗄️ Local Standby DB<br/>(Same Fault Domain)")]

    style Users fill:#f3e5f5,stroke:#8e24aa,color:#4a148c
    style F5 fill:#fff3e0,stroke:#f57c00,color:#e65100
    style App fill:#e3f2fd,stroke:#1976d2,color:#0d47a1
    style PrimaryDB fill:#ffebee,stroke:#c62828,color:#b71c1c
```

- **Block Explanation:**
  - **Global Users & On-Prem F5 BIG-IP (`dc-us-east-1`):** Every user request—including static images, JavaScript bundles, bot traffic, and API calls—travels over the public internet directly to a hardware F5 load balancer pair in Ashburn, Virginia. Because there is no global CDN or edge WAF, static assets and volumetric bot spikes consume over 60% of the data center's ingress bandwidth.
  - **Monolith VMs (`x24`) & Local Redis:** Twenty-four bare-metal/VMware virtual machines run a monolithic B2B/B2C e-commerce and order management application (ASP.NET Core 6 / Java Spring Boot) behind NGINX proxies. User sessions are pinned to specific VMs via sticky sessions backed by local VM memory and a single on-premises Redis instance, which prevents horizontal elasticity.
  - **Primary PostgreSQL 14 & Local Standby:** All 12,000 read QPS (catalog, pricing, order status) and 2,200 write QPS (cart, checkout, ledger/payment) hit a single 64-vCPU, 256 GB RAM PostgreSQL instance backed by an 8 TB SAN (4 TB active dataset growing at 150 GB/month). Its synchronous standby sits in the exact same colocation facility, meaning a data center power outage or fiber cut takes both nodes offline simultaneously.
  - **On-Prem RabbitMQ:** Handles asynchronous background jobs such as email receipts, invoice PDF generation, and inventory synchronization, competing for local compute and database I/O during traffic peaks.

### Bottleneck Diagnosis & Constraints

| Dimension | Current Observation / Constraint | Impact |
| :--- | :--- | :--- |
| **Single Point of Regional Failure** | Primary and standby DBs share one colocation facility (`dc-us-east-1`). | A fiber cut, power event, or SAN failure causes 100% global downtime with an `RTO` measured in hours rather than minutes. |
| **Capacity Ceiling & Slow Provisioning** | Steady state is `3,500 RPS` (`85%` reads, `15%` writes), spiking to `18,000–25,000 RPS` during flash sales. Bare-metal procurement takes 4–8 weeks. | Flash-sale bursts saturate VM CPUs and exhaust PostgreSQL connection pools, triggering cascading `503` timeouts at checkout. |
| **Cross-Region Read Latency** | EU and APAC users hairpin TLS handshakes and catalog reads to US-East. | International shoppers experience `280–450 ms` RTT before the server even begins processing, missing the `p99 < 250 ms` global target. |
| **Edge Vulnerability & Bandwidth** | No CDN or edge WAF in front of the F5 BIG-IP pair. | Static assets and DDoS/scraper traffic waste 60%+ of origin bandwidth and expose the origin directly to attacks. |
| **SLA & Zero-Downtime Constraint** | Target `p99 < 250 ms` globally, `RPO <= 5 seconds`, `RTO <= 15 minutes`. | Migration must happen with zero planned downtime and without risking lost orders or payment double-writes. |

---

## 2. Keep vs. Augment vs. Extract (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Attempting a big-bang rewrite of the monolith while simultaneously changing cloud providers and database topologies is a recipe for an outage. Instead, I will apply a Strangler Fig and Hybrid Burst strategy: offload the highest-ROI edge and read workloads first, keep the core transactional write path stable behind an anti-corruption boundary, and migrate stateful writes last."*

| Component / Domain | Decision | Target Action | Why (ROI & Risk) |
| :--- | :--- | :--- | :--- |
| **Static Assets, TLS & DDoS/OWASP Filtering** | **EXTRACT (Edge)** | Offload immediately to **Cloud CDN + WAF** (e.g., Cloudflare or AWS CloudFront + WAF). | **Highest ROI, lowest risk.** Drops static asset latency from ~300 ms to ~25 ms globally, absorbs volumetric bot/DDoS floods, and frees 60–70% of origin ingress bandwidth within days. |
| **Session State & Auth Tokens** | **EXTRACT / REFACTOR** | Replace sticky in-memory sessions with stateless JWTs and regional distributed Redis / ElastiCache. | **Mandatory enabler.** You cannot route users across regions or burst to cloud auto-scaling pods if their shopping cart is trapped in a single on-prem VM's memory. |
| **Stateless Read-Heavy Workloads (Catalog, Search, Product Pages)** | **AUGMENT (Hybrid Burst)** | Deploy containerized stateless read services in **Cloud Region A (`us-east-1`)** and **Region B (`eu-west-1`)** backed by **Regional Read Replicas**. | **Massive capacity relief.** Absorbs 85% of total traffic and 5x–7x flash-sale bursts using elastic cloud auto-scaling without modifying core on-prem checkout logic. |
| **Core Write Monolith (Checkout, Ledger, Inventory)** | **KEEP (Short-Term) -> EXTRACT (Phased)** | Keep on-prem initially behind an **Anti-Corruption Layer (ACL) / API Gateway**; migrate to **Cloud Primary (`us-east-1`) + Active-Passive (`eu-west-1` / `us-west-2`)** in later phases. | **Risk containment.** Core transactional logic is tightly coupled to legacy stored procedures and compliance boundaries. Moving writes last avoids active-active write conflicts while still enabling DR failover. |
| **Background Jobs (PDFs, Notifications, Analytics)** | **EXTRACT** | Drain from on-prem RabbitMQ to cloud-managed queues and workers fed by CDC/Outbox events. | **Isolates noisy neighbors.** Decouples heavy PDF generation and notification retries from the primary transactional database. |

---

## 3. Target Design & Data Integration (~10 minutes)

> 💭 **Thinking Out Loud:**
> *"Our target architecture introduces an Anycast edge for global routing and caching, a private hybrid interconnect for the transition period, and regional read replicas that serve dual duty: cutting read latency for international users today and acting as a warm Active-Passive disaster recovery target tomorrow."*

### Target-State Architecture

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 14}}}%%
flowchart LR
    Users["🌍 Global Users"] --> Edge["🛡️ Cloud CDN + WAF<br/>(Anycast Geo-Routing)"]
    Edge -->|"Read Burst"| ComputeA["⚡ Region A Compute<br/>(EKS/AKS us-east-1)"]
    Edge -->|"EU/APAC Reads"| ComputeB["⚡ Region B Compute<br/>(Warm Standby + Reads)"]
    ComputeA -->|"Reads"| RepA[("🗄️ Region A<br/>Read Replica")]
    ComputeB -->|"Local Reads"| RepB[("🗄️ Region B<br/>DR / Read Replica")]
    ComputeA -->|"Writes / ACL<br/>(Direct Connect)"| OnPrem["🏛️ Legacy Write<br/>Monolith + DB"]
    OnPrem -.->|"Debezium CDC<br/>+ Outbox"| Kafka["📨 Cloud Kafka / MSK"]
    Kafka -->|"Async Sync"| RepA
    Kafka -->|"Async Sync"| RepB

    style Users fill:#f3e5f5,stroke:#8e24aa,color:#4a148c
    style Edge fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style ComputeA fill:#e3f2fd,stroke:#1976d2,color:#0d47a1
    style ComputeB fill:#e3f2fd,stroke:#1976d2,color:#0d47a1
    style OnPrem fill:#fff3e0,stroke:#f57c00,color:#e65100
```

- **Block Explanation:**
  - **Cloud CDN + WAF (Anycast Geo-Routing):** Terminates TLS at the network edge closest to the user, caches static assets and catalog responses (`> 85%` cache hit ratio target), blocks OWASP/DDoS attacks, and routes dynamic requests using latency-based Geo-Routing with active health checks.
  - **Region A (`us-east-1`) & Region B (`eu-west-1` / `us-west-2`) Compute:** Managed Kubernetes (EKS/AKS) clusters running stateless read APIs and background workers. During flash sales, Region A and Region B auto-scale elastically (**Hybrid Burst**). For writes, Region A acts as the **Active Primary** (once writes cut over to cloud), while Region B runs a Pilot Light / Warm Standby compute tier ready to scale on failover.
  - **Regional Read Replicas & Cloud Primary DB:** In the final state, Cloud Region A hosts the managed Primary PostgreSQL database (e.g., Aurora PostgreSQL), while Region B hosts a cross-region Read Replica. Region B serves local EU/APAC read traffic under `50 ms` and stays continuously replicated (`RPO <= 5 seconds`) to be promoted during an **Active-Passive Failover**.
  - **Hybrid Interconnect (Direct Connect / ExpressRoute):** During the transition, redundant private fiber links (with an IPsec VPN fallback) connect On-Premises `dc-us-east-1` to Cloud Region A, keeping cross-WAN latency deterministic (`10–40 ms`) for the Anti-Corruption Layer (ACL) and CDC streams.
  - **Debezium CDC + Transactional Outbox + Kafka:** Streams committed changes from the legacy PostgreSQL Write-Ahead Log (WAL) into cloud read models, caches, and background workers without adding synchronous overhead to the checkout path.

### Data Integration Strategy

Choosing how the on-premises database and cloud services share state is the most critical architectural boundary in a brownfield migration. **Never share a single database directly across on-premises and cloud microservices.**

| Pattern | Mechanism | Best Used For | Trade-Offs & Pitfalls |
| :--- | :--- | :--- | :--- |
| **Debezium CDC (WAL Streaming)** | Tails PostgreSQL WAL asynchronously and streams row-level changes to Kafka / MSK. | Replicating legacy catalog and inventory tables to cloud read replicas/caches **with zero changes to legacy monolith code**. | Zero application overhead, but consumers become coupled to legacy table schemas; requires a Schema Registry (Avro/Protobuf) to prevent schema drift breakage. |
| **Transactional Outbox** | Service writes domain state and an `outbox` row inside the **exact same ACID transaction**; Debezium tails only the `outbox` table. | Reliable event publishing for critical transitions (`OrderPlaced`, `PaymentCaptured`) without dual-write inconsistency. | Eliminates dual-write bugs and decouples internal DB schemas from external event contracts; requires periodic outbox table pruning to prevent bloat. |
| **ACL (Anti-Corruption Layer) API** | Synchronous REST/gRPC gateway translating between cloud contracts and legacy monolith endpoints. | Low-volume synchronous commands or bridging read-after-write workflows during Strangler Fig cutover. | Simplifies domain translation, but introduces cross-WAN latency (`+10–40 ms`) and runtime coupling; must be protected by circuit breakers. |

**Recommended Hybrid Choice:** Use **Debezium CDC + Transactional Outbox** for all asynchronous state replication to cloud read replicas, caches, and background workers, and reserve an **ACL API Gateway** strictly for synchronous Strangler Fig traffic routing during the phased cutover.

---

## 4. Zero-Downtime Migration & Rollout Plan (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Drawing the target architecture is only half the job. To move a live e-commerce platform generating 2,200 write QPS from on-prem to multi-region cloud with zero downtime, we must decouple traffic shifting from data cutover, validate parity silently with shadow traffic, and always keep a warm reverse-sync escape hatch."*

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    S1["1. Edge CDN + WAF<br/>& Stateless Auth"] --> S2["2. Expand Schema +<br/>Snapshot & CDC"]
    S2 --> S3["3. Shadow Reads &<br/>Parity Diffing"]
    S3 --> S4["4. Canary Cutover<br/>1% to 100%"]
    S4 --> S5["5. Write Cutover +<br/>Reverse CDC Soak"]
    S5 --> S6["6. Contract Legacy<br/>& Decommission"]

    style S1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style S2 fill:#e3f2fd,stroke:#1976d2,color:#0d47a1
    style S3 fill:#f3e5f5,stroke:#8e24aa,color:#4a148c
    style S4 fill:#fff3e0,stroke:#f57c00,color:#e65100
    style S5 fill:#ffebee,stroke:#c62828,color:#b71c1c
```

1. **Traffic Migration (Shadow + Canary):**
   - **Shadow Traffic (Dark Launch):** Configure the API Gateway / Envoy proxy to mirror 100% of incoming `GET` read requests to the new Cloud Region A and Region B read tiers, while returning only the on-premises response to the user. Run an asynchronous discrepancy logger to compare JSON payloads, HTTP status codes, and `p99` latencies—catching mapping bugs or replication lag with zero user impact.
   - **Canary Traffic (Progressive Cutover):** Once shadow discrepancy rates drop to zero, shift live read traffic incrementally using weighted Geo-Routing rules: `1% -> 5% -> 25% -> 50% -> 100%`. Gate every step on automated SLO checks: `5xx` error rate `< 0.1%`, `p99` latency within 10% of baseline, and database CPU `< 70%`.

2. **Concrete 4-Step Data Migration (Write DB Cutover):**
   - **Step 1 — Expand & Schema Prep (Additive Only):** Apply non-blocking additive DDL (`ADD COLUMN ... NULL`, `CREATE INDEX CONCURRENTLY`) on the on-prem PostgreSQL database to add any required `outbox` or audit columns. Provision the Cloud Primary DB in Region A (`us-east-1`) and Regional Read Replicas in Region B (`eu-west-1`).
   - **Step 2 — Initial Snapshot + Continuous CDC Catch-Up:** Take a consistent logical snapshot (via `pg_dump` / AWS DMS / Debezium initial snapshot) to seed Cloud DB Region A, while Debezium CDC buffers and replays ongoing WAL changes until replication lag stabilizes below `1 second`.
   - **Step 3 — Dual-Read Validation & Write Cutover:** Verify row counts and checksums via shadow reads. During a low-traffic window, briefly pause writes for `2–5 seconds` (via API Gateway request queuing and connection draining), wait for the Debezium WAL offset to hit `0` lag, flip the primary write endpoint to Cloud DB Region A, and immediately **invert CDC** (Cloud Region A -> On-Premises) as a warm rollback safety net.
   - **Step 4 — Contract (Cleanup):** After a 48–72 hour soak period with zero anomalies, disable reverse CDC, remove ACL shims and dual-read toggles from application code, and drop deprecated legacy columns or tables.

3. **Backward Compatibility (Expand & Contract):**
   - During the migration window, both the legacy monolith and cloud services read from and write to overlapping schemas. Under **Expand & Contract**, we never rename or drop columns in place. New fields are added as nullable (**Expand**), code is deployed to populate both old and new representations, consumers migrate to the new fields, and old columns are removed only after all legacy readers are retired (**Contract**).

---

## 5. Rollback, Blast Radius & Observability (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"If latency spikes or errors cross our SLO threshold at the 25% canary mark—or even 12 hours after the write cutover—we need a deterministic rollback button that doesn't lose a single customer order."*

- **Instant Rollback:**
  - **Compute / Traffic Rollback (`< 60 seconds`):** Revert weighted Geo-Routing rules at the Cloud CDN / API Gateway back to `100%` on-premises origin. Because the CDN terminates user connections at the edge, traffic shifts immediately without waiting for client DNS caches to expire.
  - **Data Rollback (Post-Cutover):** Because **reverse CDC** continuously streams writes from Cloud DB Region A back to the on-premises PostgreSQL instance during the 48–72 hour soak window, rolling the write endpoint back to on-premises preserves all post-cutover transactions.

- **Blast Radius Control (Circuit Breakers & Bulkheads):**
  - **Circuit Breakers:** Wrap every cross-WAN call (Cloud -> On-Prem ACL API) and cross-region call in circuit breakers configured to trip at a `50%` error rate or `> 500 ms` timeout over a 10-second window. When tripped, read endpoints fail fast and serve `stale-while-revalidate` cached catalog responses instead of exhausting worker threads.
  - **Bulkheads:** Isolate thread pools and database connection pools by workload criticality: separate the `Checkout/Write Pool` (high priority, dedicated connections) from the `Catalog/Search Pool` and `Analytics/Batch Pool`. Place **PgBouncer / RDS Proxy** in front of regional databases to cap maximum connections and absorb reconnect storms during failovers.
  - **Load Shedding & Jittered Retries:** Enforce edge rate limiting at the WAF/API Gateway and require exponential backoff with full jitter on all internal retries to prevent retry storms.

- **Observability (Golden Signals Comparison):**
  Deploy unified OpenTelemetry distributed tracing and side-by-side dashboards comparing Legacy vs. Cloud across Google's Four Golden Signals:
  1. **Latency:** Compare `p50`, `p95`, and `p99` end-to-end response times, Direct Connect cross-WAN RTT, and regional DB query execution times.
  2. **Traffic:** Track RPS per region, CDN cache hit ratio (`> 85%` target), and Kubernetes pod auto-scaling counts during bursts.
  3. **Errors:** Monitor `5xx` rates, circuit-breaker open events, CDC dead-letter queue (DLQ) depth, and shadow-read payload mismatch rates.
  4. **Saturation:** Alert on DB connection pool utilization (`> 75%`), CPU/IOPS, Direct Connect bandwidth saturation, and **Cross-Region Replication Lag** (page on-call if lag exceeds `2 seconds`).

---

## 6. Failure Modes & Graceful Degradation

| Failure Scenario | Impact on Legacy & New Path | Mitigation / Rollback |
| :--- | :--- | :--- |
| **Split-Brain During Active-Passive Failover** | A network partition isolates Region A; Region B is promoted to Primary while lingering workers still write to Region A, causing divergent order/ledger state. | Enforce strict **fencing** (revoke Region A DB writer credentials and update security group rules, or use consensus-backed leader leases) *before* promoting Region B. |
| **DNS TTL Caching & Stale Client Routing** | Relying purely on DNS failover with high TTLs (`300s–3600s`) or thick clients that ignore TTLs sends traffic to a dead region. | Lower DNS TTLs to `30s–60s` weeks before cutover, and terminate all user traffic at an **Anycast Edge Proxy / Global Load Balancer** that reroutes traffic instantly behind the scenes. |
| **Thundering Herd & Cold Cache Collapse** | Traffic shifts abruptly to Passive Region B where Redis/app caches are cold; thousands of pods miss cache simultaneously and overwhelm the newly promoted Primary DB. | Pre-warm standby caches (or replicate cache keys/invalidations), queue connections through **PgBouncer / RDS Proxy**, and enable edge rate limiting + circuit breakers. |
| **Direct Connect Flap During Hybrid Burst** | Cross-WAN link drops or jitters between Cloud Region A and On-Premises, causing cloud pods calling the ACL API to hang and fail health checks. | Isolate hybrid calls in dedicated bulkheads with strict timeouts and circuit breakers; keep cloud read traffic healthy on **local Read Replicas** while write endpoints shed load gracefully with `503 Retry-After`. |

---

## 7. Common Follow-Up Curveballs ("What If?" Q&A)

1. **What if a user updates their shipping address or places an order (write in Region A), then immediately refreshes their order page (read routed to Region B's read replica) and sees stale data?**
   - *Answer:* We solve this with **Read-Your-Own-Writes consistency**. After any mutating request in Region A, the API returns a monotonic Log Sequence Number (LSN) or version token in a short-lived session cookie or response header. When Region B receives the subsequent `GET`, it checks whether its local Read Replica has replayed up to that LSN. If the replica is behind (or within a short `2–5 second` post-write window), the gateway routes that specific user's read directly to Primary Region A.

2. **What if the Direct Connect link between On-Premises and Cloud flaps during a flash-sale Hybrid Burst?**
   - *Answer:* Because we separated reads from writes using bulkheads and regional read replicas, 85% of traffic (catalog, search, product pages) continues running uninterrupted in the cloud. For the 15% write path that still depends on the on-prem monolith via the ACL API, circuit breakers trip within seconds to prevent thread-pool exhaustion on cloud pods, returning a graceful `503 Retry-After` or queuing non-blocking order intents until the redundant IPsec VPN backup or Direct Connect link stabilizes.

3. **What if an unannounced `ALTER TABLE` on-premises breaks the Debezium CDC pipeline at 2 AM?**
   - *Answer:* Prevention comes first: enforce **Expand & Contract** alongside a **Schema Registry** compatibility check in CI/CD so breaking DDL cannot ship, and use the **Transactional Outbox** pattern so Debezium only tails a stable `outbox` table contract rather than internal domain tables. For recovery, update the consumer/schema mapping, replay events from the last committed Kafka offset or PostgreSQL WAL LSN, and rely on **idempotent consumers** (deduplicating via event ID) so replayed messages never create duplicate side effects.

> [!TIP]
> **Senior Signals vs. Red Flags**
> - **✅ Senior Signal:** Treating migration as an incremental **Strangler Fig** (Edge CDN first, stateless reads second, stateful writes last), quantifying `RPO/RTO` and replication lag, and designing **reverse CDC**, **fencing against split-brain**, and **read-your-writes** consistency.
> - **❌ Red Flag:** Proposing a **"big-bang" weekend cutover**, rewriting the monolith into 30 microservices simultaneously, assuming **Active-Active multi-region** writes are trivial without distributed consensus, or relying solely on raw DNS failover without considering cold caches and thundering herds.
