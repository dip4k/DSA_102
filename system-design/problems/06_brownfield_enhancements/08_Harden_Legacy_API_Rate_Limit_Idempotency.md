# 🔧 Brownfield Enhancement Practice Worksheet: Harden an Unprotected Legacy API with Rate Limiting & Idempotency

> **Category:** Brownfield Enhancements | **Difficulty:** Medium | **Timebox:** 45 Minutes
> **Primary Patterns:** API Gateway, Token Bucket Rate Limiting, Idempotency-Key, Expand & Contract

---

## 1. Audit & Bottlenecks (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Before proposing any new infrastructure, I want to understand how requests flow through the legacy monolith today, pinpoint why traffic spikes are causing cascading outages and double charges, and confirm our zero-downtime constraints."*

### Current-State Architecture

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Client["📱 Clients & Webhooks<br/>(1.5k - 10k QPS)"] --> LB["⚖️ L4/L7 Load Balancer<br/>(ALB / NGINX)"]
    LB --> Pods["🏛️ Legacy Monolith<br/>(6-8 Pods, Local Dict Limiter)"]
    Pods --> DB[("🗄️ Primary PostgreSQL<br/>(db.r6g.2xlarge, 500 Conns)")]
    DB -.->|"Async Replication"| Replica[("🗄️ Read Replica")]
    Pods -->|"Sync HTTP (5s Timeout)"| PSP["💳 Downstream Payment /<br/>Fulfillment APIs"]

    style Pods fill:#fff3e0,stroke:#e65100,color:#bf360c
    style DB fill:#ffebee,stroke:#c62828,color:#b71c1c
```

Today, mobile SDKs, B2B enterprise batch syncs, and external webhook callers drive a steady baseline of 1,500 QPS—roughly 80% reads and 20% mutating `POST /v1/charges` and `POST /v1/orders` requests—before bursting up to 6,000–10,000 QPS during flash sales or reconnect storms. An L4/L7 load balancer (ALB or NGINX) forwards that incoming HTTP traffic round-robin across 6–8 monolith pods without tenant-level quota enforcement or retry-storm shedding.

Inside each pod, the legacy monolith runs core billing and order logic alongside a flawed in-memory dictionary rate limiter. Because that limiter is set to 100 req/sec per pod with no shared state, effective throughput silently inflates to 800 req/sec across 8 pods and still lets fixed-window boundary double-spikes slip through. Worse, the monolith has no `Idempotency-Key` support and holds a synchronous worker thread open for up to 5 seconds while waiting on downstream payment and fulfillment APIs. All of those requests converge on a single primary PostgreSQL instance (`db.r6g.2xlarge`, 64 GB RAM, 500 max connections) paired with an async read replica. Earlier attempts to track rate-limit quotas directly in Postgres (`UPDATE users SET tokens = tokens - 1`) only worsened the problem by triggering severe row-level lock contention and exhausting the connection pool.

### Bottleneck Diagnosis & Constraints

| Dimension | Current Observation / Constraint | Impact |
| :--- | :--- | :--- |
| **Retry Storms & Pool Exhaustion** | Slow downstream payment calls trigger 5-second timeouts; client SDKs auto-retry aggressively, piling requests onto the monolith's shared thread pool. | Exhausts the 500-connection PostgreSQL pool and takes down unrelated `GET` endpoints (wide blast radius). |
| **Lost-Response Duplicate Mutations** | Server commits a charge or order and prepares `200 OK`, but the network drops before the client receives it; the client retries and executes the mutation again. | Users are double-charged and duplicate orders are created because `POST` endpoints lack `Idempotency-Key` state tracking. |
| **Broken Local Rate Limiter** | Each pod tracks a fixed-window counter in local RAM; no shared state across the 8 pods and no Lua atomicity. | Effective limit drifts with pod count (`N * 100 req/s`), allows 2x boundary bursts, and still lets abusive spikes reach application threads. |
| **Downtime & Stack Constraint** | Zero-downtime migration required on a revenue-critical billing API; cannot afford a 6–12 month monolith rewrite. | Must introduce edge protection and transactional idempotency incrementally without breaking existing legacy clients during rollout. |

---

## 2. Keep vs. Augment vs. Extract (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Rewriting the billing and order domain from scratch while live revenue flows through it is an unacceptable risk. Let's explicitly decide what stays untouched in the monolith, what we wrap with an idempotency guard, and what we extract to the edge."*

| Component / Domain | Decision | Why (ROI & Risk) |
| :--- | :--- | :--- |
| **Core Monolith Business Logic & Ledger Tables** | **KEEP** | Rewriting battle-tested billing and order accounting carries massive regression risk and 6–12 months of opportunity cost. The domain math works; the perimeter and concurrency guards are what is missing. |
| **Edge Routing, AuthN & Distributed Rate Limiting** | **EXTRACT** (API Gateway + Redis Cluster) | Highest ROI, lowest risk. Offloading abusive and bursty traffic at an Envoy or Kong gateway *before* it reaches monolith threads protects the 500-connection Postgres pool. Shared Redis state with atomic Lua scripts (`EVALSHA`) eliminates the N-pod multiplier and fixed-window boundary spikes. |
| **Idempotency State Machine & Request Guard** | **AUGMENT** (Redis Fast-Path Lock + Postgres Durable Table) | Medium-high ROI. Keeping durable `idempotency_keys` in the *same* Postgres instance as the business mutation grants single-transaction ACID atomicity (the Stripe / Brandur Leach pattern) without distributed two-phase commit, while Redis absorbs sub-millisecond concurrent duplicate hits. |
| **Downstream Webhook / Side-Effect Dispatch** | **AUGMENT** (Transactional Outbox + Debezium CDC) | Decouples slow third-party HTTP calls from the synchronous request path, shrinking monolith thread-hold time and preventing retry storms from cascading into DB pool exhaustion. |

---

## 3. Target Design & Data Integration (~10 minutes)

> 💭 **Thinking Out Loud:**
> *"Now let's design the minimal invasive delta: an API Gateway running a Redis Lua Token Bucket at the edge, paired with a two-tier Idempotency Guard that uses Redis for fast in-flight locking and PostgreSQL for durable ACID checkpoints."*

### Target-State Architecture

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 14}}}%%
flowchart LR
    Client["📱 Clients & Webhooks"] --> GW["🛡️ API Gateway<br/>(Envoy / Kong + ACL)"]
    GW -->|"EVALSHA Token Bucket"| Redis[("⚡ Redis Cluster<br/>(Rate Limit + Idem Lock)")]
    GW -->|"Allowed & Validated"| Mono["🏛️ Legacy Monolith<br/>(Idempotency Middleware)"]
    Mono -->|"Single ACID Tx"| DB[("🗄️ Primary PostgreSQL<br/>(Ledger + idempotency_keys + outbox)")]
    DB -.->|"WAL Tailing (Debezium)"| Kafka["📨 Kafka"]
    Kafka --> Relay["⚙️ Async Side-Effect<br/>Workers"]

    style GW fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Redis fill:#fff8e1,stroke:#f57f17,color:#e65100
    style DB fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

In the target design, an **API Gateway (Envoy or Kong)** sits in front of the monolith as a Strangler Fig facade. It enforces connection bulkheads, circuit breakers, and distributed rate limiting at the edge, immediately shedding excess traffic with `429 Too Many Requests` and a `Retry-After` header before it can touch monolith threads. Where legacy endpoints expose inconsistent schemas, an Anti-Corruption Layer (ACL) at the gateway normalizes incoming payloads and computes canonical `request_payload_hash` values before forwarding.

Behind the gateway, a **Redis Cluster** serves two distinct roles. First, it powers the **Token Bucket rate limiter** by running a pre-loaded Lua script (`EVALSHA`) keyed by `rate_limit:{tenant_id}:{route}`. Because the script reads Redis `TIME` as its single monotonic clock, clock drift across gateway pods can never corrupt refill math. Second, Redis acts as the **Tier-1 idempotency fast-path**, claiming an in-flight lock with `SET idem:{tenant}:{key} lock_val NX PX 10000` to catch concurrent duplicate hits in roughly 1–2 ms and caching completed responses for 24 hours.

Once a request clears the gateway, **Idempotency Middleware** inside the legacy monolith wraps every mutating `POST` handler with a strict durable state machine (`processing` -> `completed` | `failed`). Both the `idempotency_keys` record (`idempotency_key`, `request_payload_hash`, `status`, `recovery_point`, `response_status_code`, and `response_body` as `JSONB`) and the `outbox` event are committed inside the exact same local ACID transaction as the business mutation in **Primary PostgreSQL**. Finally, **Debezium CDC** tails the Postgres Write-Ahead Log (WAL) on the `outbox` table and streams events to Kafka so async workers can dispatch downstream payment notifications and webhooks in under 100 ms, keeping monolith request threads short-lived.

To visualize how the middleware prevents race conditions and accidental key reuse, the core guard runs in four concise steps:

```text
1. Look up key (Redis fast-path, else Postgres): if found and stored_hash != req_hash -> return 422 (payload mismatch).
2. If status == 'processing' -> return 409 Conflict / 425 Too Early with Retry-After (in-flight duplicate).
3. If status == 'completed'  -> replay cached response_status_code + response_body (no re-execution).
4. Else insert status='processing' (recovery_point), run mutation in one ACID tx, and mark 'completed' | 'failed'.
```

### Data Integration Strategy

We pair an **Anti-Corruption Layer (ACL) at the Edge** with a **Transactional Outbox + Debezium CDC** inside the monolith:

| Pattern | How It Applies Here | Trade-Offs & Verdict |
| :--- | :--- | :--- |
| **Anti-Corruption Layer (ACL) API** | Wraps legacy monolith endpoints at the gateway to enforce `Idempotency-Key` headers and compute canonical SHA-256 payload hashes before forwarding. | **Use at the Gateway** when legacy clients or inconsistent schemas cannot be refactored immediately. Adds ~2–5 ms hop latency. |
| **Transactional Outbox** | Monolith commits the business mutation, `idempotency_keys` recovery point, and `outbox` event in **one local ACID transaction**. | **Gold Standard for Idempotency & Side Effects.** Eliminates dual-write anomalies between DB commit and external webhooks with minimal, localized code edits. |
| **Debezium CDC (WAL Tailing)** | Reads PostgreSQL WAL to stream `outbox` events to Kafka. | **Use strictly as the Outbox Relay** (never stream raw internal legacy tables as public contracts, which leaks internal schema names). |

---

## 4. Zero-Downtime Migration & Rollout Plan (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Turning on strict rate limits and mandatory idempotency headers in one shot would break legitimate enterprise clients and cause false-positive 429s. Let's combine Shadow/Canary traffic rollout with a 4-step Expand & Contract database migration."*

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    S1["1. Expand Schema<br/>(Partitioned Table + NULL Col)"] --> S2["2. Shadow Mode<br/>(Audit 429s & Hash Stability)"]
    S2 --> S3["3. Dual-Write & Canary<br/>(QA -> 1% -> 50% -> 100%)"]
    S3 --> S4["4. Enforce Constraints<br/>(NOT VALID -> VALIDATE)"]
    S4 --> S5["5. Contract Legacy<br/>(Remove Pod Dict Limiter)"]

    style S1 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style S2 fill:#fff8e1,stroke:#f57f17,color:#e65100
    style S3 fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style S4 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style S5 fill:#eceff1,stroke:#455a64,color:#263238
```

### 1. Traffic Migration (Strangler Fig + Shadow + Canary)

Start with a pure facade cutover that introduces zero behavioral change: place Envoy or Kong in front of the existing ALB and monolith and route 100% of traffic through unchanged. Once routing is stable, shift into shadow mode (dark launch). During this phase, the Redis Lua Token Bucket records `would_throttle=true` metrics without returning `429` responses so you can tune `capacity` and `refill_rate` per tenant tier against real bursts. At the same time, asynchronously mirror a sample of mutating `POST` requests to the Idempotency ACL and middleware (discarding shadow responses) to verify canonical `request_payload_hash` stability—for instance, ensuring harmless JSON key reordering never alters the digest—and to measure Redis and Postgres latency overhead.

After shadow audits come back clean, roll out active enforcement progressively via canary stages: **Internal QA -> 1% Free Tier -> 5% -> 20% -> 50% -> 100% Enterprise Tiers**. At each promotion gate, verify throttle ratios and `422` payload-mismatch rates before widening traffic exposure.

### 2. Concrete 4-Step Data Migration (Expand & Contract)
1. **Step 1 — Expand:**
   - Create the `idempotency_keys` table, **native time-partitioned by day or week** so expired keys can be dropped cleanly without `DELETE` vacuum bloat.
   - Add a nullable `idempotency_key_id` column to the legacy `transactions` / `orders` table (`ALTER TABLE transactions ADD COLUMN idempotency_key_id UUID NULL` is metadata-only and instant in Postgres).
   - Build unique indexes using `CREATE UNIQUE INDEX CONCURRENTLY` so live writes are never blocked.
2. **Step 2 — Dual-Write & Idempotent Backfill:**
   - Deploy the monolith middleware update: new mutating requests write to `idempotency_keys` and populate `transactions.idempotency_key_id` in the same ACID transaction. Legacy clients omitting the header receive a server-assigned synthetic key or bypass cleanly during the grace period.
   - If any in-flight or historical records require backfill, run throttled batch workers using `INSERT ... ON CONFLICT DO NOTHING` and `IS DISTINCT FROM` so crashed workers can resume safely.
3. **Step 3 — Switch Reads & Enforce:**
   - Once 100% of traffic flows through the idempotency middleware and the 24-hour key TTL window has elapsed, make `Idempotency-Key` mandatory on mutating endpoints.
   - Enforce relational integrity without table locks using `ALTER TABLE ... ADD CONSTRAINT ... NOT VALID` followed by `VALIDATE CONSTRAINT`.
4. **Step 4 — Contract:**
   - After 7+ days of clean production metrics, delete the deprecated per-pod in-memory rate-limiting code from the monolith and drop any temporary migration columns or triggers.

---

## 5. Rollback, Blast Radius & Observability (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"If a top enterprise tenant starts getting false-positive 429s or 422s during the 20% canary, we need a sub-5-second off-switch and strict bulkheads so one bad endpoint cannot sink the entire API."*

### Instant Rollback

Rollback decisions should be driven by crisp automated triggers: a gateway `5xx` delta exceeding +0.5%, p99 latency climbing more than +50 ms above baseline, or sudden false-positive `429` or `422` spikes hitting top tenants. When any trigger fires, flipping a dynamic Gateway route or feature flag reverts rate-limit enforcement back to `shadow_only` or bypasses the ACL middleware in **under 5 seconds** with zero monolith redeployment. Because the PostgreSQL schema remains in an expanded, backward-compatible state throughout the rollout, no database rollback is needed.

### Blast Radius Control & Split Failure Policy

To keep one noisy endpoint from starving checkout, configure separate Envoy upstream clusters and connection bulkheads so critical and non-critical paths never share a pool. For example, `POST /v1/charges` can hold a dedicated 60% thread and DB budget while `GET /v1/reports` is capped at 15%. Pair those bulkheads with Envoy circuit breakers (`max_connections`, `max_pending_requests`, and `max_retries`) using jittered exponential backoff and a strict retry budget (<= 10% of total traffic) so slow upstreams trip open fast instead of amplifying load.

If Redis suffers an outage, treat rate limiting and idempotency very differently. Think of a busy hotel during a storm: if the **front-desk guest-limit clipboard** (Redis rate limiting) disappears, you do not lock paying guests outside in the rain—you let them inside under a polite, coarse **soft lobby guard** (fail-open with a local emergency cap and a critical page). By contrast, if the **quick-reference index card** for room charges (Redis idempotency lock) disappears, you never guess whether a guest already paid—you walk straight to the **durable vault ledger** (PostgreSQL `INSERT ... ON CONFLICT` / `SELECT ... FOR UPDATE`). That fallback costs ~15–30 ms per mutation, yet guarantees no guest is ever double-charged.

### Observability (Golden Signals)

| Signal | Key Metrics to Watch | Target / Healthy Guardrail |
| :--- | :--- | :--- |
| **Latency** | Gateway hop overhead (p50/p99), Redis Lua `EVALSHA` p99, and Postgres idempotency lock wait time. | Redis `EVALSHA` p99 < 2 ms; no sustained lock-wait creep. |
| **Traffic** | Allowed QPS vs. throttled `429` QPS per tenant tier, plus idempotency replay hit rate vs. new execution rate. | Steady replay hits during client retries; expected tier throttling. |
| **Errors** | `409 Conflict` (concurrent double-clicks), `422` (payload hash mismatch), `5xx` upstream timeouts, and Redis fail-open count. | Near-zero `422` spikes after shadow tuning; `5xx` delta <= +0.5%. |
| **Saturation** | Postgres connection pool utilization, Redis CPU and memory fragmentation, and Envoy pending request queue depth. | Keep Postgres pool utilization < 70% under peak bursts. |

---

## 6. Failure Modes & Graceful Degradation

| Failure Scenario | Impact on Legacy & New Path | Mitigation / Rollback |
| :--- | :--- | :--- |
| **Stuck `processing` Keys on Mid-Flight Crash** | A worker acquires the Redis lock, inserts `status = 'processing'` in Postgres, calls the payment provider, and OOM-kills before committing `completed`. Subsequent client retries get stuck receiving `409 Conflict`. | Use a bounded Redis lock TTL (`PX 10000`), persist Brandur **Recovery Points** (`charge_created`) in Postgres, and run a background reaper worker that resumes or marks stale `processing` keys `failed` after 30 seconds. |
| **Idempotency Table Bloat & Autovacuum Freeze** | Storing full `JSONB` response bodies at thousands of QPS balloons Postgres storage, slows B-tree index scans, and triggers aggressive autovacuum CPU spikes. | Native daily/weekly table partitioning on `idempotency_keys` so partitions older than 48–72 hours are removed instantly via `DROP TABLE` instead of expensive `DELETE` sweeps; optionally offload large payloads to Redis/S3 with a pointer. |
| **Hot-Key Contention in Redis Cluster** | A single massive enterprise tenant or webhook storm hammers one Redis shard for `rate_limit:{tenant_id}`, saturating a single Redis CPU core and spiking gateway p99 latency. | Implement **Leased / Batched Tokens**: gateway pods lease a local batch (e.g., 50 tokens every 100 ms) from Redis, cutting Redis QPS by 5x+ while keeping enforcement accurate enough for burst protection. |
| **Complete Redis Cluster Outage** | Gateway cannot execute `EVALSHA` or acquire `SET NX` fast-path locks; naive fail-closed breaks all traffic, while naive fail-open risks double charges. | Split the policy: **Fail-Open** (with a coarse local emergency cap) for *Rate Limiting*, and **Fall Back to PostgreSQL** (`INSERT ON CONFLICT` / row lock) for *Idempotency* so zero double-charges occur. |

---

## 7. Common Follow-Up Curveballs ("What If?" Q&A)

1. **What if Redis goes down completely during peak traffic — do you fail-open or fail-closed?**
   - *Answer:* You must differentiate the two subsystems because they protect different invariants. **Fail-Open** (with a coarse local emergency cap per gateway pod) for *Rate Limiting* so an infrastructure blip in Redis does not take down the entire revenue API. For *Idempotency*, **Fall Back to PostgreSQL** (`INSERT ... ON CONFLICT` and `SELECT ... FOR UPDATE`): it adds ~15–30 ms of latency, but prevents double-charging customers. If Postgres is also saturated, fail-closed (`503 Service Unavailable`) on mutations rather than risking corrupted financial state.
2. **What if a client retries a `POST` with the exact same `Idempotency-Key` 50 ms later while the first request is still running?**
   - *Answer:* The Tier-1 Redis `SET NX` lock (and Tier-2 Postgres `INSERT ON CONFLICT` row lock) catches the race immediately. Never allow both requests to execute in parallel. Return `409 Conflict` or `425 Too Early` with a `Retry-After` header (or perform a tightly bounded short-poll wait) so the client retries cleanly and receives the cached response once the first request commits.
3. **What if a buggy client accidentally reuses an old `Idempotency-Key` for a brand-new payment amount?**
   - *Answer:* Canonicalize the incoming request (HTTP method + path + normalized JSON body) into a SHA-256 `request_payload_hash` and store it alongside the `idempotency_key`. On every key hit, compare the incoming hash against the stored hash; if they differ, reject the request immediately with `400 Bad Request` or `422 Unprocessable Entity` instead of silently replaying the wrong transaction.

> [!TIP]
> **Senior Signals vs. Red Flags**
> - **✅ Senior Signal:** Treating idempotency as a durable state machine (`processing` -> `completed` -> `failed`) with atomic recovery points in Postgres + Redis fast-path locking; using Redis Lua (`EVALSHA`) + Redis `TIME` for atomic token buckets; separating Rate Limit fail-open from Idempotency correctness; and rolling out via Shadow -> Canary -> Expand & Contract with time-partitioned table drops.
> - **❌ Red Flag:** Proposing a "big-bang monolith rewrite" from scratch, storing rate-limit counters in PostgreSQL (`UPDATE ... SET count = count + 1`), relying *only* on volatile Redis for financial idempotency, or forgetting `409` in-flight concurrency and payload-hash validation.
