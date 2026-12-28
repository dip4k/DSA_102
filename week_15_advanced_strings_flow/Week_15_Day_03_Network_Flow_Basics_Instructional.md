# 📘 Week 15, Day 3: Network Flow Fundamentals — Edmonds-Karp & Min-Cut Theorem

> 🧭 **Navigation:** [← Previous Day](Week_15_Day_02_Segment_Trees_Range_Queries_Instructional.md) • [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [Next Day →](Week_15_Day_04_Network_Flow_Applications_Instructional.md)
> 
> 💡 **Instructor Note:** *Not all sections or topics are mandatory. Focus on the physical intuition of residual graphs: forward edges consume capacity; backward edges represent the ability to undo prior flow decisions.*

---

## 🎯 Learning Objectives

*   **Residual Graph Mental Model**: Master how residual graphs model both forward available capacity and backward "undo" capabilities.
*   **The Edmonds-Karp Guarantee**: Understand why BFS-based augmenting paths guarantee polynomial termination in `O(V * E^2)` time, avoiding the worst-case traps of DFS (Ford-Fulkerson).
*   **Max-Flow Min-Cut Duality**: Understand why the bottleneck capacity across the minimum `s-t` cut equals the maximum flow value, and implement exact cut extraction.
*   **Dual-Language Production Code**: Implement robust C# (.NET 8/9) and Python (3.11+) solvers with full edge-level residual tracking and cut partition extraction.

---

## 📖 Chapter 1: Context & Motivation

### 1. The Engineering Challenge: The Network Routing Bottleneck

Consider a distributed telemetry pipeline or cloud CDN routing video traffic from an ingestion origin (Source `S`) to an edge distribution gateway (Sink `T`) through intermediate routers.
Each link between routers has a bandwidth capacity (Gigabits per second). What is the maximum throughput that can be routed across the network simultaneously without exceeding any link capacity?

A greedy approach fails immediately: picking an early path can consume critical intermediate edges, starving alternative paths and capping your total throughput below the true maximum.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    S["🚰 Source S"] -->|"cap: 10"| A["🔀 Node A"]
    S -->|"cap: 10"| B["🔀 Node B"]
    A -->|"cap: 1 (trap)"| B
    A -->|"cap: 10"| T["🎯 Sink T"]
    B -->|"cap: 10"| T

    style S fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style A fill:#fff3e0,stroke:#f57c00,color:#e65100
    style B fill:#fff3e0,stroke:#f57c00,color:#e65100
    style T fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
```

Suppose a greedy algorithm first sends `1` unit along `S -> A -> B -> T`. Now `S -> A` only has `9` units left and `B -> T` only has `9` units left, so without a way to undo that choice, you could only send `9` more via `S -> A -> T` and `9` more via `S -> B -> T` (total `19` instead of `20`).
**Network Flow** solves this by introducing **residual backward edges**: whenever `f` units of flow are sent along `(u -> v)`, a backward edge `(v -> u)` with residual capacity `f` is added to the residual graph. Future augmenting paths can push flow backward along `B -> A` (via `S -> B -> A -> T`), effectively **canceling** the bad `A -> B` decision and reaching the true maximum of `20`.

Here is the exact step-by-step residual trace showing how that cancellation works:

1. **Step 1 (The Greedy Trap):** We push `1` unit along `S -> A -> B -> T`. Forward capacities shrink by `1`, and backward "undo" capacities grow by `1` (notably `B -> A` now has residual capacity `1`).
2. **Step 2 (Direct Path `S -> A -> T`):** We push the remaining `9` units along `S -> A -> T`. Now `S -> A` is completely full (`0` remaining), and `A -> T` has `1` unit left.
3. **Step 3 (Backward-Edge Cancellation):** BFS discovers `S -> B -> A -> T`. It uses `1` unit of the *backward* edge `B -> A`, which cancels out the `1` unit we mistakenly sent from `A` to `B` in Step 1. Effectively, `S -> A` now feeds `A -> T` (`10` units), and `S -> B` takes over the `1` unit going to `T`.
4. **Step 4 (Final Direct Path `S -> B -> T`):** With `S -> B` and `B -> T` both having `9` units left, we push `9` more units directly to `T`. All outgoing edges from `S` are now `0`, so the algorithm stops at `20`.

| Step | Augmenting Path | Bottleneck Flow | Residual Forward Edges | Residual Backward Edges | Total Flow |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Start** | `—` | `—` | `S->A: 10, S->B: 10, A->B: 1, A->T: 10, B->T: 10` | `None (all 0)` | `0` |
| **1** | `S -> A -> B -> T` | `1` | `S->A: 9, S->B: 10, A->B: 0, A->T: 10, B->T: 9` | `A->S: 1, B->A: 1, T->B: 1` | `1` |
| **2** | `S -> A -> T` | `9` | `S->A: 0, S->B: 10, A->B: 0, A->T: 1, B->T: 9` | `A->S: 10, B->A: 1, T->A: 9, T->B: 1` | `10` |
| **3** | `S -> B -> A -> T` | `1` | `S->A: 0, S->B: 9, A->B: 1, A->T: 0, B->T: 9` | `A->S: 10, B->S: 1, B->A: 0, T->A: 10, T->B: 1` | `11` |
| **4** | `S -> B -> T` | `9` | `S->A: 0, S->B: 0, A->B: 1, A->T: 0, B->T: 0` | `A->S: 10, B->S: 10, B->A: 0, T->A: 10, T->B: 10` | `20` |

---

## 🧠 Chapter 2: Mental Model & Core Rules

### 1. The Three Rules of a Valid Flow

Think of a flow network as a system of water pipes where every pipe has a maximum width. A valid flow `f` in a network with capacities `c(u, v)` must obey three simple rules:

1. **Capacity Rule (Don't Burst the Pipe)**: Flow on any edge can never be negative and can never exceed its physical capacity:
   `0 <= f(u, v) <= c(u, v)` for all `u, v in V`
2. **Two-Way Accounting (Residual Capacity)**: Sending flow forward reduces how much more you can send forward, and increases how much you can "undo" backward:
   - Forward residual capacity: `c_f(u, v) = c(u, v) - f(u, v)`
   - Backward residual capacity (undo): `c_f(v, u) = f(u, v)`
3. **Flow Conservation (What Goes In Must Come Out)**: For every intermediate router `u != s, t`, total incoming flow equals total outgoing flow:
   `sum(incoming f(v, u)) == sum(outgoing f(u, w))`

### 2. Max-Flow Min-Cut Theorem

An **`s-t` Cut** splits all vertices `V` into two disjoint groups: `S` (which holds the source `s`) and `T` (which holds the sink `t`).
The **Capacity of a Cut `(S, T)`** is the sum of capacities of all original edges crossing from `S` into `T`:
`cap(S, T) = sum(c(u, v))` for all `u in S, v in T`.

**The Min-Cut Theorem**:
The maximum flow you can push from `s` to `t` is always equal to the tightest bottleneck capacity separating `s` from `t`:
`max_flow == min_cut_capacity(S, T)`

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    subgraph S ["🟦 Source Partition S"]
        direction TB
        s["🚰 Source s"]
        u1["🔀 Node u1"]
        s --> u1
    end

    subgraph T ["🟩 Sink Partition T"]
        direction TB
        v1["🔀 Node v1"]
        t["🎯 Sink t"]
        v1 --> t
    end

    s -->|"🔥 Saturated Cut Edge c(s, v1)"| v1
    u1 -->|"🔥 Saturated Cut Edge c(u1, t)"| t

    style s fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style u1 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style v1 fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
    style t fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
```

Once maximum flow is reached, there is no path left from `s` to `t` in the residual graph. Running one final BFS from `s` on the residual graph gives us the exact cut:
- Set `S`: all vertices reachable from `s` via edges with `residual_capacity > 0`.
- Set `T`: all unreachable vertices (`V \ S`).
- Cut Edges: all original edges `(u, v)` where `u in S`, `v in T`, and `f(u, v) == c(u, v)` (completely saturated).

### 3. Pattern Recognition: When to Reach for Max-Flow / Min-Cut

In an unseen FAANG interview problem, nobody will say *"use Edmonds-Karp here."* Instead, look for these four structural triggers:

1. **Bipartite Matching & Assignment ("Pair Group A with Group B under limits"):**
   - *Clue:* Assigning workers to tasks, drivers to riders, or students to mentors where each item has a maximum count (`1` for one-to-one matching, or `k` for multi-slot assignment).
   - *Modeling:* Add a super-source `S` connected to every item in Group A (capacity = its assignment limit), connect compatible pairs `A -> B` (capacity `1`), and connect every item in Group B to a super-sink `T` (capacity = its slot limit).
2. **Disjoint Paths ("How many independent routes exist?"):**
   - *Clue:* Finding the maximum number of routes from `S` to `T` that do not share any roads (edge-disjoint) or do not share any intersections (vertex-disjoint).
   - *Modeling:* Give every edge a capacity of `1` so each link can carry at most one path.
3. **Bottleneck Partitioning into Two Groups (Min-Cut):**
   - *Clue:* You must split items into two competing groups (e.g., Foreground vs. Background pixels, Keep vs. Drop projects, Server Cluster A vs. B) where separating linked items or picking certain combinations incurs a penalty.
   - *Modeling:* Connect Group-1 anchors to `S`, Group-2 anchors to `T`, and link interacting items with their separation penalty as edge capacity. By the Min-Cut Theorem, the minimum penalty to separate `S` and `T` equals the Max-Flow.
4. **Vertex Capacities (The Node-Splitting Trick):**
   - *Clue:* An intermediate router, intersection, or server has its own throughput cap `cap(v)` regardless of how many incoming wires it has.
   - *Modeling:* Split node `v` into two nodes `v_in` and `v_out` connected by a single directed edge `v_in -> v_out` with capacity `cap(v)`. Route all incoming edges into `v_in` and all outgoing edges out of `v_out`.
5. **Constraint Sanity Check:**
   - Max-Flow solutions shine when `V <= 500` and `E <= 5,000` with non-negative integer capacities. If `V` is `10^5`, look for a simpler greedy, DP, or graph traversal approach instead.

---

## 💻 Chapter 3: Production-Grade Dual-Language Implementations

### 1. Modern C# Implementation (.NET 8/9)

```csharp
using System;
using System.Collections.Generic;

namespace AdvancedFlow;

public class FlowNetworkResult
{
    public int MaxFlow { get; init; }
    public HashSet<int> SourcePartition { get; init; } = new();
    public HashSet<int> SinkPartition { get; init; } = new();
    public List<(int From, int To, int Capacity)> CutEdges { get; init; } = new();
}

public class EdmondsKarpMaxFlow
{
    private readonly int _nodes;
    private readonly int[,] _capacity;
    private readonly int[,] _residual;
    private readonly List<int>[] _adj;

    public EdmondsKarpMaxFlow(int nodes)
    {
        if (nodes <= 0) throw new ArgumentOutOfRangeException(nameof(nodes));
        _nodes = nodes;
        _capacity = new int[nodes, nodes];
        _residual = new int[nodes, nodes];
        _adj = new List<int>[nodes];
        for (int i = 0; i < nodes; i++) _adj[i] = new List<int>();
    }

    /// <summary>
    /// Adds a directed edge with specified capacity from u to v.
    /// </summary>
    public void AddEdge(int u, int v, int cap)
    {
        if (u < 0 || u >= _nodes || v < 0 || v >= _nodes)
            throw new ArgumentOutOfRangeException("Vertex index out of bounds.");
        if (cap < 0) throw new ArgumentException("Capacity must be non-negative.");

        // Use += so multiple parallel edges between the same (u, v) accumulate into one combined pipe
        _capacity[u, v] += cap;
        _residual[u, v] += cap;
        _adj[u].Add(v);
        _adj[v].Add(u); // Add reverse link so BFS can traverse backward residual capacity later
    }

    /// <summary>
    /// Computes Maximum Flow and extracts the Minimum s-t Cut in O(V * E^2) time.
    /// </summary>
    public FlowNetworkResult ComputeMaxFlowAndMinCut(int source, int sink)
    {
        if (source < 0 || source >= _nodes || sink < 0 || sink >= _nodes || source == sink)
            throw new ArgumentException("Invalid source or sink vertex.");

        int maxFlow = 0;
        int[] parent = new int[_nodes];

        // Step 1: Augment along shortest paths using BFS
        while (BfsAugmentingPath(source, sink, parent))
        {
            int pathFlow = int.MaxValue;

            // Find bottleneck capacity along path
            for (int v = sink; v != source; v = parent[v])
            {
                int u = parent[v];
                pathFlow = Math.Min(pathFlow, _residual[u, v]);
            }

            // Apply residual updates
            for (int v = sink; v != source; v = parent[v])
            {
                int u = parent[v];
                _residual[u, v] -= pathFlow;
                _residual[v, u] += pathFlow;
            }

            maxFlow += pathFlow;
        }

        // Step 2: Extract Minimum Cut via BFS on final residual network
        var sourceSet = new HashSet<int>();
        var queue = new Queue<int>();
        sourceSet.Add(source);
        queue.Enqueue(source);

        while (queue.Count > 0)
        {
            int u = queue.Dequeue();
            foreach (int v in _adj[u])
            {
                if (!sourceSet.Contains(v) && _residual[u, v] > 0)
                {
                    sourceSet.Add(v);
                    queue.Enqueue(v);
                }
            }
        }

        var sinkSet = new HashSet<int>();
        for (int i = 0; i < _nodes; i++)
        {
            if (!sourceSet.Contains(i)) sinkSet.Add(i);
        }

        var cutEdges = new List<(int From, int To, int Capacity)>();
        foreach (int u in sourceSet)
        {
            foreach (int v in _adj[u])
            {
                // Only include original forward edges crossing from S to T (not 0-capacity reverse links)
                if (sinkSet.Contains(v) && _capacity[u, v] > 0)
                {
                    cutEdges.Add((u, v, _capacity[u, v]));
                }
            }
        }

        return new FlowNetworkResult
        {
            MaxFlow = maxFlow,
            SourcePartition = sourceSet,
            SinkPartition = sinkSet,
            CutEdges = cutEdges
        };
    }

    private bool BfsAugmentingPath(int source, int sink, int[] parent)
    {
        Array.Fill(parent, -1);
        parent[source] = source; // Sentinel marks source as visited so BFS never loops back

        var queue = new Queue<int>();
        queue.Enqueue(source);

        while (queue.Count > 0)
        {
            int u = queue.Dequeue();

            foreach (int v in _adj[u])
            {
                if (parent[v] == -1 && _residual[u, v] > 0)
                {
                    parent[v] = u;
                    if (v == sink) return true;
                    queue.Enqueue(v);
                }
            }
        }

        return false;
    }
}
```

---

### 2. Idiomatic Python Implementation (Python 3.11+)

```python
from collections import deque
from dataclasses import dataclass, field
from typing import List, Set, Tuple

@dataclass
class FlowResult:
    max_flow: int
    source_partition: Set[int] = field(default_factory=set)
    sink_partition: Set[int] = field(default_factory=set)
    cut_edges: List[Tuple[int, int, int]] = field(default_factory=list)

class EdmondsKarp:
    """
    Edmonds-Karp Max Flow and Min-Cut solver on residual networks.
    Time Complexity: O(V * E^2) | Space Complexity: O(V^2 + E)
    """
    def __init__(self, nodes: int):
        if nodes <= 0:
            raise ValueError("Node count must be positive.")
        self.n = nodes
        self.capacity = [[0] * nodes for _ in range(nodes)]
        self.residual = [[0] * nodes for _ in range(nodes)]
        self.adj: List[List[int]] = [[] for _ in range(nodes)]

    def add_edge(self, u: int, v: int, cap: int) -> None:
        """Adds directed edge from u to v with specified capacity."""
        if not (0 <= u < self.n and 0 <= v < self.n):
            raise ValueError("Vertex index out of bounds.")
        if cap < 0:
            raise ValueError("Capacity must be non-negative.")

        # Use += so multiple parallel edges between the same (u, v) accumulate into one combined pipe
        self.capacity[u][v] += cap
        self.residual[u][v] += cap
        self.adj[u].append(v)
        self.adj[v].append(u)  # Add reverse link so BFS can undo flow later if needed

    def compute_max_flow_and_min_cut(self, source: int, sink: int) -> FlowResult:
        """Computes Maximum Flow and extracts the bottleneck Minimum Cut."""
        if not (0 <= source < self.n and 0 <= sink < self.n) or source == sink:
            raise ValueError("Invalid source or sink vertex.")

        max_flow = 0
        parent = [-1] * self.n

        def bfs() -> bool:
            parent[:] = [-1] * self.n
            parent[source] = source
            q = deque([source])
            while q:
                u = q.popleft()
                for v in self.adj[u]:
                    if parent[v] == -1 and self.residual[u][v] > 0:
                        parent[v] = u
                        if v == sink:
                            return True
                        q.append(v)
            return False

        # Step 1: Augment flow along shortest path
        while bfs():
            path_flow = float('inf')
            curr = sink
            while curr != source:
                p = parent[curr]
                path_flow = min(path_flow, self.residual[p][curr])
                curr = p

            curr = sink
            while curr != source:
                p = parent[curr]
                self.residual[p][curr] -= path_flow
                self.residual[curr][p] += path_flow
                curr = p

            max_flow += int(path_flow)

        # Step 2: Min-Cut partition extraction
        source_set: Set[int] = set()
        q = deque([source])
        source_set.add(source)
        while q:
            u = q.popleft()
            for v in self.adj[u]:
                if v not in source_set and self.residual[u][v] > 0:
                    source_set.add(v)
                    q.append(v)

        sink_set = {i for i in range(self.n) if i not in source_set}
        cut_edges = []
        for u in source_set:
            for v in self.adj[u]:
                # Only include original forward edges crossing from S to T
                if v in sink_set and self.capacity[u][v] > 0:
                    cut_edges.append((u, v, self.capacity[u][v]))

        return FlowResult(
            max_flow=max_flow,
            source_partition=source_set,
            sink_partition=sink_set,
            cut_edges=cut_edges
        )
```

---

## 📘 Chapter 4: Performance, Guarantees & Systems Architecture

### 1. Why Edmonds-Karp Always Finishes Fast

To see why BFS makes such a huge difference, imagine a network with two massive `1,000,000`-unit highways connected by a tiny `1`-unit crossroad in the middle. If you use DFS (plain Ford-Fulkerson), DFS can blindly zig-zag across that `1`-unit crossroad back and forth two million times, nudging the total flow up by `1` per trip until your process times out.

Edmonds-Karp prevents that back-and-forth ping-pong trap by always picking the **fewest-hop path** with BFS:

1. **Shortest hop distances never shrink:** Because BFS always augments along a shortest path first, adding backward edges can never create a shortcut that makes any node closer (in hops) to the source `s` than it was before.
2. **Each bottleneck edge forces a longer detour next time:** Whenever an edge `(u, v)` is the tightest bottleneck on a path and gets completely filled, it disappears from the forward residual graph. Before `(u, v)` can ever become a bottleneck again, a later path has to push flow *backward* along `(v, u)` to reopen it—and that only happens after the shortest hop distance to `u` has grown by at least `2` hops. Since no simple path can have more than `V - 1` hops, any single edge can be the bottleneck at most `V / 2` times.
3. **Guaranteed `O(V * E^2)` runtime:** Across all `E` edges, there can be at most `O(V * E)` augmenting trips in total, no matter how large the edge capacities are. Each trip runs one BFS taking `O(E)` time, giving a rock-solid worst-case bound of `O(V * E^2)`.
4. **Residual Conservation:** At every step, `residual[u, v] + residual[v, u]` always equals the original combined capacity `c(u, v) + c(v, u)`—flow is only ever shifted between forward capacity and backward "undo" credit.

---

### 2. Explicit Complexity Deconstruction

| Operation | Time (Best / Avg / Worst) | Auxiliary Space | Output Space | Why This Bound Holds |
| :--- | :--- | :--- | :--- | :--- |
| **Edmonds-Karp Max Flow**| `O(E)` / `O(V * E^2)` / `O(V * E^2)` | `O(V^2 + E)` matrix + adj | `O(1)` | At most `V * E / 2` augmentations; each BFS takes `O(E)`. |
| **BFS Augmentation Step** | `O(1)` / `O(E)` / `O(E)` | `O(V)` queue + parent | `O(1)` | Explores reachable residual edges in breadth-first order. |
| **Min-Cut Extraction** | `O(V + E)` | `O(V)` visited set | `O(V + E)` cut partitions | Single BFS traversal from source on final residual network. |

---

### 3. Senior Interview Context: Hardware, Memory & Trade-Offs

*   **Why Ford-Fulkerson (DFS) Fails in Production**:
    Ford-Fulkerson using DFS takes arbitrary augmenting paths. On networks with edge capacities up to `C = 10^9`, DFS can augment path flows of size 1 alternately, taking `O(E * C)` iterations (billions of steps) and timing out. If edge capacities are irrational numbers, DFS may fail to terminate entirely and converge to an incorrect non-maximal flow value. Edmonds-Karp with BFS enforces shortest paths, guaranteeing polynomial `O(V * E^2)` execution independent of capacity sizes.
*   **Matrix vs Adjacency List Storage**:
    - **Adjacency Matrix (`int[V, V]`)**: `O(V^2)` memory. Ideal for dense networks (`E approx V^2`) and small graph sizes (`V <= 500`). Provides instant `O(1)` residual lookups and cache-line spatial locality.
    - **Adjacency List with Edge Structs**: `O(V + E)` memory. Essential for large sparse networks (`V >= 10^4`, `E <= 10^5`). Each edge points directly to its opposite residual edge struct via an index pointer `edge.reverseEdgeIndex`.

---

## 🎙️ Senior 45-Minute Verbal Talk Track

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    P1["1. Constraints<br/>(00-05 min)"] --> P2["2. Residual Idea<br/>(05-10 min)"]
    P2 --> P3["3. BFS Guarantee<br/>(10-20 min)"]
    P3 --> P4["4. Clean Code<br/>(20-35 min)"]
    P4 --> P5["5. Edge Cases & Scale<br/>(35-45 min)"]

    style P1 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style P2 fill:#fff3e0,stroke:#f57c00,color:#e65100
    style P3 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style P4 fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
    style P5 fill:#fce4ec,stroke:#c2185b,color:#880e4f
```

1. **Phase 1: Constraints & Flow Modeling (Minutes 00–05)**
   - Identify Source `s`, Sink `t`, and intermediate node capacities.
   - Clarify constraints: `V <= 500`, non-negative integer capacities.
   - Verify whether output requires only the max flow value or also the minimum cut partitions.
2. **Phase 2: Greedy Failure & Residual Graphs (Minutes 05–10)**
   - Show why a greedy path blocks the global optimum (the diagonal choke point).
   - Introduce the residual graph: backward edges allow future paths to undo earlier choices.
3. **Phase 3: Why BFS Guarantees Polynomial Time (Minutes 10–20)**
   - Contrast Ford-Fulkerson DFS hazard (`O(E * MaxFlow)` ping-pong timeout) with Edmonds-Karp BFS.
   - Explain why shortest augmenting paths never shrink hop distances from `s`—each time an edge is saturated, reopening it forces a longer detour, bounding every edge to at most `V / 2` bottleneck appearances (`O(V * E^2)` total).
   - Connect Max-Flow to Min-Cut duality: max flow equals minimum cut capacity.
4. **Phase 4: Clean Production Implementation (Minutes 20–35)**
   - Code `EdmondsKarp` with BFS parent tracking in idiomatic C# (.NET 8/9) or Python.
   - Apply path bottleneck flow: `residual[u, v] -= flow`, `residual[v, u] += flow`.
   - Extract Min-Cut partitions using a post-flow residual BFS from source `s`.
5. **Phase 5: Verification & Architectural Scaling (Minutes 35–45)**
   - Verify termination on zero-flow graphs, parallel edges, and disconnected sink `t`.
   - Deconstruct Time `O(V * E^2)` and Space `O(V^2 + E)`.
   - Mention Dinic's Algorithm (`O(V^2 * E)`) as the natural next step for larger networks.

### Verbal Script Excerpts

*   **Opening (Minutes 00-05)**: *"This problem can be modeled as finding the Maximum Flow in a directed capacity network. Before coding, I'll confirm that capacities are non-negative integers and verify the vertex count `V`. For `V <= 500`, the Edmonds-Karp algorithm provides a reliable, strictly polynomial `O(V * E^2)` solution with `O(V^2)` memory."*
*   **Invariant Articulation (Minutes 10-20)**: *"A naive greedy search fails because an early choice can consume edges needed by other paths. The residual network solves this by maintaining backward edges. When we push `f` flow from `u` to `v`, we add `f` capacity in reverse from `v` to `u`. Pushing flow along a backward edge later cancels out previous flow, redirecting it along a better route. By using BFS rather than DFS to find augmenting paths, shortest hop distances from the source never shrink—reopening any saturated edge forces a longer detour, which guarantees no edge can be the bottleneck more than `V / 2` times and bounds total augmentations to `O(V * E)`."*
*   **Min-Cut Proof (Minutes 35-45)**: *"Once the BFS fails to reach sink `t`, the residual graph has no augmenting paths. We run a BFS starting from source `s` to find all vertices reachable via non-zero residual edges. This reachable set forms partition `S`, and all remaining nodes form partition `T`. The original capacity of all edges directed from `S` to `T` exactly equals our computed max flow, satisfying the Max-Flow Min-Cut Theorem."*

---

## 📘 Chapter 5: Integration, Problems & Misconceptions

### 1. Progressive Practice Ladder
1.  **Edmonds-Karp Max Flow**: Baseline BFS implementation on directed graphs.
2.  **Minimum Cut Extraction**: Partitioning image pixels into foreground and background.
3.  **Network Delay / Bottleneck Link**: Finding the single critical pipe whose failure causes maximum flow reduction.

### 2. Concrete Edge-Case Dry Runs

Walk through these four edge cases by hand before finishing your code in an interview:

1. **Disconnected Sink `t` (Zero Flow):**
   - *Input:* `V = 3`, `source = 0`, `sink = 2`, edge `1 -> 2 (cap 5)` (no outgoing edges from `0`).
   - *Step 1:* The first BFS starts at `0`, finds no outgoing edges with `residual > 0`, and returns `false` immediately. `MaxFlow` stays `0`.
   - *Step 2:* Min-Cut BFS from `0` visits only `{0}`. So `S = {source}` (`{0}`), `T = V \ {source}` (`{1, 2}`), and `CutEdges = []` (total cut capacity `0 == MaxFlow`).
2. **Parallel Edges Between the Same `(u, v)`:**
   - *Input:* `V = 2`, `source = 0`, `sink = 1`, `AddEdge(0, 1, 4)` followed by `AddEdge(0, 1, 6)`.
   - *Step 1:* Because `AddEdge` uses `+= cap`, `_capacity[0, 1]` and `_residual[0, 1]` both become `10` instead of overwriting `4` with `6`.
   - *Step 2:* BFS finds `0 -> 1` with bottleneck `10`, updates `_residual[0, 1] = 0`, and returns `MaxFlow == 10`. Duplicate entries in `_adj[0]` are harmless because `_residual[0, 1] == 0` skips them on the next BFS.
3. **Zero-Capacity Edges:**
   - *Input:* `V = 3`, `source = 0`, `sink = 2`, edges `0 -> 1 (cap 0)`, `1 -> 2 (cap 5)`, `0 -> 2 (cap 3)`.
   - *Step 1:* BFS ignores `0 -> 1` because `_residual[0, 1] > 0` is false. It augments `0 -> 2` for `3` units.
   - *Step 2:* Next BFS finds no valid path (`MaxFlow == 3`). During Min-Cut extraction, the `_capacity[u, v] > 0` guard ensures the `0`-capacity edge `0 -> 1` is not falsely included in `CutEdges`, leaving `S = {0}`, `T = {1, 2}`, and `CutEdges = [(0, 2, 3)]`.
4. **Backward-Edge Cancellation:**
   - *Input:* Diamond network (`0=S, 1=A, 2=B, 3=T`) with `0->1: 10`, `0->2: 10`, `1->2: 1`, `1->3: 10`, `2->3: 10`.
   - *Trace:* After `0 -> 1 -> 2 -> 3` sends `1` unit and `0 -> 1 -> 3` sends `9` units, `_residual[2, 1]` holds `1`. The path `0 -> 2 -> 1 -> 3` uses that backward edge to cancel the `1 -> 2` flow, and `0 -> 2 -> 3` finishes with `9` more, reaching `MaxFlow == 20` with `CutEdges = [(0, 1, 10), (0, 2, 10)]`.

### 3. Common Misconceptions & Traps
*   *Incorrect Idea*: Adding backward edges with original capacity `c(v, u) = c(u, v)`.
    *   *Correction*: Backward edges initially have `0` capacity. Their capacity increases only when flow is pushed forward. Adding capacity to backward edges initially creates phantom flow loops.
*   *Incorrect Idea*: Assuming Min-Cut edges are simply edges where `residual[u, v] == 0`.
    *   *Correction*: Many edges have 0 residual capacity without being part of the minimum cut (e.g. saturated edges entirely inside set `S` or inside set `T`). The Min-Cut edges strictly cross the boundary from set `S` to set `T` (`u in S, v in T`).

---

> 🧭 **Navigation:** [← Previous Day](Week_15_Day_02_Segment_Trees_Range_Queries_Instructional.md) • [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [Next Day →](Week_15_Day_04_Network_Flow_Applications_Instructional.md)
