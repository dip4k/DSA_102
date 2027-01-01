# 🏗️ System Design Practice Worksheet: Design Twitter / X News Feed

> **Category:** Social & Feeds | **Difficulty:** Medium | **Timebox:** 45 Minutes
> **Primary Patterns:** Scaling Reads, Fan-out on Write vs. Read, Hot Keys, Caching

> [!TIP] Everyday Analogy
> Think of Twitter's hybrid news feed like a **neighborhood newspaper delivery route**. When a regular friend writes a note, it gets dropped directly into each subscriber's mailbox right away so reading takes zero effort (fan-out on write). When a mega-celebrity publishes a front-page story, stuffing millions of mailboxes would jam the postal trucks, so they place one stack at the town kiosk that readers grab whenever they walk by (fan-out on read).

---

## 1. Requirements (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Before jumping into databases and caches, I want to lock down the core user actions and understand the read-versus-write balance. A social feed like Twitter or X is heavily read-skewed—users scroll their timeline far more often than they tweet—so our entire architecture will revolve around making timeline reads fast while keeping writes resilient and non-blocking."*

### Functional Requirements
1. **Create Post (Tweet):** Users can publish short text posts up to 280 characters, optionally attaching images or videos uploaded via pre-signed object storage URLs.
2. **Follow and Unfollow:** Users can follow or unfollow other accounts, forming an asymmetric directed social graph where following someone does not require mutual approval.
3. **View Home Timeline:** Users can load a personalized, reverse-chronological feed aggregating recent posts from all accounts they follow.
4. **Infinite Scroll Pagination:** Users can scroll backward through older posts smoothly without seeing duplicate items or missing posts when new tweets arrive.
- **Out of Scope:** Machine-learning-ranked "For You" feeds, full-text search, direct messaging, trending hashtags, and real-time push notifications are excluded so we can focus on core feed generation and delivery.

### Non-Functional Requirements
| Requirement | Target / Expectation | Why It Matters for Design |
| :--- | :--- | :--- |
| **Scale** | 300M DAU, ~100:1 read-to-write ratio (~700K read QPS, ~7K write QPS avg; >1.5M read QPS peak) | Read throughput is two orders of magnitude higher than writes, demanding pre-computed timelines and multi-layer caching. |
| **Consistency vs. Availability** | Eventual consistency (AP); 1–5 seconds propagation delay is acceptable | Timeline reads must stay available during partial outages; followers do not need to see a new post instantaneously. |
| **Latency** | Home timeline `p99 < 200ms`; post creation `p99 < 500ms` | Slow feeds destroy engagement, so fan-out work must happen asynchronously off the write request path. |
| **Durability** | Zero data loss for published posts; timeline caches are rebuildable | Durable post storage is the source of truth, whereas Redis timelines can be lazily reconstructed on a cache miss. |

### Back-of-the-Envelope Estimation (Only What Drives Design)

Before picking specific databases or cache layouts, let's translate those product targets into rough traffic and memory numbers. Doing this quick math confirms just how lopsided our read-to-write workload is and tells us whether a pre-computed timeline cache can realistically fit in RAM. It also gives us concrete throughput ceilings to test our design against when we evolve the architecture later.

- **Write QPS (Posts):** Assuming 300M daily active users publish an average of 2 posts per day, we handle `600M` posts/day. That averages out to `600M / 86,400 ~= 7,000 writes/sec`, with peak traffic (`2x–3x`) reaching `15,000–20,000 writes/sec`.
- **Read QPS (Home Timeline):** With a 100:1 read-to-write ratio (around 200 timeline loads per user per day, or `60B` reads/day), average read traffic is `~700,000 reads/sec`, spiking past `1.5M reads/sec` during major live events.
- **Storage & Cache Memory:** At roughly 500 bytes of metadata per post, `600M` daily posts consume `300 GB/day` (`~110 TB/year`), excluding media blobs stored in S3/CDN. For the timeline cache, storing 800 64-bit Snowflake `post_id`s per active user takes `800 * 8 bytes = 6.4 KB/user`. Across 300M active users, raw IDs require `~1.92 TB` of RAM (`~3–4 TB` with Redis overhead), which fits comfortably across a distributed Redis cluster when inactive users (>30 days) are evicted.

---

## 2. Core Entities (~4 minutes)

> 💭 **Thinking Out Loud:**
> *"Now that we have the scale numbers, let's define our core domain entities and choose the right storage model for each. Separating the social graph, durable post content, and ephemeral timeline IDs lets us optimize each store for its exact access pattern."*

| Entity | Key Fields | Notes / Relationships |
| :--- | :--- | :--- |
| **`User`** | `user_id`, `username`, `follower_count`, `is_celebrity`, `last_active_at` | Stores profile metadata and flags high-follower accounts (`> 100,000` followers) to drive hybrid fan-out routing. |
| **`Follow`** | `follower_id`, `followee_id`, `created_at` | Directed edge in the social graph; dual-indexed to support both "who follows X" (push) and "who X follows" (pull). |
| **`Post`** | `post_id`, `user_id`, `content`, `media_urls`, `created_at` | Immutable record identified by a 64-bit time-sortable Snowflake ID (`timestamp \| datacenter_id \| worker_id \| sequence`). |
| **`TimelineCache`** | `feed:{user_id}` (`ZSET` of `post_id`), `celeb_posts:{user_id}` | Pre-computed Redis sorted sets storing only `post_id`s scored by timestamp/Snowflake ID, capped at 800 items per user. |

### Concrete Schema & Indexes

Because our feed combines push and pull paths, the database schema has to answer two opposite graph questions quickly without full-table scans. The `follows` table uses a composite primary key alongside a reversed secondary index so we can look up both who a user follows and who follows a given author in constant-ish index time. Meanwhile, `posts` relies on time-ordered keys so profile timelines and celebrity lookups always return the newest posts first without an expensive sort step.

Every post is assigned a **64-bit Snowflake ID** packing a timestamp, worker/datacenter identifier, and per-millisecond sequence number into one integer, which lets independent servers generate globally unique, naturally time-sortable IDs without central database locking. Storing only these compact 8-byte `post_id`s inside each Redis `feed:{user_id}` sorted set—rather than duplicating full 500-byte tweet payloads across millions of followers—keeps the entire 300M-user timeline cache within `~3–4 TB` of RAM.

```sql
-- Users Table (Relational / Sharded by user_id)
CREATE TABLE users (
    user_id        BIGINT PRIMARY KEY,
    username       VARCHAR(32) UNIQUE NOT NULL,
    display_name   VARCHAR(64) NOT NULL,
    follower_count INT NOT NULL DEFAULT 0,
    is_celebrity   BOOLEAN NOT NULL DEFAULT FALSE, -- true when follower_count > 100,000
    last_active_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    created_at     TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Follows Table (Directed Social Graph - Sharded or Dual-Indexed)
-- Primary key answers: "Who does user X follow?" (fan-out on read / celebrity lookup)
-- Secondary index answers: "Who follows user Y?" (fan-out on write)
CREATE TABLE follows (
    follower_id BIGINT NOT NULL,
    followee_id BIGINT NOT NULL,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (follower_id, followee_id)
);
CREATE INDEX idx_follows_followee ON follows (followee_id, follower_id);

-- Posts Table (High-write store: Cassandra/DynamoDB or Sharded Postgres)
-- DynamoDB / Cassandra Equivalent:
--   Partition Key: user_id (fetches a user's profile posts or celebrity timeline)
--   Sort Key:      post_id (64-bit Snowflake ID -> natural reverse-chronological order)
--   KV / Post-by-ID lookup used during timeline hydration
CREATE TABLE posts (
    post_id    BIGINT PRIMARY KEY, -- 64-bit time-sortable Snowflake ID
    user_id    BIGINT NOT NULL,
    content    VARCHAR(280) NOT NULL,
    media_urls JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_posts_user_time ON posts (user_id, post_id DESC);
```

- **Redis Data Structures:**
  - `feed:{user_id}` (`ZSET`): Stores `post_id` members scored by their Snowflake ID (or epoch milliseconds) and is trimmed after each push with `ZREMRANGEBYRANK feed:{user_id} 0 -801`.
  - `celeb_posts:{celeb_user_id}` (`ZSET`): Stores the latest 200–500 `post_id`s for each celebrity account so readers can pull them quickly without hitting the database.
  - `post:{post_id}` (`STRING` / `HASH`): Caches serialized JSON/Protobuf post payloads with a 24–72 hour TTL for fast hydration.

---

## 3. API / System Interface (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Let's map each functional requirement to a clean REST contract. On write endpoints like creating a post, I'll include an `Idempotency-Key` header so mobile clients retrying over flaky networks never publish duplicate tweets. On the feed read endpoint, I'll use cursor-based pagination instead of page offsets."*

### Endpoint 1: Create Post
```http
POST /v1/posts
Authorization: Bearer <token>
Idempotency-Key: <uuid>
Content-Type: application/json

{
  "content": "Launching our new distributed feed architecture today!",
  "media_keys": ["media/u123/img_991.jpg"]
}

-> 201 Created
{
  "post_id": "1874920193847291904",
  "created_at": "2026-12-22T10:00:00Z"
}
```
- **Edge Status Codes:** `400 Bad Request` (empty content or exceeds 280 characters), `409 Conflict` (duplicate `Idempotency-Key` in flight or mismatched payload), `413 Payload Too Large` (oversized request body), `429 Too Many Requests` (rate limit or spam protection triggered).

### Endpoint 2: Fetch Home Timeline

Because new tweets constantly arrive while a user scrolls, we use cursor-based pagination anchored to the last `post_id` instead of SQL `OFFSET`, preventing skipped or duplicated posts mid-scroll.

```http
GET /v1/feed/home?cursor=MTg3NDkyMDE5Mzg0NzI5MTkwNA==&limit=20
Authorization: Bearer <token>

-> 200 OK
{
  "posts": [
    {
      "post_id": "1874920193847291904",
      "author": { "user_id": "42", "username": "alex_dev", "display_name": "Alex" },
      "content": "Launching our new distributed feed architecture today!",
      "media_urls": ["https://cdn.example.com/media/u123/img_991.jpg"],
      "created_at": "2026-12-22T10:00:00Z"
    }
  ],
  "next_cursor": "MTg3NDkxODAwMDAwMDAwMDAwMA=="
}
```
- **Edge Status Codes:** `400 Bad Request` (malformed base64 cursor or `limit > 100`), `429 Too Many Requests` (client exceeds read quota).

### Endpoint 3: Follow / Unfollow User
```http
POST /v1/users/{target_id}/follow
Authorization: Bearer <token>

-> 204 No Content
```
```http
DELETE /v1/users/{target_id}/follow
Authorization: Bearer <token>

-> 204 No Content
```
- **Edge Status Codes:** `404 Not Found` (target user does not exist), `409 Conflict` (attempting to follow yourself or hitting maximum follow cap), `429 Too Many Requests` (follow-spam throttle). Returning `204 No Content` on duplicate `POST` follow requests keeps the operation idempotent.

---

## 4. High-Level Design & Data Flow (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Let's evolve the architecture in three stages. First, we'll build a simple baseline to prove correctness. Second, we'll introduce hybrid fan-out with Kafka and Redis to handle 700,000 read QPS without melting down on celebrity posts. Third, we'll harden the system for production with L1 local caches, a media CDN, and circuit breakers."*

Because read traffic outweighs writes by roughly 100 to 1, jumping straight to a sprawling microservice diagram makes it harder to justify why each component exists. Walking from Version 1 through Version 3 lets us start with the simplest working baseline, expose the exact read-time bottleneck that breaks it, and earn each layer—asynchronous Kafka fan-out, Redis hybrid timelines, and L1 hot-key defenses—one trade-off at a time.

### Version 1: Simple (Baseline MVP)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Client["📱 Client"] --> LB["⚖️ Load Balancer"]
    LB --> API["⚙️ Monolith API"]
    API --> DB[("🗄️ Single Postgres DB")]

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style LB fill:#ede7f6,stroke:#4527a0,color:#311b92
    style API fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style DB fill:#fff3e0,stroke:#ef6c00,color:#e65100
```
#### Block Explanation
- **What Each Block Does:**
  - **Client & Load Balancer:** Mobile and web clients send HTTPS requests through a load balancer that terminates TLS and distributes traffic to stateless API instances.
  - **Monolith API:** Handles post creation, follow updates, and timeline reads using pure fan-out on read (`JOIN` between `follows` and `posts` ordered by `post_id DESC LIMIT 20`).
  - **Single Postgres DB:** Stores `users`, `follows`, and `posts` tables on one primary relational node.
- **Where It Breaks:** While this satisfies every functional requirement at low volume, a `JOIN` across hundreds of followees per user at `700,000` read QPS saturates database CPU and disk IOPS, pushing `p99` latency past 2–5 seconds and exhausting connection pools.

### Version 2: Better (Scaled Core with Hybrid Fan-Out)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Client["📱 Client"] --> LB["⚖️ API Gateway / LB"]
    LB --> PostSvc["✍️ Post Service"]
    LB --> TimelineSvc["📰 Timeline Service"]
    PostSvc --> PostDB[("🗄️ Sharded Post DB")]
    PostSvc -.-> Kafka["📨 Kafka"]
    Kafka -.-> Fanout["⚡ Fan-out Workers"]
    Fanout --> GraphSvc["🕸️ Social Graph Service"]
    Fanout --> Redis[("⚡ Redis Timelines")]
    TimelineSvc --> Redis

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style LB fill:#ede7f6,stroke:#4527a0,color:#311b92
    style PostSvc fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style TimelineSvc fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style PostDB fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Kafka fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style Fanout fill:#fff8e1,stroke:#f9a825,color:#f57f17
    style GraphSvc fill:#e0f7fa,stroke:#00838f,color:#006064
    style Redis fill:#ffebee,stroke:#c62828,color:#b71c1c
```
#### Block Explanation
- **What Each Block Adds:**
  - **Post Service & Sharded Post DB:** Decouples writes from reads by generating a 64-bit Snowflake ID, persisting the post to a sharded high-write store (Cassandra, DynamoDB, or sharded Postgres), and immediately publishing a `PostCreated` event to Kafka.
  - **Kafka & Fan-out Workers:** Consume `PostCreated` events asynchronously and query the **Social Graph Service** for the author's followers. For normal users (`<= 100K` followers), workers push the `post_id` into each active follower's `feed:{user_id}` `ZSET` in **Redis** and trim it to 800 items. For celebrities (`> 100K` followers), workers skip mass fan-out and only update `celeb_posts:{author_id}`.
  - **Timeline Service:** Reads the user's pre-computed `feed:{user_id}` from Redis, pulls recent `post_id`s from `celeb_posts:{celeb_id}` for any celebrities the user follows, performs an in-memory k-way merge, and hydrates full post objects from the post cache (`post:{post_id}`) or Post DB.

### Version 3: Enhanced (Production / Staff-Level Resilience)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 14}}}%%
flowchart LR
    Client["📱 Client"] --> CDN["🌐 CDN & S3 Media"]
    Client --> LB["⚖️ Edge LB & Limiter"]
    LB --> PostSvc["✍️ Post Service"]
    LB --> TimelineSvc["📰 Timeline + L1 Cache"]
    PostSvc --> Kafka["📨 Kafka Event Bus"]
    Kafka -.-> Fanout["⚡ Fan-out Workers"]
    Fanout --> Redis[("⚡ Redis Cluster")]
    TimelineSvc --> Redis
    PostSvc --> DB[("🗄️ Multi-Region DB")]

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style CDN fill:#e0f2f1,stroke:#00695c,color:#004d40
    style LB fill:#ede7f6,stroke:#4527a0,color:#311b92
    style PostSvc fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style TimelineSvc fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Kafka fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style Fanout fill:#fff8e1,stroke:#f9a825,color:#f57f17
    style Redis fill:#ffebee,stroke:#c62828,color:#b71c1c
    style DB fill:#fff3e0,stroke:#ef6c00,color:#e65100
```
#### Block Explanation
- **What Each Block Adds:**
  - **CDN & S3 Media Pipeline:** Clients upload images and videos directly to S3 via pre-signed URLs and fetch them through CloudFront/CDN, keeping large binary payloads completely off the API and feed caches.
  - **Timeline Service + L1 Local Cache:** Adds an in-process memory cache (1–5 second TTL) with single-flight request coalescing on each Timeline Service instance, shielding Redis shards from viral hot-key traffic spikes.
  - **Multi-Region DB & Circuit Breakers:** Active-active read replicas serve regional traffic with low latency, while circuit breakers on Redis and Celebrity lookups gracefully degrade to partial or stale cached feeds during dependency outages. Kafka also feeds downstream analytics and engagement counters without touching the critical path.

### HLD Evolution Comparison Table
| HLD Version | What Changed | Bottleneck Solved | Trade-Off Added |
| :--- | :--- | :--- | :--- |
| **V1: Simple** | Single API + single Postgres DB (fan-out on read) | None (baseline MVP) | Multi-way `JOIN` saturates DB CPU/IOPS at high read QPS |
| **V2: Better** | Added Sharded Post DB, Kafka, Fan-out Workers, Redis `ZSET`s | Eliminates expensive read-time joins; enables `p99 < 200ms` reads | Eventual consistency (1–5s feed lag) and higher Redis RAM usage |
| **V3: Enhanced** | Added S3/CDN, L1 local cache + single-flight, multi-region replicas, circuit breakers | Mitigates viral hot keys, media bandwidth, and regional outages | Operational complexity across cache invalidation and multi-region replication |

### Step-by-Step Data Flow
1. **Write Flow (`POST /v1/posts`):** The client optionally uploads media directly to S3 using a pre-signed URL, then sends the post text and `media_keys` to the API Gateway with an `Idempotency-Key`. After rate-limit and validation checks, the Post Service generates a 64-bit Snowflake `post_id`, writes the post to the Sharded Post DB and `post:{post_id}` cache, emits a `PostCreated` event to Kafka, and immediately returns `201 Created`. Asynchronously, Fan-out Workers consume the event: if the author has `<= 100,000` followers, the worker pushes `post_id` into each active follower's Redis `feed:{user_id}` `ZSET` (skipping users inactive for >30 days); if the author is a celebrity, the worker only appends `post_id` to `celeb_posts:{author_id}`.
2. **Read Flow (`GET /v1/feed/home`):** The client requests the home timeline with an optional base64 cursor. The Timeline Service fetches up to `limit` `post_id`s from `feed:{user_id}` in Redis, checks which celebrities the user follows, and pulls their recent `post_id`s from L1 local cache or `celeb_posts:{celeb_id}` in Redis. It merges these sorted lists in memory using a k-way merge, filters out any muted or blocked authors, and batch-hydrates the winning `post_id`s from `post:{post_id}` in Redis (falling back to the Post DB on cache misses) before returning the JSON payload and `next_cursor`.

---

## 5. Deep Dives (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Now that the end-to-end architecture is solid, let's examine the three hardest scaling bottlenecks in a news feed: the Celebrity Fan-Out Problem, live-feed pagination without duplicates, and viral hot keys hitting a single Redis shard."*

### Deep Dive 1: Fan-Out Strategy (Push vs. Pull vs. Hybrid)
- **The Challenge:** Pure push (fan-out on write) makes reads `O(1)`, but a single tweet from a celebrity with 100M followers triggers 100M Redis writes, saturating Kafka and Redis. Pure pull (fan-out on read) avoids write amplification, but querying 300 followees on every timeline load destroys our `< 200ms` latency SLA.

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Pure Fan-out on Write (Push)** | `O(1)` timeline reads; minimal work at read time | Catastrophic write amplification for celebrities; wastes RAM on inactive users | ❌ Rejected |
| **Pure Fan-out on Read (Pull)** | Zero write amplification; minimal Redis memory | Scatter-gather across hundreds of followees causes high `p99` read latency | ❌ Rejected |
| **Hybrid Model (Push + Pull)** | Fast reads for normal followees + zero celebrity write amplification | Slightly more complex read path (in-memory k-way merge) | ✅ Chosen |

- **How It Works:** We classify users with `> 100,000` followers as celebrities. Normal users' posts are pushed asynchronously via Kafka into active followers' `feed:{user_id}` `ZSET`s, capped at 800 items. Celebrity posts are written only to `celeb_posts:{celeb_id}`. At read time, the Timeline Service merges `feed:{user_id}` with the `celeb_posts` lists of any celebrities the user follows, keeping both write throughput and read latency well within budget.

### Deep Dive 2: Cursor-Based Pagination vs. Offset Pagination
- **The Challenge:** Social feeds are continuously updated while users scroll. Traditional SQL `LIMIT 20 OFFSET 40` scans and discards rows (`O(N)`), and worse, when new posts arrive at the top of the feed, every item's index shifts downward—causing users to see duplicate posts on page 2.

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Offset Pagination (`LIMIT / OFFSET`)** | Simple to implement; supports jumping to arbitrary pages | `O(N)` scan cost; produces duplicates and skipped items on live feeds | ❌ Rejected |
| **Cursor-Based (Keyset) Pagination** | `O(log N + M)` in Redis `ZSET`; immune to inserts/deletes | No arbitrary "jump to page 10" (not needed for infinite scroll) | ✅ Chosen |

- **How It Works:** Because every `post_id` is a monotonically increasing 64-bit Snowflake ID, it encodes creation time directly in its upper bits. The Timeline Service encodes the last returned `post_id` into an opaque base64 `next_cursor`. On the next scroll request, Redis executes `ZREVRANGEBYSCORE feed:{user_id} ({cursor_id} -inf LIMIT 0 20`, returning the exact next 20 items older than the cursor in `O(log N + M)` time without duplicates.

### Deep Dive 3: Hot Key Mitigation & Cache Sizing
- **The Challenge:** When a major celebrity posts or a tweet goes viral, millions of followers simultaneously request `celeb_posts:{celeb_id}` and `post:{post_id}` from the exact same Redis shard, risking CPU saturation and cascading timeouts.
- **How It Works:** We combine three defenses. First, **L1 local in-process caching with single-flight coalescing** caches hot `celeb_posts` lists and `post:{post_id}` objects inside each Timeline Service node for 2–5 seconds; if 500 concurrent requests miss locally at once, single-flight sends only 1 request to Redis and shares the result. Second, for extreme hot keys, we can salt/replicate keys across `K` Redis shards (`post:{id}:0..K-1`) and read from a random replica. Third, **inactive user pruning** skips fan-out for accounts inactive for >30 days (saving ~60%+ of Redis RAM) and lazily rebuilds their timeline via fan-out on read if they return.

---

## 6. Failure Modes & Graceful Degradation

| Component Failure | Impact on Users | Mitigation / Fallback |
| :--- | :--- | :--- |
| **Redis Cluster Shard Down / OOM** | Pre-computed timelines or post hydration cache miss for affected users | Route reads to Redis read replicas; if unavailable, trip circuit breaker and fall back to Sharded Post DB (fan-out on read) for top followees with degraded page size. |
| **Kafka / Fan-out Worker Lag** | New posts from normal users take longer than 1–5s to appear in followers' feeds | Autoscale consumer groups, isolate celebrity promotion/high-fanout traffic onto separate Kafka topics, and drop fan-out for inactive (>30d) followers first under backpressure. |
| **Post DB Primary / Region Outage** | Writes fail or latency spikes for post hydration on cache misses | Serve read traffic from regional read replicas and L1/Redis caches; queue/retry failed writes with client `Idempotency-Key` or fail over writes to a healthy region. |
| **Celebrity Hot-Key Spike** | One Redis shard hits 100% CPU, threatening `p99` timeline latency | L1 local cache (2–5s TTL) + single-flight request coalescing absorbs >95% of repeated reads before they ever reach Redis. |

---

## 7. Common Follow-Up Curveballs ("What If?" Q&A)

1. **What if a user follows 5,000 accounts and 200 of them are celebrities?**
   - *Answer:* Querying 200 `celeb_posts` keys synchronously on every read adds tail latency. We can pass a `since_id` bound so we only pull recent celebrity posts, cache a pre-merged segment per celebrity cohort, or prioritize pulling from the user's top-K most-interacted celebrities first while fetching the rest asynchronously.
2. **What if a normal user goes viral overnight and jumps from 1,000 to 2,000,000 followers?**
   - *Answer:* When `follower_count` crosses the `100,000` threshold, an asynchronous promotion job flips `is_celebrity = true` in the `users` table. Future posts from this user stop fanning out via Kafka to followers' `feed:{user_id}` lists and instead write to `celeb_posts:{user_id}`, while Timeline Services begin pulling from that key during reads.
3. **What if a user deletes a post or blocks/mutes someone?**
   - *Answer:* Scanning millions of Redis `feed:{user_id}` `ZSET`s to remove a deleted `post_id` is too expensive. Instead, we delete the record from the Post DB and `post:{post_id}` cache immediately; during timeline hydration, missing posts return null and are silently filtered out. Similarly, blocked or muted author IDs are checked against a per-user `blocked_set` in memory during the merge and hydration step.

> [!TIP]
> **Senior Signals vs. Red Flags**
> - **✅ Senior Signal:** Immediately spots the 100:1 read/write asymmetry, derives the **Hybrid Fan-out** model from first principles, separates `post_id` storage in Redis (`ZSET` capped at 800) from **post hydration**, uses **Snowflake IDs** for deterministic cursor pagination, and proactively handles hot keys, inactive user eviction, and idempotency.
> - **❌ Red Flag:** Proposes `LIMIT / OFFSET` SQL pagination on a live feed, chooses pure Fan-out on Write without noticing the Celebrity Problem (or pure Pull without noticing `O(followees)` latency), stores full tweet payloads inside every follower's Redis timeline, or blocks `POST /v1/posts` waiting for synchronous fan-out.
