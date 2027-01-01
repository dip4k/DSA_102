# 🏗️ System Design Practice Worksheet: Design a Real-Time Gaming Leaderboard

> **Category:** Social & Feeds | **Difficulty:** Easy | **Timebox:** 45 Minutes
> **Primary Patterns:** Sorted Sets (ZSET), High-Throughput Writes, Read Scaling

---

> [!TIP] Everyday Analogy
> Think of a real-time gaming leaderboard like an **arcade cabinet's magnetic high-score board** kept in the back room for instant updates (Redis `ZSET`), backed up by an official match receipt ledger locked in a filing cabinet (PostgreSQL `score_events`). Moving a player's magnet takes a fraction of a second and lets anyone glance at the Top 10 immediately, while the receipt ledger guarantees we can rebuild the entire board from scratch if someone bumps into it and knocks every magnet onto the floor.

## 1. Requirements (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Before jumping into boxes and databases, I want to narrow down the scope so we build the right system for the next 40 minutes. A real-time gaming leaderboard looks simple on the surface, but computing exact ranks across tens of millions of players with sub-100ms latency requires careful data structure and caching choices. Let me confirm the core user actions, security boundaries, and the scale we are targeting."*

### Functional Requirements
1. **Submit and Update Player Scores:** Authoritative game servers submit match results to increment a player's cumulative score or record a new personal best for a given leaderboard and season.
2. **Global Top-K Leaderboard:** Players can fetch the top `K` ranked players (for example, Top 10 or Top 100) along with their global rank, `user_id`, display metadata such as username and avatar, and current score.
3. **Player Rank and Surrounding Neighbors ("Rank Around Me"):** Any player can look up their exact global rank and view the `N` players immediately above and below them (for example, 4 players above and 4 players below).
4. **Friends and Social Leaderboard:** Players can view a filtered leaderboard scoped strictly to their friend list, ranked by their current scores.
5. **Time-Windowed and Seasonal Leaderboards:** The system supports daily, weekly, monthly, or seasonal leaderboards that reset cleanly without downtime.
- **Out of Scope:** Matchmaking algorithms, anti-cheat detection mechanics inside the game engine, friend-graph management, and automated payment or reward payouts.

### Non-Functional Requirements
| Requirement | Target / Expectation | Why It Matters for Design |
| :--- | :--- | :--- |
| **Scale** | `5M` DAU, `25M` MAU; `~2,500 - 3,000` peak Write QPS; `~10,000 - 20,000` peak Read QPS | Reads outnumber writes by `5x - 10x`, requiring fast in-memory ranking and aggressive read caching. |
| **Consistency vs. Availability** | `99.99%` read availability (AP-leaning; eventual consistency of `< 1s` acceptable) | A leaderboard outage or slow read must never block gameplay; a sub-second delay before a new score appears is completely acceptable. |
| **Latency** | `p99 < 50ms - 100ms` for Top-K and Rank-Around-Me queries; `< 1s` write propagation | Players check the leaderboard between matches, so rank lookups must feel instantaneous without full-table scans. |
| **Durability** | Zero permanent loss of authoritative match scores | Even if the in-memory ranking engine crashes, we must be able to rebuild the entire leaderboard from a durable source of truth. |
| **Security & Anti-Tamper** | Only authenticated Game Servers can submit scores | Untrusted Game Clients must never call the score-submission endpoint directly, preventing trivial score-spoofing attacks. |

### Back-of-the-Envelope Estimation (Only What Drives Design)

Before we draw a single architecture box, a quick napkin calculation keeps us from over-engineering on day one. The biggest surprise in this problem is memory: even with 25 million monthly active players, the entire global leaderboard fits inside roughly 2 to 3 GB of Redis RAM—well within a single modern server. That single number tells us we can start with one clean Redis `ZSET` primary plus read replicas rather than immediately designing a complex distributed sharding layer.

- **Write QPS:** Assuming `5M` DAU play an average of `10` matches per day, the system processes `5,000,000 * 10 = 50M` score updates daily. That averages out to `50,000,000 / 86,400 ~= 580` Write QPS. Applying a `4x - 5x` peak multiplier for evening hours and tournament endings gives `~2,500 - 3,000` peak Write QPS.
- **Read QPS:** Leaderboards are read-heavy, typically experiencing `5x - 10x` more reads than writes as players check standings between games. This yields `~10,000 - 20,000` peak Read QPS.
- **Memory Footprint (Redis `ZSET`):** Each `ZSET` entry stores a `user_id`, a 64-bit floating-point `score`, and internal skip-list and hash-table pointers, which consumes roughly `64 bytes` to `100 bytes` per active player. For `25M` MAU, `25,000,000 * 64 bytes ~= 1.6 GB` (or `~2 GB - 3 GB` of total RAM including allocator and dictionary overhead). This is a crucial insight: the entire `25M`-player global leaderboard fits comfortably in RAM on a single modern Redis node (`16 GB - 64 GB` RAM), meaning we do not need complex distributed `ZSET` sharding on day one, though we will still add read replicas for QPS and high availability.
- **Persistent Storage (5-Year History):** Storing `50M` score events per day at `~100 bytes` per event requires `5 GB/day`, which equals `~1.8 TB/year` or `~9 TB` over 5 years in durable append-only storage.

---

## 2. Core Entities (~4 minutes)

> 💭 **Thinking Out Loud:**
> *"Now that we know what the system needs to do and that our active dataset fits in memory, let's identify the core data objects. We need a durable source of truth for player profiles, match score events, and current standings so we can recover from any cache failure, alongside an in-memory sorted structure for fast ranking."*

| Entity | Key Fields | Notes / Relationships |
| :--- | :--- | :--- |
| **`users`** | `user_id`, `username`, `avatar_url`, `region`, `created_at` | Stores player display metadata in PostgreSQL and is cached in Redis for fast Top-K enrichment. |
| **`leaderboards`** | `leaderboard_id`, `game_mode`, `season_id`, `reset_policy` | Tracks metadata for active and archived leaderboards (e.g., `global:2026_12`). |
| **`score_events`** | `event_id`, `idempotency_key`, `leaderboard_id`, `user_id`, `score_delta`, `match_id`, `created_at` | Immutable append-only audit log of match submissions; guarantees idempotency and powers anti-cheat audits. |
| **`user_scores` / Redis `ZSET`** | `leaderboard_id`, `user_id`, `score`, `updated_at` | Authoritative materialized score in PostgreSQL (for cold recovery) paired with the live Redis `ZSET` for `O(log N)` ranking. |

### Concrete Schema & Indexes

No single database handles both durable auditability and sub-millisecond global ranking equally well, so we deliberately split responsibilities across three layers. PostgreSQL serves as our durable source of truth for player profiles, match history, and recoverable scores, while DynamoDB offers an optional drop-in alternative if raw event writes ever outgrow a single relational writer. Finally, Redis holds the live sorted leaderboard and profile cache purely in RAM so read queries never stall on disk scans.

#### A. Durable Relational Store (PostgreSQL — Source of Truth & Profile Metadata)
```sql
CREATE TABLE users (
    user_id       BIGINT PRIMARY KEY,
    username      VARCHAR(64) NOT NULL,
    avatar_url    TEXT,
    region        VARCHAR(16) NOT NULL,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE leaderboards (
    leaderboard_id VARCHAR(64) PRIMARY KEY,
    game_mode      VARCHAR(32) NOT NULL,
    season_id      VARCHAR(32) NOT NULL,
    reset_policy   VARCHAR(32) NOT NULL,
    created_at     TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Authoritative current score per user per leaderboard (used for cold recovery / hydration)
CREATE TABLE user_scores (
    leaderboard_id VARCHAR(64) NOT NULL,
    user_id        BIGINT NOT NULL,
    score          DOUBLE PRECISION NOT NULL DEFAULT 0,
    updated_at     TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (leaderboard_id, user_id)
);

-- Index for batch hydration or top-N fallback queries
CREATE INDEX idx_user_scores_lb_score
    ON user_scores (leaderboard_id, score DESC);

-- Append-only match score log for idempotency & auditability
CREATE TABLE score_events (
    event_id        UUID PRIMARY KEY,
    idempotency_key VARCHAR(128) NOT NULL UNIQUE,
    leaderboard_id  VARCHAR(64) NOT NULL,
    user_id         BIGINT NOT NULL,
    score_delta     DOUBLE PRECISION NOT NULL,
    match_id        VARCHAR(64) NOT NULL,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_score_events_user_time
    ON score_events (user_id, created_at DESC);
```

#### B. High-Throughput NoSQL Alternative (DynamoDB — Optional at 50M+ Events/Day)
If write volume grows well beyond PostgreSQL single-writer limits, `score_events` can be offloaded to DynamoDB using a Partition Key (PK) of `USER#<user_id>` and a Sort Key (SK) of `LB#<leaderboard_id>#<timestamp>#<match_id>`. Attributes include `score_delta` and `idempotency_key`, enforced via a conditional write (`attribute_not_exists(idempotency_key)`).

#### C. In-Memory Ranking Engine (Redis `ZSET` & Profile Cache)
- **Ranking Key (`ZSET`):** `lb:{leaderboard_id}` (for example, `lb:global:2026_12`), where the member is `{user_id}` and the score is a 64-bit IEEE 754 float supporting tie-breaking.
- **User Profile Cache (`Hash` / `String`):** `user:profile:{user_id}` storing `{username, avatar_url}` so Top-K reads can enrich player details in a single `MGET` without touching PostgreSQL.

---

## 3. API / System Interface (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Next, I will define the API contract so every functional requirement maps cleanly to an endpoint. Notice that score submission is strictly an internal machine-to-machine endpoint authenticated via Game Server tokens and protected by an `Idempotency-Key`, while read endpoints are exposed to game clients."*

The four endpoints below separate trusted write traffic from high-volume player reads, allowing us to scale, rate-limit, and secure each path independently. Writes flow through an asynchronous submission endpoint that returns `202 Accepted` immediately, while the three read endpoints map directly to the Top-K, Rank-Around-Me, and Friends screens in the game UI.

> [!IMPORTANT]
> **Anti-Tamper Talk Track:** `POST /scores` is strictly server-to-server (`m2m_jwt`) rather than exposed to game clients because any client-facing device can be inspected, intercepted, and spoofed with arbitrary score payloads.

### Endpoint 1: Submit Score (Internal / Game Server Only)
```http
POST /v1/leaderboards/{leaderboard_id}/scores
Authorization: Bearer <server_m2m_jwt>
Idempotency-Key: <match_id>:<user_id>

{
  "user_id": 12345,
  "score_delta": 250,
  "match_id": "m_987654",
  "mode": "INCREMENT"
}

-> 202 Accepted
{
  "status": "accepted",
  "user_id": 12345,
  "leaderboard_id": "global:2026_12"
}
```
- **Edge Status Codes:** Returns `400 Bad Request` for negative or invalid `score_delta` values, `401 Unauthorized` or `403 Forbidden` if an untrusted game client attempts direct submission, `409 Conflict` if the `Idempotency-Key` was already processed with a different payload (or `200 OK` with the cached result on exact retry), and `429 Too Many Requests` when rate limits are exceeded.

### Endpoint 2: Get Top-K Global Leaderboard
```http
GET /v1/leaderboards/{leaderboard_id}/top?limit=100&offset=0
Authorization: Bearer <client_jwt>

-> 200 OK
{
  "leaderboard_id": "global:2026_12",
  "entries": [
    { "rank": 1, "user_id": 9981, "username": "ApexPro", "avatar_url": "https://cdn.example.com/a/9981.png", "score": 98500 }
  ]
}
```
- **Edge Status Codes:** Returns `400 Bad Request` if `limit > 100` (we clamp or reject oversized page requests to protect memory and bandwidth), and `404 Not Found` for an unknown `leaderboard_id`.

### Endpoint 3: Get Player Rank & Neighbors ("Rank Around Me")
```http
GET /v1/leaderboards/{leaderboard_id}/users/{user_id}/rank?neighbors=4
Authorization: Bearer <client_jwt>

-> 200 OK
{
  "user_rank": 42150,
  "user_score": 4120,
  "neighbors": [
    { "rank": 42146, "user_id": 5510, "username": "Nova", "score": 4128 },
    { "rank": 42150, "user_id": 12345, "username": "Shadow", "score": 4120 }
  ]
}
```
- **Edge Status Codes:** Returns `404 Not Found` if the player has not yet recorded a score on this leaderboard.

### Endpoint 4: Get Friends Leaderboard
```http
GET /v1/leaderboards/{leaderboard_id}/users/{user_id}/friends
Authorization: Bearer <client_jwt>

-> 200 OK
{
  "leaderboard_id": "global:2026_12",
  "entries": [
    { "rank": 1, "user_id": 8821, "username": "Teammate1", "score": 6400 },
    { "rank": 2, "user_id": 12345, "username": "Shadow", "score": 4120 }
  ]
}
```

---

## 4. High-Level Design & Data Flow (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Let's evolve our architecture in three clear stages: a simple relational baseline to validate the data model, a better design that replaces slow SQL rank scans with Redis Sorted Sets and asynchronous Kafka ingestion, and an enhanced production architecture that scales reads with replicas and local L1 caching."*

### Version 1: Simple (Baseline MVP)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    GS["🎮 Game Server"] --> LB["⚖️ Load Balancer"]
    Client["📱 Game Client"] --> LB
    LB --> API["⚙️ Leaderboard Service"]
    API --> PG[("🗄️ PostgreSQL")]

    style GS fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Client fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style LB fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style API fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style PG fill:#eceff1,stroke:#455a64,color:#263238
```
- **Block Explanation:**
  - **Game Server & Game Client:** Game Servers submit match scores after games conclude, while Game Clients query Top-K and Rank-Around-Me views.
  - **Load Balancer:** Terminates TLS and distributes incoming HTTP requests across stateless service instances.
  - **Leaderboard Service:** Validates requests, executes SQL `UPSERT` statements on `user_scores`, and runs `ORDER BY score DESC LIMIT 100` for Top-K reads.
  - **PostgreSQL:** Acts as the single storage engine for user profiles, match logs, and current rankings.
  - **Where It Breaks:** Computing a player's rank in SQL requires `SELECT COUNT(*) FROM user_scores WHERE score > :user_score`, which forces an `O(N)` index or table scan on every single rank lookup. Across `25M` rows and `10,000 - 20,000` Read QPS, database CPU saturates immediately and `p99` latency spikes to multiple seconds, while concurrent `UPSERT` queries trigger row-level lock contention.

### Version 2: Better (Scaled Core with Redis `ZSET` & Kafka)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    GS["🎮 Game Server"] --> GW["🛡️ API Gateway"]
    Client["📱 Game Client"] --> GW
    GW --> WriteAPI["✍️ Write Service"]
    GW --> ReadAPI["🔍 Query Service"]
    WriteAPI --> Kafka["📨 Kafka"]
    Kafka --> Worker["⚙️ Score Workers"]
    Worker --> Redis[("⚡ Redis ZSET")]
    Worker --> PG[("🗄️ PostgreSQL")]
    ReadAPI --> Redis

    style GS fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Client fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style GW fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style WriteAPI fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style ReadAPI fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style Kafka fill:#fff8e1,stroke:#f9a825,color:#f57f17
    style Worker fill:#e0f7fa,stroke:#00838f,color:#006064
    style Redis fill:#ffebee,stroke:#c62828,color:#b71c1c
    style PG fill:#eceff1,stroke:#455a64,color:#263238
```

Why does Redis `ZSET` beat PostgreSQL by orders of magnitude here? Internally, a `ZSET` pairs a hash table (giving `O(1)` score lookup by `user_id`) with a skip list (a layered sorted linked list that lets Redis jump across millions of players in `O(log N)` steps instead of running full-table SQL `ORDER BY` or `COUNT(*)` scans). That dual structure lets both `Top-K` and `Rank Around Me` finish in under a millisecond even at 25 million entries. To break ties fairly without extra lookups, we tuck an inverted timestamp into the fractional part of the 64-bit floating-point score so whichever player hit that score first naturally floats slightly higher.

- **Block Explanation (What Each Block Adds):**
  - **API Gateway:** Enforces mTLS/JWT authentication (blocking untrusted clients from write routes) and applies rate limiting (`429`).
  - **Kafka & Score Workers:** Buffers bursty match-end traffic (`2,500 - 3,000+` peak Write QPS), decouples ingestion from downstream database writes, and enables replay if a consumer fails.
  - **Redis `ZSET`:** Replaces PostgreSQL for live rank calculations. Backed by a Hash Table and a Skip List, Redis executes score updates (`ZADD`/`ZINCRBY`) and rank lookups (`ZREVRANK`) in `O(log N)` time, and range reads (`ZREVRANGE`) in `O(log N + M)` time.
  - **PostgreSQL (Async Source of Truth):** Receives durable `score_events` and `user_scores` updates from Score Workers so the entire Redis `ZSET` can be rebuilt if memory is lost.

### Version 3: Enhanced (Production Resilience, Read Scaling & Edge Caching)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 14}}}%%
flowchart LR
    Client["📱 Game Client"] --> CDN["🌐 CDN / Edge"]
    CDN --> ReadAPI["🔍 Query Service + L1"]
    GS["🎮 Game Server"] --> Kafka["📨 Kafka"]
    Kafka --> Worker["⚙️ Score Workers"]
    Worker --> RedisP[("⚡ Redis Primary")]
    Worker --> PG[("🗄️ PostgreSQL")]
    RedisP --> RedisR[("⚡ Redis Replicas")]
    ReadAPI --> RedisR
    ReadAPI --> ProfCache[("👤 Profile Cache")]

    style Client fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style CDN fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style ReadAPI fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style GS fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Kafka fill:#fff8e1,stroke:#f9a825,color:#f57f17
    style Worker fill:#e0f7fa,stroke:#00838f,color:#006064
    style RedisP fill:#ffebee,stroke:#c62828,color:#b71c1c
    style RedisR fill:#ffebee,stroke:#c62828,color:#b71c1c
    style PG fill:#eceff1,stroke:#455a64,color:#263238
    style ProfCache fill:#ede7f6,stroke:#4527a0,color:#311b92
```
- **Block Explanation (What Each Block Adds):**
  - **Redis Primary + Read Replicas:** Separates write traffic (`ZADD`/`ZINCRBY` on Primary) from heavy `10,000 - 20,000` QPS read traffic (`ZREVRANK`/`ZREVRANGE` distributed across Read Replicas).
  - **CDN & L1 In-Memory App Cache:** Caches the Top-100 global leaderboard in the Query Service's local memory (and optionally at the CDN edge) with a short `1s - 5s` TTL, eliminating over `90%` of Redis hits for the hottest query.
  - **Profile Cache (`MGET`) & Circuit Breakers:** Caches `{username, avatar_url}` in Redis/Memcached so Top-K hydration never touches PostgreSQL, while circuit breakers fall back to stale L1 Top-100 data if Redis experiences transient degradation.
  - **Time-Windowed Partitioning & `UNLINK`:** Uses seasonal/regional keys (`lb:na:2026_12`) to bound memory and reclaims expired boards asynchronously with `UNLINK` instead of blocking `DEL`.

| HLD Version | What Changed | Bottleneck Solved | Trade-Off Added |
| :--- | :--- | :--- | :--- |
| **V1: Simple** | Single Leaderboard Service + PostgreSQL | None (baseline MVP) | `O(N)` `COUNT(*)` rank scans saturate CPU; row lock contention on `UPSERT` |
| **V2: Better** | Added Kafka + Score Workers + Redis `ZSET` | Eliminates `O(N)` rank scans (`O(log N)` in Redis) and absorbs write bursts | Eventual consistency (`< 1s` lag); must keep Redis and PostgreSQL synchronized |
| **V3: Enhanced** | Added Redis Read Replicas, L1/CDN Cache, Profile Cache, `UNLINK` | Scales Read QPS to `20k+` and eliminates Top-100 hot-key pressure | Top-100 views may be `1s - 5s` stale; higher operational complexity for replicas |

### Step-by-Step Data Flow
1. **Write Flow (Score Submission):** When a match ends, the authoritative Game Server sends a `POST /scores` request with an `Idempotency-Key` (`match_id:user_id`). The Write Service validates the server JWT and publishes the event to Kafka, immediately returning `202 Accepted`. Score Workers consume the event, verify idempotency against Redis (`SETNX`) and PostgreSQL (`score_events`), persist the authoritative score to `user_scores`, and update the live Redis `ZSET` Primary via `ZINCRBY` (or `ZADD GT` for high-score mode).
2. **Read Flow (Top-K & Rank-Around-Me):** For Top-100 requests, the Query Service first checks its local L1 in-memory cache (`1s - 5s` TTL); on a cache miss, it reads from a Redis Read Replica via `ZREVRANGE lb:{id} 0 99 WITHSCORES` and enriches usernames using a batched `MGET` against the Profile Cache. For Rank-Around-Me, the Query Service calls `ZREVRANK` to find the player's exact 0-based index `R`, then executes `ZREVRANGE` from `max(0, R - 4)` to `R + 4` and enriches the 9 entries in parallel.
3. **Friends Read Flow:** The Query Service retrieves the user's friend IDs from the Social Graph cache, pipelines `ZMSCORE lb:{id} friend_1 friend_2 ...` against a Redis Read Replica, and sorts the resulting scores in application memory before returning the ranked list.

---

## 5. Deep Dives (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Our V3 architecture handles tens of thousands of queries per second, but real interviews test the subtle edge cases. Let's dive into three tricky areas: fair tie-breaking inside a Redis `ZSET`, scaling the Friends Leaderboard without write amplification, and sharding if our user base grows 10x beyond a single Redis node."*

### Deep Dive 1: Tie-Breaking in Redis `ZSET`
- **The Challenge:** By default, when two players have the exact same score (for example, `1000` points), Redis `ZSET` breaks ties lexicographically by the `member` string (`user_id`). That is unfair because the player who achieved `1000` points *earlier* should hold the higher rank.

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Option A: Fractional Timestamp Encoding** | Zero extra Redis memory or round trips; works natively with `ZREVRANK` and `ZREVRANGE` | Must stay within 53-bit IEEE-754 double precision (`~9 * 10^15`) to avoid rounding errors | ✅ Chosen |
| **Option B: App-Layer Secondary Lookup** | Exact precision for arbitrarily large scores | Breaks `ZREVRANK` accuracy across page boundaries; adds DB latency on reads | ❌ Rejected |

- **How It Works:** We encode both the player's score and an inverted timestamp into the 64-bit IEEE-754 float stored by Redis: `composite_score = actual_score + (1.0 - (timestamp_sec / MAX_TS))`, or by bit-shifting integer scores within the 53 bits of exact integer precision (`~9 * 10^15`). Because an earlier timestamp produces a smaller `timestamp_sec`, subtracting it from `1.0` yields a larger fractional value, ensuring the player who reached the score first always ranks higher natively inside Redis.

### Deep Dive 2: Friends Leaderboard at Scale
- **The Challenge:** A global `ZSET` cannot filter directly by an arbitrary user's friend list (`F` friends, typically `10 - 500` players).

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Option A: On-Read `ZMSCORE` + In-Memory Sort** | Zero write amplification; zero extra `ZSET` memory; `< 5ms` for `F <= 500` | Slower if a celebrity user has `100k+` friends (mitigated by capping/paginating friends) | ✅ Chosen |
| **Option B: Per-User Friend `ZSET` Fan-Out** | Fast `O(log F)` reads | Massive `O(F)` write amplification per match and `O(N * F)` RAM explosion | ❌ Rejected |

- **How It Works:** Instead of maintaining millions of duplicate `ZSET` keys per user, the Query Service fetches the player's friend IDs from the Social Graph cache and issues a single pipelined `ZMSCORE lb:{id} friend_1 friend_2 ...` command to a Redis Read Replica. Redis looks up each friend's score in `O(1)` per member (`O(F)` total), and the Query Service sorts those `F` scores in memory in `O(F log F)` microseconds.

### Deep Dive 3: Sharding Beyond a Single Redis Node (`100M+` Users or `100k+` Write QPS)
- **The Challenge:** A single Redis `ZSET` key hashes to one slot on one Redis primary node. If a game grows to `100M+` concurrent players or exceeds a single node's CPU write limit, one `ZSET` will become a bottleneck.

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Option A: Logical Partitioning (Region / Season / Tier)** | Preserves exact `ZREVRANK` per board; natural product fit; keeps each `ZSET` under `10M` users | Does not produce a single unified global rank across all partitions | ✅ Chosen (First Step) |
| **Option B: Score-Range Bucketing + Counters** | Horizontally scales writes across multiple Redis shards | Global rank across buckets is eventually consistent unless coordinated with heavy locks | ⚠️ Use only at extreme scale |

- **How It Works:** First, we partition leaderboards logically by region, season, or league tier (`lb:na:gold:2026_12`), which keeps each `ZSET` small and preserves exact `O(log N)` ranks. If a single global board still outgrows one node, we split scores into fixed ranges (for example, `0-999`, `1000-4999`, `5000+`) across different shards and maintain atomic counters per bucket so a player's global rank is the sum of players in higher buckets plus their `ZREVRANK` within their own bucket.

---

## 6. Failure Modes & Graceful Degradation

| Component Failure | Impact on Users | Mitigation / Fallback |
| :--- | :--- | :--- |
| **Redis Node Crash / Memory Eviction** | Live rank lookups and updates fail temporarily | Enable Redis `AOF` (`appendfsync everysec`) + Replicas; treat Redis as a **rebuildable materialized view** and run a background hydration job from PostgreSQL `user_scores` on cold recovery. |
| **Hot-Key / Celebrity Read Spike** | Top-100 queries overwhelm a single Redis shard | Serve Top-100 from L1 in-memory app cache (`1s - 5s` TTL) + CDN + Redis Read Replicas, and use request coalescing (singleflight) on cache misses. |
| **Duplicate Score Submissions on Retry** | Player's score increments twice for one match | Enforce `Idempotency-Key` (`match_id:user_id`) checked via Redis `SETNX` and a `UNIQUE` constraint in PostgreSQL `score_events` before applying `ZINCRBY`. |
| **Kafka / Score Worker Lag** | New match scores take longer than `1s` to appear | Autoscale Score Worker pods based on Kafka consumer lag; gameplay and read paths remain completely unaffected. |

---

## 7. Common Follow-Up Curveballs ("What If?" Q&A)

1. **What if we need to reset the leaderboard every Sunday at midnight without downtime or blocking Redis?**
   - *Answer:* Never run `DEL` or `FLUSHDB` on a `25M`-entry `ZSET`, because deleting millions of nodes synchronously blocks Redis's single-threaded event loop and causes timeouts. Instead, use time-stamped keys (`lb:weekly:2026_w51` -> `lb:weekly:2026_w52`) so traffic switches atomically at midnight, and then run `UNLINK` on the old key to reclaim memory asynchronously in a background thread.
2. **What if a player hasn't played in 6 months—should they stay in Redis RAM forever?**
   - *Answer:* No, keeping inactive players in RAM wastes expensive memory. We can run a periodic sweep to evict players inactive for `30 - 90` days from the Redis `ZSET` (keeping Top-N and active players in RAM) and fall back to PostgreSQL `user_scores` if a returning player requests their historical rank.
3. **What if a malicious player intercepts the API call and sends `score_delta: 999999`?**
   - *Answer:* Game Clients never have permission to call the score-submission endpoint. Only authoritative Game Servers submit scores over mTLS with signed M2M JWTs, and the Write Service validates `Idempotency-Key` alongside sane per-match score bounds before enqueuing to Kafka.

> [!TIP]
> **Senior Signals vs. Red Flags**
> - **✅ Senior Signal:** Immediately identifies why SQL `COUNT(*)` fails (`O(N)` scan), selects Redis `ZSET` (`O(log N)`), sizes RAM accurately (`25M * ~64B` fits on 1 node) instead of over-sharding early, and handles tie-breaking (53-bit float limits), `Idempotency-Key`, `UNLINK` resets, and durable DB hydration.
> - **❌ Red Flag:** Trusts the Game Client to submit scores directly, uses `DEL` or `KEYS *` in production Redis for season resets, treats Redis as the sole durable store with no DB backup, or fans out every match score to every friend's `ZSET`.
