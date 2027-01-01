# 🏗️ System Design Practice Worksheet: Design a Distributed Payment System & Double-Entry Ledger

> **Category:** Booking & Commerce | **Difficulty:** Hard | **Timebox:** 45 Minutes
> **Primary Patterns:** Double-Entry Ledger, Idempotency Keys, Transactional Outbox, Reconciliation

---

## 1. Requirements (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Payment systems are deceptively tricky because raw throughput is rarely the primary bottleneck—correctness under partial network failure is. If a charge request to Stripe or Adyen times out, we don't know whether the customer's card was charged or the packet dropped on the way out. Before drawing any boxes, let's lock down our functional scope, strict consistency guarantees, and PCI boundaries."*

### Functional Requirements
1. **Pay-In (Checkout Payment):** Buyers can initiate a payment for an order using a tokenized payment method (`pm_tok_*`) and receive a deterministic status (`SUCCEEDED`, `PROCESSING`, or `FAILED`).
2. **Double-Entry Ledger Recording:** Every accepted financial state transition (charge, platform fee, merchant payable, refund) is recorded as an immutable, balanced set of debit and credit entries where `SUM(debits) == SUM(credits)`.
3. **Async Webhook Processing & Payouts:** The system ingests asynchronous webhooks from external Payment Service Providers (PSPs) to finalize `PROCESSING` payments and schedules merchant payouts.
4. **Daily T+1 Reconciliation:** A background pipeline compares internal ledger transactions against external PSP/bank settlement reports and flags discrepancies for FinOps resolution.
- **Out of Scope:** Storing raw credit card PANs/CVVs (handled via client-side PSP tokenization for PCI-DSS SAQ-A compliance), fraud ML model training, currency FX rate feeds, and user authentication.

### Non-Functional Requirements
| Requirement | Target / Expectation | Why It Matters for Design |
| :--- | :--- | :--- |
| **Scale** | `10M` transactions/day (`~115` avg TPS, `~1,500–2,500` peak TPS during flash sales) | Peak TPS fits comfortably in a partitioned PostgreSQL cluster if we keep transactions short and avoid holding DB locks during external HTTP calls. |
| **Consistency vs. Availability** | **Strict ACID Consistency (CP)** on ledger writes and idempotency state | Never lose money, never double-charge a buyer, and never allow an unbalanced ledger transaction. |
| **Latency** | `p99 < 500 ms` (bound by external PSP RTT of `150–400 ms`); internal ledger commit `< 20 ms` | External PSP latency is out of our control, so we must never hold database row locks or long-lived transactions while waiting on PSP HTTP calls. |
| **Durability & Auditability** | `99.9999%` durability; immutable append-only audit trail; zero silent state drift | Financial regulators and FinOps require every cent to be traceable via reversing entries—never `UPDATE` or `DELETE` posted ledger rows. |

### Back-of-the-Envelope Estimation (Only What Drives Design)
- **Transaction & Ledger Write Volume:** At `10M` payments/day and an average of `4` ledger legs per payment (Buyer Credit, Clearing Debit, Fee Credit, Merchant Payable Debit), we generate `40M` ledger rows/day (`~460` avg inserts/sec, peaking at `~6,000–10,000` inserts/sec). This drives **time-range + `account_id` partitioning** in PostgreSQL rather than an unpartitioned single table.
- **Storage (5-Year Retention):** At `40M` rows/day and `250 bytes`/row, storage grows by `10 GB/day`. That equals `~3.65 TB/year` and `~18 TB` over 5 years. Storing amounts as `BIGINT` minor units keeps rows compact. Archiving partitions older than 12 months to cold S3 Parquet keeps hot OLTP storage fast.
- **Idempotency Cache:** `10M` keys/day * `1 KB` = `10 GB/day`. Keeping a `24-hour` hot window in Redis (`~10 GB` RAM) plus a durable PostgreSQL `idempotency_keys` table protects against duplicate retries.

---

## 2. Core Entities (~4 minutes)

> 💭 **Thinking Out Loud:**
> *"Now let's model the data so it is structurally impossible to double-charge or corrupt balances. Two non-negotiable rules here: first, store money strictly as `BIGINT` minor units (cents) plus an ISO-4217 currency code—never floating-point numbers. Second, separate the `payment_intents` workflow state machine from the immutable `ledger_entries` accounting book."*

| Entity | Key Fields | Storage & Notes |
| :--- | :--- | :--- |
| **`PaymentIntent`** | `payment_id`, `order_id`, `buyer_id`, `merchant_id`, `amount_cents`, `currency`, `status`, `psp_reference`, `idempotency_key` | PostgreSQL. Tracks the checkout lifecycle (`CREATED -> PROCESSING -> SUCCEEDED / FAILED`). |
| **`IdempotencyKey`** | `idempotency_key`, `request_hash`, `status`, `response_code`, `response_body`, `locked_at` | PostgreSQL + Redis. Guarantees at-most-once execution per client retry. |
| **`LedgerAccount`** | `account_id`, `owner_id`, `account_type`, `currency`, `cached_balance_cents`, `version` | PostgreSQL. Represents `ASSET`, `LIABILITY`, `REVENUE`, or `CLEARING` accounts. |
| **`LedgerTransaction`** | `tx_id`, `idempotency_key`, `reference_type`, `reference_id`, `created_at` | PostgreSQL. Groups balanced debit/credit legs into one atomic accounting event. |
| **`LedgerEntry`** | `entry_id`, `tx_id`, `account_id`, `direction`, `amount_cents`, `created_at` | PostgreSQL (append-only, partitioned by month). `direction` is `DEBIT` or `CREDIT` with `amount_cents > 0`. |
| **`OutboxEvent`** | `event_id`, `aggregate_id`, `event_type`, `payload`, `created_at` | PostgreSQL. Written in the same ACID transaction as `PaymentIntent` updates for reliable Kafka publishing. |

Think of a double-entry ledger like a bound carbon-copy accounting book behind a bank counter. Every dollar that moves leaves two matching lines in the book so the books stay balanced at all times. If a clerk makes a mistake or a buyer asks for a refund, you never pull out white-out to erase the old page. Instead, you write a brand-new reversing slip that cancels the original entry and preserves a complete paper trail.

In software terms, this invariant guarantees that every `LedgerTransaction` has `SUM(DEBIT) == SUM(CREDIT)`. Separating the mutable `payment_intents` workflow state from the append-only `ledger_entries` book ensures money is never silently created, lost, or overwritten during retries or partial failures.

### Concrete Schema & Indexes
```sql
CREATE TABLE payment_intents (
    payment_id       UUID PRIMARY KEY,
    order_id         UUID NOT NULL,
    buyer_id         UUID NOT NULL,
    merchant_id      UUID NOT NULL,
    amount_cents     BIGINT NOT NULL CHECK (amount_cents > 0),
    currency         CHAR(3) NOT NULL,
    status           VARCHAR(20) NOT NULL, -- CREATED, PROCESSING, SUCCEEDED, FAILED
    psp_provider     VARCHAR(32) NOT NULL,
    psp_reference    VARCHAR(128),
    idempotency_key  VARCHAR(128) UNIQUE NOT NULL,
    created_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at       TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE idempotency_keys (
    idempotency_key  VARCHAR(128) PRIMARY KEY,
    request_hash     CHAR(64) NOT NULL,
    state            VARCHAR(16) NOT NULL, -- IN_PROGRESS, COMPLETED
    response_code    INT,
    response_body    JSONB,
    created_at       TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE ledger_transactions (
    tx_id            UUID PRIMARY KEY,
    idempotency_key  VARCHAR(128) UNIQUE NOT NULL,
    reference_id     UUID NOT NULL, -- payment_id or payout_id
    created_at       TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE ledger_entries (
    entry_id         UUID NOT NULL,
    tx_id            UUID NOT NULL REFERENCES ledger_transactions(tx_id),
    account_id       UUID NOT NULL,
    direction        VARCHAR(6) NOT NULL CHECK (direction IN ('DEBIT', 'CREDIT')),
    amount_cents     BIGINT NOT NULL CHECK (amount_cents > 0),
    currency         CHAR(3) NOT NULL,
    created_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (entry_id, created_at)
) PARTITION BY RANGE (created_at);

CREATE TABLE outbox_events (
    event_id         UUID PRIMARY KEY,
    aggregate_id     UUID NOT NULL,
    event_type       VARCHAR(64) NOT NULL,
    payload          JSONB NOT NULL,
    created_at       TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_ledger_entries_account ON ledger_entries (account_id, created_at DESC);
CREATE INDEX idx_payment_intents_psp_ref ON payment_intents (psp_provider, psp_reference);
```

---

## 3. API / System Interface (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Every mutating payment endpoint must require an `Idempotency-Key` generated by the client before the first network attempt. Notice also that we never accept raw card numbers—only a client-side PSP token—and our webhook endpoint verifies HMAC signatures before touching the database."*

### Endpoint 1: Create & Execute Payment
```http
POST /v1/payments
Authorization: Bearer <jwt>
Idempotency-Key: 7c9e6679-7425-40de-944b-e07fc1f90ae7

{
  "order_id": "a1b2c3d4-0000-4000-8000-111122223333",
  "merchant_id": "m9990001-0000-4000-8000-444455556666",
  "amount_cents": 10000,
  "currency": "USD",
  "payment_token": "pm_tok_visa_4242"
}

-> 200 OK (or 202 Accepted if PSP call times out -> status: PROCESSING)
{
  "payment_id": "p1112223-0000-4000-8000-777788889999",
  "status": "SUCCEEDED",
  "amount_cents": 10000,
  "currency": "USD"
}
```
- **Error Handling:** Returns `400 Bad Request` if the same `Idempotency-Key` is reused with a different `request_hash`, `409 Conflict` if the key is currently `IN_PROGRESS` from a concurrent request, and `402 Payment Required` if the PSP explicitly declines the card.

### Endpoint 2: Ingest PSP Webhook
```http
POST /v1/webhooks/psp/stripe
X-PSP-Signature: t=1734950000,v1=5257a869...

{
  "event_id": "evt_3Q9abc123",
  "type": "payment_intent.succeeded",
  "psp_reference": "pi_3Q9xyz789",
  "amount_cents": 10000
}

-> 200 OK
```

Idempotency keys and signed webhooks work together to eliminate lost-charge states across unreliable networks. An idempotency key ensures that if a buyer retries a timed-out request, our system recognizes the attempt and returns the original outcome instead of charging the card twice. Webhooks close the loop from the other direction when a synchronous HTTP response drops in transit. Even if our API server crashes right after the PSP charges the card, the PSP delivers a signed callback so our ledger catches up and settles the payment cleanly.

---

## 4. High-Level Design & Data Flow (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Let's build the architecture in three stages: a simple baseline that works end-to-end, a better version that eliminates dual-writes and external lock contention, and an enhanced production version with Redis idempotency fast-paths, multi-PSP failover, and automated T+1 reconciliation."*

### Version 1: Simple (Baseline MVP)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Client["📱 Client<br/>(Tokenized Card)"] --> LB["⚖️ L7 Load Balancer"]
    LB --> PayAPI["💳 Payment Service"]
    PayAPI --> DB[("🗄️ PostgreSQL<br/>(Payments + Ledger)")]
    PayAPI --> PSP["🏦 External PSP<br/>(Stripe / Adyen)"]

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style LB fill:#ede7f6,stroke:#4527a0,color:#311b92
    style PayAPI fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style DB fill:#fffde7,stroke:#f9a825,color:#f57f17
    style PSP fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
```

#### Block Explanation
- **Client (`Client`):** Tokenizes the buyer's card directly with the PSP SDK so raw card data never touches our servers, then sends `POST /v1/payments` with an `Idempotency-Key`.
- **L7 Load Balancer (`LB`):** Terminates TLS and routes requests to stateless Payment Service instances.
- **Payment Service (`PayAPI`):** Validates the idempotency key, creates a `payment_intents` row, calls the external PSP, and writes balanced `ledger_entries` rows upon success.
- **Where V1 Breaks:** If `PayAPI` holds a database transaction open while calling `PSP`, a slow PSP (`500 ms–5 s`) exhausts PostgreSQL connections. Worse, if `PayAPI` crashes right after `PSP` succeeds, the buyer is charged without a ledger entry or order confirmation.

Never hold a database transaction open while waiting on an external PSP HTTP call. Imagine a busy restaurant host desk checking in a large party whose credit card is slow to verify. You do not lock the front door and freeze the entire line while waiting on the bank phone call. Instead, you write the pending ticket on a clipboard, hand them a buzzer, and immediately free the host desk for the next guest.

Our two-phase `PROCESSING` state machine applies the exact same rule to PostgreSQL. We commit a short `PROCESSING` row in a few milliseconds and release the database connection immediately. Only then do we call Stripe or Adyen over the public internet. When the bank confirms the charge—either in the HTTP response or later via webhook—we open a second brief transaction to post the final ledger entries.

### Version 2: Better (Two-Phase State Machine + Outbox + Webhooks)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Client["📱 Client"] --> PayAPI["💳 Payment Service"]
    PSP["🏦 External PSP"] -->|"Async Webhook"| Hook["🔔 Webhook Ingest"]
    PayAPI -->|"1. Short ACID Tx<br/>(PROCESSING)"| DB[("🗄️ PostgreSQL<br/>(Ledger + Outbox)")]
    PayAPI -->|"2. HTTP + Idem Key"| PSP
    Hook -->|"Dedup + Ledger Commit"| DB
    DB -.->|"Debezium CDC"| Kafka["📨 Kafka"]
    Kafka --> OrderSvc["📦 Order & Notify"]

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style PayAPI fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Hook fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style DB fill:#fffde7,stroke:#f9a825,color:#f57f17
    style PSP fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style Kafka fill:#eceff1,stroke:#455a64,color:#263238
    style OrderSvc fill:#e0f7fa,stroke:#00838f,color:#006064
```

#### Block Explanation
- **Two-Phase DB Commit (`PayAPI` -> `DB` -> `PSP`):** `PayAPI` never holds a DB connection during an external network call. It commits `status = PROCESSING` in `< 5 ms`, releases the DB connection, calls `PSP` forwarding the `Idempotency-Key`, and then opens a second short transaction to finalize `SUCCEEDED` + write `ledger_entries` + insert `outbox_events`.
- **Webhook Ingest (`Hook`):** Receives asynchronous PSP callbacks, verifies HMAC signatures, deduplicates by `event_id`, and safely settles any payment left in `PROCESSING` after a timeout.
- **Debezium CDC + Kafka (`Kafka`):** Tails PostgreSQL's WAL from `outbox_events` so downstream Order and Notification services react reliably with zero dual-write drift.

### Version 3: Enhanced (Production FinTech Scale & Reconciliation)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 14}}}%%
flowchart LR
    Client["📱 Client"] --> PayAPI["💳 Payment Service"]
    PayAPI <--> Redis[("⚡ Redis<br/>(Idempotency Fast-Path)")]
    PayAPI -->|"Circuit Breaker"| Router["🔀 Multi-PSP Router<br/>(Stripe / Adyen)"]
    PayAPI --> DB[("🗄️ Sharded Postgres<br/>(Ledger + Outbox)")]
    DB -.->|"CDC"| Kafka["📨 Kafka"]
    PSPFiles["📄 T+1 Bank Files<br/>(S3)"] --> Recon["🔍 Reconciliation<br/>Worker"]
    DB --> Recon
    Recon -->|"Mismatches"| FinOps["🚨 FinOps Alerts"]

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style PayAPI fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Redis fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style Router fill:#ede7f6,stroke:#4527a0,color:#311b92
    style DB fill:#fffde7,stroke:#f9a825,color:#f57f17
    style Kafka fill:#eceff1,stroke:#455a64,color:#263238
    style PSPFiles fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Recon fill:#e0f7fa,stroke:#00838f,color:#006064
    style FinOps fill:#ffebee,stroke:#c62828,color:#b71c1c
```

#### Block Explanation
- **Redis Idempotency Fast-Path (`Redis`):** Absorbs duplicate client retries in `< 1 ms` without hitting PostgreSQL, falling back to the `idempotency_keys` table on cache miss or eviction.
- **Multi-PSP Router (`Router`):** Wraps each PSP in a Circuit Breaker; if Stripe's error rate spikes, new payments automatically route to Adyen (while existing `PROCESSING` payments stay pinned to their original PSP).
- **T+1 Reconciliation Worker (`Recon`):** Compares internal `ledger_entries` against daily PSP/bank settlement CSVs in S3 to catch silent fee mismatches, missed webhooks, or orphaned charges.

### HLD Evolution Comparison Table
| HLD Version | What Changed | Bottleneck Solved | Trade-Off Added |
| :--- | :--- | :--- | :--- |
| **Version 1: Simple** | Direct API -> DB -> PSP | Baseline payment flow | Holds DB locks across PSP calls; dual-write risk |
| **Version 2: Better** | Short two-phase DB commits + Outbox CDC + Webhooks | Eliminates DB pool exhaustion and lost-state bugs | Eventual consistency (`10–50 ms`) to downstream services |
| **Version 3: Enhanced** | Redis idempotency cache + Multi-PSP router + T+1 Recon | Survives PSP outages, retry storms, and silent settlement drift | Higher operational complexity across PSP integrations |

### Step-by-Step Data Flow (Happy Path)
1. Client sends `POST /v1/payments` with an `Idempotency-Key` and a tokenized `payment_token`.
2. `PayAPI` checks Redis and `idempotency_keys`. If the key is new, it opens a short ACID transaction to insert `IN_PROGRESS` and create `payment_intents` with `status = PROCESSING`, then immediately releases the DB connection.
3. `PayAPI` calls the external PSP over HTTPS, forwarding the same `Idempotency-Key`.
4. Upon PSP `200 OK`, `PayAPI` opens a second short ACID transaction. It updates `payment_intents` to `SUCCEEDED` and inserts the six balanced `ledger_entries` rows shown below. Within the same commit, it appends an `outbox_events` row and marks the `idempotency_keys` row `COMPLETED`.

| Account | Direction | Amount |
| :--- | :--- | :--- |
| `Buyer` | `CREDIT` | `10000` cents |
| `Clearing` | `DEBIT` | `10000` cents |
| `Clearing` | `CREDIT` | `300` cents |
| `FeeRevenue` | `DEBIT` | `300` cents |
| `Clearing` | `CREDIT` | `9700` cents |
| `MerchantPayable` | `DEBIT` | `9700` cents |

Total debits equal `20000` cents, and total credits equal `20000` cents. The temporary `Clearing` account nets out to `0` cents (`10000 - 300 - 9700 = 0`), proving every cent moved cleanly from the buyer into platform fees and merchant payable.

5. Debezium tails `outbox_events` into Kafka so the Order Service fulfills the order.

---

## 5. Deep Dives (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Now let's zoom in on the three hardest problems in a payment system: handling ambiguous PSP timeouts, preventing double-entry ledger corruption under concurrency, and running automated T+1 reconciliation."*

### Deep Dive 1: Handling "Timeout / Unknown" States Safely
When an HTTP call to Stripe or Adyen times out at `5,000 ms`, marking the payment `FAILED` is the #1 cause of double-charges—because the PSP may have actually charged the card right before the response packet dropped.

| Strategy | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Mark `FAILED` & Let User Retry** | Simple UX | **Catastrophic double-charge** if PSP succeeded | ❌ Reject |
| **Synchronous Poll Loop** | Resolves faster for client | Ties up worker threads & hits PSP rate limits | ⚠️ Bounded only (`1–2` polls) |
| **`PROCESSING` State + Webhooks + Active Poller** | **Zero double-charges**; handles dropped webhooks | Client sees "Payment Processing" briefly | ✅ **Production Standard** |

- **Implementation:** On timeout, transition `payment_intents` to `PROCESSING`, return `202 Accepted`, and let the client listen via SSE or poll `GET /v1/payments/{id}`. Either the PSP's idempotent webhook settles it, or a scheduled reconciliation poller queries the PSP's `GET /charges?idempotency_key=...` after `60s`.

### Deep Dive 2: Double-Entry Ledger Integrity & Concurrency
- **Zero-Sum Invariant:** Every `LedgerTransaction` enforces `SUM(DEBIT) == SUM(CREDIT)` in application validation and optionally via a deferred PostgreSQL constraint trigger.
- **Hot-Account Lock Contention (Platform Revenue / Clearing Account):** Every single transaction touches the Platform Fee Revenue account. If we updated a single `cached_balance_cents` row on `ledger_accounts` inside every checkout transaction, all `2,500 TPS` would serialize on one row lock!
  - **Fix:** Make `ledger_entries` **purely append-only `INSERT`s** (zero row locks!) and compute `Platform Revenue` balances asynchronously via periodic rollup snapshots or a sharded/salted sub-account (`revenue_shard_00..63`).

### Deep Dive 3: Daily T+1 Reconciliation Pipeline

Even with short transactions, idempotency keys, and signed webhooks, distributed systems still encounter rare silent discrepancies. A PSP might apply an unexpected interchange fee, drop a webhook permanently, or settle a charge on a different banking day. Daily T+1 reconciliation serves as the final safety net that compares our internal ledger against the bank's actual settlement files so no dollar ever drifts unnoticed.

1. **Ingest:** PSPs drop encrypted settlement files (charges, refunds, interchange fees, chargebacks) into S3 at `T+1`.
2. **Three-Way Match:** A Spark/batch job joins `PSP Settlement Row` <-> `payment_intents` <-> `ledger_transactions` on `psp_reference`.
3. **Automated vs. Manual Resolution:** Missing internal webhooks trigger an automated replay; amount/fee mismatches or unrecorded charges alert FinOps with a one-click reversing entry workflow.

---

## 6. Failure Modes & Graceful Degradation

| Component Failure | Impact on Users | Mitigation / Fallback |
| :--- | :--- | :--- |
| **Primary PSP (Stripe) Outage** | New checkouts fail with `502/504` | Circuit breaker trips Open; Multi-PSP Router shifts new checkouts to Adyen automatically. |
| **PSP Timeout on Single Charge** | Buyer unsure if card was charged | Keep status `PROCESSING`; rely on PSP webhook + 60s active status poller; never auto-mark `FAILED`. |
| **Webhook Delivery Dropped** | Order stays stuck in `PROCESSING` | Active sweeper queries PSP API for any `PROCESSING` payment older than `60s` and reconciles state. |
| **Redis Idempotency Cache Down** | Slightly higher DB read load | Fall back seamlessly to PostgreSQL `idempotency_keys` primary key lookup. |

---

## 7. Common Follow-Up Curveballs ("What If?" Q&A)

1. **What if a user clicks "Pay" twice with two different network requests, or opens two tabs?**
   - *Answer:* Both requests from the same checkout attempt carry the same `order_id` and client-generated `Idempotency-Key`. If two tabs generate *different* idempotency keys for the same `order_id`, we add a partial unique index `CREATE UNIQUE INDEX uq_active_order_payment ON payment_intents (order_id) WHERE status IN ('PROCESSING', 'SUCCEEDED')` so PostgreSQL rejects the second concurrent payment at the database level.
2. **What if a merchant requests a partial refund 30 days later?**
   - *Answer:* We never `UPDATE` or `DELETE` the original `ledger_entries`. We create a new `LedgerTransaction` with reversing `DEBIT`/`CREDIT` legs for the refund amount (pulling from `MerchantPayable` and `FeeRevenue` as per policy) and link `parent_tx_id` for full auditability.
3. **What if the client wants to know their wallet balance in `< 5 ms` without scanning 10M `ledger_entries` rows?**
   - *Answer:* Maintain a materialized `cached_balance_cents` with an `as_of_entry_id` watermark or periodic balance checkpoints, updated asynchronously or via optimistic concurrency on user-scoped accounts (where per-user concurrency is low).

> [!TIP]
> **Senior Signals vs. Red Flags**
> - **✅ Senior Signal:** Treating network timeouts as `PROCESSING` (never `FAILED`), separating short ACID DB commits from external PSP HTTP calls, modeling an append-only `BIGINT` minor-unit Double-Entry Ledger, avoiding hot-row lock contention on platform clearing accounts, and designing T+1 reconciliation.
> - **❌ Red Flag:** Updating a mutable `users.balance` column with `FLOAT`/`DECIMAL`, holding a PostgreSQL transaction open across an external Stripe API call, or claiming "Kafka gives us exactly-once payments."
