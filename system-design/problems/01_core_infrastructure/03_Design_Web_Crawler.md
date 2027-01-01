# 🏗️ System Design Practice Worksheet: Design a Web Crawler

> **Category:** Core Infrastructure | **Difficulty:** Medium | **Timebox:** 45 Minutes
> **Primary Patterns:** Distributed Frontier, Politeness, URL Deduplication, Async Queues

> [!TIP]
> **Everyday Analogy:** Picture a distributed web crawler as a **polite library archivist fleet** mapping the entire internet. Every archivist carries a giant shared checklist (a **Bloom Filter**) so they do not photocopy books they have already logged, waits on a strict per-publisher cooldown timer (`robots.txt` and a per-host politeness heap) so they never flood a single publisher's desk, and boxes thousands of photocopied pages into large compressed crates (`WARC` bundles on S3) instead of mailing one loose sheet at a time.

---

## 1. Requirements (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Before drawing any boxes, I want to clarify what kind of crawler we are building—whether it is for a general search engine, LLM training data collection, or price monitoring—because that shapes our scale, freshness, and storage choices. I will lock down the core crawl loop, set explicit politeness and scale targets, and defer specialized rendering like full JavaScript execution to an optional extension."*

### Functional Requirements
1. **Seed Ingestion:** The system must accept an initial list of seed URLs along with optional crawl depth and domain scope policies to kick off a crawl job.
2. **Fetch & Traverse:** Fetcher workers must continuously download web pages over HTTP/HTTPS, parse the HTML, normalize extracted hyperlinks, and feed newly discovered URLs back into the crawl frontier.
3. **Data Extraction & Persistence:** The pipeline must extract target content (raw HTML and clean text) and store it durably in object storage alongside searchable metadata.
4. **Politeness & Compliance:** The crawler must respect `robots.txt` (RFC 9309) directives (`Allow`, `Disallow`, `Crawl-delay`) and strictly enforce per-host rate limits so it never overwhelms target servers.
- **Out of Scope:** Full JavaScript/SPA execution via headless browsers (covered as a V3 extension/curveball), crawling authenticated or paywalled pages, and downstream search indexing or LLM training pipelines.

### Non-Functional Requirements
| Requirement | Target / Expectation | Why It Matters for Design |
| :--- | :--- | :--- |
| **Scale** | **1 billion pages/month** (`~400 pages/sec` avg, `~800–1,200 pages/sec` peak); scales to 10B+ URLs | Rules out single-node queues and relational `visited_urls` tables; requires distributed partitioning and Bloom Filters. |
| **Politeness** | Configurable per-domain/IP cooldown (`>= 1 second` between consecutive requests to the same host) | Prevents IP bans and accidental DDoS; forces us to separate URL *priority* from host *politeness*. |
| **Robustness & Fault Tolerance** | Graceful handling of 4xx/5xx errors, slow servers, malformed HTML, crawl traps, and worker crashes | Requires strict HTTP/read timeouts, circuit breakers, visibility timeouts, and Dead-Letter Queues (DLQs). |
| **Deduplication** | Avoid re-crawling seen URLs (within freshness TTL) and avoid storing duplicate/near-duplicate HTML | Drives an `O(1)` in-memory Bloom Filter for URLs and SHA-256 + SimHash for content deduplication. |
| **Durability & Extensibility** | Zero loss of frontier state on worker crashes; pluggable parsers (HTML, PDF) and freshness policies | Requires durable queue checkpoints/wide-column metadata and decoupled parser stages. |

Keep this distinction top of mind in a senior interview: URL **priority** decides *what* to crawl next, while host **politeness** decides *how fast* you are allowed to hit any single server, and conflating the two is the fastest way to break a crawler design.

### Back-of-the-Envelope Estimation (Only What Drives Design)
Before choosing databases or queue topologies, we only need a few rough numbers that actively force architectural decisions. In this section, we translate our monthly page target into sustained fetch throughput, raw network ingress, compressed storage volume, and deduplication memory so every later component choice is grounded in math rather than guesswork.

A **WARC** (Web ARChive) bundle simply packs thousands of fetched HTTP responses together inside a single compressed archive file so object storage does not choke on billions of tiny objects. Likewise, a **Bloom Filter** is a compact bit array that answers "have we probably seen this URL before?" by trading a tiny 1% false-positive rate (occasionally skipping a fresh link) for roughly a 100x RAM savings (`1 TB` of raw URL strings shrinks to about `12 GB`).

- **Average & Peak Fetch QPS:** `1,000,000,000` pages / `2,592,000` seconds per month gives `~385 pages/sec` average (rounded to **~400 pages/sec**). Accounting for 2x–3x traffic bursts, the fetcher fleet must handle **~800–1,200 pages/sec** at peak.
- **Network Bandwidth (Ingress):** Assuming a conservative `100 KB` average raw HTML payload (`~50 KB–100 KB` typical), `400 pages/sec * 100 KB = 40 MB/sec` (`~320 Mbps` average) and roughly `~800 Mbps–1 Gbps` at peak.
- **Monthly & Annual Storage:** `10^9 * 100 KB = 100 TB/month` of raw HTML (`~1.2 PB/year`). Applying gzip/zstd compression in WARC bundles reduces this by roughly 3x–4x to `~300–400 TB/year`, which drives our decision to bundle pages into compressed S3 objects rather than storing 1 billion tiny files.
- **URL Deduplication Memory (10B URLs):** At `~100 bytes` per URL, storing 10 billion raw URLs in RAM would require `1 TB`. A Bloom Filter at a 1% false-positive rate needs only `~9.6 bits/element`, which fits in `~12 GB` of RAM across the cluster (`~1.2 GB` for 1B URLs).

---

## 2. Core Entities (~4 minutes)

> 💭 **Thinking Out Loud:**
> *"Now that we know the scale is a billion pages a month, we cannot put everything into one database. I will split our data model into a low-QPS control plane in PostgreSQL for crawl jobs and domain policies, a high-throughput wide-column store like Cassandra or DynamoDB for billion-scale URL metadata, and S3 for compressed HTML blobs."*

A single database cannot serve both strongly consistent operator configs and billion-row high-churn crawl metadata at reasonable cost. We therefore organize the data model around a 3-tier split: PostgreSQL anchors the low-QPS control plane for crawl jobs and domain policies, Cassandra or DynamoDB absorbs billion-scale URL state and content hashes partitioned by `url_hash`, and Amazon S3 stores immutable, compressed `WARC` archive bundles for the actual HTML payloads.

| Entity | Key Fields | Storage Location / Notes |
| :--- | :--- | :--- |
| **`CrawlJob`** | `job_id`, `idempotency_key`, `name`, `max_depth`, `status`, `created_at` | **PostgreSQL (Control Plane):** Low-QPS metadata tracking configured crawl campaigns. |
| **`DomainPolicy`** | `domain`, `crawl_delay_ms`, `is_blocked`, `robots_txt_s3_uri`, `consecutive_errors`, `circuit_open_until` | **PostgreSQL + Redis Cache:** Stores per-domain politeness rules, opt-out flags, and circuit-breaker state. |
| **`UrlMetadata`** | `url_hash` (PK), `canonical_url`, `domain`, `status`, `retry_count`, `next_crawl_at`, `content_hash`, `simhash`, `s3_object_key` | **Cassandra / DynamoDB (Data Plane):** Partitioned by `url_hash` for even distribution at 10B+ URL scale. |
| **`ContentHash`** | `content_hash` (PK), `canonical_s3_key`, `first_seen_at` | **Cassandra / DynamoDB:** Enables fast lookup to skip storing exact duplicate page bodies. |
| **`PolitenessState`** | `robots:{domain}`, `dns:{domain}`, `politeness:heap` | **Redis / Worker Memory:** Fast-access TTL caches for `robots.txt` (`24h`), DNS (`<= 1h`), and host scheduling. |

### Concrete Schema & Indexes

#### A. Control Plane: PostgreSQL (Crawl Jobs & Domain Policies)
```sql
CREATE TABLE crawl_jobs (
    job_id          UUID PRIMARY KEY,
    idempotency_key VARCHAR(128) UNIQUE NOT NULL,
    name            VARCHAR(255) NOT NULL,
    max_depth       INT NOT NULL DEFAULT 5,
    status          VARCHAR(32) NOT NULL, -- PENDING, RUNNING, PAUSED, COMPLETED
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE domain_policies (
    domain              VARCHAR(255) PRIMARY KEY,
    crawl_delay_ms      INT NOT NULL DEFAULT 1000,
    is_blocked          BOOLEAN NOT NULL DEFAULT FALSE,
    robots_txt_s3_uri   TEXT,
    robots_fetched_at   TIMESTAMPTZ,
    consecutive_errors  INT NOT NULL DEFAULT 0,
    circuit_open_until  TIMESTAMPTZ
);

CREATE INDEX idx_domain_policies_blocked
    ON domain_policies (is_blocked)
    WHERE is_blocked = TRUE;
```

#### B. Data Plane: Cassandra / DynamoDB (Billion-URL Metadata & Content Dedup)
```sql
-- Partitioned by SHA-256 of the canonicalized URL to eliminate hot partitions
CREATE TABLE url_metadata (
    url_hash        TEXT PRIMARY KEY,
    canonical_url   TEXT,
    domain          TEXT,
    status          TEXT,       -- QUEUED, IN_FLIGHT, FETCHED, FAILED, SKIPPED
    retry_count     INT,
    last_fetched_at TIMESTAMP,
    next_crawl_at   TIMESTAMP,
    content_hash    TEXT,       -- SHA-256 of normalized HTML body
    simhash         BIGINT,     -- 64-bit locality-sensitive hash for near-dedup
    s3_object_key   TEXT        -- e.g. s3://crawl-raw/2026/12/22/batch-0042.warc.gz#offset=1048576
);

CREATE TABLE content_hashes (
    content_hash     TEXT PRIMARY KEY,
    canonical_s3_key TEXT,
    first_seen_at    TIMESTAMP
);
```

---

## 3. API / System Interface (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"A web crawler is mostly an internal, asynchronous pipeline, so its public surface is a clean control-plane REST API. I will expose endpoints to submit seed jobs idempotently, inspect job progress, check a URL's crawl status, and let operators override domain politeness or blocklists."*

### Endpoint 1: Submit Crawl Job
```http
POST /api/v1/crawl-jobs
Authorization: Bearer <token>
Idempotency-Key: 9b1deb4d-3b7d-4bad-9bdd-2b0d7b3dcb6d
Content-Type: application/json

{
  "name": "news-crawl-dec-2026",
  "seed_urls": [
    "https://example.com",
    "https://news.ycombinator.com"
  ],
  "max_depth": 4
}

-> 202 Accepted
{
  "job_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
  "status": "RUNNING",
  "accepted_seeds": 2,
  "created_at": "2026-12-22T10:15:00Z"
}
```
- **Edge Status Codes:** `400 Bad Request` (malformed URL or invalid `max_depth`), `409 Conflict` (`Idempotency-Key` reused with a different payload), `413 Payload Too Large` (seed batch exceeds 10,000 URLs), `429 Too Many Requests` (control-plane submission rate limit exceeded).

### Endpoint 2: Get Crawl Job Progress
```http
GET /api/v1/crawl-jobs/3fa85f64-5717-4562-b3fc-2c963f66afa6
Authorization: Bearer <token>

-> 200 OK
{
  "job_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
  "status": "RUNNING",
  "pages_fetched": 1842500,
  "pages_queued": 412000,
  "pages_failed": 3120
}
```
- **Edge Status Codes:** `404 Not Found` if `job_id` does not exist.

### Endpoint 3: Check URL Crawl Status
```http
GET /api/v1/urls/status?url=https%3A%2F%2Fexample.com%2Farticle
Authorization: Bearer <token>

-> 200 OK
{
  "canonical_url": "https://example.com/article",
  "status": "FETCHED",
  "last_fetched_at": "2026-12-22T09:42:11Z",
  "s3_object_key": "s3://crawl-raw/2026/12/22/batch-0042.warc.gz#offset=1048576"
}
```
- **Edge Status Codes:** `400 Bad Request` (invalid URL query parameter), `404 Not Found` (URL has not been discovered).

### Endpoint 4: Update Domain Politeness Policy
```http
PUT /api/v1/domains/example.com/policy
Authorization: Bearer <token>
Content-Type: application/json

{
  "crawl_delay_ms": 2000,
  "is_blocked": false
}

-> 200 OK
{
  "domain": "example.com",
  "crawl_delay_ms": 2000,
  "is_blocked": false,
  "updated_at": "2026-12-22T10:20:00Z"
}
```
- **Edge Status Codes:** `400 Bad Request` (negative delay or invalid domain), `429 Too Many Requests` (rate-limited).

---

## 4. High-Level Design & Data Flow (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Let's evolve the architecture in three clear steps: first a simple single-node baseline to prove the crawl loop end-to-end, then a distributed 2-tier frontier that solves politeness and billion-URL deduplication, and finally a production-hardened design with domain sharding, circuit breakers, and crawl-trap protection."*

### Version 1: Simple (Baseline MVP)
We always begin with the smallest working loop so we can confirm the core data path before optimizing for scale. In this baseline design, seed URLs enter a single FIFO queue, one crawler pulls URLs and extracts outbound links, and everything lands in PostgreSQL and local disk.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Seeds["🌱 Seed URLs"] --> API["⚙️ Control API"]
    API --> Queue["📋 Single FIFO Queue"]
    Queue --> Crawler["🕷️ Crawler Service"]
    Crawler --> DB[("🗄️ Postgres + Local Disk")]
    Crawler -.->|"Extracted Links"| Queue

    style Seeds fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style API fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Queue fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Crawler fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style DB fill:#eceff1,stroke:#455a64,color:#263238
```

#### Block Explanation: What Each Block Does
- **Control API:** Validates incoming seed URLs and pushes them into a single in-memory or database-backed FIFO queue.
  - **Single FIFO Queue:** Holds pending URLs in strict arrival order for the crawler to consume.
  - **Crawler Service:** Pops a URL, checks an in-memory `visited_urls` set, resolves DNS, fetches the HTML over HTTP, extracts outbound links, and pushes unseen links back to the queue.
  - **Postgres + Local Disk:** Stores URL state in a relational table and writes raw HTML files directly to local disk.
- **Where It Breaks:**
  1. **Politeness Violations:** A single FIFO queue clusters links from popular sites (like Wikipedia), causing workers to hammer one host concurrently and get IP-banned.
  2. **Memory & DB Bottlenecks:** The `visited_urls` hash set overflows RAM past ~100M URLs, and Postgres row locks choke under thousands of link-check queries per second.
  3. **Synchronous DNS & Robots Overhead:** Blocking OS DNS lookups (`getaddrinfo`) and repeated `robots.txt` fetches consume over half of the crawler's fetch latency.
  4. **Zero Fault Tolerance:** If the crawler process crashes, the in-memory queue and all in-flight URLs are lost.

---

### Version 2: Better (Distributed Frontier, Politeness & Deduplication)
Once the single-node baseline breaks on host politeness and memory limits, we split scheduling into a distributed two-tier Mercator frontier. Separating priority Front Queues from host-exclusive Back Queues keeps workers busy without overwhelming any target server, while Redis, a Bloom Filter, Cassandra, and S3 remove the DNS, RAM, and small-file bottlenecks.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    API["⚙️ Control API"] --> Front["📥 Front Queues (Priority)"]
    Front --> Router["🔀 Queue Router"]
    Router --> Back["⏳ Back Queues + Min-Heap"]
    Back --> Workers["🕷️ Fetcher Workers"]
    Workers --> Cache[("⚡ Redis (DNS & Robots)")]
    Workers --> S3[("📦 S3 (WARC Blobs)")]
    Workers --> Dedup["🔍 Bloom Filter + Cassandra"]
    Dedup -.->|"Unseen URLs"| Front

    style API fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Front fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Router fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style Back fill:#fff8e1,stroke:#f9a825,color:#f57f17
    style Workers fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style Cache fill:#ffebee,stroke:#c62828,color:#b71c1c
    style S3 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Dedup fill:#e0f7fa,stroke:#00838f,color:#006064
```

#### Block Explanation: What Each Block Adds
- **2-Tier URL Frontier (Front Queues + Queue Router + Back Queues with Min-Heap):** Decouples *priority* from *politeness* using the Mercator architecture. Front Queues (backed by Kafka/disk) group URLs by importance/freshness, while the Queue Router maps each URL to a host-exclusive Back Queue ordered by a Min-Heap of `next_allowed_fetch_at` timestamps.
  - **Stateless Fetcher Workers:** A horizontally scaled pool of async HTTP workers that only pull from Back Queues whose cooldown has expired.
  - **Redis Cache (DNS & `robots.txt`):** Caches resolved IP addresses (respecting TTLs up to `1h`) and parsed `robots.txt` rules (`24h`), eliminating redundant network round-trips.
  - **Bloom Filter + Cassandra:** Provides `O(1)` in-memory pre-queue URL deduplication (`~12 GB` RAM for 10B URLs) backed by Cassandra for durable URL state tracking.
  - **S3 with WARC Bundling:** Workers buffer and compress fetched HTML into multi-megabyte WARC archive chunks before flushing to S3, avoiding small-file overhead.

---

### Version 3: Enhanced (Production / Staff-Level)
At full production scale, a single centralized frontier becomes a contention point and the hostile open web introduces slow servers, mirror sites, and JavaScript-heavy apps. This final iteration shards the frontier by domain with consistent hashing, isolates bad hosts with circuit breakers and Dead-Letter Queues, adds SimHash near-duplicate detection, and routes SPA pages to a dedicated headless browser pool.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 14}}}%%
flowchart LR
    API["⚙️ Control API"] --> Shards["🧭 Domain-Sharded Frontier"]
    Shards --> Workers["🕷️ Fetcher Pool + Circuit Breakers"]
    Workers -.->|"JS/SPA Route"| Headless["🌐 Headless Browser Pool"]
    Workers --> Cache[("⚡ 2-Tier DNS & Robots Cache")]
    Workers --> Dedup["🔍 URL + SimHash Dedup"]
    Workers --> S3[("📦 S3 (WARC) + Cassandra")]
    Workers -.->|"Timeout / 5xx"| DLQ["🚨 DLQ & Visibility Timeout"]
    Scheduler["🔄 Recrawl Freshness Scheduler"] --> Shards
    Dedup -.->|"New URLs"| Shards

    style API fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Shards fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Workers fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style Headless fill:#ede7f6,stroke:#4527a0,color:#311b92
    style Cache fill:#ffebee,stroke:#c62828,color:#b71c1c
    style Dedup fill:#e0f7fa,stroke:#00838f,color:#006064
    style S3 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style DLQ fill:#fbe9e7,stroke:#d84315,color:#bf360c
    style Scheduler fill:#e8eaf6,stroke:#283593,color:#1a237e
```

#### Block Explanation: What Each Block Adds
- **Domain-Sharded Frontier (Consistent Hashing):** Partitions Back Queues and Bloom Filters by `hash(domain)` across regional crawler shards so each shard owns a disjoint set of domains, removing cross-node lock contention for politeness.
  - **Per-Domain Circuit Breakers:** Automatically trips and applies exponential backoff with jitter when a host returns sustained 5xx/429 responses or timeouts, preventing worker thread starvation.
  - **URL + SimHash Deduplication:** Adds post-fetch SHA-256 (exact) and 64-bit SimHash (near-duplicate) checks so mirror sites and boilerplate pages are not stored or indexed repeatedly.
  - **Headless Browser Pool (Sidecar):** Routes JavaScript-heavy SPA domains (flagged via heuristics or an allowlist) to a separate, rate-limited Playwright/Chromium pool without slowing down the fast HTTP fleet.
  - **DLQ, Visibility Timeouts & Recrawl Scheduler:** Reclaims in-flight URLs if a worker crashes mid-fetch, routes persistent failures to a DLQ, and periodically re-injects expired URLs into the frontier based on estimated page change frequency.

### HLD Evolution Comparison Table
| HLD Version | What Changed | Bottleneck Solved | Trade-Off Added |
| :--- | :--- | :--- | :--- |
| **V1: Simple** | Single API, FIFO queue, in-memory `visited` set, Postgres + disk | None (baseline MVP) | Violates host politeness; RAM/DB choke past ~100M URLs; no fault tolerance |
| **V2: Better** | 2-Tier Mercator Frontier, Redis DNS/robots cache, Bloom Filter + Cassandra, S3 WARC | Per-domain politeness, `O(1)` URL dedup, small-file S3 overhead | Added operational complexity of Kafka/Redis/Cassandra and 1% Bloom false-positive rate |
| **V3: Enhanced** | Domain-sharded frontier, circuit breakers, SimHash dedup, DLQ, optional SPA pool | Cross-node politeness contention, worker starvation, near-duplicate storage, JS rendering | Higher infrastructure footprint and shard rebalancing on cluster scaling |

### Step-by-Step Data Flow
1. **Seed & Frontier Scheduling Flow:** An operator submits seed URLs via `POST /api/v1/crawl-jobs` with an `Idempotency-Key`. The Control API persists the job in PostgreSQL and hashes each seed domain to route it to the owning Frontier Shard. Inside the shard, the URL enters a priority Front Queue, and the Queue Router assigns it to a host-exclusive Back Queue tracked by a Min-Heap ordered by `next_allowed_fetch_at`.
2. **Fetch, Parse & Persistence Flow:** When a Back Queue's timestamp becomes due, a stateless Fetcher Worker pops the URL (acquiring a 60-second visibility lease). It checks the 2-tier DNS and `robots.txt` cache (fetching and caching them on a miss) and verifies the domain's circuit breaker is closed. After downloading the HTML within strict connect (`5s`), read (`15s`), and payload (`10 MB`) limits, the worker computes SHA-256 and SimHash signatures; if the content is unique, it appends the page to a compressed WARC batch destined for S3 and updates `url_metadata` in Cassandra. Finally, the parser extracts outbound links, canonicalizes each URL, filters out crawl traps, checks the sharded Bloom Filter, and feeds unseen URLs back into the Frontier.

---

## 5. Deep Dives (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Now that the end-to-end pipeline is solid, I want to zoom in on the three hardest distributed systems challenges in a web crawler: enforcing strict politeness without stalling priority, deduplicating 10 billion URLs without blowing up RAM or disk IOPS, and surviving hostile servers and crawl traps."*

### Deep Dive 1: URL Frontier & Politeness Scheduling
- **The Challenge:** A single global queue cannot simultaneously optimize for *URL priority* (crawling breaking news or high-authority pages first) and *politeness* (never hitting the same host faster than once per second).

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Single Global Queue + Redis Rate Limiter** | Simple topology; easy to reason about | Workers pop rate-limited URLs and re-enqueue them constantly, causing massive queue thrashing and head-of-line blocking | ❌ Rejected |
| **Centralized Mercator 2-Tier Frontier** | Cleanly separates priority (Front Queues) from politeness (Back Queues + Min-Heap); zero wasted pops | Single centralized Min-Heap and router become a contention bottleneck above ~1,000+ pages/sec | ⚠️ Good for V2 |
| **Domain-Sharded Mercator Frontier** | Consistent hashing (`hash(domain) -> shard`) lets each shard run a local Mercator Frontier with zero cross-node locking | Requires shard rebalancing if nodes are added/removed | ✅ Chosen (V3) |

- **How It Works:** Each Frontier Shard maintains `K` priority Front Queues (e.g., `high`, `medium`, `low` based on PageRank or freshness) and `B` host-exclusive Back Queues. A background Queue Router drains Front Queues according to priority weights and places each URL into the Back Queue mapped to its domain. A Min-Heap stores `(next_allowed_fetch_at, back_queue_id)`. Fetcher workers simply pop the top Back Queue whose timestamp is `<= now()`, fetch one URL, and re-insert that Back Queue into the heap at `now() + crawl_delay_ms`.

### Deep Dive 2: URL & Content Deduplication at Billion-URL Scale
- **The Challenge:** Checking 10–50 extracted links per page at 400–1,200 pages/sec generates **20,000–50,000 URL uniqueness checks per second** across 10 billion historical URLs. Querying a relational database causes `O(log N)` B-tree index thrashing, while storing 10B raw URLs in Redis requires over `1 TB` of RAM.

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Exact KV Lookup Only (Redis / Cassandra)** | Zero false positives | Prohibitive RAM cost in Redis (`1 TB+`) or high disk IOPS in Cassandra at 50k lookups/sec | ❌ Rejected |
| **Sharded Bloom Filter + Cassandra Fallback** | `O(1)` lookup in `~12 GB` RAM for 10B URLs (1% FP rate); eliminates ~99% of DB reads for unseen/seen checks | 1% false positives skip ~1% of valid new URLs (unless backed by disk KV on positive hits) | ✅ Chosen |
| **Post-Fetch SHA-256 + SimHash** | Eliminates storing and indexing duplicate or near-duplicate HTML across mirror URLs | Requires fetching the page first before detecting content duplication | ✅ Chosen (Paired) |

- **How It Works:** Before checking the Bloom Filter, the parser **canonicalizes** every extracted URL (lowercasing scheme/host, resolving relative paths, sorting query parameters, and stripping tracking tokens like `utm_source`). The canonical URL is hashed and checked against the shard's in-memory Bloom Filter. For web search and LLM corpora, a 1% false-positive rate is an acceptable trade-off for saving terabytes of RAM; if 0% loss is required, positive Bloom hits can be verified against a local RocksDB/Cassandra store. Post-fetch, workers compute a SHA-256 hash for exact content matches and a 64-bit SimHash (flagging Hamming distance `<= 3` as near-duplicates) before writing to S3.

### Deep Dive 3: Fault Tolerance, DNS Caching & Crawl Traps
- **The Challenge:** The open web is hostile: external servers hang indefinitely, shared hosting puts thousands of domains behind one IP, dynamic calendars generate infinite URLs (`/calendar?day=9999-12-31`), and crawler workers can crash mid-fetch.
- **How It Works:**
  1. **Worker Crash Recovery:** Back Queue items use a **60-second visibility timeout** (lease). If a worker crashes before acknowledging completion, the lease expires and the URL is safely re-queued; periodic frontier snapshots to S3 protect against shard-level restarts.
  2. **Asynchronous Two-Tier DNS Cache:** Standard OS `getaddrinfo()` is synchronous and blocks worker threads. Workers use a non-blocking DNS resolver backed by a local in-memory LRU cache and a shared Redis cache (respecting DNS TTLs, capped at 1 hour). Politeness can also fall back to keying on resolved IP so shared-hosting servers are not overwhelmed.
  3. **Crawl-Trap Guardrails:** Because every crawl-trap URL is unique, Bloom Filters cannot stop them. The parser enforces four hard rules before enqueueing: maximum URL length (`2048` characters), maximum crawl depth from seed, repeating path-segment detection (e.g., `/a/b/a/b/a/b`), and per-domain page-count quotas per crawl cycle.

---

## 6. Failure Modes & Graceful Degradation

| Component Failure | Impact on Users / System | Mitigation / Fallback |
| :--- | :--- | :--- |
| **Redis (DNS / Robots Cache) Down** | Fetchers lose shared DNS and `robots.txt` cache, spiking external DNS/HTTP traffic | Fall back to workers' local in-memory LRU caches; if both miss, resolve asynchronously and re-populate once Redis recovers. |
| **Target Host Slowloris / 5xx Storm** | Fetcher worker threads block on hung sockets or waste capacity retrying dead hosts | Enforce strict `5s` connect, `15s` read, and `10 MB` max-body timeouts; trip per-domain circuit breakers with exponential backoff + jitter. |
| **Crawler Worker Crash** | In-flight URLs could be dropped or stuck in `IN_FLIGHT` state | 60-second visibility lease automatically returns unacknowledged URLs to the Back Queue; persistent failures move to the DLQ after 3 retries. |
| **Skewed Mega-Domain (e.g., Wikipedia)** | Millions of links from one domain flood memory buffers and starve other domains | Spill Front Queues to Kafka/disk and enforce a strict per-domain cap on in-memory Back Queue depth. |

---

## 7. Common Follow-Up Curveballs ("What If?" Q&A)

1. **What if a target website relies heavily on client-side JavaScript (React/Angular) and raw HTML is empty?**
   - *Answer:* Keep the fast async HTTP fetcher as the default for 90%+ of pages because it is roughly 100x cheaper than rendering a browser. When the parser detects an empty SPA shell (minimal text with heavy `<script>` bundles) or matches a configured domain allowlist, route only those URLs to a separate, rate-limited **Headless Browser Pool** (Playwright/Chromium) via an async sidecar queue.
2. **What if we need freshness—re-crawling breaking news every 10 minutes while crawling static docs once a month?**
   - *Answer:* Replace one-time "seen" deduplication with a **Recrawl Scheduler** that tracks `last_fetched_at`, `ETag`/`Last-Modified` headers, and an estimated `change_frequency` derived from historical `content_hash` diffs. A periodic background job queries time-bucketed metadata (or a scheduled queue) and re-injects expired URLs into the high-priority Front Queues.
3. **What if the Bloom Filter fills up and its false-positive rate degrades?**
   - *Answer:* Use a **Scalable Bloom Filter** that chains new, larger filter slices with tighter error probabilities as capacity is reached, or shard the Bloom Filter by `hash(domain)` so individual shards can be rebuilt cleanly from Cassandra/RocksDB without pausing the entire crawler.

> [!TIP]
> **Senior Signals vs. Red Flags**
> - **✅ Senior Signal:** Proactively separates **Priority (Front Queues)** from **Politeness (Back Queues + Min-Heap)** rather than using a single Kafka topic, and mentions **URL canonicalization** before Bloom Filter lookup.
> - **✅ Senior Signal:** Calls out **WARC batch bundling in S3** (avoiding 1B tiny files), **asynchronous DNS caching**, **shared-IP politeness**, and **crawl-trap guardrails**.
> - **❌ Red Flag:** Putting all URLs into a single FIFO queue and assuming round-robin workers are "polite," or querying `SELECT 1 FROM urls WHERE url = ?` in a single SQL database for every extracted link.
> - **❌ Red Flag:** Ignoring `robots.txt` caching, infinite crawl traps, or strict HTTP/response-size timeouts against slow/malicious servers.
