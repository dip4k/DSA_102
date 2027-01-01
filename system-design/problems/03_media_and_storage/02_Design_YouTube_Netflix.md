# 🏗️ System Design Practice Worksheet: Design YouTube / Netflix

> **Category:** Media & Storage | **Difficulty:** Hard | **Timebox:** 45 Minutes
> **Primary Patterns:** Handling Large Blobs, Pre-signed URLs, Async Transcoding, CDN

---

## Mental Model in One Minute

Think of a large-scale video platform like a well-run grand hotel. The **control plane** is the concierge desk: it checks your reservation, remembers which page of your book you stopped on, and hands you a temporary room keycard (a pre-signed URL). The concierge never personally hauls your multi-gigabyte luggage up ten flights of stairs—you carry it straight to the freight elevator and storage vault yourself, which is the **data plane** (object storage and global caches).

Once a video is stored, playback works like flipping through a stack of pre-printed photo albums. Instead of shipping one giant poster that stalls on slow Wi-Fi, the platform pre-prints the same story in pocket size, standard size, and ultra-sharp HD. Your video player picks the next page from whichever album matches your current Wi-Fi speed, switching smoothly mid-sentence without freezing. And when a blockbuster premiere launches and 5,000 guests dial the front desk at the exact same second asking for the same opening scene, **Origin Shield request collapsing** acts like a single calm receptionist who checks the back office once and gives that same answer to everyone waiting on hold.

### Plain-English Term Decoder

Before we dive into scale targets and database schemas, here is a quick plain-English guide to the media terms you will see throughout this worksheet:

- **ABR (Adaptive Bitrate):** Instead of sending one fixed video quality to everyone, we encode several resolution and bitrate rungs (like 360p, 720p, 1080p, and 4K) so each player can step up or down automatically as its network speed fluctuates.
- **HLS (`.m3u8`) and MPEG-DASH (`.mpd`):** These are industry-standard streaming formats that chop a long video into tiny 4–6 second chunks and publish a tiny text playlist (a manifest) listing where the player can fetch each chunk in order.
- **TTFF (Time-to-First-Frame):** This is the gap between a viewer clicking play and seeing the very first video frame on screen, which is the single biggest driver of whether a platform feels snappy.
- **Zipf Hot Keys:** Real video traffic is wildly uneven—a tiny fraction of viral uploads and new releases absorb a massive share of all requests, creating hot spots that overwhelm naive databases and caches.
- **GOP / Keyframe Splitting:** A video stores occasional full reference images (keyframes) followed by small difference frames; a Group of Pictures (GOP) is one keyframe plus the frames that depend on it, so slicing at GOP boundaries lets many workers encode different chapters independently with clean cuts.
- **CENC / DRM:** Common Encryption (CENC) scrambles stored video chunks so stolen links are useless, while Digital Rights Management (DRM) license servers (such as Widevine, FairPlay, or PlayReady) hand out temporary decryption keys only to authorized players.
- **ISP-Embedded Open Connect Appliances (OCAs):** These are dedicated caching servers that platforms like Netflix place directly inside internet providers' local networks, letting viewers pull popular videos from a building down the street instead of crossing continents.

---

## 1. Requirements (~5 minutes)

Before drawing a single architecture box, I want to lock down the core user journeys so we spend our interview time on the hardest engineering problems: moving multi-gigabyte video blobs reliably and serving millions of concurrent streams with low startup latency. To keep the design clean, I will separate the control plane (metadata, auth, and upload orchestration) from the data plane (raw uploads, transcoding, and CDN segment delivery), and I will explicitly defer tangential features such as live streaming and machine-learning recommendation training.

> **Thinking Out Loud:** *"Before we sketch any components, I want to draw a hard line between the control plane and the data plane. My API servers should only handle lightweight metadata, auth, and upload orchestration—never multi-gigabyte video bytes. If we also explicitly defer live streaming and ML recommendation training up front, we can spend our 45 minutes solving the real bottlenecks: resumable uploads, parallel transcoding, and low-latency global delivery."*

### Functional Requirements
1. **Resumable Video Upload (Creator Path):** Creators can upload large raw video files (up to tens of gigabytes) using fault-tolerant, resumable multipart uploads and attach core metadata such as title, description, tags, and visibility (`PRIVATE`, `UNLISTED`, or `PUBLIC`).
2. **Asynchronous Video Transcoding:** Once a raw video finishes uploading, the system automatically transcodes it into an Adaptive Bitrate (ABR) ladder (such as 360p, 720p, 1080p, and 4K across codecs like H.264, VP9, and AV1) and packages it into HLS (`.m3u8`) and MPEG-DASH (`.mpd`) segments.
3. **Adaptive Video Playback & Resume (Viewer Path):** Viewers can stream videos globally with sub-second startup latency, automatic quality switching based on real-time network bandwidth, and cross-device playback resume via periodic watch-progress heartbeats.
4. **Basic Discovery & View Counting:** Users can search videos by title or tags, and the system tracks eventual-consistent view counts without slowing down playback.
- **Out of Scope:** We are intentionally excluding live video streaming (RTMP/WebRTC ingest), machine-learning recommendation model training, full nested comment trees, and dynamic server-side ad insertion so the design stays laser-focused on on-demand video delivery.

### Non-Functional Requirements

In a real 45-minute interview, non-functional numbers are not trivia—every row below forces a specific structural boundary. Read-heavy skew pushes us toward global edge caching, strict visibility checks keep upload state transitions strongly consistent, and sub-second startup targets rule out proxying video bytes through our own API tier.

| Requirement | Target / Expectation | Why It Matters for Design |
| :--- | :--- | :--- |
| **Scale** | `500M` DAU; `~2.5B` views/day (`~29K` avg / `100K+` peak playbacks/sec); `~50` avg / `150` peak uploads/sec; 100:1 to 1,000:1 read-to-write skew with heavy Zipf hot keys on viral drops. | Reads must be offloaded almost entirely (`> 95%`) to edge CDNs and origin shields; backend APIs cannot proxy video bytes. |
| **Consistency vs. Availability** | `99.99%` high availability (AP) for playback and uploads; strong consistency for upload state transitions (`PENDING_UPLOAD -> UPLOADED -> TRANSCODING -> READY`) and entitlement/visibility checks; eventual consistency for view counts, search indexing, and watch-progress sync. | Viewers should never be blocked from watching a video just because a view-counter DB shard is lagging, but private videos must never leak publicly. |
| **Latency** | Playback time-to-first-frame (TTFF) `< 500 ms`; metadata API (`GET /v1/videos/{id}/playback`) `p99 < 100 ms`; parallelized transcoding finishes a 60-minute 4K video in minutes rather than hours. | Edge caching + manifest prefetching keeps TTFF low, while keyframe-split DAG transcoding prevents multi-hour creator wait times. |
| **Durability** | `99.999999999%` (11 nines) for raw and transcoded media blobs in object storage. | Losing a creator's raw master or transcoded library is unacceptable; object storage handles multi-AZ replication natively. |

### Back-of-the-Envelope Estimation (Only What Drives Design)

Let us run only the quick math that actually changes which components we pick. Comparing raw video volume against relational metadata volume immediately reveals why databases and object stores have completely different jobs here.

- **Write QPS (Uploads & Heartbeats):** At YouTube scale, roughly `500 hours` of video are uploaded every minute (`720,000 hours/day`). Assuming an average video length of 10 minutes, that equals `~4.3M` uploads/day, or `~50` uploads/sec on average and `~150` uploads/sec at peak. Meanwhile, watch-progress heartbeats sent every 5–10 seconds by active viewers and view events generate millions of lightweight writes per second, requiring an asynchronous buffered ingestion pipeline rather than direct SQL updates.
- **Read QPS (Playback & Segments):** With `500M` DAU watching an average of 5 videos/day (`2.5B` views/day), the control plane handles `~29,000` playback initializations/sec on average and `100,000+` at peak. Because each active stream fetches a manifest plus a new 4–6 second video segment continuously, the data plane serves **millions of concurrent segment requests per second** globally.
- **Storage (5-Year Horizon):** Assuming an average raw 10-minute 1080p/4K upload is `~1 GB`, daily raw ingest is `~4.3 PB/day`. Storing the transcoded ABR ladder (multiple resolutions and codecs) adds `2x–3x` the raw size, totaling `~10–15 PB/day` of new media storage (`~4–5 EB/year`, or `~20–25 EB` over 5 years). By contrast, relational metadata at `~10 KB` per video record requires only `~43 GB/day` (`~15 TB/year`), which fits comfortably in sharded PostgreSQL.
- **Bandwidth:** At an average ABR streaming bitrate of `~5 Mbps`, millions of concurrent streams consume **multi-Tbps** of global egress, proving why over `95%` of traffic must terminate at Edge CDNs or ISP-embedded caches rather than our origin.

---

## 2. Core Entities (~4 minutes)

Now that the scale and latency targets are clear, let us separate our data model by access pattern. Relational metadata such as video lifecycle state, creator ownership, and rendition manifests need strong ACID transactions in PostgreSQL so state transitions stay trustworthy. High-frequency watch-progress heartbeats and viral view counts have the opposite profile—they are massive, append-heavy streams where a few seconds of lag is completely acceptable—so they belong in high-throughput key-value stores and Redis.

| Entity | Key Fields | Storage & Relationships |
| :--- | :--- | :--- |
| **`Video`** | `video_id`, `creator_id`, `title`, `visibility`, `status`, `raw_object_key`, `master_manifest_url`, `idempotency_key` | **PostgreSQL** (sharded by `video_id` or `creator_id` via Citus/Vitess). Tracks the authoritative upload and transcoding state machine. |
| **`VideoRendition`** | `rendition_id`, `video_id`, `resolution`, `codec`, `bitrate_kbps`, `playlist_key`, `status` | **PostgreSQL** (`1:N` child of `Video`). Tracks each ABR rung (`360p_h264`, `1080p_vp9`, `2160p_av1`) as parallel transcode jobs complete. |
| **`UploadSession`** | `upload_id`, `video_id`, `part_count`, `expires_at` | **PostgreSQL / Redis** + **Object Storage (S3/GCS)** multipart state. Maps client upload retries to S3 `UploadId` and part ETags. |
| **`WatchProgress`** | `user_id` (PK), `video_id` (SK), `position_seconds`, `updated_at`, `device_id` | **DynamoDB / Cassandra**. Absorbs high-frequency 5–10s heartbeat writes partitioned by `user_id` for instant cross-device resume. |
| **`VideoStats`** | `video_id`, `view_count` | **Redis** (`video:views:{video_id}`) buffered via Kafka/Flink and periodically flushed to **PostgreSQL/DynamoDB** to prevent hot-row lock contention. |

### Concrete Schema & Indexes

The schemas below show how we map those access patterns onto concrete indexes and partition keys. Notice the partial index on `videos (status, updated_at)`: it stays tiny in memory because it only tracks videos currently moving through upload or transcoding, rather than every finished video in the catalog.
```sql
-- PostgreSQL (Metadata & Transcode State — sharded by video_id at scale)
CREATE TABLE videos (
    video_id            UUID PRIMARY KEY,
    creator_id          UUID NOT NULL,
    title               VARCHAR(255) NOT NULL,
    description         TEXT,
    visibility          VARCHAR(20) NOT NULL DEFAULT 'PRIVATE', -- PRIVATE, UNLISTED, PUBLIC
    status              VARCHAR(20) NOT NULL DEFAULT 'PENDING_UPLOAD', -- PENDING_UPLOAD, UPLOADED, TRANSCODING, READY, FAILED
    duration_seconds    INT,
    raw_object_key      VARCHAR(512) NOT NULL,
    master_manifest_url VARCHAR(512),
    idempotency_key     VARCHAR(128) UNIQUE,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Fetch a creator's studio catalog ordered by newest first
CREATE INDEX idx_videos_creator_created ON videos (creator_id, created_at DESC);

-- Partial index for background sweepers monitoring stuck uploads or active transcodes
CREATE INDEX idx_videos_status_updated ON videos (status, updated_at)
    WHERE status IN ('UPLOADED', 'TRANSCODING');

CREATE TABLE video_renditions (
    rendition_id        UUID PRIMARY KEY,
    video_id            UUID NOT NULL REFERENCES videos(video_id) ON DELETE CASCADE,
    resolution          VARCHAR(16) NOT NULL, -- '360p', '720p', '1080p', '2160p'
    codec               VARCHAR(16) NOT NULL, -- 'h264', 'vp9', 'av1'
    bitrate_kbps        INT NOT NULL,
    playlist_key        VARCHAR(512) NOT NULL,
    status              VARCHAR(20) NOT NULL DEFAULT 'QUEUED', -- QUEUED, PROCESSING, READY, FAILED
    UNIQUE (video_id, resolution, codec)
);
```

```text
DynamoDB Table: watch_progress
- Partition Key (PK): user_id (String / UUID)
- Sort Key (SK):      video_id (String / UUID)
- Attributes:         position_seconds (Number), updated_at (Number - Epoch ms), device_id (String)
- Write Rule:         Conditional update or Last-Write-Wins where incoming updated_at > stored updated_at

Redis Counter Key: video:views:{video_id}
- Increment:          INCR / INCRBY batched from Kafka/Flink window
- Flush:              Periodic async upsert to video_stats(video_id PK, view_count BIGINT)
```

---

## 3. API / System Interface (~5 minutes)

Next, I will map our functional requirements to four clean REST endpoints. The most important design property to notice is what these APIs refuse to carry: none of them ever accept or stream raw video bytes. The upload endpoints only negotiate pre-signed S3 multipart URLs, and the playback endpoint only returns a signed CDN manifest URL alongside the viewer's resume offset.

### Endpoint 1: Initiate Multipart Upload
```http
POST /v1/videos/uploads
Authorization: Bearer <jwt>
Idempotency-Key: 9b1deb4d-3b7d-4bad-9bdd-2b0d7b3dcb6d
Content-Type: application/json

{
  "title": "Distributed Consensus Explained",
  "description": "Deep dive into Raft and Paxos.",
  "visibility": "PUBLIC",
  "file_size_bytes": 4294967296,
  "content_type": "video/mp4",
  "part_count": 40
}

-> 201 Created
{
  "video_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "upload_id": "s3-multipart-upload-id-xyz",
  "presigned_part_urls": [
    { "part_number": 1, "url": "https://raw-uploads.s3.amazonaws.com/...", "expires_at": "2026-12-22T18:00:00Z" }
  ]
}
```
- **Idempotency & Error Handling:** Replaying the same `Idempotency-Key` with an identical payload returns `200 OK` with the existing `video_id` and `upload_id`. Reusing the key with a different payload returns `409 Conflict`. Exceeding the platform file-size cap (e.g., 256 GB) returns `413 Payload Too Large`, and exceeding creator upload quotas returns `429 Too Many Requests`.

### Endpoint 2: Complete Multipart Upload
```http
POST /v1/videos/{video_id}/uploads/complete
Authorization: Bearer <jwt>
Idempotency-Key: 7c9e6679-7425-40de-944b-e07fc1f90ae7
Content-Type: application/json

{
  "upload_id": "s3-multipart-upload-id-xyz",
  "parts": [
    { "part_number": 1, "etag": "\"d41d8cd98f00b204e9800998ecf8427e\"" }
  ]
}

-> 202 Accepted
{
  "video_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "status": "TRANSCODING"
}
```
- **Error Handling:** Missing parts or mismatched ETags return `400 Bad Request` or `409 Conflict` so the client knows which part numbers to re-upload.

### Endpoint 3: Fetch Video Metadata & Playback Manifest
```http
GET /v1/videos/{video_id}/playback
Authorization: Bearer <jwt>

-> 200 OK
{
  "video_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "title": "Distributed Consensus Explained",
  "master_manifest_url": "https://cdn.example.com/videos/a1b2c3d4/master.m3u8?Signature=...&Expires=...",
  "resume_position_seconds": 842,
  "drm_license_url": "https://drm.example.com/v1/license"
}
```
- **Error Handling:** Returns `403 Forbidden` if the video is `PRIVATE` or geo-blocked for the user, `404 Not Found` if `video_id` does not exist, `422 Unprocessable Entity` (or `202` with current status) if the video is still `TRANSCODING`, and `429 Too Many Requests` if per-user/IP rate limits trigger.

### Endpoint 4: Sync Watch Progress (Heartbeat)
```http
PUT /v1/videos/{video_id}/progress
Authorization: Bearer <jwt>
Content-Type: application/json

{
  "position_seconds": 850,
  "client_timestamp_ms": 1734867300000
}

-> 204 No Content
```

---

## 4. High-Level Design & Data Flow (~15 minutes)

Instead of dropping a finished twenty-box diagram on the whiteboard all at once, we will evolve the architecture in three deliberate stages. We start with a naive single-server MVP to see the exact moments where network bandwidth and CPU transcoding collapse, then decouple the control plane from object storage and async DAG workers in Version 2, and finally introduce a global tiered CDN, Origin Shield, and buffered analytics pipeline in Version 3.

> [!TIP]
> **Say This Out Loud in 20 Seconds (V1 -> V2 -> V3 Evolution)**
> *"I'll start with a baseline single-API design just to surface the bottlenecks, then split the control plane from the data plane using pre-signed multipart uploads and an async keyframe-split DAG so uploads and transcoding never touch our API servers. Finally, I'll put a tiered CDN with Origin Shield in front of processed S3 and move heartbeats onto Kafka and Flink so viral traffic stays off PostgreSQL."*

### Version 1: Simple (Baseline MVP)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Client["📱 Client"] --> LB["⚖️ Load Balancer"]
    LB --> API["⚙️ Monolith API + FFmpeg"]
    API --> DB[("🗄️ Single PostgreSQL")]
    API --> S3[("🪣 Single S3 Bucket")]

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style API fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style DB fill:#ede7f6,stroke:#4527a0,color:#311b92
    style S3 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```
#### Block Explanation
- **Load Balancer & Monolith API + FFmpeg:** The Load Balancer terminates TLS and routes requests to a stateless Monolith API that handles authentication, metadata CRUD, raw multi-GB video uploads over HTTP, synchronous FFmpeg encoding on the same host, and video byte proxying back to viewers.
- **Single PostgreSQL & Single S3 Bucket:** Stores all video metadata in one relational database and all raw and encoded video files in a single object-storage bucket. While this satisfies the basic functional requirements for a tiny prototype, it breaks immediately under real load: routing multi-GB uploads and streams through API servers saturates worker threads, memory, and NIC bandwidth; synchronous 4K FFmpeg transcoding takes hours and causes HTTP timeouts or OOM crashes; and serving video bytes from origin collapses under viral read traffic.

### Version 2: Better (Scaled Core — Control/Data Plane Split + Async DAG)

In Version 1, our API servers drowned because they tried to act as both the hotel concierge and the freight elevator while running heavy FFmpeg jobs on the request thread. To eliminate both bottlenecks immediately, Version 2 moves raw video uploads directly to object storage through pre-signed multipart URLs and pushes transcoding off the request path onto an asynchronous queue and parallel worker fleet.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Client["📱 Client"] -->|"1. Control API"| API["⚙️ API Service"]
    API --> DB[("🗄️ Sharded Postgres")]
    Client <-->|"2. Pre-signed Multipart"| RawS3[("🪣 Raw S3")]
    RawS3 -->|"3. Event"| Queue["📨 Kafka / SQS"]
    Queue --> DAG["🎬 Transcode DAG Workers"]
    DAG --> ProcS3[("🪣 Processed S3")]

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style API fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style RawS3 fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style DAG fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style ProcS3 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```
#### Block Explanation
- **Pre-signed Multipart Upload to Raw S3:** Removes the API service from the heavy data plane so creators upload 10–100 MB chunks directly to Raw S3 in parallel, retrying only failed parts instead of restarting multi-GB transfers.
- **Kafka / SQS + Transcode DAG Workers:** Decouples upload completion from heavy compute by triggering a durable workflow orchestrator (such as Temporal or Step Functions) that splits videos at keyframe boundaries and fans out parallel encoding across stateless container or spot workers.
- **Raw vs. Processed Bucket Split:** Isolates untrusted creator uploads in Raw S3 from immutable, public-ready HLS and MPEG-DASH segments in Processed S3, while Sharded PostgreSQL tracks the authoritative state machine. Even with these improvements, global viewers still suffer high time-to-first-frame (TTFF) and buffering when pulling segments from a single-region S3 bucket, egress costs skyrocket, and viral drops trigger origin thundering herds.

### Version 3: Enhanced (Production / Staff-Level — Tiered CDN + Origin Shield + Async Analytics)

With uploads and transcoding cleanly decoupled, our next failure point shifts to the global read path and high-frequency viewer telemetry. Pulling every 4–6 second chunk from a single-region S3 bucket forces viewers across the world to wait on cross-ocean round trips and exposes S3 to viral cache stampedes, so Version 3 places a tiered CDN with Origin Shield in front of Processed S3 and buffers heartbeats and view counts through Kafka and Flink.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 14}}}%%
flowchart LR
    Client["📱 Viewer / Creator"] -->|"Playback Segments"| Edge["🌐 Edge CDN / OCA"]
    Edge -->|"Cache Miss"| Shield["🛡️ Origin Shield"]
    Shield --> ProcS3[("🪣 Processed S3")]
    Client -->|"Control & Steering"| API["⚙️ API + Steering"]
    API --> Redis[("⚡ Redis Cache")]
    API --> DB[("🗄️ Sharded Postgres")]
    Client -.->|"Heartbeats / Views"| Kafka["📨 Kafka -> Flink"]
    Kafka -.-> DDB[("🗄️ DynamoDB / Stats")]

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Edge fill:#e0f7fa,stroke:#00838f,color:#006064
    style Shield fill:#fff8e1,stroke:#f9a825,color:#f57f17
    style API fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Kafka fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
```
#### Block Explanation
- **Global Edge CDN / ISP OCAs + Origin Shield:** Edge Points of Presence (POPs) serve over `95%` of segment requests locally with sub-second TTFF. On a cache miss, **Origin Shield** (a regional mid-tier cache) performs **request collapsing**, ensuring Processed S3 only serves a cold segment once even if thousands of edge POPs request it simultaneously.
- **Playback Steering Service + Redis Metadata Cache:** Selects the lowest-latency, healthiest CDN or ISP-embedded Open Connect Appliance (OCA) endpoint for each viewer and caches hot video metadata in Redis (`p99 < 100 ms`).
- **Kafka + Flink -> DynamoDB / Stats:** Absorbs millions of 5–10 second watch-progress heartbeats and viral view-count increments asynchronously, preventing write amplification and hot-row lock contention on Sharded PostgreSQL.

| HLD Version | What Changed | Bottleneck Solved | Trade-Off Added |
| :--- | :--- | :--- | :--- |
| **V1: Simple** | Single API + FFmpeg + Single DB/S3 | None (baseline MVP) | API NIC/memory saturation, HTTP timeouts, origin meltdown |
| **V2: Better** | Pre-signed Multipart + Raw/Proc S3 + Async DAG Workers | Eliminates API upload proxy & multi-hour synchronous transcodes | Client multipart state management; high single-region S3 egress & TTFF |
| **V3: Enhanced** | Tiered CDN + Origin Shield + Steering + Kafka/Flink Analytics | Eliminates global TTFF lag, origin thundering herds, and DB write contention | Eventual consistency for views/search; multi-CDN steering & cache invalidation complexity |

### Step-by-Step Data Flow
1. **Upload & Transcode Flow (Write Path):** The creator calls `POST /v1/videos/uploads` with an `Idempotency-Key`. The API creates a `PENDING_UPLOAD` row in PostgreSQL, initializes an S3 multipart upload, and returns pre-signed part URLs. The client uploads 10–100 MB parts directly to Raw S3 in parallel, retrying only failed parts. Once done, the client calls `POST /v1/videos/{id}/uploads/complete`, which finalizes the S3 object, updates the DB status to `TRANSCODING`, and publishes a job to Kafka. The DAG orchestrator splits the video at keyframe boundaries, fans out parallel encoding tasks across worker containers, writes HLS/DASH segments to Processed S3, and marks the video `READY`.
2. **Playback & Engagement Flow (Read & Heartbeat Path):** When a viewer clicks play, the client calls `GET /v1/videos/{id}/playback`. The API checks Redis (falling back to PostgreSQL), verifies entitlement/visibility, reads the user's `resume_position_seconds` from DynamoDB, and returns a signed CDN `master_manifest_url` selected by the Steering Service. The player fetches `.m3u8`/`.mpd` manifests and video segments from the nearest Edge CDN (or Origin Shield on miss), dynamically switching bitrates via ABR. Every 5–10 seconds, the player emits `PUT /v1/videos/{id}/progress` and view events into Kafka, where Flink aggregates view deltas and updates DynamoDB/Redis asynchronously.

---

## 5. Deep Dives (~15 minutes)

Now that the end-to-end architecture holds together, let us zoom in on the three hardest technical bottlenecks where interviewers test depth: keeping multi-gigabyte uploads resilient on flaky networks, parallelizing transcoding so 4K videos finish in minutes instead of hours, and protecting our origin from viral cache stampedes.

### Deep Dive 1: Handling Multi-GB Uploads Reliably

Creators routinely upload 10–100 GB raw master files over consumer Wi-Fi or mobile connections that drop unpredictably. A single glitch at 95% progress cannot force a restart from zero, and our API tier cannot afford to tie up threads and double our bandwidth bill by proxying raw media bytes.

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Option A: Server-Proxied Upload** | Simple auth and validation on the API tier | Doubles bandwidth cost; ties up API worker threads for hours | ❌ Rejected |
| **Option B: Single Pre-signed PUT URL** | Offloads bytes directly to S3 | One network drop at 95% restarts the entire multi-GB upload | ❌ Rejected |
| **Option C: Pre-signed S3 Multipart + Checksums** | Parallel chunk uploads; retries only failed parts; zero API byte proxying | Slightly more complex client state (`upload_id`, ETags); needs orphan cleanup | ✅ Chosen |

To make uploads both fast and resilient, the client slices the raw file into 10–100 MB parts, computes a per-part MD5 or SHA-256 checksum, and uploads parts concurrently using short-lived pre-signed URLs. If one chunk fails, only that specific chunk is retried with exponential backoff. When every part finishes, S3's `CompleteMultipartUpload` stitches the parts together server-side with zero data movement, while an S3 Lifecycle Rule (`AbortIncompleteMultipartUpload` after 24–72 hours) automatically purges abandoned uploads so half-finished files do not bloat storage costs.

### Deep Dive 2: Parallel Transcoding Architecture (Keyframe-Split DAG)

Encoding a 60-minute 4K video sequentially into multiple codecs (`H.264`, `VP9`, `AV1`) and resolutions (`360p` to `4K`) on a single machine takes hours. Even worse, if a spot instance is reclaimed halfway through a sequential FFmpeg run, all that compute time disappears and the creator waits from scratch.

> [!TIP]
> **Say This Out Loud in 20 Seconds (Why Sync FFmpeg Fails & How Retries Stay Safe)**
> *"Synchronous single-worker FFmpeg fails because one 4K encode ties up compute for hours and loses everything on a crash. Instead, I split the raw file at keyframe/GOP boundaries and run a parallel DAG where each chunk writes to a deterministic, idempotent object key. If a spot instance gets preempted, only that 4-second chunk retries—safely overwriting its own key without corrupting neighbors or stalling the job."*

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Option A: Single-Worker Sequential FFmpeg** | Trivial to implement; no audio/video sync issues | Multi-hour latency; catastrophic blast radius on worker crash | ❌ Rejected |
| **Option B: Keyframe/GOP-Split DAG Pipeline** | Linear speedup across stateless workers; cheap spot-instance friendly; per-chunk retries | Requires clean GOP boundary alignment and a durable DAG orchestrator | ✅ Chosen |

Under the hood, a lightweight splitter inspects the raw video container header and identifies clean keyframe / Group-of-Pictures (GOP) boundaries. It slices the video into 2–10 second chunks and emits a DAG workflow (via Temporal or AWS Step Functions). Each chunk is encoded across all target ABR rungs in parallel on stateless container workers, writing deterministic output keys so retries never create duplicates. A final fan-in packager stitches the segments, generates the `.m3u8`/`.mpd` master manifest, and atomically flips `videos.status` to `READY`.

### Deep Dive 3: Global Playback Delivery & Viral Thundering Herd

During a viral drop or a major Netflix release, millions of viewers press play within the same few seconds. If thousands of Edge CDN POPs miss the cache simultaneously, they all rush Processed S3 at once—a classic thundering herd that triggers origin throttling and stalls playback for everyone.

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Option A: Single-Tier Edge CDN** | Simple configuration; caches popular segments at the edge | Cold-start thundering herd hits S3 from thousands of POPs at once | ❌ Rejected |
| **Option B: Tiered CDN + Origin Shield + ABR + Pre-Warming** | Collapses concurrent misses; smooth ABR playback; off-peak pre-positioning | Higher operational complexity (signed URLs, multi-CDN steering) | ✅ Chosen |

Our production delivery stack combines three layers of defense to keep playback smooth even during massive traffic spikes:

1. **Adaptive Bitrate (ABR):** The player measures download throughput on every 4–6 second segment and seamlessly steps up or down the quality ladder (`360p <-> 1080p <-> 4K`) without rebuffering.
2. **Origin Shield + Request Collapsing:** Edge POPs route misses to a regional Origin Shield tier. If 5,000 edge nodes request `segment_001.ts` simultaneously, Origin Shield collapses them into **one** fetch from S3 and fans the response back out.
3. **Proactive Pre-Warming:** For scheduled premieres (Netflix model), popular titles are pushed to ISP-embedded Open Connect Appliances (OCAs) during off-peak night hours before users wake up.

---

## 6. Failure Modes & Graceful Degradation

Even a well-designed media pipeline will encounter corrupt uploads, reclaimed cloud workers, and regional network outages. The table below outlines how each component degrades gracefully without bringing down playback for healthy videos.

| Component Failure | Impact on Users | Mitigation / Fallback |
| :--- | :--- | :--- |
| **Poison-Pill Video / Transcode Worker Crash** | Malformed codec headers crash FFmpeg workers in an infinite retry loop, stalling the queue. | Cap retries (`max_attempts = 3`) with exponential backoff, use idempotent chunk keys, route failures to a Dead-Letter Queue (DLQ), and mark `videos.status = FAILED` with an actionable error. |
| **Orphaned Multipart Uploads** | Clients abandon uploads mid-way, leaving terabytes of unmerged parts bloating Raw S3 storage. | Enforce an S3 Lifecycle Policy (`AbortIncompleteMultipartUpload` after 24–72 hours) paired with a background sweeper reconciling stale `PENDING_UPLOAD` rows. |
| **CDN Edge Cluster Failure / Cache Stampede** | Regional viewers experience buffering or playback errors during a POP outage or viral premiere. | Origin Shield request collapsing protects S3; the Steering Service returns a prioritized list of fallback CDN/OCA URLs so the player fails over mid-stream seamlessly. |
| **Redis Metadata Cache / Analytics Pipeline Down** | Metadata latency rises or view counts/watch-progress stop updating temporarily. | Playback API falls back to read-replicas of PostgreSQL with circuit breakers; Kafka buffers view/heartbeat events on disk (up to 7 days retention) until Flink/DynamoDB recovers. |

---

## 7. Common Follow-Up Curveballs ("What If?" Q&A)

Once your core architecture is on the board, interviewers typically probe edge cases around trust and safety, piracy prevention, and extreme hot-key spikes. Here is how to handle the three most common follow-up curveballs concisely.

1. **What if a creator uploads copyrighted content or abusive/prohibited media?**
   - *Answer:* We inject parallel **Content ID (audio/visual perceptual hashing)** and ML moderation stages directly into the transcoding DAG *before* the fan-in step transitions `visibility` to `PUBLIC` / `READY`. This guarantees policy-violating content is quarantined or demonetized before a single viewer can stream it.
2. **What if a user copies a CDN video URL and shares it publicly to bypass paywalls or private permissions?**
   - *Answer:* Playback URLs use short-lived **signed CDN URLs or signed cookies** scoped to the user's session, IP, and path prefix. For premium/Netflix-style content, segments are also encrypted (CENC), requiring the player to fetch a decryption key from an authorized **DRM License Server** (Widevine, FairPlay, or PlayReady) before playback starts.
3. **What if a video goes viral with 10 million views in 10 minutes—won't view-count updates kill PostgreSQL?**
   - *Answer:* Never execute synchronous `UPDATE videos SET view_count = view_count + 1` on the read path. Instead, emit view events to **Kafka**, aggregate them in tumbling windows using **Flink** (or batch them via Redis `INCR`), and flush delta increments to the database every few seconds, turning millions of row-locking writes into a handful of batch updates.

> [!TIP]
> **Senior Signals vs. Red Flags**
> - **✅ Senior Signal:** Immediately separates the **Control Plane** (API/Metadata DB) from the **Data Plane** (Pre-signed Multipart S3 + Tiered CDN), explains **keyframe/GOP-split DAG transcoding** and **ABR**, and protects the origin with **Origin Shield request collapsing** and **async view/heartbeat aggregation**.
> - **❌ Red Flag:** Routing multi-GB video uploads or streams through backend API servers, storing video blobs in PostgreSQL, treating transcoding as a synchronous HTTP request, or ignoring multipart orphan cleanup and viral cache stampedes.
