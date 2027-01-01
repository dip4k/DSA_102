# 📊 HLD Supplementary: Back-of-the-Envelope Estimation Guide

Back-of-the-envelope estimation is not about producing exact calculator math—it is about proving to your interviewer that you can size a system quickly, spot the real bottleneck early, and justify architectural choices with order-of-magnitude numbers.

## Table of Contents
1. Key Numbers to Memorize
2. Estimation Formulas
3. Real-World Estimation Examples
4. QPS Calculation Patterns
5. Storage Calculation Patterns
6. Bandwidth Calculation Patterns
7. Server Count Estimation
8. Quick Reference Tables
9. Common Mistakes
10. Estimation Cheat Sheet

---

## 1️⃣ Key Numbers to Memorize

Memorizing a small set of powers of ten, storage units, and hardware latencies lets you calculate capacity in seconds without losing your train of thought during a live interview.

### Time and Latency Units

One day has `86,400` seconds, which you can round to `100,000` (`10^5`) seconds for quick mental division.

| Unit | Value in Seconds | Common Mental Shortcut |
|---|---|---|
| `1 ns` (nanosecond) | `10^-9 s` | CPU register / L1–L3 cache scale |
| `1 µs` (microsecond) | `10^-6 s` (`1,000 ns`) | Fast SSD read scale |
| `1 ms` (millisecond) | `10^-3 s` (`1,000 µs`) | In-DC network & Redis scale |
| `1 second` | `1,000 ms` | Request/response SLA scale |
| `1 minute` | `60 seconds` | Heartbeat / polling interval scale |
| `1 hour` | `3,600 seconds` | Session / log rotation scale |
| `1 day` | `86,400 seconds` | Round to `10^5` for quick QPS math |
| `1 year` | `31,536,000 seconds` (`≈ 3.15 × 10^7 s`) | Round to `3 × 10^7` or `365 days` |

### Storage Units (Decimal SI)

In system design interviews, use decimal powers of `1,000` (`10^3`) rather than binary powers of `1,024`. The `2.4%` difference does not change architectural decisions, and decimal math is far less error-prone under time pressure.

| Unit | Exact Decimal Size | Equivalent |
|---|---|---|
| `1 KB` (kilobyte) | `10^3` bytes | `1,000` bytes |
| `1 MB` (megabyte) | `10^6` bytes | `1,000 KB` |
| `1 GB` (gigabyte) | `10^9` bytes | `1,000 MB` |
| `1 TB` (terabyte) | `10^12` bytes | `1,000 GB` |
| `1 PB` (petabyte) | `10^15` bytes | `1,000 TB` |
| `1 EB` (exabyte) | `10^18` bytes | `1,000 PB` |

### Typical Component Latencies

Knowing the orders of magnitude between memory, disk, and network immediately explains why caching, batching, and CDNs exist.

| Operation | Typical Latency | Architectural Takeaway |
|---|---|---|
| L1 / L2 / L3 CPU cache hit | `1 ns` / `4 ns` / `10 ns` | Negligible for distributed systems |
| Main memory access (RAM) | `≈ 100 ns` | Why in-memory structures are fast |
| SSD random read | `10–100 µs` (`0.01–0.1 ms`) | Fast local storage; still slower than RAM |
| HDD random read | `≈ 10 ms` | Avoid random seeks; use sequential writes |
| In-datacenter network roundtrip | `0.5–1 ms` | Redis / microservice RPC baseline |
| Cross-continent network roundtrip (US) | `≈ 50 ms` | Physics limit; requires regional replicas |
| Global network roundtrip | `100–150 ms` | Requires edge CDNs and multi-region deploys |
| Indexed database query | `1–10 ms` | Healthy OLTP target |
| Full table scan | `100+ ms` | Danger zone under high QPS |

### User and Traffic Patterns

Two baseline formulas anchor almost every traffic estimation:

- **Average QPS:** `DAU × avg_requests_per_user / 86,400`.
- **Peak QPS:** Multiply average QPS by `3–5x` to account for morning/evening commute spikes, weekend shifts, or viral events.
- **Concurrent Users:** `DAU × percentage_online × (avg_session_length_minutes / 60)`. For example, with `500M DAU`, if `1%` are online in a given hour with `30-minute` sessions, you have `500M × 0.01 × 0.5 = 2.5M` concurrent users.

---

## 2️⃣ Estimation Formulas

Before jumping into individual formulas, keep the end-to-end dependency flow in mind: user traffic drives QPS, which in turn determines bandwidth and server capacity, while daily creation volume and retention drive storage.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    DAU["👥 DAU & Actions"] --> QPS["⚡ Avg & Peak QPS"]
    QPS --> BW["🌐 Bandwidth (QPS x Size)"]
    QPS --> SRV["🖥️ Server Count (QPS / Cap)"]
    DAU --> STR["💾 Storage (Daily x Days x 3)"]
    BW --> ARCH{"⚖️ Bottleneck?"}
    SRV --> ARCH
    STR --> ARCH

    style DAU fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style QPS fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style BW fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style SRV fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style STR fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style ARCH fill:#fce4ec,stroke:#c2185b,color:#880e4f
```

### QPS (Queries Per Second) Estimation

You can derive QPS from either daily active usage or concurrent active sessions, depending on what numbers the interviewer gives you.

**Method 1: From Daily Usage**
- `QPS_average = (DAU × Requests_Per_User) / 86,400`
- `QPS_peak = QPS_average × Peak_Multiplier` (typically `3–5x`)

For example, if a system has `500M DAU` and each user makes `10` requests per day, average QPS is `(500M × 10) / 86,400 ≈ 57,870 QPS` (or `50,000 QPS` if you round `86,400` to `100,000`). Applying a `4x` peak multiplier gives roughly `231,500 QPS` at peak.

**Method 2: From Concurrent Users**
- `QPS = Concurrent_Users × Requests_Per_User_Per_Second`

If `2.5M` users are online simultaneously and each triggers `0.1` requests per second (one request every `10` seconds), your system sees `2.5M × 0.1 = 250,000 QPS`.

> **Thinking Out Loud (Interview Narration):**
> "We have 500M DAU averaging 10 requests a day, which is 5 billion requests per day. Dividing by ~100,000 seconds in a day gives roughly 50,000 QPS on average—or ~58k if we divide by 86,400. With a 4x evening peak, we should design our stateless tier for around 230k QPS."

### Storage Estimation

Storage grows linearly with daily data creation and retention period, then scales by your replication factor for durability:

- `Total_Storage = Daily_New_Data × Days_Retained × Replication_Factor`

**Example 1: Social Media Posts**
Suppose `1M` users each publish `1` post per day, and each post averages `1 KB`. Daily new data is `1M × 1 KB = 1 GB/day`. Over a `5-year` retention window (`1,825` days), raw storage is `1 GB × 1,825 ≈ 1.8 TB`. Adding standard `3x` replication for durability brings the total to roughly `5.4 TB`—easily handled by a single sharded database or modest cluster.

**Example 2: Video Streaming (YouTube-like)**
Suppose creators upload `100M` videos per year, and each raw/transcoded video package averages `1 GB`. Yearly storage is `100M × 1 GB = 10^8 × 10^9 bytes = 10^17 bytes = 100 PB` (`0.1 EB`) per year. Because `100 PB/year` is massive, you immediately know you need:
- **Tiered storage:** Keep recent, popular videos in hot object storage (S3 Standard) and move rarely watched videos to cold archival tiers (S3 Glacier).
- **Multi-bitrate transcoding & compression:** Encode with modern codecs (VP9/AV1) and only store higher-resolution variants for videos that cross a view threshold.

### Bandwidth Estimation

Bandwidth tells you whether your network cards, load balancers, or backbone links will saturate before your CPUs do:

- `Bandwidth (Bytes/sec) = QPS × Avg_Response_Size`
- `Bandwidth (bps) = Bandwidth (Bytes/sec) × 8`

For example, consider a read-heavy social feed serving `100k QPS` where each feed response averages `1 MB` (containing text and embedded thumbnails). Required egress bandwidth is `100k × 1 MB = 100 GB/s`, which equals `800 Gbps`. A single server NIC (`10–25 Gbps`) cannot handle `800 Gbps`, so this number immediately justifies distributing traffic across many servers, serving media via an edge CDN, enabling gzip/Brotli compression on JSON payloads, and paginating feeds to return `10` posts instead of `100`.

Always separate **uplink** (client -> server, usually small IDs or text) from **downlink** (server -> client, usually much larger media and feed payloads).

### Server Count Estimation

To estimate how many stateless application servers you need, divide peak QPS by what a single instance can safely serve:

- `Server_Count = Peak_QPS / Throughput_Per_Server`

As a baseline, a single stateless server typically handles `5,000–10,000 QPS` for simple cached reads, `5,000 QPS` for standard writes, and `1,000 QPS` for complex uncached queries. If your peak read load is `100,000 QPS` of simple requests at `10,000 QPS` per server, you need `10` servers for raw capacity. Multiply by `2x` for failover redundancy (`20` servers), and if deployed active-active across `3` regions, provision `60` servers total.

---

## 3️⃣ Real-World Estimation Examples

### Example 1: Twitter Clone

**Given Requirements:**
- `500M` total registered users, with `10%` active daily (`50M DAU`)
- `100M` new tweets per day (`≈ 2` tweets per DAU per day)
- Read-to-write ratio of `100:1` (users read far more feeds than they post)
- Average user session of `30` minutes

**Step-by-Step Estimation:**

| Dimension | Calculation | Result |
|---|---|---|
| **Concurrent Users** | `50M DAU × 1%` online at peak | `500k` concurrent users |
| **Read QPS** | `500k concurrent × 0.1 req/sec` | `50k QPS` (read) |
| **Write QPS** | `50k QPS / 100` (or `100M / 86,400 ≈ 1.15k` avg) | `500–1,150 QPS` (write) |
| **User Profile Storage** | `500M registered users × 100 bytes` | `50 GB` |
| **Daily Tweet Storage** | `100M tweets/day × 1 KB/tweet` | `100 GB/day` |
| **5-Year Tweet Storage** | `100 GB × 1,825 days × 3` (replication) | `≈ 548 TB` (`~550 TB`) |
| **Downlink Bandwidth** | `50k QPS × 500 KB/response` | `25 GB/s` (`200 Gbps`) |
| **Uplink Bandwidth** | `500 QPS × 100 KB/request` | `50 MB/s` (`400 Mbps`) |
| **Read App Servers** | `(50k / 10k per server) × 2` (failover) × `3` regions | `30` read servers |
| **Hot Tweet Cache (Redis)** | 80/20 rule: `20% × 100 GB/day = 20 GB/day` × `30` hot days | `600 GB` (provision `~1 TB` cluster) |

> **Thinking Out Loud (Interview Narration):**
> "With 500M registered users and 50M DAU, our read QPS sits around 50k while writes are only ~500–1,150 QPS. Storage is ~100 GB/day, or ~550 TB over 5 years with 3x replication. Using the 80/20 rule, 20% of daily tweets—about 20 GB/day—drive 80% of reads. Keeping the last 30 days of hot tweets in memory takes 600 GB, so a 1 TB Redis cluster will absorb ~80% of our read traffic and protect the database."

---

### Example 2: Uber (Ride Sharing)

**Given Requirements:**
- `1M` trips per day
- `500k` active drivers online concurrently
- Real-time driver location updates every `30` seconds (`2` updates/minute)
- Peak multiplier of `5x` during rush hour and surge events

**Step-by-Step Estimation:**

| Dimension | Calculation | Result |
|---|---|---|
| **Trip Creation QPS** | `1M trips / 86,400` (`≈ 12 QPS` avg) × `5` peak | `12 QPS` avg, `60 QPS` peak |
| **Location Update QPS** | `500k drivers × 2 updates/min / 60 sec` | `≈ 16.7k QPS` avg |
| **Peak Location QPS** | `16.7k QPS × 5` peak multiplier | `≈ 83.3k QPS` peak |
| **Driver Profile Storage** | `500k drivers × 500 bytes` | `250 MB` |
| **Trip History Storage** | `1M trips/day × 1 KB × 1,825 days × 3` (replication) | `≈ 5.5 TB` over 5 years |
| **Location Bandwidth** | `83.3k QPS × 100 bytes/ping` | `≈ 8.33 MB/s` (`~67 Mbps`) |
| **Trip Bandwidth** | `60 QPS × 1 KB/request` | `60 KB/s` (negligible) |
| **Location Servers** | `83.3k / 10k per server` (`≈ 9`) × `2` redundancy | `18–20` location servers |
| **Trip Servers** | `60 / 1k per server` (`1` server) × `2` redundancy | `2` trip servers |

Notice the key architectural insight here: trip creation is tiny (`60 QPS` peak), whereas driver location ingestion is massive (`83.3k QPS` peak). You should immediately decouple the high-throughput location pipeline (using in-memory geospatial indexes like Redis GEO or S2 cells) from the transactional trip database.

---

### Example 3: Netflix (Video Streaming)

**Given Requirements:**
- `200M` total subscribers
- `30%` of subscribers are daily active viewers (`60M` DAU)
- `20%` of daily viewers watch concurrently during prime time (`7–11 PM`), giving `12M` peak concurrent viewers
- Average streaming bitrate of `5 Mbps` (HD quality)

**Step-by-Step Estimation:**

| Dimension | Calculation | Result |
|---|---|---|
| **Peak Concurrent Viewers** | `200M × 30% = 60M` daily viewers; `60M × 20%` at peak | `12M` concurrent viewers |
| **Total Egress Bandwidth** | `12M viewers × 5 Mbps = 60,000,000 Mbps` | `60 Tbps` (`7.5 TB/s`) |
| **Origin / Backbone Load** | CDN edge caches offload `90%`; `10%` hits backbone | `6 Tbps` (`750 GB/s`) |
| **Catalog Raw Storage** | `5,000` titles × `2 GB` average (multi-bitrate) | `10 TB` raw catalog |
| **CDN Edge Storage** | `10 TB` replicated across `~100` major POPs | `1 PB` distributed |
| **CDN Edge Nodes** | `12M` viewers / `30k` concurrent streams per edge node | `≈ 400` edge nodes globally |

> **Thinking Out Loud (Interview Narration):**
> "12 million concurrent viewers at 5 Mbps each equals 60 Terabits per second—or 7.5 TB/sec. No centralized origin can serve 7.5 TB/sec over the public backbone, which is why Netflix places Open Connect CDN appliances inside ISP data centers. Offloading 90% of traffic to the edge drops backbone demand to 750 GB/sec, and the entire 10 TB catalog easily fits on edge SSDs."

---

## 4️⃣ QPS Calculation Patterns

### Pattern 1: Peak vs. Average Multipliers

Traffic is never flat across 24 hours. Always clarify whether your interviewer wants average or peak sizing, and apply an appropriate multiplier:

| Traffic Window | Typical Multiplier Over Average | Design Implication |
|---|---|---|
| Morning commute (`8 AM`) | `1.5x` | Normal autoscaling handles this |
| Evening prime time (`8 PM`) | `3–5x` | Baseline target for peak capacity |
| Weekend shift | `1.2x` weekday | Adjust for consumer vs. B2B apps |
| Major holiday | `2–10x` | Pre-warm caches and scale pools |
| Viral launch / breaking news | `10–100x` | Requires rate limiting, queues, and CDN shielding |

For instance, if your average load is `10k QPS`, your evening peak is `50k QPS` (`5x`), while a viral moment could spike to `500k QPS` (`50x`).

### Pattern 2: Read-to-Write Ratio

Knowing the read-to-write ratio tells you where to invest your architecture complexity early in the interview:

| Workload Type | Typical Read:Write Ratio | Primary Optimization Strategy |
|---|---|---|
| Social feed / Timeline | `100:1` | Read replicas, Redis caching, fan-out-on-write |
| Banking / Ledger | `100:1` | Read replicas for balances; strict ACID on writes |
| Chat / Messaging | `10:1` | Append-only partitioned logs, WebSocket fan-out |
| Collaborative editing | `5:1` | Event queues, CRDTs/OT, write sharding |

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Q["📊 Traffic Profile"] --> R{"⚖️ Read:Write Ratio?"}
    R -->|"Read-Heavy (e.g. 100:1)"| RH["🚀 Cache & Read Replicas"]
    R -->|"Write-Heavy (e.g. 5:1)"| WH["📥 Queues & DB Sharding"]
    R -->|"Media / Large Payload"| CDN["🌍 Edge CDN & Compression"]

    style Q fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style R fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style RH fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style WH fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style CDN fill:#e0f7fa,stroke:#00838f,color:#006064
```

---

## 5️⃣ Storage Calculation Patterns

### Standard Object Size Benchmarks

When an interviewer asks you to size storage without giving exact record sizes, state these standard assumptions out loud:

- **User profile:** `500 bytes – 2 KB`
- **Social media post:** `1–5 KB` (text + metadata)
- **Chat message:** `100 bytes – 1 KB`
- **Compressed image:** `100 KB – 5 MB`
- **HD video:** `1–5 GB` per hour
- **Database index entry:** `50–200 bytes`

### Growth and Retention Patterns

- **Linear growth:** Adding `1M` new users per month at `500 bytes` per profile adds `500 MB/month` (`6 GB/year`)—trivial for modern databases.
- **Viral / exponential growth:** User-generated media can spike `10–100x` during viral events, so always leave headroom or use elastic object storage (S3/Blob Storage).
- **Retention & TTL policies:** Active hot data belongs on NVMe/SSD databases, while compliance logs or old messages should be archived to cold object storage (S3 Glacier) or purged via TTL.

---

## 6️⃣ Bandwidth Calculation Patterns

### Typical Payload Sizes

| Payload Type | Typical Size | Notes |
|---|---|---|
| HTML page | `10–100 KB` | Compressed with gzip/Brotli |
| JSON API response | `1–10 KB` | Keep payloads lean; paginate lists |
| Image thumbnail | `50–200 KB` | Serve via CDN with WebP/AVIF |
| Full-resolution image | `500 KB – 5 MB` | Lazy-load below the fold |
| Video stream (480p / 720p / 1080p) | `1–2 Mbps` / `3–5 Mbps` / `5–8 Mbps` | Adaptive bitrate (HLS/DASH) |

### Network Link Capacities (Bits vs. Bytes)

Remember to divide bits per second by `8` to get bytes per second:

| Link Speed | Maximum Throughput (Bytes/sec) |
|---|---|
| `1 Mbps` | `125 KB/s` |
| `10 Mbps` | `1.25 MB/s` |
| `100 Mbps` | `12.5 MB/s` |
| `1 Gbps` | `125 MB/s` |
| `10 Gbps` | `1.25 GB/s` |
| `100 Gbps` | `12.5 GB/s` |
| `1 Tbps` | `125 GB/s` |

---

## 7️⃣ Server Count Estimation

### Per-Node Throughput Baselines

| Node Type | Simple Operation | Complex Operation | Notes |
|---|---|---|---|
| Stateless API Server | `5,000–10,000 QPS` | `1,000–2,000 QPS` | CPU/I/O bound; scale horizontally |
| Cache Server (Redis) | `100,000 QPS` | `10,000–50,000 QPS` | Single-threaded event loop; shard by key |
| Database Server (OLTP) | `1,000–5,000 QPS` (read) | `500–2,000 QPS` (write) | Connection/disk bound; use replicas & sharding |
| Message Broker (Kafka) | `100,000+ msgs/sec` | `50,000+ msgs/sec` | Sequential disk I/O; scale by partitions |

### Redundancy Multipliers

Never size a production system for `1x` capacity. Apply standard availability multipliers:

- **Development / Staging:** `1x` (single instance is fine)
- **Production Standard:** `2x` (active-active or primary + hot standby)
- **High Availability (HA):** `3x` (survives one node failure plus maintenance)
- **Multi-Region Active-Active:** `3x` per region (isolates regional outages)

---

## 8️⃣ Quick Reference Tables

### QPS Capacity by Component

| Component | Simple Operation | Complex Operation | Scaling Strategy |
|---|---|---|---|
| Web / API Server | `5–10k QPS` | `1–2k QPS` | Horizontal (Load Balancer) |
| Database | `1–5k QPS` | `100–500 QPS` | Vertical + Read Replicas + Sharding |
| Cache (Redis) | `100k QPS` | `10–50k QPS` | Horizontal (Consistent Hashing) |
| Message Queue | `100k+ msgs/sec` | `50k+ msgs/sec` | Horizontal (Topic Partitioning) |

### Storage Growth Over Time

| Time Period | At `1 KB/sec` | At `1 MB/sec` | At `1 GB/sec` |
|---|---|---|---|
| `1 Day` | `86.4 MB` | `86.4 GB` | `86.4 TB` |
| `1 Month` (`30` days) | `2.6 GB` | `2.6 TB` | `2.6 PB` |
| `1 Year` (`365` days) | `31.5 GB` | `31.5 TB` | `31.5 PB` |

### Sample P99 Latency Budget (`1,000 ms` SLA)

| Component | Allocated Budget | Remaining Budget | Notes |
|---|---|---|---|
| **Total P99 SLA** | `1,000 ms` | `—` | End-to-end client-perceived target |
| API Gateway & Auth | `100 ms` | `900 ms` | TLS termination, JWT validation, routing |
| Cache Lookup (Redis hit) | `5 ms` | `895 ms` | Typical in-DC P99 is `1–5 ms` |
| Database Query | `200 ms` | `695 ms` | Indexed query + connection pool wait |
| Internal Network Hops | `100 ms` | `595 ms` | Cross-AZ microservice RPCs |
| Business Logic / Serialization | `100 ms` | `495 ms` | JSON/Protobuf marshaling & sorting |
| **Safety Buffer** | **`495 ms`** | `—` | Absorbs GC pauses & tail jitter |

---

## 9️⃣ Common Mistakes

Avoid these classic traps that trip up candidates during live whiteboarding:

- **Forgetting redundancy:** Sizing for `1x` capacity leaves zero room for node failures or rolling deployments. Always multiply by `2–3x`.
- **Sizing for average instead of peak:** Systems crash at `8 PM` peak, not at `3 AM` average. Always apply a `3–5x` peak multiplier.
- **Ignoring replication overhead:** Storage estimates must include `3x` replication for durability (plus index overhead).
- **Underestimating read/write asymmetry:** Treating a `100:1` read-heavy feed like a balanced workload misses the need for caching and read replicas.
- **Confusing bits and bytes:** Network links are measured in bits (`Gbps`), while payloads are measured in bytes (`GB/s`). Multiply bytes by `8` to get bits.
- **Forgetting cross-DC network latency:** A single synchronous cross-region call adds `50–150 ms`, blowing past tight P99 budgets.
- **Ignoring 5-year growth:** Design for `5–10x` growth so your sharding key and storage tiering do not collapse in year two.
- **Overestimating single-node capacity:** A single database node cannot sustain `100k` writes/sec; know when to shard or buffer with queues.

---

## 🔟 Estimation Cheat Sheet

Keep these five quick rules of thumb in your back pocket for any 45-minute HLD interview:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}}}%%
flowchart LR
    D["👥 DAU<br/>(Users/Day)"] --> A["⚡ Avg QPS<br/>(/ 86,400)"]
    A --> P["📈 Peak QPS<br/>(x 3-5)"]
    P --> BW["🌐 Bandwidth<br/>(QPS x Size x 8)"]
    D --> ST["💾 Storage<br/>(Daily x Days x 3)"]
    ST --> CA["🧠 Cache RAM<br/>(Hot 20% Rule)"]

    style D fill:#eef4ff,stroke:#1d4ed8,color:#1e3a8a
    style A fill:#eef4ff,stroke:#1d4ed8,color:#1e3a8a
    style P fill:#fff3e0,stroke:#c2410c,color:#7c2d12
    style BW fill:#e8f5e9,stroke:#15803d,color:#14532d
    style ST fill:#f3e5f5,stroke:#7e22ce,color:#581c87
    style CA fill:#e8f5e9,stroke:#15803d,color:#14532d
```

1. **QPS Estimation:**
   - For a typical app averaging `~10` requests/user/day, `DAU / 10,000 ≈ baseline average QPS` (since `DAU × 10 / 86,400 ≈ DAU / 8,640`, which rounds cleanly to `DAU / 10,000`).
   - Multiply by `3–5x` for daily peak QPS, and consider a `10x` spike buffer for viral events.

2. **Storage Estimation:**
   - User metadata: `100 bytes – 10 KB` per user.
   - Event / post payload: `100 bytes – 1 MB` per item.
   - Multiply `Daily_Volume × Retention_Days × 3` (for replication).

3. **Bandwidth Estimation:**
   - Compute `Bytes/sec = QPS × avg_response_size_in_bytes`.
   - Divide `Bytes/sec` by `1 billion` (`10^9`) for `GB/s`, or multiply `Bytes/sec` by `8` and divide by `1 billion` (equivalently, divide `Bytes/sec` by `125,000,000`) to get `Gbps`.
   - Add `2–3x` headroom for traffic spikes and future growth.

4. **Server Estimation:**
   - Divide `Peak_QPS` by per-server throughput (`1k–10k QPS`).
   - Multiply by `2–3x` for redundancy and add a `20%` buffer for rolling maintenance.

5. **Database Strategy:**
   - Write-heavy? Plan early for partitioning/sharding and async queues.
   - Read-heavy? Plan for read replicas, CDN edge caching, and Redis (`80/20` working set).

---

**Use this guide during estimation practice until these conversions and sanity checks feel effortless.**
