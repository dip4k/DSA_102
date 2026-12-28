# WEEK 09 FULL PLAYBOOK

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
> 
> 💡 **Instructor Note:** *This Comprehensive Playbook provides a high-density, integrated synthesis of Week 09. Use it as your go-to reference for choosing the right graph optimization algorithm, checking invariants, and reviewing production-ready C# and Python templates.*

---

## Shortest Paths, MST, and Union-Find

Week 09 is the bridge from basic graph traversal (BFS and DFS) to **graph optimization**. Instead of just asking *"Can I reach node B from node A?"*, you now ask *"What is the cheapest way to get there?"* or *"What is the cheapest way to connect everyone?"*

By mastering this week, you will be able to:
- Distinguish between shortest-path algorithms based on **edge weight constraints** (non-negative vs. negative weights) and **query scope** (single-source vs. all-pairs).
- Recognize when a problem asks for a **Minimum Spanning Tree (MST)**—minimizing total network cost—rather than a shortest path from one specific node.
- Use **Union-Find (Disjoint Set Union / DSU)** as a near-constant-time engine for dynamic connectivity and cycle detection in Kruskal's algorithm.

---

## Pattern Selection Decision Tree

When you read a weighted graph problem in an interview, walk through this decision tree before writing a single line of code:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start["🎯 Graph Optimization Problem"] --> Q1{"🔗 Connect all nodes<br/>or track components?"}
    Q1 -->|"Yes: Dynamic connectivity"| DSU["🧩 Union-Find (DSU)<br/>O(alpha(N)) per op"]
    Q1 -->|"Yes: Min total edge cost"| MST["🌲 MST: Kruskal or Prim<br/>O(E log E)"]
    Q1 -->|"No: Shortest path"| Q2{"📍 Single source or<br/>all pairs?"}
    Q2 -->|"All pairs (small V)"| FW["📊 Floyd-Warshall<br/>O(V^3)"]
    Q2 -->|"Single source"| Q3{"⚖️ Any negative<br/>edge weights?"}
    Q3 -->|"No (weights &gt;= 0)"| DIJ["⚡ Dijkstra + Min-Heap<br/>O((V + E) log V)"]
    Q3 -->|"Yes (negative edges)"| BF["🛡️ Bellman-Ford<br/>O(V * E)"]

    style Start fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style DSU fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style MST fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style FW fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style DIJ fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style BF fill:#ffebee,stroke:#c62828,color:#b71c1c
```

---

## Daily Path & Core Mental Models

### Day 1: Dijkstra's Algorithm (Single-Source, Non-Negative Weights)
Think of Dijkstra like **ripples spreading in water**, except the water moves slower through thicker mud (higher edge weights). Because all edge weights are zero or positive, the closest unvisited node popped from your min-heap is guaranteed to have its final shortest distance locked in—no future detour through even farther nodes can ever make it shorter.
- **Core mechanics:** Maintain a min-heap (priority queue) of `(distance, node)` pairs and a `dist` array initialized to infinity.
- **Crucial optimization:** When you pop a node whose recorded heap distance is already worse than `dist[node]`, skip it immediately (**stale-entry skipping**) instead of trying to delete old entries from the heap.
- **Complexity:** `O((V + E) log V)` time, `O(V + E)` auxiliary space (min-heap and adjacency list), and `O(V)` output space (returned `dist` array).

### Day 2: Bellman-Ford (Negative Weights & Cycle Detection)
When negative edge weights exist, Dijkstra's greedy assumption breaks because a longer path now might hit a huge negative edge later and become cheaper. Bellman-Ford solves this by relaxing **every edge** up to `V - 1` times—guaranteeing that shortest paths of length 1, 2, ..., `V - 1` edges propagate across the graph.
- **Core mechanics:** Run `V - 1` full passes over the edge list, updating `dist[v] = min(dist[v], dist[u] + weight)` whenever `dist[u]` is reachable.
- **Negative-cycle detection:** Run one extra `V`-th pass. If any distance still shrinks, a **negative-weight cycle** is reachable, meaning shortest paths are undefined.
- **Complexity:** `O(V * E)` time, `O(1)` auxiliary space beyond the input edge list, and `O(V)` output space (returned `dist` array).

### Day 3: Floyd-Warshall (All-Pairs Shortest Paths)
If `V` is small (typically `V <= 400`) and you need the shortest distance between **every pair** of nodes, Floyd-Warshall treats shortest-path finding as a clean 3D-to-2D Dynamic Programming table.
- **Core mechanics:** Iterate over every possible intermediate "layover" vertex `k` from `0` to `V - 1` in the **outermost loop**, and check whether routing `i -> k -> j` beats the current `dist[i][j]`.
- **Complexity:** `O(V^3)` time, `O(1)` auxiliary space if updated in place (`O(V^2)` if copying the input matrix), and `O(V^2)` output space (all-pairs distance matrix).

### Day 4: Minimum Spanning Trees (Kruskal & Prim)
An MST connects all `V` vertices using exactly `V - 1` edges with the smallest possible total weight. Unlike shortest paths, an MST does not care about the distance from one specific root to every target—it cares about **total network cost** (like laying fiber-optic cable between cities).
- **Kruskal's (Edge-Centric):** Sort all edges from cheapest to most expensive, then greedily add each edge if its endpoints belong to different components (checked via Union-Find). Best for **sparse graphs**.
- **Prim's (Vertex-Centric):** Grow a single connected tree from a starting node using a min-heap of boundary edges, always picking the cheapest edge that connects the tree to an unvisited node. Best for **dense graphs**.
- **Complexity:** `O(E log E)` time for Kruskal (`O((V + E) log V)` for Prim), `O(V + E)` auxiliary space (Union-Find arrays and edge list for Kruskal; min-heap, visited set, and adjacency list for Prim), and `O(V)` output space if returning the `V - 1` MST edges (`O(1)` if returning only the total cost).

### Day 5: Union-Find (Disjoint Set Union / DSU)
Union-Find tracks dynamic connected components as edges are added. Instead of running a full BFS/DFS every time you want to know if two nodes are connected, DSU maintains parent pointers that compress over time.
- **Path Compression:** During `Find(x)`, point every visited node directly to the root representative so future lookups are nearly instant.
- **Union by Rank / Size:** Always attach the smaller tree under the larger tree's root to keep tree height flat.
- **Complexity:** `O(alpha(N))` amortized time per operation (practically `O(1)`), `O(N)` auxiliary space (`parent` and `size` arrays), and `O(1)` output space per `Find`/`Union` call.

---

## Pattern Map

| Problem Signal | Best Pattern | Time Complexity |
|---|---|---|
| "Shortest path from one source" + non-negative weights | Dijkstra + Min-Heap | `O((V + E) log V)` |
| "Negative edge weights" or "detect negative cycle" | Bellman-Ford | `O(V * E)` |
| "All-pairs shortest paths" on a small/dense graph | Floyd-Warshall | `O(V^3)` |
| "Connect all nodes with minimum total cost" | MST (Kruskal or Prim) | `O(E log E)` |
| "Avoid cycles while adding cheapest edges" | Kruskal + Union-Find | `O(E log E)` |
| "Dynamic connectivity under repeated unions" | Union-Find (DSU) | `O(alpha(N))` per op |

---

## What to Say Out Loud & Clarifying Bounds

Before jumping into code during an interview, spend 60 seconds clarifying these five graph constraints out loud:

1. **Directed vs. undirected:** *"Are edges one-way or two-way? If undirected, I will add both `(u -> v)` and `(v -> u)` to the adjacency list."*
2. **Negative edge weights:** *"Can edge weights be negative or zero? If all weights are non-negative, Dijkstra is optimal; if negative weights are possible, I need Bellman-Ford."*
3. **Self-loops and parallel edges:** *"Can the input contain self-loops (`u -> u`) or multiple parallel edges between the same pair of nodes? My adjacency list and stale-entry check handle both without extra deduping."*
4. **Disconnected components:** *"If some nodes are unreachable from the source, should I return `-1` or an infinity sentinel? For an MST problem, should I return `-1` when the graph is disconnected (`ComponentCount > 1`)?"*
5. **Weight overflow & scale:** *"What are the bounds on `V`, `E`, and individual edge weights? If cumulative path weights can exceed `2 * 10^9`, I will use 64-bit `long` in C# to prevent silent integer overflow."*

---

## Common Interview Confusions (And How to Avoid Them)

> [!WARNING]
> Interviewers frequently test whether you confuse **reachability**, **shortest path**, and **minimum spanning tree**. Keep these boundaries sharp:
> - **BFS is not for weighted shortest paths:** Unweighted BFS finds the fewest *hops*, not the lowest *cost*. Always reach for Dijkstra when edges carry non-negative weights.
> - **MST is not the same as a Shortest-Path Tree:** Minimizing total edge weight across all nodes can actually make the path between two specific nodes longer than Dijkstra's path.
> - **Dijkstra fails silently with negative weights:** Once a node is popped in Dijkstra, it is marked finalized. A negative edge downstream would invalidate that finalized distance.
> - **Floyd-Warshall blows up on large sparse graphs:** `O(V^3)` times out quickly when `V > 500`. For sparse graphs, run Dijkstra `V` times instead.
> - **Union-Find answers connectivity, not distance:** DSU tells you *whether* two nodes share a component, not how many hops or how much weight separates them.

---

## Complete Reference Implementations (C# & Python)

Below are complete, runnable implementations of the two highest-ROI building blocks from Week 09: **Dijkstra's Shortest Path** (with stale-entry skipping) and **Union-Find (DSU)** with path compression and union by size.

### C# (.NET 8/9)

```csharp
using System;
using System.Collections.Generic;

namespace Week09GraphAlgorithms
{
    public static class GraphPlaybookTemplates
    {
        /// <summary>
        /// Computes single-source shortest paths using Dijkstra's algorithm.
        /// Assumes all edge weights are non-negative.
        /// </summary>
        public static long[] Dijkstra(int nodeCount, List<(int To, int Weight)>[] graph, int source)
        {
            if (nodeCount <= 0)
            {
                throw new ArgumentOutOfRangeException(nameof(nodeCount), "Graph must have at least one node.");
            }
            if (source < 0 || source >= nodeCount)
            {
                throw new ArgumentOutOfRangeException(nameof(source), "Source node is out of bounds.");
            }

            // Use long.MaxValue to represent unreachable nodes and avoid integer overflow on relaxation.
            long[] dist = new long[nodeCount];
            Array.Fill(dist, long.MaxValue);
            dist[source] = 0;

            // Min-heap prioritized by cumulative path cost.
            var minHeap = new PriorityQueue<int, long>();
            minHeap.Enqueue(source, 0);

            while (minHeap.TryDequeue(out int current, out long currentDist))
            {
                // Stale-entry check: a shorter path to 'current' was already processed earlier.
                if (currentDist > dist[current])
                {
                    continue;
                }

                foreach (var (neighbor, weight) in graph[current])
                {
                    if (weight < 0)
                    {
                        throw new InvalidOperationException("Dijkstra does not support negative edge weights.");
                    }

                    long candidateDist = currentDist + weight;
                    if (candidateDist < dist[neighbor])
                    {
                        dist[neighbor] = candidateDist;
                        minHeap.Enqueue(neighbor, candidateDist);
                    }
                }
            }

            return dist;
        }
    }

    /// <summary>
    /// Disjoint Set Union (Union-Find) with Path Compression and Union by Size.
    /// </summary>
    public sealed class UnionFind
    {
        private readonly int[] _parent;
        private readonly int[] _size;

        public int ComponentCount { get; private set; }

        public UnionFind(int n)
        {
            if (n < 0)
            {
                throw new ArgumentOutOfRangeException(nameof(n), "Size cannot be negative.");
            }

            _parent = new int[n];
            _size = new int[n];
            ComponentCount = n;

            for (int i = 0; i < n; i++)
            {
                _parent[i] = i;
                _size[i] = 1;
            }
        }

        public int Find(int node)
        {
            // Iterative path compression avoids recursion stack overflow on deep chains.
            int root = node;
            while (root != _parent[root])
            {
                root = _parent[root];
            }

            while (node != root)
            {
                int next = _parent[node];
                _parent[node] = root;
                node = next;
            }

            return root;
        }

        public bool Union(int a, int b)
        {
            int rootA = Find(a);
            int rootB = Find(b);

            // Already in the same component; adding this edge would form a cycle.
            if (rootA == rootB)
            {
                return false;
            }

            // Attach the smaller tree under the larger tree to keep lookups flat.
            if (_size[rootA] < _size[rootB])
            {
                (rootA, rootB) = (rootB, rootA);
            }

            _parent[rootB] = rootA;
            _size[rootA] += _size[rootB];
            ComponentCount--;
            return true;
        }
    }
}
```

### Python (3.11+)

```python
import heapq
from typing import List, Tuple


def dijkstra(node_count: int, graph: List[List[Tuple[int, int]]], source: int) -> List[int]:
    """
    Computes single-source shortest paths using Dijkstra's algorithm.
    Returns a list of shortest distances where unreachable nodes return -1,
    and raises ValueError if any edge weight is negative.
    """
    if node_count <= 0:
        raise ValueError("Graph must have at least one node.")
    if not (0 <= source < node_count):
        raise ValueError("Source node is out of bounds.")

    dist: List[float] = [float("inf")] * node_count
    dist[source] = 0

    # Min-heap stores (cumulative_distance, node) tuples.
    min_heap: List[Tuple[int, int]] = [(0, source)]

    while min_heap:
        current_dist, current = heapq.heappop(min_heap)

        # Stale-entry check: skip outdated heap entries when a better path was already found.
        if current_dist > dist[current]:
            continue

        for neighbor, weight in graph[current]:
            if weight < 0:
                raise ValueError("Dijkstra does not support negative edge weights.")

            candidate_dist = current_dist + weight
            if candidate_dist < dist[neighbor]:
                dist[neighbor] = candidate_dist
                heapq.heappush(min_heap, (candidate_dist, neighbor))

    return [int(d) if d != float("inf") else -1 for d in dist]


class UnionFind:
    """
    Disjoint Set Union (Union-Find) with Path Compression and Union by Size.
    """

    def __init__(self, n: int) -> None:
        if n < 0:
            raise ValueError("Size cannot be negative.")
        self.parent: List[int] = list(range(n))
        self.size: List[int] = [1] * n
        self.component_count: int = n

    def find(self, node: int) -> int:
        # Iterative path compression prevents RecursionError on skewed trees.
        root = node
        while root != self.parent[root]:
            root = self.parent[root]

        while node != root:
            nxt = self.parent[node]
            self.parent[node] = root
            node = nxt

        return root

    def union(self, a: int, b: int) -> bool:
        root_a = self.find(a)
        root_b = self.find(b)

        # Same root means 'a' and 'b' are already connected; adding an edge creates a cycle.
        if root_a == root_b:
            return False

        # Attach smaller component under the larger component to keep tree depth near O(1).
        if self.size[root_a] < self.size[root_b]:
            root_a, root_b = root_b, root_a

        self.parent[root_b] = root_a
        self.size[root_a] += self.size[root_b]
        self.component_count -= 1
        return True
```

---

## Worked Visual Trace & Edge-Case Dry Run

### 4-Node Dijkstra Trace (Stale-Entry Skipping in Action)

Consider a 4-node directed graph (`0, 1, 2, 3`) starting at `source = 0` with edges:
- `0 -> 1` (weight `4`)
- `0 -> 2` (weight `1`)
- `2 -> 1` (weight `2`)
- `1 -> 3` (weight `1`)

Watch how node `1` gets pushed twice—first with cost `4`, then with a better cost `3`—and how the stale-entry check safely skips `(4, 1)` later:

| Step | Popped `(dist, node)` | Action & Relaxations | `dist` Array `[0, 1, 2, 3]` | Min-Heap After Step |
|---|---|---|---|---|
| Init | — | Initialize `dist[0] = 0`, push `(0, 0)` | `[0, inf, inf, inf]` | `[(0, 0)]` |
| 1 | `(0, 0)` | Relax `0 -> 1` (`4`) and `0 -> 2` (`1`) | `[0, 4, 1, inf]` | `[(1, 2), (4, 1)]` |
| 2 | `(1, 2)` | Relax `2 -> 1` (`1 + 2 = 3 < 4`), push `(3, 1)` | `[0, 3, 1, inf]` | `[(3, 1), (4, 1)]` |
| 3 | `(3, 1)` | Relax `1 -> 3` (`3 + 1 = 4 < inf`), push `(4, 3)` | `[0, 3, 1, 4]` | `[(4, 1), (4, 3)]` |
| 4 | `(4, 1)` | `4 > dist[1]` (`4 > 3`): **stale entry skipped** | `[0, 3, 1, 4]` | `[(4, 3)]` |
| 5 | `(4, 3)` | No outgoing edges from `3` | `[0, 3, 1, 4]` | `[]` (Done) |

### Edge-Case Dry Run

- **Disconnected nodes:** Suppose node `4` has no incoming edges from `source = 0`. It is never relaxed or pushed to the heap, so `dist[4]` stays `long.MaxValue` in C# and converts to `-1` in Python.
- **Single-node graph (`nodeCount = 1`, `source = 0`, no edges):** `dist` is initialized to `[0]`, `(0, 0)` is popped with zero neighbors, and the algorithm immediately returns `[0]`.
- **`int` overflow on cumulative weights:** If a path chains three edges of weight `1_000_000_000` (`10^9`), 32-bit `int` addition wraps around to a negative number and breaks heap ordering. Using `long` (`Int64`) in C# (and arbitrary-precision `int` in Python) prevents overflow.

---

## Study Order Inside This Folder

1. `Week_09_Day_01_Dijkstra_Single_Source_Shortest_Paths_Instructional.md`
2. `Week_09_Day_02_Bellman_Ford_Negative_Weights_Instructional.md`
3. `Week_09_Day_03_Floyd_Warshall_All_Pairs_Shortest_Paths_Instructional.md`
4. `Week_09_Day_04_Minimum_Spanning_Trees_Kruskal_Prim_Instructional.md`
5. `Week_09_Day_05_Union_Find_DSU_In_Depth_Instructional.md`
6. `Week_09_Extended_CSharp_Complete.md`
7. `Week_09_Extended_Python_Complete.md`
8. `Week_09_Visual_Concepts_Playbook_HYBRID.md`
9. `support files/`
10. `WEEK_09_START_HERE.md` for orientation and pacing

---

## Interview Checklist

- Can I distinguish Dijkstra vs. Bellman-Ford in one sentence based on edge-weight constraints?
- Can I explain why an MST minimizes total connectivity cost rather than source-to-target distance?
- Can I write Union-Find with path compression and union by size from memory?
- Can I justify whether an adjacency list or edge list fits my chosen algorithm?
- Can I articulate the exact time and space complexity for all five core topics?

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
