# 🏗️ System Design Practice Worksheet: Design Yelp / Nearby Places (Proximity Service)

> **Category:** Real-Time & Geo | **Difficulty:** Medium | **Timebox:** 45 Minutes
> **Primary Patterns:** Proximity / Geospatial Search, Geohash / PostGIS, Read Scaling

---

## 1. Requirements (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Before jumping into databases or geohash math, I want to clarify what users actually do in a proximity service like Yelp and how skewed the traffic is. Notice right away that millions of people search for nearby restaurants every hour, while business owners rarely update their addresses or hours. That massive read-to-write imbalance will shape every architectural choice we make over the next 40 minutes."*

### Functional Requirements
1. **Nearby Search:** Users can search for businesses within a given `(lat, lng)` coordinate and `radius` (for example, `0.5 km` to `20 km`), with optional filters (`category`, `min_rating`, `price_tier`, `open_now`, and keyword `query`) and sorting by `distance`, `rating`, or `relevance`.
2. **View Business Details:** Users can open a business profile to view its operating hours, address, aggregated star rating, user reviews, and photos.
3. **Business Management (Owner CRUD):** Authenticated business owners can create, update, or remove their business listings, including name, address, coordinates, category, and operating hours.
4. **Reviews and Photo Uploads:** Authenticated users can submit a 1-to-5 star review with text and optional photo attachments for a business.

- **Out of Scope:** User authentication and OAuth flows, personalized ML feed recommendations, table reservations, food delivery logistics, and billing or promoted ad auctions.

### Non-Functional Requirements
| Requirement | Target / Expectation | Why It Matters for Design |
| :--- | :--- | :--- |
| **Scale** | ~100M DAU, ~200M global businesses, ~100:1 to 1000:1 read-to-write ratio | Reads dominate completely, so we must optimize for fast spatial lookups and heavy caching rather than write throughput. |
| **Consistency vs. Availability** | High availability (`99.99%`) on search; eventual consistency (`< 5s`) for index updates | Under PACELC, we choose Availability and low latency over strict consistency for search—a newly opened cafe appearing 3 seconds later is completely fine. Primary business and review writes remain strongly consistent. |
| **Latency** | `p95 < 200 ms`, `p99 < 350 ms` for nearby search | Users expect instant results as they open the app; slow full-table scans or cross-region hops will blow our latency budget. |
| **Durability** | Zero data loss for business listings, reviews, and uploaded photos | Source-of-truth records and media blobs must be durably persisted in replicated relational storage and object storage (S3). |

### Back-of-the-Envelope Estimation (Only What Drives Design)
- **Read QPS:** With `100M DAU` averaging `5 searches/day`, we serve `500M searches/day`. That averages to `500,000,000 / 86,400` or roughly `5,800 QPS`. During a 3x lunch or dinner rush, peak read traffic hits `~17,400 QPS`, so we should design for `20,000–30,000 QPS` with headroom.
- **Write QPS:** Business updates and new reviews total roughly `5M writes/day`, which is only `~58 QPS` on average and `~180 QPS` at peak. Writes are tiny compared to reads.
- **Storage & RAM Fit:**
  - **Business Metadata:** `200M businesses * 2 KB` is `~400 GB`, which easily fits on modern SSD-backed relational nodes.
  - **Geospatial Index Footprint:** Storing just `(business_id, lat, lng)` takes roughly `32 bytes` per business, so `200M * 32 bytes` is only `~6.4 GB`. **This is a huge architectural insight:** the entire global spatial index fits comfortably in RAM on a single machine or small Redis cluster.
  - **Reviews & Photos:** `500M reviews * 1 KB` equals `~500 GB` in the database, whereas `1B photos * 500 KB` equals `~500 TB` of binary blobs that must live in S3 + CDN rather than inside our database.

---

## 2. Core Entities (~4 minutes)

> 💭 **Thinking Out Loud:**
> *"Now that we know the entire 6.4 GB spatial index can fit in memory while 500 TB of photos belong in object storage, let's model our core domain entities. I will keep PostgreSQL with PostGIS as our durable source of truth and derive fast read indexes in Redis and Elasticsearch."*

| Entity | Key Fields | Notes / Relationships |
| :--- | :--- | :--- |
| **`Business`** | `business_id`, `owner_id`, `name`, `category`, `location`, `geohash`, `price_tier`, `avg_rating`, `review_count`, `hours_json` | Core physical place stored in PostgreSQL + PostGIS; `avg_rating` and `review_count` are pre-aggregated for fast reads. |
| **`Review`** | `review_id`, `business_id`, `user_id`, `rating`, `comment`, `photo_urls`, `created_at` | Belongs to a `Business` and a `User`; enforces one review per user per business via a unique constraint. |
| **`User`** | `user_id`, `display_name`, `role` | Represents either a reviewer or a business owner (`owner_id`). |
| **`GeoIndexEntry`** | `business_id`, `lat`, `lng`, `geohash`, `category`, `avg_rating` | Derived read-optimized projection stored in Redis GEO / Elasticsearch for sub-millisecond proximity filtering. |

### Concrete Schema & Indexes

#### PostgreSQL + PostGIS DDL (Source of Truth)
```sql
CREATE EXTENSION IF NOT EXISTS postgis;

CREATE TABLE businesses (
    business_id     UUID PRIMARY KEY,
    owner_id        UUID NOT NULL,
    name            VARCHAR(255) NOT NULL,
    category        VARCHAR(64) NOT NULL,
    address         TEXT NOT NULL,
    -- WGS 84 geographic point stored as (longitude, latitude)
    location        GEOGRAPHY(POINT, 4326) NOT NULL,
    geohash         VARCHAR(12) NOT NULL,
    price_tier      SMALLINT CHECK (price_tier BETWEEN 1 AND 4),
    avg_rating      NUMERIC(3, 2) NOT NULL DEFAULT 0.00,
    review_count    INT NOT NULL DEFAULT 0,
    hours_json      JSONB NOT NULL,
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Spatial R-Tree (GiST) index for fast PostGIS ST_DWithin radius queries
CREATE INDEX idx_businesses_location_gist ON businesses USING GIST (location);

-- Prefix index for geohash + category filtering
CREATE INDEX idx_businesses_geohash_cat ON businesses (geohash text_pattern_ops, category);

CREATE TABLE reviews (
    review_id       UUID PRIMARY KEY,
    business_id     UUID NOT NULL REFERENCES businesses(business_id) ON DELETE CASCADE,
    user_id         UUID NOT NULL,
    rating          SMALLINT NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comment         TEXT,
    photo_urls      JSONB DEFAULT '[]'::jsonb,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    -- Prevent duplicate reviews from the same user on the same business
    CONSTRAINT uq_user_business_review UNIQUE (business_id, user_id)
);

CREATE INDEX idx_reviews_business_created ON reviews (business_id, created_at DESC);
```

#### Redis GEO & Cache Key Structure (Fast Read Tier)
- **Geospatial Sorted Set (`ZSET`):**
  - Key: `geo:businesses:{category}` (or `geo:businesses:all` since 200M entries take ~6.4 GB in RAM).
  - Write: `GEOADD geo:businesses:all <lng> <lat> <business_id>` encodes coordinates into a 52-bit geohash score.
  - Read: `GEOSEARCH geo:businesses:all FROMLONLAT <lng> <lat> BYRADIUS <radius> km ASC COUNT 100`.
- **Business Detail Cache:**
  - Key: `biz:{business_id}` stores a compact JSON payload (`name`, `avg_rating`, `review_count`, `address`, `hours_json`, `thumbnail_url`) with a `15 min` TTL, updated asynchronously via CDC.
- **Hot Tile Search Cache:**
  - Key: `search:{geohash_p5}:{radius_bucket}:{category}:{sort}` caches top-K `business_id` lists for `5 min` in busy neighborhoods.

---

## 3. API / System Interface (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Let's map each functional requirement to a clean REST API. For mutating endpoints, I will require an `Authorization` header and an `Idempotency-Key` so mobile clients on flaky networks don't accidentally create duplicate business listings or double-post reviews on retry."*

### Endpoint 1: Nearby Search (Read)
```http
GET /v1/places/nearby?lat=37.7749&lng=-122.4194&radius=5000&category=coffee&sort=distance&limit=20&cursor=eyJvZmZzZXQiOjIwfQ

-> 200 OK
{
  "places": [
    {
      "business_id": "9b1deb4d-3b7d-4bad-9bdd-2b0d7b3dcb6d",
      "name": "Sightglass Coffee",
      "category": "coffee",
      "distance_meters": 320,
      "avg_rating": 4.6,
      "review_count": 1240,
      "price_tier": 2,
      "is_open": true,
      "thumbnail_url": "https://cdn.example.com/photos/sightglass.jpg"
    }
  ],
  "next_cursor": "eyJvZmZzZXQiOjQwfQ"
}
```
- **Edge Status Codes:** `400 Bad Request` if `lat` is outside `[-90, 90]`, `lng` is outside `[-180, 180]`, or `radius` exceeds the maximum bound (e.g., `> 50,000 m`); `429 Too Many Requests` with a `Retry-After` header if a scraper or bot exceeds rate limits.

### Endpoint 2: Get Business Details (Read)
```http
GET /v1/places/9b1deb4d-3b7d-4bad-9bdd-2b0d7b3dcb6d

-> 200 OK
{
  "business_id": "9b1deb4d-3b7d-4bad-9bdd-2b0d7b3dcb6d",
  "name": "Sightglass Coffee",
  "address": "270 7th St, San Francisco, CA 94103",
  "lat": 37.7769,
  "lng": -122.4086,
  "avg_rating": 4.6,
  "review_count": 1240,
  "hours": { "mon": "07:00-17:00", "tue": "07:00-17:00" },
  "recent_reviews": [ ... ]
}
```
- **Edge Status Codes:** `404 Not Found` if the business does not exist or has been soft-deleted (`is_active = false`).

### Endpoint 3: Create / Update Business Listing (Write)
```http
POST /v1/places
Authorization: Bearer <jwt>
Idempotency-Key: 550e8400-e29b-41d4-a716-446655440000

{
  "name": "Sightglass Coffee",
  "category": "coffee",
  "address": "270 7th St, San Francisco, CA 94103",
  "lat": 37.7769,
  "lng": -122.4086,
  "price_tier": 2,
  "hours_json": { "mon": "07:00-17:00" }
}

-> 201 Created
{
  "business_id": "9b1deb4d-3b7d-4bad-9bdd-2b0d7b3dcb6d",
  "status": "active"
}
```
- **Edge Status Codes:** `401 Unauthorized` or `403 Forbidden` if the caller is not authenticated or does not match `owner_id` on `PUT /v1/places/{business_id}`; `409 Conflict` if a duplicate listing exists at the same name and coordinates; `422 Unprocessable Entity` if `hours_json` or `category` fails schema validation.

### Endpoint 4: Submit Review & Media Pre-Sign (Write)
```http
POST /v1/places/9b1deb4d-3b7d-4bad-9bdd-2b0d7b3dcb6d/reviews
Authorization: Bearer <jwt>
Idempotency-Key: 7f9c24e1-1122-4a88-9012-112233445566

{
  "rating": 5,
  "comment": "Great espresso and spacious loft seating.",
  "photo_urls": ["https://cdn.example.com/uploads/abc123.jpg"]
}

-> 201 Created
{
  "review_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "created_at": "2026-12-22T15:30:00Z"
}
```
- **Edge Status Codes:** `409 Conflict` if the user already reviewed this business (`uq_user_business_review`) or reused an `Idempotency-Key` with a different body; `413 Payload Too Large` if review text or an inline payload exceeds size limits (photos must be uploaded via a pre-signed URL from `POST /v1/media/presign` capped at `10 MB`); `429 Too Many Requests` for anti-spam or review-bombing protection.

---

## 4. High-Level Design & Data Flow (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Let's evolve our architecture in three deliberate stages. We will start with a simple monolith backed by PostGIS, then split reads from writes and introduce Redis GEO plus S3/CDN for scale, and finally add multi-region GeoDNS, L1 in-process caching, and async review aggregation for production resilience."*

### Version 1: Simple (Baseline MVP)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Client["📱 Mobile / Web Client"] --> LB["⚖️ Load Balancer"]
    LB --> API["⚙️ Monolith API"]
    API --> DB[("🗄️ PostgreSQL + PostGIS")]

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style LB fill:#ede7f6,stroke:#4527a0,color:#311b92
    style API fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style DB fill:#fff3e0,stroke:#ef6c00,color:#e65100
```
- **Block Explanation (What Each Block Does):**
  - **Load Balancer (`LB`):** Terminates TLS and distributes incoming HTTP requests across stateless API instances.
  - **Monolith API:** Serves nearby searches (`ST_DWithin`), business profile reads, owner CRUD, and review submissions in a single codebase.
  - **PostgreSQL + PostGIS:** Acts as both the durable source of truth and the spatial search engine using a `GiST` R-Tree index on `location`.
- **Where It Breaks:** At `~17,400 peak QPS`, a single PostgreSQL node saturates its CPU running `ST_DWithin`, `ST_Distance` sorting, and `JSONB` filtering on every search. Write locks from reviews contend with heavy read queries, and serving photos through the API/DB quickly exhausts network bandwidth.

### Version 2: Better (Scaled Core)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Client["📱 Client"] --> GW["🛡️ API Gateway"]
    GW -->|"Read"| LBS["🔍 Location Search Svc"]
    GW -->|"Write"| BizSvc["✍️ Business & Review Svc"]
    LBS --> Redis[("⚡ Redis GEO & Cache")]
    LBS --> ES[("🔎 Elasticsearch")]
    LBS --> Replica[("🗄️ Postgres Replicas")]
    BizSvc --> Primary[("🗄️ Postgres Primary")]
    Primary -->|"CDC / Kafka"| Worker["🔄 Index Sync Worker"]
    Worker --> Redis
    Worker --> ES

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style GW fill:#ede7f6,stroke:#4527a0,color:#311b92
    style LBS fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style BizSvc fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Redis fill:#ffebee,stroke:#c62828,color:#b71c1c
    style ES fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style Primary fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Replica fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Worker fill:#e0f7fa,stroke:#00838f,color:#006064
```
- **Block Explanation (What Each Block Adds):**
  - **API Gateway:** Centralizes JWT authentication, per-IP rate limiting (`429`), and read/write routing.
  - **Location Search Service (`LBS`) & Redis GEO:** Offloads proximity searches from PostgreSQL. `LBS` executes a **"Box First, Circle Second"** strategy—querying `Redis GEO` (or `Geohash` tiles) in RAM for candidate IDs, computing exact Haversine distance and Top-K sorting, and hydrating metadata from `biz:{id}` keys.
  - **Elasticsearch:** Handles complex queries that combine full-text keywords (like `"tacos"`), geo-radius, and multi-attribute facets (`min_rating`, `price_tier`).
  - **Business & Review Service + Postgres Replicas:** Isolates writes to the `Postgres Primary` while `LBS` falls back to `Read Replicas` on cache misses.
  - **CDC / Kafka + Index Sync Worker:** Streams committed WAL changes from `Postgres Primary` via Debezium and Kafka to update `Redis` and `Elasticsearch` within `< 5s`, eliminating fragile dual-writes. *(Media uploads go directly from Client to S3 via pre-signed URLs and are served over a CDN.)*

### Version 3: Enhanced (Production / Staff-Level)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 14}}}%%
flowchart LR
    Client["📱 Global Client"] --> GeoDNS["🌍 GeoDNS + CDN"]
    GeoDNS --> Edge["🛡️ Regional API Gateway"]
    Edge --> LBS["🔍 Regional LBS + L1 Cache"]
    LBS --> Redis[("⚡ Regional Redis Cluster")]
    LBS --> ES[("🔎 Regional Elasticsearch")]
    Edge --> BizSvc["✍️ Business & Review Svc"]
    BizSvc --> Primary[("🗄️ Postgres Primary")]
    Primary -->|"Debezium CDC"| Kafka["📨 Kafka Event Bus"]
    Kafka --> Workers["🔄 Sync & Rating Aggregators"]

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style GeoDNS fill:#e0f2f1,stroke:#00695c,color:#004d40
    style Edge fill:#ede7f6,stroke:#4527a0,color:#311b92
    style LBS fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style BizSvc fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Redis fill:#ffebee,stroke:#c62828,color:#b71c1c
    style ES fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style Primary fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Kafka fill:#fff8e1,stroke:#f9a825,color:#f57f17
    style Workers fill:#e0f7fa,stroke:#00838f,color:#006064
```
- **Block Explanation (What Each Block Adds):**
  - **GeoDNS + CDN:** Routes users in North America, Europe, and APAC to their nearest regional cluster, cutting network round-trip time from `~150 ms` to `20–40 ms` while serving 500 TB of business photos from edge PoPs.
  - **L1 In-Process Cache + Circuit Breakers:** Caches ultra-hot urban tiles (such as Manhattan or downtown SF) directly inside `LBS` memory for a few seconds to prevent Redis single-shard hotkeys. Circuit breakers let `LBS` fall back from `Elasticsearch` to `Redis GEO` or `PostGIS Replicas` during partial outages.
  - **Async Rating Aggregators:** Instead of locking a popular restaurant's row in `businesses` on every new review, `Kafka` consumers batch `ReviewCreated` events and update `avg_rating` and `review_count` asynchronously.

| HLD Version | What Changed | Bottleneck Solved | Trade-Off Added |
| :--- | :--- | :--- | :--- |
| **V1: Simple** | Single API + PostGIS DB | None (baseline MVP) | Hits DB CPU/IOPS limits under `~17k` read QPS; read/write lock contention |
| **V2: Better** | Read/Write split, Redis GEO, Elasticsearch, S3/CDN, CDC | Eliminates DB full-table/spatial CPU overload and offloads 500 TB media | Eventual consistency (`< 5s`) between Postgres and search indexes; more moving parts |
| **V3: Enhanced** | GeoDNS, L1 local cache, Circuit Breakers, Async Aggregators | Eliminates cross-region RTT, hot-tile Redis spikes, and review row-lock contention | Higher operational complexity; short-lived L1 cache staleness in dense cities |

### Step-by-Step Data Flow
1. **Write Flow (Business Update or Review):** The client sends a `POST` or `PUT` request with an `Idempotency-Key` through the API Gateway to the Business & Review Service. The service validates ownership or uniqueness, commits the row atomically to the `Postgres Primary`, and returns `201 Created` (or `200 OK`). Debezium captures the committed WAL entry and publishes an event to `Kafka`, where downstream workers asynchronously update `Redis GEO`, refresh `biz:{id}` caches, re-index `Elasticsearch`, and recompute `avg_rating`.
2. **Read Flow (Nearby Search):** GeoDNS routes the client's `GET /v1/places/nearby` request to the nearest regional `LBS` cluster. `LBS` checks its L1 cache and Redis tile cache first; on a miss, it queries `Redis GEO` (or `Elasticsearch` if text/facets are present) to retrieve candidate `business_id`s within the search area. `LBS` calculates exact Haversine distances, sorts the top K results, hydrates metadata from `biz:{id}`, computes `is_open` dynamically from `hours_json` using the business's local timezone, and returns the JSON response in under `200 ms`.
3. **Media Upload Flow:** When a user attaches a photo to a review, the client requests a pre-signed S3 upload URL from `/v1/media/presign`, uploads the binary directly to S3, and passes the resulting CDN URL in the review payload so application servers never proxy large image bytes.

---

## 5. Deep Dives (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"A basic geohash lookup sounds easy on paper, but three real-world problems trip up most candidates: picking the right spatial index for mixed queries, handling massive density skew between Manhattan and rural Montana, and keeping ratings and indexes fresh without distributed transactions. Let's tackle those three head-on."*

### Deep Dive 1: Spatial Indexing Strategy
- **The Challenge:** Standard 2D B-Tree range queries (`WHERE lat BETWEEN ... AND lng BETWEEN ...`) cannot efficiently intersect two independent ranges, causing PostgreSQL to scan millions of rows. We need a spatial index that narrows 200M businesses down to a few hundred candidates in milliseconds while also supporting optional text search and filters.
- **Options Considered:**

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Geohash / Redis `GEOSEARCH`** | Sub-millisecond RAM lookups; simple prefix/52-bit ZSET scoring; easy to replicate across regions (`~6.4 GB`). | Boundary edge misses (requires querying 9 cells); uniform grid causes hotspots in dense cities; weak at full-text search. | ✅ Chosen for pure nearby browse & tile caching |
| **Quadtree / Google S2 / Uber H3** | Adapts cell size to business density (deep splits in NYC, large cells in rural areas); bounded leaf sizes. | Harder to mutate dynamically; requires custom in-memory service state and periodic rebuilds. | Alternative for custom in-house geo engines |
| **Elasticsearch (`BKD-tree` + Inverted Index)** | Combines full-text search (`"ramen"`), geo-radius, and multi-attribute facets (`price`, `rating`) in one query. | Higher CPU/memory cost per query than Redis; ~1s near-real-time refresh lag. | ✅ Chosen for text + faceted search |
| **PostgreSQL + PostGIS (`GiST` R-Tree)** | Strongly consistent ACID joins and exact polygon queries (e.g., neighborhood boundaries). | Too slow and CPU-intensive to serve `20k–30k QPS` directly without caching. | ✅ Chosen as Source of Truth & fallback |

- **How It Works:** We apply a **"Box First, Circle Second"** pipeline. For pure `"nearby"` browse queries without text keywords, `LBS` queries `Redis GEO` (`GEOSEARCH`) to grab candidate IDs inside a coarse bounding region in under `2 ms`. When the user enters a keyword like `"coffee"` alongside filters, `LBS` routes the query to `Elasticsearch`, which intersects the inverted text index with its `BKD-tree` spatial index. In both cases, `LBS` computes exact Haversine distance only on the small candidate set before returning the sorted top K results.

### Deep Dive 2: Hotspot Mitigation & Read Scaling in Dense Cities
- **The Challenge:** A uniform Geohash precision-5 cell (`~5 km x 5 km`) in rural Wyoming might hold 2 businesses, while the exact same cell size in Manhattan or Tokyo holds over `10,000` businesses. If we shard or cache by fixed geohash cells, dense urban tiles become massive hotkeys that spike Redis CPU and force `LBS` to run Haversine math on thousands of candidates per request.
- **Options Considered:**

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Single-Shard Geohash Partitioning** | Simple key routing. | Severe data and traffic skew; Manhattan shard melts down while rural shards sit idle. | ❌ Rejected |
| **Adaptive Subdivision (Precision-6/7) + Ring Expansion** | Splits dense cells into smaller sub-tiles capped at ~500 POIs; starts with a small radius (`500m`) and expands only if `< 20` results match. | Slightly more complex query logic if a sparse area requires expanding outward. | ✅ Chosen |
| **Full Spatial Index Replication + L1 Cache** | Since the entire `~6.4 GB` spatial index fits in RAM, every regional cluster holds a full replica; L1 in-process cache absorbs lunch-hour spikes. | Requires invalidation/short TTLs on L1 cache. | ✅ Chosen |

- **How It Works:** Because `200M` business coordinates occupy only `~6.4 GB`, we replicate the full geospatial index across regional Redis clusters rather than sharding by geography. To tame Manhattan-scale density, `LBS` uses **ring expansion**—starting with a tight `500m` or `1 km` search in dense areas and only expanding to `5 km` or `20 km` if fewer than `20` matching businesses are found. Simultaneously, an L1 in-process cache on `LBS` nodes holds hot `(geohash_p6, category)` responses for `10–30 seconds`, shielding Redis from thundering herds during lunch rush.

### Deep Dive 3: Keeping Search Indexes & Rating Aggregates Fresh
- **The Challenge:** When a business updates its address or a user posts a 5-star review, we must update `Postgres Primary`, `Redis GEO`, `biz:{id}`, and `Elasticsearch`. Running a distributed two-phase commit (`2PC`) across all four systems would tank write availability and latency, while updating `avg_rating` synchronously inside the review transaction creates row-lock contention on viral restaurants.
- **Options Considered:**

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **2PC / Distributed Transaction** | Strong consistency across DB, Redis, and ES. | Terrible latency; any single store hiccup blocks all writes. | ❌ Rejected |
| **App-Level Dual Write** | Easy to code initially. | Partial failures (Postgres succeeds, ES fails) cause silent data drift. | ❌ Rejected |
| **Debezium CDC + Kafka + Async Aggregators** | Atomic Postgres WAL commits; guaranteed eventual consistency (`< 5s`); zero row-lock contention on `businesses`. | Slight replication lag (`1–5s`) before new businesses or ratings appear in search. | ✅ Chosen |

- **How It Works:** All writes commit atomically to `Postgres Primary` first. Debezium tails the Postgres write-ahead log (WAL) and emits `BusinessUpdated` and `ReviewCreated` events to `Kafka`. Idempotent consumers update `Redis GEO`, refresh `biz:{id}`, and re-index `Elasticsearch`. A dedicated rating-aggregator consumer batches `ReviewCreated` events to recompute `avg_rating` and `review_count` without blocking concurrent reviewers.

---

## 6. Failure Modes & Graceful Degradation

| Component Failure | Impact on Users | Mitigation / Fallback |
| :--- | :--- | :--- |
| **Geohash Boundary Edge Miss** | A coffee shop 10 meters across a geohash grid line is missing from results. | Always query the center geohash cell plus its 8 surrounding neighbors (or use `GEOSEARCH` / `ST_DWithin`), then filter by exact Haversine distance. |
| **Hot Urban Tile Cache Stampede** | Thousands of concurrent lunch-hour requests hit Postgres/ES simultaneously when a hot tile TTL expires. | Use singleflight request coalescing at the `LBS` layer, probabilistic early expiration, and L1 in-process stale-while-revalidate caching. |
| **Redis Cluster Down / Timeout** | Sub-millisecond spatial lookups and `biz:{id}` hydration fail. | Circuit breaker routes `LBS` reads to `Elasticsearch` or `Postgres Read Replicas` (`PostGIS GiST`) with tighter default radius and result limits. |
| **Elasticsearch Outage** | Keyword text search and complex multi-facet queries fail. | Degrade gracefully to `Redis GEO` + basic category filtering so users can still browse nearby places without text search. |
| **CDC / Index Lag & Stale `is_open`** | A newly opened business takes longer than 5s to appear, or cached `is_open: true` becomes wrong at closing time. | Never cache a static `is_open` boolean; store `hours_json` in `biz:{id}` and compute `is_open` dynamically in `LBS` at read time. |

---

## 7. Common Follow-Up Curveballs ("What If?" Q&A)

1. **What if we want to support "Search as I move the map" (pan and zoom)?**
   - *Answer:* Instead of a `(lat, lng, radius)` circle, the client sends a viewport bounding box `(min_lat, min_lng, max_lat, max_lng)` debounced by `300 ms`. The backend decomposes the bounding box into covering Geohash or S2 tiles at a zoom-appropriate precision level so overlapping map pans can still reuse cached tiles.
2. **What if Yelp adds real-time "Wait Time" or "Live Table Availability"?**
   - *Answer:* Keep static metadata (`name`, `hours_json`, `location`) in the long-TTL `biz:{id}` cache, and store volatile dynamic state (`wait_time_mins`, `open_tables`) in a separate fast-expiring Redis hash (`live:{business_id}` with a `60s` TTL) fed by partner POS webhooks over Kafka. `LBS` merges both payloads during the hydration step.
3. **How would the architecture change if entities were moving (e.g., food trucks or Uber drivers) instead of static businesses?**
   - *Answer:* Moving entities flip the read-to-write ratio from `1000:1` reads to massive write throughput (e.g., `500k` GPS pings/sec). We would ingest GPS pings through Kafka into an in-memory `Redis GEO` store with short TTLs for active presence, and completely disable tile result caching because coordinates go stale every few seconds.

> [!TIP]
> **Senior Signals vs. Red Flags**
> - **✅ Senior Signal:** Immediately points out that 2D `(lat, lng)` B-Tree `BETWEEN` queries cause full-table scans, explains **"Box First, Circle Second"**, notices the entire `~6.4 GB` spatial index fits in RAM, handles the **9-cell boundary edge case**, and computes `is_open` dynamically from `hours_json` at read time.
> - **❌ Red Flag:** Computing Haversine distance across every database row in SQL (`O(N)` scan), proposing a `2PC` distributed transaction across Postgres, Redis, and Elasticsearch, or over-engineering WebSocket GPS ingestion for static restaurants that never move.
