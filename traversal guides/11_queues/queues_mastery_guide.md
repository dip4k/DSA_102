# 11. Queues & Deque Traversal Mastery Guide

**Goal:** Build a senior-level, intuitive command of queue and deque problem solving—from simple time-based expiration all the way to monotonic DP optimization and cost-driven graph search (Level 1 -> Level 6).

## 📊 Summary Table: One-Page Level Mapping Index

| Level | Pattern | Physical Analogy | Queue / Deque State | Drill Problems |
|---|---|---|---|---|
| **L1** | **FIFO Expiration** | Deli receipt rail holding only the last `T` seconds of tickets. | **Front**: Oldest valid item. **Back**: Newest arrival. | LC 933, LC 346 |
| **L2** | **Stride Processing** | Ripples on a pond expanding outward one ring at a time. | **Queue**: Holds exactly one generation (layer) of nodes at a time. | LC 102, LC 994 |
| **L3** | **Monotonic Deque** | Taller person in line blocking shorter people behind them. | **Front**: Best candidate for current window. Values are strictly ordered. | LC 239, LC 1438 |
| **L4** | **DP Frontier** | Stepping stones across a river where you keep the best launchpad within `k` steps. | **Deque**: Indices ordered by their best cumulative DP score. | LC 1696, LC 1425 |
| **L5** | **Prefix-Sum Deque** | Tracking a running bank ledger where a lower starting balance gives a bigger gain. | **Deque**: Indices strictly increasing by prefix sum value. | LC 862 |
| **L6** | **PQ Frontier** | Water flowing downhill through the cheapest toll road first. | **Root**: Cheapest unvisited node globally. Stale entries are skipped. | LC 743, LC 778 |

### 🧭 Pattern Selection Decision Tree

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start["🎯 Queue / Deque Problem"] --> Q1{"⚖️ Weighted or Cost-Driven?"}
    Q1 -->|"Yes"| L6["⚫ L6: Priority Queue<br/>(Best-First / Dijkstra)"]
    Q1 -->|"No"| Q2{"🌊 Unweighted Layers or<br/>Time Expiration?"}
    Q2 -->|"Time Window"| L1["🟢 L1: FIFO Expiration"]
    Q2 -->|"Graph Layers"| L2["🟡 L2: Stride BFS"]
    Q2 -->|"No"| Q3{"📉 Sliding Window<br/>Extremum or DP?"}
    Q3 -->|"Window / DP Jump"| L34["🟠🔴 L3/L4: Monotonic Deque"]
    Q3 -->|"Subarray Sum w/ Negatives"| L5["🟣 L5: Prefix-Sum Deque"]

    style Start fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Q1 fill:#fff8e1,stroke:#f9a825,color:#e65100
    style Q2 fill:#fff8e1,stroke:#f9a825,color:#e65100
    style Q3 fill:#fff8e1,stroke:#f9a825,color:#e65100
    style L1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style L2 fill:#fffde7,stroke:#f57f17,color:#f57f17
    style L34 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style L5 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style L6 fill:#eceff1,stroke:#37474f,color:#263238
```

---

## 🟢 Level 1: FIFO Buffering & Expiration

### 1. Clarify Bounds & Contracts
Before writing a line of code for a time-window problem like `RecentCounter` (LC 933), verify the timeline contract with your interviewer:
- **Timestamp ordering:** Are incoming timestamps `t` guaranteed to be strictly increasing? (In LC 933, yes: `t` increases with every `ping` call, up to `10^9`, with at most `10^4` calls.)
- **Boundary inclusivity:** Is the window `[t - 3000, t]` inclusive on both ends? Yes—an event at `t - 3000` is still valid, whereas an event at `t - 3001` has expired.
- **Empty / initial state:** What should happen on the very first call? It should return `1` (the call itself).

### 2. Naive Baseline -> Bottleneck -> Pivot
- **Naive Baseline:** Append every incoming timestamp `t` into a growing list or array. On each `ping(t)`, scan backward from the end (or binary search) to count how many timestamps fall inside `[t - 3000, t]`.
- **The Bottleneck:** Scanning the full history takes `O(N)` per `ping` (`O(N^2)` total), and even binary search wastes `O(log N)` per call while keeping expired timestamps in memory forever.
- **The Intuitive Hook (The Deli Receipt Rail):** Picture a ticket rail at a busy coffee shop that only cares about orders from the last 3000 milliseconds. New tickets always clip onto the right end in chronological order. Whenever a new ticket arrives, you glance at the left end of the rail: any ticket older than `t - 3000` is stale and gets tossed into the trash. Because tickets arrive in order, once you hit a valid ticket on the left, every ticket behind it is also valid. You never need to look at the middle of the rail—the length of the rail is your answer.
- **Why It Works:** Every timestamp enters the queue once and leaves the queue at most once. Even if a single `ping` pops 1,000 old tickets in a `while` loop, those pops were "paid for" by earlier arrivals, giving an amortized `O(1)` cost per call.

### 3. Visual Proof & State Transitions (LC 933: `T = 3000`)
| Step | Current Time `t` | Valid Window `[t - 3000, t]` | Queue State | Action & Reason |
|---|---|---|---|---|
| 1 | `1` | `[-2999, 1]` | `[1]` | Enqueue `1`. Queue size is `1`. |
| 2 | `100` | `[-2900, 100]` | `[1, 100]` | Enqueue `100`. `1 >= -2900`, so nothing expires. Size is `2`. |
| 3 | `3001` | `[1, 3001]` | `[1, 100, 3001]` | Enqueue `3001`. `1 >= 1` (inclusive boundary), so `1` stays! Size is `3`. |
| 4 | `3002` | `[2, 3002]` | `[100, 3001, 3002]` | Enqueue `3002`. `1 < 2`, so pop `1` from front. `100 >= 2`, stop. Size is `3`. |

### 4. Complexity Deconstruction
- **Time Complexity:** `O(1)` amortized per `ping` call (`O(N)` total across `N` calls), because each timestamp is enqueued once and dequeued at most once.
- **Auxiliary Space:** `O(W)` where `W` is the maximum number of events arriving within any `3000` ms window (at most `min(N, 3001)` if timestamps are distinct integers).
- **Output Space:** `O(1)` per call (returns a single integer count).

### 5. What to Say Out Loud (Interview Talk Track)
> "Since timestamps arrive in strictly increasing order, old timestamps expire in the exact same order they arrived. Instead of storing all history and scanning or binary-searching on every call, I can keep a FIFO queue of active timestamps. On each `ping(t)`, I enqueue `t` at the back and pop from the front while `front < t - 3000`. Each element is pushed and popped at most once, giving `O(1)` amortized time and space bounded by the active window size."

### 6. Idiomatic Code (Python & C#)

**Python:**
```python
from collections import deque


class RecentCounter:
    def __init__(self):
        # Store chronologically arriving timestamps; front is oldest, back is newest.
        self.q = deque()

    def ping(self, t: int) -> int:
        # Guard against invalid negative timestamps if input is unconstrained.
        if t < 0:
            return len(self.q)

        # 1. Record the newest event at the back of the queue.
        self.q.append(t)

        # 2. Evict all expired events strictly older than (t - 3000).
        # Keeping (t - 3000) itself ensures the [t - 3000, t] window is inclusive.
        while self.q and self.q[0] < t - 3000:
            self.q.popleft()

        # 3. Every remaining item in the queue belongs to the valid window.
        return len(self.q)
```

**C#:**
```csharp
using System.Collections.Generic;

public class RecentCounter
{
    // Store chronologically arriving timestamps; front is oldest, back is newest.
    private readonly Queue<int> _q = new Queue<int>();

    public int Ping(int t)
    {
        if (t < 0) return _q.Count;

        // 1. Record the newest event at the back of the queue.
        _q.Enqueue(t);

        // 2. Evict all expired events strictly older than (t - 3000).
        // Keeping (t - 3000) itself ensures the [t - 3000, t] window is inclusive.
        while (_q.Count > 0 && _q.Peek() < t - 3000)
        {
            _q.Dequeue();
        }

        // 3. Every remaining item in the queue belongs to the valid window.
        return _q.Count;
    }
}
```

### 7. Edge-Case Dry Runs & Gotchas
- **Exact boundary (`t = 3001` after `t = 1`):** `3001 - 3000 = 1`. Because we check `front < t - 3000` (strict `<`), `1 < 1` is `False`, so timestamp `1` is rightly preserved. Using `<=` here is a classic off-by-one bug.
- **Large time gap (`t = 100000` after `t = 1, 2, 3`):** The `while` loop drains the entire queue down to just `[100000]`, returning `1`.
- **Sparse traffic memory:** In a real production service where no new `ping` arrives for hours, stale items stay in memory until the next `ping` triggers cleanup (or a background timer sweeps them).

### 🛠️ Drill Problems
- **Easy:** [LeetCode 933: Number of Recent Calls], [LeetCode 346: Moving Average from Data Stream]

---

## 🟡 Level 2: Stride Processing (Level Snapshots)

### 1. Clarify Bounds & Contracts
Before coding a Breadth-First Search (BFS) traversal like Binary Tree Level Order Traversal (LC 102) or Rotting Oranges (LC 994), check the boundaries:
- **Empty input:** What if `root` is `null`/`None` (or the grid has no fresh/rotten items)? Return an empty list `[]` immediately.
- **Graph vs. Tree:** In a tree, edges only go downward so we never revisit a node. In a grid or general graph, can nodes be reached from multiple paths? If so, we must mark nodes as visited *at enqueue time* (not dequeue time) to avoid duplicate work.
- **Scale:** For trees up to `2000` nodes or grids up to `1000 x 1000`, recursion on deep skewed trees risks stack overflow, whereas an iterative BFS queue handles arbitrary depth safely.

### 2. Naive Baseline -> Bottleneck -> Pivot
- **Naive Baseline:** Run a Depth-First Search (DFS) passing a `depth` parameter and appending each node to `ans[depth]`, or repeatedly scan the whole tree/grid once per level to find nodes at distance `d`.
- **The Bottleneck:** Scanning per level takes `O(N^2)` work, and recursive DFS mixes nodes from different branches out of natural level order while risking a call-stack overflow on a skewed `10^5`-node tree.
- **The Intuitive Hook (Ripples on a Pond):** Drop a pebble into a still pond. The first ripple (Depth 0) expands outward and creates the second ring (Depth 1), which in turn creates the third ring (Depth 2). You never see Ring 2 overtake Ring 1. In a queue, if you take a snapshot of how many nodes are currently waiting (`level_size = len(q)`) before you start processing, you guarantee that you finish every node in the current ripple before touching a single node from the next ripple.
- **Why It Works:** Because a FIFO queue appends children to the back while popping parents from the front, freezing `level_size` at the start of each `while` iteration cleanly separates the current generation from the next generation without needing extra `(node, depth)` tuples.

### 3. Visual Proof & State Transitions (LC 102)
Consider a tree with `root = 3`, left child `9`, right child `20` (with children `15, 7`):

| Step | Depth | Frozen `level_size` | Queue at Start | Action & Queue at End |
|---|---|---|---|---|
| 1 | `0` | `1` | `[3]` | Pop `3`, record `[3]`. Push `9, 20`. Queue: `[9, 20]`. |
| 2 | `1` | `2` | `[9, 20]` | Pop `9` (no children), pop `20` (push `15, 7`), record `[9, 20]`. Queue: `[15, 7]`. |
| 3 | `2` | `2` | `[15, 7]` | Pop `15`, pop `7`, record `[15, 7]`. Queue: `[]` -> Done. |

### 4. Complexity Deconstruction
- **Time Complexity:** `O(N)` where `N` is the number of nodes, because every node is enqueued and dequeued exactly once.
- **Auxiliary Space:** `O(W)` where `W` is the maximum width of any single level (up to `N / 2` for a complete binary tree's bottom layer).
- **Output Space:** `O(N)` to store all `N` node values grouped by level.

### 5. What to Say Out Loud (Interview Talk Track)
> "To group nodes strictly by depth, I'll use an iterative BFS with a queue. At the start of each `while` loop iteration, I'll snapshot `level_size = len(q)`. That tells me exactly how many nodes belong to the current layer. As I pop those `level_size` nodes, I'll push their non-null children to the back of the queue for the next layer. That gives `O(N)` time and `O(W)` auxiliary queue space."

### 6. Idiomatic Code (Python & C#)

**Python:**
```python
from collections import deque


def levelOrder(root):
    # Guard against an empty tree so we never enqueue None.
    if not root:
        return []

    # Seed the queue with Layer 0 (the root).
    q = deque([root])
    ans = []

    while q:
        # Freeze the count of nodes in the current layer before pushing children.
        level_size = len(q)
        current_level = []

        # Process exactly 'level_size' nodes (one full ripple/stride).
        for _ in range(level_size):
            node = q.popleft()
            current_level.append(node.val)

            # Enqueue valid children for the next layer only.
            if node.left:
                q.append(node.left)
            if node.right:
                q.append(node.right)

        # Store the completed layer once the stride finishes.
        ans.append(current_level)

    return ans
```

**C#:**
```csharp
using System.Collections.Generic;

public IList<IList<int>> LevelOrder(TreeNode root)
{
    var ans = new List<IList<int>>();
    // Guard against an empty tree so we never enqueue null.
    if (root == null) return ans;

    // Seed the queue with Layer 0 (the root).
    var q = new Queue<TreeNode>();
    q.Enqueue(root);

    while (q.Count > 0)
    {
        // Freeze the count of nodes in the current layer before pushing children.
        int levelSize = q.Count;
        var currentLevel = new List<int>(levelSize);

        // Process exactly 'levelSize' nodes (one full ripple/stride).
        for (int i = 0; i < levelSize; i++)
        {
            var node = q.Dequeue();
            currentLevel.Add(node.val);

            // Enqueue valid children for the next layer only.
            if (node.left != null) q.Enqueue(node.left);
            if (node.right != null) q.Enqueue(node.right);
        }

        // Store the completed layer once the stride finishes.
        ans.Add(currentLevel);
    }

    return ans;
}
```

### 7. Edge-Case Dry Runs & Gotchas
- **Empty tree (`root = None`):** Guard clause returns `[]` immediately without entering the loop.
- **Single-node tree (`[1]`):** `level_size = 1`, pops `1`, pushes nothing, returns `[[1]]`.
- **Skewed tree (`1 -> 2 -> 3`):** Each level has `level_size = 1`, returning `[[1], [2], [3]]` with `O(1)` queue width.
- **Forgetting to freeze `level_size`:** Writing `for _ in range(len(q)):` in Python or `i < q.Count` in C# evaluates the growing queue size on every step, merging all levels into one list.

### 🛠️ Drill Problems
- **Medium:** [LeetCode 102: Binary Tree Level Order Traversal], [LeetCode 994: Rotting Oranges]

---

## 🟠 Level 3: Monotonic Deque (Sliding Windows)

### 1. Clarify Bounds & Contracts
Before writing Sliding Window Maximum (LC 239), confirm the constraints:
- **Empty or invalid `k`:** What if `nums` is empty, `k <= 0`, or `k > len(nums)`? We should guard against these so we never allocate a negative-length array or index out of bounds.
- **Value ranges:** Can `nums` contain negative numbers and duplicates? Yes (`-10^4 <= nums[i] <= 10^4`). Make sure you don't initialize max tracking to `0`.
- **Window size `k = 1`:** Every element is the maximum of its own 1-element window, so the output equals `nums`.

### 2. Naive Baseline -> Bottleneck -> Pivot
- **Naive Baseline:** Slide a window of size `k` across the array and scan all `k` elements inside each window to find the maximum.
- **The Bottleneck:** Every time the window shifts by one step, `k - 1` elements are re-scanned needlessly, costing `O(N * k)` time—which times out when `N = 10^5` and `k = 50,000`.
- **The Intuitive Hook (Tallest Person in Line):** Imagine people standing in a line, and you can only see the tallest person within the current `k`-person window. If a 6-foot-2 person steps into the back of the window, anyone standing *ahead* of them in the window who is 6-foot-2 or shorter is completely outclassed: they are both **shorter** and **older** (they will leave the window sooner). They can never be the tallest person in this window or any future window, so we kick them out of our candidate list immediately!
- **Why It Works:** By kicking out smaller-or-equal elements from the back whenever a larger element arrives, the remaining candidates in our deque are always sorted from tallest (front) to shortest (back). And because we store **array indices** rather than raw values, we can check `dq[0] < i - k + 1` in `O(1)` time to drop the front candidate as soon as it steps out of the window.

> [!NOTE]
> For deeper analysis of Next Greater Element, Daily Temperatures, and Largest Rectangle in Histogram using monotonic structures, see the [Monotonic Stack Mastery Curriculum](../10_monotonic_stack/monotonic_stack_mastery_guide.md).

### 3. Visual Proof & State Transitions (LC 239: `nums = [9, 5, 3, 7], k = 3`)
| Step | Index `i` | Incoming `nums[i]` | Window Range | Deque (Indices) | Action & Window Max |
|---|---|---|---|---|---|
| 1 | `0` | `9` | `[0]` (forming) | `[0]` | Push `0`. Window not full yet (`i < 2`). |
| 2 | `1` | `5` | `[0..1]` (forming) | `[0, 1]` | `5 < 9`, so push `1`. Decreasing order `[9, 5]` preserved. |
| 3 | `2` | `3` | `[0..2]` | `[0, 1, 2]` | `3 < 5`, push `2`. Window full! Max is `nums[0] = 9`. |
| 4 | `3` | `7` | `[1..3]` | `[3]` | Expire `0` (`0 < 3 - 3 + 1`). Pop `2` (`3 <= 7`) and pop `1` (`5 <= 7`) from back. Push `3`. Max is `nums[3] = 7`. |

### 4. Complexity Deconstruction
- **Time Complexity:** `O(N)` because each array index is pushed onto the deque once and popped at most once (either from the front when expired or from the back when outclassed).
- **Auxiliary Space:** `O(k)` because the deque never holds more than `k` indices at any time.
- **Output Space:** `O(N - k + 1)` for the returned array of window maximums.

### 5. What to Say Out Loud (Interview Talk Track)
> "A brute-force scan takes `O(N * k)`, and a heap takes `O(N log k)`. We can get `O(N)` using a monotonic decreasing deque that stores **indices**. Before pushing index `i`, I'll pop from the front if the oldest index has fallen outside `[i - k + 1, i]`. Then I'll pop from the back while `nums[back] <= nums[i]` because those older, smaller elements can never be the maximum of this or any future window. Once `i >= k - 1`, the front of the deque is always the current window's maximum."

### 6. Idiomatic Code (Python & C#)

**Python:**
```python
from collections import deque


def maxSlidingWindow(nums: list[int], k: int) -> list[int]:
    # Guard against empty input or invalid window sizes.
    if not nums or k <= 0 or k > len(nums):
        return []

    # Store array indices (not values) so we can detect when the front expires.
    dq = deque()
    ans = []

    for i in range(len(nums)):
        # 1. Evict the front index if it has slid out of [i - k + 1, i].
        if dq and dq[0] < i - k + 1:
            dq.popleft()

        # 2. Remove weaker candidates from the back: any element <= nums[i]
        # is both smaller and older, so it can never be a future window max.
        while dq and nums[dq[-1]] <= nums[i]:
            dq.pop()

        # 3. Add the current index as a valid candidate.
        dq.append(i)

        # 4. Once the first full window of size k is formed, record the front.
        if i >= k - 1:
            ans.append(nums[dq[0]])

    return ans
```

**C#:**
```csharp
using System;
using System.Collections.Generic;

public int[] MaxSlidingWindow(int[] nums, int k)
{
    // Guard against empty input or invalid window sizes to prevent negative allocation.
    if (nums == null || nums.Length == 0 || k <= 0 || k > nums.Length)
        return Array.Empty<int>();

    // LinkedList acts as a deque storing array indices for O(1) front/back operations.
    var dq = new LinkedList<int>();
    var ans = new int[nums.Length - k + 1];

    for (int i = 0; i < nums.Length; i++)
    {
        // 1. Evict the front index if it has slid out of [i - k + 1, i].
        if (dq.Count > 0 && dq.First.Value < i - k + 1)
            dq.RemoveFirst();

        // 2. Remove weaker candidates from the back: any element <= nums[i]
        // is both smaller and older, so it can never be a future window max.
        while (dq.Count > 0 && nums[dq.Last.Value] <= nums[i])
            dq.RemoveLast();

        // 3. Add the current index as a valid candidate.
        dq.AddLast(i);

        // 4. Once the first full window of size k is formed, record the front.
        if (i >= k - 1)
            ans[i - k + 1] = nums[dq.First.Value];
    }

    return ans;
}
```

### 7. Edge-Case Dry Runs & Gotchas
- **Empty array or `k <= 0`:** Returns `[]` immediately via guard clause.
- **Single element (`nums = [-5], k = 1`):** Pushes `0`, `i >= 0` triggers, returns `[-5]`.
- **All-decreasing array (`[5, 4, 3, 2], k = 2`):** Nothing is popped from the back; the front expires every step, returning `[5, 4, 3]`.
- **Duplicates (`[3, 3, 3], k = 2`):** Using `<=` in the back-pop loop ensures duplicate maximums don't pile up in the deque; only the newest index for `3` is kept.

### 🛠️ Drill Problems
- **Medium:** [LeetCode 1438: Longest Continuous Subarray With Absolute Diff Less Than or Equal to Limit]
- **Hard:** [LeetCode 239: Sliding Window Maximum]

---

## 🔴 Level 4: Deque as a DP Frontier

### 1. Clarify Bounds & Contracts
Before solving a bounded-jump DP problem like Jump Game VI (LC 1696), verify the rules:
- **Start and end positions:** You always start at index `0` (collecting `nums[0]`) and must land *exactly* on index `n - 1`.
- **Jump range:** From index `i`, you can jump to `[i + 1, min(n - 1, i + k)]`. Looking backward, index `i` can be reached from `[max(0, i - k), i - 1]`.
- **Negative scores:** `nums[i]` can be negative, so you cannot greedily skip negative stones unless there is a better path within `k` steps.
- **Single element / empty input:** If `len(nums) == 1`, the answer is simply `nums[0]`.

### 2. Naive Baseline -> Bottleneck -> Pivot
- **Naive Baseline:** Define `dp[i]` as the best score to reach index `i`. For each `i` from `1` to `n - 1`, scan the previous `k` states `dp[i - k ... i - 1]` to find the maximum, then set `dp[i] = nums[i] + max_prev`.
- **The Bottleneck:** Finding the maximum across the previous `k` DP states takes `O(k)` per index, resulting in `O(N * k)` total time—too slow when `N = 10^5` and `k = 10^5`.
- **The Intuitive Hook (Best Launchpad Across Stepping Stones):** Imagine crossing a river on stepping stones where each stone gives or costs points, and you can leap at most `k` stones at a time. When standing at stone `i`, you don't care about the score printed on earlier stones in isolation—you care about the **total score** you'd have upon reaching each earlier stone (`dp[j]`). Just like in Level 3, if a newer stone has a higher-or-equal total score `dp[i]` than an older stone behind it, that older stone is a strictly worse launchpad for every future jump and can be discarded.
- **Why It Works:** This is Level 3's monotonic deque applied to the `dp` array instead of `nums`! The front of the deque always holds the index `j` in `[i - k, i - 1]` with the highest `dp[j]`, turning each DP transition from `O(k)` into `O(1)`.

### 3. Visual Proof & State Transitions (LC 1696: `nums = [10, -5, -2], k = 2`)
| Step | Index `i` | `nums[i]` | Best Prior `dp[dq[0]]` | Computed `dp[i]` | Deque (Indices) After Step |
|---|---|---|---|---|---|
| 1 | `0` | `10` | `—` (base case) | `10` | `[0]` |
| 2 | `1` | `-5` | `dp[0] = 10` | `10 + (-5) = 5` | `[0, 1]` (`dp[1] = 5 < dp[0] = 10`) |
| 3 | `2` | `-2` | `dp[0] = 10` | `10 + (-2) = 8` | `[0, 2]` (`dp[1] = 5 <= 8`, so pop `1`, push `2`) |

Final answer is `dp[2] = 8`.

### 4. Complexity Deconstruction
- **Time Complexity:** `O(N)` because each index `0 .. N - 1` is pushed and popped from the deque at most once, and each DP transition is `O(1)`.
- **Auxiliary Space:** `O(N)` for the `dp` array and `O(k)` for the deque (can be reduced to `O(k)` total if we only keep the last `k` DP values, though `O(N)` is standard and clearer in interviews).
- **Output Space:** `O(1)` (returns a single integer score).

### 5. What to Say Out Loud (Interview Talk Track)
> "The recurrence is `dp[i] = nums[i] + max(dp[j])` for `j` in `[i - k, i - 1]`. Scanning `k` states each step is `O(N * k)`. Since we're just taking the sliding window maximum over the `dp` array, I can maintain a monotonic decreasing deque of indices ordered by their `dp` values. That reduces each transition to `O(1)` amortized, giving `O(N)` total time."

### 6. Idiomatic Code (Python & C#)

**Python:**
```python
from collections import deque


def maxResult(nums: list[int], k: int) -> int:
    # Guard against empty input or invalid jump length.
    if not nums or k <= 0:
        return 0

    # dp[i] stores the maximum score achievable upon landing on index i.
    dp = [0] * len(nums)
    dp[0] = nums[0]
    dq = deque([0])  # Seed with the starting stone index 0.

    for i in range(1, len(nums)):
        # 1. Evict launchpads that are more than k steps behind index i.
        if dq[0] < i - k:
            dq.popleft()

        # 2. The best reachable prior score is guaranteed to be at the front.
        dp[i] = nums[i] + dp[dq[0]]

        # 3. Drop older launchpads whose total score is <= dp[i],
        # since i is both further forward and has at least as good a score.
        while dq and dp[dq[-1]] <= dp[i]:
            dq.pop()

        # 4. Push current index as a candidate launchpad for future stones.
        dq.append(i)

    return dp[-1]
```

**C#:**
```csharp
using System.Collections.Generic;

public int MaxResult(int[] nums, int k)
{
    // Guard against empty input or invalid jump length.
    if (nums == null || nums.Length == 0 || k <= 0)
        return 0;

    // dp[i] stores the maximum score achievable upon landing on index i.
    int[] dp = new int[nums.Length];
    dp[0] = nums[0];
    var dq = new LinkedList<int>();
    dq.AddLast(0); // Seed with the starting stone index 0.

    for (int i = 1; i < nums.Length; i++)
    {
        // 1. Evict launchpads that are more than k steps behind index i.
        if (dq.First.Value < i - k)
            dq.RemoveFirst();

        // 2. The best reachable prior score is guaranteed to be at the front.
        dp[i] = nums[i] + dp[dq.First.Value];

        // 3. Drop older launchpads whose total score is <= dp[i],
        // since i is both further forward and has at least as good a score.
        while (dq.Count > 0 && dp[dq.Last.Value] <= dp[i])
            dq.RemoveLast();

        // 4. Push current index as a candidate launchpad for future stones.
        dq.AddLast(i);
    }

    return dp[nums.Length - 1];
}
```

### 7. Edge-Case Dry Runs & Gotchas
- **Single element (`nums = [-7], k = 2`):** Loop `1 .. 0` does not run; returns `dp[0] = -7`.
- **All negative numbers (`[-1, -2, -3, -4], k = 2`):** You must still pick the least-negative path. Because we compare `dp[dq[-1]] <= dp[i]` (not `0`), the deque tracks negative scores accurately.
- **Comparing `nums` instead of `dp`:** A common mistake is popping based on `nums[dq[-1]] <= nums[i]`. Always compare the cumulative `dp` values!

### 🛠️ Drill Problems
- **Medium:** [LeetCode 1696: Jump Game VI]
- **Hard:** [LeetCode 1425: Constrained Subsequence Sum]

---

## 🟣 Level 5: Prefix-Sum Deque (Negative-Value Subarrays)

### 1. Clarify Bounds & Contracts
Before tackling Shortest Subarray with Sum at Least K (LC 862), confirm these details:
- **Negative numbers:** Can `nums` contain negative values and zeros? Yes (`-10^5 <= nums[i] <= 10^5`). This is the exact reason a standard two-pointer sliding window fails!
- **Overflow risk:** With `N <= 10^5` and values up to `10^5`, prefix sums can reach `10^10`, which overflows a 32-bit `int` in C#. Always use `long` for prefix sums in C#.
- **No valid subarray:** Return `-1` if no subarray has sum `>= k`.

### 2. Naive Baseline -> Bottleneck -> Pivot
- **Naive Baseline:** Build a prefix sum array `P` where `P[i]` is the sum of the first `i` elements, then test every pair `(j, i)` with `j < i` to see if `P[i] - P[j] >= k`.
- **The Bottleneck:** Checking all pairs takes `O(N^2)` time. Meanwhile, a normal two-pointer sliding window breaks because shrinking the window when a negative number sits at the left edge can actually *increase* the sum, so you wouldn't know when to stop shrinking.
- **The Intuitive Hook (Tracking Your Bank Ledger):** Think of `P[i]` as your cumulative bank balance at day `i`. You want the shortest span of days `(j, i]` where your net profit `P[i] - P[j]` is at least `k`. Two insights make this fast:
  1. **Front check (Already hit `k`):** If `P[i] - P[j] >= k`, we record the length `i - j` and **cross `j` off our list** (`popleft()`). Why? Any future day `i' > i` paired with `j` would only produce a *longer* span than `i - j`, so `j` can never give a shorter answer!
  2. **Back check (Lower balance later is strictly better):** If today's balance `P[i]` is less than or equal to an earlier day's balance `P[j]` (`P[i] <= P[j]`), we cross `j` off the back (`pop()`). Why? Starting from a lower balance `P[i]` at a later day `i` gives you *both* a bigger profit (`P[future] - P[i] >= P[future] - P[j]`) and a *shorter* span (`future - i < future - j`). Day `j` is completely outclassed!
- **Why It Works:** Because we pop larger-or-equal balances from the back, the deque stays strictly increasing by prefix sum value, while every valid start index is popped from the front as soon as it achieves `>= k`.

### 3. Visual Proof & State Transitions (LC 862: `nums = [2, -1, 2], k = 3`)
Prefix sums `P`: `P[0] = 0`, `P[1] = 2`, `P[2] = 1`, `P[3] = 3`.

| Step | Index `i` | `P[i]` | Deque Before | Front Pop (`P[i] - P[dq[0]] >= 3`) | Back Pop (`P[i] <= P[dq[-1]]`) | Deque After | Best `ans` |
|---|---|---|---|---|---|---|---|
| 1 | `0` | `0` | `[]` | None | None | `[0]` | `inf` |
| 2 | `1` | `2` | `[0]` | `2 - 0 = 2 < 3` | `2 > 0` | `[0, 1]` | `inf` |
| 3 | `2` | `1` | `[0, 1]` | `1 - 0 = 1 < 3` | `1 <= 2` -> pop `1` | `[0, 2]` | `inf` |
| 4 | `3` | `3` | `[0, 2]` | `3 - 0 = 3 >= 3` -> `ans = 3`, pop `0` | `3 > 1` | `[2, 3]` | `3` |

Final answer is `3`.

### 4. Complexity Deconstruction
- **Time Complexity:** `O(N)` because each prefix index `0 .. N` is pushed onto the deque once and popped at most once.
- **Auxiliary Space:** `O(N)` for the prefix sum array `P` and the deque.
- **Output Space:** `O(1)` (returns a single integer length).

### 5. What to Say Out Loud (Interview Talk Track)
> "A standard sliding window fails here because negative numbers make the window sum non-monotonic. Instead, I'll build a prefix sum array `P` and maintain a strictly increasing monotonic deque of start indices. At each `i`, I first pop from the front while `P[i] - P[dq[0]] >= k`, updating the minimum length—once a start index hits `k`, any later end index would only be longer. Then I pop from the back while `P[i] <= P[dq[-1]]` because a smaller prefix sum at a later index is strictly better for both future sum and shorter length. Everything runs in `O(N)` time and `O(N)` space."

### 6. Idiomatic Code (Python & C#)

**Python:**
```python
from collections import deque


def shortestSubarray(nums: list[int], k: int) -> int:
    # Guard against empty input or non-positive target k.
    if not nums or k <= 0:
        return -1

    # 1. Build 1-indexed prefix sums so P[0] = 0 represents an empty prefix.
    P = [0] * (len(nums) + 1)
    for i, val in enumerate(nums):
        P[i + 1] = P[i] + val

    dq = deque()
    ans = float("inf")

    for i in range(len(P)):
        # 2. Shrink from the front: once P[i] - P[front] >= k, front cannot
        # produce a shorter valid subarray with any future index > i.
        while dq and P[i] - P[dq[0]] >= k:
            ans = min(ans, i - dq.popleft())

        # 3. Maintain strictly increasing prefix sums: a higher or equal
        # earlier prefix sum is strictly worse for future subtractions.
        while dq and P[i] <= P[dq[-1]]:
            dq.pop()

        # 4. Add current prefix index as a candidate start.
        dq.append(i)

    return ans if ans != float("inf") else -1
```

**C#:**
```csharp
using System;
using System.Collections.Generic;

public int ShortestSubarray(int[] nums, int k)
{
    // Guard against empty input or non-positive target k.
    if (nums == null || nums.Length == 0 || k <= 0)
        return -1;

    // 1. Use long to prevent 32-bit overflow when summing up to 10^5 elements.
    // P[0] = 0 represents an empty prefix so subarrays starting at 0 are found.
    long[] P = new long[nums.Length + 1];
    for (int i = 0; i < nums.Length; i++)
        P[i + 1] = P[i] + nums[i];

    var dq = new LinkedList<int>();
    int ans = int.MaxValue;

    for (int i = 0; i < P.Length; i++)
    {
        // 2. Shrink from the front: once P[i] - P[front] >= k, front cannot
        // produce a shorter valid subarray with any future index > i.
        while (dq.Count > 0 && P[i] - P[dq.First.Value] >= k)
        {
            ans = Math.Min(ans, i - dq.First.Value);
            dq.RemoveFirst();
        }

        // 3. Maintain strictly increasing prefix sums: a higher or equal
        // earlier prefix sum is strictly worse for future subtractions.
        while (dq.Count > 0 && P[i] <= P[dq.Last.Value])
            dq.RemoveLast();

        // 4. Add current prefix index as a candidate start.
        dq.AddLast(i);
    }

    return ans == int.MaxValue ? -1 : ans;
}
```

### 7. Edge-Case Dry Runs & Gotchas
- **Empty array:** Returns `-1` immediately via guard clause.
- **No valid subarray (`nums = [1, 2], k = 4`):** `ans` remains `inf` / `int.MaxValue`, returning `-1`.
- **Single element meeting `k` (`nums = [5], k = 5`):** `P = [0, 5]`. At `i = 1`, `P[1] - P[0] = 5 >= 5`, returns `1`.
- **Forgetting `P[0] = 0`:** Without the leading `0`, subarrays starting at index `0` are never evaluated.

### 🛠️ Drill Problems
- **Hard:** [LeetCode 862: Shortest Subarray with Sum at Least K]

---

## ⚫ Level 6: Priority Queue Frontier (Best-First Search)

### 1. Clarify Bounds & Contracts
Before writing Dijkstra's algorithm for Network Delay Time (LC 743), verify the graph contract:
- **Edge weights:** Are all edge weights non-negative (`w >= 0`)? Dijkstra relies on non-negative weights; if negative weights exist, you must pivot to Bellman-Ford or SPFA.
- **1-indexed vs. 0-indexed:** In LC 743, nodes are labeled `1` to `n`. Confirm indexing and whether `n = 1` is possible (if `n = 1`, delay is `0`).
- **Disconnected nodes:** What if some node cannot be reached from `k`? Return `-1`.

### 2. Naive Baseline -> Bottleneck -> Pivot
- **Naive Baseline:** Run DFS or Bellman-Ford relaxing all `E` edges up to `V - 1` times without prioritizing cheaper paths first.
- **The Bottleneck:** Relaxing edges in arbitrary order forces you to re-explore the same subgraphs repeatedly whenever a cheaper path is discovered later, costing `O(V * E)` time.
- **The Intuitive Hook (Water Flowing Downhill):** Imagine pouring water at the source node `k` into a network of pipes with different travel times. Water always reaches the closest, lowest-cost junction first. Because all pipe times are non-negative, once water reaches a junction for the *very first time* via the globally cheapest active path, no other path meandering through longer pipes could ever beat that arrival time.
- **Why It Works:** A min-heap (Priority Queue) keyed by accumulated cost guarantees we always pop the globally cheapest unvisited node next. Because most languages lack an `O(log V)` `decrease-key` operation on a heap, we simply push `(new_cost, neighbor)` whenever we find a better route and let a `if node in dist: continue` check skip any stale, higher-cost duplicates when they surface later.

> [!NOTE]
> For graph representations (adjacency lists vs. matrices), Bellman-Ford, and Topological Sorting, see the [Graphs Traversal Mastery Guide](../13_graphs/graphs_mastery_guide.md#level-6-weighted-graphs--shortest-paths-dijkstra).

### 3. Visual Proof & State Transitions (LC 743: `src -> A (2), src -> B (5), A -> B (2)`)
| Step | PQ State `(cost, node)` | Popped Entry | `dist` Map After Step | Action & Reason |
|---|---|---|---|---|
| 1 | `[(0, src)]` | `(0, src)` | `{src: 0}` | Mark `src` finalized at `0`. Push `(2, A)` and `(5, B)`. |
| 2 | `[(2, A), (5, B)]` | `(2, A)` | `{src: 0, A: 2}` | Mark `A` finalized at `2`. Push `(4, B)` via `A`. |
| 3 | `[(4, B), (5, B)]` | `(4, B)` | `{src: 0, A: 2, B: 4}` | Mark `B` finalized at `4`. |
| 4 | `[(5, B)]` | `(5, B)` | `{src: 0, A: 2, B: 4}` | `B` is already in `dist`! Skip stale entry. PQ empty -> Done. |

### 4. Complexity Deconstruction
- **Time Complexity:** `O(E log V)` (or `O(E log E)`, which is equivalent to `O(E log V)` since `E <= V^2` and `log(V^2) = 2 log V`). Each edge pushes at most one entry into the heap.
- **Auxiliary Space:** `O(V + E)` to store the adjacency list, the `dist` map, and up to `E` entries in the priority queue.
- **Output Space:** `O(1)` (returns a single integer).

### 5. What to Say Out Loud (Interview Talk Track)
> "Since all edge weights are non-negative, I'll use Dijkstra's algorithm with a min-heap keyed by `(accumulated_cost, node)`. Whenever I pop a node, if it's already in my `dist` dictionary, I skip it as a stale duplicate. Otherwise, I lock in its shortest distance and push its unvisited neighbors. At the end, if `len(dist) == n`, the answer is the maximum value in `dist`; otherwise, some node is unreachable so I return `-1`."

### 6. Idiomatic Code (Python & C#)

**Python:**
```python
import heapq


def networkDelayTime(times: list[list[int]], n: int, k: int) -> int:
    # Guard against invalid node counts.
    if n <= 0:
        return -1

    # 1. Build directed adjacency list: u -> list of (v, travel_time).
    adj = {i: [] for i in range(1, n + 1)}
    for u, v, w in times:
        adj[u].append((v, w))

    # 2. Min-heap stores (accumulated_cost, node) so Python sorts by cost first.
    pq = [(0, k)]
    dist = {}

    while pq:
        # 3. Always pop the globally cheapest unvisited frontier node.
        d, node = heapq.heappop(pq)

        # 4. Skip stale duplicate entries with a higher cost.
        if node in dist:
            continue

        # 5. Lock in the shortest path to this node.
        dist[node] = d

        # 6. Relax outgoing edges to unvisited neighbors.
        for nei, weight in adj[node]:
            if nei not in dist:
                heapq.heappush(pq, (d + weight, nei))

    # 7. Signal reached all nodes only if dist contains all n nodes.
    return max(dist.values()) if len(dist) == n else -1
```

**C#:**
```csharp
using System;
using System.Collections.Generic;
using System.Linq;

public int NetworkDelayTime(int[][] times, int n, int k)
{
    // Guard against invalid node counts.
    if (n <= 0)
        return -1;

    // 1. Build directed adjacency list: u -> list of (v, travel_time).
    var adj = new Dictionary<int, List<(int v, int w)>>();
    for (int i = 1; i <= n; i++)
        adj[i] = new List<(int, int)>();

    foreach (var t in times)
        adj[t[0]].Add((t[1], t[2]));

    // 2. .NET PriorityQueue<TElement, TPriority> orders by lowest priority (cost) first.
    var pq = new PriorityQueue<int, int>();
    pq.Enqueue(k, 0);
    var dist = new Dictionary<int, int>();

    while (pq.Count > 0)
    {
        // 3. Always pop the globally cheapest unvisited frontier node.
        pq.TryDequeue(out int node, out int d);

        // 4. Skip stale duplicate entries with a higher cost.
        if (dist.ContainsKey(node))
            continue;

        // 5. Lock in the shortest path to this node.
        dist[node] = d;

        // 6. Relax outgoing edges to unvisited neighbors.
        foreach (var (nei, weight) in adj[node])
        {
            if (!dist.ContainsKey(nei))
            {
                pq.Enqueue(nei, d + weight);
            }
        }
    }

    // 7. Signal reached all nodes only if dist contains all n nodes.
    return dist.Count == n ? dist.Values.Max() : -1;
}
```

### 7. Edge-Case Dry Runs & Gotchas
- **Single node (`n = 1, k = 1, times = []`):** Pops `(0, 1)`, `dist = {1: 0}`, `len(dist) == 1`, returns `0`.
- **Disconnected graph (`n = 2, k = 1, times = []`):** `dist` only reaches `{1: 0}`, `len(dist) != 2`, returns `-1`.
- **Skipping the stale check:** Forgetting `if node in dist: continue` causes already-finalized nodes to re-expand all their neighbors, degrading worst-case runtime.
- **Wrong tuple order in Python:** Pushing `(node, cost)` instead of `(cost, node)` sorts the heap by node ID instead of path cost!

### 🛠️ Drill Problems
- **Medium:** [LeetCode 743: Network Delay Time]
- **Hard:** [LeetCode 778: Swim in Rising Water]
