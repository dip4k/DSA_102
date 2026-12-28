# Phase 25 — Scale, Design & Advanced Signatures

> **Curriculum Phase:** 25  
> **Source Curriculum:** [`Senior_dsa_question_list.md`](../Senior_dsa_question_list.md) — Phase 25 (Problems #154–#164, 11 Problems)  
> **Topic Domain:** Scaled Stream Counters, Time-Indexed Key-Value Stores, Weighted Interval DP, 2-Coloring Graphs, Matrix DAG Memoization, Combinatorial Scheduling, and Origin-Destination Transit Aggregators  
> **Target Level:** Senior / Staff / Lead Software Engineer (Google, Meta, Netflix, Uber Signature Patterns)  
> **Languages & Runtimes:** **C# 12 / .NET 8 & 9** (Primary, concurrency-aware, zero-allocation where applicable) & **Python 3.11+** (Secondary)  
> **Target Mastery:** Bounded circular ring buffers, MVCC floor binary search, graph division transitivity, monotonic elevation DAGs, weighted interval non-overlapping DP, suffix inversion permutations, multi-calendar sweep-line gaps, 2-coloring bipartite invariants, permutation recurrence combinatorics, and dual-table transit analytics.

---

## 154. Binary Tree Right Side View (LeetCode #199)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#binary-tree` `#bfs-level-order` `#dfs-reverse-preorder` `#view-projection` `#tree-traversal` |
| **LeetCode Link** | [Binary Tree Right Side View](https://leetcode.com/problems/binary-tree-right-side-view/) |

### 1. Problem Detail & Constraints

- **Formal Statement:** Given the `root` of a binary tree, imagine yourself standing on the **right side** of it. Return an ordered list of the values of the nodes you can see ordered from top to bottom.
- **Assumptions & Contracts:**
  - An empty tree (`root == null`) returns an empty collection `[]` immediately without exception.
  - At each discrete depth level d in [0, H - 1] (where H is the height of the tree), exactly **one** node is visible from the right: the rightmost node existing at depth d.
  - A node residing on the left subtree can be visible if and only if no node exists at that same depth in the right subtree (i.e., the right subtree terminates earlier than the left subtree).
- **Key Constraints:**
  - The number of nodes in the tree is in the range [0, 100].
  - Node values satisfy -100 <= node.val <= 100.
  - Generalizes to arbitrary scales: N <= 10^5, height H <= 10^5 (skewed trees).
- **Senior Edge Cases to Defend:**
  - **Null Tree (`root == null`):** Guard clause must return an empty list without dereferencing `root`.
  - **Single Node:** `[1]` returns `[1]`.
  - **Degenerate Left-Skewed Tree (`1 -> 2 -> 3 -> null`):** No right children exist anywhere. Every left child is completely unobstructed from the right view and must be captured: `[1, 2, 3]`.
  - **Asymmetric Jagged Tree (Right Subtree Shorter Than Left Subtree):**

    ```mermaid
    %%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
    graph TD
        A1["✅ 1 (Depth 0)"] --> A2["2 (Depth 1, Shadowed)"]
        A1 --> A3["✅ 3 (Depth 1)"]
        A2 --> A4["✅ 4 (Depth 2, Visible)"]
        style A1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
        style A3 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
        style A4 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    ```

    Depth 0 sees `1`, depth 1 sees `3` (occludes `2`), depth 2 sees `4` (no node exists at depth 2 in right subtree). Result: `[1, 3, 4]`.
  - **Complete Binary Tree vs Full Tree:** Symmetric levels must strictly pick the right child.

---

### 2. Summary & Sample Input / Output

- **Conceptual Essence:** We want the single rightmost visible node at each depth level of a binary tree. You can solve this cleanly with either a **Level-Order BFS** (grabbing the last node out of each level's queue snapshot) or a **Right-First DFS** (`Root -> Right -> Left`, recording a node the very first time we reach a new depth).
- **Sample 1:**
  - **Input:** `root = [1, 2, 3, null, 5, null, 4]`
  - **Output:** `[1, 3, 4]`
  - **Diagram:**

    ```mermaid
    %%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
    graph TD
        S1_1["✅ 1 (Visible)"] --> S1_2["2 (Occluded)"]
        S1_1 --> S1_3["✅ 3 (Visible)"]
        S1_2 --> S1_5["5 (Occluded)"]
        S1_3 --> S1_4["✅ 4 (Visible)"]
        style S1_1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
        style S1_3 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
        style S1_4 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    ```

- **Sample 2 (Asymmetric Jagged):**
  - **Input:** `root = [1, 2, 3, 4]`
  - **Output:** `[1, 3, 4]`
  - **Diagram:**

    ```mermaid
    %%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
    graph TD
        S2_1["✅ 1 (Visible)"] --> S2_2["2 (Occluded)"]
        S2_1 --> S2_3["✅ 3 (Visible)"]
        S2_2 --> S2_4["✅ 4 (Unobstructed Left Leaf)"]
        style S2_1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
        style S2_3 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
        style S2_4 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    ```
- **Sample 3 (Empty Tree):**
  - **Input:** `root = []`
  - **Output:** `[]`

---

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine you and I are standing on the far right side of a mountain range with trees planted along its ridges, shining a horizontal spotlight toward the left. Any tree that has another tree standing to its east at the exact same height gets completely hidden in shadow. Only the easternmost tree at each height catches the light. To list what we see from top to bottom, we just walk down level by level and write down the first tree we spot from the right at each depth.

#### 3.2 The Naive Bottleneck & Redundant Computation
A naive approach computes `(x, y)` coordinates for every node, groups them in a hash map by depth `y`, sorts each level by horizontal offset `x`, and picks the largest `x`. That allocates extra coordinate maps and wastes `O(N log N)` time sorting nodes when the tree's own traversal order already gives us depth and left-to-right position for free.

#### 3.3 The Breakthrough Insight & Pattern Trigger
- **BFS Level Snapshot:** When we process a level of size `K` in a standard queue (enqueuing `left` then `right`), the `K`-th node we pop (`i == K - 1`) is guaranteed to be the rightmost node at that depth.
- **Right-First DFS (First-Visit Depth Rule):** If we instead walk the tree in `Root -> Right -> Left` order, `result.Count` tells us how many depth levels we have already seen. Because we always visit the right branch before the left branch, the *very first* node we visit at depth `d` is guaranteed to be the rightmost one at that depth. So we only add a node when `depth == result.Count`—any node arriving later at that same depth from the left is shadowed and skipped.
- **How to Spot This Pattern in Unseen Problems:** Whenever a tree problem asks for a "side view," "level-by-level summary" (like level averages or largest value per row), or "first/last node at each depth," immediately reach for **BFS with a frozen `levelSize`** or **depth-tracked DFS**.

#### 3.4 Cursor Semantics & Invariant Partition Architecture

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    N1["🌳 1 (Depth 0)"] --> N2["2 (Depth 1, Shadowed)"]
    N1 --> N3["✅ 3 (Depth 1, Visible)"]
    N2 --> N4["✅ 4 (Depth 2, Visible)"]
    Cam["📷 Right Camera"] -.->|"Sees 1"| N1
    Cam -.->|"Sees 3"| N3
    Cam -.->|"Sees 4"| N4
    style N1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style N3 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style N4 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style N2 fill:#eceff1,stroke:#607d8b,color:#37474f
    style Cam fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
```

- **BFS Queue Snapshot Invariant:** At depth `d`, the queue holds `[u_{d,0}, u_{d,1}, ..., u_{d,K-1}]` in strict left-to-right order. The first `K - 1` nodes are shadowed (consumed only to enqueue their children), while the final node `u_{d,K-1}` is visible from the right.

#### 3.5 State Transition Triggers & Decision Gates

**BFS Traversal:**
1. Initialize the queue with `root`. While the queue is not empty, repeat steps 2–3.
2. Snapshot the current level width: `K = queue.Count`.
3. Loop `i` from `0` to `K - 1`:
   - Dequeue `node`.
   - If `i == K - 1`, append `node.val` to `result`.
   - If `node.left` is non-null, enqueue `node.left`.
   - If `node.right` is non-null, enqueue `node.right`.

**DFS Reverse Pre-Order Traversal:**
1. Define `Recurse(node, depth)`:
   - Base case: if `node` is null, return.
   - Occlusion gate: if `depth == result.Count`, append `node.val` to `result`.
   - Priority branch: `Recurse(node.right, depth + 1)`.
   - Fallback branch: `Recurse(node.left, depth + 1)`.

#### 3.6 Concrete Step-by-Step State Trace

Given `root = [1, 2, 3, null, 5, null, 4]`:

| Step / Level | Queue Contents at Start of Level | Level Size (K) | Dequeued Nodes (i = 0 ... K-1) | Visible Node (i = K-1) | Result List State | Next Level Queue Enqueued |
| :---: | :--- | :---: | :--- | :---: | :--- | :--- |
| **Level 0** | `[1]` | 1 | i=0: Node(1) | **1** | `[1]` | `[2, 3]` |
| **Level 1** | `[2, 3]` | 2 | i=0: Node(2)<br>i=1: Node(3) | **3** | `[1, 3]` | From 2: `[5]`<br>From 3: `[4]` => [5, 4] |
| **Level 2** | `[5, 4]` | 2 | i=0: Node(5)<br>i=1: Node(4) | **4** | `[1, 3, 4]` | None (leaves) |

Final Output: `[1, 3, 4]`. Terminated in 3 level iterations visiting each of the 5 nodes exactly once.

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1: BFS Level-Order Snapshot (Industry Standard):**
  - *When to Use:* Default choice in production when tree balance is unknown or stack depth limits exist.
  - *Auxiliary Memory:* Proportional to the maximum tree width W <= ceil(N / 2).
  - *Cache Locality:* Moderate. Relies on `Queue<TreeNode>` referencing nodes in heap memory.
- **Approach 2: DFS Reverse Pre-Order (`Root -> Right -> Left`):**
  - *When to Use:* High-performance environments with well-balanced trees or when zero collection allocations (other than recursion stack) are mandated.
  - *Auxiliary Memory:* Proportional to tree height H. For balanced trees, H = O(log N), which consumes drastically less memory than BFS (O(log N) vs O(N)). For heavily skewed trees, recursion stack reaches O(N).

#### 4.2 Step-by-Step Natural Progression Flow
1. **Guard Clause:** Verify `root != null`. Return empty array or empty `List<int>`.
2. **Queue Allocation:** Instantiate `Queue<TreeNode>`. Pre-allocate result list with initial capacity (e.g., 16 or estimated height) to avoid dynamic array resizing.
3. **Loop Invariant:** Outer `while (queue.Count > 0)` drives level transitions.
4. **Snapshot Lock:** `int levelSize = queue.Count`. Never evaluate `queue.Count` inside the inner loop condition, as enqueuing child nodes mutates the count dynamically.
5. **Ingestion & Propagation:** Extract elements 0 ... levelSize - 1. The terminal element (i == levelSize - 1) joins the result.

#### 4.3 Alternative Approaches Analysis
- **DFS with Depth Hash Map:** Traverse in standard pre-order (`Root -> Left -> Right`), storing `map[depth] = node.val`. Since left is visited first and right is visited later, right overwrites left. Flaw: Unnecessary O(H) hash map allocations and hash bucket overhead. The reverse pre-order `depth == result.Count` eliminates the hash map entirely.
- **Morris Traversal Variant:** Can achieve O(1) auxiliary space by threading tree nodes, but requires complex pointer mutation and restoration, making it error-prone and unsuitable for read-only concurrent trees.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Approach | Time (Best) | Time (Avg) | Time (Worst) | Auxiliary Space | Output Space | Cache Locality | In-Place Mutability | Streaming Suitability |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. BFS Level-Order** | O(N) | O(N) | O(N) | O(W) = O(N) | O(H) | Moderate (Queue references) | Read-Only | Excellent (Level-by-level) |
| **2. DFS Reverse Pre-Order**| O(N) | O(N) | O(N) | O(H) stack | O(H) | High (Call stack frames) | Read-Only | Poor (Requires tree root) |
| **3. Coordinate Hash Map** | O(N) | O(N) | O(N) | O(N) + O(H) map | O(H) | Low (Map buckets) | Read-Only | Moderate |

---

### 5. Production Implementations (C# & Python)

```csharp
/*
 * ============================================================================
 * HEADER ANCHOR BLOCK: Problem #154 - Binary Tree Right Side View
 * ============================================================================
 * Core Pattern      : BFS Level-Order Queue Snapshot / DFS Reverse Pre-Order
 * Time Complexity   : O(N) visiting each node exactly once
 * Space Complexity  : BFS: O(W) where W is max level width (up to N/2)
 *                     DFS: O(H) where H is tree height (log N avg, N worst)
 * Selection Rule    : Default to BFS (Approach 1) for wide/skewed tree safety.
 *                     Transition to DFS (Approach 2) when minimal memory on balanced
 *                     trees is required without queue allocation.
 * Defensive Traps   : 1. Do NOT assume only right children are visible (left children
 *                        must be visible if right subtree terminates early).
 *                     2. Snapshot queue.Count into a local variable before loop.
 * ============================================================================
 */

namespace SeniorDSA.ScaleAndDesign;

/// <summary>
/// Definition for a binary tree node.
/// </summary>
public sealed class TreeNode
{
    public int val;
    public TreeNode? left;
    public TreeNode? right;

    public TreeNode(int val = 0, TreeNode? left = null, TreeNode? right = null)
    {
        this.val = val;
        this.left = left;
        this.right = right;
    }
}

public class SolutionBinaryTreeRightSideView
{
    /// <summary>
    /// Approach 1: Optimal BFS Level-Order Snapshot.
    /// Traverses the tree level-by-level, recording the terminal node of each level snapshot.
    /// </summary>
    /// <param name="root">Root of the binary tree.</param>
    /// <returns>List of visible node values from top to bottom.</returns>
    public IList<int> RightSideView(TreeNode? root)
    {
        // Guard Clause: Empty tree returns empty list immediately
        if (root == null)
        {
            return Array.Empty<int>();
        }

        var visibleNodes = new List<int>();
        var levelQueue = new Queue<TreeNode>();
        levelQueue.Enqueue(root);

        // Exploration Invariant: Each iteration processes exactly one complete horizontal level
        while (levelQueue.Count > 0)
        {
            // Critical Snapshot: Freeze level width before enqueuing child nodes
            int levelSize = levelQueue.Count;

            for (int i = 0; i < levelSize; i++)
            {
                TreeNode currentNode = levelQueue.Dequeue();

                // Decision Gate: The final element in the level queue is the rightmost visible node
                if (i == levelSize - 1)
                {
                    visibleNodes.Add(currentNode.val);
                }

                // Invariant: Enqueue left child before right child to maintain left-to-right ordering
                if (currentNode.left != null)
                {
                    levelQueue.Enqueue(currentNode.left);
                }

                if (currentNode.right != null)
                {
                    levelQueue.Enqueue(currentNode.right);
                }
            }
        }

        return visibleNodes;
    }

    /// <summary>
    /// Approach 2: Optimal DFS Right-First Traversal (Root -> Right -> Left).
    /// First-visit rule: the first node to reach a depth is the rightmost visible node.
    /// </summary>
    /// <param name="root">Root of the binary tree.</param>
    /// <returns>List of visible node values from top to bottom.</returns>
    public IList<int> RightSideViewDfs(TreeNode? root)
    {
        if (root == null)
        {
            return Array.Empty<int>();
        }

        var visibleNodes = new List<int>();
        ExploreRightFirst(root, currentDepth: 0, visibleNodes);
        return visibleNodes;
    }

    private static void ExploreRightFirst(TreeNode? node, int currentDepth, List<int> visibleNodes)
    {
        if (node == null)
        {
            return;
        }

        // First-Visit Depth Rule: If currentDepth equals visibleNodes.Count, this node is the
        // first node encountered at this depth. Because we visit Right before Left,
        // it is guaranteed to be the rightmost node at this depth.
        if (currentDepth == visibleNodes.Count)
        {
            visibleNodes.Add(node.val);
        }

        // Prioritize right subtree exploration over left subtree
        ExploreRightFirst(node.right, currentDepth + 1, visibleNodes);
        ExploreRightFirst(node.left, currentDepth + 1, visibleNodes);
    }
}
```

#### Python Implementation (3.11+)

```python
from collections import deque
from typing import Optional


class TreeNode:
    def __init__(
        self,
        val: int = 0,
        left: Optional["TreeNode"] = None,
        right: Optional["TreeNode"] = None,
    ) -> None:
        self.val = val
        self.left = left
        self.right = right


def right_side_view_bfs(root: Optional[TreeNode]) -> list[int]:
    """
    Approach 1: Optimal BFS Level-Order Snapshot.
    Time: O(N) | Auxiliary Space: O(W) where W is max level width.
    """
    if root is None:
        return []

    visible: list[int] = []
    queue: deque[TreeNode] = deque([root])

    while queue:
        # Freeze the current level width before enqueuing child nodes
        level_size = len(queue)
        for i in range(level_size):
            node = queue.popleft()
            # Only the rightmost node at this depth is unobstructed
            if i == level_size - 1:
                visible.append(node.val)
            if node.left is not None:
                queue.append(node.left)
            if node.right is not None:
                queue.append(node.right)

    return visible


def right_side_view_dfs(root: Optional[TreeNode]) -> list[int]:
    """
    Approach 2: Optimal DFS Reverse Pre-Order (Root -> Right -> Left).
    Time: O(N) | Auxiliary Space: O(H) recursion stack.
    """
    visible: list[int] = []

    def explore(node: Optional[TreeNode], depth: int) -> None:
        if node is None:
            return
        # First node to reach `depth` via Right-first traversal is the rightmost node
        if depth == len(visible):
            visible.append(node.val)
        explore(node.right, depth + 1)
        explore(node.left, depth + 1)

    explore(root, 0)
    return visible
```

---

### 6. Senior Pitfalls & Defensive Traps

1. **The "Right-Child-Only" Fallacy:**
   - *Trap:* Writing `curr = curr.right` down the tree, completely ignoring left subtrees.
   - *Failure:* On jagged trees where the left subtree extends deeper than the right subtree, all lower left nodes are dropped, returning truncated views.
   - *Defense:* Both subtrees must be traversed; occlusion is determined by depth equivalence, never by branch existence alone.
2. **Dynamic Queue Mutation in Loop Condition:**
   - *Trap:* Writing `for (int i = 0; i < queue.Count; i++)`.
   - *Failure:* `queue.Count` shifts dynamically as children are enqueued, corrupting level boundaries and mixing levels into a single pass.
   - *Defense:* Capture `int levelSize = queue.Count;` as an immutable scalar before entering the loop.
3. **Stack Overflow on Pathological Trees in DFS:**
   - *Trap:* Relying on recursive DFS in environments with N >= 10^5 on skewed trees.
   - *Failure:* Default .NET thread stack (1 MB) overflows around ~15,000 recursive frames.
   - *Defense:* For massive unbalanced trees, default to BFS or simulate DFS with an explicit heap-allocated `Stack<(TreeNode Node, int Depth)>`.
4. **Queue Garbage Collection Pressure:**
   - *Trap:* Re-instantiating queues across multiple tree queries in streaming engines.
   - *Defense:* Pre-size the queue or reuse collections across frames in high-frequency graphics pipelines.

### 7. What to Say Out Loud (Live Interview Talk Track)
> *"To see the tree from the right side, we need the rightmost node at each depth—note that a left-subtree node is still visible if the right subtree ends earlier. I can do a standard level-order BFS and snapshot `queue.Count` at the start of each level so I record only the last node popped. That visits every node once in `O(N)` time and `O(W)` space (where `W` is the max tree width), or I can use a `Root -> Right -> Left` DFS to drop space to `O(H)` on balanced trees by recording the first node I see at each depth."*

---
---

## 155. Design Hit Counter (LeetCode #362)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#system-design` `#circular-buffer` `#ring-buffer` `#queue` `#sliding-window` `#concurrency` |
| **LeetCode Link** | [Design Hit Counter](https://leetcode.com/problems/design-hit-counter/) |

### 1. Problem Detail & Constraints

- **Formal Statement:** Design a hit counter which counts the number of hits received in the past 5 minutes (i.e., the past 300 seconds). Implement the `HitCounter` class:
  - `HitCounter()`: Initializes the hit counter system.
  - `void Hit(int timestamp)`: Records a hit that happened at `timestamp` (in seconds). Several hits may arrive at the exact same timestamp.
  - `int GetHits(int timestamp)`: Returns the number of hits received in the past 5 minutes from `timestamp` (i.e., the time window [timestamp - 299, timestamp]).
- **Assumptions & Contracts:**
  - All calls arrive in chronological order (each `timestamp` is greater than or equal to the previous one: `t_1 <= t_2 <= ... <= t_k`).
  - Several hits may arrive concurrently or at the exact same second.
  - The time window is strictly 300 seconds inclusive: any hit at t_hit <= timestamp - 300 has expired and must not be counted.
- **Key Constraints:**
  - 1 <= timestamp <= 2 x 10^9.
  - Window size W = 300 seconds.
  - Up to 3 x 10^4 calls in standard LeetCode, but in Senior System Design interviews: scale to **millions of hits per second** under concurrent multi-threaded writes!
- **Senior Edge Cases to Defend:**
  - **Burst Traffic at Identical Second:** 100,000 hits arriving at timestamp = 10. Storing individual timestamps naively causes memory bloat.
  - **Dormant Gaps / Long Silence:** Hit arrives at t = 1, then silence until `GetHits(10000)`. All past hits are long expired; the counter must return `0` without iterating over thousands of empty seconds.
  - **Boundary Inclusion vs Exclusion:**
    - Hit at t = 1, query at t = 300: 300 - 1 = 299 < 300 => **Included**.
    - Hit at t = 1, query at t = 301: 301 - 1 = 300 >= 300 => **Expired**.
  - **Modulo Collision / Stale Bucket Retention:** In a fixed circular buffer of size 300, timestamp t = 1 and t = 301 both map to index 1 mod 300. If no hits occur at index 1 between t = 2 and t = 300, the bucket at index 1 still holds the old data from t = 1. The system must verify the bucket's timestamp before summing.

---

### 2. Summary & Sample Input / Output

- **Conceptual Essence:** Temporal sliding window rate aggregator. While a `Queue<int>` works for low-traffic sequential problems, production-grade systems demand a **Fixed Circular Array Ring Buffer** of size 300. By decoupling hit count from timestamp storage via two parallel 300-slot arrays (`times[300]` and `hits[300]`), memory consumption is bounded to strictly O(1) space, and `Hit` executes in O(1) time regardless of throughput.
- **Sample Execution Trace:**
  - `HitCounter counter = new HitCounter();`
  - `counter.Hit(1);`
  - `counter.Hit(2);`
  - `counter.Hit(3);`
  - `counter.GetHits(4);   // returns 3 (hits at 1, 2, 3)`
  - `counter.Hit(300);`
  - `counter.GetHits(300); // returns 4 (hits at 1, 2, 3, 300)`
  - `counter.GetHits(301); // returns 3 (hit at 1 expired because 301 - 300 = 1; window is [2, 301])`

---

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine you and I are watching a clock face with 300 second ticks—like a 5-minute roulette wheel. Every incoming hit drops a marble into the bucket at `timestamp % 300`. When the second hand comes all the way around 5 minutes later and lands on that same bucket, we dump out the old, expired marbles and start fresh with `1`. When someone asks for total hits, we just glance around the 300 buckets and add up the ones whose timestamp is still within the last 300 seconds. The wheel never grows, never shrinks, and never leaks memory.

#### 3.2 The Naive Bottleneck & Redundant Computation
- **Naive Approach 1 (Queue of Timestamps):** Storing every single hit in a `Queue<int>` works for tiny inputs, but under heavy traffic (e.g., `10^6` hits/sec), the queue balloons to hundreds of millions of entries in 5 minutes and triggers huge GC stalls when dequeuing expired hits.
- **Naive Approach 2 (Dynamic Array + Binary Search):** Appending every timestamp to a growing list leaks memory forever until the service crashes with Out-Of-Memory.

#### 3.3 The Breakthrough Insight & Pattern Trigger
- **Fixed Circular Buckets:** Because the window is fixed at `W = 300` seconds, any timestamp `T` maps to slot `idx = T % 300`.
- **Two Parallel Arrays:** Each slot `i` in `[0, 299]` stores `times[i]` (the second that bucket currently represents) and `hits[i]` (how many hits landed in that second).
  - On `Hit(t)`: if `times[idx] == t`, we increment `hits[idx]`. Otherwise, the old data is at least 300 seconds stale, so we overwrite `times[idx] = t` and reset `hits[idx] = 1`.
  - On `GetHits(t)`: we loop `i = 0..299` and sum `hits[i]` wherever `t - times[i] < 300`. Summing 300 integers takes under a microsecond.
- **How to Spot This Pattern in Unseen Problems:** Whenever a design problem asks for a **sliding-window count or rate over a fixed time window** (like rate limiters, moving averages, or trailing-N-minute metrics) and mentions **high write volume or bursty traffic at the same timestamp**, reach for a **fixed circular ring buffer** instead of a raw queue.

#### 3.4 Cursor Semantics & Invariant Partition Architecture

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    Hit["⚡ Hit(t)"] --> Mod["idx = t % 300"]
    Mod --> Check{"times["idx"] == t?"}
    Check -->|"Yes (Same sec)"| Inc["hits["idx"] += 1"]
    Check -->|"No (New epoch)"| Reset["times["idx"] = t, hits["idx"] = 1"]
    Query["🔍 GetHits(t)"] --> Scan["Scan i = 0..299"]
    Scan --> Gate{"t - times["i"] &lt; 300?"}
    Gate -->|"✅ Valid"| Sum["total += hits["i"]"]
    Gate -->|"❌ Expired"| Skip["Ignore stale bucket"]
    style Hit fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Query fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Sum fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Skip fill:#ffebee,stroke:#c62828,color:#b71c1c
```

- **Window Validity Condition:** A bucket `i` contributes to `GetHits(t)` if and only if `t - times[i] < 300`, covering the exact 300-second window `[t - 299, t]`.

#### 3.5 State Transition Triggers & Decision Gates

**Operation `Hit(timestamp)`:**
1. Compute the circular slot: `idx = timestamp % 300`.
2. If `times[idx] == timestamp`, increment `hits[idx]++` (same second).
3. Otherwise, overwrite stale epoch data: `times[idx] = timestamp` and `hits[idx] = 1`.

**Operation `GetHits(timestamp)`:**
1. Initialize `total = 0`.
2. Loop `i` from `0` to `299`: if `timestamp - times[i] < 300`, add `hits[i]` to `total`.
3. Return `total`.

#### 3.6 Concrete Step-by-Step State Trace

Trace with circular buffer of size 5 (Window W = 5 seconds):
Operations: `Hit(1)`, `Hit(2)`, `Hit(3)`, `GetHits(4)`, `Hit(6)`, `GetHits(6)`

| Step | Call | Index (`t % 5`) | `times` Array Before | `hits` Array Before | Action Taken | `times` Array After | `hits` Array After | Output |
| :---: | :--- | :---: | :--- | :--- | :--- | :--- | :--- | :---: |
| 1 | `Hit(1)` | 1 | `[0, 0, 0, 0, 0]` | `[0, 0, 0, 0, 0]` | `times[1]!=1` -> reset | `[0, 1, 0, 0, 0]` | `[0, 1, 0, 0, 0]` | — |
| 2 | `Hit(2)` | 2 | `[0, 1, 0, 0, 0]` | `[0, 1, 0, 0, 0]` | `times[2]!=2` -> reset | `[0, 1, 2, 0, 0]` | `[0, 1, 1, 0, 0]` | — |
| 3 | `Hit(3)` | 3 | `[0, 1, 2, 0, 0]` | `[0, 1, 1, 0, 0]` | `times[3]!=3` -> reset | `[0, 1, 2, 3, 0]` | `[0, 1, 1, 1, 0]` | — |
| 4 | `GetHits(4)` | — | `[0, 1, 2, 3, 0]` | `[0, 1, 1, 1, 0]` | Sum valid 4 - t < 5: slots 1, 2, 3 | Unchanged | Unchanged | **3** |
| 5 | `Hit(6)` | 1 | `[0, 1, 2, 3, 0]` | `[0, 1, 1, 1, 0]` | Slot 1 overwrite (6 != 1) | `[0, 6, 2, 3, 0]` | `[0, 1, 1, 1, 0]` | — |
| 6 | `GetHits(6)` | — | `[0, 6, 2, 3, 0]` | `[0, 1, 1, 1, 0]` | Sum valid 6 - t < 5: slot 1 (6-6=0), slot 2 (6-2=4), slot 3 (6-3=3). Slot 0 (6-0=6 >= 5). Total = 1 + 1 + 1 | Unchanged | Unchanged | **3** |

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1: Fixed Circular Array Ring Buffer (Staff Signature):**
  - *When to Use:* High-throughput systems, metrics aggregation, network telemetry, rate-limiting counters.
  - *Memory Guarantee:* Bounded strictly to 300 x 4 bytes x 2 = 2.4 KB. Guaranteed zero GC allocations.
- **Approach 2: Deque / Queue of Pairs `(timestamp, count)`:**
  - *When to Use:* Sparse traffic where events happen hours apart and window size W is dynamically configured.
  - *Drawback:* Degrades under massive high-frequency write storms.

#### 4.2 Step-by-Step Natural Progression Flow
1. **Allocate Memory:** Two fixed arrays `int[300]` for timestamps and hits.
2. **Hit Pipeline:** Map `timestamp` to slot via `% 300`. Compare stored timestamp. If match, increment count; otherwise overwrite timestamp and reset count to 1.
3. **GetHits Pipeline:** Iterate all 300 buckets. Sum `hits[i]` for all buckets where `timestamp - times[i] < 300`.
4. **Concurrency Extension:** Wrap operations in a reader-writer lock (`ReaderWriterLockSlim`) or apply striped atomic `Interlocked` operations for lock-free parallel execution.

#### 4.3 Alternative Approaches Analysis
- **Unbounded Queue:** `Queue<int>`. Dequeue elements while `timestamp - queue.Peek() >= 300`. Memory is O(N) where N is total hits in 5 minutes. Destroys server heap under traffic spikes.
- **Bucket Aggregation with ConcurrentDictionary:** High overhead per entry due to dictionary node wrapping and hash collisions. Fixed array indexed by modulo arithmetic is 100* faster.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Approach | Time (`Hit`) | Time (`GetHits`) | Auxiliary Space | Output Space | Cache Locality | In-Place Mutability | Streaming Suitability |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Circular Ring Buffer** | O(1) | O(300) = O(1) | O(300) = O(1) | O(1) | Optimal (L1 cache line array) | High (Direct mutation) | Optimal (Bounded O(1) RAM) |
| **2. Queue of Pairs** | O(1) amortized | O(K) expired | O(U) <= O(300) | O(1) | Moderate (Linked nodes) | Non-mutating | High |
| **3. Naive Queue<int>** | O(1) | O(N) expired | O(N) (Unbounded) | O(1) | Poor (Large heap allocations)| High | Dangerous (OOM risk) |

---

### 5. Production Implementations (C# & Python)

```csharp
/*
 * ============================================================================
 * HEADER ANCHOR BLOCK: Problem #155 - Design Hit Counter
 * ============================================================================
 * Core Pattern      : Fixed Circular Bucket Ring Buffer (Modulo Time Partitioning)
 * Time Complexity   : Hit() -> O(1); GetHits() -> O(W) where W = 300 => strictly O(1)
 * Space Complexity  : O(W) auxiliary space where W = 300 integers => strictly O(1)
 * Selection Rule    : Always use fixed circular array over dynamic queue in production
 *                     systems to eliminate unbounded memory growth and GC pressure.
 * Defensive Traps   : 1. Modulo collision: Must store exact timestamp in each bucket
 *                        to detect and overwrite stale data from previous 300s epochs.
 *                     2. Window boundary: Condition is (current - time < 300), NOT <= 300.
 * ============================================================================
 */

namespace SeniorDSA.ScaleAndDesign;

/// <summary>
/// Approach 1: High-Performance Bounded Memory Hit Counter.
/// Employs dual circular arrays of size 300 to achieve strict O(1) space and time.
/// </summary>
public sealed class HitCounter
{
    private const int WindowSize = 300;
    private readonly int[] _timestamps;
    private readonly int[] _hits;

    /// <summary>
    /// Initializes the circular ring buffer for 300 seconds window tracking.
    /// </summary>
    public HitCounter()
    {
        _timestamps = new int[WindowSize];
        _hits = new int[WindowSize];
    }

    /// <summary>
    /// Records a hit at the given timestamp.
    /// Operates in O(1) time with zero memory allocations.
    /// </summary>
    /// <param name="timestamp">Chronological timestamp in seconds.</param>
    public void Hit(int timestamp)
    {
        int bucketIndex = timestamp % WindowSize;

        // Invariant: Check if the bucket belongs to the current second epoch
        if (_timestamps[bucketIndex] == timestamp)
        {
            // Same second: Accumulate hit volume
            _hits[bucketIndex]++;
        }
        else
        {
            // Epoch rollover: Stale data from >= 300 seconds ago is overwritten atomically
            _timestamps[bucketIndex] = timestamp;
            _hits[bucketIndex] = 1;
        }
    }

    /// <summary>
    /// Computes total hits received within the trailing 300-second window [timestamp - 299, timestamp].
    /// Operates in strictly bounded O(300) = O(1) time.
    /// </summary>
    /// <param name="timestamp">Current evaluation timestamp in seconds.</param>
    /// <returns>Total number of valid hits.</returns>
    public int GetHits(int timestamp)
    {
        int totalHits = 0;

        // Scan all 300 buckets in contiguous L1 cache memory
        for (int i = 0; i < WindowSize; i++)
        {
            // Defensive Boundary Check: (timestamp - _timestamps[i]) must be strictly less than 300
            if (timestamp - _timestamps[i] < WindowSize)
            {
                totalHits += _hits[i];
            }
        }

        return totalHits;
    }
}

/// <summary>
/// Approach 2: Thread-Safe Concurrent Circular Ring Buffer.
/// Follow-up signature for multi-threaded distributed web microservices.
/// Uses ReaderWriterLockSlim to permit massive concurrent reads with exclusive writes.
/// </summary>
public sealed class ConcurrentHitCounter : IDisposable
{
    private const int WindowSize = 300;
    private readonly int[] _timestamps;
    private readonly int[] _hits;
    private readonly ReaderWriterLockSlim _rwLock;
    private bool _disposed;

    public ConcurrentHitCounter()
    {
        _timestamps = new int[WindowSize];
        _hits = new int[WindowSize];
        _rwLock = new ReaderWriterLockSlim(LockRecursionPolicy.NoRecursion);
    }

    public void Hit(int timestamp)
    {
        int bucketIndex = timestamp % WindowSize;

        _rwLock.EnterWriteLock();
        try
        {
            if (_timestamps[bucketIndex] == timestamp)
            {
                _hits[bucketIndex]++;
            }
            else
            {
                _timestamps[bucketIndex] = timestamp;
                _hits[bucketIndex] = 1;
            }
        }
        finally
        {
            _rwLock.ExitWriteLock();
        }
    }

    public int GetHits(int timestamp)
    {
        int totalHits = 0;

        _rwLock.EnterReadLock();
        try
        {
            for (int i = 0; i < WindowSize; i++)
            {
                if (timestamp - _timestamps[i] < WindowSize)
                {
                    totalHits += _hits[i];
                }
            }
        }
        finally
        {
            _rwLock.ExitReadLock();
        }

        return totalHits;
    }

    public void Dispose()
    {
        if (!_disposed)
        {
            _rwLock.Dispose();
            _disposed = true;
        }
    }
}
```

#### Python Implementation (3.11+)

```python
import threading


class HitCounter:
    """
    Bounded-memory 300-second circular ring buffer.
    Hit(): O(1) | GetHits(): O(300) = O(1) | Auxiliary Space: O(300) = O(1).
    """

    WINDOW_SIZE = 300

    def __init__(self) -> None:
        self._times = [0] * self.WINDOW_SIZE
        self._hits = [0] * self.WINDOW_SIZE
        self._lock = threading.Lock()

    def hit(self, timestamp: int) -> None:
        """Record a hit at `timestamp` seconds in O(1) time."""
        idx = timestamp % self.WINDOW_SIZE
        with self._lock:
            if self._times[idx] == timestamp:
                # Same second: accumulate hit volume
                self._hits[idx] += 1
            else:
                # Epoch rollover: overwrite stale bucket from >= 300s ago
                self._times[idx] = timestamp
                self._hits[idx] = 1

    def get_hits(self, timestamp: int) -> int:
        """Return total hits in [timestamp - 299, timestamp]."""
        with self._lock:
            # Strict `< WINDOW_SIZE` excludes hits at or before `timestamp - 300`
            return sum(
                self._hits[i]
                for i in range(self.WINDOW_SIZE)
                if timestamp - self._times[i] < self.WINDOW_SIZE
            )
```

---

### 6. Senior Pitfalls & Defensive Traps

1. **Modulo Collision Without Stale Epoch Check:**
   - *Trap:* Only using a single `hits[300]` array without recording `times[300]`.
   - *Failure:* If a hit occurred at t = 5, and the next query is at t = 605, index 5 still holds the count from 10 minutes ago, producing wildly inflated phantom metrics.
   - *Defense:* Always pair the count with the absolute epoch `_timestamps[idx]` to validate freshness.
2. **Window Boundary Off-by-One (`< 300` vs `<= 300`):**
   - *Trap:* Writing `if (timestamp - _timestamps[i] <= 300)`.
   - *Failure:* At t = 301, a hit recorded at t = 1 gives 301 - 1 = 300. If `<= 300` is used, the hit is counted, spanning 301 seconds rather than 300 seconds.
   - *Defense:* Strictly enforce `< 300` (timestamp - hitTime < 300).
3. **Queue Memory Exhaustion Under DDoS:**
   - *Trap:* Using `Queue<int>` in production microservices.
   - *Failure:* A DDoS attack with 500,000 hits/sec allocates 150 million queue nodes in 5 minutes, crashing the server with `OutOfMemoryException`.
   - *Defense:* Mandate fixed circular buffers where memory is structurally constant and immune to traffic volume.
4. **Lock Contention on Coarse-Grained Synchronization:**
   - *Trap:* Putting a naive `lock(this)` on both `Hit` and `GetHits`.
   - *Failure:* Reader threads block each other; throughput collapses under load.
   - *Defense:* Use `ReaderWriterLockSlim` or striped lock partitioning across independent bucket shards.

### 7. What to Say Out Loud (Live Interview Talk Track)
> *"A simple `Queue<int>` works for low traffic, but if we get millions of hits per second it will blow up memory. Since the window is fixed at 300 seconds, I'll use a fixed-size circular ring buffer of two 300-element arrays: `times[300]` and `hits[300]` indexed by `timestamp % 300`. On `Hit`, I either increment the bucket if the second matches or overwrite stale data; on `GetHits`, I sum every bucket where `timestamp - times[i] < 300`. That gives us strictly `O(1)` time and `O(1)` bounded memory, and we can add a `ReaderWriterLockSlim` if we need thread safety."*

---
---

## 156. Time Based Key-Value Store (LeetCode #981)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#binary-search` `#hash-map` `#system-design` `#timestamp-indexing` `#floor-entry` |
| **LeetCode Link** | [Time Based Key-Value Store](https://leetcode.com/problems/time-based-key-value-store/) |

### 1. Problem Detail & Constraints

- **Formal Statement:** Design a time-based key-value data structure that can store multiple values for the same key at different timestamps and retrieve the key's value at a certain timestamp. Implement the `TimeMap` class:
  - `TimeMap()`: Initializes the object.
  - `void Set(string key, string value, int timestamp)`: Stores the `key` with the `value` at the given `timestamp`.
  - `string Get(string key, int timestamp)`: Returns a value such that `set` was called previously with `timestamp_prev <= timestamp`. If multiple such values exist, return the value associated with the largest `timestamp_prev`. If no values exist matching the condition, return `""`.
- **Assumptions & Contracts:**
  - For each distinct `key`, timestamps passed to `Set` are strictly increasing: timestamp_1 < timestamp_2 < ....
  - `Get` must return the floor value (most recent prior value) relative to the queried timestamp.
  - If no timestamp exists that is <= timestamp, return the empty string `""`.
  - If the key has never been set, return `""` immediately.
- **Key Constraints:**
  - 1 <= key.Length, value.Length <= 100
  - key and value consist of lowercase English letters and digits.
  - 1 <= timestamp <= 10^7
  - At most 2 x 10^5 total calls will be made to `Set` and `Get`.
- **Senior Edge Cases to Defend:**
  - **Key Non-Existent:** Querying a key never stored must return `""` in O(1) without allocating or throwing `KeyNotFoundException`.
  - **Query Earlier than Minimum Stored Timestamp:** Key exists with timestamps [10, 20, 30]; query `Get(key, 5)` must return `""` because no entry has timestamp <= 5.
  - **Exact Match on Timestamp:** Querying timestamp matching a set operation exactly must return that exact value.
  - **Query Intermediate Timestamp:** Entries at [10, 20, 30]; query `Get(key, 25)` must return the value at 20.
  - **Query Timestamp Larger than All Entries:** Query `Get(key, 100)` must return the latest value at 30.

---

### 2. Summary & Sample Input / Output

- **Conceptual Essence:** Think of this as a versioned snapshot store. We combine a hash map `Dictionary<string, List<(int Timestamp, string Value)>>` with a **Right-Biased Binary Search**. Because `Set` calls arrive in strictly increasing timestamp order, each key's list is already sorted by time, giving us `O(1)` appends and `O(log K)` lookups.
- **Sample Execution Trace:**
  - `TimeMap timeMap = new TimeMap();`
  - `timeMap.Set("foo", "bar", 1);  // store "foo" : "bar" at t = 1`
  - `timeMap.Get("foo", 1);         // returns "bar"`
  - `timeMap.Get("foo", 3);         // returns "bar" (earliest floor is t = 1)`
  - `timeMap.Set("foo", "bar2", 4); // store "foo" : "bar2" at t = 4`
  - `timeMap.Get("foo", 4);         // returns "bar2"`
  - `timeMap.Get("foo", 5);         // returns "bar2"`
  - `timeMap.Get("foo", 0);         // returns "" (no entry <= 0)`

---

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Think of Git commit history on a single branch. Each `Set` is a new commit with an increasing timestamp. When someone calls `Get(key, timestamp)`, they are asking you and me: *"What was the latest value of this key at or before this time?"* Since the commit log for that key is already in chronological order, we don't scan backward one by one—we binary search for the newest commit whose timestamp is `<= target`.

#### 3.2 The Naive Bottleneck & Redundant Computation
- **Linear Reverse Scan (`O(K)` per read):** Walking backward from the end of the list degrades to `O(Q * K)` under heavy reads on a hot key.
- **Dense Timeline Map:** Storing a value for every single integer second up to `10^7` wastes massive memory and is completely unscalable.

#### 3.3 The Breakthrough Insight & Pattern Trigger
- **Already-Sorted History:** For any key, the list `[(t_0, v_0), (t_1, v_1), ...]` is strictly increasing in `t` by contract (`t_0 < t_1 < ...`).
- **Right-Biased Binary Search:** We want the *largest* index `mid` where `L[mid].Timestamp <= target`.
  - If `L[mid].Timestamp <= target`: `mid` is a valid answer, so save `candidateIndex = mid` and keep pushing right (`left = mid + 1`) to see if there is a newer valid entry.
  - Otherwise (`L[mid].Timestamp > target`): `mid` is too new, so shrink left (`right = mid - 1`).
  - If `candidateIndex` stays `-1`, every recorded version is newer than `target`, so return `""`.
- **How to Spot This Pattern in Unseen Problems:** Whenever a problem gives you **append-only chronological events** (timestamps, versions, stock prices, snapshots) and asks for **"the latest value at or before X,"** pair a **hash map of lists** with **upper-bound / floor binary search**.

#### 3.4 Cursor Semantics & Invariant Partition Architecture

| Index | 0 | 1 | 2 | 3 | 4 | 5 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Timestamp (`t`)** | `10` | `20` | `30` | `40` | `50` | `60` |
| **Predicate (`t <= 35`)** | `True` | `True` | **`True` (Floor)** | `False` | `False` | `False` |

**Binary Search Cursor Movement (Target = 35):**
- **Step 1:** `left = 0, right = 5` -> `mid = 2` (`t = 30 <= 35`) -> record `candidate = 2`, advance `left = 3`.
- **Step 2:** `left = 3, right = 5` -> `mid = 4` (`t = 50 > 35`) -> shrink `right = 3`.
- **Step 3:** `left = 3, right = 3` -> `mid = 3` (`t = 40 > 35`) -> shrink `right = 2`.
- **Terminate:** `left > right` -> return `list[2].Value`.

#### 3.5 State Transition Triggers & Decision Gates

**`Set(key, value, timestamp)`:**
1. Look up `key` in `_store`. If absent, allocate a new `List<(int, string)>` and insert it.
2. Append `(timestamp, value)` in `O(1)` amortized time (sorted by construction).

**`Get(key, timestamp)`:**
1. Look up `key` in `_store`. If absent or empty, return `""`.
2. Early exit gate: if `list[0].Timestamp > timestamp`, return `""`.
3. Run right-biased binary search (`left = 0, right = list.Count - 1, candidate = -1`):
   - If `list[mid].Timestamp <= timestamp`, set `candidate = mid` and `left = mid + 1`.
   - Else, set `right = mid - 1`.
4. Return `candidate == -1 ? "" : list[candidate].Value`.

#### 3.6 Concrete Step-by-Step State Trace

Given key `"stock"` with entries: `[(10, "A"), (20, "B"), (30, "C"), (40, "D")]`
Query: `Get("stock", 25)`

| Step | `left` | `right` | `mid` | `list[mid].Timestamp` | Comparison vs Target 25 | Action & Cursor Mutation | `candidate` |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- | :---: |
| **Initial** | 0 | 3 | — | — | — | — | -1 |
| **Iter 1** | 0 | 3 | 1 | 20 | 20 <= 25 => True | `candidate` <- 1, `left` <- 2 | 1 |
| **Iter 2** | 2 | 3 | 2 | 30 | 30 <= 25 => False| `right` <- 1 | 1 |
| **Exit** | 2 | 1 | — | — | `left > right` (2 > 1) | Loop terminates. Return `list[1].Value` | **1 ("B")** |

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1: `Dictionary<string, List<(int, string)>>` + Binary Search (Optimal):**
  - *When to Use:* Timestamps arrive in non-decreasing order (standard contract).
  - *Memory & Cache:* Contiguous dynamic arrays provide unbeatable L1 CPU cache locality and zero tree pointer overhead.
- **Approach 2: `Dictionary<string, SortedDictionary<int, string>>` (Red-Black Tree):**
  - *When to Use:* Timestamps may arrive **out-of-order** in distributed environments with unsynchronized clock drift.
  - *Trade-Off:* Every write costs O(log K) rebalancing and allocates individual red-black tree nodes on the heap, increasing GC pressure.

#### 4.2 Step-by-Step Natural Progression Flow
1. **Top-Level Associative Mapping:** `Dictionary<string, List<TimeEntry>>` for O(1) key lookup.
2. **Sequential Append:** Leverage contract guarantee of increasing timestamps to append in O(1).
3. **Floor Binary Search:** Implement robust boundary search using `left + (right - left) / 2` to prevent 32-bit signed integer overflow.
4. **Boundary Guard:** Verify `list[0].Timestamp <= timestamp` before launching search to short-circuit queries preceding all data.

#### 4.3 Alternative Approaches Analysis
- **`SortedList<int, string>`:** Maintains contiguous sorted array with binary search, but inserting out-of-order takes O(K) array copy operations.
- **Linear Backward Scan:** Extremely slow for old keys with long histories.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Metric | Approach 1: Dictionary + List + Binary Search | Approach 2: Dictionary + SortedDictionary (Tree) | Approach 3: Linear Backward Scan |
| :--- | :--- | :--- | :--- |
| **Time (`Set`)** | O(1) amortized | O(log K) | O(1) |
| **Time (`Get`)** | O(log K) | O(log K) | O(K) |
| **Auxiliary Space** | O(N) contiguous entries | O(N) node heap allocations | O(N) |
| **Output Space** | O(1) string reference | O(1) string reference | O(1) |
| **Cache Locality** | Optimal (Flat contiguous array) | Low (Scattered tree node pointers) | Optimal (Flat array scan) |
| **In-Place Mutability** | Append-only | Node balancing mutations | Append-only |
| **Streaming Suitability** | Optimal for chronological streams | Optimal for out-of-order streams | Degrades rapidly |

---

### 5. Production Implementations (C# & Python)

```csharp
/*
 * ============================================================================
 * HEADER ANCHOR BLOCK: Problem #156 - Time Based Key-Value Store
 * ============================================================================
 * Core Pattern      : Hash Map + Monotonic List + Right-Biased Floor Binary Search
 * Time Complexity   : Set() -> O(1) amortized append
 *                     Get() -> O(log K) where K is number of entries for that key
 * Space Complexity  : O(N) total entries across all keys
 * Selection Rule    : Preferred over Red-Black tree due to contiguous memory layout
 *                     and zero-allocation queries under strictly increasing writes.
 * Defensive Traps   : 1. Prevent int overflow: mid = left + (right - left) / 2.
 *                     2. Handle target smaller than list[0] gracefully without exceptions.
 *                     3. Return string.Empty, never null.
 * ============================================================================
 */

namespace SeniorDSA.ScaleAndDesign;

public sealed class TimeMap
{
    /// <summary>
    /// Readonly record struct representing an immutable time-stamped entry.
    /// Struct eliminates heap allocation overhead per entry.
    /// </summary>
    private readonly record struct Entry(int Timestamp, string Value);

    private readonly Dictionary<string, List<Entry>> _store;

    /// <summary>
    /// Initializes the internal time-based store with default capacity.
    /// </summary>
    public TimeMap()
    {
        _store = new Dictionary<string, List<Entry>>(StringComparer.Ordinal);
    }

    /// <summary>
    /// Stores the key and value at the specified timestamp.
    /// Contract guarantees timestamps for a given key arrive in strictly increasing order.
    /// </summary>
    public void Set(string key, string value, int timestamp)
    {
        ArgumentException.ThrowIfNullOrEmpty(key);
        ArgumentNullException.ThrowIfNull(value);

        if (!_store.TryGetValue(key, out var entries))
        {
            entries = new List<Entry>();
            _store[key] = entries;
        }

        // Invariant: Append-only operation preserves monotonic timestamp ordering
        entries.Add(new Entry(timestamp, value));
    }

    /// <summary>
    /// Retrieves the value associated with the largest timestamp_prev <= timestamp.
    /// Returns string.Empty if no such timestamp exists or key is not registered.
    /// </summary>
    public string Get(string key, int timestamp)
    {
        ArgumentException.ThrowIfNullOrEmpty(key);

        if (!_store.TryGetValue(key, out var entries) || entries.Count == 0)
        {
            return string.Empty;
        }

        // Fast Guard: Query timestamp precedes all recorded entries
        if (entries[0].Timestamp > timestamp)
        {
            return string.Empty;
        }

        // Fast Guard: Query timestamp is at or beyond the latest recorded entry
        if (entries[^1].Timestamp <= timestamp)
        {
            return entries[^1].Value;
        }

        // Right-Biased Floor Binary Search: find largest index where entries[idx].Timestamp <= timestamp
        int left = 0;
        int right = entries.Count - 1;
        int candidateIndex = -1;

        while (left <= right)
        {
            int mid = left + ((right - left) >> 1);

            if (entries[mid].Timestamp <= timestamp)
            {
                // Invariant: mid is valid; attempt to find a more recent valid entry to the right
                candidateIndex = mid;
                left = mid + 1;
            }
            else
            {
                // Invariant: mid is too new; discard right search space
                right = mid - 1;
            }
        }

        return candidateIndex != -1 ? entries[candidateIndex].Value : string.Empty;
    }
}
```

#### Python Implementation (3.11+)

```python
from collections import defaultdict


class TimeMap:
    """
    Time-indexed MVCC key-value store using per-key monotonic lists and floor binary search.
    set(): O(1) amortized | get(): O(log K) where K is versions for `key`.
    """

    def __init__(self) -> None:
        # Each key maps to a chronologically ordered list of (timestamp, value) pairs
        self._store: dict[str, list[tuple[int, str]]] = defaultdict(list)

    def set(self, key: str, value: str, timestamp: int) -> None:
        """Append a versioned value; timestamps per key are strictly increasing."""
        self._store[key].append((timestamp, value))

    def get(self, key: str, timestamp: int) -> str:
        """Return the value with the largest timestamp_prev <= timestamp, or ''."""
        entries = self._store.get(key)
        if not entries or entries[0][0] > timestamp:
            return ""

        left, right = 0, len(entries) - 1
        candidate = -1

        while left <= right:
            mid = left + (right - left) // 2
            if entries[mid][0] <= timestamp:
                # Valid floor candidate; push rightward to find the latest one
                candidate = mid
                left = mid + 1
            else:
                right = mid - 1

        return entries[candidate][1] if candidate != -1 else ""
```

---

### 6. Senior Pitfalls & Defensive Traps

1. **The Off-by-One Floor Binary Search Trap:**
   - *Trap:* Standard binary search returning `-1` on non-exact matches instead of recording `candidateIndex = mid`.
   - *Failure:* If `Set(t=10)` and `Set(t=20)` exist, calling `Get(t=15)` returns empty string rather than the valid floor value at t=10.
   - *Defense:* Implement right-biased search: whenever `Timestamp <= target`, record candidate and advance `left = mid + 1`.
2. **Memory Leaks via High Key Cardinality:**
   - *Trap:* Continuously creating new keys in microservices without eviction or TTL.
   - *Failure:* Memory grows unbounded until process memory is exhausted.
   - *Defense:* In real-world systems, combine `TimeMap` with an LRU key-eviction ledger or bounded capacity limits.
3. **Integer Overflow in Midpoint Calculation:**
   - *Trap:* Writing `(left + right) / 2`.
   - *Failure:* When `left + right > 2,147,483,647`, signed integer overflows to negative, throwing `IndexOutOfRangeException`.
   - *Defense:* Always use `left + (right - left) / 2` or `left + ((right - left) >> 1)`.
4. **Out-of-Order Distributed Writes Failure:**
   - *Trap:* Assuming network packets always arrive in timestamp order across distributed nodes.
   - *Failure:* If client clock skew causes t=90 to arrive after t=100, appending breaks the sorted order, invalidating future binary searches.
   - *Defense:* If distributed out-of-order writes are possible, use bisect insertion (`List.BinarySearch` to find insertion index) or `SortedDictionary<int, string>`.

### 7. What to Say Out Loud (Live Interview Talk Track)
> *"Because timestamps for each key arrive in strictly increasing order, I don't need a balanced tree—I can map each key to a simple dynamic list of `(timestamp, value)` pairs. That makes `Set` an `O(1)` amortized append with great cache locality. On `Get`, I run a right-biased binary search to find the largest timestamp `<= target` in `O(log K)` time, with fast guards for empty keys or timestamps before the first entry."*

---
---

## 157. Evaluate Division (LeetCode #399)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#graph` `#dfs-bfs` `#union-find` `#weighted-graph` `#path-multiplication` `#currency-arbitrage` |
| **LeetCode Link** | [Evaluate Division](https://leetcode.com/problems/evaluate-division/) |

### 1. Problem Detail & Constraints

- **Formal Statement:** You are given an array of variable pairs `equations` and an array of real numbers `values`, where `equations[i] = [Ai, Bi]` and `values[i]` represent the equation Ai / Bi = values[i]. Each Ai or Bi is a string representing a single variable. You are also given some `queries`, where `queries[j] = [Cj, Dj]` represents the j-th query where you must find the answer for Cj / Dj = ?. Return the answers to all queries. If a single answer cannot be determined, return `-1.0`.
- **Assumptions & Contracts:**
  - Input equations are mathematically valid and do not contain division by zero (values[i] > 0.0).
  - No contradictory equations exist (e.g., a/b = 2.0 and a/b = 3.0 will never co-exist).
  - The transitive property holds: if a/b = 2 and b/c = 3, then a/c = 2 x 3 = 6.
  - Reciprocal property holds: if a/b = 2, then b/a = 1 / 2 = 0.5.
  - Self-division (`a / a`) equals `1.0` **if and only if** `a` appeared in at least one input equation. If variable `x` was never mentioned in `equations`, `x / x` must return `-1.0`.
- **Key Constraints:**
  - 1 <= equations.Length <= 20
  - values.Length == equations.Length
  - 0.0 < values[i] <= 20.0
  - 1 <= queries.Length <= 100
  - `equations[i].Length == 2`, `queries[j].Length == 2`
  - Variable strings have length 1 <= len <= 5 and consist of lowercase English letters.
- **Senior Edge Cases to Defend:**
  - **Unregistered Query Variables:** Query contains a variable that never appeared in `equations` (e.g., x / a where x is unknown). Must return `-1.0` immediately.
  - **Self-Division with Unknown Variable:** Query `x / x` where `x` never appeared. Must return `-1.0`, **not** `1.0`.
  - **Disconnected Graph Components:** a/b = 2.0 and c/d = 3.0. Query a / c has no connecting path. Must return `-1.0`.
  - **Immediate Self-Division with Known Variable:** a / a where a exists in equations. Must return `1.0`.
  - **Long Transitive Chains:** a/b=2, b/c=3, c/d=4, d/e=5 => a/e = 120.0. Must accumulate products without floating-point precision degradation.

---

### 2. Summary & Sample Input / Output

- **Conceptual Essence:** Directed Weighted Graph Traversal & Transitive Path Product. Model each variable as a graph node. An equation A / B = k establishes two directed edges:
  1. Forward edge: A -> B (meaning A = k * B => A / B = k).
  2. Reciprocal edge: B -> A (meaning B / A = 1 / k).
  Evaluating C / D is equivalent to finding any simple directed path from C to D and multiplying the edge weights along the path:
  (C) / (D) = (C) / (X_1) * (X_1) / (X_2) * ... * (X_k) / (D)
- **Sample 1:**
  - **Input:** `equations = [["a","b"],["b","c"]]`, `values = [2.0, 3.0]`, `queries = [["a","c"],["b","a"],["a","e"],["a","a"],["x","x"]]`
  - **Output:** `[6.0, 0.5, -1.0, 1.0, -1.0]`
  - **Explanation:**
    - a/c = (a/b) * (b/c) = 2.0 x 3.0 = 6.0
    - b/a = 1 / (a/b) = 1 / 2.0 = 0.5
    - a/e = -1.0 (variable e does not exist)
    - a/a = 1.0 (a exists in graph)
    - x/x = -1.0 (x does not exist in graph)

---

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine you and I are working at an international currency exchange desk. A customer holds US Dollars (`USD`) and wants Japanese Yen (`JPY`). We don't have a direct `USD -> JPY` rate on the board, but we know `USD -> EUR` (`0.92`) and `EUR -> JPY` (`160.0`). By chaining those two conversions along the path, we multiply `0.92 * 160.0 = 147.2`. If there is no chain of trades connecting two currencies, no conversion exists (`-1.0`). And if someone asks for the exchange rate of Monopoly money to Monopoly money, we reject it (`-1.0`) because it isn't on our books.

#### 3.2 The Naive Bottleneck & Redundant Computation
- Running an All-Pairs Shortest Path algorithm (like Floyd-Warshall in `O(V^3)`) across all variables when only a handful of queries are asked.
- Forgetting a `visited` set during DFS/BFS, which sends the search bouncing back and forth forever between `A -> B` and `B -> A` until the call stack overflows.

#### 3.3 The Breakthrough Insight & Pattern Trigger
- **Any Simple Path Works:** Because the problem guarantees equations don't contradict each other, *any* simple path from `C` to `D` gives the exact same product. A plain DFS or BFS with a `visited` set finds the answer in `O(V + E)` per query.
- **Weighted Union-Find (for Massive Query Volume):** If `Q` is huge, we can store each node's `parent` and its ratio `weight[x] = x / parent[x]`. Path compression multiplies weights up to the root `R`, so any query `C / D` where both share root `R` is answered in `O(1)` via `weight[C] / weight[D]`.
- **How to Spot This Pattern in Unseen Problems:** Whenever a problem gives **pairwise ratios, conversion rates, or relative equations** (`A / B = k`, currency exchange, unit conversion) and asks to evaluate arbitrary pairs, model it as a **bidirectional weighted graph** (forward weight `k`, reverse weight `1 / k`) and run **DFS/BFS** or **Weighted Union-Find**.

#### 3.4 Cursor Semantics & Invariant Partition Architecture

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
graph LR
    A["📦 a"] -->|"2.0"| B["📦 b"]
    B -->|"0.5"| A
    B -->|"3.0"| C["🎯 c"]
    C -->|"0.333"| B
    style A fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style B fill:#fff8e1,stroke:#f57f17,color:#e65100
    style C fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

- **Multiplicative Path Invariant:** For query `a / c`, traversing `a -> b -> c` multiplies edge weights: `2.0 * 3.0 = 6.0`.
- **Weighted Union-Find Alternative:** Compresses `a` and `b` directly to root `c` (`weight[b] = 3.0`, `weight[a] = 6.0`), answering `a / b` in `O(1)` via `weight[a] / weight[b] = 6.0 / 3.0 = 2.0`.

#### 3.5 State Transition Triggers & Decision Gates

**Per Query `(src, dst)`:**
1. **Verification Gate:** If `src` or `dst` is absent from the graph, return `-1.0`.
2. **Identity Gate:** If `src == dst`, return `1.0`.
3. **Search Initialization:** Create `visited = new HashSet<string>()`.
4. **Recursive `DFS(curr, target, runningProduct)`:**
   - If `curr == target`, return `runningProduct`.
   - Mark `curr` in `visited`.
   - For each `(neighbor, edgeWeight)` of `curr`: if unvisited, recurse with `runningProduct * edgeWeight`; return the first result `!= -1.0`.
   - Return `-1.0` if no path reaches `target`.

#### 3.6 Concrete Step-by-Step State Trace

Given graph from a/b = 2.0, b/c = 3.0. Query: a / c

| Call Depth | Current Node (`curr`) | Target Node (`target`) | Running Product | Visited Set | Neighbors Inspected | Action & Decision | Return Value |
| :---: | :---: | :---: | :---: | :--- | :--- | :--- | :---: |
| **Depth 1** | `"a"` | `"c"` | 1.0 | `{"a"}` | `("b", 2.0)` | Unvisited -> Recurse Depth 2 | **6.0** |
| **Depth 2** | `"b"` | `"c"` | 1.0 x 2.0 = 2.0 | `{"a", "b"}` | `("a", 0.5)`<br>`("c", 3.0)` | `"a"` already visited -> skip.<br>`"c"` unvisited -> Recurse Depth 3 | **6.0** |
| **Depth 3** | `"c"` | `"c"` | 2.0 x 3.0 = 6.0 | `{"a", "b", "c"}` | None | **Hit Target!** `curr == target` | **6.0** |

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1: Graph Adjacency List + DFS (Interview Gold Standard):**
  - *When to Use:* Small to moderate query volume (Q <= 100), fast implementation speed, easy to reason about cycle prevention.
  - *Complexity:* Graph construction is O(E); each query takes O(V + E) in the worst case.
- **Approach 2: Weighted Disjoint Set Union (Staff / Scale Signature):**
  - *When to Use:* Massive query volumes (Q >= 10^5) where queries far outnumber equations.
  - *Complexity:* Construction O(E * alpha(V)); queries execute in O(alpha(V)) ~ O(1) time!

#### 4.2 Step-by-Step Natural Progression Flow
1. **Graph Scaffolding:** Build `Dictionary<string, List<(string Neighbor, double Weight)>>`.
2. **Bidirectional Ingestion:** For each equation (u, v, w), insert forward (v, w) and reverse (u, 1.0 / w).
3. **Query Engine:** Loop through queries. Validate existence of both nodes in the dictionary keys.
4. **Traversal & Cycle Shield:** Use `HashSet<string>` to track visited nodes during DFS to prevent cycling back through reciprocal edges.
5. **Output Matrix:** Collect doubles into `double[]` output array.

#### 4.3 Alternative Approaches Analysis
- **Floyd-Warshall (O(V^3)):** Computes all-pairs products. Inefficient when V is large or queries are few.
- **BFS (Breadth-First Search):** Equivalent asymptotic time to DFS. Finds shortest path in edge count, but because equations are mathematically consistent, edge count doesn't alter the product. DFS uses less memory overhead on sparse graphs.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Approach | Time (Build) | Time (Per Query) | Auxiliary Space | Output Space | Cache Locality | Streaming Suitability |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Graph + DFS** | O(E) | O(V + E) | O(V + E) graph | O(Q) doubles | Moderate (Hash map buckets) | Excellent |
| **2. Weighted Union-Find** | O(E alpha(V)) | O(alpha(V)) ~ O(1) | O(V) DSU maps | O(Q) doubles | High (Flat indexable arrays) | Optimal for online queries |
| **3. Floyd-Warshall** | O(V^3) | O(1) | O(V^2) dense matrix | O(Q) doubles | Optimal (2D array) | Unusable for dynamic graphs |

---

### 5. Production Implementations (C# & Python)

```csharp
/*
 * ============================================================================
 * HEADER ANCHOR BLOCK: Problem #157 - Evaluate Division
 * ============================================================================
 * Core Pattern      : Directed Weighted Graph + DFS Path Multiplication
 * Time Complexity   : Construction: O(E) where E = equations.Count
 *                     Query: O(Q * (V + E)) where Q = queries.Count
 * Space Complexity  : O(V + E) auxiliary space for graph representation
 * Selection Rule    : Default to DFS (Approach 1) for interview clarity and correctness.
 *                     Transition to Weighted DSU (Approach 2) when query volume Q >> E.
 * Defensive Traps   : 1. x / x where x was NEVER in equations MUST return -1.0, not 1.0.
 *                     2. Always register reciprocal edge with 1.0 / weight.
 *                     3. Guard against infinite cycles via HashSet visited tracking.
 * ============================================================================
 */

namespace SeniorDSA.ScaleAndDesign;

public class SolutionEvaluateDivision
{
    /// <summary>
    /// Approach 1: Graph Adjacency List with Recursive DFS.
    /// Builds a directed weighted graph and explores simple paths to evaluate transitive quotients.
    /// </summary>
    public double[] CalcEquation(
        IList<IList<string>> equations, 
        double[] values, 
        IList<IList<string>> queries)
    {
        // Guard Clauses
        if (equations == null || values == null || queries == null || equations.Count != values.Length)
        {
            throw new ArgumentException("Invalid equation or query parameters.");
        }

        // Build Adjacency Graph: node -> list of (neighbor, weight)
        var graph = new Dictionary<string, List<(string Neighbor, double Weight)>>(StringComparer.Ordinal);

        for (int i = 0; i < equations.Count; i++)
        {
            string u = equations[i][0];
            string v = equations[i][1];
            double weight = values[i];

            if (!graph.TryGetValue(u, out var uNeighbors))
            {
                uNeighbors = new List<(string, double)>();
                graph[u] = uNeighbors;
            }

            if (!graph.TryGetValue(v, out var vNeighbors))
            {
                vNeighbors = new List<(string, double)>();
                graph[v] = vNeighbors;
            }

            // Invariant: Division u / v = w implies v / u = 1.0 / w
            uNeighbors.Add((v, weight));
            vNeighbors.Add((u, 1.0 / weight));
        }

        double[] results = new double[queries.Count];

        for (int i = 0; i < queries.Count; i++)
        {
            string dividend = queries[i][0];
            string divisor = queries[i][1];

            // Decision Gate 1: If either variable was never observed, calculation is impossible
            if (!graph.ContainsKey(dividend) || !graph.ContainsKey(divisor))
            {
                results[i] = -1.0;
                continue;
            }

            // Decision Gate 2: Self-division for known variables
            if (string.Equals(dividend, divisor, StringComparison.Ordinal))
            {
                results[i] = 1.0;
                continue;
            }

            // Decision Gate 3: Explore graph for transitive path product
            var visited = new HashSet<string>(StringComparer.Ordinal);
            results[i] = DfsMultiply(dividend, divisor, 1.0, visited, graph);
        }

        return results;
    }

    private static double DfsMultiply(
        string current, 
        string target, 
        double runningProduct, 
        HashSet<string> visited, 
        Dictionary<string, List<(string Neighbor, double Weight)>> graph)
    {
        // Terminal Base Case: Target node reached
        if (string.Equals(current, target, StringComparison.Ordinal))
        {
            return runningProduct;
        }

        visited.Add(current);

        foreach (var (neighbor, edgeWeight) in graph[current])
        {
            if (!visited.Contains(neighbor))
            {
                double pathResult = DfsMultiply(neighbor, target, runningProduct * edgeWeight, visited, graph);
                
                // If a valid path was found downstream, propagate it immediately
                if (pathResult != -1.0)
                {
                    return pathResult;
                }
            }
        }

        // Dead end: No path from current to target
        return -1.0;
    }
}

/// <summary>
/// Approach 2: Weighted Disjoint Set Union (Union-Find with Multiplicative Weights).
/// Staff-level signature optimizing query response time to O(alpha(V)) ~ O(1).
/// </summary>
public sealed class SolutionEvaluateDivisionUnionFind
{
    private sealed class WeightedDSU
    {
        private readonly Dictionary<string, string> _parent = new(StringComparer.Ordinal);
        private readonly Dictionary<string, double> _ratioToParent = new(StringComparer.Ordinal);

        public void Register(string x)
        {
            if (!_parent.ContainsKey(x))
            {
                _parent[x] = x;
                _ratioToParent[x] = 1.0;
            }
        }

        public bool Contains(string x) => _parent.ContainsKey(x);

        /// <summary>
        /// Finds the component root while performing multiplicative path compression.
        /// Invariant: ratioToParent[x] maintains the exact ratio (x / root).
        /// </summary>
        public string Find(string x)
        {
            if (_parent[x] != x)
            {
                string originalParent = _parent[x];
                string root = Find(originalParent);

                // Multiplicative Path Compression: (x / root) = (x / parent) * (parent / root)
                _ratioToParent[x] *= _ratioToParent[originalParent];
                _parent[x] = root;
            }

            return _parent[x];
        }

        /// <summary>
        /// Merges sets containing x and y such that x / y = value.
        /// </summary>
        public void Union(string x, string y, double value)
        {
            Register(x);
            Register(y);

            string rootX = Find(x);
            string rootY = Find(y);

            if (!string.Equals(rootX, rootY, StringComparison.Ordinal))
            {
                // Connect rootX -> rootY
                // We know: x = rootX * ratio[x]  => rootX = x / ratio[x]
                //          y = rootY * ratio[y]  => rootY = y / ratio[y]
                // Given: x / y = value
                // Ratio rootX / rootY = (x / ratio[x]) / (y / ratio[y]) = (x / y) * (ratio[y] / ratio[x])
                //                     = value * ratio[y] / ratio[x]
                _parent[rootX] = rootY;
                _ratioToParent[rootX] = value * _ratioToParent[y] / _ratioToParent[x];
            }
        }

        public double Query(string x, string y)
        {
            if (!Contains(x) || !Contains(y))
            {
                return -1.0;
            }

            string rootX = Find(x);
            string rootY = Find(y);

            if (!string.Equals(rootX, rootY, StringComparison.Ordinal))
            {
                return -1.0; // Different connected components
            }

            // Both share root R: (x / R) / (y / R) = x / y
            return _ratioToParent[x] / _ratioToParent[y];
        }
    }

    public double[] CalcEquation(
        IList<IList<string>> equations, 
        double[] values, 
        IList<IList<string>> queries)
    {
        var dsu = new WeightedDSU();

        for (int i = 0; i < equations.Count; i++)
        {
            dsu.Union(equations[i][0], equations[i][1], values[i]);
        }

        double[] results = new double[queries.Count];
        for (int i = 0; i < queries.Count; i++)
        {
            results[i] = dsu.Query(queries[i][0], queries[i][1]);
        }

        return results;
    }
}
```

#### Python Implementation (3.11+)

```python
from collections import defaultdict


def calc_equation(
    equations: list[list[str]],
    values: list[float],
    queries: list[list[str]],
) -> list[float]:
    """
    Weighted Directed Graph + DFS Path Product.
    Time: O(Q * (V + E)) | Auxiliary Space: O(V + E).
    """
    graph: dict[str, list[tuple[str, float]]] = defaultdict(list)

    # Build bidirectional weighted graph: u/v = w implies v/u = 1/w
    for (u, v), w in zip(equations, values):
        graph[u].append((v, w))
        graph[v].append((u, 1.0 / w))

    def dfs(curr: str, target: str, acc: float, visited: set[str]) -> float:
        if curr == target:
            return acc
        visited.add(curr)
        for nxt, weight in graph[curr]:
            if nxt not in visited:
                res = dfs(nxt, target, acc * weight, visited)
                if res != -1.0:
                    return res
        return -1.0

    results: list[float] = []
    for src, dst in queries:
        if src not in graph or dst not in graph:
            # Unknown variables cannot be evaluated even if src == dst
            results.append(-1.0)
        elif src == dst:
            results.append(1.0)
        else:
            results.append(dfs(src, dst, 1.0, set()))

    return results
```

---

### 6. Senior Pitfalls & Defensive Traps

1. **The Unseen Variable Reflexive Trap (x / x):**
   - *Trap:* Writing `if (dividend == divisor) return 1.0;` before checking if `graph.ContainsKey(dividend)`.
   - *Failure:* If query asks for `["unknown", "unknown"]`, returning `1.0` directly violates the contract. Must return `-1.0`.
   - *Defense:* Always verify existence in the graph ledger *prior* to returning the reflexive `1.0`.
2. **Missing `visited` Set in DFS (Infinite Loop):**
   - *Trap:* Forgetting to maintain `HashSet<string> visited`.
   - *Failure:* Since edges are bidirectional (a -> b and b -> a), DFS bounces infinitely between a and b, throwing a fatal `StackOverflowException`.
   - *Defense:* Mark each node in `visited` immediately upon entry; only recurse on unvisited neighbors.
3. **Floating Point Underflow / Division by Zero:**
   - *Trap:* Storing `0.0` or unchecked reciprocal `1.0 / weight`.
   - *Failure:* While constraints guarantee values[i] > 0, defensive enterprise code must validate `weight > 1e-9` before computing reciprocal to avoid `double.PositiveInfinity` or `NaN`.
4. **Weighted DSU Multiplicative Inversion Error:**
   - *Trap:* Incorrectly calculating `_ratioToParent[rootX]` during `Union(x, y, val)`.
   - *Failure:* Inverting the fraction leads to reciprocal answers (`0.5` instead of `2.0`).
   - *Defense:* Derive the algebra explicitly: `rootX / rootY = (x / y) * (y / rootY) / (x / rootX) = val * ratio[y] / ratio[x]`.

### 7. What to Say Out Loud (Live Interview Talk Track)
> *"I'll model each variable as a node in a weighted directed graph: `A / B = k` gives an edge `A -> B` with weight `k` and a reverse edge `B -> A` with weight `1 / k`. To answer a query `C / D`, I first check that both variables actually exist in the graph—so an unknown `x / x` returns `-1.0`, not `1.0`—and then run a DFS with a `visited` set multiplying edge weights along the path in `O(V + E)` per query. If query volume were huge, we could upgrade to Weighted Union-Find for `O(1)` amortized queries."*

---
---

## 158. Longest Increasing Path in a Matrix (LeetCode #329)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🔴 Hard |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#graph` `#matrix-dfs` `#memoization` `#topological-sort` `#dag` `#dynamic-programming` |
| **LeetCode Link** | [Longest Increasing Path in a Matrix](https://leetcode.com/problems/longest-increasing-path-in-a-matrix/) |

### 1. Problem Detail & Constraints

- **Formal Statement:** Given an m x n integers matrix `matrix`, return the length of the **longest increasing path** in `matrix`. From each cell, you can either move in four directions: up, down, left, or right. You **may not** move diagonally or move outside the boundary (i.e., wrap-around is not allowed).
- **Assumptions & Contracts:**
  - A valid path must be **strictly increasing**: matrix[r_k+1][c_k+1] > matrix[r_k][c_k].
  - The path length is measured as the **number of cells** visited (a single cell has path length 1).
  - Cells cannot be revisited along the same path because strict monotonicity mathematically precludes cycles.
- **Key Constraints:**
  - m == matrix.Length
  - n == matrix[i].Length
  - 1 <= m, n <= 200
  - 0 <= matrix[i][j] <= 2^31 - 1
  - Total cells M x N <= 40,000.
- **Senior Edge Cases to Defend:**
  - **Single Element Matrix (1 x 1):** `[[7]]` returns `1`.
  - **All Elements Identical:** `[[5, 5], [5, 5]]`. No strictly increasing moves exist from any cell. Maximum path length is `1`.
  - **Monotonic Snake / Spiral:** A matrix where cells increase sequentially from 1 to M x N along a snake path. Must return M x N = 40,000 without encountering stack overflow.
  - **Isolated Peaks and Valleys:** Cells surrounded on all 4 sides by smaller or equal elements (local maxima) must evaluate to base length 1.

---

### 2. Summary & Sample Input / Output

- **Conceptual Essence:** Directed Acyclic Graph (DAG) Longest Path via Dynamic Programming with Memoization. The strict inequality (matrix[next] > matrix[curr]) guarantees that no directed cycles can ever exist. Every matrix cell represents a DAG vertex with at most 4 outgoing directed edges. The problem reduces to finding the diameter (longest path) in a DAG, solved in optimal O(M x N) time via **Top-Down DFS + 2D Memoization** or **Bottom-Up Kahn's Topological Sort**.
- **Sample 1:**
  - **Input:**
    ```text
    matrix = [
      [9, 9, 4],
      [6, 6, 8],
      [2, 1, 1]
    ]
    ```
  - **Output:** `4`
  - **Explanation:** The longest increasing path is `[1, 2, 6, 9]`. (Moving: (2, 1) -> (2, 0) -> (1, 0) -> (0, 0)).
- **Sample 2:**
  - **Input:**
    ```text
    matrix = [
      [3, 4, 5],
      [3, 2, 6],
      [2, 2, 1]
    ]
    ```
  - **Output:** `4`
  - **Explanation:** Longest path is `[3, 4, 5, 6]`. Moving diagonally is forbidden.

---

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine you and I are hiking on a mountain grid. Our one rule is that every step must go *strictly uphill*. Because you can only climb higher, you can never loop back to a spot you already stood on—walking in circles is impossible. That means the longest uphill trail starting from any cell `(r, c)` never changes. Once we figure out the best trail from a cell, we write that number on our map (`memo[r, c]`) so any lower trail that reaches it later can just read the cached number in `O(1)` instead of re-climbing the peak.

#### 3.2 The Naive Bottleneck & Redundant Computation
- **Unmemoized Brute Force DFS:** Re-exploring overlapping uphill paths from scratch takes `O(4^(M * N))` time and hits Time Limit Exceeded immediately on a `200 x 200` grid.
- **Redundant Visited Tracking:** Allocating a `bool[m, n] visited` array is unnecessary because strictly increasing values already make cycles impossible.

#### 3.3 The Breakthrough Insight & Pattern Trigger
- **Why No Cycles Can Exist (One-Way Uphill Graph):** Every valid move goes from a cell to a neighbor with a **strictly larger** value (`matrix[nr][nc] > matrix[r][c]`). Since values strictly increase along every step, you can never return to an earlier cell, making the grid an implicit Directed Acyclic Graph (DAG).
- **Caching the Best Sub-Path:** The longest path starting at `(r, c)` is simply `1 + max(best path from any strictly larger neighbor)`—or `1` if no neighbor is larger. Caching each cell in `memo[r, c]` ensures every cell and its 4 edges are evaluated at most once, giving `O(M * N)` total time.
- **How to Spot This Pattern in Unseen Problems:** Whenever a grid or graph problem enforces a **strictly increasing (or decreasing) move rule** and asks for the **longest path or total number of paths**, cycles are impossible—skip the `visited` set and use **Top-Down Memoized DFS** (or **Kahn's Topological Sort** if recursion depth is a concern).

#### 3.4 Cursor Semantics & Invariant Partition Architecture

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    C1["🟢 (2,1) val=1"] -->|"⬆️"| C2["(2,0) val=2"]
    C2 -->|"⬆️"| C6["(1,0) val=6"]
    C6 -->|"⬆️"| C9["🎯 (0,0) val=9"]
    C1B["(2,2) val=1"] -->|"⬆️"| C8["(1,2) val=8"]
    style C1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style C2 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style C6 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style C9 fill:#fff8e1,stroke:#f57f17,color:#e65100
```

- **Memoization State Transition:** `memo[r, c] == 0` marks an unvisited cell; `memo[r, c] > 0` marks a settled cell whose longest increasing path is immutable. Because edges only point to strictly greater values, cycles are impossible.

#### 3.5 State Transition Triggers & Decision Gates

**Function `ComputeLIP(r, c)`:**
1. **Memoization Hit Gate:** If `memo[r, c] > 0`, return `memo[r, c]`.
2. **Base Potential:** Initialize `maxPath = 1` (every cell is a valid path of length 1).
3. **4-Directional Exploration:** For each neighbor `(nr, nc)` in `[(-1, 0), (1, 0), (0, -1), (0, 1)]`:
   - If `(nr, nc)` is in bounds and `matrix[nr][nc] > matrix[r][c]`, compute `1 + ComputeLIP(nr, nc)` and update `maxPath`.
4. **Settle State:** Store `memo[r, c] = maxPath` and return `maxPath`.

#### 3.6 Concrete Step-by-Step State Trace

Given matrix 3 x 3:
```text
[9, 9, 4]
[6, 6, 8]
[2, 1, 1]
```
Tracing evaluation from cell (0, 0) = 9:
1. Dfs(0, 0) [val 9]: All neighbors are <= 9 (9 not> 9, 6 not> 9). No valid moves. `memo[0, 0] = 1`.
2. Dfs(1, 0) [val 6]: Valid neighbor (0, 0) has val 9. 1 + memo[0, 0] = 1 + 1 = 2. `memo[1, 0] = 2`.
3. Dfs(2, 0) [val 2]: Valid neighbor (1, 0) has val 6. 1 + memo[1, 0] = 1 + 2 = 3. `memo[2, 0] = 3`.
4. Dfs(2, 1) [val 1]: Valid neighbor (2, 0) has val 2. 1 + memo[2, 0] = 1 + 3 = 4. `memo[2, 1] = 4`.

Final `memo` matrix populated during full grid iteration:
```text
memo = [
  [1, 1, 2],
  [2, 2, 1],
  [3, 4, 2]
]
```
Global Maximum: max_(r, c) memo[r, c] = 4.

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1: Top-Down DFS with 2D Memoization Table (Gold Standard):**
  - *When to Use:* Default choice in technical interviews. Minimal boilerplate, highly intuitive, zero graph building overhead.
  - *Memory:* O(M x N) memo table + call stack.
- **Approach 2: Bottom-Up Kahn's Topological Sort (Staff Alternative):**
  - *When to Use:* Environments where recursion depth is strictly constrained (e.g., embedded systems, deep call stack prevention) or when parallel wavefront execution is desired.
  - *Mechanism:* Calculate out-degrees of all cells (count of larger neighbors). Cells with out-degree 0 are local peaks (leaves). Peel leaves level-by-level using a queue. Number of queue peeling layers is the longest path length!

#### 4.2 Step-by-Step Natural Progression Flow
1. **Dimension Verification:** Check for null or empty rows/columns.
2. **Memo Matrix Initialization:** Allocate `int[m, n] memo`. In C#, integer arrays default to `0`, which perfectly encodes the "uncomputed" state since all valid paths have length >= 1.
3. **Global Scan:** Iterate r in [0, m - 1] and c in [0, n - 1]. Call Dfs(r, c) and track `Math.Max(globalMax, Dfs(r, c))`.
4. **Boundary & Strict Monotonicity Guards:** Within DFS, check bounds 0 <= nr < m and 0 <= nc < n and condition matrix[nr][nc] > matrix[r][c].

#### 4.3 Alternative Approaches Analysis
- **Dynamic Programming by Value Sorting:** Sort all M x N cells by value in O(M N log(M N)) time. Iterate cells in descending order of value, relaxing neighbor paths. Flaw: The sorting step adds an unnecessary O(M N log(M N)) time penalty; DFS + memoization solves it in pure linear O(M N) time.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Approach | Time (Best) | Time (Avg) | Time (Worst) | Auxiliary Space | Output Space | Cache Locality | Streaming Suitability |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Memoized DFS** | O(M N) | O(M N) | O(M N) | O(M N) memo + stack | O(1) | High (Direct 2D array indexing) | Poor (Requires static matrix) |
| **2. Kahn's Topological Sort** | O(M N) | O(M N) | O(M N) | O(M N) degrees + queue | O(1) | Moderate (Queue traversal) | Poor |
| **3. Coordinate Value Sort**| O(M N log(M N)) | O(M N log(M N)) | O(M N log(M N)) | O(M N) sorted list | O(1) | Low (Indirect coordinate access)| Poor |

---

### 5. Production Implementations (C# & Python)

```csharp
/*
 * ============================================================================
 * HEADER ANCHOR BLOCK: Problem #158 - Longest Increasing Path in a Matrix
 * ============================================================================
 * Core Pattern      : Implicit DAG Top-Down DFS with 2D Tabular Memoization
 * Time Complexity   : O(M * N) visiting each state and edge at most once
 * Space Complexity  : O(M * N) auxiliary space for memo matrix + recursion stack
 * Selection Rule    : Preferred over unmemoized DFS (O(4^(M*N)) TLE) and value sorting
 *                     (O(MN log MN)). Zero visited array needed due to strict DAG property.
 * Defensive Traps   : 1. Strict inequality: Must be matrix[nr][nc] > matrix[r][c], NOT >=.
 *                     2. Base path length is 1, not 0 (a single cell is a path of length 1).
 *                     3. Do not allocate visited matrix (strict monotonicity prevents cycles).
 * ============================================================================
 */

namespace SeniorDSA.ScaleAndDesign;

public class SolutionLongestIncreasingPath
{
    // Cardinal Direction Vectors: Up, Down, Left, Right
    private static readonly int[] RowDelta = { -1, 1, 0, 0 };
    private static readonly int[] ColDelta = { 0, 0, -1, 1 };

    /// <summary>
    /// Computes the length of the longest strictly increasing path in the given matrix.
    /// Operates in optimal O(M * N) time and O(M * N) space.
    /// </summary>
    /// <param name="matrix">2D rectangular grid of integers.</param>
    /// <returns>Maximum path length.</returns>
    public int LongestIncreasingPath(int[][] matrix)
    {
        // Guard Clauses
        if (matrix == null || matrix.Length == 0 || matrix[0].Length == 0)
        {
            return 0;
        }

        int rows = matrix.Length;
        int cols = matrix[0].Length;

        // Memoization Table: memo[r, c] stores the longest increasing path starting at (r, c)
        // Default initialized to 0, representing unvisited states.
        int[,] memo = new int[rows, cols];
        int globalMaxPath = 0;

        // Traversal Invariant: Scan every cell as a prospective path head
        for (int r = 0; r < rows; r++)
        {
            for (int c = 0; c < cols; c++)
            {
                int currentPathLength = ComputeLongestPathFrom(r, c, matrix, memo, rows, cols);
                if (currentPathLength > globalMaxPath)
                {
                    globalMaxPath = currentPathLength;
                }
            }
        }

        return globalMaxPath;
    }

    /// <summary>
    /// Recursive DFS with memoization. Returns the longest strictly increasing path starting at (r, c).
    /// </summary>
    private static int ComputeLongestPathFrom(
        int r, 
        int c, 
        int[][] matrix, 
        int[,] memo, 
        int rows, 
        int cols)
    {
        // Decision Gate 1: Memoization Hit (State already computed)
        if (memo[r, c] != 0)
        {
            return memo[r, c];
        }

        // Base Potential: A singleton cell with no valid increasing neighbors has length 1
        int maxSubPath = 1;
        int currentVal = matrix[r][c];

        // Decision Gate 2: Explore 4 cardinal adjacent neighbors
        for (int d = 0; d < 4; d++)
        {
            int nr = r + RowDelta[d];
            int nc = c + ColDelta[d];

            // Boundary & Strict Monotonicity Guard
            // Invariant: Only step into cells with strictly greater elevation
            if (nr >= 0 && nr < rows && nc >= 0 && nc < cols && matrix[nr][nc] > currentVal)
            {
                int candidatePath = 1 + ComputeLongestPathFrom(nr, nc, matrix, memo, rows, cols);
                if (candidatePath > maxSubPath)
                {
                    maxSubPath = candidatePath;
                }
            }
        }

        // State Settlement: Cache optimal result before returning
        memo[r, c] = maxSubPath;
        return maxSubPath;
    }
}

/// <summary>
/// Approach 2: Bottom-Up Kahn's Topological Sort (Out-Degree Wavefront Peeling).
/// Eliminates recursion call stack entirely for environments with restricted stack limits.
/// </summary>
public sealed class SolutionLongestIncreasingPathTopological
{
    private static readonly int[] RowDelta = { -1, 1, 0, 0 };
    private static readonly int[] ColDelta = { 0, 0, -1, 1 };

    public int LongestIncreasingPath(int[][] matrix)
    {
        if (matrix == null || matrix.Length == 0 || matrix[0].Length == 0)
        {
            return 0;
        }

        int rows = matrix.Length;
        int cols = matrix[0].Length;

        // Out-degree matrix: number of adjacent cells with strictly greater values
        int[,] outDegree = new int[rows, cols];

        for (int r = 0; r < rows; r++)
        {
            for (int c = 0; c < cols; c++)
            {
                int currentVal = matrix[r][c];
                for (int d = 0; d < 4; d++)
                {
                    int nr = r + RowDelta[d];
                    int nc = c + ColDelta[d];
                    if (nr >= 0 && nr < rows && nc >= 0 && nc < cols && matrix[nr][nc] > currentVal)
                    {
                        outDegree[r, c]++;
                    }
                }
            }
        }

        // Enqueue all leaves (cells with out-degree 0: local maximums)
        var queue = new Queue<(int Row, int Col)>();
        for (int r = 0; r < rows; r++)
        {
            for (int c = 0; c < cols; c++)
            {
                if (outDegree[r, c] == 0)
                {
                    queue.Enqueue((r, c));
                }
            }
        }

        int pathLength = 0;

        // Peel DAG levels backward from peaks to valleys
        while (queue.Count > 0)
        {
            pathLength++;
            int levelSize = queue.Count;

            for (int i = 0; i < levelSize; i++)
            {
                var (r, c) = queue.Dequeue();
                int currentVal = matrix[r][c];

                // Check cells that could step into (r, c): strictly smaller neighbors
                for (int d = 0; d < 4; d++)
                {
                    int nr = r + RowDelta[d];
                    int nc = c + ColDelta[d];

                    if (nr >= 0 && nr < rows && nc >= 0 && nc < cols && matrix[nr][nc] < currentVal)
                    {
                        outDegree[nr, nc]--;
                        if (outDegree[nr, nc] == 0)
                        {
                            queue.Enqueue((nr, nc));
                        }
                    }
                }
            }
        }

        return pathLength;
    }
}
```

#### Python Implementation (3.11+)

```python
from functools import lru_cache


def longest_increasing_path(matrix: list[list[int]]) -> int:
    """
    Implicit DAG + Top-Down Memoized DFS.
    Time: O(M * N) | Auxiliary Space: O(M * N).
    """
    if not matrix or not matrix[0]:
        return 0

    rows, cols = len(matrix), len(matrix[0])
    directions = ((-1, 0), (1, 0), (0, -1), (0, 1))

    @lru_cache(maxsize=None)
    def dfs(r: int, c: int) -> int:
        best = 1
        curr_val = matrix[r][c]
        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            # Strictly increasing condition guarantees a DAG (no cycles, no visited set needed)
            if 0 <= nr < rows and 0 <= nc < cols and matrix[nr][nc] > curr_val:
                best = max(best, 1 + dfs(nr, nc))
        return best

    return max(dfs(r, c) for r in range(rows) for c in range(cols))
```

---

### 6. Senior Pitfalls & Defensive Traps

1. **The Redundant `visited` Matrix Bug:**
   - *Trap:* Adding a `bool[,] visited` array to prevent cycles.
   - *Failure:* If cell A visits cell B, marking B as visited prevents another path from traversing B, prematurely aborting optimal longer paths. Unmarking B upon return degrades runtime back to exponential O(4^MN).
   - *Defense:* Recognize that strict monotonicity (matrix[next] > matrix[curr]) guarantees an acyclic DAG. A `visited` matrix is neither needed nor correct; `memo` alone handles caching.
2. **Weak Inequality Trap (>= vs >):**
   - *Trap:* Checking `matrix[nr][nc] >= matrix[r][c]`.
   - *Failure:* If equal adjacent values exist (e.g. `[2, 2]`), allowing >= introduces cycles between identical elements (2 -> 2 -> 2 ...), causing infinite loops and stack overflow.
   - *Defense:* The problem statement strictly demands *increasing* paths: condition must be strictly `>`.
3. **Stack Overflow on Massive Snake Grids in DFS:**
   - *Trap:* Relying on recursive DFS on a 200 x 200 grid configured as a monotonic snake.
   - *Failure:* Recursion depth reaches 40,000 frames. In C#, the default thread stack size is 1 MB, which typically crashes around ~15,000 frames.
   - *Defense:* For mission-critical large matrices, implement Kahn's Topological Sort (Approach 2) which uses heap-allocated queue memory, completely immune to stack overflow.
4. **Base Case Off-By-One:**
   - *Trap:* Initializing `maxSubPath = 0`.
   - *Failure:* A single isolated cell with no valid neighbors returns `0` instead of `1`.
   - *Defense:* Initialize `maxSubPath = 1` because every individual cell forms a valid increasing path of length 1.

### 7. What to Say Out Loud (Live Interview Talk Track)
> *"Because every step must move to a strictly larger value, we can never revisit a cell or form a cycle—the grid is an implicit DAG. That means I don't need a `visited` array; I can run a DFS from every cell and cache the result in `memo[r, c]`, where each cell's answer is `1 + max(neighbors)` with strictly greater values. Every cell and edge is evaluated once, giving `O(M * N)` time and space, and if recursion depth on a `200 x 200` snake were a concern, we could switch to Kahn's topological sort."*

---

## 159. Maximum Profit in Job Scheduling (LeetCode #1235)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🔴 Hard |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#dynamic-programming` `#binary-search` `#interval-scheduling` `#memoization` `#sorting` |
| **LeetCode Link** | [Maximum Profit in Job Scheduling](https://leetcode.com/problems/maximum-profit-in-job-scheduling/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** We have n jobs, where every job is scheduled to run from `startTime[i]` to `endTime[i]`, yielding a profit of `profit[i]`. Given the arrays `startTime`, `endTime`, and `profit`, return the maximum profit achievable from a subset of non-overlapping jobs. If a chosen job ends at timestamp X, another chosen job may start at timestamp X (boundary touching is valid and non-conflicting).
- **Assumptions & Contracts:**
  - Input arrays `startTime`, `endTime`, and `profit` all share identical length n.
  - A job is defined as a half-open interval [start, end) with profit p. Two jobs A and B are non-overlapping if and only if A.end <= B.start or B.end <= A.start.
  - The return value is the global maximum profit obtainable from any valid non-overlapping subset of jobs.
- **Key Constraints:**
  - `1 <= n == startTime.Length == endTime.Length == profit.Length <= 5 * 10^4`
  - `1 <= startTime[i] < endTime[i] <= 10^9`
  - `1 <= profit[i] <= 10^4`
- **Senior Edge Cases to Defend:**
  - **Boundary Touching:** Job A ends at time t and Job B starts at time t. Both must be permitted to execute consecutively; the query must locate jobs satisfying endTime <= startTime, not endTime < startTime.
  - **Identical Start or End Times:** Multiple jobs sharing the exact same start or end times with differing durations and profits.
  - **Sparsely Dispersed Timestamps (10^9):** Absolute time scale reaches 10^9; allocating a dense time-indexed DP array causes immediate Out-Of-Memory (O(10^9)). DP state must be indexed over sorted job entities (O(N)), not time ticks.
  - **Strictly Dominated Long Jobs:** A long job spans [1, 100] for profit 5, while five short jobs span [1, 2], [2, 3], ... each with profit 10. Algorithm must reject greedy duration-to-profit heuristics and evaluate exact optimal substructure.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** This is the classic Weighted Interval Scheduling problem. When every job pays the same, a simple greedy earliest-finish-time choice works; once jobs have different profits, greedy choices fail. Instead, we sort the jobs by end time and use dynamic programming with binary search: for each job `i`, we either skip it (`dp[i - 1]`) or take it (`profit[i] + dp[latest compatible job p]`).
- **Sample 1:**
  - **Input:** `startTime = [1,2,3,3]`, `endTime = [3,4,5,6]`, `profit = [50,10,40,70]`
  - **Output:** `120`
  - **Explanation:** Choose the 1st job [1, 3) with profit 50 and the 4th job [3, 6) with profit 70. Total profit = 50 + 70 = 120.
- **Sample 2:**
  - **Input:** `startTime = [1,2,3,4,6]`, `endTime = [3,5,10,6,9]`, `profit = [20,20,100,70,60]`
  - **Output:** `150`
  - **Explanation:** Choose jobs [1, 3) (profit 20), [4, 6) (profit 70), and [6, 9) (profit 60). Total profit = 20 + 70 + 60 = 150.

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine you and I are running a charter freight plane. Shippers send us job offers with a takeoff time, a landing time, and a payout. If we greedily grab the single highest-paying job or the shortest job, we might block out a key window that could have fit three smaller flights worth much more together. Instead, if we line up all offers by their **landing time**, at each offer we only have to answer one clean question: *"If I take this flight, it takes off at `S_i`—what's the most money I could have already made from flights that landed at or before `S_i`?"* Because our earlier answers are already sorted by landing time, a quick binary search gives us that best predecessor in `O(log N)`.

#### 3.2 The Naive Bottleneck & Redundant Computation
A brute-force backtracking tree tries taking or skipping every job, taking `O(2^N)` time. A plain DP table that scans backward one by one to find the latest non-overlapping job still takes `O(N^2)` (`~2.5 * 10^9` steps for `N = 5 * 10^4`), which times out. Sorting by end time lets us replace that `O(N)` backward scan with an `O(log N)` binary search.

#### 3.3 The Breakthrough Insight & Pattern Trigger
- **Never-Decreasing Profit Prefix:** Sort all `N` jobs by `endTime` ascending (`E_1 <= E_2 <= ... <= E_N`). Let `dp[i]` be the best profit using any valid subset of the first `i` jobs (1-indexed). Because we can always choose to skip job `i`, `dp` never decreases: `dp[0] <= dp[1] <= ... <= dp[N]`.
- **Two-Choice Recurrence:** For job `i` with `(S_i, E_i, P_i)`:
  - **Skip job `i`:** profit is `dp[i - 1]`.
  - **Take job `i`:** profit is `P_i + dp[p]`, where `p` is the latest job before `i` whose `endTime <= S_i`.
  - So `dp[i] = max(dp[i - 1], P_i + dp[p])`.
- **How to Spot This Pattern in Unseen Problems:** Whenever a problem gives **weighted intervals** (`[start, end, weight/profit]`) and asks for the **maximum total weight of non-overlapping intervals**, greedy won't work—reach for **Sort by End Time + DP + Binary Search**.

#### 3.4 Cursor Semantics & Invariant Partition Architecture

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    Prefix["📚 Prefix Jobs 1..p<br/>(E_p &lt;= S_i)"] -->|"Binary Search"| Gate{"Take Job i?"}
    Gate -->|"Skip"| Skip["dp["i - 1"]"]
    Gate -->|"Take"| Take["profit_i + dp["p"]"]
    Skip --> Max["🎯 dp["i"] = max(Skip, Take)"]
    Take --> Max
    style Prefix fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Gate fill:#fff8e1,stroke:#f57f17,color:#e65100
    style Max fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

- `i`: Active DP cursor advancing through sorted jobs from 1 to N.
- `p`: The latest non-conflicting predecessor job found via binary search on subarray E[1 ... i - 1] against query key S_i.
- `dp[0..i-1]`: Fully settled immutable prefix subproblems.

#### 3.5 State Transition Triggers & Decision Gates
1. **Pre-Processing Gate:** Pack `(startTime, endTime, profit)` into a contiguous `Job[]` struct array and sort by `endTime` ascending.
2. **Binary Search Gate (Find p):** Given S_i, perform binary search on `jobs[0 .. i - 2]`:
   - If `jobs[mid].End <= currentJob.Start`: valid compatibility candidate; record `p = mid + 1` and search right (`low = mid + 1`).
   - If `jobs[mid].End > currentJob.Start`: overlapping collision; search left (`high = mid - 1`).
3. **Relaxation Gate:** Evaluate `dp[i] = max(dp[i - 1], currentJob.Profit + dp[p])`.

#### 3.6 Concrete Step-by-Step State Trace
Input: `startTime = [1, 2, 3, 3]`, `endTime = [3, 4, 5, 6]`, `profit = [50, 10, 40, 70]`.
Sorted Jobs:
- Job 1: [1, 3), P = 50
- Job 2: [2, 4), P = 10
- Job 3: [3, 5), P = 40
- Job 4: [3, 6), P = 70

| Step i | Current Job (S, E, P) | Binary Search (E <= S) | Predecessor p | Exclude Option (DP[i-1]) | Include Option (P + DP[p]) | DP State (DP[i]) | Active Max |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| i = 0 | Base Sentinel | N/A | N/A | N/A | N/A | DP[0] = 0 | 0 |
| i = 1 | J1: [1, 3), P=50 | Query E <= 1 => None | p = 0 | DP[0] = 0 | 50 + DP[0] = 50 | DP[1] = max(0, 50) = 50 | 50 |
| i = 2 | J2: [2, 4), P=10 | Query E <= 2 => None | p = 0 | DP[1] = 50 | 10 + DP[0] = 10 | DP[2] = max(50, 10) = 50 | 50 |
| i = 3 | J3: [3, 5), P=40 | Query E <= 3 => Job 1 | p = 1 | DP[2] = 50 | 40 + DP[1] = 90 | DP[3] = max(50, 90) = 90 | 90 |
| i = 4 | J4: [3, 6), P=70 | Query E <= 3 => Job 1 | p = 1 | DP[3] = 90 | 70 + DP[1] = 120 | DP[4] = max(90, 120) = 120 | **120** |

Termination: Final answer is DP[4] = 120.

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1: Bottom-Up DP with Binary Search on End Times (Optimal & Recommended):**
  - Sorts jobs by `endTime`. Builds DP table left-to-right. Binary search finds latest compatible predecessor.
  - Predictable execution, zero recursion overhead, optimal memory locality.
- **Approach 2: Top-Down Memoized DFS with Binary Search on Start Times:**
  - Sorts jobs by `startTime`. Computes `dfs(i) = max(dfs(i + 1), profit[i] + dfs(nextJob))`.
  - Equally optimal O(N log N) asymptotic complexity, but incurs call stack allocation for 5 * 10^4 frames.

#### 4.2 Step-by-Step Natural Progression Flow
1. **Contract Validation:** Check non-null references and matching lengths n.
2. **Struct Packing:** Store elements in a contiguous `Job[]` value-type array (`struct Job { int Start, End, Profit; }`) to avoid reference pointer chasing.
3. **Sorting:** Order array by `End` ascending using `Array.Sort(jobs, (a, b) => a.End.CompareTo(b.End))`.
4. **Table Allocation:** Allocate `int[] dp = new int[n + 1]`.
5. **Linear Iteration with Binary Search:** For each job `i` in `[1, n]`, locate latest non-overlapping job `p` via custom binary search; assign `dp[i] = max(dp[i - 1], profit_i + dp[p])`.
6. **Result Emission:** Return dp[n].

#### 4.3 Alternative Approaches Analysis
- **Greedy Interval Scheduling:** Fails because higher-profit jobs can occupy longer intervals. No single greedy heuristic (earliest end time, max profit, max profit/duration) produces optimal answers.
- **Segment Tree / Fenwick Tree over Coordinate-Compressed Times:** Dynamically insert jobs and query range maximums. While O(N log N), it requires coordinate compression of timestamps and introduces substantial constant-factor overhead compared to simple prefix DP with binary search.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Approach | Time (Best) | Time (Avg) | Time (Worst) | Auxiliary Space | Output Space | Cache Locality | In-Place Mutability | Streaming Suitability |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Bottom-Up DP + Binary Search (Selected)** | O(N log N) | O(N log N) | O(N log N) | O(N) | O(1) | High (contiguous struct array) | Non-destructive | Offline (requires sort) |
| **2. Top-Down Memoized DFS** | O(N log N) | O(N log N) | O(N log N) | O(N) (recursion stack) | O(1) | Moderate | Non-destructive | Offline |
| **3. Coordinate Compressed Fenwick Tree** | O(N log N) | O(N log N) | O(N log N) | O(N) | O(1) | Moderate | Non-destructive | Semi-Online |
| **4. Brute Force Backtracking** | O(N) | O(2^N) | O(2^N) | O(N) | O(1) | Low | Non-destructive | Offline |

---

### 5. Production Implementations (C# & Python)

```csharp
/*
 * ============================================================================
 * HEADER ANCHOR BLOCK: Maximum Profit in Job Scheduling (LeetCode #1235)
 * ============================================================================
 * Core Pattern      : DP with Binary Search (Weighted Interval Scheduling)
 * Time Complexity   : O(N log N) - Sorting requires O(N log N), N binary searches require O(N log N)
 * Space Complexity  : O(N) Auxiliary - Contiguous value-type struct array + DP state buffer
 * Selection Rule    : Sort by endTime ascending; monotonically increasing DP prefix enables
 *                     O(log N) predecessor retrieval via upper-bound binary search.
 * Defensive Traps   : Non-overlapping boundary condition: endTime == next.startTime is compatible;
 *                     binary search must use '<= targetStart' condition.
 * ============================================================================
 */

using System;

public class Solution
{
    /// <summary>
    /// Lightweight value-type representing an indivisible work interval.
    /// Struct memory layout guarantees cache locality during sorting and binary search.
    /// </summary>
    private readonly struct Job : IComparable<Job>
    {
        public readonly int Start;
        public readonly int End;
        public readonly int Profit;

        public Job(int start, int end, int profit)
        {
            Start = start;
            End = end;
            Profit = profit;
        }

        public int CompareTo(Job other) => End.CompareTo(other.End);
    }

    /// <summary>
    /// Calculates the maximum profit achievable from non-overlapping jobs.
    /// </summary>
    /// <param name="startTime">Array of job start timestamps.</param>
    /// <param name="endTime">Array of job end timestamps.</param>
    /// <param name="profit">Array of job profit values.</param>
    /// <returns>Global maximum profit attainable.</returns>
    public int JobScheduling(int[] startTime, int[] endTime, int[] profit)
    {
        // Guard Clauses
        if (startTime == null || endTime == null || profit == null)
        {
            throw new ArgumentNullException("Input arrays must not be null.");
        }

        int n = startTime.Length;
        if (n == 0 || endTime.Length != n || profit.Length != n)
        {
            throw new ArgumentException("Input arrays must be non-empty and have matching lengths.");
        }

        // 1. Pack inputs into a contiguous struct array
        var jobs = new Job[n];
        for (int i = 0; i < n; i++)
        {
            jobs[i] = new Job(startTime[i], endTime[i], profit[i]);
        }

        // 2. Sort jobs monotonically by End timestamp
        Array.Sort(jobs);

        // 3. Allocate DP table: dp[i] denotes maximum profit using subset of first i jobs (1-indexed)
        // dp[0] = 0 (sentinel base case)
        var dp = new int[n + 1];

        // 4. State transition loop
        for (int i = 1; i <= n; i++)
        {
            ref readonly var currentJob = ref jobs[i - 1];

            // Option A: Skip current job
            int profitExclude = dp[i - 1];

            // Option B: Take current job + max profit from latest non-overlapping predecessor
            int latestCompatibleIndex = FindLatestNonOverlapping(jobs, i - 1, currentJob.Start);
            int profitInclude = currentJob.Profit + dp[latestCompatibleIndex];

            dp[i] = Math.Max(profitExclude, profitInclude);
        }

        return dp[n];
    }

    /// <summary>
    /// Performs binary search over jobs[0 .. count - 1] to find the largest 1-based index
    /// of a job whose End timestamp is less than or equal to targetStart.
    /// </summary>
    /// <param name="jobs">Sorted array of jobs.</param>
    /// <param name="count">Number of elements to search within.</param>
    /// <param name="targetStart">Start timestamp of the active job.</param>
    /// <returns>1-based index of compatible job, or 0 if no compatible job exists.</returns>
    private static int FindLatestNonOverlapping(Job[] jobs, int count, int targetStart)
    {
        int low = 0;
        int high = count - 1;
        int result = -1;

        while (low <= high)
        {
            int mid = low + ((high - low) >> 1);
            if (jobs[mid].End <= targetStart)
            {
                result = mid;       // Valid candidate found; attempt to find a later one to the right
                low = mid + 1;
            }
            else
            {
                high = mid - 1;     // Conflict; must search earlier intervals
            }
        }

        return result + 1; // Convert 0-based array index to 1-based DP index (returns 0 if result == -1)
    }
}

/// <summary>
/// Companion Implementation: Top-Down Memoized DP with Binary Search on Start Times.
/// </summary>
public class SolutionTopDown
{
    private readonly struct Job : IComparable<Job>
    {
        public readonly int Start;
        public readonly int End;
        public readonly int Profit;

        public Job(int start, int end, int profit)
        {
            Start = start;
            End = end;
            Profit = profit;
        }

        public int CompareTo(Job other) => Start.CompareTo(other.Start);
    }

    public int JobScheduling(int[] startTime, int[] endTime, int[] profit)
    {
        int n = startTime.Length;
        var jobs = new Job[n];
        for (int i = 0; i < n; i++)
        {
            jobs[i] = new Job(startTime[i], endTime[i], profit[i]);
        }

        Array.Sort(jobs);

        var memo = new int[n];
        Array.Fill(memo, -1);

        return Dfs(0, jobs, memo);
    }

    private static int Dfs(int i, Job[] jobs, int[] memo)
    {
        if (i >= jobs.Length) return 0;
        if (memo[i] != -1) return memo[i];

        // Choice 1: Skip job i
        int skip = Dfs(i + 1, jobs, memo);

        // Choice 2: Take job i and find next job j whose Start >= jobs[i].End
        int nextIndex = FindNextJob(jobs, i + 1, jobs[i].End);
        int take = jobs[i].Profit + Dfs(nextIndex, jobs, memo);

        return memo[i] = Math.Max(skip, take);
    }

    private static int FindNextJob(Job[] jobs, int startIdx, int targetEnd)
    {
        int low = startIdx;
        int high = jobs.Length - 1;
        int result = jobs.Length;

        while (low <= high)
        {
            int mid = low + ((high - low) >> 1);
            if (jobs[mid].Start >= targetEnd)
            {
                result = mid;
                high = mid - 1;
            }
            else
            {
                low = mid + 1;
            }
        }

        return result;
    }
}
```

#### Python Implementation (3.11+)

```python
from bisect import bisect_right


def job_scheduling(
    start_time: list[int],
    end_time: list[int],
    profit: list[int],
) -> int:
    """
    Weighted Interval Scheduling via End-Time Sorting + Binary Search DP.
    Time: O(N log N) | Auxiliary Space: O(N).
    """
    jobs = sorted(zip(end_time, start_time, profit))
    end_times = [e for e, _, _ in jobs]
    n = len(jobs)

    # dp[i] = maximum profit achievable using a subset of the first i jobs (1-indexed)
    dp = [0] * (n + 1)

    for i, (end, start, val) in enumerate(jobs, start=1):
        # Find count of jobs whose end_time <= current job's start_time
        prev_idx = bisect_right(end_times, start, 0, i - 1)
        dp[i] = max(dp[i - 1], val + dp[prev_idx])

    return dp[n]
```

---

### 6. Senior Pitfalls & Defensive Traps
- **Boundary Inclusivity Bug (`<=` vs `<`):** A frequent bug in interval scheduling is treating touching boundaries as overlapping. The problem contract explicitly states: *"If you choose a job that ends at time X, you will be able to start another job that starts at time X."* The binary search must look for `jobs[mid].End <= currentJob.Start`. Using `<` instead of `<=` incorrectly excludes valid contiguous jobs, causing sub-optimal answers.
- **Heap Allocation Overhead via Object Classes:** Creating 50,000 reference-type class objects (`new Job(...)`) causes 50,000 individual heap allocations and GC generational promotion. Defining `Job` as a `readonly struct` allocates a single contiguous memory block on the managed heap (`new Job[n]`), drastically reducing memory overhead and maximizing L1/L2 data cache hit rates during sorting and binary search.
- **Recursion Stack Exhaustion in Top-Down:** In .NET, deep recursion of `5 * 10^4` frames will consume approximately 48 bytes per stack frame (`approx 2.4 MB`), which may exceed the default thread stack size (1 MB on Windows 32-bit or secondary thread defaults) and trigger a fatal `StackOverflowException`. Production implementations should strongly favor the iterative bottom-up table approach.
- **Large Timestamp Value Scale:** Timestamps range up to `10^9`. Any attempt to use timestamp values as array indices (e.g. `int[] dp = new int[maxTime]`) causes instant catastrophic failure (`OutOfMemoryException`). DP state must index over discrete job entities (`1 ... N`), decoupling space complexity from the temporal span.

### 7. What to Say Out Loud (Live Interview Talk Track)
> *"Because jobs have different profits, greedy earliest-end-time fails here. Instead, I'll sort the jobs by `endTime` and build a 1D DP where `dp[i]` is the best profit from the first `i` jobs. At each job, I either skip it (`dp[i - 1]`) or take it plus `dp[p]`, where `p` is the latest job ending `<= startTime[i]`, found via binary search. Sorting and `N` binary searches both take `O(N log N)` time and `O(N)` space, and packing jobs into a `struct` array avoids heap churn."*


---

## 160. Next Permutation (LeetCode #31)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#two-pointers` `#in-place` `#array` `#lexicographical-order` `#permutation-logic` |
| **LeetCode Link** | [Next Permutation](https://leetcode.com/problems/next-permutation/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** A permutation of an array of integers is an arrangement of its members into a sequence or linear order. The next permutation of an array of integers is the lexicographically next greater permutation. If such arrangement is not possible (the array is sorted in descending order), the array must be rearranged as the lowest possible order (sorted in ascending order). The replacement must be done strictly in-place and use only constant extra memory.
- **Assumptions & Contracts:**
  - The array `nums` must be modified in-place; no new array may be returned.
  - Lexicographical ordering compares elements index-by-index from left to right.
  - If no lexicographically greater permutation exists, the cyclic wrap-around contract mandates returning the globally minimal permutation (fully reversed/ascending).
- **Key Constraints:**
  - `1 <= nums.Length <= 100`
  - `0 <= nums[i] <= 100`
- **Senior Edge Cases to Defend:**
  - **Strictly Decreasing Array (Maximal Permutation):** E.g., `[5, 4, 3, 2, 1]`. No element satisfies nums[i] < nums[i + 1]. Pivot search exhausts to index -1. Algorithm must gracefully skip the successor swap and reverse the entire array to `[1, 2, 3, 4, 5]`.
  - **Duplicate Values:** E.g., `[1, 5, 1]` or `[2, 3, 1, 3, 3]`. Inequalities must be strictly defended: pivot condition requires strict inequality nums[i] < nums[i + 1]; successor search requires strict inequality nums[j] > nums[i]. Using non-strict <= or >= causes infinite loops or invalid swaps between equal elements.
  - **Array of Identical Values:** E.g., `[1, 1, 1]`. Pivot search reaches -1; reversing array produces identical `[1, 1, 1]` in O(N) time with zero side-effects.
  - **Minimal Arrays (N <= 2):** Arrays of length 1 require zero mutations; length 2 executes at most one swap.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** This is the classic in-place next-permutation algorithm. Scan from right to left to find the longest descending (largest-to-smallest) suffix. The element just to the left of that suffix is our *pivot*. To make the smallest possible increase, swap the pivot with the smallest element in the suffix that is strictly larger than it, then reverse the suffix into ascending (smallest-to-largest) order so the tail is as small as possible.
- **Sample 1:**
  - **Input:** `nums = [1, 2, 3]`
  - **Output:** `[1, 3, 2]`
  - **Explanation:** Suffix is `[3]`, pivot is `2`. Smallest suffix element > 2 is `3`. Swap `2` and `3` -> `[1, 3, 2]`. Suffix reversed is `[2]`. Result: `[1, 3, 2]`.
- **Sample 2 (Maximal Suffix Wrap):**
  - **Input:** `nums = [3, 2, 1]`
  - **Output:** `[1, 2, 3]`
  - **Explanation:** Array is strictly descending; no pivot exists. Entire array reversed to minimal ascending order.
- **Sample 3 (With Duplicates):**
  - **Input:** `nums = [1, 1, 5]`
  - **Output:** `[1, 5, 1]`
  - **Explanation:** Pivot is at index 1 (`nums[1] = 1 < nums[2] = 5`). Swap gives `[1, 5, 1]`.

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Think of an old mechanical car odometer or combination lock. When the rightmost dials read `999`, they are maxed out—no rearrangement of those dials can make a bigger number. To tick up to the very next value, you scan left until you find the first dial that isn't maxed out (smaller than the dial to its right), bump it up by the smallest possible step, and reset every dial to its right to its smallest setting. In an array, a descending suffix is "maxed out"; bumping the pivot just left of it and reversing the suffix into ascending order gives the exact next permutation.

#### 3.2 The Naive Bottleneck & Redundant Computation
A brute-force solution generates all `N!` permutations and sorts them. For `N = 100`, `100! approx 9.3 * 10^157`, which is completely impossible. Scanning the suffix in-place touches each element at most twice in `O(N)` time and `O(1)` extra space.

#### 3.3 The Breakthrough Insight & Pattern Trigger
- **Why the Descending Suffix Is Maxed Out:** Any slice sorted from largest to smallest (`s_1 >= s_2 >= ... >= s_k`) is already at its largest possible arrangement.
- **Finding the Pivot & Smallest Bump:** Scanning right-to-left, the first index `i` where `nums[i] < nums[i + 1]` is the pivot. Everything to its right (`nums[i + 1 .. N - 1]`) is descending. Scanning that suffix from right to left for the first `nums[j] > nums[i]` gives the smallest element strictly larger than `nums[i]`.
- **Why Reversing Works:** After swapping `nums[i]` and `nums[j]`, the suffix is *still* in descending order. Reversing it with two pointers flips it into ascending order—the smallest possible tail—in `O(N)` time without needing `Array.Sort`.
- **How to Spot This Pattern in Unseen Problems:** Whenever a problem asks for the **"next greater permutation/number using the same digits"** in-place (`Next Permutation`, `Next Greater Element III`), immediately reach for **Find Pivot -> Swap with Smallest Greater Suffix Element -> Reverse Suffix**.

#### 3.4 Cursor Semantics & Invariant Partition Architecture

**4-Step In-Place Transformation on `[1, 5, 8, 4, 7, 6, 5, 3, 1]`:**
- **Step 1 (Find Pivot `i`):** Scan backward for the first `nums[i] < nums[i + 1]`. Here `i = 3` (`4 < 7`), and the suffix `[7, 6, 5, 3, 1]` is saturated (descending).
- **Step 2 (Find Successor `j`):** Scan backward in the suffix for the smallest element strictly greater than `nums[i]`. Here `j = 6` (`nums[6] = 5 > 4`).
- **Step 3 (Swap `i` and `j`):** Swap `4` and `5` -> `[1, 5, 8, 5, 7, 6, 4, 3, 1]`. The suffix `[7, 6, 4, 3, 1]` remains strictly descending.
- **Step 4 (Reverse Suffix):** Reverse `nums[i + 1 .. N - 1]` in-place -> `[1, 5, 8, 5, 1, 3, 4, 6, 7]` (minimal ascending suffix).

- `i`: Pivot cursor, scanning from N - 2 down to 0.
- `j`: Successor cursor, scanning from N - 1 down to i + 1.
- `left, right`: Two-pointer cursors for in-place suffix reversal.

#### 3.5 State Transition Triggers & Decision Gates
1. **Pivot Gate:** Locate largest index i such that nums[i] < nums[i + 1].
   - Condition: `while (i >= 0 && nums[i] >= nums[i + 1]) i--;`
2. **Branch Decision Gate:**
   - Case i >= 0: Valid pivot found. Advance to Successor Gate.
   - Case i < 0: Saturated array (globally maximal). Skip swap and transition directly to Suffix Reversal Gate on range [0, N - 1].
3. **Successor Gate:** Locate largest index j > i such that nums[j] > nums[i].
   - Condition: `while (nums[j] <= nums[i]) j--;`
   - Action: Swap `nums[i]` and `nums[j]`.
4. **Suffix Reversal Gate:** Reverse subarray nums[i + 1 ... N - 1] using two-pointer swap convergence.

#### 3.6 Concrete Step-by-Step State Trace
Input: `nums = [1, 3, 5, 4, 2]` (N = 5).

| Step | Operation | Cursors | Array State | Invariant Maintained |
| :---: | :--- | :---: | :--- | :--- |
| 1 | Locate Pivot | i = 3 -> nums[3]=4 >= nums[4]=2 (continue)<br>i = 2 -> nums[2]=5 >= nums[3]=4 (continue)<br>i = 1 -> nums[1]=3 < nums[2]=5 (STOP) | `[1, 3, 5, 4, 2]` | Suffix `[5, 4, 2]` is monotonically decreasing |
| 2 | Locate Successor | j = 4 -> nums[4]=2 <= nums[1]=3 (continue)<br>j = 3 -> nums[3]=4 > nums[1]=3 (STOP) | `[1, 3, 5, 4, 2]` | `nums[3]=4` is smallest element in suffix > 3 |
| 3 | Swap Pivot & Successor | Swap `nums[1]` and `nums[3]` | `[1, 4, 5, 3, 2]` | Prefix updated to `[1, 4]`; suffix `[5, 3, 2]` is still descending |
| 4 | Reverse Suffix | Reverse range [i + 1, N - 1] = [2, 4]<br>Swap `nums[2]` and `nums[4]` | `[1, 4, 2, 3, 5]` | Suffix converted to minimal ascending configuration |

Final Array: `[1, 4, 2, 3, 5]`. Next lexicographical permutation achieved.

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1: Single-Pass In-Place Scan & Reverse (Optimal & Industry Standard):**
  - Time: O(N) worst-case (at most 2N comparisons and N/2 swaps).
  - Space: O(1) auxiliary (zero heap memory allocations).
  - Complies strictly with the in-place signature contract `void NextPermutation(int[] nums)`.
- **Approach 2: Binary Search for Successor:**
  - Because suffix is sorted descending, finding successor can use binary search in O(log N) instead of O(N) scan.
  - However, overall complexity remains bounded by O(N) due to the obligatory suffix reversal. Binary search adds branching overhead with zero asymptotic benefit for N <= 100.

#### 4.2 Step-by-Step Natural Progression Flow
1. **Guard Clause:** If nums == null or nums.Length <= 1, return immediately.
2. **Find Pivot:** Initialize pointer `i = nums.Length - 2`. Decrement `i` while i >= 0 and nums[i] >= nums[i + 1].
3. **Find Successor & Swap:** If i >= 0, initialize `j = nums.Length - 1`. Decrement `j` while nums[j] <= nums[i]. Swap nums[i] and nums[j].
4. **Reverse Suffix:** Set `left = i + 1`, `right = nums.Length - 1`. While `left < right`, swap nums[left] and nums[right], incrementing `left` and decrementing `right`.

#### 4.3 Alternative Approaches Analysis
- **Full Permutation Generation:** Enumerates all N! permutations via backtracking. Completely unfeasible due to factorial combinatorial explosion.
- **Tree-Based / Priority Queue Multi-Set:** Inserting remaining elements into a balanced BST to find successor and in-order output. Requires O(N log N) time and O(N) auxiliary space, violating the O(1) space requirement.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Approach | Time (Best) | Time (Avg) | Time (Worst) | Auxiliary Space | Output Space | Cache Locality | In-Place Mutability | Streaming Suitability |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. In-Place Narayana Algorithm (Selected)** | O(1) | O(N) | O(N) | O(1) | O(1) | Optimal (sequential memory access) | Fully In-Place | Offline (requires random access) |
| **2. Binary Search Successor + Reverse** | O(1) | O(N) | O(N) | O(1) | O(1) | High | Fully In-Place | Offline |
| **3. Suffix Sort with Array.Sort** | O(N log N) | O(N log N) | O(N log N) | O(log N) | O(1) | Moderate | In-Place | Offline |
| **4. Brute Force Permutation Enumeration** | O(N!) | O(N!) | O(N!) | O(N!) | O(N) | Terrible | Non-mutating | Unusable |

---

### 5. Production Implementations (C# & Python)

```csharp
/*
 * ============================================================================
 * HEADER ANCHOR BLOCK: Next Permutation (LeetCode #31)
 * ============================================================================
 * Core Pattern      : In-Place Lexicographical Generation (Pivot-Successor-Reverse)
 * Time Complexity   : O(N) - At most two backward scans and one suffix reversal
 * Space Complexity  : O(1) Auxiliary - Strict in-place array mutation with zero heap allocations
 * Selection Rule    : Standard Narayana Pandita algorithm; guarantees minimal lexicographical increment.
 * Defensive Traps   : Use strict inequality nums[i] < nums[i + 1] to locate pivot;
 *                     use strict inequality nums[j] > nums[i] to locate successor.
 * ============================================================================
 */

using System;

public class Solution
{
    /// <summary>
    /// Rearranges numbers into the lexicographically next greater permutation of numbers.
    /// Operates strictly in-place in O(N) time and O(1) auxiliary space.
    /// </summary>
    /// <param name="nums">The integer array to mutate in-place.</param>
    public void NextPermutation(int[] nums)
    {
        // Guard Clause: Arrays with length <= 1 are already in their sole permutation
        if (nums == null || nums.Length <= 1)
        {
            return;
        }

        int n = nums.Length;

        // Step 1: Scan right-to-left to find the first decreasing element (the pivot)
        // Invariant: All elements to the right of 'pivot' form a monotonically non-increasing suffix.
        int pivot = n - 2;
        while (pivot >= 0 && nums[pivot] >= nums[pivot + 1])
        {
            pivot--;
        }

        // Step 2: If a valid pivot was found, find the smallest element in suffix strictly greater than nums[pivot]
        if (pivot >= 0)
        {
            int successor = n - 1;
            // Since suffix is non-increasing, the first element from the right > nums[pivot]
            // is guaranteed to be the smallest element strictly greater than nums[pivot].
            while (nums[successor] <= nums[pivot])
            {
                successor--;
            }

            // Swap pivot and successor
            Swap(nums, pivot, successor);
        }

        // Step 3: Reverse the suffix starting at pivot + 1
        // If pivot == -1 (entire array was descending), this reverses the full array to ascending order.
        ReverseSuffix(nums, pivot + 1, n - 1);
    }

    /// <summary>
    /// Swaps two elements in-place using a scalar temporary register.
    /// </summary>
    private static void Swap(int[] nums, int i, int j)
    {
        int temp = nums[i];
        nums[i] = nums[j];
        nums[j] = temp;
    }

    /// <summary>
    /// Reverses the subarray nums[start .. end] in-place using two pointers.
    /// </summary>
    private static void ReverseSuffix(int[] nums, int start, int end)
    {
        while (start < end)
        {
            Swap(nums, start, end);
            start++;
            end--;
        }
    }
}

/// <summary>
/// Span-Optimized High-Performance Variant (.NET 8/9).
/// Demonstrates zero-allocation slice mutations applicable to native memory buffers.
/// </summary>
public class SolutionSpanOptimized
{
    public void NextPermutation(Span<int> nums)
    {
        if (nums.Length <= 1) return;

        int n = nums.Length;
        int pivot = n - 2;

        while (pivot >= 0 && nums[pivot] >= nums[pivot + 1])
        {
            pivot--;
        }

        if (pivot >= 0)
        {
            int successor = n - 1;
            while (nums[successor] <= nums[pivot])
            {
                successor--;
            }

            (nums[pivot], nums[successor]) = (nums[successor], nums[pivot]);
        }

        nums.Slice(pivot + 1).Reverse();
    }
}
```

#### Python Implementation (3.11+)

```python
def next_permutation(nums: list[int]) -> None:
    """
    In-place lexicographical Next Permutation.
    Time: O(N) | Auxiliary Space: O(1).
    """
    n = len(nums)
    if n <= 1:
        return

    # Step 1: Find rightmost pivot where nums[pivot] < nums[pivot + 1]
    pivot = n - 2
    while pivot >= 0 and nums[pivot] >= nums[pivot + 1]:
        pivot -= 1

    # Step 2: If pivot exists, swap with the smallest greater element in the suffix
    if pivot >= 0:
        successor = n - 1
        while nums[successor] <= nums[pivot]:
            successor -= 1
        nums[pivot], nums[successor] = nums[successor], nums[pivot]

    # Step 3: Reverse the descending suffix into ascending order for the minimal tail
    left, right = pivot + 1, n - 1
    while left < right:
        nums[left], nums[right] = nums[right], nums[left]
        left += 1
        right -= 1
```

---

### 6. Senior Pitfalls & Defensive Traps
- **The Non-Strict Comparison Bug (`>` vs `>=`):** When scanning for the pivot, using `nums[pivot] > nums[pivot + 1]` instead of `nums[pivot] >= nums[pivot + 1]` fails on arrays with duplicate adjacent elements such as `[1, 5, 1, 1]`. The suffix must be *weakly decreasing* (non-increasing). If you stop on equal elements, you identify a false pivot and generate an invalid permutation.
- **Successor Equality Trap:** When searching backward for the successor, using `nums[successor] < nums[pivot]` instead of `nums[successor] <= nums[pivot]` will select an element equal to the pivot. Swapping identical elements changes nothing, leaving the array in an invalid state after the suffix reverse. The condition must be strictly `nums[successor] <= nums[pivot]` to guarantee strict inequality upon swap.
- **Redundant Suffix Sorting with `Array.Sort`:** A common anti-pattern is replacing the two-pointer suffix reversal with `Array.Sort(nums, pivot + 1, n - pivot - 1)`. Because the suffix is mathematically proven to be monotonically decreasing, reversing it with two pointers takes exactly floor(K / 2) swaps and `O(K)` time. Invoking introspective sort incurs unnecessary `O(K log K)` comparisons, stack frames, and function call overhead.
- **Index Out-of-Bounds on Exhaustion:** When `nums` is strictly decreasing, `pivot` becomes `-1`. Defensive code must check `if (pivot >= 0)` before accessing `nums[pivot]` or attempting to locate a successor. If `pivot == -1`, the algorithm must smoothly transition to reversing the entire array from index `0` (`pivot + 1`) to `n - 1`.

### 7. What to Say Out Loud (Live Interview Talk Track)
> *"A descending suffix is already at its largest arrangement, so I scan from right to left to find the first dip `nums[i] < nums[i + 1]`. If one exists, I swap `nums[i]` with the rightmost element in the suffix that is strictly greater than `nums[i]`—the smallest possible bump. Since the suffix stays descending after the swap, I just reverse it with two pointers instead of sorting, giving `O(N)` time and `O(1)` extra space."*


---

## 161. Employee Free Time (LeetCode #759)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🔴 Hard |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#intervals` `#heap-priority-queue` `#line-sweep` `#merge-intervals` |
| **LeetCode Link** | [Employee Free Time](https://leetcode.com/problems/employee-free-time/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** We are given a list `schedule` of employees, which represents the working time for each employee. Each employee has a list of non-overlapping `Interval`s, and these intervals are already sorted in ascending order. Return the list of finite intervals representing common, positive-length free time for all employees, also in sorted order.
- **Data Structure Definition:**
  ```csharp
  public class Interval {
      public int start;
      public int end;
      public Interval() {}
      public Interval(int _start, int _end) { start = _start; end = _end; }
  }
  ```
- **Assumptions & Contracts:**
  - "Common free time" is defined as any time window where *zero* employees are working.
  - Infinite outer intervals (e.g. (-infinity, min(start)) and (max(end), +infinity)) are explicitly excluded; only finite intermediate gaps are returned.
  - Free time intervals must have positive duration: if employee A works until time 3 and employee B starts at time 3, there is 0 free duration, so [3, 3] must not be emitted.
- **Key Constraints:**
  - `1 <= schedule.Length <= 50` (number of employees `K`)
  - `0 <= schedule[i].Length <= 500`
  - Total intervals across all employees `N <= 2.5 * 10^4`
  - `0 <= start < end <= 10^8`
- **Senior Edge Cases to Defend:**
  - **Touching Boundaries:** Employee 1 works [1, 3], Employee 2 works [3, 5]. Since 3 == 3, no common free time exists; algorithm must require curr.start > prevEnd (strict inequality).
  - **Completely Subsumed Intervals:** Employee 1 works [1, 10], Employee 2 works [2, 5]. The active `prevEnd` must not regress: `prevEnd = Math.Max(prevEnd, curr.end)`.
  - **Zero Common Free Time:** Working hours collectively cover the entire continuous span without gaps => returns empty list `[]`.
  - **Empty Employee Schedules:** An employee with zero scheduled intervals must not crash heap initialization.
  - **Single Employee:** If K = 1, the problem reduces to returning all internal gaps between their non-overlapping sorted intervals.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** The problem is equivalent to computing the set complement of the union of all busy intervals. By merging all busy intervals into contiguous non-overlapping maximal blocks, any gap between the end of one merged block and the start of the next constitutes a common free window. Because each employee's schedule is pre-sorted, we can stream the intervals via a K-Way Min-Heap Merge in O(N log K) time and O(K) space, bypassing the need to sort all N intervals upfront.
- **Sample 1:**
  - **Input:** `schedule = [[[1,2],[5,6]],[[1,3]],[[4,10]]]`
  - **Output:** `[[3,4]]`
  - **Explanation:** Merged busy intervals are [1, 3] and [4, 10]. The finite gap between 3 and 4 is [3, 4].
- **Sample 2:**
  - **Input:** `schedule = [[[1,3],[6,7]],[[2,4]],[[2,5],[9,12]]]`
  - **Output:** `[[5,6],[7,9]]`
  - **Explanation:** Merged busy intervals are [1, 5], [6, 7], and [9, 12]. The common free gaps are [5, 6] and [7, 9].

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine you and I are looking at 50 employees' calendars. If we cut out every busy block and tape them onto a single timeline wall, overlapping meetings stack on top of each other. Any stretch of bare wall between the first meeting and the last meeting is a time when *everyone* is free. Better yet, because each employee's calendar is already sorted by start time, we don't need to dump all `25,000` blocks into one giant pile and sort them—we can just watch the next upcoming meeting from each of the 50 employees using a small min-heap.

#### 3.2 The Naive Bottleneck & Redundant Computation
Building a boolean timeline `isBusy[10^8]` wastes 100 MB of memory and `10^8` steps. Even flattening all `N` intervals and sorting them (`O(N log N)`) ignores the fact that each employee's list is *already sorted* and allocates `O(N)` extra memory. A K-way merge min-heap uses that pre-sorted structure to run in `O(N log K)` time and `O(K)` space.

#### 3.3 The Breakthrough Insight & Pattern Trigger
- **Merged Busy Horizon:** Every gap between consecutive merged busy blocks `[E_j, S_{j+1}]` (where `E_j < S_{j+1}`) is a finite common free window.
- **K-Way Stream Merge:** Keep a min-heap of at most `K` entries—one active interval `(start, empIdx, intervalIdx)` per employee. Pop the earliest `curr`:
  - If `curr.start > prevEnd`, nobody is busy in `[prevEnd, curr.start]`, so emit that gap!
  - Either way, extend the busy horizon with `prevEnd = max(prevEnd, curr.end)` and push the next interval from that same employee.
- **How to Spot This Pattern in Unseen Problems:** Whenever a problem gives **`K` already-sorted streams or interval lists** and asks to merge them or find gaps between them, reach for a **K-Way Min-Heap Merge** (`O(N log K)` time, `O(K)` space) instead of flattening and sorting everything.

#### 3.4 Cursor Semantics & Invariant Partition Architecture

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    S["📅 K Employee Schedules"] -->|"Seed 1st interval"| Heap["⛏️ Min-Heap (key: start)"]
    Heap -->|"Pop curr"| Gap{"curr.start &gt; prevEnd?"}
    Gap -->|"✅ Yes"| Emit["Emit Free Gap [prevEnd, curr.start]"]
    Gap -->|"❌ No (Overlap)"| Extend["prevEnd = max(prevEnd, curr.end)"]
    Emit --> Next["Push next interval from employee e"]
    Extend --> Next
    style S fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Heap fill:#fff8e1,stroke:#f57f17,color:#e65100
    style Emit fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

- `prevEnd`: Scalar cursor marking the rightmost boundary of the current contiguous busy cluster.
- `curr`: Next interval popped from Min-Heap.
- Decision: If `curr.start > prevEnd`, emit `new Interval(prevEnd, curr.start)`.

#### 3.5 State Transition Triggers & Decision Gates
1. **Initialization Gate:** For each employee e in [0, K - 1], if `schedule[e]` is non-empty, enqueue `(schedule[e][0], e, 0)` into the Min-Heap keyed by `Interval.start`.
2. **Horizon Seed:** Dequeue the first interval; set `prevEnd = first.end`; enqueue next interval from that employee if available.
3. **Stream Processing Loop (while Heap is not empty):**
   - Dequeue `(curr, e, idx)`.
   - **Gap Decision Gate:** If `curr.start > prevEnd`:
     - Common free time detected! Emit `new Interval(prevEnd, curr.start)`.
     - Advance horizon: `prevEnd = curr.end`.
   - **Overlap Decision Gate:** If `curr.start <= prevEnd`:
     - Intervals overlap or touch. Extend horizon: `prevEnd = Math.Max(prevEnd, curr.end)`.
   - **Replenishment Gate:** If `idx + 1 < schedule[e].Count`, enqueue `(schedule[e][idx + 1], e, idx + 1)`.

#### 3.6 Concrete Step-by-Step State Trace
Input:
- Emp 0: `[[1, 3], [6, 7]]`
- Emp 1: `[[2, 4]]`
- Emp 2: `[[2, 5], [9, 12]]`

| Step | Heap Pop `curr` (Emp, Idx) | `prevEnd` Before | Condition (`curr.start > prevEnd`) | Free Interval Emitted | `prevEnd` After | Heap Replenish |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `[1, 3]` (E0, 0) | N/A (Init) | Seed Initial Horizon | None | 3 | Enqueue E0[1]=`[6, 7]` |
| 2 | `[2, 4]` (E1, 0) | 3 | 2 > 3 => False (Overlap) | None | max(3, 4) = 4 | None (E1 exhausted) |
| 3 | `[2, 5]` (E2, 0) | 4 | 2 > 4 => False (Overlap) | None | max(4, 5) = 5 | Enqueue E2[1]=`[9, 12]` |
| 4 | `[6, 7]` (E0, 1) | 5 | 6 > 5 => **True (Gap!)** | **`[5, 6]`** | max(5, 7) = 7 | None (E0 exhausted) |
| 5 | `[9, 12]` (E2, 1) | 7 | 9 > 7 => **True (Gap!)** | **`[7, 9]`** | max(7, 12) = 12 | None (E2 exhausted) |

Final Result: `[[5, 6], [7, 9]]`.

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1: K-Way Merge via PriorityQueue (Optimal Space & Streaming):**
  - Uses `PriorityQueue<(int EmpIdx, int IntIdx), int>` keyed by `start`.
  - Time: O(N log K) where K <= 50 is the number of employees, N <= 2.5 * 10^4 total intervals.
  - Auxiliary Space: O(K) — heap size never exceeds 50 entries. Ideal for memory-constrained distributed services.
- **Approach 2: Flatten & Full Sort:**
  - Collects all N intervals into a flat `List<Interval>` and sorts in O(N log N) time.
  - Simpler implementation, but requires O(N) auxiliary heap memory and ignores pre-sorted input properties.

#### 4.2 Step-by-Step Natural Progression Flow
1. **Contract Validation:** Verify schedule is non-null and contains valid entries.
2. **Min-Heap Initialization:** Instantiate `PriorityQueue` with custom comparer or integer priority for `start`. Seed with index 0 of all non-empty employees.
3. **Horizon Tracking:** Seed `prevEnd` with the earliest interval's end.
4. **Iterative Extraction & Replenishment:** While heap has items, pop lowest start interval, compare with `prevEnd`, emit gap if strictly greater, update `prevEnd`, and push next item from the same employee list.
5. **Emission:** Return populated result list.

#### 4.3 Alternative Approaches Analysis
- **Line Sweep with Coordinate Events:** Insert `(start, +1)` and `(end, -1)` into a sorted event list. Maintain active employee counter `activeCount`. When `activeCount == 0`, enter free window. Takes O(N log N) time and O(N) space; vulnerable to simultaneous start/end event ordering bugs.
- **Interval Tree / Segment Tree:** Overkill for offline batch processing; adds large pointer overhead without complexity advantage.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Approach | Time (Best) | Time (Avg) | Time (Worst) | Auxiliary Space | Output Space | Cache Locality | In-Place Mutability | Streaming Suitability |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. K-Way Merge Heap (Selected)** | O(N log K) | O(N log K) | O(N log K) | O(K) | O(G) | Moderate (Heap in L1 cache) | Non-destructive | Excellent (Online streams) |
| **2. Flatten & Full Sort** | O(N log N) | O(N log N) | O(N log N) | O(N) | O(G) | High (linear array scan) | Non-destructive | Offline |
| **3. Event Line Sweep** | O(N log N) | O(N log N) | O(N log N) | O(N) | O(G) | Moderate | Non-destructive | Offline |
| **4. Dense Time Bitmap** | O(T) | O(T) | O(T) | O(T) (10^8 bits) | O(G) | Low | Non-destructive | Unusable |

*(Note: G is the count of free time gaps; K <= 50, N <= 25,000, T <= 10^8.)*

---

### 5. Production Implementations (C# & Python)

```csharp
/*
 * ============================================================================
 * HEADER ANCHOR BLOCK: Employee Free Time (LeetCode #759)
 * ============================================================================
 * Core Pattern      : K-Way Stream Merge via PriorityQueue (Interval Complement)
 * Time Complexity   : O(N log K) where N = total intervals, K = employee count
 * Space Complexity  : O(K) Auxiliary - Min-Heap contains at most K items at any time
 * Selection Rule    : Leverage pre-sorted employee intervals using K-Way merge; avoids O(N) sort.
 * Defensive Traps   : Strict inequality curr.start > prevEnd required to exclude zero-length gaps;
 *                     prevEnd must be updated via Math.Max to handle subsumed intervals.
 * ============================================================================
 */

using System;
using System.Collections.Generic;

public class Interval
{
    public int start;
    public int end;

    public Interval() { }

    public Interval(int _start, int _end)
    {
        start = _start;
        end = _end;
    }
}

public class Solution
{
    /// <summary>
    /// Lightweight state cursor tracking an employee's interval stream position.
    /// </summary>
    private readonly struct StreamCursor
    {
        public readonly int EmpIdx;
        public readonly int IntIdx;

        public StreamCursor(int empIdx, int intIdx)
        {
            EmpIdx = empIdx;
            IntIdx = intIdx;
        }
    }

    /// <summary>
    /// Finds all common finite free time intervals for all employees.
    /// Employs a K-way stream merge using PriorityQueue to achieve O(N log K) time and O(K) space.
    /// </summary>
    /// <param name="schedule">List of employees, each having a sorted list of non-overlapping intervals.</param>
    /// <returns>Sorted list of finite common free time intervals.</returns>
    public IList<Interval> EmployeeFreeTime(IList<IList<Interval>> schedule)
    {
        // Guard Clauses
        if (schedule == null || schedule.Count == 0)
        {
            return Array.Empty<Interval>();
        }

        int k = schedule.Count;
        var result = new List<Interval>();

        // PriorityQueue tracks StreamCursor, prioritized by Interval.start ascending
        var minHeap = new PriorityQueue<StreamCursor, int>();

        // Step 1: Seed the min-heap with the first interval of each non-empty employee schedule
        for (int empIdx = 0; empIdx < k; empIdx++)
        {
            if (schedule[empIdx] != null && schedule[empIdx].Count > 0)
            {
                minHeap.Enqueue(new StreamCursor(empIdx, 0), schedule[empIdx][0].start);
            }
        }

        if (minHeap.Count == 0)
        {
            return result;
        }

        // Step 2: Establish initial busy horizon from the earliest starting interval
        var initialCursor = minHeap.Peek();
        int prevEnd = schedule[initialCursor.EmpIdx][0].end;

        // Step 3: Stream intervals in chronological order
        while (minHeap.Count > 0)
        {
            var cursor = minHeap.Dequeue();
            var currInterval = schedule[cursor.EmpIdx][cursor.IntIdx];

            // Decision Gate: Check for gap between current start and the established busy horizon
            if (currInterval.start > prevEnd)
            {
                // Invariant: Zero employees are working in [prevEnd, currInterval.start]
                result.Add(new Interval(prevEnd, currInterval.start));
                prevEnd = currInterval.end;
            }
            else
            {
                // Overlapping or touching interval: extend busy horizon
                prevEnd = Math.Max(prevEnd, currInterval.end);
            }

            // Step 4: Advance the employee's stream cursor if additional intervals exist
            int nextIntIdx = cursor.IntIdx + 1;
            if (nextIntIdx < schedule[cursor.EmpIdx].Count)
            {
                minHeap.Enqueue(
                    new StreamCursor(cursor.EmpIdx, nextIntIdx),
                    schedule[cursor.EmpIdx][nextIntIdx].start
                );
            }
        }

        return result;
    }
}

/// <summary>
/// Companion Implementation: Flatten & Full Sort Approach.
/// Simpler mental model, optimal when K approaches N or heap allocations must be avoided.
/// </summary>
public class SolutionFlattenSort
{
    public IList<Interval> EmployeeFreeTime(IList<IList<Interval>> schedule)
    {
        if (schedule == null || schedule.Count == 0) return Array.Empty<Interval>();

        var allIntervals = new List<Interval>();
        foreach (var empSchedule in schedule)
        {
            if (empSchedule != null)
            {
                allIntervals.AddRange(empSchedule);
            }
        }

        if (allIntervals.Count == 0) return Array.Empty<Interval>();

        // Sort all intervals by start time ascending
        allIntervals.Sort((a, b) => a.start != b.start ? a.start.CompareTo(b.start) : a.end.CompareTo(b.end));

        var result = new List<Interval>();
        int prevEnd = allIntervals[0].end;

        for (int i = 1; i < allIntervals.Count; i++)
        {
            var curr = allIntervals[i];
            if (curr.start > prevEnd)
            {
                result.Add(new Interval(prevEnd, curr.start));
                prevEnd = curr.end;
            }
            else
            {
                prevEnd = Math.Max(prevEnd, curr.end);
            }
        }

        return result;
    }
}
```

#### Python Implementation (3.11+)

```python
import heapq
from dataclasses import dataclass


@dataclass
class Interval:
    start: int
    end: int


def employee_free_time(schedule: list[list[Interval]]) -> list[Interval]:
    """
    K-Way Merge Sweep-Line using a bounded Min-Heap of size <= K.
    Time: O(N log K) | Auxiliary Space: O(K).
    """
    min_heap: list[tuple[int, int, int, Interval]] = []

    for emp_idx, emp_sched in enumerate(schedule):
        if emp_sched:
            first = emp_sched[0]
            heapq.heappush(min_heap, (first.start, emp_idx, 0, first))

    if not min_heap:
        return []

    _, emp_idx, item_idx, first = heapq.heappop(min_heap)
    prev_end = first.end
    if item_idx + 1 < len(schedule[emp_idx]):
        nxt = schedule[emp_idx][item_idx + 1]
        heapq.heappush(min_heap, (nxt.start, emp_idx, item_idx + 1, nxt))

    free_gaps: list[Interval] = []
    while min_heap:
        _, emp_idx, item_idx, curr = heapq.heappop(min_heap)

        if curr.start > prev_end:
            # Strict gap between merged busy horizon and next interval
            free_gaps.append(Interval(prev_end, curr.start))
            prev_end = curr.end
        else:
            # Overlapping or touching: extend the busy horizon
            prev_end = max(prev_end, curr.end)

        if item_idx + 1 < len(schedule[emp_idx]):
            nxt = schedule[emp_idx][item_idx + 1]
            heapq.heappush(min_heap, (nxt.start, emp_idx, item_idx + 1, nxt))

    return free_gaps
```

---

### 6. Senior Pitfalls & Defensive Traps
- **Regressing `prevEnd` on Subsumed Intervals:** A catastrophic bug occurs when updating `prevEnd = curr.end` without `Math.Max`. If an employee has a long shift [1, 10] followed by another employee's short shift [2, 4], assigning `prevEnd = 4` regresses the busy horizon. A subsequent shift [5, 7] would falsely detect a free window [4, 5] even though Employee 1 is actively working until time 10. Always use `prevEnd = Math.Max(prevEnd, curr.end)`.
- **Zero-Length Gap Ingestion (`>=` vs `>`):** When Employee A finishes at 3 and Employee B starts at 3, testing `curr.start >= prevEnd` would emit [3, 3]. The specification requires positive-length free time. Defend this invariant with strict inequality `curr.start > prevEnd`.
- **Memory Pressure in Flatten & Sort:** If each employee's schedule contains thousands of intervals, flattening them into a single list allocates an O(N) contiguous collection on the large object heap (LOH) if N is large, triggering expensive Gen 2 garbage collections. The K-way merge pattern keeps memory bounded strictly to O(K), which for K <= 50 is a negligible footprint residing entirely in processor L1 cache.
- **Unbounded Outer Intervals Trap:** Do not attempt to append `(-infinity, start)` or `(end, +infinity)`. The problem contract strictly defines output intervals as finite internal gaps between the first starting time and last ending time.

### 7. What to Say Out Loud (Live Interview Talk Track)
> *"Everyone is free during the gaps between merged busy intervals. Since each of the `K` employee schedules is already sorted, I don't need to flatten and sort all `N` intervals—I can stream them through a min-heap of size `K` keyed by `start`. Whenever the next popped interval has `curr.start > prevEnd`, I emit `[prevEnd, curr.start]`, and I always update `prevEnd = max(prevEnd, curr.end)` so subsumed intervals don't shrink our busy horizon. That runs in `O(N log K)` time and `O(K)` space."*


---

## 162. Is Graph Bipartite? (LeetCode #785)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#graph` `#bfs` `#dfs` `#graph-coloring` `#odd-length-cycle` |
| **LeetCode Link** | [Is Graph Bipartite?](https://leetcode.com/problems/is-graph-bipartite/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** There is an undirected graph with n nodes, where each node is numbered between 0 and n - 1. You are given a 2D array `graph`, where `graph[u]` is an array of adjacent nodes that node u is connected to. The graph has no self-loops and no parallel edges. A graph is bipartite if the nodes can be partitioned into two independent sets A and B such that every edge in the graph connects a node in set A and a node in set B. Return `true` if and only if the graph is bipartite.
- **Assumptions & Contracts:**
  - The graph is undirected: v in graph[u] <=> u in graph[v].
  - The graph is not guaranteed to be connected; it may consist of multiple disjoint components, trees, or isolated nodes.
  - Return boolean `true` if 2-colorable without monochromatic edges, else `false`.
- **Key Constraints:**
  - `n == graph.Length`
  - `1 <= n <= 100`
  - `0 <= graph[u].Length < n`
  - `0 <= graph[u][i] <= n - 1`
  - `graph[u]` does not contain `u` (no self-loops).
  - All values in `graph[u]` are distinct (no multi-edges).
- **Senior Edge Cases to Defend:**
  - **Disconnected Components (Forests):** E.g., vertices {0, 1} form a bipartite component, while vertices {2, 3, 4} form an odd triangle. Traversal must loop through all vertices 0 ... n - 1 as potential BFS seeds; searching only from vertex 0 creates a false positive.
  - **Isolated Vertices (graph[u] = []):** An isolated vertex has zero edges and trivially belongs to either set without conflict.
  - **Odd-Length Cycle (C_3, C_5, ...):** E.g., triangle 0-1-2-0. Impossible to 2-color; must immediately short-circuit to `false`.
  - **Even-Length Cycle (C_4, C_6, ...):** E.g., square 0-1-2-3-0. Perfectly 2-colorable; must return `true`.
  - **Complete Bipartite Graphs (K_m,n):** Densely connected across partitions with zero intra-partition edges.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** A classic graph rule says a graph can be split into two independent teams if and only if it has no odd-length cycles—which is the exact same thing as 2-coloring it. We paint each visited node one of two colors (`+1` or `-1`). Whenever we step from `u` to neighbor `v`, if `v` is uncolored we paint it `-color[u]`; if `v` already has the same color as `u`, we've hit an odd cycle and return `false`.
- **Sample 1:**
  - **Input:** `graph = [[1,2,3],[0,2],[0,1,3],[0,2]]`
  - **Output:** `false`
  - **Explanation:** Nodes 0, 1, 2 form a 3-cycle (triangle). If node 0 is Red, node 1 must be Blue, and node 2 must be Red (adjacent to 1). But node 2 is also adjacent to node 0 (both Red), violating bipartiteness.
- **Sample 2:**
  - **Input:** `graph = [[1,3],[0,2],[1,3],[0,2]]`
  - **Output:** `true`
  - **Explanation:** We can partition vertices into Set A = {0, 2} (Red) and Set B = {1, 3} (Blue). Every edge connects an element of Set A to an element of Set B.

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine you and I are splitting players into two scrimmage teams: Team Red and Team Blue. Every edge in the graph means "these two players are rivals and must be on opposite teams." We hand player `0` a Red jersey, give all of player `0`'s rivals Blue jerseys, give their rivals Red jerseys, and so on. If we ever run into two rivals already wearing the same color jersey, it's impossible to split them fairly, so we return `false`.

#### 3.2 The Naive Bottleneck & Redundant Computation
Trying all `2^n` possible ways to assign nodes to Team A and Team B takes exponential time (`2^100 approx 1.26 * 10^30`). Propagating colors with BFS or DFS checks every node and edge at most once in `O(V + E)` time.

#### 3.3 The Breakthrough Insight & Pattern Trigger
- **Two-Color Propagation:** Keep a 3-state array `colors` (`0` = unvisited, `1` = Team A, `-1` = Team B). For each edge `(u, v)`:
  - If `colors[v] == 0`, paint it `-colors[u]` and enqueue `v`.
  - If `colors[v] == colors[u]`, two neighbors share a color—an odd cycle exists, so return `false`.
- **Check Every Component:** The graph might be disconnected, so we loop `i = 0 .. n - 1` and start a BFS from every uncolored node.
- **How to Spot This Pattern in Unseen Problems:** Whenever a problem asks to **split items into two conflict-free groups** (`Possible Bipartition`, `Is Graph Bipartite?`, two-team scheduling with rivalries), immediately reach for **2-Coloring BFS/DFS** across all connected components.

#### 3.4 Cursor Semantics & Invariant Partition Architecture

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
graph TD
    N0["🔵 Node 0 (Color +1)"] --- N1["🟠 Node 1 (Color -1)"]
    N0 --- N3["🟠 Node 3 (Color -1)"]
    N1 --- N2["🔵 Node 2 (Color +1)"]
    N3 --- N2
    N1 -.->|"❌ Same Color = Odd Cycle!"| N3
    style N0 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style N2 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style N1 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style N3 fill:#fff3e0,stroke:#ef6c00,color:#e65100
```

- `i`: Active component scanning cursor traversing 0 ... n - 1.
- `queue`: FIFO BFS queue holding vertices whose neighbors are awaiting color propagation.
- `colors[]`: 3-state array where `colors[u] == 0` (unvisited), `1` (Team A), `-1` (Team B).

#### 3.5 State Transition Triggers & Decision Gates
1. **Component Sweep Gate:** Loop i = 0 ... n - 1. If `colors[i] != 0`, skip (component already certified). If `colors[i] == 0`, set `colors[i] = 1`, enqueue i, and initiate BFS.
2. **BFS Expansion Gate:** Dequeue vertex u. Let expected neighbor color be -colors[u].
3. **Neighbor Evaluation Gate (for each v in graph[u]):**
   - **Case A (`colors[v] == 0`):** Paint v <- -colors[u] and enqueue v.
   - **Case B (`colors[v] == colors[u]`):** Parity violation detected! Immediate terminal exit: return `false`.
   - **Case C (`colors[v] == -colors[u]`):** Consistent bipartite cross-edge. Continue traversal.
4. **Completion Gate:** If all components pass without violation, return `true`.

#### 3.6 Concrete Step-by-Step State Trace
Input: `graph = [[1,3],[0,2],[1,3],[0,2]]` (Square C_4: 0-1-2-3-0).

| Step | Action / Dequeue | Active Node | Neighbor v | State of `colors[v]` | Decision | Colors Array | Queue State |
| :---: | :--- | :---: | :---: | :---: | :--- | :--- | :--- |
| 1 | Seed Component 0 | 0 | - | - | Set `colors[0] = 1` | `[1, 0, 0, 0]` | `[0]` |
| 2 | Dequeue 0 | 0 | 1 | `0` (Uncolored) | Paint `colors[1] = -1`, Enqueue 1 | `[1, -1, 0, 0]` | `[1]` |
| 3 | Continued from 0 | 0 | 3 | `0` (Uncolored) | Paint `colors[3] = -1`, Enqueue 3 | `[1, -1, 0, -1]` | `[1, 3]` |
| 4 | Dequeue 1 | 1 | 0 | `1` (Opposite) | Valid cross-edge | `[1, -1, 0, -1]` | `[3]` |
| 5 | Continued from 1 | 1 | 2 | `0` (Uncolored) | Paint `colors[2] = 1`, Enqueue 2 | `[1, -1, 1, -1]` | `[3, 2]` |
| 6 | Dequeue 3 | 3 | 0 | `1` (Opposite) | Valid cross-edge | `[1, -1, 1, -1]` | `[2]` |
| 7 | Continued from 3 | 3 | 2 | `1` (Opposite) | Valid cross-edge | `[1, -1, 1, -1]` | `[2]` |
| 8 | Dequeue 2 | 2 | 1, 3 | `-1` (Opposite) | Both valid cross-edges | `[1, -1, 1, -1]` | `[]` |

Loop finishes; all vertices colored consistently. Returns `true`.

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1: Breadth-First Search (BFS) 2-Coloring (Optimal & Recommended):**
  - Level-by-level propagation naturally corresponds to graph bipartition distance layers.
  - Iterative execution with a single queue eliminates recursion stack overflow risks.
- **Approach 2: Depth-First Search (DFS) 2-Coloring:**
  - Recursively explores paths, passing inverted color parameter.
  - Clean and concise, but for pathological graph shapes (e.g. long degenerate chains of 10^5 vertices), recursion can exceed stack depth.
- **Approach 3: Disjoint Set Union (DSU / Union-Find) with 2V Nodes:**
  - Maintains sets for each node x and its complement x + V.
  - Adds edges (u, v + V) and (v, u + V). If Find(u) == Find(v), an odd cycle exists.
  - Useful in dynamic streaming graphs where edges are added online.

#### 4.2 Step-by-Step Natural Progression Flow
1. **Contract Validation:** Check non-null array; if n <= 1, return `true` immediately.
2. **Color Array Allocation:** Allocate `int[] colors = new int[n]`. Initialize with 0.
3. **Queue Allocation:** Pre-allocate `Queue<int>(n)` to prevent internal array growth churn.
4. **Component Loop:** Iterate i = 0 ... n - 1. If colors[i] == 0, seed colors[i] = 1, push to queue, and process BFS.
5. **BFS Processing:** While queue non-empty, pop u, check every neighbor v in graph[u]. If uncolored, color and enqueue; if same color, return `false`.
6. **Success Exit:** Return `true` if all components complete without contradiction.

#### 4.3 Alternative Approaches Analysis
- **Adjacency Matrix Powers (A^k):** In graph theory, (A^k)_ii counts closed walks of length k. Bipartiteness requires all odd powers of A to have zero trace. Computing matrix multiplications takes O(V^2.8) or O(V^3) time—far inferior to O(V + E) BFS.
- **Union-Find:** Operates in O((V + E) alpha(V)) time. Slightly slower than BFS due to tree pointer traversals, but excellent for incremental edge additions.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Approach | Time (Best) | Time (Avg) | Time (Worst) | Auxiliary Space | Output Space | Cache Locality | In-Place Mutability | Streaming Suitability |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. BFS 2-Coloring (Selected)** | O(1) | O(V + E) | O(V + E) | O(V) | O(1) | High (sequential queues) | Non-destructive | Offline |
| **2. DFS 2-Coloring** | O(1) | O(V + E) | O(V + E) | O(V) (stack) | O(1) | Moderate | Non-destructive | Offline |
| **3. Disjoint Set Union (2V)** | O(1) | O((V + E)alpha(V)) | O((V + E)alpha(V)) | O(V) | O(1) | High (flat arrays) | Non-destructive | Excellent (Online edges) |
| **4. Brute Force Partitioning** | O(E) | O(2^V * E) | O(2^V * E) | O(V) | O(1) | Low | Non-destructive | Unusable |

---

### 5. Production Implementations (C# & Python)

```csharp
/*
 * ============================================================================
 * HEADER ANCHOR BLOCK: Is Graph Bipartite? (LeetCode #785)
 * ============================================================================
 * Core Pattern      : 2-Coloring via Breadth-First Search (Odd-Cycle Detection)
 * Time Complexity   : O(V + E) - Every vertex and edge visited at most twice
 * Space Complexity  : O(V) Auxiliary - Color state array and BFS traversal queue
 * Selection Rule    : BFS with component loop guarantees all disconnected subgraphs are explored;
 *                     iterative execution protects against deep recursion stack overflow.
 * Defensive Traps   : Must loop through all vertices 0 to n - 1 to handle disconnected components/forests;
 *                     use trinary state (0: unvisited, 1: Color A, -1: Color B) to eliminate separate visited set.
 * ============================================================================
 */

using System;
using System.Collections.Generic;

public class Solution
{
    private const int Uncolored = 0;
    private const int ColorA = 1;
    private const int ColorB = -1;

    /// <summary>
    /// Determines whether an undirected graph can be partitioned into two independent sets (bipartite).
    /// Uses BFS graph coloring in O(V + E) time and O(V) auxiliary space.
    /// </summary>
    /// <param name="graph">Adjacency list representation where graph[u] contains neighbors of u.</param>
    /// <returns>True if the graph is bipartite; otherwise, false.</returns>
    public bool IsBipartite(int[][] graph)
    {
        // Guard Clause: Empty graph or singleton node is trivially bipartite
        if (graph == null || graph.Length <= 1)
        {
            return true;
        }

        int n = graph.Length;

        // Trinary color state: 0 = Uncolored, 1 = ColorA, -1 = ColorB
        var colors = new int[n];

        // Pre-allocate queue capacity to prevent dynamic buffer resizing
        var queue = new Queue<int>(capacity: n);

        // Component Loop: Defends against disconnected subgraphs / isolated vertices
        for (int i = 0; i < n; i++)
        {
            if (colors[i] != Uncolored)
            {
                continue;
            }

            // Seed BFS for the unvisited connected component
            colors[i] = ColorA;
            queue.Enqueue(i);

            while (queue.Count > 0)
            {
                int u = queue.Dequeue();
                int currentColor = colors[u];
                int expectedNeighborColor = -currentColor; // Invert color: 1 -> -1, -1 -> 1

                foreach (int v in graph[u])
                {
                    if (colors[v] == Uncolored)
                    {
                        // Assign opposite color and enqueue for neighbor propagation
                        colors[v] = expectedNeighborColor;
                        queue.Enqueue(v);
                    }
                    else if (colors[v] == currentColor)
                    {
                        // Invariant Violation: Monochromatic edge detected -> Odd cycle exists!
                        return false;
                    }
                    // Else: colors[v] == expectedNeighborColor (valid cross-edge, proceed)
                }
            }
        }

        return true;
    }
}

/// <summary>
/// Companion Implementation: Depth-First Search (DFS) 2-Coloring.
/// </summary>
public class SolutionDfs
{
    private const int Uncolored = 0;

    public bool IsBipartite(int[][] graph)
    {
        if (graph == null || graph.Length <= 1) return true;

        int n = graph.Length;
        var colors = new int[n];

        for (int i = 0; i < n; i++)
        {
            if (colors[i] == Uncolored && !DfsColor(i, 1, graph, colors))
            {
                return false;
            }
        }

        return true;
    }

    private static bool DfsColor(int u, int color, int[][] graph, int[] colors)
    {
        colors[u] = color;

        foreach (int v in graph[u])
        {
            if (colors[v] == color)
            {
                return false; // Monochromatic edge
            }

            if (colors[v] == Uncolored && !DfsColor(v, -color, graph, colors))
            {
                return false;
            }
        }

        return true;
    }
}
```

#### Python Implementation (3.11+)

```python
from collections import deque


def is_bipartite(graph: list[list[int]]) -> bool:
    """
    Multi-Source BFS 2-Coloring across all connected components.
    Time: O(V + E) | Auxiliary Space: O(V).
    """
    n = len(graph)
    # 0 = unvisited, 1 = Team A, -1 = Team B
    colors = [0] * n

    for start in range(n):
        if colors[start] != 0:
            continue

        colors[start] = 1
        queue = deque([start])

        while queue:
            u = queue.popleft()
            for v in graph[u]:
                if colors[v] == 0:
                    colors[v] = -colors[u]
                    queue.append(v)
                elif colors[v] == colors[u]:
                    # Monochromatic edge proves an odd-length cycle
                    return False

    return True
```

---

### 6. Senior Pitfalls & Defensive Traps
- **The Disconnected Component Blindspot:** The single most common bug in bipartite verification is starting BFS/DFS only from node `0` (`queue.Enqueue(0)` without an outer loop). If the graph consists of an even component containing node `0` and an isolated triangle {3, 4, 5}, the single BFS will declare the graph bipartite, producing an erroneous `true`. Always wrap traversal in an outer component sweep `for (int i = 0; i < n; i++)`.
- **Boolean State Array Insufficiency:** Attempting to represent state using `bool[] visited` and `bool[] color` creates ambiguity: an unvisited node defaults to `false`, which is indistinguishable from color `false`. A trinary integer state `0` (unvisited), `1` (Color A), `-1` (Color B) represents visited status and color simultaneously in a single scalar value, eliminating dual-array synchronization bugs and memory overhead.
- **Deep Recursion Call-Stack Exhaustion:** In graphs with 10^5 nodes structured as a long line graph (0-1-2-...-N), DFS recursion will create 10^5 stack frames, crashing with `StackOverflowException`. BFS uses a heap-allocated queue, handling arbitrary graph diameters without exhausting the call stack.
- **Self-Loop and Parallel Edge Invariants:** If inputs come from an unvalidated API, verify that no node contains a self-loop (`v == u`). A self-loop `(u, u)` creates a cycle of length 1 (odd cycle), instantly rendering the graph non-bipartite.

### 7. What to Say Out Loud (Live Interview Talk Track)
> *"A graph is bipartite if and only if it can be 2-colored with no two adjacent nodes sharing a color. I'll use a `colors` array (`0` unvisited, `1`, `-1`) and loop over every node `0 .. n - 1`—so disconnected components aren't missed—launching a BFS from each uncolored node. Whenever I see an uncolored neighbor I paint it `-colors[u]`; if a neighbor already has `colors[u]`, there's an odd cycle and I return `false`. This runs in `O(V + E)` time and `O(V)` space."*


---

## 163. Count All Valid Pickup and Delivery Options (LeetCode #1359)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🔴 Hard |
| **Priority** | ⚪ Reinforcement |
| **Pattern Tags** | `#math` `#combinatorics` `#dynamic-programming` `#modulo-arithmetic` |
| **LeetCode Link** | [Count All Valid Pickup and Delivery Options](https://leetcode.com/problems/count-all-valid-pickup-and-delivery-options/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given n orders, each order consists of a pickup service P_i and a delivery service D_i. Count all valid pickup and delivery sequences such that delivery D_i always occurs strictly after pickup P_i (P_i < D_i in temporal index). Since the answer can be very large, return it modulo 10^9 + 7.
- **Assumptions & Contracts:**
  - Every order i in [1, n] has exactly one pickup event P_i and one delivery event D_i, yielding exactly 2n total events in each sequence.
  - A sequence is valid if and only if for every i in [1, n], the index of P_i is strictly less than the index of D_i.
  - Result must be returned as a 32-bit signed integer in the range [0, 10^9 + 6].
- **Key Constraints:**
  - 1 <= n <= 500
- **Senior Edge Cases to Defend:**
  - **Base Case (n = 1):** Exactly one order: [P_1, D_1]. Returns 1.
  - **Intermediate 64-Bit Arithmetic Overflow:** At n = 500, intermediate products `ans * i * (2*i - 1)` easily exceed `int.MaxValue` (2.14 * 10^9). Calculations must use `long` (64-bit integer) arithmetic before applying modulo 10^9 + 7 at each iterative step.
  - **Upper Constraint (n = 500):** Without modulo, (1000)! / 2^500 has over 2,400 decimal digits. Continuous modular reduction prevents arbitrary-precision BigInteger allocation.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** This is a clean slot-insertion counting problem. Suppose we already have a valid sequence for `n - 1` orders (`2n - 2` events), which creates `(2n - 2) + 1 = 2n - 1` gaps/slots where we can insert the new pair `(P_n, D_n)`. Placing both in the same slot (`P_n` right before `D_n`) gives `2n - 1` choices; placing them in two different slots gives `C(2n - 1, 2)` choices. Adding those together gives `(2n - 1) + C(2n - 1, 2) = n * (2n - 1)` valid ways for each existing sequence.
- **Sample 1:**
  - **Input:** `n = 1`
  - **Output:** `1`
  - **Explanation:** Only `(P1, D1)` is valid.
- **Sample 2:**
  - **Input:** `n = 2`
  - **Output:** `6`
  - **Explanation:** All valid sequences: `(P1, D1, P2, D2)`, `(P1, P2, D1, D2)`, `(P1, P2, D2, D1)`, `(P2, D2, P1, D1)`, `(P2, P1, D2, D1)`, `(P2, P1, D1, D2)`. Total = 1 * (2 * (2 * 2 - 1)) = 1 * 6 = 6.
- **Sample 3:**
  - **Input:** `n = 3`
  - **Output:** `90`
  - **Explanation:** f(3) = f(2) * 3 * (2 * 3 - 1) = 6 * 3 * 5 = 90.

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine you and I are managing a delivery driver's daily route sheet. We already have `n - 1` orders scheduled (`2n - 2` stops), and a new customer calls in. We need to slip their pickup `P_n` and delivery `D_n` into the existing list without changing the order of earlier stops. There are `2n - 1` spaces (before, between, and after existing stops). We can put `P_n` and `D_n` in the same space (`2n - 1` ways), or pick any two spaces—earlier for `P_n`, later for `D_n` (`C(2n - 1, 2)` ways). Simplifying `(2n - 1) + (2n - 1)(2n - 2) / 2` gives `n * (2n - 1)`, so every existing route branches into `n * (2n - 1)` valid new routes.

#### 3.2 The Naive Bottleneck & Redundant Computation
Generating all `(2n)!` permutations with backtracking and filtering them takes `1000!` steps for `n = 500`, which is completely impossible. Using the step-by-step counting rule solves it in a single loop of `n` multiplications (`O(N)` time, `O(1)` space).

#### 3.3 The Breakthrough Insight & Pattern Trigger
- **Half-and-Half Symmetry Trick:** Out of all `(2n)!` permutations of `2n` events, for any single order `i`, `P_i` appears before `D_i` in exactly half of them. Since each pair's relative order is independent, the total valid count is `(2n)! / 2^n`.
- **Factoring Away the Division:** Pairing each even factor `2k` in `(2n)!` with a `2` in `2^n` cancels out the denominator (`2k / 2 = k`), leaving the product `Product(k=1..n) k * (2k - 1)`.
- **Step-by-Step Counting Rule:**
  - `dp[1] = 1`
  - `dp[k] = (dp[k - 1] * k * (2k - 1)) mod (10^9 + 7)`
  - No factorials and no modular division needed!
- **How to Spot This Pattern in Unseen Problems:** Whenever a problem asks to **"count all valid orderings of `N` paired events where `A_i` must come before `B_i`"** (modulo `10^9 + 7`), reach for **Slot Insertion** or **Pairwise Symmetry (`(2n)! / 2^n`)** to derive an `O(N)` recurrence.

#### 3.4 Cursor Semantics & Invariant Partition Architecture

When transitioning from `n - 1` orders to `n` orders, the existing `2n - 2` events create `S = 2n - 1` insertion slots (before, between, and after existing events):

| Placement Strategy for `(P_n, D_n)` | Valid Slot Count | Algebraic Simplification |
| :--- | :--- | :--- |
| **Same slot** (`P_n` immediately before `D_n`) | `S = 2n - 1` | `2n - 1` |
| **Different slots** (`P_n` in earlier slot, `D_n` in later slot) | `C(S, 2) = (2n - 1)(2n - 2) / 2` | `(2n - 1)(n - 1)` |
| **Total choices for order `n`** | `(2n - 1) * [1 + (n - 1)]` | **`n * (2n - 1)`** |

- `i`: Order index progressing from 2 to n.
- `ans`: Cumulative valid sequences modulo 10^9 + 7.
- `multiplier`: `i * (2i - 1)`, representing the branching factor for order `i`.

#### 3.5 State Transition Triggers & Decision Gates
1. **Base Case Initialization:** Set `long ans = 1`.
2. **Inductive Loop Gate:** Iterate order count i from 2 to n:
   - Calculate available insertion slots: spaces = 2i - 1.
   - Calculate combinatorial multiplier: ways = i * spaces.
   - Apply modular multiplication: ans = (ans * ways) mod 10^9 + 7.
3. **Termination Gate:** Cast `ans` to `int` and return.

#### 3.6 Concrete Step-by-Step State Trace
Trace for n = 1 ... 5 with Modulo 10^9 + 7:

| Step `i` | Sequence Length Before (`2i - 2`) | Slots (`2i - 1`) | Multiplier `i(2i - 1)` | Calculation (`ans_prev * mult`) | Cumulative `ans` Modulo `10^9+7` |
| :---: | :---: | :---: | :---: | :---: | :---: |
| i = 1 | 0 | 1 | 1 * 1 = 1 | Base Seed | **1** |
| i = 2 | 2 | 3 | 2 * 3 = 6 | 1 * 6 = 6 | **6** |
| i = 3 | 4 | 5 | 3 * 5 = 15 | 6 * 15 = 90 | **90** |
| i = 4 | 6 | 7 | 4 * 7 = 28 | 90 * 28 = 2,520 | **2,520** |
| i = 5 | 8 | 9 | 5 * 9 = 45 | 2,520 * 45 = 113,400 | **113,400** |

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1: Iterative Dynamic Programming / Multiplier Accumulation (Optimal):**
  - Time: O(N) single loop with scalar multiplications.
  - Auxiliary Space: O(1) scalar variables, zero heap allocations.
  - Most robust against overflow and completely eliminates division/modular inverse arithmetic.
- **Approach 2: Factorial with Modular Inverse:**
  - Computes (2n)! mod M and multiplies by (2^n)^-1 mod M via Fermat's Little Theorem (2^n(M-2) mod M).
  - Requires O(N) for factorial plus O(log M) for modular exponentiation. Unnecessary overhead compared to Approach 1.

#### 4.2 Step-by-Step Natural Progression Flow
1. **Contract Validation:** Check that n >= 1. If n == 1, return 1.
2. **Accumulator Initialization:** Declare `long ans = 1` and define constant `MOD = 1_000_000_007`.
3. **Linear Induction:** Loop i from 2 to n:
   - Multiply `ans = (ans * (2L * i - 1) % MOD * i) % MOD`.
4. **Cast & Return:** Return `(int)ans`.

#### 4.3 Alternative Approaches Analysis
- **Permutation Backtracking:** O((2n)!), completely non-viable for n > 5.
- **2D DP Memoization `dp[unpicked][undelivered]`:**
  - Let `dp[p][d]` be the number of valid sequences with p pickups remaining and d deliveries remaining.
  - State transitions:
    - Pick an order: p * dp[p - 1][d]
    - Deliver an order: (d - p) * dp[p][d - 1] (can only deliver orders that have already been picked).
  - Time: O(N^2), Space: O(N^2). Valid and educational, but strictly inferior to O(N) time and O(1) space.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Approach | Time (Best) | Time (Avg) | Time (Worst) | Auxiliary Space | Output Space | Cache Locality | In-Place Mutability | Streaming Suitability |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Iterative DP Multiplier (Selected)** | O(N) | O(N) | O(N) | O(1) | O(1) | Optimal (pure registers) | Non-destructive | Online |
| **2. 2D DP State Table `dp[p][d]`** | O(N^2) | O(N^2) | O(N^2) | O(N^2) | O(1) | Moderate | Non-destructive | Offline |
| **3. Factorial + Fermat Modular Inverse** | O(N + log M) | O(N + log M) | O(N + log M) | O(1) | O(1) | Optimal | Non-destructive | Offline |
| **4. Backtracking Generation** | O((2N)!) | O((2N)!) | O((2N)!) | O(N) | O(1) | Low | Non-destructive | Unusable |

---

### 5. Production Implementations (C# & Python)

```csharp
/*
 * ============================================================================
 * HEADER ANCHOR BLOCK: Count All Valid Pickup and Delivery Options (LeetCode #1359)
 * ============================================================================
 * Core Pattern      : Combinatorial Dynamic Programming with Modular Arithmetic
 * Time Complexity   : O(N) - Single pass loop from 2 to N performing scalar multiplication
 * Space Complexity  : O(1) Auxiliary - Constant space state registers
 * Selection Rule    : Slot-placement recurrence: dp[i] = dp[i - 1] * i * (2i - 1) mod (10^9 + 7).
 * Defensive Traps   : Intermediate 64-bit integer overflow: cast operands to long before multiplying;
 *                     apply modulo reduction at every step to keep values strictly within [0, MOD - 1].
 * ============================================================================
 */

using System;

public class Solution
{
    private const int Modulo = 1_000_000_007;

    /// <summary>
    /// Computes the count of all valid pickup and delivery permutations for n orders modulo 10^9 + 7.
    /// Operates in optimal O(N) time and O(1) auxiliary space.
    /// </summary>
    /// <param name="n">Number of distinct customer orders.</param>
    /// <returns>Total valid order permutations modulo 10^9 + 7.</returns>
    public int CountOrders(int n)
    {
        // Guard Clause: Contract requires positive order count
        if (n <= 0)
        {
            throw new ArgumentOutOfRangeException(nameof(n), "Order count must be strictly positive.");
        }

        // Base case: n = 1 has exactly 1 valid sequence [P1, D1]
        long totalWays = 1;

        // Inductive Accumulator:
        // Inserting the i-th order into existing 2*(i - 1) sequence elements:
        // Available insertion spaces = 2*i - 1.
        // Ways to insert Pi and Di = (2*i - 1) * i.
        for (int i = 2; i <= n; i++)
        {
            long spaces = 2L * i - 1;
            long placementOptions = spaces * i;

            // Defensive modular multiplication to prevent 64-bit overflow
            totalWays = (totalWays * (placementOptions % Modulo)) % Modulo;
        }

        return (int)totalWays;
    }
}

/// <summary>
/// Companion Implementation: 2D State Dynamic Programming dp[unpicked, undelivered].
/// Included for architectural completeness to demonstrate state space exploration.
/// </summary>
public class Solution2DDP
{
    private const int Modulo = 1_000_000_007;

    public int CountOrders(int n)
    {
        if (n <= 0) return 0;

        // memo[unpicked, undelivered]
        var memo = new int[n + 1, n + 1];
        return Compute(n, n, memo);
    }

    private static int Compute(int unpicked, int undelivered, int[,] memo)
    {
        if (unpicked == 0 && undelivered == 0) return 1;
        if (unpicked < 0 || undelivered < 0 || undelivered < unpicked) return 0;

        if (memo[unpicked, undelivered] != 0) return memo[unpicked, undelivered];

        long ways = 0;

        // Option A: Pick an unpicked order
        if (unpicked > 0)
        {
            ways += (long)unpicked * Compute(unpicked - 1, undelivered, memo);
        }

        // Option B: Deliver an order that has already been picked
        int waitingForDelivery = undelivered - unpicked;
        if (waitingForDelivery > 0)
        {
            ways += (long)waitingForDelivery * Compute(unpicked, undelivered - 1, memo);
        }

        return memo[unpicked, undelivered] = (int)(ways % Modulo);
    }
}
```

#### Python Implementation (3.11+)

```python
def count_orders(n: int) -> int:
    """
    Inductive Slot-Insertion Recurrence: DP[i] = DP[i - 1] * i * (2i - 1) mod (10^9 + 7).
    Time: O(N) | Auxiliary Space: O(1).
    """
    if n <= 0:
        raise ValueError("n must be a positive integer.")

    mod = 1_000_000_007
    ans = 1
    for i in range(2, n + 1):
        # i * (2i - 1) ways to place (P_i, D_i) into the 2i - 1 available slots
        ans = (ans * i * (2 * i - 1)) % mod
    return ans
```

---

### 6. Senior Pitfalls & Defensive Traps
- **32-Bit Integer Multiplication Overflow:** In C#, multiplying two 32-bit integers that exceed 2^31 - 1 silently overflows without throwing an exception (in unchecked contexts), wrapping into negative values. If `totalWays` and `placementOptions` are evaluated as 32-bit `int`, the statement `(totalWays * placementOptions) % Modulo` wraps and produces erroneous negative outputs. Declare the accumulator as `long` and use `2L * i - 1`.
- **Premature Factorial Division Trap:** A common mathematical misconception is attempting to calculate `(2n)! / (2^n) mod M` using regular integer division `Factorial(2*n) / Pow(2, n) % MOD`. In modular arithmetic, standard division does not distribute over modulo: `(A / B) mod M != (A mod M) / (B mod M)`. Division modulo `M` requires computing the modular multiplicative inverse `B^(-1) == B^(M - 2) mod M` via Fermat's Little Theorem. The inductive slot multiplication `i * (2i - 1)` completely eliminates the need for division or inverses.
- **Unchecked BigInteger Heap Allocation:** Using `System.Numerics.BigInteger` to compute (2n)! and divide by 2^n will pass correctness tests, but dynamically allocates hundreds of heap buffers during digit multiplication, incurring severe memory allocation and garbage collection penalties. The scalar O(1) loop runs in under 1 microsecond with zero allocations.
- **Boundary Discrepancy (`n = 0`):** Ensure contracts defend against `n <= 0` by throwing `ArgumentOutOfRangeException` rather than returning 1 or negative values.

### 7. What to Say Out Loud (Live Interview Talk Track)
> *"If I already have a valid sequence for `i - 1` orders, that's `2i - 2` events, which creates `2i - 1` slots where I can insert `(P_i, D_i)`. Putting both in the same slot gives `2i - 1` ways, and putting them in two different slots gives `C(2i - 1, 2)` ways—which simplifies cleanly to `i * (2i - 1)`. So I just multiply `ans = (ans * i * (2i - 1)) % MOD` from `2` to `n` using 64-bit `long` arithmetic in `O(N)` time and `O(1)` space."*


---

## 164. Design Underground System (LeetCode #1396)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#design` `#hash-map` `#statistics` `#running-average` `#system-design` |
| **LeetCode Link** | [Design Underground System](https://leetcode.com/problems/design-underground-system/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** An underground railway system is tracking customer travel times between different stations to calculate average transit times. Implement the `UndergroundSystem` class:
  - `void CheckIn(int id, string stationName, int t)`: A customer with card ID `id` checks in at `stationName` at time `t`. A customer can only be checked into one place at a time.
  - `void CheckOut(int id, string stationName, int t)`: A customer with card ID `id` checks out from `stationName` at time `t`.
  - `double GetAverageTime(string startStation, string endStation)`: Returns the average transit duration from `startStation` to `endStation`. The average is computed from all previous direct trips between `startStation` and `endStation`.
- **Assumptions & Contracts:**
  - Calls to `CheckIn` and `CheckOut` are consistent and valid: a customer checks out only after checking in, and cannot check in twice concurrently.
  - All timestamps t are monotonically increasing per customer.
  - Answers within 10^-5 of the actual value will be accepted.
  - `GetAverageTime` will only be called after at least one customer has completed the specified route.
- **Key Constraints:**
  - `1 <= id, t <= 10^6`
  - `1 <= stationName.Length, startStation.Length, endStation.Length <= 10`
  - All station names consist of uppercase and lowercase English letters and digits.
  - At most `2 * 10^4` total calls to `CheckIn`, `CheckOut`, and `GetAverageTime`.
- **Senior Edge Cases to Defend:**
  - **Passenger State Cleanup (Memory Leak Defense):** Customers check in and out repeatedly across days. If check-in entries are not explicitly removed from the active dictionary upon checkout, memory grows unbounded (`O(Total Trips)` instead of `O(Active Passengers)`).
  - **String Allocation & GC Churn in Route Keys:** Constructing keys via string interpolation `$"{startStation}->{endStation}"` allocates new string objects on every checkout and average query, driving Gen 0 garbage collection pauses. Production design uses a zero-allocation `readonly struct RouteKey : IEquatable<RouteKey>`.
  - **Numeric Precision & Overflow:** Total duration must be accumulated using a 64-bit `long` to defend against integer overflow in high-volume production deployments.
  - **Querying Non-Existent Routes:** In untrusted API layers, `GetAverageTime` must defend against routes with zero completed journeys by throwing a descriptive exception or returning a defined fallback.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Decouple ephemeral in-flight transit state from permanent route-level aggregate statistics. Maintain two hash maps:
  1. `_activeCheckIns`: Maps `customerId -> (startStation, checkInTime)` representing in-transit passengers.
  2. `_routeStats`: Maps `RouteKey(start, end) -> (totalDuration, tripCount)` representing completed journey metrics.
  On `CheckIn`: Ingest into `_activeCheckIns`.
  On `CheckOut`: Evict customer from `_activeCheckIns`, compute trip duration t - t_start, and atomically update the running total and count in `_routeStats`.
  On `GetAverageTime`: Query `_routeStats` and compute totalDuration / tripCount in O(1) time.
- **Sample Execution Trace:**
  - `UndergroundSystem sys = new UndergroundSystem();`
  - `sys.CheckIn(45, "Leyton", 3);`
  - `sys.CheckIn(32, "Paradise", 8);`
  - `sys.CheckOut(45, "Waterloo", 15); // Duration = 15 - 3 = 12`
  - `sys.CheckOut(32, "Cambridge", 22); // Duration = 22 - 8 = 14`
  - `sys.GetAverageTime("Paradise", "Cambridge"); // returns 14.0`
  - `sys.CheckIn(10, "Leyton", 24);`
  - `sys.GetAverageTime("Leyton", "Waterloo"); // returns 12.0`
  - `sys.CheckOut(10, "Waterloo", 38); // Duration = 38 - 24 = 14`
  - `sys.GetAverageTime("Leyton", "Waterloo"); // (12 + 14) / 2 = 13.0`

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine you and I are designing the turnstile software for the London Underground. When a commuter taps in at an entrance gate, we store a tiny active-trip record (`station, time`) keyed by their card ID. When they tap out at their destination, we pull that record, compute `t - startTime`, add that duration and `+1` trip to the ledger for `(startStation, endStation)`, and **delete** their active-trip record so memory stays proportional to active riders—not everyone who ever rode the subway.

#### 3.2 The Naive Bottleneck & Redundant Computation
Storing a `List<int>` of every trip duration for each route leaks unbounded memory and makes `GetAverageTime` take `O(K)` time to sum the list. Storing just two running numbers (`totalDuration`, `tripCount`) per route makes `GetAverageTime` instant (`O(1)`).

#### 3.3 The Breakthrough Insight & Pattern Trigger
- **Just Two Numbers Per Route:** An average is `mu = (1 / K) * Sum(d_i) = totalDuration / tripCount`. We only ever need `(totalDuration, tripCount)` per route—each `CheckOut` updates them in `O(1)` (`totalDuration += dt`, `tripCount += 1`).
- **Bound Memory to Active Riders:** Evicting the passenger from `_activeCheckIns` on `CheckOut` keeps the active map bounded by concurrent riders (`|_activeCheckIns| <= Max Concurrent Active Passengers`), never total lifetime trips.
- **How to Spot This Pattern in Unseen Problems:** Whenever a design problem tracks **paired start/end events per ID** (`CheckIn`/`CheckOut`, session duration, request latency) and asks for **route-level averages or totals in `O(1)`**, pair an **evict-on-complete active session map** with a **running `(sum, count)` aggregate map**.

#### 3.4 Cursor Semantics & Invariant Partition Architecture

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    In["🚇 CheckIn(45, 'Leyton', 3)"] --> Active["Active Map<br/>45 -&gt; ('Leyton', 3)"]
    Active -->|"CheckOut(45, 'Waterloo', 15)<br/>Evict & dt = 12"| Agg["Route Aggregates<br/>('Leyton','Waterloo') -&gt; (12, 1)"]
    Agg -->|"GetAverageTime()"| Avg["🎯 12 / 1 = 12.0"]
    style In fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Active fill:#fff8e1,stroke:#f57f17,color:#e65100
    style Agg fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style Avg fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

- `_activeCheckIns`: Ephemeral hash table (`int id` -> `(string Station, int Time)`).
- `_routeStats`: Permanent aggregate hash table (`RouteKey` -> `(long TotalDuration, int TripCount)`).

#### 3.5 State Transition Triggers & Decision Gates
1. **CheckIn Gate:**
   - Ingest: `_activeCheckIns[id] = new CheckInRecord(stationName, t)`.
2. **CheckOut Gate:**
   - Probe & Evict: `_activeCheckIns.Remove(id, out var checkIn)`.
   - Calculate duration: Delta t = t - checkIn.Timestamp.
   - Route Key Resolution: Resolve `route = new RouteKey(checkIn.StationName, stationName)`.
   - Aggregate Update: If route exists, update `TotalDuration += duration` and `TripCount++`; else create new aggregate.
3. **GetAverageTime Gate:**
   - Probe: Query `_routeStats.TryGetValue(route, out var stats)`.
   - Evaluate: If found and `TripCount > 0`, return `(double)stats.TotalDuration / stats.TripCount`.

#### 3.6 Concrete Step-by-Step State Trace
Input Operations:
1. `CheckIn(10, "A", 3)`
2. `CheckIn(20, "B", 5)`
3. `CheckOut(10, "B", 10)` (Delta t = 7 on `A->B`)
4. `CheckIn(30, "A", 12)`
5. `CheckOut(30, "B", 25)` (Delta t = 13 on `A->B`)
6. `GetAverageTime("A", "B")`

| Step | Operation | `_activeCheckIns` State | `_routeStats["A->B"]` (Total, Count) | Output Returned |
| :---: | :--- | :--- | :---: | :---: |
| 1 | `CheckIn(10, "A", 3)` | `{ 10: ("A", 3) }` | Empty | `void` |
| 2 | `CheckIn(20, "B", 5)` | `{ 10: ("A", 3), 20: ("B", 5) }` | Empty | `void` |
| 3 | `CheckOut(10, "B", 10)` | `{ 20: ("B", 5) }` (10 evicted!) | `(7, 1)` | `void` |
| 4 | `CheckIn(30, "A", 12)` | `{ 20: ("B", 5), 30: ("A", 12) }` | `(7, 1)` | `void` |
| 5 | `CheckOut(30, "B", 25)` | `{ 20: ("B", 5) }` (30 evicted!) | `(7 + 13 = 20, 2)` | `void` |
| 6 | `GetAverageTime("A", "B")` | `{ 20: ("B", 5) }` | `(20, 2)` | **`10.0`** (20 / 2) |

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1: Dual Map with Zero-Allocation Value-Tuple/Struct Key (Optimal):**
  - Uses `Dictionary<int, CheckInRecord>` and `Dictionary<RouteKey, RouteAggregate>`.
  - `RouteKey` implemented as `readonly struct` implementing `IEquatable<RouteKey>` with custom `HashCode.Combine`.
  - Strict O(1) amortized runtime across all three methods. Zero garbage collection heap allocations during lookups.
- **Approach 2: Dual Map with String Concatenation Key:**
  - Uses string keys: `string key = startStation + "->" + endStation`.
  - Correct and simple, but allocates a new string object on every checkout and average query. In heavy production streams (100,000 RPS), this induces GC thread pauses.

#### 4.2 Step-by-Step Natural Progression Flow
1. **Type Definitions:** Define `CheckInRecord` (struct) and `RouteKey` (value struct with `Equals` and `GetHashCode`).
2. **Field Declarations:** Instantiate `_activeCheckIns` and `_routeStats`.
3. **CheckIn Method:** Validate inputs; store record in `_activeCheckIns`.
4. **CheckOut Method:** Atomically remove customer record; compute duration; increment route aggregate.
5. **GetAverageTime Method:** Retrieve aggregate for route; return `TotalDuration / (double)TripCount`.

#### 4.3 Alternative Approaches Analysis
- **Full History Log (`Dictionary<Route, List<int>>`):** Takes O(1) for CheckIn/CheckOut, but O(K) for `GetAverageTime` and O(N) space. Severely sub-optimal.
- **ConcurrentDictionary for Multithreaded Execution:** Replaces standard dictionaries with `ConcurrentDictionary<int, CheckInRecord>` and lock-free thread-safe route accumulators. Essential for real-world high-concurrency microservices.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Approach | Time (Best) | Time (Avg) | Time (Worst) | Auxiliary Space | Output Space | Cache Locality | In-Place Mutability | Streaming Suitability |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Dual Map + Struct Key (Selected)** | O(1) | O(1) | O(1) | O(P + R) | O(1) | High (value structs) | Ephemeral purge | Optimal (Online streaming) |
| **2. Dual Map + String Key** | O(1) | O(1) | O(1) | O(P + R) + GC | O(1) | Moderate | Ephemeral purge | Online (with GC overhead) |
| **3. Full Trip List Storage** | O(1) | O(K) | O(K) | O(N) (unbounded) | O(1) | Low (fragmented lists) | Append-only | Poor |
| **4. Single Monolithic Event Log** | O(1) | O(N) | O(N) | O(N) | O(1) | Low | Append-only | Unusable |

*(Note: P = concurrent active passengers, R = distinct station pair routes, K = trips per route, N = total historical events.)*

---

### 5. Production Implementations (C# & Python)

```csharp
/*
 * ============================================================================
 * HEADER ANCHOR BLOCK: Design Underground System (LeetCode #1396)
 * ============================================================================
 * Core Pattern      : Dual Associative Architecture (Transient Session Map + Route Aggregator)
 * Time Complexity   : O(1) Amortized - CheckIn, CheckOut, and GetAverageTime all execute in O(1)
 * Space Complexity  : O(P + R) Auxiliary - P active in-transit passengers and R distinct travel routes
 * Selection Rule    : Custom readonly struct RouteKey eliminates string concatenation GC allocations;
 *                     sufficient statistics (sum, count) provide O(1) running average.
 * Defensive Traps   : Use Dictionary.Remove to purge transient check-ins upon checkout (prevents memory leaks);
 *                     accumulate duration in 64-bit long to defend against numeric overflow.
 * ============================================================================
 */

using System;
using System.Collections.Generic;

public class UndergroundSystem
{
    /// <summary>
    /// Lightweight value-type representing an in-flight passenger journey.
    /// Struct memory layout avoids heap allocation upon check-in.
    /// </summary>
    private readonly struct CheckInRecord
    {
        public readonly string StationName;
        public readonly int Timestamp;

        public CheckInRecord(string stationName, int timestamp)
        {
            StationName = stationName;
            Timestamp = timestamp;
        }
    }

    /// <summary>
    /// Zero-allocation, high-performance composite key for directional station pairs.
    /// Implements IEquatable to prevent boxing and provide deterministic hash distribution.
    /// </summary>
    private readonly struct RouteKey : IEquatable<RouteKey>
    {
        public readonly string StartStation;
        public readonly string EndStation;

        public RouteKey(string startStation, string endStation)
        {
            StartStation = startStation;
            EndStation = endStation;
        }

        public bool Equals(RouteKey other) =>
            string.Equals(StartStation, other.StartStation, StringComparison.Ordinal) &&
            string.Equals(EndStation, other.EndStation, StringComparison.Ordinal);

        public override bool Equals(object obj) =>
            obj is RouteKey other && Equals(other);

        public override int GetHashCode() =>
            HashCode.Combine(
                StringComparer.Ordinal.GetHashCode(StartStation),
                StringComparer.Ordinal.GetHashCode(EndStation));
    }

    /// <summary>
    /// Running sufficient statistics for a directed route.
    /// Maintains cumulative travel duration and total completed trip count.
    /// </summary>
    private sealed class RouteAggregate
    {
        public long TotalDuration;
        public int TripCount;

        public double AverageTime => (double)TotalDuration / TripCount;
    }

    // Ephemeral commuter ledger: CustomerId -> CheckInRecord
    private readonly Dictionary<int, CheckInRecord> _activeCheckIns;

    // Permanent route aggregate ledger: RouteKey -> RouteAggregate
    private readonly Dictionary<RouteKey, RouteAggregate> _routeStats;

    public UndergroundSystem()
    {
        _activeCheckIns = new Dictionary<int, CheckInRecord>();
        _routeStats = new Dictionary<RouteKey, RouteAggregate>();
    }

    /// <summary>
    /// Registers a passenger entering a station at a given timestamp.
    /// </summary>
    /// <param name="id">Unique passenger card identifier.</param>
    /// <param name="stationName">Departure station name.</param>
    /// <param name="t">Departure timestamp.</param>
    public void CheckIn(int id, string stationName, int t)
    {
        if (string.IsNullOrEmpty(stationName))
        {
            throw new ArgumentException("Station name cannot be null or empty.", nameof(stationName));
        }

        // Overwrites or registers passenger in active transit
        _activeCheckIns[id] = new CheckInRecord(stationName, t);
    }

    /// <summary>
    /// Registers a passenger exiting a station, computes journey duration,
    /// updates route running metrics, and purges the passenger from active memory.
    /// </summary>
    /// <param name="id">Unique passenger card identifier.</param>
    /// <param name="stationName">Arrival station name.</param>
    /// <param name="t">Arrival timestamp.</param>
    public void CheckOut(int id, string stationName, int t)
    {
        // Defensive Verification & Ephemeral Cleanup:
        // Remove passenger from active ledger to defend against unbounded memory leaks
        if (!_activeCheckIns.Remove(id, out var checkIn))
        {
            throw new InvalidOperationException($"Passenger {id} has no active check-in record.");
        }

        long duration = t - checkIn.Timestamp;
        var route = new RouteKey(checkIn.StationName, stationName);

        if (!_routeStats.TryGetValue(route, out var aggregate))
        {
            aggregate = new RouteAggregate();
            _routeStats[route] = aggregate;
        }

        aggregate.TotalDuration += duration;
        aggregate.TripCount++;
    }

    /// <summary>
    /// Computes the arithmetic mean of all completed trips between two stations in O(1) time.
    /// </summary>
    /// <param name="startStation">Departure station name.</param>
    /// <param name="endStation">Arrival station name.</param>
    /// <returns>Average travel duration in seconds/units.</returns>
    public double GetAverageTime(string startStation, string endStation)
    {
        var route = new RouteKey(startStation, endStation);
        if (_routeStats.TryGetValue(route, out var aggregate) && aggregate.TripCount > 0)
        {
            return aggregate.AverageTime;
        }

        throw new InvalidOperationException($"No completed journeys recorded between {startStation} and {endStation}.");
    }
}

/// <summary>
/// Companion Enterprise Implementation: Thread-Safe Concurrent Underground System.
/// Designed for high-throughput multi-threaded transit microservices.
/// </summary>
public class ConcurrentUndergroundSystem
{
    private readonly struct RouteKey : IEquatable<RouteKey>
    {
        public readonly string Start;
        public readonly string End;

        public RouteKey(string start, string end)
        {
            Start = start;
            End = end;
        }

        public bool Equals(RouteKey other) =>
            string.Equals(Start, other.Start, StringComparison.Ordinal) &&
            string.Equals(End, other.End, StringComparison.Ordinal);

        public override bool Equals(object obj) => obj is RouteKey other && Equals(other);

        public override int GetHashCode() =>
            HashCode.Combine(
                StringComparer.Ordinal.GetHashCode(Start),
                StringComparer.Ordinal.GetHashCode(End));
    }

    private sealed class ThreadSafeAggregate
    {
        private long _totalDuration;
        private int _tripCount;

        public void AddTrip(long duration)
        {
            System.Threading.Interlocked.Add(ref _totalDuration, duration);
            System.Threading.Interlocked.Increment(ref _tripCount);
        }

        public double GetAverage()
        {
            long total = System.Threading.Interlocked.Read(ref _totalDuration);
            int count = System.Threading.Volatile.Read(ref _tripCount);
            return count == 0 ? 0.0 : (double)total / count;
        }
    }

    private readonly System.Collections.Concurrent.ConcurrentDictionary<int, (string Station, int Time)> _checkIns;
    private readonly System.Collections.Concurrent.ConcurrentDictionary<RouteKey, ThreadSafeAggregate> _stats;

    public ConcurrentUndergroundSystem()
    {
        _checkIns = new System.Collections.Concurrent.ConcurrentDictionary<int, (string, int)>();
        _stats = new System.Collections.Concurrent.ConcurrentDictionary<RouteKey, ThreadSafeAggregate>();
    }

    public void CheckIn(int id, string stationName, int t) =>
        _checkIns[id] = (stationName, t);

    public void CheckOut(int id, string stationName, int t)
    {
        if (_checkIns.TryRemove(id, out var record))
        {
            long duration = t - record.Time;
            var route = new RouteKey(record.Station, stationName);
            var agg = _stats.GetOrAdd(route, _ => new ThreadSafeAggregate());
            agg.AddTrip(duration);
        }
    }

    public double GetAverageTime(string startStation, string endStation)
    {
        var route = new RouteKey(startStation, endStation);
        return _stats.TryGetValue(route, out var agg) ? agg.GetAverage() : 0.0;
    }
}
```

#### Python Implementation (3.11+)

```python
from collections import defaultdict


class UndergroundSystem:
    """
    Dual-Table Transit Aggregator with O(1) CheckIn, CheckOut, and GetAverageTime.
    Evicts completed trips from `_active_check_ins` to bound active-session memory.
    """

    def __init__(self) -> None:
        # passenger_id -> (start_station, check_in_time)
        self._active_check_ins: dict[int, tuple[str, int]] = {}
        # (start_station, end_station) -> [total_duration, trip_count]
        self._route_stats: dict[tuple[str, str], list[int]] = defaultdict(lambda: [0, 0])

    def check_in(self, id: int, station_name: str, t: int) -> None:
        self._active_check_ins[id] = (station_name, t)

    def check_out(self, id: int, station_name: str, t: int) -> None:
        # Pop active record so completed trips do not leak memory
        start_station, start_time = self._active_check_ins.pop(id)
        stats = self._route_stats[(start_station, station_name)]
        stats[0] += t - start_time
        stats[1] += 1

    def get_average_time(self, start_station: str, end_station: str) -> float:
        total_duration, trip_count = self._route_stats[(start_station, end_station)]
        return total_duration / trip_count if trip_count > 0 else 0.0
```

---

### 6. Senior Pitfalls & Defensive Traps
- **Unbounded Memory Leak from Orphaned Sessions:** In naive implementations, developers use `_activeCheckIns[id]` to store trips and simply overwrite on subsequent check-ins without removing upon checkout. In a long-running 24/7 cloud service, every customer who ever used the subway remains in the dictionary forever, causing continuous memory bloat until the process crashes with `OutOfMemoryException`. Calling `_activeCheckIns.Remove(id, out var checkIn)` guarantees that memory usage is proportional only to *active concurrent passengers*.
- **String Concatenation GC Allocation Churn:** Keys created via `startStation + "_" + endStation` allocate a new `string` object on the heap on every checkout and every average query. Under a high load of 20,000 operations, this produces tens of megabytes of short-lived heap allocations, triggering Gen 0/1 GC pauses. Encapsulating the pair into a `readonly struct RouteKey` with custom `GetHashCode()` and `Equals()` achieves zero heap allocations.
- **Integer Truncation in Running Average:** Performing integer division `aggregate.TotalDuration / aggregate.TripCount` truncates fractional seconds, failing precision tests. Always cast the numerator to `double`: `(double)TotalDuration / TripCount`.
- **Directional Asymmetry Violation:** Route `A -> B` is physically distinct from route `B -> A` (e.g. uphill vs downhill, different track congestion). The route key must strictly preserve directionality: `RouteKey("Leyton", "Waterloo")` must not match `RouteKey("Waterloo", "Leyton")`. The custom `RouteKey` struct guarantees direction-preserving equality and hash codes.

### 7. What to Say Out Loud (Live Interview Talk Track)
> *"I'll separate active in-transit riders from completed route stats using two hash maps: `_activeCheckIns` maps `id -> (station, time)`, and `_routeStats` maps `(start, end) -> (totalDuration, tripCount)`. On `CheckOut`, I remove the rider's active entry so memory stays bounded by concurrent riders, compute `dt`, and add it to the route's running total and count. Using a `readonly struct RouteKey` avoids string-concatenation GC churn, and all three operations run in `O(1)` time."*
