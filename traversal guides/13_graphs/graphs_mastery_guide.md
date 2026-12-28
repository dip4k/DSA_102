# 13. Graph Traversal Mastery Guide

**Goal:** Build rock-solid, first-principles intuition for graph traversal and search—from **basic DFS and BFS** all the way to **Tarjan's bridges and Minimum Spanning Trees**.  
**Philosophy:** Stop memorizing templates. Master the physical analogies, understand *why* each invariant holds, and learn how to spot the pattern trigger in an unseen 45-minute interview problem.

---

## 🧭 Curriculum 2.0 Summary Table

| Level | Mental Model | Pointer / Frontier State | Drill Problems |
|---|---|---|---|
| **L1: Basic Movement** | Mark territories. Never revisit. | `queue`/`stack` frontier. | 🟢 200, 🟢 733, 🟡 547 |
| **L2: Iterative & Components** | Explicit control of stack frames. | Outer loop for isolation. | 🟡 133, 🟡 323 |
| **L3: Shortest Paths** | Expand in concentric waves. | Level-sized queue batches. | 🟡 994, 🟡 433, 🟡 785 |
| **L4: Constraints & 0-1** | Directed dependencies & dual-cost. | Indegree array / Deque. | 🟡 207, 🟡 210, 🟡 802, 🔴 1368 |
| **L5: State-Space** | Nodes as complex structural states. | Tuple/String hashed states. | 🟡 752, 🔴 773 |
| **L6: Dijkstra (Weighted)** | Prioritize minimum accumulated cost. | Min-Heap `(dist, node)`. | 🟡 743, 🟡 1631 |
| **L7: Decomposition** | Discovery times map structural flaws. | `tin` and `low` timers. | 🔴 1192 |
| **L8: Spanning Trees** | Cheapest full connectivity. | Sorted edges + DSU. | 🟡 1584, 🔴 1489 |

### 🧭 Pattern Selection Decision Tree

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start["🧭 Graph Problem"] --> Q1{"⚖️ Weighted Edges?"}
    Q1 -->|"No (Unweighted)"| Q2{"🎯 Need Shortest Path?"}
    Q2 -->|"Yes"| BFS["🌊 BFS / Multi-Source BFS (L3)"]
    Q2 -->|"No"| Q3{"🔗 Directed Dependencies?"}
    Q3 -->|"Yes"| Topo["📋 Kahn's Topo Sort (L4)"]
    Q3 -->|"No"| DFS["🔍 DFS / Components (L1-L2)"]
    Q1 -->|"Yes"| Q4{"0/1 Weights Only?"}
    Q4 -->|"Yes"| ZeroOne["⚡ 0-1 BFS with Deque (L4)"]
    Q4 -->|"No (Positive)"| Dijk["🏔️ Dijkstra Min-Heap (L6)"]

    style Start fill:#e8eaf6,stroke:#3f51b5,color:#1a237e
    style BFS fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Topo fill:#fff3e0,stroke:#f57c00,color:#e65100
    style DFS fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
    style ZeroOne fill:#f3e5f5,stroke:#8e24aa,color:#4a148c
    style Dijk fill:#fce4ec,stroke:#d81b60,color:#880e4f
```

---

## L1 — Physical Layer: Basic Movement (DFS / BFS)

### Intuitive Hook & First-Principles Progression
Imagine you are exploring a dark, sprawling maze with chalk in your pocket. Every time you step into a new room, you draw a chalk `X` on the floor. If you ever peek down a hallway and see a room that already has an `X`, you don't even bother walking in—you already know it's been claimed.

- **Naive Baseline:** If you explore paths without tracking where you have been, any cycle in the graph (such as `A -> B -> A`) traps you in an infinite loop. Even in a directed acyclic graph (DAG), two different paths leading to the same node will cause you to re-explore its entire downstream subgraph, blowing up to exponential `O(2^V)` time.
- **Computational Bottleneck:** Redundant re-exploration of already-discovered nodes and their neighbors.
- **Pattern Pivot:** Maintain a `visited` set (or boolean array) alongside a frontier (`queue` for BFS, `stack`/recursion for DFS). The key invariant is **mark on discovery, not on pop**: the moment you see an unvisited neighbor and put it into your frontier, mark it visited immediately. That way, no other neighbor can enqueue the same node a second time.
- **How to Spot It:** Any problem asking "can I reach X from Y?", "flood fill this region", or "count/explore everything connected to this starting cell" with unweighted edges is an L1 traversal.

### Clarifying Bounds & Contracts
- Can the graph be empty (`N == 0`), or can `start` be out of bounds? Always guard against null/empty inputs before indexing `adj[start]`.
- Is the graph directed or undirected? (Undirected edges must be added in both directions.)
- Can we mutate the input grid in-place (like setting `'1'` to `'0'` in Number of Islands), or should we preserve the input using a separate `visited` set?

### What to Say Out Loud
> "Since edges are unweighted and I just need to explore all reachable nodes without revisiting any node in a cycle, I'll use BFS (or DFS) with a `visited` set. To prevent duplicate entries in the queue, I'll mark each neighbor as visited the moment I enqueue it, guaranteeing `O(V + E)` time."

### Visual State Transition (BFS)
*Graph: `A-B`, `A-C`, `B-D`. Start at `A`.*

| Step | Current `u` | Queue (Frontier) | Visited Set | Action / Invariant |
|---|---|---|---|---|
| 1 | - | `[A]` | `{A}` | Push start node, mark visited immediately. |
| 2 | `A` | `[B, C]` | `{A, B, C}` | Pop `A`, push unvisited neighbors (`B`, `C`), mark them. |
| 3 | `B` | `[C, D]` | `{A, B, C, D}` | Pop `B`, push `D`, mark visited. |
| 4 | `C` | `[D]` | `{A, B, C, D}` | Pop `C`, no unvisited neighbors. |
| 5 | `D` | `[]` | `{A, B, C, D}` | Pop `D`, no unvisited neighbors. Frontier empty. |

### Complexity Deconstruction
- **Time Complexity:** `O(V + E)` — Every vertex enters the queue at most once (`O(V)`), and we inspect each edge at most twice in an undirected graph or once in a directed graph (`O(E)`).
- **Auxiliary Space:** `O(V)` — The `visited` set and `queue` each hold at most `V` vertices.
- **Output Space:** `O(1)` for a reachability check or count (or `O(V)` if returning the traversal order list).

### Complete Commented Code

**Python:**
```python
from collections import deque

def bfs(start: int, adj: list[list[int]]) -> list[int]:
    # Guard against empty graph or out-of-bounds start node
    if not adj or start < 0 or start >= len(adj):
        return []

    # 1. Initialize frontier (queue) and mark territory (visited set) immediately
    queue = deque([start])
    visited = {start}
    order = []

    # 2. Process nodes until the frontier is exhausted
    while queue:
        u = queue.popleft()
        order.append(u)

        # 3. Explore immediate unvisited neighbors
        for v in adj[u]:
            if v not in visited:
                # 4. Invariant: Mark visited IMMEDIATELY to prevent duplicate enqueuing
                visited.add(v)
                queue.append(v)

    return order
```

**C#:**
```csharp
public List<int> BFS(int start, List<int>[] adj) {
    // Guard against null/empty graph or out-of-bounds start node
    if (adj == null || adj.Length == 0 || start < 0 || start >= adj.Length) {
        return new List<int>();
    }

    // 1. Initialize frontier (queue) and mark territory (visited set) immediately
    var queue = new Queue<int>();
    var visited = new HashSet<int>();
    var order = new List<int>();

    queue.Enqueue(start);
    visited.Add(start);

    // 2. Process nodes until the frontier is exhausted
    while (queue.Count > 0) {
        int u = queue.Dequeue();
        order.Add(u);

        // 3. Explore immediate unvisited neighbors
        foreach (int v in adj[u]) {
            // 4. Invariant: HashSet.Add returns true only if newly added (marked immediately)
            if (visited.Add(v)) {
                queue.Enqueue(v);
            }
        }
    }

    return order;
}
```

### Concrete Edge-Case Dry Run
- **Empty graph (`adj = []`):** Guard triggers immediately and returns `[]` without throwing `IndexOutOfRangeException`.
- **Single isolated node (`adj = [[]]`, `start = 0`):** Enqueues `0`, pops `0`, neighbor loop does 0 iterations, returns `[0]`.
- **Self-loop (`0 -> 0`):** `0` is already in `visited`, so `0 not in visited` is false—ignored safely.

### ⚠️ Gotchas & Pitfalls
- **Queue Duplication (BFS):** Waiting until a node is *popped* to mark it visited lets multiple neighbors enqueue the same node, causing memory blowup on dense graphs.
- **Grid Mutation Overwrites:** Mutating an input matrix in-place (e.g., `grid[r][c] = -1`) without checking whether the caller still needs the original grid.
- **Empty Input Crashes:** Indexing `adj[start]` when `adj` is empty or `start` is invalid.

### 🎯 Drill Problems
- 🟢 [LeetCode 200: Number of Islands]
- 🟢 [LeetCode 733: Flood Fill]
- 🟡 [LeetCode 547: Number of Provinces]

---

## L2 — Structural Layer: Iterative DFS + Components

### Intuitive Hook & First-Principles Progression
Picture an archipelago of separate islands. Walking around one island explores every beach on *that* island, but it will never get you across the ocean to the others. You need a boat (an outer loop over all nodes `0 .. n - 1`) to drop you onto any island you haven't stepped on yet. And instead of relying on your mental memory (recursive call stack, which can overflow on a 100,000-node chain), you carry a physical notepad (an explicit `stack`).

- **Naive Baseline:** Running a single DFS/BFS from node `0` misses disconnected islands. Running recursive DFS on a deep linear chain (`V = 10^5`) triggers a `StackOverflowException` (C#) or `RecursionError` (Python).
- **Computational Bottleneck:** Implicit call-stack depth limits and unreachable disconnected components.
- **Pattern Pivot:** Wrap an **explicit-stack iterative DFS** inside an **outer `for` loop** from `0` to `n - 1`. Each time the outer loop finds an unvisited node `i`, we increment `components` and drain its entire connected component.
- **How to Spot It:** Prompts mentioning "number of provinces", "connected components", "isolated groups", or graphs with large `V` (`10^4`–`10^5`) where recursion might crash.

### Clarifying Bounds & Contracts
- Are nodes labeled `0` to `n - 1`, or `1` to `n`? (If `1`-indexed, size arrays to `n + 1` or subtract `1`.)
- Can `edges` be empty while `n > 0`? (Yes—`n` isolated nodes means `n` components!)
- Are duplicate edges or self-loops possible in `edges`? (`visited` handles both automatically.)

### What to Say Out Loud
> "Because the graph may be disconnected, a single traversal from node 0 isn't enough. I'll iterate over every node `0..n-1`, and each time I hit an unvisited node, I'll increment my component counter and run an iterative DFS with an explicit stack to avoid recursion-depth overflow."

### Visual State Transition (Iterative DFS)
*Graph: `A-B`, `A-C`. Start at `A`.*

| Step | Stack State | Visited Set | Action / Invariant |
|---|---|---|---|
| 1 | `[A]` | `{A}` | Push `A`, mark visited. |
| 2 | `[B, C]` | `{A, B, C}` | Pop `A`, push `B` and `C`, mark both. |
| 3 | `[B]` | `{A, B, C}` | Pop `C`, no unvisited neighbors. |
| 4 | `[]` | `{A, B, C}` | Pop `B`, no unvisited neighbors. |

### Complexity Deconstruction
- **Time Complexity:** `O(V + E)` — The outer loop checks each vertex once, and the inner DFS visits each vertex and edge at most once across all components.
- **Auxiliary Space:** `O(V + E)` — Adjacency list stores `O(V + E)` entries; `visited` and `stack` take `O(V)`.
- **Output Space:** `O(1)` — Returns a single integer count.

### Complete Commented Code

**Python:**
```python
def count_components(n: int, edges: list[list[int]]) -> int:
    # Guard against empty graph
    if n <= 0:
        return 0

    # 1. Build adjacency list for undirected graph
    adj = [[] for _ in range(n)]
    if edges:
        for u, v in edges:
            adj[u].append(v)
            adj[v].append(u)

    visited = set()
    components = 0

    # 2. Outer loop: Launch DFS from every unvisited node to cover disconnected islands
    for i in range(n):
        if i not in visited:
            components += 1
            # 3. Explicit stack safely simulates call stack without recursion depth limits
            stack = [i]
            visited.add(i)

            while stack:
                curr = stack.pop()
                for nei in adj[curr]:
                    if nei not in visited:
                        # 4. Invariant: Mark on push to strictly avoid duplicate stack entries
                        visited.add(nei)
                        stack.append(nei)

    return components
```

**C#:**
```csharp
public int CountComponents(int n, int[][] edges) {
    // Guard against empty graph
    if (n <= 0) return 0;

    // 1. Build adjacency list for undirected graph
    List<int>[] adj = new List<int>[n];
    for (int i = 0; i < n; i++) adj[i] = new List<int>();
    if (edges != null) {
        foreach (var e in edges) {
            adj[e[0]].Add(e[1]);
            adj[e[1]].Add(e[0]);
        }
    }

    var visited = new HashSet<int>();
    int components = 0;

    // 2. Outer loop: Launch DFS from every unvisited node to cover disconnected islands
    for (int i = 0; i < n; i++) {
        if (visited.Add(i)) {
            components++;
            // 3. Explicit stack safely simulates call stack without recursion depth limits
            var stack = new Stack<int>();
            stack.Push(i);

            while (stack.Count > 0) {
                int curr = stack.Pop();
                foreach (int nei in adj[curr]) {
                    // 4. Invariant: Mark on push to strictly avoid duplicate stack entries
                    if (visited.Add(nei)) {
                        stack.Push(nei);
                    }
                }
            }
        }
    }
    return components;
}
```

### Concrete Edge-Case Dry Run
- **`n = 0, edges = []`:** Guard returns `0`.
- **`n = 4, edges = []`:** No edges, so outer loop visits `0, 1, 2, 3` separately and returns `4`.
- **`n = 3, edges = [[0, 1], [1, 2], [2, 0]]`:** Outer loop starts at `0`, DFS visits `{0, 1, 2}`, outer loop skips `1` and `2`, returns `1`.

### ⚠️ Gotchas & Pitfalls
- **Missing the Outer Loop:** Halting after exploring one component and missing isolated nodes.
- **Late Marking on Push:** Pushing to the stack before marking visited lets dense graphs push the same node many times.
- **Recursion Limit Exceeded:** Using recursive DFS on deep graphs (`V = 10^5`) without switching to an explicit stack.

### 🎯 Drill Problems
- 🟡 [LeetCode 133: Clone Graph]
- 🟡 [LeetCode 323: Number of Connected Components in an Undirected Graph]

---

## L3 — Frontier Layer: Shortest Paths & Multi-Source

### Intuitive Hook & First-Principles Progression
Drop a pebble into a still pond and watch the ripples expand in concentric circles. Every point on the first ring is distance 1, every point on the second ring is distance 2, and so on. Now imagine dropping *five* pebbles into the pond at the exact same moment (**Multi-Source BFS**): the ripples still expand outward one ring at a time, and the very first ripple to touch any lily pad tells you the shortest distance from *any* pebble to that lily pad.

- **Naive Baseline:** To find the minimum distance from *any* source (like every rotten orange or every `0` in a matrix) to every cell, running a separate BFS from each source takes `O(K * (V + E))` time, where `K` can be `O(V)`—resulting in `O(V^2)` time!
- **Computational Bottleneck:** Repeating the same BFS waves from `K` different starting points.
- **Pattern Pivot:** Seed the **single queue** with **all sources at once** (at distance 0), mark them all visited, and process the queue in strict `level_size` batches. Freezing `level_size = len(queue)` at the start of each wave ensures you finish every node at distance `d` before incrementing `steps` to `d + 1`.
- **How to Spot It:** "Minimum steps/minutes for X to spread to all cells", "nearest 0/gate/exit from every cell", or "shortest path in an unweighted graph".

### Clarifying Bounds & Contracts
- What if `sources` is empty? (No ripples start; return `0` or `-1` depending on problem contract.)
- What if some nodes are unreachable (e.g., an isolated fresh orange)? You may need to track remaining unvisited targets and return `-1` if any remain.
- Does "0 steps" apply when all targets are already at sources? (Notice in standard wave-counting BFS, you only increment `steps` if the next wave actually discovered new nodes, or return `max(0, steps - 1)`.)

### What to Say Out Loud
> "Instead of running BFS separately from each source—which would be `O(K * (V + E))`—I'll seed one BFS queue with all sources simultaneously at time 0. By snapshotting `level_size` before each wave, I process all nodes at distance `d` together, guaranteeing `O(V + E)` total time."

### Visual State Transition (Level-by-Level)
*Graph: `A-B`, `A-C`, `B-D`. Source: `[A]`.*

| Step | Queue | `level_size` | Current Depth | Action / Invariant |
|---|---|---|---|---|
| 1 | `[A]` | 1 | 0 | Process `A`. Push `B`, `C`. |
| 2 | `[B, C]` | 2 | 1 | Process `B`, `C`. Push `D`. |
| 3 | `[D]` | 1 | 2 | Process `D`. No new neighbors. |

### Complexity Deconstruction
- **Time Complexity:** `O(V + E)` — Every vertex enters the queue at most once regardless of how many sources we start with.
- **Auxiliary Space:** `O(V)` — Queue and `visited` set store at most `V` nodes.
- **Output Space:** `O(1)` — Returns the scalar step count (or `O(V)` if returning a full distance array).

### Complete Commented Code

**Python:**
```python
from collections import deque

def multi_source_bfs(sources: list[int], adj: list[list[int]]) -> int:
    # Guard against empty graph or no starting sources
    if not adj or not sources:
        return 0

    # 1. Initialize frontier with all starting pebbles and mark them visited immediately
    queue = deque(sources)
    visited = set(sources)
    steps = 0

    # 2. Process concentric waves level-by-level
    while queue:
        # 3. Capture the exact size of the current wave before adding next-level nodes
        level_size = len(queue)
        expanded = False

        # 4. Process all nodes strictly within the current wave
        for _ in range(level_size):
            u = queue.popleft()

            for v in adj[u]:
                if v not in visited:
                    # 5. Invariant: Mark immediately to avoid duplicate work
                    visited.add(v)
                    queue.append(v)
                    expanded = True

        # 6. Increment distance only if we actually stepped into a new wave
        if expanded:
            steps += 1

    return steps
```

**C#:**
```csharp
public int MultiSourceBFS(List<int> sources, List<int>[] adj) {
    // Guard against null/empty graph or no starting sources
    if (adj == null || adj.Length == 0 || sources == null || sources.Count == 0) {
        return 0;
    }

    // 1. Initialize frontier with all starting pebbles and mark them visited immediately
    var queue = new Queue<int>(sources);
    var visited = new HashSet<int>(sources);
    int steps = 0;

    // 2. Process concentric waves level-by-level
    while (queue.Count > 0) {
        // 3. Capture the exact size of the current wave before adding next-level nodes
        int levelSize = queue.Count;
        bool expanded = false;

        // 4. Process all nodes strictly within the current wave
        for (int i = 0; i < levelSize; i++) {
            int u = queue.Dequeue();

            foreach (int v in adj[u]) {
                if (visited.Add(v)) {
                    // 5. Invariant: Mark immediately to avoid duplicate work
                    queue.Enqueue(v);
                    expanded = true;
                }
            }
        }

        // 6. Increment distance only if we actually stepped into a new wave
        if (expanded) {
            steps++;
        }
    }
    return steps;
}
```

### Concrete Edge-Case Dry Run
- **Empty `sources`:** Guard returns `0` immediately.
- **All nodes already in `sources`:** Queue pops every source, `expanded` stays `false`, returns `0`.
- **Single source, linear chain `0 -> 1 -> 2`:** Wave 0 pops `0` (pushes `1`, `steps = 1`); Wave 1 pops `1` (pushes `2`, `steps = 2`); Wave 2 pops `2` (`expanded = false`), returns `2`.

### ⚠️ Gotchas & Pitfalls
- **Step Increment Location:** Incrementing `steps` inside the inner neighbor loop or incrementing on the final wave when no new nodes were pushed (off-by-one).
- **Wrong Queue Size Snapshot:** Evaluating `queue.Count` / `len(queue)` directly in the `for` loop condition instead of storing `level_size`, causing nodes from the next level to be processed in the current wave.
- **Missing Base Distances:** Forgetting to mark all initial sources as visited before the `while` loop starts.

### 🎯 Drill Problems
- 🟡 [LeetCode 994: Rotting Oranges]
- 🟡 [LeetCode 433: Minimum Genetic Mutation]
- 🟡 [LeetCode 785: Is Graph Bipartite?]

---

## L4 — Constraint Layer: Topo Sort, Cycles, & 0-1 BFS

This layer handles two distinct upgrades over standard BFS: **directed dependencies** (Kahn's Topological Sort) and **dual-cost 0/1 edges** (0-1 BFS with a Deque).

### Part A: Kahn's Topological Sort (Prerequisites & Cycle Detection)

#### Intuitive Hook & First-Principles Progression
Think of a college course catalog or a multi-step recipe. You can't take *Algorithms* until you've finished *Data Structures*. `indegree[u]` is simply the number of locked padlocks on course `u`. The moment you finish a prerequisite, you unlock one padlock on every dependent course. Whenever a course's padlock count hits `0`, it's ready to take!

- **Naive Baseline:** Repeatedly scanning all `V` courses to find one with zero unresolved prerequisites takes `O(V^2 + E)` time.
- **Computational Bottleneck:** Rescanning the entire vertex list on every step to discover which node just became unlocked.
- **Pattern Pivot (Kahn's Algorithm):** Keep a `queue` containing **only** nodes whose `indegree == 0`. When you pop `u`, decrement `indegree[v]` for each neighbor `v`, and push `v` the instant `indegree[v]` hits `0`. If a cycle exists (like `A` requires `B` and `B` requires `A`), their indegrees never hit `0`, so `len(topo_order) < num_courses`.
- **How to Spot It:** "Prerequisites", "dependency order", "build order", "task scheduling", or "detect a cycle in a directed graph".

#### Clarifying Bounds & Contracts
- Notice edge direction: `[dest, src]` in LeetCode Course Schedule means `src -> dest` (`src` must come before `dest`).
- Can `num_courses` be `0` or `1`? Can `prerequisites` be empty? (Empty prerequisites means any order `0..n-1` is valid.)
- What should be returned if a cycle exists? (Usually `[]` for ordering, or `false` for feasibility.)

#### What to Say Out Loud
> "This is a directed dependency graph. I'll compute the `indegree` of every node and seed a queue with all nodes having `indegree == 0`. As I pop each node, I decrement its neighbors' indegrees and enqueue any that hit `0`. At the end, if my output has fewer than `V` nodes, there's a cycle."

#### Visual State Transition (Kahn's Topo Sort)
*Graph: `A -> B`, `A -> C`, `B -> D`, `C -> D`.*

| Node | Initial Indegree | Step 1 (Pop `A`) | Step 2 (Pop `B`) | Step 3 (Pop `C`) | Action / Invariant |
|---|---|---|---|---|---|
| **A** | 0 | (Popped) | - | - | Enqueue `A` initially. |
| **B** | 1 | 0 (Enqueue) | (Popped) | - | Indegree hits 0, enqueue. |
| **C** | 1 | 0 (Enqueue) | 0 | (Popped) | Indegree hits 0, enqueue. |
| **D** | 2 | 2 | 1 | 0 (Enqueue) | Wait until all dependencies clear. |

#### Complexity Deconstruction (Kahn's)
- **Time Complexity:** `O(V + E)` — Computing indegrees takes `O(E)`, and each vertex and edge is processed once.
- **Auxiliary Space:** `O(V + E)` — Adjacency list (`O(V + E)`), `indegree` array (`O(V)`), and `queue` (`O(V)`).
- **Output Space:** `O(V)` — The returned `topo_order` list/array.

#### Complete Commented Code (Kahn's Topo Sort)

**Python:**
```python
from collections import deque

def find_order(num_courses: int, prerequisites: list[list[int]]) -> list[int]:
    if num_courses <= 0:
        return []

    # 1. Build adjacency list and compute indegrees (unresolved prerequisites)
    adj = [[] for _ in range(num_courses)]
    indegree = [0] * num_courses
    if prerequisites:
        for dest, src in prerequisites:
            adj[src].append(dest)
            indegree[dest] += 1

    # 2. Invariant: Queue ONLY contains nodes with indegree == 0
    queue = deque([i for i in range(num_courses) if indegree[i] == 0])
    topo_order = []

    while queue:
        u = queue.popleft()
        topo_order.append(u)

        # 3. Unlock dependent nodes by decrementing their prerequisite count
        for v in adj[u]:
            indegree[v] -= 1
            if indegree[v] == 0:
                queue.append(v)

    # 4. Cycle check: If some nodes stayed locked, a cycle prevented full ordering
    return topo_order if len(topo_order) == num_courses else []
```

**C#:**
```csharp
public int[] FindOrder(int numCourses, int[][] prerequisites) {
    if (numCourses <= 0) return Array.Empty<int>();

    // 1. Build adjacency list and compute indegrees (unresolved prerequisites)
    List<int>[] adj = new List<int>[numCourses];
    for (int i = 0; i < numCourses; i++) adj[i] = new List<int>();
    int[] indegree = new int[numCourses];

    if (prerequisites != null) {
        foreach (var pre in prerequisites) {
            adj[pre[1]].Add(pre[0]);
            indegree[pre[0]]++;
        }
    }

    // 2. Invariant: Queue ONLY contains nodes with indegree == 0
    var queue = new Queue<int>();
    for (int i = 0; i < numCourses; i++) {
        if (indegree[i] == 0) queue.Enqueue(i);
    }

    var topoOrder = new List<int>();

    while (queue.Count > 0) {
        int u = queue.Dequeue();
        topoOrder.Add(u);

        // 3. Unlock dependent nodes by decrementing their prerequisite count
        foreach (int v in adj[u]) {
            indegree[v]--;
            if (indegree[v] == 0) {
                queue.Enqueue(v);
            }
        }
    }

    // 4. Cycle check: If some nodes stayed locked, a cycle prevented full ordering
    return topoOrder.Count == numCourses ? topoOrder.ToArray() : Array.Empty<int>();
}
```

---

### Part B: 0-1 BFS (Dual-Cost Shortest Path with a Deque)

#### Intuitive Hook & First-Principles Progression
Imagine navigating a city where some streets are **free expressways (cost 0)** and others are **toll roads (cost 1)**. Standard BFS fails because a 2-street route using free expressways (cost 0) is cheaper than a 1-street toll road (cost 1). You *could* use Dijkstra's Min-Heap (`O(E log V)`), but because weights are only `0` or `1`, we can do even better!

- **Naive / Better Baseline:** Dijkstra's algorithm works, paying an `O(log V)` heap penalty on every relaxation.
- **Pattern Pivot (0-1 BFS):** Use a **double-ended queue (`deque` / `LinkedList`)**. When you relax an edge `(u, v)` with weight `0`, `v` has the **same** cost as `u`, so you push it to the **front** (`appendleft` / `AddFirst`). When weight is `1`, `v` costs one more, so you push it to the **back** (`append` / `AddLast`). This keeps the deque sorted by cost at all times in `O(1)` per push!
- **How to Spot It:** Shortest path where every move costs either `0` (free / following an existing arrow) or `1` (changing direction / breaking a wall / paying one coin).

#### Complexity Deconstruction (0-1 BFS)
- **Time Complexity:** `O(V + E)` — Each edge relaxes at most once per improvement, and deque front/back operations are `O(1)`—beating Dijkstra's `O(E log V)`.
- **Auxiliary Space:** `O(V)` — `dist` array and `deque` hold `O(V)` items (at most `2V` pushes).
- **Output Space:** `O(V)` — Distance array (or `O(1)` if returning a single target distance).

#### Complete Commented Code (0-1 BFS)

**Python:**
```python
from collections import deque

def zero_one_bfs(n: int, adj: list[list[tuple[int, int]]], src: int) -> list[int]:
    if n <= 0 or not adj or src < 0 or src >= n:
        return []

    # 1. Initialize distances to infinity; src starts at 0
    INF = float('inf')
    dist = [INF] * n
    dist[src] = 0

    # 2. Deque maintains monotonic cost order: front = current cost, back = current cost + 1
    dq = deque([src])

    while dq:
        u = dq.popleft()

        for v, weight in adj[u]:
            # Relax edge only if we found a strictly cheaper path
            if dist[u] + weight < dist[v]:
                dist[v] = dist[u] + weight
                if weight == 0:
                    # 3. Free edge: stays in the current cost tier -> push to front
                    dq.appendleft(v)
                else:
                    # 4. Cost-1 edge: enters next cost tier -> push to back
                    dq.append(v)

    return dist
```

**C#:**
```csharp
public int[] ZeroOneBFS(int n, List<(int node, int weight)>[] adj, int src) {
    if (n <= 0 || adj == null || adj.Length == 0 || src < 0 || src >= n) {
        return Array.Empty<int>();
    }

    // 1. Initialize distances to MaxValue; src starts at 0
    int[] dist = new int[n];
    Array.Fill(dist, int.MaxValue);
    dist[src] = 0;

    // 2. LinkedList acts as a O(1) double-ended queue (Deque)
    var dq = new LinkedList<int>();
    dq.AddFirst(src);

    while (dq.Count > 0) {
        int u = dq.First!.Value;
        dq.RemoveFirst();

        foreach (var (v, weight) in adj[u]) {
            // Guard against overflow when dist[u] is unreachable (not possible from src, but safe)
            if (dist[u] != int.MaxValue && dist[u] + weight < dist[v]) {
                dist[v] = dist[u] + weight;
                if (weight == 0) {
                    // 3. Free edge: stays in the current cost tier -> push to front
                    dq.AddFirst(v);
                } else {
                    // 4. Cost-1 edge: enters next cost tier -> push to back
                    dq.AddLast(v);
                }
            }
        }
    }

    return dist;
}
```

### Concrete Edge-Case Dry Run (L4)
- **Kahn's with Cycle (`numCourses = 2, [[0,1], [1,0]]`):** Both `indegree[0] = 1` and `indegree[1] = 1`. Queue starts empty, `topo_order = []`. Length `0 != 2`, returns `[]`.
- **0-1 BFS with Unreachable Node:** `dist[unreachable]` remains `inf` / `int.MaxValue`; the overflow guard `dist[u] != int.MaxValue` prevents wrap-around.

### ⚠️ Gotchas & Pitfalls
- **Unverified Topo Result:** Forgetting to check `len(topo_order) == num_courses` at the end of Kahn's algorithm, silently returning a partial order when a cycle exists.
- **0-1 BFS Queue Mix-up:** Pushing weight-0 neighbors to the back instead of the front, which breaks the monotonic cost invariant.
- **Marking Visited Too Early in 0-1 BFS:** Unlike standard BFS, do **not** use a boolean `visited` set on push in 0-1 BFS—a node reached via a weight-1 edge might later be reached cheaper via a weight-0 edge! Use `dist[u] + weight < dist[v]` instead.

### 🎯 Drill Problems
- 🟡 [LeetCode 207: Course Schedule]
- 🟡 [LeetCode 210: Course Schedule II]
- 🟡 [LeetCode 802: Find Eventual Safe States]
- 🔴 [LeetCode 1368: Minimum Cost to Make at Least One Valid Path in a Grid] *(0-1 BFS)*

---

## L5 — Abstract Layer: Implicit Graphs (State-Space)

### Intuitive Hook & First-Principles Progression
Not every graph comes with an adjacency list! Think of a 4-dial combination lock starting at `"0000"`. Even though there are no drawn nodes or edges, **every 4-digit combination is a "room"** in an invisible 10,000-room building, and turning one dial up or down by 1 is walking through a door to an adjacent room.

- **Naive Baseline:** Using DFS/backtracking to try all combinations explores exponentially many paths and might spin dials in circles (`"0000" -> "1000" -> "0000"`) or find a 50-turn path before a 4-turn path.
- **Computational Bottleneck:** Lack of shortest-path guarantee in DFS and redundant visits to the same configuration.
- **Pattern Pivot:** Model each configuration as an **immutable state key** (a `string` or `tuple`) in a BFS. Because every transition (one dial turn, one puzzle slide, one character swap) has equal cost `1`, the first time BFS reaches `target` is guaranteed to be the minimum number of moves.
- **How to Spot It:** "Minimum moves/turns/operations to transform state A into state B", sliding puzzles, word ladders, or lock combinations.

### Clarifying Bounds & Contracts
- Can the starting state `"0000"` itself be in `deadends`? (If so, return `-1` immediately—you can't even start!)
- Can `target == "0000"`? (Return `0` immediately.)
- How many states exist? (For a 4-digit lock, `10^4 = 10,000` states, each with `8` neighbors—very small!)

### What to Say Out Loud
> "Even though no graph is given, I can treat each lock combination as a node and each single-dial turn as an unweighted edge. Since we want the minimum number of turns, I'll run BFS from `"0000"`, hashing each immutable string state in a `visited` set and skipping `deadends`."

### Visual State Transition (Open the Lock)

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    S0["🔒 0000 (turns: 0)"] -->|"Dial 0 (+1)"| S1["🔓 1000 (turns: 1)"]
    S0 -->|"Dial 0 (-1)"| S2["🔓 9000 (turns: 1)"]
    S0 -->|"Dial 1 (+1)"| S3["❌ 0100 (Deadend - Pruned)"]
    S1 -->|"Dial 1 (+1)"| S4["🎯 1100 (turns: 2)"]

    style S0 fill:#e8eaf6,stroke:#3f51b5,color:#1a237e
    style S1 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style S2 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style S3 fill:#ffebee,stroke:#c62828,color:#b71c1c
    style S4 fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
```

### Complexity Deconstruction
- **Time Complexity:** `O(B^D * D^2 + M)` where `B = 10` (digits `0–9`), `D = 4` (dials), and `M` is the number of `deadends`. There are `10^4` states, each generating `2 * D = 8` neighbors via `O(D)` string construction.
- **Auxiliary Space:** `O(B^D + M)` — `visited`, `queue`, and `dead` set.
- **Output Space:** `O(1)` — Returns a single integer turn count.

### Complete Commented Code

**Python:**
```python
from collections import deque

def open_lock(deadends: list[str], target: str) -> int:
    dead = set(deadends) if deadends else set()
    if "0000" in dead:
        return -1
    if target == "0000":
        return 0

    # 1. State: immutable 4-digit string; queue holds (state, turns)
    queue = deque([("0000", 0)])
    visited = {"0000"}

    while queue:
        state, turns = queue.popleft()
        if state == target:
            return turns

        # 2. Explore all 8 adjacent state transitions (4 dials, +1 or -1 each)
        for i in range(4):
            digit = int(state[i])
            for move in (-1, 1):
                next_digit = (digit + move) % 10
                next_state = state[:i] + str(next_digit) + state[i + 1:]
                # 3. Invariant: Skip deadends and already-discovered states
                if next_state not in dead and next_state not in visited:
                    visited.add(next_state)
                    queue.append((next_state, turns + 1))

    return -1
```

**C#:**
```csharp
public int OpenLock(string[] deadends, string target) {
    var dead = deadends != null ? new HashSet<string>(deadends) : new HashSet<string>();
    if (dead.Contains("0000")) return -1;
    if (target == "0000") return 0;

    // 1. State: immutable 4-digit string; queue holds (State, Turns)
    var queue = new Queue<(string State, int Turns)>();
    var visited = new HashSet<string> { "0000" };
    queue.Enqueue(("0000", 0));

    while (queue.Count > 0) {
        var (state, turns) = queue.Dequeue();
        if (state == target) return turns;

        // 2. Explore all 8 adjacent state transitions (4 dials, +1 or -1 each)
        for (int i = 0; i < 4; i++) {
            int digit = state[i] - '0';
            foreach (int move in new[] { -1, 1 }) {
                int nextDigit = (digit + move + 10) % 10;
                char[] chars = state.ToCharArray();
                chars[i] = (char)('0' + nextDigit);
                string nextState = new string(chars);

                // 3. Invariant: Skip deadends and already-discovered states
                if (!dead.Contains(nextState) && visited.Add(nextState)) {
                    queue.Enqueue((nextState, turns + 1));
                }
            }
        }
    }
    return -1;
}
```

### Concrete Edge-Case Dry Run
- **`"0000"` in `deadends`:** Returns `-1` immediately before starting BFS.
- **`target == "0000"`:** Returns `0` immediately.
- **Target surrounded by 8 deadends:** BFS exhausts reachable states and returns `-1`.

### ⚠️ Gotchas & Pitfalls
- **Mutable State Hashing:** Putting a Python `list` or C# `int[]` into a `HashSet` fails (unhashable in Python, reference-equality instead of value-equality in C#). Always serialize to `tuple` or `string`.
- **Negative Modulo in C#:** In C#, `(-1) % 10 == -1`, unlike Python where `(-1) % 10 == 9`. Always add `+ 10` before `% 10`: `(digit + move + 10) % 10`.
- **Backtracking vs BFS:** Mutating a shared state array in-place inside BFS corrupts sibling states waiting in the queue.

### 🎯 Drill Problems
- 🟡 [LeetCode 752: Open the Lock]
- 🔴 [LeetCode 773: Sliding Puzzle]

---

## L6 — Weighted Shortest Paths (Dijkstra)

### Intuitive Hook & First-Principles Progression
Suppose you're planning a road trip using GPS. A direct highway might have 1 intersection (1 edge) but take 5 hours, while a 2-road detour takes 3 hours total. Counting hops with standard BFS gives the wrong answer! Instead, Dijkstra acts like an expanding wave of **travel time**: it always steps to the unvisited city with the **smallest total driving time from the start**.

- **Naive Baseline:** Standard BFS or Bellman-Ford relaxes edges without ordering, re-processing nodes whenever a shorter path is found (`O(V * E)`).
- **Computational Bottleneck:** Re-expanding nodes whose distances haven't settled yet.
- **Pattern Pivot:** Use a **Min-Heap (`PriorityQueue`)** keyed by `(accumulated_distance, node)`. Because all edge weights are **non-negative**, the moment a node `u` is popped from the Min-Heap with distance `d`, no future path can ever reach `u` for less than `d` (any detour only adds `>= 0` cost). If `d > dist[u]`, it's a **stale entry** from an older, longer path—skip it immediately!
- **How to Spot It:** "Minimum cost / time / delay / effort" in a graph with **non-negative** edge weights.

> [!NOTE]
> For priority queue internals, zero-allocation min-heaps in .NET (`PriorityQueue<TElement, TPriority>`), and stale-entry pruning strategies, see the [Queues Traversal Mastery Guide](../11_queues/queues_mastery_guide.md#level-6-priority-queue-frontier-best-first).

### Clarifying Bounds & Contracts
- Are all edge weights non-negative (`w >= 0`)? (If negative weights exist, Dijkstra breaks—use Bellman-Ford instead.)
- Can `dist[u] + w` overflow a 32-bit `int`? (Use `long` or check `dist[u] != int.MaxValue` before adding.)
- Are nodes `0`-indexed or `1`-indexed? (LeetCode 743 Network Delay Time is `1`-indexed!)

### What to Say Out Loud
> "Since edge weights are non-negative and vary, standard BFS won't give the shortest weighted path. I'll use Dijkstra's algorithm with a Min-Heap storing `(cost, node)`. Whenever I pop an entry with `d > dist[u]`, I skip it as stale. This runs in `O((V + E) log V)` time."

### Visual State Transition (Dijkstra Stale Skip)

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    A["🎯 A (dist: 0)"] -->|"Cost: 5"| B["📦 B (best: 3)"]
    A -->|"Cost: 2"| C["⚡ C (dist: 2)"]
    C -->|"Cost: 1"| B

    style A fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
    style C fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style B fill:#fff3e0,stroke:#f57c00,color:#e65100
```

| Step | Heap State | Popped `(d, u)` | `dist` Array | Action / Invariant |
|---|---|---|---|---|
| 1 | `[(0, A)]` | `(0, A)` | `A:0` | Process `A`. Updates `B` to 5, `C` to 2. |
| 2 | `[(2, C), (5, B)]` | `(2, C)` | `C:2` | Process `C`. Finds shorter path to `B` (cost 3). |
| 3 | `[(3, B), (5, B)]` | `(3, B)` | `B:3` | Process `B` at cost 3. |
| 4 | `[(5, B)]` | `(5, B)` | `B:3` | **STALE SKIP**: `5 > dist[B] (3)`. Ignored! |

### Complexity Deconstruction
- **Time Complexity:** `O((V + E) log V)` — Each edge can push at most one entry into the Min-Heap, and each heap operation takes `O(log E) = O(log V)` time.
- **Auxiliary Space:** `O(V + E)` — The Min-Heap can hold up to `O(E)` entries in the worst case, plus `O(V)` for `dist`.
- **Output Space:** `O(V)` — The returned `dist` array.

### Complete Commented Code

**Python:**
```python
import heapq

def dijkstra(n: int, adj: list[list[tuple[int, int]]], src: int) -> list[int | float]:
    if n <= 0 or not adj or src < 0 or src >= n:
        return []

    # 1. Initialize distance array with infinity
    dist = [float('inf')] * n
    dist[src] = 0

    # 2. Min-Heap prioritizing lowest accumulated cost (distance, node)
    pq = [(0, src)]

    while pq:
        d, u = heapq.heappop(pq)

        # 3. Invariant check: Skip stale heap entries if a shorter path was already recorded
        if d > dist[u]:
            continue

        # 4. Relax edges to all neighbors
        for v, w in adj[u]:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                heapq.heappush(pq, (dist[v], v))

    return dist
```

**C#:**
```csharp
public int[] Dijkstra(int n, List<(int node, int weight)>[] adj, int src) {
    if (n <= 0 || adj == null || adj.Length == 0 || src < 0 || src >= n) {
        return Array.Empty<int>();
    }

    // 1. Initialize distance array with max values
    int[] dist = new int[n];
    Array.Fill(dist, int.MaxValue);
    dist[src] = 0;

    // 2. Initialize Min-Heap prioritizing the lowest accumulated cost
    var pq = new PriorityQueue<int, int>();
    pq.Enqueue(src, 0);

    while (pq.Count > 0) {
        pq.TryDequeue(out int u, out int d);

        // 3. Invariant check: Skip stale heap entries if we already found a better path
        if (d > dist[u]) continue;

        // 4. Relax edges to all neighbors
        foreach (var (v, w) in adj[u]) {
            // Guard against integer overflow before adding weight
            if (dist[u] != int.MaxValue && dist[u] + w < dist[v]) {
                dist[v] = dist[u] + w;
                pq.Enqueue(v, dist[v]);
            }
        }
    }
    return dist;
}
```

### Concrete Edge-Case Dry Run
- **Disconnected target:** `dist[target]` remains `inf` / `int.MaxValue`. Never relax from an unreachable node.
- **Single node (`n = 1, src = 0`):** Pops `(0, 0)`, no neighbors, returns `[0]`.
- **Duplicate edges `(u -> v, w=5)` and `(u -> v, w=2)`:** Both push to heap, `(2, v)` pops first and settles `dist[v] = 2`, then `(5, v)` is skipped by `d > dist[v]`.

### ⚠️ Gotchas & Pitfalls
- **Missing Stale Skip Check:** Omitting `if (d > dist[u]) continue;` causes redundant neighbor relaxations and TLE on dense graphs.
- **Standard Queue Mistake:** Using a FIFO Queue instead of a Min-Heap downgrades Dijkstra into an unordered relaxation loop with exponential worst-case time.
- **Integer Overflow on Cost:** Adding `dist[u] + w` when `dist[u] == int.MaxValue` wraps around to a negative number.

### 🎯 Drill Problems
- 🟡 [LeetCode 743: Network Delay Time]
- 🟡 [LeetCode 1631: Path With Minimum Effort]

---

## L7 — Decomposition: Tarjan's Bridges & Critical Connections

### Intuitive Hook & First-Principles Progression
Imagine a network of islands connected by bridges. A **bridge** (or critical connection) is a single point of failure: if that one bridge collapses, the network splits into two disconnected pieces. How can you tell if edge `(u, v)` is a bridge? Walk the islands with a stopwatch (`timer`):
- `tin[u]` is the timestamp when you **first stepped onto island `u`**.
- `low[u]` is the **earliest timestamp** you can reach from `u`'s subtree by taking at most one secret back-road (a back-edge) around the loop.

If you walk from `u` to `v`, and `v` (plus everything reachable from `v`) can **never** reach a timestamp earlier than or equal to `tin[u]` (`low[v] > tin[u]`), then `v` has no back-road around `u`—meaning `(u, v)` is a **bridge**!

- **Naive Baseline:** Remove each edge `(u, v)` one by one and run a full DFS/BFS to check if the graph stays connected. That takes `O(E * (V + E))` time—far too slow for `E = 10^5`.
- **Computational Bottleneck:** Re-running connectivity checks from scratch for every single edge.
- **Pattern Pivot (Tarjan's Algorithm):** Compute `tin` and `low` in a **single DFS pass**. When returning from child `v` to parent `u`, update `low[u] = min(low[u], low[v])`, and check the bridge condition `low[v] > tin[u]`.
- **How to Spot It:** "Find all critical connections / single points of failure / bridges whose removal disconnects the network."

### Clarifying Bounds & Contracts
- Is the graph guaranteed to be connected, or can it have multiple components? (Our outer loop over `0..n-1` handles disconnected components safely.)
- Are there parallel edges? (If two identical edges exist between `u` and `v`, neither is a bridge—if needed, track parent edge ID instead of parent node ID.)

### What to Say Out Loud
> "Removing each edge and checking connectivity takes `O(E * (V + E))`. Instead, I'll run Tarjan's algorithm in one `O(V + E)` DFS pass, tracking discovery time `tin[u]` and lowest reachable ancestor `low[u]`. An edge `(u, v)` is a bridge if and only if `low[v] > tin[u]`."

### Visual State Transition (Tarjan's `tin` vs `low`)

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    N0["🏝️ 0 (tin:0, low:0)"] --- N1["🏝️ 1 (tin:1, low:0)"]
    N1 --- N2["🏝️ 2 (tin:2, low:0)"]
    N2 ---|"Back-edge to 0"| N0
    N2 ---|"🚨 BRIDGE (low:3 &gt; tin:2)"| N3["🏝️ 3 (tin:3, low:3)"]

    style N0 fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
    style N1 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style N2 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style N3 fill:#ffebee,stroke:#c62828,color:#b71c1c
```

| DFS Step | Edge `(u, v)` | `tin[u]` | `low[v]` | Check `low[v] > tin[u]` | Result |
|---|---|---|---|---|---|
| 1 | `0 -> 1 -> 2 -> 0` (back-edge) | `tin[0]=0` | `low[2]` becomes `0` | - | Cycle found; `low` propagates `0` back to `1`. |
| 2 | `2 -> 3` | `tin[2]=2` | `low[3]=3` | `3 > 2` (True!) | **Bridge `[2, 3]`** recorded! |

### Complexity Deconstruction
- **Time Complexity:** `O(V + E)` — Single DFS traversal visiting each vertex and edge once.
- **Auxiliary Space:** `O(V + E)` — Adjacency list (`O(V + E)`), `tin` and `low` arrays (`O(V)`), and recursion stack (`O(V)`).
- **Output Space:** `O(E)` — Worst case (a tree) where every edge is a bridge.

### Complete Commented Code

**Python:**
```python
def critical_connections(n: int, connections: list[list[int]]) -> list[list[int]]:
    if n <= 1 or not connections:
        return []

    # 1. Build undirected adjacency list
    adj = [[] for _ in range(n)]
    for u, v in connections:
        adj[u].append(v)
        adj[v].append(u)

    tin = [-1] * n
    low = [-1] * n
    bridges = []
    timer = 0

    def dfs(u: int, parent: int) -> None:
        nonlocal timer
        # 2. Record discovery time and initial lowest reachable time
        tin[u] = low[u] = timer
        timer += 1

        for v in adj[u]:
            # 3. Never immediately walk back along the edge we arrived from
            if v == parent:
                continue

            if tin[v] != -1:
                # 4. Back-edge to an already-visited ancestor: update low[u] using tin[v]
                low[u] = min(low[u], tin[v])
            else:
                # 5. Tree-edge: recurse, then propagate child's low value up
                dfs(v, u)
                low[u] = min(low[u], low[v])

                # 6. Invariant: If v cannot reach u or any ancestor of u, (u, v) is a bridge
                if low[v] > tin[u]:
                    bridges.append([u, v])

    # 7. Outer loop handles disconnected components
    for i in range(n):
        if tin[i] == -1:
            dfs(i, -1)

    return bridges
```

**C#:**
```csharp
public IList<IList<int>> CriticalConnections(int n, IList<IList<int>> connections) {
    var bridges = new List<IList<int>>();
    if (n <= 1 || connections == null || connections.Count == 0) {
        return bridges;
    }

    // 1. Build undirected adjacency list
    var adj = new List<int>[n];
    for (int i = 0; i < n; i++) adj[i] = new List<int>();
    foreach (var edge in connections) {
        adj[edge[0]].Add(edge[1]);
        adj[edge[1]].Add(edge[0]);
    }

    int[] tin = new int[n];
    int[] low = new int[n];
    Array.Fill(tin, -1);
    int timer = 0;

    void Dfs(int u, int parent) {
        // 2. Record discovery time and initial lowest reachable time
        tin[u] = low[u] = timer++;

        foreach (int v in adj[u]) {
            // 3. Never immediately walk back along the edge we arrived from
            if (v == parent) continue;

            if (tin[v] != -1) {
                // 4. Back-edge to an already-visited ancestor: update low[u] using tin[v]
                low[u] = Math.Min(low[u], tin[v]);
            } else {
                // 5. Tree-edge: recurse, then propagate child's low value up
                Dfs(v, u);
                low[u] = Math.Min(low[u], low[v]);

                // 6. Invariant: If v cannot reach u or any ancestor of u, (u, v) is a bridge
                if (low[v] > tin[u]) {
                    bridges.Add(new List<int> { u, v });
                }
            }
        }
    }

    // 7. Outer loop handles disconnected components
    for (int i = 0; i < n; i++) {
        if (tin[i] == -1) {
            Dfs(i, -1);
        }
    }

    return bridges;
}
```

### Concrete Edge-Case Dry Run
- **Simple triangle `0-1-2-0`:** `0 -> 1 -> 2` sees back-edge `2 -> 0`, sets `low[2] = 0`, propagates `low[1] = 0`. No edge has `low[v] > tin[u]`, returns `[]`.
- **Single edge `0-1` (`n = 2`):** `tin[0]=0, tin[1]=1, low[1]=1 > tin[0]=0`, returns `[[0, 1]]`.
- **Empty / single node (`n <= 1`):** Guard returns `[]`.

### ⚠️ Gotchas & Pitfalls
- **Wrong Back-Edge Update:** Updating `low[u] = min(low[u], low[v])` on a back-edge instead of `min(low[u], tin[v])` corrupts the discovery-time invariant (especially for articulation points and SCCs).
- **Not Tracking Parent:** Omitting `if (v == parent) continue;` makes the DFS think the undirected edge it just crossed is a cycle.
- **Global Time Reset:** Resetting `timer = 0` inside each component isn't strictly fatal for bridges if `tin` is `-1`-checked, but keeping `timer` monotonic across the whole run is cleaner and safer.

### 🎯 Drill Problems
- 🔴 [LeetCode 1192: Critical Connections in a Network]

---

## L8 — Spanning Structures (MST + DSU)

### Intuitive Hook & First-Principles Progression
Suppose you need to connect `N` towns with fiber-optic cable so every town can reach every other town, using the **minimum total cable cost**. You don't need loops—any loop means you paid for a redundant cable!

How do we build this cheaply? Sort all candidate cables from cheapest to most expensive (**Kruskal's Algorithm**). Walk down the list: if a cable connects two towns that are **already** in the same connected network, skip it (it would create a useless loop). Otherwise, lay the cable and merge their two networks!

To check "are these two towns already connected?" and "merge their networks" in near-instant time, we use **Disjoint Set Union (DSU)** with **Path Compression** and **Union by Rank**.
- **What does `O(α(N))` mean?** `α(N)` is the inverse Ackermann function. Because path compression flattens every queried node directly onto the root representative (turning tall chains into flat stars) and union by rank always attaches the shorter tree under the taller one, `α(N) <= 4` even for a graph with more nodes than atoms in the observable universe. For all practical purposes, every `find` and `union` is **constant `O(1)` time**.

- **Naive Baseline:** Running a BFS/DFS before adding each edge to check if `u` and `v` are already connected takes `O(E * V)` time.
- **Computational Bottleneck:** Linear-time connectivity checks on every candidate edge.
- **Pattern Pivot:** Sort edges by weight (`O(E log E)`), then use **DSU** (`O(α(V))` per edge) to greedily add the cheapest cycle-free edges until `edges_used == n - 1`.
- **How to Spot It:** "Connect all points/cities with minimum total cost", "minimum spanning tree", or "dynamic connectivity / merging groups".

### Clarifying Bounds & Contracts
- What if the graph is disconnected and cannot span all `n` nodes? (Check `edges_used == n - 1`; if false, return `-1`.)
- What if `n == 1`? (Already connected with `0` edges—return `0`.)
- Can edge weights overflow `int` when summed? (Use `long` in C# if weights can be up to `10^9`.)

### What to Say Out Loud
> "To connect all `N` nodes with minimum total weight, I'll use Kruskal's algorithm: sort all edges by cost, then iterate through them using a Disjoint Set Union (with path compression and union by rank) to greedily add edges that connect two separate components. Once I've added `N - 1` edges, I have my MST; if I finish the edges with fewer than `N - 1`, the graph is disconnected."

### Visual State Transition (Kruskal's + DSU)

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    A["🏠 0"] ---|"Cost: 1 ✅"| B["🏠 1"]
    B ---|"Cost: 2 ✅"| C["🏠 2"]
    A ---|"Cost: 3 ❌ Skip (Cycle)"| C

    style A fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
    style B fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style C fill:#fff3e0,stroke:#f57c00,color:#e65100
```

| Sorted Edge | Weight | `find(u)` vs `find(v)` | Action | `total_cost` |
|---|---|---|---|---|
| `(0, 1)` | 1 | `0 != 1` | Union `{0, 1}` | 1 |
| `(1, 2)` | 2 | `0 != 2` | Union `{0, 1, 2}` (`edges_used == 2 == n - 1`) | 3 |
| `(0, 2)` | 3 | `0 == 0` | **Skip** (same component, would form cycle) | 3 |

### Complexity Deconstruction
- **Time Complexity:** `O(E log E + E * α(V))` — Dominated by sorting the `E` edges (`O(E log E)`). DSU operations take `O(E * α(V))`, which is effectively `O(E)`.
- **Auxiliary Space:** `O(V + E)` — `parent` and `rank` arrays take `O(V)`; sorting edges takes `O(E)` (or `O(log E)` depending on in-place sort).
- **Output Space:** `O(1)` — Returns the minimum spanning cost (or `O(V)` if returning the list of MST edges).

### Complete Commented Code

**Python:**
```python
class DSU:
    def __init__(self, n: int):
        self.parent = list(range(n))
        self.rank = [0] * n

    def find(self, x: int) -> int:
        # Path compression: flatten tree by pointing x directly to the root
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])
        return self.parent[x]

    def union(self, x: int, y: int) -> bool:
        rx, ry = self.find(x), self.find(y)
        if rx == ry:
            return False  # Already in the same component (adding edge creates a cycle)

        # Union by rank: attach shorter tree under taller tree to keep depth minimal
        if self.rank[rx] < self.rank[ry]:
            self.parent[rx] = ry
        elif self.rank[rx] > self.rank[ry]:
            self.parent[ry] = rx
        else:
            self.parent[ry] = rx
            self.rank[rx] += 1
        return True


def kruskal_mst(n: int, edges: list[tuple[int, int, int]]) -> int:
    """edges: list of (u, v, weight). Returns MST cost or -1 if disconnected."""
    if n <= 1:
        return 0
    if not edges:
        return -1

    # 1. Sort edges by weight ascending (greedy choice)
    sorted_edges = sorted(edges, key=lambda e: e[2])
    dsu = DSU(n)
    total_cost = 0
    edges_used = 0

    for u, v, weight in sorted_edges:
        # 2. Only add edge if u and v belong to different components
        if dsu.union(u, v):
            total_cost += weight
            edges_used += 1
            # 3. Early exit once all n nodes are connected (n - 1 edges)
            if edges_used == n - 1:
                return total_cost

    # 4. Disconnected graph check: fewer than n - 1 edges used
    return -1
```

**C#:**
```csharp
public class DSU {
    private readonly int[] _parent;
    private readonly int[] _rank;

    public DSU(int n) {
        _parent = new int[n];
        _rank = new int[n];
        for (int i = 0; i < n; i++) _parent[i] = i;
    }

    public int Find(int x) {
        // Path compression: flatten tree by pointing x directly to the root
        if (_parent[x] != x) {
            _parent[x] = Find(_parent[x]);
        }
        return _parent[x];
    }

    public bool Union(int x, int y) {
        int rx = Find(x), ry = Find(y);
        if (rx == ry) return false; // Already connected (would form a cycle)

        // Union by rank: attach shorter tree under taller tree
        if (_rank[rx] < _rank[ry]) {
            _parent[rx] = ry;
        } else if (_rank[rx] > _rank[ry]) {
            _parent[ry] = rx;
        } else {
            _parent[ry] = rx;
            _rank[rx]++;
        }
        return true;
    }
}

public long KruskalMST(int n, int[][] edges) {
    if (n <= 1) return 0;
    if (edges == null || edges.Length == 0) return -1;

    // 1. Sort edges by weight ascending (greedy choice)
    Array.Sort(edges, (a, b) => a[2].CompareTo(b[2]));

    var dsu = new DSU(n);
    long totalCost = 0;
    int edgesUsed = 0;

    foreach (var edge in edges) {
        int u = edge[0], v = edge[1], weight = edge[2];
        // 2. Only add edge if u and v belong to different components
        if (dsu.Union(u, v)) {
            totalCost += weight;
            edgesUsed++;
            // 3. Early exit once all n nodes are connected (n - 1 edges)
            if (edgesUsed == n - 1) {
                return totalCost;
            }
        }
    }

    // 4. Disconnected graph check: fewer than n - 1 edges used
    return -1;
}
```

### Concrete Edge-Case Dry Run
- **`n = 1, edges = []`:** Guard returns `0` immediately (0 edges needed to span 1 node).
- **`n = 4, edges = [(0, 1, 5), (2, 3, 2)]`:** Both edges union cleanly (`edges_used = 2 < 3`), loop ends, returns `-1` because nodes `{0, 1}` and `{2, 3}` are disconnected.
- **Self-loop `(0, 0, 1)`:** `dsu.Union(0, 0)` sees `rx == ry`, returns `false` and skips it safely.

### ⚠️ Gotchas & Pitfalls
- **Missing Path Compression:** Omitting `_parent[x] = Find(_parent[x])` turns DSU from `O(α(N))` into `O(N)` per query on skewed trees.
- **Skipping Edge Sorting:** Processing edges without sorting by weight breaks Kruskal's greedy guarantee.
- **Disconnected MST:** Returning `totalCost` without verifying `edgesUsed == n - 1` silently returns a partial forest cost on disconnected graphs.

### 🎯 Drill Problems
- 🟡 [LeetCode 1584: Min Cost to Connect All Points]
- 🔴 [LeetCode 1489: Find Critical and Pseudo-Critical Edges in Minimum Spanning Tree]
