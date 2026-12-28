# 📘 Week 18 Complete Playbook: Probabilistic Data Structures & Algorithmic Systems

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [Day 1 →](Week_18_Day_01_Meet_In_The_Middle_Instructional.md)
> 
> 💡 **Instructor Note:** *Welcome to Week 18! By the time you reach this stage of interview prep, brute-force loops and standard hash maps aren't enough—you're dealing with inputs that are either too exponential (`N = 40`), too massive to fit in RAM (billions of events), or distributed across changing servers. In this playbook, you and I will break down each of these "impossible" constraints into simple physical analogies, clear interview talk tracks, and production-ready C# and Python code.*

---

## 🎯 Executive Summary: How to Pick the Right Tool in 10 Seconds

When an interviewer throws a constraint at you that breaks standard `O(N log N)` or `O(N)` hash-map solutions, use this decision flow to pick your pattern immediately:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Q1{"🎯 What problem are<br/>you solving?"} -->|"Exact Search /<br/>Offline Queries"| Q2{"🔍 Input shape?"}
    Q1 -->|"Massive Stream /<br/>Approximate Stats"| Q3{"📊 What metric?"}
    Q1 -->|"Distributed Sharding /<br/>Traffic Control"| Q4{"⚡ System goal?"}

    Q2 -->|"N around 30-46<br/>Exponential"| A1["✂️ Meet-in-the-Middle<br/>Split in two halves"]
    Q2 -->|"Offline array ranges<br/>or tree paths"| A2["📦 SQRT / Mo's or<br/>Heavy-Light Decomp"]

    Q3 -->|"Set membership<br/>Zero false negatives"| A3["🌸 Bloom Filter<br/>k bit probes"]
    Q3 -->|"Frequency or<br/>Unique count"| A4["📈 Count-Min Sketch<br/>or HyperLogLog"]

    Q4 -->|"Dynamic nodes<br/>Minimal key moves"| A5["⭕ Consistent Hash Ring<br/>Virtual nodes"]
    Q4 -->|"Smooth bursts<br/>No background thread"| A6["🪣 Token Bucket<br/>On-demand refill"]

    style Q1 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Q2 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Q3 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style Q4 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style A1 fill:#ede7f6,stroke:#4527a0,color:#311b92
    style A2 fill:#ede7f6,stroke:#4527a0,color:#311b92
    style A3 fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style A4 fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style A5 fill:#e0f2f1,stroke:#00695c,color:#004d40
    style A6 fill:#e0f2f1,stroke:#00695c,color:#004d40
```

---

## 🧠 Pattern Decision Matrix (With Full Space Breakdown)

In a senior interview, always separate **Auxiliary Space** (working memory your algorithm allocates) from **Output Space** (the memory required to return the answer).

| Problem Trigger / Systems Need | Recommended Pattern | Time Complexity | Auxiliary Space | Output Space | Real-World Anchor |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Subset/combination search with `N in [30, 46]` and huge targets (`> 10^9`)** | **Meet-in-the-Middle** | `O(N * 2^(N/2))` | `O(2^(N/2))` | `O(1)` (or `O(K)` if returning subsets) | Financial portfolio matching, split-key cryptography |
| **Offline range queries where adding/removing is easy, but merging isn't (e.g., distinct count)** | **Mo's Algorithm** | `O((N + Q) * sqrt(N))` | `O(N)` | `O(Q)` (one answer per query) | ClickHouse granule chunking, Parquet row-group stats |
| **Write-heavy range updates with infrequent point/range reads** | **SQRT Decomposition** | `O(1)` or `O(sqrt(N))` update, `O(sqrt(N))` query | `O(sqrt(N))` blocks + `O(N)` array | `O(Q)` for query results | High-throughput telemetry buffers |
| **Dynamic path sum/max + subtree updates on a tree** | **Heavy-Light Decomposition (HLD)** | `O(log^2 N)` path, `O(log N)` subtree | `O(N)` (chains + segment tree) | `O(1)` per query | ZooKeeper subtree leases, Linux VFS directory trees |
| **Avoid slow disk reads for keys that don't exist** | **Bloom Filter** | `O(k)` bit probes per check | `~10` bits per item (`O(n * log2(1/p))`) | `O(1)` (`bool`) | **Apache Cassandra / RocksDB SSTables** |
| **Track top-K frequent items in an unbounded stream** | **Count-Min Sketch** | `O(d)` counters per update | `O(w * d)` (~50 KB fixed) | `O(1)` per point query | **Cloudflare / Akamai CDN TinyLFU Cache** |
| **Count unique users (DAU) across billions of events** | **HyperLogLog (HLL)** | `O(1)` per event | **~12 KB fixed** (`16,384` registers) | `O(1)` (`long` estimate) | **Redis PFADD/PFCOUNT, Google BigQuery** |
| **Route keys across servers that join and leave (`N +/- 1`)** | **Consistent Hash Ring** | `O(log(N * V))` per lookup | `O(N * V)` ring entries | `O(1)` (node ID) | **Amazon DynamoDB, Apache Cassandra, Discord** |
| **Smooth API traffic bursts without background timer threads** | **Token Bucket Rate Limiter** | `O(1)` per request | `O(1)` per key | `O(1)` (`bool`) | **Stripe API, AWS API Gateway** |

---

## 🎙️ Clarifying Bounds & Contracts (Ask Before Coding)

Before you write a single line of code, show senior judgment by locking down the contract:

1. **For Search & Query Problems (Days 1–3):**
   - *"How big is `N`, and how big are the element values?"* (`N = 40` screams Meet-in-the-Middle; values up to `10^9` mean we need 64-bit `long` in C# to prevent overflow and we cannot use a DP table indexed by sum.)
   - *"Are all queries given upfront (offline), or must we answer each one before seeing the next (online)?"* (Offline unlocks Mo's Algorithm; online forces Segment Trees or HLD.)
2. **For Probabilistic Data Structures (Day 4):**
   - *"Can we tolerate a small false-positive rate (say 1%), and is a false negative strictly unacceptable?"* (If false negatives are forbidden, Bloom Filter works; if we need exact counts with zero error, we need a hash map and more RAM.)
   - *"Do we ever need to delete items?"* (Standard Bloom Filters do not support deletion—you'd need a Counting Bloom Filter.)
3. **For Algorithmic Systems (Day 5):**
   - *"Will multiple threads hit this rate limiter or hash ring concurrently?"* (Determines whether we need `lock` / `ReaderWriterLockSlim` / atomic CAS.)
   - *"Could system clock adjustments (NTP) make timestamps jump backward?"* (Always use monotonic clocks like `Stopwatch.GetTimestamp()` in C# or `time.monotonic()` in Python.)

---

## 🏛️ First-Principles Intuition: Naive -> Bottleneck -> Pattern Pivot

Let's walk through *why* each Week 18 technique exists, starting from a physical analogy and evolving from the naive brute force.

### 1. Meet-in-the-Middle (Day 1)
- **Physical Analogy:** Imagine trying to find two puzzle pieces from a box of 40 pieces that weigh exactly 100 grams together. Checking every combination of 40 pieces takes `2^40` (over a trillion) tries. Instead, dump 20 pieces on the left side of your desk and 20 on the right. List every weight you can make on the left (`2^20` = ~1 million) and every weight on the right (`2^20` = ~1 million). Now you just match left weights with `100 - left_weight` on the right!
- **Naive -> Bottleneck -> Pivot:**
  - *Naive:* Backtracking over all `N` items takes `O(2^N)` time. At `N = 40`, `2^40` is `1.09 * 10^12` operations—way too slow.
  - *Bottleneck:* The exponent `N` grows too fast when we explore all choices in one giant tree.
  - *Pivot:* Split the input into two halves of size `N/2`. Generate all subset sums for each half iteratively (doubling the list of sums as each new element arrives, avoiding recursion stack overhead). Sort one half, then use two pointers or binary search to pair them up.
- **Why It Works & Complexity:**
  - Generating each half takes `O(2^(N/2))`. Sorting takes `O((N/2) * 2^(N/2))`, and two-pointer matching takes `O(2^(N/2))`.
  - **Time:** `O(N * 2^(N/2))` (for `N = 40`, ~20 million ops instead of 1 trillion).
  - **Auxiliary Space:** `O(2^(N/2))` (`2^20 * 8` bytes = **8 MB**, which fits comfortably inside a modern CPU's L3 cache). **Output Space:** `O(1)`.
- **What to Say Out Loud:** *"Since `N` is around 40 and the target sum is too large for a DP table, `O(2^N)` will time out. If I split the array in half, each side only has `2^20` (~1 million) subsets. I can generate both halves, sort one, and match them with two pointers in `O(N * 2^(N/2))`."*

### 2. Square Root Decomposition & Mo's Algorithm (Day 2)
- **Physical Analogy:** Think of reading a 10,000-page encyclopedia to answer 10,000 questions about different page ranges. If you flip randomly from page 50 to page 9,000 and back to page 60, your fingers will fall off. Instead, group questions by which *chapter* (block of size `B`) they start in, and within each chapter, answer them in order of their ending page. Even better: walk forward on even chapters and backward on odd chapters—like mowing a lawn in a snake pattern—so you never rewind across the whole book.
- **Naive -> Bottleneck -> Pivot:**
  - *Naive:* Answering `Q` range queries by scanning `[L, R]` each time takes `O(N * Q)` time.
  - *Bottleneck:* Recomputing the whole range from scratch when the next query overlaps 90% with the previous one.
  - *Pivot (Mo's Algorithm):* Sort all offline queries into blocks of size `B` by their left endpoint `L`. Inside each block, sort by `R` (ascending on even blocks, descending on odd blocks—a serpentine sort that cuts pointer travel in half). Then slide `[curL, curR]` one step at a time.
- **Why It Works & Complexity:**
  - Inside a block of size `B`, the left pointer moves at most `B` steps per query (`Q * B` total). Across `N / B` blocks, the right pointer sweeps at most `N` steps per block (`(N / B) * N = N^2 / B` total). Balancing `Q * B = N^2 / B` gives the sweet spot `B = N / sqrt(Q)`.
  - **Time:** `O((N + Q) * sqrt(N))`. **Auxiliary Space:** `O(N)` for frequency/state tracking. **Output Space:** `O(Q)`.
- **What to Say Out Loud:** *"Because distinct-element counts aren't easily mergeable like sums, and all queries are given upfront, I can sort the queries into `sqrt(N)`-sized blocks and slide a single two-pointer window across them in `O((N + Q) * sqrt(N))`."*

### 3. Heavy-Light Decomposition (HLD) (Day 3)
- **Physical Analogy:** Imagine a highway network shaped like a tree. At every fork in the road, one branch leads to a huge city (the "heavy" child with the largest subtree) and the other leads to a tiny village (a "light" child). If you paint the road to the biggest child as a continuous expressway ("heavy chain"), any trip from any village to the capital only has to switch highways at most `log2(N)` times—because every time you leave a highway onto a side road, the population of your remaining subtree drops by at least half!
- **Naive -> Bottleneck -> Pivot:**
  - *Naive:* Walking up a tree node-by-node to compute a path sum/max takes `O(N)` per query on a skewed tree.
  - *Bottleneck:* Trees aren't flat arrays, so we can't directly drop a Segment Tree onto a path.
  - *Pivot:* Run a first DFS to compute subtree sizes and pick each node's heaviest child. Run a second DFS that always visits the heavy child *first*, assigning contiguous array positions along each heavy chain. Now a single Segment Tree handles both subtree queries (one contiguous slice `[pos[u], pos[u] + size[u] - 1]`) and path queries (at most `log2(N)` chain jumps).
- **Why It Works & Complexity:**
  - Crossing a light edge `(u, v)` means `size(v) < size(u) / 2`, so you can cross at most `log2(N)` light edges on any root-to-leaf path.
  - **Time:** `O(log^2 N)` per path query (`log N` chains * `log N` Segment Tree query), `O(log N)` per subtree query. **Auxiliary Space:** `O(N)`. **Output Space:** `O(1)` per query.
- **What to Say Out Loud:** *"By decomposing the tree into heavy chains and numbering heavy children consecutively, I flatten the tree into a single array. A subtree becomes one range, and any path crosses at most `log2(N)` chains, giving `O(log^2 N)` path queries with a Segment Tree."*

### 4. Bloom Filter (Day 4)
- **Physical Analogy:** Picture a coat check with 1,000 numbered hooks, all initially empty. When a guest checks a coat, you run their name through 3 different hash rules and flip on the switches at those 3 hooks. Later, someone asks, *"Is Alice's coat here?"* You check Alice's 3 hooks. If *even one* hook is still off, Alice **definitely** never checked her coat (0% false negatives). If all 3 hooks are on, Alice is *probably* here—though those 3 hooks might have been flipped on by Bob and Charlie's coats combined (a small false positive).
- **Naive -> Bottleneck -> Pivot:**
  - *Naive:* Storing 100 million keys in a `HashSet<string>` takes gigabytes of RAM just to answer *"is this key in the database?"*
  - *Bottleneck:* Storing the full keys consumes far too much memory when most lookups are for keys that don't exist.
  - *Pivot:* Store only a compact bit array of `m` bits and use `k` independent bit positions per item. To avoid running `k` expensive cryptographic hashes, the Kirsch-Mitzenmacher trick lets us compute just two base hashes `h1(x)` and `h2(x)` and generate all `k` positions via `(h1(x) + i * h2(x)) mod m`.
- **Why It Works & Complexity:**
  - To target false positive rate `p` for `n` items, size the bit array at `m = -(n * ln(p)) / (ln(2)^2)` (roughly `1.44 * n * log2(1 / p)` bits—about 10 bits per item for 1% error) and pick `k = (m / n) * ln(2)` (~7 hashes for 1% error).
  - **Time:** `O(k)` per add/check. **Auxiliary Space:** `O(m)` bits (~10 bits/item). **Output Space:** `O(1)`.
- **What to Say Out Loud:** *"We can put an in-memory Bloom Filter in front of disk/DB lookups. It uses ~10 bits per key for a 1% false-positive rate and guarantees zero false negatives, cutting out 99% of wasted disk reads for missing keys."*

### 5. Count-Min Sketch (Day 4)
- **Physical Analogy:** Imagine counting how many times each word appears in a live chat stream of millions of users, using only a tiny 4x1000 grid of tally counters. Each row uses a different hash function. When a word arrives, you increment one counter in each of the 4 rows. Because other words might collide into the same bucket, any single counter can only *over-count*, never *under-count*. So when you want the count for `"hello"`, you look at all 4 rows and take the **minimum**—the row with the least collision noise!
- **Naive -> Bottleneck -> Pivot:**
  - *Naive:* A `Dictionary<string, long>` for every unique item in a billion-event stream explodes memory.
  - *Bottleneck:* Unbounded key cardinality makes exact per-key counters impossible in fixed RAM.
  - *Pivot:* Trade a tiny, bounded over-estimation for constant memory using a `d x w` matrix of counters.
- **Why It Works & Complexity:**
  - Choose width `w = ceil(e / epsilon)` (where `e approx 2.71828`) and depth `d = ceil(ln(1 / delta))`. Then with probability `1 - delta`, the estimate `a_hat(x)` stays within `a(x) <= a_hat(x) <= a(x) + epsilon * N`, where `N` is the total stream count.
  - **Time:** `O(d)` per update/query. **Auxiliary Space:** `O(w * d)` (typically ~50 KB). **Output Space:** `O(1)`.
- **What to Say Out Loud:** *"For heavy-hitter tracking in bounded RAM, a Count-Min Sketch uses a fixed `d x w` counter matrix. Collisions only inflate counts, so taking the minimum across `d` rows gives a tight upper bound in `O(1)` memory."*

### 6. HyperLogLog (Day 4)
- **Physical Analogy:** Suppose your friend flips a coin repeatedly and tells you, *"My longest streak of heads in a row today was 10!"* You can reasonably guess they flipped the coin around `2^10 = 1,024` times—even if they didn't keep a list of every flip. HyperLogLog hashes each user ID into a binary string and looks at the **number of leading zeros** (like a streak of heads). To avoid one lucky coin flip skewing the whole guess, it splits users into `m = 16,384` buckets, tracks the max leading zeros in each bucket, and averages them using a harmonic mean (which dampens extreme outliers).
- **Naive -> Bottleneck -> Pivot:**
  - *Naive:* Counting unique daily active users (DAU) with a `HashSet` takes gigabytes across hundreds of millions of IDs.
  - *Bottleneck:* Storing every distinct ID just to return a single integer count wastes massive memory.
  - *Pivot:* Store only the maximum leading-zero count (6 bits) in `m = 2^b` registers.
- **Why It Works & Complexity:**
  - With `b = 14` (`m = 16,384` registers, 6 bits each = **12 KB** total), the standard error is `1.04 / sqrt(m) approx 0.81%`. For small counts (`E <= 2.5 * m`) with empty registers, fall back to Linear Counting: `m * ln(m / zero_registers)`.
  - **Time:** `O(1)` per event. **Auxiliary Space:** `O(m)` (**12 KB** fixed). **Output Space:** `O(1)`.
- **What to Say Out Loud:** *"If we only need unique counts within ~1% accuracy, HyperLogLog tracks leading-zero patterns across 16,384 tiny registers—fitting billions of unique users into just 12 KB of RAM."*

### 7. Consistent Hash Ring & Token Bucket (Day 5)
- **Physical Analogy (Consistent Hash Ring):** Place all your cache servers on a clock face (0 to 360 degrees). To store a key, hash it to an angle on the clock and walk clockwise until you hit the first server. If you add a new server at 3 o'clock, *only* the keys between 2 o'clock and 3 o'clock move—every other key stays put. Giving each physical server `V` virtual spots around the clock keeps the slices even.
  - *Complexity:* `O(log(N * V))` lookup via binary search; adding 1 node moves only `1 / (N + 1)` of keys; load variance shrinks as `O(1 / sqrt(V))`.
- **Physical Analogy (Token Bucket):** Imagine a bucket that holds at most `Capacity` tokens and fills at `RefillRate` tokens per second. Instead of paying a worker to drop a token into the bucket every millisecond (background thread), you just check your watch whenever a customer arrives: *"How many seconds since the last customer? Multiply by `RefillRate`, cap at `Capacity`, and take 1 token."*
  - *Formula:* `delta_t = max(0, T_now - T_last)`, `Tokens_current = min(Capacity, Tokens_last + delta_t * RefillRate)`.
  - *Complexity:* `O(1)` time, `O(1)` auxiliary space, `O(1)` output space.

---

## 🧪 Concrete Edge-Case Dry Runs

### Dry Run 1: Bloom Filter (`m = 8` bits, `k = 2` hashes)
Let's trace adding `"alice"` and `"bob"`, then querying `"alice"`, `"carol"` (true negative), and `"dave"` (a false positive collision).

| Step | Operation | Simulated Hash Indices (`mod 8`) | Bit Array `[0..7]` After Step | Return / Note |
| :--- | :--- | :--- | :--- | :--- |
| **Step 1** | Init | — | `[0, 0, 0, 0, 0, 0, 0, 0]` | Empty 8-bit filter |
| **Step 2** | `Add("alice")` | `idx = 1, 5` | `[0, 1, 0, 0, 0, 1, 0, 0]` | Bits 1 and 5 flipped to `1` |
| **Step 3** | `Add("bob")` | `idx = 3, 5` | `[0, 1, 0, 1, 0, 1, 0, 0]` | Bit 3 flipped to `1`; bit 5 already `1` |
| **Step 4** | `MightContain("alice")` | `idx = 1, 5` | `[0, 1, 0, 1, 0, 1, 0, 0]` | **Returns `true`** (both bits are `1`) |
| **Step 5** | `MightContain("carol")` | `idx = 1, 6` | `[0, 1, 0, 1, 0, 1, 0, 0]` | **Returns `false`** (bit 6 is `0` -> guaranteed absent) |
| **Step 6** | `MightContain("dave")` | `idx = 1, 3` | `[0, 1, 0, 1, 0, 1, 0, 0]` | **Returns `true`** (false positive! Bits 1 & 3 were set by Alice & Bob) |

### Dry Run 2: Token Bucket (`Capacity = 3.0`, `RefillRate = 2.0 tokens/sec`)
Let's trace burst consumption, zero-elapsed-time rejection, partial refill, and capacity clamping.

1. **Step 1 (`t = 0.0s`, Initial State):** `tokens = 3.0`, `last_time = 0.0s`.
2. **Step 2 (`t = 0.0s`, Burst of 3 requests):** Each `TryConsume(1.0)` sees `delta_t = 0.0`, consumes `1.0`. After 3 calls, `tokens = 0.0`. All 3 **succeed**.
3. **Step 3 (`t = 0.0s`, 4th immediate request):** `delta_t = 0.0`, `tokens = 0.0 < 1.0`. **Rejected (`false`)**.
4. **Step 4 (`t = 0.25s`, Early retry):** `delta_t = 0.25`, `tokens = 0.0 + 0.25 * 2.0 = 0.5 < 1.0`. **Rejected (`false`)**, `last_time` updates to `0.25s` and `tokens` stays `0.5`!
5. **Step 5 (`t = 10.0s`, Long idle period):** `delta_t = 9.75`, `0.5 + 9.75 * 2.0 = 20.0`, clamped to `Capacity = 3.0`. `TryConsume(1.0)` **succeeds** and leaves `tokens = 2.0`.

---

## 🛠️ Senior Trade-offs & Production Guards

1. **Keep Hot Data Inside CPU L3 Cache:**
   - Before choosing an algorithm, check whether its working buffer fits in CPU L3 cache (typically 16–64 MB). In Meet-in-the-Middle for `N = 40`, an 8 MB array stays resident in L3, avoiding slow main-memory (DRAM) bus stalls.
2. **Choose the Right Locking Granularity:**
   - On a **Consistent Hash Ring**, reads happen 1,000x more often than node additions. Use `ReaderWriterLockSlim` or Copy-on-Write immutable arrays so concurrent lookups never block each other.
   - On a **Token Bucket**, keep the critical section tiny (just arithmetic on two numbers) using a per-key mutex or atomic compare-and-swap (`Interlocked.CompareExchange`).
3. **Guard Against Integer Overflow & Clock Skew:**
   - Subset sums and stream counters easily exceed `int.MaxValue` (`2.14 * 10^9`). Always use 64-bit `long` in C# (Python ints are arbitrary precision).
   - Never use `DateTime.UtcNow` or `time.time()` for rate limiters—an NTP clock sync backward would freeze refills. Always use monotonic clocks (`Stopwatch.GetTimestamp()` / `time.monotonic()`).
4. **Minimize Garbage Collection (GC) Pressure:**
   - In C# hot paths, prefer `ArrayPool<T>` or `stackalloc` for temporary buffers so the GC doesn't pause your API under heavy load.

---

## 💻 Complete Reference Implementations (C# & Python)

Below are complete, runnable, production-style implementations of two signature Week 18 primitives: a **Bloom Filter** (using Kirsch-Mitzenmacher double hashing) and a **Thread-Safe Token Bucket Rate Limiter** (using monotonic on-demand refill).

### C# (.NET 8/9)

```csharp
using System;
using System.Collections;
using System.Diagnostics;
using System.Security.Cryptography;
using System.Text;

namespace Week18Playbook
{
    /// <summary>
    /// Space-efficient probabilistic set membership filter with zero false negatives.
    /// Uses Kirsch-Mitzenmacher double hashing to simulate k hash functions from two base hashes.
    /// </summary>
    public sealed class BloomFilter
    {
        private readonly BitArray _bits;
        private readonly int _bitCount;
        private readonly int _hashCount;

        public BloomFilter(int expectedItems, double falsePositiveRate)
        {
            if (expectedItems <= 0)
                throw new ArgumentOutOfRangeException(nameof(expectedItems), "Expected items must be positive.");
            if (falsePositiveRate <= 0.0 || falsePositiveRate >= 1.0)
                throw new ArgumentOutOfRangeException(nameof(falsePositiveRate), "False positive rate must be in (0, 1).");

            // Optimal bit array size: m = -(n * ln(p)) / (ln(2)^2)
            double ln2 = Math.Log(2.0);
            _bitCount = Math.Max(1, (int)Math.Ceiling(-(expectedItems * Math.Log(falsePositiveRate)) / (ln2 * ln2)));

            // Optimal hash count: k = (m / n) * ln(2)
            _hashCount = Math.Max(1, (int)Math.Round(((double)_bitCount / expectedItems) * ln2));
            _bits = new BitArray(_bitCount);
        }

        public void Add(string item)
        {
            if (item is null) throw new ArgumentNullException(nameof(item));

            (ulong h1, ulong h2) = ComputeBaseHashes(item);
            for (int i = 0; i < _hashCount; i++)
            {
                // Cast to ulong before modulo to prevent negative indices on overflow
                int index = (int)((h1 + (ulong)i * h2) % (ulong)_bitCount);
                _bits[index] = true;
            }
        }

        public bool MightContain(string item)
        {
            if (item is null) throw new ArgumentNullException(nameof(item));

            (ulong h1, ulong h2) = ComputeBaseHashes(item);
            for (int i = 0; i < _hashCount; i++)
            {
                int index = (int)((h1 + (ulong)i * h2) % (ulong)_bitCount);
                // Any unset bit guarantees the item was never inserted (0% false negative rate)
                if (!_bits[index])
                {
                    return false;
                }
            }

            return true;
        }

        private static (ulong h1, ulong h2) ComputeBaseHashes(string item)
        {
            byte[] bytes = SHA256.HashData(Encoding.UTF8.GetBytes(item));
            ulong h1 = BitConverter.ToUInt64(bytes, 0);
            // Force h2 to be odd so it is always non-zero and coprime to powers of 2
            ulong h2 = BitConverter.ToUInt64(bytes, 8) | 1UL;
            return (h1, h2);
        }
    }

    /// <summary>
    /// Thread-safe, zero-polling Token Bucket Rate Limiter using monotonic timestamps.
    /// </summary>
    public sealed class TokenBucketRateLimiter
    {
        private readonly double _capacity;
        private readonly double _refillRatePerSecond;
        private readonly object _sync = new();

        private double _tokens;
        private long _lastTimestampTicks;

        public TokenBucketRateLimiter(double capacity, double refillRatePerSecond)
        {
            if (capacity <= 0.0)
                throw new ArgumentOutOfRangeException(nameof(capacity), "Capacity must be positive.");
            if (refillRatePerSecond <= 0.0)
                throw new ArgumentOutOfRangeException(nameof(refillRatePerSecond), "Refill rate must be positive.");

            _capacity = capacity;
            _refillRatePerSecond = refillRatePerSecond;
            _tokens = capacity;
            _lastTimestampTicks = Stopwatch.GetTimestamp();
        }

        public bool TryConsume(double requestedTokens = 1.0)
        {
            if (requestedTokens <= 0.0)
                throw new ArgumentOutOfRangeException(nameof(requestedTokens), "Requested tokens must be positive.");

            lock (_sync)
            {
                RefillOnDemand();

                if (_tokens < requestedTokens)
                {
                    return false;
                }

                _tokens -= requestedTokens;
                return true;
            }
        }

        private void RefillOnDemand()
        {
            long nowTicks = Stopwatch.GetTimestamp();
            // Monotonic Stopwatch ticks avoid wall-clock NTP backward jumps
            double elapsedSeconds = Math.Max(0.0, (double)(nowTicks - _lastTimestampTicks) / Stopwatch.Frequency);
            _tokens = Math.Min(_capacity, _tokens + elapsedSeconds * _refillRatePerSecond);
            _lastTimestampTicks = nowTicks;
        }
    }

    public static class PlaybookDemo
    {
        public static void Main()
        {
            var bloom = new BloomFilter(expectedItems: 1000, falsePositiveRate: 0.01);
            bloom.Add("user:42:session");
            Debug.Assert(bloom.MightContain("user:42:session"), "Inserted key must always be found.");
            Debug.Assert(!bloom.MightContain("user:99999:missing"), "Unseen key should almost always return false.");

            var limiter = new TokenBucketRateLimiter(capacity: 5.0, refillRatePerSecond: 10.0);
            for (int i = 0; i < 5; i++)
            {
                Debug.Assert(limiter.TryConsume(), "Initial burst within capacity should succeed.");
            }
            Debug.Assert(!limiter.TryConsume(), "6th immediate request exceeds burst capacity and must be rejected.");

            Console.WriteLine("Week 18 C# Playbook verification passed.");
        }
    }
}
```

### Python (3.11+)

```python
import hashlib
import math
import threading
import time


class BloomFilter:
    """Space-efficient probabilistic set membership filter with zero false negatives."""

    def __init__(self, expected_items: int, false_positive_rate: float) -> None:
        if expected_items <= 0:
            raise ValueError("expected_items must be positive.")
        if not (0.0 < false_positive_rate < 1.0):
            raise ValueError("false_positive_rate must be strictly between 0 and 1.")

        # Optimal bit array size: m = -(n * ln(p)) / (ln(2)^2)
        ln2 = math.log(2.0)
        self._bit_count = max(
            1, math.ceil(-(expected_items * math.log(false_positive_rate)) / (ln2 * ln2))
        )
        # Optimal hash count: k = (m / n) * ln(2)
        self._hash_count = max(1, round((self._bit_count / expected_items) * ln2))
        # Compact byte array storing 8 bits per byte
        self._bits = bytearray((self._bit_count + 7) // 8)

    def add(self, item: str) -> None:
        h1, h2 = self._compute_base_hashes(item)
        for i in range(self._hash_count):
            idx = (h1 + i * h2) % self._bit_count
            self._bits[idx >> 3] |= 1 << (idx & 7)

    def might_contain(self, item: str) -> bool:
        h1, h2 = self._compute_base_hashes(item)
        for i in range(self._hash_count):
            idx = (h1 + i * h2) % self._bit_count
            # Any zero bit proves the item was never added
            if not (self._bits[idx >> 3] & (1 << (idx & 7))):
                return False
        return True

    @staticmethod
    def _compute_base_hashes(item: str) -> tuple[int, int]:
        digest = hashlib.sha256(item.encode("utf-8")).digest()
        h1 = int.from_bytes(digest[0:8], "little")
        # Keep h2 odd so it is always non-zero and avoids degenerate step cycles
        h2 = int.from_bytes(digest[8:16], "little") | 1
        return h1, h2


class TokenBucketRateLimiter:
    """Thread-safe, zero-polling Token Bucket Rate Limiter using monotonic time."""

    def __init__(self, capacity: float, refill_rate_per_sec: float) -> None:
        if capacity <= 0.0:
            raise ValueError("capacity must be positive.")
        if refill_rate_per_sec <= 0.0:
            raise ValueError("refill_rate_per_sec must be positive.")

        self._capacity = float(capacity)
        self._refill_rate = float(refill_rate_per_sec)
        self._tokens = float(capacity)
        self._last_time = time.monotonic()
        self._lock = threading.Lock()

    def try_consume(self, requested_tokens: float = 1.0) -> bool:
        if requested_tokens <= 0.0:
            raise ValueError("requested_tokens must be positive.")

        with self._lock:
            self._refill_on_demand()
            if self._tokens < requested_tokens:
                return False
            self._tokens -= requested_tokens
            return True

    def _refill_on_demand(self) -> None:
        now = time.monotonic()
        # Monotonic clock prevents negative deltas during system clock syncs
        delta_t = max(0.0, now - self._last_time)
        self._tokens = min(self._capacity, self._tokens + delta_t * self._refill_rate)
        self._last_time = now


if __name__ == "__main__":
    bloom = BloomFilter(expected_items=1000, false_positive_rate=0.01)
    bloom.add("user:42:session")
    assert bloom.might_contain("user:42:session"), "Inserted key must always be found."
    assert not bloom.might_contain("user:99999:missing"), "Unseen key should return False."

    limiter = TokenBucketRateLimiter(capacity=5.0, refill_rate_per_sec=10.0)
    for _ in range(5):
        assert limiter.try_consume(), "Initial burst within capacity should succeed."
    assert not limiter.try_consume(), "6th immediate request exceeds burst capacity."

    print("Week 18 Python Playbook verification passed.")
```

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [Day 1 →](Week_18_Day_01_Meet_In_The_Middle_Instructional.md)
