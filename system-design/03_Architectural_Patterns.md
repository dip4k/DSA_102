# 🧩 The 8 Core Architectural Patterns: Deep-Dive Playbook

> **Core Insight:** Senior and Staff system design interviews are rarely about inventing novel distributed algorithms from scratch. Almost every production architecture is a deliberate composition of **2 to 4 recurring patterns** from this playbook, calibrated to exact quantitative inflection points. Identify the bottleneck early, state the threshold that triggers the pattern, and explain the internal mechanics, trade-offs, and failure modes.

---

## 🗺️ Quick-Reference Trigger & Inflection Matrix

| # | Pattern | Primary Trigger / Inflection Point | Core Bottleneck | First-Line Fix | Scale-Out Fix |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | **📖 Scaling Reads** | Read:Write `>= 10:1` to `1,000:1`; DB CPU `> 70%`; single-node Postgres `> ~10K QPS` | Disk I/O, process-per-connection RAM (`5–10 MB`), lock contention | Covering B-Tree Indexes + PgBouncer | Read Replicas -> L2 Redis (`100K+ ops/s`) -> L1 In-Process + Singleflight + CDN |
| **2** | **✍️ Scaling Writes** | Write QPS `> 5K–15K` on B-Tree; bursty traffic `> DB IOPS` | Random page splits, WAL `fsync`, full-page writes | Batching + Hash Partitioning / Sharding | Kafka Load Leveling (`10–100 MB/s/part`) + LSM-Tree (Cassandra/RocksDB) |
| **3** | **🔒 Dealing with Contention** | Concurrent mutations on the same key/row (`100–1,000+` updates/s/row) | Lost updates, row-lock pileups, retry thrashing | Optimistic CAS (`version`) or `SELECT FOR UPDATE` | Virtual Waiting Room -> Redis `SET NX EX` TTL Hold -> Short ACID Commit (+ Raft Fencing) |
| **4** | **📦 Handling Large Blobs** | Payloads `> 10 MB` up to `5 TB+`; API workers OOM or NIC saturated | App server memory, thread exhaustion, DB backup bloat | Pre-signed S3 `PUT` URLs (up to `5 GB`) | S3 Multipart (`5 MB–5 GB` parts, max `10,000` parts) + SHA-256 Dedup + HLS/DASH CDN |
| **5** | **⏳ Long-Running Tasks** | Operation latency `> 200–500 ms` (or `> 30 s` HTTP gateway timeout) | Web worker thread-pool exhaustion | `202 Accepted` + `Location` + Queue + Worker Pool | Idempotency Keys + Visibility Heartbeats + Backoff + DLQ + Webhooks (HMAC) / SSE |
| **6** | **⚡ Real-Time Updates** | Sub-second server push; `10K -> 10M` concurrent persistent sockets | Socket buffer RAM (`2–64 KB/conn`), FD limits, cross-node routing | SSE (1-way HTTP) or WebSockets (2-way TCP) | Horizontally Sharded Gateways + Redis Pub/Sub/Streams + Backpressure + Full Jitter |
| **7** | **🔄 Multi-Step Workflows** | Business flow spans `>= 2` isolated DBs or external APIs | Dual-write inconsistency, partial failure without 2PC | Transactional Outbox + Debezium CDC | Saga (Orchestration via Temporal/Step Functions or Choreography) + Pivot & Compensations |
| **8** | **📍 Geospatial Search** | Location pings (`100K+ write QPS`) or radius/polygon queries | 2D bounding-box scans, Geohash boundary jumps | PostGIS GiST (R-Tree) for polygons; Redis `GEOADD` for points | Space-filling curves: Uber H3 (hex `k-ring`) or Google S2 (Hilbert quadtree) |

---

## 📖 Pattern 1: Scaling Reads

> 🧠 **Mental Model:** *A busy reference library.* Instead of walking down into the basement vault (disk heap) for every question, you keep an index card catalog (`Covering B-Tree`), put photocopied binders on extra reading tables (`Read Replicas`), keep popular books on the front desk (`L2 Redis`), sticky-note today's bestseller on your own clipboard (`L1 RAM`), and if 500 students ask for the same book at the exact same moment, you send **one** runner to the vault (`Singleflight`) instead of 500.

### 📊 Trigger Thresholds & Quantitative Inflection Points
Reads almost always outnumber writes by one to three orders of magnitude (`10:1` in collaborative apps, `100:1` to `1,000:1` in social feeds and URL shorteners). You should trigger read-scaling defenses when you observe any of the following inflection points:

- **PostgreSQL Direct Connection Ceiling:** PostgreSQL uses a process-per-connection architecture where each backend process consumes roughly `5–10 MB` of RAM (`work_mem` plus per-process state). Direct client connections degrade rapidly past `100–500` active concurrent connections due to context-switching and lock-manager overhead, and a single-node transactional primary typically saturates between `1,000` and `10,000 QPS` depending on `shared_buffers` cache hit ratio and NVMe IOPS.
- **Connection Multiplexing (PgBouncer):** PgBouncer in transaction-pooling mode multiplexes `10,000+` application connections onto `50–100` physical database connections. Because PgBouncer is single-threaded, a single instance tops out around `10,000–15,000 QPS`; beyond that, deploy PgBouncer as a local sidecar per application pod over Unix domain sockets.
- **L2 Distributed Cache (Redis):** A single Redis shard runs a single-threaded event loop and achieves `100,000+ ops/sec` for simple `GET`/`SET` commands at `1–2 ms` network round-trip time (RTT), bounded primarily by NIC bandwidth and RAM.
- **L1 In-Process Cache:** Local heap caches (`MemoryCache` in .NET, `ristretto` or `bigcache` in Go) serve reads in `< 0.1 ms` with zero network hops, typically using short `1–5 s` TTLs.
- **Replication Lag & Tail Latency Fan-Out:** Asynchronous WAL replication lag sits around `~10 ms` nominally but spikes to `1–5 s+` under bulk writes or vacuuming. Meanwhile, fanning a single request out across `20` shards with `p99 = 10 ms` drops the probability that all `20` finish under `10 ms` to `0.99^20 = 81.8%`—meaning roughly 1 in 5 requests hits tail latency.
- **HyperLogLog Memory Footprint:** Redis `PFADD`/`PFCOUNT` tracks billions of unique items in a fixed `12 KB` register with a `0.81%` standard error.

### ⚙️ Exact Internal Mechanics

1. **B-Tree & Covering Indexes (`INCLUDE`):**
   A B-Tree index reduces an `O(N)` sequential table scan to `O(log N)`—typically `3` to `4` page hops for tens of millions of rows. However, a standard secondary index still requires a random heap lookup to fetch non-indexed columns. A **covering index** (`CREATE INDEX idx_user_status ON orders(user_id) INCLUDE (total, status)`) embeds the requested columns directly in the index leaf pages, allowing the database to perform an **Index-Only Scan** without touching the underlying table heap.
2. **Read Replicas, MVCC Snapshots & Sticky Primary Routing:**
   The primary database streams its Write-Ahead Log (WAL) or binlog asynchronously to one or more read replicas. Under Multi-Version Concurrency Control (MVCC), readers on a replica never block writers because each transaction reads a consistent point-in-time snapshot identified by a transaction ID (`xmin`/`xmax`). The trade-off is **replication lag**, which causes **read-your-own-writes** anomalies. Mitigate this with **sticky primary routing**: after a user mutates state, pin that user's reads to the primary for `T` seconds (e.g., `5 s`) via a session cookie or a short-lived timestamp in Redis.
3. **Cache-Aside (Lazy Loading) with TTL Jitter:**
   On a read, the application checks Redis. On a miss, it queries the replica, writes the result into Redis, and returns it. Always apply **TTL jitter** (`TTL = BaseTTL + random(-15%, +15%)`) so that keys populated during a traffic spike do not expire at the exact same millisecond later.
4. **Singleflight (Request Coalescing):**
   When a hot key expires in Redis, `500` concurrent application requests arriving within a `10 ms` window will all see a cache miss and stampede the database simultaneously. Wrapping the database fetch in **Singleflight** (an in-process `Map<Key, InFlightTask>`) ensures that only **1** execution thread queries the database while the other `499` callers await the exact same shared future. That turns `500` redundant database queries into `1`—a `99.8%` reduction in origin load.
5. **Hot-Key Mitigation (L1 Caching & Key Salting):**
   A single viral key (such as `celebrity:profile:42` at `50,000 QPS`) hashes to one Redis Cluster slot and pins a single Redis CPU core.
   - **L1 In-Process Cache:** Cache the deserialized object in each application pod's local RAM with a very short TTL (`1–5 s`) to absorb the spike before it ever touches the network.
   - **Key Salting (Write-Time Replication):** Write `N` copies of the hot key (`celebrity:42:0` through `celebrity:42:9`) across `N` Redis shards. Readers append a random suffix `0..N-1`, spreading CPU load `N`-fold across the cluster.
6. **Bloom Filters & Negative Caching (Cache Penetration Defense):**
   Malicious traffic querying non-existent IDs (`id = -999999`) bypasses the cache every time because nothing is stored. Front the lookup path with an in-memory **Bloom Filter** (using `k` hash functions over a bit array) to reject definitely-absent keys in `O(k)` time with zero database calls, or cache explicit `NULL` sentinel values with a short `30 s` TTL. For high-volume unique counts (such as unique post viewers), replace `COUNT(DISTINCT user_id)` with Redis **HyperLogLog**.
7. **Hedged Requests for Tail Latency:**
   For idempotent read paths fanning out across many shards, if a shard does not respond within its `p95` threshold (e.g., `~8 ms`), fire a duplicate read to a secondary replica and take whichever returns first, capping extra load at `~5%` while cutting `p99` tail spikes dramatically.

### 🧭 Architecture Flow & Step-by-Step Request Lifecycle

```mermaid
flowchart LR
    Client["👤 Client Request"] --> CDN["🌐 CDN Edge (~10ms)"]
    CDN -->|"Cache Miss"| App["⚡ App Pod L1 (<0.1ms)"]
    App -->|"L1 Miss"| BF{"🔍 Bloom Filter"}
    BF -->|"Absent"| Reject["❌ 404 Fast Reject"]
    BF -->|"Maybe Exists"| L2["🔥 L2 Redis (~2ms, Salted)"]
    L2 -->|"L2 Miss"| SF["🛡️ Singleflight (1 Flight/Key)"]
    SF --> Replica["🗄️ Read Replica / Sticky Primary"]

    style CDN fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style App fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style L2 fill:#fff3e0,stroke:#f57c00,color:#e65100
    style SF fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
    style Reject fill:#ffebee,stroke:#d32f2f,color:#b71c1c
```

1. **Edge CDN Check:** Public or cacheable responses are served directly from the nearest CDN PoP (`~10 ms`), never reaching origin compute.
2. **App L1 RAM Check:** On a CDN miss, the application pod checks its local in-process heap cache (`< 0.1 ms`), absorbing viral hot-key spikes with zero network hops.
3. **Bloom Filter Penetration Guard:** If L1 misses, the pod checks a compact Bloom Filter in `O(k)` time. Definitely-absent IDs immediately return `404` without touching Redis or Postgres.
4. **L2 Redis Lookup (With Salted Keys):** Existing candidates query the Redis Cluster (`~2 ms`). Ultra-hot keys append a random `0..N-1` salt suffix to spread load across `N` shards.
5. **Singleflight Coalescing:** On an L2 miss, concurrent requests for the same key collapse into a single in-flight database call via `Singleflight`, preventing cache stampedes.
6. **Replica or Sticky Primary via PgBouncer:** The single coalesced query routes through PgBouncer to a Read Replica—or to the Primary if the user's session has a recent write timestamp (`<= 5 s`).
7. **Jittered Cache Population:** The result populates L2 Redis with `+-15%` TTL jitter and L1 RAM with a `1–5 s` TTL before returning to the caller.

### ⚖️ Trade-Off Comparison Table

| Strategy | Latency | Consistency | Complexity | Best Use Case |
| :--- | :--- | :--- | :--- | :--- |
| **Covering B-Tree Indexes** | ✅ `2–20 ms` | ✅ Strong (ACID) | ✅ Low | Always first; eliminates table scans and heap lookups |
| **Read Replicas + Sticky Primary** | ✅ `2–20 ms` | ⚠️ Eventual (`10 ms–2 s` lag) | ⚠️ Low–Med | Analytical/feed SQL queries; read-heavy OLTP |
| **L2 Cache-Aside (Redis)** | ✅ `1–3 ms` | ⚠️ Eventual (TTL) | ⚠️ Medium | Shared hot objects, user profiles, session state |
| **L1 In-Process + Singleflight** | ✅ `< 0.1 ms` | ⚠️ Stale window (`1–5 s`) | ❌ Med–High | Extreme hot keys (celebrity profiles, flash-sale catalog) |
| **CDN Edge Caching** | ✅ `5–30 ms` | ⚠️ TTL / Surrogate-Key purge | ✅ Low | Static assets, public/cacheable API responses |

> [!TIP]
> **Interview Script / Senior Signal:**
> *"Before introducing Redis, I'll verify our hot queries are served by covering B-Tree indexes and fronted by PgBouncer in transaction-pooling mode so we don't exhaust Postgres process memory. Once read QPS crosses ~10K or a single hot key threatens to saturate a Redis shard, I'll add an L1 in-process cache with a 2-second TTL, wrap L2 misses in `singleflight` to eliminate cache stampedes, apply plus-or-minus 15% TTL jitter, and salt ultra-hot keys across N Redis shards."*

### 🚨 Common Pitfalls & Failure Modes

> [!WARNING]
> **Critical Read-Scaling Traps:**
> - **Cache Penetration (`id = -999999`):** Repeatedly querying non-existent keys bypasses cache-aside and melts the database. Always pair negative caching (`30 s` `NULL` sentinel TTL) or a Bloom Filter with your lookup path.
> - **Unbounded L1 Stale Reads:** Mutating an entity on Pod A without invalidating L1 caches on Pods B–Z leaves stale data alive until L1 expires. Keep L1 TTLs ultra-short (`1–5 s`) or broadcast invalidation events over Redis Pub/Sub.
> - **Noisy-Neighbor Tenant Cascade:** Putting 100 tenants on shared read replicas allows one runaway tenant to saturate all replicas. Use **Shuffle Sharding**: assign each tenant a unique virtual subset (e.g., `2` out of `8` replicas = `28` combinations), isolating blast radius when one tenant misbehaves.

---

## ✍️ Pattern 2: Scaling Writes

> 🧠 **Mental Model:** *A busy shipping dock with a staging warehouse.* Instead of forcing every delivery truck to drive directly into a crowded filing cabinet room and wait while clerks erase and rewrite folders in place (`B-Tree random I/O`), trucks unload pallets onto a high-speed conveyor belt (`Kafka`), and warehouse workers stack sealed boxes sequentially onto new shelves (`LSM Memtable -> SSTable`) to sort and merge later (`Compaction`).

### 📊 Trigger Thresholds & Quantitative Inflection Points
Read replicas cannot scale writes because every replica must apply the exact same write stream as the primary. Write scaling triggers when you hit disk or lock ceilings:

- **B-Tree Write Ceiling:** Random in-place updates rewrite entire `4 KB–16 KB` pages twice (once to the WAL, once to the data file, plus full-page writes after checkpoints) and trigger expensive page splits. A single-node PostgreSQL or MySQL primary typically hits its write ceiling around `5,000–15,000 writes/sec` depending on secondary index count and `fsync` latency.
- **Kafka Partition Throughput:** A single Kafka partition sustains `10 MB/s` to `100 MB/s` (tens of thousands of messages per second) depending on message payload size, compression (`lz4` or `zstd`), and replication settings (`batch.size = 64–128 KB`, `linger.ms = 5–20 ms`, `RF = 3`, `min.insync.replicas = 2`).
- **LSM-Tree Memtable & Compaction:** Log-Structured Merge-tree engines flush their in-memory **Memtable** to immutable disk **SSTables** at `64 MB–256 MB` thresholds, converting random application writes into sequential disk appends; Leveled Compaction incurs `10x–30x+` write amplification.
- **Snowflake 64-Bit ID Layout:** `1` sign bit + `41` ms timestamp bits (`~69 years`) + `10` worker ID bits (`1,024` nodes) + `12` sequence bits (`4,096 IDs/ms/node`).
- **Write-Behind Flush Interval:** Batched SQL `UPDATE` flushes run every `5–30 s`.

### ⚙️ Exact Internal Mechanics

1. **Queue-Based Load Leveling (Kafka):**
   To absorb traffic bursts (e.g., IoT telemetry spikes or Black Friday order bursts at `100K+/s`) without overwhelming database connection pools, decouple ingestion from persistence. Producers buffer outgoing events in a `RecordAccumulator` and flush in batches when either `batch.size` (`64 KB–128 KB`) is reached or `linger.ms` (`5–20 ms`) expires. Downstream consumer workers pull batches at the database's steady, sustainable write rate.
   - **Durability Configuration:** Set `acks=all`, `enable.idempotence=true`, and `min.insync.replicas=2` (on a Replication Factor `RF=3` topic) so acknowledged writes survive OS page-cache crashes and single-broker failures.
2. **Hash Partitioning, Sharding & Distributed IDs (Snowflakes):**
   When a single storage node's CPU or disk bandwidth is exhausted, partition writes horizontally by a high-cardinality key (`tenant_id` or `entity_id`). Never range-partition by monotonic timestamp for high-velocity writes, as that funnels 100% of new writes onto the single "latest" shard.
   - **Snowflake IDs:** Auto-increment `SERIAL` primary keys create a centralized sequence bottleneck across shards. Generate `64-bit` k-sortable **Snowflake IDs** locally at each app node with zero cross-node coordination.
3. **B-Tree vs. LSM-Tree Storage Engines & Tunable Quorums (`W + R > N`):**
   - **B-Tree (Postgres, MySQL InnoDB):** Mutates pages in place. Excellent for predictable `O(log N)` reads and ACID transactions, but suffers write amplification and random I/O under heavy random inserts.
   - **LSM-Tree (Cassandra, ScyllaDB, RocksDB):** Appends every write sequentially to a disk WAL and inserts it into a sorted in-memory **Memtable** (SkipList or Red-Black tree). When full, it flushes sequentially to an immutable **SSTable** on disk. Reads check the Memtable, then use **Bloom Filters** per SSTable to skip files that definitely lack the key. Background **Compaction** merges SSTables and purges tombstones: **Size-Tiered Compaction** maximizes write throughput, while **Leveled Compaction** (`L0 -> L1 -> L2`) bounds read and space amplification at the cost of `10x–30x+` Write Amplification (WA).
   - **Quorum Consistency (`W + R > N`):** In leaderless LSM clusters (like Cassandra/Dynamo with `N=3` replicas), configuring `W=2` and `R=2` satisfies `W + R > N` (`4 > 3`), guaranteeing that at least one replica in the read quorum holds the latest write.
4. **Write-Behind (Write-Back) Caching:**
   For high-frequency, non-critical counters (video views, ad impressions, likes), write increments directly into Redis in memory (`< 1 ms`) and return `200 OK` immediately. A background worker flushes aggregated deltas to the relational database every `5–30 seconds`, collapsing `100,000` individual increments into a single batched `UPDATE`.

### 🧭 Architecture Flow & Step-by-Step Request Lifecycle

```mermaid
flowchart LR
    Producers["⚡ Burst Writers (100K/s)"] -->|"Batch 64KB / 10ms"| Kafka["📨 Kafka (acks=all)"]
    Kafka -->|"Steady Pull"| Workers["⚙️ Consumer Workers"]
    Workers -->|"Sequential Append"| WAL["📝 LSM WAL + Memtable"]
    WAL -->|"Flush 64-256MB"| SST["📦 Immutable SSTables"]
    SST -->|"Background"| Compact["🔄 Compaction (L0 -> L1)"]

    style Producers fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Kafka fill:#fff3e0,stroke:#f57c00,color:#e65100
    style WAL fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
    style SST fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
```

1. **Edge ID Generation:** The ingest API generates a local `64-bit` Snowflake ID without hitting any central database sequence.
2. **Producer Batching & Partitioning:** Producers buffer events into `RecordAccumulator` (`64 KB` / `10 ms` linger) and hash-partition by `entity_id` or `tenant_id`.
3. **Durable Kafka Commit:** Brokers replicate the batch and acknowledge only when `min.insync.replicas=2` (`acks=all`, `enable.idempotence=true`) confirms disk/replica receipt.
4. **Load-Leveled Consumption:** Consumer workers pull steady batches at a rate tailored to downstream storage IOPS, shielding databases from burst spikes.
5. **Sequential LSM Persistence:** Workers write to the LSM engine (`W=2, R=2, N=3`), appending to the WAL and in-memory Memtable before flushing `64–256 MB` SSTables asynchronously and compacting in the background.

### ⚖️ Trade-Off Comparison Table

| Mechanism | Write Throughput | Read Latency | Durability Risk | Best Use Case |
| :--- | :--- | :--- | :--- | :--- |
| **B-Tree + Hash Sharding** | ⚠️ Moderate (`5K–15K/s/shard`) | ✅ Predictable (`O(log N)`) | ✅ Zero (ACID WAL) | Financial ledgers, relational OLTP |
| **LSM-Tree (Cassandra/RocksDB)** | ✅ Very High (`100K+/s/node`) | ⚠️ Higher (Bloom filters + SSTables) | ✅ Tunable (`W + R > N`) | Time-series, telemetry, chat messages |
| **Kafka Load Leveling** | ✅ Massive (`10–100 MB/s/part`) | ⚠️ N/A (Async) | ✅ Very Low (`acks=all`, `min.isr=2`) | Burst absorption, event ingestion |
| **Write-Behind Cache** | ✅ Extreme (`100K+/s`) | ✅ Sub-ms (in-memory) | ❌ **High** (data loss on crash) | View counters, likes, non-critical metrics |

> [!TIP]
> **Interview Script / Senior Signal:**
> *"Read replicas won't help our write ceiling because every replica still replays the full WAL. To absorb 100K/s bursty writes without saturating our B-Tree primary, I'll place Kafka in front with `batch.size=64KB`, `linger.ms=10`, and `acks=all` for load leveling, generate 64-bit Snowflake IDs at the edge to avoid central sequence locks, and—for append-heavy telemetry—persist to an LSM-tree store like Cassandra with `W=2, R=2, N=3` quorum so random writes become sequential Memtable appends."*

### 🚨 Common Pitfalls & Failure Modes

> [!WARNING]
> **Critical Write-Scaling Traps:**
> - **Using Write-Behind for Financial or Inventory Data:** If the in-memory Redis node crashes before the `5–30 s` asynchronous flush runs, acknowledged writes are permanently lost. Never use write-behind where durability is mandatory.
> - **Hot Partition Skew:** Partitioning Kafka or database shards by `country` or `date` sends `80–90%` of writes to one partition. Always use high-cardinality composite keys (`entity_id` or `tenant_id + salt`).
> - **Leveled Compaction `L0` Stalls:** Under Leveled Compaction, sustained write bursts can outpace background compaction threads, causing `L0` SSTables to pile up and forcing the engine to throttle incoming writes.

---

## 🔒 Pattern 3: Dealing with Contention

> 🧠 **Mental Model:** *A velvet-rope ticket booth with a 10-minute wristband.* Instead of letting 100,000 fans stampede the single cash register at once (`SELECT FOR UPDATE` pileup), a bouncer admits 500/sec (`Virtual Waiting Room`), hands you a 10-minute wristband (`Redis SET NX EX 600`) while you type your credit card, and only walks to the vault (`short ACID UPDATE`) once payment clears.

### 📊 Trigger Thresholds & Quantitative Inflection Points
Contention occurs when multiple concurrent requests attempt to mutate the exact same record simultaneously (concert seats, flash-sale inventory, auction bids, or bank account balances).

- **Low-to-Moderate Contention (`< 50–100` concurrent updates/sec on the same row):** Optimistic Concurrency Control (OCC) succeeds on the first attempt `> 95%` of the time with zero lock-hold overhead.
- **High Contention (`100–1,000+` concurrent updates/sec on the same row):** OCC collapses into severe retry thrashing (`90%+` transaction aborts), while Pessimistic `SELECT FOR UPDATE` serializes connections and exhausts the database connection pool.
- **Extreme Contention (`10,000–1,000,000+` users competing for `1,000` items):** You must shed and shape traffic *before* it reaches the database using Virtual Waiting Rooms (`500 users/sec` admission rate) and Redis TTL Holds (`600 s`).

### ⚙️ Exact Internal Mechanics

1. **Pessimistic Locking (`SELECT ... FOR UPDATE`):**
   Acquires an exclusive row-level write lock at read time; any competing transaction targeting that row blocks until the holder executes `COMMIT` or `ROLLBACK`. Under MVCC (such as PostgreSQL), `SELECT FOR UPDATE` also checks if the row was modified after the snapshot began—under `REPEATABLE READ`, a concurrent modification triggers a serialization error rather than a lost update. Use `FOR UPDATE SKIP LOCKED` for worker job queues or `NOWAIT` to fail fast instead of queueing connections.
2. **Optimistic Locking (`version` Compare-And-Swap):**
   Read the row along with its current `version` integer (`V`). Perform the update conditionally:
   `UPDATE inventory SET qty = qty - 1, version = version + 1 WHERE id = ? AND version = V AND qty > 0;`
   If `rows_affected == 0`, another writer won the race; abort or retry with bounded backoff.
3. **Redis Distributed Lock (`SET key uuid NX EX 30` + Lua):**
   `NX` (set only if not exists) combined with `EX` (expiration TTL) executes atomically in Redis's single-threaded loop. Store a unique `uuid` ownership token so a stalled worker whose lock expired cannot accidentally delete *another* worker's active lock. Release atomically via a **Lua script**:
   `if redis.call("get", KEYS[1]) == ARGV[1] then return redis.call("del", KEYS[1]) else return 0 end`
4. **Raft Lease + Monotonic Fencing Tokens (DDIA Ch. 9):**
   Multi-node Redis Redlock relies on wall-clock timing assumptions; a `35-second` JVM or Go GC pause can still cause a stale worker to wake up after its `30-second` lock expired and corrupt downstream storage (the Kleppmann critique). For strict mutual exclusion, acquire leases from a **Raft-backed consensus store** (etcd or ZooKeeper) that issues a **monotonic fencing token** (an ever-increasing integer `33`, `34`, `35`), and have the storage layer reject any write carrying a token lower than the last committed token.
5. **Two-Phase TTL Holds + Virtual Waiting Room:**
   Never hold a database row lock across a human's 10-minute checkout flow.
   - **Virtual Waiting Room:** During a viral drop, place an edge queue backed by a Redis Sorted Set (`ZADD waiting_room <timestamp> <user_id>`) in front of the checkout API, draining users at a bounded rate (e.g., `500 users/sec`) with signed admission tokens.
   - **Phase 1 (Soft Hold):** When the user selects Seat 12, execute `SET seat:12:hold user_id NX EX 600` in Redis. If the user abandons their cart, Redis automatically evicts the key after `600 s`.
   - **Phase 2 (Hard Commit):** Once the payment gateway confirms the charge, verify the Redis hold token belongs to `user_id` and execute a sub-millisecond ACID transaction in Postgres: `UPDATE seats SET status = 'SOLD', owner_id = ? WHERE id = 12 AND status = 'AVAILABLE'`.

### 🧭 Architecture Flow & Step-by-Step Request Lifecycle

```mermaid
flowchart LR
    Surge["🔥 Surge (100K+ Users)"] --> VWR["🚦 Virtual Waiting Room (500/s)"]
    VWR --> Hold["⏱️ Redis Hold (SET NX EX 600)"]
    Hold -->|"💳 Payment OK"| DB["✅ Short Postgres ACID UPDATE"]
    Hold -->|"⌛ TTL Expires"| Release["🔓 Auto-Evict -> Seat Free"]

    style Surge fill:#ffebee,stroke:#d32f2f,color:#b71c1c
    style VWR fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Hold fill:#fff3e0,stroke:#f57c00,color:#e65100
    style DB fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
```

1. **Edge Admission Queue:** Incoming surge traffic enters a Redis `ZSET` Virtual Waiting Room, preventing database connection pool exhaustion.
2. **Bounded Rate Drain:** Users are admitted at `500/sec` with a short-lived signed admission token.
3. **Two-Phase Soft Hold:** Selecting an item triggers `SET seat:12:hold user_id NX EX 600` in Redis (`< 1 ms`), locking the seat in memory without touching Postgres.
4. **External Payment Outside Transaction:** The user completes payment (`500 ms–3 s` network call to Stripe) while no database transaction or row lock is open.
5. **Sub-Millisecond Hard Commit:** Upon payment success, the API verifies Redis hold ownership and runs a single conditional Postgres `UPDATE` (`WHERE status = 'AVAILABLE'`).
6. **Automatic Abandonment Recovery:** If payment is abandoned or fails, the `600 s` Redis TTL expires automatically and returns the seat to inventory.

### ⚖️ Trade-Off Comparison Table

| Mechanism | Throughput Under High Contention | Deadlock / Starvation Risk | Complexity | Best Use Case |
| :--- | :--- | :--- | :--- | :--- |
| **Pessimistic (`FOR UPDATE`)** | ❌ Low (serializes row access) | ❌ High (lock-wait timeouts) | ✅ Low | Short financial transfers, low-concurrency critical rows |
| **Optimistic (Version CAS)** | ❌ Collapses above `~100` concurrent/row | ✅ None (fails fast) | ✅ Low | Low-conflict updates, document/profile edits |
| **Redis `SET NX EX` + Lua** | ✅ High (`100K+ ops/s`) | ⚠️ Low (TTL auto-expires, GC pause risk) | ⚠️ Medium | Cross-service coordination, short-lived checkout holds |
| **Raft Lease + Fencing Token** | ⚠️ Moderate (`10K–50K ops/s`) | ✅ None (consensus-backed) | ❌ High | Leader election, strict single-writer invariants |
| **Virtual Waiting Room + TTL Hold** | ✅ Bounded & predictable | ✅ None | ❌ High | Ticketmaster, sneaker drops, flash sales |

> [!TIP]
> **Interview Script / Senior Signal:**
> *"Under flash-sale contention, `SELECT FOR UPDATE` will exhaust our Postgres connection pool and Optimistic CAS will thrash with 99% aborts. I'll place a Virtual Waiting Room at the edge to cap admission at 500 users/sec, use Redis `SET NX EX` for 10-minute checkout holds, and only touch Postgres for a fast, atomic conditional `UPDATE` once payment clears—and if we ever need strict distributed mutual exclusion, I'll pair a Raft-backed lease with monotonic fencing tokens."*

### 🚨 Common Pitfalls & Failure Modes

> [!WARNING]
> **Critical Contention Traps:**
> - **Holding DB Transactions Across Network Calls:** Opening a database transaction, calling Stripe (`500 ms–3 s`), and then committing holds database locks and connections hostage, crashing throughput. Always execute external I/O outside database transactions.
> - **Lock Deletion Without Ownership Check:** Calling a bare `DEL lock_key` on completion can delete another worker's lock if your execution exceeded the TTL. Always use the atomic Lua compare-and-delete script.

---

## 📦 Pattern 4: Handling Large Blobs

> 🧠 **Mental Model:** *A hotel valet ticket vs. carrying luggage through the reception desk.* You never force guests to haul 100-lb suitcases through a tiny front-desk lobby (`API servers`). Instead, the concierge checks your ID (`Control Plane`), stamps a numbered luggage claim ticket (`Pre-Signed URL`), and points you straight to the loading dock (`S3 / Object Storage`), while a back-office team unpacks and distributes copies to local kiosks (`HLS/DASH + CDN`).

### 📊 Trigger Thresholds & Quantitative Inflection Points
Application servers are optimized for small, structured JSON/Protobuf payloads—not multi-megabyte binary streams.

- **API Proxy Ceiling:** Streaming files `> 10 MB` through application servers exhausts worker RAM, pins HTTP worker threads, and saturates server NICs.
- **AWS S3 Single `PUT` Limit:** AWS S3 enforces a hard ceiling of `5 GB` per single-request `PUT` upload.
- **AWS S3 Multipart Upload Limits:** Each part must be between `5 MB` minimum (except the final part) and `5 GB` maximum, with a hard limit of `10,000` parts per object, a `5 TB` single-GET / `50 TB` max object ceiling (e.g., uploading a `100 GB` video requires a part size of at least `10 MB` since `10,000 * 10 MB = 100 GB`).
- **Azure Blob Storage Comparison:** Azure Block Blobs support up to `50,000` blocks (`4,000 MiB` max each, `~190.7 TiB` total), **but Azure SAS tokens cannot enforce a maximum `Content-Length` ex-ante**—requiring strict post-upload size validation.
- **Pre-Signed TTL & Lifecycle Cleanup:** Sign URLs for `5–15 min` and configure an S3 `AbortIncompleteMultipartUpload` lifecycle rule at `7 days`.
- **HLS / DASH Streaming Segments:** Video pipelines transcode raw uploads into `2–6 second` media segments (`.ts` or `.m4s`, typically `500 KB–10 MB` each) across an adaptive bitrate (ABR) ladder (`360p`, `720p`, `1080p`, `4K`).

### ⚙️ Exact Internal Mechanics

1. **Direct-to-Object-Store Pre-Signed URLs:**
   The client sends an upload intent (`filename`, `size_bytes`, `content_type`) to the API server. The API authenticates the user, inserts a `PENDING` metadata row in the database, and generates a cryptographically signed, short-lived (`5–15 min`) S3 `PUT` URL bound to exact `Content-Length` and `Content-Type` conditions. The client uploads binary bytes directly to S3, bypassing the backend data plane entirely.
2. **Multipart Chunked & Resumable Uploads (`> 100 MB`):**
   - The API calls `CreateMultipartUpload` to obtain an `UploadId` and issues pre-signed `UploadPart` URLs for `25–100 MB` chunks.
   - The client uploads `4–8` chunks in parallel and persists each returned `ETag` locally. If mobile connectivity drops at `80%`, the client only retries the missing chunks.
   - Once all parts finish, the client submits `[{PartNumber, ETag}]` to the API, which calls `CompleteMultipartUpload` so S3 stitches the object server-side.
   - **Lifecycle Cleanup:** Configure an S3 `AbortIncompleteMultipartUpload` lifecycle rule (`7 days`) so abandoned uploads do not silently accumulate storage bills.
3. **Deduplication (Content-Addressable Storage):**
   For cloud drives (Dropbox, Google Drive), the client computes a **SHA-256** hash of the file—or of `4 MB` rolling/fixed chunks—*before* uploading. The API checks a hash index; if the chunk already exists in S3, the server skips the upload entirely and creates a metadata pointer to the existing immutable chunk.
4. **HLS / DASH Transcoding & CDN Delivery:**
   S3 emits an `s3:ObjectCreated:*` event to SQS/EventBridge, triggering an asynchronous media worker (FFmpeg or AWS MediaConvert) to slice the source video into `2–6 s` segments plus `.m3u8` (HLS) or `.mpd` (DASH) manifests. A CDN (CloudFront or Cloudflare) caches segments at edge PoPs; Video-on-Demand (VOD) manifests carry long TTLs, while live-stream manifests use `1–2 s` TTLs.

### 🧭 Architecture Flow & Step-by-Step Request Lifecycle

```mermaid
flowchart LR
    Client["📱 Client App"] -->|"1. Init + SHA-256"| API["🎛️ API Control Plane"]
    API -->|"2. UploadId + Presigned URLs"| Client
    Client -->|"3. Parallel Chunks (5MB-5GB)"| S3["🪣 Object Storage (S3)"]
    S3 -->|"4. ObjectCreated Event"| Worker["🎬 HLS/DASH Transcoder"]
    Worker -->|"5. 2-6s Segments"| CDN["🌐 CDN Edge Playback"]

    style Client fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style API fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style S3 fill:#fff3e0,stroke:#f57c00,color:#e65100
    style CDN fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
```

1. **Upload Intent & Deduplication Check:** The client sends file metadata and optional `SHA-256` chunk hashes to the API Control Plane.
2. **Control-Plane Signing:** The API skips any already-stored chunks, writes a `PENDING` metadata row, and returns an `UploadId` plus short-lived (`5–15 min`) pre-signed URLs bound to `Content-Length` and `Content-Type`.
3. **Direct Parallel Chunk Upload:** The client uploads `4–8` chunks (`25–100 MB` each) directly to S3 in parallel, saving each returned `ETag` for resumability.
4. **Server-Side Stitching & Event Trigger:** The API calls `CompleteMultipartUpload`; S3 stitches the object and emits an `s3:ObjectCreated:*` event to SQS/EventBridge.
5. **Async Transcoding & Edge Caching:** Media workers transcode the blob into `2–6 s` HLS/DASH segments, update DB status to `READY`, and serve playback from CDN edge PoPs.

### ⚖️ Trade-Off Comparison Table

| Upload Strategy | Max File Size | Resumability | Server Bandwidth | Best Use Case |
| :--- | :--- | :--- | :--- | :--- |
| **API Proxy Upload** | ❌ `< 10 MB` | ❌ None | ❌ `100%` through API | Small avatars, quick form attachments |
| **Single Pre-Signed `PUT`** | ⚠️ `5 GB` | ❌ None (restart all) | ✅ `~0%` (control plane only) | Photos, PDFs, medium files (`< 100 MB`) |
| **Multipart Pre-Signed** | ✅ `5 TB` (`10K` parts) | ✅ Per-chunk via `ETag` | ✅ `~0%` (control plane only) | Videos, backups, datasets (`> 100 MB`) |
| **Chunked + SHA-256 Dedup** | ✅ Unlimited | ✅ Per-chunk | ✅ `~0%` (skips duplicates) | Cloud drives (Dropbox, Google Drive) |

> [!TIP]
> **Interview Script / Senior Signal:**
> *"I will never proxy binary payloads through our API servers. For files under 100 MB, the API will mint a single pre-signed S3 `PUT` URL locked to exact `Content-Length` and `Content-Type` headers; for larger files up to 5 TB, we'll switch to S3 Multipart Upload with 25–100 MB chunks for parallel resumable uploads via `ETag` tracking, backed by a 7-day abort lifecycle rule and `ObjectCreated` events for async HLS transcoding."*

### 🚨 Common Pitfalls & Failure Modes

> [!WARNING]
> **Critical Blob-Handling Traps:**
> - **Trusting Client Completion Callbacks:** Marking a file `UPLOADED` solely because the client called `/complete` invites spoofed states. Trigger downstream processing exclusively from verified S3 `ObjectCreated` events.
> - **Unconstrained Pre-Signed URLs:** Omitting `Content-Length` and `Content-Type` conditions allows a malicious user to upload a `5 GB` binary using a URL intended for a `2 MB` profile picture (and on Azure SAS, always validate size post-upload).
> - **Forgetting Multipart Lifecycle Cleanup:** Without an `AbortIncompleteMultipartUpload` rule (`7 days`), abandoned multi-gigabyte parts stay hidden in S3 billing indefinitely.

---

## ⏳ Pattern 5: Long-Running / Background Tasks

> 🧠 **Mental Model:** *A restaurant buzzer and kitchen order ticket.* You don't stand at the register blocking the entire line for 20 minutes while your steak cooks (`HTTP 30s timeout`). Instead, the cashier takes your order, hands you a receipt number (`202 Accepted + Location`), pins the ticket to the kitchen rail (`SQS / Kafka`), and buzzes you (`SSE / Webhook`) the moment it's ready.

### 📊 Trigger Thresholds & Quantitative Inflection Points
- **Synchronous API Cutoff:** Any operation taking `> 200–500 ms` degrades `p99` user experience; any operation risking `> 30 s` hits default ALB, API Gateway, or browser HTTP timeouts and ties up web worker threads.
- **Queue vs. Event Stream:** AWS **SQS** scales virtually infinitely out of the box with built-in per-message visibility timeouts (`30 s` default, commonly configured to `60–120 s` and extended via `ChangeMessageVisibility` heartbeats every `30 s`, `maxReceiveCount = 3–5` before DLQ). **Kafka** is preferred when you need **log replayability** or strict per-key ordering at `10–100 MB/s`.
- **Webhook Replay & Polling Waste:** Webhook HMAC signatures enforce a `+-5 min` timestamp window; naive short polling wastes `~90%+` of requests on empty status checks during multi-minute jobs.

### ⚙️ Exact Internal Mechanics

1. **The HTTP `202 Accepted` Contract:**
   The API validates the request, persists a job record (`job_id`, `status = PENDING`) in the database, enqueues the task atomically (via Outbox), and returns `202 Accepted` in `< 100 ms` with `Location: /api/jobs/{job_id}` and an optional `Retry-After: 5` header.
2. **Worker Pools, Visibility Heartbeats & Idempotency:**
   Workers pull messages from the queue. When a worker pulls a message, the queue hides it for a **visibility timeout** (e.g., `60 s`). For tasks that run longer (such as a `10-minute` ML inference or video encode), the worker runs a background heartbeat calling `ChangeMessageVisibility` every `30 s` to extend the lease. Because queues guarantee **at-least-once delivery**, every worker must be **idempotent**—checking an `idempotency_key` in Redis or a unique DB constraint before applying side effects.
3. **Exponential Backoff with Jitter & Dead Letter Queues (DLQ):**
   Transient failures (rate limits, downstream blips) retry with **exponential backoff + jitter** up to `maxReceiveCount` (`3–5` attempts). Poison-pill messages (malformed payloads or deterministic bugs) are routed to a **Dead Letter Queue (DLQ)** preserving the original payload, headers, and stack trace so operators can inspect, fix, and redrive them without blocking healthy queue traffic.
4. **Completion Notification Patterns:**
   - **Short Polling:** The client calls `GET /api/jobs/{job_id}` every `N` seconds. Simple and stateless, but wastes `~90%+` of requests when jobs take minutes.
   - **Webhooks (B2B / Server-to-Server):** The server sends an HTTPS `POST` to a registered callback URL signed with `HMAC-SHA256` over `(timestamp + "." + body)` so the receiver can verify authenticity and reject replays outside a `+-5 min` window.
   - **Server-Sent Events (SSE):** Ideal for browser UIs; the client opens an `EventSource` to `/api/jobs/{job_id}/events` and receives progress percentages in real time over standard HTTP.

### 🧭 Architecture Flow & Step-by-Step Request Lifecycle

```mermaid
flowchart LR
    Client["👤 Client"] -->|"POST /exports"| API["⚡ API (202 + Location)"]
    API -->|"Atomic Enqueue"| Queue["📨 Queue (SQS / Kafka)"]
    Queue --> Workers["⚙️ Idempotent Workers (30s Heartbeat)"]
    Workers -->|"Fail > 5 Retries"| DLQ["☠️ Dead Letter Queue"]
    Workers -->|"Complete"| Notify["🔔 SSE / HMAC Webhook / Poll"]

    style API fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Queue fill:#fff3e0,stroke:#f57c00,color:#e65100
    style Workers fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
    style DLQ fill:#ffebee,stroke:#d32f2f,color:#b71c1c
```

1. **Async Submission:** Client `POST`s the job request to the API.
2. **Fast `202` Contract:** API persists a `PENDING` job row + outbox/queue message and returns `202 Accepted` with `Location: /api/jobs/{id}` in `< 100 ms`.
3. **Leased Execution & Heartbeats:** A worker pulls the job, verifies `idempotency_key` deduplication, and sends `ChangeMessageVisibility` heartbeats every `30 s` so long jobs aren't re-delivered prematurely.
4. **Jittered Retries & DLQ Isolation:** Transient errors back off exponentially with jitter; after `5` failed attempts, poison-pill messages move to the DLQ without stalling healthy jobs.
5. **Completion Push:** Upon completion, the worker updates the DB state and notifies the caller via SSE (`EventSource`) or an `HMAC-SHA256`-signed Webhook.

### ⚖️ Trade-Off Comparison Table

| Completion Pattern | Server Load | Client Complexity | Firewall / Browser Friendly | Best Use Case |
| :--- | :--- | :--- | :--- | :--- |
| **Short Polling** | ❌ High (`~90%+` empty polls) | ✅ Very Low | ✅ Yes | Simple UIs, `< 30 s` jobs |
| **SSE** | ✅ Low–Med (open HTTP) | ✅ Low (`EventSource`) | ✅ Yes (Browser native) | Live job progress bars, AI token streaming |
| **Webhooks** | ✅ Very Low (push on done) | ⚠️ High (needs public HTTPS + HMAC) | ❌ No (Server-to-server) | Stripe/GitHub integrations, B2B async APIs |

> [!TIP]
> **Interview Script / Senior Signal:**
> *"Any operation exceeding 500 ms shouldn't hold an HTTP worker thread. I'll return `202 Accepted` with a `Location` header, enqueue the job with an `idempotency_key` so at-least-once retries never double-execute, extend SQS visibility timeouts via 30s heartbeats for long tasks, route poison messages to a DLQ after 5 exponential-backoff attempts, and push completion via SSE for browsers or HMAC-signed webhooks for B2B callers."*

### 🚨 Common Pitfalls & Failure Modes

> [!WARNING]
> **Critical Background-Task Traps:**
> - **Dual-Write on Enqueue:** Saving a `PENDING` job to Postgres and crashing before pushing to SQS leaves the job orphaned forever. Always use the Transactional Outbox pattern or enqueue first with a reconciliation sweeper.
> - **Visibility Timeout Shorter Than Execution Time:** If a job takes `90 s` but the SQS visibility timeout is `30 s`, three workers will execute the same job concurrently. Always set visibility timeouts above `p99` task duration or implement `30 s` heartbeats.

---

## ⚡ Pattern 6: Real-Time Updates

> 🧠 **Mental Model:** *Air traffic control radio towers linked by a shared intercom.* Every plane stays tuned to one local radio tower (`WebSocket Gateway`), which keeps a whiteboard of its local planes (`Map<UserID, Socket>`). When Tower 1 needs to reach a plane on Tower 2, it announces on the internal intercom (`Redis Pub/Sub`). If one plane's radio is jammed, Tower 2 drops old weather updates (`Bounded Outbound Ring Buffer`) rather than crashing the whole tower.

### 📊 Trigger Thresholds & Quantitative Inflection Points
- **Memory Per Connection (`C10K -> C10M`):** Kernel TCP send/receive buffers, file descriptors (`ulimit -n`), and application runtime state consume `2–10 KB` per connection in tuned Go/Rust gateways, and `30–64 KB+` per connection in Node.js or JVM runtimes. Holding `10,000,000` concurrent connections at `10 KB/conn` requires `~100 GB` of RAM just for socket state—mandating horizontal sharding across `100` gateway nodes at `100K` connections each.
- **SSE Browser Concurrency Limit:** Over HTTP/1.1, browsers cap concurrent connections per origin at `6`; HTTP/2 multiplexing raises this ceiling to `100+` streams over a single TCP connection.
- **Framing & Backpressure Bounds:** WebSockets add only `2–14 bytes` of binary framing overhead; every socket should be guarded by a `64–256` message bounded outbound ring buffer and a `~5 s` `SetWriteDeadline`.

### ⚙️ Exact Internal Mechanics

1. **WebSockets vs. Server-Sent Events (SSE):**
   - **SSE:** Unidirectional (server -> client) over standard HTTP. The native browser `EventSource` API automatically reconnects on drop and sends the `Last-Event-ID` header, enabling gapless replay without custom client code. Client-to-server actions use normal `POST` requests.
   - **WebSockets:** Full-duplex TCP upgrade (`101 Switching Protocols`) with minimal `2–14 byte` binary framing. Essential for high-frequency bidirectional workloads like chat, multiplayer gaming, and collaborative cursors.
2. **Semi-Stateful Gateways + Redis Pub/Sub Backplane:**
   Gateways maintain an in-memory routing table (`Map<UserID, Socket>`). Load balancers may use sticky sessions (consistent hashing or cookies) purely to avoid unnecessary TLS/WS handshakes, **never** as a correctness guarantee.
   - **Cross-Node Routing:** When User A (connected to Gateway 1) sends a message to `room_123`, Gateway 1 executes `PUBLISH chat:room_123 payload` on **Redis Pub/Sub**. All gateways subscribed to `chat:room_123` receive the frame, check their local socket map, and write to matching local clients (such as User B on Gateway 2).
   - **Durable Replay:** Redis Pub/Sub is fire-and-forget. If clients need guaranteed delivery of messages missed during a `10-second` tunnel disconnect, back the channel with **Redis Streams** or a message database keyed by monotonic `seq_id`.
3. **Backpressure Management:**
   A single slow mobile client on a congested 3G link can cause outbound TCP buffers to fill up in Gateway RAM, eventually OOM-killing the gateway and disconnecting `100,000` healthy users. Protect every socket with a **bounded outbound ring buffer** (`64–256` messages) and a strict `SetWriteDeadline` (`5 s`). When the buffer fills, either drop non-critical ephemeral frames (typing indicators, cursor moves) or close the socket and let the client perform a full state sync on reconnect.
4. **Reconnect Storms & Full Jitter:**
   If a gateway node restarts, `100,000` clients reconnecting simultaneously create a thundering herd that knocks over the auth and gateway tiers. Clients must use **Exponential Backoff with Full Jitter**:
   `sleep = random(0, min(MaxBackoff, Base * 2^attempt))`
   During planned deployments, drain gracefully: deregister from the load balancer, send a `reconnect_soon` control frame with randomized delay hints, wait for sockets to drain, and then terminate.

### 🧭 Architecture Flow & Step-by-Step Request Lifecycle

```mermaid
flowchart LR
    UA["📱 User A"] -->|"WS / SSE"| GW1["🗼 Gateway 1 (100K Conns)"]
    GW1 -->|"PUBLISH room:123"| Redis["📡 Redis Pub/Sub + Streams"]
    Redis -->|"Fan-Out"| GW2["🗼 Gateway 2 (100K Conns)"]
    GW2 -->|"64-256 Ring Buffer + 5s Deadline"| UB["📱 User B"]

    style GW1 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style GW2 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Redis fill:#fff3e0,stroke:#f57c00,color:#e65100
```

1. **Sharded Persistent Connection:** Clients establish WS/SSE connections to horizontally sharded gateways (`~100K` sockets per node).
2. **Local Routing Registration:** Each gateway stores `UserID -> Socket` in its local memory map and subscribes to relevant room channels on Redis.
3. **Cross-Node Publish:** User A sends a frame to Gateway 1, which publishes it to Redis Pub/Sub (and appends to Redis Streams if durable replay is required).
4. **Fan-Out & Local Delivery:** Subscribed Gateway 2 receives the broadcast, looks up User B in its local map, and pushes the frame into User B's `64–256` message bounded ring buffer.
5. **Backpressure & Jittered Recovery:** If User B's `5 s` write deadline trips, Gateway 2 drops ephemeral frames or disconnects cleanly; on reconnect, clients use Full Jitter and replay missed `seq_id`s.

### ⚖️ Trade-Off Comparison Table

| Protocol / Pattern | Direction | Proxy / LB Support | Auto-Reconnect | Best Use Case |
| :--- | :--- | :--- | :--- | :--- |
| **SSE** | ⚠️ Server -> Client | ✅ Standard HTTP/2 | ✅ Built-in (`Last-Event-ID`) | Live feeds, notifications, LLM token streaming |
| **WebSockets** | ✅ Full-Duplex (`2–14B`) | ⚠️ Needs L4/L7 WS upgrade | ⚠️ Manual (+ Full Jitter) | Chat, collaborative editing, multiplayer games |
| **Redis Pub/Sub** | ✅ Multi-Gateway Fan-Out | N/A (Backplane) | ❌ Fire-and-forget | Ephemeral low-latency routing across gateways |
| **Redis Streams / Kafka** | ✅ Durable Fan-Out | N/A (Backplane) | ✅ Offset / `seq_id` replay | Missed-message recovery on reconnect |

> [!TIP]
> **Interview Script / Senior Signal:**
> *"At ~10 KB per socket, 10 million concurrent connections require ~100 GB of buffer RAM, so I'll shard horizontally across 100 gateways at 100K connections each, using Redis Pub/Sub for cross-node fan-out and Redis Streams for `seq_id` reconnect replay. To prevent one slow client from OOM-killing a gateway, every socket gets a 64–256 frame bounded outbound queue with a 5s write deadline, and clients reconnect using exponential backoff with full jitter."*

### 🚨 Common Pitfalls & Failure Modes

> [!WARNING]
> **Critical Real-Time Traps:**
> - **Relying on Sticky Sessions for Correctness:** Pods crash and autoscale; you must always have a Pub/Sub backplane and `since_seq_id` catch-up logic on reconnect.
> - **Plain Exponential Backoff Without Jitter:** Synchronized retries at `T+2s`, `T+4s`, and `T+8s` repeatedly knock recovering gateways offline in waves.
> - **Unbounded Per-Socket Send Buffers:** Buffering messages indefinitely for slow 3G clients triggers gateway OOMs that drop `100K` healthy users at once.

---

## 🔄 Pattern 7: Multi-Step / Durable Workflows

> 🧠 **Mental Model:** *Booking a vacation package with a travel agent.* You cannot freeze the airline, hotel, and rental car databases inside one global lock (`2PC`). Instead, the agent books Flight (`T1`), Hotel (`T2`), and Car (`T3`) one by one. If the Car is sold out, the agent calls back to cancel Hotel (`C2`) and Flight (`C1`). Once you board the non-refundable flight (`Pivot Transaction`), there is no going back—only retrying forward (`Retriable Transactions`).

### 📊 Trigger Thresholds & Quantitative Inflection Points
- **Microservice Boundary Trigger:** Any business transaction spanning `>= 2` isolated databases or external third-party APIs (Stripe, Twilio, FedEx) where **2-Phase Commit (2PC)** is unacceptable because distributed coordinator locks destroy availability and throughput.
- **Outbox Polling vs. CDC:** Polling an `outbox` SQL table every `100 ms` wastes database CPU at scale. **Debezium CDC** tails the PostgreSQL WAL or MySQL binlog sequentially with `< 100 ms` latency and zero `SELECT` polling overhead.
- **Choreography vs. Orchestration Cutoff:** Event-driven choreography stays clean for `2–3` simple steps, then degrades into cyclic spaghetti at `4–5+` steps—where you should switch to an Orchestrator (Temporal or AWS Step Functions).

### ⚙️ Exact Internal Mechanics

1. **Solving Dual-Writes (Transactional Outbox + Debezium CDC):**
   Never write to a database and publish to Kafka in two separate network calls: if the process crashes or the network blips between them, you get either a lost event or a phantom event for a rolled-back row.
   - **Outbox:** Within the *exact same* local ACID transaction, `INSERT` the domain row (into `orders`) and `INSERT` the event payload (into `outbox`).
   - **CDC Relay (Debezium):** Tails the database transaction log (WAL/binlog) sequentially and streams new `outbox` rows to Kafka (`< 100 ms`) with guaranteed at-least-once delivery. Downstream consumers deduplicate using `event_id`.
2. **Saga Pattern, Pivot Transactions & Compensations:**
   A Saga decomposes a distributed transaction into sequential local ACID transactions (`T1 -> T2 -> T3`). If `T3` fails (e.g., inventory is out of stock), the Saga executes semantic-undo **compensating transactions** in reverse order (`C2 -> C1`, such as `RefundPayment` followed by `ReleaseReservation`).
   - **Pivot Transaction:** Every Saga has a point of no return (e.g., `CapturePayment` or settling a wire transfer). Steps *before* the pivot are **compensatable**; the pivot itself commits the business intent; steps *after* the pivot (e.g., `SendConfirmation`, `PrintLabel`) are **retriable** indefinitely with idempotency keys.
3. **Choreography vs. Orchestration:**
   - **Choreography:** Services react autonomously to domain events (`OrderCreated -> PaymentCaptured -> InventoryReserved`) with no central coordinator. Works well for `2–3` steps, but scatters failure logic at `4–5+` steps.
   - **Orchestration (Temporal / AWS Step Functions):** A durable workflow engine acts as a central state machine. It persists every step's state transition, manages long-lived durable timers (hours, days, or months), executes retries, and explicitly triggers compensating steps on failure.

### 🧭 Architecture Flow & Step-by-Step Request Lifecycle

```mermaid
flowchart LR
    OrderAPI["🛒 Order Service"] -->|"Single ACID TX"| DB["🗄️ Orders + Outbox"]
    DB -->|"Debezium WAL (<100ms)"| Kafka["📨 Kafka"]
    Kafka --> Orch["🧭 Orchestrator (Temporal / SFN)"]
    Orch -->|"1. Charge (Pivot)"| Pay["💳 Payment Service"]
    Orch -->|"2. Reserve (Fails)"| Inv["📦 Inventory Service"]
    Orch -.->|"Compensate: Refund"| Pay

    style DB fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
    style Kafka fill:#fff3e0,stroke:#f57c00,color:#e65100
    style Orch fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Inv fill:#ffebee,stroke:#d32f2f,color:#b71c1c
```

1. **Atomic Outbox Write:** Order Service writes the `orders` row and `outbox` event in a single local ACID transaction, eliminating dual-write races.
2. **WAL Log Tailing:** Debezium CDC tails the database WAL sequentially and publishes the outbox event to Kafka in `< 100 ms` with zero polling overhead.
3. **Durable State Machine Start:** Temporal or AWS Step Functions consumes the event and initializes a persisted workflow execution.
4. **Compensatable Steps & Pivot:** The orchestrator runs pre-pivot compensatable steps and executes the pivot step (`ChargePayment`).
5. **Reverse Compensation or Forward Retry:** Failure before/at the pivot triggers idempotent reverse compensations (`RefundPayment`, `ReleaseHold`); once past the pivot, downstream steps retry forward until completion.

### ⚖️ Trade-Off Comparison Table

| Approach | Coupling | Observability & Debugging | Failure / Rollback Handling | Best Use Case |
| :--- | :--- | :--- | :--- | :--- |
| **2-Phase Commit (2PC)** | ❌ Tight (locks across DBs) | ⚠️ Good | ✅ Automatic ACID rollback | Single-region, low-latency homogeneous DBs only |
| **Saga Choreography** | ✅ Very Low (event-driven) | ❌ Poor above `4` steps | ⚠️ Complex (distributed events) | Simple `2–3` step decoupled pipelines |
| **Saga Orchestration (Temporal/SFN)** | ⚠️ Moderate (central state) | ✅ Excellent (visual state graph) | ✅ Explicit compensations + durable timers | E-commerce checkout, onboarding, billing workflows |

> [!TIP]
> **Interview Script / Senior Signal:**
> *"To avoid distributed 2PC locks and dual-write bugs between Postgres and Kafka, I'll use the Transactional Outbox pattern tailed by Debezium CDC on the WAL. For the multi-service checkout flow, I'll use an Orchestration Saga in Temporal or Step Functions—explicitly separating compensatable steps before the payment pivot from idempotent retriable steps after it."*

### 🚨 Common Pitfalls & Failure Modes

> [!WARNING]
> **Critical Workflow Traps:**
> - **Non-Idempotent Compensations:** If a `RefundPayment` compensation times out and retries, it must not refund the customer twice. Every forward and compensating step requires an `idempotency_key`.
> - **Dirty Reads Across Sagas:** Because Sagas lack Isolation (`I` in ACID), a concurrent user can observe an intermediate `PENDING` or `RESERVING` state. Mitigate with semantic locks (`status = 'RESERVING'`) until the Saga completes.
> - **Unbounded Outbox Table Bloat:** The `outbox` table grows indefinitely unless Debezium-processed rows are periodically pruned or dropped via time-partitioned tables.

---

## 📍 Pattern 8: Proximity / Geospatial Search

> 🧠 **Mental Model:** *Folding a world map into numbered honeycomb tiles.* Scanning every driver's GPS pin (`WHERE lat BETWEEN ... AND lon BETWEEN ...`) is like reading every address in the phone book. Instead, tile the city with a honeycomb (`Uber H3`) or folding grid (`S2 / Geohash`) where every tile has a short ID. Finding nearby drivers simply means checking your tile and its 6 neighboring tiles (`gridDisk(cell, 1)`).

### 📊 Trigger Thresholds & Quantitative Inflection Points
Naive SQL queries (`WHERE lat BETWEEN min_lat AND max_lat AND lon BETWEEN min_lon AND max_lon`) cannot use a single 1D B-Tree index efficiently across two independent dimensions, forcing expensive full scans or index intersections.

- **Write-Heavy Moving Entities (Uber / Lyft):** `1,000,000` active drivers pinging GPS coordinates every `4 seconds` generates `250,000 write QPS`. Disk-backed R-Trees (PostGIS) thrash under constant page rebalancing; in-memory spatial cell indexing is mandatory.
- **Geohash Precision Reference (at the Equator, subject to `cos(lat)` polar distortion):**
  - Precision `5`: `4.89 km x 4.89 km` (`~23.9 km^2`) — city districts
  - Precision `6`: `1.22 km x 610 m` (`~0.74 km^2`) — neighborhoods
  - Precision `7`: `153 m x 153 m` — street segments
- **Uber H3 Resolution Reference (`16` resolutions `0–15`, aperture-7 subdivision, `12` pentagons per resolution):**
  - Resolution `6`: `36.1 km^2` (edge `3.2 km`) — surge pricing sectors
  - Resolution `7`: `5.16 km^2` (edge `1.2 km`) — default city clusters
  - Resolution `8`: `0.737 km^2` (edge `461 m`) — neighborhood demand bins
  - Resolution `9`: `0.105 km^2` (edge `174 m`) — dense urban matching
- **Google S2 Levels:** Maps the sphere onto a cube, then a quadtree, then a 1D **Hilbert curve** (`Levels 0–30`; `Level 13` is `~1.3 km^2`; `~2x` max global area distortion). Encodes cells as `64-bit` integers for contiguous B-Tree range scans.

### ⚙️ Exact Internal Mechanics

1. **R-Tree / PostGIS GiST:**
   Hierarchically groups 2D geometries into Minimum Bounding Rectangles (MBRs) on disk. Supports exact polygon containment (`ST_Contains`), complex intersections, and `ST_DWithin` combined with relational filters (`rating > 4.5 AND open_now = true`). Ideal for static or slowly changing Points of Interest (Yelp restaurants, delivery geofences).
2. **QuadTree (In-Memory):**
   Recursively splits a 2D bounding box into `4` quadrants whenever a node exceeds capacity `K` (`100–500` POIs). Naturally adapts resolution to dense urban cores versus sparse rural areas, but performs poorly for high-frequency moving objects due to constant node splits and locks.
3. **Geohash (Base32 Bit-Interleaving):**
   Alternately interleaves latitude and longitude binary bits into a Base32 string. Nearby points share a common string prefix, turning 2D proximity into a 1D prefix search.
   - **The Boundary Problem:** Two drivers `10 meters` apart on opposite sides of the Equator or Prime Meridian can have completely different Geohash prefixes. **Fix:** Always query the target cell **plus its 8 surrounding neighbors** (`3x3` grid).
4. **Uber H3 vs. Google S2:**
   - **Uber H3 (Hexagons):** Every hexagon has `6` neighbors that are all **equidistant** from the center (unlike squares, where diagonal neighbors are `1.414x` farther away). Calling `gridDisk(cell, k)` yields `7` cells for `k=1` and `19` cells for `k=2`, eliminating directional bias in radius expansion and surge-pricing heatmaps (at the cost of approximate parent-child nesting).
   - **Google S2 (Hilbert Curve):** Preserves **exact** hierarchical parent-child containment and maps 2D space onto a 1D Hilbert curve so nearby cells cluster together on disk in BigQuery, Spanner, or RocksDB (with `1.414x` square diagonal distortion).
5. **Redis `GEOADD` / `GEOSEARCH`:**
   Encodes `(lat, lon)` as a `52-bit` Geohash integer score inside a Redis **Sorted Set (`ZSET`)**, giving `O(log N)` in-memory updates (`GEOADD`) and fast radius/box queries (`GEOSEARCH`) for ephemeral moving entities when sharded by city or H3 Res `4–5` parent cell.

### 🧭 Architecture Flow & Step-by-Step Request Lifecycle

```mermaid
flowchart LR
    Workload{"📍 Geospatial Workload?"} -->|"Static POIs / Polygons"| PostGIS["🗄️ PostGIS GiST (R-Tree)"]
    Workload -->|"Moving Drivers (250K+ QPS)"| Mem{"⚡ In-Memory Engine?"}
    Mem -->|"Simple Radius"| RedisGeo["🔥 Redis GEOADD (City-Sharded)"]
    Mem -->|"Equidistant Rings / Surge"| H3["⬡ Uber H3 (Res 8-9 k-Ring)"]
    Mem -->|"Range Scans / Hierarchy"| S2["📐 Google S2 (64-bit Hilbert)"]

    style PostGIS fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
    style RedisGeo fill:#ffebee,stroke:#d32f2f,color:#b71c1c
    style H3 fill:#fff3e0,stroke:#f57c00,color:#e65100
    style S2 fill:#e1f5fe,stroke:#0288d1,color:#01579b
```

1. **Driver Telemetry Ingestion:** `1M` active drivers stream `(lat, lon)` every `4 s` (`250K write QPS`).
2. **In-Memory Spatial Hashing:** Ingestion hashes coordinates into Uber H3 Res `8/9` cells (or city-sharded Redis `GEOADD` ZSETs), bypassing disk R-Trees completely.
3. **Rider Proximity Request:** Rider requests nearby vehicles around `(lat, lon)`.
4. **Neighbor Ring Expansion:** The matcher computes the rider's H3 cell plus `gridDisk(cell, 1)` (`7` equidistant hexagons) or a `3x3` Geohash grid to eliminate border misses.
5. **Candidate Filtering & ETA Ranking:** Candidate driver IDs are fetched in `O(1)`/`O(log N)` from RAM and ranked by exact Haversine or road-network ETA.
6. **Static Polygon Routing:** Static geofences, restaurant zones, and SQL filters route separately to PostGIS GiST.

### ⚖️ Trade-Off Comparison Table

| Index / Engine | Update Speed | Complex Polygons | Boundary / Diagonal Distortion | Best Use Case |
| :--- | :--- | :--- | :--- | :--- |
| **PostGIS GiST (R-Tree)** | ❌ Slow (disk tree updates) | ✅ **Native & Exact** | ✅ None | Yelp POIs, delivery geofences, political boundaries |
| **Redis `GEOADD` (Geohash)** | ✅ Very Fast (`O(log N)` RAM) | ❌ No (points/radius only) | ⚠️ Needs `3x3` neighbor check | Live driver tracking (city-sharded) |
| **Uber H3** | ✅ `O(1)` cell hash | ⚠️ Approx (hex cover) | ✅ **Zero** (equidistant `6` neighbors) | Ride-hailing matching, surge heatmaps |
| **Google S2** | ✅ `O(1)` cell hash | ⚠️ Approx (quadtree cover) | ⚠️ Square diagonal (`1.414x`) | Hierarchical containment, DB range scans |

> [!TIP]
> **Interview Script / Senior Signal:**
> *"For static restaurant polygons and delivery geofences, I'll use PostGIS with a GiST R-Tree index. But for 1 million drivers pinging GPS every 4 seconds (250K write QPS), disk R-Trees will thrash—I'll hash coordinates in-memory into Uber H3 Resolution 8 or 9 cells (or city-sharded Redis `GEOADD` ZSETs) so radius matching becomes an `O(1)` `k-ring` cell lookup without diagonal distortion."*

### 🚨 Common Pitfalls & Failure Modes

> [!WARNING]
> **Critical Geospatial Traps:**
> - **Ignoring the Geohash Boundary Problem:** Querying only the user's single Geohash cell misses drivers `20 meters` away across a cell border. Always expand to the `3x3` neighborhood or H3 `gridDisk(cell, 1)`.
> - **Storing Live Driver Pings in Postgres/PostGIS:** Writing `250K` GPS updates per second into PostgreSQL will thrash the WAL and GiST index pages. Keep ephemeral coordinates in RAM/Redis/H3 shards and only persist trip start/end events or batched breadcrumbs.
> - **Unsharded Global Redis `GEOADD`:** Putting `5 million` global drivers into one Redis `ZSET` pins a single Redis core. Shard Redis Geo keys by city, region, or H3 Resolution `4–5` parent cell.

---

## 🎯 Pattern-Spotting Cheat Sheet

Use this quick mapping during the first 5 minutes of any 45-minute interview to translate prompt cues directly into your architectural blueprint:

| If the Prompt Says... | Primary Pattern | First-Line Mechanism | Scale-Out Upgrade |
| :--- | :--- | :--- | :--- |
| *"Read-heavy feed / URL shortener / 100:1 reads"* | **📖 Pattern 1: Scaling Reads** | Covering B-Tree + PgBouncer + Read Replicas | L2 Redis (`+-15%` jitter) + L1 RAM + Singleflight + Key Salting + CDN |
| *"IoT telemetry / 100K+ writes/s / bursty traffic"* | **✍️ Pattern 2: Scaling Writes** | Hash Sharding + 64-bit Snowflake IDs | Kafka Load Leveling (`acks=all`) + LSM-Tree (`W + R > N`) |
| *"Flash sale / Ticketmaster / double-booking / race"* | **🔒 Pattern 3: Dealing with Contention** | Optimistic CAS (`<100/s`) / `FOR UPDATE` | Virtual Waiting Room + Redis `SET NX EX` Hold + Short ACID Commit (+ Raft Fencing) |
| *"Video upload / Google Drive / 10 GB files"* | **📦 Pattern 4: Handling Large Blobs** | Single Pre-Signed `PUT` (`<= 5 GB`) | S3 Multipart (`5 MB–5 GB`, `10K` parts) + `SHA-256` Dedup + HLS/DASH CDN |
| *"PDF export / video transcode / > 30s timeout"* | **⏳ Pattern 5: Long-Running Tasks** | `202 Accepted` + `Location` + SQS | Idempotent Workers + `30 s` Heartbeats + DLQ + SSE / HMAC Webhooks |
| *"Chat app / live dashboard / collaborative cursors"* | **⚡ Pattern 6: Real-Time Updates** | SSE (`EventSource`) or WebSockets | Sharded Gateways (`100K/node`) + Redis Pub/Sub/Streams + Bounded Queues + Full Jitter |
| *"E-commerce checkout / 3 microservices + Stripe"* | **🔄 Pattern 7: Multi-Step Workflows** | Transactional Outbox + Debezium CDC | Orchestration Saga (Temporal/SFN) + Pivot & Compensations |
| *"Uber / Yelp / nearby drivers / delivery geofences"* | **📍 Pattern 8: Geospatial Search** | PostGIS GiST (static polygons) | City-sharded Redis `GEOADD` / Uber H3 (`k-ring`) / Google S2 (Hilbert) |

---

## 🔗 Pattern-to-Problem Practice Matrix (Direct Links)

Jump straight into the solved Greenfield and Brownfield problems in this repository that apply each pattern:

| Pattern | Greenfield Practice Problems | Brownfield Enhancement Scenarios |
| :--- | :--- | :--- |
| **📖 1. Scaling Reads** | [Bitly URL Shortener](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/01_core_infrastructure/01_Design_URL_Shortener_Bitly.md), [Twitter / X News Feed](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/02_social_and_feeds/02_Design_Twitter_X_News_Feed.md), [Gaming Leaderboard](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/02_social_and_feeds/01_Design_Gaming_Leaderboard.md) | [Scale Melting E-Commerce Monolith](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/06_brownfield_enhancements/01_Scale_Melting_Monolith_Ecommerce.md) |
| **✍️ 2. Scaling Writes** | [Rate Limiter](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/01_core_infrastructure/02_Design_Rate_Limiter.md), [Design Uber](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/05_realtime_and_geo/03_Design_Uber.md) | [Zero-Downtime DB Migration & Sharding](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/06_brownfield_enhancements/03_Zero_Downtime_DB_Migration_Sharding.md) |
| **🔒 3. Dealing with Contention** | [Design Ticketmaster](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/04_booking_and_commerce/01_Design_Ticketmaster.md), [Online Auction](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/04_booking_and_commerce/02_Design_Online_Auction.md) | [Harden Legacy API (Idempotency & Rate Limit)](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/06_brownfield_enhancements/08_Harden_Legacy_API_Rate_Limit_Idempotency.md) |
| **📦 4. Handling Large Blobs** | [Design Pastebin](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/03_media_and_storage/01_Design_Pastebin.md), [YouTube / Netflix](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/03_media_and_storage/02_Design_YouTube_Netflix.md), [Dropbox / Google Drive](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/03_media_and_storage/03_Design_Dropbox_Google_Drive.md) | — |
| **⏳ 5. Long-Running Tasks** | [Web Crawler](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/01_core_infrastructure/03_Design_Web_Crawler.md), [Notification System](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/02_social_and_feeds/03_Design_Notification_System.md), [YouTube / Netflix](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/03_media_and_storage/02_Design_YouTube_Netflix.md) | [Decouple Slow Third-Party Payments & Reports](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/06_brownfield_enhancements/04_Decouple_Sync_Third_Party_Payments_Webhooks.md) |
| **⚡ 6. Real-Time Updates** | [WhatsApp / Chat](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/05_realtime_and_geo/02_Design_WhatsApp_Chat.md), [Online Auction](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/04_booking_and_commerce/02_Design_Online_Auction.md), [Design Uber](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/05_realtime_and_geo/03_Design_Uber.md) | [Upgrade HTTP Polling Dashboard to Real-Time](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/06_brownfield_enhancements/06_Replace_Polling_With_Realtime_Updates.md) |
| **🔄 7. Multi-Step Workflows** | [Design Ticketmaster](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/04_booking_and_commerce/01_Design_Ticketmaster.md), [Notification System](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/02_social_and_feeds/03_Design_Notification_System.md) | [Extract Search via CDC](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/06_brownfield_enhancements/02_Extract_Search_From_Legacy_SaaS.md), [Decouple Payments via Outbox](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/06_brownfield_enhancements/04_Decouple_Sync_Third_Party_Payments_Webhooks.md) |
| **📍 8. Geospatial Search** | [Yelp / Nearby Places](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/05_realtime_and_geo/01_Design_Yelp_Nearby_Places.md), [Design Uber](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/05_realtime_and_geo/03_Design_Uber.md) | [Migrate On-Prem to Multi-Region Cloud](file:///c:/Repos/DSA_Master_Curriculum_v8/system-design/problems/06_brownfield_enhancements/05_Migrate_OnPrem_To_Cloud_Multi_Region.md) |
