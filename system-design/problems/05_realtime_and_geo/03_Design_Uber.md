# 🏗️ System Design Practice Worksheet: Design Uber

> **Category:** Real-Time & Geo | **Difficulty:** Hard | **Timebox:** 45 Minutes
> **Primary Patterns:** Proximity / Geospatial Search, Real-Time Updates, State Matching, High-Frequency Writes

---

## 1. Requirements (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Before jumping into boxes and databases, I want to narrow down the scope so we build the right system for the next 40 minutes. Uber is fundamentally a real-time marketplace that connects moving supply with stationary demand, which means our hardest problems are ingesting millions of ephemeral GPS pings per second and matching riders to drivers without ever double-booking a car. Let me lock down the core user flows and scale targets first."*

### Functional Requirements
1. **Fare and ETA Estimation:** A rider enters a pickup and dropoff location to view upfront fare estimates, surge pricing multipliers, and estimated pickup times across available vehicle tiers (such as UberX, XL, and Black).
2. **Ride Request and Optimal Matching:** A rider requests a ride for a chosen vehicle tier, and the system matches them with an optimal nearby available driver while preventing multiple riders from claiming the same driver.
3. **Driver Availability and Dispatch:** Drivers can toggle between `ONLINE` and `OFFLINE` states, continuously stream their live GPS coordinates, and accept or decline incoming ride offers within a strict timeout window (for example, 15 seconds).
4. **Live Trip Tracking and Lifecycle Management:** Both the rider and the driver can track each other's real-time locations on a map and progress cleanly through the trip state machine (`REQUESTED -> MATCHED -> ARRIVING -> IN_PROGRESS -> COMPLETED / CANCELLED`).
- **Out of Scope:** User registration, identity verification (KYC), payment gateway internals (Stripe/Adyen card vaulting), driver payout accounting, shared carpool routing (UberPool), and internal business analytics dashboards. Post-trip settlement is scoped only to triggering an idempotent payment capture and recording mutual ratings.

### Non-Functional Requirements
| Requirement | Target / Expectation | Why It Matters for Design |
| :--- | :--- | :--- |
| **Scale** | `100M` DAU riders, `10M` DAU drivers (`2M–5M` concurrently online), `2.5M` GPS writes/sec, `2,000` peak ride requests/sec | Disk-backed relational databases cannot survive `2.5M` writes/sec; GPS state must live in memory and be decoupled from trip transactions. |
| **Consistency vs. Availability** | **Strong Consistency (CP)** for trip state, driver locks, and payments; **Eventual Consistency (AP)** for live map coordinates | Two riders must never book the same driver, whereas a driver's car icon on the rider's map being 2–4 seconds stale is completely acceptable. |
| **Latency** | `< 50 ms` p99 for GPS ping ACK; `< 1–2 s` p99 for ride matching and dispatch offer delivery | Slow location ingestion creates stale matching pools, and slow dispatch causes riders to cancel or drivers to miss turns. |
| **Durability & Resilience** | Zero lost trip or payment records; graceful degradation during urban hotspots and mobile cellular drops | Drivers frequently pass through tunnels or experience cell handoffs; the system must evict unreachable drivers quickly without breaking active trips. |

### Back-of-the-Envelope Estimation (Only What Drives Design)
- **Location Write QPS:** With `10M` daily active drivers pinging their GPS coordinates every `4 seconds`, the system receives `10,000,000 / 4 = 2,500,000 writes/sec` at peak. Each ping payload (`driver_id`, `lat`, `lng`, `bearing`, `speed`, `timestamp`, and protocol framing) is roughly `100 bytes`, resulting in `~250 MB/sec` (`~2 Gbps`) of raw ingress bandwidth.
- **In-Memory Geo Index Footprint:** Storing `10M` active drivers in memory at `~200 bytes` per driver (covering the spatial cell membership plus metadata hash) requires only `~2 GB` of total RAM. This easily fits inside a small, sharded Redis cluster, confirming we do not need disk-backed storage on the hot path.
- **Ride Request QPS:** Serving `20M–30M` rides per day averages `~300–350 rides/sec`, with daily rush-hour peaks (3x–5x) reaching `~1,500–2,000 ride requests/sec`. This transactional workload is orders of magnitude smaller than GPS ingestion and fits comfortably in a sharded relational database.
- **Historical Telemetry Storage (Cold Path):** Persisting GPS breadcrumbs for `~1M` concurrent active trips at 15 pings per minute (`100 bytes` each) generates `~1.5 MB/sec`, or `~130 GB/day` (`~47 TB/year`). This belongs in an append-heavy wide-column store like Cassandra or object storage rather than PostgreSQL.

---

## 2. Core Entities (~4 minutes)

> 💭 **Thinking Out Loud:**
> *"Now that we know our workload splits into high-frequency ephemeral locations and low-frequency durable transactions, I want to separate our data entities accordingly. Riders, drivers, and trips belong in a strongly consistent relational database, while live driver coordinates and temporary offer locks belong in an in-memory store with short TTLs."*

| Entity | Key Fields | Storage Location | Notes / Relationships |
| :--- | :--- | :--- | :--- |
| **`Rider`** | `rider_id`, `full_name`, `phone`, `rating` | PostgreSQL (Sharded by `city_id`) | Durable user profile; low write volume. |
| **`Driver`** | `driver_id`, `vehicle_tier`, `license_plate`, `status` | PostgreSQL + Redis Cache | Durable profile in Postgres; live availability (`AVAILABLE`, `LOCKED`, `ON_TRIP`) mirrored in Redis for fast matching. |
| **`Trip`** | `trip_id`, `rider_id`, `driver_id`, `status`, `version`, `idempotency_key` | PostgreSQL (Sharded by `city_id`) | Source of truth for the trip lifecycle; uses optimistic locking (`version`) to prevent race conditions. |
| **`DriverLocation`** | `driver_id`, `h3_cell`, `lat`, `lng`, `bearing`, `last_seen_ts` | Redis Cluster (In-Memory) | Ephemeral hot-path state with a `30s` TTL; auto-evicts drivers who lose connectivity. |
| **`LocationHistory`** | `driver_id`, `bucket_date`, `recorded_at`, `lat`, `lng`, `trip_id` | Apache Cassandra | Append-only cold telemetry for trip playback, fare dispute audits, and ETA model training. |

### Concrete Schema & Indexes

#### 1. Transactional Store (PostgreSQL, Sharded by `city_id`)
```sql
CREATE TABLE riders (
    rider_id        UUID PRIMARY KEY,
    full_name       VARCHAR(120) NOT NULL,
    phone           VARCHAR(24) UNIQUE NOT NULL,
    rating          NUMERIC(3,2) DEFAULT 5.00,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE drivers (
    driver_id       UUID PRIMARY KEY,
    full_name       VARCHAR(120) NOT NULL,
    vehicle_tier    VARCHAR(20) NOT NULL, -- 'UBERX', 'XL', 'BLACK'
    license_plate   VARCHAR(20) NOT NULL,
    status          VARCHAR(20) NOT NULL DEFAULT 'OFFLINE', -- 'OFFLINE', 'AVAILABLE', 'LOCKED', 'ON_TRIP'
    rating          NUMERIC(3,2) DEFAULT 5.00,
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE trips (
    trip_id         UUID PRIMARY KEY,
    rider_id        UUID NOT NULL REFERENCES riders(rider_id),
    driver_id       UUID REFERENCES drivers(driver_id),
    city_id         INT NOT NULL,
    idempotency_key VARCHAR(64) NOT NULL,
    status          VARCHAR(24) NOT NULL, -- 'REQUESTED', 'MATCHED', 'ARRIVING', 'IN_PROGRESS', 'COMPLETED', 'CANCELLED'
    pickup_lat      DOUBLE PRECISION NOT NULL,
    pickup_lng      DOUBLE PRECISION NOT NULL,
    dropoff_lat     DOUBLE PRECISION NOT NULL,
    dropoff_lng     DOUBLE PRECISION NOT NULL,
    fare_cents      BIGINT,
    currency        CHAR(3) NOT NULL DEFAULT 'USD',
    version         INT NOT NULL DEFAULT 1, -- Optimistic locking guard
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_rider_idempotency UNIQUE (rider_id, idempotency_key)
);

CREATE INDEX idx_trips_rider_created ON trips (rider_id, created_at DESC);
CREATE INDEX idx_trips_driver_active ON trips (driver_id, status)
    WHERE status IN ('MATCHED', 'ARRIVING', 'IN_PROGRESS');
```

#### 2. Hot-Path In-Memory Geo & Lock Store (Redis Cluster, Sharded by `city_id`)
- **H3 Cell Membership (Redis Sets):** `geo:h3:<res8_cell_id>` stores a Set of `driver_id` values currently inside that hexagonal cell.
- **Driver Metadata Hash:** `driver:meta:<driver_id>` stores `h3_cell`, `lat`, `lng`, `tier`, `status`, and `last_seen_ts` with `TTL = 30s`. Storing the previous `h3_cell` lets us remove the driver from their old cell Set and add them to the new cell Set atomically when they cross a hexagon boundary.
- **Driver Offer Lease (Distributed Lock):** `lock:driver:<driver_id>` stores `<trip_id>` using `SET lock:driver:<driver_id> <trip_id> NX EX 15`. This gives a candidate driver an exclusive 15-second window to accept an offer without blocking other parts of the system.

#### 3. Historical Telemetry Store (Apache Cassandra)
```sql
CREATE TABLE driver_location_history (
    driver_id    UUID,
    bucket_date  DATE,
    recorded_at  TIMESTAMP,
    lat          DOUBLE,
    lng          DOUBLE,
    h3_cell      BIGINT,
    trip_id      UUID,
    PRIMARY KEY ((driver_id, bucket_date), recorded_at)
) WITH CLUSTERING ORDER BY (recorded_at DESC);
```
Partitioning by `(driver_id, bucket_date)` prevents unbounded partition growth over months of driving while allowing fast time-range queries for any single day's trips.

---

## 3. API / System Interface (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Next, I will define the API contracts so every functional requirement maps cleanly to an endpoint or persistent stream. Because mobile networks drop frequently, all mutating REST calls require an `Idempotency-Key` header so retries never create duplicate rides or double-accept an offer. For high-frequency GPS pings and instant ride offers, we will use a persistent WebSocket or gRPC stream instead of repeated HTTP polling."*

### Endpoint 1: Estimate Fare & ETA
```http
POST /api/v1/rides/estimate
Authorization: Bearer <jwt>

{
  "pickup": { "lat": 37.7749, "lng": -122.4194 },
  "dropoff": { "lat": 37.7897, "lng": -122.4014 }
}

-> 200 OK
{
  "estimates": [
    { "vehicle_tier": "UBERX", "fare_cents": 1850, "currency": "USD", "eta_seconds": 240, "surge_multiplier": 1.2 },
    { "vehicle_tier": "XL", "fare_cents": 2700, "currency": "USD", "eta_seconds": 360, "surge_multiplier": 1.2 }
  ]
}
```
Returns `400 Bad Request` for malformed coordinates, `422 Unprocessable Entity` if the pickup or dropoff lies outside a serviceable zone (such as an ocean), and `429 Too Many Requests` if abused.

### Endpoint 2: Request a Ride
```http
POST /api/v1/rides
Authorization: Bearer <jwt>
Idempotency-Key: 9b1deb4d-3b7d-4bad-9bdd-2b0d7b3dcb6d

{
  "pickup": { "lat": 37.7749, "lng": -122.4194 },
  "dropoff": { "lat": 37.7897, "lng": -122.4014 },
  "vehicle_tier": "UBERX",
  "payment_method_id": "pm_12345"
}

-> 201 Created (or 200 OK on idempotent replay)
{
  "trip_id": "trp_7f9a8b12",
  "status": "REQUESTED",
  "version": 1
}
```
Returns `409 Conflict` if the rider already has an active ongoing trip or reuses an `Idempotency-Key` with a different payload, `429 Too Many Requests` for spam throttling, and `503 Service Unavailable` if no drivers are available.

### Endpoint 3: Stream Driver GPS Location (High-Frequency)
- **Transport:** Persistent WebSocket or gRPC bidirectional stream (with `PUT /api/v1/drivers/me/location` as a degraded HTTP fallback).
```json
// Client -> Server (every 4 seconds)
{ "lat": 37.7749, "lng": -122.4194, "bearing": 90, "speed_mps": 12.5, "seq": 4021, "ts": 1700000000 }

// Server -> Client (ACK)
{ "ack_seq": 4021 }
```
Returns `401 Unauthorized` on invalid session tokens or `429 Too Many Requests` if a misbehaving client pings faster than once per second.

### Endpoint 4: Driver Accept Ride Offer
```http
POST /api/v1/rides/{trip_id}/accept
Authorization: Bearer <jwt>
Idempotency-Key: 3c4d5e6f-1a2b-4c3d-9e8f-0a1b2c3d4e5f

-> 200 OK
{
  "trip_id": "trp_7f9a8b12",
  "status": "MATCHED",
  "version": 2,
  "pickup": { "lat": 37.7749, "lng": -122.4194 }
}
```
Returns `409 Conflict` if the 15-second offer lease expired, the rider cancelled, or another driver claimed the trip first, and `404 Not Found` if `trip_id` does not exist.

### Endpoint 5: Update Trip Status (Arrived / Start / Complete)
```http
PATCH /api/v1/rides/{trip_id}/status
Authorization: Bearer <jwt>
Idempotency-Key: 7d8e9f0a-2b3c-4d5e-8f9a-1b2c3d4e5f6a

{
  "status": "IN_PROGRESS",
  "expected_version": 2
}

-> 200 OK
{
  "trip_id": "trp_7f9a8b12",
  "status": "IN_PROGRESS",
  "version": 3
}
```
Returns `409 Conflict` if the requested state transition is invalid or `expected_version` does not match the current database version.

---

## 4. High-Level Design & Data Flow (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Let's build our architecture in three clear steps: first, a simple baseline that works end-to-end so we can see exactly where it breaks; second, a scaled core that moves location writes into memory and introduces persistent sockets; and third, an enhanced production architecture that handles urban hotspots, global batch matching, and regional resilience."*

### Version 1: Simple (Baseline MVP)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Apps["📱 Rider & Driver Apps"] --> LB["⚖️ Load Balancer"]
    LB --> API["⚙️ Monolith API Server"]
    API --> PG[("🗄️ PostgreSQL + PostGIS")]
```
- **Block Explanation (What Each Block Does):**
  - **Rider & Driver Apps:** Send HTTP requests to request rides, poll for nearby drivers or trip updates every few seconds, and `PUT` GPS coordinates.
  - **Load Balancer:** Terminates TLS and distributes incoming stateless HTTP traffic across monolith instances.
  - **Monolith API Server:** Handles fare estimation, ride matching, trip state updates, and location ingestion in a single deployable service.
  - **PostgreSQL + PostGIS:** Stores all riders, drivers, trips, and live driver coordinates, using `ST_DWithin(location, pickup, 5000)` to find nearby drivers.
- **Where It Breaks:** Writing `2.5M` GPS pings per second directly to PostgreSQL saturates disk IOPS, Write-Ahead Log (WAL) throughput, and GiST spatial index locks. Furthermore, running `ST_DWithin` radial math on millions of rows creates severe CPU contention, and HTTP polling for ride offers adds 3–5 seconds of latency while draining mobile batteries.

### Version 2: Better (Scaled Core)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Apps["📱 Rider & Driver Apps"] <--> GW["🔌 API & WebSocket Gateway"]
    GW --> Loc["📍 Location Service"]
    GW --> Disp["🎯 Dispatch Service"]
    Loc --> Redis[("⚡ Redis Geo / H3 Cluster")]
    Disp --> Redis
    Disp --> PG[("🗄️ Sharded PostgreSQL")]
    Disp --> ETA["🗺️ Routing & ETA Service"]
    Loc -.-> Kafka["📨 Kafka"]
    Kafka -.-> Cass[("📜 Cassandra History")]
```
- **Block Explanation (What Each Block Adds):**
  - **API & WebSocket Gateway:** Maintains millions of persistent full-duplex WebSocket/gRPC connections so drivers stream 4-second GPS pings with minimal framing overhead and receive instant ride offers without polling.
  - **Location Service + Redis Geo / H3 Cluster:** Keeps `2.5M writes/sec` completely off disk by updating driver cell memberships and coordinates in memory with a `30s` TTL.
  - **Dispatch Service + Sharded PostgreSQL:** Manages the durable trip state machine in Postgres (sharded by `city_id`), queries Redis for nearby drivers, acquires a 15-second `SET NX EX` lease on a candidate driver, and pushes the offer through the WebSocket Gateway.
  - **Routing & ETA Service:** Calculates true road-network driving times (using OSRM or GraphHopper) for the top candidate drivers instead of relying on inaccurate straight-line distance.
  - **Kafka + Cassandra History:** Decouples asynchronous GPS breadcrumb logging from the hot path so trip route playback and ML training never slow down live dispatch.

### Version 3: Enhanced (Production / Staff-Level)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 14}}}%%
flowchart LR
    Apps["📱 Apps (Geo-Routed)"] <--> Edge["🌐 Regional Edge & WS Gateway"]
    Edge --> Ring["💍 H3 Consistent Hash Ring"]
    Ring --> LocShard["📍 Stateful Location Workers"]
    Ring --> Batch["⚖️ Batch Bipartite Matcher"]
    LocShard --> Redis[("⚡ Sharded Redis + Leases")]
    Batch --> Redis
    Batch --> PG[("🗄️ Geo-Sharded PostgreSQL")]
    Batch --> ETA["🗺️ Batched ETA Engine (Circuit Breaker)"]
    LocShard -.-> Kafka["📨 Kafka -> Flink Surge & Cassandra"]
```
- **Block Explanation (What Each Block Adds):**
  - **Geo-Routed Regional Edge:** Routes riders and drivers to their nearest regional deployment (US-East, EU-West, APAC) because a ride in London never needs access to Tokyo's driver index.
  - **H3 Consistent Hash Ring & Stateful Location Workers:** Shards spatial state by H3 region across in-memory workers (similar to Uber's Ringpop), allowing dense urban hotspots like Manhattan to scale horizontally without cross-node scatter-gather queries.
  - **Batch Bipartite Matcher (DISCO):** Collects ride requests and available drivers over `2–5 second` micro-batches and solves global minimum-cost matching weighted by road ETA, reducing average wait times compared to greedy first-come-first-served matching.
  - **Flink Surge Stream Processor:** Consumes real-time supply and demand events from Kafka per H3 cell to compute dynamic surge pricing multipliers in real time.
  - **Circuit Breakers & Graceful Degradation:** If the Routing/ETA Engine times out or degrades, the Dispatch Service automatically falls back to Haversine distance divided by historical city average speed so rides keep matching.

| HLD Version | What Changed | Bottleneck Solved | Trade-Off Added |
| :--- | :--- | :--- | :--- |
| **V1: Simple** | Single Monolith + Postgres/PostGIS | None (baseline MVP) | Saturates disk IOPS and index locks at ~10k–20k GPS writes/sec; polling adds 3–5s lag |
| **V2: Better** | Added WebSocket Gateway, Redis H3/Geo, Routing Service, Kafka/Cassandra | Removes `2.5M` GPS writes/sec from disk; eliminates polling latency | Stateful WebSocket connections require connection-aware routing and reconnect reconciliation |
| **V3: Enhanced** | Added H3 Consistent Hash Ring, Batch Bipartite Matching, Flink Surge, Multi-Region | Solves urban hotspot skew and suboptimal greedy matching; adds regional fault isolation | Higher operational complexity (`2–5s` batch window adds slight matching delay for global efficiency) |

### Step-by-Step Data Flow
1. **Location Ingestion Flow (Write Path):** Every 4 seconds, an online driver's app sends a GPS ping over its persistent WebSocket connection to the Regional Edge Gateway. The Location Service computes the driver's Resolution-8 H3 hexagon ID, checks `driver:meta:<driver_id>` in Redis to see if the driver crossed into a new cell, and updates the Redis H3 Set and metadata hash with a fresh `30s` TTL. Simultaneously, it emits the ping asynchronously to Kafka for Cassandra archival and Flink surge calculation, returning an `ack_seq` to the driver in under 50 milliseconds.
2. **Ride Request & Matching Flow (Contention Path):** When a rider submits `POST /api/v1/rides`, the Dispatch Service validates the `Idempotency-Key` and inserts a `REQUESTED` trip row into sharded PostgreSQL. The Batch Matcher queries Redis for `AVAILABLE` drivers in the pickup's H3 cell and its surrounding K-ring neighbors, narrows the pool to the top 10–15 candidates, and fetches a batched road-ETA matrix from the Routing Service. Once an optimal driver is selected, the matcher acquires an atomic Redis lease (`SET lock:driver:<id> <trip_id> NX EX 15`) and pushes the offer via the WebSocket Gateway. When the driver calls `POST /accept`, the Dispatch Service executes an atomic conditional update in PostgreSQL (`WHERE trip_id = :id AND status = 'REQUESTED' AND version = 1`), transitions the trip to `MATCHED`, and notifies the rider.
3. **Live Tracking Flow (Read Path):** While the trip is `MATCHED` or `IN_PROGRESS`, the driver's 4-second GPS pings are forwarded from the Location Service (via a lightweight pub/sub channel keyed by `trip_id`) to the WebSocket Gateway holding the rider's active connection, smoothly animating the car on the rider's map.

---

## 5. Deep Dives (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Our Version 3 architecture covers the end-to-end flow, so now let's zoom in on the three hardest bottlenecks an interviewer will probe: how we index moving drivers at 2.5M writes/sec, how we guarantee two riders never book the same driver, and how we keep state consistent when mobile networks drop."*

### Deep Dive 1: High-Frequency Location Ingestion & Geospatial Indexing
- **The Challenge:** Querying `10M` moving drivers by proximity using radial math (`ST_DWithin`) is `O(N)` without an index and causes severe lock contention on disk-backed B-trees or GiST indexes when updated `2.5M` times per second. We need a spatial index that maps `(lat, lng)` to discrete buckets in `O(1)` time.
- **Options Considered:**

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **PostgreSQL + PostGIS** | Strong ACID guarantees; zero extra infrastructure | Fails above ~10k–20k writes/sec due to disk I/O and GiST index locking | ❌ Rejected for hot path |
| **Distributed Quadtree (In-Memory)** | Adapts cell size dynamically to driver density (tiny in Manhattan, huge in rural areas) | Hard to rebalance and shard cleanly across distributed nodes at `2.5M` writes/sec | ❌ Rejected |
| **Geohash + Redis (`GEOADD` / `GEOSEARCH`)** | Simple 1D Z-order string prefix; built natively into Redis | Square cells have unequal corner-to-center distances; boundary edge cases require 8 neighbor lookups | ⚠️ Viable alternative |
| **Uber H3 Hexagonal Index + Sharded Redis** | Hexagons have 6 equidistant neighbors (no diagonal distortion); clean `kRing` expansion and natural sharding key | Requires an H3 library in application code to compute cell IDs from `(lat, lng)` | ✅ Chosen |

- **How It Works:** When a GPS ping arrives, the Location Service converts `(lat, lng)` into a 64-bit Resolution-8 H3 index (roughly `0.7 km^2` per hexagon) in microseconds. It compares this new `h3_cell` against the driver's previous cell cached in `driver:meta:<driver_id>`. Only when the driver actually crosses a hexagon boundary do we remove them from the old cell's Redis Set (`SREM`) and add them to the new cell's Set (`SADD`); otherwise, we simply refresh their coordinates and `30s` TTL in place. During matching, querying `kRing(pickup_cell, 2)` inspects 19 equidistant hexagons in a single pipelined Redis call.

### Deep Dive 2: Ride Matching, Contention & Double-Booking Prevention
- **The Challenge:** Two riders in a busy downtown area can request a ride at the exact same millisecond and both target the closest available driver. Alternatively, a driver might tap "Accept" right at `t = 15.01s` just as their offer expired and the rider was re-matched to someone else.
- **Options Considered:**

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Greedy First-Come-First-Served** | Lowest individual latency (`< 100 ms`); simple to implement | Causes suboptimal global wait times (Rider A grabs Driver 1, forcing Rider B to wait 10 minutes for Driver 2) | ❌ Suboptimal at scale |
| **DB Pessimistic Lock (`SELECT FOR UPDATE`)** | Simple SQL semantics; guarantees mutual exclusion | Creates heavy row-lock contention across PostgreSQL shards under bursty demand | ❌ Too slow for hot path |
| **Batch Bipartite Matching + Redis Lease + Optimistic DB Update** | Minimizes global ETA across all waiting riders; fast in-memory locking with ACID finality | Adds a `2–5s` batching window before dispatching offers | ✅ Chosen |

- **How It Works:** Rather than matching every request greedily, the Dispatch Service buffers incoming `REQUESTED` trips and `AVAILABLE` drivers in `2–5 second` micro-batches per city zone and solves a minimum-cost bipartite matching problem weighted by road ETA. To prevent double-booking during the 15-second driver decision window, the matcher acquires an in-memory lease: `SET lock:driver:<driver_id> <trip_id> NX EX 15`. If the driver declines or ignores the offer, the lease expires automatically after 15 seconds and the rider rolls into the next batch. When the driver accepts, PostgreSQL acts as the ultimate arbiter via an atomic conditional update:
  `UPDATE trips SET driver_id = :driver_id, status = 'MATCHED', version = version + 1 WHERE trip_id = :trip_id AND status = 'REQUESTED' AND version = :expected_version`.
  If zero rows are updated, the driver's `POST /accept` immediately returns `409 Conflict`.

### Deep Dive 3: Real-Time Updates & Mobile Network Instability
- **The Challenge:** Drivers and riders operate on flaky cellular networks with frequent tower handoffs, elevators, and tunnels. Short HTTP polling wastes battery and adds 3–5 seconds of lag, while naive persistent connections lose in-flight ride offers or leave apps displaying stale trip states after a reconnect.
- **Options Considered:**

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Short HTTP Polling** | Stateless and easy to load-balance | High server QPS, 3–5s staleness, severe mobile battery drain | ❌ Rejected |
| **Server-Sent Events (SSE)** | Built-in browser/HTTP reconnection; low overhead for server-to-client pushes | Unidirectional only; drivers still need separate HTTP requests for 4s GPS pings | ⚠️ Partial fit |
| **WebSockets / Bidirectional gRPC Streams** | Full-duplex, low-overhead framing for both 4s GPS pings and instant server-pushed offers | Stateful connections require sticky routing, heartbeats, and explicit reconnect sync | ✅ Chosen |

- **How It Works:** Clients maintain a persistent WebSocket or gRPC stream with 10–15 second heartbeats and exponential backoff with jitter on disconnect. Every GPS ping carries a monotonically increasing `seq` number, and the server replies with `ack_seq`. Upon reconnecting after a cellular drop, the client sends its `last_ack_seq` and current `trip_version` in the handshake; the server immediately queries PostgreSQL/Redis for the canonical trip snapshot and pushes any missed state transitions. Meanwhile, the `30s` TTL on `driver:meta:<driver_id>` in Redis ensures that any `AVAILABLE` driver who loses signal in a dead zone is automatically excluded from new ride matches until their stream reconnects.

---

## 6. Failure Modes & Graceful Degradation

| Component Failure | Impact on Users | Mitigation / Fallback |
| :--- | :--- | :--- |
| **Hotspot / Celebrity-Event Skew (Concert or Airport)** | Thousands of riders and drivers in one H3 cell overwhelm a single Redis shard or matching worker. | Subdivide dense H3 cells dynamically (Resolution 9 or 10), cache the read-only "nearby cars" map view for 3–5s per cell, and isolate dispatch matching from map rendering. |
| **Zombie Driver / Split-Brain Lease** | Driver's app crashes or loses signal right after receiving an offer, leaving the rider waiting. | Enforce a strict `15s` Redis TTL (`EX 15`) on offer locks; if no `POST /accept` arrives in time, auto-release the rider into the next matching batch. |
| **Routing / ETA Engine Outage** | Unable to compute road-network ETAs for upfront pricing or batch matching. | Trip a circuit breaker and fall back to straight-line Haversine distance divided by historical city average speed so rides continue matching. |
| **Payment Gateway Timeout / Double Charge** | Network drop occurs after Stripe/Adyen charges the card but before Trip Service commits `COMPLETED`. | Use a client/trip-scoped `Idempotency-Key` with the payment provider and run an async outbox/saga reconciliation worker to resolve ambiguous states. |
| **Kafka / Cassandra Telemetry Lag** | Historical route playback and surge analytics fall behind real-time traffic. | Decouple telemetry completely from the dispatch hot path; shed or sample non-critical GPS history writes under extreme backpressure without blocking rides. |

---

## 7. Common Follow-Up Curveballs ("What If?" Q&A)

1. **What if a driver enters a 2-minute tunnel right after picking up a rider?**
   - *Answer:* We must never auto-cancel an `IN_PROGRESS` trip when the driver's Redis GPS `30s` TTL expires; TTL expiration should only exclude `AVAILABLE` drivers from receiving new ride offers. While offline, the driver's app buffers GPS breadcrumbs locally with timestamps and flushes them upon exiting the tunnel, while the backend interpolates the missed route segment using map-matching (snap-to-road) and dead reckoning for accurate fare calculation.
2. **How do you compute accurate road-network ETAs for 50 candidate drivers without melting the Routing Engine?**
   - *Answer:* We use a two-stage filtering funnel. In Stage 1, an H3 K-ring lookup (`K=2`, 19 cells) combined with a fast straight-line Haversine filter narrows `10,000` nearby drivers down to the top `10–15` candidates in under 5 milliseconds. In Stage 2, the Dispatch Service sends a single batched matrix query to the Routing Engine (OSRM/GraphHopper) for only those `10–15` candidates, keeping routing CPU usage bounded while still catching physical barriers like rivers or one-way highways.
3. **What if Driver A taps "Accept" at `t = 15.01s`, right as their Redis lease expired and the rider was matched to Driver B?**
   - *Answer:* The Redis `SET NX EX 15` lease is only an advisory lock for the offer window, whereas PostgreSQL is the single source of truth. By the time Driver A's late `POST /accept` arrives, either the trip's `status` is no longer `REQUESTED` (if Driver B already accepted) or `version` has incremented. Driver A's conditional `UPDATE` affects zero rows, and the API cleanly returns `409 Conflict` ("Offer expired").

> [!TIP]
> **Senior Signals vs. Red Flags**
> - **✅ Senior Signal:** Cleanly separates ephemeral hot-path GPS state (in-memory Redis/H3 with TTLs) from durable transactional trip state (sharded PostgreSQL) and cold telemetry (Cassandra).
> - **✅ Senior Signal:** Distinguishes straight-line distance from road-network ETA using a two-stage filtering funnel, and protects against double-booking using both in-memory leases and atomic conditional DB updates.
> - **✅ Senior Signal:** Recognizes natural geographic sharding by `city_id` / region (zero cross-continent joins) and designs for mobile flakiness via `Idempotency-Key` headers and reconnect state reconciliation.
> - **❌ Red Flag:** Writing every 4-second GPS ping directly to PostgreSQL/MySQL and running `ST_Distance` table scans across millions of rows.
> - **❌ Red Flag:** Mentioning Geohash or Redis GEO without addressing boundary neighbor lookups, urban hotspot skew, or race conditions when two riders match the same driver.
