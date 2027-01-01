# ⏱️ The 45-Minute System Design Delivery Framework

> [!IMPORTANT]
> **Core Insight:** Most candidates do not fail Senior or Staff system design interviews because they lack technical knowledge — they fail because of **poor time management**, premature optimization, and failing to deliver a complete, working end-to-end system before time runs out.

This guide is your repeatable, battle-tested operating system for every 45-minute system design interview. It preserves the proven **5-Phase Hello Interview Arc** while layering in **Senior/Staff grading signals**, **modern cloud hardware baselines**, **word-for-word candidate scripts**, and a **live time-recovery protocol** for when the clock works against you.

---

## 🎯 How Interviewers Actually Grade the 45-Minute Arc

Interviewers at FAANG and Tier-1 companies do not grade you on memorizing textbook definitions or reciting 2015-era capacity arithmetic. They work backwards from four concrete engineering signals:

1. **Problem Navigation & Scoping:** Can you take an intentionally ambiguous prompt (*"Design Ticketmaster"* or *"Design YouTube"*) and compress it into a testable 40-minute contract without getting dragged into authentication, billing, or admin dashboards?
2. **End-to-End Completeness:** Do you have a working, connected baseline architecture on the board by **minute 25–29**? A candidate who spends 30 minutes perfecting a Kafka schema without a working read/write path fails.
3. **Targeted Complexity (Earned Components):** Do you earn every box you draw? Adding Redis, Kafka, or database sharding *before* identifying a specific bottleneck signals resume-driven development rather than engineering judgment.
4. **Depth Under Constraint (Senior/Staff Differentiator):** In Phase 5, do you isolate the *single hardest bottleneck* in the system (such as write contention on a hot seat row, celebrity fan-out lag, or tail-latency amplification) and reason through concrete mechanisms, failure modes, and trade-offs?

### 📊 Level Calibration Matrix (Mid vs. Senior vs. Staff+)

| 🎯 Dimension | 🧑‍💻 Mid-Level (L4) | 🏗️ Senior (L5) | 🚀 Staff+ (L6+) |
| :--- | :--- | :--- | :--- |
| **📋 Phase 1: Scoping** | Lists basic features; sometimes forgets NFRs or burns 8+ minutes on unused math. | Locks 3–4 FRs and 3–4 NFRs in ~5 minutes; explicitly defers auth and billing. | Ties every NFR directly to a downstream architectural switch in under 4 minutes. |
| **🧱 Phase 2–3: Entities & API** | Basic nouns and CRUD routes; may trust `userId` in body or miss idempotency. | Clean REST/gRPC contracts, JWT header auth, cursor pagination, `Idempotency-Key`. | Calls out payload boundaries, rate-limit headers, and backward-compatible versioning. |
| **🏗️ Phase 4: HLD** | Explains 101 concepts (what a Load Balancer does); risks over-engineering early. | Builds V1 baseline cleanly by minute 25–29; verbally parks V2/V3 optimizations. | Completes V1 in ~10 minutes, leaving 18–20 minutes for deep dives; skips 101 trivia. |
| **🔬 Phase 5: Deep Dives** | Suggests *"add Redis"* or *"shard the DB"* without eviction or shard-key details. | Proposes exact shard keys, invalidation/TTL, DLQs, and concurrency controls. | Quantifies tail latency (`p99`), blast radius, backpressure, and operational trade-offs. |

---

## 🗺️ The 5-Phase Timeline

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}}}%%
flowchart LR
    P1["📋 1. Requirements<br/>(~5 min)"] --> P2["🧱 2. Core Entities<br/>(~4 min)"]
    P2 --> P3["🔌 3. API Design<br/>(~5 min)"]
    P3 --> P4["🏗️ 4. High-Level Design<br/>(~15 min)"]
    P4 --> P5["🔬 5. Deep Dives<br/>(~15 min)"]

    style P1 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style P2 fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style P3 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style P4 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style P5 fill:#fce4ec,stroke:#c2185b,color:#880e4f
```

---

## 📋 Phase 1: Requirements (~5 minutes)

> **🧠 Mental Model — The Architect's Blueprint Contract:** You are signing a 40-minute Statement of Work. Every feature you do not explicitly mark out of scope becomes technical debt that can hijack your interview at minute 35.

**Goal:** Narrow an intentionally vague prompt into a concrete, testable scope that directly drives your architecture.

### ✅ 1. Functional Requirements (FRs)
List the **3–4 core actions** a user or client system can take. Explicitly state what is **out of scope** (authentication, payment gateway internals, analytics dashboards, admin UIs) so you protect your time budget.

### 🛡️ 2. Non-Functional Requirements (NFRs)
Define the four system qualities that dictate your storage, caching, and consistency choices:
- **Scale & Ratio:** Daily Active Users (DAU), peak QPS, and read-to-write ratio (e.g., `100:1` read-heavy vs. write-heavy burst).
- **CAP / Consistency:** Strong consistency (inventory holds, ledger transfers, double-booking prevention) vs. eventual consistency (social feeds, view counters, search indexes).
- **Latency:** Target `p99` latency on critical paths (e.g., `< 200ms` for feed reads, `< 50ms` for URL redirects).
- **Availability & Durability:** `99.99%` uptime targets and zero data loss guarantees for confirmed financial or booking state.

### 🧮 3. Light Back-of-the-Envelope Estimation
Only calculate numbers that **flip an architectural switch**. Modern cloud instances have massive vertical ceilings, so avoid wasting time multiplying byte sizes of `created_at` columns when total storage is well under `2 TB`.

| 📐 Estimation Type | ✅ When It Drives Architecture (DO IT) | ❌ When It Wastes Time (SKIP IT) |
| :--- | :--- | :--- |
| **💾 Storage Sizing** | Deciding between single Postgres (`< 2 TB`), sharded DB (`> 10 TB`), or S3 blob offload. | Computing exact byte size of `created_at` timestamps when total rows are `< 10M`. |
| **✍️ Write QPS / TPS** | Checking if peak writes exceed single-Postgres `~2,000–5,000 TPS` (triggers sharding or Kafka). | Calculating daily active user login counts when authentication is out of scope. |
| **⚡ Read QPS & Working Set** | Checking if the hot 20% of keys fit in a single `64 GB` Redis node (`100k+ QPS`). | Multiplying 100M DAU by 15 arbitrary sub-actions before defining the API contract. |
| **🌐 Bandwidth (Mbps/Gbps)** | Video/image streaming or large file uploads (justifies CDN + pre-signed S3 URLs). | Calculating JSON header overhead for a low-traffic CRUD endpoint. |

> [!TIP]
> **Interview Script / Senior Signal:** Propose the scope proactively instead of passively asking *"What features do you want?"* — interviewers love candidates who take ownership of ambiguity.
> *"For our 40 minutes together, I'd like to scope this to 3 core functional requirements: (1) viewing an event seat map, (2) reserving a seat with a 10-minute hold, and (3) confirming payment to book the seat. I'll explicitly keep user authentication, payment gateway internals, and admin event creation out of scope unless you'd like me to include them. On the non-functional side, I'm targeting 100k concurrent users during a flash sale, strong consistency on seat holds so we never double-book, and under 200ms p99 latency on seat-map reads. Does this scope align with what you're looking for?"*

> [!WARNING]
> **Bad Script to Avoid:** *"So first, users need to sign up, log in with OAuth, reset passwords, search events by category, filter by price, leave reviews, and book tickets. Let me calculate exact storage: if a user table has 200 bytes per row and we have 50 million users, plus 4 bytes for an int ID..."* — This burns 9 minutes before a single box is drawn and invites unmanageable scope creep.

---

## 🧱 Phase 2: Core Entities (~4 minutes)

> **🧠 Mental Model — The Domain Vocabulary:** Before drawing boxes and arrows, you are naming the primary nouns that own state, enforce invariants, and undergo lifecycle transitions.

**Goal:** Establish **3–6 core entities**, their key identifiers (`id`, `user_id`), lifecycle state enums (`AVAILABLE -> HELD -> BOOKED`), and cardinality (`1:N`, `M:N`).

- **Keep it lightweight:** Write clean bulleted entity summaries rather than full SQL `CREATE TABLE` DDL. Save column types, composite indexes, and partitioning keys for Phase 4 and Phase 5.
- **Preview invariants early:** Calling out state transitions like `AVAILABLE -> HELD -> BOOKED` naturally sets up your concurrency and idempotency discussion later.

> [!TIP]
> **Interview Script / Senior Signal:**
> *"Scanning our functional requirements, we have 4 core entities: `Event` (metadata, venue, start time), `Seat` (`id`, `event_id`, `row`, `number`, and `status` transitioning `AVAILABLE -> HELD -> BOOKED`), `Reservation` (`id`, `seat_id`, `user_id`, `expires_at`), and `User` (`id` from auth). A `Seat` can have at most one active `Reservation` at any point in time. I'll keep exact column types and secondary indexes flexible until we select our storage engine in High-Level Design."*

> [!WARNING]
> **Bad Script to Avoid:** *"Let's write out the full Postgres schema: `CREATE TABLE users (id UUID PRIMARY KEY DEFAULT gen_random_uuid(), email VARCHAR(255) UNIQUE NOT NULL, created_at TIMESTAMPTZ...` and let's add a B-Tree index on email and a partial index on..."* — Writing SQL DDL in minute 7 wastes precious minutes before you even know if Postgres is the right store.

---

## 🔌 Phase 3: API / System Interface (~5 minutes)

> **🧠 Mental Model — The Wire Contract:** Your API is the exact 1-to-1 translation of your Functional Requirements into client-server boundaries. If an endpoint doesn't serve a scoped FR, cut it.

**Goal:** Define the external contract using clean REST, gRPC, WebSockets, or Server-Sent Events (SSE), matching your FRs 1-to-1.

| 🔌 Protocol | ⚡ Latency & Overhead | 🎯 Best Use Case | ⚠️ Trade-Off / Watch-Out |
| :--- | :--- | :--- | :--- |
| **🌐 REST (JSON/HTTP2)** | Moderate (`JSON` text) | Default client-to-backend CRUD, public APIs, browser and mobile clients. | Can be chatty for nested graphs; over-fetching or under-fetching. |
| **⚡ gRPC (Protobuf/HTTP2)** | Low (binary, multiplexed) | Internal service-to-service RPC, high-throughput microservices. | Poor native browser support; requires gRPC-Web or Envoy proxy. |
| **🔄 WebSockets** | Very Low (persistent TCP) | Bidirectional real-time (chat, collaborative editing, live location). | Stateful connections; requires sticky sessions or Redis Pub/Sub fan-out. |
| **📡 SSE (Server-Sent Events)** | Low (HTTP/1.1 or HTTP/2) | Unidirectional server-to-client push (live feeds, LLM streaming, alerts). | Text-only (UTF-8) and unidirectional; much simpler than WebSockets behind LBs. |

> [!TIP]
> **Interview Script / Senior Signal:** Drop two effortless Senior Signals: (1) extract `userId` from `Authorization: Bearer <jwt>` rather than trusting `userId` in the request body, and (2) require `Idempotency-Key` on mutating endpoints plus `cursor` pagination on list endpoints.
> *"Mapping 1-to-1 to our FRs: First, `GET /v1/events/{eventId}/seats?cursor=...&limit=100` returns available seats using cursor pagination so deep pages don't degrade into O(N) offset scans. Second, `POST /v1/reservations` accepts `{ seatIds }` in the body, derives `userId` from the `Authorization: Bearer <jwt>` header so clients cannot spoof identity, and requires an `Idempotency-Key` header so network retries never create duplicate holds. Third, `POST /v1/reservations/{id}/confirm` finalizes the booking."*

> [!WARNING]
> **Bad Script to Avoid:** *"We'll have `POST /bookSeat` with `user_id` in the JSON body, and `GET /getAllSeats` returning an unpaginated array of all 50,000 seats in one response."* — Trusting client-supplied `user_id` is a security flaw, and unpaginated payloads blow up tail latency and mobile memory.

---

## 🏗️ Phase 4: High-Level Design (~15 minutes)

> **🧠 Mental Model — The Walking Skeleton (V1 -> V2):** Build the simplest end-to-end working system first, trace every FR step-by-step through it, and **verbally park** scaling optimizations until the happy path is complete.

**Goal:** Deliver a connected, working baseline architecture by **minute 25–29** before diving into distributed systems complexity.

### 🔀 Requirements-to-Architecture Decision Flow

Use your Phase 1 NFRs to earn every component you add to the diagram:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}}}%%
flowchart TD
    NFR["📋 Phase 1 NFR Trigger"] --> D1{"🔍 Read:Write >= 10:1?"}
    D1 -->|"Yes"| A1["⚡ Redis Cache + Read Replicas"]
    D1 -->|"No"| D2{"✍️ Write TPS > 5,000?"}
    D2 -->|"Yes"| A2["🔀 Shard DB / Kafka Queue"]
    D2 -->|"No"| D3{"📦 Large Blobs?"}
    D3 -->|"Yes"| A3["☁️ S3 Pre-Signed + CDN"]
    D3 -->|"No"| D4{"🔒 Strong Consistency?"}
    D4 -->|"Yes"| A4["🛡️ ACID / OCC / Fencing"]

    style NFR fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style D1 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style D2 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style D3 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style D4 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style A1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style A2 fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style A3 fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style A4 fill:#e0f2f1,stroke:#00695c,color:#004d40
```

### 🔄 The "Park & Defer" Verbal Mechanic
While tracing your V1 happy path, you will naturally spot bottlenecks (for example, *"Postgres will bottleneck on hot seat writes here"*). Instead of stopping at minute 16 to design Redis Cluster or Kafka partitioning, **verbally tag it and write a sticky note on the side** (e.g., `[Deep Dive: Write Contention]`). This proves to the interviewer that you see the scaling risk *and* have the discipline to finish the end-to-end baseline first.

### 📈 The 3-Stage Evolution Template (V1 -> V2 -> V3)

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}}}%%
flowchart LR
    subgraph V1["🟢 V1: Working Baseline"]
        C1["📱 Client"] --> API1["⚖️ LB + Stateless API"]
        API1 --> DB1["🗄️ Primary DB"]
    end
    subgraph V2["🟡 V2: Read & Media Scale"]
        API1 --> CDN["🌐 CDN + S3 Blobs"]
        API1 --> RC["⚡ Redis + Replicas"]
    end
    subgraph V3["🔴 V3: Write & Fault Tolerance"]
        API1 --> KQ["📨 Kafka + DLQ"]
        KQ --> SH["🔀 Sharded DB"]
    end

    style C1 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style API1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style DB1 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style CDN fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style RC fill:#fffde7,stroke:#f9a825,color:#f57f17
    style KQ fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style SH fill:#e0f2f1,stroke:#00695c,color:#004d40
```

> [!TIP]
> **Interview Script / Senior Signal (Tracing + Mandatory Check-In):**
> *"Let's build our V1 working baseline first. Traffic enters through an API Gateway / Load Balancer and routes to a stateless `Booking Service` backed by `PostgreSQL`. Walking through FR2: when a user calls `POST /v1/reservations`, the `Booking Service` runs a transaction updating `Seat` from `AVAILABLE` to `HELD` and inserting a `Reservation` with `expires_at = now + 10 minutes`. I'm noticing two bottlenecks we'll need to harden next: (1) flash-sale write contention on popular seats, and (2) caching the read-heavy seat map — I'll note both on the side for Deep Dives. That completes our end-to-end V1 baseline for all 3 FRs. Before we dive into scaling and failure modes, does this baseline look solid, and would you like me to start with write contention or read caching?"*

> [!WARNING]
> **Bad Script to Avoid:** *"Okay, so the client hits Cloudflare, then an L7 ALB, then an API Gateway, which publishes to a Kafka topic partitioned by `event_id`, consumed by a Flink job that writes to Cassandra and invalidates a multi-region Redis Cluster... wait, how does the client know synchronously whether their seat hold succeeded?"* — Over-engineering before tracing a single request breaks your own mental model and burns your clock.

---

## 🔬 Phase 5: Deep Dives (~15 minutes)

> **🧠 Mental Model — The Stress-Test Engineer:** Now you deliberately try to break your own V1/V2 architecture using the NFRs from Phase 1 — flash-sale spikes, hot keys, node crashes, and network partitions — and harden it to V3.

**Goal:** Address the **#1 bottleneck**, propose **2 concrete options with trade-offs**, choose one, and trace how it handles **partial failures**.

### 📊 Modern Cloud Hardware & Throughput Inflection Points

Knowing modern hardware ceilings prevents unnecessary over-sharding and grounds your deep-dive decisions in reality:

| 🧩 Component / Layer | 📈 Single-Node / Partition Ceiling | ⏱️ Typical `p50` | ⏱️ Typical `p99` | 🔀 When to Evolve (V1 -> V2 -> V3) |
| :--- | :--- | :--- | :--- | :--- |
| **🌐 Same-AZ Network Call** | `25–100 Gbps` | `0.2–0.4 ms` | `2–5 ms` | Avoid chaining `> 5` synchronous microservices on the critical path. |
| **🏢 Cross-AZ Network Call** | `25+ Gbps` | `0.5–1.5 ms` | `5–15 ms` | Safe for synchronous multi-AZ quorum/replication; watch chatty N+1 queries. |
| **🌍 Cross-Region RTT** | WAN limited | `60–80 ms` | `120–180 ms` | **Never** put synchronous cross-region writes on a `< 200ms` critical path. |
| **🐘 PostgreSQL (Indexed Read)** | `5,000–20,000 QPS` (working set in RAM + PgBouncer) | `1–2 ms` | `10–25 ms` | Add **Read Replicas** + **Redis Cache** above `10k–15k QPS` or `read:write >= 10:1`. |
| **🐘 PostgreSQL (ACID Write)** | `1,000–5,000 TPS` (`~2,000 TPS` w/ indexes + WAL `fsync`) | `2–5 ms` | `15–50 ms` | Vertical scale to `~5k TPS`; **Shard / Partition** or **Kafka Queue** beyond `5k–10k TPS`. |
| **⚡ Redis (Single Shard)** | `100,000–1,000,000 ops/sec`; `50–200 GB RAM` max | `0.2–0.5 ms` | `2–5 ms` | Keep RAM `<= 50–60%` (`BGSAVE` Copy-on-Write can double memory); **Redis Cluster** beyond `100 GB`. |
| **📨 Kafka (Single Partition)** | `10–25 MB/s` (`5k–20k msg/s` at `1 KB`); Broker `500–800 MB/s` | `2–5 ms` | `10–30 ms` | Increase partition count when consumer lag grows; use composite/salted keys for hot keys. |
| **☁️ Object Storage (S3 / Blob)** | Effectively unlimited (`PB+` scale), `11 nines` durability | `15–40 ms` | `80–150 ms` | Always offload images, videos, and PDFs out of DB/app servers via pre-signed URLs. |

### 🛠️ High-ROI Senior/Staff Deep-Dive Mechanics

When you enter Phase 5, reach for the exact mechanism that solves the system's hardest constraint:

- **Storage Engine Selection (`B-Tree` vs. `LSM-Tree`):** Choose `B-Tree` (PostgreSQL) for predictable point-read latency, range scans, and ACID transactions; choose `LSM-Tree` (Cassandra, RocksDB) when write throughput exceeds `10k+ TPS` and sequential append-only memtable/SSTable flushes beat random page I/O (at the cost of read amplification and compaction spikes).
- **Concurrency & Split-Brain Protection (`MVCC`, `OCC`, `Raft` & `Fencing Tokens`):** Under high write contention, avoid long-held pessimistic `SELECT ... FOR UPDATE` locks that exhaust connection pools. Use **Optimistic Concurrency Control (OCC)** with a `version` column (`UPDATE ... SET status = 'HELD', version = version + 1 WHERE id = :id AND version = :version`), or pair Raft-backed distributed leases (etcd/ZooKeeper) with monotonically increasing **Fencing Tokens** so a paused GC worker cannot commit stale writes after its lease expires.
- **Distributed Consensus & Quorum (`W + R > N`):** When tuning Dynamo-style stores, explain how `W + R > N` guarantees read-your-own-writes overlap (e.g., `N = 3, W = 2, R = 2`), while `W = 1, R = 1` trades strong consistency for ultra-low latency and high availability.
- **Cache Stampede Protection (`Singleflight`):** When a hot key expires in Redis, 10,000 concurrent cache misses can crush the database. Use **request coalescing (`Singleflight`)** in the app tier so only *one* goroutine/task fetches from the DB while the other 9,999 await the same in-flight promise, combined with jittered TTLs and soft-expiry background refresh.
- **Eliminating Dual Writes (`Transactional Outbox` & `Saga`):** Never write to PostgreSQL and publish to Kafka in two separate network calls — a crash between them creates silent data drift. Write the domain row and an `outbox` event row in the **same local ACID transaction**, then tail the WAL with Debezium (CDC) or a poller to publish idempotently to Kafka. For multi-service workflows, use an **Orchestrated or Choreographed Saga** with compensating transactions.
- **K-Sortable Distributed IDs (`Snowflakes`):** When sharding databases, replace auto-incrementing integers with 64-bit **Snowflake IDs** (timestamp + datacenter/worker ID + sequence) so IDs remain globally unique without cross-node coordination and preserve B-Tree index locality.
- **Memory-Bounded Probabilistic Structures (`Bloom Filters` & `HyperLogLog`):** Use a **Bloom Filter** in front of disk/DB lookups to reject non-existent keys (e.g., username availability or malicious URL checks) in `O(1)` lookup time (`~10 bits/key` for a `~1%` false-positive rate) with zero false negatives; in contrast, use **HyperLogLog (HLL)** to count billions of unique visitors in fixed `O(1)` memory (`~12 KB` per key) with `< 1%` error.
- **Blast-Radius Isolation (`Shuffle Sharding`):** Rather than assigning tenants to fixed shards where one noisy neighbor takes down an entire cluster, **Shuffle Sharding** assigns each tenant a random subset of `k` workers out of `N` total (e.g., 2 out of 8 gives 28 unique combinations), isolating noisy-neighbor failures.
- **Tail-Latency Fan-Out Amplification:** If a single request fans out synchronously to `N` parallel downstream services, the probability that at least one hits its `p99` tail latency is `1 - (1 - 0.01)^N`. At `N = 20`, **~18.2%** of all user requests hit `p99` tail latency! Mitigate this with **hedged requests** (fire a backup request if the primary exceeds `p95`), strict timeouts, circuit breakers, or pre-computed async views.

> [!TIP]
> **Interview Script / Senior Signal (3-Beat Deep Dive):**
> *"Under a 100k-user flash sale, our #1 bottleneck is write contention on `Seat` rows in Postgres — pessimistic `SELECT ... FOR UPDATE` locks will exhaust connection pools and spike p99 latency. We have two concrete options: (A) Optimistic Concurrency Control with a `version` column and conditional `UPDATE ... WHERE status = 'AVAILABLE'`, or (B) a Redis atomic `SET NX EX` lease for the 10-minute hold, persisting confirmed bookings to Postgres. Option A keeps a single source of truth in Postgres and avoids dual-write drift, while cleanly returning `409 Conflict` to losing requests. Let's use Option A behind PgBouncer connection pooling, paired with a Transactional Outbox to publish expiration/booking events reliably."*

> [!WARNING]
> **Bad Script to Avoid:** *"To scale this, we'll just put Redis in front of Postgres and shard Postgres by `user_id`. If anything fails, we'll put it in Kafka so it's eventually consistent."* — Sharding a seat-booking table by `user_id` forces cross-shard scatter-gather queries on every event seat map! Always justify the shard key, eviction policy, and failure recovery.

---

## 🚑 45-Minute Time-Recovery Cheat Sheet

Even strong engineers lose track of time when an interviewer asks an unexpected follow-up. Use these exact checkpoints to course-correct in 30 seconds without panicking:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}}}%%
flowchart LR
    M15["⏱️ Min 15<br/>Lock Scope & APIs"] --> M20["⏱️ Min 20<br/>Draw V1 Spine"]
    M20 --> M28["⏱️ Min 28<br/>Complete Happy Path"]
    M28 --> M32{"Behind Clock?"}
    M32 -->|"Yes"| T1["🎯 Triage #1 Bottleneck<br/>(1-2 Deep Dives)"]
    M32 -->|"No"| T2["🔬 Full Deep Dives<br/>(Scale & Failures)"]
    T1 --> M40["⏱️ Min 40<br/>Synthesize & Close"]
    T2 --> M40

    style M15 fill:#eef4ff,stroke:#1d4ed8,color:#1e3a8a
    style M20 fill:#eef4ff,stroke:#1d4ed8,color:#1e3a8a
    style M28 fill:#e8f5e9,stroke:#15803d,color:#14532d
    style M32 fill:#fff3e0,stroke:#c2410c,color:#7c2d12
    style T1 fill:#f3e5f5,stroke:#7e22ce,color:#581c87
    style T2 fill:#e8f5e9,stroke:#15803d,color:#14532d
    style M40 fill:#eef4ff,stroke:#1d4ed8,color:#1e3a8a
```

| ⏰ Checkpoint | 🚨 Warning Sign (You Are Behind) | 🛠️ Immediate Recovery Tactic (Execute in 30 Seconds) |
| :--- | :--- | :--- |
| **⏱️ Minute 15** | Still debating NFRs, refining entities, or writing SQL DDL. | **Cut & Commit:** Say *"Let's lock these 3 entities and 3 REST endpoints as-is so we can get boxes on the board."* Jump straight to Phase 4. |
| **⏱️ Minute 20** | Haven't drawn a single architecture box yet (still in Phase 2/3). | **Draw the V1 Spine Now:** Immediately draw `Client -> LB -> Service -> DB`. Narrate the remaining APIs *while* drawing the arrows for FR1. |
| **⏱️ Minute 28–30** | Still adding components to HLD; haven't checked in for Deep Dives. | **Force the Check-In:** Stop adding boxes. Trace the last FR in 2 sentences, then say: *"This completes our V1 end-to-end flow. I'd like to spend our last 15 minutes on Deep Dives — shall we tackle [Bottleneck A] or [Bottleneck B]?"* |
| **⏱️ Minute 32** | Still finishing HLD with only ~13 minutes left for Deep Dives. | **Triage to 1–2 High-ROI Deep Dives:** Skip secondary concerns (metrics, logging, admin cleanup). Pick the **#1 NFR bottleneck** (e.g., write contention or hot key), state 2 trade-offs, pick one, and address its failure mode in 6–7 minutes. |
| **⏱️ Minute 40** | Mid-deep-dive with 5 minutes left; haven't covered failure modes. | **Synthesize & Close Strong:** Summarize your chosen architecture, explicitly name 1 remaining limitation + how you'd mitigate it in production (DLQ, circuit breaker, or hedged requests), and hand back to the interviewer. |

---

## 🚨 Common Pitfalls & Failure Modes

> [!WARNING]
> **Top 5 Ways Senior Candidates Lose Points:**
> 1. **Premature Optimization ("Resume-Driven Design"):** Drawing Kafka, Flink, and multi-region active-active replication in minute 8 before a single `POST` endpoint works end-to-end.
> 2. **Solutioneering Without Requirements:** Jumping into boxes without locking consistency (`CP` vs. `AP`), scale (`QPS`), and explicit out-of-scope boundaries.
> 3. **Explaining 101 Concepts at Senior/Staff Level:** Spending 3 minutes explaining how a Load Balancer or consistent hashing ring works from scratch instead of stating *why* your system needs it here.
> 4. **Magic-Bullet Components:** Saying *"add Redis"* or *"use Kafka"* without specifying TTL/eviction, stampede protection (`Singleflight`), partition key selection, or consumer idempotency/DLQs.
> 5. **Silent Designing:** Going quiet for 2–3 minutes while drawing. Continuous narration lets the interviewer course-correct you early and keeps the session collaborative.
