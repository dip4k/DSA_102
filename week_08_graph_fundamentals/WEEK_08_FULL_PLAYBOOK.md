# 🌐 Week 08 Full Playbook – Graph Fundamentals: Representations, BFS, DFS & Topological Sort

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
>
> 💡 **Instructor Note:** *This Comprehensive Playbook is your integrated guide to graph fundamentals. Use it to build rock-solid intuition, practice explaining your thought process out loud, and master clean C# and Python implementations.*

---

**Filename:** `WEEK_08_FULL_PLAYBOOK.md`  
**Phase:** C – Trees, Graphs & Dynamic Programming  
**Primary Goal:** Build strong intuition for graph models, representations, traversals (BFS & DFS), topological sort, connectivity, and strongly connected components.

---

## 🧭 How to Use This Playbook

This playbook is designed as your **week-long companion** for mastering graph fundamentals. You will get the most out of it by using it in three focused modes:

1. **🚀 Quick Revision (30–45 minutes)**  
   Skim the **Day headers**, **Pattern-Recognition Triggers**, and **Mermaid diagrams** to reactivate your mental models. Try answering the **Quick Quiz** questions mentally before checking any code.

2. **📚 Deep Learning (3–4 hours)**  
   For each day, read the **Real-World Engineering Problem** and trace every **Mermaid diagram** and **Markdown trace table** step by step. Only after you can explain *why* an algorithm works in plain English should you study the C# and Python implementations.

3. **🎯 Interview Prep (60–90 minutes)**  
   Practice the **"What to Say Out Loud"** talk tracks, review the **Clarifying Bounds & Edge Cases**, and drill the **Common Failure Modes** so you never fall into classic graph traps during a 45-minute FAANG interview.

> Guiding Principle: **First build intuition, then write code.** A clear mental model makes the code almost write itself.

---

## 🧩 Week 08 Overview – The Story of Graphs

This week answers four foundational questions about graphs:

1. **How do we model real-world problems as graphs efficiently?** (Day 1)
2. **How do we explore layer by layer to find shortest paths when every step costs the same?** (Day 2 – BFS)
3. **How do we explore deeply, detect cycles, and order dependent tasks?** (Day 3 – DFS & Topological Sort)
4. **How do we uncover global structure: islands, two-team splits, and mutual dependencies?** (Days 4 & 5)

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    classDef step fill:#e1f5fe,stroke:#0288d1,stroke-width:2px,color:#01579b
    D1["📦 Day 1<br/>Models & Representations"]:::step --> D2["🌊 Day 2<br/>BFS & Shortest Path"]:::step
    D2 --> D3["⚡ Day 3<br/>DFS & Topo Sort"]:::step
    D3 --> D4["🏝️ Day 4<br/>Connectivity & Bipartite"]:::step
    D4 --> D5["♻️ Day 5<br/>SCCs (Advanced)"]:::step
```

Everything you will learn later in the course—Dijkstra's algorithm, Minimum Spanning Trees, and Dynamic Programming on DAGs—builds directly on these five days.

---

## 📅 Day 1 – Graph Models & Representations

### 1.1 Concept Overview 🌳

Before writing a single line of graph traversal code, you need to decide *what* the nodes and edges represent and *how* to store them in memory. Every graph problem boils down to four modeling choices:

- **Directionality:** Are relationships symmetric (**Undirected**, like mutual friendships) or one-way (**Directed**, like task dependencies or one-way streets)?
- **Edge Weights:** Does every hop cost the same (**Unweighted**), or do edges carry costs like travel time or latency (**Weighted**)?
- **Storage Representation:** Should we store neighbors per node (**Adjacency List**), a full grid of pairs (**Adjacency Matrix**), or a flat list of connections (**Edge List**)?
- **Explicit vs. Implicit:** Should we build the graph in memory upfront, or compute neighbors on the fly (like moving up, down, left, or right in a 2D grid)?

### 1.2 Real-World Engineering Problem 🎛️

Imagine you are designing the routing backend for a ride-hailing app in a major city. Every intersection is a **node**, and every road segment between intersections is an **edge**. Some streets are two-way (**undirected**), while others are one-way (**directed**). Because traffic varies, each road also carries a travel-time cost (**weighted**).

If you pick the wrong representation for a city with `1,000,000` intersections (where each intersection only connects to `3` or `4` roads):

- An **Adjacency Matrix** would require `10^6 * 10^6 = 10^12` cells—terabytes of wasted memory for mostly zeros.
- Scanning a full row of `1,000,000` entries just to find `4` neighboring roads would make every traversal painfully slow.

Choosing the right representation is the difference between a solution that times out or runs out of memory and one that runs in milliseconds.

### 1.3 Naive -> Bottleneck -> Pattern Pivot & Talk Track 🎙️

- **Naive Approach:** Store a flat list of all edges and scan the entire edge list every time you need the neighbors of node `u`. That takes `O(E)` per lookup, turning a simple traversal into `O(V * E)`.
- **Bottleneck:** Repeatedly scanning irrelevant edges that do not even touch `u`.
- **Pattern Pivot:** Group edges by their starting node in an **Adjacency List** (`O(V + E)` space, `O(degree(u))` neighbor lookup) for sparse graphs, or use an **Adjacency Matrix** (`O(V^2)` space, `O(1)` edge-existence check) only when the graph is dense (`E` close to `V^2`) or `V` is small (`V <= 1000`).

> **What to Say Out Loud in an Interview:**
> *"Before I model this as a graph, let me clarify a few constraints: are the edges directed or undirected, can there be self-loops or parallel edges, and what is the maximum number of vertices `V` and edges `E`? Since `V` can be up to `10^5` and `E` is sparse, an Adjacency Matrix would take `O(V^2)` memory and overflow. I will use an Adjacency List, which takes `O(V + E)` space and lets us iterate over each node's neighbors directly."*

### 1.4 Visual: Graph Types & Three Core Representations 🧱

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    classDef nodeStyle fill:#e1f5fe,stroke:#0288d1,stroke-width:2px,color:#01579b
    subgraph Undirected["🤝 Undirected"]
        UA["A"]:::nodeStyle --- UB["B"]:::nodeStyle
    end
    subgraph Directed["➡️ Directed"]
        DA["A"]:::nodeStyle --> DB["B"]:::nodeStyle
    end
    subgraph Weighted["⚖️ Directed Weighted"]
        WA["A"]:::nodeStyle -->|"5"| WB["B"]:::nodeStyle
        WA -->|"2"| WC["C"]:::nodeStyle
    end
```

Consider this small undirected graph with `4` vertices (`0` through `3`) and `5` edges:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
graph LR
    classDef n fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
    N0["0"]:::n --- N1["1"]:::n
    N0 --- N2["2"]:::n
    N1 --- N2
    N1 --- N3["3"]:::n
    N2 --- N3
```

Here is how the exact same graph looks in all three representations:

1. **Adjacency List** (`O(V + E)` space — best for sparse graphs and BFS/DFS):
   - `0 -> [1, 2]`
   - `1 -> [0, 2, 3]`
   - `2 -> [0, 1, 3]`
   - `3 -> [1, 2]`

2. **Adjacency Matrix** (`O(V^2)` space — `matrix[i][j] = 1` if edge `(i, j)` exists, else `0`):

   | Node | 0 | 1 | 2 | 3 |
   | --- | --- | --- | --- | --- |
   | **0** | 0 | 1 | 1 | 0 |
   | **1** | 1 | 0 | 1 | 1 |
   | **2** | 1 | 1 | 0 | 1 |
   | **3** | 0 | 1 | 1 | 0 |

3. **Edge List** (`O(E)` space — ideal for sorting edges in Kruskal's MST or building other representations):
   - `[(0, 1), (0, 2), (1, 2), (1, 3), (2, 3)]`

### 1.5 Implicit Graphs: Grids & State Spaces 🧩

You do not always need to build an explicit adjacency list. In a 2D grid problem (like counting islands or finding the shortest path in a maze), the grid *is* the graph:

| (r, c) | Col 0 | Col 1 | Col 2 | Col 3 |
| --- | --- | --- | --- | --- |
| **Row 0** | `(0, 0)` | `(0, 1)` | `(0, 2)` | `(0, 3)` |
| **Row 1** | `(1, 0)` | `(1, 1)` | `(1, 2)` | `(1, 3)` |
| **Row 2** | `(2, 0)` | `(2, 1)` | `(2, 2)` | `(2, 3)` |
| **Row 3** | `(3, 0)` | `(3, 1)` | `(3, 2)` | `(3, 3)` |

- **Nodes:** Each valid cell `(r, c)`.
- **Edges:** Computed on the fly using a 4-direction offset array `[(0, 1), (0, -1), (1, 0), (-1, 0)]`, checking that the neighbor stays within `[0, rows)` and `[0, cols)`.

### 1.6 C# & Python Implementations: Adjacency List vs. Adjacency Matrix 💻

Here is how to construct both an **Adjacency List** and an **Adjacency Matrix** from an edge list, complete with bounds validation and support for directed vs. undirected edges.

**C# (.NET 8/9)**
```csharp
using System;
using System.Collections.Generic;

public class GraphRepresentations
{
    private readonly int _n;
    private readonly bool _isDirected;
    public List<int>[] AdjList { get; }
    public int[,] AdjMatrix { get; }

    public GraphRepresentations(int n, bool isDirected = false)
    {
        if (n < 0)
            throw new ArgumentOutOfRangeException(nameof(n), "Vertex count must be non-negative.");

        _n = n;
        _isDirected = isDirected;
        AdjList = new List<int>[n];
        for (int i = 0; i < n; i++)
            AdjList[i] = new List<int>();

        // Only allocate O(V^2) matrix when V is small enough to fit comfortably in memory
        AdjMatrix = new int[n, n];
    }

    public void AddEdge(int u, int v)
    {
        if (u < 0 || u >= _n || v < 0 || v >= _n)
            throw new ArgumentOutOfRangeException($"Edge ({u}, {v}) is out of bounds for {_n} vertices.");

        AdjList[u].Add(v);
        AdjMatrix[u, v] = 1;

        if (!_isDirected && u != v) // Avoid duplicating self-loops in undirected adjacency lists
        {
            AdjList[v].Add(u);
            AdjMatrix[v, u] = 1;
        }
    }

    public bool HasEdgeMatrix(int u, int v)
    {
        if (u < 0 || u >= _n || v < 0 || v >= _n)
            return false;
        return AdjMatrix[u, v] == 1; // O(1) lookup
    }
}
```

**Python (3.11+)**
```python
class GraphRepresentations:
    def __init__(self, n: int, is_directed: bool = False) -> None:
        if n < 0:
            raise ValueError("Vertex count must be non-negative.")

        self.n = n
        self.is_directed = is_directed
        self.adj_list: list[list[int]] = [[] for _ in range(n)]
        # Only allocate O(V^2) matrix when V is small enough to fit comfortably in memory
        self.adj_matrix: list[list[int]] = [[0] * n for _ in range(n)]

    def add_edge(self, u: int, v: int) -> None:
        if not (0 <= u < self.n and 0 <= v < self.n):
            raise ValueError(f"Edge ({u}, {v}) is out of bounds for {self.n} vertices.")

        self.adj_list[u].append(v)
        self.adj_matrix[u][v] = 1

        if not self.is_directed and u != v:  # Avoid duplicating self-loops in undirected lists
            self.adj_list[v].append(u)
            self.adj_matrix[v][u] = 1

    def has_edge_matrix(self, u: int, v: int) -> bool:
        if not (0 <= u < self.n and 0 <= v < self.n):
            return False
        return self.adj_matrix[u][v] == 1  # O(1) lookup
```

### 1.7 Edge-Case Dry Run & Common Failure Modes ⚠️

- **Edge Cases to Check:** Empty graph (`V = 0`), single isolated node (`V = 1, E = 0`), self-loops (`u == v`), parallel edges (multiple edges between the same `u` and `v`), and 1-indexed input (remember to convert `u - 1` or allocate `n + 1`).
- **Failure Mode 1 – Using an Adjacency Matrix for a large sparse graph:** If `V = 10^5`, an `int[V, V]` matrix tries to allocate ~40 GB of RAM. Always default to an Adjacency List unless `V` is tiny or the graph is dense.
- **Failure Mode 2 – Treating directed relationships as undirected:** Dependency graphs, follower graphs, and prerequisite chains are one-way. Always verify symmetry before adding the reverse edge `v -> u`.
- **Failure Mode 3 – Materializing an explicit graph for a 2D grid:** Building an adjacency list for a `1000 x 1000` grid wastes time and memory. Generate the 4 neighbors dynamically inside your traversal.

### 1.8 Day 1 Quick Quiz ❓

1. You are given a social network with 1 billion users and an average of 50 friends per user. Which representation should you use for traversals, and why?
2. When is an Adjacency Matrix more convenient than an Adjacency List, even though it uses `O(V^2)` space?
3. Name two real-world problems that form **implicit graphs** where you compute neighbors on the fly.

---

## 📅 Day 2 – Breadth-First Search (BFS)

### 2.1 Concept Overview & Pattern Trigger 🎯

Breadth-First Search explores a graph in expanding **ripples** (distance layers). Think of dropping a pebble into a still pond: the wave reaches every point at distance `1` before it touches anything at distance `2`, and every point at distance `2` before anything at distance `3`.

- **Pattern-Recognition Trigger:** Whenever a problem asks for the **shortest path**, **minimum number of steps/moves**, or **nearest target** in an **unweighted** graph (or a grid where every move costs `1`), reach for **BFS** immediately.

### 2.2 Real-World Engineering Problem 🚍

Your team is building **friend suggestions** for a social network. You want to show "friends-of-friends" up to 2 or 3 hops away. Because every friendship counts as `1` hop, the graph is **unweighted**. BFS naturally discovers all distance-1 friends first, then distance-2 friends, then distance-3 friends, and lets you stop cleanly as soon as you finish layer `3`.

### 2.3 Naive -> Bottleneck -> Pattern Pivot & Talk Track 🎙️

- **Naive Approach:** Use DFS to try every possible simple path from `source` to `target` and take the minimum length. On a graph with cycles or many branches, the number of paths can be exponential!
- **Bottleneck:** DFS dives deep down one arbitrary path without knowing if a much shorter path exists right next to the start node, forcing you to explore exponentially many paths or revisit nodes repeatedly.
- **Pattern Pivot:** Use a **FIFO Queue** so nodes are processed strictly in increasing order of distance from `source`. The very first time BFS reaches `target`, you are guaranteed to have found a shortest path, so each node only needs to be visited **once** (`O(V + E)`).

> **What to Say Out Loud in an Interview:**
> *"Since every edge has an equal weight of 1, I will use Breadth-First Search with a queue. By marking nodes as visited the moment I enqueue them—not when I dequeue them—I ensure each node enters the queue at most once and its distance is locked in on its first discovery. I will also maintain a `parent` array so we can reconstruct the exact shortest path in `O(V)` time."*

### 2.4 Visual & Step-by-Step Trace: BFS Layers 🎯

Consider this unweighted, undirected graph:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
graph LR
    classDef nodeStyle fill:#e1f5fe,stroke:#0288d1,stroke-width:2px,color:#01579b
    N0["0 (d=0)"]:::nodeStyle --- N1["1 (d=1)"]:::nodeStyle
    N1 --- N2["2 (d=2)"]:::nodeStyle
    N0 --- N3["3 (d=1)"]:::nodeStyle
    N3 --- N4["4 (d=2)"]:::nodeStyle
    N2 --- N4
    N4 --- N5["5 (d=3)"]:::nodeStyle
```

Let's trace BFS starting from `source = 0`:

| Step | Dequeued | Neighbors Checked | Newly Enqueued (Parent) | Queue After Step | `dist` State (`0..5`) |
| --- | --- | --- | --- | --- | --- |
| **Init** | — | — | `0 (parent = -1)` | `[0]` | `[0, INF, INF, INF, INF, INF]` |
| **1** | `0` | `1, 3` | `1 (0), 3 (0)` | `[1, 3]` | `[0, 1, INF, 1, INF, INF]` |
| **2** | `1` | `0 (seen), 2` | `2 (1)` | `[3, 2]` | `[0, 1, 2, 1, INF, INF]` |
| **3** | `3` | `0 (seen), 4` | `4 (3)` | `[2, 4]` | `[0, 1, 2, 1, 2, INF]` |
| **4** | `2` | `1 (seen), 4 (seen)` | — | `[4]` | `[0, 1, 2, 1, 2, INF]` |
| **5** | `4` | `2 (seen), 3 (seen), 5` | `5 (4)` | `[5]` | `[0, 1, 2, 1, 2, 3]` |
| **6** | `5` | `4 (seen)` | — | `[]` (Done) | `[0, 1, 2, 1, 2, 3]` |

Notice the distance layers: **Layer 0** is `{0}`, **Layer 1** is `{1, 3}`, **Layer 2** is `{2, 4}`, and **Layer 3** is `{5}`.

### 2.5 Shortest Path Reconstruction (Parent Pointers) 🧭

Whenever BFS discovers a new neighbor `v` from `u`, we record `parent[v] = u`. To recover the shortest path from `source` to `target`:

1. **Step 1:** Check if `target` was reached (`dist[target] != INF`). If not, return an empty path `[]`.
2. **Step 2:** Start at `curr = target` and walk backward using `curr = parent[curr]` until `curr == -1` (which happens right after visiting `source`).
3. **Step 3:** Reverse the collected list to get the forward path from `source` to `target`.

Tracing `0` to `5` in the table above: `5 -> parent[5]=4 -> parent[4]=3 -> parent[3]=0 -> -1`. Reversing gives `[0, 3, 4, 5]`.

### 2.6 C# & Python Implementations: BFS & Path Reconstruction 💻

**C# (.NET 8/9)**
```csharp
using System;
using System.Collections.Generic;

public class BfsShortestPath
{
    private readonly List<int>[] _adj;

    public BfsShortestPath(int n)
    {
        if (n < 0)
            throw new ArgumentOutOfRangeException(nameof(n), "Vertex count must be non-negative.");

        _adj = new List<int>[n];
        for (int i = 0; i < n; i++)
            _adj[i] = new List<int>();
    }

    public void AddEdge(int u, int v)
    {
        if (u < 0 || u >= _adj.Length || v < 0 || v >= _adj.Length)
            throw new ArgumentOutOfRangeException($"Edge ({u}, {v}) is out of bounds for {_adj.Length} vertices.");

        _adj[u].Add(v);
        if (u != v) // Avoid duplicating self-loops
            _adj[v].Add(u);
    }

    public (int[] dist, int[] parent) RunBfs(int source)
    {
        int n = _adj.Length;
        if (source < 0 || source >= n)
            throw new ArgumentOutOfRangeException(nameof(source), "Source vertex is out of bounds.");

        var dist = new int[n];
        var parent = new int[n];
        var visited = new bool[n];

        Array.Fill(dist, int.MaxValue);
        Array.Fill(parent, -1);

        var queue = new Queue<int>();
        queue.Enqueue(source);
        visited[source] = true; // Mark visited on enqueue to prevent duplicate queue entries
        dist[source] = 0;

        while (queue.Count > 0)
        {
            int u = queue.Dequeue();
            foreach (int v in _adj[u])
            {
                if (!visited[v])
                {
                    visited[v] = true;
                    dist[v] = dist[u] + 1;
                    parent[v] = u;
                    queue.Enqueue(v);
                }
            }
        }

        return (dist, parent);
    }

    public List<int> GetShortestPath(int source, int target)
    {
        int n = _adj.Length;
        if (target < 0 || target >= n)
            throw new ArgumentOutOfRangeException(nameof(target), "Target vertex is out of bounds.");

        var (dist, parent) = RunBfs(source);
        var path = new List<int>();

        // Unreachable target
        if (dist[target] == int.MaxValue)
            return path;

        for (int curr = target; curr != -1; curr = parent[curr])
            path.Add(curr);

        path.Reverse();
        return path;
    }
}
```

**Python (3.11+)**
```python
from collections import deque
import math


class BfsShortestPath:
    def __init__(self, n: int) -> None:
        if n < 0:
            raise ValueError("Vertex count must be non-negative.")
        self.n = n
        self.adj: list[list[int]] = [[] for _ in range(n)]

    def add_edge(self, u: int, v: int) -> None:
        if not (0 <= u < self.n and 0 <= v < self.n):
            raise ValueError(f"Edge ({u}, {v}) is out of bounds for {self.n} vertices.")

        self.adj[u].append(v)
        if u != v:  # Avoid duplicating self-loops
            self.adj[v].append(u)

    def run_bfs(self, source: int) -> tuple[list[int | float], list[int]]:
        if not (0 <= source < self.n):
            raise ValueError(f"Source {source} out of range [0, {self.n}).")

        dist: list[int | float] = [math.inf] * self.n
        parent: list[int] = [-1] * self.n
        visited: list[bool] = [False] * self.n

        queue: deque[int] = deque([source])
        visited[source] = True  # Mark visited on enqueue to prevent duplicate queue entries
        dist[source] = 0

        while queue:
            u = queue.popleft()
            for v in self.adj[u]:
                if not visited[v]:
                    visited[v] = True
                    dist[v] = dist[u] + 1
                    parent[v] = u
                    queue.append(v)

        return dist, parent

    def get_shortest_path(self, source: int, target: int) -> list[int]:
        if not (0 <= target < self.n):
            raise ValueError(f"Target {target} out of range [0, {self.n}).")

        dist, parent = self.run_bfs(source)
        if dist[target] == math.inf:
            return []  # Target is unreachable from source

        path: list[int] = []
        curr = target
        while curr != -1:
            path.append(curr)
            curr = parent[curr]

        path.reverse()
        return path
```

### 2.7 Edge-Case Dry Run & Common Failure Modes ⚠️

- **Edge Cases to Check:**
  - `source == target`: `dist[source]` is `0`, `parent[source]` is `-1`, and `GetShortestPath` returns `[source]`.
  - Disconnected `target`: `dist[target]` remains `INF`, and `GetShortestPath` returns `[]`.
  - Self-loop `(u, u)`: Since `u` is already marked visited, the self-loop is safely ignored.
- **Failure Mode 1 – Marking visited on dequeue instead of enqueue:** Nodes get pushed into the queue multiple times by different neighbors, causing `O(V^2)` blowups or MLE. Always mark `visited[v] = true` right before `queue.Enqueue(v)`.
- **Failure Mode 2 – Using BFS on weighted graphs:** BFS minimizes the *number of edges*, not the *sum of edge weights*. For non-negative weights, use Dijkstra's algorithm (Week 9).

### 2.8 Day 2 Quick Quiz ❓

1. Why does BFS guarantee shortest paths in an unweighted graph? Use the layer concept in your answer.
2. How would you modify BFS to count the *number* of distinct shortest paths from `source` to every other node?
3. In a social network, why is it smart to stop BFS after depth 2 or 3?

---

## 📅 Day 3 – Depth-First Search (DFS) & Topological Sort

### 3.1 Concept Overview & Pattern Trigger 🎯

While BFS expands outward like ripples in a pond, **Depth-First Search (DFS)** commits to one path and follows it as deep as possible until it hits a dead end, then backtracks to try the next branch.

- **Pattern-Recognition Triggers:**
  - Need to explore all reachable states, detect cycles in a directed graph, or test path existence? Use **DFS**.
  - Need to order tasks, courses, or build targets when `A` must happen before `B`? Use **Topological Sort** (either **DFS Post-Order** or **Kahn's BFS Algorithm**).

### 3.2 Real-World Engineering Problem 📦

You are designing a **build system** (like MSBuild, Bazel, or npm) for a large monorepo. Module `B` depends on library `A`, and test suite `C` depends on `B`. You need to output a valid compilation order so every dependency is built before anything that imports it. Just as importantly, if a developer accidentally introduces a circular dependency (`A -> B -> A`), your build system must **detect the cycle** and fail loudly instead of hanging forever.

### 3.3 Naive -> Bottleneck -> Pattern Pivot & Talk Track 🎙️

- **Naive Approach:** Repeatedly scan all modules to find one whose dependencies are all already built, build it, and repeat. Scanning `V` nodes and `E` edges in each of `V` rounds takes `O(V * (V + E))`.
- **Bottleneck:** Re-scanning every remaining vertex from scratch after building just one module.
- **Pattern Pivot:**
  - **Kahn's Algorithm:** Track each node's `inDegree` (number of unmet prerequisites). Put all `0`-in-degree nodes in a queue, and whenever you build a node, decrement its dependents' `inDegree` in `O(1)` per edge—achieving `O(V + E)` total time.
  - **3-Color DFS:** Run DFS with `Unvisited`, `Visiting` (currently on the recursion stack), and `Visited` states. If you ever see an edge to a `Visiting` node, you found a cycle! Otherwise, appending nodes as they *finish* and reversing the list gives a valid topological order in `O(V + E)`.

> **What to Say Out Loud in an Interview:**
> *"This is a dependency-ordering problem on a directed graph, which calls for Topological Sort. I can solve it in `O(V + E)` time using either Kahn's algorithm (BFS with in-degrees) or 3-color DFS. Kahn's is iterative, avoids recursion-stack overflow on deep graphs, and naturally detects cycles if fewer than `V` nodes are processed. Let's also make sure we handle disconnected components and return an empty list if a cycle exists."*

### 3.4 Visual: DFS Edge Types & Cycle Detection 🧱

In a directed graph, DFS classifies edges based on the target node's state:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    classDef vis fill:#fff9c4,stroke:#f57f17,stroke-width:2px,color:#e65100
    classDef done fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
    N1["1 (Visiting)"]:::vis -->|"Tree Edge"| N2["2 (Visiting)"]:::vis
    N2 -->|"Tree Edge"| N4["4 (Visited)"]:::done
    N2 -.->|"Back Edge = CYCLE!"| N1
```

Using a **3-color state** prevents false positives in directed graphs:
- **0 (`Unvisited` / White):** Never seen yet.
- **1 (`Visiting` / Gray):** Currently on the active recursion path. Hitting a `Visiting` node means we looped back to an ancestor—a **cycle**!
- **2 (`Visited` / Black):** Completely finished (all descendants explored). Hitting a `Visited` node is just a harmless **cross** or **forward** edge, *not* a cycle.

### 3.5 Visual: DFS-Based Topological Sort vs. Kahn's Algorithm 🧮

Consider this DAG where `1` must run before `2` and `3`, and both `2` and `3` must run before `4`:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    classDef n fill:#e1f5fe,stroke:#0288d1,stroke-width:2px,color:#01579b
    N1["1 (in=0)"]:::n --> N2["2 (in=1)"]:::n
    N1 --> N3["3 (in=1)"]:::n
    N2 --> N4["4 (in=2)"]:::n
    N3 --> N4
```

- **DFS Post-Order Method:** Every time a node finishes (all its downstream dependents are already placed), append it to `result`. Reversing `result` puts prerequisites before dependents: `[1, 3, 2, 4]` or `[1, 2, 3, 4]`.
- **Kahn's Algorithm (In-Degree BFS) Trace:**

| Step | Popped Node | Decremented Neighbors | Newly Ready (`inDegree == 0`) | Queue After Step | Topo Order So Far |
| --- | --- | --- | --- | --- | --- |
| **Init** | — | — | `1` (starts at `0`) | `[1]` | `[]` |
| **1** | `1` | `in[2]=0`, `in[3]=0` | `2, 3` | `[2, 3]` | `[1]` |
| **2** | `2` | `in[4]=1` | — | `[3]` | `[1, 2]` |
| **3** | `3` | `in[4]=0` | `4` | `[4]` | `[1, 2, 3]` |
| **4** | `4` | — | — | `[]` (Done) | `[1, 2, 3, 4]` |

Because `4 == V` nodes were processed, no cycle exists and `[1, 2, 3, 4]` is a valid topological order.

### 3.6 C# & Python Implementations: 3-Color DFS Topo Sort & Kahn's Algorithm 💻

Both implementations detect cycles cleanly and return an empty list `[]` if the graph is not a DAG.

**C# (.NET 8/9)**
```csharp
using System;
using System.Collections.Generic;

public class TopologicalSortAlgorithms
{
    private enum State { Unvisited = 0, Visiting = 1, Visited = 2 }

    private readonly List<int>[] _adj;
    private readonly int[] _inDegree;

    public TopologicalSortAlgorithms(int n)
    {
        if (n < 0)
            throw new ArgumentOutOfRangeException(nameof(n), "Vertex count must be non-negative.");

        _adj = new List<int>[n];
        _inDegree = new int[n];
        for (int i = 0; i < n; i++)
            _adj[i] = new List<int>();
    }

    public void AddEdge(int u, int v)
    {
        if (u < 0 || u >= _adj.Length || v < 0 || v >= _adj.Length)
            throw new ArgumentOutOfRangeException($"Edge ({u}, {v}) is out of bounds for {_adj.Length} vertices.");

        // Directed: u must come before v
        _adj[u].Add(v);
        _inDegree[v]++;
    }

    // 1. 3-Color DFS Topological Sort (returns empty list if a cycle is detected)
    public List<int> DfsTopoSort()
    {
        int n = _adj.Length;
        var state = new State[n];
        var result = new List<int>();

        bool HasCycleDfs(int u)
        {
            state[u] = State.Visiting; // Currently on the active recursion stack
            foreach (int v in _adj[u])
            {
                if (state[v] == State.Visiting)
                    return true; // Back edge found -> cycle!

                if (state[v] == State.Unvisited && HasCycleDfs(v))
                    return true;
            }

            state[u] = State.Visited; // All dependents finished; safe to record post-order
            result.Add(u);
            return false;
        }

        for (int i = 0; i < n; i++)
        {
            if (state[i] == State.Unvisited && HasCycleDfs(i))
                return new List<int>(); // Cycle detected: no valid topological order exists
        }

        result.Reverse();
        return result;
    }

    // 2. Kahn's Algorithm (BFS with in-degrees; returns empty list if a cycle is detected)
    public List<int> KahnTopoSort()
    {
        int n = _adj.Length;
        var inDeg = (int[])_inDegree.Clone(); // Clone so we don't mutate graph state
        var queue = new Queue<int>();

        for (int i = 0; i < n; i++)
        {
            if (inDeg[i] == 0)
                queue.Enqueue(i);
        }

        var order = new List<int>(n);
        while (queue.Count > 0)
        {
            int u = queue.Dequeue();
            order.Add(u);

            foreach (int v in _adj[u])
            {
                inDeg[v]--;
                if (inDeg[v] == 0)
                    queue.Enqueue(v);
            }
        }

        // If fewer than n nodes were processed, the remaining nodes are trapped in a cycle
        return order.Count == n ? order : new List<int>();
    }
}
```

**Python (3.11+)**
```python
from collections import deque


class TopologicalSortAlgorithms:
    UNVISITED = 0
    VISITING = 1
    VISITED = 2

    def __init__(self, n: int) -> None:
        if n < 0:
            raise ValueError("Vertex count must be non-negative.")
        self.n = n
        self.adj: list[list[int]] = [[] for _ in range(n)]
        self.in_degree: list[int] = [0] * n

    def add_edge(self, u: int, v: int) -> None:
        if not (0 <= u < self.n and 0 <= v < self.n):
            raise ValueError(f"Edge ({u}, {v}) is out of bounds for {self.n} vertices.")

        # Directed: u must come before v
        self.adj[u].append(v)
        self.in_degree[v] += 1

    def dfs_topo_sort(self) -> list[int]:
        """3-color DFS topological sort. Returns [] if a cycle exists."""
        state = [self.UNVISITED] * self.n
        result: list[int] = []

        def has_cycle_dfs(u: int) -> bool:
            state[u] = self.VISITING  # Currently on the active recursion stack
            for v in self.adj[u]:
                if state[v] == self.VISITING:
                    return True  # Back edge found -> cycle!
                if state[v] == self.UNVISITED and has_cycle_dfs(v):
                    return True

            state[u] = self.VISITED  # All dependents finished; record post-order
            result.append(u)
            return False

        for i in range(self.n):
            if state[i] == self.UNVISITED and has_cycle_dfs(i):
                return []  # Cycle detected: no valid topological order exists

        result.reverse()
        return result

    def kahn_topo_sort(self) -> list[int]:
        """Kahn's BFS-based topological sort. Returns [] if a cycle exists."""
        in_deg = self.in_degree.copy()  # Copy so we don't mutate graph state
        queue: deque[int] = deque(i for i in range(self.n) if in_deg[i] == 0)
        order: list[int] = []

        while queue:
            u = queue.popleft()
            order.append(u)

            for v in self.adj[u]:
                in_deg[v] -= 1
                if in_deg[v] == 0:
                    queue.append(v)

        # If fewer than n nodes were processed, remaining nodes are trapped in a cycle
        return order if len(order) == self.n else []
```

### 3.7 Edge-Case Dry Run & Common Failure Modes ⚠️

- **Edge Cases to Check:**
  - Empty graph (`V = 0`): Both algorithms immediately return `[]`.
  - Disconnected DAG (e.g., `0 -> 1` and `2 -> 3`): The outer `for` loop in DFS and the initial `inDegree == 0` scan in Kahn's ensure all components are included.
  - Self-loop `(u, u)`: In 3-color DFS, `u` sees itself while `state[u] == Visiting` and immediately detects a cycle. In Kahn's, `inDegree[u] >= 1`, so `u` is never enqueued and `order.Count < n`.
- **Failure Mode 1 – Using a 2-state `bool[] visited` for directed topo sort:** A 2-state array cannot tell the difference between a harmless cross edge and a dangerous back edge, causing it to silently return an invalid order when a cycle exists. Always use 3 colors.
- **Failure Mode 2 – Recording DFS pre-order instead of reversed post-order:** Pre-order visits a node *before* finishing its children, which fails when a node has multiple incoming prerequisites (diamond dependency).

### 3.8 Day 3 Quick Quiz ❓

1. Why does reversing the DFS finishing order produce a valid topological sort in a DAG?
2. How does Kahn's algorithm guarantee cycle detection without needing a recursion stack?
3. When would you prefer Kahn's algorithm over DFS topological sort in production?

---

## 📅 Day 4 – Connectivity & Bipartite Graphs

### 4.1 Concept Overview & Pattern Triggers 🎯

Undirected graphs naturally break apart into isolated groups (**Connected Components**), and sometimes we need to test whether a graph can be split into two opposing teams with no internal conflicts (**Bipartite Graphs**).

- **Pattern-Recognition Triggers:**
  - *"How many islands / clusters / friend groups are there?"* -> **Connected Components** via BFS/DFS outer loop.
  - *"Can we split these nodes into two groups so every edge crosses between groups?"* -> **Bipartite 2-Coloring** via BFS/DFS.
  - *"Edges are arriving dynamically, and we need to merge groups or ask if `u` and `v` are connected."* -> **Union-Find (Disjoint Set Union / DSU)**.

### 4.2 Naive -> Bottleneck -> Pattern Pivot & Talk Track 🎙️

- **Naive Approach (Dynamic Connectivity):** Every time a new edge `(u, v)` arrives and someone asks *"Are `u` and `v` connected?"*, run a fresh BFS/DFS from `u`. Answering `Q` queries costs `O(Q * (V + E))`.
- **Bottleneck:** Re-traversing the entire component from scratch for every query.
- **Pattern Pivot:** Maintain a **Union-Find (DSU)** structure with **path compression** and **union by rank/size**. Each `Find` and `Union` runs in effectively `O(1)` amortized time (`O(alpha(V))`), turning `Q` queries into `O(Q)` total time.

> **What to Say Out Loud in an Interview:**
> *"Because the graph may be disconnected, I will wrap my BFS/DFS in an outer loop over all `V` vertices so we don't miss isolated components. For the bipartite check, I will assign alternating colors `0` and `1` as I traverse; if I ever encounter an edge where both endpoints share the same color, we have an odd-length cycle and can return `false` immediately."*

### 4.3 Visual: Connected Components as Islands 🏝️

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TB
    classDef c1 fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
    classDef c2 fill:#e1f5fe,stroke:#0288d1,stroke-width:2px,color:#01579b
    classDef c3 fill:#fff3e0,stroke:#e65100,stroke-width:2px,color:#bf360c

    subgraph Comp1["🏝️ Component 1"]
        A["A"]:::c1 --- B["B"]:::c1
        A --- C["C"]:::c1
        B --- D["D"]:::c1
        C --- D
    end

    subgraph Comp2["🏝️ Component 2"]
        E["E"]:::c2 --- F["F"]:::c2
    end

    subgraph Comp3["🏝️ Component 3 (Isolated)"]
        G["G"]:::c3
        H["H"]:::c3
    end
```

By looping `for i in 0..V-1` and starting a BFS/DFS whenever `visited[i]` is false, we discover `{A, B, C, D}`, then `{E, F}`, then `{G}`, then `{H}`—finding `4` components in a single `O(V + E)` pass.

### 4.4 Visual: Bipartite Graph & Odd Cycle ⚖️

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    classDef redNode fill:#ffebee,stroke:#c62828,stroke-width:2px,color:#b71c1c
    classDef blueNode fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1

    subgraph Bipartite["✅ Bipartite (2-Colorable)"]
        direction TB
        U1["u1 (🔴)"]:::redNode --- V1["v1 (🔵)"]:::blueNode
        U2["u2 (🔴)"]:::redNode --- V1
        U2 --- V2["v2 (🔵)"]:::blueNode
    end

    subgraph OddCycle["❌ Non-Bipartite (Odd Cycle)"]
        direction TB
        N1["1 (🔴)"]:::redNode --- N2["2 (🔵)"]:::blueNode
        N2 --- N3["3 (🔴)"]:::redNode
        N3 -.-|"Conflict!"| N1
    end
```

A graph is bipartite **if and only if** it contains **no odd-length cycles**. Even-length cycles (like a 4-node square) *are* bipartite because colors alternate cleanly (`Red -> Blue -> Red -> Blue`).

### 4.5 Visual: Grid Connectivity (Islands) 🌊

In a binary grid where `1` is land and `0` is water, each `1` cell is a vertex connected to its 4-directional land neighbors:

| Row \ Col | 0 | 1 | 2 | 3 |
| --- | --- | --- | --- | --- |
| **0** | **1** | **1** | 0 | 0 |
| **1** | **1** | 0 | 0 | **1** |
| **2** | 0 | 0 | **1** | **1** |
| **3** | 0 | 0 | 0 | 0 |
| **4** | **1** | **1** | 0 | 0 |

Scanning row by row and running flood-fill (BFS or DFS) from each unvisited `1` (marking visited cells as `0` or in a `visited` set) reveals **3 distinct islands** (top-left, middle-right, bottom-left).

### 4.6 Visual: Union–Find (Disjoint Set Union) 🔗

Union–Find tracks connected sets as a forest of trees, where each tree's root is the representative ID of its component:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TB
    classDef root fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
    classDef child fill:#e1f5fe,stroke:#0288d1,stroke-width:2px,color:#01579b

    subgraph Set1["Component {1, 2, 3}"]
        R1["1 (Root)"]:::root
        C2["2"]:::child --> R1
        C3["3"]:::child --> R1
    end

    subgraph Set2["Component {4, 5}"]
        R4["4 (Root)"]:::root
        C5["5"]:::child --> R4
    end
```

Two optimizations make Union–Find blazingly fast:
1. **Path Compression (inside `Find`):** When walking up to the root, point every visited node directly to the root so future `Find` calls take 1 step.
2. **Union by Rank/Size (inside `Union`):** Always attach the smaller/shorter tree under the larger/taller tree's root so trees never become long chains.

### 4.7 C# & Python Implementations: Components, Bipartite Check & Union-Find 💻

**C# (.NET 8/9)**
```csharp
using System;
using System.Collections.Generic;

public class ConnectivityAndBipartite
{
    private readonly List<int>[] _adj;

    public ConnectivityAndBipartite(int n)
    {
        if (n < 0)
            throw new ArgumentOutOfRangeException(nameof(n), "Vertex count must be non-negative.");

        _adj = new List<int>[n];
        for (int i = 0; i < n; i++)
            _adj[i] = new List<int>();
    }

    public void AddEdge(int u, int v)
    {
        if (u < 0 || u >= _adj.Length || v < 0 || v >= _adj.Length)
            throw new ArgumentOutOfRangeException($"Edge ({u}, {v}) is out of bounds.");

        _adj[u].Add(v);
        if (u != v)
            _adj[v].Add(u);
    }

    // 1. Connected Components: returns (componentCount, componentIdPerVertex)
    public (int count, int[] compId) FindConnectedComponents()
    {
        int n = _adj.Length;
        var compId = new int[n];
        Array.Fill(compId, -1);
        int count = 0;
        var queue = new Queue<int>();

        for (int i = 0; i < n; i++)
        {
            if (compId[i] != -1) continue;

            // Start a new component BFS from unvisited node i
            compId[i] = count;
            queue.Enqueue(i);

            while (queue.Count > 0)
            {
                int u = queue.Dequeue();
                foreach (int v in _adj[u])
                {
                    if (compId[v] == -1)
                    {
                        compId[v] = count;
                        queue.Enqueue(v);
                    }
                }
            }
            count++;
        }

        return (count, compId);
    }

    // 2. Bipartite Check (2-Coloring via BFS)
    public bool IsBipartite()
    {
        int n = _adj.Length;
        var color = new int[n];
        Array.Fill(color, -1); // -1 = uncolored, 0 = Red, 1 = Blue
        var queue = new Queue<int>();

        for (int i = 0; i < n; i++)
        {
            if (color[i] != -1) continue;

            color[i] = 0;
            queue.Enqueue(i);

            while (queue.Count > 0)
            {
                int u = queue.Dequeue();
                foreach (int v in _adj[u])
                {
                    if (color[v] == -1)
                    {
                        color[v] = 1 - color[u]; // Assign opposite color
                        queue.Enqueue(v);
                    }
                    else if (color[v] == color[u])
                    {
                        return false; // Same-color edge (including self-loop) -> odd cycle
                    }
                }
            }
        }

        return true;
    }
}

// 3. Union-Find (Disjoint Set Union) with Path Compression & Union by Size
public class UnionFind
{
    private readonly int[] _parent;
    private readonly int[] _size;
    public int Components { get; private set; }

    public UnionFind(int n)
    {
        if (n < 0)
            throw new ArgumentOutOfRangeException(nameof(n), "Vertex count must be non-negative.");

        _parent = new int[n];
        _size = new int[n];
        Components = n;

        for (int i = 0; i < n; i++)
        {
            _parent[i] = i;
            _size[i] = 1;
        }
    }

    public int Find(int x)
    {
        if (x < 0 || x >= _parent.Length)
            throw new ArgumentOutOfRangeException(nameof(x));

        // Path compression: flatten tree on the way back up
        if (_parent[x] != x)
            _parent[x] = Find(_parent[x]);

        return _parent[x];
    }

    public bool Union(int x, int y)
    {
        int rootX = Find(x);
        int rootY = Find(y);
        if (rootX == rootY)
            return false; // Already in the same component

        // Union by size: attach smaller tree under larger tree
        if (_size[rootX] < _size[rootY])
            (rootX, rootY) = (rootY, rootX);

        _parent[rootY] = rootX;
        _size[rootX] += _size[rootY];
        Components--;
        return true;
    }
}
```

**Python (3.11+)**
```python
from collections import deque


class ConnectivityAndBipartite:
    def __init__(self, n: int) -> None:
        if n < 0:
            raise ValueError("Vertex count must be non-negative.")
        self.n = n
        self.adj: list[list[int]] = [[] for _ in range(n)]

    def add_edge(self, u: int, v: int) -> None:
        if not (0 <= u < self.n and 0 <= v < self.n):
            raise ValueError(f"Edge ({u}, {v}) is out of bounds.")
        self.adj[u].append(v)
        if u != v:
            self.adj[v].append(u)

    def find_connected_components(self) -> tuple[int, list[int]]:
        """Returns (component_count, component_id_per_vertex)."""
        comp_id = [-1] * self.n
        count = 0

        for i in range(self.n):
            if comp_id[i] != -1:
                continue

            # Start a new component BFS from unvisited node i
            comp_id[i] = count
            queue: deque[int] = deque([i])

            while queue:
                u = queue.popleft()
                for v in self.adj[u]:
                    if comp_id[v] == -1:
                        comp_id[v] = count
                        queue.append(v)
            count += 1

        return count, comp_id

    def is_bipartite(self) -> bool:
        """Checks if the graph is 2-colorable (contains no odd-length cycles)."""
        color = [-1] * self.n  # -1 = uncolored, 0 = Red, 1 = Blue

        for i in range(self.n):
            if color[i] != -1:
                continue

            color[i] = 0
            queue: deque[int] = deque([i])

            while queue:
                u = queue.popleft()
                for v in self.adj[u]:
                    if color[v] == -1:
                        color[v] = 1 - color[u]  # Assign opposite color
                        queue.append(v)
                    elif color[v] == color[u]:
                        return False  # Same-color edge (including self-loop) -> odd cycle

        return True


class UnionFind:
    """Disjoint Set Union with path compression and union by size."""

    def __init__(self, n: int) -> None:
        if n < 0:
            raise ValueError("Vertex count must be non-negative.")
        self.parent = list(range(n))
        self.size = [1] * n
        self.components = n

    def find(self, x: int) -> int:
        if not (0 <= x < len(self.parent)):
            raise ValueError(f"Vertex {x} is out of bounds.")

        # Path compression: flatten tree on the way back up
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])
        return self.parent[x]

    def union(self, x: int, y: int) -> bool:
        root_x = self.find(x)
        root_y = self.find(y)
        if root_x == root_y:
            return False  # Already in the same component

        # Union by size: attach smaller tree under larger tree
        if self.size[root_x] < self.size[root_y]:
            root_x, root_y = root_y, root_x

        self.parent[root_y] = root_x
        self.size[root_x] += self.size[root_y]
        self.components -= 1
        return True
```

### 4.8 Edge-Case Dry Run & Common Failure Modes ⚠️

- **Edge Cases to Check:**
  - Empty graph (`V = 0`): `FindConnectedComponents` returns `(0, [])`, and `IsBipartite` returns `true` (vacuously 2-colorable).
  - Self-loop `(u, u)` in `IsBipartite`: `color[u] == color[u]` triggers immediately and returns `false` because a self-loop is a cycle of length `1` (odd).
  - Disconnected graph where Component 1 is bipartite (a line `0 - 1`) and Component 2 is a triangle (`2 - 3 - 4 - 2`): The outer loop ensures we check Component 2 and return `false`.
- **Failure Mode 1 – Running BFS/DFS from node `0` only:** You will completely miss disconnected islands. Always loop `for i in 0..n-1`.
- **Failure Mode 2 – Assuming any cycle breaks bipartiteness:** Only **odd** cycles break bipartiteness; even cycles are 2-colorable.

### 4.9 Day 4 Quick Quiz ❓

1. How does Union–Find track the total number of connected components in `O(1)` per `Union`?
2. Why is a graph with an odd-length cycle impossible to 2-color?
3. When would you choose Union–Find over BFS/DFS for connectivity?

---

## 📅 Day 5 – Strongly Connected Components (SCC) (Optional Advanced)

### 5.1 Concept Overview & Physical Analogy 🏙️

In an undirected graph, connectivity is symmetric: if `A` can reach `B`, `B` can reach `A`. In a **directed** graph, one-way streets break that symmetry.

Think of a city full of **one-way streets**:
- Inside a neighborhood roundabout, you can drive from any intersection to any other intersection and back again. That tightly knit neighborhood is a **Strongly Connected Component (SCC)**—every node in the group can reach every other node in the group.
- Between neighborhoods, there might be a one-way highway (`Neighborhood A -> Neighborhood B`). Once you cross that highway into `B`, you can never drive back to `A`.

If you shrink each neighborhood (SCC) down into a single super-node, the highway map between neighborhoods **never has any cycles** (because if `A -> B` and `B -> A` both existed, `A` and `B` would merge into one bigger neighborhood!). That cycle-free map of super-nodes is called the **Condensation DAG**.

### 5.2 Visual: SCC Decomposition & Condensation DAG ♻️

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    classDef scc1 fill:#e8f5e9,stroke:#388e3c,color:#1b5e20,stroke-width:2px
    classDef scc2 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c,stroke-width:2px

    subgraph SCC1["🔄 SCC A: {1, 2, 3, 5}"]
        N1["1"]:::scc1 --> N2["2"]:::scc1
        N2 --> N3["3"]:::scc1
        N3 --> N1
        N2 --> N5["5"]:::scc1
        N5 --> N3
    end

    N4["4 (SCC B)"]:::scc2
    N6["6 (SCC C)"]:::scc2 --> N7["7 (SCC D)"]:::scc2
    N8["8 (SCC E)"]:::scc2

    N3 -->|"One-way highway"| N4
```

When we collapse each SCC into a single node, we get a clean **Condensation DAG**:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    classDef dag fill:#e1f5fe,stroke:#0288d1,stroke-width:2px,color:#01579b
    SA["SCC A {1,2,3,5}"]:::dag --> SB["SCC B {4}"]:::dag
    SC["SCC C {6}"]:::dag --> SD["SCC D {7}"]:::dag
    SE["SCC E {8}"]:::dag
```

### 5.3 Kosaraju’s Algorithm – Two Passes 🧭

Kosaraju's algorithm finds all SCCs in `O(V + E)` using two simple DFS passes:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    classDef p fill:#fff3e0,stroke:#e65100,stroke-width:2px,color:#bf360c
    P1["1. Pass 1: DFS on Original<br/>Push nodes on finish"]:::p --> P2["2. Flip all arrows<br/>(Transpose Graph)"]:::p
    P2 --> P3["3. Pass 2: Pop stack<br/>DFS on Transpose = 1 SCC"]:::p
```

**Why does flipping the edges work?**
In the original graph, the node that finishes **last** in Pass 1 belongs to an upstream neighborhood (`SCC A` above) that can reach downstream neighborhoods (`SCC B`), with no way back. When we flip every arrow in the Transpose Graph, that one-way highway reverses (`SCC B -> SCC A`). Now, when Pass 2 starts a DFS from `SCC A`, it can explore all of `SCC A` freely, but it is **trapped** inside `SCC A` and cannot leak into `SCC B`! Peeling off neighborhoods in decreasing finish-time order isolates one exact SCC per DFS.

### 5.4 Tarjan’s Algorithm – Single-Pass Low-Link Values 🧱

Tarjan's algorithm finds all SCCs in a **single DFS pass** without building a transpose graph. It tracks:
- `index[u]`: The discovery timestamp when `u` is first visited.
- `lowLink[u]`: The smallest `index` reachable from `u`'s subtree using at most one back edge to an active node on the stack.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef root fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
    classDef node fill:#e1f5fe,stroke:#0288d1,stroke-width:2px,color:#01579b
    W["w (index=2, on stack)"]:::root --> U["u (index=3)"]:::node
    U --> V["v (index=5)"]:::node
    V -.->|"Back edge updates lowLink=2"| W
```

When DFS finishes a node `u` and sees `lowLink[u] == index[u]`, it means no node in `u`'s subtree can escape above `u`—so `u` is the root of an SCC. Popping the stack down to `u` yields that complete SCC.

### 5.5 C# & Python Implementations: Kosaraju SCC 💻

**C# (.NET 8/9)**
```csharp
using System;
using System.Collections.Generic;

public class KosarajuScc
{
    private readonly List<int>[] _adj;
    private readonly List<int>[] _rev;

    public KosarajuScc(int n)
    {
        if (n < 0)
            throw new ArgumentOutOfRangeException(nameof(n), "Vertex count must be non-negative.");

        _adj = new List<int>[n];
        _rev = new List<int>[n];
        for (int i = 0; i < n; i++)
        {
            _adj[i] = new List<int>();
            _rev[i] = new List<int>();
        }
    }

    public void AddEdge(int u, int v)
    {
        if (u < 0 || u >= _adj.Length || v < 0 || v >= _adj.Length)
            throw new ArgumentOutOfRangeException($"Edge ({u}, {v}) is out of bounds.");

        _adj[u].Add(v);
        _rev[v].Add(u); // Transpose edge v -> u for the second pass
    }

    public int[] ComputeSccs()
    {
        int n = _adj.Length;
        var visited = new bool[n];
        var stack = new Stack<int>();

        void Dfs1(int u)
        {
            visited[u] = true;
            foreach (int v in _adj[u])
                if (!visited[v]) Dfs1(v);
            stack.Push(u); // Record finish time order
        }

        for (int i = 0; i < n; i++)
            if (!visited[i]) Dfs1(i);

        Array.Fill(visited, false);
        var comp = new int[n];
        Array.Fill(comp, -1);
        int cid = 0;

        void Dfs2(int u)
        {
            visited[u] = true;
            comp[u] = cid;
            foreach (int v in _rev[u])
                if (!visited[v]) Dfs2(v);
        }

        // Process nodes in decreasing finish time on the transpose graph
        while (stack.Count > 0)
        {
            int v = stack.Pop();
            if (!visited[v])
            {
                Dfs2(v);
                cid++;
            }
        }

        return comp;
    }
}
```

**Python (3.11+)**
```python
class KosarajuScc:
    def __init__(self, n: int) -> None:
        if n < 0:
            raise ValueError("Vertex count must be non-negative.")
        self.n = n
        self.adj: list[list[int]] = [[] for _ in range(n)]
        self.rev: list[list[int]] = [[] for _ in range(n)]

    def add_edge(self, u: int, v: int) -> None:
        if not (0 <= u < self.n and 0 <= v < self.n):
            raise ValueError(f"Edge ({u}, {v}) is out of bounds.")

        self.adj[u].append(v)
        self.rev[v].append(u)  # Transpose edge v -> u for the second pass

    def compute_sccs(self) -> list[int]:
        visited = [False] * self.n
        finish_stack: list[int] = []

        def dfs1(u: int) -> None:
            visited[u] = True
            for v in self.adj[u]:
                if not visited[v]:
                    dfs1(v)
            finish_stack.append(u)  # Record finish time order

        for i in range(self.n):
            if not visited[i]:
                dfs1(i)

        visited = [False] * self.n
        comp = [-1] * self.n
        cid = 0

        def dfs2(u: int) -> None:
            visited[u] = True
            comp[u] = cid
            for v in self.rev[u]:
                if not visited[v]:
                    dfs2(v)

        # Process nodes in decreasing finish time on the transpose graph
        while finish_stack:
            v = finish_stack.pop()
            if not visited[v]:
                dfs2(v)
                cid += 1

        return comp
```

### 5.6 Day 5 Common Failure Modes ⚠️

1. **Running SCC on undirected graphs:** In an undirected graph, every connected component is already mutually reachable, so SCC gives nothing beyond standard connected components.
2. **Processing Pass 2 of Kosaraju in arbitrary order:** You must pop vertices in **decreasing finish time** from Pass 1; otherwise, a DFS on the transpose graph will spill across multiple SCCs.
3. **Forgetting `onStack` in Tarjan's algorithm:** Updating `lowLink[u]` using a back edge to a node from an *already-finished* SCC will corrupt your component boundaries.

### 5.7 Day 5 Quick Quiz ❓

1. Why is the condensation graph of SCCs guaranteed to be a DAG?
2. When might you prefer Kosaraju's algorithm over Tarjan's in an interview, and vice versa?
3. How can SCCs detect contradictions in a 2-SAT implication graph?

---

## 📊 Week 08 Summary Tables

### 6.1 Day-by-Day Topic Summary

| Day | Topic | Focus | Core Pattern |
| --- | --- | --- | --- |
| 1 | Graph Models & Representations | Modeling, representations, implicit graphs | Adjacency List vs. Matrix vs. Grid offsets |
| 2 | BFS | Layered exploration, shortest paths (unweighted) | FIFO Queue + `visited` on enqueue + `parent` |
| 3 | DFS & Topological Sort | Deep exploration, cycle detection, DAG ordering | 3-color DFS / Kahn's in-degree BFS |
| 4 | Connectivity & Bipartite Graphs | Islands, 2-coloring, dynamic grouping | Outer-loop BFS/DFS, 2-color check, Union–Find |
| 5 | SCC (Optional) | Mutual reachability in directed graphs | Kosaraju / Tarjan, condensation DAG |

### 6.2 Complexity Reference Table

All complexities below assume an Adjacency List representation (`V` vertices, `E` edges).

| Algorithm / Task | Graph Type | Time | Auxiliary Space (Working Memory) | Output Space | Notes |
| --- | --- | --- | --- | --- | --- |
| BFS from one source | Undirected / Directed | `O(V + E)` | `O(V)` (queue, `visited`) | `O(V)` (`dist`, `parent`) | Shortest paths in unweighted graphs |
| DFS (single pass) | Undirected / Directed | `O(V + E)` | `O(V)` (recursion stack, `visited`) | `O(1)` to `O(V)` | Basis for cycle detection, topo sort, SCC |
| Topological Sort (3-Color DFS) | Directed (DAG) | `O(V + E)` | `O(V)` (recursion stack, `state`) | `O(V)` (topo order list) | Detects cycles via back edges |
| Topological Sort (Kahn's) | Directed (DAG) | `O(V + E)` | `O(V)` (queue, `inDegree`) | `O(V)` (topo order list) | Iterative; detects cycles if `count < V` |
| Connected Components | Undirected | `O(V + E)` | `O(V)` (queue/stack) | `O(V)` (`compId` array) | Outer loop over all `V` vertices |
| Bipartite Check (2-Coloring) | Undirected | `O(V + E)` | `O(V)` (queue/stack, `color`) | `O(1)` (boolean result) | Fails iff an odd-length cycle exists |
| Union–Find (`E` unions + `Q` finds) | Undirected | `O((E + Q) * alpha(V))` | `O(V)` (`parent`, `size`) | `O(1)` (boolean / root ID) | `alpha(V)` is the inverse Ackermann function, which is `<= 4` for any real-world `V`—effectively `O(1)` |
| SCC – Kosaraju | Directed | `O(V + E)` | `O(V + E)` (transpose graph, stack) | `O(V)` (`comp` array) | Two DFS passes |
| SCC – Tarjan | Directed | `O(V + E)` | `O(V)` (`index`, `lowLink`, stack) | `O(V)` (`comp` array) | Single DFS pass |

---

## 🔗 Cross-Week Connections

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    classDef w fill:#e1f5fe,stroke:#0288d1,stroke-width:2px,color:#01579b
    classDef curr fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
    W12["Weeks 1–2<br/>Arrays & Recursion"]:::w --> W3["Week 3<br/>Heaps & Hashes"]:::w
    W3 --> W8["Week 8<br/>Graphs, BFS/DFS,<br/>Topo & SCC"]:::curr
    W8 --> W9["Week 9<br/>Dijkstra & MSTs"]:::w
    W9 --> W10["Weeks 10–11<br/>DP on Trees & DAGs"]:::w
```

- **Prior Weeks Enabling Week 08:** Recursion and call-stack mechanics (Week 1) power DFS, while dynamic arrays and hash maps/sets (Weeks 2–3) power adjacency lists and visited tracking.
- **Future Weeks Depending on Week 08:** Dijkstra's algorithm (Week 9) is a weighted extension of BFS, Kruskal's MST (Week 9) relies directly on Union–Find, and Dynamic Programming on DAGs (Weeks 10–11) processes nodes in topological order.

---

## 🧪 Practice Strategy for Week 08

1. **Day 1:** Model 3 real systems (social network, microservice dependency graph, 2D maze) and justify why you chose an Adjacency List, Matrix, or implicit grid.
2. **Day 2:** Implement BFS on both adjacency lists and 2D grids, including parent-pointer path reconstruction.
3. **Day 3:** Implement both 3-color DFS and Kahn's algorithm for topological sort, and test them on graphs with and without cycles.
4. **Day 4:** Solve classic problems for island counting, 2-coloring (Is Graph Bipartite?), and Union–Find dynamic connectivity.
5. **Day 5 (Optional):** Implement Kosaraju's algorithm and trace how collapsing SCCs produces a Condensation DAG.

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
