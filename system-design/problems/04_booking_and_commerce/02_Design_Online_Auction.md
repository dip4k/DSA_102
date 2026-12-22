# 🏗️ System Design Practice Worksheet: Design an Online Auction / Bidding System

> **Category:** Booking & Commerce | **Difficulty:** Medium | **Timebox:** 45 Minutes
> **Primary Patterns:** Dealing with Contention, Optimistic Locking, Real-Time Updates (SSE)

---

## 1. Requirements (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Before jumping into databases and message queues, I want to lock down the exact scope for the next 40 minutes. An online auction looks simple on the surface, but the real engineering challenge is that thousands of users can watch and bid on the exact same item during the final ten seconds. Let me clarify the core user flows, the consistency guarantees we cannot compromise on, and the traffic numbers that will drive our architecture."*

### Functional Requirements
1. **Auction Listing:** Sellers can create an auction for an item by specifying a starting price, an optional hidden reserve price, a minimum bid increment, a start time, and a hard `end_time`.
2. **Bid Placement:** Buyers can place bids on any active auction, and the system accepts a bid only if the auction is `ACTIVE`, the current time is before `end_time`, and the bid amount is at least `current_high_cents + min_increment_cents` (or at least `starting_price_cents` if no bids exist yet).
3. **Real-Time Price & Outbid Updates:** Watchers viewing an auction page receive near-instant updates whenever a new highest bid is accepted or when anti-sniping rules extend the `end_time`.
4. **Auction Closing & Settlement:** When `end_time` is reached, the system atomically transitions the auction to `CLOSED`, declares the highest bidder as the winner if the reserve price is met, and triggers an idempotent payment and checkout workflow.
- **Out of Scope:** Full payment gateway internals, seller KYC/onboarding, full-text search engine indexing, and proxy/auto-bidding (though we will discuss proxy bidding as a follow-up extension).

### Non-Functional Requirements
| Requirement | Target / Expectation | Why It Matters for Design |
| :--- | :--- | :--- |
| **Scale** | `20M` DAU, `500K` live auctions, `23K` peak Read QPS, `2.3K` peak Write QPS | Read traffic is 10x higher than writes globally, but hot items create extreme localized write bursts. |
| **Consistency vs. Availability** | **CP (Linearizable)** per `auction_id` on writes; **AP** for browsing/watching | Two concurrent bids can never both win at the same price; browsing must stay up during viral spikes. |
| **Latency** | Bid placement `p99 < 150 ms`; SSE update fan-out `p99 < 500 ms` | Bidders need immediate confirmation; watchers rely on sub-second price ticks in the final moments. |
| **Durability & Idempotency** | Zero lost accepted bids; immutable audit trail; `Idempotency-Key` support | Financial integrity requires that retried requests never double-bid and accepted bids survive node crashes. |
| **Skew & Burst Resilience** | Top 1% viral auctions attract `10K - 50K` watchers and `100 - 500+` bids/sec | A single `auction_id` becomes a hot key, breaking naive database row locking or polling. |

### Back-of-the-Envelope Estimation (Only What Drives Design)
- **Read QPS:** With `20M` DAU performing roughly `20` reads per day, we see `400M` reads/day (`~4,630` avg Read QPS). Applying a `5x` peak traffic multiplier gives **`~23,000` peak Read QPS**, which easily justifies caching and read replicas.
- **Write QPS & Hot-Item Skew:** `20M` DAU placing `2` writes per day yields `40M` writes/day (`~463` avg Write QPS), or **`~2,300` peak Write QPS** globally. While global write volume is modest, a single viral auction in its final 10 seconds can receive `100 - 500+` bids/sec on a **single row**, which is the primary bottleneck we must solve.
- **Storage:** `1M` new auctions/day at `2 KB` each (`2 GB/day`) plus `10M` bids/day at `200 B` each (`2 GB/day`) produces `~4 GB/day` of structured metadata (`~1.5 TB/year`, or `~4.5 TB` over 3 years). This fits comfortably in a partitioned PostgreSQL cluster. Meanwhile, `1M` listings with `4` images at `500 KB` each generate `2 TB/day` (`~730 TB/year`) of media blobs, which belong in object storage (S3) behind a CDN.
- **Real-Time Egress Bandwidth:** A single hot auction with `10,000` concurrent watchers receiving a `1 KB` SSE payload generates a `10 MB` egress burst per accepted bid. Across multiple closing hot auctions, our SSE gateway tier needs `10+ Gbps` of outbound network capacity.

---

## 2. Core Entities (~4 minutes)

> 💭 **Thinking Out Loud:**
> *"Now that we know our scale and consistency requirements, let's model the core data objects. Because auctions involve money, ownership, and an immutable audit trail, we should store prices in integer cents—never floating-point numbers—and use PostgreSQL as our durable source of truth, paired with Redis for hot-path serialization and real-time state."*

| Entity | Key Fields | Storage & Notes |
| :--- | :--- | :--- |
| **`Auction`** | `auction_id`, `seller_id`, `starting_price_cents`, `reserve_price_cents`, `min_increment_cents`, `current_high_cents`, `highest_bidder_id`, `status`, `version`, `end_time` | Stored in **PostgreSQL** for ACID durability; active state is mirrored in **Redis Hash** (`auction:{id}`) for fast atomic bid checks. |
| **`Bid`** | `bid_id`, `auction_id`, `bidder_id`, `amount_cents`, `idempotency_key`, `status`, `created_at` | Stored in **PostgreSQL** as an append-only audit log with a unique constraint on `(bidder_id, idempotency_key)` to prevent duplicate bids. |
| **`ClosingSchedule`** | `auction_id`, `end_time_ms` | Stored in a **Redis ZSET** (`auctions:closing`) scored by `end_time_ms` so timer workers can close auctions with sub-second precision. |

### Concrete Schema & Indexes
```sql
CREATE TABLE auctions (
    auction_id           UUID PRIMARY KEY,
    seller_id            UUID NOT NULL,
    item_id              UUID NOT NULL,
    title                VARCHAR(255) NOT NULL,
    starting_price_cents BIGINT NOT NULL,
    reserve_price_cents  BIGINT,
    min_increment_cents  BIGINT NOT NULL DEFAULT 100,
    current_high_cents   BIGINT NOT NULL DEFAULT 0,
    highest_bidder_id    UUID,
    status               VARCHAR(16) NOT NULL, -- 'SCHEDULED', 'ACTIVE', 'CLOSED', 'SETTLED', 'CANCELLED'
    version              BIGINT NOT NULL DEFAULT 1, -- Optimistic Concurrency Control (OCC)
    start_time           TIMESTAMPTZ NOT NULL,
    end_time             TIMESTAMPTZ NOT NULL,
    created_at           TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Partial index for active listings and background expiration sweepers
CREATE INDEX idx_auctions_status_endtime ON auctions (status, end_time)
    WHERE status = 'ACTIVE';

CREATE INDEX idx_auctions_seller ON auctions (seller_id, created_at DESC);

CREATE TABLE bids (
    bid_id               UUID PRIMARY KEY,
    auction_id           UUID NOT NULL REFERENCES auctions(auction_id),
    bidder_id            UUID NOT NULL,
    amount_cents         BIGINT NOT NULL,
    idempotency_key      VARCHAR(128) NOT NULL,
    status               VARCHAR(16) NOT NULL, -- 'ACCEPTED', 'REJECTED'
    created_at           TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_bids_idempotency UNIQUE (bidder_id, idempotency_key)
);

-- Fast bid history retrieval sorted by highest amount
CREATE INDEX idx_bids_auction_amount ON bids (auction_id, amount_cents DESC, created_at ASC);
CREATE INDEX idx_bids_bidder ON bids (bidder_id, created_at DESC);
```

In addition to PostgreSQL, the hot path relies on four lightweight **Redis** structures:
- **Active Auction Hash (`auction:{auction_id}`):** Holds `{ current_high_cents, highest_bidder_id, min_increment_cents, end_time_ms, status, version }` and is mutated atomically via a Lua script.
- **Idempotency Cache (`idem:bid:{bidder_id}:{idempotency_key}`):** Caches the serialized HTTP response for 24 hours so retried `POST` requests return the exact original outcome immediately.
- **Expiration ZSET (`auctions:closing`):** Maps `auction_id` to `end_time_ms` for sub-second closing.
- **Pub/Sub Channel (`auction:updates:{auction_id}`):** Broadcasts `{ auction_id, current_high_cents, highest_bidder_id, end_time_ms, seq_version }` to connected SSE gateways.

---

## 3. API / System Interface (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Next, let's map each functional requirement to a clean HTTP contract. For mutating endpoints like placing a bid, we will require an `Idempotency-Key` header so mobile clients on flaky networks can safely retry without placing duplicate bids. We will also return explicit `409 Conflict` responses when a user is outbid concurrently."*

### Endpoint 1: Create Auction
```http
POST /v1/auctions
Authorization: Bearer <jwt>
Idempotency-Key: <uuid>

{
  "item_id": "9b1deb4d-3b7d-4bad-9bdd-2b0d7b3dcb6d",
  "title": "Vintage Mechanical Chronograph",
  "starting_price_cents": 50000,
  "reserve_price_cents": 120000,
  "min_increment_cents": 1000,
  "start_time": "2026-12-22T16:00:00Z",
  "end_time": "2026-12-25T16:00:00Z"
}

-> 201 Created
{
  "auction_id": "a3f1c2d4-8e9b-4a1c-9f2d-1e3b4c5d6e7f",
  "status": "ACTIVE",
  "end_time": "2026-12-25T16:00:00Z"
}
```
- **Edge Status Codes:** Returns `400 Bad Request` or `422 Unprocessable Entity` if price bounds are negative or if `end_time <= start_time`.

### Endpoint 2: Get Auction Snapshot
```http
GET /v1/auctions/{auction_id}

-> 200 OK
{
  "auction_id": "a3f1c2d4-8e9b-4a1c-9f2d-1e3b4c5d6e7f",
  "title": "Vintage Mechanical Chronograph",
  "current_high_cents": 75000,
  "min_next_bid_cents": 76000,
  "status": "ACTIVE",
  "end_time": "2026-12-25T16:00:00Z",
  "version": 14
}
```
- **Edge Status Codes:** Returns `404 Not Found` if `auction_id` does not exist.

### Endpoint 3: Place Bid
```http
POST /v1/auctions/{auction_id}/bids
Authorization: Bearer <jwt>
Idempotency-Key: <uuid>

{
  "amount_cents": 76000,
  "expected_version": 14
}

-> 201 Created
{
  "bid_id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
  "current_high_cents": 76000,
  "end_time": "2026-12-25T16:00:00Z",
  "version": 15
}
```
- **Edge Status Codes:**
  - `200 OK`: Duplicate request matching `Idempotency-Key` returns the cached original response without re-executing the bid.
  - `409 Conflict`: Returned when another bidder beat this amount concurrently, `expected_version` is stale, or the auction just closed (`{ "error": "OUTBID", "current_high_cents": 78000, "min_next_bid_cents": 79000 }`).
  - `422 Unprocessable Entity`: Bid is below `current_high_cents + min_increment_cents`, or the seller attempted to bid on their own item.
  - `429 Too Many Requests`: Per-user or per-IP rate limit exceeded to block automated bid-bot flooding.

### Endpoint 4: Real-Time Price Stream (SSE)
```http
GET /v1/auctions/{auction_id}/stream
Accept: text/event-stream
Last-Event-ID: 14

-> 200 OK (Content-Type: text/event-stream)
id: 15
event: bid_update
data: {"auction_id":"a3f1c2d4-...","current_high_cents":76000,"end_time":"2026-12-25T16:00:00Z","version":15}
```
- **Edge Status Codes:** Returns `429 Too Many Requests` if a single IP or user exceeds the concurrent stream connection limit. The `Last-Event-ID` header enables native browser auto-reconnect without missing state transitions.

---

## 4. High-Level Design & Data Flow (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Let's evolve our architecture in three deliberate stages. First, we will build a simple, correct baseline using PostgreSQL Optimistic Locking and polling. Second, we will pinpoint where that baseline collapses under hot-item contention and polling storms, and upgrade to Redis Lua serialization, Kafka, and SSE push. Finally, we will harden the design with L1 caches, durability guards, rate limiting, and multi-region routing."*

### Version 1: Simple (Baseline MVP)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Client["📱 Bidders & Watchers"] --> LB["⚖️ Load Balancer"]
    LB --> API["⚙️ Auction API"]
    API --> DB[("🗄️ PostgreSQL Primary")]
    Cron["⏱️ 1-Min Cron Sweeper"] --> DB

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style LB fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style API fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style DB fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Cron fill:#eceff1,stroke:#455a64,color:#263238
```
- **Block Explanation (What Each Block Does):**
  - **Load Balancer & Auction API:** Stateless application servers handle `POST /bids` and `GET /auctions/{id}` requests.
  - **PostgreSQL Primary:** Serves as the single database for both reads and writes. Bid placement runs inside an ACID transaction using Optimistic Concurrency Control (`UPDATE auctions SET current_high_cents = :amt, version = version + 1 WHERE auction_id = :id AND version = :v AND status = 'ACTIVE' AND current_high_cents + min_increment_cents <= :amt`).
  - **1-Min Cron Sweeper:** Periodically queries `WHERE status = 'ACTIVE' AND end_time <= NOW()` to close expired auctions.
- **Where Version 1 Breaks:** Under a final-second sniping burst of `200+` concurrent bids/sec on one `auction_id`, over `95%` of Optimistic Locking updates fail with `0 rows affected`, triggering massive retry storms that exhaust database CPU and connection pools. Simultaneously, `10,000` watchers polling every 2 seconds generate `5,000 QPS` of wasted reads per hot auction, while the 1-minute cron sweeper introduces up to 60 seconds of closing drift.

### Version 2: Better (Scaled Core)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Client["📱 Clients"] --> LB["⚖️ Load Balancer"]
    LB --> BidSvc["⚙️ Bid Service"]
    LB --> SSE["📡 SSE Gateways"]
    BidSvc --> Redis[("⚡ Redis Cluster<br/>(Lua + Pub/Sub + ZSET)")]
    Redis -.->|"Pub/Sub"| SSE
    BidSvc --> Kafka["📨 Kafka<br/>(Partitioned by auction_id)"]
    Kafka --> Worker["🛠️ Persistence &<br/>Close Workers"]
    Worker --> DB[("🗄️ PostgreSQL")]

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style LB fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style BidSvc fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style SSE fill:#e0f7fa,stroke:#00838f,color:#006064
    style Redis fill:#ffebee,stroke:#c62828,color:#b71c1c
    style Kafka fill:#fff8e1,stroke:#f9a825,color:#f57f17
    style Worker fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style DB fill:#fff3e0,stroke:#ef6c00,color:#e65100
```
- **Block Explanation (What Each Block Adds):**
  - **Redis Cluster (Atomic Lua + Pub/Sub + ZSET):** Sharded by `auction_id`, Redis runs an atomic Lua script that validates `status == 'ACTIVE'`, `now < end_time_ms`, and `amount >= current_high + min_increment` in single-threaded memory (`~1-2 ms`). This completely eliminates SQL row-lock and OCC retry storms. Redis also maintains the `auctions:closing` ZSET for sub-second expiration.
  - **Kafka (Partitioned by `auction_id`):** Decouples fast bid acceptance from slower disk-backed SQL writes. Accepted bids are published to Kafka in strict per-auction order, and **Persistence Workers** batch-write them into PostgreSQL.
  - **SSE Gateways + Redis Pub/Sub:** Watchers hold lightweight HTTP/2 `text/event-stream` connections to SSE Gateways. Whenever the Lua script accepts a bid, Redis publishes the update to `auction:updates:{auction_id}`, pushing the new price to thousands of watchers in under `500 ms` with zero database polling.

### Version 3: Enhanced (Production / Staff-Level)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 14}}}%%
flowchart LR
    Client["📱 Clients"] --> Edge["🌐 CDN & Edge<br/>Rate Limiter"]
    Edge --> BidSvc["⚙️ Bid Service<br/>(+ L1 Cache)"]
    Edge --> SSE["📡 SSE Gateways<br/>(Throttled Fan-Out)"]
    BidSvc --> RedisP[("⚡ Redis Primary<br/>(Lua + WAIT / AOF)")]
    BidSvc --> RedisR[("⚡ Redis Replicas<br/>(Read Snapshots)")]
    RedisP -.->|"Coalesced Pub/Sub"| SSE
    BidSvc --> Kafka["📨 Kafka<br/>(Events + Saga)"]
    Kafka --> Workers["🛠️ DB & Payment<br/>Saga Workers"]
    Workers --> DB[("🗄️ PostgreSQL<br/>(Primary + Replicas)")]

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Edge fill:#ede7f6,stroke:#4527a0,color:#311b92
    style BidSvc fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style SSE fill:#e0f7fa,stroke:#00838f,color:#006064
    style RedisP fill:#ffebee,stroke:#c62828,color:#b71c1c
    style RedisR fill:#fce4ec,stroke:#ad1457,color:#880e4f
    style Kafka fill:#fff8e1,stroke:#f9a825,color:#f57f17
    style Workers fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style DB fill:#fff3e0,stroke:#ef6c00,color:#e65100
```
- **Block Explanation (What Each Block Adds):**
  - **CDN & Edge Rate Limiter:** Serves static item metadata and images from S3/CDN, while enforcing token-bucket rate limits (`429`) per user and IP to stop bid bots before they hit core compute.
  - **L1 Cache & Redis Read Replicas:** Separates the high-fanout read path from the single-shard write path. Short-TTL (`500 ms`) L1 in-memory caches on API nodes and Redis Read Replicas absorb viral `GET` spikes without touching the write primary.
  - **Durability Guards (`WAIT` / AOF) & Coalesced SSE Fan-Out:** Redis Primary uses AOF (`everysec`) plus synchronous replica acknowledgment (`WAIT`)—or a Kafka-first partitioned single-writer log—so an accepted bid is never lost if a node crashes. SSE Gateways coalesce rapid bursts (emitting at most `5-10` ticks/sec per hot auction) to protect browser and network bandwidth.
  - **Payment Saga & Multi-Region Routing:** Downstream closing triggers an idempotent Kafka-backed Payment Saga with circuit breakers. For multi-region deployments, reads and SSE are served from edge regions, while writes for a given `auction_id` route to a single home region to preserve strict linearizability.

| HLD Version | What Changed | Bottleneck Solved | Trade-Off Added |
| :--- | :--- | :--- | :--- |
| **V1: Simple** | Single API + PostgreSQL OCC + 1-min Cron | None (baseline MVP) | OCC retry storms on hot items; polling stampede; 60s close drift |
| **V2: Better** | Added Redis Lua + Kafka + SSE + ZSET Timer | Eliminated DB contention, polling QPS, and close drift | Eventual DB persistence; must protect against Redis node crash |
| **V3: Enhanced** | Added CDN, L1/Read Replicas, `WAIT`/AOF, Coalesced SSE, Rate Limits | Absorbs viral read/SSE storms, bot floods, and node failures | Higher operational complexity and slight read staleness (`~500 ms`) |

### Step-by-Step Data Flow
1. **Write Flow (Bid Placement):** The bidder sends `POST /v1/auctions/{id}/bids` with an `Idempotency-Key`. After passing edge rate limiting and JWT authentication, the Bid Service checks the Redis idempotency cache; if found, it returns the cached `200 OK` result immediately. Otherwise, it invokes the atomic Lua script on the Redis shard owning `auction_id`. The script verifies the auction is `ACTIVE`, checks `now_ms < end_time_ms`, validates `amount_cents >= current_high_cents + min_increment_cents`, extends `end_time_ms` if inside the anti-sniping window, updates the hash, and waits for replica acknowledgment (`WAIT`). Finally, the service publishes `BidAccepted` to Kafka (for durable PostgreSQL persistence) and broadcasts the new price to Redis Pub/Sub before returning `201 Created`.
2. **Real-Time Stream Flow:** Watchers open `GET /v1/auctions/{id}/stream`, establishing a long-lived HTTP/2 SSE connection to an SSE Gateway. The gateway subscribes to `auction:updates:{id}` on Redis Pub/Sub. When a `BidAccepted` event arrives, the gateway coalesces rapid bursts and pushes a lightweight `bid_update` frame to all connected watchers within `500 ms`.
3. **Read Flow (Snapshot):** When a user loads an auction page, static images load from the CDN, while `GET /v1/auctions/{id}` hits the API node's `500 ms` L1 cache or a Redis Read Replica, falling back to PostgreSQL read replicas only for cold or archived auctions.
4. **Closing Flow:** Distributed Timer Workers poll the `auctions:closing` Redis ZSET for scores `<= now_ms`. A worker executes an atomic Lua transition (`ACTIVE -> CLOSED`) on the auction hash, updates PostgreSQL (`WHERE status = 'ACTIVE'`), and publishes `AuctionClosed` to Kafka so the Payment Saga can charge the winner.

---

## 5. Deep Dives (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Our Version 3 architecture handles the happy path cleanly. Now let's zoom into the three hardest bottlenecks an interviewer will probe: how we handle extreme write contention on a single auction, why SSE beats WebSockets here, and how we guarantee exact, race-free closing."*

### Deep Dive 1: Dealing with Contention on Hot Auctions
- **The Challenge:** Globally, `2,300` Write QPS is easy for a single database. However, in auctions, traffic is heavily skewed: `500` concurrent bids can hit a single `auction_id` in the last 5 seconds. Standard database locking either blocks connections or causes livelock retries.

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Option A: Pessimistic Locking (`SELECT ... FOR UPDATE`)** | Zero wasted retries; simple ACID semantics inside SQL. | Holds row locks across network round-trips; exhausts DB connection pools under bursts. | ❌ Too slow under hot-item skew |
| **Option B: Optimistic Locking (OCC via `version` column)** | Lock-free reads; works great for 99% of low-contention auctions. | Causes catastrophic retry storms when hundreds of bids hit one row simultaneously. | ⚠️ Good for DB durability, bad for hot path |
| **Option C: Single-Writer Serialization (Redis Lua / Partitioned Actor)** | Single-threaded atomic execution in `~1-2 ms`; zero lock contention; handles anti-sniping atomically. | Requires replication/AOF or Kafka-first WAL to prevent data loss on crash. | ✅ **Chosen** (Hot-path gatekeeper) |

- **How It Works:** By routing all mutations for a given `auction_id` to a single Redis shard (or a single-writer partitioned actor), concurrency is turned into sequential execution in memory. The Lua script performs the entire read-validate-write cycle in one atomic step, meaning there are zero locks to contend over and zero retry loops. PostgreSQL still enforces `UNIQUE (bidder_id, idempotency_key)` and OCC `version` checks when Persistence Workers flush the Kafka stream to disk.

### Deep Dive 2: Real-Time Updates at Scale (Polling vs. WebSockets vs. SSE)
- **The Challenge:** When a viral auction receives a new bid, `10,000 - 50,000` watchers expect their UI to update within `500 ms`.

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Option A: Short / Long Polling** | Stateless and trivial to deploy behind standard LBs. | Wastes CPU/bandwidth on empty responses or causes connection churn. | ❌ Fails at 50K watchers |
| **Option B: WebSockets** | Full-duplex bidirectional channel; supports binary frames. | Sticky stateful connections complicate L4/L7 load balancing and proxies; overkill for read-only ticks. | ⚠️ Unnecessary complexity |
| **Option C: Server-Sent Events (SSE) over HTTP/2** | Purpose-built for server-to-client push; multiplexes over HTTP/2; native `Last-Event-ID` reconnect. | Text-only (UTF-8 JSON); requires graceful connection draining during deploys. | ✅ **Chosen** |

- **How It Works:** Watchers only *receive* price updates over the stream, while bids are sent infrequently as standard `POST` requests. SSE over HTTP/2 eliminates the legacy browser 6-connection limit, works seamlessly through corporate firewalls, and automatically reconnects with `Last-Event-ID` if a mobile user briefly drops signal.

### Deep Dive 3: Exact Auction Closing, Anti-Sniping & Idempotent Settlement
- **The Challenge:** Closing an auction cannot rely on a coarse 1-minute cron job, especially when anti-sniping rules extend `end_time` by 60 seconds if a bid arrives in the final 10 seconds. Furthermore, a bid arriving at `end_time - 1 ms` must never race with the close worker.

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Option A: Periodic DB Cron Sweeper** | Simple to implement. | Introduces seconds to minutes of drift; heavy index scans on `auctions`. | ❌ Unacceptable drift |
| **Option B: Redis ZSET (`auctions:closing`) + Timer Workers** | Sub-second precision; `O(log N)` `end_time` updates on anti-sniping; `ZRANGEBYSCORE` fetches only due items. | Multiple timer workers must avoid closing the same auction twice. | ✅ **Chosen** |

- **How It Works:** Both `PlaceBid` and `CloseAuction` execute as Lua scripts on the **same Redis shard** owning `auction_id`. Because Redis executes Lua scripts atomically, whichever arrives first wins cleanly: if `PlaceBid` runs first and is inside the anti-sniping window, it extends `end_time_ms` in both the hash and the `auctions:closing` ZSET. If `CloseAuction` runs first, it flips `status` to `CLOSED`, and any subsequent bid is rejected with `409 Conflict (AUCTION_CLOSED)`. The worker then runs an idempotent SQL update (`WHERE status = 'ACTIVE'`) and emits `AuctionClosed` to Kafka to start the Payment Saga.

---

## 6. Failure Modes & Graceful Degradation

| Component Failure | Impact on Users | Mitigation / Fallback |
| :--- | :--- | :--- |
| **Redis Primary Crash Before Async Persistence** | A bid accepted in Lua and shown via SSE could be lost before reaching Kafka/PostgreSQL. | Configure Redis AOF (`everysec`) + synchronous replica `WAIT` before returning `201 Created`, or write-ahead to Kafka first via a partitioned single-writer consumer. |
| **SSE Fan-Out Storm on Viral Auction** | `50K` watchers multiplied by `200` bids/sec (`10M` msgs/sec) can saturate SSE gateway NICs and freeze browsers. | Apply **event coalescing / throttling** at the SSE Gateway (emit at most every `100-200 ms` with the latest `current_high_cents`, always flushing `CLOSED` immediately). |
| **Split-Brain / Late Bid Race During Closing** | A bid arriving at `end_time - 1 ms` races with the Close Worker firing at `end_time`. | Route both operations through the single-authority Redis Lua script checking `now_ms < end_time_ms` and `status == 'ACTIVE'` atomically. |
| **Kafka / Persistence Worker Lag** | Bid history in PostgreSQL lags behind live Redis state; settlement emails delay slightly. | Keep live `GET` snapshots on Redis Read Replicas; scale Kafka consumer partitions horizontally and alert on consumer lag. |

---

## 7. Common Follow-Up Curveballs ("What If?" Q&A)

1. **What if we need Proxy / Auto-Bidding (a user sets a max bid of 500 USD and the system bids the minimum increment automatically)?**
   - *Answer:* We store `max_proxy_cents` and `proxy_bidder_id` privately inside the Redis hash and an encrypted PostgreSQL column, never exposing them in `GET` or SSE payloads. When a new bid `B` arrives, the Lua script compares `B` against `max_proxy_cents`: if `B <= max_proxy_cents`, the existing proxy holder automatically retains the lead at `min(max_proxy_cents, B + min_increment_cents)` (with ties broken in favor of the earlier proxy bidder), and only the new visible `current_high_cents` is broadcast.
2. **What if one celebrity auction overwhelms a single Redis shard (hot-key problem)?**
   - *Answer:* We decouple the **write path** from the **read and fan-out paths**. A single Redis shard can easily serialize `10,000+` Lua bid ops/sec for one `auction_id`, so writes stay fast on the primary shard. Meanwhile, `50,000` watchers never touch that primary shard: `GET` snapshots are served from L1 caches and Redis Read Replicas, and SSE Gateways fan out via sharded Pub/Sub or Kafka.
3. **What if the winning bidder's payment fails after the auction closes?**
   - *Answer:* We model settlement as an explicit Saga state machine (`CLOSED -> PAYMENT_PENDING -> SETTLED | PAYMENT_FAILED`) rather than ever reverting a `CLOSED` auction back to `ACTIVE`. If payment fails after retries, the system can trigger a time-bounded "Second-Chance Offer" to the runner-up bidder or relist the item, while flagging the defaulting buyer's account.

> [!TIP]
> **Senior Signals vs. Red Flags**
> - **✅ Senior Signal:** Immediately separates the linearizable, single-writer write path per `auction_id` from the eventually consistent, throttled SSE/read fan-out path; explains *why* Optimistic Locking fails under hot-item bursts and pivots to Redis Lua; uses integer `cents`, `Idempotency-Key`, `409 Conflict`, and SSE over HTTP/2.
> - **❌ Red Flag:** Using `SELECT ... FOR UPDATE` or unguarded `READ -> CHECK -> WRITE` in SQL for viral auctions; storing currency as `FLOAT`/`DOUBLE`; polling PostgreSQL every second from 50,000 browsers; or ignoring race conditions between late bids and the closing job.
