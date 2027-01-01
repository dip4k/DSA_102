# 💾 HLD Supplementary: Database & Storage Design Deep Dive

Choosing the right storage engine is one of the highest-leverage decisions in any System Design (HLD) interview. Interviewers rarely want you to memorize every database product on the market. Instead, they want to hear **first-principles reasoning**. Show how your data's shape, read-to-write ratio, consistency needs, and scale guide your design from a single-node SQL database to a sharded, replicated, and cached architecture.

> [!TIP]
> **Everyday Analogy: Think of Your Storage Layer Like a City Library**
> You would never store every piece of library information in one giant binder. Instead, each tool matches a specific job:
> - **SQL (`PostgreSQL`, `MySQL`) is the master card catalog and loan ledger.** It enforces strict rules so the same book is never checked out to two people at once.
> - **Key-Value / Cache (`Redis`, `Memcached`) is the librarian's desk notepad.** It holds the ten most-requested answers right in front of them for instant lookup.
> - **Wide-Column / Time-Series (`Cassandra`, `TimescaleDB`) is the stack of daily archive logbooks.** Staff append new entries rapidly at the end without reorganizing old pages.
> - **Full-Text Search (`Elasticsearch`) is the subject and keyword index.** It lets visitors find every book mentioning a phrase without reading every volume cover to cover.
> - **Document DB (`MongoDB`) is a collection of self-contained project folders.** Each folder keeps varied notes, photos, and clippings together so you grab everything in one pull.

## Table of Contents
1. [Database Selection Decision Tree](#1️⃣-database-selection-decision-tree)
2. [SQL vs. NoSQL Quick Reference](#2️⃣-sql-vs-nosql-quick-reference)
3. [Sharding Strategy Guide](#3️⃣-sharding-strategy-guide)
4. [Replication Patterns](#4️⃣-replication-patterns)
5. [Caching Strategies](#5️⃣-caching-strategies)
6. [Database Optimization Tips](#6️⃣-database-optimization-tips)
7. [Common Mistakes & Solutions](#7️⃣-common-mistakes--solutions)
8. [What to Say Out Loud & Staff Curveballs](#8️⃣-what-to-say-out-loud--staff-curveballs)
9. [Quick Decision Matrix](#quick-decision-matrix)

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

1. **Highly Structured Data & Relationships -> SQL (`PostgreSQL`, `MySQL`):** Start with SQL whenever you need all-or-nothing transactions, frequent multi-table joins, or strict consistency. A single well-tuned SQL primary can carry most products far into production. Once read or write traffic outgrows it, you can add read replicas and horizontal sharding.
2. **Low-Latency Key-Value Lookups -> Key-Value Store (`Redis`, `Memcached`, `DynamoDB`):** Pick a key-value store when your app fetches records by a single known key and needs microsecond-to-millisecond latency. This makes it ideal for caches, user sessions, leaderboards, and rate limiters.
3. **Write-Heavy at Massive Scale or Time-Series -> Wide-Column / Time-Series (`Cassandra`, `HBase`, `InfluxDB`, `TimescaleDB`):** Choose wide-column stores when you ingest billions of writes per day, such as IoT telemetry, chat histories, or activity logs. They work best when you can trade strict immediate consistency for high availability and multi-region writes. Choose a time-series database when data arrives as timestamped appends that need automatic compression and fast time-range scans.
4. **Full-Text Search -> Search Engine (`Elasticsearch`, `Solr`):** Avoid running `LIKE '%keyword%'` queries against a primary SQL table at scale because they force slow full-table scans. Offload natural-language search, relevance ranking, fuzzy matching, and faceted filtering to a dedicated search index.
5. **Flexible / Semi-Structured Data -> Document DB (`MongoDB`):** Reach for a document store when your schema evolves rapidly and data is naturally nested, such as product catalogs with varying attributes or CMS pages. It shines when you can fetch a whole object in one read without running cross-collection joins.

---

## 2️⃣ SQL vs. NoSQL Quick Reference

### SQL (`PostgreSQL`, `MySQL`)

Relational databases organize data into normalized tables with strict schemas and enforce **ACID** guarantees (Atomicity, Consistency, Isolation, Durability).

- **Strengths:** SQL guarantees strong consistency and referential integrity across related tables. It supports rich ad-hoc queries with joins and aggregations, full ACID transactions, and a mature operational ecosystem.
- **Weaknesses:** Vertical scaling hits hardware ceilings sooner than horizontal scaling. Sharding a relational database across nodes adds significant operational complexity and breaks cross-shard joins. Rigid table schemas also make storing arbitrary, fast-changing JSON fields less natural.
- **Best For:** Use SQL for financial ledgers and payments where money cannot be duplicated or lost. It is also the default choice for e-commerce orders, inventory, ERP/CRM platforms, and most core business applications.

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

- **Strengths:** Key-value stores deliver microsecond-to-millisecond latency, especially when kept in memory like Redis. They scale horizontally with minimal effort through consistent hashing, and Redis ships with ready-made structures such as sorted sets, lists, and atomic counters.
- **Weaknesses:** They do not support multi-table joins or ad-hoc secondary queries unless you add indexes such as DynamoDB GSIs. Cross-key transactions are limited, and distributed deployments often default to eventual consistency.
- **Best For:** Use them for caching hot database rows, storing user sessions, and powering shopping carts. They also excel at real-time leaderboards (`ZADD`), sliding-window rate limiting, and distributed counters (`INCR`).

```text
SET user:123:session '{"id": 123, "name": "Alice", "cart": [1, 2, 3]}'
INCR counter:page_views
ZADD leaderboard 100 player1 50 player2 200 player3
LPUSH queue:tasks '{"task_id": "t_901"}'
```

---

### NoSQL Document (`MongoDB`)

Document databases store JSON-like objects where related child records are embedded directly inside the parent document, avoiding joins on read.

- **Strengths:** Document databases let schemas evolve quickly as product requirements change. They represent nested arrays and sub-documents naturally, offer rich field-level indexing, and provide built-in horizontal sharding.
- **Weaknesses:** Denormalization duplicates data, so changing a shared attribute often requires updating multiple documents. Cross-document joins (`$lookup`) run slower than SQL joins. Storing field names inside every document also increases memory and disk overhead.
- **Best For:** Choose a document store for content management systems, user profiles with varied attributes, and diverse product catalogs. It also fits mobile apps that need clean JSON sync for offline mode.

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

- **Strengths:** Wide-column stores absorb petabytes of data and millions of writes per second by appending sequentially to disk. Their peer-to-peer design removes single points of failure and supports active-active multi-region replication.
- **Weaknesses:** These clusters carry higher operational complexity than a single SQL server. They default to eventual consistency, although you can tune it with read and write quorums. Their query patterns are rigid, so you must model tables around your exact queries upfront.
- **Best For:** Use wide-column stores for time-series metrics, application logs, and IoT sensor ingestion. They are also a strong fit for chat message histories and write-heavy activity feeds.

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

- **Shard when:** You should shard once write throughput saturates a single primary node or your total dataset outgrows one machine's disk and RAM limits. Regulations that require geographic data residency can also force sharding.
- **Avoid sharding if:** Hold off on sharding if vertical scaling (upgrading CPU, RAM, or NVMe SSDs), read replicas, or caching can still absorb your load. Sharding introduces operational overhead and breaks cross-shard joins and distributed transactions.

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

- **Pros:** This pattern guarantees strong consistency for writes and keeps your mental model simple. It also scales read-heavy workloads, such as a 100:1 social feed, by adding more replicas behind a load balancer.
- **Cons:** The single primary becomes a write bottleneck and a temporary single point of failure until failover finishes. Asynchronous replication also introduces brief **replica lag**, which can serve stale reads right after a write.
- **Use Case:** Choose primary-replica replication for read-heavy web apps, news feeds, and most traditional SQL deployments.

### Pattern 2: Multi-Primary (Multi-Leader)

Multiple nodes accept writes independently and replicate changes asynchronously to one another.

- **Pros:** Multi-primary setups remove the single write bottleneck and keep accepting writes during a regional network partition. They also reduce write latency because globally distributed users write to their nearest region.
- **Cons:** When two users update the same record on different primaries at once, you get **write conflicts**. You must resolve them with Last-Write-Wins (LWW), CRDTs, or custom merge logic.
- **Use Case:** Use multi-primary replication for active-active multi-region apps and collaborative editing tools.

### Pattern 3: Leaderless (Quorum-Based)

All replicas are peers. A client sends writes to `W` replicas and reads from `R` replicas out of `N` total nodes. By enforcing `W + R > N` (for example, `N = 5`, `W = 3`, `R = 3`), at least one node in the read quorum holds the latest write. When concurrent updates happen anyway, **vector clocks** or timestamps flag the conflict so the system can reconcile it.

- **Pros:** Leaderless replication delivers very high availability and fault resilience. Any single node can fail without halting reads or writes.
- **Cons:** Waiting for a quorum response can raise tail latency compared to reading one node. Your application must also handle conflict resolution when concurrent writes diverge.
- **Use Case:** Use this pattern in highly available key-value and wide-column stores such as DynamoDB and Cassandra.

---

## 5️⃣ Caching Strategies

Caching places a fast in-memory layer (such as Redis or Memcached) in front of your database to absorb repeated reads or buffer bursty writes.

### Strategy 1: Cache-Aside (Lazy Loading)

The application manages both the cache and the database directly, loading data into the cache only when requested.

- **Step 1:** Check the cache for the requested key.
- **Step 2:** On a cache hit, return the cached value immediately.
- **Step 3:** On a cache miss, query the database for the record.
- **Step 4:** Write the fetched record into the cache with a TTL, then return it to the client.

- **Trade-Offs:** Cache-aside is simple to build and keeps RAM focused strictly on data users actually request. However, the first request for any cold key pays a cache-miss penalty. Updates to the database can also leave stale values in the cache until the TTL expires or you explicitly invalidate the key.
- **Best For:** Use cache-aside for user profiles, product detail pages, and read-heavy reference data.

### Strategy 2: Write-Through

Every write updates the cache and the database synchronously before acknowledging the client.

- **Step 1:** Write the new value to the cache.
- **Step 2:** Synchronously write the same value to the database.
- **Step 3:** Return success to the client once both writes complete.

- **Trade-Offs:** Write-through prevents stale reads immediately after a write because the cache stays in sync. The cost is roughly double the write latency, since every mutation waits for both the cache and the database to confirm.
- **Best For:** Pick write-through for critical data where stale reads are unacceptable, such as feature flags, configuration settings, or account balances.

### Strategy 3: Write-Behind (Write-Back)

The application writes to the cache and returns immediately, while a background worker flushes batched updates to the database asynchronously.

- **Step 1:** Write the new value to the cache.
- **Step 2:** Return success to the client immediately.
- **Step 3:** Asynchronously batch and persist dirty cache entries to the database.

- **Trade-Offs:** Write-behind delivers ultra-fast write latency and smooths out sudden write spikes through batching. The major risk is data loss if a cache node crashes before its background worker flushes dirty entries to disk.
- **Best For:** Use write-behind for high-volume analytics counters, session heartbeats, and video view counts where losing a few seconds of updates is acceptable.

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

- **Do index:** Focus indexes on frequently queried `WHERE` columns and foreign keys used in `JOIN` clauses. Timestamp columns used in range scans are also strong candidates.
- **Avoid indexing:** Skip low-cardinality columns like booleans, because the database still has to scan roughly half the table anyway. Also stay conservative on write-heavy tables, since every extra index slows down `INSERT` and `UPDATE` operations.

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

## 8️⃣ What to Say Out Loud & Staff Curveballs

Having the right diagram is only half the interview. Use these crisp 20-second scripts to narrate your trade-offs clearly and handle follow-up pressure from Senior and Staff interviewers.

### 20-Second Scripts for Core Decisions

- **Why start with PostgreSQL?**
  > "I am starting with PostgreSQL because our core entities are relational and need ACID transactions so we never leave partial state behind. A single tuned primary with proper B-Tree indexes can handle thousands of queries per second. I will only introduce read replicas, sharding, or NoSQL once a specific bottleneck forces it."
- **When to introduce Redis cache-aside vs. write-through?**
  > "Reads outnumber writes by roughly 20 to 1 here, so I will place Redis in front of the database using cache-aside. That keeps memory focused on hot keys and protects the primary from read spikes. If a workflow cannot tolerate brief staleness right after an update, I will switch just that write path to write-through or explicitly delete the cache key after committing to the database."

### Staff-Level Curveballs & How to Answer Them

1. **Celebrity Hot Partitions:** *"A viral celebrity account receives 100,000 requests per second on a single shard. How do you stop that shard from melting?"*
   - **Answer:** Point out that adding more shards will not fix a skewed key by itself. For **hot reads**, place a local in-process cache or Redis cache in front of the shard and replicate that hot key across multiple cache nodes. For **hot writes** (such as likes or comments), append a random salt suffix (for example, `post_99:0` through `post_99:9`) to spread writes across 10 partitions, then aggregate counts asynchronously on read or via a periodic rollup job.
2. **Replica Lag & Read-Your-Writes:** *"A user edits their bio, hits refresh, and sees the old bio. Why did that happen, and how do you fix it?"*
   - **Answer:** Explain that asynchronous replication left the read replica slightly behind the primary. To guarantee **read-your-writes**, track the timestamp or log sequence number (LSN) of the user's last write in their session or cookie. For the next few seconds—or until the replica catches up to that LSN—route that specific user's reads directly to the primary while everyone else continues reading from replicas.
3. **Dual-Write Consistency Between Database and Cache:** *"What happens if your service updates PostgreSQL, then crashes right before deleting the stale key in Redis?"*
   - **Answer:** Acknowledge that updating two systems directly is never atomic. Always commit to the database first as the source of truth, then invalidate (delete) the cache key rather than overwriting it so concurrent writers do not race and store old values. Pair that with a short safety TTL on cache entries. For strict reliability, emit the database change through the **Transactional Outbox** pattern or Change Data Capture (CDC / Debezium) so a reliable consumer guarantees cache invalidation after every commit.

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
