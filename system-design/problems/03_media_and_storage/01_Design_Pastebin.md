# 🏗️ System Design Practice Worksheet: Design Pastebin

> **Category:** Media & Storage | **Difficulty:** Easy | **Timebox:** 45 Minutes
> **Primary Patterns:** Handling Large Blobs, TTL Expiration, Read Scaling

> [!TIP] Everyday Analogy
> Think of Pastebin like a **self-storage warehouse with a front-desk index book**. The front desk (PostgreSQL or DynamoDB) only stores compact index cards holding each box's shelf number (`object_key`), expiration date (`expires_at`), and claim-check hash (`delete_token_hash`). The bulky boxes of text (`<= 10 MB` blobs) sit cheaply out back in numbered warehouse bays (S3), while popular displays are copied to storefront windows near customers (CDN).

---

## 1. Requirements (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Before jumping into databases and caches, I want to lock down the exact scope so we spend our 45 minutes on the hardest engineering problems. Pastebin looks simple on the surface, but the real challenges are storing variable-sized text blobs up to 10 MB cheaply, serving viral reads at low latency, and guaranteeing that expired pastes vanish immediately on read while still reclaiming storage."*

### Functional Requirements
1. **Create Paste:** Users can submit text or code snippets up to 10 MB in size, optionally specifying a custom short alias, syntax-highlighting language, visibility (`public` or `unlisted`), and an expiration time-to-live (TTL) such as 10 minutes, 1 day, 1 week, or never.
2. **Retrieve Paste:** Users can fetch a paste's content and metadata using its unique short URL (`/{paste_id}`) as long as the paste has not been deleted or expired.
3. **Delete Paste:** Creators can delete a paste early using either a secret `delete_token` returned at creation time (for anonymous pastes) or authenticated ownership.
- **Out of Scope:** User account management and authentication flows, paste editing or version history, server-side HTML rendering of syntax highlighting, and full-text search across public pastes.

### Non-Functional Requirements
| Requirement | Target / Expectation | Why It Matters for Design |
| :--- | :--- | :--- |
| **Scale** | ~1M writes/day (~12 WPS avg, ~60 WPS peak) and ~100M reads/day (~1,150 RPS avg, ~5,000+ RPS peak; 100:1 read-to-write ratio) | The system is heavily read-skewed with viral hot-key spikes (>10K RPS on a single paste), requiring multi-layer caching (CDN + Redis + L1). |
| **Consistency vs. Availability** | AP-leaning for reads; strong consistency on `delete_token` validation and expiration checks | Reads must stay available even if a cache or replica node fails, whereas expired or deleted pastes must never be served once invalidated. |
| **Latency** | `< 50 ms` p99 for metadata and cached small pastes; `< 200 ms` p99 for cold or multi-MB blob reads | We cannot let multi-MB uploads or cold object-store reads block API worker threads or slow down small snippet lookups. |
| **Durability** | `99.999999999%` (11 9s) durability for non-expired pastes | Delegating raw text payloads to managed Object Storage (S3/GCS) gives us 11 9s durability without managing replicated disk volumes ourselves. |

### Back-of-the-Envelope Estimation (Only What Drives Design)

Before picking specific storage engines or caching tiers, a quick math check tells us which parts of the system will actually feel pressure at scale. By turning daily traffic into per-second rates and multi-year disk footprints, we can immediately tell whether our main bottleneck is write throughput, read bandwidth, or raw storage growth.

- **Write QPS:** `1,000,000 pastes/day / 86,400 sec ≈ 12 writes/sec` average, peaking around `50-60 writes/sec` (5x burst). Write ingress bandwidth at an average paste size of `10 KB` is only `~120 KB/sec` average, so write throughput is not our bottleneck.
- **Read QPS:** At a `100:1` read-to-write ratio, we serve `~100M reads/day`, or `~1,150 reads/sec` average and `5,000+ reads/sec` peak. Read egress averages `~11.5 MB/sec` and peaks around `~50-60 MB/sec`, meaning raw network bandwidth is manageable, while database IOPS and viral hot keys are the real bottlenecks.
- **Storage (5-Year Horizon):**
  - **Blob Storage:** At `10 KB` average size, daily ingestion is `1M * 10 KB = 10 GB/day`, or `3.65 TB/year`. Over 5 years without expiration cleanup, raw blob storage reaches `~18.25 TB` (`~54.75 TB` with 3x replication), which strongly motivates storing blobs in S3 rather than a relational database.
  - **Metadata Storage:** Each metadata row is roughly `200 bytes`, totaling `200 MB/day` or `~73 GB/year`. Over 5 years, metadata is only `~365 GB`, which fits comfortably in a single PostgreSQL primary (with read replicas) or a managed DynamoDB table.

---

## 2. Core Entities (~4 minutes)

> 💭 **Thinking Out Loud:**
> *"The single most important data-modeling decision here is separating lightweight, fixed-size metadata from variable-length text blobs. Putting up to 10 MB of text inside a SQL row causes table bloat, slow backups, and buffer-pool thrashing, so we will store a compact metadata row in the database and point it to an object key in S3."*

| Entity | Key Fields | Notes / Relationships |
| :--- | :--- | :--- |
| **`Paste`** | `paste_id`, `object_key`, `content_size`, `syntax_lang`, `visibility`, `status`, `delete_token_hash`, `created_at`, `expires_at`, `is_deleted` | Stored in Metadata DB (PostgreSQL or DynamoDB). `paste_id` is a 7-character Base62 string or custom alias. `status` is `'PENDING' \| 'ACTIVE'`. `expires_at = NULL` means never expires. |
| **`PasteBlob`** | `object_key`, `raw_bytes` (gzip-compressed UTF-8 text) | Stored in Object Storage (S3/GCS) at `s3://pastebin-blobs/{yyyy}/{mm}/{dd}/{paste_id}`. Referenced 1-to-1 by `Paste.object_key`. |

### Concrete Schema & Indexes

Because every paste lookup is a simple primary-key fetch on `paste_id` with no complex joins, either a relational database or a managed key-value store works well for the metadata table. PostgreSQL offers rich SQL constraints and a tiny partial index for sweeping expired rows, while DynamoDB removes operational sharding overhead with built-in horizontal scaling and native expiration. If you pick DynamoDB, keep in mind that its background TTL reaper deletes expired items asynchronously within roughly 48 hours, so your application must still check `expires_at` on every read to prevent serving stale pastes.

#### Option A: PostgreSQL Schema (Relational + Partial TTL Index)
```sql
CREATE TABLE pastes (
    paste_id          VARCHAR(16) PRIMARY KEY, -- 7-char Base62 random ID or custom alias
    object_key        VARCHAR(255) NOT NULL,   -- S3 object key pointer
    content_size      INTEGER NOT NULL CHECK (content_size > 0 AND content_size <= 10485760),
    syntax_lang       VARCHAR(32) NOT NULL DEFAULT 'plaintext',
    visibility        VARCHAR(16) NOT NULL DEFAULT 'public', -- 'public' | 'unlisted'
    status            VARCHAR(16) NOT NULL DEFAULT 'ACTIVE', -- 'PENDING' | 'ACTIVE'
    delete_token_hash CHAR(64) NOT NULL,       -- SHA-256 hash of secret deletion token
    created_at        TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expires_at        TIMESTAMPTZ NULL,        -- NULL = never expires
    is_deleted        BOOLEAN NOT NULL DEFAULT FALSE
);

-- Partial index keeps the TTL sweep index tiny by excluding eternal and deleted rows
CREATE INDEX idx_pastes_expires_at
    ON pastes (expires_at)
    WHERE expires_at IS NOT NULL AND is_deleted = FALSE;
```

#### Option B: DynamoDB Schema (Key-Value + Native TTL)
- **Table:** `Pastes`
  - **Partition Key (PK):** `paste_id` (String, e.g., `aX9zQ2b`) — distributes reads and writes evenly across partitions without hotspots.
  - **Attributes:** `object_key` (String), `content_size` (Number), `syntax_lang` (String), `visibility` (String), `status` (String: `'PENDING'` or `'ACTIVE'`), `delete_token_hash` (String), `created_at` (Number, Epoch seconds), `expires_at` (Number, Epoch seconds configured as the native **DynamoDB TTL attribute**), `is_deleted` (Boolean).
  - **Important Caveat:** DynamoDB's background TTL reaper deletes expired items asynchronously within ~48 hours at zero WCU cost, so application reads must still enforce `expires_at > now()` before returning any paste.

---

## 3. API / System Interface (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Now let's map each functional requirement to a clean REST API. Because pastes can be anywhere from 50 bytes to 10 MB, I want a fast single-step endpoint for normal snippets and a presigned URL upload flow for large blobs so we do not exhaust API server memory. I will also include an `Idempotency-Key` header on creation so client retries never create duplicate pastes."*

An easy way to remember the two write paths is **"small letter in the slot"** (`POST /api/v1/pastes`) for quick snippets versus **"freight dock drop-off"** (presigned URL + `/confirm`) for multi-MB files that should bypass the API servers.

Because most real-world pastes are tiny code snippets, forcing every user through a three-step presigned upload handshake would add unnecessary latency to the common case. Splitting writes at a `256 KB` threshold keeps normal pastes fast and single-step while preventing occasional `10 MB` payloads from consuming API heap memory and stalling worker threads.

### Endpoint 1: Create Paste (Inline Fast Path for <= 256 KB)
```http
POST /api/v1/pastes
Content-Type: application/json
Idempotency-Key: 9b1deb4d-3b7d-4bad-9bdd-2b0d7b3dcb6d

{
  "content": "def hello():\n    print('world')",
  "custom_id": "my-script",
  "expiration_seconds": 86400,
  "visibility": "unlisted",
  "syntax_lang": "python"
}

-> 201 Created
{
  "paste_id": "my-script",
  "url": "https://paste.io/my-script",
  "delete_token": "del_8f92a1c4e7b0",
  "expires_at": "2026-12-23T15:13:23Z"
}
```
- **Error Responses:** `400 Bad Request` (empty content, invalid TTL, or malformed custom alias), `409 Conflict` (`custom_id` already taken), `413 Payload Too Large` (content exceeds 10 MB, or prompts client to use the presigned upload flow above 256 KB), `429 Too Many Requests` (IP rate limit exceeded, with `Retry-After` header).

### Endpoint 2: Initiate Large Blob Upload (Presigned URL Path for > 256 KB)
```http
POST /api/v1/pastes/upload-url
Content-Type: application/json
Idempotency-Key: 3f8a12c0-7d1e-4b2a-9c55-1a2b3c4d5e6f

{
  "content_size": 5242880,
  "expiration_seconds": 604800,
  "visibility": "public",
  "syntax_lang": "json"
}

-> 200 OK
{
  "paste_id": "kP4mN8x",
  "upload_url": "https://s3.amazonaws.com/pastebin-blobs/pending/kP4mN8x?X-Amz-Signature=...",
  "expires_in_seconds": 300
}
```
- After uploading directly to S3 via `PUT`, the client calls `POST /api/v1/pastes/{paste_id}/confirm` to flip the metadata status from `PENDING` to `ACTIVE` and receive `201 Created` with the `delete_token`.

### Endpoint 3: Retrieve Paste
```http
GET /api/v1/pastes/aX9zQ2b

-> 200 OK
Cache-Control: public, max-age=86400
{
  "paste_id": "aX9zQ2b",
  "content": "def hello():\n    print('world')",
  "syntax_lang": "python",
  "visibility": "public",
  "created_at": "2026-12-22T15:13:23Z",
  "expires_at": "2026-12-23T15:13:23Z"
}
```
- **Notes:** For multi-MB pastes, the API can return a `302 Found` redirect to a short-lived signed CDN/S3 URL instead of buffering megabytes through JSON. Expired, deleted, or nonexistent pastes return `404 Not Found` (or `410 Gone` if a tombstone is retained).

### Endpoint 4: Delete Paste
```http
DELETE /api/v1/pastes/aX9zQ2b
X-Delete-Token: del_8f92a1c4e7b0

-> 204 No Content
```
- **Error Responses:** `403 Forbidden` (invalid or missing `delete_token`), `404 Not Found` (paste does not exist or is already deleted).

---

## 4. High-Level Design & Data Flow (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Let's evolve our architecture in three deliberate stages. We will start with a simple monolith and single database to prove end-to-end correctness, then introduce object storage, Redis caching, and TTL cleanup to solve blob bloat and read scaling, and finally add a CDN, singleflight coalescing, and async queues for production resilience."*

### Version 1: Simple (Baseline MVP)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Client["📱 Client"] --> LB["⚖️ Load Balancer"]
    LB --> API["⚙️ Monolith API"]
    API --> DB[("🗄️ PostgreSQL<br/>Metadata + Text")]

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style LB fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style API fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style DB fill:#fce4ec,stroke:#c62828,color:#b71c1c
```

#### Block Explanation

This baseline keeps every moving part inside one database so you can trace the full request lifecycle quickly before optimizing it. Its hidden flaw is mixing huge, variable-length text directly into relational rows: when a paste exceeds a few kilobytes, PostgreSQL pushes the text into an out-of-line TOAST table, which bloats storage, multiplies write-ahead log traffic, and causes buffer-pool thrashing as cold text evicts hot index pages from RAM. That single bottleneck explains why our next stage splits compact metadata pointers from compressed S3 blobs—it is the core design insight behind a scalable Pastebin.

- **Client & Load Balancer:** Users send HTTP `POST`, `GET`, and `DELETE` requests to a stateless Load Balancer that distributes traffic across one or more Monolith API instances.
- **Monolith API:** Validates request payloads, generates a random 7-character Base62 `paste_id`, hashes the `delete_token`, and reads or writes paste records synchronously.
- **PostgreSQL (Metadata + Text):** Stores both the lightweight metadata columns and the raw paste content in a single `TEXT` column. While this satisfies all functional requirements for a low-traffic MVP, it breaks quickly under real load: multi-MB blobs cause PostgreSQL TOAST table bloat, massive write-ahead log (WAL) amplification, and buffer-pool thrashing that evicts hot index pages. At 5,000+ RPS, a single database instance saturates CPU and disk IOPS, and expired pastes accumulate indefinitely without automated reclamation.

### Version 2: Better (Scaled Core)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Client["📱 Client"] --> LB["⚖️ Load Balancer"]
    LB --> API["⚙️ API Service"]
    API --> Redis[("⚡ Redis Cache")]
    API --> MetaDB[("🗄️ Metadata DB")]
    API --> S3[("📦 S3 Blob Store")]
    Sweeper["🧹 TTL Worker"] --> MetaDB
    Sweeper --> S3

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style LB fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style API fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Redis fill:#fff8e1,stroke:#f9a825,color:#f57f17
    style MetaDB fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style S3 fill:#e0f2f1,stroke:#00695c,color:#004d40
    style Sweeper fill:#eceff1,stroke:#455a64,color:#263238
```

#### Block Explanation
- **S3 Blob Store (Handling Large Blobs):** Offloads 10 KB to 10 MB text payloads from the database into durable, low-cost object storage. Small pastes (`<= 256 KB`) are gzip-compressed and uploaded by the API service, while large pastes (`> 256 KB`) bypass the API servers entirely via S3 Presigned `PUT` URLs so worker threads never buffer megabytes in RAM.
- **Metadata DB (PostgreSQL or DynamoDB):** Shrinks to ~200-byte rows containing pointers (`object_key`), visibility, and `expires_at` timestamps. Without multi-MB blobs in the database, hot indexes stay resident in memory and backups remain fast.
- **Redis Cache (Read Scaling):** Implements a cache-aside layer storing hot paste metadata and small-to-medium payloads (`<= 100 KB`), using a Redis TTL equal to `min(24 hours, remaining_paste_ttl)`. This absorbs the vast majority of our `100:1` read workload at sub-millisecond latency.
- **TTL Worker & S3 Lifecycle:** A background sweeper periodically queries the partial `expires_at` index in small batches (`LIMIT 1000`), deletes expired metadata rows, and issues batch S3 `DeleteObjects` calls. Meanwhile, the API read path still checks `expires_at <= now()` lazily so expired pastes become inaccessible the exact second they expire.

### Version 3: Enhanced (Production / Staff-Level)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 14}}}%%
flowchart LR
    Client["📱 Client"] --> Edge["🌐 CDN + WAF"]
    Edge --> LB["⚖️ Load Balancer"]
    LB --> API["⚙️ API + L1/Singleflight"]
    API --> Redis[("⚡ Redis Cluster")]
    API --> DB[("🗄️ DB Primary + Replicas")]
    API --> S3[("📦 S3 (CRR)")]
    API -.-> Queue["📨 SQS / Kafka"]
    Queue --> Workers["🛠️ Async Workers"]

    style Edge fill:#e0f7fa,stroke:#00838f,color:#006064
    style API fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Redis fill:#fff8e1,stroke:#f9a825,color:#f57f17
    style DB fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style S3 fill:#e0f2f1,stroke:#00695c,color:#004d40
    style Queue fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Workers fill:#eceff1,stroke:#455a64,color:#263238
```

#### Block Explanation
- **CDN + WAF (Edge Layer):** Serves `public` viral pastes and large blobs directly from edge Points of Presence (PoPs) using `Cache-Control: public, max-age=<remaining_ttl>`, absorbing over 90% of read traffic before it ever reaches origin. The WAF enforces token-bucket IP rate limits (`429`) and payload size caps (`413`).
- **API Service with L1 Cache & Singleflight:** Adds a small in-process L1 cache and **Singleflight** request coalescing. If a viral key expires in Redis, only one request per API instance queries the database and S3 while all concurrent callers await the same future, completely neutralizing cache stampedes.
- **DB Primary + Read Replicas & S3 Cross-Region Replication (CRR):** Metadata reads scale horizontally across read replicas, while S3 CRR protects against regional object-storage outages.
- **Async Queue (SQS / Kafka) + Workers:** Decouples the write and delete paths from slower background tasks, including malware/phishing/PII scanning on new pastes, asynchronous view-count aggregation, and orphan S3 object cleanup. Circuit breakers wrap Redis calls so a Redis outage degrades gracefully to DB replicas rather than causing cascading timeouts.

| HLD Version | What Changed | Bottleneck Solved | Trade-Off Added |
| :--- | :--- | :--- | :--- |
| **V1: Simple** | Monolith API + single PostgreSQL storing metadata and text | None (baseline MVP) | Table/TOAST bloat, DB IOPS saturation, unbounded storage growth |
| **V2: Better** | Separated S3 blobs, added Redis cache-aside and TTL worker | Eliminated DB blob bloat and scaled read QPS | Two-store consistency (orphan blobs), cache invalidation on delete |
| **V3: Enhanced** | Added CDN/WAF, L1 + Singleflight, DB replicas, SQS workers | Absorbed viral hot keys, stampedes, and abuse traffic | CDN purge propagation delay on deletes; higher operational complexity |

### Step-by-Step Data Flow
1. **Write Flow (Create Paste):** The client sends a `POST /api/v1/pastes` request with an `Idempotency-Key` through the CDN/WAF and Load Balancer to the API service. For payloads up to 256 KB, the API service generates a 7-character Base62 `paste_id` via CSPRNG, hashes a newly generated `delete_token`, gzip-compresses the text, uploads the blob to S3 under `s3://pastebin-blobs/{yyyy}/{mm}/{dd}/{paste_id}`, and inserts the metadata row into the Metadata DB (retrying ID generation if a rare unique constraint collision occurs). For payloads over 256 KB, the API inserts a `PENDING` metadata row, returns a 5-minute S3 Presigned `PUT` URL so the client uploads directly to S3, and marks the row `ACTIVE` upon confirmation.
2. **Read Flow (Retrieve Paste):** The client requests `GET /api/v1/pastes/{paste_id}`. If the paste is `public` and cached at the CDN edge, the CDN returns it immediately without touching origin. On a CDN miss, the API service checks its L1 cache and Redis Cluster; on a cache hit, it verifies `expires_at > now()` and `is_deleted = false` before returning the payload. On a Redis miss, Singleflight coalesces concurrent requests for the same `paste_id`, fetches metadata from a DB read replica and the blob from S3 (or redirects to a signed S3/CDN URL for multi-MB blobs), populates Redis with a jittered TTL, and returns `200 OK`.

---

## 5. Deep Dives (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"With the end-to-end architecture in place, let's zoom into the three areas where interviewers probe deepest: generating non-enumerable short IDs at scale, handling multi-MB blobs without OOMing our API servers, and guaranteeing both instant logical expiration and eventual physical storage reclamation."*

### Deep Dive 1: Short ID Generation (Uniqueness, Predictability & Scale)
- **The Challenge:** We need short, URL-friendly IDs (`6-8` characters) that never collide, scale horizontally across stateless API servers, and cannot be guessed or scraped sequentially by attackers looking for `unlisted` pastes.

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Auto-Increment DB Sequence -> Base62** | Zero collisions; shortest possible IDs initially (`paste.io/1`) | Completely predictable and enumerable; single DB sequence becomes a write bottleneck | ❌ Rejected |
| **Offline Key Generation Service (KGS)** | Pre-generated random Base62 keys in a DB/Redis pool; zero runtime collision checks | Extra service to operate; requires distributed locking for key leases; crashed servers waste leased batches | ⚠️ Viable, but complex |
| **CSPRNG 7-Char Base62 + DB Unique Retry** | Non-enumerable (`62^7 ≈ 3.52 trillion` keys); 100% stateless across API nodes | Tiny collision probability requiring a retry loop on DB unique constraint violation | ✅ Chosen |

- **How It Works:** Each API server generates 7 random Base62 characters (`[0-9a-zA-Z]`) using a cryptographically secure pseudo-random number generator (CSPRNG). Because `62^7` equals roughly `3.52 * 10^12` combinations, even with 1 billion active pastes in the database, the per-insert collision probability is only `~0.028%` (~1 in 3,520 writes). When inserting into PostgreSQL or DynamoDB (using a conditional write `attribute_not_exists(paste_id)`), if a rare collision occurs, the API server simply generates a new ID and retries up to 3 times.

### Deep Dive 2: Handling Large Blobs (App-Mediated vs. Presigned URLs)
- **The Challenge:** Most pastes are ~10 KB code snippets, but our contract allows up to 10 MB. If 500 concurrent users upload or download 10 MB pastes directly through API servers, each server buffers gigabytes in heap memory, causing garbage-collection pauses and out-of-memory (OOM) crashes.

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **API Server Proxies All Uploads/Downloads** | Simple single-step API; easy to inspect and compress inline | High memory pressure and thread-pool exhaustion on 5-10 MB payloads | ❌ Rejected |
| **Presigned URLs for Every Paste** | Zero blob bytes ever touch API servers | Adds an extra network round-trip (`upload-url` -> `PUT S3` -> `confirm`) for tiny 1 KB snippets | ⚠️ Overkill for small pastes |
| **Hybrid Threshold (`<= 256 KB` Inline, `> 256 KB` Presigned URL)** | 1-round-trip fast path for 95%+ of pastes; zero memory pressure on multi-MB blobs | Requires tracking `PENDING` metadata rows and cleaning up abandoned uploads | ✅ Chosen |

- **How It Works:** Any paste `<= 256 KB` uses the single-step `POST /api/v1/pastes` endpoint, where the API server gzip-compresses the text and writes it to S3 directly. Anything larger than `256 KB` uses `POST /api/v1/pastes/upload-url`, which creates a `PENDING` metadata row and issues a 5-minute S3 Presigned `PUT` URL constrained by `content-length-range` so the client cannot upload more than 10 MB. Abandoned uploads written to the `pending/` S3 prefix are automatically purged after 24 hours by an S3 Lifecycle rule.

### Deep Dive 3: TTL Expiration & Storage Reclamation
- **The Challenge:** Users expect an expired paste to become unreachable the exact second its TTL elapses, while our infrastructure team needs expired multi-MB blobs purged from S3 so storage costs do not grow forever.

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Lazy Expiration Only (Check on Read)** | Zero background workers; instant logical expiration | Pastes that are never read again remain in S3 forever, leaking storage cost | ❌ Rejected |
| **Active Cron Sweeper Only** | Predictable batch cleanup of DB and S3 | Expired pastes remain readable between cron runs; large `DELETE` queries can lock DB tables | ❌ Rejected |
| **Hybrid: Lazy Read Check + Async Batch Sweeper + S3 Lifecycle** | Guarantees 100% immediate expiration on read while steadily reclaiming DB and S3 storage | Slightly more moving parts (worker + partial index or DynamoDB Stream) | ✅ Chosen |

- **How It Works:** Every read path—whether from L1, Redis, or the database—checks `if expires_at is not None and now() >= expires_at` and immediately returns `404 Not Found`. In the background, a TTL worker polls the partial index `idx_pastes_expires_at` in small batches (`LIMIT 1000` using `FOR UPDATE SKIP LOCKED` in PostgreSQL, or DynamoDB TTL Streams -> Lambda), deletes the expired metadata rows, and calls S3 `DeleteObjects` in batches of up to 1,000 keys. For fixed TTL presets (such as 1 day or 7 days), tagging or prefixing S3 objects (`ttl-7d/`) lets S3 Lifecycle rules delete blobs automatically at zero compute cost.

---

## 6. Failure Modes & Graceful Degradation

| Component Failure | Impact on Users | Mitigation / Fallback |
| :--- | :--- | :--- |
| **Redis Cluster Down / Unreachable** | Cache hit rate drops to 0%, spiking latency and read load on DB replicas and S3 | Wrap Redis calls in a **Circuit Breaker**; when tripped, fall back to DB read replicas + S3 with strict per-instance concurrency caps while CDN continues serving public hot keys. |
| **Metadata DB Primary Outage** | New paste creations (`POST`) and deletions (`DELETE`) fail temporarily | Reads (`GET`) continue serving from CDN, Redis, and promoted Read Replicas; promote a synchronous standby replica to primary with automated failover. |
| **Async Queue (SQS/Kafka) Lag** | Delayed malware scanning, view-count updates, and physical S3 cleanup after `DELETE` | Core `POST` and `GET` paths remain unaffected; `is_deleted = true` in the DB and Redis invalidation block reads immediately while S3 deletion catches up once workers drain the backlog. |
| **Cache Stampede on Viral Key** | Sudden spike in DB/S3 latency when a hot Redis key expires under thousands of concurrent reads | **Singleflight** coalesces duplicate in-flight misses per API node; **CDN Origin Shield** collapses edge misses; randomized TTL jitter prevents synchronized expirations. |

---

## 7. Common Follow-Up Curveballs ("What If?" Q&A)

1. **What if a paste goes viral (100K RPS) immediately after creation, before it is cached in the CDN?**
   - *Answer:* We enable **CDN Origin Shield** so concurrent edge cache misses across global PoPs collapse into a single request to our origin. At origin, **Singleflight** ensures only one API worker queries the database and S3 to populate Redis, after which `Cache-Control: public, max-age=...` allows the CDN edge to absorb all subsequent traffic.
2. **What if a user deletes a paste, but the CDN has cached it for 24 hours?**
   - *Answer:* On `DELETE /api/v1/pastes/{paste_id}`, the API synchronously marks `is_deleted = true` in the database, deletes the key from Redis, and fires an asynchronous CDN purge (`CreateInvalidation`). Because global CDN invalidations take a few seconds to propagate, sensitive or `unlisted` pastes should be served with `Cache-Control: private, no-store` or short edge TTLs (e.g., 60 seconds) rather than 24-hour public caching.
3. **What if we need to support paste editing or version history later?**
   - *Answer:* Because S3 objects are immutable and cheap, we can keep each edit as a new S3 object key (`{paste_id}/v{version}`) and introduce a `paste_versions` child table pointing to each version's `object_key`. On `GET`, we serve the latest version pointer by default and allow optional `?version=N` lookups while preserving CDN cacheability per immutable version.

> [!TIP]
> **Senior Signals vs. Red Flags**
> - **✅ Senior Signal:** Immediately separates lightweight **metadata (DB)** from variable-length **text blobs (S3)**, uses **Hybrid Presigned URLs** for multi-MB payloads, combines **lazy read-time checks with async batch/lifecycle cleanup**, and protects viral reads with **CDN + Redis + Singleflight**.
> - **❌ Red Flag:** Stores 10 MB text blobs in a SQL `TEXT` column, uses predictable auto-incrementing IDs (`paste.io/101`) or content hashes (`MD5(content)`) that leak duplicate pastes, or claims a nightly cron job alone is sufficient for TTL expiration.
