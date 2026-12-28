# Phase 23: Amazon, Google & Uber Signature Questions

> **Focus:** Simultaneous multi-start BFS waves, binary search on a range of answers, dual-stack nested string parsing, route-level transit BFS, tree path prefix matching, monotonic stack subarray contributions, sorted two-pointer autocomplete, chronological user journey counting, and in-place pointer weaving.  
> **Source Curriculum:** Senior Algorithmic Mastery Curriculum — Phase 23 (Problems #133–#141)

---

## 133. Rotting Oranges (LeetCode #994)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core (Amazon / Google / Uber flagship) |
| **Pattern Tags** | `#multi-source-bfs` `#matrix-traversal` `#breadth-first-search` `#shortest-path` |
| **LeetCode Link** | [Rotting Oranges](https://leetcode.com/problems/rotting-oranges/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** You are given an m x n grid where each cell has one of three values:
  - `0` representing an empty cell,
  - `1` representing a fresh orange, or
  - `2` representing a rotten orange.
  Every minute, any fresh orange that is 4-directionally adjacent to a rotten orange becomes rotten. Return the minimum number of minutes that must elapse until no cell has a fresh orange. If this is impossible, return `-1`.
- **Assumptions & Contracts:**
  - Adjacency is strictly 4-directional (North, South, East, West); diagonals do not transmit rot.
  - All initially rotten oranges begin spreading rot simultaneously at t = 0.
  - Cells labeled `0` are inert obstacles that do not rot and block rot propagation.
- **Key Constraints:**
  - m == grid.Length
  - n == grid[i].Length
  - 1 <= m, n <= 10
  - grid[i][j] is `0`, `1`, or `2`.
- **Senior Edge Cases to Defend:**
  - **Zero Fresh Oranges Initially:** grid contains only `0`s and `2`s. Rot propagation terminates at t = 0; return `0` immediately.
  - **No Rotten Oranges with Fresh Present:** Fresh oranges exist, but zero rotten oranges exist. Spread cannot initiate; return `-1`.
  - **Unreachable Fresh Orange (Isolated Island):** A fresh orange is bounded entirely by `0`s or edges such that rot cannot reach it; return `-1`.
  - **Simultaneous Wavefront Collision:** Two distinct rotten oranges reach the same fresh orange at the same minute layer. Must be enqueued only once to avoid duplicate queue saturation.
  - **Single Cell Matrix (1 x 1):** `[[0]]` => 0, `[[1]]` => -1, `[[2]]` => 0.

---

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Multi-source Breadth-First Search (BFS) over an unweighted planar grid graph. Rot propagates like a parallel wavefront. The minimum time to rot all oranges corresponds to the maximum BFS depth required to reach every node with initial value `1`.
- **Sample 1:**
  - **Input:** `grid = [[2,1,1],[1,1,0],[0,1,1]]`
  - **Output:** `4`
  - **Explanation:**
    - Minute 0: `[[2,1,1],[1,1,0],[0,1,1]]` (Rotten at (0,0))
    - Minute 1: `[[2,2,1],[2,1,0],[0,1,1]]`
    - Minute 2: `[[2,2,2],[2,2,0],[0,1,1]]`
    - Minute 3: `[[2,2,2],[2,2,0],[0,2,1]]`
    - Minute 4: `[[2,2,2],[2,2,0],[0,2,2]]` (All oranges rotten; total elapsed = 4).
- **Sample 2:**
  - **Input:** `grid = [[2,1,1],[0,1,1],[1,0,1]]`
  - **Output:** `-1`
  - **Explanation:** The orange at cell `(2, 0)` is completely isolated from all rotten oranges by empty cells `0`.

---

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine forest fires ignited at multiple points simultaneously in a dense grid forest. Every minute, fire leaps exactly one unit in the 4 cardinal directions. You do not simulate one fire, reset time, and simulate the second fire. Instead, you drop all fire ignition coordinates into a single queue at minute 0. You process the fire layer by layer (level-order traversal). Each complete round of burning represents one unit of wall-clock time. If green trees remain when the fire runs out of fuel, total combustion was impossible.

#### 3.2 The Naive Bottleneck & Redundant Computation
A naive approach might run an independent single-source BFS from each rotten orange to find the shortest distance to every fresh orange, then compute the minimum distance for each fresh orange, and finally take the maximum over all fresh oranges:
Time = O(R * (M x N))
where R is the count of rotten oranges. When R = O(M x N), this degrades to O((M x N)^2). Moreover, tracking per-cell minimum distances across multiple passes introduces unnecessary auxiliary storage and complex book-keeping.

#### 3.3 The Breakthrough Insight & Why It Works
If we drop **all initially rotten oranges into the queue together** before we start the clock, every orange in the queue at round `k` is guaranteed to be exactly `k` steps away from the nearest starting rotten orange. Because BFS explores layer by layer, the very first time a fresh orange is reached by any wave, that moment is guaranteed to be its earliest possible infection time. Each cell is visited at most once, bringing the runtime down from `O((M * N)^2)` to a clean `O(M * N)`.

#### 3.3.1 How to Recognize This Pattern in Unseen Problems
Look for problems on a grid or graph where **multiple starting points** spread something simultaneously at a constant rate (one step per minute or unit of time), and you are asked for the **minimum time until everything is reached** or the **shortest distance from any source**. Whenever you hear "simultaneously," "every minute adjacent cells," or "nearest exit/gate/source," think **Multi-Source BFS**: seed the queue with every starting point at distance `0` and let the waves race outward together.

#### 3.4 Cursor Semantics & Invariant Partition Architecture

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Q0["🕒 Minute t Queue: Rotten A, Rotten B, Rotten C"] --> N["🔍 Inspect 4-Directional Neighbors"]
    N --> C{"Fresh Orange (grid["nr"][nc] == 1)?"}
    C -->|"Yes"| M["✅ Mutate grid["nr"][nc] = 2 & freshCount--"]
    M --> Q1["🕒 Minute t+1 Queue: Newly Infected Oranges"]
    C -->|"No"| S["⏭️ Skip Empty (0) or Already Rotten (2)"]

    style Q0 fill:#ffebee,stroke:#c62828,color:#b71c1c
    style C fill:#fff8e1,stroke:#f57f17,color:#e65100
    style M fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Q1 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
```

#### 3.5 State Transition Triggers & Decision Gates
1. **Scan and Seed:** We walk through the entire grid once. Whenever we see a `2` (rotten orange), we enqueue its coordinates `(r, c)` so it joins the starting wave. Whenever we see a `1` (fresh orange), we increment `freshCount`.
2. **Immediate Short-Circuit:** If `freshCount` is already `0` after the scan, there is nothing left to rot, so we return `0` right away.
3. **Layer-by-Layer Wave Expansion:** While the queue is non-empty and `freshCount > 0`, we snapshot `levelSize = queue.Count` so we only process the current minute's oranges. For each orange in this layer, we check its 4 cardinal neighbors (`(-1,0), (1,0), (0,-1), (0,1)`). If a neighbor is inside the grid and holds a `1`, we immediately flip it to `2` (so no other orange enqueues it again), decrement `freshCount`, and enqueue it for the next minute. After finishing the layer, we increment `minutesElapsed`.
4. **Final Check:** Once the loop ends, if `freshCount == 0`, every orange rotted and we return `minutesElapsed`; otherwise, at least one fresh orange was isolated, so we return `-1`.

#### 3.6 Concrete Step-by-Step State Trace
Input: `grid = [[2,1,1],[1,1,0],[0,1,1]]`, m=3, n=3.
- Initial Scan: Rotten queue: `[(0,0)]`, `freshCount = 6`, `minutesElapsed = 0`.

| Minute (t) | Nodes Processed this Layer | Infected Neighbors Enqueued | Grid State After Step | Remaining `freshCount` | Queue State for Next Layer |
| :---: | :--- | :--- | :--- | :---: | :--- |
| **0** | `(0, 0)` | `(0, 1)`, `(1, 0)` | `[[2,2,1],[2,1,0],[0,1,1]]` | 4 | `[(0,1), (1,0)]` |
| **1** | `(0, 1)`, `(1, 0)` | From (0,1): `(0,2)`, `(1,1)`<br>From (1,0): none (1,1 already infected) | `[[2,2,2],[2,2,0],[0,1,1]]` | 2 | `[(0,2), (1,1)]` |
| **2** | `(0, 2)`, `(1, 1)` | From (0,2): none<br>From (1,1): `(2,1)` | `[[2,2,2],[2,2,0],[0,2,1]]` | 1 | `[(2,1)]` |
| **3** | `(2, 1)` | From (2,1): `(2,2)` | `[[2,2,2],[2,2,0],[0,2,2]]` | 0 | `[(2,2)]` |
| **4** | Loop terminates (`freshCount == 0`) | None | Unchanged | 0 | Empty |

Final result: `freshCount == 0` => return `4`.

**Edge-Case Dry Runs:**
- **Isolated Fresh Orange (`grid = [[2,1,1],[0,1,1],[1,0,1]]`):** The queue starts with `(0,0)` and `freshCount = 6`. After 4 minutes, all connected fresh oranges at `(0,1)`, `(0,2)`, `(1,1)`, `(1,2)`, and `(2,2)` are rotted, leaving `freshCount = 1` (cell `(2,0)` is walled off by `0`s). The queue empties, `freshCount > 0`, and we return `-1`.
- **No Fresh Oranges (`grid = [[0,2]]`):** Initial scan finds `freshCount = 0`. The pre-flight check triggers immediately and returns `0` without entering the BFS loop.

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Multi-Source BFS with In-Place Grid Modification:** We use the input matrix itself as the visited set by overwriting `1` with `2`. This achieves optimal O(1) extra spatial overhead beyond the BFS queue.
- **Why BFS over DFS:** DFS explores deep single branches, which fails to capture the simultaneous, uniform physical time expansion of the rot. Finding minimum time via DFS requires calculating all-pairs shortest paths or tracking minimal global timestamps per cell, causing redundant work.

#### 4.2 Step-by-Step Natural Progression Flow
1. We first scan the grid once to drop every initially rotten orange into the BFS queue and count how many fresh oranges exist.
2. If there are zero fresh oranges to begin with, we return `0` immediately so we do not waste any time.
3. We then process the queue one level at a time, where each level represents one minute, and we stop as soon as `freshCount` hits `0` so we never count an extra empty minute.
4. Finally, we return `minutesElapsed` if `freshCount` reached `0`, or `-1` if any fresh orange remained unreachable.

#### 4.2.1 What to Say Out Loud (45-Minute Interview Talk Track)
> "Since rot spreads simultaneously from every rotten orange at the same speed—one step per minute—this is a shortest-path problem on an unweighted grid with multiple starting points. Running a separate BFS from each rotten orange would repeat work across the grid, so instead I'll seed a single BFS queue with *all* rotten oranges at minute 0. That way, each level of the queue corresponds to one elapsed minute, and the first time any fresh orange is reached is guaranteed to be its earliest infection time. I'll also track `freshCount` so I can return `0` immediately if there are no fresh oranges, stop the loop the instant the last fresh orange rots, and mark cells as `2` the moment I enqueue them so we never enqueue the same cell twice."

#### 4.3 Alternative Approaches Analysis
- **Independent Single-Source BFS:** Run BFS from each rotten orange, taking cell-wise minimum over all sources. Runtime O(R * M * N), Space O(M * N). Strictly inferior to multi-source BFS.
- **Cell-by-Cell Simulation (Brute Force):** In each minute, scan all M x N cells to find fresh oranges adjacent to rotten ones, marking them with temporary state `3`, then convert `3` to `2`. Repeat until no new oranges rot. Time: O(K * M * N) where K <= M * N, yielding O((M * N)^2).

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Approach | Time (Best) | Time (Avg) | Time (Worst) | Aux Space | Output Space | Cache Locality | In-Place Mutability | Streaming Suitability |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Multi-Source BFS (Optimal)** | O(M * N) | O(M * N) | O(M * N) | O(M * N) (Queue) | O(1) | High | Mutates grid to mark visited | Low (requires full matrix) |
| **Simulation by Passes** | O(M * N) | O(M^2 * N^2) | O(M^2 * N^2) | O(1) | O(1) | Moderate | Mutates grid | Low |
| **All-Pairs Shortest Path** | O((MN)^2) | O((MN)^2) | O((MN)^2) | O(M * N) | O(1) | Low | Non-mutating | Low |

---

### 5. Production C# & Python Implementations

#### C# (.NET 8/9)

```csharp
/*
 * ============================================================================
 * HEADER ANCHOR BLOCK: LeetCode #994 - Rotting Oranges
 * ============================================================================
 * Core Pattern      : Multi-Source Breadth-First Search (Level-Order Wavefront)
 * Time Complexity   : O(M * N) - Every cell visited at most a constant number of times
 * Space Complexity  : O(M * N) - Queue holds at most all cells in the grid
 * Selection Rule    : Standard shortest path on unweighted grid with multiple concurrent sources.
 * Defensive Traps   : 1. Avoid incrementing minutes when queue has remaining nodes but no fresh oranges infected.
 *                     2. Check freshCount == 0 initially to return 0 immediately.
 *                     3. Mark grid[nr][nc] = 2 immediately upon enqueuing to prevent duplicate inserts.
 * ============================================================================
 */

using System;
using System.Collections.Generic;

public class Solution
{
    /// <summary>
    /// Computes the minimum minutes until no fresh oranges remain using Multi-Source BFS.
    /// </summary>
    /// <param name="grid">2D integer matrix representing empty, fresh, and rotten cells.</param>
    /// <returns>Minimum minutes elapsed, or -1 if impossible.</returns>
    public int OrangesRotting(int[][] grid)
    {
        // Guard Clause: Validate grid non-nullability and non-emptiness
        if (grid == null || grid.Length == 0 || grid[0].Length == 0)
        {
            return 0;
        }

        int rows = grid.Length;
        int cols = grid[0].Length;
        int freshCount = 0;
        var queue = new Queue<(int R, int C)>();

        // Phase 1: Ingestion & Multi-Source Frontier Seeding
        for (int r = 0; r < rows; r++)
        {
            for (int c = 0; c < cols; c++)
            {
                if (grid[r][c] == 2)
                {
                    queue.Enqueue((r, c));
                }
                else if (grid[r][c] == 1)
                {
                    freshCount++;
                }
            }
        }

        // Trivial Short Circuit: No fresh oranges to rot
        if (freshCount == 0)
        {
            return 0;
        }

        int minutesElapsed = 0;
        ReadOnlySpan<(int Dr, int Dc)> directions = stackalloc (int Dr, int Dc)[]
        {
            (-1, 0), // North
            (1, 0),  // South
            (0, -1), // West
            (0, 1)   // East
        };

        // Phase 2: Level-by-Level Multi-Source Wavefront Propagation
        while (queue.Count > 0 && freshCount > 0)
        {
            int levelSize = queue.Count;

            for (int i = 0; i < levelSize; i++)
            {
                var (currR, currC) = queue.Dequeue();

                foreach (var (dr, dc) in directions)
                {
                    int nextR = currR + dr;
                    int nextC = currC + dc;

                    // Boundary and state validity check
                    if (nextR >= 0 && nextR < rows && nextC >= 0 && nextC < cols && grid[nextR][nextC] == 1)
                    {
                        // Invariant: Mutate cell state immediately upon enqueueing to prevent duplicate exploration
                        grid[nextR][nextC] = 2;
                        freshCount--;
                        queue.Enqueue((nextR, nextC));
                    }
                }
            }

            minutesElapsed++;
        }

        // Phase 3: Defensive Post-Condition Verification
        return freshCount == 0 ? minutesElapsed : -1;
    }
}
```

#### Python (3.11+)

```python
from collections import deque


class Solution:
    def orangesRotting(self, grid: list[list[int]]) -> int:
        """
        Computes the minimum minutes until no fresh oranges remain using Multi-Source BFS.
        Time: O(M * N) | Space: O(M * N)
        """
        if not grid or not grid[0]:
            return 0

        rows, cols = len(grid), len(grid[0])
        fresh_count = 0
        queue: deque[tuple[int, int]] = deque()

        # Phase 1: Seed queue with all initially rotten oranges and count fresh ones
        for r in range(rows):
            for c in range(cols):
                if grid[r][c] == 2:
                    queue.append((r, c))
                elif grid[r][c] == 1:
                    fresh_count += 1

        # Short-circuit if there are no fresh oranges to begin with
        if fresh_count == 0:
            return 0

        minutes_elapsed = 0
        directions = ((-1, 0), (1, 0), (0, -1), (0, 1))

        # Phase 2: Level-order wavefront propagation; stop early once fresh_count hits 0
        while queue and fresh_count > 0:
            for _ in range(len(queue)):
                curr_r, curr_c = queue.popleft()
                for dr, dc in directions:
                    next_r, next_c = curr_r + dr, curr_c + dc
                    if 0 <= next_r < rows and 0 <= next_c < cols and grid[next_r][next_c] == 1:
                        # Mark rotten immediately upon enqueue to prevent duplicate visits
                        grid[next_r][next_c] = 2
                        fresh_count -= 1
                        queue.append((next_r, next_c))

            minutes_elapsed += 1

        return minutes_elapsed if fresh_count == 0 else -1
```

---

### 6. Senior Pitfalls & Defensive Traps
1. **The Trailing Minute Bug:** Incrementing `minutesElapsed` blindly at the end of every while loop iteration. If the queue finishes processing the last infected orange, a naive condition `while (queue.Count > 0)` will execute one extra iteration where no fresh oranges are infected, inflating the answer by +1. Defensive fix: Either guard with `while (queue.Count > 0 && freshCount > 0)` or use a flag `bool infectedAny = false` per level.
2. **Duplicate Enqueueing Vulnerability:** Delaying the state mutation (`grid[nr][nc] = 2`) until dequeueing. If multiple rotten oranges share a fresh neighbor, that neighbor will be added to the queue multiple times, ballooning memory to O((M * N)^2) and skewing time complexity. **Rule:** Mutate state *at the point of enqueueing*.
3. **Empty / Non-Uniform Jagged Arrays:** Defensive validation must verify `grid[0] != null` and consistent column lengths in production code.

---

## 134. Split Array Largest Sum (LeetCode #410)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🔴 Hard |
| **Priority** | ⭐ Core (Google flagship / Amazon / Uber) |
| **Pattern Tags** | `#binary-search-on-answer` `#greedy-feasibility` `#monotonic-predicate` `#divide-and-conquer` |
| **LeetCode Link** | [Split Array Largest Sum](https://leetcode.com/problems/split-array-largest-sum/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given an integer array `nums` and an integer `k`, split `nums` into `k` non-empty subarrays such that the largest sum of any subarray is minimized. Return the minimized largest sum of the split. A subarray is a contiguous part of the array.
- **Assumptions & Contracts:**
  - k is always <= nums.Length.
  - All elements nums[i] >= 0.
  - Subarrays must be contiguous; reordering elements is strictly forbidden.
- **Key Constraints:**
  - 1 <= nums.Length <= 1000
  - 0 <= nums[i] <= 10^6
  - 1 <= k <= min(50, nums.Length)
- **Senior Edge Cases to Defend:**
  - **k == nums.Length:** Each element forms its own subarray; the answer is strictly max(nums).
  - **k == 1:** The entire array is a single subarray; the answer is Sum nums.
  - **Large Sums Causing 32-bit Integer Overflow:** 1000 x 10^6 = 10^9, which fits in signed 32-bit int, but intermediate binary search sums (`left + right`) can reach 2 x 10^9 ~ 2^31-1. Must use 64-bit `long` for binary search boundaries.
  - **All Zeros:** `nums = [0, 0, 0], k = 2` => answer is `0`.

---

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Binary Search over the monotonic answer space combined with a greedy feasibility check. Instead of determining *how* to split, we guess a candidate maximum subarray sum S and test if the array can be partitioned into <= k subarrays where no subarray exceeds sum S.
- **Sample 1:**
  - **Input:** `nums = [7,2,5,10,8], k = 2`
  - **Output:** `18`
  - **Explanation:** There are four ways to split nums into two subarrays:
    - `[7]` and `[2,5,10,8]`: max sum = 25
    - `[7,2]` and `[5,10,8]`: max sum = 23
    - `[7,2,5]` and `[10,8]`: max sum = 18
    - `[7,2,5,10]` and `[8]`: max sum = 24
    The minimum largest sum is 18.
- **Sample 2:**
  - **Input:** `nums = [1,2,3,4,5], k = 2`
  - **Output:** `9`
  - **Explanation:** Optimal split: `[1,2,3]` (sum 6) and `[4,5]` (sum 9). Max sum = 9.

---

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine packing items into k shipping containers. Each container has a weight limit S. You cannot reorder items; they must roll into containers in order off a conveyor belt. If you choose a tiny weight limit S = 5, you need 20 containers (fails the <= k limit). If you choose a massive limit S = 1,000,000, all items fit into 1 container (feasible, but not minimal). As container capacity S increases, the required container count decreases monotonically. This monotonic relationship allows binary search to pinpoint the exact smallest capacity that requires <= k containers.

#### 3.2 The Naive Bottleneck & Redundant Computation
Dynamic Programming formulation:
DP[i][j] = min_p < i max(DP[p][j-1], Sum(m=p+1..i) nums[m])
- State Space: N x k
- Transition Cost: O(N) to evaluate all possible split points p.
- Total Time: O(k * N^2). For N = 1000, k = 50, k * N^2 = 5 x 10^7 operations. While it passes, it uses O(k * N) memory and is far slower than binary search.

#### 3.3 The Breakthrough Insight & Why It Works
Instead of trying every way to cut the array, flip the question around: **"If I pick a maximum allowed subarray sum `S`, can I split `nums` into `k` or fewer pieces without any piece exceeding `S`?"**
Notice how predictable this yes/no check is: if a limit `S` works, then any larger limit will also work because giving each container more room only makes packing easier. Conversely, if `S` is too small and forces more than `k` subarrays, any smaller limit will fail too. That gives us a clean `[False, False, ..., False, True, True, ..., True]` pattern where binary search can lock onto the very first `True`.

Our search bounds are exact:
- **Lowest possible limit (`low`):** The largest single number in `nums`, because no subarray can have a sum smaller than its own biggest element.
- **Highest possible limit (`high`):** The sum of the entire array, which corresponds to putting everything into a single subarray (`k = 1`).

#### 3.3.1 How to Recognize This Pattern in Unseen Problems
Whenever a problem asks you to **"minimize the maximum"** or **"maximize the minimum"** over contiguous partitions, capacities, or speeds, think **Binary Search on the Answer**. If you can't easily construct the optimal split directly, ask yourself: *"If someone gave me a candidate answer `X`, could I greedily verify whether `X` is feasible in `O(N)` time?"* If the answer is yes and feasibility flips monotonically from impossible to possible (or vice versa), binary search will find the exact boundary.

#### 3.4 Cursor Semantics & Invariant Partition Architecture

| Search Region | Candidate Sums `S` | Predicate `P(S)` | Interpretation & Pointer Update |
| :--- | :--- | :---: | :--- |
| **Too Small** | `[low ... mid_1]` | `False` | Requires `> k` subarrays; discard left half (`low = mid + 1`) |
| **Optimal Boundary** | `mid_target` | `True` (first) | Minimal feasible capacity |
| **Feasible** | `[mid_target ... high]` | `True` | Requires `<= k` subarrays; preserve candidate (`high = mid`) |

#### 3.5 State Transition Triggers & Decision Gates
1. **Greedy Feasibility Check (`CanSplit(nums, k, maxLimit)`):** We start with `subarraysNeeded = 1` and `runningSum = 0`, then walk through `nums` from left to right. If adding the current `num` keeps `runningSum + num <= maxLimit`, we add it to the current subarray. Otherwise, the current subarray is full, so we seal it, increment `subarraysNeeded`, and start a new subarray with `runningSum = num`. At the end, we return `true` if `subarraysNeeded <= k`.
2. **Binary Search Loop (`low < high`):** In each step, we test the midpoint `mid = low + (high - low) / 2`. If `CanSplit(nums, k, mid)` returns `true`, then `mid` is a valid answer—and an even smaller limit might still work—so we keep `mid` in our range by setting `high = mid`. If it returns `false`, `mid` is too tight, so we discard it and everything below it by setting `low = mid + 1`.
3. **Termination:** When `low` and `high` converge (`low == high`), `low` is guaranteed to be the smallest feasible maximum subarray sum.

#### 3.6 Concrete Step-by-Step State Trace
Input: `nums = [7, 2, 5, 10, 8]`, k = 2.
- low = max(7,2,5,10,8) = 10.
- high = 7 + 2 + 5 + 10 + 8 = 32.

| Iteration | low | high | mid | Greedy Split Simulation for Limit = mid | Subarrays Needed | Feasible (<= 2)? | Boundary Update |
| :---: | :---: | :---: | :---: | :--- | :---: | :---: | :--- |
| **1** | 10 | 32 | 21 | `[7,2,5] (14)`, `[10,8] (18)` | 2 | **True** | high = 21 |
| **2** | 10 | 21 | 15 | `[7,2,5] (14)`, `[10] (10)`, `[8] (8)` | 3 | **False** | low = 16 |
| **3** | 16 | 21 | 18 | `[7,2,5] (14)`, `[10,8] (18)` | 2 | **True** | high = 18 |
| **4** | 16 | 18 | 17 | `[7,2,5] (14)`, `[10] (10)`, `[8] (8)` | 3 | **False** | low = 18 |
| **End** | 18 | 18 | - | Terminated (low == high) | - | - | Return `18` |

**Edge-Case Dry Runs:**
- **All Zeros (`nums = [0, 0, 0], k = 2`):** Here `low = max(nums) = 0` and `high = sum(nums) = 0`. Since `low == high`, the loop does not even execute and we immediately return `0`.
- **Every Element in Its Own Subarray (`nums = [1, 4, 4], k = 3`):** Here `low = 4` and `high = 9`. At `mid = 6`, greedy splitting gives `[1,4]` and `[4]` (`2 <= 3`, feasible, `high = 6`). At `mid = 5`, `[1,4]` and `[4]` (`2 <= 3`, `high = 5`). At `mid = 4`, `[1]`, `[4]`, `[4]` (`3 <= 3`, `high = 4`). Loop ends with `low = 4`.

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Binary Search on Answer (Optimal):** Time complexity is O(N log(Sum nums - max nums)). For N = 1000 and sum 10^9, log_2(10^9) ~ 30, yielding ~ 30 x 1000 = 3 x 10^4 operations. Space is strictly O(1).
- **Dynamic Programming (Suboptimal):** Useful only if required to output all split indices or when arbitrary non-contiguous partitions are permitted.

#### 4.2 Step-by-Step Natural Progression Flow
1. First, we establish our exact search boundaries: `low` is the largest single element in `nums`, and `high` is the total sum of all elements.
2. While `low < high`, we pick the midpoint `mid` as our candidate maximum subarray sum.
3. We run a linear `O(N)` greedy pass to see if we can pack `nums` into `k` or fewer subarrays without any subarray exceeding `mid`.
4. If `mid` works, we pull `high` down to `mid` to see if an even smaller limit is possible; if it fails, we push `low` up to `mid + 1`.
5. Once `low == high`, we return `low` as the minimized largest sum.

#### 4.2.1 What to Say Out Loud (45-Minute Interview Talk Track)
> "A Dynamic Programming solution here would take `O(k * N^2)` time, but notice the structure of what we're optimizing: we want to minimize the largest subarray sum. Whenever I see 'minimize the maximum' over contiguous partitions, I check if I can binary search on the answer instead. If I guess a maximum capacity `S`, I can greedily pack elements left-to-right in `O(N)` time to check whether `k` subarrays are enough. Because a larger capacity only ever makes packing easier, the feasibility check is monotonic—`False` for small limits and `True` for large ones. So I'll binary search between `max(nums)` and `sum(nums)` using 64-bit integers to avoid overflow, keeping `high = mid` when feasible so I land on the exact smallest valid limit."

#### 4.3 Alternative Approaches Analysis
- **Top-Down Memoized DP:** DP(index, splitsLeft). Memoization table of size 1000 x 50. Evaluates splits recursively. Memory overhead O(N * k) and high recursion call stack overhead.
- **Bottom-Up Tabulation with Prefix Sums:** Tabulates DP[i][j] with monotonic queue optimization. Complex to implement without bugs in an interview setting.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Approach | Time (Best) | Time (Avg) | Time (Worst) | Aux Space | Output Space | Cache Locality | In-Place Mutability | Streaming Suitability |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Binary Search on Answer** | O(N) | O(N log S) | O(N log S) | O(1) | O(1) | Optimal | Non-mutating | High |
| **DP (Tabulation)** | O(k * N^2) | O(k * N^2) | O(k * N^2) | O(k * N) | O(1) | High | Non-mutating | Low |
| **DP + Monotonic Queue** | O(k * N) | O(k * N) | O(k * N) | O(N) | O(1) | Moderate | Non-mutating | Low |

---

### 5. Production C# & Python Implementations

#### C# (.NET 8/9)

```csharp
/*
 * ============================================================================
 * HEADER ANCHOR BLOCK: LeetCode #410 - Split Array Largest Sum
 * ============================================================================
 * Core Pattern      : Binary Search on Monotonic Answer Space + Greedy Feasibility
 * Time Complexity   : O(N * log(Sum - Max)) where N = nums.Length
 * Space Complexity  : O(1) Auxiliary Memory
 * Selection Rule    : Optimization problem minimizing a maximum value over contiguous partitions.
 * Defensive Traps   : 1. Use 64-bit 'long' for low, high, mid to prevent overflow.
 *                     2. Ensure low starts at Math.Max(element), not 0 or 1.
 *                     3. Ensure greedy check handles elements exactly equal to mid.
 * ============================================================================
 */

using System;

public class Solution
{
    /// <summary>
    /// Minimizes the largest subarray sum when splitting nums into k subarrays.
    /// </summary>
    public int SplitArray(int[] nums, int k)
    {
        // Guard Clauses
        if (nums == null || nums.Length == 0)
        {
            throw new ArgumentException("Array cannot be null or empty.", nameof(nums));
        }

        if (k <= 0 || k > nums.Length)
        {
            throw new ArgumentOutOfRangeException(nameof(k), "k must be between 1 and nums.Length.");
        }

        // Structural Invariant: Search space is bounded by [MaxElement, TotalSum]
        long low = 0;
        long high = 0;

        foreach (int val in nums)
        {
            if (val > low)
            {
                low = val;
            }
            high += val;
        }

        // Binary search for the minimal feasible maximum sum
        while (low < high)
        {
            long mid = low + ((high - low) >> 1);

            if (CanSplit(nums, k, mid))
            {
                // Invariant: mid is feasible; target lies in [low, mid]
                high = mid;
            }
            else
            {
                // Invariant: mid is infeasible; target lies in [mid + 1, high]
                low = mid + 1;
            }
        }

        return (int)low;
    }

    /// <summary>
    /// Greedy predicate: Determines if nums can be partitioned into <= k subarrays
    /// with no subarray sum exceeding maxSubarraySum.
    /// </summary>
    private static bool CanSplit(int[] nums, int k, long maxSubarraySum)
    {
        int requiredSubarrays = 1;
        long currentSubarraySum = 0;

        foreach (int num in nums)
        {
            // Defensive check: A single element cannot exceed the capacity
            if (num > maxSubarraySum)
            {
                return false;
            }

            if (currentSubarraySum + num <= maxSubarraySum)
            {
                currentSubarraySum += num;
            }
            else
            {
                // Capacity exceeded: Seal current subarray and start a new one
                requiredSubarrays++;
                currentSubarraySum = num;

                if (requiredSubarrays > k)
                {
                    return false; // Early pruning
                }
            }
        }

        return requiredSubarrays <= k;
    }
}
```

#### Python (3.11+)

```python
class Solution:
    def splitArray(self, nums: list[int], k: int) -> int:
        """
        Minimizes the largest subarray sum when splitting nums into k contiguous subarrays.
        Time: O(N * log(Sum - Max)) | Space: O(1)
        """
        if not nums:
            raise ValueError("Array cannot be empty.")
        if k <= 0 or k > len(nums):
            raise ValueError("k must be between 1 and len(nums).")

        def can_split(max_subarray_sum: int) -> bool:
            required_subarrays = 1
            current_sum = 0
            for num in nums:
                if current_sum + num <= max_subarray_sum:
                    current_sum += num
                else:
                    # Seal current subarray and start a new one with num
                    required_subarrays += 1
                    current_sum = num
                    if required_subarrays > k:
                        return False
            return True

        # Search space is bounded by [max(nums), sum(nums)]
        low, high = max(nums), sum(nums)
        while low < high:
            mid = low + (high - low) // 2
            if can_split(mid):
                # mid is feasible; try to find a smaller valid limit
                high = mid
            else:
                # mid is too small; must increase lower bound
                low = mid + 1

        return low
```

---

### 6. Senior Pitfalls & Defensive Traps
1. **The low = 0 Initialization Error:** Setting low = 0 or low = average(nums). If low < max(nums), the predicate `CanSplit` will encounter an element that individually exceeds `maxSubarraySum`. If not defensively guarded, `currentSubarraySum = num` will start a subarray whose sum immediately exceeds `maxSubarraySum`, triggering an infinite split loop.
2. **Binary Search Boundary Off-By-One:** Using `while (low <= high)` and `high = mid - 1`. If `mid` is feasible, discarding `mid` (`high = mid - 1`) can throw away the optimal answer. The invariant pattern for finding the first `True` in a `[False...True]` monotonic sequence requires:
   - When feasible: `high = mid` (preserve candidate).
   - When infeasible: `low = mid + 1` (discard infeasible).
   - Loop condition: `while (low < high)`.
3. **Subarray Count Overflow:** When splitting, remember that an initial non-empty partition starts with `requiredSubarrays = 1`, not `0`.

---

## 135. Decode String (LeetCode #394)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core (Google / Amazon signature stack question) |
| **Pattern Tags** | `#stack` `#string-parsing` `#recursion` `#state-machine` |
| **LeetCode Link** | [Decode String](https://leetcode.com/problems/decode-string/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given an encoded string, return its decoded string. The encoding rule is: `k[encoded_string]`, where the `encoded_string` inside the square brackets is being repeated exactly `k` times. `k` is guaranteed to be a positive integer. You may assume that the input string is always valid; there are no extra white spaces, square brackets are well-formed, etc.
- **Assumptions & Contracts:**
  - Digits are only for repeat numbers `k`. That is, digits do not appear inside the string content itself (e.g., `3[a]` is valid, `3[a2]` is invalid input).
  - Nesting can be arbitrarily deep: `3[a2[c]]` => `accaccacc`.
  - Non-bracketed characters may appear at any position: `2[abc]3[cd]ef`.
- **Key Constraints:**
  - 1 <= s.Length <= 30
  - `s` consists of lowercase English letters, digits, and square brackets `'['`, `']'`.
  - All integers in `s` are in the range [1, 300].
- **Senior Edge Cases to Defend:**
  - **Multi-Digit Repeat Counts:** E.g., `100[leetcode]`. The parser must accumulate digits iteratively (`k = k * 10 + digit`).
  - **Deep Nesting:** E.g., `2[a3[b2[c]]]`. Stacks must correctly maintain outer prefix strings during inner evaluations.
  - **Bare Characters Outside Brackets:** E.g., `abc3[cd]xyz`. Characters before and after bracket blocks must append seamlessly to the active builder.
  - **Single Repeat (k = 1):** `1[a]` => `a`.

---

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Context-switching parser utilizing dual stacks or call-stack recursion. A `'['` saves the active string and repetition factor, resetting the current buffer. A `']'` pops the previous string and repeat count, multiplies the current buffer, and prepends the saved prefix.
- **Sample 1:**
  - **Input:** `s = "3[a]2[bc]"`
  - **Output:** `"aaabcbc"`
- **Sample 2:**
  - **Input:** `s = "3[a2[c]]"`
  - **Output:** `"accaccacc"`
  - **Explanation:** Inner `2[c]` becomes `cc`. Then `a + cc` = `acc`. Outer `3[acc]` becomes `accaccacc`.
- **Sample 3:**
  - **Input:** `s = "2[abc]3[cd]ef"`
  - **Output:** `"abcabccdcdcdef"`

---

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Think of an operating system's process thread executing nested subroutine calls. As characters arrive, you write to the current local register (`currString`). When you encounter a multiplier followed by `[`, you are making a recursive function call: you push the current local register and the loop count onto the execution stack and open a fresh local scope. When you encounter `]`, the function returns: you take your finished local buffer, multiply it by the loop count, and append the result back into the caller's restored frame.

#### 3.2 The Naive Bottleneck & Redundant Computation
Attempting to evaluate inner brackets using repeated regex replacements or substring searches (`IndexOf('[')` and `LastIndexOf(']')`):
Scan string -> Locate innermost brackets -> Replace -> Repeat
Each replacement re-allocates strings and scans the entire string from scratch, resulting in O(D * L^2) time where D is nesting depth and L is string length. In contrast, a stack processes the token stream in a single linear pass O(N + OutputLength).

#### 3.3 The Breakthrough Insight & Why It Works
Every encoded string is built from plain letters and nested `count[inner_string]` blocks. Because brackets can nest inside other brackets, we need a way to pause what we are currently building, solve the inner block, and then stitch it back onto the outer string.

Using two parallel stacks gives us that exact pause-and-resume mechanism: at any character index `i`, `countStack` remembers the repeat counts for every open outer bracket we are still inside, while `stringStack` remembers the partial text we had already built in each of those outer scopes before the `[` opened.

#### 3.3.1 How to Recognize This Pattern in Unseen Problems
Look for problems with **nested brackets, parentheses, or expressions** where an outer context must be suspended while an inner sub-expression is evaluated and then merged back—such as `k[encoded_string]`, nested calculators, or HTML/XML tag validation. Whenever you see opening and closing delimiters that can nest arbitrarily deep, think **Stack-Based Context Switching** (either an explicit iterative stack or call-stack recursion).

#### 3.4 Cursor Semantics & Invariant Partition Architecture

| Token Type | State Mutation | Stack Action |
| :--- | :--- | :--- |
| **`digit`** | `currK = currK * 10 + (c - '0')` | None |
| **`'['`** | Reset `currK = 0`, `currString = ""` | Push `currK` to `countStack`; push `currString` to `stringStack` |
| **`'char'`** | `currString.Append(c)` | None |
| **`']'`** | `currString = prev + (currString * k)` | Pop `k` from `countStack`; pop `prev` from `stringStack` |

#### 3.5 State Transition Triggers & Decision Gates

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    CharInput{"🔍 Character c"} -->|"isDigit"| G1["🔢 currK = currK * 10 + (c - '0')"]
    CharInput -->|"is '['"| G2["📥 Push currK & currStr<br/>Reset currK = 0, currStr = empty"]
    CharInput -->|"isLetter"| G3["✏️ currStr.Append(c)"]
    CharInput -->|"is ']'"| G4["📤 Pop k & prevStr<br/>currStr = prevStr + (currStr * k)"]

    style CharInput fill:#fff8e1,stroke:#f57f17,color:#e65100
    style G1 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style G2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style G3 fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style G4 fill:#ffebee,stroke:#c62828,color:#b71c1c
```

We scan the input string one character `c` at a time and route it through four simple rules:
1. **Digit (`'0'`–`'9'`):** We shift our current multiplier `currK` by base 10 and add the new digit (`currK = currK * 10 + (c - '0')`) so multi-digit numbers like `100` are parsed cleanly.
2. **Opening Bracket (`'['`):** We are entering a deeper nested scope, so we push `currK` onto `countStack` and `currString` onto `stringStack` to save our place, then reset both to `0` and an empty buffer for the inner block.
3. **Letter (`'a'`–`'z'`):** We simply append the character to `currString`.
4. **Closing Bracket (`']'`):** The inner block is complete, so we pop `k` from `countStack` and `prevStr` from `stringStack`, append `currString` to `prevStr` `k` times, and make that merged result our active `currString`.

#### 3.6 Concrete Step-by-Step State Trace
Input: `s = "3[a2[c]]"`

| Step (i) | Token | `currK` | `currString` | `countStack` | `stringStack` | Action Taken |
| :---: | :---: | :---: | :--- | :--- | :--- | :--- |
| **0** | `'3'` | 3 | `""` | `[]` | `[]` | Accumulate multiplier |
| **1** | `'['` | 0 | `""` | `[3]` | `[""]` | Context push: save count 3 and empty prefix |
| **2** | `'a'` | 0 | `"a"` | `[3]` | `[""]` | Append character |
| **3** | `'2'` | 2 | `"a"` | `[3]` | `[""]` | Accumulate multiplier |
| **4** | `'['` | 0 | `""` | `[3, 2]` | `["", "a"]` | Context push: save count 2 and prefix `"a"` |
| **5** | `'c'` | 0 | `"c"` | `[3, 2]` | `["", "a"]` | Append character |
| **6** | `']'` | 0 | `"acc"` | `[3]` | `[""]` | Pop 2 and `"a"`; `"a" + "c"*2 = "acc"` |
| **7** | `']'` | 0 | `"accaccacc"` | `[]` | `[]` | Pop 3 and `""`; `"" + "acc"*3 = "accaccacc"` |

Final Output: `"accaccacc"`.

**Edge-Case Dry Runs:**
- **Multi-Digit Multiplier & Bare Characters (`s = "ab10[c]d"`):** `'a'` and `'b'` build `currString = "ab"`. `'1'` and `'0'` accumulate `currK = 10`. At `'['`, `10` and `"ab"` are pushed, and we start fresh. `'c'` builds `"c"`. At `']'`, we pop `10` and `"ab"`, yielding `"abcccccccccc"`. Finally, `'d'` appends directly to give `"abccccccccccd"`.
- **Single Repeat (`s = "1[a]"`):** `currK = 1` and `""` are pushed at `'['`, `'a'` is appended, and `']'` pops `1` and `""` to return `"a"`.

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1: Dual Stack Iterative (Production Standard):**
  - High performance, avoids potential stack overflow on deeply nested pathological inputs.
  - Two parallel stacks (`Stack<int>` and `Stack<StringBuilder>`).
- **Approach 2: Recursive Descent Parsing:**
  - Maintains state implicitly on the OS call stack. Elegant, but uses recursion stack space and requires passing an index pointer by reference.

#### 4.2 Step-by-Step Natural Progression Flow
1. We initialize `currK = 0`, an empty mutable buffer `currString`, and our two stacks (`countStack` and `stringStack`).
2. As we scan each character from left to right, we either build up `currK`, append a letter, push the current context onto the stacks on `'['`, or pop and expand on `']'`.
3. Once the single linear pass finishes, `currString` holds the completely decoded string, which we return.

#### 4.2.1 What to Say Out Loud (45-Minute Interview Talk Track)
> "Because encoded blocks can nest inside one another like `3[a2[c]]`, repeatedly finding and replacing innermost brackets would re-scan and re-allocate strings over and over. Instead, I can decode this in a single pass using two stacks—one for repeat counts and one for the partial string built before each `'['`. Whenever I hit `'['`, I save my current count and string onto the stacks and start a fresh buffer. When I hit `']'`, I pop the previous string and repeat count, append my finished inner buffer `k` times, and keep going. I'll also make sure to accumulate multi-digit numbers with `currK * 10 + digit` and use a `StringBuilder` in C# (or list join in Python) so string concatenation doesn't degrade performance."

#### 4.3 Alternative Approaches Analysis
- **Regex Expansion:** Repeatedly find the innermost `number[letters]` pattern using a regular expression and replace it with the repeated string. Highly inefficient (`O(N^2)` string copy operations) and fragile under complex recursion.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Approach | Time Complexity | Aux Space | Output Space | Call-Stack Risk | String Copy Overhead |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Dual Stack (Iterative)** | O(MaxK * N) | O(N) | O(Output) | None | Minimal (amortized `StringBuilder`) |
| **Recursive Descent** | O(MaxK * N) | O(N) | O(Output) | O(Depth) | Moderate |
| **Regex Iterative Search** | O(D * Output^2) | O(Output) | O(Output) | None | Catastrophic (multiple copies) |

---

### 5. Production C# & Python Implementations

#### C# (.NET 8/9)

```csharp
/*
 * ============================================================================
 * HEADER ANCHOR BLOCK: LeetCode #394 - Decode String
 * ============================================================================
 * Core Pattern      : Iterative Dual-Stack Parser
 * Time Complexity   : O(Output Length + S.Length) - Each char parsed once, builders expanded
 * Space Complexity  : O(N) Auxiliary Space - Stack depth bounded by nesting depth
 * Selection Rule    : Nested structure evaluation with variable multiplier tokens.
 * Defensive Traps   : 1. Accumulate multi-digit numbers (e.g. "100[a]").
 *                     2. Use StringBuilder rather than string concatenation in loops.
 *                     3. Correctly preserve sibling characters outside brackets.
 * ============================================================================
 */

using System;
using System.Collections.Generic;
using System.Text;

public class Solution
{
    /// <summary>
    /// Decodes an encoded string containing nested repetition patterns k[encoded_string].
    /// </summary>
    public string DecodeString(string s)
    {
        // Guard Clause
        if (string.IsNullOrEmpty(s))
        {
            return string.Empty;
        }

        var countStack = new Stack<int>();
        var stringStack = new Stack<StringBuilder>();
        var currentString = new StringBuilder();
        int currentK = 0;

        foreach (char c in s)
        {
            if (char.IsDigit(c))
            {
                // Multi-digit parsing invariant: shift base 10 and add digit
                currentK = (currentK * 10) + (c - '0');
            }
            else if (c == '[')
            {
                // Decision Gate: Save current context onto stacks and start fresh frame
                countStack.Push(currentK);
                stringStack.Push(currentString);

                currentK = 0;
                currentString = new StringBuilder();
            }
            else if (c == ']')
            {
                // Decision Gate: Pop enclosing frame context and multiply current buffer
                int repeatTimes = countStack.Pop();
                StringBuilder previousString = stringStack.Pop();

                // Append multiplied segment to previous scope's buffer
                for (int i = 0; i < repeatTimes; i++)
                {
                    previousString.Append(currentString);
                }

                // Current buffer becomes the fully merged parent buffer
                currentString = previousString;
            }
            else
            {
                // Ordinary alphabetical character
                currentString.Append(c);
            }
        }

        return currentString.ToString();
    }
}
```

#### Python (3.11+)

```python
class Solution:
    def decodeString(self, s: str) -> str:
        """
        Decodes an encoded string with nested k[encoded_string] patterns using dual stacks.
        Time: O(Output Length + len(s)) | Space: O(len(s))
        """
        if not s:
            return ""

        count_stack: list[int] = []
        string_stack: list[list[str]] = []
        current_chars: list[str] = []
        current_k = 0

        for ch in s:
            if ch.isdigit():
                # Accumulate multi-digit repeat counts
                current_k = current_k * 10 + int(ch)
            elif ch == "[":
                # Save outer scope and start a fresh inner frame
                count_stack.append(current_k)
                string_stack.append(current_chars)
                current_k = 0
                current_chars = []
            elif ch == "]":
                # Pop outer scope and append repeated inner substring
                repeat_times = count_stack.pop()
                prev_chars = string_stack.pop()
                prev_chars.extend(current_chars * repeat_times)
                current_chars = prev_chars
            else:
                current_chars.append(ch)

        return "".join(current_chars)
```

---

### 6. Senior Pitfalls & Defensive Traps
1. **The Multi-Digit Number Bug:** Writing `currentK = c - '0'` instead of `currentK = currentK * 10 + (c - '0')`. When k >= 10, this records only the last digit.
2. **String Allocation Bomb:** Using C# string concatenation (`prev += curr`) inside the repetition loop. This generates O(k) intermediate string heap objects, causing severe garbage collector pressure. Always mutate via `StringBuilder.Append()`.
3. **Loss of Outer Plaintext:** Forgetting that letters can precede or succeed brackets (`3[a]b`). Resetting `currentString` to empty rather than continuing from `stringStack.Pop()` will drop intervening letters.

---

## 136. Bus Routes (LeetCode #815)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🔴 Hard |
| **Priority** | ⭐ Core (Uber / Google flagship graph question) |
| **Pattern Tags** | `#breadth-first-search` `#dual-graph` `#hyper-graph` `#shortest-path-unweighted` |
| **LeetCode Link** | [Bus Routes](https://leetcode.com/problems/bus-routes/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** You are given an array `routes` representing bus routes where `routes[i]` is a bus route that the i-th bus repeats forever. For example, if `routes[0] = [1, 5, 7]`, this means that the 0-th bus travels in the sequence 1 -> 5 -> 7 -> 1 -> 5 -> 7 ... forever. You start at bus stop `source` and want to go to bus stop `target`. You cannot travel between stops outside of buses. Return the least number of buses you must take to travel from `source` to `target`. If it is impossible, return `-1`.
- **Assumptions & Contracts:**
  - Boarding a bus counts as taking 1 bus. Moving between stops on the *same* bus does NOT cost additional transfers.
  - A transfer occurs when switching from bus A to bus B at any common stop.
  - If `source == target`, you are already at your destination: cost is `0`.
- **Key Constraints:**
  - 1 <= routes.Length <= 500 (Maximum 500 distinct buses)
  - 1 <= routes[i].Length <= 10^5
  - Total stops across all routes Sum routes[i].Length <= 10^5
  - 0 <= routes[i][j] < 10^6
  - 0 <= source, target < 10^6
- **Senior Edge Cases to Defend:**
  - **`source == target`:** Return `0` immediately without searching.
  - **Source or Target Not in Any Route:** Return `-1` immediately.
  - **Disconnected Route Islands:** No overlapping transfer stops between source component and target component => -1.
  - **Routes with Duplicate Stops:** A route array might contain duplicates; deduplicate using sets if needed.

---

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Breadth-First Search on a **Dual Graph (Route Graph)**. Standard BFS on stops has up to 10^6 vertices and dense clique edges (O(L^2) per route), triggering TLE/MLE. Transforming the problem so that **buses are the graph nodes** reduces the state space to at most 500 nodes.
- **Sample 1:**
  - **Input:** `routes = [[1,2,7],[3,6,7]], source = 1, target = 6`
  - **Output:** `2`
  - **Explanation:** Take Bus 0 from stop 1 to stop 7. Transfer at stop 7 to Bus 1 to reach stop 6. Total buses = 2.
- **Sample 2:**
  - **Input:** `routes = [[7,12],[4,5,15],[6],[15,19],[9,12,13]], source = 15, target = 12`
  - **Output:** `-1`
  - **Explanation:** Impossible to travel between stop 15 and stop 12.

---

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine a traveler holding a transit pass. You do not care about walking between every pair of bus stops. You only care about **which bus lines you board**. Every bus route is a single "hyper-edge" connecting all its stops. If you board Bus 0, you instantly have zero-cost access to all stops on Bus 0. You look for any other bus that intersects with any stop of Bus 0 and board that bus. The number of buses boarded equals the BFS tree depth on the bus route graph.

#### 3.2 The Naive Bottleneck & Redundant Computation
- **Naive Formulation (Stop Graph):**
  Treat each stop as a node. For a route with K stops, add an edge between all O(K^2) pairs of stops.
  - For K = 10^5, K^2 = 10^10 edges => instant Memory Limit Exceeded and Time Limit Exceeded.
- **Dual Graph Formulation (Bus Graph):**
  Treat each **bus route** as a node (N <= 500). An undirected edge connects Bus i and Bus j if they share at least one stop.
  - Maximum vertices = 500. Maximum edges = C(500, 2) ~ 125,000. Search completes in under 15ms.

#### 3.3 The Breakthrough Insight & Why It Works
Instead of connecting stops to stops, we flip the graph around and build a lookup map from each stop to the list of bus routes that visit it (`stop -> list of bus IDs`).
Now each BFS layer represents **how many buses we have boarded so far**. At depth `d`, we have taken `d` buses. When we pop a bus from the queue, we scan every stop on its route: if we hit `target`, we immediately return `d`. Otherwise, for any stop we have not expanded yet, we enqueue all unvisited buses that pass through that stop for depth `d + 1`.
Tracking **both** `visitedBuses` (a boolean array of size up to 500) and `visitedStops` (a hash set) guarantees we never re-scan a bus route or re-examine a busy transfer hub twice.

#### 3.3.1 How to Recognize This Pattern in Unseen Problems
Look for shortest-path problems where **groups of nodes are connected for free**—like bus routes, subway lines, airline alliances, or word-group buckets—and the cost is measured in **switches or transfers between groups** rather than individual steps. Whenever expanding node-to-node edges would blow up into `O(K^2)` cliques, group the nodes by route or bucket and run BFS on the **groups** instead.

#### 3.4 Cursor Semantics & Invariant Partition Architecture

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    S["🚏 Source Stop"] -->|"stopToBuses map"| B1["🚌 Level 1 Buses (visitedBuses = true)"]
    B1 --> S0["🔍 Inspect All Stops on Bus (visitedStops.Add)"]
    S0 -->|"stop == target"| T["🎯 Return busesTaken"]
    S0 -->|"stopToBuses map"| B2["🚌 Level 2 Transfer Buses"]

    style S fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style B1 fill:#fff8e1,stroke:#f57f17,color:#e65100
    style T fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style B2 fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
```

#### 3.5 State Transition Triggers & Decision Gates
1. **Same-Stop Short-Circuit:** If `source == target`, we do not need to board any bus at all, so we return `0` immediately.
2. **Build the Stop-to-Bus Map:** We iterate through every route and record which bus IDs visit each stop. If either `source` or `target` never appears in this map, reaching the destination is impossible, so we return `-1`.
3. **Seed the First Bus Layer:** We enqueue every bus that passes through `source`, mark those buses as visited in `visitedBuses`, add `source` to `visitedStops`, and set `busesTaken = 1`.
4. **Expand Bus-by-Bus:** While the queue is non-empty, we process all buses in the current layer. For each stop along the current bus's route, if `stop == target`, we return `busesTaken`. Otherwise, if `visitedStops.Add(stop)` succeeds, we enqueue every unvisited bus serving that stop and mark it visited. After finishing the layer, we increment `busesTaken`.
5. **Unreachable Fallback:** If the queue empties without ever seeing `target`, we return `-1`.

#### 3.6 Concrete Step-by-Step State Trace
Input: `routes = [[1, 2, 7], [3, 6, 7]]`, `source = 1`, `target = 6`.
- `stopToBuses = { 1:[0], 2:[0], 7:[0, 1], 3:[1], 6:[1] }`
- Initial Queue: `[Bus 0]`, `visitedBuses = [true, false]`, `busesTaken = 1`.

| Level (`busesTaken`) | Dequeued Bus | Stops Examined | Target Found? | Unvisited Stops Added | Newly Enqueued Buses |
| :---: | :---: | :--- | :---: | :--- | :--- |
| **1** | Bus 0 | Stop 1, Stop 2, Stop 7 | No | `{1, 2, 7}` | Via Stop 7: Bus 1 is enqueued (`visitedBuses[1] = true`) |
| **2** | Bus 1 | Stop 3, Stop 6, Stop 7 | **Yes! (Stop 6 == target)** | - | **Terminate and return 2** |

**Edge-Case Dry Runs:**
- **`source == target` (`routes = [[1,2,7]], source = 1, target = 1`):** The upfront guard triggers before any map is built and returns `0` immediately.
- **Disconnected Components (`routes = [[7,12],[4,5,15],[6],[15,19],[9,12,13]], source = 15, target = 12`):** `stopToBuses[15]` seeds Bus 1 and Bus 3. They reach stops `4, 5, 19`, none of which connect to Bus 0 or Bus 4. The queue empties and we return `-1`.

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Dual BFS (Bus-Level State Space):** Because N <= 500, tracking visited buses with a flat boolean array `bool[500]` gives O(1) visited lookups and zero hash-collision overhead.
- **Why not Stop-Level BFS:** As demonstrated in section 3.2, building edges between stops is quadratic in the route size, which is completely intractable.

#### 4.2 Step-by-Step Natural Progression Flow
1. First, we handle the `source == target` edge case by returning `0` right away.
2. Next, we build a reverse lookup map from each stop to all bus IDs that visit it, returning `-1` if either `source` or `target` is absent.
3. We seed the BFS queue with every bus that stops at `source` and set `busesTaken = 1`.
4. We expand the BFS one bus-transfer layer at a time, checking every stop on each popped bus for `target` and using `visitedStops` plus `visitedBuses` so no stop or bus is ever expanded twice.
5. If we find `target`, we return `busesTaken`; if the queue runs dry, we return `-1`.

#### 4.2.1 What to Say Out Loud (45-Minute Interview Talk Track)
> "If we treat every bus stop as a graph node and connect stops on the same route, a single route of `10^5` stops would create billions of edges. Instead, notice there are at most `500` bus routes, and moving between stops on the *same* bus costs zero transfers. So I'll model the graph with **bus routes as the nodes** and run BFS where each level equals one bus taken. I'll build a `stop -> buses` map, seed the queue with all buses visiting `source`, and track both `visitedBuses` and `visitedStops` so a busy transfer station is never scanned repeatedly."

#### 4.3 Alternative Approaches Analysis
- **Explicit Route-to-Route Adjacency Graph:** Pre-build an adjacency matrix `bool[500, 500]` where `adj[i, j] = true` if routes i and j share a stop. Then run standard BFS from source-buses to target-buses. Valid and clean, but computing the intersection takes O(N^2 * L) upfront. The bipartite on-the-fly expansion avoids checking pairs that are never reached.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Approach | Time Complexity | Aux Space | Output Space | Bus Limit Scalability | Stop Limit Scalability |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Dual BFS (On-the-Fly)** | O(Sum |routes[i]|) | O(Sum |routes[i]|) | O(1) | Up to 10^4 buses | Up to 10^6 stops |
| **Precomputed Bus Adjacency**| O(N^2 * L) | O(N^2 + Sum L) | O(1) | N <= 1000 | Up to 10^6 stops |
| **Stop-Level Graph BFS** | O(Sum |routes[i]|^2) | O(Sum |routes[i]|^2) | O(1) | Fails (> 10^9 edges) | Fails |

---

### 5. Production C# & Python Implementations

#### C# (.NET 8/9)

```csharp
/*
 * ============================================================================
 * HEADER ANCHOR BLOCK: LeetCode #815 - Bus Routes
 * ============================================================================
 * Core Pattern      : Route-Level BFS (Bus-to-Bus Transfer Graph)
 * Time Complexity   : O(Sum of routes[i].Length) - Each stop and route processed once
 * Space Complexity  : O(Sum of routes[i].Length) - Storage for inverted stop-to-bus map
 * Selection Rule    : Shortest transfer path on routes where stops within a route have 0 cost.
 * Defensive Traps   : 1. source == target must return 0 immediately.
 *                     2. Track visitedStops to avoid re-examining the same stops across different buses.
 *                     3. Handle cases where source or target does not exist in any route.
 * ============================================================================
 */

using System;
using System.Collections.Generic;

public class Solution
{
    /// <summary>
    /// Computes the least number of buses required to travel from source to target stop.
    /// </summary>
    public int NumBusesToDestination(int[][] routes, int source, int target)
    {
        // Guard Clause: Already at destination requires 0 buses
        if (source == target)
        {
            return 0;
        }

        if (routes == null || routes.Length == 0)
        {
            return -1;
        }

        int numBuses = routes.Length;

        // Phase 1: Construct Inverted Index (Stop -> List of Bus Indices)
        var stopToBuses = new Dictionary<int, List<int>>();
        for (int busId = 0; busId < numBuses; busId++)
        {
            foreach (int stop in routes[busId])
            {
                if (!stopToBuses.TryGetValue(stop, out var busList))
                {
                    busList = new List<int>();
                    stopToBuses[stop] = busList;
                }
                busList.Add(busId);
            }
        }

        // Defensive Verification: If source or target are absent from transit system
        if (!stopToBuses.ContainsKey(source) || !stopToBuses.ContainsKey(target))
        {
            return -1;
        }

        // Phase 2: BFS Frontier Initialization
        var busQueue = new Queue<int>();
        var visitedBuses = new bool[numBuses];
        var visitedStops = new HashSet<int>();

        // Seed initial frontier with all buses that pass through the source stop
        foreach (int busId in stopToBuses[source])
        {
            visitedBuses[busId] = true;
            busQueue.Enqueue(busId);
        }

        visitedStops.Add(source);
        int busesTaken = 1;

        // Phase 3: Level-Order BFS on Bus Routes
        while (busQueue.Count > 0)
        {
            int levelSize = busQueue.Count;

            for (int i = 0; i < levelSize; i++)
            {
                int currentBus = busQueue.Dequeue();

                // Explore all stops accessible via the current bus
                foreach (int stop in routes[currentBus])
                {
                    // Target Detection Gate
                    if (stop == target)
                    {
                        return busesTaken;
                    }

                    // Invariant: Prune already explored stops to avoid repeated bus lookups
                    if (visitedStops.Add(stop))
                    {
                        // Enqueue all unvisited transfer buses passing through this stop
                        foreach (int nextBus in stopToBuses[stop])
                        {
                            if (!visitedBuses[nextBus])
                            {
                                visitedBuses[nextBus] = true;
                                busQueue.Enqueue(nextBus);
                            }
                        }
                    }
                }
            }

            busesTaken++;
        }

        return -1; // Target unreachable
    }
}
```

#### Python (3.11+)

```python
from collections import defaultdict, deque


class Solution:
    def numBusesToDestination(self, routes: list[list[int]], source: int, target: int) -> int:
        """
        Computes the minimum number of buses needed to travel from source to target.
        Time: O(Sum of len(route)) | Space: O(Sum of len(route))
        """
        if source == target:
            return 0
        if not routes:
            return -1

        # Phase 1: Build inverted index mapping each stop to the buses servicing it
        stop_to_buses: dict[int, list[int]] = defaultdict(list)
        for bus_id, route in enumerate(routes):
            for stop in route:
                stop_to_buses[stop].append(bus_id)

        if source not in stop_to_buses or target not in stop_to_buses:
            return -1

        # Phase 2: Seed BFS queue with all buses reachable from source
        queue: deque[int] = deque()
        visited_buses = [False] * len(routes)
        visited_stops: set[int] = {source}

        for bus_id in stop_to_buses[source]:
            visited_buses[bus_id] = True
            queue.append(bus_id)

        buses_taken = 1

        # Phase 3: Level-order BFS over bus hyper-edges
        while queue:
            for _ in range(len(queue)):
                curr_bus = queue.popleft()
                for stop in routes[curr_bus]:
                    if stop == target:
                        return buses_taken
                    if stop not in visited_stops:
                        visited_stops.add(stop)
                        for next_bus in stop_to_buses[stop]:
                            if not visited_buses[next_bus]:
                                visited_buses[next_bus] = True
                                queue.append(next_bus)

            buses_taken += 1

        return -1
```

---

### 6. Senior Pitfalls & Defensive Traps
1. **The Missing `source == target` Check:** If `source == target`, the algorithm might seed the queue with buses passing through `source` and return `1` instead of `0`. Always guard with an upfront short circuit.
2. **Missing `visitedStops` Pruning:** Tracking only `visitedBuses` and failing to track `visitedStops`. If a major transit hub (e.g., Central Station) is shared by 200 buses, every time a new bus visits Central Station it iterates through all 200 buses again, turning linear traversal into O(N * Stops). Tracking `visitedStops` guarantees each stop is expanded into its bus list exactly once.
3. **Queueing Stops Instead of Buses:** Falling back into stop-level queueing causes memory explosion. The queue must hold **bus indices**.

---

## 137. Step-By-Step Directions From a Binary Tree Node to Another (LeetCode #2096)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core (Amazon / Google flagship tree traversal) |
| **Pattern Tags** | `#binary-tree` `#lowest-common-ancestor` `#depth-first-search` `#path-compression` |
| **LeetCode Link** | [Step-By-Step Directions From a Binary Tree Node to Another](https://leetcode.com/problems/step-by-step-directions-from-a-binary-tree-node-to-another/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** You are given the `root` of a binary tree with `n` nodes. Each node is assigned a unique value from `1` to `n`. You are also given an integer `startValue` representing the value of the start node `s`, and an integer `destValue` representing the value of the destination node `t`. Find the shortest step-by-step directions going from node `s` to node `t`. A step can be one of:
  - `'U'`: Go from a node to its parent node.
  - `'L'`: Go from a node to its left child node.
  - `'R'`: Go from a node to its right child node.
  Return the step-by-step directions of the shortest path from node `s` to node `t`.
- **Assumptions & Contracts:**
  - All n node values are unique.
  - Both `startValue` and `destValue` exist in the tree.
  - `startValue != destValue`.
  - In a tree, the shortest path between any two nodes is unique and passes through their Lowest Common Ancestor (LCA).
- **Key Constraints:**
  - The number of nodes in the tree is n.
  - 2 <= n <= 10^5
  - 1 <= Node.val <= n
  - All Node.val are unique.
  - 1 <= startValue, destValue <= n
- **Senior Edge Cases to Defend:**
  - **Start is Ancestor of Dest:** Path consists entirely of `'L'` and `'R'` moves (zero `'U'`s).
  - **Dest is Ancestor of Start:** Path consists entirely of `'U'` moves (zero `'L'`/`'R'`s).
  - **Skewed Trees (Linked List Topology):** Height O(N) could trigger recursion stack overflow if not careful with recursion depth.
  - **Large Output Strings:** For N = 10^5, paths can be 10^5 characters long. Must avoid repeated string concatenations during backtracking.

---

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Find the path from `root` to `startValue` and the path from `root` to `destValue`. Discard their longest common prefix (the path to their Lowest Common Ancestor). Convert all remaining steps in the start path to `'U'` (climbing up to LCA), and append the remaining steps in the destination path (descending from LCA to dest).
- **Sample 1:**
  - **Input:** `root = [5,1,2,3,null,6,4], startValue = 3, destValue = 6`
  - **Output:** `"UURL"`
  - **Explanation:**
    - Root (5) to Start (3): `"LL"`
    - Root (5) to Dest (6): `"RL"`
    - Longest Common Prefix: `""` (Length 0, LCA is 5)
    - Up from 3 to 5: `"UU"`
    - Down from 5 to 6: `"RL"`
    - Combined: `"UURL"`
- **Sample 2:**
  - **Input:** `root = [2,1], startValue = 2, destValue = 1`
  - **Output:** `"L"`
  - **Explanation:** Root to 2 is `""`, Root to 1 is `"L"`. Common prefix length 0. Combined: `"L"`.

---

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine climbing a family genealogical tree from yourself to your second cousin. You both trace your lineage back to a common great-grandparent (the LCA). You climb straight up your family line to that great-grandparent (`U`, `U`, `U`), and then climb down the specific branch leading to your cousin (`L`, `R`). You never need to climb all the way back to the root of human history—you only climb to the point where your ancestral lineages diverge.

#### 3.2 The Naive Bottleneck & Redundant Computation
A common naive approach:
1. Run a DFS pass to find the Lowest Common Ancestor node.
2. Run a second DFS pass from the LCA to find `startValue`, reversing the path to make `'U'`.
3. Run a third DFS pass from the LCA to find `destValue`.
This requires 3 distinct tree traversals, complex tree node references, and building node-parent pointer maps with O(N) hash tables.

#### 3.3 The Breakthrough Insight & Why It Works
Every node in a binary tree has one unique trail of `'L'` and `'R'` turns starting from the `root`. If we record the path from `root` to `startValue` and the path from `root` to `destValue`, any shared steps at the very beginning of both strings trace the exact path down to their Lowest Common Ancestor (LCA)—the fork in the road where the two paths split apart.

Once we strip away that shared prefix, the shortest path between the two nodes is just two halves stitched together:
1. **Climb up to the fork:** Every remaining step in the `start` path becomes a `'U'` (moving up to a parent).
2. **Walk down to the target:** Every remaining step in the `dest` path stays as `'L'` or `'R'`.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    R["🌳 Root (Shared Prefix)"] -->|"Shared Path"| LCA["🔀 LCA Fork (Prefix Ends)"]
    LCA -->|"Remaining Start Steps -&gt; 'U'"| S["📍 Start Node"]
    LCA -->|"Remaining Dest Steps -&gt; 'L'/'R'"| D["🎯 Dest Node"]

    style R fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style LCA fill:#fff8e1,stroke:#f57f17,color:#e65100
    style S fill:#ffebee,stroke:#c62828,color:#b71c1c
    style D fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

This means we only need two simple root-to-node DFS searches—no explicit LCA function and no parent-pointer hash map required.

#### 3.3.1 How to Recognize This Pattern in Unseen Problems
Look for tree problems asking for the **shortest path, distance, or step-by-step directions between two arbitrary nodes** where edges don't have parent pointers. Whenever you hear "path from node A to node B in a binary tree," remember that every path bounces off their LCA—and comparing the two `root -> node` paths lets you find that LCA by simply cancelling out their matching prefix.

#### 3.4 Cursor Semantics & Invariant Partition Architecture

| Path Segment | Example (`Root -> Start` vs `Root -> Dest`) | Meaning | Resulting Output |
| :--- | :--- | :--- | :--- |
| **Common Prefix (`L = 3`)** | `"LRL"` in both paths | Shared ancestor path from root to LCA | Discarded |
| **Remaining Start Suffix** | `"LR"` (length `5 - 3 = 2`) | Steps to climb up from `start` to LCA | `"UU"` |
| **Remaining Dest Suffix** | `"RL"` (from index `3`) | Steps to descend from LCA to `dest` | `"RL"` |
| **Combined Path** | — | Full shortest path `start -> LCA -> dest` | `"UURL"` |

#### 3.5 State Transition Triggers & Decision Gates
1. **Backtracking Path Search (`FindPath(node, target, pathBuilder)`):** Starting from `root`, if `node` is `null` we return `false`, and if `node.val == target` we return `true`. Otherwise, we append `'L'` and recurse left; if that misses, we pop `'L'` off the builder (`pathBuilder.Length--`), append `'R'`, and recurse right. If neither subtree contains `target`, we pop `'R'` and return `false`.
2. **Cancel the Shared Prefix:** Once we have both `startPath` and `destPath`, we walk an index `i` forward from `0` while `i` is within both strings and `startPath[i] == destPath[i]`. Where this loop stops is the exact LCA fork.
3. **Stitch the Final Directions:** Every character left in `startPath` from index `i` onward becomes a `'U'`, and we append the remaining slice of `destPath` from index `i` onward as-is.

#### 3.6 Concrete Step-by-Step State Trace
Tree: `5` with left `1 (left: 3)`, right `2 (left: 6, right: 4)`. `start = 3`, `dest = 6`.
- P_start = Root(5) -> Left(1) -> Left(3) => "LL".
- P_dest = Root(5) -> Right(2) -> Left(6) => "RL".

| Index i | P_start[i] | P_dest[i] | Match? | Common Prefix Length L |
| :---: | :---: | :---: | :---: | :---: |
| 0 | `'L'` | `'R'` | **Mismatch!** | 0 |

- Number of `'U'`s: |P_start| - L = 2 - 0 = 2 => "UU".
- Suffix of P_dest from index 0: `"RL"`.
- Final Path: `"UU" + "RL" = "UURL"`.

**Edge-Case Dry Runs:**
- **Start Is an Ancestor of Dest (`root = [2,1], start = 2, dest = 1`):** `startPath = ""` and `destPath = "L"`. The common prefix length is `0`, so we need `0 - 0 = 0` `'U'` moves and keep `"L"`, returning `"L"`.
- **Dest Is an Ancestor of Start (`root = [2,1], start = 1, dest = 2`):** `startPath = "L"` and `destPath = ""`. The common prefix length is `0`, so we emit `1 - 0 = 1` `'U'` move and `""` down moves, returning `"U"`.

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **DFS Backtracking with Reusable `StringBuilder`:** Allocates a single mutable builder per path, appending and popping characters with O(1) amortized cost. Total auxiliary space is bounded by tree height O(H).
- **Avoid string concatenation during DFS:** Passing immutable strings `path + "L"` creates O(H^2) garbage string allocations during deep recursion.

#### 4.2 Step-by-Step Natural Progression Flow
1. We run `FindPath` with a mutable `StringBuilder` (or list in Python) to record the `'L'`/`'R'` path from `root` to `startValue`.
2. We run `FindPath` a second time to record the `'L'`/`'R'` path from `root` to `destValue`.
3. We scan both paths from index `0` to count how many leading characters match, which tells us where their Lowest Common Ancestor sits.
4. Finally, we build the output by emitting one `'U'` for every remaining character in `startPath` followed by the unshared suffix of `destPath`.

#### 4.2.1 What to Say Out Loud (45-Minute Interview Talk Track)
> "Rather than converting the tree into an undirected graph with parent pointers and running BFS, I can use the fact that every node in a binary tree has a unique `'L'`/`'R'` path from the root. If I find the path to `startValue` and the path to `destValue`, any matching prefix at the start of both strings is the shared path down to their Lowest Common Ancestor. Once I strip that shared prefix, every remaining step in the start path becomes `'U'` to climb up to the LCA, and every remaining step in the destination path stays `'L'` or `'R'` to walk down. I'll use a single mutable `StringBuilder` with backtracking during DFS so we don't allocate `O(H^2)` intermediate strings."

#### 4.3 Alternative Approaches Analysis
- **Graph Transformation + BFS:** Convert binary tree into an undirected graph by adding parent pointers, then run standard BFS from `startValue` to `destValue`. Time: O(N), but memory is O(N) for graph edges, node lookups, and visited sets. Far more complex and high constant factor overhead.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Approach | Time Complexity | Aux Space | Output Space | GC Allocations | Tree Mutability |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **DFS Path + Prefix Cancellation** | O(N) | O(H) | O(H) | Minimal (2 builders) | Non-mutating |
| **Tree to Graph + BFS** | O(N) | O(N) (High) | O(H) | Heavy (nodes/lists) | Non-mutating |
| **Explicit LCA + Dual DFS** | O(N) | O(H) | O(H) | Moderate | Non-mutating |

---

### 5. Production C# & Python Implementations

#### C# (.NET 8/9)

```csharp
/*
 * ============================================================================
 * HEADER ANCHOR BLOCK: LeetCode #2096 - Step-By-Step Tree Directions
 * ============================================================================
 * Core Pattern      : Root-to-Node DFS Backtracking + LCA Prefix Cancellation
 * Time Complexity   : O(N) - Traverses tree nodes at most twice to locate paths
 * Space Complexity  : O(H) Auxiliary Space - Stack and path builders bounded by tree height
 * Selection Rule    : Shortest path between two nodes in a tree with directed edge labels.
 * Defensive Traps   : 1. Use StringBuilder with backtrack (Length--) to prevent O(H^2) string allocations.
 *                     2. Use string constructor new string('U', count) for optimal O(1) loop-free allocation.
 *                     3. Ensure common prefix loop stops at Math.Min(length1, length2).
 * ============================================================================
 */

using System;
using System.Text;

public class TreeNode
{
    public int val;
    public TreeNode left;
    public TreeNode right;
    public TreeNode(int val = 0, TreeNode left = null, TreeNode right = null)
    {
        this.val = val;
        this.left = left;
        this.right = right;
    }
}

public class Solution
{
    /// <summary>
    /// Generates the shortest direction string ('U', 'L', 'R') from startValue to destValue.
    /// </summary>
    public string GetDirections(TreeNode root, int startValue, int destValue)
    {
        // Guard Clauses
        if (root == null)
        {
            throw new ArgumentNullException(nameof(root));
        }

        if (startValue == destValue)
        {
            return string.Empty;
        }

        var startPath = new StringBuilder();
        var destPath = new StringBuilder();

        // Phase 1: Retrieve exact path decisions from root to each target
        FindPath(root, startValue, startPath);
        FindPath(root, destValue, destPath);

        // Phase 2: Identify Lowest Common Ancestor (LCA) via Longest Common Prefix
        int commonPrefixLength = 0;
        int minLength = Math.Min(startPath.Length, destPath.Length);

        while (commonPrefixLength < minLength && 
               startPath[commonPrefixLength] == destPath[commonPrefixLength])
        {
            commonPrefixLength++;
        }

        // Phase 3: Construct Output Path
        int upMovesCount = startPath.Length - commonPrefixLength;
        int downMovesCount = destPath.Length - commonPrefixLength;

        var result = new StringBuilder(upMovesCount + downMovesCount);

        // Invariant: All remaining steps from start to LCA are ascents ('U')
        result.Append('U', upMovesCount);

        // Invariant: All remaining steps from LCA to dest are descents
        for (int i = commonPrefixLength; i < destPath.Length; i++)
        {
            result.Append(destPath[i]);
        }

        return result.ToString();
    }

    /// <summary>
    /// Backtracking DFS that records the branch directions from current node to target.
    /// </summary>
    private static bool FindPath(TreeNode node, int target, StringBuilder path)
    {
        if (node == null)
        {
            return false;
        }

        if (node.val == target)
        {
            return true;
        }

        // Explore Left Branch
        path.Append('L');
        if (FindPath(node.left, target, path))
        {
            return true;
        }
        path.Length--; // Backtrack

        // Explore Right Branch
        path.Append('R');
        if (FindPath(node.right, target, path))
        {
            return true;
        }
        path.Length--; // Backtrack

        return false;
    }
}
```

#### Python (3.11+)

```python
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


class Solution:
    def getDirections(self, root: Optional[TreeNode], startValue: int, destValue: int) -> str:
        """
        Finds the shortest step-by-step directions ('U', 'L', 'R') from startValue to destValue.
        Time: O(N) | Space: O(H)
        """
        if root is None:
            raise ValueError("Root cannot be None.")
        if startValue == destValue:
            return ""

        def find_path(node: Optional[TreeNode], target: int, path: list[str]) -> bool:
            if node is None:
                return False
            if node.val == target:
                return True

            path.append("L")
            if find_path(node.left, target, path):
                return True
            path.pop()  # Backtrack

            path.append("R")
            if find_path(node.right, target, path):
                return True
            path.pop()  # Backtrack

            return False

        start_path: list[str] = []
        dest_path: list[str] = []
        find_path(root, startValue, start_path)
        find_path(root, destValue, dest_path)

        # Strip the shared root-to-LCA prefix
        prefix_len = 0
        limit = min(len(start_path), len(dest_path))
        while prefix_len < limit and start_path[prefix_len] == dest_path[prefix_len]:
            prefix_len += 1

        up_moves = "U" * (len(start_path) - prefix_len)
        down_moves = "".join(dest_path[prefix_len:])
        return up_moves + down_moves
```

---

### 6. Senior Pitfalls & Defensive Traps
1. **String Concatenation Garbage Heap Storm:** Writing `FindPath(node.left, target, path + "L")`. For a tree with depth 10^4, this generates 10^4 intermediate strings, easily triggering OutOfMemoryException or severe GC pauses. Always pass a single `StringBuilder` and backtrack using `path.Length--`.
2. **Reverse Traversal Mistake:** Forgetting that steps from `startValue` to `LCA` are strictly `'U'`, regardless of whether the original edge was `'L'` or `'R'`. Do NOT invert the characters (e.g., turning `'L'` into `'R'`); every upward step is universally `'U'`.
3. **Prefix Index Out of Bounds:** Forgetting to bound the common prefix loop with `Math.Min(startPath.Length, destPath.Length)`. If one node is a direct ancestor of the other, the loop will crash if not bounded.

---

## 138. Sum of Subarray Ranges (LeetCode #2104)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium (Optimal O(N) is 🔴 Hard level) |
| **Priority** | ⭐ Core (Amazon flagship monotonic stack / Uber) |
| **Pattern Tags** | `#monotonic-stack` `#contribution-technique` `#subarray-calculus` `#linear-sweep` |
| **LeetCode Link** | [Sum of Subarray Ranges](https://leetcode.com/problems/sum-of-subarray-ranges/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** You are given an integer array `nums`. The range of a subarray of `nums` is the difference between the largest and smallest element in the subarray. Return the sum of all subarray ranges of `nums`. A subarray is a contiguous non-empty sequence of elements within an array.
- **Assumptions & Contracts:**
  - Subarrays of length 1 have range nums[i] - nums[i] = 0.
  - Range is defined as max(nums[i ... j]) - min(nums[i ... j]).
- **Key Constraints:**
  - 1 <= nums.Length <= 1000 (LeetCode limits permit O(N^2), but Senior FAANG bar requires strictly O(N) time).
  - -10^9 <= nums[i] <= 10^9
- **Senior Edge Cases to Defend:**
  - **64-bit Integer Overflow:** With N = 1000 and nums[i] = 10^9, range sum can reach ~ 1000^2 x 10^9 = 10^15, overflowing signed 32-bit `int` (2 x 10^9). Return type and intermediate accumulators must strictly be `long`.
  - **Duplicate Values in Subarray:** E.g., `nums = [1, 3, 3, 1]`. Must use strict inequality on one side and non-strict inequality on the other side in the monotonic stack to prevent duplicate counting.
  - **All Elements Identical:** `nums = [2, 2, 2]` => every range is 0; total sum is 0.
  - **Single Element Array:** `nums = [5]` => 0.

---

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** By linearity of summation, the sum of ranges decomposes into:
  Sum Range = Sum(all subarrays) max(sub) - Sum(all subarrays) min(sub)
  Instead of evaluating each subarray, we evaluate the **contribution** of each element nums[i] as the maximum across all subarrays containing it, and subtract its contribution as the minimum across all subarrays containing it.
- **Sample 1:**
  - **Input:** `nums = [1, 2, 3]`
  - **Output:** `4`
  - **Explanation:** Subarrays:
    - `[1]`: range = 0
    - `[2]`: range = 0
    - `[3]`: range = 0
    - `[1,2]`: range = 2 - 1 = 1
    - `[2,3]`: range = 3 - 2 = 1
    - `[1,2,3]`: range = 3 - 1 = 2
    Total = 0 + 0 + 0 + 1 + 1 + 2 = 4.
- **Sample 2:**
  - **Input:** `nums = [1, 3, 3]`
  - **Output:** `4`

---

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine a marketplace where every possible group of people compares the tallest person and the shortest person. Calculating this by gathering every possible combination of people is chaos. Instead, ask each individual person: *"In how many distinct groups are you the undisputed tallest person?"* That person calculates their span of dominance to their left and right. Multiply their height by that count. Sum this for everyone to get the total max contribution. Do the same for the shortest person. The difference gives the exact total without ever creating a single group.

#### 3.2 The Naive Bottleneck & Redundant Computation
- **Brute Force (O(N^2)):**
  Fix start index i, iterate end index j from i to N-1, maintaining running `min` and `max`.
  - Operations: (N(N-1)) / (2). For N = 1000, ~ 5 x 10^5 operations.
  - While acceptable for N = 1000, if N = 10^5 (as in LeetCode #907), O(N^2) takes hours and triggers TLE. The senior standard demands the optimal O(N) Monotonic Stack approach.

#### 3.3 The Breakthrough Insight & Why It Works
Instead of looping over every subarray, we can split the total sum into two separate questions:
**Total Range Sum = (Sum of every subarray's maximum) - (Sum of every subarray's minimum).**

Now look at one element `nums[k]` and ask: *In how many subarrays is `nums[k]` the maximum?*
If we find the nearest element to the left that is strictly bigger than `nums[k]` (call its index `leftBound`) and the nearest element to the right that is bigger than or equal to `nums[k]` (call its index `rightBound`), then any subarray starting between `leftBound + 1` and `k` and ending between `k` and `rightBound - 1` has `nums[k]` as its maximum. Multiplying those two choices `(k - leftBound) * (rightBound - k)` gives the exact number of subarrays `nums[k]` dominates.
Using **strictly greater (`>`)** on the left and **greater or equal (`>=`)** on the right is the key tie-breaker: if a subarray contains duplicate maximums like `[3, 3]`, only one of them claims that subarray so nothing gets double-counted.

#### 3.3.1 How to Recognize This Pattern in Unseen Problems
Look for problems asking for the **sum of minimums, maximums, or ranges across all subarrays** (like Sum of Subarray Minimums or Largest Rectangle in Histogram). Whenever `O(N^2)` subarray enumeration is too slow and the answer only depends on each element's min/max role, think **Monotonic Stack + Element Contribution**: flip the loop from "for each subarray, find its min/max" to "for each element, count how many subarrays it owns."

#### 3.4 Cursor Semantics & Invariant Partition Architecture

| Boundary / Metric | Meaning | Formula |
| :--- | :--- | :--- |
| **Left Boundary (`PGE`)** | Nearest index to the left strictly greater than `nums[k]` (`-1` if none) | `L = k - PGE[k]` left endpoint choices |
| **Right Boundary (`NGEE`)** | Nearest index to the right greater than or equal to `nums[k]` (`N` if none) | `R = NGEE[k] - k` right endpoint choices |
| **Dominance Count** | Total subarrays where `nums[k]` is the chosen maximum | `L * R` |

#### 3.5 State Transition Triggers & Decision Gates
To compute the total sum of subarray maximums in `O(N)` time:
1. We maintain a stack of indices whose values are strictly decreasing from bottom to top.
2. We loop `i` from `0` through `N` (using `i == N` as a virtual flush step at the end). While the stack is non-empty and either `i == N` or `nums[i] >= nums[stack.Peek()]`, the element `mid = stack.Pop()` has just found its right boundary at `i`.
3. Its left boundary is the new stack top (or `-1` if the stack is empty), so `mid` is the maximum in `(long)(mid - leftBound) * (i - mid)` subarrays, and we add `nums[mid] * count` to `totalMax`. Then we push `i`.
4. We run the exact same pass with a monotonically increasing stack (popping when `nums[i] <= nums[stack.Peek()]`) to compute `totalMin`, and return `totalMax - totalMin`.

#### 3.6 Concrete Step-by-Step State Trace
Input: `nums = [1, 2, 3]`, N = 3. Computing Sum max:

| i | `nums[i]` | Stack Before | Action / Popped Elements | Contribution Calculation | Stack After |
| :---: | :---: | :--- | :--- | :--- | :--- |
| **0** | 1 | `[]` | None | None | `[0]` |
| **1** | 2 | `[0]` | nums[0] < 2 => Pop 0 | `mid=0`, L=(0-(-1))=1, R=(1-0)=1 => 1 x 1 * nums[0] = 1 | `[1]` |
| **2** | 3 | `[1]` | nums[1] < 3 => Pop 1 | `mid=1`, L=(1-(-1))=2, R=(2-1)=1 => 2 x 1 * nums[1] = 4 | `[2]` |
| **3** | infinity (Virtual) | `[2]` | Pop 2 | `mid=2`, L=(2-(-1))=3, R=(3-2)=1 => 3 x 1 * nums[2] = 9 | `[]` |

Total Max = 1 + 4 + 9 = 14.
Mirror for Min gives Total Min = 1 x 3 * 1 + 1 x 2 * 2 + 1 x 1 * 3 = 3 + 4 + 3 = 10.
Total Range Sum = 14 - 10 = 4.

**Edge-Case Dry Runs:**
- **Duplicate Maximums (`nums = [1, 3, 3]`):** At `i = 2` (`nums[2] = 3`), `nums[2] >= nums[1]` (`3 >= 3`), so index `1` pops with `leftBound = -1, rightBound = 2`, claiming `(1 - (-1)) * (2 - 1) = 2` subarrays (`[3]` and `[1, 3]`). At the flush `i = 3`, index `2` pops with `leftBound = -1, rightBound = 3`, claiming `3 * 1 = 3` subarrays (`[3]`, `[3, 3]`, `[1, 3, 3]`). Notice `[1, 3, 3]` and `[3, 3]` are counted **only once**, giving `totalMax = 1 + 6 + 9 = 16`, `totalMin = 12`, and `16 - 12 = 4`.
- **Single Element (`nums = [5]`):** The guard `nums.Length <= 1` returns `0` immediately because a length-1 subarray has range `5 - 5 = 0`.

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Optimal: Monotonic Stack (Single-Pass Contribution Method):**
  - Runs in strictly O(N) time and O(N) space.
  - Demonstrates mastery of contribution counting and monotonic boundary conditions.
- **Baseline: Quadratic Brute Force:**
  - O(N^2) time and O(1) space. Simple, but fails Senior expectations if scale increases to N = 10^5.

#### 4.2 Step-by-Step Natural Progression Flow
1. First, we check if `nums` has 0 or 1 elements and return `0` immediately, since single-element subarrays have zero range.
2. Next, we run a monotonic decreasing stack pass to sum up every element's contribution as a subarray maximum.
3. Then, we run a monotonic increasing stack pass to sum up every element's contribution as a subarray minimum.
4. Finally, we subtract `totalMin` from `totalMax` using 64-bit `long` arithmetic and return the difference.

#### 4.2.1 What to Say Out Loud (45-Minute Interview Talk Track)
> "The brute-force `O(N^2)` solution tracks running min and max for every `(i, j)` pair, which works for `N = 1000` but won't scale to `10^5`. To hit `O(N)`, I can split the problem into `(sum of all subarray maximums) - (sum of all subarray minimums)`. Instead of iterating over subarrays, I'll ask each element how many subarrays it's the maximum of using a monotonic stack to find its previous strictly greater element and next greater-or-equal element. That asymmetric `>` vs `>=` rule prevents double-counting duplicates like `[3, 3]`, and I'll cast the span product to `long` so intermediate multiplications never overflow 32-bit integers."

#### 4.3 Alternative Approaches Analysis
- **Segment Tree / Sparse Table:** Query range minimum and maximum for all (N(N+1)) / (2) pairs in O(1) per query after O(N log N) preprocessing. Total time remains O(N^2). Strictly inferior to Monotonic Stack.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Approach | Time Complexity | Aux Space | Output Space | 64-bit Overflow Safe | Scale N = 10^5 Ready |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Monotonic Stack (Optimal)** | O(N) | O(N) | O(1) | Yes (explicit `long`) | Yes (~ 20ms) |
| **Running Min/Max Scan** | O(N^2) | O(1) | O(1) | Yes | TLE (> 10s) |
| **Sparse Table RMQ** | O(N^2) | O(N log N) | O(1) | Yes | TLE |

---

### 5. Production C# & Python Implementations

#### C# (.NET 8/9)

```csharp
/*
 * ============================================================================
 * HEADER ANCHOR BLOCK: LeetCode #2104 - Sum of Subarray Ranges
 * ============================================================================
 * Core Pattern      : Monotonic Stack Element Contribution (Max Sum - Min Sum)
 * Time Complexity   : O(N) - Every element pushed and popped from stack at most once
 * Space Complexity  : O(N) Auxiliary Space - Stack stores indices
 * Selection Rule    : Sum of min/max over all contiguous subarrays in optimal linear time.
 * Defensive Traps   : 1. Intermediate products MUST be cast to (long) to prevent 32-bit overflow.
 *                     2. Use strict inequality on one side and non-strict on the other
 *                        to strictly prevent duplicate counting.
 *                     3. Use a virtual N-th iteration to flush remaining stack elements cleanly.
 * ============================================================================
 */

using System;
using System.Collections.Generic;

public class Solution
{
    /// <summary>
    /// Computes the sum of all subarray ranges in optimal O(N) time using Monotonic Stacks.
    /// </summary>
    public long SubArrayRanges(int[] nums)
    {
        // Guard Clause
        if (nums == null || nums.Length <= 1)
        {
            return 0;
        }

        return ComputeSubarrayContribution(nums, isMax: true) - 
               ComputeSubarrayContribution(nums, isMax: false);
    }

    /// <summary>
    /// Computes the total sum of subarray maximums (isMax=true) or minimums (isMax=false).
    /// </summary>
    private static long ComputeSubarrayContribution(int[] nums, bool isMax)
    {
        int n = nums.Length;
        long totalContribution = 0;
        var stack = new Stack<int>();

        // Iterate up to n inclusive to flush all remaining stack elements at index n
        for (int i = 0; i <= n; i++)
        {
            while (stack.Count > 0 && ShouldPop(stack.Peek(), i, nums, isMax))
            {
                int mid = stack.Pop();
                int leftBound = stack.Count == 0 ? -1 : stack.Peek();
                int rightBound = i;

                // Invariant: Combinatorial product of choices for left and right endpoints
                long count = (long)(mid - leftBound) * (rightBound - mid);
                totalContribution += (long)nums[mid] * count;
            }

            stack.Push(i);
        }

        return totalContribution;
    }

    /// <summary>
    /// Monotonic comparison predicate enforcing strict inequality on left, non-strict on right.
    /// </summary>
    private static bool ShouldPop(int stackTopIndex, int currentIndex, int[] nums, bool isMax)
    {
        if (currentIndex == nums.Length)
        {
            return true; // Virtual element forces flush of all remaining elements
        }

        if (isMax)
        {
            // For Max: Pop when current element is greater or equal
            return nums[currentIndex] >= nums[stackTopIndex];
        }
        else
        {
            // For Min: Pop when current element is smaller or equal
            return nums[currentIndex] <= nums[stackTopIndex];
        }
    }
}
```

#### Python (3.11+)

```python
class Solution:
    def subArrayRanges(self, nums: list[int]) -> int:
        """
        Computes the sum of all subarray ranges in O(N) time using monotonic stacks.
        Time: O(N) | Space: O(N)
        """
        if len(nums) <= 1:
            return 0

        def compute_contribution(is_max: bool) -> int:
            n = len(nums)
            total = 0
            stack: list[int] = []

            # Iterate to n inclusive using index n as a sentinel to flush the stack
            for i in range(n + 1):
                while stack and (
                    i == n
                    or (nums[i] >= nums[stack[-1]] if is_max else nums[i] <= nums[stack[-1]])
                ):
                    mid = stack.pop()
                    left_bound = stack[-1] if stack else -1
                    right_bound = i
                    count = (mid - left_bound) * (right_bound - mid)
                    total += nums[mid] * count

                stack.append(i)

            return total

        return compute_contribution(True) - compute_contribution(False)
```

---

### 6. Senior Pitfalls & Defensive Traps
1. **The 32-Bit Multiplication Overflow Trap:** Writing `count = (mid - leftBound) * (rightBound - mid)`. If both spans are 5 x 10^4, their product is 2.5 x 10^9, which overflows signed 32-bit `int` into negative numbers before being assigned to `long`. Always cast the first term to `(long)` explicitly: `(long)(mid - leftBound) * (rightBound - mid)`.
2. **Double-Counting Duplicate Elements:** Using strict inequality (`>`) or non-strict (`>=`) on *both* sides. If `nums = [3, 3]`, both `3`s will claim to be the maximum for the full subarray `[3, 3]`, counting its contribution twice. The invariant rule: **Strict inequality on one side, non-strict on the other.**
3. **Missing Remaining Stack Flush:** Forgetting that elements remaining on the stack after the array iteration ends still have valid spans extending all the way to index N. Processing up to i = N as a virtual sentinel guarantees complete evaluation.

---

## 139. Search Suggestions System (LeetCode #1268)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core (Amazon / Google flagship search autocomplete) |
| **Pattern Tags** | `#trie` `#binary-search` `#two-pointers` `#lexicographical-sort` |
| **LeetCode Link** | [Search Suggestions System](https://leetcode.com/problems/search-suggestions-system/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** You are given an array of strings `products` and a string `searchWord`. Design a system that suggests at most three product names from `products` after each character of `searchWord` is typed. Suggested products should have a common prefix with `searchWord`. If there are more than three products with a common prefix, return the three lexicographically minimums products. Return a list of lists of the suggested products after each character of `searchWord` is typed.
- **Assumptions & Contracts:**
  - Matches must share the exact case-sensitive prefix typed so far.
  - Exactly 3 suggestions must be returned, or fewer if fewer than 3 matches exist.
  - Suggestions must be sorted in ascending lexicographical order.
- **Key Constraints:**
  - 1 <= products.Length <= 1000
  - 1 <= products[i].Length <= 3000
  - 1 <= Sum products[i].Length <= 2 x 10^4
  - All strings in `products` are distinct.
  - `products[i]` and `searchWord` consist of lowercase English letters.
  - 1 <= searchWord.Length <= 1000
- **Senior Edge Cases to Defend:**
  - **No Matching Prefix:** As soon as a prefix has 0 matches, all subsequent longer prefixes typed will also have 0 matches; return empty lists.
  - **Fewer Than 3 Matches:** Prefix matches only 1 or 2 products; return exactly those available.
  - **SearchWord Longer Than Products:** `products = ["cat"]`, `searchWord = "caterpillar"`. Match exists for first 3 characters, then empty.

---

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Sort `products` lexicographically once. As each character of `searchWord` is typed, maintain a contracting window [left, right] using two pointers. Because products are sorted, all valid prefix matches form a contiguous subarray. The first min(3, right - left + 1) elements starting at left are guaranteed to be the lexicographically smallest.
- **Sample 1:**
  - **Input:** `products = ["mobile","mouse","moneypot","monitor","mousepad"], searchWord = "mouse"`
  - **Output:**
    ```json
    [
      ["mobile","moneypot","monitor"],
      ["mobile","moneypot","monitor"],
      ["mouse","mousepad"],
      ["mouse","mousepad"],
      ["mouse","mousepad"]
    ]
    ```
- **Sample 2:**
  - **Input:** `products = ["havana"], searchWord = "havana"`
  - **Output:** `[["havana"],["havana"],["havana"],["havana"],["havana"],["havana"]]`

---

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine flipping through a physical Oxford English Dictionary. The entire dictionary is sorted alphabetically. When you type `'m'`, you open the book to the `'m'` section, establishing a start page (left) and end page (right). When you type `'o'`, you narrow your view to words starting with `"mo"`. As you type more letters, the window [left, right] never expands; it strictly shrinks. To show the user the top 3 results, you simply read the first 3 words on page left.

#### 3.2 The Naive Bottleneck & Redundant Computation
Filtering all N products from scratch for every character prefix:
- For a query of length M, doing a full scan across N strings takes O(M * N * L) time.
- If N = 1000, M = 1000, this performs 10^6 string comparisons and repeated sorting operations.

#### 3.3 The Breakthrough Insight & Why It Works
Once `products` is sorted alphabetically, every product that shares a given prefix sits together in one unbroken block—if the first and last words in a range start with `"mou"`, every word between them must start with `"mou"` too.
As you type one more letter of `searchWord`, that valid `[left, right]` window can only stay the same size or shrink inward:
- We nudge `left` forward past any product that is too short or does not match the new letter at index `i`.
- We nudge `right` backward past any product that is too short or does not match at index `i`.
- Because the window stays sorted, the first 3 items starting at `left` (up to `right`) are automatically the 3 lexicographically smallest suggestions.

#### 3.3.1 How to Recognize This Pattern in Unseen Problems
Look for **autocomplete, dictionary prefix search, or top-K lexicographical matching** over a static list of strings. While a Trie is great for multi-query services, sorting the list once and contracting a `[left, right]` window with two pointers gives you `O(1)` extra space and much simpler code for a single search session.

#### 3.4 Cursor Semantics & Invariant Partition Architecture

| Partition Segment | Indices | State | Action |
| :--- | :--- | :--- | :--- |
| **Discarded Left** | `[0 ... left - 1]` | Does not match `searchWord[0..i]` | `left` advances monotonically rightward |
| **Active Window** | `[left ... right]` | All products share prefix `searchWord[0..i]` | Harvest `products[left .. min(left + 2, right)]` |
| **Discarded Right** | `[right + 1 ... N - 1]` | Does not match `searchWord[0..i]` | `right` retreats monotonically leftward |

#### 3.5 State Transition Triggers & Decision Gates
1. **Sort Alphabetically:** We sort `products` once upfront using standard ASCII ordinal comparison (`StringComparer.Ordinal` in C#, default `.sort()` in Python).
2. **Initialize the Window:** We set `left = 0` and `right = products.Length - 1` so the entire sorted catalog is initially in play.
3. **Contract per Typed Character:** For each index `i` and character `c = searchWord[i]`, we advance `left` while `left <= right` and `products[left]` is either too short (`Length <= i`) or mismatches `c` at position `i`. Then we retreat `right` under the same condition.
4. **Collect Up to 3 Matches:** We take `Math.Min(3, right - left + 1)` items starting from `left` (if `right >= left`, otherwise an empty list) and append them to our answer.

#### 3.6 Concrete Step-by-Step State Trace
Input: `products = ["mobile","moneypot","monitor","mouse","mousepad"]` (Sorted), `searchWord = "mouse"`.

| Char Typed (i) | Prefix | Valid Range [left, right] | Matching Products in Range | Suggestions Picked |
| :---: | :---: | :---: | :--- | :--- |
| **0** (`'m'`) | `"m"` | [0, 4] | All 5 words | `["mobile", "moneypot", "monitor"]` |
| **1** (`'o'`) | `"mo"` | [0, 4] | All 5 words | `["mobile", "moneypot", "monitor"]` |
| **2** (`'u'`) | `"mou"` | [3, 4] (`left` shifted past `mobile`, `moneypot`, `monitor`) | `["mouse", "mousepad"]` | `["mouse", "mousepad"]` |
| **3** (`'s'`) | `"mous"` | [3, 4] | `["mouse", "mousepad"]` | `["mouse", "mousepad"]` |
| **4** (`'e'`) | `"mouse"` | [3, 4] | `["mouse", "mousepad"]` | `["mouse", "mousepad"]` |

**Edge-Case Dry Runs:**
- **`searchWord` Longer Than All Products (`products = ["cat"], searchWord = "catch"`):** For indices `0, 1, 2` (`"c"`, `"ca"`, `"cat"`), `[left, right] = [0, 0]` returns `["cat"]`. At index `3` (`'c'`), `products[0].Length <= 3` triggers, so `left` advances to `1` (`left > right`). For indices `3` and `4`, `right - left + 1 <= 0`, so we safely emit `[]` without any out-of-bounds crash.
- **No Matching Prefix at All (`products = ["bag"], searchWord = "car"`):** On the first character `'c'`, `left` crosses `right`, so every prefix returns `[]`.

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1: Two Pointers on Sorted Array (Optimal Space & Minimal Code):**
  - Sorts in O(N log N * L).
  - Two-pointer shrinking runs in O(N + M) total character comparisons.
  - Auxiliary memory is strictly O(1) beyond the output list.
- **Approach 2: Trie with Top-3 Caching (Optimal Query Time):**
  - Construct a Trie where each node stores a list of up to 3 product names.
  - Query time is O(M) flat.
  - Better for streaming / real-time search backends serving millions of queries over static catalogs.

#### 4.2 Step-by-Step Natural Progression Flow
1. First, we sort the `products` array lexicographically using ordinal string comparison.
2. We initialize `left = 0` and `right = products.Length - 1` to represent the full range of candidate products.
3. For each typed character in `searchWord`, we shrink `left` rightward and `right` leftward until every product inside `[left, right]` shares the current prefix.
4. Finally, we copy at most 3 products starting from `left` into the output list for that keystroke.

#### 4.2.1 What to Say Out Loud (45-Minute Interview Talk Track)
> "A Trie with top-3 caching at every node is great if we're serving millions of queries against a static catalog, because each lookup is `O(M)`. However, for a single `searchWord` query, sorting `products` once and using two pointers is cleaner and uses `O(1)` auxiliary space. Once sorted, all products matching any prefix form a single contiguous range `[left, right]`, and as the user types more characters, that range only ever shrinks. At each character index `i`, I'll guard against short strings (`len <= i`), tighten `left` and `right`, and grab the first up to 3 items starting at `left`."

#### 4.3 Alternative Approaches Analysis
- **Binary Search Per Prefix:** For each prefix, run `BinarySearch` to find lower bound of prefix, then check next 3 items. Time O(M * L log N). Excellent, but Two Pointers achieves O(N) total amortized checks without re-searching from index 0.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Approach | Preprocessing Time | Query Time | Auxiliary Space | Output Space | Read/Write Flexibility |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Two Pointers (Approach 1)** | O(N log N * L) | O(N + M) | O(1) | O(M) (up to 3 strings per char) | Optimal for single user session |
| **Trie with Top-3 (Approach 2)** | O(N * L) | O(M) | O(N * L) | O(M) | Optimal for multi-query service |
| **Full Scan Filter** | 0 | O(M * N * L) | O(1) | O(M) | Poor |

---

### 5. Production C# & Python Implementations

#### C# (.NET 8/9)

```csharp
/*
 * ============================================================================
 * HEADER ANCHOR BLOCK: LeetCode #1268 - Search Suggestions System
 * ============================================================================
 * Core Pattern      : Lexicographical Sorting + Two-Pointer Contraction Window
 * Time Complexity   : O(N * log N * L + M) where N = products.Length, M = searchWord.Length
 * Space Complexity  : O(1) Auxiliary Space (excluding returned result list)
 * Selection Rule    : Autocomplete / prefix query returning top-K lexicographical items.
 * Defensive Traps   : 1. Defend against string index out-of-range: check products[left].Length > i.
 *                     2. Use StringComparer.Ordinal for standard ASCII lexicographical consistency.
 *                     3. Ensure left <= right before probing product characters.
 * ============================================================================
 */

using System;
using System.Collections.Generic;

public class Solution
{
    /// <summary>
    /// Returns top 3 lexicographical suggestions for each typed prefix of searchWord.
    /// </summary>
    public IList<IList<string>> SuggestedProducts(string[] products, string searchWord)
    {
        // Guard Clauses
        if (products == null || products.Length == 0 || string.IsNullOrEmpty(searchWord))
        {
            return new List<IList<string>>();
        }

        // Structural Invariant: Sort products lexicographically upfront
        Array.Sort(products, StringComparer.Ordinal);

        var result = new List<IList<string>>(capacity: searchWord.Length);
        int left = 0;
        int right = products.Length - 1;

        for (int i = 0; i < searchWord.Length; i++)
        {
            char targetChar = searchWord[i];

            // Invariant Contraction: Advance left boundary past invalid products
            while (left <= right && (products[left].Length <= i || products[left][i] != targetChar))
            {
                left++;
            }

            // Invariant Contraction: Decrement right boundary past invalid products
            while (left <= right && (products[right].Length <= i || products[right][i] != targetChar))
            {
                right--;
            }

            // Harvest up to 3 lexicographically smallest candidates starting from left cursor
            var currentSuggestions = new List<string>(capacity: 3);
            int availableMatches = Math.Min(3, right - left + 1);

            for (int k = 0; k < availableMatches; k++)
            {
                currentSuggestions.Add(products[left + k]);
            }

            result.Add(currentSuggestions);
        }

        return result;
    }
}
```

#### Python (3.11+)

```python
class Solution:
    def suggestedProducts(self, products: list[str], searchWord: str) -> list[list[str]]:
        """
        Returns up to 3 lexicographically smallest product suggestions after each typed character.
        Time: O(N log N * L + M) | Space: O(1) auxiliary
        """
        if not products or not searchWord:
            return []

        products.sort()
        result: list[list[str]] = []
        left, right = 0, len(products) - 1

        for i, ch in enumerate(searchWord):
            # Shrink left boundary past products that are too short or mismatch at index i
            while left <= right and (len(products[left]) <= i or products[left][i] != ch):
                left += 1

            # Shrink right boundary past products that are too short or mismatch at index i
            while left <= right and (len(products[right]) <= i or products[right][i] != ch):
                right -= 1

            # Take up to 3 smallest matching products from the left of the active window
            available = min(3, right - left + 1)
            result.append([products[left + k] for k in range(max(0, available))])

        return result
```

---

### 6. Senior Pitfalls & Defensive Traps
1. **The String Index Out Of Bounds Crash:** Probing `products[left][i]` without first validating `products[left].Length > i`. If a short product like `"cat"` is in the list and the user types `"catch"`, `products[left][4]` throws `IndexOutOfRangeException`. Always guard length before character indexing!
2. **Culture-Sensitive Sort Discrepancy:** Using default `Array.Sort(products)` without specifying `StringComparer.Ordinal`. In some locales (e.g., Turkish or Spanish), culture-sensitive sorting places accented or capitalized characters in unexpected orders that fail standard algorithmic constraints.
3. **Loop Overrun Beyond Right Cursor:** When adding suggestions, blindly taking 3 items (`left`, `left+1`, `left+2`) without verifying `left + k <= right`. This leaks non-matching products into the suggestions.

---

## 140. Analyze User Website Visit Pattern (LeetCode #1152)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core (Amazon #1 most frequent signature question) |
| **Pattern Tags** | `#hash-table` `#sorting` `#combinations` `#tuple-aggregation` `#tie-breaker` |
| **LeetCode Link** | [Analyze User Website Visit Pattern](https://leetcode.com/problems/analyze-user-website-visit-pattern/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** You are given two string arrays `username` and `website` and an integer array `timestamp`. All the given arrays are of the same length and the tuple `[username[i], timestamp[i], website[i]]` indicates that the user `username[i]` visited the website `website[i]` at time `timestamp[i]`.
  A **3-sequence** is a list of three websites (not necessarily distinct) visited by the same user in increasing order of time: `(w1, w2, w3)` where t_1 < t_2 < t_3.
  The **score** of a 3-sequence is the number of **distinct users** that visited that 3-sequence.
  Return the 3-sequence with the largest score. If there is more than one 3-sequence with the same maximum score, return the **lexicographically smallest** one.
- **Assumptions & Contracts:**
  - A user visiting the same 3-sequence multiple times contributes **only 1** to that 3-sequence's score.
  - Within a single user's 3-sequence, websites do NOT need to be distinct (e.g., `["home", "home", "home"]` is valid if that user visited "home" at three different timestamps).
- **Key Constraints:**
  - 3 <= username.Length <= 50
  - 1 <= username[i].Length, website[i].Length <= 10
  - 1 <= timestamp[i] <= 10^9
  - All tuples `[username[i], timestamp[i], website[i]]` are distinct.
  - At least one 3-sequence exists.
- **Senior Edge Cases to Defend:**
  - **Unsorted Timestamps in Input:** The input arrays are NOT sorted chronologically. They must be explicitly sorted by `timestamp` ascending.
  - **Duplicate 3-Sequences per Single User:** E.g., User A visits `[X, Y, Z, X, Y, Z]`. They can form `(X, Y, Z)` multiple ways, but must count **only once** toward `(X, Y, Z)`'s score.
  - **Lexicographical Tie-Breaking Across 3-Tuples:** When scores match, compare website 1; if equal, website 2; if equal, website 3.
  - **Users with Fewer Than 3 Visits:** Cannot form any 3-sequence; must be ignored.

---

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Group chronological visits by user, generate all unique 3-combinations for each user using a local `HashSet`, increment a global histogram of 3-sequence scores, and find the maximum score with lexicographical tie-breaking.
- **Sample 1:**
  - **Input:**
    ```text
    username = ["joe","joe","joe","james","james","james","james","mary","mary","mary"]
    timestamp = [1,2,3,4,5,6,7,8,9,10]
    website = ["home","about","career","home","cart","maps","home","home","about","career"]
    ```
  - **Output:** `["home","about","career"]`
  - **Explanation:**
    - Joe visited: `["home","about","career"]` => `(home, about, career)`
    - James visited: `["home","cart","maps","home"]` => `(home, cart, maps)`, `(home, cart, home)`, `(home, maps, home)`, `(cart, maps, home)`
    - Mary visited: `["home","about","career"]` => `(home, about, career)`
    - `(home, about, career)` was visited by Joe and Mary (Score = 2). All other patterns have Score = 1.
- **Sample 2:**
  - **Input:**
    ```text
    username = ["u1","u1","u1"], timestamp = [1,2,3], website = ["a","b","a"]
    ```
  - **Output:** `["a","b","a"]`

---

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Think of an analytics dashboard for an e-commerce platform tracking customer journeys. Each user leaves a chronological breadcrumb trail of page visits. You want to find the single 3-step navigation flow that the highest number of unique customers shared. If Alice browses `Cart -> Checkout -> Success` five times in a week, she is still just one customer who completed that journey. Thus, each user casts at most one vote for each distinct 3-page journey they took.

#### 3.2 The Naive Bottleneck & Redundant Computation
- Without sorting chronologically first, verifying t_1 < t_2 < t_3 requires checking all O(N^3) triples with manual timestamp comparisons.
- Without user-level deduplication sets, tracking scores requires a matrix of user-to-sequence maps.
- Because N <= 50, total combinations per user with K visits is C(K, 3) <= C(50, 3) = 19,600, easily executable in milliseconds.

#### 3.3 The Breakthrough Insight & Why It Works
Two simple steps make the counting clean and bug-free:
1. **Sort by timestamp first:** Once we bundle `(username, timestamp, website)` records and sort them chronologically, every user's visit list is automatically in time order. Any three indices `i < j < k` in a user's list are guaranteed to be a valid chronological 3-sequence.
2. **One vote per user per pattern:** For each user, we generate all 3-website combinations and drop them into a local `HashSet`. That way, even if a user visits the same 3 pages in order five different times, that pattern only gets **one** vote from this user in the global score table.

#### 3.3.1 How to Recognize This Pattern in Unseen Problems
Look for analytics or log-aggregation problems asking for the **most popular sequence or pattern across distinct users** where the input events arrive out of order. Whenever you see parallel arrays `(user, timestamp, action)` and a rule like "count distinct users who performed X," immediately think: **zip and sort by timestamp -> group by user -> deduplicate per user with a `Set` -> aggregate global counts**.

#### 3.4 Cursor Semantics & End-to-End Flow
1. **Step 1 — Zip & Sort:** Combine `(username[i], timestamp[i], website[i])` into records and sort ascending by `timestamp`.
2. **Step 2 — Group by User:** Append each website to that user's chronological visit list.
3. **Step 3 — Deduplicate Per User:** For each user with at least 3 visits, insert all `(W1, W2, W3)` index triples into a per-user `HashSet` so each user votes at most once per pattern.
4. **Step 4 — Aggregate Global Scores:** Increment a global frequency map for every unique pattern in each user's set.
5. **Step 5 — Pick Winner:** Select the pattern with the highest score, breaking ties by comparing `W1`, then `W2`, then `W3` lexicographically.

#### 3.5 State Transition Triggers & Decision Gates
1. **Combine and Sort Chronologically:** We pair each `(username[i], timestamp[i], website[i])` into a lightweight record and sort the array by `timestamp` ascending so out-of-order logs are linearized.
2. **Group Visits by User:** We walk the sorted records and append each `website` to `userToSites[user]`.
3. **Generate Unique User Votes:** For each user whose visit list has `>= 3` sites, we run three nested loops (`0 <= i < j < k < sites.Count`) and insert `(sites[i], sites[j], sites[k])` into a fresh `HashSet`. After the loops finish, we add `1` to `patternCounts` for each unique tuple in that user's set.
4. **Select Best Pattern with Tie-Breaking:** We scan `patternCounts` once to find the highest score; whenever two patterns tie on score, we compare `W1`, then `W2`, then `W3` with ordinal string comparison and keep the lexicographically smaller tuple.

#### 3.6 Concrete Step-by-Step State Trace
User "joe": `["home", "about", "career"]` => C(3, 3) = 1 combination: `("home", "about", "career")`.
User "mary": `["home", "about", "career"]` => C(3, 3) = 1 combination: `("home", "about", "career")`.

| User | Combinations Generated | Unique Set for User | Global Pattern Counts | Current Best Pattern |
| :--- | :--- | :--- | :--- | :--- |
| **joe** | `(home, about, career)` | `{(home, about, career)}` | `{(home, about, career): 1}` | `(home, about, career)` (Score: 1) |
| **mary** | `(home, about, career)` | `{(home, about, career)}` | `{(home, about, career): 2}` | `(home, about, career)` (Score: 2) |

**Edge-Case Dry Runs:**
- **Unsorted Timestamps & Repeat User Visits (`u1` visits `["b", "a", "b", "a"]` at times `[4, 1, 2, 3]`):** Sorting by timestamp reorders `u1`'s visits to `["a", "b", "a", "b"]`. The 3-combinations are `("a","b","a")`, `("a","b","b")`, `("a","a","b")`, and `("b","a","b")`—each appears once in `u1`'s `HashSet`.
- **Lexicographical Tie-Break (`("a", "bc", "d")` vs `("ab", "c", "d")` both with score 2):** Comparing element-by-element checks `"a"` vs `"ab"` first, so `("a", "bc", "d")` wins cleanly (whereas concatenating strings would falsely treat both as `"abcd"`).

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Zipped Tuple Sorting + Hash Table Counting:** Standard, clean, and robust for production.
- **ValueTuple `(string, string, string)`:** In .NET 8/9, `ValueTuple` implements structural equality and hash codes out of the box, making it the zero-boilerplate key for `Dictionary` and `HashSet`.

#### 4.2 Step-by-Step Natural Progression Flow
1. First, we zip `username`, `timestamp`, and `website` together and sort them by `timestamp` ascending.
2. Next, we group each user's websites into a per-user chronological list.
3. For every user with at least 3 visits, we collect all distinct 3-website tuples into a local `HashSet` and increment each pattern's global score by `1`.
4. Finally, we scan the global score map to pick the pattern with the maximum distinct-user count, breaking ties tuple-element by tuple-element.

#### 4.2.1 What to Say Out Loud (45-Minute Interview Talk Track)
> "There are three subtle traps in this problem that I'll handle right away. First, the input arrays aren't guaranteed to be sorted by timestamp, so I'll zip `(timestamp, username, website)` and sort chronologically first. Second, a single user visiting the same 3-sequence multiple times only counts as 1 vote, so I'll deduplicate each user's 3-combinations in a local `HashSet` before updating the global counter. Third, when breaking ties, I'll compare `(W1, W2, W3)` element-by-element as a tuple rather than concatenating strings with a delimiter. With `N <= 50`, generating combinations per user is fast and clean."

#### 4.3 Alternative Approaches Analysis
- **String Delimited Keys:** Storing `"site1#site2#site3"` as a string key. Inefficient because delimiter escaping is required (what if site contains `#`?), plus continuous string formatting allocations generate massive GC churn.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Approach | Time Complexity | Aux Space | Output Space | Type Safety | Delimiter Collision Risk |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **ValueTuple Grouping (Optimal)** | O(N log N + U * K^3) | O(N + U * K^3) | O(1) (3-element list) | Strong | None |
| **String Delimited Key Map** | O(N log N + U * K^3) | O(N + U * K^3 * L) | O(1) | Weak | High |

---

### 5. Production C# & Python Implementations

#### C# (.NET 8/9)

```csharp
/*
 * ============================================================================
 * HEADER ANCHOR BLOCK: LeetCode #1152 - Analyze User Website Visit Pattern
 * ============================================================================
 * Core Pattern      : Chronological Grouping + Combinatorial Tuple Counting
 * Time Complexity   : O(N log N + U * K^3) where N = total visits, U = users, K = visits/user
 * Space Complexity  : O(N + U * K^3) for storing user visit lists and 3-sequence counts
 * Selection Rule    : Identifying most common multi-hop user paths across distinct sessions.
 * Defensive Traps   : 1. Input arrays are NOT sorted by timestamp; sort explicitly.
 *                     2. Deduplicate patterns per user so one user cannot vote multiple times.
 *                     3. Implement strict lexicographical comparison for 3-tuples on tie score.
 * ============================================================================
 */

using System;
using System.Collections.Generic;

public class Solution
{
    private readonly record struct Visit(string User, int Timestamp, string Website);

    /// <summary>
    /// Finds the 3-website visit sequence with the highest distinct user score.
    /// </summary>
    public IList<string> MostVisitedPattern(string[] username, int[] timestamp, string[] website)
    {
        // Guard Clauses
        if (username == null || timestamp == null || website == null ||
            username.Length != timestamp.Length || username.Length != website.Length)
        {
            throw new ArgumentException("Input arrays must be non-null and of identical length.");
        }

        int n = username.Length;
        var visits = new Visit[n];

        for (int i = 0; i < n; i++)
        {
            visits[i] = new Visit(username[i], timestamp[i], website[i]);
        }

        // Phase 1: Chronological Ordering Invariant
        Array.Sort(visits, (a, b) => a.Timestamp.CompareTo(b.Timestamp));

        // Phase 2: Group Chronological Visits by User
        var userVisits = new Dictionary<string, List<string>>();
        foreach (var visit in visits)
        {
            if (!userVisits.TryGetValue(visit.User, out var siteList))
            {
                siteList = new List<string>();
                userVisits[visit.User] = siteList;
            }
            siteList.Add(visit.Website);
        }

        // Phase 3: Combinatorial Generation & User-Level Deduplication
        var patternFrequency = new Dictionary<(string, string, string), int>();

        foreach (var sites in userVisits.Values)
        {
            int siteCount = sites.Count;
            if (siteCount < 3)
            {
                continue; // Cannot form a 3-sequence
            }

            // Invariant: HashSet ensures each distinct 3-sequence receives at most 1 vote per user
            var uniqueUserPatterns = new HashSet<(string W1, string W2, string W3)>();

            for (int i = 0; i < siteCount - 2; i++)
            {
                for (int j = i + 1; j < siteCount - 1; j++)
                {
                    for (int k = j + 1; k < siteCount; k++)
                    {
                        uniqueUserPatterns.Add((sites[i], sites[j], sites[k]));
                    }
                }
            }

            // Ingest distinct votes into global ledger
            foreach (var pattern in uniqueUserPatterns)
            {
                patternFrequency[pattern] = patternFrequency.GetValueOrDefault(pattern) + 1;
            }
        }

        // Phase 4: Identify Max Score with Lexicographical Tie-Breaking
        int maxScore = 0;
        (string W1, string W2, string W3) bestPattern = default;

        foreach (var (pattern, score) in patternFrequency)
        {
            if (score > maxScore)
            {
                maxScore = score;
                bestPattern = pattern;
            }
            else if (score == maxScore)
            {
                // Tie-breaker: Choose lexicographically smaller pattern
                if (ComparePatterns(pattern, bestPattern) < 0)
                {
                    bestPattern = pattern;
                }
            }
        }

        return new List<string> { bestPattern.W1, bestPattern.W2, bestPattern.W3 };
    }

    /// <summary>
    /// Lexicographical comparison for 3-tuples of strings.
    /// </summary>
    private static int ComparePatterns(
        (string W1, string W2, string W3) a, 
        (string W1, string W2, string W3) b)
    {
        int c1 = string.CompareOrdinal(a.W1, b.W1);
        if (c1 != 0) return c1;

        int c2 = string.CompareOrdinal(a.W2, b.W2);
        if (c2 != 0) return c2;

        return string.CompareOrdinal(a.W3, b.W3);
    }
}
```

#### Python (3.11+)

```python
from collections import Counter, defaultdict
from itertools import combinations


class Solution:
    def mostVisitedPattern(
        self, username: list[str], timestamp: list[int], website: list[str]
    ) -> list[str]:
        """
        Finds the 3-website visit sequence with the highest distinct-user score.
        Time: O(N log N + U * K^3) | Space: O(N + U * K^3)
        """
        # Phase 1: Sort visits chronologically, then group websites per user
        user_visits: dict[str, list[str]] = defaultdict(list)
        for _, user, site in sorted(zip(timestamp, username, website)):
            user_visits[user].append(site)

        # Phase 2: Count each distinct 3-sequence at most once per user
        pattern_scores: Counter[tuple[str, str, str]] = Counter()
        for sites in user_visits.values():
            if len(sites) >= 3:
                for pattern in set(combinations(sites, 3)):
                    pattern_scores[pattern] += 1

        # Phase 3: Maximize score, breaking ties by lexicographically smallest tuple
        best_pattern = min(pattern_scores, key=lambda p: (-pattern_scores[p], p))
        return list(best_pattern)
```

---

### 6. Senior Pitfalls & Defensive Traps
1. **Assuming Input is Sorted by Timestamp:** The most common failure mode in interviews. The problem description lists timestamps, but does NOT guarantee input array order. Always zip and sort by `timestamp`.
2. **The "Duplicate User Vote" Bug:** Incrementing the global count directly inside the 3 nested loops without a per-user `HashSet`. If User A visits `[X, Y, Z, X, Y, Z]`, without the set, User A alone inflates `(X, Y, Z)`'s score to 2, causing incorrect leaderboard rankings.
3. **Improper Lexicographical Tie-Break:** Comparing concatenated strings `a.W1 + a.W2 + a.W3` vs `b.W1 + b.W2 + b.W3`. Catastrophic boundary flaw: `("a", "bc", "d")` concatenates to `"abcd"`, which equals `("ab", "c", "d")`. You must compare element-by-element (`W1` vs `W1`, then `W2` vs `W2`, then `W3` vs `W3`).

---

## 141. Copy List with Random Pointer (LeetCode #138)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core (Amazon / Google / Uber linked list signature) |
| **Pattern Tags** | `#linked-list` `#hash-table` `#interweaving-nodes` `#pointer-manipulation` |
| **LeetCode Link** | [Copy List with Random Pointer](https://leetcode.com/problems/copy-list-with-random-pointer/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** A linked list of length n is given such that each node contains an additional random pointer, which could point to any node in the list, or `null`. Construct a **deep copy** of the list. The deep copy should consist of exactly n brand new nodes, where each new node has its value set to the value of its corresponding original node. Both the `next` and `random` pointer of the new nodes should point to new nodes in the copied list such that the pointers in the original list and copied list represent the same list state. None of the pointers in the new list should point to nodes in the original list. Return the head of the copied linked list.
- **Assumptions & Contracts:**
  - Original list must remain completely intact and unmodified upon return.
  - The `random` pointer may point to any node in the list, to itself (cycle), or to `null`.
  - Deep copy requirement: No node in the cloned list may reference any node in the original list.
- **Key Constraints:**
  - 0 <= n <= 1000
  - -10^4 <= Node.val <= 10^4
  - `Node.random` is `null` or is pointing to some node in the linked list.
- **Senior Edge Cases to Defend:**
  - **`head == null`:** Empty list => return `null`.
  - **Self-Referential Random Pointers:** A node whose random pointer points to itself (`curr.random == curr`).
  - **All Random Pointers Null:** Valid list with zero random references.
  - **Two Nodes Pointing to the Same Random Target:** Cloned references must converge on the same cloned target, not instantiate duplicate copies.

---

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Clone a graph/list structure with arbitrary cross-edges.
  - Approach 1 (Hash Map): Map original nodes to cloned nodes O(N) space.
  - Approach 2 (Interweaving): Weave clone nodes directly between original nodes (A -> A' -> B -> B'), assign random pointers via `curr.next.random = curr.random.next`, and decouple the lists in O(1) auxiliary space.
- **Sample 1:**
  - **Input:** `head = [[7,null],[13,0],[11,4],[10,2],[1,0]]`
  - **Output:** `[[7,null],[13,0],[11,4],[10,2],[1,0]]`
- **Sample 2:**
  - **Input:** `head = [[1,1],[2,1]]`
  - **Output:** `[[1,1],[2,1]]`

---

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine a paper document where various paragraphs have sticky arrows pointing to other paragraphs. You want to make an identical replica on a fresh sheet of paper.
- *The Hash Map Method:* You copy each paragraph onto a new sheet, and write down an index translation table in your ledger: *"Old Paragraph 3 corresponds to New Paragraph 3"*.
- *The Interweaving Method (O(1) Space):* Instead of a ledger, you staple the replica paragraph immediately below each original paragraph on the same page. When you see an arrow from Original Paragraph 1 to Original Paragraph 4, you instantly know where the replica arrow goes: it points to the paragraph stapled immediately behind Original Paragraph 4 (`curr.random.next`). Once all arrows are wired, you unstaple the replica pages to form the new document.

#### 3.2 The Naive Bottleneck & Redundant Computation
- A naive clone that traverses `random` pointers recursively without a visited registry will cycle infinitely on cyclic pointer graphs.
- While the O(N) hash table solution is standard, in memory-constrained systems (e.g., embedded firmware, Linux kernel memory managers), allocating an O(N) hash table with node reference hashes and GC overhead is unacceptable. The interweaving algorithm achieves O(1) extra space.

#### 3.3 The Breakthrough Insight & Why It Works
If we weave each cloned node `u'` directly into the original list right after its original node `u` (turning `A -> B -> C` into `A -> A' -> B -> B' -> C -> C'`), then every original node `u` knows exactly where its clone lives: it is always `u.next`.

That physical placement gives us `O(1)` random-pointer wiring with zero extra memory:
- For any original node `u`, if `u.random` points to some original node `r`, then `r`'s clone is sitting right at `r.next`.
- So we simply set `u.next.random = u.random.next`!

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    A["📦 A"] --> Ap["🆕 A'"]
    Ap --> B["📦 B"]
    B --> Bp["🆕 B'"]
    A -. "random" .-> B
    Ap -. "A'.random = A.random.next" .-> Bp

    style A fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style B fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Ap fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Bp fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

Once all `random` pointers are wired, a third pass unzips the interleaved chain back into the untouched original list and the brand-new cloned list.

#### 3.3.1 How to Recognize This Pattern in Unseen Problems
Look for **deep-copying linked structures with arbitrary cross-pointers** (like `next` + `random`) when the interviewer asks: *"Can you do this in `O(1)` extra space without a HashMap?"* Whenever you need a 1-to-1 mapping from original nodes to cloned nodes and can temporarily modify `.next`, interleaving `u -> u'` lets `.next` act as your free lookup table.

#### 3.4 Cursor Semantics & Invariant Partition Architecture

| Pass | List Topology | Pointer Invariant |
| :--- | :--- | :--- |
| **Pass 1: Interweave** | `A -> A' -> B -> B' -> C -> C'` | Clone `u'` sits immediately after original `u` (`u.next == u'`) |
| **Pass 2: Wire Random** | `A'.random = A.random.next` | Every `u.random.next` resolves to the cloned target in `O(1)` |
| **Pass 3: Decouple** | Original: `A -> B -> C`, Clone: `A' -> B' -> C'` | Original list is fully restored; cloned list is extracted |

#### 3.5 State Transition Triggers & Decision Gates
1. **Empty-List Guard:** If `head == null`, there is nothing to clone, so we return `null` immediately.
2. **Pass 1 (Interweave Clones):** Starting at `curr = head`, we create a `copy` node for each original node, splice `copy` right after `curr` (`copy.next = curr.next; curr.next = copy`), and advance `curr` to `copy.next`.
3. **Pass 2 (Wire Random Pointers):** Resetting `curr = head`, for each original node where `curr.random != null`, we point its clone's random reference to the clone of the target (`curr.next.random = curr.random.next`), then step two hops (`curr = curr.next.next`).
4. **Pass 3 (Unzip Both Lists):** We save `copyHead = head.next`, then walk `curr` and `copyCurr` together in lockstep: `curr.next = curr.next.next` restores the original list while `copyCurr.next = copyCurr.next != null ? copyCurr.next.next : null` links the cloned list. Finally, we return `copyHead`.

#### 3.6 Concrete Step-by-Step State Trace
Input: `A(1, random: B) -> B(2, random: B) -> null`

| Phase | Active Pointers | State of List Structure | Action Taken |
| :--- | :--- | :--- | :--- |
| **Pass 1** | `curr = A` | `A -> A' -> B -> null` | Interweave `A'` after `A` |
| | `curr = B` | `A -> A' -> B -> B' -> null` | Interweave `B'` after `B` |
| **Pass 2** | `curr = A` | `A.random = B` => A'.random = B.next = B' | Wire A'.random -> B' |
| | `curr = B` | `B.random = B` => B'.random = B.next = B' | Wire B'.random -> B' (Self-loop) |
| **Pass 3** | Unweaving | Original: `A -> B -> null`<br>Clone: `A' -> B' -> null` | Restores original pointers and detaches clone |

**Edge-Case Dry Runs:**
- **Empty List (`head = null`):** The upfront guard returns `null` before any pointer dereference occurs.
- **Self-Referential Random Pointer (`A(1, random: A) -> null`):** Pass 1 creates `A -> A' -> null`. Pass 2 sees `A.random == A`, so it sets `A'.random = A.random.next = A'`, giving `A'` its own self-loop without touching `A`. Pass 3 restores `A -> null` and returns `A' -> null`.

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1: In-Place Interweaving (O(1) Aux Space - Senior Bar):**
  - Preferred in senior / lead interviews because it proves deep pointer manipulation skills without relying on associative data structures.
- **Approach 2: Hash Map (O(N) Aux Space):**
  - Practical, clean, easier to debug, but consumes O(N) heap memory for dictionary buckets.

#### 4.2 Step-by-Step Natural Progression Flow
1. First, we splice a newly allocated clone right after each original node so `original.next` always points to its clone.
2. Next, we walk the interleaved list and wire every clone's `random` pointer using `curr.next.random = curr.random.next` whenever `curr.random` is non-null.
3. Finally, we unzip the interleaved chain into two separate lists—restoring every original `next` pointer—and return the cloned head.

#### 4.2.1 What to Say Out Loud (45-Minute Interview Talk Track)
> "The standard `O(N)` space approach uses a hash map from each original node to its clone, which is clean and easy to reason about. To hit the optimal `O(1)` auxiliary space bar, I can use the original list's own `.next` pointers as the mapping instead. In Pass 1, I'll interleave each clone `u'` right after `u` (`A -> A' -> B -> B'`). In Pass 2, any non-null `u.random` lets me wire `u'.random = u.random.next` in `O(1)` time. In Pass 3, I'll unzip the two lists so the caller's original list is completely restored and return the cloned head."

#### 4.3 Alternative Approaches Analysis
- **Recursive DFS with Visited Map:** Treats linked list as a general directed graph. Works, but uses O(N) stack frames and O(N) hash table storage.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Approach | Time Complexity | Aux Space | Output Space | Mutates Original Temporarily | GC Allocation Pressure |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **In-Place Interweaving** | O(N) | O(1) | O(N) (cloned nodes) | Yes (Restored at exit) | Zero (only clone nodes) |
| **Hash Map Iterative** | O(N) | O(N) | O(N) | No | Moderate (hash table) |
| **Recursive Graph DFS** | O(N) | O(N) | O(N) | No | High (stack + table) |

---

### 5. Production C# & Python Implementations

#### C# (.NET 8/9)

```csharp
/*
 * ============================================================================
 * HEADER ANCHOR BLOCK: LeetCode #138 - Copy List with Random Pointer
 * ============================================================================
 * Core Pattern      : Three-Pass In-Place Interweaving (O(1) Auxiliary Space)
 * Time Complexity   : O(N) - Three linear sweeps over the N-element list
 * Space Complexity  : O(1) Auxiliary Memory (Output clone nodes excluded)
 * Selection Rule    : Deep copy of graph-like pointer list under zero extra memory budget.
 * Defensive Traps   : 1. Always restore original list's next pointers back to their initial state.
 *                     2. Check curr.random != null before accessing curr.random.next.
 *                     3. Guard against null head immediately.
 * ============================================================================
 */

using System;

// Definition for a Node provided by LeetCode
public class Node
{
    public int val;
    public Node next;
    public Node random;

    public Node(int _val)
    {
        val = _val;
        next = null;
        random = null;
    }
}

public class Solution
{
    /// <summary>
    /// Creates a deep copy of a linked list with random pointers in O(N) time and O(1) extra space.
    /// </summary>
    public Node CopyRandomList(Node head)
    {
        // Guard Clause: Empty list yields null
        if (head == null)
        {
            return null;
        }

        // ====================================================================
        // PASS 1: Interweave cloned nodes directly next to their original node
        // Invariant: Original node at 'curr' has its clone located at 'curr.next'
        // ====================================================================
        Node curr = head;
        while (curr != null)
        {
            Node nextOriginal = curr.next;
            Node clone = new Node(curr.val)
            {
                next = nextOriginal
            };
            curr.next = clone;
            curr = nextOriginal;
        }

        // ====================================================================
        // PASS 2: Assign random pointers to the cloned nodes
        // Invariant: clone.random = original.random.next
        // ====================================================================
        curr = head;
        while (curr != null)
        {
            if (curr.random != null)
            {
                // Invariant: curr.random is an original node; curr.random.next is its clone
                curr.next.random = curr.random.next;
            }

            // Move to the next original node
            curr = curr.next.next;
        }

        // ====================================================================
        // PASS 3: Decouple the interwoven lists (Restore Original & Extract Clone)
        // Invariant: Restore original.next and wire clone.next
        // ====================================================================
        curr = head;
        Node cloneHead = head.next;
        Node cloneCurr = cloneHead;

        while (curr != null)
        {
            // Restore original list pointer
            curr.next = curr.next.next;

            // Wire clone list pointer
            if (cloneCurr.next != null)
            {
                cloneCurr.next = cloneCurr.next.next;
            }

            // Advance cursors
            curr = curr.next;
            cloneCurr = cloneCurr.next;
        }

        return cloneHead;
    }
}

/// <summary>
/// Alternative Approach: One-Pass Dictionary Mapping.
/// Space Complexity: O(N) Auxiliary Space.
/// </summary>
public class SolutionHashMap
{
    public Node CopyRandomList(Node head)
    {
        if (head == null) return null;

        var map = new System.Collections.Generic.Dictionary<Node, Node>();
        Node curr = head;

        // Pass 1: Instantiate all cloned nodes
        while (curr != null)
        {
            map[curr] = new Node(curr.val);
            curr = curr.next;
        }

        // Pass 2: Connect next and random pointers using map lookup
        curr = head;
        while (curr != null)
        {
            if (curr.next != null)
            {
                map[curr].next = map[curr.next];
            }
            if (curr.random != null)
            {
                map[curr].random = map[curr.random];
            }
            curr = curr.next;
        }

        return map[head];
    }
}
```

#### Python (3.11+)

```python
from typing import Optional


class Node:
    def __init__(
        self,
        x: int,
        next: Optional["Node"] = None,
        random: Optional["Node"] = None,
    ) -> None:
        self.val = int(x)
        self.next = next
        self.random = random


class Solution:
    def copyRandomList(self, head: Optional[Node]) -> Optional[Node]:
        """
        Deep-copies a linked list with random pointers using O(1) auxiliary space.
        Time: O(N) | Space: O(1) auxiliary
        """
        if head is None:
            return None

        # Pass 1: Interweave each cloned node immediately after its original node
        curr = head
        while curr is not None:
            clone = Node(curr.val, next=curr.next)
            curr.next = clone
            curr = clone.next

        # Pass 2: Wire random pointers on the cloned nodes via curr.random.next
        curr = head
        while curr is not None:
            if curr.random is not None and curr.next is not None:
                curr.next.random = curr.random.next
            curr = curr.next.next if curr.next is not None else None

        # Pass 3: Decouple interwoven lists to restore original and extract clone
        curr = head
        clone_head = head.next
        clone_curr = clone_head

        while curr is not None and clone_curr is not None:
            curr.next = curr.next.next if curr.next is not None else None
            clone_curr.next = clone_curr.next.next if clone_curr.next is not None else None
            curr = curr.next
            clone_curr = clone_curr.next

        return clone_head
```

---

### 6. Senior Pitfalls & Defensive Traps
1. **Failing to Restore the Original List:** In Pass 3, extracting the cloned list without properly resetting `curr.next = curr.next.next` leaves the caller's input data structure corrupted. In enterprise code, mutating caller inputs without restoration is an unacceptable side-effect.
2. **Null Reference on `curr.random.next`:** Writing `curr.next.random = curr.random.next` without first verifying `if (curr.random != null)`. If `curr.random` is null, this throws an immediate `NullReferenceException`.
3. **Decoupling Loop Pointer Desynchronization:** Trying to advance `cloneCurr` after `curr` has already advanced past its end, causing off-by-one pointer skips. Always update `curr.next`, update `cloneCurr.next`, and then advance both cursors to their newly assigned next references.
