# 🎯 Senior / Lead DSA Interview — Unified Problem List

> **Curated DSA curriculum for Senior Software Engineer / Lead Software Engineer interviews at product tech companies.**  
> **Target Level:** Senior / Lead Software Engineer (.NET / C# / Polyglot)  
> **Core Philosophy:** Master foundational invariants and algorithmic patterns rather than memorizing individual solutions.  
> **Approach:** Learn the hardest representative problem of each pattern deeply, then leverage simpler variations to lock in pattern recognition.

---

## 🧭 Legend

### 🚥 Difficulty Levels
- 🟢 **Easy** — These problems build syntax fluency, basic data structure manipulation, and warmup confidence before you tackle harder invariants.
- 🟡 **Medium** — Medium problems make up roughly 70% of Senior and Lead interviews. They test your ability to identify core invariants, optimize brute-force bottlenecks, and defend edge cases.
- 🔴 **Hard** — Hard problems combine multiple patterns, subtle boundary invariants, or multi-dimensional DP state transitions. Mastering one hard anchor per pattern makes simpler variations feel straightforward.

### 🎯 Priority Ratings
- ⭐ **Core** — Master these first because they represent universal anchor patterns that unlock dozens of interview variations.
- 🔥 **High** — Prioritize these next to practice the most frequently asked twists at top product companies.
- 💡 **Advanced** — Use these problems to sharpen multi-pattern composition and senior-level algorithmic maturity.
- ⚪ **Reinforcement** — Treat these as targeted drills that lock in coding mechanics and speed without adding cognitive overload.

### 🏷️ Pattern Tag Taxonomy
Tags are organized into three distinct tiers so you can quickly identify what a problem is really testing:
1. **Algorithmic Family:** Identifies the primary problem-solving engine, such as `#two-pointers`, `#sliding-window`, `#prefix-sum`, `#binary-search`, `#monotonic-stack`, `#monotonic-queue`, `#heap`, `#intervals`, `#graph-traversal`, `#topological-sort`, `#union-find`, `#shortest-path`, `#mst`, `#greedy`, `#1d-dp`, `#2d-dp`, `#knapsack`, `#state-machine-dp`, `#interval-dp`, `#backtracking`, and `#trie`.
2. **Technique & Invariant:** Captures the exact rule that makes the optimization safe, such as `#boundary-invariant`, `#complement-lookup`, `#canonical-representation`, `#fast-slow-pointers`, `#floyd-tortoise-hare`, `#expand-around-center`, `#k-way-merge`, `#patience-sorting`, `#running-deficit-invariant`, `#in-place-write`, `#sweep-line`, and `#pruning`.
3. **Data Structure:** Names the concrete structure that enables your target Big-O bound, such as `#hash-map`, `#hash-set`, `#monotonic-stack`, `#min-heap`, `#max-heap`, `#two-heaps`, `#deque`, `#trie`, and `#sentinel-node`.

---

## 🔥 ROI Priority Matrix — Where to Invest First

> Ranked by **Interview Frequency × Pattern Leverage × Learning ROI**. Numbers in parentheses are phases from the curriculum below.

| ROI Rank | Pattern | ROI Score | Best Hard Anchor | Derivatives Unlocked | Phases |
| :---: | :--- | :---: | :--- | :--- | :--- |
| 🥇 **1** | **Sliding Window** | 15/15 | [Minimum Window Substring](https://leetcode.com/problems/minimum-window-substring/) 🔴 | Longest Repeating, Permutation in String, 6 more | Ph 3 |
| 🥇 **1** | **Two Pointers** | 15/15 | [Trapping Rain Water](https://leetcode.com/problems/trapping-rain-water/) 🔴 | Container, 3Sum, 4Sum, Two Sum II | Ph 2 |
| 🥈 **2** | **Monotonic Stack / Queue** | 14/15 | [Largest Rectangle in Histogram](https://leetcode.com/problems/largest-rectangle-in-histogram/) 🔴 | Sliding Window Max, Daily Temps, Sum Subarray Min | Ph 7, 20 |
| 🥈 **2** | **Dynamic Programming (1D → 2D)** | 14/15 | [Edit Distance](https://leetcode.com/problems/edit-distance/) 🔴 | LCS, Coin Change, Knapsack, State Machine | Ph 15–16 |
| 🥉 **3** | **Binary Search on Answer Space** | 13/15 | [Median of Two Sorted Arrays](https://leetcode.com/problems/median-of-two-sorted-arrays/) 🔴 | Koko, Split Array Largest Sum, 5 more | Ph 8 |
| **4** | **Graph BFS / DFS / Topo Sort** | 13/15 | [Word Ladder](https://leetcode.com/problems/word-ladder/) 🔴 | Islands, Course Schedule, Clone Graph | Ph 12–13 |
| **5** | **Heap / Two Heaps (Streaming)** | 12/15 | [Find Median from Data Stream](https://leetcode.com/problems/find-median-from-data-stream/) 🔴 | Merge K Lists, Top K, Meeting Rooms II | Ph 10–11 |
| **6** | **Backtracking + Pruning** | 12/15 | [Word Search II](https://leetcode.com/problems/word-search-ii/) 🔴 | Word Search, N-Queens, Combo Sum | Ph 17–18 |
| **7** | **Linked List (Multi-Step)** | 11/15 | [Merge K Sorted Lists](https://leetcode.com/problems/merge-k-sorted-lists/) 🔴 | Reorder List, Reverse K-Group | Ph 6 |
| **8** | **Prefix Sum + HashMap** | 11/15 | [Subarray Sum Equals K](https://leetcode.com/problems/subarray-sum-equals-k/) 🟡 | Contiguous Array, Running Sum, Pivot | Ph 4 |
| **9** | **Union-Find (DSU)** | 10/15 | [Critical Connections in a Network](https://leetcode.com/problems/critical-connections-in-a-network/) 🔴 | Redundant Connection, Accounts Merge, MST | Ph 13, 19 |
| **10** | **Tree DFS (Bottom-Up DP)** | 10/15 | [Binary Tree Maximum Path Sum](https://leetcode.com/problems/binary-tree-maximum-path-sum/) 🔴 | Diameter, LCA, Serialize/Deserialize | Ph 9 |

> [!TIP]
> **Study Sprint Priority:** Attack patterns in ROI rank order (1 -> 10). Within each pattern, follow the **Progressive 3-Tier Scaffolding Ladder**: build muscle memory on the Level 1 Warm-up, master the Level 2 FAANG Medium staple, and conquer the Level 3 Hard Anchor.

---

## 🚀 Progressive 3-Tier Master Execution Schedule (Beginner-to-FAANG Ladder)

> **Philosophy:** Rote memorization fails in FAANG interviews, and jumping straight into Hard problems triggers cognitive overload. We build deep algorithmic mastery through progressive scaffolding:
> 1. **Level 1 (Intuitive Warm-Up):** Anchor the physical metaphor and single-variable mechanic.
> 2. **Level 2 (Core FAANG Medium):** Master the high-frequency pattern tested in 70% of live technical interviews.
> 3. **Level 3 (Hard Anchor Synthesis):** Combine multi-variable invariants, composite constraints, and boundary edge cases.
> 4. **Level 4 (Timed Mock & Verbal Delivery):** Rehearse the 45-minute live interview talk track.

### 📅 Progressive 5-Day Sprint Architecture
Each ROI Sprint follows the same five-day progression so you build intuition before tackling hard synthesis:
1. **Day 1 (Warm-Up & Physical Metaphor):** Internalize the core intuition on a clean, single-variable problem.
2. **Day 2 (Core FAANG Medium Staple):** Master the primary pattern that appears most often in live product-company interviews.
3. **Day 3 (Pattern Disguise & Variant):** Practice spotting the exact same invariant when it is wrapped in unfamiliar wording.
4. **Day 4 (Hard Anchor Synthesis):** Attack the signature Hard anchor using the mental model you already built on Days 1–3.
5. **Day 5 (Timed Mock & Review):** Rehearse a full 45-minute verbal narration, including complexity trade-offs and edge-case testing.

---

### 🏁 Sprint 1 — Two Pointers (ROI Rank #1)

Start here when working with sorted arrays or boundary-constrained pairs. Full worked derivations and C# / Python solutions live in [02_Two_Pointers.md](Senior_problem_solution/02_Two_Pointers.md).

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef startNode fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
    classDef midNode fill:#fff8e1,stroke:#f57f17,stroke-width:2px,color:#e65100
    classDef hardNode fill:#ffebee,stroke:#c62828,stroke-width:2px,color:#b71c1c

    A["🟢 Day 1: Two Sum II<br/>(LC 167)<br/>👉 Calipers squeeze inward"]:::startNode
    B["🟡 Day 2: Container Most<br/>Water (LC 11)<br/>👈 Move shorter wall"]:::midNode
    C["🟡 Day 3: 3Sum (LC 15)<br/>📦 Fix one + inner scan"]:::midNode
    D["🔴 Day 4: Trapping Rain<br/>Water (LC 42)<br/>🧱 Track leftMax & rightMax"]:::hardNode
    E["🟡 Day 5: 4Sum (LC 18)<br/>🎯 Generalize to K-Sum"]:::midNode

    A --> B --> C --> D --> E
```

| Day | Level | Problem | LC# | Key Intuitive Focus |
|:---:|:---:|:---|:---:|:---|
| **1** | 🟢 Warm-Up | [Two Sum II (Sorted)](https://leetcode.com/problems/two-sum-ii-input-array-is-sorted/) | 167 | Opposing pointers squeeze inward so each sum comparison eliminates an entire row or column of pairs. |
| **2** | 🟡 Medium | [Container With Most Water](https://leetcode.com/problems/container-with-most-water/) | 11 | Move only the shorter wall inward because moving the taller wall shrinks width without raising the water level. |
| **3** | 🟡 Medium | [3Sum](https://leetcode.com/problems/3sum/) | 15 | Fix one outer pivot, run Two Sum II on the remainder, and skip adjacent duplicates cleanly. |
| **4** | 🔴 Hard | [Trapping Rain Water](https://leetcode.com/problems/trapping-rain-water/) | 42 | Track running `leftMax` and `rightMax` walls so the lower side always determines trapped water in one pass. |
| **5** | 🟡 Medium | [4Sum](https://leetcode.com/problems/4sum/) | 18 | Generalize the sorted two-pointer core into a recursive K-Sum solver with early bounds pruning. |

- **Pattern Unlocked:** Problems on ordered sequences with pair or triplet constraints drop from `O(N^2)` to `O(N)` via coordinated pointer movement. Because the pointers only traverse indices, you achieve this speedup with `O(1)` auxiliary memory.
- **How to Recognize the Trigger in 30 Seconds:** Look for a sorted array, a request for pairs/triplets/quadruplets, or an area/water objective bounded by two opposing indices `L` and `R`.
- **Common Edge-Case Trap:** Forgetting to skip duplicate values in *both* the outer anchor loop and the inner pointer loops (LC 15 / LC 18), or using 32-bit `int` sums that overflow in LC 18.
- **Deep Dive Reference:** [Senior_problem_solution/02_Two_Pointers.md](Senior_problem_solution/02_Two_Pointers.md)

---

### 🏁 Sprint 2 — Sliding Window (ROI Rank #1)

This sprint trains you to maintain a live window over contiguous arrays or strings without ever rescanning elements from scratch. Full derivations live in [03_Sliding_Window.md](Senior_problem_solution/03_Sliding_Window.md).

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef startNode fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
    classDef midNode fill:#fff8e1,stroke:#f57f17,stroke-width:2px,color:#e65100
    classDef hardNode fill:#ffebee,stroke:#c62828,stroke-width:2px,color:#b71c1c

    A["🟢 Day 1: Max Average<br/>Subarray (LC 643)<br/>🔍 Fixed rolling window"]:::startNode
    B["🟡 Day 2: Longest Unique<br/>Substr (LC 3)<br/>⚡ Variable window + map"]:::midNode
    C["🟡 Day 3: Char Replacement<br/>(LC 424)<br/>📦 len - maxFreq <= k"]:::midNode
    D["🔴 Day 4: Min Window<br/>Substr (LC 76)<br/>🎯 Dual maps + match count"]:::hardNode
    E["🟡 Day 5: Permutation in<br/>String (LC 567)<br/>✅ Exact frequency match"]:::midNode

    A --> B --> C --> D --> E
```

| Day | Level | Problem | LC# | Key Intuitive Focus |
|:---:|:---:|:---|:---:|:---|
| **1** | 🟢 Warm-Up | [Maximum Average Subarray I](https://leetcode.com/problems/maximum-average-subarray-i/) | 643 | Slide a fixed-width window right by adding the incoming element and subtracting the outgoing element. |
| **2** | 🟡 Medium | [Longest Substring Without Repeating Characters](https://leetcode.com/problems/longest-substring-without-repeating-characters/) | 3 | Expand `right`, then jump `left` directly past the previous occurrence of any duplicate via a last-seen index map. |
| **3** | 🟡 Medium | [Longest Repeating Character Replacement](https://leetcode.com/problems/longest-repeating-character-replacement/) | 424 | Enforce `(windowLength - maxFrequency) <= k` and shrink `left` whenever the window requires too many replacements. |
| **4** | 🔴 Hard | [Minimum Window Substring](https://leetcode.com/problems/minimum-window-substring/) | 76 | Expand `right` until every target character is covered, then contract `left` while `formedMatches == requiredMatches`. |
| **5** | 🟡 Medium | [Permutation in String](https://leetcode.com/problems/permutation-in-string/) | 567 | Slide a fixed window of length `s1.Length` and verify exact character frequency equality in `O(1)` per step. |

- **Pattern Unlocked:** Almost every "find the longest, shortest, or valid contiguous subarray/substring" prompt maps to a sliding window. Expand `right` to explore new candidates, and contract `left` only when the window rule is broken (or already valid for minimum-length problems).
- **How to Recognize the Trigger in 30 Seconds:** Watch for the words *contiguous*, *subarray*, or *substring* paired with a monotonic condition like *at most K distinct*, *no repeats*, or *covers all target characters*.
- **Common Edge-Case Trap:** Jumping `left` *backward* on a stale duplicate seen before the current window start in LC 3; always guard with `left = Math.Max(left, lastSeen[ch] + 1)`.
- **Deep Dive Reference:** [Senior_problem_solution/03_Sliding_Window.md](Senior_problem_solution/03_Sliding_Window.md)

---

### 🏁 Sprint 3 — Monotonic Stack & Queue (ROI Rank #2)

Master monotonic structures to answer nearest-greater, nearest-smaller, and sliding-window extremum queries in linear time. Reference guides live in [07_Stack_Monotonic_Stack.md](Senior_problem_solution/07_Stack_Monotonic_Stack.md) and [20_Advanced_Senior_Patterns.md](Senior_problem_solution/20_Advanced_Senior_Patterns.md).

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef startNode fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
    classDef midNode fill:#fff8e1,stroke:#f57f17,stroke-width:2px,color:#e65100
    classDef hardNode fill:#ffebee,stroke:#c62828,stroke-width:2px,color:#b71c1c

    A["🟡 Day 1: Daily Temps<br/>(LC 739)<br/>📉 Decreasing stack"]:::midNode
    B["🟡 Day 2: Online Stock<br/>Span (LC 901)<br/>📦 Collapse smaller spans"]:::midNode
    C["🟡 Day 3: Remove K Digits<br/>(LC 402)<br/>⚡ Greedy digit pop"]:::midNode
    D["🔴 Day 4: Largest Rectangle<br/>(LC 84)<br/>🧱 Left & right bounds"]:::hardNode
    E["🔴 Day 5: Sliding Window<br/>Max (LC 239)<br/>🔍 Monotonic deque"]:::hardNode

    A --> B --> C --> D --> E
```

| Day | Level | Problem | LC# | Key Intuitive Focus |
|:---:|:---:|:---|:---:|:---|
| **1** | 🟡 Medium | [Daily Temperatures](https://leetcode.com/problems/daily-temperatures/) | 739 | Maintain a decreasing stack of indices so each warmer day resolves all cooler waiting days in one pop loop. |
| **2** | 🟡 Medium | [Online Stock Span](https://leetcode.com/problems/online-stock-span/) | 901 | Store `(price, span)` pairs so consecutive smaller prices collapse into a single `O(1)` amortized push. |
| **3** | 🟡 Medium | [Remove K Digits](https://leetcode.com/problems/remove-k-digits/) | 402 | Pop larger preceding digits whenever a smaller digit arrives and your removal budget `k` is still positive. |
| **4** | 🔴 Hard | [Largest Rectangle in Histogram](https://leetcode.com/problems/largest-rectangle-in-histogram/) | 84 | Use an increasing stack so popping a bar reveals both its left and right smaller boundaries in `O(N)` total time. |
| **5** | 🔴 Hard | [Sliding Window Maximum](https://leetcode.com/problems/sliding-window-maximum/) | 239 | Maintain a decreasing deque by evicting smaller elements from the tail and expired indices from the head. |

- **Pattern Unlocked:** Nearest greater or smaller element queries run in `O(N)` amortized time with a monotonic stack because every index is pushed and popped at most once. When those same extremum queries must respect a sliding window expiration, swap the stack for a double-ended monotonic queue (`Deque`).
- **How to Recognize the Trigger in 30 Seconds:** Spot phrases like *next warmer day*, *previous smaller bar*, *span of consecutive elements*, or *maximum/minimum inside every window of size K*.
- **Common Edge-Case Trap:** Forgetting to flush remaining bars at the end of a histogram scan in LC 84 (append a sentinel height of `0`), or storing *values* instead of *indices* when width/distance calculations are required.
- **Deep Dive Reference:** [Senior_problem_solution/07_Stack_Monotonic_Stack.md](Senior_problem_solution/07_Stack_Monotonic_Stack.md) | [Senior_problem_solution/20_Advanced_Senior_Patterns.md](Senior_problem_solution/20_Advanced_Senior_Patterns.md)

---

### 🏁 Sprint 4 — Dynamic Programming: 1D -> 2D -> State Machine (ROI Rank #2)

Build DP fluency systematically by moving from single-index decisions to two-string alignment grids. Full worked guides live in [15_Dynamic_Programming_Fundamentals.md](Senior_problem_solution/15_Dynamic_Programming_Fundamentals.md) and [16_Advanced_Dynamic_Programming.md](Senior_problem_solution/16_Advanced_Dynamic_Programming.md).

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef startNode fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
    classDef midNode fill:#fff8e1,stroke:#f57f17,stroke-width:2px,color:#e65100
    classDef hardNode fill:#ffebee,stroke:#c62828,stroke-width:2px,color:#b71c1c

    A["🟡 Day 1: House Robber<br/>(LC 198)<br/>📦 1D rob vs skip"]:::midNode
    B["🟡 Day 2: Coin Change<br/>(LC 322)<br/>💰 Unbounded knapsack"]:::midNode
    C["🟡 Day 3: Longest Common<br/>Subseq (LC 1143)<br/>📐 2D char alignment"]:::midNode
    D["🔴 Day 4: Edit Distance<br/>(LC 72)<br/>⚡ Ins / Del / Replace"]:::hardNode
    E["🟡 Day 5: Longest Incr<br/>Subseq (LC 300)<br/>🎯 Patience sort O(N log N)"]:::midNode

    A --> B --> C --> D --> E
```

| Day | Level | Problem | LC# | Key Intuitive Focus |
|:---:|:---:|:---|:---:|:---|
| **1** | 🟡 Medium | [House Robber](https://leetcode.com/problems/house-robber/) | 198 | Apply the 1D recurrence `dp[i] = max(dp[i-1], dp[i-2] + nums[i])`, then compress memory to two rolling variables. |
| **2** | 🟡 Medium | [Coin Change](https://leetcode.com/problems/coin-change/) | 322 | Build bottom-up unbounded knapsack states from `1 ... amount` using `dp[a] = min(dp[a], dp[a - c] + 1)`. |
| **3** | 🟡 Medium | [Longest Common Subsequence](https://leetcode.com/problems/longest-common-subsequence/) | 1143 | Align prefixes on a 2D grid where matches add 1 to the diagonal and mismatches take the best neighbor. |
| **4** | 🔴 Hard | [Edit Distance](https://leetcode.com/problems/edit-distance/) | 72 | Copy the diagonal on matching characters; otherwise take `1 + min(Insert, Delete, Replace)`. |
| **5** | 🟡 Medium | [Longest Increasing Subsequence](https://leetcode.com/problems/longest-increasing-subsequence/) | 300 | Upgrade from an `O(N^2)` table to `O(N log N)` patience sorting with binary search on smallest tails. |

- **Pattern Unlocked:** Every DP solution follows the same four-step checklist: define what a state represents, seed the base cases, write the recurrence transition, and compress redundant dimensions with rolling variables. Once you can explain those four steps out loud, even intimidating Hard DP tables become manageable.
- **How to Recognize the Trigger in 30 Seconds:** Look for optimization prompts (*minimum cost*, *maximum profit*, *number of ways*) where brute-force recursion repeats identical subproblems.
- **Common Edge-Case Trap:** Using `int.MaxValue` as the "impossible" sentinel in LC 322 and accidentally overflowing when adding `+ 1`; initialize with `amount + 1` instead.
- **Deep Dive Reference:** [Senior_problem_solution/15_Dynamic_Programming_Fundamentals.md](Senior_problem_solution/15_Dynamic_Programming_Fundamentals.md) | [Senior_problem_solution/16_Advanced_Dynamic_Programming.md](Senior_problem_solution/16_Advanced_Dynamic_Programming.md)

---

### 🏁 Sprint 5 — Binary Search on Monotonic Answer Space (ROI Rank #3)

Move beyond searching sorted arrays and learn to binary search directly over feasible numeric answers. See [08_Binary_Search.md](Senior_problem_solution/08_Binary_Search.md) for complete templates and invariant proofs.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef startNode fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
    classDef midNode fill:#fff8e1,stroke:#f57f17,stroke-width:2px,color:#e65100
    classDef hardNode fill:#ffebee,stroke:#c62828,stroke-width:2px,color:#b71c1c

    A["🟢 Day 1: Search Insert<br/>(LC 35)<br/>🔍 Core template"]:::startNode
    B["🟡 Day 2: Koko Bananas<br/>(LC 875)<br/>🍌 CanFinish(speed)"]:::midNode
    C["🟡 Day 3: Ship Packages<br/>(LC 1011)<br/>🚢 CanShip(capacity)"]:::midNode
    D["🔴 Day 4: Median of Two<br/>Arrays (LC 4)<br/>⚖️ Partition cut"]:::hardNode
    E["🔴 Day 5: Split Array Max<br/>Sum (LC 410)<br/>🎯 Min-max search"]:::hardNode

    A --> B --> C --> D --> E
```

| Day | Level | Problem | LC# | Key Intuitive Focus |
|:---:|:---:|:---|:---:|:---|
| **1** | 🟢 Warm-Up | [Search Insert Position](https://leetcode.com/problems/search-insert-position/) | 35 | Lock in the overflow-safe template: `low <= high` and `mid = low + (high - low) / 2`. |
| **2** | 🟡 Medium | [Koko Eating Bananas](https://leetcode.com/problems/koko-eating-bananas/) | 875 | Binary search eating speed across `[1, max(piles)]` using a monotonic `CanFinish(speed)` predicate. |
| **3** | 🟡 Medium | [Capacity to Ship Packages Within D Days](https://leetcode.com/problems/capacity-to-ship-packages-within-d-days/) | 1011 | Binary search ship capacity across `[max(weights), sum(weights)]` with a greedy day-packing check. |
| **4** | 🔴 Hard | [Median of Two Sorted Arrays](https://leetcode.com/problems/median-of-two-sorted-arrays/) | 4 | Binary search the smaller array to place a partition cut where every left value is `<=` every right value. |
| **5** | 🔴 Hard | [Split Array Largest Sum](https://leetcode.com/problems/split-array-largest-sum/) | 410 | Minimize the maximum subarray sum by combining answer-space binary search with greedy partitioning. |

- **Pattern Unlocked:** Whenever a problem asks you to "minimize the maximum" or "maximize the minimum," check if validity flips monotonically from `false` to `true` (or vice versa). If it does, binary search directly on the answer range instead of searching input indices.
- **How to Recognize the Trigger in 30 Seconds:** Spot phrases like *minimum speed/capacity to finish within D days* or *minimize the largest chunk sum* combined with a greedy feasibility check.
- **Common Edge-Case Trap:** Setting the lower bound too small (e.g., `low = 1` instead of `low = max(weights)` in LC 1011), or forgetting `int` overflow in `mid = (low + high) / 2` and hour summations in LC 875.
- **Deep Dive Reference:** [Senior_problem_solution/08_Binary_Search.md](Senior_problem_solution/08_Binary_Search.md)

---

### 🏁 Sprint 6 — Heap & Two Heaps: Streaming Data (ROI Rank #5)

Learn to maintain partial ordering on live data streams without paying `O(N log N)` for a full sort on every update. Worked C# and Python implementations live in [10_Heap_Priority_Queue.md](Senior_problem_solution/10_Heap_Priority_Queue.md) and [11_Intervals.md](Senior_problem_solution/11_Intervals.md).

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef startNode fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
    classDef midNode fill:#fff8e1,stroke:#f57f17,stroke-width:2px,color:#e65100
    classDef hardNode fill:#ffebee,stroke:#c62828,stroke-width:2px,color:#b71c1c

    A["🟡 Day 1: Kth Largest<br/>(LC 215)<br/>📦 Min-Heap of size K"]:::midNode
    B["🟡 Day 2: Top K Frequent<br/>(LC 347)<br/>⚡ Freq map + heap"]:::midNode
    C["🟡 Day 3: Meeting Rooms<br/>II (LC 253)<br/>⏰ Heap of end times"]:::midNode
    D["🔴 Day 4: Find Median<br/>Stream (LC 295)<br/>⚖️ Two balanced heaps"]:::hardNode
    E["🔴 Day 5: Merge K Sorted<br/>Lists (LC 23)<br/>🎯 K-way heap merge"]:::hardNode

    A --> B --> C --> D --> E
```

| Day | Level | Problem | LC# | Key Intuitive Focus |
|:---:|:---:|:---|:---:|:---|
| **1** | 🟡 Medium | [Kth Largest Element in an Array](https://leetcode.com/problems/kth-largest-element-in-an-array/) | 215 | Keep a Min-Heap capped at size `K` so the top element always holds the Kth largest value in `O(N log K)` time. |
| **2** | 🟡 Medium | [Top K Frequent Elements](https://leetcode.com/problems/top-k-frequent-elements/) | 347 | Count frequencies in a hash map, then select the top `K` with either a size-`K` Min-Heap or `O(N)` bucket sort. |
| **3** | 🟡 Medium | [Meeting Rooms II](https://leetcode.com/problems/meeting-rooms-ii/) | 253 | Sort intervals by start time and keep a Min-Heap of ongoing end times to reuse the earliest-freed room. |
| **4** | 🔴 Hard | [Find Median from Data Stream](https://leetcode.com/problems/find-median-from-data-stream/) | 295 | Balance a Max-Heap for the lower half and a Min-Heap for the upper half so their sizes differ by at most 1. |
| **5** | 🔴 Hard | [Merge K Sorted Lists](https://leetcode.com/problems/merge-k-sorted-lists/) | 23 | Enqueue the head of each non-empty list into a Min-Heap, pop the smallest node, and push its `next` node. |

- **Pattern Unlocked:** Streaming top-K problems only need a heap of size `K`, which keeps each update at `O(log K)` instead of re-sorting everything. Running medians pair a Max-Heap and Min-Heap to deliver `O(1)` queries with `O(log N)` insertions.
- **How to Recognize the Trigger in 30 Seconds:** Listen for *top K*, *Kth largest/smallest*, *continuous stream*, *merge K sorted sequences*, or *minimum concurrent rooms/resources*.
- **Common Edge-Case Trap:** Using a Max-Heap when you want the *Kth largest* (which wastes `O(N)` space) or forgetting to handle even vs. odd total counts when reading the median in LC 295.
- **Deep Dive Reference:** [Senior_problem_solution/10_Heap_Priority_Queue.md](Senior_problem_solution/10_Heap_Priority_Queue.md) | [Senior_problem_solution/11_Intervals.md](Senior_problem_solution/11_Intervals.md)

---

### 🏁 Sprint 7 — Graph BFS, DFS & Topological Sort (ROI Rank #4)

This sprint covers grids, multi-source waves, dependency ordering, and dynamic connectivity. See [12_Graph_Traversal.md](Senior_problem_solution/12_Graph_Traversal.md) and [19_Union_Find_Disjoint_Set.md](Senior_problem_solution/19_Union_Find_Disjoint_Set.md) for complete reference code.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef startNode fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
    classDef midNode fill:#fff8e1,stroke:#f57f17,stroke-width:2px,color:#e65100
    classDef hardNode fill:#ffebee,stroke:#c62828,stroke-width:2px,color:#b71c1c

    A["🟡 Day 1: Number of<br/>Islands (LC 200)<br/>🌊 Grid DFS/BFS"]:::midNode
    B["🟡 Day 2: Rotting Oranges<br/>(LC 994)<br/>⚡ Multi-source BFS"]:::midNode
    C["🟡 Day 3: Course Schedule<br/>(LC 207)<br/>🎓 Kahn topo sort"]:::midNode
    D["🔴 Day 4: Word Ladder<br/>(LC 127)<br/>🎯 Shortest edit path"]:::hardNode
    E["🟡 Day 5: Redundant Conn<br/>(LC 684)<br/>🔗 Union-Find cycle"]:::midNode

    A --> B --> C --> D --> E
```

| Day | Level | Problem | LC# | Key Intuitive Focus |
|:---:|:---:|:---|:---:|:---|
| **1** | 🟡 Medium | [Number of Islands](https://leetcode.com/problems/number-of-islands/) | 200 | Treat each grid cell as a graph node; when you hit `'1'`, run DFS or BFS to sink the entire connected island. |
| **2** | 🟡 Medium | [Rotting Oranges](https://leetcode.com/problems/rotting-oranges/) | 994 | Seed the BFS queue with all initial rotten oranges at once so each layer equals exactly one elapsed minute. |
| **3** | 🟡 Medium | [Course Schedule](https://leetcode.com/problems/course-schedule/) | 207 | Run Kahn's algorithm with an indegree table and queue; a cycle exists if processed nodes are fewer than `V`. |
| **4** | 🔴 Hard | [Word Ladder](https://leetcode.com/problems/word-ladder/) | 127 | Model one-letter edits as unweighted graph edges via wildcard buckets so BFS finds the shortest path. |
| **5** | 🟡 Medium | [Redundant Connection](https://leetcode.com/problems/redundant-connection/) | 684 | Use Union-Find with path compression to spot the first edge whose endpoints already share a root. |

- **Pattern Unlocked:** Pick BFS whenever you need the shortest path in an unweighted graph or level-by-level time waves. Use DFS for connected components, and switch to Kahn's Topological Sort when tasks carry directed prerequisite edges.
- **How to Recognize the Trigger in 30 Seconds:** Spot *2D grids*, *prerequisites / build order*, *minimum transformations/minutes*, or *detecting a redundant edge that creates a cycle*.
- **Common Edge-Case Trap:** Marking nodes as visited *after* popping them from the BFS queue (causing duplicate enqueues and TLE) instead of marking them immediately upon enqueueing.
- **Deep Dive Reference:** [Senior_problem_solution/12_Graph_Traversal.md](Senior_problem_solution/12_Graph_Traversal.md) | [Senior_problem_solution/19_Union_Find_Disjoint_Set.md](Senior_problem_solution/19_Union_Find_Disjoint_Set.md)

---

### 🏁 Sprint 8 — Backtracking & Decision Trees (ROI Rank #6)

Learn to systematically explore decision trees while pruning impossible branches before they explode exponentially. Full walkthroughs live in [17_Backtracking.md](Senior_problem_solution/17_Backtracking.md) and [18_Trie_String_Search.md](Senior_problem_solution/18_Trie_String_Search.md).

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef startNode fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
    classDef midNode fill:#fff8e1,stroke:#f57f17,stroke-width:2px,color:#e65100
    classDef hardNode fill:#ffebee,stroke:#c62828,stroke-width:2px,color:#b71c1c

    A["🟡 Day 1: Subsets (LC 78)<br/>🌿 Include or exclude"]:::midNode
    B["🟡 Day 2: Combination Sum<br/>(LC 39)<br/>💰 Reuse + sum prune"]:::midNode
    C["🟡 Day 3: Word Search<br/>(LC 79)<br/>🔍 Grid DFS undo"]:::midNode
    D["🔴 Day 4: N-Queens (LC 51)<br/>👑 Diagonal bitsets"]:::hardNode
    E["🔴 Day 5: Word Search II<br/>(LC 212)<br/>🎯 Trie + Grid DFS"]:::hardNode

    A --> B --> C --> D --> E
```

| Day | Level | Problem | LC# | Key Intuitive Focus |
|:---:|:---:|:---|:---:|:---|
| **1** | 🟡 Medium | [Subsets](https://leetcode.com/problems/subsets/) | 78 | Walk a binary decision tree where each index branches into either including or excluding `nums[i]`. |
| **2** | 🟡 Medium | [Combination Sum](https://leetcode.com/problems/combination-sum/) | 39 | Sort candidates so you can break early once a number exceeds the remaining target, reusing the current index. |
| **3** | 🟡 Medium | [Word Search](https://leetcode.com/problems/word-search/) | 79 | Mark `board[r][c] = '#'` in place during recursion, then restore the original letter on the way back out. |
| **4** | 🔴 Hard | [N-Queens](https://leetcode.com/problems/n-queens/) | 51 | Place one queen per row while tracking occupied columns and both diagonals in `O(1)` lookup sets. |
| **5** | 🔴 Hard | [Word Search II](https://leetcode.com/problems/word-search-ii/) | 212 | Index all dictionary words in a Trie so grid DFS immediately abandons prefixes that match no word. |

- **Pattern Unlocked:** Every backtracking solution boils down to three repeatable actions: Choose, Recurse, and Undo. Combining that loop with early constraint pruning keeps exponential search spaces fast in practice.
- **How to Recognize the Trigger in 30 Seconds:** Look for prompts asking you to *generate all* subsets, permutations, combinations, or valid board placements with small input bounds (`N <= 20`).
- **Common Edge-Case Trap:** Adding the mutable `currentPath` list directly to the results list instead of a *copy* (leaving every entry empty at the end), or forgetting to restore board markers on early return.
- **Deep Dive Reference:** [Senior_problem_solution/17_Backtracking.md](Senior_problem_solution/17_Backtracking.md) | [Senior_problem_solution/18_Trie_String_Search.md](Senior_problem_solution/18_Trie_String_Search.md)

---

### 🏁 Sprint 9 — Tree DFS: Bottom-Up Subtree DP (ROI Rank #10)

Train yourself to separate what a subtree computes locally from what it returns upward to its parent. Complete worked solutions live in [09_Binary_Trees.md](Senior_problem_solution/09_Binary_Trees.md).

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef startNode fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
    classDef midNode fill:#fff8e1,stroke:#f57f17,stroke-width:2px,color:#e65100
    classDef hardNode fill:#ffebee,stroke:#c62828,stroke-width:2px,color:#b71c1c

    A["🟢 Day 1: Max Depth<br/>(LC 104)<br/>🌲 Height recurrence"]:::startNode
    B["🟢 Day 2: Diameter of<br/>Tree (LC 543)<br/>📏 Height + global max"]:::startNode
    C["🟡 Day 3: Lowest Common<br/>Ancestor (LC 236)<br/>👥 Post-order bubble"]:::midNode
    D["🔴 Day 4: Max Path Sum<br/>(LC 124)<br/>⚡ Best gain return"]:::hardNode
    E["🔴 Day 5: Serialize Tree<br/>(LC 297)<br/>📦 Pre-order encoding"]:::hardNode

    A --> B --> C --> D --> E
```

| Day | Level | Problem | LC# | Key Intuitive Focus |
|:---:|:---:|:---|:---:|:---|
| **1** | 🟢 Warm-Up | [Maximum Depth of Binary Tree](https://leetcode.com/problems/maximum-depth-of-binary-tree/) | 104 | Practice the base post-order recurrence: `depth(node) = 1 + max(depth(left), depth(right))`. |
| **2** | 🟢 Warm-Up | [Diameter of Binary Tree](https://leetcode.com/problems/diameter-of-binary-tree/) | 543 | Return subtree height to the parent while updating a global maximum diameter with `L + R`. |
| **3** | 🟡 Medium | [Lowest Common Ancestor](https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-tree/) | 236 | Return the matching node from post-order DFS; if both sides are non-null, the current node is the LCA. |
| **4** | 🔴 Hard | [Binary Tree Maximum Path Sum](https://leetcode.com/problems/binary-tree-maximum-path-sum/) | 124 | Clamp negative branches to `0`, return the best single-branch gain upward, and update global max with `L + R + val`. |
| **5** | 🔴 Hard | [Serialize and Deserialize Binary Tree](https://leetcode.com/problems/serialize-and-deserialize-binary-tree/) | 297 | Emit a pre-order DFS stream with explicit null markers so deserialization rebuilds the exact tree via a queue. |

- **Pattern Unlocked:** You can solve nearly every binary tree DFS problem by answering one question before coding: *"What metric does this subtree compute for the global answer, versus what single value does it pass upward to its parent?"* Separating those two responsibilities eliminates awkward hacks.
- **How to Recognize the Trigger in 30 Seconds:** Watch for path lengths, path sums, tree balance checks, or ancestry queries where a parent's answer depends directly on its left and right subtrees.
- **Common Edge-Case Trap:** Initializing `maxSum = 0` in LC 124 when all node values are negative; always initialize the global maximum to `int.MinValue` (or `root.val`).
- **Deep Dive Reference:** [Senior_problem_solution/09_Binary_Trees.md](Senior_problem_solution/09_Binary_Trees.md)

---

### 🏁 Sprint 10 — Linked List: Multi-Step Pointer Transformations (ROI Rank #7)

Compose simple pointer primitives into rock-solid, zero-extra-space list transformations. Full code and trace tables live in [06_Linked_Lists.md](Senior_problem_solution/06_Linked_Lists.md).

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef startNode fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
    classDef midNode fill:#fff8e1,stroke:#f57f17,stroke-width:2px,color:#e65100
    classDef hardNode fill:#ffebee,stroke:#c62828,stroke-width:2px,color:#b71c1c

    A["🟢 Day 1: Reverse List<br/>(LC 206)<br/>🔄 3-pointer flip"]:::startNode
    B["🟡 Day 2: Remove Nth from<br/>End (LC 19)<br/>⚡ Gap-of-N + dummy"]:::midNode
    C["🟡 Day 3: Reorder List<br/>(LC 143)<br/>📦 Split + rev + merge"]:::midNode
    D["🔴 Day 4: Reverse Nodes<br/>in K-Group (LC 25)<br/>🧱 Segment reconnect"]:::hardNode
    E["🔴 Day 5: Merge K Sorted<br/>Lists (LC 23)<br/>🎯 Min-Heap merge"]:::hardNode

    A --> B --> C --> D --> E
```

| Day | Level | Problem | LC# | Key Intuitive Focus |
|:---:|:---:|:---|:---:|:---|
| **1** | 🟢 Warm-Up | [Reverse Linked List](https://leetcode.com/problems/reverse-linked-list/) | 206 | Master the three-pointer flip (`prev`, `curr`, `next`) so you can reverse any segment in `O(1)` memory. |
| **2** | 🟡 Medium | [Remove Nth Node From End of List](https://leetcode.com/problems/remove-nth-node-from-end-of-list/) | 19 | Attach a dummy head, advance `fast` by `N` steps, then walk both pointers together until `fast` hits the tail. |
| **3** | 🟡 Medium | [Reorder List](https://leetcode.com/problems/reorder-list/) | 143 | Chain three clean primitives: find the midpoint with fast/slow pointers, reverse the second half, and interleave. |
| **4** | 🔴 Hard | [Reverse Nodes in k-Group](https://leetcode.com/problems/reverse-nodes-in-k-group/) | 25 | Verify `K` nodes exist, reverse only that isolated segment, and stitch the segment tail to the next group. |
| **5** | 🔴 Hard | [Merge K Sorted Lists](https://leetcode.com/problems/merge-k-sorted-lists/) | 23 | Keep all active list heads in a Min-Heap so appending the smallest node takes `O(log K)` per step. |

- **Pattern Unlocked:** Complex linked list problems rarely invent new tricks; they compose three universal primitives. Master the dummy sentinel head, fast-and-slow midpoint/cycle detection, and in-place segment reversal, and every Hard list problem becomes a clean sequence of helper calls.
- **How to Recognize the Trigger in 30 Seconds:** Spot *O(1) extra space*, *in-place rewiring*, *remove from the end*, or *rearrange/reverse in groups of K*.
- **Common Edge-Case Trap:** Losing the rest of the list by forgetting to save `next = curr.next` before rewiring pointers, or crashing when the `head` node itself is removed or modified.
- **Deep Dive Reference:** [Senior_problem_solution/06_Linked_Lists.md](Senior_problem_solution/06_Linked_Lists.md)

---

### 🏁 Sprint 11 — Data Structure Design Specialist (ROI Rank #6)

Combine complementary data structures to hit strict `O(1)` or `O(log N)` targets for competing operations. Full implementations live in [21_System_Design_Data_Structures.md](Senior_problem_solution/21_System_Design_Data_Structures.md).

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef startNode fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
    classDef midNode fill:#fff8e1,stroke:#f57f17,stroke-width:2px,color:#e65100
    classDef hardNode fill:#ffebee,stroke:#c62828,stroke-width:2px,color:#b71c1c

    A["🟡 Day 1: RandomizedSet<br/>(LC 380)<br/>📦 Array + Map swap"]:::midNode
    B["🟡 Day 2: Time-Based KV<br/>(LC 981)<br/>🔍 Map + Binary Search"]:::midNode
    C["🟡 Day 3: LRU Cache<br/>(LC 146)<br/>⚡ Map + Doubly Linked"]:::midNode
    D["🔴 Day 4: LFU Cache<br/>(LC 460)<br/>🧱 Freq buckets + minFreq"]:::hardNode
    E["🔴 Day 5: Autocomplete<br/>(LC 642)<br/>🎯 Trie + Top-K cache"]:::hardNode

    A --> B --> C --> D --> E
```

| Day | Level | Problem | LC# | Key Intuitive Focus |
|:---:|:---:|:---|:---:|:---|
| **1** | 🟡 Medium | [Insert Delete GetRandom O(1)](https://leetcode.com/problems/insert-delete-getrandom-o1/) | 380 | Store indices in a hash map and swap any deleted item with the array tail to preserve `O(1)` deletion. |
| **2** | 🟡 Medium | [Time Based Key-Value Store](https://leetcode.com/problems/time-based-key-value-store/) | 981 | Map each key to an append-only list of `(timestamp, value)` pairs and binary search the rightmost timestamp `<= query`. |
| **3** | 🟡 Medium | [LRU Cache](https://leetcode.com/problems/lru-cache/) | 146 | Pair a hash map for `O(1)` key lookup with a doubly linked list and sentinel nodes for `O(1)` recency updates. |
| **4** | 🔴 Hard | [LFU Cache](https://leetcode.com/problems/lfu-cache/) | 460 | Maintain two maps (`key -> node` and `freq -> DLL`) plus a `minFreq` counter so eviction stays strictly `O(1)`. |
| **5** | 🔴 Hard | [Design Search Autocomplete System](https://leetcode.com/problems/design-search-autocomplete-system/) | 642 | Cache top-3 hot queries directly on each Trie node so live keystrokes never rescan an entire subtree. |

- **Pattern Unlocked:** No single container gives you fast random access, fast arbitrary deletion, and ordered eviction all at once. Senior design questions reward pairing two simple primitives—such as Array + Map, Map + DLL, or Map + Trie—so each covers the other's weakness.
- **How to Recognize the Trigger in 30 Seconds:** Look for class-design prompts specifying multiple methods that all demand `O(1)` or `O(log N)` worst-case latency (e.g., *cache*, *rate limiter*, *time-series store*, *autocomplete*).
- **Common Edge-Case Trap:** Updating a value for an existing key in LRU/LFU cache without promoting its recency/frequency, or forgetting to update the swapped tail element's index in the map in LC 380.
- **Deep Dive Reference:** [Senior_problem_solution/21_System_Design_Data_Structures.md](Senior_problem_solution/21_System_Design_Data_Structures.md)

---

## 🤖 Modern 2026 AI-Assisted Interview Protocol

> **Context:** In 2026, leading engineering organizations (Anthropic, OpenAI, Meta, Stripe, Google, Databricks) regularly permit or require AI coding assistants (Claude Code, Gemini CLI, Cursor, Copilot) during live algorithmic and system screening.  
> **The Paradigm Shift:** Pure syntax memorization is no longer a differentiator. Interviewers assess **Architectural Steering, Invariant Verification, and Defect Detection**.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef phase fill:#1e293b,stroke:#3b82f6,stroke-width:2px,color:#ffffff
    classDef highlight fill:#2e7d32,stroke:#81c784,stroke-width:2px,color:#ffffff

    A1["1. High-Precision<br/>Prompting<br/>(Define Invariant<br/>& Big-O<br/>Guard)"]:::phase
    A2["2. Adversarial<br/>Code<br/>Review<br/>(Detect<br/>Subtleties,<br/>Hallucinations &<br/>Leaks)"]:::phase
    A3["3. Verification<br/>Test<br/>Authoring<br/>(Edge Cases &<br/>Stress<br/>Tests)"]:::highlight
    A4["4. Architectural<br/>Defense<br/>(Explain<br/>Concurrency, L1<br/>Locality & Scale)"]:::phase

    A1 --> A2 --> A3 --> A4
```

### 🎯 The 4 Core Evaluative Competencies in AI-Assisted Rounds

1. **High-Precision Invariant Specification:**
   - Instead of asking vague prompts, the senior engineer provides exact contracts:
     > *"Generate an O(N) solution for LeetCode 42 using two pointers. Invariant: Maintain leftMax and rightMax boundaries. Contract: Space must be O(1) auxiliary, zero heap allocations, defensive guards for empty or null array."*
   - Interviewers grade how clearly and concisely you define the algorithmic bounding box.

2. **Adversarial Bug & Hallucination Hunting:**
   - LLMs frequently generate code with subtle off-by-one errors, unnecessary `O(N)` LINQ / slice calls inside loops, or fragile floating-point divisions.
   - The candidate must instantly spot and explain defects:
     - ❌ *"Notice the AI used `s.Substring(start, len)` inside the loop, turning an O(N) sliding window into O(N^2) allocations. Let's replace it with `ReadOnlySpan<char>`."*
     - ❌ *"The AI used `Monitor.Pulse` instead of `Monitor.PulseAll` in the blocking queue, risking a lost-wakeup deadlock."*

3. **Verification-First Test Engineering:**
   - Before running code, author rigorous test cases that challenge boundary invariants:
     - Empty array / single element.
     - All negative numbers / extreme duplicates.
     - Integer overflow boundaries (`int.MinValue`, `int.MaxValue`).
     - Multi-threaded race conditions (parallel producers/consumers).

4. **Architectural & Scale Defense:**
   - Explain what AI cannot:
     - Hardware cache line behavior (contiguous arrays vs node pointer chasing).
     - GC pressure and zero-allocation optimization (`Span<T>`, `stackalloc`).
     - Horizontal scale limits (sharding, distributed rate limiting, lock striping).

---

## 📦 Phase 1 — Arrays, Hashing & Frequency

**Focus:** `HashSet` / `Dictionary`, Frequency maps, Complement lookup, Canonical representation, Array invariants

| # | Problem | LC# | Difficulty | Priority | Pattern Tags |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 1 | [Two Sum](https://leetcode.com/problems/two-sum/) | 1 | 🟢 Easy | ⭐ Core | `#hash-map` `#complement-lookup` `#array` |
| 2 | [Contains Duplicate](https://leetcode.com/problems/contains-duplicate/) | 217 | 🟢 Easy | ⚪ Reinforcement | `#hash-set` `#lookup` `#early-exit` |
| 3 | [Valid Anagram](https://leetcode.com/problems/valid-anagram/) | 242 | 🟢 Easy | ⚪ Reinforcement | `#frequency-map` `#counting` `#string` |
| 4 | [Group Anagrams](https://leetcode.com/problems/group-anagrams/) | 49 | 🟡 Medium | ⭐ Core | `#hash-map` `#canonical-representation` `#string` `#sorting` |
| 5 | [Longest Consecutive Sequence](https://leetcode.com/problems/longest-consecutive-sequence/) | 128 | 🟡 Medium | ⭐ Core | `#hash-set` `#sequence-building` `#array` `#O(n)` |
| 6 | [Majority Element](https://leetcode.com/problems/majority-element/) | 169 | 🟢 Easy | 🔥 High | `#boyer-moore-voting` `#frequency` `#array` |
| 7 | [Product of Array Except Self](https://leetcode.com/problems/product-of-array-except-self/) | 238 | 🟡 Medium | ⭐ Core | `#prefix-suffix-product` `#array` `#space-optimization` |

### 💡 Pattern Milestone
By the end of this phase, you should recognize three core lookup triggers right away:
- When you need fast existence checks, reach for a `HashSet<T>` so membership tests stay `O(1)`.
- When you need to map a key to a count, index, or complement value, reach for a `Dictionary<TKey, TValue>`.
- When you need to group items by equivalence, build a canonical key and store matching items inside a `Dictionary`.

---

## 📦 Phase 2 — Two Pointers

**Focus:** Sorted arrays, Opposing pointers, Same-direction pointers, Eliminating impossible candidates, Boundary reasoning

| # | Problem | LC# | Difficulty | Priority | Pattern Tags |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 8 | [Valid Palindrome](https://leetcode.com/problems/valid-palindrome/) | 125 | 🟢 Easy | ⚪ Reinforcement | `#two-pointers` `#opposing-pointers` `#string` |
| 9 | [Two Sum II — Input Array Is Sorted](https://leetcode.com/problems/two-sum-ii-input-array-is-sorted/) | 167 | 🟡 Medium | ⭐ Core | `#two-pointers` `#opposing-pointers` `#sorted-array` |
| 10 | [Container With Most Water](https://leetcode.com/problems/container-with-most-water/) | 11 | 🟡 Medium | ⭐ Core | `#two-pointers` `#greedy-elimination` `#boundary-shrink` |
| 11 | [3Sum](https://leetcode.com/problems/3sum/) | 15 | 🟡 Medium | ⭐ Core | `#two-pointers` `#sorting` `#k-sum` `#deduplication` |
| 12 | [4Sum](https://leetcode.com/problems/4sum/) | 18 | 🟡 Medium | 🔥 High | `#k-sum` `#two-pointers` `#recursion-pruning` `#deduplication` |
| 13 | [Trapping Rain Water](https://leetcode.com/problems/trapping-rain-water/) | 42 | 🔴 Hard | ⭐ Core | `#two-pointers` `#prefix-suffix-max` `#boundary-invariant` |

### 💡 Pattern Milestone
Keep this core recognition question in mind on every linear-scan problem:
> *"Because this search space is ordered, can I safely rule out an entire batch of candidate pairs or triplets by moving one boundary inward?"*

---

## 📦 Phase 3 — Sliding Window

**Focus:** Fixed-size windows, Variable-size windows, Frequency tracking, Window invariants, Expand → validate → shrink

| # | Problem | LC# | Difficulty | Priority | Pattern Tags |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 14 | [Maximum Average Subarray I](https://leetcode.com/problems/maximum-average-subarray-i/) | 643 | 🟢 Easy | ⚪ Reinforcement | `#sliding-window` `#fixed-size` `#array` |
| 15 | [Longest Substring Without Repeating Characters](https://leetcode.com/problems/longest-substring-without-repeating-characters/) | 3 | 🟡 Medium | ⭐ Core | `#sliding-window` `#variable-size` `#hash-set` `#last-seen-map` |
| 16 | [Longest Repeating Character Replacement](https://leetcode.com/problems/longest-repeating-character-replacement/) | 424 | 🟡 Medium | ⭐ Core | `#sliding-window` `#variable-size` `#frequency-map` `#window-invariant` |
| 17 | [Permutation in String](https://leetcode.com/problems/permutation-in-string/) | 567 | 🟡 Medium | 🔥 High | `#sliding-window` `#fixed-size` `#frequency-matching` |
| 18 | [Minimum Window Substring](https://leetcode.com/problems/minimum-window-substring/) | 76 | 🔴 Hard | ⭐ Core | `#sliding-window` `#variable-size` `#frequency-map` `#match-counter` |

### 💡 Pattern Milestone
Train yourself to spot this pattern trigger immediately:
- Whenever a prompt asks for the longest, shortest, or any valid contiguous range, start with a sliding window. Expand the right boundary to explore new elements, and shrink the left boundary only to restore validity.

---

## 📦 Phase 4 — Prefix Sum & Subarray Patterns

**Focus:** Running sums, Prefix sums, Prefix sum + HashMap, Range queries, Maximum subarray

| # | Problem | LC# | Difficulty | Priority | Pattern Tags |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 19 | [Running Sum of 1d Array](https://leetcode.com/problems/running-sum-of-1d-array/) | 1480 | 🟢 Easy | ⚪ Reinforcement | `#prefix-sum` `#running-sum` `#array` |
| 20 | [Find Pivot Index](https://leetcode.com/problems/find-pivot-index/) | 724 | 🟢 Easy | 🔥 High | `#prefix-sum` `#balance-point` `#total-sum` |
| 21 | [Subarray Sum Equals K](https://leetcode.com/problems/subarray-sum-equals-k/) | 560 | 🟡 Medium | ⭐ Core | `#prefix-sum` `#hash-map` `#complement-lookup` |
| 22 | [Maximum Subarray](https://leetcode.com/problems/maximum-subarray/) | 53 | 🟡 Medium | ⭐ Core | `#kadanes-algorithm` `#dynamic-programming` `#greedy` |
| 23 | [Range Sum Query — Immutable](https://leetcode.com/problems/range-sum-query-immutable/) | 303 | 🟢 Easy | ⚪ Reinforcement | `#prefix-sum` `#range-queries` `#precomputation` |

### 💡 Pattern Milestone
Lock in these two prefix-sum habits:
- Remember that `prefix[j] - prefix[i]` gives you the sum of `nums[i..j-1]` in `O(1)` time after a single linear pass.
- Whenever negative numbers break a sliding window and you need to count subarrays hitting a target sum, pair prefix sums with a `Dictionary<int, int>` that tracks how often each sum has appeared.

---

## 📦 Phase 5 — Strings

**Focus:** Character manipulation, Palindromes, String compression, String pattern recognition

| # | Problem | LC# | Difficulty | Priority | Pattern Tags |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 24 | [Reverse String](https://leetcode.com/problems/reverse-string/) | 344 | 🟢 Easy | ⚪ Reinforcement | `#two-pointers` `#in-place` `#string` |
| 25 | [Longest Common Prefix](https://leetcode.com/problems/longest-common-prefix/) | 14 | 🟢 Easy | ⚪ Reinforcement | `#string` `#horizontal-scanning` `#vertical-scanning` |
| 26 | [String Compression](https://leetcode.com/problems/string-compression/) | 443 | 🟡 Medium | 🔥 High | `#two-pointers` `#in-place-write` `#run-length-encoding` |
| 27 | [Longest Palindromic Substring](https://leetcode.com/problems/longest-palindromic-substring/) | 5 | 🟡 Medium | ⭐ Core | `#expand-around-center` `#2d-dp` `#palindrome` |
| 28 | [Palindromic Substrings](https://leetcode.com/problems/palindromic-substrings/) | 647 | 🟡 Medium | 🔥 High | `#expand-around-center` `#dp` `#counting` |

---

## 📦 Phase 6 — Linked Lists

**Focus:** Pointer manipulation, Fast/slow pointers, Reversal, Cycle detection, Merge, Recursive pointer transformations

| # | Problem | LC# | Difficulty | Priority | Pattern Tags |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 29 | [Reverse Linked List](https://leetcode.com/problems/reverse-linked-list/) | 206 | 🟢 Easy | ⭐ Core | `#linked-list` `#pointer-reversal` `#iterative-recursive` |
| 30 | [Merge Two Sorted Lists](https://leetcode.com/problems/merge-two-sorted-lists/) | 21 | 🟢 Easy | ⚪ Reinforcement | `#linked-list` `#sentinel-node` `#two-pointers` |
| 31 | [Linked List Cycle](https://leetcode.com/problems/linked-list-cycle/) | 141 | 🟢 Easy | ⭐ Core | `#linked-list` `#fast-slow-pointers` `#floyd-tortoise-hare` |
| 32 | [Remove Nth Node From End of List](https://leetcode.com/problems/remove-nth-node-from-end-of-list/) | 19 | 🟡 Medium | ⭐ Core | `#linked-list` `#fast-slow-gap` `#sentinel-node` |
| 33 | [Reorder List](https://leetcode.com/problems/reorder-list/) | 143 | 🟡 Medium | ⭐ Core | `#linked-list` `#fast-slow-split` `#reversal` `#interleave-merge` |
| 34 | [Merge K Sorted Lists](https://leetcode.com/problems/merge-k-sorted-lists/) | 23 | 🔴 Hard | ⭐ Core | `#min-heap` `#divide-and-conquer` `#k-way-merge` `#linked-list` |
| 35 | [Reverse Nodes in K-Group](https://leetcode.com/problems/reverse-nodes-in-k-group/) | 25 | 🔴 Hard | 🔥 High | `#linked-list` `#k-group-reversal` `#subsegment-reversal` |

### 💡 Pattern Milestone
Almost every linked-list interview question combines three reliable building blocks:
- Use fast and slow pointers whenever you need the middle node or the Nth node from the end in one pass.
- Use Floyd's Tortoise and Hare algorithm to detect cycles in `O(1)` extra memory without mutating nodes.
- Pair a dummy sentinel head with three-pointer reversal (`prev`, `curr`, `next`) so edge cases at the head node disappear.

---

## 📦 Phase 7 — Stack & Monotonic Stack

**Focus:** Matching/open-close structures, Expression evaluation, Previous/next greater element, Monotonic structures

| # | Problem | LC# | Difficulty | Priority | Pattern Tags |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 36 | [Valid Parentheses](https://leetcode.com/problems/valid-parentheses/) | 20 | 🟢 Easy | ⭐ Core | `#stack` `#bracket-matching` `#hash-map` |
| 37 | [Min Stack](https://leetcode.com/problems/min-stack/) | 155 | 🟡 Medium | ⭐ Core | `#stack` `#auxiliary-stack` `#constant-time-min` |
| 38 | [Evaluate Reverse Polish Notation](https://leetcode.com/problems/evaluate-reverse-polish-notation/) | 150 | 🟡 Medium | 🔥 High | `#stack` `#postfix-evaluation` `#expression-parsing` |
| 39 | [Daily Temperatures](https://leetcode.com/problems/daily-temperatures/) | 739 | 🟡 Medium | ⭐ Core | `#monotonic-stack` `#next-greater-element` `#index-tracking` |
| 40 | [Largest Rectangle in Histogram](https://leetcode.com/problems/largest-rectangle-in-histogram/) | 84 | 🔴 Hard | ⭐ Core | `#monotonic-stack` `#previous-next-smaller` `#boundary-expansion` |

### 💡 Pattern Milestone
Memorize these two monotonic-stack triggers:
- Reach for a monotonic stack whenever you need the nearest greater or smaller element for every index in `O(N)` time.
- When a problem asks for the widest valid rectangle or span around each bar, track both the previous smaller index and the next smaller index as elements pop.

---

## 📦 Phase 8 — Binary Search

**Focus:** Classic binary search, Boundary search, Rotated arrays, Binary search on answer

| # | Problem | LC# | Difficulty | Priority | Pattern Tags |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 41 | [Binary Search](https://leetcode.com/problems/binary-search/) | 704 | 🟢 Easy | ⭐ Core | `#binary-search` `#search-template` `#sorted-array` |
| 42 | [Search Insert Position](https://leetcode.com/problems/search-insert-position/) | 35 | 🟢 Easy | ⚪ Reinforcement | `#binary-search` `#lower-bound` `#insert-position` |
| 43 | [Find First and Last Position of Element in Sorted Array](https://leetcode.com/problems/find-first-and-last-position-of-element-in-sorted-array/) | 34 | 🟡 Medium | ⭐ Core | `#binary-search` `#lower-bound` `#upper-bound` |
| 44 | [Search in Rotated Sorted Array](https://leetcode.com/problems/search-in-rotated-sorted-array/) | 33 | 🟡 Medium | ⭐ Core | `#binary-search` `#rotated-sorted-array` `#pivot-partition` |
| 45 | [Find Minimum in Rotated Sorted Array](https://leetcode.com/problems/find-minimum-in-rotated-sorted-array/) | 153 | 🟡 Medium | 🔥 High | `#binary-search` `#rotated-sorted-array` `#inflection-point` |
| 46 | [Koko Eating Bananas](https://leetcode.com/problems/koko-eating-bananas/) | 875 | 🟡 Medium | ⭐ Core | `#binary-search-on-answer` `#monotonic-feasibility` |
| 47 | [Search a 2D Matrix](https://leetcode.com/problems/search-a-2d-matrix/) | 74 | 🟡 Medium | 🔥 High | `#binary-search` `#virtual-flattening` `#matrix-coordinate-mapping` |

### 💡 Pattern Milestone
Separate these two binary search shapes early in the interview:
- When you are locating a value or boundary inside a sorted collection, binary search directly over the input indices.
- When a problem asks you to minimize a maximum or maximize a minimum, binary search over the numeric answer range using a monotonic helper like `CanComplete(speed)`.

---

## 📦 Phase 9 — Binary Trees

**Focus:** DFS, BFS, Tree recursion, Tree invariants, Bottom-up vs top-down reasoning

| # | Problem | LC# | Difficulty | Priority | Pattern Tags |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 48 | [Maximum Depth of Binary Tree](https://leetcode.com/problems/maximum-depth-of-binary-tree/) | 104 | 🟢 Easy | ⭐ Core | `#binary-tree` `#dfs-recursion` `#tree-depth` |
| 49 | [Same Tree](https://leetcode.com/problems/same-tree/) | 100 | 🟢 Easy | ⚪ Reinforcement | `#binary-tree` `#structural-dfs` `#isomorphism` |
| 50 | [Invert Binary Tree](https://leetcode.com/problems/invert-binary-tree/) | 226 | 🟢 Easy | ⚪ Reinforcement | `#binary-tree` `#dfs-bfs` `#pointer-swap` |
| 51 | [Binary Tree Level Order Traversal](https://leetcode.com/problems/binary-tree-level-order-traversal/) | 102 | 🟡 Medium | ⭐ Core | `#binary-tree` `#bfs` `#queue-level-by-level` |
| 52 | [Diameter of Binary Tree](https://leetcode.com/problems/diameter-of-binary-tree/) | 543 | 🟢 Easy | ⭐ Core | `#binary-tree` `#dfs-postorder` `#bottom-up-height` |
| 53 | [Validate Binary Search Tree](https://leetcode.com/problems/validate-binary-search-tree/) | 98 | 🟡 Medium | ⭐ Core | `#bst` `#dfs-inorder` `#range-validity` `#bst-invariant` |
| 54 | [Lowest Common Ancestor of a Binary Tree](https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-tree/) | 236 | 🟡 Medium | ⭐ Core | `#binary-tree` `#dfs-postorder` `#lca` `#sub-tree-search` |
| 55 | [Kth Smallest Element in a BST](https://leetcode.com/problems/kth-smallest-element-in-a-bst/) | 230 | 🟡 Medium | 🔥 High | `#bst` `#inorder-traversal` `#stack` `#early-stopping` |

### 💡 Pattern Milestone
Before writing a single line of tree code, pause and ask this guiding question:
> *"What information must each subtree compute and pass upward to its parent?"*  
> Bottom-up post-order calls return a single metric like height or gain, while the global optimum (such as diameter or max path sum) is updated through a shared variable.

---

## 📦 Phase 10 — Heap / Priority Queue

**Focus:** Top K, Streaming data, Min-heap / Max-heap, Maintaining partial ordering

| # | Problem | LC# | Difficulty | Priority | Pattern Tags |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 56 | [Kth Largest Element in an Array](https://leetcode.com/problems/kth-largest-element-in-an-array/) | 215 | 🟡 Medium | ⭐ Core | `#min-heap` `#quickselect` `#top-k` |
| 57 | [Top K Frequent Elements](https://leetcode.com/problems/top-k-frequent-elements/) | 347 | 🟡 Medium | ⭐ Core | `#hash-map` `#min-heap` `#bucket-sort` `#top-k` |
| 58 | [K Closest Points to Origin](https://leetcode.com/problems/k-closest-points-to-origin/) | 973 | 🟡 Medium | 🔥 High | `#max-heap` `#quickselect` `#geometry` `#top-k` |
| 59 | [Find Median from Data Stream](https://leetcode.com/problems/find-median-from-data-stream/) | 295 | 🔴 Hard | ⭐ Core | `#two-heaps` `#min-max-heap-balance` `#streaming-median` |

### 💡 Pattern Milestone
Match your heap strategy directly to the query requirement:
- To keep the top or bottom `K` elements without sorting the full input, maintain a Min-Heap of size `K` or run Quickselect.
- To compute a running median over a live stream, balance a Max-Heap for the lower half and a Min-Heap for the upper half so their sizes stay within 1 of each other.

---

## 📦 Phase 11 — Intervals

**Focus:** Sorting by start/end, Merging, Overlap detection, Scheduling

| # | Problem | LC# | Difficulty | Priority | Pattern Tags |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 60 | [Merge Intervals](https://leetcode.com/problems/merge-intervals/) | 56 | 🟡 Medium | ⭐ Core | `#intervals` `#sorting-by-start` `#overlap-merge` |
| 61 | [Insert Interval](https://leetcode.com/problems/insert-interval/) | 57 | 🟡 Medium | 🔥 High | `#intervals` `#linear-scan` `#overlap-merge` |
| 62 | [Non-overlapping Intervals](https://leetcode.com/problems/non-overlapping-intervals/) | 435 | 🟡 Medium | 🔥 High | `#intervals` `#greedy-earliest-end` `#interval-scheduling` |
| 63 | [Meeting Rooms II](https://leetcode.com/problems/meeting-rooms-ii/) | 253 | 🟡 Medium | ⭐ Core | `#intervals` `#min-heap` `#sweep-line` `#two-pointers-events` |

### 💡 Pattern Milestone
Start interval problems by picking the right sorting key:
- When you need to detect overlaps or merge ranges, sort by `start` time and check whether `curr.start <= prev.end`.
- When you need peak concurrency or the minimum number of rooms, track end times with a Min-Heap or run a sweep-line sort with `+1` at start and `-1` at end.

---

## 📦 Phase 12 — Graph Traversal

**Focus:** Graph representation, DFS, BFS, Visited state, Connected components, Grid as graph

| # | Problem | LC# | Difficulty | Priority | Pattern Tags |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 64 | [Number of Islands](https://leetcode.com/problems/number-of-islands/) | 200 | 🟡 Medium | ⭐ Core | `#graph` `#grid-dfs-bfs` `#connected-components` |
| 65 | [Clone Graph](https://leetcode.com/problems/clone-graph/) | 133 | 🟡 Medium | 🔥 High | `#graph` `#dfs-bfs` `#hash-map-visited` `#deep-copy` |
| 66 | [Number of Provinces](https://leetcode.com/problems/number-of-provinces/) | 547 | 🟡 Medium | 🔥 High | `#graph` `#dfs-bfs` `#union-find` `#connected-components` |
| 67 | [Number of Connected Components in an Undirected Graph](https://leetcode.com/problems/number-of-connected-components-in-an-undirected-graph/) | 323 | 🟡 Medium | ⭐ Core | `#graph` `#dfs-bfs` `#union-find` `#undirected-graph` |
| 68 | [Course Schedule](https://leetcode.com/problems/course-schedule/) | 207 | 🟡 Medium | ⭐ Core | `#graph` `#topological-sort` `#kahns-algorithm` `#cycle-detection-dfs` |
| 69 | [Course Schedule II](https://leetcode.com/problems/course-schedule-ii/) | 210 | 🟡 Medium | 🔥 High | `#graph` `#topological-sort` `#kahns-algorithm` `#ordering` |

---

## 📦 Phase 13 — Graph Algorithms

**Focus:** Shortest paths, Weighted graphs, MST, Union-Find, Advanced graph reasoning

| # | Problem | LC# | Difficulty | Priority | Pattern Tags |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 70 | [Network Delay Time](https://leetcode.com/problems/network-delay-time/) | 743 | 🟡 Medium | ⭐ Core | `#graph` `#dijkstras-algorithm` `#min-heap` `#shortest-path` |
| 71 | [Redundant Connection](https://leetcode.com/problems/redundant-connection/) | 684 | 🟡 Medium | ⭐ Core | `#union-find` `#cycle-detection` `#disjoint-set-union` |
| 72 | [Cheapest Flights Within K Stops](https://leetcode.com/problems/cheapest-flights-within-k-stops/) | 787 | 🟡 Medium | 🔥 High | `#bellman-ford` `#bfs-level` `#dijkstra-with-stops` `#shortest-path` |
| 73 | [Min Cost to Connect All Points](https://leetcode.com/problems/min-cost-to-connect-all-points/) | 1584 | 🟡 Medium | ⭐ Core | `#minimum-spanning-tree` `#prims-algorithm` `#kruskals-algorithm` `#union-find` |
| 74 | [Critical Connections in a Network](https://leetcode.com/problems/critical-connections-in-a-network/) | 1192 | 🔴 Hard | 💡 Advanced | `#graph` `#tarjans-bridge-finding` `#dfs-low-link` |

---

## 📦 Phase 14 — Greedy

**Focus:** Local optimal decisions, Proving greedy choices, Reachability, Scheduling, Exchange arguments

| # | Problem | LC# | Difficulty | Priority | Pattern Tags |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 75 | [Jump Game](https://leetcode.com/problems/jump-game/) | 55 | 🟡 Medium | ⭐ Core | `#greedy` `#max-reach` `#boundary-scanning` |
| 76 | [Gas Station](https://leetcode.com/problems/gas-station/) | 134 | 🟡 Medium | ⭐ Core | `#greedy` `#circular-array` `#running-deficit-invariant` |
| 77 | [Partition Labels](https://leetcode.com/problems/partition-labels/) | 763 | 🟡 Medium | 🔥 High | `#greedy` `#two-pointers` `#last-occurrence-map` |
| 78 | [Non-overlapping Intervals](https://leetcode.com/problems/non-overlapping-intervals/) | 435 | 🟡 Medium | 🔥 High | `#greedy` `#earliest-end-time` `#intervals` |

> [!NOTE]
> *Non-overlapping Intervals* (LC 435) appears in both Phase 11 and Phase 14 intentionally to demonstrate how interval scheduling is proved via greedy exchange arguments.

---

## 📦 Phase 15 — Dynamic Programming Fundamentals

**Focus:** State definition, Recurrence, Base cases, Memoization, Tabulation, Space optimization

| # | Problem | LC# | Difficulty | Priority | Pattern Tags |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 79 | [Climbing Stairs](https://leetcode.com/problems/climbing-stairs/) | 70 | 🟢 Easy | ⭐ Core | `#1d-dp` `#fibonacci-recurrence` `#space-optimization` |
| 80 | [House Robber](https://leetcode.com/problems/house-robber/) | 198 | 🟡 Medium | ⭐ Core | `#1d-dp` `#include-exclude` `#state-transition` |
| 81 | [Coin Change](https://leetcode.com/problems/coin-change/) | 322 | 🟡 Medium | ⭐ Core | `#1d-dp` `#unbounded-knapsack` `#bottom-up-tabulation` |
| 82 | [Word Break](https://leetcode.com/problems/word-break/) | 139 | 🟡 Medium | ⭐ Core | `#1d-dp` `#hash-set` `#string-partition` |
| 83 | [Partition Equal Subset Sum](https://leetcode.com/problems/partition-equal-subset-sum/) | 416 | 🟡 Medium | 🔥 High | `#0-1-knapsack` `#1d-dp-space-opt` `#boolean-reachability` |
| 84 | [Longest Increasing Subsequence](https://leetcode.com/problems/longest-increasing-subsequence/) | 300 | 🟡 Medium | ⭐ Core | `#dp` `#patience-sorting` `#binary-search` `#O(n-log-n)` |
| 85 | [Maximum Product Subarray](https://leetcode.com/problems/maximum-product-subarray/) | 152 | 🟡 Medium | 🔥 High | `#dp` `#min-max-tracking` `#sign-flip-invariant` |

---

## 📦 Phase 16 — Advanced Dynamic Programming

**Focus:** 2D DP, String DP, Sequence alignment, State transitions, Optimization

| # | Problem | LC# | Difficulty | Priority | Pattern Tags |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 86 | [Unique Paths](https://leetcode.com/problems/unique-paths/) | 62 | 🟡 Medium | ⚪ Reinforcement | `#2d-dp` `#grid-paths` `#space-optimization` |
| 87 | [Minimum Path Sum](https://leetcode.com/problems/minimum-path-sum/) | 64 | 🟡 Medium | 🔥 High | `#2d-dp` `#grid-cost-min` `#in-place-tabulation` |
| 88 | [Longest Common Subsequence](https://leetcode.com/problems/longest-common-subsequence/) | 1143 | 🟡 Medium | ⭐ Core | `#2d-dp` `#string-alignment` `#subsequence-grid` |
| 89 | [Edit Distance](https://leetcode.com/problems/edit-distance/) | 72 | 🔴 Hard | ⭐ Core | `#2d-dp` `#string-levenshtein` `#insert-delete-replace` |
| 90 | [Decode Ways](https://leetcode.com/problems/decode-ways/) | 91 | 🟡 Medium | 🔥 High | `#1d-dp` `#string-decoding` `#valid-prefix-states` |
| 91 | [Target Sum](https://leetcode.com/problems/target-sum/) | 494 | 🟡 Medium | 🔥 High | `#0-1-knapsack` `#subset-sum-reduction` `#1d-dp` |
| 92 | [Best Time to Buy and Sell Stock with Cooldown](https://leetcode.com/problems/best-time-to-buy-and-sell-stock-with-cooldown/) | 309 | 🟡 Medium | 💡 Advanced | `#state-machine-dp` `#stock-trading` `#rest-held-sold` |

---

## 📦 Phase 17 — Backtracking

**Focus:** State-space search, Decision trees, Choose → explore → undo, Pruning, Combinatorial generation

| # | Problem | LC# | Difficulty | Priority | Pattern Tags |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 93 | [Subsets](https://leetcode.com/problems/subsets/) | 78 | 🟡 Medium | ⭐ Core | `#backtracking` `#cascade-inclusion` `#bitmask` |
| 94 | [Permutations](https://leetcode.com/problems/permutations/) | 46 | 🟡 Medium | ⭐ Core | `#backtracking` `#visited-boolean-array` `#element-swap` |
| 95 | [Combination Sum](https://leetcode.com/problems/combination-sum/) | 39 | 🟡 Medium | ⭐ Core | `#backtracking` `#unbounded-choice` `#sum-pruning` |
| 96 | [Letter Combinations of a Phone Number](https://leetcode.com/problems/letter-combinations-of-a-phone-number/) | 17 | 🟡 Medium | 🔥 High | `#backtracking` `#digit-mapping` `#cartesian-product` |
| 97 | [Word Search](https://leetcode.com/problems/word-search/) | 79 | 🟡 Medium | ⭐ Core | `#backtracking` `#grid-dfs` `#in-place-marking` |
| 98 | [N-Queens](https://leetcode.com/problems/n-queens/) | 51 | 🔴 Hard | 💡 Advanced | `#backtracking` `#diagonal-bitsets` `#constraint-satisfaction` |

---

## 📦 Phase 18 — Trie / String Search

**Focus:** Prefix trees, Prefix queries, Dictionary search, DFS + Trie

| # | Problem | LC# | Difficulty | Priority | Pattern Tags |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 99 | [Implement Trie (Prefix Tree)](https://leetcode.com/problems/implement-trie-prefix-tree/) | 208 | 🟡 Medium | ⭐ Core | `#trie` `#prefix-tree` `#design` |
| 100 | [Design Add and Search Words Data Structure](https://leetcode.com/problems/design-add-and-search-words-data-structure/) | 211 | 🟡 Medium | 🔥 High | `#trie` `#wildcard-search` `#dfs-backtracking` |
| 101 | [Word Search II](https://leetcode.com/problems/word-search-ii/) | 212 | 🔴 Hard | 💡 Advanced | `#trie` `#grid-backtracking` `#prefix-pruning` |

---

## 📦 Phase 19 — Union-Find / Disjoint Set

**Focus:** Dynamic connectivity, Connected components, Cycle detection, Kruskal's MST

| # | Problem | LC# | Difficulty | Priority | Pattern Tags |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 102 | [Number of Provinces](https://leetcode.com/problems/number-of-provinces/) | 547 | 🟡 Medium | 🔥 High | `#union-find` `#rank-path-compression` `#connected-components` |
| 103 | [Redundant Connection](https://leetcode.com/problems/redundant-connection/) | 684 | 🟡 Medium | ⭐ Core | `#union-find` `#cycle-detection` `#undirected-graph` |
| 104 | [Accounts Merge](https://leetcode.com/problems/accounts-merge/) | 721 | 🟡 Medium | 💡 Advanced | `#union-find` `#email-graph` `#connected-components` |
| 105 | [Min Cost to Connect All Points](https://leetcode.com/problems/min-cost-to-connect-All-points/) | 1584 | 🟡 Medium | ⭐ Core | `#union-find` `#kruskals-algorithm` `#minimum-spanning-tree` |

---

## 📦 Phase 20 — Advanced / Senior-Level Patterns

**Focus:** Multi-pattern synthesis, Deque monotonicity, Implicit graphs, 2D State DP, System-level algorithmic maturity

| # | Problem | LC# | Difficulty | Priority | Pattern Tags |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 106 | [Sliding Window Maximum](https://leetcode.com/problems/sliding-window-maximum/) | 239 | 🔴 Hard | ⭐ Core | `#monotonic-queue` `#deque` `#sliding-window` |
| 107 | [Median of Two Sorted Arrays](https://leetcode.com/problems/median-of-two-sorted-arrays/) | 4 | 🔴 Hard | 💡 Advanced | `#binary-search` `#partition-cut` `#O(log(min(m,n)))` |
| 108 | [Largest Rectangle in Histogram](https://leetcode.com/problems/largest-rectangle-in-histogram/) | 84 | 🔴 Hard | ⭐ Core | `#monotonic-stack` `#left-right-limits` `#area-maximization` |
| 109 | [Trapping Rain Water](https://leetcode.com/problems/trapping-rain-water/) | 42 | 🔴 Hard | ⭐ Core | `#two-pointers` `#prefix-suffix-max` `#boundary-invariant` |
| 110 | [Word Ladder](https://leetcode.com/problems/word-ladder/) | 127 | 🔴 Hard | 🔥 High | `#bfs` `#bidirectional-bfs` `#implicit-graph` `#shortest-path` |
| 111 | [Swim in Rising Water](https://leetcode.com/problems/swim-in-rising-water/) | 778 | 🔴 Hard | 💡 Advanced | `#dijkstras-algorithm` `#binary-search-on-answer` `#union-find` |
| 112 | [Longest Valid Parentheses](https://leetcode.com/problems/longest-valid-parentheses/) | 32 | 🔴 Hard | 💡 Advanced | `#monotonic-stack` `#1d-dp` `#boundary-two-pointers` |
| 113 | [Regular Expression Matching](https://leetcode.com/problems/regular-expression-matching/) | 10 | 🔴 Hard | 💡 Advanced | `#2d-dp` `#memoization` `#regex-state-machine` |
| 114 | [Burst Balloons](https://leetcode.com/problems/burst-balloons/) | 312 | 🔴 Hard | 💡 Advanced | `#interval-dp` `#divide-and-conquer` `#subproblem-boundary` |
| 115 | [Serialize and Deserialize Binary Tree](https://leetcode.com/problems/serialize-and-deserialize-binary-tree/) | 297 | 🔴 Hard | 🔥 High | `#binary-tree` `#preorder-dfs` `#bfs-level-order` `#system-design` |

---

## 📦 Phase 21 — System Design Data Structures

**Focus:** Custom Cache Eviction Policies (LRU / LFU), O(1) Randomized Collections, Stream Rate Limiting & Memory Leak Prevention, Lazy-Evaluating Hierarchical Iterators, Search Engine Inverted Indexing, and High-Throughput Circular Ring Buffers.

| # | Problem | LC# | Difficulty | Priority | Pattern Tags |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 116 | [LRU Cache](https://leetcode.com/problems/lru-cache/) | 146 | 🟡 Medium | ⭐ Core | `#hash-map` `#doubly-linked-list` `#design` `#o(1)-operations` `#lru-eviction` |
| 117 | [Insert Delete GetRandom O(1)](https://leetcode.com/problems/insert-delete-getrandom-o1/) | 380 | 🟡 Medium | ⭐ Core | `#hash-map` `#dynamic-array` `#design` `#swap-and-pop` `#randomized-algorithms` |
| 118 | [LFU Cache](https://leetcode.com/problems/lfu-cache/) | 460 | 🔴 Hard | 💡 Advanced | `#hash-map` `#doubly-linked-list` `#design` `#frequency-buckets` `#lfu-eviction` |
| 119 | [Logger Rate Limiter](https://leetcode.com/problems/logger-rate-limiter/) | 359 | 🟢 Easy | ⭐ Core | `#hash-map` `#sliding-window` `#design` `#rate-limiter` `#memory-leak-prevention` |
| 120 | [Flatten Nested List Iterator](https://leetcode.com/problems/flatten-nested-list-iterator/) | 341 | 🟡 Medium | 🔥 High | `#stack` `#iterator` `#design` `#lazy-evaluation` `#depth-first-search` |
| 121 | [Shortest Word Distance II](https://leetcode.com/problems/shortest-word-distance-ii/) | 244 | 🟡 Medium | 🔥 High | `#hash-map` `#two-pointers` `#design` `#inverted-index` `#binary-search` |
| 122 | [Moving Average from Data Stream](https://leetcode.com/problems/moving-average-from-data-stream/) | 346 | 🟢 Easy | ⭐ Core | `#queue` `#circular-buffer` `#design` `#sliding-window` `#rolling-sum` |

---

## 📦 Phase 22 — Meta Signature Patterns

**Focus:** Columnar BFS Projections, String Parsing & Parentheses Balance, Monotonic Ocean Scanning, CDF Random Sampling, Sparse Vector Dot Products.

| # | Problem | LC# | Difficulty | Priority | Pattern Tags |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 123 | [Binary Tree Vertical Order Traversal](https://leetcode.com/problems/binary-tree-vertical-order-traversal/) | 314 | 🟡 Medium | ⭐ Core | `#bfs` `#binary-tree` `#hash-table` `#column-indexing` `#level-order` |
| 124 | [Minimum Remove to Make Valid Parentheses](https://leetcode.com/problems/minimum-remove-to-make-valid-parentheses/) | 1249 | 🟡 Medium | ⭐ Core | `#string` `#stack` `#two-pass` `#greedy-balance` `#in-place` |
| 125 | [Valid Word Abbreviation](https://leetcode.com/problems/valid-word-abbreviation/) | 408 | 🟢 Easy | ⭐ Core | `#two-pointers` `#string` `#parsing` `#leading-zero-guard` `#overflow-prevention` |
| 126 | [Valid Palindrome II](https://leetcode.com/problems/valid-palindrome-ii/) | 680 | 🟢 Easy | ⭐ Core | `#two-pointers` `#greedy` `#palindrome` `#one-mismatch-branch` |
| 127 | [Buildings With an Ocean View](https://leetcode.com/problems/buildings-with-an-ocean-view/) | 1762 | 🟡 Medium | ⭐ Core | `#monotonic-stack` `#right-to-left-scan` `#running-max` `#greedy` |
| 128 | [Random Pick with Weight](https://leetcode.com/problems/random-pick-with-weight/) | 528 | 🟡 Medium | ⭐ Core | `#binary-search` `#prefix-sum` `#probability` `#cumulative-density-function` `#random-sampling` |
| 129 | [Dot Product of Two Sparse Vectors](https://leetcode.com/problems/dot-product-of-two-sparse-vectors/) | 1570 | 🟡 Medium | ⭐ Core | `#sparse-representation` `#two-pointers` `#hash-table` `#binary-search` `#system-design` |
| 130 | [Lowest Common Ancestor of a Binary Tree III](https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-tree-iii/) | 1650 | 🟡 Medium | ⭐ Core | `#two-pointers` `#linked-list-cycle` `#tree` `#parent-pointer` `#lowest-common-ancestor` |
| 131 | [Nested List Weight Sum](https://leetcode.com/problems/nested-list-weight-sum/) | 339 | 🟡 Medium | ⭐ Core | `#bfs` `#dfs` `#recursion` `#level-order` `#nested-structure` |
| 132 | [Merge Sorted Array](https://leetcode.com/problems/merge-sorted-array/) | 88 | 🟢 Easy | ⭐ Core | `#two-pointers` `#reverse-in-place` `#array-mutation` `#three-pointers` |

---

## 📦 Phase 23 — Amazon, Google & Uber Signatures

**Focus:** Multi-Source BFS Waves, Feasibility Binary Search on Answers, Stack Parsing State Machines, Dual-Graph BFS, Contribution Technique.

| # | Problem | LC# | Difficulty | Priority | Pattern Tags |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 133 | [Rotting Oranges](https://leetcode.com/problems/rotting-oranges/) | 994 | 🟡 Medium | ⭐ Core | `#multi-source-bfs` `#matrix-traversal` `#breadth-first-search` `#shortest-path` |
| 134 | [Split Array Largest Sum](https://leetcode.com/problems/split-array-largest-sum/) | 410 | 🔴 Hard | ⭐ Core | `#binary-search-on-answer` `#greedy-feasibility` `#monotonic-predicate` `#divide-and-conquer` |
| 135 | [Decode String](https://leetcode.com/problems/decode-string/) | 394 | 🟡 Medium | ⭐ Core | `#stack` `#string-parsing` `#recursion` `#state-machine` |
| 136 | [Bus Routes](https://leetcode.com/problems/bus-routes/) | 815 | 🔴 Hard | ⭐ Core | `#breadth-first-search` `#dual-graph` `#hyper-graph` `#shortest-path-unweighted` |
| 137 | [Step-By-Step Directions From a Binary Tree Node to Another](https://leetcode.com/problems/step-by-step-directions-from-a-binary-tree-node-to-another/) | 2096 | 🟡 Medium | ⭐ Core | `#binary-tree` `#lowest-common-ancestor` `#depth-first-search` `#path-compression` |
| 138 | [Sum of Subarray Ranges](https://leetcode.com/problems/sum-of-subarray-ranges/) | 2104 | 🟡 Medium | ⭐ Core | `#monotonic-stack` `#contribution-technique` `#subarray-calculus` `#linear-sweep` |
| 139 | [Search Suggestions System](https://leetcode.com/problems/search-suggestions-system/) | 1268 | 🟡 Medium | ⭐ Core | `#trie` `#binary-search` `#two-pointers` `#lexicographical-sort` |
| 140 | [Analyze User Website Visit Pattern](https://leetcode.com/problems/analyze-user-website-visit-pattern/) | 1152 | 🟡 Medium | ⭐ Core | `#hash-table` `#sorting` `#combinations` `#tuple-aggregation` `#tie-breaker` |
| 141 | [Copy List with Random Pointer](https://leetcode.com/problems/copy-list-with-random-pointer/) | 138 | 🟡 Medium | ⭐ Core | `#linked-list` `#hash-table` `#interweaving-nodes` `#pointer-manipulation` |

---

## 📦 Phase 24 — Matrix, Strings, Parsing & In-Place Signatures

**Focus:** Boundary Shrinking 2D Spirals, In-Place Matrix Transformations, In-Place String Tokenization, Calculator Operator Stacks, Bottom-Up Subtree Gains.

| # | Problem | LC# | Difficulty | Priority | Pattern Tags |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 142 | [Spiral Matrix](https://leetcode.com/problems/spiral-matrix/) | 54 | 🟡 Medium | ⭐ Core | `#matrix` `#boundary-shrink` `#state-machine` `#simulation` |
| 143 | [Rotate Image](https://leetcode.com/problems/rotate-image/) | 48 | 🟡 Medium | ⭐ Core | `#matrix` `#in-place` `#transpose-reflect` `#linear-algebra` |
| 144 | [Set Matrix Zeroes](https://leetcode.com/problems/set-matrix-zeroes/) | 73 | 🟡 Medium | ⭐ Core | `#matrix` `#in-place` `#state-encoding` `#bitmasking` |
| 145 | [Reverse Words in a String](https://leetcode.com/problems/reverse-words-in-a-string/) | 151 | 🟡 Medium | ⭐ Core | `#string` `#two-pointers` `#in-place` `#parsing` |
| 146 | [Compare Version Numbers](https://leetcode.com/problems/compare-version-numbers/) | 165 | 🟡 Medium | 🔥 High | `#string` `#two-pointers` `#parsing` `#simulation` |
| 147 | [Flatten Binary Tree to Linked List](https://leetcode.com/problems/flatten-binary-tree-to-linked-list/) | 114 | 🟡 Medium | ⭐ Core | `#binary-tree` `#linked-list` `#morris-traversal` `#in-place` `#dfs` |
| 148 | [Best Time to Buy and Sell Stock](https://leetcode.com/problems/best-time-to-buy-and-sell-stock/) | 121 | 🟢 Easy | ⭐ Core | `#array` `#dynamic-programming` `#prefix-min` `#one-pass` |
| 149 | [Add Two Numbers II](https://leetcode.com/problems/add-two-numbers-ii/) | 445 | 🟡 Medium | 🔥 High | `#linked-list` `#stack` `#math` `#recursion` |
| 150 | [Simplify Path](https://leetcode.com/problems/simplify-path/) | 71 | 🟡 Medium | ⭐ Core | `#string` `#stack` `#simulation` `#unix-filesystem` |
| 151 | [Text Justification](https://leetcode.com/problems/text-justification/) | 68 | 🔴 Hard | ⭐ Core | `#string` `#greedy` `#simulation` `#two-pointers` |
| 152 | [Basic Calculator II](https://leetcode.com/problems/basic-calculator-ii/) | 227 | 🟡 Medium | ⭐ Core | `#string` `#stack` `#math` `#parsing` `#operator-precedence` |
| 153 | [Binary Tree Maximum Path Sum](https://leetcode.com/problems/binary-tree-maximum-path-sum/) | 124 | 🔴 Hard | 👑 Lead Anchor | `#tree` `#dfs` `#post-order` `#bottom-up-dp` `#divide-and-conquer` |

---

## 📦 Phase 25 — Scale, Design and Advanced Signatures

**Focus:** Circular Bucket Hit Counters, Timestamped Binary Search Maps, Graph Cycle Coloring & Arbitrage, Weighted Interval DP, Card Transit Aggregators.

| # | Problem | LC# | Difficulty | Priority | Pattern Tags |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 154 | [Binary Tree Right Side View](https://leetcode.com/problems/binary-tree-right-side-view/) | 199 | 🟡 Medium | ⭐ Core | `#binary-tree` `#bfs-level-order` `#dfs-reverse-preorder` `#view-projection` `#tree-traversal` |
| 155 | [Design Hit Counter](https://leetcode.com/problems/design-hit-counter/) | 362 | 🟡 Medium | ⭐ Core | `#system-design` `#circular-buffer` `#ring-buffer` `#queue` `#sliding-window` `#concurrency` |
| 156 | [Time Based Key-Value Store](https://leetcode.com/problems/time-based-key-value-store/) | 981 | 🟡 Medium | ⭐ Core | `#binary-search` `#hash-map` `#system-design` `#timestamp-indexing` `#floor-entry` |
| 157 | [Evaluate Division](https://leetcode.com/problems/evaluate-division/) | 399 | 🟡 Medium | ⭐ Core | `#graph` `#dfs-bfs` `#union-find` `#weighted-graph` `#path-multiplication` `#currency-arbitrage` |
| 158 | [Longest Increasing Path in a Matrix](https://leetcode.com/problems/longest-increasing-path-in-a-matrix/) | 329 | 🔴 Hard | ⭐ Core | `#graph` `#matrix-dfs` `#memoization` `#topological-sort` `#dag` `#dynamic-programming` |
| 159 | [Maximum Profit in Job Scheduling](https://leetcode.com/problems/maximum-profit-in-job-scheduling/) | 1235 | 🔴 Hard | ⭐ Core | `#dynamic-programming` `#binary-search` `#interval-scheduling` `#memoization` `#sorting` |
| 160 | [Next Permutation](https://leetcode.com/problems/next-permutation/) | 31 | 🟡 Medium | ⭐ Core | `#two-pointers` `#in-place` `#array` `#lexicographical-order` `#permutation-logic` |
| 161 | [Employee Free Time](https://leetcode.com/problems/employee-free-time/) | 759 | 🔴 Hard | ⭐ Core | `#intervals` `#heap-priority-queue` `#line-sweep` `#merge-intervals` |
| 162 | [Is Graph Bipartite?](https://leetcode.com/problems/is-graph-bipartite/) | 785 | 🟡 Medium | ⭐ Core | `#graph` `#bfs` `#dfs` `#graph-coloring` `#odd-length-cycle` |
| 163 | [Count All Valid Pickup and Delivery Options](https://leetcode.com/problems/count-all-valid-pickup-and-delivery-options/) | 1359 | 🔴 Hard | ⚪ Reinforcement | `#math` `#combinatorics` `#dynamic-programming` `#modulo-arithmetic` |
| 164 | [Design Underground System](https://leetcode.com/problems/design-underground-system/) | 1396 | 🟡 Medium | ⭐ Core | `#design` `#hash-map` `#statistics` `#running-average` `#system-design` |

---

## 📊 Pattern Coverage Matrix

The objective is not to memorize 164 individual solutions. The objective is to master the fundamental algorithmic patterns that power them:

| Algorithmic Pattern | Representative Anchor Problems |
| :--- | :--- |
| **Hashing & Frequency** | [Two Sum](https://leetcode.com/problems/two-sum/), [Group Anagrams](https://leetcode.com/problems/group-anagrams/), [Longest Consecutive Sequence](https://leetcode.com/problems/longest-consecutive-sequence/) |
| **Two Pointers** | [Container With Most Water](https://leetcode.com/problems/container-with-most-water/), [3Sum](https://leetcode.com/problems/3sum/), [4Sum](https://leetcode.com/problems/4sum/), [Trapping Rain Water](https://leetcode.com/problems/trapping-rain-water/) |
| **Sliding Window** | [Longest Substring Without Repeating Characters](https://leetcode.com/problems/longest-substring-without-repeating-characters/), [Longest Repeating Character Replacement](https://leetcode.com/problems/longest-repeating-character-replacement/), [Minimum Window Substring](https://leetcode.com/problems/minimum-window-substring/) |
| **Prefix Sum & Running Invariants** | [Find Pivot Index](https://leetcode.com/problems/find-pivot-index/), [Subarray Sum Equals K](https://leetcode.com/problems/subarray-sum-equals-k/) |
| **Fast & Slow Pointers** | [Linked List Cycle](https://leetcode.com/problems/linked-list-cycle/), [Remove Nth Node From End](https://leetcode.com/problems/remove-nth-node-from-end-of-list/), [Reorder List](https://leetcode.com/problems/reorder-list/) |
| **Monotonic Stack** | [Daily Temperatures](https://leetcode.com/problems/daily-temperatures/), [Largest Rectangle in Histogram](https://leetcode.com/problems/largest-rectangle-in-histogram/) |
| **Monotonic Queue (Deque)** | [Sliding Window Maximum](https://leetcode.com/problems/sliding-window-maximum/) |
| **Binary Search (Index Space)** | [Binary Search](https://leetcode.com/problems/binary-search/), [Search in Rotated Sorted Array](https://leetcode.com/problems/search-in-rotated-sorted-array/) |
| **Binary Search on Answer Space** | [Koko Eating Bananas](https://leetcode.com/problems/koko-eating-bananas/) |
| **Tree DFS (Post-order / In-order)** | [Maximum Depth](https://leetcode.com/problems/maximum-depth-of-binary-tree/), [Diameter of Binary Tree](https://leetcode.com/problems/diameter-of-binary-tree/), [Lowest Common Ancestor](https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-tree/), [Validate BST](https://leetcode.com/problems/validate-binary-search-tree/) |
| **Tree BFS (Level Order)** | [Binary Tree Level Order Traversal](https://leetcode.com/problems/binary-tree-level-order-traversal/) |
| **Heap / Top K** | [Kth Largest Element](https://leetcode.com/problems/kth-largest-element-in-an-array/), [Top K Frequent Elements](https://leetcode.com/problems/top-k-frequent-elements/), [K Closest Points to Origin](https://leetcode.com/problems/k-closest-points-to-origin/) |
| **Two Heaps (Streaming)** | [Find Median from Data Stream](https://leetcode.com/problems/find-median-from-data-stream/) |
| **Intervals & Sweeping** | [Merge Intervals](https://leetcode.com/problems/merge-intervals/), [Insert Interval](https://leetcode.com/problems/insert-interval/), [Meeting Rooms II](https://leetcode.com/problems/meeting-rooms-ii/) |
| **Graph DFS / BFS / Components** | [Number of Islands](https://leetcode.com/problems/number-of-islands/), [Clone Graph](https://leetcode.com/problems/clone-graph/), [Connected Components](https://leetcode.com/problems/number-of-connected-components-in-an-undirected-graph/) |
| **Topological Sort** | [Course Schedule](https://leetcode.com/problems/course-schedule/), [Course Schedule II](https://leetcode.com/problems/course-schedule-ii/) |
| **Disjoint Set Union (Union-Find)** | [Redundant Connection](https://leetcode.com/problems/redundant-connection/), [Number of Provinces](https://leetcode.com/problems/number-of-provinces/) |
| **Shortest Path (Dijkstra / Bellman-Ford)**| [Network Delay Time](https://leetcode.com/problems/network-delay-time/), [Cheapest Flights Within K Stops](https://leetcode.com/problems/cheapest-flights-within-k-stops/) |
| **Minimum Spanning Tree (MST)** | [Min Cost to Connect All Points](https://leetcode.com/problems/min-cost-to-connect-all-points/) |
| **Greedy & Invariants** | [Jump Game](https://leetcode.com/problems/jump-game/), [Gas Station](https://leetcode.com/problems/gas-station/), [Non-overlapping Intervals](https://leetcode.com/problems/non-overlapping-intervals/) |
| **1D Dynamic Programming** | [House Robber](https://leetcode.com/problems/house-robber/), [Coin Change](https://leetcode.com/problems/coin-change/), [Word Break](https://leetcode.com/problems/word-break/) |
| **2D Dynamic Programming** | [Longest Common Subsequence](https://leetcode.com/problems/longest-common-subsequence/), [Edit Distance](https://leetcode.com/problems/edit-distance/) |
| **Knapsack Patterns** | [Partition Equal Subset Sum](https://leetcode.com/problems/partition-equal-subset-sum/), [Coin Change](https://leetcode.com/problems/coin-change/) |
| **State Machine DP** | [Best Time to Buy and Sell Stock with Cooldown](https://leetcode.com/problems/best-time-to-buy-and-sell-stock-with-cooldown/) |
| **Interval DP** | [Burst Balloons](https://leetcode.com/problems/burst-balloons/) |
| **Backtracking** | [Subsets](https://leetcode.com/problems/subsets/), [Permutations](https://leetcode.com/problems/permutations/), [Combination Sum](https://leetcode.com/problems/combination-sum/), [Word Search](https://leetcode.com/problems/word-search/) |
| **Trie (Prefix Trees)** | [Implement Trie](https://leetcode.com/problems/implement-trie-prefix-tree/), [Word Search II](https://leetcode.com/problems/word-search-ii/) |

---

## 🗺️ Recommended Learning Order

Do not simply solve sequentially #1 -> #164. Follow this two-stage dependency-driven progression to see how foundational patterns feed into composite interview problems.

### Stage 1: Linear & Hierarchical Foundations -> Graphs

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef core fill:#e1f5fe,stroke:#0288d1,stroke-width:2px,color:#01579b
    classDef mid fill:#fff8e1,stroke:#f57f17,stroke-width:2px,color:#e65100
    classDef hub fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20

    A["📦 Arrays & Hashing"]:::core --> TP["👉 Two Pointers"]:::mid
    TP --> SW["🔍 Sliding Window"]:::mid
    SW --> PS["📊 Prefix Sum"]:::mid

    L["🔗 Linked Lists"]:::core --> FS["🐢 Fast & Slow<br/>Pointers"]:::mid
    FS --> ST["📚 Stack &<br/>Monotonic Stack"]:::mid

    T["🌲 Trees & BST<br/>(DFS / BFS)"]:::core --> HP["⚖️ Heaps &<br/>Priority Queues"]:::mid
    HP --> IV["📅 Intervals &<br/>Scheduling"]:::mid

    PS --> G["🌐 Graphs &<br/>Composite Problems"]:::hub
    ST --> G
    IV --> G
```

### Stage 2: Graphs -> Dynamic Programming, Backtracking & Trie

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef hub fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
    classDef graph fill:#ede7f6,stroke:#5e35b1,stroke-width:2px,color:#311b92
    classDef dp fill:#ffebee,stroke:#c62828,stroke-width:2px,color:#b71c1c
    classDef adv fill:#fff3e0,stroke:#ef6c00,stroke-width:2px,color:#e65100

    G["🌐 Graphs"]:::hub --> BFS["🌊 BFS & Topo Sort<br/>(DAG)"]:::graph
    G --> DFS["🎯 DFS & Dijkstra<br/>(Shortest Path)"]:::graph
    G --> UF["🔗 Union-Find<br/>(MST)"]:::graph

    BFS --> DP["⚡ Dynamic<br/>Programming"]:::dp
    DFS --> DP
    UF --> DP

    DP --> DP1["📦 1D DP, Knapsack<br/>& State Machines"]:::dp
    DP --> DP2["📐 2D DP &<br/>Interval DP"]:::dp

    DP1 --> BT["🌿 Backtracking &<br/>Constraints"]:::adv
    DP2 --> BT
    BT --> TR["🔤 Trie &<br/>Prefix Synthesis"]:::adv
```

---

## ⚡ Hard-First Learning Strategy

For each major algorithmic pattern, master one difficult representative problem first. Deriving its boundary conditions and loop invariants makes all derivative medium and easy questions trivial to recognize.

### 1. Two Pointers Pipeline

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    A["Trapping Rain<br/>Water 🔴<br/>(LC 42)"] -->|Master Two-Pointer Boundary Invariant| B["Container With<br/>Most Water<br/>🟡 (LC 11)"]
    B -->|Eliminate Entire Hyperplanes| C["3Sum 🟡 (LC 15)"]
    C -->|Generalize to K-Sum| D["4Sum 🟡 (LC 18)"]
    D -->|Simplify to Sorted Pairs| E["Two Sum II<br/>🟡 (LC 167)"]
```

- **Step 1:** [Trapping Rain Water](https://leetcode.com/problems/trapping-rain-water/) 🔴 — Start here to see how `leftMax` and `rightMax` determine trapped water without scanning the interior array.
- **Step 2:** [Container With Most Water](https://leetcode.com/problems/container-with-most-water/) 🟡 — Practice proving why moving the shorter boundary is the only move that can ever increase the area.
- **Step 3:** [3Sum](https://leetcode.com/problems/3sum/) 🟡 — Fix one anchor element, run a two-pointer scan on the remainder, and skip duplicate triplets cleanly.
- **Step 4:** [4Sum](https://leetcode.com/problems/4sum/) 🟡 — Generalize the same sorted core into a recursive K-Sum pattern with early pruning.
- **Step 5:** [Two Sum II](https://leetcode.com/problems/two-sum-ii-input-array-is-sorted/) 🟡 — Use this classic baseline to verify your speed and muscle memory.

---

### 2. Sliding Window Pipeline

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    A["Minimum Window<br/>Substring<br/>🔴 (LC 76)"] -->|Variable Window and Match Counter| B["Longest Repeating<br/>Character<br/>Replacement<br/>🟡<br/>(LC 424)"]
    B -->|Window Invariant: len - maxFreq &le; k| C["Longest Substring<br/>Without<br/>Repeating 🟡<br/>(LC 3)"]
    C -->|Last-seen Index Map Optimization| D["Fixed-size Window:<br/>Permutation in<br/>String 🟡<br/>(LC 567)"]
```

- **Step 1:** [Minimum Window Substring](https://leetcode.com/problems/minimum-window-substring/) 🔴 — Master tracking target coverage with a scalar `formedMatches` counter so validity checks stay `O(1)`.
- **Step 2:** [Longest Repeating Character Replacement](https://leetcode.com/problems/longest-repeating-character-replacement/) 🟡 — Practice holding the window rule `(windowLength - maxFrequency) <= k` while expanding right.
- **Step 3:** [Longest Substring Without Repeating Characters](https://leetcode.com/problems/longest-substring-without-repeating-characters/) 🟡 — Use a last-seen index map so the left pointer jumps straight past duplicates in one step.
- **Step 4:** Fixed-size window problems ([Permutation in String](https://leetcode.com/problems/permutation-in-string/) 🟡) — Slide a constant-width frame while adding the incoming character and dropping the outgoing character.

---

### 3. Monotonic Stack Pipeline

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    A["Largest Rectangle<br/>in<br/>Histogram 🔴<br/>(LC 84)"] -->|Left and Right Limits via Monotonic Stack| B["Daily<br/>Temperatures<br/>🟡<br/>(LC 739)"]
    B -->|Single-side Next Greater Element| C["Nearest Smaller /<br/>Greater<br/>Core Problems<br/>🟢"]
```

- **Step 1:** [Largest Rectangle in Histogram](https://leetcode.com/problems/largest-rectangle-in-histogram/) 🔴 — Use a strictly increasing stack so popping any bar immediately reveals both its left and right width limits.
- **Step 2:** [Daily Temperatures](https://leetcode.com/problems/daily-temperatures/) 🟡 — Simplify the same mechanic to a one-directional Next Greater Element query.
- **Step 3:** General nearest-element queries — Apply the exact same push/pop template to spans, prices, and subarray contribution problems.

---

### 4. Dynamic Programming Pipeline

Do not begin with dozens of trivial DP problems. Build state-space discipline incrementally:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    HR["House Robber<br/>(1D<br/>Include/Exclude)"] --> CC["Coin Change<br/>(Unbounded<br/>Knapsack)"]
    CC --> PSS["Partition Subset<br/>Sum<br/>(0-1 Knapsack)"]
    PSS --> LIS["LIS<br/>(Patience Sort /<br/>DP)"]
    LIS --> LCS["LCS<br/>(2D String Match)"]
    LCS --> ED["Edit Distance<br/>(3-Way State<br/>Transition)"]
    ED --> SM["Stock with<br/>Cooldown<br/>(Finite State<br/>Machine)"]
```

1. [House Robber](https://leetcode.com/problems/house-robber/) — Builds your intuition for a 1D include-or-exclude recurrence that compresses to two variables.
2. [Coin Change](https://leetcode.com/problems/coin-change/) — Introduces unbounded knapsack transitions where each item can be reused freely.
3. [Partition Equal Subset Sum](https://leetcode.com/problems/partition-equal-subset-sum/) — Teaches 0-1 knapsack, where each element can be chosen at most once.
4. [Longest Increasing Subsequence](https://leetcode.com/problems/longest-increasing-subsequence/) — Bridges the gap from an `O(N^2)` table to `O(N log N)` patience sorting with binary search.
5. [Longest Common Subsequence](https://leetcode.com/problems/longest-common-subsequence/) — Trains your eye on 2D prefix-alignment grids for two strings.
6. [Edit Distance](https://leetcode.com/problems/edit-distance/) — Extends 2D string DP to a three-way choice between Insert, Delete, and Replace.
7. [Best Time to Buy and Sell Stock with Cooldown](https://leetcode.com/problems/best-time-to-buy-and-sell-stock-with-cooldown/) — Shows how explicit finite states (`Held`, `Sold`, `Reset`) turn messy rules into clean transitions.

---

## 🛠️ Problem-Solving Protocol (Senior / Lead Execution)

In senior engineering interviews, code is only ~40% of the evaluation. Communication, rigorous derivation, and edge-case defensibility carry the remaining 60%.

### Step 1 — Understand & Clarify
Explicitly state and confirm:
- **Input Types & Sizes:** What is N? Can N = 0? Can numbers be negative?
- **Output Expectations:** In-place mutation vs returning new allocated structures?
- **Constraints:** Are values bounded within 32-bit integers? Does memory fit in RAM?
- **Edge Cases:** Empty collection, 1 element, duplicates, all elements identical, already sorted, reverse sorted.

### Step 2 — Formulate Naive Baseline (Brute Force)
Before jumping to an optimal algorithm, establish the baseline:
- *"The naive approach is to generate all pairs/subarrays in O(N^2) / O(2^N) time."*
- State its exact time and space complexity.

### Step 3 — Identify the Bottleneck
Analyze the repeated or wasted computation:
- What redundant operations are occurring?
- Can I cache intermediate states (`Dictionary`, memoization)?
- Can I maintain a rolling state incrementally (Sliding Window, Prefix Sum)?
- Can I eliminate a branch of decisions by sorting or moving boundaries (Two Pointers, Binary Search)?

### Step 4 — Select Pattern & State Invariant
Name the algorithmic technique and its invariant:
- *"I will use opposing two pointers. The invariant is that the container width strictly decreases while we only discard heights strictly less than the opposing boundary."*

### Step 5 — Prove Correctness Before Coding
Do not just state *"this works"*. Explain:
- **Loop Invariant:** What remains true at the start of every iteration?
- **Safety:** Why does discarding this candidate never lose an optimal solution?
- **Termination:** Why is progress guaranteed and infinite loops prevented?

### Step 6 — Explicit Complexity Analysis
Always state both time and memory dimensions explicitly:
```text
Time Complexity:      O(N log N) — dominated by sorting
Auxiliary Space:      O(1)       — pointers modified in-place
Output Space:         O(K)       — memory allocated for the returned result
```

> [!IMPORTANT]
> Always distinguish **Auxiliary Space** (memory used internally by the algorithm) from **Output Space** (memory required to store the answer). Senior interviewers scrutinize this distinction.

### Step 7 — Production-Quality Implementation (C# / .NET)
Write clean, idiomatic code:
- Meaningful variable names (`left`, `right`, `maxWater`, `prefixSum`).
- Guard clauses at the top for trivial edge cases (`if (nums == null || nums.Length == 0) return 0;`).
- Avoid unnecessary garbage collection allocations (`Span<T>`, arrays over LINQ in critical inner loops).
- Defend against arithmetic overflow: use `mid = left + (right - left) / 2` instead of `(left + right) / 2`.
- Focus code comments on invariants rather than reiterating obvious syntax.

### Step 8 — Systematic Dry Run & Testing
Walk through your code line-by-line with a concrete test case before declaring completion:
1. **Standard Case:** Normal array with mixed elements.
2. **Boundary Cases:** `nums.Length == 0`, `nums.Length == 1`.
3. **Extreme Cases:** Duplicate values, all identical values, negative values, integer limits (`int.MinValue`, `int.MaxValue`).

---

## 🎯 Mastery Levels

For each Core problem, track your progress against these 5 maturity levels:

- **Level 1 — Understand:** Can explain how the algorithm works and explain the editorial solution.
- **Level 2 — Implement:** Can write bug-free, clean code without looking at references.
- **Level 3 — Recognize:** Can identify the pattern immediately when disguised under real-world domain phrasing.
- **Level 4 — Derive:** Can derive the algorithm and its invariant from first principles even if forgotten.
- **Level 5 — Senior Interview Ready:** Can articulate:
  `Problem -> Brute Force -> Bottleneck -> Optimization -> Visual Proof -> Complexity -> Idiomatic Code -> Edge Cases`

> [!IMPORTANT]
> A Senior/Lead candidate should target **Level 4–5** across all **50 Core Problems**.

---

## 🏆 Senior / Lead Must-Master Set (Top 50)

If interview preparation time is limited, prioritize this definitive set of 50 problems. Every problem includes the core invariant and the architectural insight expected in a senior evaluation.

### Arrays & Hashing

#### 1. [Two Sum](https://leetcode.com/problems/two-sum/) (LC #1)
- **Difficulty:** 🟢 Easy | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Trade O(N) auxiliary space for O(1) complement lookup. A one-pass hash map simultaneously probes history while registering current elements, avoiding self-pairing.
- **Tags:** `#hash-map` `#complement-lookup` `#array` `#one-pass`

#### 2. [Group Anagrams](https://leetcode.com/problems/group-anagrams/) (LC #49)
- **Difficulty:** 🟡 Medium | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Grouping requires an equivalence relation. Project each element into an immutable canonical key (either sorted string O(K log K) or a 26-character frequency count tuple O(K)) as the dictionary hash key.
- **Tags:** `#hash-map` `#canonical-representation` `#frequency-map` `#string`

#### 3. [Longest Consecutive Sequence](https://leetcode.com/problems/longest-consecutive-sequence/) (LC #128)
- **Difficulty:** 🟡 Medium | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Achieve O(N) without sorting by initiating a streak scan only from sequence heads: element x is a sequence start if and only if (x - 1) not in HashSet. Every number is visited at most twice.
- **Tags:** `#hash-set` `#sequence-building` `#O(n)` `#array`

#### 4. [Product of Array Except Self](https://leetcode.com/problems/product-of-array-except-self/) (LC #238)
- **Difficulty:** 🟡 Medium | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Deconstruct product without division into prefix product and suffix product. Maintain O(1) auxiliary space by storing prefixes in the output array and accumulating suffixes in a rolling scalar.
- **Tags:** `#prefix-suffix-product` `#array` `#space-optimization`

---

### Two Pointers & K-Sum

#### 5. [Container With Most Water](https://leetcode.com/problems/container-with-most-water/) (LC #11)
- **Difficulty:** 🟡 Medium | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** The area is constrained by min(h[L], h[R]) * (R - L). Moving the taller boundary cannot increase area (width decreases, height is still bounded by shorter). Thus, greedily advancing the shorter pointer is strictly safe.
- **Tags:** `#two-pointers` `#greedy-elimination` `#boundary-shrink`

#### 6. [3Sum](https://leetcode.com/problems/3sum/) (LC #15)
- **Difficulty:** 🟡 Medium | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Sort array in O(N log N). Fix element i, then execute opposing two-pointers on nums[i+1 ... N-1]. Critical senior aspect: eliminating duplicate triplets without an auxiliary `HashSet` by skipping adjacent identical numbers at both outer and inner loops.
- **Tags:** `#two-pointers` `#sorting` `#k-sum` `#deduplication`

#### 7. [Trapping Rain Water](https://leetcode.com/problems/trapping-rain-water/) (LC #42)
- **Difficulty:** 🔴 Hard | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Water trapped at index i is max(0, min(leftMax, rightMax) - h[i]). With two pointers, if h[L] < h[R], water at L depends strictly on leftMax, because we know rightMax >= h[R] > h[L]. This reduces space from O(N) to O(1).
- **Tags:** `#two-pointers` `#prefix-suffix-max` `#boundary-invariant` `#O(1)-space`

---

### Sliding Window

#### 8. [Longest Substring Without Repeating Characters](https://leetcode.com/problems/longest-substring-without-repeating-characters/) (LC #3)
- **Difficulty:** 🟡 Medium | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Expand right boundary R to discover new characters. When encountering a duplicate previously seen at index j, immediately jump left pointer L = max(L, j + 1) via a last-seen index map, preventing redundant O(N) inner shrinks.
- **Tags:** `#sliding-window` `#variable-size` `#last-seen-map` `#string`

#### 9. [Minimum Window Substring](https://leetcode.com/problems/minimum-window-substring/) (LC #76)
- **Difficulty:** 🔴 Hard | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Two-pointer window tracking character frequencies. Use a scalar `formedMatches` counter to verify validity in O(1) time rather than comparing hash maps of size 128 on every single step. Contract L until validity is lost.
- **Tags:** `#sliding-window` `#variable-size` `#frequency-map` `#match-counter`

---

### Prefix Sum

#### 10. [Subarray Sum Equals K](https://leetcode.com/problems/subarray-sum-equals-k/) (LC #560)
- **Difficulty:** 🟡 Medium | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Sum(i, j) = prefix[j] - prefix[i-1] = k <=> prefix[i-1] = prefix[j] - k. Store frequency of prefix sums in a `Dictionary<int, int>` initialized with `{0: 1}` (empty prefix) to find target subarrays in O(N) time. Negative numbers preclude sliding window.
- **Tags:** `#prefix-sum` `#hash-map` `#complement-lookup` `#subarray`

---

### Linked Lists

#### 11. [Reverse Linked List](https://leetcode.com/problems/reverse-linked-list/) (LC #206)
- **Difficulty:** 🟢 Easy | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Loop invariant: `prev` points to reversed head, `curr` points to unreversed head. Cache `next = curr.next`, point `curr.next = prev`, shift `prev = curr` and `curr = next`. Demonstrate both iterative (O(1) space) and recursive versions.
- **Tags:** `#linked-list` `#pointer-reversal` `#in-place`

#### 12. [Linked List Cycle](https://leetcode.com/problems/linked-list-cycle/) (LC #141)
- **Difficulty:** 🟢 Easy | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Floyd's Tortoise and Hare algorithm. Fast pointer advances by 2, slow by 1. If a cycle exists, relative distance closes by 1 node per iteration, guaranteeing convergence in at most cycle length C steps without modifying node structures.
- **Tags:** `#linked-list` `#fast-slow-pointers` `#floyd-tortoise-hare`

#### 13. [Reorder List](https://leetcode.com/problems/reorder-list/) (LC #143)
- **Difficulty:** 🟡 Medium | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Tri-pattern composite problem: (1) Find middle via fast/slow pointers, (2) Reverse second half in-place, (3) Interleave merge two lists. Solves complex reordering in O(N) time and O(1) auxiliary space.
- **Tags:** `#linked-list` `#fast-slow-split` `#reversal` `#interleave-merge`

#### 14. [Merge K Sorted Lists](https://leetcode.com/problems/merge-k-sorted-lists/) (LC #23)
- **Difficulty:** 🔴 Hard | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** K-way merge. Maintain a Min-Heap of size K containing the heads of all remaining lists (O(N log K) time, O(K) space) OR apply divide-and-conquer pairwise list merging (O(N log K) time, O(1) auxiliary space).
- **Tags:** `#min-heap` `#divide-and-conquer` `#k-way-merge` `#linked-list`

---

### Stack & Monotonic Stack

#### 15. [Daily Temperatures](https://leetcode.com/problems/daily-temperatures/) (LC #739)
- **Difficulty:** 🟡 Medium | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Monotonic decreasing stack of indices. When encountering temperature T[i] > T[stack.Peek()], pop and resolve the waiting index's span i - poppedIndex. Guarantees O(N) amortized time as each index enters and leaves the stack at most once.
- **Tags:** `#monotonic-stack` `#next-greater-element` `#index-tracking`

#### 16. [Largest Rectangle in Histogram](https://leetcode.com/problems/largest-rectangle-in-histogram/) (LC #84)
- **Difficulty:** 🔴 Hard | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** For every bar of height H, maximum rectangle using H as minimum is bounded by nearest smaller bar on left and nearest smaller bar on right. A monotonic increasing stack resolves both boundaries concurrently in O(N) time.
- **Tags:** `#monotonic-stack` `#previous-next-smaller` `#boundary-expansion`

---

### Binary Search

#### 17. [Binary Search](https://leetcode.com/problems/binary-search/) (LC #704)
- **Difficulty:** 🟢 Easy | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Search range [L, R]. Calculate `mid = L + (R - L) / 2` to avoid integer overflow. Invariant: candidate value is guaranteed to exist inside [L, R] if present. Shrink strictly based on comparison.
- **Tags:** `#binary-search` `#search-template` `#overflow-prevention`

#### 18. [Search in Rotated Sorted Array](https://leetcode.com/problems/search-in-rotated-sorted-array/) (LC #33)
- **Difficulty:** 🟡 Medium | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** At least one half of a rotated sorted array around `mid` is always normally sorted. Check if `nums[L] <= nums[mid]` (left is sorted) or `nums[mid] <= nums[R]` (right is sorted). Test if target falls within the sorted half's boundaries to discard half the search space.
- **Tags:** `#binary-search` `#rotated-sorted-array` `#pivot-partition`

#### 19. [Koko Eating Bananas](https://leetcode.com/problems/koko-eating-bananas/) (LC #875)
- **Difficulty:** 🟡 Medium | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Binary Search on Monotonic Answer Space. If eating speed K is sufficient, any speed > K is also sufficient. Binary search speed in [1, max(piles)] with predicate function `CanEatAll(speed, H)` in O(N log(max P)) time.
- **Tags:** `#binary-search-on-answer` `#monotonic-feasibility` `#optimization`

---

### Binary Trees & BST

#### 20. [Maximum Depth of Binary Tree](https://leetcode.com/problems/maximum-depth-of-binary-tree/) (LC #104)
- **Difficulty:** 🟢 Easy | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Bottom-up tree recursion: Depth(node) = 1 + max(Depth(left), Depth(right)). Distinguish DFS call stack depth (O(H)) from iterative BFS level order queue space (O(W)).
- **Tags:** `#binary-tree` `#dfs-recursion` `#tree-depth`

#### 21. [Binary Tree Level Order Traversal](https://leetcode.com/problems/binary-tree-level-order-traversal/) (LC #102)
- **Difficulty:** 🟡 Medium | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Breadth-First Search using a `Queue<TreeNode>`. Snapshot queue size `int levelSize = queue.Count` at start of each outer loop to cleanly decouple nodes of the current level from newly enqueued children.
- **Tags:** `#binary-tree` `#bfs` `#queue-level-by-level`

#### 22. [Diameter of Binary Tree](https://leetcode.com/problems/diameter-of-binary-tree/) (LC #543)
- **Difficulty:** 🟢 Easy | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Tree DP pattern: Subtree returns its height 1 + max(L, R) to parent, but simultaneously computes longest path passing through itself L + R to update a global diameter maximum reference variable.
- **Tags:** `#binary-tree` `#dfs-postorder` `#bottom-up-height` `#tree-dp`

#### 23. [Validate Binary Search Tree](https://leetcode.com/problems/validate-binary-search-tree/) (LC #98)
- **Difficulty:** 🟡 Medium | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Local node checks (`node.val > node.left.val`) are insufficient. Every node must satisfy an inherited global range: low < node.val < high. Alternatively, verify that in-order traversal produces a strictly monotonically increasing sequence.
- **Tags:** `#bst` `#dfs-inorder` `#range-validity` `#bst-invariant`

#### 24. [Lowest Common Ancestor of a Binary Tree](https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-tree/) (LC #236)
- **Difficulty:** 🟡 Medium | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Post-order DFS. If current node matches P or Q, return self. If both left and right recursive calls return non-null, current node is the LCA. If only one returns non-null, propagate that result upwards.
- **Tags:** `#binary-tree` `#dfs-postorder` `#lca` `#sub-tree-search`

#### 25. [Kth Smallest Element in a BST](https://leetcode.com/problems/kth-smallest-element-in-a-bst/) (LC #230)
- **Difficulty:** 🟡 Medium | **Priority:** 🔥 High
- **Senior Takeaway & Invariant:** In-order traversal of a BST visits values in sorted order. Implement iteratively using an explicit stack to stop traversal immediately upon reaching the K-th element, achieving O(H + K) time without traversing the entire tree.
- **Tags:** `#bst` `#inorder-traversal` `#stack` `#early-stopping`

---

### Heap / Priority Queue

#### 26. [Kth Largest Element in an Array](https://leetcode.com/problems/kth-largest-element-in-an-array/) (LC #215)
- **Difficulty:** 🟡 Medium | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Contrast two senior architectures: Min-Heap of size K (O(N log K) time, O(K) space) vs Quickselect with randomized pivot selection (O(N) average time, O(1) space). Explain why Heap is preferred for streaming data.
- **Tags:** `#min-heap` `#quickselect` `#top-k` `#streaming-friendly`

#### 27. [Top K Frequent Elements](https://leetcode.com/problems/top-k-frequent-elements/) (LC #347)
- **Difficulty:** 🟡 Medium | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Hash map frequency count followed by selection: either Min-Heap of size K (O(N log K)) or Bucket Sort by frequency where frequencies index an array of lists (O(N) linear time).
- **Tags:** `#hash-map` `#min-heap` `#bucket-sort` `#top-k`

#### 28. [Find Median from Data Stream](https://leetcode.com/problems/find-median-from-data-stream/) (LC #295)
- **Difficulty:** 🔴 Hard | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Maintain dynamic median using two balanced heaps: Max-Heap for numbers <= median, Min-Heap for numbers >= median. Rebalance heaps so size difference is at most 1. Finding median is O(1), insertion is O(log N).
- **Tags:** `#two-heaps` `#min-max-heap-balance` `#streaming-median`

---

### Intervals

#### 29. [Merge Intervals](https://leetcode.com/problems/merge-intervals/) (LC #56)
- **Difficulty:** 🟡 Medium | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Sort intervals by `start` ascending. If `curr.start <= prev.end`, merge by updating `prev.end = max(prev.end, curr.end)`. Otherwise, `curr` begins a non-overlapping new interval. Guarantees O(N log N) time.
- **Tags:** `#intervals` `#sorting-by-start` `#overlap-merge`

#### 30. [Meeting Rooms II](https://leetcode.com/problems/meeting-rooms-ii/) (LC #253)
- **Difficulty:** 🟡 Medium | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Resource allocation/concurrency. Sort meetings by start time and push end times into a Min-Heap (earliest freeing room). If `curr.start >= heap.Peek()`, reuse the room (`heap.Dequeue()`); always enqueue `curr.end`. Final heap size is minimum rooms needed.
- **Tags:** `#intervals` `#min-heap` `#sweep-line` `#concurrency`

---

### Graphs

#### 31. [Number of Islands](https://leetcode.com/problems/number-of-islands/) (LC #200)
- **Difficulty:** 🟡 Medium | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Grid traversal for connected components. Iterate through cells; upon finding `'1'`, trigger DFS/BFS to sink all adjacent land cells to `'0'` (or mark in `visited[,]`), incrementing island count. Analyzed as O(M * N) time and space.
- **Tags:** `#graph` `#grid-dfs-bfs` `#connected-components`

#### 32. [Course Schedule](https://leetcode.com/problems/course-schedule/) (LC #207)
- **Difficulty:** 🟡 Medium | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Cycle detection in a Directed Graph. Solve via Kahn's Algorithm (BFS with indegrees; if total processed nodes < V, cycle exists) OR 3-state DFS coloring (`0 = unvisited`, `1 = visiting / on recursion stack`, `2 = visited / safe`).
- **Tags:** `#graph` `#topological-sort` `#kahns-algorithm` `#cycle-detection`

#### 33. [Network Delay Time](https://leetcode.com/problems/network-delay-time/) (LC #743)
- **Difficulty:** 🟡 Medium | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Single-Source Shortest Path on non-negative weighted graphs. Dijkstra's Algorithm using a Min-Heap / PriorityQueue. State distance table; relax edges greedily. Time complexity: O((V + E) log V).
- **Tags:** `#graph` `#dijkstras-algorithm` `#min-heap` `#shortest-path`

#### 34. [Redundant Connection](https://leetcode.com/problems/redundant-connection/) (LC #684)
- **Difficulty:** 🟡 Medium | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Dynamic connectivity and cycle detection in undirected graphs. Use Disjoint Set Union (Union-Find) with path compression and union by rank. If `Find(u) == Find(v)`, edge (u, v) completes a cycle and is redundant.
- **Tags:** `#union-find` `#cycle-detection` `#disjoint-set-union`

#### 35. [Min Cost to Connect All Points](https://leetcode.com/problems/min-cost-to-connect-all-points/) (LC #1584)
- **Difficulty:** 🟡 Medium | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Minimum Spanning Tree (MST) on complete coordinate graphs. Implement Kruskal's with Union-Find or Prim's with PriorityQueue. Teaches selection between dense graph optimizations (O(V^2) Prim's) vs sparse graph approaches.
- **Tags:** `#minimum-spanning-tree` `#prims-algorithm` `#kruskals-algorithm` `#union-find`

---

### Greedy

#### 36. [Jump Game](https://leetcode.com/problems/jump-game/) (LC #55)
- **Difficulty:** 🟡 Medium | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Single-pass greedy reachability. Maintain `maxReach = max(maxReach, i + nums[i])`. If index i > maxReach, progress is impossible, return `false`. If maxReach >= N - 1, target reached. Replaces O(N^2) DP with O(N) time and O(1) space.
- **Tags:** `#greedy` `#max-reach` `#boundary-scanning`

#### 37. [Gas Station](https://leetcode.com/problems/gas-station/) (LC #134)
- **Difficulty:** 🟡 Medium | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Circular array greedy invariant. If sum(gas) >= sum(cost), a valid starting station is guaranteed to exist. If running tank drops below 0 when traveling from start to i, no station between start and i can be the answer; reset start = i + 1 and tank = 0.
- **Tags:** `#greedy` `#circular-array` `#running-deficit-invariant`

---

### Dynamic Programming

#### 38. [House Robber](https://leetcode.com/problems/house-robber/) (LC #198)
- **Difficulty:** 🟡 Medium | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** 1D DP state transition: dp[i] = max(dp[i-1], dp[i-2] + nums[i]). Optimize space to O(1) by maintaining only two scalar variables (`rob1`, `rob2`) representing previous decisions.
- **Tags:** `#1d-dp` `#include-exclude` `#space-optimization`

#### 39. [Coin Change](https://leetcode.com/problems/coin-change/) (LC #322)
- **Difficulty:** 🟡 Medium | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Unbounded knapsack minimum-cost problem. dp[a] = min_{c in coins}(dp[a - c] + 1). Bottom-up tabulation from 1 ... amount with base case dp[0] = 0. Initialize array with amount + 1 to represent infinity cleanly.
- **Tags:** `#1d-dp` `#unbounded-knapsack` `#bottom-up-tabulation`

#### 40. [Longest Increasing Subsequence](https://leetcode.com/problems/longest-increasing-subsequence/) (LC #300)
- **Difficulty:** 🟡 Medium | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Contrast O(N^2) standard DP (dp[i] = 1 + max_{j < i}(dp[j])) with the optimal O(N log N) Patience Sorting algorithm: maintain an array `tails` where `tails[len]` stores the smallest tail of all increasing subsequences of length `len + 1` updated via binary search.
- **Tags:** `#dp` `#patience-sorting` `#binary-search` `#O(n-log-n)`

#### 41. [Longest Common Subsequence](https://leetcode.com/problems/longest-common-subsequence/) (LC #1143)
- **Difficulty:** 🟡 Medium | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** 2D String DP alignment. If s1[i] == s2[j], dp[i][j] = 1 + dp[i-1][j-1]. Else, dp[i][j] = max(dp[i-1][j], dp[i-1][j-1]). Optimize space from O(M * N) to O(min(M, N)) using two rolling 1D rows.
- **Tags:** `#2d-dp` `#string-alignment` `#subsequence-grid` `#space-optimization`

#### 42. [Edit Distance](https://leetcode.com/problems/edit-distance/) (LC #72)
- **Difficulty:** 🔴 Hard | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Classic Levenshtein distance 2D DP. If s1[i-1] == s2[j-1], dp[i][j] = dp[i-1][j-1]. Else take 1 + min(Insert, Delete, Replace). Clear base case initialization corresponding to empty strings.
- **Tags:** `#2d-dp` `#string-levenshtein` `#insert-delete-replace`

---

### Backtracking

#### 43. [Subsets](https://leetcode.com/problems/subsets/) (LC #78)
- **Difficulty:** 🟡 Medium | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Power set generation (2^N states). State-space search invariant: At step i, decide to either include or exclude nums[i]. Implement via backtracking pattern: `track.Add(nums[i]); Backtrack(); track.RemoveAt(track.Count - 1)`.
- **Tags:** `#backtracking` `#cascade-inclusion` `#bitmask`

#### 44. [Permutations](https://leetcode.com/problems/permutations/) (LC #46)
- **Difficulty:** 🟡 Medium | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Ordering of N distinct items (N! configurations). Track used elements using a `bool[] used` array or via in-place element swapping within the candidate array to eliminate auxiliary tracking space.
- **Tags:** `#backtracking` `#visited-boolean-array` `#element-swap`

#### 45. [Combination Sum](https://leetcode.com/problems/combination-sum/) (LC #39)
- **Difficulty:** 🟡 Medium | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Unbounded choice tree with sum pruning. Sort candidates to break early when candidate > remainingTarget. Pass current index start forward to allow reuse of current element while preventing duplicate permutations.
- **Tags:** `#backtracking` `#unbounded-choice` `#sum-pruning`

#### 46. [Word Search](https://leetcode.com/problems/word-search/) (LC #79)
- **Difficulty:** 🟡 Medium | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** 2D Grid DFS backtracking. Temporarily mark current cell `board[r][c] = '#'` to prevent re-visiting along the same path without allocating a M * N boolean matrix; restore character upon returning (backtracking undo).
- **Tags:** `#backtracking` `#grid-dfs` `#in-place-marking`

---

### Trie

#### 47. [Implement Trie (Prefix Tree)](https://leetcode.com/problems/implement-trie-prefix-tree/) (LC #208)
- **Difficulty:** 🟡 Medium | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Tree where edges represent characters. Each node contains `TrieNode[] children = new TrieNode[26]` and `bool isEndOfWord`. Enables O(L) insertion, search, and prefix matching where L is word length.
- **Tags:** `#trie` `#prefix-tree` `#system-design`

---

### Advanced Senior-Level Problems

#### 48. [Sliding Window Maximum](https://leetcode.com/problems/sliding-window-maximum/) (LC #239)
- **Difficulty:** 🔴 Hard | **Priority:** ⭐ Core
- **Senior Takeaway & Invariant:** Monotonic Queue implemented via `LinkedList` / double-ended queue (`Deque`). Maintain indices with strictly decreasing values. Remove out-of-window indices from the front; pop smaller elements from the back before adding current. Window maximum is always at `deque.First()`, achieving O(N) amortized runtime.
- **Tags:** `#monotonic-queue` `#deque` `#sliding-window` `#O(n)`

#### 49. [Serialize and Deserialize Binary Tree](https://leetcode.com/problems/serialize-and-deserialize-binary-tree/) (LC #297)
- **Difficulty:** 🔴 Hard | **Priority:** 🔥 High
- **Senior Takeaway & Invariant:** System design and data representation problem. Pre-order traversal with explicit delimiters and `"null"` tokens creates a unique encoding that can be reconstructed via a queue without requiring both in-order and pre-order sequences.
- **Tags:** `#binary-tree` `#preorder-dfs` `#serialization` `#system-design`

#### 50. [Word Ladder](https://leetcode.com/problems/word-ladder/) (LC #127)
- **Difficulty:** 🔴 Hard | **Priority:** 🔥 High
- **Senior Takeaway & Invariant:** Unweighted shortest path on an implicit graph. Model words as nodes; edges exist if words differ by 1 letter. BFS guarantees shortest path. Senior optimization: Bidirectional BFS (expand simultaneously from `beginWord` and `endWord`) reducing search branch factor from O(B^D) to O(B^(D/2)).
- **Tags:** `#bfs` `#bidirectional-bfs` `#implicit-graph` `#shortest-path`

---

## 🔍 Core Pattern Map (Trigger ➔ Pattern)

Use this quick lookup table during live interviews to map problem cues directly to candidate patterns:

| If you observe this in the problem... | Immediate Algorithmic Pattern to Consider | Key Invariant / Data Structure |
| :--- | :--- | :--- |
| Fast existence lookup / complement finding | `#hash-map` / `#hash-set` | O(1) amortized lookup |
| Sorted array + find pair/triplet meeting condition | `#two-pointers` | Shrink search space by moving opposing bounds |
| Contiguous subarray/substring + min/max/valid span | `#sliding-window` | Maintain window invariant (`expand R`, `shrink L`) |
| Range sum queries / counts of subarray sum = K | `#prefix-sum` | Sum(i, j) = prefix[j] - prefix[i-1] |
| Nearest greater/smaller element / histogram area | `#monotonic-stack` | Maintain strictly increasing/decreasing order |
| Sliding window min/max in linear time | `#monotonic-queue` | Deque storing indices of monotonic candidates |
| Sorted collection / monotonic decision predicate | `#binary-search` / `#binary-search-on-answer` | Cut monotonic search space in half |
| Tree parent requires metrics computed by subtrees | `#tree-dfs` (Post-order) | Bottom-up return of heights/states |
| Level-by-level processing / shortest unweighted path | `#bfs` | Queue tracking `levelSize` snapshots |
| Top K elements / streaming median / scheduling | `#heap` / `#two-heaps` | PriorityQueue of size K or balanced min/max pair |
| Overlapping intervals / event schedules | `#intervals` | Sort by start time; sweep-line / min-heap |
| Connected components / grid exploration | `#graph-traversal` (DFS/BFS) | Visited state tracking |
| Dependencies / build order / prerequisite ordering | `#topological-sort` | Kahn's algorithm (indegrees) or DFS cycle colors |
| Dynamic connectivity / cycle in undirected graph | `#union-find` | Disjoint Set with path compression and rank |
| Shortest path with non-negative edge weights | `#shortest-path` (Dijkstra) | Min-Heap edge relaxation |
| Minimum cost to connect all nodes (no cycles) | `#mst` (Prim's / Kruskal's) | Greedy edge/node selection |
| Local choice yields global optimum | `#greedy` | Exchange argument / reachability boundary |
| Overlapping subproblems + optimal substructure | `#dynamic-programming` | State transition formula + memo/tabulation |
| Explore all combinations / permutations / paths | `#backtracking` | Choose -> Explore -> Undo (state-space search) |
| Prefix lookup / wildcard dictionary search | `#trie` | Character tree with terminal markers |

---

## 🔄 Recommended Practice Workflow

For every problem in this curriculum, follow this disciplined review loop:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    A["1. Study Pattern<br/>Invariant"] --> B["2. Formulate Brute<br/>Force<br/>Baseline"]
    B --> C["3. Identify Wasted<br/>Computation &<br/>Bottleneck"]
    C --> D["4. Derive<br/>Optimized<br/>Invariant"]
    D --> E["5. Write<br/>Production-Quality<br/>C#<br/>Implementation"]
    E --> F["6. Test Concrete<br/>Edge<br/>Cases (Dry Run)"]
    F --> G["7. Submit & Verify<br/>on<br/>LeetCode"]
    G --> H["8. Solve 1<br/>Reinforcement<br/>Problem"]
    H --> I["9. Re-solve from<br/>Memory<br/>in 7 Days"]
```

---

## 🔁 Reinforcement Rule

After solving any **⭐ Core** problem, immediately solve one corresponding **⚪ Reinforcement** or **🔥 High** problem that applies the identical invariant in a slightly different disguise.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    A["Trapping Rain<br/>Water 🔴<br/>(Master Boundary<br/>Invariant)"] -->|Reinforce Two-Pointer Boundary Logic| B["Container With<br/>Most Water<br/>🟡<br/>(Greedy Boundary<br/>Shrink)"]
```

> [!NOTE]
> The ultimate interview objective is **not**:
> *"Can I recall the solution to this specific LeetCode problem?"*  
> The objective is:
> *"Can I instantly recognize the underlying invariant and derive the optimal algorithm from first principles when the problem is presented under unfamiliar domain terminology?"*
