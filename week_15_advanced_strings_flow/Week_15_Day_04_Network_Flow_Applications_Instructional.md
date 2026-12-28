# 📘 Week 15, Day 4: Network Flow Applications — Dinic's Algorithm & Bipartite Matching

> 🧭 **Navigation:** [← Previous Day](Week_15_Day_03_Network_Flow_Basics_Instructional.md) • [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [Next Day →](Week_15_Day_05_Design_Patterns_Extensions_Instructional.md)
> 
> 💡 **Instructor Note:** *Not all sections or topics are mandatory. Dinic's algorithm is the industrial standard for maximum flow and bipartite matching. Focus on the duality: BFS builds the level graph DAG, DFS pushes blocking flow with dead-end pointer advance.*

---

## 🎯 Learning Objectives

*   **Master Dinic's Algorithm**: Understand the two-phase architecture: BFS level graph construction followed by DFS blocking flow with dead-end elimination (`ptr`/`work` pointers).
*   **Unit Network Acceleration**: Grasp why Dinic runs in `O(E * sqrt(V))` on unit networks and bipartite graphs, matching Hopcroft-Karp efficiency.
*   **Bipartite Matching Reduction**: Reduce the Maximum Bipartite Matching problem to a Network Flow problem with super-source `S` and super-sink `T`.
*   **Dual-Language Fluency**: Implement complete, runnable C# (.NET 8/9) and Python (3.11+) implementations for both Dinic Max Flow and Maximum Bipartite Matching with matched-pair extraction.

---

## 📖 Chapter 1: Context & Motivation

### 1. The Engineering Challenge: Resource Assignment at Scale

Imagine you need to assign 10,000 workers to 10,000 tasks, where each worker is qualified for only a subset of tasks. Each worker can take at most 1 task, and each task needs at most 1 worker. How do we maximize the number of completed tasks?

A greedy approach—assigning each worker to the first available task on their list—can easily get stuck in a suboptimal local choice. While Edmonds-Karp solves general max flow, running it on `V = 20,000` nodes and `E = 100,000` edges takes `O(V * E^2)` (roughly `2 * 10^14` operations), which is far too slow for production or interview time limits.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    S["🚀 Super-Source S"] -->|"cap = 1"| W1["👷 Worker 1"]
    S -->|"cap = 1"| W2["👷 Worker 2"]
    W1 -->|"cap = 1"| TA["📋 Task A"]
    W1 -->|"cap = 1"| TB["📋 Task B"]
    W2 -->|"cap = 1"| TB
    TA -->|"cap = 1"| T["🎯 Super-Sink T"]
    TB -->|"cap = 1"| T

    style S fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style T fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style W1 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style W2 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style TA fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style TB fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
```

**Dinic's Algorithm** solves this bottleneck by finding **multiple augmenting paths at once** in a single phase using a **blocking flow**. On bipartite unit networks, Dinic finishes in `O(E * sqrt(V))` time—requiring fewer than `1.4 * 10^7` operations and executing in under 15 milliseconds.

### 2. Clarify Inputs, Boundaries & Contracts

Before writing a single line of flow code in an interview, lock down the graph's boundaries with your interviewer:

*   **Node & Edge Limits:** Typical FAANG constraints for Dinic's algorithm are `V <= 10^4` and `E <= 10^5` (for general flow, `V <= 500` and `E <= 5,000` is also common).
*   **Indexing Convention:** Clarify whether vertices are `0`-based (`[0 ... V - 1]`) or `1`-based. In our `DinicMaxFlow` engine, vertices are `0`-based; in `BipartiteMatcher`, we accept `0`-based left/right indices and internally offset them so `0` is the Super-Source `S` and `L + R + 1` is the Super-Sink `T`.
*   **Non-Negative Capacities:** Every directed edge must have `capacity >= 0` (reject negative capacities up front). Self-loops (`u == v`) and parallel edges are allowed—parallel edges simply add separate forward/reverse entries in the adjacency list.
*   **Disconnected Graphs & Unreachable Sinks:** If the sink is unreachable from the source (e.g., disconnected components or zero-capacity edges), max flow must cleanly return `0` without looping infinitely.

### 3. How to Recognize This Pattern in Unseen Problems

When you read an unfamiliar interview problem, look for these three structural triggers that point straight to Dinic's Algorithm or Bipartite Matching:

1.  **Two Disjoint Sets with 1-to-1 (or Bounded) Pairing:** You have workers and tasks, students and seats, or applicants and jobs, where each item on the left can pair with at most one (or `k`) compatible items on the right. Build a bipartite graph with Super-Source `S` and Super-Sink `T`.
2.  **Unit-Capacity Routing & Disjoint Paths:** You need the maximum number of edge-disjoint or vertex-disjoint paths between two points (e.g., grid routing or network resilience). Edge-disjoint paths use capacity `1` edges; vertex-disjoint paths split each node `v` into `v_in -> v_out` with capacity `1`.
3.  **Min-Cut Partitioning ("Choose A vs. Choose B" with Penalties):** You must split items into two groups where keeping an item in group `S` or `T` has a cost, or separating two linked items incurs a penalty. By the Max-Flow Min-Cut theorem, the minimum cost equals the maximum flow.

---

## 🧠 Chapter 2: Mental Model & Structural Architecture

### 1. Dinic's Two-Phase Architecture

Think of Dinic's algorithm as building a temporary one-way highway system (BFS) and then sending as many cars down those lanes as possible until every route is jammed (DFS):

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start["🔄 Current Residual Network"] --> BFS["🔍 Phase 1: BFS Level Graph<br/>Compute level["v"] = level["u"] + 1"]
    BFS --> Check{"🎯 Is Sink<br/>Reachable?"}
    Check -->|"No (level["sink"] == -1)"| Done["✅ Terminate<br/>Max Flow Reached"]
    Check -->|"Yes"| Reset["🧹 Reset ptr["u"] = 0<br/>for all vertices"]
    Reset --> DFS["⚡ Phase 2: DFS Blocking Flow<br/>Push flow along level DAG<br/>Advance ptr["u"] past dead ends"]
    DFS --> Start

    style Start fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style BFS fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Check fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style Done fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Reset fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style DFS fill:#e0f2f1,stroke:#00695c,color:#004d40
```

1. **Phase 1 (BFS Level Graph):** Starting from the source, assign each reachable node its shortest-path distance (`level[v] = level[u] + 1`). Only edges that move strictly forward (`level[v] == level[u] + 1`) are kept, turning the graph into a cycle-free DAG. If the sink is unreachable (`level[sink] == -1`), we are done.
2. **Phase 2 (DFS Blocking Flow):** Push flow along the level-graph DAG from source to sink. Maintain a current-edge pointer `ptr[u]` so that once an outgoing edge is saturated or hits a dead end, we never waste time checking it again in the same phase. Repeat DFS until no more flow can reach the sink.

### 2. Step-by-Step Visual Trace (BFS Level Graph + DFS Blocking Flow)

Let's trace Dinic's algorithm on a small 5-node network (`0` = Source `S`, `4` = Sink `T`) with these directed edges:
*   `0 -> 1` (cap `2`)
*   `1 -> 2` (cap `1`)
*   `1 -> 3` (cap `1`)
*   `2 -> 3` (cap `1`)
*   `3 -> 4` (cap `2`)

Watch how `ptr[1]` advances past a dead end in Phase 1, and how `level[4]` grows from `3` to `4` in Phase 2:

1.  **Step 1 (Phase 1 BFS):** Starting from `0`, BFS assigns `level[0] = 0`, `level[1] = 1`, `level[2] = 2`, `level[3] = 2`, and `level[4] = 3`. Notice that edge `2 -> 3` connects two nodes at `level = 2`, so it is excluded from the Phase 1 level-graph DAG.
2.  **Step 2 (Phase 1 DFS Dead-End & `ptr` Advance):** DFS starts at `0 -> 1`. At node `1`, `ptr[1] = 0` tries edge `1 -> 2`. At node `2`, the only forward edge `2 -> 3` fails the `level[3] == level[2] + 1` check, so `2` returns `0`. Back at node `1`, `ptr[1]` advances from `0` to `1`—permanently pruning `1 -> 2` for the rest of Phase 1!
3.  **Step 3 (Phase 1 DFS Push):** Node `1` now tries `ptr[1] = 1` (`1 -> 3`), reaches `3 -> 4`, and pushes `1` unit of flow along `0 -> 1 -> 3 -> 4`. A second DFS attempt from `0` finds `1 -> 3` saturated, so Phase 1 ends (`totalFlow = 1`).
4.  **Step 4 (Phase 2 BFS):** Because `1 -> 3` is now saturated, BFS from `0` routes through `2`: `level[0] = 0`, `level[1] = 1`, `level[2] = 2`, `level[3] = 3`, `level[4] = 4`. Notice `level[sink]` grew from `3` to `4`.
5.  **Step 5 (Phase 2 DFS Push & Termination):** Reset `ptr` to `0`. DFS pushes `1` unit along `0 -> 1 -> 2 -> 3 -> 4` (`totalFlow = 2`). In Phase 3, `0 -> 1` is saturated (`2 / 2`), so BFS leaves `level[4] = -1` and the algorithm terminates with **Max Flow = 2**.

| Phase | Step | Level Graph / Path | Action | Flow Pushed |
| :--- | :--- | :--- | :--- | :--- |
| **Phase 1** | BFS | `L0:{0}, L1:{1}, L2:{2,3}, L3:{4}` | Build level DAG (`2 -> 3` excluded) | `0` |
| **Phase 1** | DFS 1a | `0 -> 1 -> 2` | `2` has no valid next edge; `ptr[1]` advances `0 -> 1` | `0` (dead end) |
| **Phase 1** | DFS 1b | `0 -> 1 -> 3 -> 4` | Push `1` unit; `1 -> 3` becomes saturated | `+1` |
| **Phase 1** | DFS 2 | `0 -> 1` | No remaining valid edges out of `1`; phase ends | `0` |
| **Phase 2** | BFS | `L0:{0}, L1:{1}, L2:{2}, L3:{3}, L4:{4}` | Reset `ptr`; `level[4]` grows from `3` to `4` | `0` |
| **Phase 2** | DFS 1 | `0 -> 1 -> 2 -> 3 -> 4` | Push `1` unit; `0 -> 1` and `3 -> 4` saturate | `+1` |
| **Phase 3** | BFS | `L0:{0}` (`level[4] == -1`) | Sink unreachable; terminate with `MaxFlow = 2` | `0` |

### 3. Maximum Bipartite Matching Reduction

To solve Maximum Bipartite Matching between disjoint sets `L` and `R`:
1. Create a **Super-Source `S`** and connect `S -> u` for each `u in L` with capacity `1`.
2. Direct all original bipartite edges `u -> v` for `u in L, v in R` with capacity `1`.
3. Create a **Super-Sink `T`** and connect `v -> T` for each `v in R` with capacity `1`.
4. Run Dinic's Algorithm from `S` to `T`.
5. The maximum flow value equals the **Maximum Matching Cardinality**.
6. Matched pairs correspond to bipartite edges `(u, v)` carrying `flow == 1`.

---

## 💻 Chapter 3: Production-Grade Dual-Language Implementations

### 1. Pattern 1: Dinic's Maximum Flow Engine

#### A. Modern C# Implementation (.NET 8/9)
```csharp
using System;
using System.Collections.Generic;

namespace AdvancedFlow;

public class DinicMaxFlow
{
    public class Edge
    {
        public int To { get; init; }
        public int Capacity { get; set; }
        public int Flow { get; set; }
        public int RevIndex { get; init; }

        public Edge(int to, int capacity, int revIndex)
        {
            To = to;
            Capacity = capacity;
            RevIndex = revIndex;
            Flow = 0;
        }
    }

    private readonly int _nodes;
    private readonly List<Edge>[] _adj;
    private readonly int[] _level;
    private readonly int[] _ptr;

    public DinicMaxFlow(int nodes)
    {
        if (nodes <= 0) throw new ArgumentOutOfRangeException(nameof(nodes));
        _nodes = nodes;
        _adj = new List<Edge>[nodes];
        for (int i = 0; i < nodes; i++) _adj[i] = new List<Edge>();
        _level = new int[nodes];
        _ptr = new int[nodes];
    }

    public void AddEdge(int from, int to, int capacity)
    {
        if (capacity < 0) throw new ArgumentException("Capacity must be non-negative.");
        var forward = new Edge(to, capacity, _adj[to].Count);
        var backward = new Edge(from, 0, _adj[from].Count);
        _adj[from].Add(forward);
        _adj[to].Add(backward);
    }

    /// <summary>
    /// Computes Maximum Flow from source to sink in O(V^2 * E) general, O(E * sqrt(V)) unit network.
    /// </summary>
    public int ComputeMaxFlow(int source, int sink)
    {
        if (source < 0 || source >= _nodes || sink < 0 || sink >= _nodes || source == sink)
            throw new ArgumentException("Invalid source or sink vertex.");

        int totalFlow = 0;

        // While a path exists from source to sink in residual network
        while (BfsBuildLevelGraph(source, sink))
        {
            Array.Fill(_ptr, 0); // Reset current-edge pointers for this phase

            while (true)
            {
                int pushed = DfsPushBlockingFlow(source, sink, int.MaxValue);
                if (pushed == 0) break;
                totalFlow += pushed;
            }
        }

        return totalFlow;
    }

    public List<(int From, int To)> GetMatchedEdges(HashSet<int> leftSet)
    {
        var matches = new List<(int From, int To)>();
        foreach (int u in leftSet)
        {
            foreach (var edge in _adj[u])
            {
                // Reverse residual edges have Capacity == 0, so Capacity > 0 filters them out
                // and ensures we only inspect original forward matching edges.
                if (edge.Capacity > 0 && edge.Flow == 1)
                {
                    matches.Add((u, edge.To));
                }
            }
        }
        return matches;
    }

    private bool BfsBuildLevelGraph(int source, int sink)
    {
        Array.Fill(_level, -1);
        _level[source] = 0;

        var queue = new Queue<int>();
        queue.Enqueue(source);

        while (queue.Count > 0)
        {
            int u = queue.Dequeue();

            foreach (var edge in _adj[u])
            {
                // Only traverse edges with remaining residual capacity to unvisited nodes
                // so _level records shortest-path distances in the current residual graph.
                if (edge.Capacity - edge.Flow > 0 && _level[edge.To] == -1)
                {
                    _level[edge.To] = _level[u] + 1;
                    queue.Enqueue(edge.To);
                }
            }
        }

        return _level[sink] != -1;
    }

    private int DfsPushBlockingFlow(int u, int sink, int flowIn)
    {
        if (u == sink || flowIn == 0) return flowIn;

        // Advancing _ptr[u] in the loop permanently prunes saturated or dead-end edges
        // for the current phase so we never re-explore them.
        for (; _ptr[u] < _adj[u].Count; _ptr[u]++)
        {
            var edge = _adj[u][_ptr[u]];

            // Requiring _level[edge.To] == _level[u] + 1 enforces a strict cycle-free DAG
            // and guarantees flow only moves forward along shortest paths.
            if (_level[edge.To] == _level[u] + 1 && edge.Capacity - edge.Flow > 0)
            {
                int bottleNeck = Math.Min(flowIn, edge.Capacity - edge.Flow);
                int pushed = DfsPushBlockingFlow(edge.To, sink, bottleNeck);

                if (pushed > 0)
                {
                    edge.Flow += pushed;
                    // Decrement the paired reverse edge so later phases can cancel or reroute
                    // this flow if a better augmenting path needs to redirect it.
                    _adj[edge.To][edge.RevIndex].Flow -= pushed;
                    return pushed;
                }
            }
        }

        return 0; // No augmenting path through u in this level graph
    }

    /// <summary>
    /// Recovers the Min-Cut edge set via BFS reachability on the residual network.
    /// Nodes reachable from source form partition S; unreachable nodes form partition T.
    /// Saturated forward edges (u in S, v in T) constitute the minimum cut.
    /// </summary>
    public List<(int From, int To, int OriginalCapacity)> FindMinCutEdges(int source)
    {
        bool[] reachable = new bool[_nodes];
        Queue<int> queue = new();
        reachable[source] = true;
        queue.Enqueue(source);

        while (queue.Count > 0)
        {
            int u = queue.Dequeue();
            foreach (var edge in _adj[u])
            {
                if (edge.Capacity - edge.Flow > 0 && !reachable[edge.To])
                {
                    reachable[edge.To] = true;
                    queue.Enqueue(edge.To);
                }
            }
        }

        var minCutEdges = new List<(int From, int To, int OriginalCapacity)>();
        for (int u = 0; u < _nodes; u++)
        {
            if (!reachable[u]) continue;
            foreach (var edge in _adj[u])
            {
                // Check edge.Capacity > 0 to filter out reverse residual edges (which have capacity 0).
                if (!reachable[edge.To] && edge.Capacity > 0)
                {
                    minCutEdges.Add((u, edge.To, edge.Capacity));
                }
            }
        }

        return minCutEdges;
    }
}
```

#### B. Idiomatic Python Implementation (Python 3.11+)
```python
from collections import deque

class Edge:
    __slots__ = ('to', 'capacity', 'flow', 'rev_index')
    def __init__(self, to: int, capacity: int, rev_index: int):
        self.to = to
        self.capacity = capacity
        self.flow = 0
        self.rev_index = rev_index

class DinicMaxFlow:
    """
    Dinic's Algorithm for Maximum Network Flow.
    Time Complexity: O(V^2 * E) general, O(E * sqrt(V)) unit/bipartite networks.
    """
    def __init__(self, nodes: int):
        if nodes <= 0:
            raise ValueError("Node count must be positive.")
        self.n = nodes
        self.adj: list[list[Edge]] = [[] for _ in range(nodes)]
        self.level = [-1] * nodes
        self.ptr = [0] * nodes

    def add_edge(self, u: int, v: int, capacity: int) -> None:
        """Adds a directed edge with specified capacity."""
        if capacity < 0:
            raise ValueError("Capacity must be non-negative.")
        forward = Edge(v, capacity, len(self.adj[v]))
        backward = Edge(u, 0, len(self.adj[u]))
        self.adj[u].append(forward)
        self.adj[v].append(backward)

    def compute_max_flow(self, source: int, sink: int) -> int:
        """Computes Maximum Flow from source to sink."""
        if not (0 <= source < self.n and 0 <= sink < self.n) or source == sink:
            raise ValueError("Invalid source or sink vertex.")

        total_flow = 0

        while self._bfs(source, sink):
            self.ptr[:] = [0] * self.n  # Reset work pointers
            while True:
                pushed = self._dfs(source, sink, float('inf'))
                if pushed == 0:
                    break
                total_flow += pushed

        return total_flow

    def _bfs(self, source: int, sink: int) -> bool:
        self.level[:] = [-1] * self.n
        self.level[source] = 0
        q = deque([source])

        while q:
            u = q.popleft()
            for edge in self.adj[u]:
                # Only explore edges with positive residual capacity to unvisited nodes
                # so level[] captures shortest-path distances in the residual graph.
                if edge.capacity - edge.flow > 0 and self.level[edge.to] == -1:
                    self.level[edge.to] = self.level[u] + 1
                    q.append(edge.to)

        return self.level[sink] != -1

    def _dfs(self, u: int, sink: int, flow_in: float) -> int:
        if u == sink or flow_in == 0:
            return int(flow_in)

        for i in range(self.ptr[u], len(self.adj[u])):
            # Advance ptr[u] to prune saturated or dead-end edges for the current phase
            # so we never waste time revisiting them.
            self.ptr[u] = i
            edge = self.adj[u][i]

            # Requiring level[v] == level[u] + 1 enforces a cycle-free DAG
            # and restricts flow to shortest-path layers.
            if self.level[edge.to] == self.level[u] + 1 and edge.capacity - edge.flow > 0:
                bottleneck = min(flow_in, edge.capacity - edge.flow)
                pushed = self._dfs(edge.to, sink, bottleneck)

                if pushed > 0:
                    edge.flow += pushed
                    # Decrement the reverse residual edge so future phases can undo or
                    # reroute flow if a better augmenting path needs to redirect it.
                    self.adj[edge.to][edge.rev_index].flow -= pushed
                    return pushed

        return 0

    def find_min_cut_edges(self, source: int) -> list[tuple[int, int, int]]:
        """
        Identifies the minimum cut bottleneck edges after computing max flow.
        Returns a list of (u, v, original_capacity) edges spanning from the
        source-reachable set S to the sink-reachable set T.
        """
        reachable = [False] * self.n
        q = deque([source])
        reachable[source] = True

        while q:
            u = q.popleft()
            for edge in self.adj[u]:
                if edge.capacity - edge.flow > 0 and not reachable[edge.to]:
                    reachable[edge.to] = True
                    q.append(edge.to)

        min_cut_edges = []
        for u in range(self.n):
            if not reachable[u]:
                continue
            for edge in self.adj[u]:
                # Filter out reverse residual edges (which have capacity == 0)
                if not reachable[edge.to] and edge.capacity > 0:
                    min_cut_edges.append((u, edge.to, edge.capacity))

        return min_cut_edges
```

---

### 2. Pattern 2: Maximum Bipartite Matching Solver

#### A. Modern C# Implementation (.NET 8/9)
```csharp
using System;
using System.Collections.Generic;

namespace AdvancedFlow;

public class BipartiteMatcher
{
    private readonly int _leftCount;
    private readonly int _rightCount;
    private readonly List<(int Left, int Right)> _edges = new();

    public BipartiteMatcher(int leftCount, int rightCount)
    {
        if (leftCount < 0) throw new ArgumentOutOfRangeException(nameof(leftCount));
        if (rightCount < 0) throw new ArgumentOutOfRangeException(nameof(rightCount));
        _leftCount = leftCount;
        _rightCount = rightCount;
    }

    public void AddEdge(int leftNode, int rightNode)
    {
        if (leftNode < 0 || leftNode >= _leftCount)
            throw new ArgumentOutOfRangeException(nameof(leftNode), $"Must be in [0, {_leftCount - 1}].");
        if (rightNode < 0 || rightNode >= _rightCount)
            throw new ArgumentOutOfRangeException(nameof(rightNode), $"Must be in [0, {_rightCount - 1}].");

        _edges.Add((leftNode, rightNode));
    }

    /// <summary>
    /// Computes Maximum Bipartite Matching in O(E * sqrt(V)) time.
    /// </summary>
    public (int MaxMatching, List<(int Left, int Right)> Matches) Solve()
    {
        int source = 0;
        int sink = _leftCount + _rightCount + 1;
        int totalNodes = sink + 1;

        var dinic = new DinicMaxFlow(totalNodes);
        var leftSet = new HashSet<int>();

        // 1. Connect Source to Left nodes
        for (int l = 1; l <= _leftCount; l++)
        {
            dinic.AddEdge(source, l, 1);
            leftSet.Add(l);
        }

        // 2. Connect Left nodes to Right nodes
        foreach (var (l, r) in _edges)
        {
            int u = l + 1; // 1-based left node
            int v = _leftCount + r + 1; // offset right node
            dinic.AddEdge(u, v, 1);
        }

        // 3. Connect Right nodes to Sink
        for (int r = 1; r <= _rightCount; r++)
        {
            int v = _leftCount + r;
            dinic.AddEdge(v, sink, 1);
        }

        int maxMatching = dinic.ComputeMaxFlow(source, sink);

        var rawMatches = dinic.GetMatchedEdges(leftSet);
        var formattedMatches = new List<(int Left, int Right)>();

        foreach (var (u, v) in rawMatches)
        {
            if (u != source && v != sink)
            {
                formattedMatches.Add((u - 1, v - _leftCount - 1));
            }
        }

        return (maxMatching, formattedMatches);
    }
}
```

#### B. Idiomatic Python Implementation (Python 3.11+)
```python
class BipartiteMatchingSolver:
    """
    Solves Maximum Bipartite Matching via Dinic's Algorithm in O(E * sqrt(V)) time.
    """
    def __init__(self, left_count: int, right_count: int):
        if left_count < 0 or right_count < 0:
            raise ValueError("Partition sizes must be non-negative.")
        self.left_count = left_count
        self.right_count = right_count
        self.edges: list[tuple[int, int]] = []

    def add_edge(self, u: int, v: int) -> None:
        """Adds a candidate matching edge between left node u and right node v."""
        if not (0 <= u < self.left_count):
            raise ValueError(f"Left node {u} out of bounds [0, {self.left_count - 1}].")
        if not (0 <= v < self.right_count):
            raise ValueError(f"Right node {v} out of bounds [0, {self.right_count - 1}].")
        self.edges.append((u, v))

    def solve(self) -> tuple[int, list[tuple[int, int]]]:
        source = 0
        sink = self.left_count + self.right_count + 1
        total_nodes = sink + 1

        dinic = DinicMaxFlow(total_nodes)

        # Source -> Left
        for l in range(1, self.left_count + 1):
            dinic.add_edge(source, l, 1)

        # Left -> Right
        for u, v in self.edges:
            dinic.add_edge(u + 1, self.left_count + v + 1, 1)

        # Right -> Sink
        for r in range(1, self.right_count + 1):
            dinic.add_edge(self.left_count + r, sink, 1)

        max_matching = dinic.compute_max_flow(source, sink)

        # Extract matched pairs (capacity > 0 filters out reverse residual edges)
        matches: list[tuple[int, int]] = []
        for l in range(1, self.left_count + 1):
            for edge in dinic.adj[l]:
                if edge.capacity > 0 and edge.flow == 1 and edge.to != source:
                    right_idx = edge.to - self.left_count - 1
                    matches.append((l - 1, right_idx))

        return max_matching, matches
```

---

## 📘 Chapter 4: Performance, Core Guarantees & Systems Architecture

### 1. Why Dinic's Algorithm Works (Core Guarantees)

Let's walk through the four simple guarantees that make Dinic's algorithm both rock-solid and fast in practice:

*   **No Cycles in the Level Graph:** When you run BFS, you only keep edges that step strictly forward one layer (`level[v] == level[u] + 1`). Because every edge moves to a deeper layer, you can never loop back to a node you already visited—turning the residual graph into a clean, cycle-free DAG for that phase.
*   **No Re-Visiting Dead Ends (`ptr` Pointer):** During DFS, `ptr[u]` remembers where you left off in node `u`'s adjacency list. If an edge is saturated or leads to a dead end that cannot reach the sink, `ptr[u]` moves forward once and never looks back during that phase. That single pointer trick keeps DFS from wasting time re-checking hopeless paths.
*   **The Sink Always Moves Farther Away:** Because DFS pushes a blocking flow until no shortest paths remain in the current level graph, any new path found in the next phase has to be longer. That means `level[sink]` grows by at least `1` each phase (`new_level[sink] > old_level[sink]`). Since the longest simple path has at most `V - 1` edges, Dinic's outer loop finishes in at most `V - 1` phases.
*   **Why Bipartite Matching Runs in `O(E * sqrt(V))`:** On unit networks (every edge has capacity `1` and every intermediate node has at most `1` unit of flow passing through it), something special happens:
    - Once you finish `sqrt(V)` phases, the shortest remaining path to the sink has length at least `sqrt(V)`.
    - Because paths cannot share vertices, there can be at most `V / sqrt(V) = sqrt(V)` remaining augmenting paths left in the entire graph.
    - Each remaining phase pushes at least one path, so you can need at most `sqrt(V)` more phases—giving at most `2 * sqrt(V)` phases total, each taking `O(E)` work.

---

### 2. Explicit Complexity Deconstruction

| Algorithm / Workload | Time (Best / Avg / Worst) | Auxiliary Space | Output Space | Why This Bound Holds |
| :--- | :--- | :--- | :--- | :--- |
| **Dinic (General Graph)** | `O(E)` / `O(V^2 * E)` / `O(V^2 * E)` | `O(V + E)` adj list + levels | `O(1)` | At most `V - 1` phases; each phase takes `O(V * E)` DFS blocking flow. |
| **Dinic (Unit Network)** | `O(E * sqrt(V))` | `O(V + E)` | `O(1)` | Number of phases is capped at `2 * sqrt(V)`, with `O(E)` work per phase. |
| **Bipartite Matching** | `O(E * sqrt(V))` | `O(V + E)` | `O(min(L, R))` matches | Reduction adds `V + 2` nodes; every vertex carries at most unit capacity. |
| **Hopcroft-Karp Equivalent**| `O(E * sqrt(V))` | `O(V + E)` | `O(min(L, R))` | Follows the same level-graph + blocking-flow structure as Dinic on unit bipartite graphs. |

---

### 3. Senior Interview Context: Hardware, Memory & Trade-Offs

| Flow Algorithm | General Network | Bipartite Matching | Memory Allocation |
| :--- | :--- | :--- | :--- |
| **Ford-Fulkerson (DFS)** | `O(E * MaxFlow)` | `O(V * E)` | `O(V + E)` |
| **Edmonds-Karp (BFS)** | `O(V * E^2)` | `O(V * E^2)` | `O(V^2)` or `O(V + E)` |
| **Dinic's Algorithm** | `O(V^2 * E)` | `O(E * sqrt(V))` | `O(V + E)` |
| **Push-Relabel (FIFO)** | `O(V^3)` | `O(V^3)` | `O(V^2)` |

*   **Why Dinic Beats Edmonds-Karp in Practice**:
    Edmonds-Karp executes a full BFS from scratch for *every single augmenting path*, pushing only a trickle of flow each time. Dinic executes BFS *once per phase*, builds a level DAG, and then saturates multiple paths in a single DFS sweep. On typical graphs, Dinic finishes in 5-10 phases, running 100x faster than Edmonds-Karp.
*   **Current-Edge Optimization (`ptr` array)**:
    Without the `ptr` array, the DFS could repeatedly re-explore dead-end paths that have already failed to reach the sink, degrading DFS time from `O(V * E)` to `O(V^2 * E)` per phase. The `ptr` array is what guarantees polynomial bounds.

---

## 🎙️ Senior 45-Minute Verbal Talk Track

| Phase | Time Window | Key Interview Actions |
| :--- | :--- | :--- |
| **1. Problem Modeling & Reduction** | Minutes 00 - 05 | Recognize bipartite constraints (two disjoint sets, non-overlapping pairs). Construct Super-Source `S` and Super-Sink `T` with capacity `1`. State target complexity `O(E * sqrt(V))` via Dinic / Hopcroft-Karp. |
| **2. Baseline vs Dinic Architecture** | Minutes 05 - 10 | Explain why Edmonds-Karp (`O(V * E^2)`) is too slow for `10^4` vertices. Introduce Dinic: BFS level graph + DFS blocking flow with dead-end pruning. |
| **3. Key Guarantees & Proofs** | Minutes 10 - 20 | Show that `level[sink]` strictly increases each phase (`<= V` phases). Explain how `ptr[u]` guarantees each edge is traversed at most once per dead-end in DFS. Derive the `<= 2 * sqrt(V)` phase bound on unit networks. |
| **4. Clean Production Implementation** | Minutes 20 - 35 | Implement `DinicMaxFlow` with reverse edge index pointers and `ptr` array. Build `BipartiteMatcher` with 1-based index offsets and extract matched pairs where `capacity > 0` and `flow == 1`. |
| **5. Verification & System Scaling** | Minutes 35 - 45 | Verify edge cases: disconnected components, unbalanced bipartition (`|L| != |R|`). Break down Time `O(E * sqrt(V))` and Auxiliary Space `O(V + E)`. Discuss weighted variants (Min-Cost Max-Flow). |

### Verbal Script Excerpts

*   **Opening (Minutes 00-05)**: *"This matching problem can be modeled as Maximum Bipartite Matching, which reduces to Maximum Flow. By creating a super-source connecting to all workers with capacity 1 and a super-sink receiving flow from all tasks with capacity 1, the maximum flow value gives the maximum matching. Because all capacities are 1 and nodes have unit degree, this forms a unit network where Dinic's Algorithm runs in `O(E * sqrt(V))` time."*
*   **Explaining the Core Guarantees (Minutes 10-20)**: *"Think of Dinic as alternating between two jobs: BFS builds a one-way layered DAG where edges only step forward by `+1` depth, so cycles are impossible. Then DFS pushes as much flow as it can through that DAG. The key speedup is the `ptr` array—once an edge out of `u` is full or hits a dead end, `ptr[u]` moves past it so we never waste time checking that dead end again in the same phase."*
*   **Why Bipartite Matching Is So Fast (Minutes 35-45)**: *"Why does Dinic finish in `O(E * sqrt(V))` here? After `sqrt(V)` phases, `level[sink]` is at least `sqrt(V)`, meaning every remaining path needs at least `sqrt(V)` vertices. Since vertices can't be shared across paths in a unit network, at most `V / sqrt(V) = sqrt(V)` paths can remain—capping the total phases at `2 * sqrt(V)`."*

---

## 📘 Chapter 5: Integration, Problems & Misconceptions

### 1. Progressive Practice Ladder
1.  **Maximum Bipartite Matching**: Worker-task assignment via Dinic reduction.
2.  **Maximum Number of Accepted Invitations** ([LeetCode 1820](https://leetcode.com/problems/maximum-number-of-accepted-invitations/)): Classic bipartite matching problem.
3.  **Distinct Echo Substrings / Path Routing**: Modeling vertex-disjoint path finding using node-splitting (splitting each node `v` into `v_in` and `v_out` with capacity 1).

### 2. Concrete Edge-Case Dry Runs

Before you wrap up an interview solution, walk your interviewer through these three boundary cases to prove your implementation will not crash or return wrong counts:

1.  **Disconnected Components:**
    *   *Input:* `V = 4` (`S = 0`, `T = 3`), edges `0 -> 1` (cap `5`) and `2 -> 3` (cap `5`), with no edge bridging `{0, 1}` to `{2, 3}`.
    *   *Trace:* Phase 1 BFS sets `level[0] = 0`, `level[1] = 1`, while `level[2] = -1` and `level[3] = -1`. Because `level[sink] == -1`, `BfsBuildLevelGraph` / `_bfs` immediately returns `false`, and `ComputeMaxFlow` returns `0`.
2.  **Unbalanced Bipartitions (`|L| != |R|`):**
    *   *Input:* `leftCount = 3` (`L = {0, 1, 2}`), `rightCount = 1` (`R = {0}`), edges `(0, 0)`, `(1, 0)`, `(2, 0)`.
    *   *Trace:* `S` (`0`) connects to `L` (`1, 2, 3`) with capacity `1` each. All three connect to `R` (`4`) with capacity `1`, and `4 -> T` (`5`) has capacity `1`. Phase 1 pushes `1` unit along `0 -> 1 -> 4 -> 5`, saturating `4 -> 5`. Phase 2 BFS sees `4 -> 5` has residual `0`, so `level[5] == -1` and it returns `MaxMatching = 1` with `Matches = [(0, 0)]`.
3.  **Empty or Zero-Capacity Graphs:**
    *   *Input A (Empty Bipartition):* `leftCount = 0`, `rightCount = 3`, no edges. `totalNodes = 0 + 3 + 2 = 5`, `S = 0`, `T = 4`. No edges leave `S`, so Phase 1 BFS leaves `level[4] = -1` and returns `(0, [])`.
    *   *Input B (Zero-Capacity Edge):* `0 -> 1` (cap `0`), `1 -> 2` (cap `5`), `S = 0`, `T = 2`. In BFS, `edge.Capacity - edge.Flow > 0` is `0 > 0` (false), so `0 -> 1` is skipped, `level[2] = -1`, and max flow cleanly returns `0`.

### 2. Common Misconceptions & Traps
*   *Incorrect Idea*: Forgetting to reset the `ptr` array between phases.
    *   *Correction*: The `ptr` array tracks dead ends *only for the current level graph*. When BFS discovers new shortest paths and increments `level`, `ptr` must be reset to 0 across all vertices.
*   *Incorrect Idea*: Re-traversing reverse residual edges in BFS.
    *   *Correction*: In BFS, an edge `(u, v)` is only valid if its residual capacity `edge.Capacity - edge.Flow > 0`. Attempting to traverse saturated edges corrupts the level assignments.

---

> 🧭 **Navigation:** [← Previous Day](Week_15_Day_03_Network_Flow_Basics_Instructional.md) • [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [Next Day →](Week_15_Day_05_Design_Patterns_Extensions_Instructional.md)
