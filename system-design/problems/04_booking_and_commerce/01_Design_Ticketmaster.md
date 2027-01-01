# 🏗️ System Design Practice Worksheet: Design Ticketmaster

> **Category:** Booking & Commerce | **Difficulty:** Hard | **Timebox:** 45 Minutes
> **Primary Patterns:** Dealing with Contention, Distributed Locks, Virtual Waiting Room, SSE

---

## 1. Requirements (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Ticketmaster looks like a standard e-commerce catalog on the surface, but it is actually one of the hardest concurrency problems in distributed systems. When a major stadium tour goes on sale, millions of users compete for a few thousand specific seats in the exact same second. Before drawing any boxes, I need to separate the high-read browsing path from the ultra-high-contention seat-locking and payment path, and lock down our consistency guarantees."*

Unlike a typical retail store where thousands of shoppers can buy from a single restockable SKU count, Ticketmaster is fundamentally a **hot-seat contention problem**. Every seat is a unique physical asset that can belong to at most one buyer, and during a stadium tour drop millions of people race for the exact same rows at the exact same second. Two everyday analogies make the core architecture click right away: the **Virtual Waiting Room** works like a velvet-rope nightclub queue that only lets a manageable group through the door at a time so the lobby never gridlocks, while **Redis TTL seat holds** work like a timed fitting-room tag that lets a shopper try on an item for 10 minutes and automatically returns it to the rack if they walk away without paying.

### Functional Requirements
1. **Event Search & Discovery:** Users can search for upcoming events by keyword, artist, venue, or date, and inspect event details alongside an interactive venue seating map.
2. **Virtual Waiting Room (Flash Sales):** For high-demand on-sale drops, incoming users are placed into a fair First-In, First-Out (FIFO) queue before they are admitted to view live seat availability and book tickets.
3. **Seat Selection & Temporary Hold:** Users can select specific seats (up to a per-order cap of 6–8 tickets) and place a temporary 10-minute hold on them while completing checkout.
4. **Checkout & Payment:** Users submit payment details within the 10-minute hold window; once payment settles, the system atomically finalizes the booking and issues digital tickets.
5. **Real-Time Seat Map Updates:** Connected shoppers see seat availability transitions (`AVAILABLE` -> `HELD` -> `BOOKED`) in near real time without manually refreshing the page.

- **Out of Scope:** User authentication and identity management, secondary ticket resale marketplaces, dynamic surge pricing engines, and venue onboarding admin dashboards.

### Non-Functional Requirements
| Requirement | Target / Expectation | Why It Matters for Design |
| :--- | :--- | :--- |
| **Scale** | ~100M MAU, ~10M DAU; 2,000 baseline read QPS, spiking to 100,000–500,000 read QPS and 5,000–10,000+ write QPS during flash drops | A single database cannot absorb 500,000 QPS or millions of simultaneous shoppers hammering the same `event_id`; we must offload static maps to a CDN and shape write bursts with a waiting room. |
| **Consistency vs. Availability** | **Strict Consistency** (CP) for seat ownership and booking; **High Availability** (AP, `99.99%`) for event search and browsing | Under no circumstances can the same seat be sold to two users (zero double-booking). Meanwhile, browsing and discovery must stay online even if checkout is actively shedding load. |
| **Latency** | `< 100 ms` p99 for event search and browsing; `< 200 ms` p99 for seat lock acquisition | Fast lock responses give users immediate feedback when a seat is already taken, preventing frustration and duplicate retry storms. |
| **Durability & Fairness** | Zero lost confirmed bookings; strict FIFO admission ordering and bot/scalper resistance | Financial transactions and issued tickets must be durably persisted in an ACID ledger, while rate limiting and WAF rules stop automated bots from hoarding inventory. |

### Back-of-the-Envelope Estimation (Only What Drives Design)
- **Read QPS (Baseline vs. Flash Drop):** Baseline browsing sits around ~2,000 QPS. During a stadium tour drop (50,000–80,000 seats with 1M–5M concurrent users arriving in the first 60 seconds), seat map and metadata refreshes surge to **100,000–500,000 QPS**. This immediately tells us that static venue layouts (`50–200 KB` SVG/JSON blobs) must be served from a **CDN**, and live seat statuses must be pushed via **SSE** rather than polled from the database.
- **Write QPS (Peak Reservation Attempts):** Up to **5,000–10,000+ QPS** of concurrent seat-hold requests hit the booking tier during a drop. Passing 10,000 concurrent row locks directly to PostgreSQL would exhaust connection pools, so we need an in-memory **Redis lock layer** and a **Virtual Waiting Room** to throttle writes to what the database can safely commit.
- **Storage (5-Year / Multi-Year Inventory):** With ~100,000 active events per year and up to ~50,000 seats per major event, multi-year retention accumulates **1B–5B `tickets` rows**. At roughly 200–400 bytes per row with indexes, that requires **500 GB – 2 TB** in PostgreSQL—small enough to fit comfortably on a relational cluster, and cleanly **shardable by `event_id`** when hot events need isolation.

---

## 2. Core Entities (~4 minutes)

> 💭 **Thinking Out Loud:**
> *"Now that we know our scale and strict consistency requirements, let's model the core entities. The critical insight here is separating durable financial truth from ephemeral contention state. PostgreSQL will hold our relational entities—venues, events, individual tickets, and confirmed bookings—with database-level unique constraints as our final safety net. Redis will hold our short-lived 10-minute seat locks and the waiting room queue."*

Separating **durable financial truth (PostgreSQL)** from **ephemeral lock state (Redis)** is the single most important data-modeling decision in this system. Ephemeral state changes tens of thousands of times per second and is safe to lose or expire—just like a paper fitting-room tag, a 10-minute hold only reserves your place while you head to checkout, so keeping it in fast in-memory Redis keeps write storms off the database. Durable financial truth, by contrast, is the cash-register receipt: once money changes hands, a booking must survive node crashes, failovers, and network retries without ever issuing the same seat twice, which is why PostgreSQL enforces ACID transactions and a partial unique index as the final authority.

| Entity | Key Fields | Storage & Notes |
| :--- | :--- | :--- |
| **`User`** | `user_id`, `email`, `full_name`, `created_at` | PostgreSQL. Represents registered ticket buyers. |
| **`Venue`** | `venue_id`, `name`, `city`, `country`, `seat_map_url` | PostgreSQL + S3/CDN. `seat_map_url` points to the static SVG/JSON geometry blob cached at the edge. |
| **`Event`** | `event_id`, `venue_id`, `title`, `category`, `starts_at`, `on_sale_at`, `is_high_demand` | PostgreSQL + Elasticsearch (via CDC). `is_high_demand` flags events that activate the Virtual Waiting Room. |
| **`Ticket`** | `ticket_id`, `event_id`, `section`, `row_label`, `seat_number`, `price_cents`, `status`, `version` | PostgreSQL (sharded by `event_id` at scale). Represents one physical seat for one specific event (`AVAILABLE`, `HELD`, `BOOKED`). |
| **`Booking`** | `booking_id`, `user_id`, `event_id`, `total_cents`, `status`, `idempotency_key`, `payment_intent_id`, `expires_at` | PostgreSQL. Tracks the checkout lifecycle (`PENDING`, `CONFIRMED`, `EXPIRED`, `CANCELLED`). |
| **`BookingItem`** | `booking_id`, `ticket_id`, `price_cents` | PostgreSQL. Join table linking a booking to its 1..N held or purchased seats. |
| **`Ephemeral Lock & Queue`** | `lock:seat:{event_id}:{ticket_id}`, `queue:event:{event_id}`, `admitted:event:{event_id}` | Redis. Holds 10-minute TTL seat locks (`SET NX EX 600`), FIFO waiting room `ZSET`, and active shopper counters. |

### Concrete Schema & Indexes
```sql
CREATE TABLE users (
    user_id         BIGSERIAL PRIMARY KEY,
    email           VARCHAR(255) UNIQUE NOT NULL,
    full_name       VARCHAR(255) NOT NULL,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE venues (
    venue_id        BIGSERIAL PRIMARY KEY,
    name            VARCHAR(255) NOT NULL,
    city            VARCHAR(100) NOT NULL,
    country         VARCHAR(100) NOT NULL,
    seat_map_url    TEXT NOT NULL -- Static SVG/JSON layout on S3/CDN
);

CREATE TABLE events (
    event_id        BIGSERIAL PRIMARY KEY,
    venue_id        BIGINT NOT NULL REFERENCES venues(venue_id),
    title           VARCHAR(255) NOT NULL,
    category        VARCHAR(50) NOT NULL,
    starts_at       TIMESTAMPTZ NOT NULL,
    on_sale_at      TIMESTAMPTZ NOT NULL,
    is_high_demand  BOOLEAN NOT NULL DEFAULT FALSE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Individual seat inventory per event (partitioned/sharded by event_id at scale)
CREATE TABLE tickets (
    ticket_id       BIGSERIAL PRIMARY KEY,
    event_id        BIGINT NOT NULL REFERENCES events(event_id),
    section         VARCHAR(50) NOT NULL,
    row_label       VARCHAR(20) NOT NULL,
    seat_number     VARCHAR(20) NOT NULL,
    price_cents     INT NOT NULL,
    status          VARCHAR(20) NOT NULL DEFAULT 'AVAILABLE', -- AVAILABLE, HELD, BOOKED
    version         INT NOT NULL DEFAULT 0, -- Optimistic concurrency control
    UNIQUE (event_id, section, row_label, seat_number)
);

CREATE TABLE bookings (
    booking_id        UUID PRIMARY KEY,
    user_id           BIGINT NOT NULL REFERENCES users(user_id),
    event_id          BIGINT NOT NULL REFERENCES events(event_id),
    total_cents       INT NOT NULL,
    status            VARCHAR(20) NOT NULL, -- PENDING, CONFIRMED, EXPIRED, CANCELLED
    idempotency_key   VARCHAR(128) UNIQUE NOT NULL,
    payment_intent_id VARCHAR(128),
    expires_at        TIMESTAMPTZ NOT NULL,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE booking_items (
    booking_id      UUID NOT NULL REFERENCES bookings(booking_id),
    ticket_id       BIGINT NOT NULL REFERENCES tickets(ticket_id),
    price_cents     INT NOT NULL,
    PRIMARY KEY (booking_id, ticket_id)
);

-- 1. Fast seat map availability fetch per event
CREATE INDEX idx_tickets_event_status ON tickets (event_id, status);

-- 2. Structural DB-level guard: a ticket can only be BOOKED once
CREATE UNIQUE INDEX idx_unique_booked_ticket
    ON tickets (ticket_id)
    WHERE status = 'BOOKED';

-- 3. Expiry sweeper / background reconciliation index
CREATE INDEX idx_bookings_pending_expiry
    ON bookings (expires_at)
    WHERE status = 'PENDING';
```

In Redis, we store three lightweight ephemeral structures:
- **Distributed Seat Lock:** `lock:seat:{event_id}:{ticket_id}` storing `{user_id}:{booking_id}` with `SET ... NX EX 600` (10-minute TTL).
- **Virtual Waiting Room Queue:** `queue:event:{event_id}` as a Redis `ZSET`, where the score is the arrival timestamp in milliseconds and the member is `user_id`.
- **Admission Counter:** `admitted:event:{event_id}` tracking how many active shoppers are currently inside the booking flow.

---

## 3. API / System Interface (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Next, I will map every functional requirement to a clean REST or SSE endpoint. Notice two critical protections on our mutating endpoints: every hold and confirmation request carries an `Idempotency-Key` so network retries never create duplicate charges or bookings, and high-demand booking calls require a signed `X-Admission-Token` issued by the Virtual Waiting Room."*

### Endpoint 1: Search Events
```http
GET /v1/events/search?q=coldplay&city=london&cursor=eyJpZCI6MTA1fQ==
```
- **Purpose:** Queries Elasticsearch for matching events with cursor-based pagination.
- **Status Codes:** `200 OK`, `400 Bad Request` (invalid query params), `429 Too Many Requests`.

### Endpoint 2: Enter Virtual Waiting Room
```http
POST /v1/waiting-room/{eventId}/enter
Authorization: Bearer <jwt>

-> 202 Accepted
{
  "queuePosition": 14250,
  "estimatedWaitSeconds": 420
}
```
- **Purpose:** Places the user into the FIFO `ZSET` for a high-demand event and returns their initial queue position.
- **Status Codes:** `202 Accepted`, `429 Too Many Requests` (bot or rate-limit block).

### Endpoint 3: Fetch Live Seat Availability
```http
GET /v1/events/{eventId}/seats
Authorization: Bearer <jwt>
X-Admission-Token: <signed-jwt>

-> 200 OK
{
  "eventId": 9821,
  "seatMapUrl": "https://cdn.example.com/venues/wembley-v4.json",
  "seats": [
    { "ticketId": 5001, "section": "A1", "row": "3", "seat": "12", "priceCents": 15000, "status": "AVAILABLE" }
  ]
}
```
- **Purpose:** Returns current seat statuses, which the client merges with the static geometry fetched from the CDN.
- **Status Codes:** `200 OK`, `403 Forbidden` (missing or expired admission token), `404 Not Found`, `429 Too Many Requests`.

### Endpoint 4: Subscribe to Real-Time Updates (SSE)
```http
GET /v1/events/{eventId}/updates
Accept: text/event-stream
Authorization: Bearer <jwt>

-> 200 OK (text/event-stream)
id: 99412
event: seat_delta
data: {"ticketId": 5001, "status": "HELD"}
```
- **Purpose:** Streams live seat availability deltas (`HELD`, `AVAILABLE`, `BOOKED`) and waiting room queue position updates to the client.
- **Status Codes:** `200 OK` (long-lived stream), `429 Too Many Requests`.

### Endpoint 5: Hold Seats (10-Minute Temporary Lock)
```http
POST /v1/bookings/hold
Authorization: Bearer <jwt>
X-Admission-Token: <signed-jwt>
Idempotency-Key: 7c9e6679-7425-40de-944b-e07fc1f90ae7

{
  "eventId": 9821,
  "ticketIds": [5001, 5002]
}

-> 201 Created
{
  "bookingId": "b8f1a2c3-...",
  "status": "PENDING",
  "expiresAt": "2026-12-22T17:20:00Z",
  "totalCents": 30000
}
```
- **Purpose:** Atomically locks 1..N seats in Redis for 10 minutes and creates a `PENDING` booking record.
- **Status Codes:** `201 Created`, `403 Forbidden` (invalid/expired admission token), `409 Conflict` (one or more seats already held or booked), `413 Payload Too Large` (exceeds max seats per order, e.g. > 8), `429 Too Many Requests`.

### Endpoint 6: Confirm Booking & Payment Webhook
```http
POST /v1/bookings/{bookingId}/confirm
Authorization: Bearer <jwt>
Idempotency-Key: 2f4a8b10-9c31-4e21-88a2-1190c3d2e4f1

{
  "paymentMethodId": "pm_1Qabc..."
}

-> 200 OK
{
  "bookingId": "b8f1a2c3-...",
  "status": "CONFIRMED"
}
```
- **Purpose:** Initiates payment with Stripe/gateway using the held booking. Additionally, `POST /v1/payments/webhook` (verified via `Stripe-Signature`) receives asynchronous payment confirmation and idempotently finalizes the booking.
- **Status Codes:** `200 OK`, `402 Payment Required` (card declined), `409 Conflict` (10-minute hold expired), `429 Too Many Requests` (`400 Bad Request` on invalid webhook signature).

---

## 4. High-Level Design & Data Flow (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Let's evolve our architecture across three clear stages. First, we will build a simple baseline that satisfies all functional requirements for a small local concert. Then, we will upgrade the core to survive a 100x–1000x flash sale using a Virtual Waiting Room, Redis distributed locks, and SSE. Finally, we will harden it for production with edge bot protection, event-based sharding, and durable payment reconciliation."*

Walking through three architecture versions makes it easy to explain *why* each component earns its place instead of dumping boxes onto the whiteboard. Version 1 proves the core booking flow with a single PostgreSQL database, which immediately reveals two flash-sale bottlenecks: thousands of contending `FOR UPDATE` row locks starving the database connection pool and constant client polling hammering the primary with read traffic. Version 2 removes those bottlenecks by offloading static venue maps to a CDN, decoupling search into Elasticsearch, smoothing arrival bursts with the velvet-rope Virtual Waiting Room, moving hot seat locks into Redis TTL memory, and replacing polling with Server-Sent Events. Version 3 hardens the scaled core for real-world production by filtering scalper bots at the edge WAF, sharding Redis and PostgreSQL by `event_id` so one viral drop cannot noisy-neighbor smaller events, isolating slow payment calls behind an outbox and dead-letter queue, and running a reconciliation sweeper so abandoned seats always return to inventory.

### Version 1: Simple (Baseline MVP)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Client["📱 Client"] --> LB["⚖️ Load Balancer"]
    LB --> API["⚙️ Monolithic API"]
    API --> DB[("🗄️ PostgreSQL")]
    API --> Pay["💳 Payment Gateway"]

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style LB fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style API fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style DB fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Pay fill:#fce4ec,stroke:#c2185b,color:#880e4f
```

#### Block Explanation
- **Client & Load Balancer:** Users hit the load balancer, which distributes REST requests across stateless instances of our monolithic API.
- **Monolithic API:** Handles event search, seat map queries, temporary holds, and checkout orchestration. It acquires seat holds directly in PostgreSQL using `SELECT ... FOR UPDATE` or conditional `UPDATE tickets SET status = 'HELD' WHERE status = 'AVAILABLE'`, while clients poll `GET /seats` every 2 seconds for updates.
- **PostgreSQL & Payment Gateway:** A single PostgreSQL primary stores all events, tickets, and bookings, and the API calls the external payment gateway synchronously during checkout.
- **Where V1 Breaks:** Under a flash sale, thousands of concurrent `FOR UPDATE` queries pile up on the same hot `tickets` rows, exhausting the database connection pool and crashing PostgreSQL. Simultaneously, 1M clients polling `GET /seats` every 2 seconds generate 500,000 QPS of read amplification directly against the primary database, and unthrottled thundering-herd traffic overwhelms the API tier before users even select seats.

### Version 2: Better (Scaled Core)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Client["📱 Client"] --> CDN["🌐 CDN + S3 Maps"]
    Client --> GW["🚪 API Gateway"]
    GW --> WR["⏳ Waiting Room (Redis ZSET)"]
    GW --> Book["🎟️ Booking Service"]
    Book --> RLock[("⚡ Redis Locks (TTL)")]
    Book --> DB[("🗄️ PostgreSQL")]
    Book --> SSE["📡 SSE + Redis Pub/Sub"]
    DB -.->|"CDC"| ES[("🔍 Elasticsearch")]

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style CDN fill:#e0f7fa,stroke:#00838f,color:#006064
    style GW fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style WR fill:#fff8e1,stroke:#f9a825,color:#f57f17
    style Book fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style RLock fill:#ffebee,stroke:#c62828,color:#b71c1c
    style DB fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style SSE fill:#ede7f6,stroke:#4527a0,color:#311b92
    style ES fill:#e8eaf6,stroke:#283593,color:#1a237e
```

#### Block Explanation
- **CDN + S3 Maps:** Offloads static venue SVG/JSON seating geometry (`50–200 KB`) completely to the edge, eliminating origin traffic for map layouts.
- **Elasticsearch + CDC (Debezium):** Streams event updates from PostgreSQL via Change Data Capture into Elasticsearch, decoupling fuzzy event search from the transactional database.
- **Virtual Waiting Room (Redis `ZSET`):** Intercepts flash-sale traffic at the API Gateway, queues users fairly by arrival timestamp, and drips out signed **Admission JWTs** at a controlled rate the Booking Service can comfortably absorb.
- **Booking Service + Redis Locks (`SET NX EX 600`):** Resolves seat-hold contention in sub-millisecond memory. Losing contenders are rejected with `409 Conflict` immediately without touching PostgreSQL, and abandoned holds automatically expire after 10 minutes via Redis TTL.
- **SSE + Redis Pub/Sub:** Replaces 2-second client polling with lightweight, unidirectional Server-Sent Events, pushing seat state deltas (`HELD`, `AVAILABLE`, `BOOKED`) and queue position updates in real time.

### Version 3: Enhanced (Production / Staff-Level)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 14}}}%%
flowchart LR
    Client["📱 Client"] --> WAF["🛡️ Edge WAF / Bot Shield"]
    WAF --> GW["🚪 Multi-AZ Gateway"]
    GW --> WR["⏳ Sharded Waiting Room"]
    GW --> Book["🎟️ Booking Service"]
    Book --> RClus[("⚡ Sharded Redis Locks")]
    Book --> DB[("🗄️ Sharded Postgres + Replicas")]
    Book --> PayOrch["💳 Payment Orchestrator + DLQ"]
    Sweep["🧹 Reconciliation Sweeper"] --> DB
    PayOrch -.->|"Webhook / Outbox"| Book

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style WAF fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style GW fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style WR fill:#fff8e1,stroke:#f9a825,color:#f57f17
    style Book fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style RClus fill:#ffebee,stroke:#c62828,color:#b71c1c
    style DB fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style PayOrch fill:#e0f2f1,stroke:#00695c,color:#004d40
    style Sweep fill:#eceff1,stroke:#455a64,color:#263238
```

#### Block Explanation
- **Edge WAF & Bot Shield:** Runs Cloudflare/AWS Shield rate limiting, CAPTCHA challenges, and device attestation at the network edge to block scalper bots and burst floods before they consume waiting room slots.
- **Event-Based Sharding (Redis Cluster & PostgreSQL):** Partitions both Redis lock slots and PostgreSQL `tickets` tables by `event_id` (and by `{event_id}:{section}` for mega-events), isolating stadium drops so one viral on-sale never degrades normal events.
- **Payment Orchestrator + Outbox / DLQ:** Decouples slow external payment gateway calls from database locks using `Idempotency-Key`, transactional outbox records, and dead-letter queues (DLQ) for failed webhook retries, guaranteeing exactly-once ticket issuance.
- **Reconciliation Sweeper:** Runs periodically against `idx_bookings_pending_expiry` (`WHERE status = 'PENDING' AND expires_at < NOW()`) to clean up orphaned holds if a Redis keyspace notification is missed, ensuring abandoned seats reliably return to `AVAILABLE`.

| HLD Version | What Changed | Bottleneck Solved | Trade-Off Added |
| :--- | :--- | :--- | :--- |
| **V1: Simple** | Monolithic API + single PostgreSQL DB with `FOR UPDATE` | None (baseline MVP) | Connection pool exhaustion and DB crash under flash-sale contention and polling |
| **V2: Better** | Added CDN, Elasticsearch, Waiting Room (`ZSET`), Redis TTL locks, and SSE | Eliminates read amplification, thundering herd, and DB lock contention | Dual-state coordination between Redis locks and PostgreSQL; requires admission token verification |
| **V3: Enhanced** | Added Edge WAF, `event_id` sharding, Payment Orchestrator + DLQ, and Reconciliation Sweeper | Prevents noisy-neighbor shard saturation, bot hoarding, and orphaned `PENDING` bookings | Higher operational complexity across sharded clusters and async payment reconciliation |

### Step-by-Step Data Flow
1. **Write Flow (Waiting Room -> Hold -> Payment):** When a user clicks "Buy Tickets" on a high-demand event, they first call `POST /v1/waiting-room/{eventId}/enter`, passing the Edge WAF and entering the Redis `ZSET` queue. Once they reach the front, the Waiting Room issues a short-lived signed `X-Admission-Token`. The user selects seats and calls `POST /v1/bookings/hold` with an `Idempotency-Key`. The Booking Service executes an atomic Redis Lua script to `SET NX EX 600` on all requested seat keys; if all succeed, it inserts a `PENDING` booking in PostgreSQL, updates `tickets.status = 'HELD'`, and publishes a `seat_delta` event to Redis Pub/Sub so SSE clients see the seats turn unavailable. Finally, the user submits payment via `POST /v1/bookings/{bookingId}/confirm`; upon receiving the verified Stripe webhook, the Booking Service runs an ACID transaction in PostgreSQL verifying `expires_at > NOW()`, flips `tickets.status` to `BOOKED` (protected by `idx_unique_booked_ticket`), marks the booking `CONFIRMED`, and emits a `BOOKED` delta over SSE.
2. **Read Flow (Discovery & Live Seat Map):** When a user searches for an event via `GET /v1/events/search`, the API Gateway routes the query to Elasticsearch, returning paginated results in under 100 ms without touching PostgreSQL. When an admitted user opens the venue view, the browser downloads the static SVG/JSON seat geometry directly from the CDN, fetches the current seat availability snapshot from `GET /v1/events/{eventId}/seats` (served from Redis/read replicas), and opens a persistent `GET /v1/events/{eventId}/updates` SSE stream to receive incremental seat status changes in real time.

In an interview, explicitly calling out that **read-path handoff between static CDN seat geometry and live SSE status deltas** is an easy way to highlight a major scaling win. The heavy `50–200 KB` venue layout never changes during a sale, so the CDN absorbs nearly 100% of that bandwidth at the edge, while the origin only sends a compact initial status snapshot followed by tiny JSON deltas like `{"ticketId": 5001, "status": "HELD"}` whenever a seat actually changes state.

---

## 5. Deep Dives (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Now that the end-to-end architecture is clear, let's zoom into the three hardest engineering bottlenecks in Ticketmaster: resolving extreme seat contention without melting the database, shaping million-user traffic spikes fairly, and broadcasting live seat map updates to hundreds of thousands of shoppers."*

### Deep Dive 1: Handling Extreme Seat Contention (Locking Strategy)
- **The Challenge:** During a major on-sale, 50,000 users may click the exact same front-row seat within a few hundred milliseconds. We must guarantee that at most one user wins the temporary 10-minute hold, while the other 49,999 fail fast without overloading our durable database.

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Option A: Pessimistic DB Locking (`SELECT ... FOR UPDATE`)** | Strongest single-store ACID guarantee | Blocks DB worker threads on hot rows; exhausts connection pools under flash-sale load | ❌ Rejected |
| **Option B: Optimistic DB Locking (`version` column)** | No long-held DB row locks; simple SQL | Still routes 100% of losing write traffic to PostgreSQL; needs a cron job to expire holds | ❌ Rejected |
| **Option C: Redis Distributed Lock (`SET NX EX 600`) + Postgres Final Guard** | Sub-millisecond atomic resolution in memory; automatic TTL expiry; zero DB write amplification for losers | Dual-state coordination between Redis and Postgres | ✅ Chosen |

- **How It Works:** When a user requests a hold on 1..N seats, the Booking Service runs a **Redis Lua script** that checks and sets `lock:seat:{event_id}:{ticket_id}` for every requested seat atomically. Using a Lua script guarantees all-or-nothing acquisition: if 3 seats are free and the 4th is already locked, the script aborts without locking any seats and returns `409 Conflict` immediately. Redis handles this in memory in under a millisecond, shielding PostgreSQL from 99% of contention traffic. When the winner completes payment, PostgreSQL enforces the final durable guard (`UPDATE tickets SET status = 'BOOKED' WHERE ticket_id = $1 AND status != 'BOOKED'` backed by `idx_unique_booked_ticket`), ensuring double-booking is structurally impossible even if Redis experiences a failover.

### Deep Dive 2: Traffic Shaping via Virtual Waiting Room
- **The Challenge:** Even with Redis locks, allowing 2 million unthrottled browsers to load live seat maps and hammer checkout simultaneously will saturate network bandwidth, SSE fan-out servers, and payment gateways.

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Option A: API Gateway Rate Limiting Only (`429`s)** | Trivial to configure at the gateway | Unfair (rewards bots that spam retries) and creates a terrible user experience | ❌ Rejected |
| **Option B: Redis `ZSET` FIFO Queue + Signed Admission JWT** | Fair FIFO ordering; decouples waiting users from active shoppers; adaptive admission rate | Requires gateway verification of the signed `X-Admission-Token` on `/seats` and `/hold` | ✅ Chosen |

- **How It Works:** When `events.is_high_demand` is true, users are routed to `POST /v1/waiting-room/{eventId}/enter`, which executes `ZADD queue:event:{event_id} NX <timestamp_ms> <user_id>`. Waiting users stay on a lightweight waiting page receiving queue position updates via SSE. A background admission controller monitors the active shopper count (`admitted:event:{event_id}`) and checkout completion velocity, popping batches from the head of the `ZSET` (`ZPOPMIN`) and issuing each admitted user a short-lived (5–10 minute) **signed Admission JWT**. The API Gateway validates this signature statelessly before allowing access to `/seats` or `/bookings/hold`.

### Deep Dive 3: Real-Time Seat Map Updates
- **The Challenge:** A user staring at a static seat map will repeatedly try to book seats that were already taken 30 seconds ago, creating wasted lock attempts and a frustrating UX. We need to push updates to up to 100,000+ concurrent active shoppers.

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Option A: Short Polling (`GET /seats` every 2–5s)** | Stateless and easy to cache | Massive wasted bandwidth and 500k QPS spikes against backend APIs | ❌ Rejected |
| **Option B: WebSockets** | Full-duplex, low latency | Heavyweight stateful connections, sticky-session LB complexity, and unnecessary since clients only *receive* updates | ❌ Rejected |
| **Option C: Server-Sent Events (SSE) + Redis Pub/Sub** | Native HTTP/2 multiplexing, automatic browser reconnects (`Last-Event-ID`), lightweight unidirectional push | Requires horizontal fan-out via Redis Pub/Sub or Kafka; HTTP/1.1 connection limits (mitigated by HTTP/2) | ✅ Chosen |

- **How It Works:** Whenever a seat transitions (`AVAILABLE` -> `HELD`, `HELD` -> `AVAILABLE`, or `HELD` -> `BOOKED`), the Booking Service publishes a tiny JSON delta (`{ticketId, status}`) to a Redis Pub/Sub channel scoped to `event_id`. Stateless SSE edge nodes subscribe to active event channels and stream those deltas down to connected browsers over HTTP/2. If a client briefly disconnects, the browser automatically reconnects and sends `Last-Event-ID` so missed deltas can be replayed cleanly.

---

## 6. Failure Modes & Graceful Degradation

| Component Failure | Impact on Users | Mitigation / Fallback |
| :--- | :--- | :--- |
| **Redis Lock Primary Crash / Eviction** | A second user could acquire a Redis lock for a seat already being checked out by someone else | Configure `noeviction` on the lock cluster with AOF/replica sync; enforce the **PostgreSQL final guard** (`idx_unique_booked_ticket` + conditional `UPDATE`) at payment confirmation so double-booking is rejected and refunded. |
| **Payment Succeeds After 10-Min Hold Expires** | User clicks "Pay" at 09:59, gateway settles at 10:02 after Redis TTL expired and another user claimed the seat | Reject confirmation if `booking.expires_at < NOW()` or the seat is no longer held by this `booking_id`; trigger an **automatic idempotent refund** via the payment gateway and notify the user clearly. |
| **Lost Redis Expiry / Orphaned `PENDING` Booking** | User abandons checkout, Redis TTL expires, but a dropped keyspace notification leaves PostgreSQL thinking the booking is still `PENDING` | Never rely solely on fire-and-forget Redis Keyspace Notifications; run a periodic **Reconciliation Sweeper** querying `idx_bookings_pending_expiry` to mark expired rows `EXPIRED` and reset `tickets.status = 'AVAILABLE'`. |
| **PostgreSQL / Checkout Overload** | Checkout latency spikes or booking writes are temporarily throttled | **Split-plane degradation:** Keep Elasticsearch discovery, CDN venue maps, and the Virtual Waiting Room 100% available while tightening the admission drip rate into the Booking Service. |

---

## 7. Common Follow-Up Curveballs ("What If?" Q&A)

1. **What if a user selects 4 seats together, and 3 succeed in Redis but the 4th is already locked?**
   - *Answer:* Multi-seat holds must be strictly all-or-nothing so we never leave partial phantom holds. We execute the multi-key check-and-set inside a single **Redis Lua script** using `{event_id}` (or `{event_id}:{section}`) as the Redis Cluster hash tag so all seats in the request map to the same slot; if any of the 4 seats is locked, the script aborts without modifying any keys and returns `409 Conflict`.
2. **What if a single mega-event (like a Taylor Swift stadium tour) saturates one Redis shard or PostgreSQL shard?**
   - *Answer:* For Redis locks, shard by `{event_id}:{section}` or `{event_id}:{seat_id}` rather than hashing all 80,000 seats onto a single slot (keeping `{event_id}:{section}` as the hash tag preserves atomic multi-seat Lua holds within a section). For the Virtual Waiting Room and PostgreSQL, isolate mega-events onto dedicated queue partitions and dedicated DB shards so one viral drop never noisy-neighbors other events.
3. **How do you prevent scalper bots from hoarding all seats in the waiting room and holding them indefinitely?**
   - *Answer:* Layer four defenses: (1) Edge WAF + CAPTCHA/device attestation before issuing a waiting room entry, (2) strict per-account, per-IP, and per-payment-method ticket caps (`413`/`403` above 6–8 tickets), (3) short-lived signed Admission JWTs (5–10 minute validity), and (4) non-renewable 10-minute hold TTLs so bots cannot continuously extend locks.

> [!TIP]
> **Senior Signals vs. Red Flags**
> - **✅ Senior Signal:** Immediately identifies **extreme localized write contention** on a small inventory as the core problem, separates **ephemeral holds (Redis TTL + Lua)** from **durable financial truth (PostgreSQL ACID + partial unique index)**, handles async **payment webhooks + `Idempotency-Key` + expired-hold refunds**, and uses **CDN + SSE** instead of DB polling.
> - **❌ Red Flag:** Treats Ticketmaster like a generic CRUD app, relies on `SELECT ... FOR UPDATE` in PostgreSQL for 100k QPS flash sales, locks multi-seat requests in a loop without rollback, stores final ticket ownership only in Redis, or polls the primary database every second for seat maps.
