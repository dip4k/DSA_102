# 💾 HLD Supplementary: Database & Storage Design Deep Dive

Choosing the right storage engine is one of the highest-leverage decisions in any System Design (HLD) interview. Interviewers rarely want you to memorize every database product on the market; instead, they want to see **first-principles reasoning**: how your data's shape, read-to-write ratio, consistency needs, and scale drive your choice from a single-node SQL database to a sharded, replicated, and cached architecture.

## Table of Contents
1. [Database Selection Decision Tree](#1️⃣-database-selection-decision-tree)
2. [SQL vs. NoSQL Quick Reference](#2️⃣-sql-vs-nosql-quick-reference)
3. [Sharding Strategy Guide](#3️⃣-sharding-strategy-guide)
4. [Replication Patterns](#4️⃣-replication-patterns)
5. [Caching Strategies](#5️⃣-caching-strategies)
6. [Database Optimization Tips](#6️⃣-database-optimization-tips)
7. [Common Mistakes & Solutions](#7️⃣-common-mistakes--solutions)

---

## 1️⃣ Database Selection Decision Tree

When you start designing a system in a 45-minute interview, **default to a relational SQL database unless a clear bottleneck forces you elsewhere**. Starting with SQL gives you ACID transactions, joins, and strong consistency out of the box—and you can always introduce specialized stores (caches, search indexes, wide-column stores) as you identify specific scaling pressures.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start["🎯 Need to Store Data?"] --> Struct{"Strict Schema & ACID?"}
    Struct -->|"Yes"| SQL["🐘 SQL (PostgreSQL / MySQL)"]
    Struct -->|"No"| KV{"Low-Latency Key-Value?"}
    KV -->|"Yes"| Redis["⚡ Redis / DynamoDB"]
    KV -->|"No"| Write{"Massive Writes / Time-Series?"}
    Write -->|"Yes"| Wide["📊 Cassandra / TimescaleDB"]
    Write -->|"No"| Search{"Full-Text Search?"}
    Search -->|"Yes"| ES["🔍 Elasticsearch"]
    Search -->|"No"| Doc["📄 Document DB (MongoDB)"]

    style Start fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style SQL fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Redis fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Wide fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style ES fill:#e0f7fa,stroke:#00838f,color:#006064
    style Doc fill:#fce4ec,stroke:#c2185b,color:#880e4f
```

### How to Walk Through This Tree in an Interview

1. **Highly Structured Data & Relationships -> SQL (`PostgreSQL`, `MySQL`):** Choose SQL when you need complex transactions (all-or-nothing financial transfers), frequent multi-table joins, or strict consistency. If scale grows into billions of rows, you can pair SQL with read replicas and sharding.
2. **Low-Latency Key-Value Lookups -> Key-Value Store (`Redis`, `Memcached`, `DynamoDB`):** Choose a key-value store when you only look up data by a single key and need microsecond-to-single-digit-millisecond latency—such as caches, user sessions, leaderboards, and rate limiters.
3. **Write-Heavy at Massive Scale or Time-Series -> Wide-Column / Time-Series (`Cassandra`, `HBase`, `InfluxDB`, `TimescaleDB`):** Choose wide-column stores when you ingest billions of writes per day (IoT telemetry, chat histories, activity logs) and can trade strict immediate consistency for high availability and multi-region writes. Choose time-series databases when data is append-only with timestamps and requires periodic compression and time-range queries.
4. **Full-Text Search -> Search Engine (`Elasticsearch`, `Solr`):** Never run `LIKE '%keyword%'` on a primary SQL table at scale. Offload natural-language search, relevance ranking, fuzzy matching, and faceted filtering to a dedicated search index.
5. **Flexible / Semi-Structured Data -> Document DB (`MongoDB`):** Choose a document store when your schema evolves rapidly, data is naturally nested or hierarchical (such as product catalogs with varying attributes or CMS pages), and you rarely need cross-collection joins.

---

## 2️⃣ SQL vs. NoSQL Quick Reference

### SQL (`PostgreSQL`, `MySQL`)

Relational databases organize data into normalized tables with strict schemas and enforce **ACID** guarantees (Atomicity, Consistency, Isolation, Durability).

- **Strengths:** Strong data consistency and integrity, rich ad-hoc queries with joins and aggregations, full ACID transactions, and a mature ecosystem.
- **Weaknesses:** Vertical scaling hits hardware ceilings sooner than horizontal scaling; sharding across nodes is operationally complex and breaks cross-shard joins; rigid schemas make storing arbitrary semi-structured JSON less natural.
- **Best For:** Financial ledgers and payments (money cannot be duplicated or lost), e-commerce orders and inventory, ERP/CRM systems, and most core business applications.

```sql
-- Example: Joining normalized tables to count likes per post
SELECT p.id, p.content, COUNT(l.id) AS likes
FROM posts p
LEFT JOIN likes l ON p.id = l.post_id
WHERE p.user_id = 123
GROUP BY p.id, p.content;
```

---

### NoSQL Key-Value (`Redis`, `Memcached`, `DynamoDB`)

Key-value stores trade relational querying for raw speed and horizontal scalability by indexing everything through a primary key.

- **Strengths:** Microsecond-to-millisecond latency (especially in-memory stores like Redis), effortless horizontal scaling via consistent hashing, and built-in data structures (sorted sets, lists, atomic counters).
- **Weaknesses:** No multi-table joins or ad-hoc secondary queries (unless using DynamoDB GSIs); cross-key transactions are limited; often configured for eventual consistency.
- **Best For:** Caching hot database rows, session stores, real-time leaderboards (`ZADD`), sliding-window rate limiting, shopping carts, and distributed counters (`INCR`).

```text
SET user:123:session '{"id": 123, "name": "Alice", "cart": [1, 2, 3]}'
INCR counter:page_views
ZADD leaderboard 100 player1 50 player2 200 player3
LPUSH queue:tasks '{"task_id": "t_901"}'
```

---

### NoSQL Document (`MongoDB`)

Document databases store JSON-like objects where related child records are embedded directly inside the parent document, avoiding joins on read.

- **Strengths:** Flexible schemas that adapt quickly as product requirements change, natural support for nested arrays and sub-documents, rich field-level indexing, and built-in horizontal sharding.
- **Weaknesses:** Denormalization introduces data duplication (updating a shared attribute requires updating multiple documents); cross-document joins (`$lookup`) are slower than SQL joins; storing field names in every document increases memory and storage overhead.
- **Best For:** Content management systems (articles, comments), user profiles with varied attributes, mobile apps with offline sync, and diverse product catalogs.

```javascript
db.users.insertOne({
  _id: 123,
  name: "Alice",
  email: "alice@example.com",
  preferences: {
    theme: "dark",
    notifications: true
  },
  posts: [
    { id: 1, title: "First post", likes: 100 },
    { id: 2, title: "Second post", likes: 50 }
  ]
});

db.users.find({ "preferences.notifications": true });
```

---

### NoSQL Wide-Column (`Cassandra`, `HBase`)

Wide-column stores are distributed by design and use Log-Structured Merge-trees (**LSM trees**) to turn random writes into sequential appends, enabling massive write throughput.

- **Strengths:** Handles petabytes of data and millions of writes per second, eliminates single points of failure via peer-to-peer architecture, and supports active-active multi-region replication.
- **Weaknesses:** Operational complexity, eventual consistency by default (though tunable via quorums), and rigid query patterns—you must model your tables around your exact queries upfront.
- **Best For:** Time-series metrics and logs, chat message histories, IoT sensor ingestion, and write-heavy activity feeds.

In Cassandra, every row is routed by a **partition key** (which node owns the data) and sorted on disk by a **clustering key** (order within that partition):

| `user_id` (Partition Key) | `timestamp` (Clustering Key) | `sender_id` | `content` |
| :--- | :--- | :--- | :--- |
| `123` | `2024-01-01 12:00:00` | `456` | `"Hi"` |
| `123` | `2024-01-01 12:00:05` | `789` | `"Hello"` |

This layout makes `"Get all messages for user 123 after timestamp X"` a single sequential disk read on one partition.

---

## 3️⃣ Sharding Strategy Guide

Sharding splits a large dataset horizontally across multiple independent database nodes so no single machine holds all the data or handles all the write traffic.

### When to Shard (and When Not To)

- **Shard when:** Write throughput saturates a single primary node, total dataset size exceeds single-machine disk/RAM limits, or regulations require geographic data residency.
- **Avoid sharding if:** Vertical scaling (upgrading CPU, RAM, or NVMe SSDs), read replicas, or caching can still absorb your load. Sharding adds operational complexity and breaks cross-shard joins and distributed transactions.

### Comparing the 4 Core Sharding Strategies

| Strategy | How It Works | Key Advantage | Key Risk / Trade-Off | Best Use Case |
| :--- | :--- | :--- | :--- | :--- |
| **Range-Based** | Assign contiguous key ranges to shards (e.g., `user_id` `0–1M` -> Shard 1, `1M–2M` -> Shard 2). | Efficient range queries and simple shard additions. | Uneven load (**hotspots**) if recent IDs or dates receive most traffic. | Time-series logs or geographically partitioned data. |
| **Hash-Based** | Compute `hash(key) % num_shards` to pick the shard (e.g., `hash("user_123") % 10 = 3`). | Even data distribution with minimal hotspots. | Changing `num_shards` forces rehashing and moving nearly all keys. | Uniform workloads where range queries are unnecessary. |
| **Consistent Hashing** | Map both shards (with virtual nodes) and keys onto a hash ring; route clockwise to the next shard. | Adding or removing a node only moves roughly `1 / N` of the keys. | Slightly more complex routing logic and virtual-node tuning. | Distributed caches, CDNs, and dynamically scaling storage clusters. |
| **Directory-Based** | Maintain a lookup service mapping each `key -> shard_id` (e.g., `user_123 -> Shard 1`). | Complete flexibility to move hot tenants without changing keys. | Extra lookup hop; the directory itself must be cached and replicated. | Multi-tenant SaaS where enterprise customers need dedicated shards. |

---

## 4️⃣ Replication Patterns

Replication copies data across multiple machines to improve **read throughput**, **fault tolerance**, and **geographic latency**.

### Pattern 1: Primary-Replica (Leader-Follower)

All writes go strictly to a single **Primary** node, which streams change logs to one or more **Replicas** that serve read traffic.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    App["🖥️ App Server"] -->|"Writes (Strong Consistency)"| Primary["👑 Primary DB"]
    Primary -->|"Async Replication"| R1["📖 Replica 1"]
    Primary -->|"Async Replication"| R2["📖 Replica 2"]
    App -->|"Reads"| R1
    App -->|"Reads"| R2

    style App fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Primary fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style R1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style R2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

- **Pros:** Strong consistency for writes, simple mental model, and scales read-heavy workloads (such as a 100:1 read-to-write social feed) effortlessly.
- **Cons:** The primary is a write bottleneck and a potential single point of failure until failover completes; asynchronous replication introduces brief **replica lag** (stale reads).
- **Use Case:** Read-heavy web apps, news feeds, and most traditional SQL deployments.

### Pattern 2: Multi-Primary (Multi-Leader)

Multiple nodes accept writes independently and replicate changes asynchronously to one another.

- **Pros:** No single write bottleneck, continues accepting writes during a regional network partition, and lowers write latency for globally distributed users.
- **Cons:** Concurrent updates to the same record on different primaries create **write conflicts** that require Last-Write-Wins (LWW), CRDTs, or custom merge logic.
- **Use Case:** Multi-region active-active applications and collaborative editing tools.

### Pattern 3: Leaderless (Quorum-Based)

All replicas are peers. A client sends writes to `W` replicas and reads from `R` replicas out of `N` total nodes. By enforcing `W + R > N` (for example, `N = 5`, `W = 3`, `R = 3`), at least one node in the read quorum is guaranteed to hold the latest write, while **vector clocks** or timestamps detect concurrent conflicts.

- **Pros:** Extreme high availability and resilience—any node can fail without halting writes or reads.
- **Cons:** Higher tail latency (waiting for quorum responses) and application-level conflict resolution.
- **Use Case:** Highly available key-value and wide-column stores (DynamoDB, Cassandra).

---

## 5️⃣ Caching Strategies

Caching places a fast in-memory layer (such as Redis or Memcached) in front of your database to absorb repeated reads or buffer bursty writes.

### Strategy 1: Cache-Aside (Lazy Loading)

The application manages both the cache and the database directly, loading data into the cache only when requested.

- **Step 1:** Check the cache for the requested key.
- **Step 2:** On a cache hit, return the cached value immediately.
- **Step 3:** On a cache miss, query the database for the record.
- **Step 4:** Write the fetched record into the cache with a TTL, then return it to the client.

- **Trade-Offs:** Simple and ensures only frequently accessed data consumes RAM, but the first request for any cold key suffers a cache-miss penalty, and updates can leave stale data in the cache until TTL expiration.
- **Best For:** User profiles, product detail pages, and read-heavy reference data.

### Strategy 2: Write-Through

Every write updates the cache and the database synchronously before acknowledging the client.

- **Step 1:** Write the new value to the cache.
- **Step 2:** Synchronously write the same value to the database.
- **Step 3:** Return success to the client once both writes complete.

- **Trade-Offs:** Eliminates cache staleness on writes, but doubles write latency because every mutation waits on two systems.
- **Best For:** Critical data where stale reads are unacceptable (e.g., configuration flags, account balances).

### Strategy 3: Write-Behind (Write-Back)

The application writes to the cache and returns immediately, while a background worker flushes batched updates to the database asynchronously.

- **Step 1:** Write the new value to the cache.
- **Step 2:** Return success to the client immediately.
- **Step 3:** Asynchronously batch and persist dirty cache entries to the database.

- **Trade-Offs:** Delivers ultra-fast write latency and absorbs massive write spikes, but risks data loss if the cache node crashes before flushing to disk.
- **Best For:** High-volume analytics counters, session heartbeats, and view counts.

---

## 6️⃣ Database Optimization Tips

### Indexing

Without an index, the database performs a full `O(N)` table scan. Adding a B-Tree index turns exact lookups and range queries into `O(log N)` operations.

```sql
-- Without index: O(N) full table scan
SELECT * FROM users WHERE email = 'alice@example.com';

-- With index: O(log N) B-Tree lookup
CREATE INDEX idx_users_email ON users(email);
SELECT * FROM users WHERE email = 'alice@example.com';
```

- **Do index:** Frequently queried `WHERE` columns, foreign keys used in `JOIN` clauses, and timestamp columns used in range queries.
- **Avoid indexing:** Low-cardinality columns (like booleans, where half the table matches anyway) or write-heavy tables where every extra index slows down `INSERT` and `UPDATE` operations.

### Query Optimization

Always join on indexed primary or foreign keys rather than unindexed text columns, and avoid `SELECT *` on wide tables when you only need a few columns (enabling **covering index** scans).

```sql
-- Bad: Joins on unindexed email strings
SELECT * FROM orders o
JOIN users u ON o.email = u.email;

-- Good: Joins on indexed primary/foreign IDs
SELECT o.id, o.total, u.name
FROM orders o
JOIN users u ON o.user_id = u.id;
```

### Connection Pooling

Opening a fresh TCP and TLS database connection on every incoming HTTP request is expensive and can exhaust database file descriptors under load. A **connection pool** (such as HikariCP, PgBouncer, or built-in .NET/SQLAlchemy pools) keeps a bounded set of warm connections open and reuses them across requests, cutting per-query overhead by 10x–100x.

---

## 7️⃣ Common Mistakes & Solutions

| Mistake | Why It Hurts | How to Fix It |
| :--- | :--- | :--- |
| **Not Planning for Sharding** | Migrating a saturated single database under live production traffic is high-risk and painful. | Monitor disk/write saturation early; design shard keys and consistent hashing before hitting the ceiling. |
| **Sharding by a Skewed Key** | A celebrity user or mega-tenant concentrates traffic on a single shard (**hot partition**). | Choose high-cardinality shard keys, add random suffixes (salting) for hot keys, or use a directory service. |
| **Ignoring Replication Lag** | A user updates their profile, refreshes, hits a lagging replica, and thinks their save failed. | Enforce **read-your-writes** consistency by routing a user's reads to the primary briefly after a write. |
| **Over-Indexing** | Every `INSERT`, `UPDATE`, and `DELETE` must update every index on the table, tanking write throughput. | Audit slow-query logs regularly and drop unused or redundant indexes. |
| **No Backup / DR Strategy** | Replication protects against hardware failure, not accidental `DROP TABLE` commands or data corruption. | Pair 3x replication with automated point-in-time backups to object storage (e.g., S3) and test restores regularly. |

---

## 🎯 Quick Decision Matrix

| Requirement | Best Choice | Runner-Up |
| :--- | :--- | :--- |
| Complex ACID transactions | PostgreSQL | MySQL |
| Write-heavy, massive scale | Cassandra | HBase |
| Fast read cache | Redis | Memcached |
| Flexible / evolving schema | MongoDB | DynamoDB |
| Time-series metrics & logs | TimescaleDB | InfluxDB |
| Full-text search & ranking | Elasticsearch | Solr |
| Simple key-value at scale | DynamoDB | Redis |
| Multi-region active-active | Cassandra | Multi-region SQL |
