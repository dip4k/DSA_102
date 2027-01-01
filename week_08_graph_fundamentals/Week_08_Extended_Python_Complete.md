# Week 08 Extended Python Complete

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [⚡ C# Companion](Week_08_Extended_CSharp_Complete.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
>
> 💡 **Instructor Note:** *This Python (3.11+) guide gives you type-hinted, memory-conscious reference implementations and runnable `assert`-based verification drills for all five Week 08 graph patterns. Rather than claiming zero-allocation execution—which Python's managed object model does not provide—each implementation focuses on practical memory discipline: pre-sized arrays (`[-1] * n`), constant-time `collections.deque` queues that avoid hidden list shifts, and an iterative DFS option that keeps deep traversals off the Python call stack.*

---

## Why This Guide Matters

Graph problems show up constantly in senior engineering interviews because they disguise themselves inside everyday scenarios like warehouse routing, course prerequisites, social friendships, build pipelines, and grid flood fills. Once you recognize the underlying nodes and edges, almost every Week 08 question reduces to one of five dependable building blocks. This guide walks you through each block in fluent, plain English so you can write bug-free Python under a 45-minute clock, explain your time and space trade-offs cleanly, and verify your own code against nasty edge cases.

## Focus Roadmap

Before memorizing code, decide where to invest your practice energy first. The table below organizes Week 08 concepts by interview return on investment and pairs each topic with the everyday clue that tells you it applies.

| Priority | Topic | Interview Trigger Clue |
| --- | --- | --- |
| **Must** | Graph representation (adjacency list) | Input arrives as `n` nodes and a list of `(u, v)` edges |
| **Must** | BFS shortest path (unweighted) | "Minimum steps", "fewest hops", or "spreads layer by layer" |
| **Must** | DFS traversal & connected components | "Count islands/provinces", "explore a region", or "find any path" |
| **Must** | Bipartite graph check | "Split into two conflict-free groups" or "two-color the graph" |
| **Should** | Kahn's topological sort & cycle check | "Course prerequisites", "task ordering", or "detect circular dependencies" |
| **Optional** | Strongly Connected Components (SCC) | "Groups of directed nodes that can all reach one another" (Tarjan/Kosaraju) |

---

## Python Mindset for Week 08

Choosing the right container and traversal style in Python often separates a clean `O(V + E)` pass from a mysterious Time Limit Exceeded or `RecursionError`. Keep these three practical habits front of mind whenever you sit down with a graph problem.

First, **reach for adjacency lists instead of adjacency matrices on sparse graphs**. A matrix allocates `V * V` cells even when each node connects to only two or three neighbors. If a graph has `10^5` vertices and `10^5` edges, a matrix demands ten billion slots and immediately runs out of memory, while a list-of-lists adjacency structure (`list[list[int]]`) stores only the vertices and edges that actually exist in `O(V + E)` space. Iterating over a node's neighbors also becomes proportional to its real degree instead of scanning thousands of empty `0` entries.

Second, **always use `collections.deque` for your BFS queue rather than a plain Python `list`**. Calling `list.pop(0)` looks harmless, yet Python stores lists as contiguous pointer arrays in memory, so removing index `0` forces every remaining element to slide one slot to the left in `O(N)` time. Repeating that shift across `V` nodes quietly turns a supposedly linear BFS into an `O(V^2)` bottleneck. By contrast, `deque` is implemented internally as a doubly linked list of blocks, so both `append()` and `popleft()` run in strict `O(1)` time.

Third, **know when recursive DFS will crash into Python's recursion limit**. Out of the box, CPython sets `sys.getrecursionlimit()` to roughly `1,000` stack frames to protect the interpreter from exhausting C stack memory. Recursive DFS reads effortlessly on shallow trees and small interview examples, but a single skewed linked-list graph or snaking grid with `2,000` nodes triggers a `RecursionError`. Whenever the constraints allow deep paths (`N >= 1,000`), switch to an explicit Python `list` acting as a stack. You still get the exact same depth-first behavior while keeping every pending node safely on the heap.

---

## Pattern Selection Decision Flow

When you read an unfamiliar graph prompt in an interview, walk through this quick decision flow before writing a single line of code.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}}}%%
flowchart TD
    Start["🧭 Start: Graph Problem"] --> Q1{"Shortest path with<br/>equal edge weights?"}
    Q1 -->|Yes| BFS["🌊 BFS with deque<br/>(Pattern 2)"]
    Q1 -->|No| Q2{"Split into 2 groups<br/>with no conflicts?"}
    Q2 -->|Yes| BIP["🎨 Bipartite 2-Coloring<br/>(Pattern 4)"]
    Q2 -->|No| Q3{"Ordering with directed<br/>prerequisites / DAG?"}
    Q3 -->|Yes| TOPO["📋 Kahn's Topo Sort<br/>(Pattern 5)"]
    Q3 -->|No| DFS["🧵 DFS Recursive or<br/>Iterative Stack (Pattern 3)"]

    style Start fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style BFS fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style BIP fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style TOPO fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style DFS fill:#fce4ec,stroke:#c2185b,color:#880e4f
```

---

## Naive -> Bottleneck -> Optimal Progression

Seeing *why* the optimal pattern beats the first idea that pops into your head gives you genuine confidence during senior design discussions.

- **Naive Baseline:** Most beginners store edges in a `V x V` adjacency matrix or re-scan the raw `edges` list every time they want a node's neighbors. To find shortest paths or verify dependencies, they launch a fresh DFS from every vertex, tracking every possible route. Scanning all `V` columns or looping over all `E` edges at every step inflates work to `O(V^2)` or `O(V * E)`—and exponential time if cycles are not pruned properly.
- **Core Bottleneck:** The wasted work comes from two places: looking up neighbors that do not exist (scanning empty matrix cells or unrelated edges) and revisiting nodes whose best distance or completion status is already known.
- **Optimal Approach:** Build an adjacency list once in `O(V + E)` time so every vertex jumps directly to its real neighbors. Combine that with a single-visit guarantee—marking distances in `bfs_dist` when enqueuing, recording `seen` nodes in `dfs`, coloring vertices on enqueue in `is_bipartite`, and counting remaining prerequisites via `indeg` in `topo_sort`. Each vertex and each edge is processed at most a constant number of times, locking runtime firmly at `O(V + E)`.

| Stage | Graph Lookup | Shortest Path / Ordering | Time Complexity | Memory Footprint |
| --- | --- | --- | --- | --- |
| **Naive** | Raw edge-list rescan or `V x V` matrix | Repeated DFS without memo/visited discipline | `O(V^2)` to `O(V * E)` (or exponential) | `O(V^2)` for matrix |
| **Better** | Adjacency list | BFS using `list.pop(0)` or unguarded recursion | `O(V^2)` shift cost; `RecursionError` risk | `O(V + E)` |
| **Optimal** | Pre-sized adjacency list | `deque`-based BFS / Kahn's or iterative DFS | `O(V + E)` | `O(V + E)` graph, `O(V)` traversal |

---

## Explicit Complexity Summary Table

In interviews, always separate **Time**, **Auxiliary Space** (working memory such as queues, stacks, and visited sets), and **Output Space** (the structure you return to the caller). Here, `V` is the number of vertices (`len(graph)` or `n`) and `E` is the number of edges (`len(edges)`).

| Function | Time | Auxiliary Space | Output Space | Handles Disconnected Graphs? |
| --- | --- | --- | --- | --- |
| `build_undirected_graph` | `O(V + E)` | `O(1)` extra | `O(V + E)` adjacency list | Yes (isolated nodes stay `[]`) |
| `bfs_dist` | `O(V + E)` | `O(V)` (`deque`) | `O(V)` (`dist` array) | Unreachable nodes remain `-1` |
| `dfs` (recursive) | `O(V + E)` | `O(V)` (`seen` + call stack) | `O(V)` (`order` list) | Single component from `start` |
| `dfs_iterative` | `O(V + E)` | `O(V)` (`seen` + explicit stack) | `O(V)` (`order` list) | Single component from `start` |
| `dfs_all_components` | `O(V + E)` | `O(V)` (`seen` + explicit stack) | `O(V)` (`components` list) | Yes (loops every vertex `0..V-1`) |
| `is_bipartite` | `O(V + E)` | `O(V)` (`color` + `deque`) | `O(1)` (`bool`) | Yes (loops every vertex `0..V-1`) |
| `topo_sort` | `O(V + E)` | `O(V + E)` (`graph`, `indeg`, `deque`) | `O(V)` (`order` list or `[]`) | Yes (seeds all `indeg == 0` nodes) |

> [!TIP]
> Notice why `bfs_dist`, `dfs`, and `is_bipartite` state **`O(V)`** auxiliary space instead of `O(V + E)`: the caller already passes the pre-built `graph` in, so your traversal only allocates bookkeeping for vertices. By contrast, `topo_sort` receives raw `edges` and builds its own internal adjacency list, which puts its auxiliary space at `O(V + E)`.

---

## Pattern 1: Building an Undirected Adjacency List

**Everyday analogy:** Think of an adjacency list like an address book for a neighborhood. Instead of keeping a giant table that asks "Are Alice and Bob neighbors? Are Alice and Carol neighbors?" for every pair of residents, each person simply keeps a short list of the friends who live next door.

Because edges are undirected, a connection `(u, v)` means you can walk from `u` to `v` *and* from `v` to `u`. Pre-allocating `[[] for _ in range(n)]` creates `n` distinct empty lists—never write `[[]] * n`, because that repeats references to the exact same list object and corrupts every vertex at once.

```python
def build_undirected_graph(n: int, edges: list[tuple[int, int]]) -> list[list[int]]:
    """Build an undirected adjacency list for vertices labeled 0..n-1."""
    if n < 0:
        raise ValueError(f"Vertex count must be non-negative, got {n}.")
    if n == 0:
        if edges:
            raise ValueError("Cannot add edges when vertex count is 0.")
        return []

    # Create n independent neighbor lists (avoid `[[]] * n`, which aliases one list).
    graph: list[list[int]] = [[] for _ in range(n)]

    for u, v in edges:
        if not (0 <= u < n and 0 <= v < n):
            raise ValueError(f"Edge ({u}, {v}) is out of range for n={n}.")
        graph[u].append(v)
        # Avoid doubling a self-loop if u == v; keep undirected symmetry otherwise.
        if u != v:
            graph[v].append(u)

    return graph
```

- **Time:** `O(V + E)` — initializing `V` empty lists plus appending each edge in `O(1)` amortized time.
- **Auxiliary Space:** `O(1)` beyond the returned adjacency list itself.
- **Output Space:** `O(V + E)` — `V` bucket lists holding up to `2E` neighbor entries in total (with self-loops stored once).

---

## Pattern 2: BFS Shortest Path in an Unweighted Graph

**Everyday analogy:** Picture dropping a pebble into a still pond. The first ripple ring hits every point 1 meter away at the exact same moment, the second ring hits every point 2 meters away, and so on. The very first time a ripple touches a leaf floating on the water, you *know* you found the shortest route to that leaf because no shorter ring could have missed it.

**Why it works (core invariant):** Mark `dist[v] = dist[u] + 1` **at the moment you enqueue `v`**, not when you pop it later. Marking on enqueue guarantees every vertex enters the queue at most once, stops duplicate work on dense graphs or cycles, and keeps distances in the queue monotonically non-decreasing.

### Step-by-Step Ripple Trace

Suppose we have an undirected graph with edges `(0, 1)`, `(0, 2)`, `(1, 3)`, and `(2, 3)`, starting at `start = 0`:

| Step | Popped `u` | Neighbors Checked | Queue After Step | `dist` Array (`[0, 1, 2, 3]`) |
| --- | --- | --- | --- | --- |
| Init | — | — | `[0]` | `[0, -1, -1, -1]` |
| 1 | `0` | `1` (new), `2` (new) | `[1, 2]` | `[0, 1, 1, -1]` |
| 2 | `1` | `0` (seen), `3` (new) | `[2, 3]` | `[0, 1, 1, 2]` |
| 3 | `2` | `0` (seen), `3` (seen) | `[3]` | `[0, 1, 1, 2]` |
| 4 | `3` | `1` (seen), `2` (seen) | `[]` | `[0, 1, 1, 2]` |

```python
from collections import deque


def bfs_dist(graph: list[list[int]], start: int) -> list[int]:
    """Return shortest unweighted distances from start (-1 means unreachable)."""
    n = len(graph)
    if n == 0:
        return []
    if not (0 <= start < n):
        raise ValueError(f"start index {start} is out of range for graph size {n}.")

    # Sentinel -1 serves double duty: unvisited marker and unreachable distance.
    dist: list[int] = [-1] * n
    dist[start] = 0
    queue: deque[int] = deque([start])

    while queue:
        u = queue.popleft()  # O(1) pop avoids the O(N) array shift of list.pop(0).
        next_dist = dist[u] + 1
        for v in graph[u]:
            # Mark on enqueue so cycles and shared neighbors never duplicate queue entries.
            if dist[v] == -1:
                dist[v] = next_dist
                queue.append(v)

    return dist
```

- **Time:** `O(V + E)` — every reachable vertex is enqueued and popped once, and each adjacency list is scanned once.
- **Auxiliary Space:** `O(V)` for the `deque` frontier (at most `V` vertices in a star graph).
- **Output Space:** `O(V)` for the returned `dist` list. Any vertex in a disconnected component remains `-1`.

---

## Pattern 3: DFS Traversal (Recursive, Iterative & All Components)

**Everyday analogy:** Imagine exploring a dark hedge maze with a piece of chalk and a notebook. You commit to walking down the first corridor you see, marking each junction with chalk (`seen`) so you never loop in circles. When you hit a dead end, you backtrack to your most recent turn with an unexplored door and try the next corridor.

In Python, recursive DFS borrows the call stack as that notebook, which is concise and readable for shallow graphs. For graphs that might exceed roughly `1,000` consecutive hops, `dfs_iterative` keeps its own explicit `list` stack on the heap so you never trigger a `RecursionError`. Notice that pushing neighbors in `reversed(graph[u])` makes the iterative visit order match the recursive preorder output. Finally, because real graphs can contain multiple isolated islands, `dfs_all_components` wraps the iterative traversal in an outer loop so no vertex is left behind.

```python
def dfs(graph: list[list[int]], start: int) -> list[int]:
    """Recursive preorder DFS from start. Best when max depth is well below 1,000."""
    n = len(graph)
    if n == 0:
        return []
    if not (0 <= start < n):
        raise ValueError(f"start index {start} is out of range for graph size {n}.")

    seen: set[int] = set()
    order: list[int] = []

    def visit(u: int) -> None:
        # Mark visited before recursing so cycles cannot cause infinite recursion.
        seen.add(u)
        order.append(u)
        for v in graph[u]:
            if v not in seen:
                visit(v)

    visit(start)
    return order


def dfs_iterative(graph: list[list[int]], start: int) -> list[int]:
    """Iterative preorder DFS from start; immune to Python's ~1,000 recursion limit."""
    n = len(graph)
    if n == 0:
        return []
    if not (0 <= start < n):
        raise ValueError(f"start index {start} is out of range for graph size {n}.")

    seen: set[int] = set()
    order: list[int] = []
    stack: list[int] = [start]

    while stack:
        u = stack.pop()
        # Check on pop because the same unvisited neighbor may be pushed multiple times
        # before it is finally explored.
        if u in seen:
            continue
        seen.add(u)
        order.append(u)
        # Push in reverse order so the first neighbor in graph[u] is popped first.
        for v in reversed(graph[u]):
            if v not in seen:
                stack.append(v)

    return order


def dfs_all_components(graph: list[list[int]]) -> list[list[int]]:
    """Return every connected component in the graph, covering disconnected islands."""
    n = len(graph)
    if n == 0:
        return []

    seen: set[int] = set()
    components: list[list[int]] = []

    for start in range(n):
        if start in seen:
            continue
        comp: list[int] = []
        stack: list[int] = [start]
        while stack:
            u = stack.pop()
            if u in seen:
                continue
            seen.add(u)
            comp.append(u)
            for v in reversed(graph[u]):
                if v not in seen:
                    stack.append(v)
        components.append(comp)

    return components
```

- **Time:** `O(V + E)` for all three variants. Even though `dfs_iterative` may push an unvisited vertex onto `stack` from multiple neighbors, it pops and scans each vertex's adjacency list exactly once.
- **Auxiliary Space:** `O(V)` for `seen` plus the recursion call stack (in `dfs`) or explicit `stack` (in `dfs_iterative` and `dfs_all_components`). Note that in a dense graph without mark-on-push, the explicit stack can momentarily hold up to `O(E)` duplicate references before `if u in seen: continue` discards them.
- **Output Space:** `O(V)` total vertices across `order` or across all lists inside `components`.

---

## Pattern 4: Bipartite Graph Check (Two-Coloring)

**Everyday analogy:** Think of seating guests at a dinner into two teams—Blue (`0`) and Gold (`1`)—where every edge represents a rivalry that says "these two people cannot sit at the same table." Seat the first person at Blue, put all of their rivals at Gold, put all of *their* rivals back at Blue, and repeat. The plan works if and only if you never encounter two rivals forced onto the same team.

A graph fails two-coloring exactly when it contains an **odd-length cycle** (such as a triangle). The small diagram below contrasts a valid even cycle with an invalid odd triangle:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 14}}}%%
graph LR
    subgraph Valid["✅ Even Cycle (Bipartite)"]
        A["0: Blue"] --- B["1: Gold"]
        B --- C["2: Blue"]
        C --- D["3: Gold"]
        D --- A
    end

    subgraph Invalid["❌ Odd Cycle (Not Bipartite)"]
        X["0: Blue"] --- Y["1: Gold"]
        Y --- Z["2: Blue"]
        Z --- X
    end

    style A fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style C fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style X fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Z fill:#ffebee,stroke:#c62828,color:#b71c1c
    style B fill:#fff8e1,stroke:#f9a825,color:#e65100
    style D fill:#fff8e1,stroke:#f9a825,color:#e65100
    style Y fill:#fff8e1,stroke:#f9a825,color:#e65100
```

Because a graph may be disconnected, the outer `for start in range(len(graph))` loop is essential: a valid bipartite island at nodes `0..2` can still hide an odd-cycle conflict at nodes `3..5`.

```python
from collections import deque


def is_bipartite(graph: list[list[int]]) -> bool:
    """Return True if vertices can be two-colored with no adjacent vertices sharing a color."""
    n = len(graph)
    # 0 and 1 represent the two teams; absence from `color` means unvisited.
    color: dict[int, int] = {}

    # Outer loop ensures every disconnected component is checked.
    for start in range(n):
        if start in color:
            continue
        color[start] = 0
        queue: deque[int] = deque([start])

        while queue:
            u = queue.popleft()
            next_color = color[u] ^ 1  # Bitwise XOR flips 0 -> 1 and 1 -> 0.
            for v in graph[u]:
                if v not in color:
                    color[v] = next_color
                    queue.append(v)
                elif color[v] == color[u]:
                    # Adjacent vertices forced to the same team reveals an odd cycle.
                    return False

    return True
```

- **Time:** `O(V + E)` — each vertex is colored once and each undirected edge is inspected at most twice.
- **Auxiliary Space:** `O(V)` for the `color` map (or you can use `[-1] * n` for slightly tighter memory) and the BFS `deque`.
- **Output Space:** `O(1)` — returns a single boolean.

---

## Pattern 5: Kahn's Topological Sort (BFS In-Degree Peeling)

**Everyday analogy:** Imagine planning your university schedule with a prerequisite checklist. Count how many unmet prerequisites (`indeg`) each course still has. Any course with `0` unmet prerequisites goes straight into your "ready to take" queue. Whenever you finish a course, cross it off as a prerequisite for every follow-up course; the moment a follow-up hits `0` remaining prerequisites, it joins the queue.

**Why it detects cycles automatically:** Every node inside a directed cycle waits on another node in that same cycle, so none of them ever drop to `indeg == 0`. When the queue runs dry, checking `len(order) == n` immediately tells you whether a valid linear ordering exists (`order`) or whether a circular dependency blocked completion (`[]`).

```python
from collections import deque


def topo_sort(n: int, edges: list[tuple[int, int]]) -> list[int]:
    """Return a valid topological order for directed edges (u -> v), or [] if a cycle exists."""
    if n < 0:
        raise ValueError(f"Vertex count must be non-negative, got {n}.")
    if n == 0:
        if edges:
            raise ValueError("Cannot add edges when vertex count is 0.")
        return []

    graph: list[list[int]] = [[] for _ in range(n)]
    indeg: list[int] = [0] * n

    for u, v in edges:
        if not (0 <= u < n and 0 <= v < n):
            raise ValueError(f"Directed edge ({u}, {v}) is out of range for n={n}.")
        graph[u].append(v)
        indeg[v] += 1  # Track how many prerequisites v still waits on.

    # Seed the queue with every vertex that has zero unmet prerequisites.
    queue: deque[int] = deque(i for i in range(n) if indeg[i] == 0)
    order: list[int] = []

    while queue:
        u = queue.popleft()
        order.append(u)
        for v in graph[u]:
            indeg[v] -= 1
            # Only enqueue v once its final prerequisite has been completed.
            if indeg[v] == 0:
                queue.append(v)

    # Fewer than n nodes placed means at least one cycle trapped remaining vertices.
    return order if len(order) == n else []
```

- **Time:** `O(V + E)` — building the graph and `indeg` takes `O(V + E)`, and each node/edge is peeled exactly once.
- **Auxiliary Space:** `O(V + E)` because `topo_sort` builds its internal adjacency list alongside the `O(V)` `indeg` array and `deque`.
- **Output Space:** `O(V)` for the returned `order` list (or `O(1)` when returning `[]` on a cycle).

---

## Runnable Verification Drill

Copy and run this self-contained script with `python` (or `py`) after implementing the five functions above. It verifies happy paths, disconnected components, empty graphs, self-loops, parallel edges, odd-cycle bipartite failures, topological cycle rejection, and guard-clause errors.

```python
def run_verification_drills() -> None:
    # 1. Empty graph & guard-clause checks
    assert build_undirected_graph(0, []) == []
    assert bfs_dist([], 0) == []
    assert dfs([], 0) == []
    assert dfs_iterative([], 0) == []
    assert dfs_all_components([]) == []
    assert is_bipartite([]) is True
    assert topo_sort(0, []) == []

    # 2. Out-of-range start index raises ValueError
    sample = build_undirected_graph(3, [(0, 1), (1, 2)])
    for fn in (bfs_dist, dfs, dfs_iterative):
        try:
            fn(sample, 3)
            raise AssertionError(f"{fn.__name__} failed to reject out-of-range start")
        except ValueError:
            pass

    # 3. Pattern 1: Self-loops and parallel edges handled predictably
    g_special = build_undirected_graph(3, [(0, 0), (0, 1), (0, 1)])
    assert g_special[0] == [0, 1, 1]
    assert g_special[1] == [0, 0]
    assert g_special[2] == []

    # 4. Pattern 2: BFS shortest path with a cycle and a disconnected vertex (node 4)
    g_bfs = build_undirected_graph(5, [(0, 1), (0, 2), (1, 3), (2, 3)])
    assert bfs_dist(g_bfs, 0) == [0, 1, 1, 2, -1]

    # 5. Pattern 3: Recursive & iterative DFS match order; all-components finds islands
    assert dfs(g_bfs, 0) == [0, 1, 3, 2]
    assert dfs_iterative(g_bfs, 0) == [0, 1, 3, 2]
    assert dfs_all_components(g_bfs) == [[0, 1, 3, 2], [4]]

    # 6. Pattern 4: Even cycle passes; disconnected odd cycle (triangle 2-3-4) fails
    even_cycle = build_undirected_graph(4, [(0, 1), (1, 2), (2, 3), (3, 0)])
    assert is_bipartite(even_cycle) is True
    disconnected_odd = build_undirected_graph(5, [(0, 1), (2, 3), (3, 4), (4, 2)])
    assert is_bipartite(disconnected_odd) is False
    self_loop_graph = build_undirected_graph(2, [(0, 0)])
    assert is_bipartite(self_loop_graph) is False  # A vertex cannot be a different color from itself.

    # 7. Pattern 5: Valid DAG order + cycle detection (both 2-cycle and self-loop)
    dag_edges = [(0, 1), (0, 2), (1, 3), (2, 3)]
    order = topo_sort(4, dag_edges)
    assert len(order) == 4
    pos = {node: idx for idx, node in enumerate(order)}
    assert all(pos[u] < pos[v] for u, v in dag_edges)
    assert topo_sort(3, [(0, 1), (1, 2), (2, 0)]) == []
    assert topo_sort(2, [(0, 0)]) == []

    print("All Week 08 Python verification drills passed.")


if __name__ == "__main__":
    run_verification_drills()
```

---

## Edge-Case & Curveball Drills

In senior interviews, the follow-up questions after your first working solution often decide the final rating. Rehearse talking through these four curveballs out loud.

1. **Self-loops (`u == v`):** In `build_undirected_graph`, appending `u` to `graph[u]` twice would create a phantom duplicate edge, so the `if u != v` guard keeps the degree honest. In `is_bipartite`, a self-loop immediately fails the `elif color[v] == color[u]` check because a vertex always shares a color with itself—which is mathematically right, since a self-loop is a cycle of length 1 (odd). In `topo_sort`, a self-loop raises `indeg[u]` to at least `1`, so `u` is never enqueued and the function properly returns `[]`.
2. **Parallel edges (duplicate `(u, v)`):** In `bfs_dist`, `dfs`, and `is_bipartite`, duplicate edges only repeat a neighbor check that your visited or `color` state immediately skips, so correctness stays intact. In `topo_sort`, duplicate directed edges increment `indeg[v]` twice *and* append `v` to `graph[u]` twice, so peeling `u` decrements `indeg[v]` twice and still reaches `0` cleanly. If a problem explicitly asks for simple graphs or exact out-degrees, deduplicate `edges` with `set(edges)` first.
3. **Disconnected graphs:** Never assume every node is reachable from `0`. For shortest path (`bfs_dist`), explicitly ask the interviewer what unreachable nodes should return (usually `-1`). For global properties like `is_bipartite` and `dfs_all_components`, wrap your traversal inside `for start in range(n)` so every isolated component is inspected.
4. **Undirected vs. directed cycle detection:** Students often mix these up under pressure. In an **undirected** graph, seeing a visited neighbor `v` does *not* automatically mean there is a cycle—it might just be the `parent` edge you walked in from (`v != parent` is required). In a **directed** graph, Kahn's algorithm avoids recursion-stack coloring bugs altogether: any leftover vertex with `indeg > 0` proves a directed cycle exists.

---

## 45-Minute Interview Talk-Track

Use this concise timeline to narrate your thinking like a calm senior engineer:

- **Minutes 0–5 (Clarify & Bounds):** Ask whether edges are directed or undirected, weighted or unweighted, whether `V` can reach `10^5` (recursion safety!), whether the graph can be disconnected, and whether self-loops or duplicate edges can appear.
- **Minutes 5–10 (Naive -> Optimal & Pattern Selection):** Briefly mention why an adjacency matrix or repeated edge-list scan wastes `O(V^2)` time/memory on sparse graphs, then propose an adjacency list paired with the exact pattern (`BFS`, `DFS`, `2-color`, or `Kahn's`).
- **Minutes 10–15 (State Your Core Invariant & Complexity):** Before typing, say one crisp sentence out loud—for example, *"I will mark distances when pushing into `deque` so every node enters the queue once in `O(V + E)` time and `O(V)` auxiliary space."*
- **Minutes 15–32 (Code Cleanly):** Write guard clauses for empty graphs and invalid bounds, type hints for clarity, and clean variable names (`indeg`, `dist`, `seen`, `color`).
- **Minutes 32–45 (Dry Run & Curveballs):** Trace a tiny 4-node graph with a cycle and one disconnected node using a short table, then discuss how you would adapt your code for weighted edges (Dijkstra) or very deep graphs (iterative stack).

---

## Practice Ladder

Work through these problems sequentially so each pattern reinforces the previous one:

- **Must:** Practice grid-as-graph DFS and BFS on *Number of Islands* and *Flood Fill*, reinforce outer-loop component scanning on *Number of Provinces*, apply two-coloring to *Is Graph Bipartite?*, and solidify Kahn's algorithm on *Course Schedule* and *Course Schedule II*.
- **Should:** Extend unweighted BFS to state-space search with *Word Ladder* and *Open the Lock*, then practice reverse-graph topological reasoning on *Find Eventual Safe States* while tracing SCC intuition on small directed examples.
- **Optional:** When the five core patterns feel automatic, implement Tarjan's or Kosaraju's algorithm from scratch to decompose directed graphs into Strongly Connected Components.

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [⚡ C# Companion](Week_08_Extended_CSharp_Complete.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
