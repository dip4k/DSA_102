# 🏗️ System Design: Design a URL Shortener (Bitly)

> **Category:** Core Infrastructure | **Difficulty:** Easy | **Timebox:** 45 Minutes
> **Primary Patterns:** Scaling Reads, Unique ID Generation, Caching

> [!TIP]
> **Everyday Analogy: The Coat-Check Ticket Counter**
> Think of Bitly like a coat-check counter at a busy theater. You hand over a bulky winter coat (your long, messy URL) and receive a tiny 7-character numbered claim ticket (the `short_key`). Later, whenever you—or thousands of other guests—bring that ticket back, the attendant does not search through every coat in the building; they walk straight to that exact hook on a sorted rack and hand back the original coat in seconds.

---

## 1. Requirements (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Before jumping into boxes and databases, I want to narrow down the scope so we build the right system for the next 40 minutes. A URL shortener looks simple on the surface, but the defining characteristic is an extreme read-to-write asymmetry: writes happen occasionally, while redirects happen at massive scale with strict latency expectations. Let me confirm the core user actions and establish the scale numbers that will drive our storage and caching choices."*

### Functional Requirements
1. **Shorten URL:** Given a valid `long_url`, the system generates and returns a compact, unique `short_key` (for example, `https://bit.ly/3kP9xQa`).
2. **Custom Alias (Optional):** Users can optionally provide a human-readable `custom_alias` (for example, `https://bit.ly/launch-2026`), which the system accepts only if it satisfies format rules and is not already taken.
3. **URL Redirection:** Given a `short_key`, the system redirects the client to the original `long_url` using an HTTP `302` (or `301`) response.
4. **Link Expiration (Optional):** Users can attach an optional `expires_at` timestamp to a link, after which the system stops redirecting and signals that the link has expired.
- **Out of Scope:** Full user authentication and account management, rich analytics dashboards, and synchronous malware or phishing scanning are out of scope for the core MVP (though we will address an asynchronous analytics pipeline and edge rate limiting in Version 3).

### Non-Functional Requirements
| Requirement | Target / Expectation | Why It Matters for Design |
| :--- | :--- | :--- |
| **Scale** | `100M` new URLs/day (`~1,150` writes/sec avg, `~3,500` peak); `10B` redirects/day (`~115,000` reads/sec avg, `~300,000+` peak) at a `100:1` read-to-write ratio | A single database cannot survive `300k+ QPS` reads; we must decouple reads with a multi-tier cache and partition storage horizontally. |
| **Consistency vs. Availability** | High Availability (`>= 99.99%`) on redirects; strong uniqueness on writes (`custom_alias` and generated keys); eventual consistency (`< 1s`) for global read propagation (with read-your-own-writes on creation) | Broken redirects break downstream apps and marketing campaigns, so the read path prioritizes Availability (`AP`), while alias creation requires uniqueness checks. |
| **Latency** | `< 10ms–20ms` on cache-hit redirects (`< 50ms` p99 globally) | Redirects sit directly in front of user page loads; every extra millisecond degrades perceived site speed. |
| **Durability** | Zero silent data loss for active links; `~7`-character Base62 keys with zero collisions | Once a short link is published in emails or QR codes, losing its mapping permanently breaks external references. |

### Back-of-the-Envelope Estimation (Only What Drives Design)

Before we pick a database or sketch any boxes, it helps to turn our traffic targets into concrete hardware numbers. You do not need exact decimals in an interview—order-of-magnitude estimates are enough to prove why a single server will fall over and how much memory our cache actually needs. Let's walk through the five calculations that directly shape our architecture:

- **Write QPS:** `100M` new URLs/day divided by `86,400` seconds equals `~1,150 writes/sec` on average, and roughly `~3,500 writes/sec` at peak.
- **Read QPS:** At a `100:1` read-to-write ratio, `10B` redirects/day equals `~115,000 reads/sec` on average and `~300,000+ reads/sec` at peak.
- **Keyspace Sizing (Base62):** Using `[a-z, A-Z, 0-9]`, `6` characters yield `62^6 ~= 56.8 billion` keys, which is tight for multi-year growth. Using `7` characters yields `62^7 ~= 3.52 trillion` combinations, which lasts `~96 years` at `100M` links/day.
- **Storage (5 Years):** `100M links/day * 365 * 5 ~= 182.5 billion` records. At `~500 bytes` per record (`7B` `short_key` + `~200B` `long_url` + timestamps and metadata overhead), total storage reaches `182.5B * 500B ~= 91 TB`. This confirms we cannot fit the dataset on a single relational node.
- **Cache Memory Sizing (80/20 Zipfian Distribution):** Caching the hottest `20%` of daily active links (`20M * 500B ~= 10 GB`), or provisioning a `50–100 GB` distributed Redis cluster, comfortably absorbs `80%–90%+` of all redirect traffic in memory.
  - *Plain-English takeaway:* Link traffic is heavily skewed—a tiny slice of popular posts, news stories, and viral videos receives almost all the clicks—so keeping just that active `10 GB` slice in fast RAM shields the database from `90%+` of incoming redirects.

---

## 2. Core Entities (~4 minutes)

> 💭 **Thinking Out Loud:**
> *"Now that we know the scale—around 91 TB over five years and hundreds of thousands of key-value lookups per second—let's define the core data objects. Notice that our access pattern on the critical path is a pure point lookup by `short_key`. We don't need complex joins, which makes a partitioned NoSQL key-value store like DynamoDB ideal at scale, though starting with PostgreSQL in Version 1 is completely reasonable."*

| Entity | Key Fields | Notes / Relationships |
| :--- | :--- | :--- |
| **`UrlMapping`** | `short_key` (PK), `long_url`, `is_custom`, `user_id` (optional), `created_at`, `expires_at` | Core mapping record stored in PostgreSQL (V1) or DynamoDB (V2/V3). Queried primarily by `short_key`. |
| **`IdRange`** | `range_id`, `start_id`, `end_id`, `allocated_to`, `leased_at` | Tracks disjoint 64-bit integer blocks leased to Write Service nodes (stored in ZooKeeper/etcd or a small coordination table) to guarantee collision-free Base62 keys. |

### Concrete Schema & Indexes

With our core entities identified, we can translate them into concrete storage schemas that match our access patterns. Starting with PostgreSQL in Version 1 keeps early development simple, while moving to Amazon DynamoDB in Versions 2 and 3 lets us scale horizontally to `91 TB` without worrying about single-node disk ceilings or join overhead. Notice how both schemas optimize strictly for fast point lookups on `short_key`.

**V1 Baseline Schema (PostgreSQL DDL)**  
Used in Version 1 when all traffic fits on a single relational instance or when user-scoped queries are needed:

```sql
CREATE TABLE url_mappings (
    short_key   VARCHAR(16) PRIMARY KEY,
    long_url    TEXT NOT NULL,
    is_custom   BOOLEAN NOT NULL DEFAULT FALSE,
    user_id     BIGINT NULL,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expires_at  TIMESTAMPTZ NULL
);

-- Partial index for background workers cleaning up expired links
CREATE INDEX idx_url_mappings_expires_at
    ON url_mappings (expires_at)
    WHERE expires_at IS NOT NULL;

-- Optional index if listing links per user is added later
CREATE INDEX idx_url_mappings_user_created
    ON url_mappings (user_id, created_at DESC)
    WHERE user_id IS NOT NULL;
```

**V2/V3 Production Schema (Amazon DynamoDB)**  
Designed for `91 TB` storage and single-digit millisecond `O(1)` point lookups at `100k+ QPS`:
- **Table Name:** `url_mappings`
- **Partition Key (PK):** `short_key` (String) — Base62-encoded keys distribute uniformly across partitions, preventing hot-partition bottlenecks at the database layer.
- **Attributes:**
  - `long_url` (String)
  - `is_custom` (Boolean)
  - `created_at` (Number — Unix epoch seconds)
  - `expires_at` (Number — Unix epoch seconds, configured as the **DynamoDB TTL** attribute for automatic, zero-cost background deletion)
  - `user_id` (String, optional)
- **Indexes:** No Global Secondary Index (GSI) is required on the critical redirect path. If user link management is added later, we can attach a GSI on `(user_id, created_at)`.

Because DynamoDB TTL deletion runs as an asynchronous background sweep, an expired link can still linger in the table for hours—and up to `48` hours in rare cases—after its `expires_at` timestamp has passed. Pairing DynamoDB TTL with a lazy read-side check solves both problems cleanly: the Redirect Service compares `expires_at <= NOW()` before issuing a redirect and immediately returns `410 Gone` so users never visit a stale link, while DynamoDB TTL quietly reclaims the dead storage later at zero extra write cost.

---

## 3. API / System Interface (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Next, I will define the API contract between our clients and backend services so every functional requirement maps cleanly to an endpoint. On the write endpoint, I want to include an `Idempotency-Key` header so client network retries do not accidentally mint duplicate short keys. On the read endpoint, I will return a `302 Found` redirect by default so we retain visibility into click traffic, and `410 Gone` when a link has expired."*

### Endpoint 1: Create Short URL
```http
POST /api/v1/urls
Authorization: Bearer <token>
Idempotency-Key: <uuid-v4>
Content-Type: application/json

{
  "long_url": "https://www.example.com/very/long/path?query=123",
  "custom_alias": "launch-2026",
  "expires_at": "2028-12-31T23:59:59Z"
}

-> 201 Created
{
  "short_key": "3kP9xQa",
  "short_url": "https://bit.ly/3kP9xQa",
  "long_url": "https://www.example.com/very/long/path?query=123",
  "expires_at": "2028-12-31T23:59:59Z"
}
```
- **Error & Retry Responses:**
  - `200 OK`: Returned with the previously created payload if the same `Idempotency-Key` is retried with an identical request body.
  - `400 Bad Request`: Malformed `long_url`, unsupported scheme (anything other than `http` or `https`), or invalid `custom_alias` characters/length.
  - `409 Conflict`: Requested `custom_alias` already exists, or `Idempotency-Key` was reused with a different payload.
  - `413 Payload Too Large`: `long_url` exceeds the maximum allowed length (for example, `> 2048` or `4096` bytes).
  - `429 Too Many Requests`: Client exceeded the write rate limit (includes a `Retry-After` header).

### Endpoint 2: Redirect to Long URL
```http
GET /{short_key}

-> 302 Found
Location: https://www.example.com/very/long/path?query=123
Cache-Control: private, no-store
```
- **Alternative & Error Responses:**
  - `301 Moved Permanently`: Alternative when click analytics are not needed and maximum browser caching is desired.
  - `404 Not Found`: The `short_key` does not exist.
  - `410 Gone`: The `short_key` exists, but `expires_at <= NOW()` (enforced via lazy expiration check on read).
  - `429 Too Many Requests`: Abuse or automated scraping protection triggered.

---

## 4. High-Level Design & Data Flow (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Let's evolve our architecture in three clear stages. We will start with a simple baseline that satisfies all functional requirements, then upgrade it to handle our 100:1 read-heavy load and 91 TB storage requirement, and finally harden it for production edge scale, viral hot keys, and asynchronous analytics."*

### Version 1: Simple (Baseline MVP)

Always start with the smallest architecture that actually satisfies every functional requirement end-to-end. In this baseline version, a single stateless API tier talks to one PostgreSQL database that handles both URL lookups and atomic sequence generation. Walking through this simple setup first makes it easy to spot the exact performance walls that justify every extra component we add later.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Client["📱 Client"] --> LB["⚖️ Load Balancer"]
    LB --> API["⚙️ Web / API Service"]
    API --> DB[("🗄️ Single PostgreSQL")]

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style LB fill:#ede7f6,stroke:#4527a0,color:#311b92
    style API fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style DB fill:#fff3e0,stroke:#ef6c00,color:#e65100
```
- **Block Explanation (What Each Block Does):**
  - **Load Balancer:** Terminates TLS connections and distributes incoming HTTP `POST` and `GET` requests across stateless API instances.
  - **Web / API Service:** Handles both URL creation (fetches the next integer from a PostgreSQL `SEQUENCE`, Base62-encodes it, and inserts the row) and URL redirection (queries PostgreSQL by `short_key` and returns `302 Found`).
  - **Single PostgreSQL:** Acts as the single source of truth for `url_mappings` and provides atomic sequence numbers for collision-free key generation.
- **Where It Breaks:** A single PostgreSQL instance cannot sustain `115,000–300,000+ QPS` of redirect reads without exhausting CPU, IOPS, and connection pools. Furthermore, `91 TB` of data over five years exceeds single-node disk capacity, and a centralized DB `SEQUENCE` becomes a write bottleneck once the database is sharded.

### Version 2: Better (Scaled Core)

Version 1 breaks as soon as redirect traffic climbs toward `115,000–300,000+ QPS` or stored data grows past a single relational server's disk capacity. To remove those bottlenecks without over-engineering, we split the write and read paths into independent services, place a Redis Cluster in front of our data store, move storage to DynamoDB, and replace the central database sequence with a lightweight ID range allocator. Each addition directly eliminates one measured constraint from the baseline design.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Client["📱 Client"] --> LB["⚖️ Load Balancer"]
    LB --> WriteSvc["✍️ Write Service"]
    LB --> ReadSvc["⚡ Redirect Service"]
    WriteSvc --> IDGen["🔢 ID Range Allocator"]
    WriteSvc --> DB[("🗄️ DynamoDB / Cassandra")]
    ReadSvc --> Cache[("🚀 Redis Cluster")]
    ReadSvc --> DB

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style LB fill:#ede7f6,stroke:#4527a0,color:#311b92
    style WriteSvc fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style ReadSvc fill:#e0f7fa,stroke:#00838f,color:#006064
    style IDGen fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style Cache fill:#fff8e1,stroke:#f9a825,color:#f57f17
    style DB fill:#fff3e0,stroke:#ef6c00,color:#e65100
```
- **Block Explanation (What Each Block Adds):**
  - **Split Write & Redirect Services:** Separating the write and read paths allows us to scale stateless Redirect Service replicas independently (often `100x` more pods than the Write Service) and tune their timeouts and memory profiles separately.
  - **ID Range Allocator (ZooKeeper / etcd):** Leases disjoint batches of 64-bit integers (for example, `100,000` IDs per batch) to Write Service nodes. Each node Base62-encodes IDs locally in memory with zero database collision checks.
  - **Redis Cluster:** A sharded in-memory cache (`LRU`/`LFU` eviction) placed in front of the database using the Cache-Aside pattern. It absorbs `80%–90%+` of redirect traffic and serves hits in `< 2ms`.
  - **DynamoDB / Cassandra:** Replaces the single PostgreSQL node with a horizontally partitioned key-value store keyed by `short_key`. This scales cleanly to `91 TB` and provides predictable `O(1)` cold-read latency.

### Version 3: Enhanced (Production / Staff-Level)

Version 2 handles typical scaled traffic comfortably, but real-world production systems face tougher edge cases: viral celebrity links hammering one Redis shard, bots flooding nonexistent keys, users connecting from distant continents, and product teams wanting click analytics. To harden the design for global, staff-level scale, we layer an edge CDN with regional routing in front, add an in-process L1 cache and Bloom filter inside each Redirect Service pod, replicate storage with DynamoDB Global Tables, and offload click tracking to Kafka and ClickHouse.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 14}}}%%
flowchart LR
    Client["📱 Client"] --> Edge["🌐 GeoDNS + CDN / Edge"]
    Edge --> LB["⚖️ Regional LB"]
    LB --> ReadSvc["⚡ Redirect Service<br/>(L1 LRU + Bloom)"]
    ReadSvc --> Cache[("🚀 Redis Cluster<br/>+ Read Replicas")]
    ReadSvc --> DB[("🗄️ DynamoDB<br/>Global Tables")]
    ReadSvc -.-> Kafka["📨 Kafka / Kinesis"]
    Kafka --> OLAP[("📊 ClickHouse / OLAP")]

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Edge fill:#ede7f6,stroke:#4527a0,color:#311b92
    style LB fill:#e8eaf6,stroke:#3949ab,color:#1a237e
    style ReadSvc fill:#e0f7fa,stroke:#00838f,color:#006064
    style Cache fill:#fff8e1,stroke:#f9a825,color:#f57f17
    style DB fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Kafka fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style OLAP fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```
- **Block Explanation (What Each Block Adds):**
  - **GeoDNS + CDN / Edge POPs:** Routes users to the nearest region, terminates TLS close to the client, enforces edge token-bucket rate limiting, and caches `301` or ultra-hot `302` links directly at the edge.
  - **L1 In-Process LRU Cache + Bloom Filter:** Each Redirect Service pod keeps a tiny local in-memory LRU cache (`1–5s` TTL) to absorb viral hot-key spikes before they melt a single Redis shard, alongside a Bloom filter (or negative cache) to reject nonexistent `404` floods.
  - **DynamoDB Global Tables:** Provides active-active multi-region replication so cold reads stay under `20ms` globally and a regional outage triggers seamless failover.
  - **Kafka / Kinesis + ClickHouse / OLAP:** Decouples click-event logging from the synchronous redirect path. The Redirect Service fires a lightweight event to Kafka asynchronously and immediately returns `302`, while downstream stream workers batch-aggregate clicks into ClickHouse. (Similarly, the Write Service can publish newly created URLs to an async malware/phishing scanner without blocking link creation.)

| HLD Version | What Changed | Bottleneck Solved | Trade-Off Added |
| :--- | :--- | :--- | :--- |
| **V1: Simple** | Single API + PostgreSQL | None (baseline MVP) | Hits DB CPU/IOPS limits at high QPS; `91 TB` exceeds single-node disk. |
| **V2: Better** | Split Read/Write services, ID Range Allocator, Redis Cluster, DynamoDB | `100k+ QPS` read bottleneck, storage ceiling, and DB sequence contention | Cache invalidation/TTL management; small unused ID gaps if a Write pod crashes. |
| **V3: Enhanced** | GeoDNS + CDN, L1 LRU + Bloom Filter, Global Tables, Kafka + ClickHouse | Viral hot-key Redis saturation, `404` penetration, global latency, analytics lock contention | Eventual consistency across regions (`< 1s`), stale L1 cache for `1–5s`, higher infra complexity. |

### Step-by-Step Data Flow
1. **Write Flow (`POST /api/v1/urls`):** The client sends a `long_url` (and optional `custom_alias`, `expires_at`, and `Idempotency-Key`) through the Edge/Load Balancer to the Write Service. First, the Write Service validates the URL format and checks the `Idempotency-Key` store so retries return the original response without creating duplicates. If no `custom_alias` is provided, the service pops the next 64-bit integer from its locally leased ID range, scrambles it with a reversible bijection (to hide link volume), and encodes it into a 7-character Base62 `short_key`. The service writes the mapping to DynamoDB (using a conditional `attribute_not_exists(short_key)` check when `custom_alias` is supplied, returning `409 Conflict` on collision), optionally pre-warms Redis so immediate clicks hit cache, and returns `201 Created`.
2. **Read Flow (`GET /{short_key}`):** The user's browser hits the nearest Edge POP and is routed to a regional Redirect Service pod. The pod first checks its local L1 in-process LRU cache; on a miss, it queries the Redis Cluster. If Redis misses, the pod checks a negative-cache/Bloom filter guard, queries DynamoDB by `short_key`, and populates Redis with a randomized TTL jitter to prevent synchronized expirations. If the record is missing, it returns `404 Not Found`; if `expires_at` has passed, it returns `410 Gone`. Otherwise, the pod emits an asynchronous click event to Kafka and immediately returns `302 Found` with the `Location` header.

---

## 5. Deep Dives (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Our Version 3 design handles the baseline traffic, but in a senior interview the real signal comes from how we solve the hardest failure points: guaranteeing zero key collisions without a central database bottleneck, surviving viral hot keys that hammer a single cache shard, and recording click analytics without slowing down redirects."*

### Deep Dive 1: Unique Short Key Generation (Zero Collisions at Scale)
- **The Challenge:** Generating `100M` short keys per day across dozens of stateless Write Service pods with zero collisions, no cross-node race conditions, and `O(1)` latency.
- **Options Considered:**

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **A. Hash + Truncate (MD5/SHA-256)** | Deterministic; naturally deduplicates identical URLs if desired. | Requires a DB lookup before every write and retry loops with salts when truncated 7-char prefixes collide. | ❌ Rejected (DB read on write path) |
| **B. Key Generation Service (KGS)** | `O(1)` runtime latency; keys are pre-generated, random, and non-predictable. | Requires managing an extra service and two key tables (`used` vs. `unused`); pod crash drops in-memory batch. | ⚠️ Viable alternative |
| **C. Distributed ID Range / Snowflake + Base62** | Zero collisions by construction, no DB read before write, minimal coordination overhead. | Sequential Base62 keys leak link volume unless scrambled before encoding. | ✅ Chosen |

- **How It Works:** A lightweight coordination service (ZooKeeper or etcd) leases disjoint 64-bit integer ranges—such as `100,000` IDs at a time—to each Write Service instance. The instance increments its local atomic counter in memory and asynchronously pre-fetches the next range when `80%` of the current block is consumed. To prevent competitors from scraping sequential Base62 links to estimate daily volume, we pass the integer through a reversible 64-bit permutation (such as an XOR with a secret key or a 3-round Feistel cipher) before Base62 encoding. If a pod crashes, its remaining unused IDs in that block are simply skipped, which is negligible against a `3.52 trillion` keyspace.

From first principles, this combination beats both a database `SEQUENCE` and random UUID retries once overall traffic crosses `100k+ QPS`. A single database `SEQUENCE` forces every write across the entire cluster to serialize through one leader node, turning key allocation into a lock contention hotspot and a single point of failure. Random UUIDs or truncated hashes avoid that leader lock, but they sacrifice short readable links or force an extra lookup-and-retry loop every time a collision happens, which steadily worsens as the table grows. By pairing a `7`-character Base62 keyspace (`3.52 trillion` unique codes) with ZooKeeper or etcd range leasing, nodes only coordinate once per `100,000` links—giving us zero-collision, single-digit-microsecond key generation directly in RAM.

### Deep Dive 2: Scaling Reads, Viral Hot Keys & Cache Penetration
- **The Challenge:** Even with a Redis Cluster, a single celebrity post can send `500,000+ QPS` to one `short_key`, saturating the network interface and single-threaded CPU of one Redis shard. Conversely, bots querying millions of random nonexistent keys (`GET /zzzzzzz`) can cause `100%` Redis misses and exhaust DynamoDB read capacity.
- **How It Works:**
  - **L1 In-Process LRU Cache + `singleflight` Coalescing:** Each Redirect Service pod maintains a small local LRU cache (for example, the top `10,000` keys with a `1–5s` TTL). Viral traffic is absorbed directly in application RAM without touching Redis. When a cold key expires in Redis, request coalescing (`singleflight`) ensures only one concurrent request per pod queries DynamoDB while others wait on the same result, and randomized TTL jitter (`base_ttl + random(0, jitter)`) prevents synchronized stampedes.
  - **Negative Caching & Bloom Filter:** When DynamoDB returns no record for a `short_key`, the Redirect Service stores a lightweight `404` sentinel value in Redis with a short TTL (for example, `60s`), and can optionally check an in-memory Bloom filter first, blocking repeated nonexistent-key floods from reaching DynamoDB.

### Deep Dive 3: `301` vs. `302` Redirects & Decoupled Async Analytics
- **The Challenge:** Choosing the right HTTP redirect status code directly impacts both server infrastructure cost and product analytics, while naive click counting can destroy database performance.
- **Options Considered:**

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **A. `301 Moved Permanently`** | Browsers cache the redirect locally, drastically reducing repeat server load. | Destroys click analytics after the first visit and makes updating `long_url` nearly impossible. | ⚠️ Only if analytics are out of scope |
| **B. `302 Found`** | Browsers do not cache permanently; every click hits our servers for accurate analytics and mutable destinations. | Higher read QPS on our edge and cache infrastructure. | ✅ Chosen (Standard Bitly model) |

- **How It Works:** Synchronously executing `UPDATE url_mappings SET clicks = clicks + 1` on every `GET` redirect creates severe row-level lock contention and turns a fast read path into a write-bound bottleneck. Instead, the Redirect Service emits a lightweight click event (containing `short_key`, timestamp, country/IP hash, user-agent, and referrer) into a local ring buffer and flushes batches asynchronously to **Kafka / Kinesis**. Downstream stream consumers aggregate counts over time windows and write them into **ClickHouse** or an OLAP store, keeping the redirect critical path completely lock-free.

---

## 6. Failure Modes & Graceful Degradation

| Component Failure | Impact on Users | Mitigation / Fallback |
| :--- | :--- | :--- |
| **Redis Cluster / Shard Down** | Cache-hit latency spikes as reads fall back to DynamoDB; risk of DynamoDB throttling if unmitigated. | L1 in-process LRU cache absorbs hot keys; circuit breakers shed non-critical traffic; DynamoDB auto-scaling + on-demand burst capacity absorb fallback reads. |
| **Viral Hot-Key / Cache Stampede** | Single Redis shard saturates at `100%` CPU or concurrent misses hammer DynamoDB. | L1 in-process LRU (`1–5s` TTL) absorbs spikes in pod RAM; `singleflight` coalesces misses; TTL jitter staggers expirations. |
| **ID Range Allocator Outage** | Write Service pods cannot lease new ID blocks once their current in-memory range runs out. | Pods pre-fetch the next range at `80%` utilization (providing a large buffer); fall back to stateless Snowflake ID generation if ZooKeeper/etcd is unreachable. |
| **DynamoDB Regional Outage** | Cold reads and new URL writes fail in the affected region. | GeoDNS health checks fail over traffic to healthy regions backed by **DynamoDB Global Tables**; cached links continue serving from Edge/L1/Redis. |
| **Cache Penetration / Bot Flood** | Millions of random nonexistent `short_key` requests bypass Redis and exhaust DB capacity. | Cache negative `404` sentinels (`60s` TTL), short-circuit with a Bloom filter, and enforce edge token-bucket rate limiting (`429 Too Many Requests`). |
| **Kafka / Analytics Pipeline Lag** | Real-time click dashboards fall behind by minutes. | Redirect path is completely unaffected because click emission is asynchronous with bounded memory buffers (drop analytics events before ever blocking a `302`). |

---

## 7. Common Follow-Up Curveballs ("What If?" Q&A)

1. **What if two users submit the exact same `long_url`—should they get the same `short_key`?**
   - *Answer:* Usually **no**. Returning the same `short_key` breaks per-user click analytics, independent `expires_at` lifetimes, and link ownership/deletion, while forcing an expensive global secondary index lookup on `long_url` for every write. Instead, we generate a fresh `short_key` per request and rely on the `Idempotency-Key` header on `POST /api/v1/urls` so client network retries safely return the same created link without global URL deduplication.
2. **What if competitors scrape our sequential Base62 links to estimate our daily link volume?**
   - *Answer:* We should never expose raw monotonic integers in Base62. Before encoding, we pass the 64-bit counter through a reversible bijection—such as an XOR with a secret key or a 3-round Feistel network—or use a Key Generation Service with pre-shuffled random keys, which preserves zero-collision guarantees while making keys appear random.
3. **What if you must support `< 20ms` redirects globally across US, EU, and APAC?**
   - *Answer:* We deploy **GeoDNS / Anycast** routing to regional Redirect Service and Redis clusters backed by **DynamoDB Global Tables** for active-active multi-region replication. Combined with **Edge CDN** caching for `301` or short-TTL `302` links, both hot and cold reads stay fast worldwide.

> [!TIP]
> **Senior Signals vs. Red Flags**
> - **✅ Senior Signals:** Immediately spots the `100:1`+ read-heavy asymmetry and optimizes the `GET` critical path; verifies `62^7 ~= 3.52T` keyspace math; weighs `301` vs. `302` in terms of browser caching vs. analytics; mitigates viral hot keys (L1 local cache), cache penetration (negative caching/Bloom filter), and decouples analytics via Kafka.
> - **❌ Red Flags:** Uses `MD5(long_url)[:7]` without addressing hash collisions or retry loops; relies on a single DB `AUTO_INCREMENT` at `100k+ QPS` scale; synchronously increments a SQL `clicks` counter inside the `GET` redirect handler; ignores `custom_alias` (`409 Conflict`), `expires_at` (`410 Gone`), and `Idempotency-Key`.
