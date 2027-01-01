# 🏗️ System Design Practice Worksheet: Design Dropbox / Google Drive

> **Category:** Media & Storage | **Difficulty:** Hard | **Timebox:** 45 Minutes
> **Primary Patterns:** Handling Large Blobs, Chunking, Deduplication, Metadata Sync

Think of cloud file storage like a smart bakery and a careful library working together. When you slice a loaf of bread with a ruler every four inches (fixed-size chunking), adding a single extra slice at the front shifts every remaining cut down the loaf—forcing you to re-wrap the whole thing. By contrast, if you only slice at natural sesame-seed landmarks (Content-Defined Chunking), adding a slice at the front only changes that first piece while every other slice stays identical. Meanwhile, when someone deletes a file, the system acts like a library placing a returned book in a 30-day "recently returned" bin before shredding it, ensuring no other reader holding a reference to that same copy loses their page mid-read.

---

## 1. Requirements (~5 minutes)

Before drawing any architecture boxes, let us pin down the exact user expectations and scale numbers that will shape every trade-off for the next 40 minutes. The defining problem in Dropbox or Google Drive is moving massive binary files without choking application servers, while keeping folder hierarchies and permissions strongly consistent across many devices.

> 💭 **Thinking Out Loud:**
> *"Before jumping into boxes and databases, I want to narrow down the scope so we build the right system for the next 40 minutes. The defining challenge of Dropbox or Google Drive isn't just storing files—it is moving multi-gigabyte blobs efficiently without melting our application servers, while keeping metadata strongly consistent and synced across multiple devices in near real time. Let me lock in the core user actions and scale targets first."*

### Functional Requirements
1. **Upload and Download Any File Size:** Users can upload and download files up to `50 GB` with real-time progress tracking, plus the ability to pause and resume transfers seamlessly after network drops.
2. **Automatic Multi-Device Sync:** Any file creation, edit, rename, move, or deletion on one device automatically propagates to all other online devices, and offline devices catch up cleanly when they reconnect.
3. **File and Folder Sharing:** Users can share individual files or entire folder hierarchies with specific collaborators using `READ` or `WRITE` permissions, or generate shareable public/private links with optional expiration.
4. **Version History and Conflict Handling:** The system preserves historical versions of modified files for rollback and safely resolves concurrent offline edits without silently overwriting anyone's work.
- **Out of Scope:** Real-time collaborative document editing inside the file (like Google Docs Operational Transformation/CRDTs), full-text search indexing inside file contents, media transcoding/preview generation, and user authentication/billing flows.

### Non-Functional Requirements
| Requirement | Target / Expectation | Why It Matters for Design |
| :--- | :--- | :--- |
| **Scale** | `500M` total users, `50M` DAU; `~1,150` write QPS avg (`~3,500` peak); `~11,500` read/sync QPS avg (`~35,000` peak) | Metadata services must handle high-throughput sync polling and folder listings, while blob traffic (`~18.5 Gbps` ingress, `~92 Gbps` egress) must bypass application servers entirely. |
| **Consistency vs. Availability** | Strong consistency for metadata (hierarchy, permissions, commits); eventual consistency for blob garbage collection | Folder moves, renames, and version commits require ACID transactions so two devices never corrupt a directory tree or lose an update. |
| **Latency** | `< 2 seconds` sync notification delivery to online devices; `< 100 ms` p99 metadata API responses | Fast delta sync relies on lightweight push wake-ups paired with indexed cursor queries rather than heavy payload pushes. |
| **Durability** | `99.999999999%` (11 nines) blob durability; `99.99%` API availability | Users treat cloud storage as their system of record; zero tolerance for silent data loss requires multi-AZ object storage and safe garbage collection grace periods. |

### Back-of-the-Envelope Estimation (Only What Drives Design)
- **Write QPS (Metadata):** With `50M` DAU averaging `2` file writes or edits per day, we handle `100M` write operations per day. Dividing by `86,400` seconds gives `~1,150 writes/sec` on average and `~3,500 writes/sec` at a `3x` daily peak.
- **Read / Sync QPS (Metadata):** Assuming a `10:1` read-to-write ratio driven by folder listings, sync cursor checks, and downloads, metadata reads reach `~11,500 reads/sec` on average and `~35,000 reads/sec` at peak.
- **Storage Growth:** At an average file size of `2 MB`, raw daily ingress is `100M * 2 MB = 200 TB/day`. Applying client-side chunking and cross-user deduplication yields roughly a `40%` reduction, bringing net new blob storage to `~120 TB/day` or `~44 PB/year` (multi-exabyte over 5–10 years). Metadata grows at roughly `1 KB` per file version and chunk mapping (`~100 GB/day` or `~36 TB/year`), which fits comfortably in sharded PostgreSQL.
- **Bandwidth (Data Plane vs. Control Plane):** Raw blob ingress averages `200 TB/day` (`~18.5 Gbps` avg, `~55 Gbps` peak), and a `5x` download ratio pushes egress to `~92 Gbps` average. Meanwhile, the Control Plane only exchanges JSON manifests and presigned URLs (`~2 KB` per request), requiring `< 200 Mbps`—proving why we must split the Control Plane from the Data Plane.

Those scale numbers reveal a clear architectural boundary before we even touch a database schema. Because raw file bytes dwarf metadata traffic by roughly three orders of magnitude, our storage model must separate tiny, fast-changing file descriptions from heavy, immutable data blocks.

---

## 2. Core Entities (~4 minutes)

With the control-versus-data split in mind, we can design a schema that turns every file into an ordered recipe of small physical pieces. **Content-addressed SHA-256 deduplication** simply means naming each chunk after a unique fingerprint of its own bytes; if two users upload the exact same PDF or video block, they both point to that single stored fingerprint instead of saving two copies. Likewise, **monotonic `cursor_id` delta sync** means stamping every metadata change with an ever-increasing sequence number so a returning device only asks, "What changed after number 984,210?" rather than downloading its entire directory tree again.

> 💭 **Thinking Out Loud:**
> *"Now that we know the scale, let's design our data model. A file isn't just a single row pointing to one S3 key—to support 50 GB resumable uploads, delta sync, and global deduplication, we need to separate logical file metadata from ordered lists of physical content-addressed chunks. Because folder moves and optimistic version checks need strict ACID guarantees, PostgreSQL is the right home for our metadata."*

| Entity | Key Fields | Notes / Relationships |
| :--- | :--- | :--- |
| **`users`** | `user_id`, `email`, `quota_bytes`, `used_bytes` | Tracks account identity and enforces per-user storage quotas atomically on commits. |
| **`files`** | `file_id`, `owner_id`, `parent_id`, `name`, `is_folder`, `current_version`, `is_deleted` | Adjacency-list tree (`parent_id`) so renaming or moving a folder is an `O(1)` single-row update. |
| **`chunks`** | `chunk_hash` (SHA-256), `size_bytes`, `storage_key`, `ref_count`, `status` | Content-addressable physical blocks (`4 MB` avg) enabling global cross-user deduplication. |
| **`file_version_chunks`** | `file_id`, `version`, `chunk_index`, `chunk_hash` | Ordered manifest mapping each immutable file version to its sequence of physical chunks. |
| **`change_log`** | `cursor_id`, `owner_id`, `file_id`, `action`, `version` | Append-only log with a monotonic `cursor_id` enabling fast, ordered delta sync for clients. |
| **`shares`** | `share_id`, `file_id`, `shared_with_id`, `permission`, `link_token`, `expires_at` | Stores user-level ACLs (`READ`/`WRITE`) and tokenized shareable links. |

### Concrete Schema & Indexes
We use **PostgreSQL** sharded by `owner_id` (or a distributed SQL engine like CockroachDB/Spanner) so folder hierarchies, unique sibling constraints, and optimistic version increments run inside ACID transactions.

```sql
-- 1. Users
CREATE TABLE users (
    user_id       UUID PRIMARY KEY,
    email         VARCHAR(255) UNIQUE NOT NULL,
    quota_bytes   BIGINT NOT NULL DEFAULT 16106127360, -- 15 GB
    used_bytes    BIGINT NOT NULL DEFAULT 0,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 2. Files & Folders (Hierarchical Metadata + Optimistic Locking)
CREATE TABLE files (
    file_id         UUID PRIMARY KEY,
    owner_id        UUID NOT NULL REFERENCES users(user_id),
    parent_id       UUID REFERENCES files(file_id), -- NULL for root
    name            VARCHAR(255) NOT NULL,
    is_folder       BOOLEAN NOT NULL DEFAULT FALSE,
    size_bytes      BIGINT NOT NULL DEFAULT 0,
    current_version BIGINT NOT NULL DEFAULT 1,
    is_deleted      BOOLEAN NOT NULL DEFAULT FALSE,
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (owner_id, parent_id, name) -- Prevents duplicate names in same folder
);
CREATE INDEX idx_files_parent ON files(parent_id) WHERE is_deleted = FALSE;
CREATE INDEX idx_files_owner_updated ON files(owner_id, updated_at);

-- 3. Physical Chunks (Content-Addressable Block Store for Global Deduplication)
CREATE TABLE chunks (
    chunk_hash    CHAR(64) PRIMARY KEY, -- SHA-256 hex
    size_bytes    INT NOT NULL,
    storage_key   VARCHAR(512) NOT NULL, -- S3/Blob key
    ref_count     BIGINT NOT NULL DEFAULT 1,
    status        VARCHAR(16) NOT NULL CHECK (status IN ('PENDING', 'COMMITTED')),
    created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 4. File Version -> Ordered Chunk Mapping
CREATE TABLE file_version_chunks (
    file_id       UUID NOT NULL REFERENCES files(file_id),
    version       BIGINT NOT NULL,
    chunk_index   INT NOT NULL,
    chunk_hash    CHAR(64) NOT NULL REFERENCES chunks(chunk_hash),
    PRIMARY KEY (file_id, version, chunk_index)
);

-- 5. Sync Change Log (Cursor-Based Delta Sync)
CREATE TABLE change_log (
    cursor_id     BIGSERIAL PRIMARY KEY,
    owner_id      UUID NOT NULL,
    file_id       UUID NOT NULL,
    action        VARCHAR(16) NOT NULL CHECK (action IN ('CREATE', 'UPDATE', 'MOVE', 'DELETE')),
    version       BIGINT NOT NULL,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_changelog_owner_cursor ON change_log(owner_id, cursor_id);

-- 6. Shares / ACLs
CREATE TABLE shares (
    share_id         UUID PRIMARY KEY,
    file_id          UUID NOT NULL REFERENCES files(file_id),
    shared_with_id   UUID REFERENCES users(user_id), -- NULL if public link
    permission       VARCHAR(16) NOT NULL CHECK (permission IN ('READ', 'WRITE')),
    link_token       VARCHAR(64) UNIQUE,
    expires_at       TIMESTAMPTZ
);
CREATE INDEX idx_shares_user ON shares(shared_with_id);
```

> [!NOTE]
> At exabyte scale, the global `chunks` table is keyed by `chunk_hash` (SHA-256) rather than `owner_id`. To avoid cross-shard joins with user-sharded PostgreSQL, `chunks` is typically moved to a high-throughput distributed key-value store like DynamoDB or Cassandra partitioned by `chunk_hash`.

Now that the tables cleanly separate logical file trees from physical chunk blocks, our API endpoints can stay remarkably lightweight. Every endpoint below exchanges compact JSON manifests, chunk fingerprints, and temporary upload or download tickets rather than raw file bytes.

---

## 3. API / System Interface (~5 minutes)

Before writing any endpoint payload, notice how **Optimistic Concurrency Control (`base_version`)** protects collaborative folders without locking files for hours. Every time a client edits a file, it declares the version number it started from (`base_version`); if another device saved a newer version in the meantime, the server politely rejects the stale save instead of silently overwriting the winner's work.

> 💭 **Thinking Out Loud:**
> *"Next, I will define the API contract between our client sync daemon and backend services. Notice that none of these endpoints accept raw file bytes—the API only exchanges chunk hashes, manifests, and short-lived presigned URLs. I will also include `Idempotency-Key` headers on mutating endpoints so flaky client retries never create duplicate files or double-count quota."*

### Endpoint 1: Initialize Resumable Upload Session
Clients hash their local file chunks first and send the list of SHA-256 hashes. The server checks which chunks already exist globally and returns presigned `PUT` URLs only for missing chunks.

```http
POST /api/v1/files/upload-session
Authorization: Bearer <token>
Idempotency-Key: 9b1deb4d-3b7d-4bad-9bdd-2b0d7b3dcb6d

{
  "parent_id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
  "name": "architecture-v2.pdf",
  "size_bytes": 12582912,
  "base_version": 3,
  "chunk_hashes": [
    "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "8f434346648f6b96df89dda901c5176b10a6d83961dd3c1ac88b59b2dc327aa4",
    "2c26b46b68ffc68ff99b453c1d30413413422d706483bfa0f98a5e886266e7ae"
  ]
}

-> 200 OK
{
  "upload_id": "up_7c9e6679-7425-40de-944b-e07fc1f90ae7",
  "missing_chunks": [
    {
      "index": 1,
      "hash": "8f434346648f6b96df89dda901c5176b10a6d83961dd3c1ac88b59b2dc327aa4",
      "presigned_put_url": "https://s3.amazonaws.com/bucket/chunks/8f43...?X-Amz-Signature=..."
    }
  ]
}
```
- **Key Error Codes:** `409 Conflict` if `base_version` is stale (another device already committed a newer version); `413 Payload Too Large` if the file exceeds `50 GB` or the user's remaining quota; `429 Too Many Requests` on rate-limit breach.

### Endpoint 2: Complete Upload & Commit Metadata
After uploading missing chunks directly to S3, the client commits the new version atomically by presenting the chunk ETags returned by S3.

```http
POST /api/v1/files/upload-session/{upload_id}/complete
Authorization: Bearer <token>
Idempotency-Key: 109156be-c4fb-41ea-b1b4-efe1671c5836

{
  "parts": [
    {
      "index": 1,
      "hash": "8f434346648f6b96df89dda901c5176b10a6d83961dd3c1ac88b59b2dc327aa4",
      "etag": "\"d41d8cd98f00b204e9800998ecf8427e\""
    }
  ]
}

-> 200 OK
{
  "file_id": "a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d",
  "version": 4,
  "status": "COMMITTED"
}
```
- **Key Error Codes:** `400 Bad Request` if any chunk ETag is missing or fails integrity verification; `409 Conflict` if a concurrent edit won the race before commit.

### Endpoint 3: Resume Interrupted Upload Session
```http
GET /api/v1/files/upload-session/{upload_id}
Authorization: Bearer <token>

-> 200 OK
{
  "upload_id": "up_7c9e6679-7425-40de-944b-e07fc1f90ae7",
  "pending_chunks": [
    { "index": 1, "hash": "8f43...", "presigned_put_url": "https://s3.amazonaws.com/..." }
  ]
}
```
- **Key Error Codes:** `404 Not Found` if the upload session expired (e.g., older than 24 hours).

### Endpoint 4: Download File Manifest
```http
GET /api/v1/files/{file_id}/download
Authorization: Bearer <token>

-> 200 OK
{
  "version": 4,
  "chunks": [
    {
      "index": 0,
      "hash": "e3b0...",
      "size": 4194304,
      "signed_cdn_url": "https://cdn.example.com/chunks/e3b0...?Expires=..."
    }
  ]
}
```
- **Key Error Codes:** `403 Forbidden` if the user lacks `READ` permission; `404 Not Found` if deleted or missing.

### Endpoint 5: Cursor-Based Delta Sync
```http
GET /api/v1/sync/changes?cursor=984210&limit=100
Authorization: Bearer <token>

-> 200 OK
{
  "next_cursor": 984212,
  "has_more": false,
  "changes": [
    {
      "file_id": "a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d",
      "action": "UPDATE",
      "version": 4,
      "metadata": { "name": "architecture-v2.pdf", "parent_id": "f47ac10b-...", "size_bytes": 12582912 }
    }
  ]
}
```
- **Key Error Codes:** `410 Gone` if the client's `cursor` is older than our change log retention window, signaling the client to perform a full directory resync.

### Endpoint 6: Share File or Folder
```http
POST /api/v1/files/{file_id}/share
Authorization: Bearer <token>
Idempotency-Key: 3c7b2a10-8f4e-4d2c-9a1b-5e6f7a8b9c0d

{
  "shared_with_email": "teammate@company.com",
  "permission": "WRITE"
}

-> 201 Created
{
  "share_id": "sh_44a1b2c3-...",
  "permission": "WRITE"
}
```
- **Key Error Codes:** `403 Forbidden` if caller is not the owner or lacks sharing rights; `404 Not Found` if target file or user does not exist.

With the data model and API contracts locked down, we are ready to assemble the moving parts into a working system. Rather than jumping straight to an overwhelming enterprise diagram, we will evolve the design in three deliberate steps so every added component directly answers a real bottleneck.

---

## 4. High-Level Design & Data Flow (~15 minutes)

Each version below builds directly on the previous one. We start with a single-server baseline to see where naive blob proxying breaks, split out the data plane and chunking in Version 2 to cut wasted bandwidth and database scans, and finish with Version 3 to meet global latency, caching, and safe deletion targets.

> 💭 **Thinking Out Loud:**
> *"Let's build our architecture in three clear steps. First, a simple baseline to see why proxying blobs through web servers collapses immediately. Second, our scaled core that splits the Control Plane from the Data Plane, introduces client-side chunking and deduplication, and adds a cursor-based change log. Third, a production-grade design with real-time WebSocket wake-ups, CDN edge caching, sharded storage, and safe asynchronous garbage collection."*

### Version 1: Simple (Baseline MVP)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Client["💻 Client App"] --> LB["⚖️ Load Balancer"]
    LB --> API["⚙️ Monolith API"]
    API --> DB[("🗄️ Single Postgres")]
    API --> S3[("🪣 S3 Bucket")]

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style LB fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style API fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style DB fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style S3 fill:#fce4ec,stroke:#c2185b,color:#880e4f
```
#### Block Explanation
- **Client App:** Uploads and downloads entire files over standard HTTP multipart requests and polls the API periodically to check for updates.
- **Load Balancer:** Terminates TLS and distributes incoming HTTP traffic across stateless API instances.
- **Monolith API:** Handles authentication, writes file metadata to Postgres, and streams raw file bytes directly into or out of the S3 bucket.
- **Single Postgres & S3 Bucket:** Postgres stores user accounts, folder trees, and file pointers, while S3 stores raw unchunked file blobs.
- **Where It Breaks:** First, proxying multi-gigabyte uploads and downloads through the Monolith API saturates server memory, worker threads, and network NICs almost immediately. Second, editing a single byte in a `5 GB` file forces a full `5 GB` re-upload. Third, constant polling (`SELECT * FROM files WHERE updated_at > ?`) crushes the single Postgres instance under `35,000` peak QPS.

### Version 2: Better (Scaled Core)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Daemon["💻 Sync Daemon<br/>(Chunker + SQLite)"] -->|Metadata| LB["⚖️ Load Balancer"]
    Daemon -.->|"Direct Chunks (Presigned)"| S3[("🪣 S3 Block Store")]
    LB --> Meta["⚙️ Metadata Service"]
    LB --> Sync["🔄 Sync Service"]
    Meta --> DB[("🗄️ Postgres Metadata")]
    Sync --> DB
    Meta -.-> Kafka["📨 Kafka Events"]
    Sync -.-> Kafka

    style Daemon fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style LB fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style Meta fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Sync fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style DB fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style S3 fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style Kafka fill:#ede7f6,stroke:#4527a0,color:#311b92
```
#### Block Explanation
- **Sync Daemon (Chunker + Local SQLite):** Watches local filesystem events (`inotify` / `FSEvents` / `ReadDirectoryChangesW`), splits files into `4 MB` chunks, computes SHA-256 hashes, and tracks local sync cursors in SQLite.
- **Metadata Service & Presigned URLs:** Completely removes blob bytes from our servers by checking `chunks` for deduplication and issuing short-lived S3 presigned `PUT` URLs only for missing chunks (**Control Plane vs. Data Plane split**).
- **Sync Service & Kafka Events:** Appends every committed change to the `change_log` table with a monotonic `cursor_id` and publishes commit events to Kafka so clients can pull deltas instead of scanning the entire `files` table.

### Version 3: Enhanced (Production / Staff-Level)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 14}}}%%
flowchart LR
    Daemon["💻 Sync Daemon"] -->|"Control Plane"| API["⚙️ Metadata & Sync"]
    Daemon -.->|"Data Plane (Signed)"| CDN["🌐 CDN Edge"]
    CDN -.-> S3[("🪣 S3 + Glacier")]
    Daemon <-->|"WebSocket Ping"| Notif["🔔 Notification Gateway"]
    API --> Redis[("⚡ Redis ACL Cache")]
    API --> DB[("🗄️ Sharded DB & Chunk KV")]
    API -.-> Kafka["📨 Kafka"]
    Kafka -.-> Notif
    Kafka -.-> GC["🧹 GC & Tiering Workers"]
    GC -.-> S3

    style Daemon fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style CDN fill:#e0f7fa,stroke:#00838f,color:#006064
    style API fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Notif fill:#fff8e1,stroke:#f9a825,color:#f57f17
    style Redis fill:#ffebee,stroke:#c62828,color:#b71c1c
    style DB fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Kafka fill:#ede7f6,stroke:#4527a0,color:#311b92
    style GC fill:#eceff1,stroke:#455a64,color:#263238
    style S3 fill:#fce4ec,stroke:#c2185b,color:#880e4f
```
#### Block Explanation
- **Notification Gateway (WebSockets / Long-Polling):** Holds lightweight persistent connections for online devices and consumes Kafka commit events to push instant `SYNC_NEEDED` wake-up pings (`< 2s` sync latency) without pushing large payloads over sockets.
- **CDN with Signed URLs:** Sits in front of S3 to cache hot or broadly shared chunks at the edge, protecting S3 from hot-key throttling during viral company-wide downloads.
- **Sharded Postgres + Distributed Chunk KV + Redis Cache:** Shards metadata by `owner_id` for horizontal write scaling, isolates global `chunk_hash` lookups in a distributed KV store (DynamoDB/Cassandra), and caches hot folder trees and ACLs in Redis.
- **GC & Tiering Workers:** Asynchronously decrement `ref_count` on deleted versions, sweep orphaned S3 chunks after a safe grace period, and transition cold blocks to archival storage (Glacier/SMR).

| HLD Version | What Changed | Bottleneck Solved | Trade-Off Added |
| :--- | :--- | :--- | :--- |
| **V1: Simple** | Single API + Postgres + S3 | None (baseline MVP) | API NICs/memory saturate on large blobs; polling crushes DB |
| **V2: Better** | Control/Data plane split, chunking, dedup, `change_log` | Server blob proxying, wasted bandwidth on small edits, full-table sync scans | Higher client CPU for hashing; eventual consistency between S3 upload and DB commit |
| **V3: Enhanced** | WebSocket push gateway, CDN, sharded DB + Chunk KV, async GC | Sync latency (`< 2s`), hot-file S3 throttling, single-DB write limits, storage bloat | Stateful WebSocket fleet management; delayed deletion complexity (`ref_count` GC) |

### Step-by-Step Data Flow
1. **Write / Upload Flow:** When a user saves a modified file locally, the Sync Daemon detects the filesystem event, splits the file into chunks, and computes their SHA-256 hashes. It calls `POST /upload-session` with the hashes and its `base_version`. The Metadata Service checks the Chunk KV store for existing hashes and returns presigned S3 `PUT` URLs only for missing chunks. The daemon uploads those missing chunks directly to S3 in parallel, then calls `POST /upload-session/{id}/complete` with the S3 ETags. Inside a single ACID transaction, the Metadata Service verifies `base_version`, inserts the new `file_version_chunks` manifest, increments `current_version`, updates `used_bytes`, and appends an `UPDATE` record to `change_log` before emitting a commit event to Kafka.
2. **Read / Download Flow:** When a client requests a file, it calls `GET /files/{id}/download`. The Metadata Service verifies `READ` permissions (via Redis ACL cache or Postgres) and returns the ordered list of chunk hashes along with signed CDN URLs. The client fetches the chunks in parallel directly from the nearest CDN edge (falling back to S3 on cache miss), verifies each chunk's SHA-256 checksum, and reassembles the file locally.
3. **Real-Time Sync Flow:** When Kafka receives a commit event, the Notification Gateway pushes a tiny `SYNC_NEEDED` ping over WebSocket to all other online devices belonging to the owner or shared collaborators. Each woken device calls `GET /sync/changes?cursor={last_cursor}`, receives the ordered metadata deltas, downloads only the new or changed chunks, and updates its local SQLite cursor.

Seeing the happy path end to end gives us a solid blueprint, but interviews are won when we examine the sharp edges underneath it. Let us transition into three deep dives covering how files are sliced without wasted re-uploads, how offline devices stay in sync without losing edits, and how shared blocks are deleted safely.

---

## 5. Deep Dives (~15 minutes)

Each deep dive below follows the same habit you should use in a live interview: name the hidden failure mode, compare the simplest option against the production choice, and explain the exact mechanism in plain terms.

> 💭 **Thinking Out Loud:**
> *"Our Version 3 architecture covers the end-to-end flow, so now let's pressure-test the three hardest technical bottlenecks: how we slice files so small edits don't trigger huge uploads, how we sync offline edits without silent data loss, and how we delete deduplicated chunks safely without race conditions."*

### Deep Dive 1: Chunking Strategy (Fixed-Size vs. Content-Defined Chunking)
- **The Challenge:** If a user inserts a single paragraph at the start of a `2 GB` video project or binary archive, naive fixed-offset slicing (`4 MB` blocks) shifts every byte offset downstream. That invalidates every subsequent chunk hash—known as the **boundary-shift problem**—and forces the client to re-upload the entire `2 GB` file.
- **Options Considered:**

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Fixed-Size Chunking (4 MB offsets)** | Trivial to implement; predictable part sizes align cleanly with S3 Multipart Upload | **Boundary-shift problem:** inserting 1 byte at offset 0 invalidates all downstream chunks | ❌ Poor for edits |
| **Content-Defined Chunking (CDC / FastCDC)** | Edits only invalidate 1–2 local chunks; maximizes deduplication across versions and users | Higher client CPU to compute rolling hashes; variable chunk sizes | ✅ Chosen |

- **How It Works:** In plain English, **Content-Defined Chunking (CDC)** lets the file's own content decide where to place cut marks—just like slicing a loaf of bread at sesame seeds instead of using a ruler. The desktop Sync Daemon slides a fast rolling hash window (such as **Rabin fingerprinting** or **FastCDC**, which computes a lightweight checksum over a moving slice of bytes without re-hashing the whole block from scratch) across the file's byte stream. Whenever that rolling checksum matches a rare bitmask pattern (for example, `hash & mask == 0`), the daemon places a cut point, targeting an average chunk size of `4 MB` bounded by a `1 MB` minimum and `8 MB` maximum. If the user inserts bytes near the beginning of the file, only the first chunk's boundary moves; every downstream chunk snaps right back onto its original content landmark and skips re-uploading via deduplication.

### Deep Dive 2: Multi-Device Sync & Conflict Resolution
- **The Challenge:** Devices go offline on airplanes, edit the same document concurrently, and reconnect hours later. Pushing raw diffs over WebSockets fails when connections drop, while naive Last-Write-Wins (LWW) silently destroys one user's work.
- **Options Considered:**

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Pure Short Polling** | Stateless and simple to implement | Wastes massive DB QPS when idle or forces slow sync latency | ❌ Inefficient |
| **WebSocket Push + Cursor Pull (Hybrid)** | `< 2s` wake-up latency; dropped pings never lose state because pulls are cursor-ordered | Requires managing a stateful WebSocket gateway fleet | ✅ Chosen |

- **How It Works:** We decouple *notification* from *state transfer*. The WebSocket gateway only sends a tiny `{ "signal": "SYNC_NEEDED" }` ping; if a ping is missed during a network blip, the client catches up automatically on reconnect or periodic fallback poll by calling `GET /sync/changes?cursor=X`. For conflict resolution, we reject Last-Write-Wins in favor of **Optimistic Concurrency Control + Conflicted Copies**: every upload session includes `base_version`. If Device A and Device B both edit `v1` offline, Device A's commit increments the server to `v2`. When Device B tries to commit with `base_version = 1`, the Metadata Service rejects it with `409 Conflict`. Device B downloads `v2` and saves its own local edits as `Report (Device B's conflicted copy).docx`, guaranteeing zero silent data loss.

> [!NOTE]
> **Interview Talk-Track — Why Decoupling Pings from Pulls Wins:** Tell your interviewer explicitly: *"The WebSocket is just a doorbell, never the delivery truck."* Even if a laptop loses its Wi-Fi on an airplane and misses fifty `SYNC_NEEDED` doorbells, nothing is ever dropped—the moment it reconnects, it simply presents its saved `cursor_id` to `GET /sync/changes` and receives every single missed update in exact commit order.

### Deep Dive 3: Global Deduplication & Safe Garbage Collection
- **The Challenge:** Global deduplication saves petabytes of storage, but deleting a chunk the moment a user deletes a file is dangerous: another user might be referencing that exact `chunk_hash` in an in-flight upload, or the user might immediately click "Undo" in their Trash.
- **Options Considered:**

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Synchronous Delete on `DELETE`** | Immediate storage reclamation | Fatal race conditions with in-flight uploads; breaks version history and Trash | ❌ Unsafe |
| **Ref Counting + Delayed Mark-and-Sweep** | Eliminates upload/delete races; supports Trash/undo; safe batch S3 deletes | Temporary storage overhead during the grace period | ✅ Chosen |

- **How It Works:** Every `file_version_chunks` row increments the chunk's `ref_count` when committed. When a file or old version is permanently purged from Trash, an async worker decrements `ref_count`. Any chunk whose `ref_count` reaches `0` is transitioned to `PENDING_DELETE` with a `7–30 day` grace period rather than deleted immediately. This grace window guarantees that any concurrent upload referencing the same hash has plenty of time to commit and bump `ref_count` back to `1`. Only after the grace window expires without new references does the background reaper delete the physical object from S3.

---

## 6. Failure Modes & Graceful Degradation

Even a well-designed sync engine encounters dropped Wi-Fi, viral downloads, and crashing background workers in production. The table below maps the most likely real-world outages to the safety nets that keep user data intact and services responsive.

| Component Failure | Impact on Users | Mitigation / Fallback |
| :--- | :--- | :--- |
| **Partial Upload Failure (Mid-Transfer Crash)** | A `20 GB` upload drops at `40%` due to Wi-Fi loss. | `upload_id` persists per-chunk state (`PENDING` vs `COMMITTED`). On reconnect, the client calls `GET /upload-session/{upload_id}` and resumes only the remaining chunks. |
| **Thundering Herd / Hot Shared File** | A `500 MB` all-hands video shared with `100K` employees triggers massive concurrent downloads and sync storms. | Serve chunks via signed CDN URLs so edge caches absorb `99%` of S3 reads; apply jittered exponential backoff on WebSocket reconnects and `/sync/changes` pulls. |
| **Orphaned Chunks / `ref_count` Drift** | Client uploads chunks to S3 via presigned URLs but crashes before calling `/complete`, leaking S3 storage. | Configure S3 Lifecycle policies to auto-expire unreferenced staging uploads after `24–48 hours`, and run a periodic background auditor reconciling `chunks.ref_count` against `file_version_chunks`. |
| **Notification Gateway Outage** | Online devices stop receiving instant `< 2s` WebSocket wake-up pings. | Sync Daemons gracefully fall back to jittered HTTP polling (`every 30–60s`) against `GET /sync/changes?cursor=X`, preserving correctness at slightly higher latency. |

---

## 7. Common Follow-Up Curveballs ("What If?" Q&A)

Once the core architecture stands up under failure, interviewers often pivot to security, scale, or encryption edge cases. Use these crisp answers to close the interview strong without rambling.

1. **What if a malicious user hashes a chunk they don't own and tries to "deduplicate" (instant upload) to read another user's private file?**
   - *Answer:* This is a known hash-guessing / side-channel attack. To prevent it, never grant access to a deduplicated chunk based solely on a client-submitted SHA-256 hash—require a **Proof-of-Ownership (PoW) HMAC challenge**. In plain English, the server sends the client a random one-time number (a nonce) and asks the client to mix that nonce with the actual chunk bytes it claims to hold (`HMAC(chunk_bytes, nonce)`). Only a client that truly possesses the raw file bytes can compute the matching result before the server links the existing chunk to their account.
2. **What if a user renames a root folder containing `100,000` nested files? How do you avoid updating `100,000` rows?**
   - *Answer:* Because we store `parent_id` adjacency references rather than full materialized path strings (`/a/b/c/...`) on every child row, renaming or moving a folder is a single `O(1)` `UPDATE files SET name = ? WHERE file_id = ?` transaction. We emit one `MOVE` or `UPDATE` entry to `change_log`, and each client updates its local folder tree in place.
3. **What if the company requires end-to-end zero-knowledge encryption alongside global deduplication?**
   - *Answer:* Standard random per-user encryption keys break global deduplication because identical plaintext produces completely different ciphertext for different users. You must either scope deduplication strictly *per-user/per-organization* (losing cross-tenant savings) or use **Convergent Encryption**—where the encryption key is derived directly from the hash of the plaintext chunk itself. Because two users holding the exact same unencrypted chunk generate the exact same key and therefore the exact same encrypted output, the server can still deduplicate identical blocks without ever seeing the raw data (at the trade-off that an attacker who already owns a copy could confirm another user also holds it).

> [!TIP]
> **Senior Signals vs. Red Flags**
> - **✅ Senior Signal:** Immediately splits the **Control Plane** (metadata/sync) from the **Data Plane** (direct-to-S3 presigned URLs + CDN), explains why Content-Defined Chunking beats fixed-size chunking, uses a **hybrid push + cursor pull** sync model, and protects against data loss with **optimistic locking + conflicted copies** and **delayed GC**.
> - **❌ Red Flag:** Streaming multi-GB files through application servers or storing blobs in Postgres, using Last-Write-Wins (LWW) for offline edits, deleting S3 objects synchronously without checking `ref_count`, or storing full path strings that cause `O(N)` cascading updates on folder renames.
