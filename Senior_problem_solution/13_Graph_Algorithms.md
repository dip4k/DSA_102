# Phase 13: Graph Algorithms

> **Focus:** Single-Source Shortest Paths (Dijkstra's Algorithm), Dynamic Connectivity & Undirected Cycle Detection (Disjoint Set Union), Step-Constrained Shortest Paths (Bellman-Ford vs Layered BFS), Minimum Spanning Trees (Dense Prim's vs Sparse Kruskal's), and Bridge Detection (Tarjan's Low-Link DFS).  
> **Source Curriculum:** [`Senior_dsa_question_list.md`](../Senior_dsa_question_list.md) — Phase 13 (Problems #70–#74)

---

## 70. Network Delay Time (LeetCode #743)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#graph` `#dijkstras-algorithm` `#min-heap` `#shortest-path` `#sssp` |
| **LeetCode Link** | [Network Delay Time](https://leetcode.com/problems/network-delay-time/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** You are given a network of n nodes labeled from 1 to n. You are given `times`, a list of travel times as directed edges times[i] = [u_i, v_i, w_i], where u_i is the source node, v_i is the target node, and w_i is the signal travel time. A signal is sent from node k. Return the minimum time it takes for all n nodes to receive the signal. If it is impossible for all nodes to receive the signal, return `-1`.
- **Key Constraints:**
  - 1 <= k <= n <= 100.
  - 1 <= times.Length <= 6000.
  - times[i] = [u_i, v_i, w_i] where 1 <= u_i, v_i <= n and u_i != v_i.
  - 0 <= w_i <= 100.
  - All pairs (u_i, v_i) are unique (directed edges).
- **Senior Edge Cases to Defend:**
  - Graph is disconnected: Certain nodes remain at distance infinity => must detect and return `-1`.
  - Signal originates at k where k has no outgoing edges: If n > 1, returns `-1`; if n == 1, returns `0`.
  - Zero-weight edges: Non-negative weights w_i >= 0 guarantee Dijkstra's invariant holds; no negative cycle handling is required.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Single-Source Shortest Path (SSSP) on a directed graph with non-negative edge weights. All signals propagate concurrently; hence, the total time until all nodes receive the signal equals the maximum of the shortest path distances from source k across all nodes:
  Delay = max_1 <= i <= n dist[i]
- **Sample 1:**
  - **Input:** `times = [[2,1,1],[2,3,1],[3,4,1]], n = 4, k = 2`
  - **Output:** `2` (Signal reaches node 1 at t=1, node 3 at t=1, node 4 at t=2).

---

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine dropping a pebble into a calm pond at node k. A circular ripple of water expands outward at a constant velocity. Every node in the network is a floating buoy connected by underwater channels of specified lengths. The wavefront expands continuously in all directions. The first buoy struck by the expanding wave is the one closest to k. When the wave hits buoy u, that buoy immediately generates its own secondary ripples along all channels extending out of u. Because all channel lengths are non-negative, once a wavefront reaches buoy u, no later ripple can ever overtake the front to reach u sooner. Therefore, the arrival time at u is permanently finalized the moment it is reached by the earliest wavefront.

#### 3.2 The Naive Bottleneck & Redundant Computation
A naive algorithm might explore all simple paths from `k` to every node using unguided DFS, which can explode into factorial time `O(V!)`. Even standard unweighted BFS fails here because edge weights vary (`w_i` in `[0, 100]`): a path with more hops can have a lower total latency than a single high-latency edge. Bellman-Ford could be applied in `O(V * E)` time (`100 * 6000 = 600,000` operations), but Dijkstra's greedy min-heap approach finalizes each vertex in order of increasing arrival time, visiting each edge at most once in `O((V + E) log V)` time.

#### 3.3 The Breakthrough Insight & Pattern Recognition
- **Dijkstra's Greedy Choice Property:** Imagine dividing the graph into two groups: **finalized nodes** (whose earliest arrival time is permanently locked in) and **unfinalized nodes** (still waiting in the frontier). At each step, we pick the unfinalized node `u` with the smallest tentative distance `dist[u]`. Because every edge weight is non-negative (`w >= 0`), any alternative path to `u` would have to pass through some other unfinalized node `x` whose tentative distance is already at least `dist[u]`, and then add zero or more non-negative edge weights. Therefore, no future path can ever beat `dist[u]`, and `u` can be safely locked in.
- **Edge Relaxation Invariant:** For each outgoing edge `(u, v, w)`, if `dist[u] + w < dist[v]`, we found a faster route to `v`. We update `dist[v] = dist[u] + w` and push `(v, dist[v])` into the min-heap.
- **Stale Entry Invariant:** Standard priority queues do not support an efficient `UpdatePriority` operation, so older, slower distance entries remain in the heap. Whenever we pop `(u, d)` and see `d > dist[u]`, we know `u` was already finalized by an earlier, shorter path, so we discard the stale entry in `O(1)`.
- **Pattern Recognition (How to Spot This in Unseen Problems):** Reach for Dijkstra's Algorithm whenever a problem asks for the **minimum time, cost, or distance from a single source** to one or all targets, and **all edge weights are non-negative** (`w >= 0`). Watch out for disguised graphs where states are nodes (like grid cells with varying terrain costs) and transitions are weighted edges.

#### 3.4 Cursor Semantics & Invariant Partition Architecture

```mermaid
flowchart LR
    PQ["⚡ Min-Heap PQ<br/>(node u, d)"] --> Gate{"🔍 d &gt; dist["u"]?"}
    Gate -->|"Yes (Stale)"| Skip["⏭️ Discard & Continue"]
    Gate -->|"No (Finalized)"| Relax["🔄 Relax Neighbors (u -&gt; v, w)"]
    Relax -->|"d + w &lt; dist["v"]"| Update["✅ Update dist["v"] & Enqueue"]
    Relax -->|"Otherwise"| Ignore["➖ Keep Existing dist["v"]"]

    style PQ fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Gate fill:#fff8e1,stroke:#f57f17,color:#4e342e
    style Skip fill:#eceff1,stroke:#546e7a,color:#263238
    style Relax fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Update fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Ignore fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
```

- **Finalized Nodes:** `dist[u]` is guaranteed minimal and permanent; the node is never relaxed again.
- **Active Frontier (Min-Heap):** Holds candidate `(node, tentative_dist)` pairs; the smallest tentative distance is always extracted next.
- **Unexplored Nodes (`dist == inf`):** Not yet reached by any expanding wavefront.

#### 3.5 State Transition Triggers & Decision Gates
Before the loop begins, we initialize `dist[k] = 0`, set every other node's distance to infinity, and enqueue `(k, 0)` into the min-heap. In each iteration, we pop the closest candidate `(u, currentDist)` from the heap. First, we apply the **Stale Entry Gate**: if `currentDist > dist[u]`, this entry was superseded by a shorter path earlier, so we immediately skip it. Otherwise, `u` is finalized, and we apply the **Relaxation Gate** to every outgoing edge `(u, v, w)`: if `currentDist + w < dist[v]`, we update `dist[v] = currentDist + w` and push `(v, dist[v])` onto the heap.

#### 3.6 Concrete Step-by-Step State Trace & Edge-Case Dry Runs

**Sample 1 Trace:** `times = [[2,1,1],[2,3,1],[3,4,1]], n = 4, k = 2`

| Step | Popped `(u, d)` | Gate Check | Neighbors Relaxed | `dist[1..4]` | Min-Heap After Step |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Init** | — | — | — | `[inf, 0, inf, inf]` | `[(2, 0)]` |
| **1** | `(2, 0)` | `0 <= dist[2]` (Finalize `2`) | `2->1 (1<inf)`, `2->3 (1<inf)` | `[1, 0, 1, inf]` | `[(1, 1), (3, 1)]` |
| **2** | `(1, 1)` | `1 <= dist[1]` (Finalize `1`) | None | `[1, 0, 1, inf]` | `[(3, 1)]` |
| **3** | `(3, 1)` | `1 <= dist[3]` (Finalize `3`) | `3->4 (2<inf)` | `[1, 0, 1, 2]` | `[(4, 2)]` |
| **4** | `(4, 2)` | `2 <= dist[4]` (Finalize `4`) | None | `[1, 0, 1, 2]` | `[]` |

All 4 nodes are reachable, and the maximum arrival time is `max(1, 0, 1, 2) = 2`.

**Edge-Case Dry Runs:**
- **Edge Case 1 — Disconnected Graph:** `times = [[1,2,1]], n = 2, k = 2`.
  - `dist[2] = 0`, `dist[1] = inf`. Heap starts with `[(2, 0)]`.
  - Step 1 pops `(2, 0)`. Node `2` has no outgoing edges, so the heap becomes empty.
  - Final scan sees `dist[1] == inf`, so we immediately return `-1`.
- **Edge Case 2 — Single Node (`n = 1`):** `times = [], n = 1, k = 1`.
  - `dist[1] = 0`. Heap pops `(1, 0)` with no outgoing edges.
  - Final scan computes `max(0) = 0`, returning `0` as expected.

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **When to choose Approach 1 (Min-Heap / `PriorityQueue`):** The universal industry standard for sparse graphs (E << V^2). Runs in O((V + E) log V) time. C# .NET 6+ provides a high-performance native `PriorityQueue<TElement, TPriority>`.
- **When to choose Approach 2 (Flat Array Dijkstra):** Optimal for dense graphs where E ~ V^2. Runs in O(V^2 + E) time and avoids all priority queue node allocations and pointer overhead.
- **Cache Locality:** Flat array Dijkstra performs sequential scans over contiguous memory, delivering superior cache hit rates when V is small (V <= 100).

#### 4.2 Step-by-Step Natural Progression Flow
First, we build a 1-indexed directed adjacency list where `adj[u]` holds `(neighbor, weight)` pairs, and we initialize `dist` to infinity everywhere except `dist[k] = 0`. Next, we run our main loop while the min-heap is non-empty, always popping the unfinalized node `u` with the smallest tentative arrival time. Inside the loop, we skip stale entries where `currentDist > dist[u]`, then relax every outgoing edge `(u, v, w)` and push improved distances onto the heap. Finally, we scan `dist[1..n]`: if any node is still at infinity, we return `-1`; otherwise, we return the maximum arrival time across all nodes.

#### 4.3 Alternative Approaches Analysis
- **Bellman-Ford Algorithm:** Runs in O(V * E). While resilient to negative edge weights, it performs unnecessary edge sweeps on graphs with strictly non-negative weights where Dijkstra is guaranteed optimal.
- **Floyd-Warshall All-Pairs Shortest Path:** Runs in O(V^3). Computes all pairs when only a single source k is required; excessive for SSSP.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Metric | Approach 1: Dijkstra with Min-Heap | Approach 2: Dijkstra with Flat Array | Approach 3: Bellman-Ford |
| :--- | :--- | :--- | :--- |
| **Time Complexity (Sparse)** | `O((V + E) log V)` | `O(V^2)` | `O(V * E)` |
| **Time Complexity (Dense)** | `O(V^2 log V)` | `O(V^2)` | `O(V^3)` |
| **Auxiliary Space** | `O(V + E)` (graph + heap) | `O(V^2)` (matrix + dist) | `O(V)` (dist array) |
| **Output Space** | `O(1)` (single integer) | `O(1)` (single integer) | `O(1)` (single integer) |
| **Edge Weight Restriction** | Non-negative (`w >= 0`) | Non-negative (`w >= 0`) | Allows negative weights |
| **Implementation Overhead** | PriorityQueue management | Simple array loop | Simple double loop |

#### 4.5 What to Say Out Loud (Interview Talk Track)
> "Because all signals travel simultaneously from node `k`, the time until every node receives the signal is simply the **maximum** of the shortest-path arrival times from `k` to all `n` nodes. Since all edge weights are non-negative, I can use **Dijkstra's algorithm** with a min-heap instead of Bellman-Ford. Whenever I pop a node from the heap, I'll check if it's a stale duplicate (`currentDist > dist[u]`) and skip it; otherwise, I'll relax its outgoing edges. At the end, if any node is still at infinity, the graph is disconnected so I return `-1`. This runs in `O((V + E) log V)` time and `O(V + E)` auxiliary space, with `O(1)` output space."

---

### 5. Production Implementations (C# & Python)

```csharp
// ============================================================================
// HEADER ANCHOR BLOCK: Network Delay Time (#70)
// Selection Heuristic: 
//   - Approach 1 (PriorityQueue): Preferred standard; optimal O((V + E) log V) for sparse graphs.
//   - Approach 2 (Flat Array): Optimal O(V^2) for dense graphs (E ~ V^2) with zero heap allocation.
// Invariant: Non-negative edge weights ensure dequeued min-distance nodes are permanently finalized.
// ============================================================================
```

#### Approach 1: Dijkstra with PriorityQueue (Standard High-Performance)
```csharp
public class Solution
{
    public int NetworkDelayTime(int[][] times, int n, int k)
    {
        // Construct 1-indexed directed adjacency list: u -> (neighbor v, weight w)
        var adj = new List<(int neighbor, int weight)>[n + 1];
        for (int i = 1; i <= n; i++) adj[i] = new List<(int, int)>();

        foreach (var edge in times)
        {
            adj[edge[0]].Add((edge[1], edge[2]));
        }

        // Initialize distance array with infinity sentinel
        int[] dist = new int[n + 1];
        Array.Fill(dist, int.MaxValue);
        dist[k] = 0;

        // Min-heap storing element=node, priority=tentative distance
        var minHeap = new PriorityQueue<int, int>();
        minHeap.Enqueue(k, 0);

        while (minHeap.Count > 0)
        {
            minHeap.TryDequeue(out int u, out int currentDist);

            // Invariant Gate: Skip stale heap entries resulting from prior relaxations
            if (currentDist > dist[u])
            {
                continue;
            }

            // Relax outgoing edges from the finalized node u
            foreach (var (v, weight) in adj[u])
            {
                // Relaxation Gate: Check if path through u improves distance to v
                if (currentDist + weight < dist[v])
                {
                    dist[v] = currentDist + weight;
                    minHeap.Enqueue(v, dist[v]);
                }
            }
        }

        // Calculate max delay across all nodes
        int maxDelay = 0;
        for (int i = 1; i <= n; i++)
        {
            // If any node remains unreachable, return -1
            if (dist[i] == int.MaxValue) return -1;
            maxDelay = Math.Max(maxDelay, dist[i]);
        }

        return maxDelay;
    }
}
```

#### Approach 2: Dijkstra with Flat Array (O(V^2) Dense Optimal)
```csharp
public class SolutionDense
{
    public int NetworkDelayTime(int[][] times, int n, int k)
    {
        // Construct 1-indexed adjacency matrix
        int[,] graph = new int[n + 1, n + 1];
        for (int i = 1; i <= n; i++)
        {
            for (int j = 1; j <= n; j++)
            {
                graph[i, j] = (i == j) ? 0 : -1;
            }
        }

        foreach (var edge in times)
        {
            graph[edge[0], edge[1]] = edge[2];
        }

        int[] dist = new int[n + 1];
        bool[] settled = new bool[n + 1];
        Array.Fill(dist, int.MaxValue);
        dist[k] = 0;

        // Iterate n times to finalize all n vertices
        for (int step = 1; step <= n; step++)
        {
            int u = -1;
            // Scan unfinalized nodes to find the one with minimal tentative distance
            for (int i = 1; i <= n; i++)
            {
                if (!settled[i] && (u == -1 || dist[i] < dist[u]))
                {
                    u = i;
                }
            }

            // If min distance node is unreachable, remaining nodes cannot be reached
            if (u == -1 || dist[u] == int.MaxValue) break;

            settled[u] = true;

            // Relax all outgoing edges from u
            for (int v = 1; v <= n; v++)
            {
                if (!settled[v] && graph[u, v] != -1)
                {
                    if (dist[u] + graph[u, v] < dist[v])
                    {
                        dist[v] = dist[u] + graph[u, v];
                    }
                }
            }
        }

        int maxDelay = 0;
        for (int i = 1; i <= n; i++)
        {
            if (dist[i] == int.MaxValue) return -1;
            maxDelay = Math.Max(maxDelay, dist[i]);
        }

        return maxDelay;
    }
}
```

#### Approach 1 (Python): Dijkstra with `heapq` (Standard High-Performance)
```python
import heapq
import math
from collections import defaultdict


class Solution:
    def networkDelayTime(self, times: list[list[int]], n: int, k: int) -> int:
        # Build 1-indexed directed adjacency list: u -> (neighbor v, weight w)
        adj: dict[int, list[tuple[int, int]]] = defaultdict(list)
        for u, v, w in times:
            adj[u].append((v, w))

        # Initialize distances to infinity; source k starts at 0
        dist = [math.inf] * (n + 1)
        dist[k] = 0

        # Min-heap stores (tentative_distance, node)
        min_heap: list[tuple[float, int]] = [(0, k)]

        while min_heap:
            current_dist, u = heapq.heappop(min_heap)

            # Invariant Gate: Discard stale heap entries from earlier relaxations
            if current_dist > dist[u]:
                continue

            # Relax all outgoing edges from finalized node u
            for v, weight in adj[u]:
                if current_dist + weight < dist[v]:
                    dist[v] = current_dist + weight
                    heapq.heappush(min_heap, (dist[v], v))

        # Maximum arrival time across all nodes 1..n determines total delay
        max_delay = max(dist[1:])
        return -1 if max_delay == math.inf else int(max_delay)
```

#### Approach 2 (Python): Dijkstra with Flat Array (`O(V^2)` Dense Optimal)
```python
import math


class SolutionDense:
    def networkDelayTime(self, times: list[list[int]], n: int, k: int) -> int:
        # Construct 1-indexed adjacency matrix; -1 denotes no direct edge
        graph = [[-1] * (n + 1) for _ in range(n + 1)]
        for i in range(1, n + 1):
            graph[i][i] = 0
        for u, v, w in times:
            graph[u][v] = w

        dist = [math.inf] * (n + 1)
        settled = [False] * (n + 1)
        dist[k] = 0

        # Finalize one vertex per step for n steps
        for _ in range(n):
            u = -1
            for i in range(1, n + 1):
                if not settled[i] and (u == -1 or dist[i] < dist[u]):
                    u = i

            # Remaining nodes are unreachable if closest unsettled node is at infinity
            if u == -1 or dist[u] == math.inf:
                break

            settled[u] = True

            # Relax all outgoing edges from u
            for v in range(1, n + 1):
                if not settled[v] and graph[u][v] != -1:
                    if dist[u] + graph[u][v] < dist[v]:
                        dist[v] = dist[u] + graph[u][v]

        max_delay = max(dist[1:])
        return -1 if max_delay == math.inf else int(max_delay)
```

---

## 71. Redundant Connection (LeetCode #684)

| Attribute | Specification |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given an undirected graph that started as a tree with n nodes labeled from 1 to n, with one additional edge added, return an edge that can be removed so that the resulting graph is a tree. If there are multiple answers, return the edge that occurs last in the input.
- **Key Constraints:**
  - n == edges.Length in [3, 1000].
  - edges[i] = [u_i, v_i] where 1 <= u_i < v_i <= n.
  - No duplicate edges; the given graph is fully connected.
- **Senior Edge Cases to Defend:**
  - Cycle closed on the very last edge of the input vs cycle closed early.
  - Linear chain closed into a cycle: 1-2-3-4-1.
  - Triangle component attached to a long acyclic tail: The edge inside the triangle must be identified, not the tail edges.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Undirected Cycle Detection via Dynamic Connected Groups. A tree of `n` vertices has exactly `n - 1` edges. Adding an `n`-th edge creates exactly one cycle. Processing edges in order with Disjoint Set Union (DSU) reveals that cycle on the first edge whose two endpoints already belong to the same connected group.
- **Sample 1:**
  - **Input:** `edges = [[1, 2], [1, 3], [2, 3]]`
  - **Output:** `[2, 3]` (Edge `[2, 3]` closes the cycle 1-2-3-1).

---

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Think of an electrical wiring diagram. You are connecting n light fixtures with wire segments one by one. Initially, every fixture is on its own isolated island circuit. Each wire segment connects two previously disconnected circuits, joining them into a larger single circuit. However, if you attempt to string a wire between fixture u and fixture v, and a test meter reveals that current can already flow between u and v through existing wires, this new wire creates a closed loop (a short-circuit cycle). This wire is redundant, and because it appeared at this chronological point, it is the exact edge to remove.

#### 3.2 The Naive Bottleneck & Redundant Computation
A brute-force solution might iterate through the edges in reverse order, remove edge e_i, and run a full BFS or DFS across the remaining n - 1 edges to check if the graph remains connected (O(N^2) time). Alternatively, running a DFS cycle check from scratch after adding each edge takes O(N) per edge, leading to O(N^2) total operations. Disjoint Set Union answers connectivity queries in near O(1) amortized time, solving the problem in a single linear pass.

#### 3.3 The Breakthrough Insight & Pattern Recognition
- **Tree Invariant:** An undirected connected graph with `n` nodes and `n - 1` edges is a tree with zero cycles.
- **Single-Cycle Property:** Adding one extra edge `(u, v)` to a tree creates exactly one cycle, formed by `(u, v)` plus the unique existing path between `u` and `v`.
- **DSU Group-Leader Invariant:** In DSU, `Find(u)` returns the shared group leader (root representative) of `u`'s connected component. If `Find(u) != Find(v)`, no path connects `u` and `v` yet, so adding the edge safely merges their two groups. If `Find(u) == Find(v)`, a path already connects `u` and `v`, meaning this edge closes the cycle and is the exact redundant connection to remove.
- **Pattern Recognition (How to Spot This in Unseen Problems):** Reach for Disjoint Set Union (Union-Find) whenever edges or relationships arrive **one by one in an undirected graph** and you need to dynamically track **which nodes belong to the same group** or detect **the first edge that creates a cycle**.

#### 3.4 Cursor Semantics & Invariant Partition Architecture

```mermaid
flowchart LR
    Edge["📦 Next Edge [u, v]"] --> Find["🔍 Find(u) & Find(v)"]
    Find --> Gate{"🌳 rootU == rootV?"}
    Gate -->|"Yes (Cycle Detected)"| Found["🎯 Return [u, v]"]
    Gate -->|"No (Disjoint Sets)"| Union["🔗 Union by Rank"]

    style Edge fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Find fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style Gate fill:#fff8e1,stroke:#f57f17,color:#4e342e
    style Found fill:#ffebee,stroke:#c62828,color:#b71c1c
    style Union fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

- **Processed Prefix (`edges[0 ... i - 1]`):** Merged into an acyclic spanning forest.
- **Current Edge (`edges[i] = [u, v]`):** If `Find(u) == Find(v)`, the endpoints are already connected and `[u, v]` closes the cycle.

#### 3.5 State Transition Triggers & Decision Gates
We iterate through each edge `[u, v]` in `edges` in input order and look up the group leaders `rootU = Find(u)` and `rootV = Find(v)` using path compression. At the **Cycle Gate**, if `rootU == rootV`, the two nodes are already connected through earlier edges, so we immediately return `[u, v]`. Otherwise, at the **Merge Gate**, we union the two components by rank—attaching the shallower tree underneath the deeper tree—so future `Find` queries stay nearly `O(1)`.

#### 3.6 Concrete Step-by-Step State Trace & Edge-Case Dry Runs

**Sample 1 Trace:** `edges = [[1, 2], [1, 3], [2, 3]]`

| Step | Edge `[u, v]` | `Find(u)` vs `Find(v)` | Gate Decision | `parent[1..3]` | `rank[1..3]` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Init** | — | — | — | `[1, 2, 3]` | `[0, 0, 0]` |
| **1** | `[1, 2]` | `1 != 2` | Union `(1, 2)`: `parent[2] = 1, rank[1] = 1` | `[1, 1, 3]` | `[1, 0, 0]` |
| **2** | `[1, 3]` | `1 != 3` | Union `(1, 3)`: `parent[3] = 1` (`rank[1] > rank[3]`) | `[1, 1, 1]` | `[1, 0, 0]` |
| **3** | `[2, 3]` | `1 == 1` | Cycle detected! Return `[2, 3]` | `[1, 1, 1]` | `[1, 0, 0]` |

**Edge-Case Dry Runs:**
- **Edge Case 1 — Cycle Closed Early Before Tail Edges:** `edges = [[1, 2], [2, 3], [1, 3], [3, 4]]` (Wait: in LC #684 the graph is connected, e.g., `[[1, 2], [2, 3], [1, 3], [1, 4]]`).
  - Step 1 `[1, 2]`: Union `1` and `2` (`parent[2] = 1`).
  - Step 2 `[2, 3]`: `Find(2) = 1 != Find(3) = 3`, so Union (`parent[3] = 1`).
  - Step 3 `[1, 3]`: `Find(1) = 1 == Find(3) = 1` -> Cycle detected! Even though `[1, 4]` comes later, `[1, 3]` is the unique edge that closes the triangle `1-2-3-1`, so we return `[1, 3]` immediately.
- **Edge Case 2 — Linear Chain Closed at the End:** `edges = [[1, 2], [2, 3], [3, 4], [1, 4]]`.
  - Steps 1–3 merge `1`, `2`, `3`, and `4` into one component rooted at `1`.
  - Step 4 `[1, 4]` finds `Find(1) == Find(4) == 1`, returning `[1, 4]`.

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **When to choose Approach 1 (DSU with Path Compression & Rank):** The textbook optimal solution. Near-linear O(N * alpha(N)) time and O(N) space. Minimal code, highly defensible in senior interviews.
- **When to choose Approach 2 (DFS Path Finding per Edge):** Feasible if DSU is forbidden by an interviewer, but strictly sub-optimal (O(N^2) time).

#### 4.2 Step-by-Step Natural Progression Flow
First, we allocate 1-indexed `parent` and `rank` arrays of size `n + 1`, initializing each node as its own parent (`parent[i] = i`). Next, we stream through `edges` in order from first to last. For each edge `[u, v]`, we compute `Find(u)` and `Find(v)`: if they match, we immediately return `[u, v]` because this edge completes the sole cycle; otherwise, we merge their components using union by rank. Since the input is guaranteed to be a tree plus one extra edge, the loop always finds and returns the redundant edge.

#### 4.3 Alternative Approaches Analysis
- **DFS Reachability:** Build an adjacency list incrementally. For each edge `(u, v)`, check if `DFS(u, v)` can reach v via existing edges. If yes, return `(u, v)`. If no, add the edge to the adjacency list. Time: O(N^2).

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Metric | Approach 1: Disjoint Set Union (DSU) | Approach 2: Incremental DFS Cycle Search |
| :--- | :--- | :--- |
| **Time Complexity** | `O(N * alpha(N)) ~ O(N)` | `O(N^2)` |
| **Auxiliary Space** | `O(N)` (parent + rank) | `O(N)` (adjacency list + visited) |
| **Output Space** | `O(1)` (single 2-element edge) | `O(1)` (single 2-element edge) |
| **Edge Processing** | Single streaming pass | Repeated DFS searches |
| **Cache Locality** | Excellent (flat primitive arrays) | Poor (pointer indirection in adjacency list) |

#### 4.5 What to Say Out Loud (Interview Talk Track)
> "A tree with `n` nodes has `n - 1` edges, so adding one extra edge creates exactly one cycle. If I process the edges in order using **Disjoint Set Union** with path compression and union by rank, each edge either connects two previously separate components or connects two nodes that are already in the same component. The very first edge where `Find(u) == Find(v)` must be the one that closes the cycle—and because we scan in input order and there's only one cycle, it's guaranteed to be the last edge of that cycle. This runs in near-linear `O(N * alpha(N))` time, `O(N)` auxiliary space, and `O(1)` output space."

---

### 5. Production Implementations (C# & Python)

```csharp
// ============================================================================
// HEADER ANCHOR BLOCK: Redundant Connection (#71)
// Selection Heuristic: 
//   - Approach 1 (DSU): Strictly optimal O(N * alpha(N)); identifies closing edge in a single pass.
// Invariant: The first edge connecting two vertices with identical DSU roots forms the fundamental cycle.
// ============================================================================
```

#### Approach 1: Disjoint Set Union (Path Compression + Union by Rank)
```csharp
public class Solution
{
    public int[] FindRedundantConnection(int[][] edges)
    {
        int n = edges.Length;
        // 1-indexed parent and rank arrays
        int[] parent = new int[n + 1];
        int[] rank = new int[n + 1];
        for (int i = 1; i <= n; i++) parent[i] = i;

        // Find with recursive path compression: Points nodes directly to component root
        int Find(int x)
        {
            if (parent[x] != x)
            {
                parent[x] = Find(parent[x]);
            }
            return parent[x];
        }

        // Stream through edges in chronological order
        foreach (var edge in edges)
        {
            int rootU = Find(edge[0]);
            int rootV = Find(edge[1]);

            // Invariant Gate: Endpoints share the same root; this edge closes the fundamental cycle!
            if (rootU == rootV)
            {
                return edge;
            }

            // Union by rank: Attach shallower tree under deeper tree
            if (rank[rootU] < rank[rootV])
            {
                parent[rootU] = rootV;
            }
            else if (rank[rootU] > rank[rootV])
            {
                parent[rootV] = rootU;
            }
            else
            {
                parent[rootV] = rootU;
                rank[rootU]++;
            }
        }

        return Array.Empty<int>();
    }
}
```

#### Approach 1 (Python): Disjoint Set Union (Path Compression + Union by Rank)
```python
class Solution:
    def findRedundantConnection(self, edges: list[list[int]]) -> list[int]:
        n = len(edges)
        # 1-indexed parent and rank arrays
        parent = list(range(n + 1))
        rank = [0] * (n + 1)

        def find(x: int) -> int:
            # Recursive path compression flattens tree height toward O(1) amortized
            if parent[x] != x:
                parent[x] = find(parent[x])
            return parent[x]

        for u, v in edges:
            root_u = find(u)
            root_v = find(v)

            # Invariant Gate: Same root means a path already exists; edge closes the cycle
            if root_u == root_v:
                return [u, v]

            # Union by rank: attach shallower tree under deeper tree
            if rank[root_u] < rank[root_v]:
                parent[root_u] = root_v
            elif rank[root_u] > rank[root_v]:
                parent[root_v] = root_u
            else:
                parent[root_v] = root_u
                rank[root_u] += 1

        return []
```

---

## 72. Cheapest Flights Within K Stops (LeetCode #787)

| Attribute | Specification |

### 1. Problem Detail & Constraints
- **Formal Statement:** There are n cities connected by flights given as flights[i] = [from_i, to_i, price_i]. Given `src`, `dst`, and `k`, return the cheapest price from `src` to `dst` with at most `k` stops. If no such route exists, return `-1`.
- **Key Constraints:**
  - 1 <= n <= 100.
  - 0 <= flights.Length <= (n * (n - 1) / 2).
  - flights[i].Length == 3, 0 <= from_i, to_i < n, from_i != to_i.
  - 1 <= price_i <= 10^4.
  - 0 <= k <= n - 1.
- **Senior Edge Cases to Defend:**
  - k = 0: Direct flights only (path length strictly <= 1 edge).
  - Cascading Updates Bug: In a single Bellman-Ford round, relaxing edge A -> B followed immediately by B -> C allows distance improvements to propagate 2 edges in 1 iteration, violating the stop limit.
  - Cycle with cheaper total cost that exceeds k stops: Must reject in favor of a higher-cost route satisfying the <= k constraint.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Step-Bounded Shortest Path. At most k stops is mathematically equivalent to paths containing at most k + 1 edges. Solved via k + 1 rounds of Bellman-Ford edge relaxation with distance snapshotting, or level-order BFS.
- **Sample 1:**
  - **Input:** `n = 4, flights = [[0,1,100],[1,2,100],[2,0,100],[1,3,600],[2,3,200]], src = 0, dst = 3, k = 1`
  - **Output:** `700` (Route 0 -> 1 -> 3 with cost 100 + 600 = 700. Route 0 -> 1 -> 2 -> 3 costs 400 but requires 2 stops).

---

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine booking airline tickets under a strict maximum layover policy (k stops => k + 1 flight legs). You have a calendar. On Day 0, you are at `src` with 0 dollars spent. On Day 1, you can only board direct flights departing from your Day 0 position. On Day 2, you can only board flights departing from cities you could reach by Day 1, and so on. You never allow a traveler to board two consecutive connecting flights on the same day. By taking an exact snapshot of your ledger at the end of each day, you ensure that Day r only computes routes utilizing at most r flight segments.

#### 3.2 The Naive Bottleneck & Redundant Computation
Standard Dijkstra fails because it greedily finalizes the global shortest distance regardless of step count. A cheaper route with 5 stops could overwrite the tentative distance to a city and prevent a valid 2-stop route from ever reaching the destination. Conversely, a naive DFS with backtracking exploring all step-bounded paths takes O(V^k) exponential time without memoization.

#### 3.3 The Breakthrough Insight & Pattern Recognition
- **Edge-Step Equivalence:** A path with at most `k` stops contains at most `k + 1` directed flight legs (edges).
- **Bellman-Ford Step Invariant:** In round `r` (for `r = 1 ... k + 1`), `dist[v]` holds the cheapest cost to reach node `v` from `src` using **at most `r` edges**.
- **Snapshot Isolation Invariant:** To prevent a single round from chaining two flights together (relaxing `u -> v` and immediately using the updated `dist[v]` to relax `v -> w` in the same round), we copy `dist` into `tempDist` at the start of each round. Every relaxation reads strictly from `dist` (the previous round) and writes only into `tempDist` (the current round).
- **Pattern Recognition (How to Spot This in Unseen Problems):** Reach for **Bounded Bellman-Ford (or Level-Order BFS)** whenever a shortest-path problem adds a **hop/stop/step budget (`at most k steps`)**. Plain Dijkstra breaks here because a cheaper path with too many stops can lock out a slightly pricier path that fits within the stop limit.

#### 3.4 Cursor Semantics & Invariant Partition Architecture

```mermaid
flowchart LR
    Prev["📸 Read-Only dist[]<br/>(&lt;= r - 1 edges)"] --> Copy["📋 Clone to tempDist[]"]
    Copy --> Relax["✈️ For each (u, v, price)"]
    Relax --> Gate{"✅ dist["u"] != inf AND<br/>dist["u"] + price &lt; tempDist["v"]?"}
    Gate -->|"Yes"| Write["📝 Update tempDist["v"]"]
    Gate -->|"No"| Keep["➖ Skip"]
    Write --> Commit["🔄 End Round: dist = tempDist"]

    style Prev fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Copy fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style Relax fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Gate fill:#fff8e1,stroke:#f57f17,color:#4e342e
    style Write fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Keep fill:#eceff1,stroke:#546e7a,color:#263238
    style Commit fill:#e1f5fe,stroke:#0288d1,color:#01579b
```

- **Snapshot Isolation:** In Round `r` (`1 <= r <= k + 1`), all edge relaxations read strictly from `dist[]` (Round `r - 1`) and write into `tempDist[]`, preventing multi-hop cascading within a single round.

#### 3.5 State Transition Triggers & Decision Gates
We run an outer loop for `k + 1` rounds (`round = 0` to `k`). At the start of each round, we clone `dist` into `tempDist` so that every edge relaxation sees only the costs finalized in earlier rounds. Then, for every flight `[u, v, price]`, we apply the **Reachability & Improvement Gate**: if `dist[u]` is not infinity and `dist[u] + price < tempDist[v]`, we update `tempDist[v] = dist[u] + price`. At the end of the round, we commit `dist = tempDist`. After all `k + 1` rounds finish, if `dist[dst]` is still infinity, no valid route exists within `k` stops and we return `-1`; otherwise, we return `dist[dst]`.

#### 3.6 Concrete Step-by-Step State Trace & Edge-Case Dry Runs

**Sample 1 Trace:** `n = 4, flights = [[0,1,100],[1,2,100],[2,0,100],[1,3,600],[2,3,200]], src = 0, dst = 3, k = 1` (at most `k + 1 = 2` edges)

| Round | Edge Limit | Relaxations Triggered (Reading `dist[]`, Writing `tempDist[]`) | Ignored / Blocked Edges | `dist[0..3]` After Round |
| :--- | :--- | :--- | :--- | :--- |
| **Init** | `0` | — | — | `[0, inf, inf, inf]` |
| **0** | `<= 1` | `[0, 1, 100]`: `0 + 100 < inf` -> `tempDist[1] = 100` | All others have `dist[u] == inf` | `[0, 100, inf, inf]` |
| **1** | `<= 2` | `[1, 2, 100]`: `100 + 100 < inf` -> `tempDist[2] = 200`; `[1, 3, 600]`: `100 + 600 < inf` -> `tempDist[3] = 700` | `[2, 3, 200]` blocked because `dist[2] == inf` in snapshot! | `[0, 100, 200, 700]` |

The loop stops after 2 rounds, returning `dist[3] = 700` (correctly rejecting the 2-stop route `0 -> 1 -> 2 -> 3` of cost `400`).

**Edge-Case Dry Runs:**
- **Edge Case 1 — Zero Stops Allowed (`k = 0`):** Same graph (`n = 4`), `src = 0, dst = 3, k = 0` (at most `1` edge).
  - Only Round 0 executes (`k + 1 = 1` round).
  - `tempDist` only relaxes direct flights out of `0`: `tempDist[1] = 100`.
  - After Round 0, `dist = [0, 100, inf, inf]`. Since `dist[3] == inf`, there is no direct flight from `0` to `3`, so we return `-1`.
- **Edge Case 2 — Unreachable Destination:** `n = 3, flights = [[0,1,50]], src = 0, dst = 2, k = 1`.
  - Rounds 0 and 1 both leave `dist[2] = inf`, returning `-1`.

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **When to choose Approach 1 (Bellman-Ford with Snapshotting):** Recommended default. Extremely concise, impossible to get wrong in an interview once snapshotting is understood, and requires zero complex queue data structures.
- **When to choose Approach 2 (Level-Order BFS):** Preferred when the graph is sparse and only a small subset of nodes are reachable within k stops. Skips edges incident to unreachable vertices.

#### 4.2 Step-by-Step Natural Progression Flow
First, we allocate a `dist` array of size `n` filled with infinity and set `dist[src] = 0`. Next, we execute `k + 1` relaxation rounds because `k` intermediate stops allow up to `k + 1` flight segments. In each round, we clone `dist` into `tempDist`, iterate over every flight `[u, v, price]`, and update `tempDist[v]` whenever `dist[u] + price` beats it, before swapping `dist = tempDist`. Finally, we return `-1` if `dist[dst]` is still infinity, or `dist[dst]` otherwise.

#### 4.3 Alternative Approaches Analysis
- **Modified Dijkstra:** Use a priority queue storing `(cost, node, stops)`. Must not prune nodes purely by cost; must allow a higher-cost path to visit a node if it uses fewer stops (`minStops[node]`). More complex to implement correctly under pressure.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Metric | Approach 1: Bellman-Ford (Snapshotting) | Approach 2: Level-Order BFS | Approach 3: Modified Dijkstra |
| :--- | :--- | :--- | :--- |
| **Time Complexity** | `O((k + 1) * E)` | `O((k + 1) * E)` | `O(E log(V * k))` |
| **Auxiliary Space** | `O(V)` (two arrays) | `O(V + E)` (graph + queue) | `O(V * k)` |
| **Output Space** | `O(1)` (single integer) | `O(1)` (single integer) | `O(1)` (single integer) |
| **Implementation Complexity** | Very Low (20 lines) | Medium (queue level loop) | High (state tuple + pruning logic) |
| **Cascading Bug Immunity** | Fully immune via snapshot | Fully immune via level size | N/A |

#### 4.5 What to Say Out Loud (Interview Talk Track)
> "Standard Dijkstra won't work directly here because a cheaper path with more than `k` stops could greedily block a slightly more expensive path that stays within `k` stops. Instead, notice that at most `k` stops means at most `k + 1` edges. So I'll run **Bellman-Ford for `k + 1` rounds**, using a **snapshot array** `tempDist` in each round. Reading only from the previous round's `dist` and writing to `tempDist` guarantees that a single round never chains multiple flights together. That gives us `O((k + 1) * E)` time, `O(V)` auxiliary space, and `O(1)` output space."

---

### 5. Production Implementations (C# & Python)

```csharp
// ============================================================================
// HEADER ANCHOR BLOCK: Cheapest Flights Within K Stops (#72)
// Selection Heuristic: 
//   - Approach 1 (Bellman-Ford): Preferred standard; snapshotting prevents intra-round cascading.
//   - Approach 2 (Level BFS): Preferred when early reachability pruning is desired.
// Invariant: Round r strictly computes paths with <= r edges by reading exclusively from Round r-1.
// ============================================================================
```

#### Approach 1: Bellman-Ford with Distance Snapshotting (Standard)
```csharp
public class Solution
{
    public int FindCheapestPrice(int n, int[][] flights, int src, int dst, int k)
    {
        int[] dist = new int[n];
        Array.Fill(dist, int.MaxValue);
        dist[src] = 0;

        // Exactly k + 1 rounds: At most k stops allows at most k + 1 flights (edges)
        for (int round = 0; round <= k; round++)
        {
            // Critical Invariant: Snapshot previous round distances.
            // All edge relaxations read from dist[] and write into tempDist[]
            // to prevent multi-hop cascading updates within a single iteration.
            int[] tempDist = (int[])dist.Clone();

            foreach (var flight in flights)
            {
                int u = flight[0];
                int v = flight[1];
                int price = flight[2];

                // Gate: Source city u was reachable in previous round
                if (dist[u] != int.MaxValue && dist[u] + price < tempDist[v])
                {
                    tempDist[v] = dist[u] + price;
                }
            }

            dist = tempDist;
        }

        return dist[dst] == int.MaxValue ? -1 : dist[dst];
    }
}
```

#### Approach 2: Level-Order BFS with Queue
```csharp
public class SolutionBfs
{
    public int FindCheapestPrice(int n, int[][] flights, int src, int dst, int k)
    {
        var adj = new List<(int v, int price)>[n];
        for (int i = 0; i < n; i++) adj[i] = new List<(int, int)>();

        foreach (var f in flights)
        {
            adj[f[0]].Add((f[1], f[2]));
        }

        // Stores minimum cost to reach each city so far
        int[] minCost = new int[n];
        Array.Fill(minCost, int.MaxValue);
        minCost[src] = 0;

        var queue = new Queue<(int city, int cost)>();
        queue.Enqueue((src, 0));
        int stops = 0;

        // BFS level represents flight hops
        while (queue.Count > 0 && stops <= k)
        {
            int levelSize = queue.Count;

            for (int i = 0; i < levelSize; i++)
            {
                var (u, cost) = queue.Dequeue();

                foreach (var (v, price) in adj[u])
                {
                    // Decision Gate: Only enqueue if this hop strictly improves the recorded cost to v
                    if (cost + price < minCost[v])
                    {
                        minCost[v] = cost + price;
                        queue.Enqueue((v, minCost[v]));
                    }
                }
            }

            stops++;
        }

        return minCost[dst] == int.MaxValue ? -1 : minCost[dst];
    }
}
```

#### Approach 1 (Python): Bellman-Ford with Distance Snapshotting (Standard)
```python
import math


class Solution:
    def findCheapestPrice(
        self, n: int, flights: list[list[int]], src: int, dst: int, k: int
    ) -> int:
        dist = [math.inf] * n
        dist[src] = 0

        # At most k stops allows at most k + 1 flight segments (edges)
        for _ in range(k + 1):
            # Snapshot previous round so relaxations do not cascade within one round
            temp_dist = dist[:]

            for u, v, price in flights:
                if dist[u] != math.inf and dist[u] + price < temp_dist[v]:
                    temp_dist[v] = dist[u] + price

            dist = temp_dist

        return -1 if dist[dst] == math.inf else int(dist[dst])
```

#### Approach 2 (Python): Level-Order BFS with `deque`
```python
import math
from collections import defaultdict, deque


class SolutionBfs:
    def findCheapestPrice(
        self, n: int, flights: list[list[int]], src: int, dst: int, k: int
    ) -> int:
        adj: dict[int, list[tuple[int, int]]] = defaultdict(list)
        for u, v, price in flights:
            adj[u].append((v, price))

        min_cost = [math.inf] * n
        min_cost[src] = 0

        queue: deque[tuple[int, int]] = deque([(src, 0)])
        stops = 0

        # Each BFS level corresponds to one additional flight leg
        while queue and stops <= k:
            for _ in range(len(queue)):
                u, cost = queue.popleft()

                for v, price in adj[u]:
                    # Only enqueue if this route improves the best known cost to v
                    if cost + price < min_cost[v]:
                        min_cost[v] = cost + price
                        queue.append((v, min_cost[v]))

            stops += 1

        return -1 if min_cost[dst] == math.inf else int(min_cost[dst])
```

---

## 73. Min Cost to Connect All Points (LeetCode #1584)

| Attribute | Specification |

### 1. Problem Detail & Constraints
- **Formal Statement:** You are given an array `points` representing integer coordinates of points on a 2D plane, where points[i] = [x_i, y_i]. The cost of connecting two points is the Manhattan distance: |x_i - x_j| + |y_i - y_j|. Return the minimum cost to make all points connected (Minimum Spanning Tree).
- **Key Constraints:**
  - 1 <= points.Length <= 1000.
  - -10^6 <= x_i, y_i <= 10^6.
  - All pairs (x_i, y_i) are distinct.
  - The implicit graph is a complete graph with V = 1000 and E = (V(V-1)) / (2) ~ 500,000 edges.
- **Senior Edge Cases to Defend:**
  - Complete graph scale (E ~ 5 x 10^5): Kruskal's algorithm allocating and sorting 500,000 edge objects causes severe memory churn and GC pressure. Prim's algorithm with a flat array avoids edge allocation entirely (O(V) auxiliary space).
  - Single point (n = 1): Return `0` immediately.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Minimum Spanning Tree (MST) on a dense complete graph using **Manhattan distance**. Prim's algorithm with a flat array runs in `O(V^2)` time and `O(V)` space, outperforming Kruskal's `O(E log E)` on dense topologies.
- **Sample 1:**
  - **Input:** `points = [[0,0],[2,2],[3,10],[5,2],[7,0]]`
  - **Output:** `20`

---

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine wiring a power grid across n remote villages. Initially, Village 0 is powered by a central generator. The remaining n - 1 villages are unpowered in the dark. At every step, you find the shortest power cable capable of connecting any unpowered village to the already-electrified grid. You string that cable, bringing that village into the energized network. You then update the minimum cable length required for each remaining unpowered village to tap into the newly energized neighbor. Repeat until all villages have electricity.

#### 3.2 The Naive Bottleneck & Redundant Computation
Kruskal's algorithm computes all pairwise Manhattan distances, instantiates 500,000 `(u, v, cost)` edge tuples, and sorts them (O(E log E)). In high-throughput backend services, allocating half a million heap objects causes GC pauses. Prim's algorithm with a flat array computes edge weights on-the-fly and operates strictly over O(V) primitive arrays, achieving zero heap allocations.

#### 3.3 The Breakthrough Insight & Pattern Recognition
- **MST Cut Property:** Imagine dividing the points into two groups: the **connected grid** (`inMst[u] = true`) and the **unconnected points** (`inMst[v] = false`). The cheapest edge crossing between the connected group and the unconnected group is **guaranteed to belong to an optimal Minimum Spanning Tree**.
- **Dense Prim's Invariant:** We maintain `minDist[v]`, the shortest Manhattan distance from each unconnected point `v` to *any* point already in the connected grid. In each step:
  1. Scan all unconnected points and pick the point `u` with the smallest `minDist[u]`.
  2. Add `u` to the connected grid and add `minDist[u]` to `totalCost`.
  3. For every remaining unconnected point `v`, check if `u` is closer than its previous best connection: `minDist[v] = min(minDist[v], dist(u, v))`.
- Since one point joins the grid per step, the loop finishes in `V` steps (`O(V^2)` total time).
- **Pattern Recognition (How to Spot This in Unseen Problems):** Reach for a **Minimum Spanning Tree (MST)** whenever you must connect all nodes with the **minimum total edge cost** (no specific source or destination). When the graph is **dense or complete** (`E ~ V^2`, like all pairs of 2D points), choose **Prim's with a flat array (`O(V^2)`)**; when the graph is **sparse** with an explicit edge list, choose **Kruskal's with DSU (`O(E log E)`)**.

#### 3.4 Cursor Semantics & Invariant Partition Architecture

```mermaid
flowchart TD
    S["⚡ Energized MST<br/>inMst["u"] = true"] -->|"Pick minDist["u"] crossing cut"| Pick["🎯 Add u to MST<br/>totalCost += minDist["u"]"]
    Un["🌑 Unenergized Points<br/>inMst["v"] = false"] -.->|"Next Min Cut Edge"| Pick
    Pick --> Update["🔄 Relax minDist["v"] for unvisited v<br/>minDist["v"] = min(minDist["v"], dist(u, v))"]

    style S fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Un fill:#eceff1,stroke:#546e7a,color:#263238
    style Pick fill:#fff8e1,stroke:#f57f17,color:#4e342e
    style Update fill:#e1f5fe,stroke:#0288d1,color:#01579b
```

- **Cut Property:** The minimum-weight edge crossing between the energized MST and the unenergized points is guaranteed to be part of an optimal MST.

#### 3.5 State Transition Triggers & Decision Gates
We run an outer loop for `n` steps to bring one point into the MST per step. First, at the **Selection Gate**, we scan all `n` points to find the unvisited point `u` (`!inMst[u]`) with the smallest `minDist[u]`, mark `inMst[u] = true`, and add `minDist[u]` to `totalCost`. Next, at the **Bridge Relaxation Gate**, we loop over every remaining unvisited point `v`, compute the Manhattan distance `|x_u - x_v| + |y_u - y_v|` on the fly, and update `minDist[v]` whenever `u` offers a shorter connection than `v`'s current best bridge.

#### 3.6 Concrete Step-by-Step State Trace & Edge-Case Dry Runs

**Sample Trace:** `points = [[0,0], [2,2], [3,10]]` (`n = 3`)

| Step | Picked `u` | `minDist[u]` Added | `totalCost` | Relaxed Distances from `u` | `minDist[0..2]` After Step |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Init** | — | — | `0` | — | `[0, inf, inf]` |
| **0** | `0` `[0,0]` | `0` | `0` | `d(0,1)=4 < inf`; `d(0,2)=13 < inf` | `[0, 4, 13]` |
| **1** | `1` `[2,2]` | `4` | `4` | `d(1,2)=\|2-3\|+\|2-10\|=9 < 13` | `[0, 4, 9]` |
| **2** | `2` `[3,10]` | `9` | `13` | None remaining | `[0, 4, 9]` |

All 3 points are connected with `totalCost = 13`.

**Edge-Case Dry Runs:**
- **Edge Case 1 — Single Point (`n = 1`):** `points = [[5, -3]]`.
  - Step 0 picks `u = 0` with `minDist[0] = 0`, sets `inMst[0] = true`, adds `0` to `totalCost`, and finds no unvisited neighbors. Returns `0`.
- **Edge Case 2 — Collinear Points:** `points = [[0,0], [0,5], [0,2]]`.
  - Step 0 picks `[0,0]` (`cost = 0`), setting `minDist[1] = 5, minDist[2] = 2`.
  - Step 1 picks `[0,2]` (`cost = 2`), then updates `minDist[1] = min(5, d([0,2],[0,5])) = 3`.
  - Step 2 picks `[0,5]` (`cost = 2 + 3 = 5`), connecting the line in optimal order without jumping over `[0,2]`.

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **When to choose Approach 1 (Prim's with Flat Array):** Optimal for dense complete graphs (E = V(V-1)/2). Runs in O(V^2) time with strictly O(V) space. Eliminates 500,000 object allocations and sorting overhead.
- **When to choose Approach 2 (Kruskal's with DSU):** Optimal for sparse graphs where E << V^2. On complete graphs, sorting E edges incurs O(E log E) ~ O(V^2 log V) time and heavy memory allocation.

#### 4.2 Step-by-Step Natural Progression Flow
First, we allocate a `minDist` array of size `n` filled with infinity (setting `minDist[0] = 0`) and an `inMst` boolean array of size `n`. Next, we run an outer loop `n` times so every point is added to the MST exactly once. Inside each iteration, we linearly scan for the unvisited point `u` with the smallest `minDist[u]`, mark it as included, add `minDist[u]` to `totalCost`, and update `minDist[v]` for all remaining unvisited points using their Manhattan distance to `u`. Finally, after all `n` points are connected, we return `totalCost`.

#### 4.3 Alternative Approaches Analysis
- **Prim's with PriorityQueue:** Storing (v, dist) in a min-heap runs in O(E log V). For a dense graph where E ~ V^2, this yields O(V^2 log V), which is slower than flat array Prim's O(V^2) due to heap push/pop overhead.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Metric | Approach 1: Prim's (Flat Array) | Approach 2: Kruskal's (DSU) | Approach 3: Prim's (Min-Heap) |
| :--- | :--- | :--- | :--- |
| **Time Complexity** | `O(V^2)` strictly | `O(E log E) = O(V^2 log V)` | `O(E log V) = O(V^2 log V)` |
| **Auxiliary Space** | `O(V)` strictly | `O(E)` (~500,000 objects) | `O(E)` heap nodes |
| **Output Space** | `O(1)` (single integer) | `O(1)` (single integer) | `O(1)` (single integer) |
| **Heap Allocations** | 2 primitive arrays | ~500,000 tuple objects | ~500,000 heap items |
| **Cache Locality** | Sequential array scan | Array sorting & pointer hops | Tree-based heap pointer jumps |
| **Suitability for this LC** | Highest (Winner) | Lower | Moderate |

#### 4.5 What to Say Out Loud (Interview Talk Track)
> "Because every pair of points can be connected, this is an implicit **complete graph** with up to `n = 1000` nodes and roughly `500,000` edges. While Kruskal's works, it forces us to materialize and sort half a million edges in `O(V^2 log V)` time and `O(V^2)` space. Since the graph is completely dense, **Prim's algorithm with a flat array** is strictly better: it computes Manhattan distances on the fly, runs in `O(V^2)` time, and uses only `O(V)` auxiliary space with `O(1)` output space."

---

### 5. Production Implementations (C# & Python)

```csharp
// ============================================================================
// HEADER ANCHOR BLOCK: Min Cost to Connect All Points (#73)
// Selection Heuristic: 
//   - Approach 1 (Prim's Flat Array): Strictly optimal O(V^2) time & O(V) space for dense graphs.
//   - Approach 2 (Kruskal's DSU): Traditional edge-sort pattern; sub-optimal for complete graphs.
// Invariant: The Cut Property guarantees the minimum edge connecting the MST to unvisited points belongs to the MST.
// ============================================================================
```

#### Approach 1: Prim's Algorithm with Flat Array (O(V^2) Optimal Dense)
```csharp
public class Solution
{
    public int MinCostConnectPoints(int[][] points)
    {
        int n = points.Length;
        // minDist[i] tracks the minimum distance from point i to the growing MST component
        int[] minDist = new int[n];
        Array.Fill(minDist, int.MaxValue);
        bool[] inMst = new bool[n];

        // Start arbitrary MST growth at point 0
        minDist[0] = 0;
        int totalCost = 0;

        // Exactly n iterations to add all n vertices into the MST
        for (int step = 0; step < n; step++)
        {
            // Pick unvisited vertex u with the absolute minimum distance to the current MST
            int u = -1;
            for (int i = 0; i < n; i++)
            {
                if (!inMst[i] && (u == -1 || minDist[i] < minDist[u]))
                {
                    u = i;
                }
            }

            // Finalize vertex u into the MST component
            inMst[u] = true;
            totalCost += minDist[u];

            int uX = points[u][0];
            int uY = points[u][1];

            // Relax distances for all remaining unvisited vertices
            for (int v = 0; v < n; v++)
            {
                if (!inMst[v])
                {
                    int manhattanDist = Math.Abs(uX - points[v][0]) + Math.Abs(uY - points[v][1]);
                    // Decision Gate: Check if point u provides a shorter bridge to point v
                    if (manhattanDist < minDist[v])
                    {
                        minDist[v] = manhattanDist;
                    }
                }
            }
        }

        return totalCost;
    }
}
```

#### Approach 2: Kruskal's Algorithm with DSU (O(E log E))
```csharp
public class SolutionKruskal
{
    public int MinCostConnectPoints(int[][] points)
    {
        int n = points.Length;
        int totalEdges = (n * (n - 1)) / 2;
        var edges = new List<(int u, int v, int cost)>(totalEdges);

        // Explicitly generate all pairwise Manhattan distance edges
        for (int i = 0; i < n; i++)
        {
            for (int j = i + 1; j < n; j++)
            {
                int cost = Math.Abs(points[i][0] - points[j][0]) + Math.Abs(points[i][1] - points[j][1]);
                edges.Add((i, j, cost));
            }
        }

        // Sort edges in ascending order of cost
        edges.Sort((a, b) => a.cost.CompareTo(b.cost));

        int[] parent = new int[n];
        for (int i = 0; i < n; i++) parent[i] = i;

        int Find(int x)
        {
            if (parent[x] != x) parent[x] = Find(parent[x]);
            return parent[x];
        }

        int totalCost = 0;
        int edgesUsed = 0;

        foreach (var (u, v, cost) in edges)
        {
            int rootU = Find(u);
            int rootV = Find(v);

            // Invariant Gate: Only include edge if it connects two disconnected components
            if (rootU != rootV)
            {
                parent[rootU] = rootV;
                totalCost += cost;
                edgesUsed++;

                // Optimization: Spanning tree is complete when n - 1 edges have been added
                if (edgesUsed == n - 1) break;
            }
        }

        return totalCost;
    }
}
```

#### Approach 1 (Python): Prim's Algorithm with Flat Array (`O(V^2)` Optimal Dense)
```python
import math


class Solution:
    def minCostConnectPoints(self, points: list[list[int]]) -> int:
        n = len(points)
        # min_dist[i] tracks the cheapest edge connecting point i to the growing MST
        min_dist = [math.inf] * n
        in_mst = [False] * n
        min_dist[0] = 0
        total_cost = 0

        for _ in range(n):
            # Greedily pick the unvisited point closest to the current MST
            u = -1
            for i in range(n):
                if not in_mst[i] and (u == -1 or min_dist[i] < min_dist[u]):
                    u = i

            in_mst[u] = True
            total_cost += int(min_dist[u])

            ux, uy = points[u]
            # Update distances for remaining unvisited points using u as a bridge
            for v in range(n):
                if not in_mst[v]:
                    dist = abs(ux - points[v][0]) + abs(uy - points[v][1])
                    if dist < min_dist[v]:
                        min_dist[v] = dist

        return total_cost
```

#### Approach 2 (Python): Kruskal's Algorithm with DSU (`O(E log E)`)
```python
class SolutionKruskal:
    def minCostConnectPoints(self, points: list[list[int]]) -> int:
        n = len(points)
        edges: list[tuple[int, int, int]] = []

        # Generate all pairwise Manhattan distance edges
        for i in range(n):
            for j in range(i + 1, n):
                cost = abs(points[i][0] - points[j][0]) + abs(points[i][1] - points[j][1])
                edges.append((cost, i, j))

        edges.sort()

        parent = list(range(n))

        def find(x: int) -> int:
            if parent[x] != x:
                parent[x] = find(parent[x])
            return parent[x]

        total_cost = 0
        edges_used = 0

        for cost, u, v in edges:
            root_u = find(u)
            root_v = find(v)
            if root_u != root_v:
                parent[root_u] = root_v
                total_cost += cost
                edges_used += 1
                # Early exit once all n points are connected by n - 1 edges
                if edges_used == n - 1:
                    break

        return total_cost
```

---

## 74. Critical Connections in a Network (LeetCode #1192)

| Attribute | Specification |

### 1. Problem Detail & Constraints
- **Formal Statement:** There are n servers numbered 0 to n - 1 connected by undirected connections forming a network. A critical connection is an edge that, if removed, disconnects the servers. Return all critical connections (bridges) in the network in any order.
- **Key Constraints:**
  - 2 <= n <= 10^5.
  - n - 1 <= connections.Length <= 10^5.
  - All connections are unique and undirected (u <-> v).
  - The network is guaranteed to be fully connected.
- **Senior Edge Cases to Defend:**
  - Direct Parent Edge Ambiguity: In an undirected DFS, edge (u, v) means v has an edge (v, u) back to its immediate parent. This must NOT be counted as a cycle back-edge.
  - Cycle with sub-trees: Edges inside a simple cycle are never bridges; edges connecting cycles to peripheral subtrees are bridges.
  - Linear tree graph: In a tree, every single edge is a critical bridge!

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Bridge Detection via Tarjan's Low-Link DFS Algorithm. An undirected edge (u, v) is a critical bridge if and only if no back-edge exists from v or its DFS subtree that reaches u or any ancestor of u.
- **Sample 1:**
  - **Input:** `n = 4, connections = [[0,1],[1,2],[2,0],[1,3]]`
  - **Output:** `[[1,3]]` (Servers 0, 1, 2 form a redundant cycle; edge `[1, 3]` is the sole bridge).

---

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine a mountain-climbing expedition establishing camps and safety ropes. As the team ascends, each camp is numbered in order of discovery time `disc[u]`. Climbers leave primary ascent ropes (DFS tree edges). Occasionally, a climber discovers an old secondary safety cable (a back-edge) hooking directly into an earlier camp far below. The `lowLink[u]` value represents the absolute highest camp (lowest discovery time number) that anyone in camp u's team can escape to without using the primary rope that brought them to u. If the team below camp u at camp v has `lowLink[v] > disc[u]`, it means the team at v has **no way to climb back up or around** camp u except through rope (u, v). Cutting rope (u, v) leaves camp v permanently stranded! Rope (u, v) is therefore a critical bridge.

#### 3.2 The Naive Bottleneck & Redundant Computation
A brute-force bridge finder removes edge e_i = (u, v) and runs BFS/DFS across the remaining E - 1 edges to verify if the graph remains connected. Doing this for all E edges requires O(E * (V + E)) time. For V, E = 10^5, this requires 10^10 operations, resulting in a severe Time Limit Exceeded (TLE). Tarjan's algorithm discovers all bridges in a single, linear O(V + E) DFS pass.

#### 3.3 The Breakthrough Insight & Pattern Recognition
- **Discovery Time (`disc[u]`):** A monotonically increasing timestamp assigned when node `u` is first visited during DFS.
- **Low-Link Value (`low[u]`):** The earliest discovery time reachable from `u` or any node in `u`'s DFS subtree using forward tree edges and at most one back-edge. Specifically, `low[u]` is the minimum of:
  1. `disc[u]` (node `u`'s own discovery time),
  2. `disc[w]` for any back-edge `(u, w)` to an already-visited ancestor `w` (`w != parent`), and
  3. `low[v]` for any forward tree-edge `(u, v)` after `Dfs(v, u)` returns.
- **Tarjan's Bridge Invariant:** An undirected tree-edge `(u, v)` (where `u` is the parent of `v`) is a critical bridge **if and only if `low[v] > disc[u]`**. If `low[v] <= disc[u]`, there is an alternate back-edge path from `v` or its descendants back to `u` or an ancestor of `u`, meaning `(u, v)` is part of a cycle and is safe to remove.
- **Pattern Recognition (How to Spot This in Unseen Problems):** Reach for **Tarjan's Low-Link DFS** whenever a problem asks to find **single points of failure** in an undirected network—such as **critical edges (bridges)** whose removal disconnects the graph, or **critical nodes (articulation points)**—at constraints (`N, E <= 10^5`) where testing edge removals one by one would time out.

#### 3.4 Cursor Semantics & Invariant Partition Architecture

```mermaid
flowchart LR
    subgraph Cycle["Case 1: Redundant Edge (Cycle Exists)"]
        U1["🟢 Node u<br/>disc = 1"] -->|"Tree Edge"| V1["🔵 Node v<br/>disc = 2"]
        V1 -.->|"Back-Edge<br/>low["v"] = 1 &lt;= disc["u"]"| U1
    end

    subgraph Bridge["Case 2: Critical Bridge"]
        U2["🟢 Node u<br/>disc = 1"] -->|"🚨 Bridge (u, v)<br/>low["v"] = 2 &gt; disc["u"]"| V2["🔴 Node v<br/>disc = 2 (No back-edge)"]
    end

    style U1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style V1 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style U2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style V2 fill:#ffebee,stroke:#c62828,color:#b71c1c
```

- **Cycle Case:** `low[v] <= disc[u]` means `v`'s subtree has an alternate path back to `u` or an ancestor of `u`.
- **Bridge Case:** `low[v] > disc[u]` means severing `(u, v)` permanently disconnects `v`'s subtree.

#### 3.5 State Transition Triggers & Decision Gates
When entering node `u` from `parent`, we increment the global timer and initialize `disc[u] = low[u] = ++timer`. As we inspect each neighbor `v` of `u`, we route through three mutually exclusive gates:
1. **Parent Gate:** If `v == parent`, we skip it immediately so the undirected reverse edge back to our immediate parent is never mistaken for a cycle back-edge.
2. **Back-Edge Gate:** If `disc[v] != -1` (`v` was already visited), `(u, v)` is a back-edge to an ancestor, so we update `low[u] = min(low[u], disc[v])`.
3. **Tree-Edge & Bridge Gate:** If `disc[v] == -1` (`v` is unvisited), we recurse with `Dfs(v, u)`. Once `v`'s subtree finishes, we pull up its lowest reachable ancestor via `low[u] = min(low[u], low[v])`, and then check `low[v] > disc[u]`: if true, `v`'s subtree has no escape route above `u`, so we record `[u, v]` as a critical bridge.

#### 3.6 Concrete Step-by-Step State Trace & Edge-Case Dry Runs

**Sample 1 Trace:** `n = 4, connections = [[0,1],[1,2],[2,0],[1,3]]`

| Step | DFS Action | `disc` / `low` Update | Gate / Check | Bridges Found |
| :--- | :--- | :--- | :--- | :--- |
| **1** | Enter `0` (`parent = -1`) | `disc[0] = 1, low[0] = 1` | Visit unvisited neighbor `1` | `[]` |
| **2** | Enter `1` (`parent = 0`) | `disc[1] = 2, low[1] = 2` | Skip parent `0`; visit unvisited `2` | `[]` |
| **3** | Enter `2` (`parent = 1`) | `disc[2] = 3, low[2] = 3` | Skip parent `1`; see visited `0` -> Back-edge! `low[2] = min(3, disc[0]=1) = 1` | `[]` |
| **4** | Return `2 -> 1` | `low[1] = min(2, low[2]=1) = 1` | Bridge check `low[2] (1) > disc[1] (2)` is `false` | `[]` |
| **5** | Enter `3` (`parent = 1`) | `disc[3] = 4, low[3] = 4` | Skip parent `1`; no other neighbors | `[]` |
| **6** | Return `3 -> 1` | `low[1] = min(1, low[3]=4) = 1` | Bridge check `low[3] (4) > disc[1] (2)` is `true`! | `[[1, 3]]` |
| **7** | Return `1 -> 0` | `low[0] = min(1, low[1]=1) = 1` | Bridge check `low[1] (1) > disc[0] (1)` is `false` | `[[1, 3]]` |

The single bridge returned is `[[1, 3]]`.

**Edge-Case Dry Runs:**
- **Edge Case 1 — Linear Tree Graph (All Edges Are Bridges):** `n = 3, connections = [[0, 1], [1, 2]]`.
  - `Dfs(0, -1)` sets `disc[0] = low[0] = 1`, recurses to `1` (`disc[1] = low[1] = 2`), and recurses to `2` (`disc[2] = low[2] = 3`).
  - Node `2` has no neighbors other than its parent `1`, so `low[2]` stays `3`. Returning to `1`, `low[2] (3) > disc[1] (2)` is `true` -> records `[1, 2]`.
  - Returning from `1` to `0`, `low[1]` stays `2`. `low[1] (2) > disc[0] (1)` is `true` -> records `[0, 1]`.
  - Every edge in a tree has zero back-edges, so all `n - 1` edges are correctly returned as bridges: `[[1, 2], [0, 1]]`.

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **When to choose Approach 1 (Tarjan's Low-Link DFS):** Mandatory for large-scale bridge finding (N, E <= 10^5). Achieves optimal O(V + E) linear time and space.
- **Why Brute Force Fails:** Removing each edge and checking reachability takes O(E * (V + E)) = 10^10 operations, guaranteed TLE.

#### 4.2 Step-by-Step Natural Progression Flow
First, we build an undirected adjacency list `adj` of size `n` and allocate `disc` (initialized to `-1` to mark unvisited nodes) and `low` arrays along with a shared `timer = 0`. Next, since the network is guaranteed connected, we launch a single `Dfs(0, -1)` from node `0`. During the traversal, we assign discovery timestamps, update `low[u]` on back-edges, propagate `low[v]` back up from finished subtrees, and flag any tree-edge `(u, v)` where `low[v] > disc[u]`. Finally, we return the collected `bridges` list.

#### 4.3 Alternative Approaches Analysis
- **Two-Pass 2-Edge-Connected Components (2-ECC):** Condense 2-edge connected components using Tarjan's SCC or bridge-block trees. Leaves a bridge forest where every remaining edge is a bridge. Correct, but significantly more complex than standard Tarjan's bridge check.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Metric | Approach 1: Tarjan's Low-Link DFS | Approach 2: Brute-Force Edge Removal |
| :--- | :--- | :--- |
| **Time Complexity** | `O(V + E)` strictly | `O(E * (V + E))` |
| **Auxiliary Space** | `O(V + E)` (graph + `disc` + `low` + call stack) | `O(V + E)` |
| **Output Space** | `O(B)` where `B <= E` is the number of bridges (`O(V)` worst case for a tree) | `O(B)` |
| **DFS Passes** | Exactly 1 pass | `E` passes |
| **Scalability (`N = 10^5`)** | Instant (< 50 ms) | Complete timeout (> 30 minutes) |

#### 4.5 What to Say Out Loud (Interview Talk Track)
> "Removing each edge and checking connectivity would take `O(E * (V + E))`, which times out at `n = 10^5`. Instead, an edge `(u, v)` is a critical bridge if and only if it is **not part of any cycle**. Using **Tarjan's Low-Link DFS**, I'll track two numbers per node: `disc[u]` (when `u` was first visited) and `low[u]` (the earliest discovery time `u`'s subtree can reach via a back-edge). When returning from child `v` to parent `u`, if `low[v] > disc[u]`, then `v`'s subtree has no alternate path back to `u` or above, so `(u, v)` is a bridge. Just make sure we skip the immediate parent edge so we don't confuse it with a cycle back-edge. This runs in `O(V + E)` time, `O(V + E)` auxiliary space, and `O(B)` output space."

---

### 5. Production Implementations (C# & Python)

```csharp
// ============================================================================
// HEADER ANCHOR BLOCK: Critical Connections in a Network (#74)
// Selection Heuristic: 
//   - Approach 1 (Tarjan's DFS): The strictly optimal O(V + E) single-pass bridge detection algorithm.
// Invariant: Tree edge (u, v) is a critical bridge iff low[v] > disc[u] (no back-edge climbs above u).
// ============================================================================
```

#### Approach 1: Tarjan's Low-Link DFS (Optimal Single-Pass)
```csharp
public class Solution
{
    private int _timer = 0;

    public IList<IList<int>> CriticalConnections(int n, IList<IList<int>> connections)
    {
        // Build undirected adjacency list
        var adj = new List<int>[n];
        for (int i = 0; i < n; i++) adj[i] = new List<int>();

        foreach (var edge in connections)
        {
            adj[edge[0]].Add(edge[1]);
            adj[edge[1]].Add(edge[0]);
        }

        int[] discoveryTime = new int[n];
        int[] lowLink = new int[n];
        Array.Fill(discoveryTime, -1); // -1 indicates unvisited node

        var bridges = new List<IList<int>>();

        // Graph is guaranteed to be connected; single DFS from root 0 explores all nodes
        Dfs(0, -1, adj, discoveryTime, lowLink, bridges);

        return bridges;
    }

    private void Dfs(int u, int parent, List<int>[] adj, int[] disc, int[] low, List<IList<int>> bridges)
    {
        // Assign discovery timestamp and initialize low-link to the same value
        disc[u] = low[u] = ++_timer;

        foreach (int v in adj[u])
        {
            // Gate 1: Ignore immediate reverse edge back to the parent in undirected DFS
            if (v == parent) continue;

            if (disc[v] != -1)
            {
                // Gate 2: Neighbor v is already visited -> (u, v) is a BACK-EDGE!
                // Low-link takes minimum of current low-link and neighbor's discovery time
                low[u] = Math.Min(low[u], disc[v]);
            }
            else
            {
                // Gate 3: Neighbor v is unvisited -> (u, v) is a forward TREE-EDGE
                Dfs(v, u, adj, disc, low, bridges);

                // Upon returning from subtree, propagate child's lowest reachable ancestor
                low[u] = Math.Min(low[u], low[v]);

                // Critical Invariant Gate:
                // If child v cannot reach node u or any ancestor of u via a back-edge,
                // severing edge (u, v) will disconnect v's subtree from the network.
                if (low[v] > disc[u])
                {
                    bridges.Add(new List<int> { u, v });
                }
            }
        }
    }
}
```

#### Approach 1 (Python): Tarjan's Low-Link DFS (Optimal Single-Pass)
```python
import sys


class Solution:
    def criticalConnections(
        self, n: int, connections: list[list[int]]
    ) -> list[list[int]]:
        # Guard against RecursionError on deep chain graphs up to n = 10^5
        sys.setrecursionlimit(max(sys.getrecursionlimit(), n + 500))

        adj: list[list[int]] = [[] for _ in range(n)]
        for u, v in connections:
            adj[u].append(v)
            adj[v].append(u)

        disc = [-1] * n
        low = [0] * n
        bridges: list[list[int]] = []
        timer = 0

        def dfs(u: int, parent: int) -> None:
            nonlocal timer
            timer += 1
            disc[u] = low[u] = timer

            for v in adj[u]:
                # Gate 1: Skip immediate reverse edge to parent in undirected DFS
                if v == parent:
                    continue

                if disc[v] != -1:
                    # Gate 2: Back-edge to an already visited ancestor
                    low[u] = min(low[u], disc[v])
                else:
                    # Gate 3: Forward tree-edge to unvisited child
                    dfs(v, u)
                    low[u] = min(low[u], low[v])

                    # Bridge Invariant: child v cannot reach u or any ancestor of u
                    if low[v] > disc[u]:
                        bridges.append([u, v])

        dfs(0, -1)
        return bridges
```
