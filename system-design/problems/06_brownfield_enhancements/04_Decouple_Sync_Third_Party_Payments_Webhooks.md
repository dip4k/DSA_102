# 🔧 Brownfield Enhancement Practice Worksheet: Decoupling Slow Third-Party Payments & Heavy Reports from a Live Monolith

> **Category:** Brownfield Enhancements | **Difficulty:** Medium | **Timebox:** 45 Minutes
> **Primary Patterns:** Bulkheads, Transactional Outbox, SQS/Kafka, Circuit Breakers

---

## 1. Audit & Bottlenecks (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Before proposing any new services or queues, I want to map out how the live monolith handles traffic today, pinpoint why a slow payment gateway or a heavy CSV export is taking down unrelated catalog reads, and lock in our zero-downtime constraints."*

### Current-State Architecture

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Client["📱 Client / Merchant"] --> LB["⚖️ L7 Load Balancer"]
    LB -->|"2,500 QPS Total"| Mono["🏛️ Legacy Monolith (12 Pods)"]
    Mono -->|"Sync 250ms - 30s"| PSP["💳 3rd-Party PSP Gateway"]
    Mono -->|"500 Conns (PgBouncer)"| PrimaryDB[("🗄️ Primary OLTP DB")]
    PrimaryDB -.->|"Underutilized"| Replica[("📖 Read Replica")]
```

- **Block Explanation:**
  - **Client / Merchant & L7 Load Balancer (ALB / NGINX / Envoy):** Sends `2,500 QPS` at peak into the monolith. Roughly `90%` is fast catalog, browse, and profile reads; `8%` is cart and checkout writes (`~120 TPS` peak checkout calls); and `2%` is merchant or finance admin operations.
  - **Legacy Monolith (12x 4-vCPU / 16 GB RAM pods):** Runs everything in a single process—catalog reads, order creation, synchronous third-party payment calls (Stripe, Adyen, or a legacy bank gateway), and synchronous CSV/PDF report generation.
  - **3rd-Party PSP Gateway:** Normally responds in `p50 = 250ms` and `p99 = 1.8s`, but experiences brownout spikes of `15s–30s`. Because the monolith calls it synchronously on the incoming HTTP request thread, every slow PSP response pins a web worker thread and any open database transaction.
  - **Primary OLTP DB (PostgreSQL 15, `db.r6g.4xlarge`, 16 vCPU, 128 GB RAM, max `500` PgBouncer connections) & Read Replica:** Serves all OLTP reads and writes *plus* `5–15` concurrent merchant/finance report queries that scan `5M–20M` rows across `orders`, `payments`, and `ledger_entries` (`45s–12m` per query). Meanwhile, the existing Read Replica sits largely underutilized.

### Bottleneck Diagnosis & Constraints

| Dimension | Current Observation / Constraint | Impact |
| :--- | :--- | :--- |
| **Primary Bottleneck 1 (Payments)** | Synchronous PSP calls (`250ms -> 30s`) hold web worker threads and open DB transactions/connections. | Within `60–120` seconds of a PSP slowdown, all `500` DB connections and web threads saturate. Unrelated `GET /catalog` and `GET /profile` traffic (`90%` of QPS) fails with `503 Service Unavailable`. |
| **Primary Bottleneck 2 (Heavy Reports)** | `5–15` concurrent multi-table report queries run on the Primary OLTP DB and buffer `200MB–1.5GB` in monolith heap. | Primary DB CPU spikes above `95%`, evicting the buffer cache and pushing checkout `p99` write latency from `80ms` to `4s+`. App heap pressure triggers GC pauses and Kubernetes `OOMKilled` pod restarts, killing in-flight checkouts. |
| **Secondary Risk (Data Integrity)** | Naive retries on `30s` gateway timeouts without idempotency keys, plus crashes mid-flight. | Causes **double charges** on customer cards or leaves orphan `PENDING` orders stuck in the database. |
| **Downtime Constraint** | Zero-downtime migration required across live `2,500 QPS` traffic. | No maintenance windows, no table-locking DDL, and instant rollback capability must be preserved throughout cutover. |
| **Stack / Team Constraint** | Existing PostgreSQL 15 + Kubernetes pods; pragmatic evolution over Big Bang rewrite. | Keep `90%` of healthy monolith modules untouched and isolate only the high-risk external I/O and heavy analytical workloads. |

---

## 2. Keep vs. Augment vs. Extract (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Extracting catalog, auth, and cart into microservices would add network hops and distributed transaction complexity while solving zero reliability problems. Let's keep the healthy core intact, augment checkout ingress with an atomic outbox, and extract only the two noisy neighbors: third-party payments and heavy reporting."*

| Component / Domain | Decision | Why (ROI & Risk) |
| :--- | :--- | :--- |
| **Core Monolith (Catalog, Auth, Cart, Order State Machine)** | **KEEP** | High cohesion and sub-100ms latency whenever threads and DB connections aren't starved. Keeping this core avoids the "Big Bang" rewrite trap and preserves local ACID transactions for `90%+` of traffic. |
| **Checkout API Ingress & Order Intent Creation** | **AUGMENT** | Keep order validation and `PENDING` order creation inside the monolith's local ACID transaction, but **augment** the endpoint to write a **Transactional Outbox** event in the same commit and return `202 Accepted` (with fast status polling/SSE) instead of blocking on the PSP. |
| **Third-Party Payment Execution & Webhooks** | **EXTRACT** | **Highest ROI extraction.** Isolates `250ms–30s` external network latency, retry state machines, idempotency keys, PCI-DSS scope, and multi-acquirer failover into a dedicated **Payment Service** behind **Kafka / SQS** with **Bulkheads + Circuit Breakers**. |
| **Heavy Analytical & Financial Reporting** | **EXTRACT** | **High ROI / Low Risk extraction.** Reporting is read-only and stateless relative to OLTP writes. Moving it to an async **Report Service** reading from a **dedicated Read Replica** and streaming to **S3 (Presigned URLs)** eliminates monolith OOMs and primary DB CPU starvation with zero distributed-transaction risk. |

---

## 3. Target Design & Data Integration (~10 minutes)

> 💭 **Thinking Out Loud:**
> *"Now let's design the minimal invasive delta. The monolith still owns `orders` and commits an outbox row in the same database transaction—no dual-writes. From there, Debezium tails the WAL into Kafka or SQS, and our extracted Payment and Report services operate in completely isolated failure domains."*

### Target-State Architecture

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 14}}}%%
flowchart LR
    Client["📱 Client / Merchant"] --> GW["🛡️ API Gateway (Strangler Fig)"]
    GW -->|"Core + Checkout"| Mono["🏛️ Monolith (Core + Outbox)"]
    GW -->|"Webhooks / Pay Status"| PaySvc["💳 Payment Service (Bulkhead + CB)"]
    GW -->|"Report Status / Link"| RepSvc["📊 Report Service"]

    Mono -->|"ACID Tx: Order + Outbox"| PrimaryDB[("🗄️ Primary OLTP DB")]
    PrimaryDB -->|"WAL"| Broker["📨 Debezium CDC + Kafka / SQS"]
    Broker --> PaySvc
    Broker --> RepSvc

    PaySvc -->|"Timeouts + Idempotency"| PSP["🏦 3rd-Party PSPs"]
    RepSvc -->|"Cursor Read -> Stream"| S3Rep[("📖 Dedicated Replica + S3")]
```

- **Block Explanation:**
  - **API Gateway (Strangler Fig):** Routes core catalog, auth, cart, and checkout requests to the monolith, while routing payment webhooks, payment status checks, and report status/download endpoints directly to the extracted services.
  - **Monolith (Core + Outbox):** Continues to handle `90%+` of traffic locally. On checkout or report requests, it writes the business record (`orders` or `report_jobs`) and an `outbox_events` row in **one local ACID transaction**, then immediately returns `202 Accepted`—freeing the web worker thread and DB connection in milliseconds.
  - **Debezium CDC + Kafka / SQS:** Debezium tails PostgreSQL's Write-Ahead Log (`pgoutput` replication slot) for `outbox_events` inserts and publishes versioned domain events (`PaymentInitiated.v1`, `ReportRequested.v1`) to Kafka (partitioned by `order_id` for per-order ordering) or SQS.
  - **Payment Service (Bulkhead + Circuit Breaker):** Consumes payment commands asynchronously, enforces per-PSP concurrency bulkheads, wraps HTTP calls in Circuit Breakers with strict timeouts (`connect = 1s`, `read = 4s`), passes deterministic `Idempotency-Key` headers to PSPs, and processes inbound webhooks.
  - **Report Service + Dedicated Read Replica + S3:** Consumes `ReportRequested.v1` jobs, executes cursor-paginated queries (`WHERE id > last_id LIMIT 5000`) against a **dedicated analytical Read Replica** (never the primary DB), streams CSV/PDF bytes directly to **S3** without buffering `1.5GB` in RAM, and returns a short-lived **S3 Presigned URL**.

### Data Integration Strategy

Choosing how the monolith communicates state changes to the extracted services is critical because a naive `db.Save()` followed by `kafka.Publish()` creates the classic **Dual-Write Bug** (if the pod crashes or the broker blips between the two calls, you lose the event or charge without an order).

| Dimension | Transactional Outbox + Log-based CDC (Debezium) | Raw Table CDC (Debezium on Business Tables) | Anti-Corruption Layer (ACL) API |
| :--- | :--- | :--- | :--- |
| **How It Works** | Monolith writes `orders` + `outbox_events` in **one ACID transaction**. Debezium tails the `outbox_events` WAL and publishes clean events. | Debezium tails `orders` / `payments` WAL directly with **zero monolith code changes**. | Synchronous HTTP/gRPC proxy translating legacy monolith payloads into clean new service contracts. |
| **Coupling** | **Low:** Monolith emits explicit, versioned event contracts (`PaymentInitiated.v1`). | **High (Fragile):** Exposes internal monolith table columns directly to downstream consumers. | **Medium:** Protects domain purity of new services, but adds a permanent runtime network hop. |
| **Monolith Code Impact** | **Medium:** Checkout and report endpoints must insert into `outbox_events`. | **Zero:** Useful only when the legacy codebase is completely untouchable. | **Low:** Isolated to the gateway or adapter layer. |
| **Consistency Guarantee** | **Atomic:** Eliminates DB-commit-without-event-publish races completely. | **Atomic:** Captures every DB mutation, including ad-hoc SQL scripts. | **Weak for Writes:** Vulnerable to partial failures across synchronous network calls. |
| **Selected Choice** | **PRIMARY CHOICE:** Use **Transactional Outbox + Debezium** for all payment and report commands. | Use only if needed for initial **historical backfill or shadow verification**. | Use at the **API Gateway / Strangler edge** to translate legacy REST contracts during cutover. |

---

## 4. Zero-Downtime Migration & Rollout Plan (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Drawing the target state is the easy part. To migrate `2,500 QPS` and `120 TPS` of live payments without dropping a single order or double-charging a customer, we will use Expand & Contract schema changes, safe shadow testing, and a progressive canary cutover."*

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    S1["1. Expand Schema +<br/>Outbox + Debezium"] --> S2["2. Throttled Backfill +<br/>Shadow Mode"]
    S2 --> S3["3. Parity Check<br/>(&lt; 0.01% Diff)"]
    S3 --> S4["4. Canary Cutover<br/>(1% -> 100%)"]
    S4 --> S5["5. Soak (7-14d) +<br/>Contract Legacy"]
```

### 1. Traffic Migration (Shadow + Canary)
- **Shadow Traffic (Dark Launch):** While the monolith still executes live payments and reports synchronously, asynchronously mirror a copy of incoming checkout and report requests to the new services.
  - **Crucial Payment Safety Rule:** Never shadow live mutations against production credit card gateways. Shadow **up to the PSP adapter boundary** (validate payload mapping, idempotency key generation, and state transitions against the PSP's sandbox/deterministic stub).
  - **Full Shadow for Reports:** Run read-only report shadow jobs against the dedicated Read Replica and write output to a staging S3 bucket prefix, then compare file checksums and row counts against legacy outputs.
- **Canary Cutover (Strangler Fig Routing):** Once parity reconciliation shows `< 0.01%` unexplained divergence, shift live traffic progressively via API Gateway weights and feature flags: `1% -> 5% -> 25% -> 50% -> 100%`. During canary, the monolith switches from synchronous PSP calls to writing `outbox_events` and returning `202 Accepted` (clients poll `/orders/{id}/status` or listen via SSE/webhook).

### 2. 4-Step Data Migration (Expand -> Backfill -> Verify -> Cutover -> Contract)
1. **Step 1 — Expand (Additive Schema + Outbox Creation, Zero Locks):**
   - Create the `outbox_events` table (`id`, `aggregate_id`, `event_type`, `payload_json`, `created_at`) and add `payment_status` and `idempotency_key` columns to `orders` as **nullable** (avoiding `NOT NULL` table-rewrite locks).
   - Add indexes using `CREATE INDEX CONCURRENTLY` in PostgreSQL so live OLTP writes never block.
   - Deploy the **Debezium Connector** on a PostgreSQL `pgoutput` replication slot, configured with the Debezium Outbox Event Router SMT to publish only `outbox_events` into Kafka topic `payments.commands` (partitioned by `order_id`).
2. **Step 2 — Throttled Backfill & Shadow Verification:**
   - Run an idempotent backfill job copying historical payment and report metadata into the new `Payment DB` and `Report DB` in throttled batches (`5,000 rows/batch` with a `100ms` sleep between batches), continuously monitoring replica lag (`< 1s`).
   - Run a **Parity Reconciliation Worker** comparing legacy DB rows and report checksums against shadow outputs until divergence is `< 0.01%`.
3. **Step 3 — Canary Cutover:**
   - Route `1% -> 5% -> 25% -> 50% -> 100%` of checkout and report requests through the async outbox path while keeping legacy columns and synchronous code paths warm for instant rollback.
4. **Step 4 — Contract (Cleanup):**
   - Wait **7–14 days** after reaching `100%` cutover with zero traffic on legacy paths.
   - Remove the synchronous PSP SDK and heavy PDF/CSV libraries from the monolith, drop deprecated columns, and manage `outbox_events` retention via daily partitions (`pg_partman` partition drops instead of expensive `DELETE` + `VACUUM` cycles).

### 3. Backward Compatibility (Expand & Contract)
- Every schema and API change is additive during Steps 1–3. Legacy REST clients that still hit old endpoints are handled by an **Anti-Corruption Layer** at the API Gateway, and both old and new payment status fields remain readable until the Contract phase.

---

## 5. Rollback, Blast Radius & Observability (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"If anything goes sideways at the 25% canary stage, I need a sub-minute rollback that doesn't lose in-flight payments, strict bulkheads so one flaky PSP can't sink the other, and Golden Signals that page us before customers notice."*

- **Instant Rollback (`< 60s`):**
  - Flip the API Gateway weight or feature flag back to `0%` for the new async path. Because **Expand & Contract** preserves legacy columns and code paths, the monolith resumes synchronous processing immediately.
  - **In-Flight Queue Drain:** Pause new `outbox_events` emission on rollback, but let the `Payment Workers` finish draining the existing Kafka/SQS backlog so no `202 Accepted` order is stranded (preventing split-brain).
- **Blast Radius Control (Bulkheads, Circuit Breakers & Timeouts):**
  - **Bulkheads:** Isolate `Payment Workers` with dedicated thread/semaphore pools per PSP (e.g., `Stripe: max 40 concurrent`, `Adyen: max 40 concurrent`) so a Stripe outage cannot starve Adyen or webhook ingestion. Isolate `Report Workers` in their own Kubernetes deployment (`HPA` scaling on queue lag) pinned to the **dedicated Read Replica** (`statement_timeout = 10min`, `max_connections = 30`).
  - **Circuit Breakers:** Wrap each PSP client in a sliding-window Circuit Breaker (`window = 20 calls`, trip if `failure_rate >= 50%` or `slow_call_rate >= 60%` over `> 3s`, `open_duration = 30s`, `half_open_probes = 3`). On open, fail over to a secondary PSP or park the command in a delayed retry queue (`exponential backoff + jitter`) and surface `"Payment processing delayed"`.
  - **Timeouts & Idempotency:** Enforce hard HTTP timeouts (`connect = 1s`, `read = 4s`) on all PSP calls and pass a deterministic UUIDv4 `Idempotency-Key` enforced by a `UNIQUE` constraint in `Payment DB`.

### Observability (Golden Signals Comparison)

| Golden Signal | Payment Service & Queue Metrics | Report Service & DB Metrics | Actionable Alert Threshold |
| :--- | :--- | :--- | :--- |
| **Latency** | `checkout_ack_p99`, `psp_call_duration_p95/p99`, `e2e_payment_finality_p95` | `report_query_duration_p95`, `s3_stream_upload_p99` | `psp_call_p99 > 3.5s` for `2m` (triggers CB watch) |
| **Traffic** | `payment_commands_per_sec`, `webhook_callbacks_per_sec` | `report_jobs_enqueued_per_min` | Sudden `> 3x` spike (triggers worker auto-scaling) |
| **Errors** | `psp_5xx_rate`, `cb_state` (`0=Closed, 1=Open`), `dlq_message_count` | `report_oom_kills`, `replica_query_timeouts`, `dlq_count` | `dlq_count > 0` or `cb_state == Open` (Page on-call) |
| **Saturation** | **Kafka/SQS Consumer Lag** (`messages` & `oldest_msg_age_sec`), Bulkhead active slots `%` | **Read Replica Lag (`sec`)**, Replica CPU `%`, Worker memory `%` | `oldest_msg_age > 30s` (Payments) or `replica_lag > 10s` |

---

## 6. Failure Modes & Graceful Degradation

| Failure Scenario | Impact on Legacy & New Path | Mitigation / Rollback |
| :--- | :--- | :--- |
| **PostgreSQL WAL / Replication Slot Bloat (Debezium Outage)** | If Debezium crashes for hours, Postgres retains WAL segments indefinitely for the inactive replication slot, **filling primary disk to 100% and crashing the monolith DB**. | Set `max_slot_wal_keep_size` (Postgres 13+), alert on `wal_slot_lag_bytes`, and keep a fallback polling mode on `outbox_events` if Debezium stays down. |
| **Duplicate Payment Execution (At-Least-Once Rebalance)** | Kafka/SQS delivers the same `PaymentInitiated` event twice during a consumer rebalance or visibility timeout, risking a **double charge**. | Enforce an atomic DB state guard (`UPDATE payments SET status='PROCESSING' WHERE id=? AND status='PENDING'`) and send the deterministic `idempotency_key` to the PSP. |
| **Read Replica Lag Spike / Replication Conflict (Heavy Reports)** | A 12-minute report `SELECT` blocks WAL replay (`max_standby_streaming_delay`), causing stale reads or cancelled queries for other replica consumers. | Isolate reporting onto its **own dedicated analytical replica** (separate from user-facing read replicas), use keyset/cursor pagination (`WHERE id > last_id LIMIT 5000`), and stream rows straight to S3. |
| **Primary PSP Brownout (30s Timeouts)** | Payment worker bulkhead slots for that PSP fill up if timeouts are too loose, backing up the payment queue. | Hard `4s` read timeout + Circuit Breaker trips at `50%` failure/slow rate, routing eligible transactions to a secondary PSP or delayed retry queue without touching monolith threads. |

---

## 7. Common Follow-Up Curveballs ("What If?" Q&A)

1. **What if the product UX *requires* synchronous confirmation (e.g., `POST /checkout` must return Success or Declined in `2s`, not `202 Accepted`)?**
   - *Answer:* Keep the client's edge connection open for up to a strict `2.5s` budget at the API Gateway or Payment Service using a **Bulkhead + Short Timeout**, OR return `202 Accepted` paired with a **Server-Sent Events (SSE) / WebSocket** push from the gateway. That way, the UI feels synchronous to the user while the monolith's web threads and OLTP database connections are released immediately after the outbox commit.
2. **What if Debezium + Kafka feels over-engineered for our current team size—can we start simpler?**
   - *Answer:* Yes. Keep the exact same **Transactional Outbox** table in the monolith, but replace Debezium + Kafka with a lightweight **Outbox Poller** (`SELECT ... FOR UPDATE SKIP LOCKED LIMIT 100`) pushing to **AWS SQS**. You get the exact same atomic DB-to-queue guarantee without operating Kafka or Debezium, and you can swap in Debezium later without changing a single line of monolith checkout code.
3. **What if during Shadow Traffic we want to verify payment writes—how do you shadow without charging real customer credit cards twice?**
   - *Answer:* Never shadow live payment mutations against a production PSP. Shadow **up to the PSP adapter boundary**—verify event serialization, idempotency key generation, and `Payment DB` state transitions against the PSP's sandbox endpoint or a deterministic mock stub—while reserving full end-to-end live shadow comparison strictly for **read-only heavy reports**.

> [!TIP]
> **Senior Signals vs. Red Flags**
> - **✅ Senior Signal:** Protecting the **Primary OLTP DB** first (connection pools, WAL disk alerts, dedicated reporting replica), solving the **Dual-Write problem** atomically with Transactional Outbox + CDC/Poller, enforcing **Idempotency** on at-least-once queues, and designing a reversible **Expand & Contract** cutover with Golden Signals.
> - **❌ Red Flag:** Proposing a **Big-Bang microservices rewrite**, suggesting synchronous distributed **2-Phase Commit (2PC)** across the monolith and payment service, doing naive `db.Save()` + `kafka.Publish()` dual-writes, running `10M`-row report queries on the primary DB, or shadowing live credit card charges to a real PSP.
