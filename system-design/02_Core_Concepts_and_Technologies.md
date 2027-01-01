# Core Concepts & Key Technologies (In-Depth Interview Edition)

> **Reference Baseline:** Synthesized from *Hello Interview ("System Design in a Hurry")*, *Designing Data-Intensive Applications (DDIA)*, *MIT 6.824 / 6.5840 (Distributed Systems)*, and production cloud architecture limits.

This guide bridges technology-agnostic distributed systems principles ("the grammar") and the internal mechanics of flagship infrastructure ("the vocabulary"). In a Senior or Staff interview, naming a technology is never enough—you must justify **why** its internal data structures, failure modes, and scaling inflection points fit the workload better than the alternatives.

---

## 🧭 Quick-Jump Summary & Architecture Map

Use this index to jump straight to any concept, failure mode, or infrastructure deep dive:

| Section | Core Terminologies & Mental Models | Jump To |
| :--- | :--- | :--- |
| **0. Quantitative Baseline** | L1/RAM/NVMe/HDD latencies, Intra/Cross-AZ RTT, Cross-Region floor, Node TPS ceilings | [Jump to Section 0](#0-quantitative-baseline-numbers-every-senior-engineer-should-know) |
| **1.1 Networking & Protocols** | TCP CUBIC/BBR, HTTP/2 HoL Blocking, HTTP/3 QUIC 0-RTT & CID, SSE `Last-Event-ID`, WebSockets | [Jump to 1.1 Networking](#11-networking-tcpudp-http2-http3-quic-websockets-sse--long-polling) |
| **1.2 Load Balancing & Routing** | L4 DSR/Anycast ECMP, L7 Envoy, Consistent Hashing + 150 Vnodes, Shuffle Sharding | [Jump to 1.2 Load Balancing](#12-load-balancing-l4-vs-l7-consistent-hashing--shuffle-sharding) |
| **1.3 CAP, PACELC & Tail Latency** | PACELC (`PC/EC` vs `PA/EL`), Fan-out `p99` amplification, Hedged Requests, Little's Law | [Jump to 1.3 CAP & Tail Latency](#13-cap-pacelc--tail-latency-engineering) |
| **1.4 Consistency Models** | Linearizability, Sequential, Causal (Vector Clocks), Read-Your-Writes, Monotonic Reads | [Jump to 1.4 Consistency](#14-consistency-models) |
| **1.5 Replication & Transactions** | Semi-Sync WAL, Fencing Tokens, Quorums (`W + R > N`), Merkle Trees, Outbox + CDC, Saga | [Jump to 1.5 Replication & Sagas](#15-replication-topologies-fencing-tokens--distributed-transactions) |
| **1.6 Sharding & Distributed IDs** | Range vs. Hash, Celebrity Write Salting, GSI/LSI, Snowflake 64-bit vs. UUIDv7 | [Jump to 1.6 Sharding & IDs](#16-sharding-hot-partitions--distributed-ids) |
| **1.7 Caching & Probabilistic DS** | Cache-Aside/Write-Behind, W-TinyLFU, Singleflight, Bloom Filter, HLL, Count-Min Sketch | [Jump to 1.7 Caching & PDS](#17-caching-architectures--probabilistic-data-structures) |
| **2.1 SQL vs. NoSQL Engines** | PostgreSQL B-Tree/MVCC/WAL/PgBouncer vs. DynamoDB & Cassandra LSM-Tree/SSTable/Tombstones | [Jump to 2.1 Storage Engines](#21-postgresql-b-tree--mvcc--wal-vs-dynamodb--cassandra-lsm-tree) |
| **2.2 Redis Internals** | Single-Threaded Reactor, RDB CoW vs. AOF, 16,384 Hash Slots, `{hash_tags}`, `ZSET` SkipList | [Jump to 2.2 Redis](#22-redis-single-threaded-reactor-persistence-cluster-zset--lua) |
| **2.3 Messaging & Streaming** | Kafka Zero-Copy `sendfile()`, Consumer Rebalance, `acks=all`, RabbitMQ AMQP, SQS FIFO | [Jump to 2.3 Messaging](#23-messaging--event-streaming-kafka-vs-rabbitmq-vs-amazon-sqs) |
| **2.4 Object Storage & CDN** | Pre-signed Multipart Uploads, `immutable` Hashing, `stale-while-revalidate`, Origin Shield | [Jump to 2.4 S3 & CDN](#24-object-storage--edge-delivery-amazon-s3--cdn) |
| **2.5 Full-Text Search** | Lucene Inverted Index + FST, NRT `1s` Refresh, Segment Merges, `search_after`, Postgres GIN | [Jump to 2.5 Search](#25-full-text-search-elasticsearch-lucene-vs-postgresql-gin-fts) |
| **2.6 Distributed Coordination** | Raft / ZAB Majority Quorum, Ephemeral Sequential Watch Chains, etcd `NOSPACE` Ceiling | [Jump to 2.6 Coordination](#26-distributed-coordination-etcd--zookeeper-raft--zab) |
| **3–5. Flashcards, Cloud & Math** | Interview Trigger Matrix, AWS ↔ Azure ↔ OSS Mapping, 60-Second Capacity Drills | [Jump to 3. Flashcards](#3-quick-recall-interview-flashcard-table) · [4. Cloud Map](#4-cloud-native-service-mapping-aws--azure--open-source) · [5. Math Drills](#5-60-second-capacity-math-napkin-drills) |

---

## 📊 0. Quantitative Baseline: Numbers Every Senior Engineer Should Know

Back-of-the-envelope capacity estimation is only useful when anchored to physical hardware and network boundaries. Memorize these orders of magnitude so you can immediately spot impossible designs (for example, putting a cross-region synchronous quorum on a 50 ms SLA endpoint).

| Resource / Operation | Typical Latency / Throughput | Architectural Implication |
| :--- | :--- | :--- |
| **L1 / L2 Cache Reference** | ~0.5 ns / ~7 ns | CPU-bound hot loops; avoid pointer chasing across fragmented heap allocations. |
| **RAM (Main Memory) Read** | ~100 ns | ~1,000x slower than L1; in-process hash maps operate in sub-microsecond time. |
| **NVMe SSD Random 4 KB Read** | ~15–50 us (0.015–0.05 ms) | 150x–500x slower than RAM; sequential 1 MB NVMe read takes ~1 ms. |
| **Traditional HDD Seek** | ~10 ms | 100,000x slower than RAM; never place random disk I/O on user-facing hot paths. |
| **Intra-AZ Network RTT** | ~0.2–1 ms | Safe for synchronous microservice calls and local cache hops. |
| **Cross-AZ Network RTT (Same Region)** | ~1–2 ms | Synchronous replication (`acks=all`, Raft quorum) adds ~1–2 ms per write. |
| **Cross-Region RTT (US East <-> West)** | ~60–80 ms | Never place cross-region synchronous writes on a low-latency critical path. |
| **Cross-Continent RTT (US <-> Europe)** | ~100–150 ms | Hard speed-of-light floor (~10 ms per 1,000 km in fiber). |
| **TCP + TLS Handshake** | TCP: 1 RTT; TLS 1.3: +1 RTT; TLS 1.2: +2 RTTs | Reuse persistent connections via connection pools (gRPC, HTTP/2 keep-alive). |
| **Single Tuned PostgreSQL Node** | Up to ~50k TPS (~5k writes/sec/core) | Do not prematurely shard at 10k writes/sec; scale vertically and add read replicas first. |
| **Single Redis Instance** | 100k–150k ops/sec (~1 ms network RTT) | Single-threaded command loop saturates 1 CPU core around 100k–150k ops/sec. |
| **Single Kafka Broker** | Up to ~1M msgs/sec (~1–5 ms latency) | Achieved via sequential disk I/O, OS page cache, zero-copy `sendfile()`, and batching. |

---

## 🧱 Part 1: Deep-Dive Core Concepts

### 🌐 1.1 Networking: TCP/UDP, HTTP/2, HTTP/3 (QUIC), WebSockets, SSE & Long-Polling

> 🧠 **Mental Model:** Think of **HTTP/2 over TCP** as a **single-lane convoy** and **HTTP/3 (QUIC)** as a **multi-lane highway**. On a single-lane convoy, one stalled truck (a single dropped TCP packet) blocks every car behind it, even if they are heading to different destinations. On a multi-lane highway, each stream travels in its own independent lane—a breakdown in Lane A never stalls traffic in Lanes B or C.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 14}}}%%
flowchart LR
    classDef warn fill:#fff1f2,stroke:#be123c,color:#881337
    classDef ok fill:#ecfdf5,stroke:#047857,color:#064e3b
    classDef neutral fill:#eef4ff,stroke:#2563eb,color:#1e3a8a

    H2["🚗 HTTP/2 (TCP)"]:::neutral --> HoL["🛑 1 Dropped Packet<br/>Blocks Streams A, B & C"]:::warn
    H3["🛣️ HTTP/3 (QUIC/UDP)"]:::neutral --> S1["🛑 Stream A Pauses"]:::warn
    H3 --> S2["✅ Stream B Flows"]:::ok
    H3 --> S3["✅ Stream C Flows"]:::ok
```

#### Internal Mechanics & Inflection Points
- **TCP vs. UDP:** TCP provides a reliable, strictly ordered byte stream using a 3-way handshake (1 RTT), sequence numbers, cumulative ACKs, and congestion control (CUBIC or BBR). UDP is a connectionless datagram protocol with zero handshake, ordering, or retransmission guarantees.
- **HTTP/2 (over TCP):** Multiplexes many logical request/response streams over a single TCP connection using binary framing and HPACK header compression. **Fatal Flaw:** *Transport-layer Head-of-Line (HoL) Blocking*. Because TCP guarantees strict byte-stream ordering to the kernel socket buffer, a single dropped TCP packet stalls **all** multiplexed HTTP/2 streams on that connection until TCP retransmits and recovers the missing segment. This degradation becomes severe when packet loss exceeds ~1–2% (common on mobile cellular networks).
- **HTTP/3 (QUIC over UDP):** Re-implements stream multiplexing, congestion control, and TLS 1.3 encryption in user space on top of UDP.
  - *Independent Streams:* Packet loss on Stream A pauses only Stream A; Streams B and C continue delivering frames immediately.
  - *0-RTT Handshake:* Returning clients embed application data in the very first packet using cached cryptographic session tickets. Because 0-RTT packets can be replayed by an active network attacker, you must restrict 0-RTT strictly to **idempotent `GET` requests**.
  - *Connection Migration:* TCP identifies connections by the brittle 4-tuple `(Src IP, Src Port, Dst IP, Dst Port)`. QUIC replaces this with a cryptographically authenticated **Connection ID (CID)**, allowing a mobile client switching from Wi-Fi to 5G to keep active streams alive without re-handshaking.
- **Real-Time Delivery Protocols:**
  - *Long-Polling:* The client opens an HTTP request, and the server holds it open until new data arrives or a timeout (~30–60s) fires, at which point the client immediately reconnects. This creates high HTTP header and connection churn at scale.
  - *Server-Sent Events (SSE):* Unidirectional server-to-client push over standard HTTP (`Content-Type: text/event-stream`). The browser's native `EventSource` API automatically reconnects and sends `Last-Event-ID` to resume missed events. SSE multiplexes cleanly over HTTP/2 and works through standard L7 proxies without special upgrade handling.
  - *WebSockets:* Starts as an HTTP `GET` with `Upgrade: websocket` (`101 Switching Protocols`) and transitions into a persistent, full-duplex, binary/text framed TCP socket. Because connections are stateful, L7 load balancers require longer idle timeouts, and each server node must be tuned for high open file descriptor counts (~65k to 1M+ concurrent sockets depending on RAM and buffer sizes).

#### Trade-Off Comparison Table

| Protocol | Direction | Transport | HoL Blocking | Proxy / Firewall Friendliness | Best Use Case |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **HTTP/2** | Request/Response | TCP + TLS | ⚠️ Transport-level (TCP) | ✅ Excellent | Internal RPC (gRPC), standard web APIs |
| **HTTP/3 (QUIC)** | Request/Response | UDP + TLS 1.3 | ✅ None (per-stream) | ⚠️ Good (some corp firewalls block UDP/443) | Mobile clients, lossy networks, 0-RTT reads |
| **Long-Polling** | Simulated Push | HTTP/1.1 or 2 | ⚠️ Per-request churn | ✅ Excellent | Legacy fallback, infrequent state updates |
| **SSE** | Unidirectional (S -> C) | HTTP/1.1 or 2 | ✅ None over HTTP/2 | ✅ Excellent | LLM token streaming, live feeds, notifications |
| **WebSockets** | Full-Duplex (Bi-dir) | Raw TCP | ⚠️ TCP HoL | ⚠️ Moderate (stateful upgrade, sticky LB) | Chat, multiplayer gaming, collaborative editing |

> [!TIP]
> **Interview Script / Senior Signal:** *"For internal service-to-service calls, HTTP/2 with gRPC is our default, but for mobile clients on lossy cellular networks I'd enable HTTP/3 (QUIC) at the edge to eliminate TCP head-of-line blocking and survive Wi-Fi-to-5G handoffs via Connection IDs. For server-to-client feeds like live notifications or LLM streaming, I'll choose SSE over HTTP/2 rather than WebSockets to avoid stateful connection upgrade complexity—reserving WebSockets strictly for low-latency bidirectional workflows like chat or collaborative editing."*

> [!WARNING]
> **Common Pitfalls:** Choosing WebSockets for unidirectional feeds; enabling QUIC 0-RTT on non-idempotent mutations (`POST`/`DELETE`), exposing the API to replay attacks; forgetting to tune L7 proxy idle timeouts and OS file descriptor limits (`ulimit -n`) for persistent connections.

---

### ⚖️ 1.2 Load Balancing (L4 vs. L7), Consistent Hashing & Shuffle Sharding

> 🧠 **Mental Model:** **Consistent Hashing** is a **clock-face seating chart**. Guests (keys) sit at positions around a 12-hour clock and walk clockwise to the first open table (server). If a new table is placed at 4 o'clock, only the guests sitting between 3 and 4 o'clock move—everyone else stays put. **Virtual Nodes** give each server 150 small chairs scattered around the clock so no single server gets stuck with a giant empty wedge.

#### Internal Mechanics & Inflection Points
- **L4 Load Balancers (AWS NLB, IPVS, eBPF/Cilium):** Often fronted by **Anycast BGP + ECMP** (Equal-Cost Multi-Path) to spread traffic across multiple L4 nodes, they route packets at the TCP/UDP layer without terminating TLS. They forward traffic via NAT or **Direct Server Return (DSR)**, where backend servers respond directly to the client IP to bypass the load balancer on egress. L4 balancers hash the 4-tuple—or, for QUIC, inspect initial packet headers to hash the **Connection ID** so migrated mobile sessions still land on the same backend. They sustain tens of millions of packets per second with sub-millisecond overhead.
- **L7 Load Balancers (Envoy, NGINX, AWS ALB):** Terminate TCP and TLS, parse HTTP headers/paths/cookies, and maintain persistent upstream connection pools to backends (allowing HTTP/1.1 external clients to multiplex onto HTTP/2 internal pools). The trade-off is higher CPU usage for TLS termination and parsing, in exchange for path-based routing, rate limiting, canary splits, and circuit breaking.
- **Consistent Hashing with Virtual Nodes (Vnodes):**
  - *Why Naive Modulo Fails:* `hash(key) % N` remaps nearly 100% of keys whenever `N` changes by 1, triggering catastrophic cache misses or massive shard migrations.
  - *The Hash Ring:* Both servers and keys are hashed onto a `0` to `2^32 - 1` ring; each key is owned by the first server encountered moving clockwise. Adding or removing a node only moves `~1/N` of keys.
  - *Virtual Nodes:* With a small number of physical hosts, random placement creates uneven ring arcs (hotspots), and a single host crash dumps 100% of its load onto its immediate clockwise neighbor, risking cascading failure. Assigning **100–200 virtual nodes per physical server** scattered around the ring bounds load standard deviation to ~5–10% and spreads a failed host's traffic evenly across all surviving servers.
- **Shuffle Sharding (Blast-Radius Isolation):** Even with consistent hashing, a noisy neighbor or "poison pill" tenant that crashes its assigned worker can take down every other tenant sharing that worker. With **Shuffle Sharding**, if you have `N` total workers (e.g., 16) and assign each tenant a virtual shard of `K` workers (e.g., 2 or 3) derived deterministically from `hash(tenant_id)`, there are `C(16, 2) = 120` or `C(16, 3) = 560` unique combinations. Even if a bad tenant crashes all `K` of its workers, any other tenant has a tiny probability of overlapping on **all `K`** workers and automatically fails over to its healthy worker(s).

```text
Consistent Hash Ring (0 .. 2^32 - 1, clockwise walk)

             [S1_v1]
           /         \
    (k1) -+           +- (k2 -> S2_v1)
          |           |
   [S2_v2]             [S2_v1]
          |           |
           \         /
             [S1_v2]

  * k1 walks clockwise -> lands on S1_v1 (Shard 1)
  * k2 walks clockwise -> lands on S2_v1 (Shard 2)
  * 100-200 vnodes/host keeps load std dev within ~5-10%
```

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}}}%%
flowchart LR
    C["🌐 Client Traffic"] --> L4["⚡ L4 Load Balancer<br/>(NLB / DSR / DDoS)"]
    L4 --> L7["🛡️ L7 Proxy Fleet<br/>(Envoy / TLS / Auth)"]
    L7 --> CH["🔄 Consistent Hash Ring<br/>(150 Vnodes / Host)"]
    CH --> S1["📦 Shard A<br/>(Tenant 1, 2)"]
    CH --> S2["📦 Shard B<br/>(Tenant 1, 3)"]
    CH --> S3["📦 Shard C<br/>(Tenant 2, 3)"]

    style C fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style L4 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style L7 fill:#ede7f6,stroke:#5e35b1,color:#311b92
    style CH fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style S1 fill:#f5f5f5,stroke:#616161,color:#212121
    style S2 fill:#f5f5f5,stroke:#616161,color:#212121
    style S3 fill:#f5f5f5,stroke:#616161,color:#212121
```

> [!TIP]
> **Interview Script / Senior Signal:** *"We'll place an L4 NLB at the edge for raw packet throughput and DDoS absorption, feeding an L7 Envoy fleet for TLS termination, rate limiting, and connection pooling. Behind L7, stateful caches will route via Consistent Hashing with ~150 virtual nodes per host so scaling only moves `1/N` of keys. For multi-tenant worker pools where a poison-pill query could crash a node, we can layer Shuffle Sharding on top so no single tenant can take down another tenant's entire redundancy group."*

---

### 🧩 1.3 CAP, PACELC & Tail Latency Engineering

> 🧠 **Mental Model:** **PACELC** is **two cashiers with a walkie-talkie**. When the radio dies (**Partition**), you either freeze the register until the radio works again (**CP**) or keep ringing up customers and sort out inventory conflicts tonight (**AP**). When the radio works fine (**Else**), you still have a choice: wait for the other cashier to confirm every single scan (**EC**) or shout the totals over every few minutes so the line moves fast (**EL**).

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 14}}}%%
flowchart TD
    classDef dec fill:#eef4ff,stroke:#2563eb,color:#1e3a8a
    classDef cp fill:#f3e5f5,stroke:#4f46e5,color:#312e81
    classDef ap fill:#ecfdf5,stroke:#047857,color:#064e3b

    P{"⚡ Network<br/>Partition?"}:::dec
    P -->|"Yes (P)"| PC["🔒 CP: Reject Stale<br/>(etcd, Spanner, Postgres)"]:::cp
    P -->|"Yes (P)"| PA["✅ AP: Serve Always<br/>(Cassandra, DynamoDB)"]:::ap
    P -->|"No (Else)"| EC["🔒 EC: Pay Quorum RTT<br/>(Strong Consistency)"]:::cp
    P -->|"No (Else)"| EL["⚡ EL: Reply Locally<br/>(Low Latency)"]:::ap
```

#### Internal Mechanics & Inflection Points
- **CAP Theorem:** In a distributed system, network partitions (**P**) are a physical inevitability—you cannot opt out of P. When a partition occurs, you must choose between **Consistency (C)** (linearizability: every read returns the most recent write or fails with an error) and **Availability (A)** (every non-failing node returns a non-error response, even if stale).
- **PACELC Theorem (Abadi):** Extends CAP to normal, unpartitioned operation: *If there is a Partition (P), trade off Availability (A) vs. Consistency (C); Else (E), trade off Latency (L) vs. Consistency (C).*
  - **PA/EL** (DynamoDB eventual reads, Cassandra default): Prioritizes availability during partitions and low latency during normal operation via asynchronous replication.
  - **PC/EC** (PostgreSQL synchronous replicas, etcd, ZooKeeper, Google Spanner): Rejects writes or reads on minority partitions and pays cross-AZ or cross-region quorum RTT (~1–2 ms intra-region, ~60–100 ms cross-region) even when healthy.
  - **PA/EC** (Tunable consistency stores configured for strong reads normally, or falling back under partition): Balances normal-case correctness with partition survival.
- **Tail Latency (`p99` / `p99.9`) & Fan-Out Amplification:** In microservice architectures, a single user request often fans out to `M` downstream shards or services in parallel. If each backend has a `p99` latency of 100 ms (1% chance of being slow) and a request fans out to `M = 100` backends, the probability that **at least one** backend is slow is `1 - (0.99)^100 = 63.4%`. Your `p99` becomes the caller's median!
  - *Mitigations:* **Hedged Requests** (if a read takes longer than the `p95` threshold, fire a duplicate request to another replica and take whichever returns first, capping extra load at ~5%), **Circuit Breakers** to fail fast on degraded dependencies, **Adaptive Concurrency Limits** (AIMD / Vegas algorithms that dynamically shrink in-flight limits when `RTT` rises above baseline), and **Little's Law (`L = lambda * W`)** to size thread pools and enforce bounded queues with **load shedding** (`429`/`503`) before latency spirals.

> [!TIP]
> **Interview Script / Senior Signal:** *"Network partitions are rare, so the day-to-day architectural decision is really the 'E' in PACELC: Latency versus Consistency. For our payment ledger, we are strictly PC/EC—we'll pay the 2 ms cross-AZ quorum RTT to guarantee zero double-spends. For social feed counters, we are PA/EL. Also, because this endpoint fans out to 20 shards, a 1% slow shard causes ~18% tail-latency hits at the aggregator, so we'll use hedged requests on idempotent reads after the p95 mark."*

> [!WARNING]
> **Common Pitfalls:** Claiming "we choose CA" (impossible over an unreliable network); applying CAP globally instead of per-endpoint or per-table; ignoring fan-out tail-latency amplification.

---

### 🔒 1.4 Consistency Models

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 14}}}%%
flowchart LR
    classDef strong fill:#f3e5f5,stroke:#4f46e5,color:#312e81
    classDef mid fill:#eef4ff,stroke:#2563eb,color:#1e3a8a
    classDef fast fill:#ecfdf5,stroke:#047857,color:#064e3b

    L["🔒 Linearizable<br/>(Highest Latency)"]:::strong --> S["📋 Sequential"]:::strong
    S --> C["🔗 Causal<br/>(A before B)"]:::mid
    C --> R["👤 Read-Your-Writes<br/>(LSN / Sticky)"]:::fast
    R --> E["⚡ Eventual<br/>(Lowest Latency)"]:::fast
```

#### Hierarchy (Strongest to Weakest)
1. **Linearizability (External / Strong Consistency):** The system behaves as if there is a **single copy** of the data. Every operation takes effect atomically at a single point in real time between its invocation and its completion. Once a write returns success, *all* subsequent reads globally see that value. Requires consensus (Raft/Paxos) or synchronous single-leader reads.
2. **Sequential Consistency:** All nodes observe all operations in the **same global total order**, and each individual client's operations appear in program order—but there is **no real-time recency guarantee**. Client B may read an older value even after Client A's write finished in wall-clock time, provided all nodes agree on that logical ordering.
3. **Causal Consistency:** Preserves **happens-before** relationships (for example, Comment B replying to Post A is never visible before Post A appears). Concurrent, causally unrelated operations may be observed in different orders by different nodes. Implemented using **Lamport Timestamps** or **Vector Clocks** without global consensus locks.
4. **Client-Centric Guarantees (Masking Replication Lag):**
   - *Read-Your-Writes:* A user always sees their own mutations immediately. Implemented by routing the user's reads to the primary leader for `~T` seconds after a write, or by passing a monotonic Log Sequence Number (LSN) / timestamp watermark so replicas wait until they catch up to that LSN.
   - *Monotonic Reads:* Once a user observes state at version `t`, subsequent reads never regress to `< t` (preventing "time travel" when bouncing between replicas with different lag). Implemented via sticky routing to the same replica per session.
5. **Eventual Consistency:** If writes cease, all replicas eventually converge to the same state, with no upper bound on staleness.

| Consistency Model | Core Guarantee | Typical Implementation | Latency / Availability Cost |
| :--- | :--- | :--- | :--- |
| **Linearizability** | Global real-time recency (single-copy illusion) | Raft/Paxos quorum or single-leader sync read | ⚠️ High (`1–2 ms` intra-AZ; `60+ ms` cross-region) |
| **Sequential** | Same global order for all nodes; no wall-clock recency | Ordered log / total-order broadcast | ⚠️ Moderate (coordination required) |
| **Causal** | Preserves happens-before (`A -> B`) | Lamport Timestamps / Vector Clocks | ✅ Low (partition-tolerant, no global lock) |
| **Read-Your-Writes** | User always sees their own mutations | Sticky primary window or LSN watermark wait | ✅ Low (only affects recent writer) |
| **Eventual** | Replicas converge asynchronously after writes stop | Async WAL / gossip / anti-entropy | ✅ Lowest (maximum availability) |

> [!TIP]
> **Interview Script / Senior Signal:** *"We don't need expensive global linearizability for user profile edits—we only need Read-Your-Writes consistency. By tracking a client's last-write LSN watermark (or pinning their reads to the primary for 5 seconds post-edit), the user never sees their own update vanish while 99% of read traffic still scales out to cheap async read replicas."*

> [!WARNING]
> **Common Pitfalls:** Confusing **Linearizability** (single-object real-time recency) with **Serializability** (multi-object ACID transaction isolation); promising "strong consistency" while serving reads from asynchronous replicas.

---

### 🔄 1.5 Replication Topologies, Fencing Tokens & Distributed Transactions

> 🧠 **Mental Model:** A **Quorum (`W + R > N`)** is an **overlapping sticky-note committee**. Suppose there are `N = 3` clerks. Every time a value changes, you write it on sticky notes and hand it to `W = 2` clerks. Whenever someone asks for the latest value, they ask `R = 2` clerks and pick the highest version number. Because `2 + 2 > 3`, at least one clerk in the reading group is guaranteed to hold the newest sticky note.

#### Internal Mechanics & Inflection Points
- **Single-Leader (Primary-Replica):**
  - *Asynchronous:* Primary commits locally and streams the Write-Ahead Log (WAL) asynchronously. Zero write-latency penalty, but exposes a **data-loss window** if the primary dies unrecoverably and causes **replication lag** on reads.
  - *Semi-Synchronous:* Primary waits for **at least 1** replica to flush the WAL to disk/memory before ACKing the client (~1–2 ms cross-AZ). This prevents data loss on single-node failure without stalling on the slowest replica.
  - *Synchronous:* Waits for all replicas; a single dead or GC-paused replica halts all cluster writes.
  - *Split-Brain & Fencing Tokens:* If an old leader experiences a long JVM/GC pause or network partition and a new leader is elected, the old leader may wake up and still issue writes thinking it is primary. **Fix:** The coordination service issues a monotonically increasing **Fencing Token** (epoch/term number) with every leadership lease, and the storage engine rejects any write carrying a token older than the highest token it has already seen.
- **Multi-Leader:** Multiple nodes accept writes (typically 1 leader per geographic region to give users ~10 ms local writes). **Hard Problem:** Concurrent write conflicts. Resolved via **Last-Write-Wins (LWW)** (dangerous because NTP clock skew silently drops writes), **CRDTs** (Conflict-Free Replicated Data Types such as G-Counters and OR-Sets that merge mathematically), or custom application merge hooks.
- **Leaderless Quorums (Dynamo-Style: Cassandra, Riak):**
  - The client or coordinator writes to `W` nodes and reads from `R` nodes out of `N` total replicas.
  - **Strict Quorum (`W + R > N`, e.g., `N=3, W=2, R=2`):** Guarantees at least one overlapping node holds the latest write.
  - **Read Repair & Anti-Entropy:** During a read, the coordinator compares version timestamps from `R` nodes, returns the newest value, and asynchronously writes it back to stale replicas. Background **Merkle Trees** (hash trees of key ranges) efficiently detect and sync divergent partitions without transferring entire tables.
  - **Sloppy Quorum & Hinted Handoff:** During a partition where fewer than `W` home replicas are reachable, writes are accepted by *non-home* reachable nodes with a "hint" header and handed back once the home nodes recover.

> [!IMPORTANT]
> **Quorum Invariant Caveat:** Even with `W + R > N`, stale reads can still occur during concurrent writes, when **Sloppy Quorums / Hinted Handoff** are enabled (which break strict overlap until handoff finishes), or if a node holding the newest write crashes and is replaced before anti-entropy repair completes.

- **Distributed Transactions: Transactional Outbox & Saga Pattern:**
  - *Why 2PC Fails at Scale:* Two-Phase Commit (`2PC`) holds locks across network boundaries while waiting on a coordinator, killing throughput and availability if the coordinator crashes.
  - *Transactional Outbox:* When a service updates its local database and must also publish a Kafka event, doing both without 2PC risks dual-write inconsistency (DB commits, Kafka fails). **Fix:** Insert the domain row **and** an `outbox_events` row in the **same local ACID transaction**. A separate relay (polling or CDC via Debezium reading the WAL) reliably publishes the outbox row to Kafka with at-least-once delivery.
  - *Saga Pattern:* Breaks a cross-service transaction into a sequence of local ACID transactions (`T1 -> T2 -> T3`). If `T3` fails, the system executes **compensating transactions** (`C2 -> C1`) to semantically undo prior steps. Use **Choreography** (event-driven) for simple 2–3 step flows, and **Orchestration** (central state machine like Temporal) for complex workflows with branching, retries, and visibility.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}}}%%
flowchart LR
    WC["✍️ Write (W=2)"] --> N1["🗄️ Node 1 (v2)"]
    WC --> N2["🗄️ Node 2 (v2)<br/>✅ Overlap"]
    N2 --> RC["📖 Read (R=2)<br/>Returns v2"]
    N3["🗄️ Node 3 (v1 stale)"] --> RC
    RC -.->|"🔄 Async Read Repair (v2)"| N3

    style WC fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style N1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style N2 fill:#fff8e1,stroke:#f57f17,color:#e65100
    style N3 fill:#ffebee,stroke:#c62828,color:#b71c1c
    style RC fill:#ede7f6,stroke:#5e35b1,color:#311b92
```

#### Replication Trade-Off Comparison Table

| Replication Topology | Write Latency | Write Throughput | Conflict Risk | Primary Failure Mode |
| :--- | :--- | :--- | :--- | :--- |
| **Single-Leader (Async)** | ✅ Low (local) | ⚠️ Bounded by 1 leader | ✅ None | ❌ Data loss on failover; replication lag |
| **Single-Leader (Semi-Sync)** | ⚠️ +1–2 ms (cross-AZ) | ⚠️ Bounded by 1 leader | ✅ None | ⚠️ Split-brain without fencing tokens |
| **Multi-Leader** | ✅ Low (multi-region) | ✅ High (scales per region) | ❌ High (concurrent edits) | ❌ Silent data loss via LWW clock skew |
| **Leaderless (`W + R > N`)** | ⚠️ +1–2 ms (quorum) | ✅ High (no single bottleneck) | ⚠️ Moderate (LWW / siblings) | ⚠️ Sloppy quorum breaks strict read guarantees |

> [!TIP]
> **Interview Script / Senior Signal:** *"For cross-service workflows like Order -> Payment -> Inventory, I'll avoid distributed 2PC locks and use an Orchestrated Saga backed by the Transactional Outbox pattern. Each service commits its state change and outbox event in a single local ACID transaction, and Debezium streams the WAL to Kafka so we never suffer from dual-write drift."*

---

### 🗂️ 1.6 Sharding, Hot Partitions & Distributed IDs

#### Internal Mechanics & Inflection Points
- **Premature Sharding Anti-Pattern:** A single tuned PostgreSQL node handles **~50k TPS** and several terabytes of NVMe storage. Shard only when **write QPS**, **storage (>2–4 TB)**, or **data-residency laws** exceed a single node's vertical ceiling.
- **Range Partitioning:** Keys are sorted lexicographically (`[A-C]`, `[D-F]`, or monthly time buckets). **Pro:** Fast range scans (`WHERE ts BETWEEN t1 AND t2`). **Con:** Monotonically increasing or timestamp keys concentrate 100% of writes onto the newest partition (**write hotspot**).
- **Hash Partitioning:** `hash(shard_key)` maps keys uniformly across partitions. **Pro:** Eliminates monotonic write hotspots. **Con:** Destroys range locality—range queries must scatter-gather across **all** shards.
- **Hot Partitions & Write Salting:** Even hash partitioning fails when a single celebrity key (`user_id = 123`) receives millions of writes. **Fix (Write Salting):** Append a random suffix `0..K-1` (e.g., `123_0` through `123_19`) on writes, spreading load across `K` shards. **Trade-off:** Reads must fan out to all `K` suffixes and merge results.
- **Resharding Strategies:**
  1. *Fixed Number of Partitions (Kafka, Elasticsearch, Riak):* Pre-allocate far more logical partitions than physical nodes (e.g., 1,024 partitions across 16 nodes = 64 each). Scaling out simply transfers whole partitions to new nodes without changing the hash function.
  2. *Dynamic Partitioning (HBase, DynamoDB):* Automatically splits a partition in half when it crosses a size threshold (e.g., 10 GB) and merges underutilized ones. Empty tables require pre-splitting to avoid an initial single-node bottleneck.
  3. *Partitioning Proportional to Nodes (Cassandra):* Each physical node owns a fixed number of virtual node ranges; new nodes split existing ranges evenly.
- **Distributed ID Generation (Snowflake vs. UUIDv7 vs. ULID):** Auto-increment primary keys leak business volume and fail across sharded databases. **Snowflake IDs** pack **64 bits** into a time-sortable integer: `1 bit` sign (0) + `41 bits` millisecond timestamp (~69 years) + `10 bits` datacenter/worker ID (1,024 nodes) + `12 bits` per-ms sequence (4,096 IDs/ms/node = ~4M IDs/sec/node). **Gotcha:** NTP clock drift backward can generate duplicate IDs; workers must wait out small backward drifts or fail/rotate worker IDs if drift exceeds a threshold.

| ID Strategy | Size | Time-Sortable? | Coordination Needed? | Best Use Case |
| :--- | :---: | :---: | :--- | :--- |
| **Auto-Increment (`BIGINT`)** | 64-bit | ✅ Strict | ❌ Single DB bottleneck | Single-node monolithic relational tables |
| **UUIDv4 (Random)** | 128-bit | ❌ Random | ✅ None | Stateless tokens; **avoid** as clustered B-Tree PK (causes page splits) |
| **UUIDv7 / ULID** | 128-bit | ✅ Millisecond | ✅ None | Sharded DBs where 128-bit UUID compatibility + B-Tree locality matter |
| **Snowflake ID** | 64-bit | ✅ Millisecond | ⚠️ Worker ID lease | High-throughput distributed systems needing compact 64-bit integers |

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 14}}}%%
flowchart LR
    classDef b fill:#eef4ff,stroke:#2563eb,color:#1e3a8a
    classDef t fill:#ecfdf5,stroke:#047857,color:#064e3b
    classDef w fill:#fffbeb,stroke:#b45309,color:#78350f
    classDef s fill:#f3e5f5,stroke:#4f46e5,color:#312e81

    Sign["1 bit<br/>Sign (0)"]:::b --- TS["41 bits<br/>Unix ms (~69 yrs)"]:::t
    TS --- Worker["10 bits<br/>DC / Worker (1,024)"]:::w
    Worker --- Seq["12 bits<br/>Seq / ms (4,096)"]:::s
```

> [!TIP]
> **Interview Script / Senior Signal:** *"We'll generate primary keys using 64-bit Snowflake IDs so records are globally unique without coordinator round-trips and remain roughly time-sorted for B-Tree locality. For sharding, we'll hash on `tenant_id` across 1,024 fixed logical partitions, and if a mega-tenant creates a hot shard, we can salt its key with a `0..9` suffix on writes and scatter-gather on reads."*

---

### ⚡ 1.7 Caching Architectures & Probabilistic Data Structures

#### Caching Patterns & Eviction Policies
- **Cache-Aside (Lazy Loading):** Application checks cache -> on miss, reads DB -> writes to cache with TTL. Most resilient (a cache outage degrades to DB rather than failing writes), though concurrent read-miss + write can leave stale data until TTL expires.
- **Read-Through / Write-Through:** A cache provider sits inline. Write-Through updates cache and DB synchronously, keeping reads fresh at the cost of higher write latency and cold-data cache pollution.
- **Write-Behind (Write-Back):** Application writes to cache, which asynchronously batches and flushes dirty keys to the DB. Delivers ultra-fast writes and write-coalescing (ideal for view counters), **but risks permanent data loss** if a cache node crashes before flushing.
- **Eviction:** **LRU** (`O(1)` doubly-linked list + hash map) is vulnerable to **scan pollution** where a one-off batch job evicts the hot working set. **LFU** tracks access frequency to resist scans, but old popular items linger unless aged. **W-TinyLFU** (used in Java's Caffeine) combines a small admission window with a Count-Min Sketch frequency filter and segmented LRU for near-optimal hit rates.

#### Production Failure Modes & Mitigations

| Failure Mode | Exact Mechanism | Mitigation & Verdict |
| :--- | :--- | :--- |
| **Cache Stampede (Thundering Herd)** | ❌ A hot key expires, causing thousands of concurrent requests to miss and hammer the DB simultaneously. | ✅ **Singleflight** (in-process request coalescing: 1 goroutine/thread queries the DB while concurrent callers await the same future) + **Probabilistic Early Expiration (XFetch)**. |
| **Cache Penetration** | ❌ Queries for **non-existent keys** (`id = -1`) miss the cache *and* miss the DB on every single request. | ✅ **Bloom Filter** in front of the cache (0% false negatives; rejects non-existent keys in RAM) + **Negative Caching** (store a `NULL` sentinel with a short 30–60s TTL). |
| **Cache Avalanche** | ❌ A massive batch of keys expires at the exact same second (or the cache cluster restarts), flooding the DB. | ✅ **TTL Jitter** (`base_ttl + rand(0, 10%)`) + **Multi-Tier Caching** (L1 in-process + L2 Redis) + **Circuit Breakers**. |

```mermaid
%%{init: {"sequence": {"mirrorActors": false}}}%%
sequenceDiagram
    participant R1 as "⚡ Req 1 (Miss)"
    participant R2 as "⚡ Req 2 (Miss)"
    participant R3 as "⚡ Req 3 (Miss)"
    participant SF as "🛡️ Singleflight (Coalescer)"
    participant DB as "🐘 Database"

    R1->>SF: "Get(hot_key)"
    R2->>SF: "Get(hot_key)"
    R3->>SF: "Get(hot_key)"
    Note over SF: "Deduplicates 3 misses into 1 flight"
    SF->>DB: "SELECT * FROM items WHERE id = ?"
    DB-->>SF: "Row Data (1 query)"
    SF-->>R1: "200 OK (Shared Result)"
    SF-->>R2: "200 OK (Shared Result)"
    SF-->>R3: "200 OK (Shared Result)"
```

#### Probabilistic Data Structures (Memory-Bounded Scale)
- **Bloom Filter:** A bit array of `m` bits paired with `k` hash functions. Checks set membership in `O(k)` time and tiny RAM (e.g., ~1.2 bytes per item for a 1% false-positive rate). Guarantees **0% false negatives** (if it says "not present", the key definitely does not exist), making it ideal for SSTable read skipping and cache penetration defense. Standard Bloom filters do not support deletions (use a Counting Bloom Filter if deletes are required).
- **HyperLogLog (HLL):** Estimates the cardinality (number of unique elements) of massive streams using **~12 KB of fixed memory** with a standard error of **~0.81%**. Instead of storing millions of `user_id` strings in a `SET` (gigabytes of RAM), HLL hashes items and tracks the maximum number of leading zeros observed across registers (`PFADD` / `PFCOUNT` in Redis).
- **Count-Min Sketch (CMS):** A 2D matrix of `d` hash rows by `w` counters used to estimate **item frequencies (Heavy Hitters / Top-K)** in `O(1)` time and fixed sub-megabyte memory. Never underestimates counts (only overestimates due to hash collisions), making it ideal for DDoS IP detection, trending hashtags, and **W-TinyLFU** cache admission filters.

> [!TIP]
> **Interview Script / Senior Signal:** *"To shield PostgreSQL from cache-miss spikes, we'll combine TTL jitter (`±10%`) to prevent avalanches, per-instance Singleflight coalescing so only one thread fetches a hot expired key, and negative caching with a 60-second TTL—or an in-memory Bloom Filter—to block penetration attacks. And for unique daily visitor counts, we'll use Redis HyperLogLog (`PFADD`) to get ~99% accuracy in 12 KB per day instead of burning gigabytes on exact `SET`s."*

---

## 🛠️ Part 2: Deep-Dive Key Technologies

### 🐘 2.1 PostgreSQL (B-Tree / MVCC / WAL) vs. DynamoDB & Cassandra (LSM-Tree)

> 🧠 **Mental Model:** A **B-Tree** is like **editing a printed encyclopedia in place**—you flip to the exact page, erase a line, and rewrite that 8 KB page on disk, which is super fast to read later but causes random disk I/O and page splits on heavy writes. An **LSM-Tree** is like **jotting notes sequentially on a scratchpad** (MemTable + CommitLog) and publishing a sorted digest overnight (SSTable flush + Compaction)—writes are blazingly fast sequential appends, while reads occasionally check multiple digests.

#### PostgreSQL Internals & Thresholds
- **B-Tree Indexes:** Balanced tree of 8 KB pages. Sequential inserts (`SERIAL` / `BIGINT` / timestamp) cause **rightmost leaf page contention** under high concurrency as threads contend for buffer locks on the same rightmost page during splits.
- **MVCC (Multi-Version Concurrency Control):** Updates never overwrite rows in place; PostgreSQL stamps the old tuple's `xmax` and appends a new tuple version with `xmin`. Readers never block writers. **Cost:** Dead tuples accumulate, causing **table and index bloat**. Background `AUTOVACUUM` must reclaim dead tuples; if it falls behind under heavy `UPDATE` churn, query latency degrades and **Transaction ID (XID) wraparound** (at 2 billion transactions) can force an emergency read-only shutdown.
- **WAL (Write-Ahead Logging):** Changes append sequentially to the WAL before modifying dirty pages in `shared_buffers`. If `max_wal_size` is undersized, frequent checkpoints trigger **checkpoint I/O spikes**.
- **Process-Per-Connection & PgBouncer:** PostgreSQL forks an OS process per client connection (~5–10 MB RAM plus `work_mem`). Beyond ~300–500 active connections, OS context-switching and memory pressure degrade throughput. **Fix:** Deploy **PgBouncer** in **Transaction Pooling** mode to multiplex 10,000+ application connections onto ~50–100 backend DB connections.

#### DynamoDB & Cassandra (LSM-Tree) Internals & Thresholds
- **LSM-Tree Write Path:** Writes append sequentially to an on-disk **CommitLog** (durability) and an in-memory sorted **MemTable** (SkipList or Red-Black tree). Zero random disk seeks yield massive write throughput. Once the MemTable reaches its threshold (64–128 MB), it flushes asynchronously to disk as an immutable **SSTable (Sorted String Table)**.
- **LSM-Tree Read Path:** Queries check the MemTable first, then scan SSTables from newest to oldest using per-SSTable **Bloom Filters** (skipping files that cannot contain the key) and **Sparse Indexes**. Reads are slower than B-Trees if uncompacted SSTables accumulate (**read amplification**).
- **Compaction:** Background workers merge SSTables, retaining only the latest key versions and purging old data. *Size-Tiered Compaction (STCS)* favors write-heavy workloads but requires ~50% free disk headroom for large merges. *Leveled Compaction (LCS)* enforces strict level size ratios (10x per level), bounding read amplification and space overhead (~10%) at the cost of higher background write I/O.
- **Tombstones:** Because SSTables are immutable, deletes write a **tombstone** marker. Reads must scan past tombstones until compaction physically purges them (after `gc_grace_seconds`). Delete-heavy or short-TTL workloads cause **tombstone bloat**, high GC pauses, and Cassandra's `TombstoneOverwhelmingException` (default limit: 100,000 tombstones scanned per query).

> [!IMPORTANT]
> **DynamoDB Hard Partition Ceilings:** Maximum item size is **400 KB**. Each physical partition caps at **10 GB** of storage (splitting automatically beyond 10 GB), **3,000 RCUs**, and **1,000 WCUs**. **Burst Capacity** saves up to **5 minutes (300s)** of unused throughput for brief spikes, while **Adaptive Capacity** dynamically shifts unused capacity from cold partitions to hot partitions—up to the single-partition ceiling (3,000 RCU / 1,000 WCU).

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}}}%%
flowchart LR
    BW["✍️ B-Tree Write"] --> WAL["📜 Sequential WAL"] --> BP["📄 Random 8 KB Page<br/>(Buffer Pool -> Checkpoint)"]
    LW["⚡ LSM Write"] --> CL["📜 CommitLog + MemTable<br/>(RAM SkipList)"] --> SST["📚 Sequential SSTable Flush<br/>-> Background Compaction"]

    style BW fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style WAL fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style BP fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style LW fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style CL fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style SST fill:#ede7f6,stroke:#5e35b1,color:#311b92
```

#### Storage Engine Trade-Off Table

| Dimension | PostgreSQL (B-Tree + MVCC) | Cassandra / DynamoDB (LSM-Tree) |
| :--- | :--- | :--- |
| **Write Path** | ⚠️ Random 8 KB page updates + sequential WAL | ✅ Pure sequential append (CommitLog + MemTable) |
| **Read Path** | ✅ Predictable `O(log N)` B-Tree lookup | ⚠️ Bloom filters + sparse index; degrades if compaction lags |
| **Space Reclamation** | ⚠️ `VACUUM` cleans dead `xmax` tuples | ⚠️ **Compaction** merges SSTables & purges **Tombstones** |
| **Connection Scaling** | ⚠️ Process-per-conn (needs **PgBouncer** > ~300 conns) | ✅ Lightweight async drivers or stateless HTTP/SDK |
| **Best Fit** | ✅ ACID transactions, complex joins, < 50k TPS | ✅ High write ingestion, predictable key-value/wide-column access |

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}}}%%
flowchart TD
    Q1{"Need ACID transactions,<br/>joins, or ad-hoc queries?"}
    Q1 -->|Yes| PG["✅ PostgreSQL (B-Tree + MVCC)<br/>+ PgBouncer + Read Replicas"]
    Q1 -->|No| Q2{"Write QPS > 50k/sec or<br/>TB-scale simple KV / time-series?"}
    Q2 -->|Yes| LSM["⚡ DynamoDB / Cassandra (LSM-Tree)<br/>Sequential Writes + Partition Keys"]
    Q2 -->|No| PG2["✅ Default to PostgreSQL<br/>(Avoid premature sharding)"]

    style Q1 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Q2 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style PG fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style PG2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style LSM fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
```

> [!TIP]
> **Interview Script / Senior Signal:** *"PostgreSQL gives us full ACID semantics and relational joins up to ~50k TPS, provided we front it with PgBouncer in transaction-pooling mode to avoid process-per-connection memory exhaustion and tune `AUTOVACUUM` on high-churn tables. If our write path is append-heavy telemetry exceeding a single primary, we'll move to an LSM-tree store like Cassandra or DynamoDB—carefully designing partition keys to stay well below DynamoDB's 1,000 WCU, 3,000 RCU, and 10 GB per-partition limits."*

> [!WARNING]
> **Common Pitfalls:** Setting Postgres `max_connections = 5000` without PgBouncer; using Cassandra as a work queue (delete-heavy patterns trigger `TombstoneOverwhelmingException`); designing DynamoDB schemas before mapping every access pattern.

---

### 🧠 2.2 Redis: Single-Threaded Reactor, Persistence, Cluster, ZSET & Lua

> 🧠 **Mental Model:** Redis is a **single world-class chef working at a spotless counter**. Because nobody else touches the knives, there is zero lock contention and the chef plates 100,000+ simple dishes per second. However, if a customer orders a 10-second slow recipe (`KEYS *` or a massive `HGETALL`), every other customer in line freezes until that single dish is finished.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 14}}}%%
flowchart LR
    classDef cli fill:#f4f7fd,stroke:#475569,color:#0f172a
    classDef core fill:#eef4ff,stroke:#2563eb,color:#1e3a8a
    classDef mem fill:#ecfdf5,stroke:#047857,color:#064e3b
    classDef disk fill:#fffbeb,stroke:#b45309,color:#78350f

    C["👥 Clients"]:::cli --> IO["⚡ I/O Threads<br/>(Socket Parse)"]:::core
    IO --> Loop["🔄 Single-Threaded<br/>Command Loop"]:::core
    Loop --> RAM["🧠 In-Memory RAM<br/>(dict + SkipList)"]:::mem
    Loop -.->|"async fsync"| AOF["📝 AOF Tail"]:::disk
    RAM -.->|"fork() CoW"| RDB["💾 RDB Snapshot"]:::disk
```

#### Internal Mechanics & Inflection Points
- **Single-Threaded Reactor Loop:** Redis executes all commands sequentially on a single thread using `epoll`/`kqueue` I/O multiplexing. Zero mutex contention enables **100k+ ops/sec** per instance. *(Redis 6+ offloads socket read/write parsing and `UNLINK` memory deallocation to background I/O threads, but command execution remains strictly single-threaded).*
- **Persistence:**
  - *RDB (Snapshot):* Calls `fork()` to spawn a child process that dumps a point-in-time snapshot using OS Copy-on-Write (CoW). Restarts are fast, **but crashes lose minutes of writes**, and heavy write traffic during a snapshot can **double RAM usage** via CoW page faults.
  - *AOF (Append-Only File):* Logs every write command. `appendfsync everysec` bounds data loss to **~1 second**; `always` destroys throughput; `no` leaves durability to OS buffer flushes. Modern Redis uses an **RDB + AOF hybrid** format (RDB preamble + AOF tail).
- **Redis Cluster:** Partitions the keyspace into **16,384 (`2^14`) hash slots** via `CRC16(key) mod 16384`. Clients cache the slot map and follow `MOVED` (permanent) or `ASK` (in-flight migration) redirects. The recommended cluster ceiling is **~1,000 master nodes** due to gossip bus heartbeat overhead. Multi-key operations require **hash tags** (`{user_123}:profile`, `{user_123}:cart`) so Redis hashes only the `{...}` substring and co-locates keys in the same slot.
- **ZSET (Sorted Set):** Small sets use compact `listpack` encoding. Larger sets pair a **Hash Table (`dict`)** for `O(1)` member-to-score lookup with a **SkipList** (augmented with span pointers) for `O(log N)` ordered range queries and rank lookups (`ZRANGEBYSCORE`, `ZRANK`).
- **Lua Scripting:** Executes **atomically** on the single-threaded event loop (ideal for sliding-window rate limiters or compare-and-delete lock releases). **Hazard:** Any slow `O(N)` loop or `KEYS *` inside a Lua script blocks **every** client on that shard.

| Redis Structure | Internal Encoding | Key Operations & Complexity | Primary System Design Use Case |
| :--- | :--- | :--- | :--- |
| **`String`** | SDS (Simple Dynamic String) | `GET` / `SET` / `INCR` — `O(1)` | Object cache, distributed locks (`SET NX PX`), counters |
| **`Hash`** | `listpack` -> `hashtable` | `HGET` / `HSET` — `O(1)` | User session/profile fields without deserializing whole blobs |
| **`ZSET`** | `listpack` -> `dict` + `SkipList` | `ZADD` / `ZRANK` / `ZRANGE` — `O(log N)` | Real-time leaderboards, sliding-window rate limiters, delayed queues |
| **`Stream`** | Radix Tree (`rax`) + `listpack` | `XADD` / `XREADGROUP` — `O(1)` / `O(M)` | Lightweight persistent event bus with consumer groups |
| **`HyperLogLog`** | Dense / Sparse 12 KB registers | `PFADD` / `PFCOUNT` — `O(1)` | Approximate unique visitor/view counting (~0.81% error) |

> [!TIP]
> **Interview Script / Senior Signal:** *"Because Redis executes commands on a single thread, each shard caps around 100k ops/sec, and any `O(N)` command (`KEYS *`, massive `HGETALL`, or unbounded Lua script) stalls all clients. For real-time leaderboards we'll use `ZSET` (Hash + SkipList for `O(log N)` range/rank), and for multi-key atomic rate-limiting in Redis Cluster we'll co-locate keys using `{user_id}` hash tags inside a short Lua script."*

> [!WARNING]
> **Common Pitfalls:** Running RDB snapshots at >70% RAM utilization (`fork()` CoW triggers OOM); omitting `{hash_tags}` for multi-key Lua/transactions in Redis Cluster; letting one hot key saturate a single shard.

---

### 📨 2.3 Messaging & Event Streaming: Kafka vs. RabbitMQ vs. Amazon SQS

> 🧠 **Mental Model:** **Kafka** is an **immutable multi-track ledger tape with bookmarks**. Producers append records to the end of each partition track; reading does not erase the tape, and every consumer group tracks its own playback bookmark (offset) so multiple services can read or rewind independently. By contrast, **SQS / RabbitMQ** work like a **shared physical inbox**—once a worker finishes a slip and ACKs it, the slip is shredded.

#### Internal Mechanics & Inflection Points
- **Apache Kafka (Distributed Append-Only Log):**
  - Topics are split into **Partitions**, which are the unit of parallelism and strict FIFO ordering.
  - **Zero-Copy (`sendfile()`) + Sequential Disk I/O:** Transfers OS page-cache bytes directly to the NIC without copying into user space, sustaining **up to ~1M msgs/sec** per broker.
  - **Consumer Groups:** Each partition is assigned to **at most 1 consumer** within a consumer group. Deploying more consumers than partitions leaves excess consumers idle. Consumer joins/leaves trigger a **Rebalance** (mitigated with `CooperativeStickyAssignor` and Static Membership via `group.instance.id`).
- **RabbitMQ (Smart Broker / AMQP):** Producers publish to **Exchanges** (Direct, Topic, Fanout, Headers) that route messages to **Queues**. Messages are **deleted upon consumer ACK** (not replayable unless using RabbitMQ Streams). Delivers sub-millisecond latency at ~10k–100k msgs/sec, though massive unconsumed backlogs paging out of RAM degrade throughput.
- **Amazon SQS (Managed Cloud Queue):**
  - *Standard:* Virtually unlimited elastic throughput, **at-least-once** delivery, best-effort ordering.
  - *FIFO:* Strict ordering per **Message Group ID** with a 5-minute deduplication window, throttled to **300 msgs/sec** (or **3,000 msgs/sec** with batching of 10).
  - *Visibility Timeout:* Consumers hide a message while processing; if a worker crashes before calling `DeleteMessage`, the message becomes visible again automatically—no consumer group rebalancing required.

> [!IMPORTANT]
> **Kafka Zero-Data-Loss Configuration:** Production financial or state-critical topics require **all four** settings together: `acks=all`, `min.insync.replicas=2`, `replication.factor=3`, and `enable.idempotence=true` (prevents duplicate or out-of-order retries).

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}}}%%
flowchart LR
    P0["📦 Partition 0"] --> A1["⚙️ Group A: C1"]
    P1["📦 Partition 1"] --> A2["⚙️ Group A: C2"]
    P2["📦 Partition 2"] --> A3["⚙️ Group A: C3"]
    P0 --> B12["⚙️ Group B: C1 & C2<br/>(Read P0, P1)"]
    P1 --> B12
    P2 --> B3["⚙️ Group B: C3"]
    B4["💤 Group B: C4<br/>(Idle: Consumers > Partitions)"]

    style P0 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style P1 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style P2 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style A1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style A2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style A3 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style B12 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style B3 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style B4 fill:#ffebee,stroke:#c62828,color:#b71c1c
```

#### Messaging Trade-Off Table

| Feature | Apache Kafka | RabbitMQ | Amazon SQS |
| :--- | :--- | :--- | :--- |
| **Model** | Immutable partitioned log (Pull) | Smart broker / Exchange-Queue (Push) | Managed pull queue |
| **Throughput** | ✅ ~1M msgs/sec/broker | ⚠️ ~10k–100k msgs/sec | ✅ Unlimited (Std); ⚠️ 300–3k/s (FIFO) |
| **Ordering** | ✅ Strict per **Partition** | ✅ Strict per **Queue** (1 consumer) | ❌ Best-effort (Std); ✅ per **Group ID** (FIFO) |
| **Replayability** | ✅ Yes (seek consumer offsets) | ❌ No (deleted on ACK) | ❌ No (deleted on ACK) |
| **Scaling Ceiling** | ⚠️ Consumers <= Partitions | ⚠️ Competing consumers on queue | ✅ Auto-scales workers (Visibility Timeout) |

> [!TIP]
> **Interview Script / Senior Signal:** *"For high-throughput event streaming where multiple independent services need replayable consumption (analytics, search indexing, notifications), I'll choose Kafka configured with `acks=all` and `min.insync.replicas=2`. If we just need a decoupled work queue with dead-letter queues and zero operational overhead, SQS—or RabbitMQ when complex AMQP routing is needed—is a cleaner fit."*

> [!WARNING]
> **Common Pitfalls:** Setting `partitions = 4` and deploying 20 consumers expecting 20x parallelism; using Kafka as a per-item priority queue; leaving Kafka `acks=1` on financial or state-critical events.

---

### ☁️ 2.4 Object Storage & Edge Delivery: Amazon S3 + CDN

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 14}}}%%
flowchart LR
    classDef cli fill:#f4f7fd,stroke:#475569,color:#0f172a
    classDef api fill:#eef4ff,stroke:#2563eb,color:#1e3a8a
    classDef edge fill:#ecfdf5,stroke:#047857,color:#064e3b
    classDef s3 fill:#fffbeb,stroke:#b45309,color:#78350f

    User["🌐 Client"]:::cli -->|"1. Request URL"| API["⚙️ API Server<br/>(Signs PUT URL)"]:::api
    User -->|"2. Direct Upload"| S3["☁️ Amazon S3<br/>(Durable Origin)"]:::s3
    User -->|"Read Asset"| PoP["🚀 CDN Edge PoP<br/>(immutable / SWR)"]:::edge
    PoP -->|"Miss"| Shield["🛡️ Origin Shield<br/>(Collapses Herd)"]:::api
    Shield --> S3
```

#### Internal Mechanics & Inflection Points
- **Origin vs. Edge Staleness:** Overwriting an object in S3 (`logo.png`) does **not** notify CloudFront or Cloudflare edge PoPs; edges continue serving stale bytes until their cached TTL expires.
- **Content-Hashed Versioning (`immutable`):** Embed a content hash into the asset filename (`app.8f3a1c.js`) and return `Cache-Control: public, max-age=31536000, immutable`. Browsers and edges skip conditional `If-None-Match` revalidation entirely, eliminating manual invalidations.
- **Stale-While-Revalidate (SWR):** `Cache-Control: max-age=60, stale-while-revalidate=300` serves slightly stale content in under 20 ms from the edge while asynchronously refreshing from S3 in the background, eliminating tail-latency spikes on cache expiry.
- **Surrogate Keys / Cache Tags:** Tag related objects (e.g., `product-42` across HTML, JSON, and thumbnails) so an update purges all dependent edge keys in a single API call without wildcard `/*` storms.
- **Origin Shield:** Wildcard invalidations (`/*`) take seconds-to-minutes to propagate globally and can trigger a **thundering herd** from hundreds of global edge PoPs back to S3. Enabling **Origin Shield** inserts a single regional aggregation cache layer between global PoPs and S3, collapsing concurrent misses into **1 origin fetch**.
- **Direct-to-S3 Pre-Signed & Multipart Uploads:** Never proxy large user uploads (videos, backups, PDFs) through API servers. Mint a short-lived **Pre-Signed `PUT` URL** (or S3 Multipart Upload URLs for files >100 MB with `ETag` verification) so client binaries upload directly to S3, keeping API servers stateless and bandwidth-free.

> [!TIP]
> **Interview Script / Senior Signal:** *"We'll never overwrite mutable static assets in S3—bundles get content-hashed filenames with `max-age=31536000, immutable`. For dynamic edge-cached APIs or HTML, we'll use `stale-while-revalidate` paired with CloudFront Origin Shield in front of S3 so global cache expirations collapse into a single origin fetch."*

---

### 🔍 2.5 Full-Text Search: Elasticsearch (Lucene) vs. PostgreSQL GIN FTS

#### Internal Mechanics & Inflection Points
- **Elasticsearch (Apache Lucene):**
  - **Inverted Index + FST:** Maps tokenized terms to sorted **Postings Lists** of Document IDs, frequencies, and positions. The term dictionary is compressed into an in-memory **FST (Finite State Transducer)** for microsecond term/prefix lookup without disk seeks.
  - **Near Real-Time (NRT) Write Path:** Writes go to an in-memory buffer and an append-only **Translog** (crash durability). Every `refresh_interval` (**default: `1s`**), the buffer flushes to a new **immutable Lucene segment** in the OS page cache—only *then* does the document become searchable.
  - **Updates & Segment Merges:** Because segments are immutable, updates perform a **Delete (tombstone bitset) + Insert**. Background **Segment Merges** consolidate small segments and physically purge deleted docs, consuming heavy CPU and disk I/O.
  - **Relevance:** Provides **BM25** ranking out-of-the-box (term saturation + field-length normalization).
- **PostgreSQL Full-Text Search:** Uses `tsvector` + **GIN (Generalized Inverted Index)** (`fastupdate` pending list). Provides **immediate transactional visibility upon `COMMIT`** with zero CDC sync pipeline, though with simpler ranking (`ts_rank`), harder multi-field faceting, and single-node scaling limits.

```mermaid
flowchart LR
    DB["🐘 PostgreSQL (Source of Truth)"] -->|"WAL / Debezium CDC"| K["📨 Kafka Event Bus"]
    K -->|"Bulk Index"| ES["🔍 Elasticsearch (Translog + Buffer)"]
    ES -->|"refresh_interval = 1s"| SEG["📄 Immutable Lucene Segments (NRT)"]
```

> [!TIP]
> **Interview Script / Senior Signal:** *"If our catalog is under a few million rows and already in PostgreSQL, a GIN full-text index avoids dual-write sync pipelines and gives immediate ACID visibility. Once we scale to tens of millions of documents or need BM25 relevance tuning, fuzzy matching, and heavy faceted aggregations, we'll stream updates via CDC/Kafka into Elasticsearch—explicitly accounting for its 1-second `refresh_interval` NRT lag."*

> [!WARNING]
> **Common Pitfalls:** Treating Elasticsearch as the primary system of record (no multi-doc ACID transactions); using deep `from/size` pagination (`from: 10000`) instead of `search_after` (causes `O(shards * depth)` memory and CPU explosion).

---

### 🔐 2.6 Distributed Coordination: etcd & ZooKeeper (Raft / ZAB)

#### Internal Mechanics & Inflection Points
- **Consensus Quorum:** Both rely on strict majority quorum: `floor(N / 2) + 1`. Always deploy **odd-numbered clusters (3 or 5 nodes)**. A 3-node cluster tolerates 1 failure (`quorum = 2`); a 4-node cluster *also* tolerates only 1 failure (`quorum = 3`) while adding extra network overhead. Never span a single quorum across regions unless you can absorb ~100 ms+ write latency.
- **etcd (Raft + BoltDB):** Uses **Raft** (Leader Election + Log Replication + Safety) backed by `mmap`-ed BoltDB files. Uses TTL **Leases** for liveness and MVCC revisions for non-blocking watches.
- **Apache ZooKeeper (ZAB + In-Memory Tree):** Maintains a hierarchical `znode` tree **entirely in RAM**, with a hard default limit of **1 MB per znode** (strictly for small KB metadata/configs).
- **Ephemeral Sequential Nodes & Fencing Tokens:** Ephemeral nodes vanish when a client's session heartbeat times out. If 1,000 workers watch the *same* lock znode, its deletion wakes all 1,000 simultaneously (**Thundering Herd**). **Fix:** Use **Ephemeral Sequential Nodes** (`lock-0001`, `lock-0002`); each client watches *only* the node immediately preceding its own sequence number. Crucially, pair any distributed lock with a monotonic **Fencing Token** checked by downstream storage so a GC-paused lock holder cannot corrupt data after its lease expires.

> [!IMPORTANT]
> **etcd Storage Ceiling:** Default storage quota is **2 GB** (`--quota-backend-bytes`), with a recommended maximum ceiling of **8 GB**. Exceeding this triggers the **`NOSPACE` alarm**, switching the entire cluster to **read-only mode** and halting cluster writes until compacted and defragmented.

```mermaid
%%{init: {"sequence": {"mirrorActors": false}}}%%
sequenceDiagram
    participant C1 as "🐢 Client 1 (GC Pause)"
    participant ETCD as "🔐 etcd / Lock Service"
    participant C2 as "⚡ Client 2"
    participant DB as "🗄️ Storage (Checks Token)"

    C1->>ETCD: "Acquire Lock"
    ETCD-->>C1: "OK (Fencing Token = 33)"
    Note over C1: "C1 freezes in long GC pause; lease expires"
    C2->>ETCD: "Acquire Lock"
    ETCD-->>C2: "OK (Fencing Token = 34)"
    C2->>DB: "Write(data, token=34)"
    DB-->>C2: "200 OK (max_token = 34)"
    C1->>DB: "Stale Write(data, token=33)"
    DB-->>C1: "409 Rejected (33 < 34)"
```

> [!TIP]
> **Interview Script / Senior Signal:** *"We'll deploy a 3- or 5-node etcd cluster strictly for small, strongly consistent metadata, leader election, and service discovery—never application payloads, since etcd hits a read-only `NOSPACE` alarm at its 2–8 GB BoltDB limit. For distributed locks, we must pass monotonic fencing tokens from the lock service to the storage layer so a GC-paused worker with an expired lease can never overwrite a newer leader's state."*

> [!WARNING]
> **Common Pitfalls:** Storing large payloads (>10–100 KB) in etcd or ZooKeeper; deploying even-numbered clusters (2 or 4 nodes); relying on distributed locks without storage-enforced fencing tokens.

---

## 🎯 3. Quick-Recall Interview Flashcard Table

Use this table during the first 5 minutes of any System Design interview to map workload bottlenecks directly to battle-tested solutions and thresholds.

| Scenario / Bottleneck | Go-To Technology / Pattern | Critical Threshold / Rule | Senior Signal Phrase |
| :--- | :--- | :--- | :--- |
| **Lossy Mobile Network** | ✅ HTTP/3 (QUIC) at Edge | `> 1–2%` packet loss stalls HTTP/2 | *"Eliminate TCP HoL blocking and survive Wi-Fi-to-5G handoffs via Connection IDs."* |
| **One-Way Live Stream** | ✅ SSE over HTTP/2 | Unidirectional `text/event-stream` | *"Avoid stateful WebSocket upgrades; use `Last-Event-ID` over HTTP/2."* |
| **Sharded Cache Routing** | ✅ Consistent Hashing + Vnodes | `100–200` vnodes/host (~5–10% std dev) | *"Scaling only moves `1/N` of keys and spreads node-failure load."* |
| **Multi-Tenant Poison Pill** | ✅ Shuffle Sharding | `C(N, K)` isolated worker subsets | *"Isolates blast radius so a crashing tenant cannot take down neighbors."* |
| **Cross-AZ Durability** | ✅ PACELC `PC/EC` Semi-Sync | `+1–2 ms` cross-AZ quorum RTT | *"Pay the 2 ms intra-region quorum tax on ledgers; stay `PA/EL` on feeds."* |
| **Fan-Out Tail Latency** | ✅ Hedged Requests | Fire duplicate at `p95` (~5% extra load) | *"100 shards at `p99` = 63.4% slow requests; hedge idempotent reads."* |
| **Hot Expired Cache Key** | ✅ Singleflight + TTL Jitter | `±10%` jitter + 1 DB flight/process | *"Coalesce concurrent misses in-process and jitter TTLs to stop avalanches."* |
| **Non-Existent Key Flood** | ✅ Bloom Filter + Neg. Cache | `~1.2 bytes/item` (1% FP, 0% FN) | *"Reject missing keys in RAM before they ever touch PostgreSQL."* |
| **Postgres Conn Exhaustion** | ✅ PgBouncer (Txn Pooling) | `> 300–500` conns (~5–10 MB/proc) | *"Multiplex 10k app sockets onto ~50–100 backend Postgres processes."* |
| **High-Write Ingestion** | ✅ LSM-Tree (DynamoDB/Cass.) | `1k WCU / 3k RCU / 10 GB` per partition | *"Append-only MemTable/SSTable avoids B-Tree random 8 KB page splits."* |
| **Atomic Rate Limit / Rank** | ✅ Redis `ZSET` + `{hash_tag}` Lua | `~100k ops/s` single-threaded core | *"Co-locate cluster keys with `{user_id}` and keep Lua strictly `O(1)`/`O(log N)`."* |
| **Distributed Lock Safety** | ✅ etcd/ZK + Fencing Token | 3 or 5 nodes; `2–8 GB` etcd ceiling | *"Storage must reject stale epochs so a GC-paused worker cannot corrupt state."* |

---

## ☁️ 4. Cloud-Native Service Mapping (AWS ↔ Azure ↔ Open Source)

When interviewing at Microsoft, Azure-heavy enterprises, or AWS-native FAANG teams, translating architectural blocks cleanly into managed cloud services demonstrates production fluency:

| Architectural Role | Open Source / Self-Hosted | AWS Managed Service | Azure Managed Service |
| :--- | :--- | :--- | :--- |
| **Compute (Containers)** | Kubernetes | Amazon ECS / EKS | Azure Container Apps / AKS |
| **API Gateway & WAF** | Envoy / NGINX / Kong | Amazon API Gateway + AWS WAF | Azure API Management + Front Door WAF |
| **Relational DB (ACID)** | PostgreSQL + PgBouncer | Amazon RDS / Aurora PostgreSQL | Azure Database for PostgreSQL (Flexible) |
| **Key-Value / Wide-Column** | Cassandra / ScyllaDB | Amazon DynamoDB | Azure Cosmos DB (NoSQL / Cassandra API) |
| **In-Memory Cache / `ZSET`** | Redis / Valkey | Amazon ElastiCache (Redis) | Azure Managed Redis |
| **Object / Blob Storage** | MinIO | Amazon S3 + CloudFront CDN | Azure Blob Storage + Azure Front Door |
| **Work Queue (Competing Consumers)** | RabbitMQ | Amazon SQS | Azure Service Bus (Queues) |
| **Event Stream / Log** | Apache Kafka | Amazon MSK / Kinesis | Azure Event Hubs |
| **Full-Text Search** | Elasticsearch / OpenSearch | Amazon OpenSearch Service | Azure AI Search |

---

## 🧮 5. 60-Second Capacity Math Napkin Drills

Practice these three quick calculations before your interview so back-of-the-envelope sizing takes under 90 seconds:

1. **Drill 1 — QPS & Peak Factor (`100M` DAU Social Feed):**
   - *Math:* Suppose each user loads the feed `5 times/day` = `500M reads/day`. Divide by `~100,000` seconds/day (`86,400` rounded) -> `5,000` avg QPS. Multiply by `3x` peak factor -> **`15,000` peak read QPS**.
2. **Drill 2 — Redis RAM Sizing (`50M` Active URLs / Sessions):**
   - *Math:* `50M` keys * `200 bytes` (key + value + Redis hash overhead) = `10,000M bytes` = **`10 GB` RAM**. Fits easily on a single `r6g.large` / `C3` Redis node with replicas.
3. **Drill 3 — Video Bandwidth & Storage (`500K` Daily 100 MB Uploads):**
   - *Math:* `500,000 * 100 MB` = `50,000,000 MB` = **`50 TB/day`** raw storage (`~18 PB/year` before compression/transcoding). Always offload `50 TB/day` via **Direct-to-S3 Pre-signed URLs** rather than streaming through API servers.
