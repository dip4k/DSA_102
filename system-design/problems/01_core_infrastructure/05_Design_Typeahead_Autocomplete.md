# 🏗️ System Design Practice Worksheet: Design Typeahead / Search Autocomplete

> **Category:** Core Infrastructure | **Difficulty:** Medium | **Timebox:** 45 Minutes
> **Primary Patterns:** Precomputed Top-K Trie, Read/Write Decoupling, Prefix Sharding, Real-Time Trending Merge

---

## 1. Requirements (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Typeahead looks like a simple prefix search, but the latency budget is brutal: humans type a character every 150–200 ms, so if our autocomplete response takes longer than 50–100 ms, suggestions lag behind the user's fingers. We cannot run `LIKE 'prefix%'` on a database or traverse an entire Trie subtree at request time—we need precomputed Top-K lists and smart client/edge caching."*

### Functional Requirements
1. **Top-K Prefix Suggestions:** As a user types a query prefix (1 to 50 characters), return the top `K` (`5–10`) most popular matching search queries ranked by historical frequency.
2. **Continuous Popularity Updates:** Search frequencies adapt over time as users submit completed queries (hourly/daily baseline refresh).
3. **Real-Time Trending Injection:** Sudden breaking news or viral queries surface in suggestions within minutes rather than waiting for a daily batch rebuild.
- **Out of Scope:** Personalized per-user history ranking, typo/fuzzy correction (Levenshtein edit distance), multi-language/CJK tokenization, and offensive-query moderation pipeline internals (though we can note a blocklist filter).

### Non-Functional Requirements
| Requirement | Target / Expectation | Why It Matters for Design |
| :--- | :--- | :--- |
| **Scale** | `5B` searches/day (`~58K` avg QPS); with `4` keystrokes per search, **`~230K` avg / `500K+` peak Read QPS** | Requires client debouncing, CDN/browser caching for 1–2 char prefixes, and sharded in-memory Trie servers. |
| **Consistency vs. Availability** | **High Availability (AP)** + **Eventual Consistency** | Autocomplete must never block search (`99.99%` uptime); a 5-minute delay in ranking updates is completely acceptable. |
| **Latency** | `< 50 ms` server-side `p99`; `< 100 ms` end-to-end | Rules out disk I/O and live subtree sorting on the hot read path; all Trie lookups must be `O(L)` in RAM. |
| **Durability** | Best-effort for raw keystroke logs; durable S3 snapshots for compiled Tries | Losing 1% of search analytics logs is tolerable, whereas losing the compiled Trie snapshot would break reads. |

### Back-of-the-Envelope Estimation (Only What Drives Design)
- **Read QPS:** `5B` searches/day * `4` prefix requests/search = `20B` requests/day (`~231K` avg QPS, **`~500K–700K` peak QPS**). Client debouncing (`100–150 ms`) and edge caching on 1–2 character prefixes cut origin QPS by `50–70%`.
- **Write QPS:** `5B` completed searches/day = `~58K` avg / `~150K` peak analytics events/sec into Kafka (not directly into the Trie!).
- **Trie RAM Footprint:** Assume `50M` unique popular query strings (long-tail 1-off queries are pruned), average `20` chars (`20 bytes`). A compressed Radix/Patricia Trie storing Top-10 query references per node takes roughly **`10–30 GB` of RAM**—small enough to fit on a single high-memory node, or cleanly **sharded by prefix** (`a–z`) across `4–8` shards for QPS and fault isolation.

Because humans tap a new key every 150 to 200 milliseconds, any autocomplete service that touches disk or scans millions of rows under a 500K+ peak QPS burst will immediately fall behind the user's fingers. Notice how those two numbers—the strict sub-50 ms server latency target and the massive read-to-write asymmetry—force a foundational architectural choice before we even draw a box. We cannot store raw analytics events and serve live prefix suggestions from the same mutable database table. Instead, we need a clean split in our data model: an append-only event stream that absorbs completed searches asynchronously, and a read-optimized, immutable in-memory structure designed solely for fast prefix lookups.

---

## 2. Core Entities (~4 minutes)

> 💭 **Thinking Out Loud:**
> *"Our data model splits cleanly into two worlds: an append-only search query stream for offline aggregation, and a read-optimized, immutable Trie snapshot with precomputed Top-K arrays at every node."*

| Entity | Key Fields | Storage & Notes |
| :--- | :--- | :--- |
| **`SearchLogEvent`** | `query`, `locale`, `timestamp`, `user_region` | Kafka -> S3/Data Lake. Raw completed search queries. |
| **`QueryFrequency`** | `query`, `decayed_score`, `window_bucket` | Spark / RocksDB / Postgres. Exponentially decayed popularity score (`score = old * 0.9 + new`). |
| **`TrieNode`** | `prefix_char`, `children_map`, `top_k_queries[]`, `is_terminal` | In-Memory Compressed Trie (snapshot stored in S3). `top_k_queries` holds pre-sorted `[(query, score)]` of size `<= 10`. |
| **`TrendingPrefix`** | `prefix`, `zset(query -> count)` | Redis `ZSET` (short `15m` TTL). Captures sudden viral spikes between batch Trie builds. |

### Concrete Schema & Indexes
```sql
-- Offline / Batch Aggregated Query Scores (e.g., PostgreSQL / ClickHouse / Parquet)
CREATE TABLE query_frequencies (
    query_hash     CHAR(64) PRIMARY KEY,
    query_text     VARCHAR(128) NOT NULL,
    decayed_score  DOUBLE PRECISION NOT NULL,
    is_blocked     BOOLEAN NOT NULL DEFAULT FALSE,
    updated_at     TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_query_freq_score ON query_frequencies (decayed_score DESC)
    WHERE is_blocked = FALSE;
```
- **In-Memory Trie Node Layout:** Each node stores `top_k: List<(string, int)>` (max `10` items), turning prefix lookup into `O(L)` pointer hops with zero subtree traversal.

To picture why a precomputed Top-K Trie feels almost instantaneous, think of a thumb-indexed dictionary where every letter tab already has a sticky note listing the Top 10 most-asked words underneath it. When someone asks for suggestions starting with `"sys"`, you do not flip through thousands of pages under the `"S"` section and tally them up on the spot—you jump straight to the `"s" -> "y" -> "s"` tab and read the sticky note sitting right there. The trade-off is that keeping those sticky notes fresh happens behind the scenes in batch and streaming jobs rather than on the user's critical path. With this split data model clear, we can define a minimal API contract that keeps reads aggressively cacheable and writes completely fire-and-forget.

---

## 3. API / System Interface (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"The read API is a single `GET` endpoint optimized for CDN/browser caching, while completed searches are logged asynchronously so we never slow down the user's actual search results."*

### Endpoint 1: Fetch Autocomplete Suggestions
```http
GET /v1/suggest?q=sys&limit=5&locale=en-US
Cache-Control: public, max-age=300

-> 200 OK
{
  "prefix": "sys",
  "suggestions": [
    { "text": "system design interview", "score": 98400 },
    { "text": "system design primer", "score": 74200 },
    { "text": "systemverilog", "score": 41000 },
    { "text": "systemctl restart", "score": 38500 },
    { "text": "systemd service", "score": 31200 }
  ]
}
```
- **Validation & Rate Limiting:** Returns `400 Bad Request` if `q.length > 50` and `429 Too Many Requests` if a bot scrapes keystrokes without debouncing.

### Endpoint 2: Log Completed Search (Async Fire-and-Forget)
```http
POST /v1/search/events
Content-Type: application/json

{
  "query": "system design interview",
  "locale": "en-US",
  "timestamp": "2026-12-23T11:00:00Z"
}

-> 202 Accepted
```

---

## 4. High-Level Design & Data Flow (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Let's evolve this from a naive database query into a decoupled read/write architecture: V1 shows why SQL `LIKE` fails, V2 introduces the precomputed Top-K Trie with an offline Kafka/Spark builder, and V3 adds prefix sharding, CDN edge caching for short prefixes, and a real-time Redis trending layer."*

In a real interview, jumping straight to a sprawling diagram full of caches, shards, and stream processors makes it hard for the interviewer to follow your reasoning. Instead, we will walk through three progressive versions that earn every new component only after exposing a concrete bottleneck. Version 1 proves why a straightforward relational query collapses under typing bursts, Version 2 introduces our decoupled offline builder and precomputed Top-K Trie to achieve sub-millisecond reads, and Version 3 layers on edge caching, traffic-aware sharding, and a real-time trending merge so the system survives global peak traffic while still surfacing breaking news within minutes.

### Version 1: Simple (Baseline MVP)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Client["📱 Browser / App"] --> LB["⚖️ Load Balancer"]
    LB --> API["⚙️ Suggest API"]
    API -->|"LIKE 'sys%'"| DB[("🗄️ PostgreSQL<br/>(Query Table)")]

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style LB fill:#ede7f6,stroke:#4527a0,color:#311b92
    style API fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style DB fill:#ffebee,stroke:#c62828,color:#b71c1c
```

#### Block Explanation
- **Browser (`Client`):** Fires a request on every keystroke.
- **Suggest API (`API`):** Runs `SELECT query_text FROM query_frequencies WHERE query_text LIKE 'sys%' ORDER BY decayed_score DESC LIMIT 5`.
- **Where V1 Breaks:** Even with a B-Tree index, scanning and sorting millions of matching rows for a 1–2 character prefix like `'s%'` takes hundreds of milliseconds, and `500K` QPS immediately melts PostgreSQL.

### Version 2: Better (Precomputed Top-K Trie + Offline Pipeline)

> 🗣️ **Transition Cue:** *"Notice the biggest reliability win here: if we mutated the live Trie on every search query, writers would fight readers for locks during peak 500K+ QPS typing bursts and blow past our latency budget. By keeping the serving Trie completely read-only and rebuilding new snapshots offline through Kafka and Spark, we eliminate write-lock contention entirely."*

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Client["📱 Client<br/>(150ms Debounce)"] --> LB["⚖️ Load Balancer"]
    LB --> TrieSvc["⚡ Trie Read Fleet<br/>(In-Memory Top-K)"]
    Client -.->|"Completed Search"| Kafka["📨 Kafka"]
    Kafka --> Spark["🔥 Spark Aggregator<br/>(Hourly)"]
    Spark -->|"Build & Snapshot"| S3[("📦 S3 Trie Snapshots")]
    S3 -.->|"Rolling Reload"| TrieSvc

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style LB fill:#ede7f6,stroke:#4527a0,color:#311b92
    style TrieSvc fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Kafka fill:#eceff1,stroke:#455a64,color:#263238
    style Spark fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style S3 fill:#fffde7,stroke:#f9a825,color:#f57f17
```

#### Block Explanation
- **Trie Read Fleet (`TrieSvc`):** Holds the compiled Trie in RAM with `Top-10` results precomputed at every node. Lookups take `< 1 ms` in `O(L)` time.
- **Offline Pipeline (`Kafka` -> `Spark` -> `S3`):** Aggregates completed searches hourly with exponential decay, builds a brand-new immutable Trie snapshot, filters blocked terms, and uploads it to S3 for zero-downtime rolling reloads across `TrieSvc`.

### Version 3: Enhanced (CDN Edge + Prefix Sharding + Real-Time Trending)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 14}}}%%
flowchart LR
    Client["📱 Client"] -->|"1-2 Char Hits"| CDN["🌐 CDN / Edge Cache"]
    CDN -->|"Miss"| Router["🔀 Prefix Router<br/>(Traffic-Aware Shards)"]
    Router --> ShardA["⚡ Trie Shard a-c"]
    Router --> ShardB["⚡ Trie Shard d-z"]
    Router --> Trend["🔥 Redis Trending<br/>(15m Sliding Window)"]
    Kafka["📨 Kafka"] --> Flink["🌊 Flink Stream<br/>(Viral Spikes)"]
    Flink --> Trend

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style CDN fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Router fill:#ede7f6,stroke:#4527a0,color:#311b92
    style ShardA fill:#e0f7fa,stroke:#00838f,color:#006064
    style ShardB fill:#e0f7fa,stroke:#00838f,color:#006064
    style Trend fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style Kafka fill:#eceff1,stroke:#455a64,color:#263238
    style Flink fill:#fff3e0,stroke:#ef6c00,color:#e65100
```

#### Block Explanation
- **CDN / Edge Cache (`CDN`):** Caches 1- and 2-character prefixes (`"a"`..`"zz"`, only `~700` combinations) at the edge for `5–15 minutes`, absorbing over half of all global keystroke QPS.
- **Prefix Router & Shards (`Router`, `ShardA`, `ShardB`):** Routes prefixes using a traffic-aware range map stored in ZooKeeper/etcd so hot letters (`s`, `c`, `a`) get dedicated shards while rare prefixes (`x–z`) share a shard.
- **Real-Time Trending Layer (`Flink` -> `Trend`):** Aggregates sudden viral spikes in a 15-minute window into Redis `ZSET`s. The Prefix Router merges the Base Trie `Top-5` with Redis Trending `Top-5` in `< 2 ms`.

### HLD Evolution Comparison Table
| HLD Version | What Changed | Bottleneck Solved | Trade-Off Added |
| :--- | :--- | :--- | :--- |
| **Version 1: Simple** | SQL `LIKE 'prefix%'` | Baseline prefix matching | Melts DB at `> 500` QPS; slow 1-char scans |
| **Version 2: Better** | In-memory Top-K Trie + Spark/S3 pipeline | Sub-millisecond `O(L)` reads; decoupled writes | `1–24 hr` lag for breaking news; single-node RAM limit |
| **Version 3: Enhanced** | CDN edge cache + Traffic-aware shards + Flink/Redis trending | Absorbs `500K+` QPS; surfaces viral queries in minutes | Added merge/dedup complexity and shard-map management |

### Step-by-Step Data Flow
1. User types `"sys"`; after a `150 ms` debounce, the client checks its local browser cache, then sends `GET /v1/suggest?q=sys`.
2. Short prefixes (`<= 2` chars) hit the CDN directly; longer prefixes pass to the Prefix Router.
3. The Prefix Router queries the assigned `Trie Shard` (`O(3)` hops -> returns precomputed Top-5) and optionally checks `Redis Trending` in parallel, merging and deduplicating the results in `< 5 ms`.
4. When the user hits Enter, `POST /v1/search/events` pushes the completed query to Kafka for both Flink (real-time trending) and Spark (hourly decayed Trie rebuild).

---

## 5. Deep Dives (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Let's dig into the three areas interviewers always probe on Typeahead: how we shrink the Trie in RAM, how we shard without creating hot spots, and how we cut QPS before it ever hits our origin."*

Once the high-level V3 design is on the board, interviewers typically shift from macro boxes to the practical engineering hazards that break naive implementations in production. Holding tens of millions of prefixes in memory demands careful compression and zero-stall reload mechanics, splitting keys alphabetically invites severe hot spots on common starting letters, and sending every single raw keystroke to your backend wastes enormous compute. The three deep dives below tackle each of those risks directly.

### Deep Dive 1: Trie Memory Optimization & Safe Reloads
- **Radix / Patricia Compression:** Merge single-child chains (e.g., `"systemdesig"` -> `"n"`) into one edge, cutting node count by `50–70%`.
- **Prune Long-Tail Noise & Cap Depth:** Drop queries seen fewer than `N` times and only build Trie nodes up to depth `20–30` characters (beyond 20 chars, fallback to normal search).
- **Double-Buffered Blue/Green Reload:** Each Trie server downloads the new S3 snapshot into an off-heap/secondary Trie instance in the background and atomically swaps the root pointer in `1 microsecond`—zero read stalls.

### Deep Dive 2: Traffic-Aware Prefix Sharding
| Sharding Strategy | Load Balance | Rebalancing Effort | Verdict |
| :--- | :--- | :--- | :--- |
| **Naive Alphabet (`a–m`, `n–z`)** | ❌ Terrible (`s`, `c`, `a` overload Shard 1) | Manual | ❌ Reject |
| **Hash(`prefix`)** | ✅ Even | Breaks prefix locality | ⚠️ Harder to cache/debug |
| **Dynamic Traffic-Aware Range Map** | ✅ Balanced by historical QPS (`a–b`, `c`, `d–g`, ...) | Automated via Spark + `etcd` | ✅ **Production Standard** |

### Deep Dive 3: Client & Edge QPS Reduction
- **Debouncing (`100–150 ms`):** Skips intermediate keystrokes for fast typists, cutting QPS by `~40%`.
- **Browser Local Cache:** Cache responses for the active session (`max-age=300`) so pressing Backspace (`"syst"` -> `"sys"`) hits local memory with `0` network calls.
- **No-Op on Long Queries:** Disable autocomplete calls once `q.length > 50`.

---

## 6. Failure Modes & Graceful Degradation

| Component Failure | Impact on Users | Mitigation / Fallback |
| :--- | :--- | :--- |
| **Redis Trending Store Down** | Viral breaking-news queries missing for a few hours | Circuit breaker skips Redis merge and returns Base Trie Top-K seamlessly (`< 5 ms`). |
| **Trie Shard Node Crashes** | `1/N` of prefixes lose a replica | L7 Load Balancer routes to healthy shard replicas; auto-scaler boots replacement pulling latest snapshot from S3. |
| **Corrupt / Poisoned Trie Build** | Bad or offensive suggestions | Run automated canary validation (top-1000 golden prefixes + profanity filter) on S3 snapshot before swapping pointers. |

---

## 7. Common Follow-Up Curveballs ("What If?" Q&A)

1. **What if a user makes a typo like `"systm"` and still expects `"system design"`?**
   - *Answer:* Do not run fuzzy Levenshtein inside the hot Trie (`O(L)` breaks). Instead, precompute common 1-edit-distance misspellings offline as aliases, or fall back to an Elasticsearch/BM25 fuzzy query *only* when the Trie returns `0` results.
2. **How do you remove an offensive or legally restricted query immediately without waiting for the next hourly Trie build?**
   - *Answer:* Maintain a small, globally pushed `blocklist` hash set (pushed via `etcd`/AppConfig in `< 5s`) checked by the Prefix Router right before returning suggestions.
3. **What if we need personalized suggestions (e.g., user's own past searches)?**
   - *Answer:* Keep the global Trie 100% shared and stateless, and merge it client-side (or at the API gateway) with the user's last `20–50` personal searches stored in local storage or a small Redis hash.

> [!TIP]
> **Senior Signals vs. Red Flags**
> - **✅ Senior Signal:** Precomputing Top-K at every Trie node for `O(L)` reads, separating the hot read path from the Kafka/Spark offline Trie builder, using client debouncing + CDN for 1–2 char prefixes, and adding a Redis real-time trending merge.
> - **❌ Red Flag:** Running `SQL LIKE 'prefix%'` on a database, mutating a live in-memory Trie on every search request (lock contention), or traversing the entire subtree on every keystroke.
