# Week 09 Extended Python Complete v13

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
>
> 💡 **Instructor Note:** *This Python (3.11+) reference guide gives you production-clean, type-annotated implementations of the five core weighted-graph patterns—Dijkstra, Bellman-Ford, Floyd-Warshall, Disjoint Set Union (DSU), and Kruskal—complete with defensive edge-case guards, plain-English intuition, and runnable self-check tests.*

---

When a graph gains edge weights, plain BFS stops finding the shortest path because fewer hops no longer guarantee a lower total cost. This guide builds practical Python fluency across the five weighted-graph patterns you will reach for most often in FAANG interviews: single-source shortest paths, negative-weight shortest paths, all-pairs shortest paths, dynamic connectivity, and minimum spanning trees (MSTs).

## How to Pick the Right Algorithm

Before writing a single line of code, pause and classify the **problem shape**. Asking three quick questions—whether you need shortest paths, connectivity, or an MST; whether you need one source or every pair; and whether edge weights can go negative—immediately narrows the field to the right algorithm.

```mermaid
flowchart TD
    Q1{"🎯 What graph problem?"}
    Q2{"⚖️ Any negative edge weights?"}
    Q3{"🌍 All-pairs or single-source?"}
    A1["🌊 Dijkstra<br/>O((V + E) log V)"]
    A2["📣 Bellman-Ford<br/>O(V * E)"]
    A3["🗺️ Floyd-Warshall<br/>O(V^3)"]
    A4["🤝 DSU (Union-Find)<br/>O(alpha(V)) per op"]
    A5["🌲 Kruskal's MST<br/>O(E log E)"]

    Q1 -->|"Shortest path"| Q3
    Q1 -->|"Dynamic connectivity"| A4
    Q1 -->|"Minimum spanning tree"| A5
    Q3 -->|"All-pairs (small V)"| A3
    Q3 -->|"Single-source"| Q2
    Q2 -->|"No (all >= 0)"| A1
    Q2 -->|"Yes (may be < 0)"| A2

    style Q1 fill:#fff3e0,stroke:#e65100,color:#bf360c
    style Q2 fill:#fff3e0,stroke:#e65100,color:#bf360c
    style Q3 fill:#fff3e0,stroke:#e65100,color:#bf360c
    style A1 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style A2 fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style A3 fill:#ede7f6,stroke:#5e35b1,color:#311b92
    style A4 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style A5 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

## Naive -> Bottleneck -> Optimal Progression

Thinking through why simpler ideas fall short makes these algorithms much easier to recall under interview pressure.

- **Naive:** Explore every possible simple path from the source using DFS/backtracking to guarantee the minimum total weight. On a general graph, the number of paths can explode exponentially, making even modest inputs time out.
- **Bottleneck:** Plain DFS revisits the same vertex over and over through more expensive detours, and plain BFS locks in the fewest-edge path even when a longer route with tiny weights is cheaper. We need a way to *relax* edges monotonically (only keeping a path when it beats our best known distance) without re-exploring stale work.
- **Optimal:** Match the graph constraint to the lightest tool that preserves correctness. Use a min-heap for non-negative weights (Dijkstra), bounded edge-relaxation rounds when negative weights appear (Bellman-Ford), a shared-intermediate DP table for small all-pairs queries (Floyd-Warshall), and sorted edges paired with a DSU structure for connectivity and MSTs (Kruskal).

## Focus Roadmap

- **Must know:** You should be able to implement Dijkstra, Bellman-Ford, Floyd-Warshall, Disjoint Set Union (Union-Find), and Kruskal's MST cleanly from scratch, including their edge-case guards.
- **Should know:** Practice reconstructing the actual shortest path with a `parent` map, skipping stale heap entries safely in Python's `heapq`, and explaining why path compression plus union by rank keeps DSU fast.
- **Optional extensions:** Once the core five feel automatic, explore `0-1 BFS` with a `collections.deque`, Dijkstra on implicit grids, and negative-cycle extraction.

---

## Pattern 1: Dijkstra (Single-Source Shortest Path, Non-Negative Weights)

Use Dijkstra whenever you want the shortest distance from **one starting vertex** to every other vertex and **every edge weight is non-negative (`w >= 0`)**. This covers classic interview problems like network delay time, cheapest travel without discounts, and minimum-effort routing.

Think of Dijkstra like a **rippling water wave** expanding from the starting node. Because water always moves forward at non-negative cost, the very first time the wave reaches a node via the closest unsettled frontier, no later detour can ever arrive sooner. That is why we pop the smallest tentative distance from a min-heap and immediately trust it.

> [!TIP]
> **Why lazy deletion beats decrease-key in Python:** Python's standard `heapq` does not offer an `O(log V)` `decrease_key` operation. Instead of mutating entries inside the heap (which would require a custom indexed priority queue), we simply push the new `(better_dist, v)` pair and skip outdated copies later with `if d != dist[u]: continue`. Pushing duplicates costs at most `O(E)` heap entries, and `log(E)` is still `O(log V)` for simple graphs—so you keep the exact same big-O bound with far simpler, bug-free code.

```python
import heapq
import math
from typing import Hashable, TypeVar

T = TypeVar("T", bound=Hashable)


def dijkstra(graph: dict[T, list[tuple[T, float]]], start: T) -> dict[T, float]:
    """Compute shortest distances from `start` on a graph with non-negative weights.

    Safely initializes destination-only vertices that appear in neighbor lists
    but are missing as top-level keys in `graph`.
    """
    # Collect every vertex seen either as a source key or as a destination target.
    dist: dict[T, float] = {start: 0.0}
    for u, neighbors in graph.items():
        dist.setdefault(u, math.inf)
        for v, w in neighbors:
            if w < 0:
                raise ValueError(f"Dijkstra requires non-negative weights; got {w} on edge ({u}, {v}).")
            dist.setdefault(v, math.inf)

    heap: list[tuple[float, T]] = [(0.0, start)]

    while heap:
        d, u = heapq.heappop(heap)
        # Lazy deletion: skip stale heap entries superseded by a shorter path.
        if d != dist[u]:
            continue

        # Destination-only vertices may not exist as keys in `graph`.
        for v, w in graph.get(u, ()):
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                heapq.heappush(heap, (nd, v))

    return dist
```

---

## Pattern 2: Bellman-Ford (Single-Source Shortest Path, Negative Weights)

Reach for Bellman-Ford when your graph is **directed**, you still want shortest paths from **one source**, and **edge weights can be negative**. It is also the standard tool for **detecting negative-weight cycles** reachable from the source, where a shortest path is mathematically undefined because looping forever shrinks the total cost.

Picture Bellman-Ford as **gossip rounds** spreading across a town. In round 1, only the source's direct neighbors hear their best distance. In round 2, neighbors-of-neighbors hear potentially shorter routes that use two edges. Because any simple shortest path in a graph with `n` vertices uses at most `n - 1` edges, `n - 1` full rounds guarantee that every true shortest path has finished propagating.

That gives us a clean negative-cycle check: run **one extra (N-th) pass** over all edges. If any distance can *still* be improved on the N-th pass, a path must have used at least `n` edges to get cheaper, which is only possible by walking around a reachable negative-weight cycle.

```python
import math


def bellman_ford(
    n: int,
    edges: list[tuple[int, int, float]],
    start: int,
) -> tuple[list[float], bool]:
    """Compute shortest distances from `start` with negative weights allowed.

    Returns `(dist, has_negative_cycle)`, where `has_negative_cycle` is True
    when a negative-weight cycle is reachable from `start`.
    """
    if not (0 <= start < n):
        raise ValueError(f"start vertex {start} is out of bounds for n={n}.")

    dist: list[float] = [math.inf] * n
    dist[start] = 0.0

    # Any simple shortest path has at most n - 1 edges, so relax n - 1 rounds.
    for _ in range(n - 1):
        changed = False
        for u, v, w in edges:
            # Skip unreachable sources so `inf + w` never triggers bogus updates.
            if dist[u] != math.inf and dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                changed = True
        # Early exit: if an entire round changes nothing, distances have converged.
        if not changed:
            return dist, False

    # N-th pass: any further improvement proves a reachable negative-weight cycle.
    for u, v, w in edges:
        if dist[u] != math.inf and dist[u] + w < dist[v]:
            return dist, True

    return dist, False
```

---

## Pattern 3: Floyd-Warshall (All-Pairs Shortest Paths)

Choose Floyd-Warshall when you need the shortest distance between **every pair of vertices `(i, j)`** and the graph is **small** (typically `V <= 400`). It handles negative edge weights gracefully and lets you spot negative cycles immediately by checking whether any diagonal entry `dist[i][i]` drops below zero.

Think of it as unlocking **layover airports** one city at a time. At step `k`, you ask every pair `(i, j)` a single question: *"Is flying from `i` to `j` through layover `k` cheaper than my best route so far?"*

> [!IMPORTANT]
> **Why `k` MUST be the outermost loop:** Floyd-Warshall builds its answer incrementally by expanding the allowed set of intermediate vertices from `{}` to `{0}`, `{0, 1}`, and eventually `{0, ..., n - 1}`. If you put `k` inside the `i` and `j` loops, you would try to reuse paths `dist[i][k]` and `dist[k][j]` before all earlier layovers have been fully finalized, silently missing multi-hop shortcuts. Always keep the loop order `k -> i -> j`, and guard against `math.inf` before adding so you never waste work or risk unexpected behavior with unreachable pairs.

```python
import math


def floyd_warshall(mat: list[list[float]]) -> list[list[float]]:
    """Compute all-pairs shortest paths using an adjacency matrix.

    Unreachable edges should be represented as `math.inf`, and diagonal
    entries `mat[i][i]` should normally start at `0.0`.
    """
    n = len(mat)
    # Copy the matrix so callers keep their original input intact.
    dist: list[list[float]] = [row[:] for row in mat]

    # `k` MUST be outermost so each iteration allows {0..k} as intermediates.
    for k in range(n):
        for i in range(n):
            ik = dist[i][k]
            if ik == math.inf:
                # No path from i to k means no shortcut through k can exist.
                continue
            for j in range(n):
                kj = dist[k][j]
                if kj == math.inf:
                    continue
                candidate = ik + kj
                if candidate < dist[i][j]:
                    dist[i][j] = candidate

    return dist
```

---

## Pattern 4: Disjoint Set Union (Dynamic Connectivity)

Use Disjoint Set Union (DSU), also called Union-Find, when edges arrive dynamically and you repeatedly need to ask two questions: *"Are `a` and `b` already in the same group?"* and *"Merge the groups containing `a` and `b`."* It shines in cycle detection for undirected graphs, counting connected components, and Kruskal's MST.

Imagine **friend-circle merges** at a conference. Every attendee starts in their own circle of one, wearing a badge that points to the circle's leader. When two people introduce themselves, their leaders shake hands and the smaller circle joins the larger one (union by rank). Whenever someone asks who leads their circle, everyone along the lookup chain updates their badge to point straight to the top leader (path compression), keeping future lookups practically instant.

```python
class DSU:
    """Disjoint Set Union with path compression and union by rank.

    Maintains `components` so callers can query connectivity counts in O(1).
    """

    def __init__(self, n: int) -> None:
        if n < 0:
            raise ValueError(f"n must be non-negative; got {n}.")
        # Initially, every node is its own root with rank 0.
        self.parent: list[int] = list(range(n))
        self.rank: list[int] = [0] * n
        self.components: int = n

    def find(self, x: int) -> int:
        """Return the root representative of `x`, compressing the path along the way."""
        if self.parent[x] != x:
            # Flatten the tree so future queries jump directly to the root.
            self.parent[x] = self.find(self.parent[x])
        return self.parent[x]

    def union(self, a: int, b: int) -> bool:
        """Merge the sets containing `a` and `b`.

        Returns True if two distinct sets were merged, or False if they were
        already connected (which signals a cycle when adding an undirected edge).
        """
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False

        # Attach the shorter tree beneath the taller tree to keep depth minimal.
        if self.rank[ra] < self.rank[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        if self.rank[ra] == self.rank[rb]:
            self.rank[ra] += 1

        self.components -= 1
        return True
```

---

## Pattern 5: Kruskal's MST (Minimum Spanning Tree)

Use Kruskal when you have a **weighted, undirected graph** and want to connect all `n` vertices with the **smallest possible total edge weight** and zero cycles (for example, laying fiber-optic cable between offices).

Why does sorting edges and filtering through DSU guarantee an optimal, cycle-free tree? We greedily inspect the cheapest remaining edge `(w, u, v)`. If `u` and `v` are already in the same DSU component, adding that edge would create a cycle—and every edge already connecting them is at least as cheap—so we safely discard it. If they are in different components, merging them connects two previously separate islands at minimum cost. Once we accept exactly `n - 1` edges, we can stop early because any spanning tree on `n` vertices has exactly `n - 1` edges.

If the loop finishes with `len(chosen) < n - 1`, the input graph is **disconnected**, so no full spanning tree exists (we explicitly raise a `ValueError` or let callers handle the disconnected flag depending on the API contract—here we return a clear boolean flag `is_connected` alongside `total` and `chosen`).

```python
def kruskal(
    n: int,
    edges: list[tuple[float, int, int]],
) -> tuple[float, list[tuple[int, int, float]], bool]:
    """Compute a Minimum Spanning Tree for an undirected graph on `n` vertices.

    Each edge is formatted as `(weight, u, v)`.
    Returns `(total_weight, chosen_edges, is_connected)`. If `is_connected` is
    False, fewer than `n - 1` edges were accepted because the graph is disconnected.
    """
    if n <= 0:
        return 0.0, [], True

    dsu = DSU(n)
    total = 0.0
    chosen: list[tuple[int, int, float]] = []

    # Sort edges from cheapest to most expensive; DSU rejects any cycle-forming edge.
    for w, u, v in sorted(edges):
        if dsu.union(u, v):
            total += w
            chosen.append((u, v, w))
            # A spanning tree on n vertices always contains exactly n - 1 edges.
            if len(chosen) == n - 1:
                break

    is_connected = len(chosen) == n - 1
    return total, chosen, is_connected
```

---

## Complexity & Trade-Off Comparison

Use this table in interviews to state **Time**, **Auxiliary Space** (working memory inside the algorithm), and **Output Space** (the structure returned to the caller) clearly and separately.

| Algorithm | Problem Shape | Time Complexity | Auxiliary Space | Output Space |
| :--- | :--- | :--- | :--- | :--- |
| **Dijkstra** (`heapq`) | Single-source, `w >= 0` | `O((V + E) log V)` | `O(V + E)` (heap with lazy duplicates) | `O(V)` (`dist` map) |
| **Bellman-Ford** | Single-source, negative weights & cycle check | `O(V * E)` | `O(1)` extra (reuses `dist`) | `O(V)` (`dist` list) |
| **Floyd-Warshall** | All-pairs, small `V` | `O(V^3)` | `O(1)` extra (updates `dist` copy in place) | `O(V^2)` (`dist` matrix) |
| **DSU (Union-Find)** | Dynamic connectivity | `O(alpha(V))` amortized per op (effectively constant; `<= 4` for any realistic `V`) | `O(V)` (`parent` and `rank` arrays) | `O(1)` per query |
| **Kruskal's MST** | Minimum spanning tree (undirected) | `O(E log E)` (dominated by sorting edges) | `O(V + E)` (DSU arrays + sorted edge list) | `O(V)` (up to `V - 1` tree edges) |

> [!TIP]
> **Kruskal vs. Prim (High-ROI Interview Rule):** Both compute the exact same Minimum Spanning Tree weight. Prefer **Kruskal** on **sparse graphs** (where `E` is close to `V`) because sorting an edge list is simple and `O(E log E)` runs fast. Prefer **Prim** (with a min-heap or adjacency matrix) on **dense graphs** (where `E` is close to `V^2`) or when the graph is already given as an adjacency list and you want to grow a single tree outward from a starting vertex.

---

## Edge-Case Dry Run: Where Dijkstra Fails vs. Bellman-Ford Succeeds

Consider a 3-node directed graph starting at node `0` with edges:
- `0 -> 1` (weight `4`)
- `0 -> 2` (weight `5`)
- `2 -> 1` (weight `-3`)

Notice that the true shortest path from `0` to `1` is `0 -> 2 -> 1` with total cost `5 + (-3) = 2`, not the direct edge of cost `4`. Here is how the two algorithms diverge:

| Step | Dijkstra (Breaks on Negative Weight) | Bellman-Ford (Handles Negative Weight) |
| :--- | :--- | :--- |
| **Init** | `dist = {0: 0, 1: inf, 2: inf}`, heap `[(0, 0)]` | `dist = [0, inf, inf]` |
| **Step 1** | Pop `(0, 0)`. Relax `0 -> 1` (`4`) and `0 -> 2` (`5`). Heap: `[(4, 1), (5, 2)]`. | Round 1: relax `0 -> 1` (`4`), `0 -> 2` (`5`), then `2 -> 1` (`5 + (-3) = 2`). `dist = [0, 2, 5]`. |
| **Step 2** | Pop `(4, 1)` and finalize node `1` at `4`. Node `1` has no outgoing edges. | Round 2: no edge improves any distance (`changed = False`), so stop early. |
| **Step 3** | Pop `(5, 2)` and relax `2 -> 1` (`2 < 4`). If we had locked visited nodes, `1` would stay wrong at `4`! | Return `[0, 2, 5], has_negative_cycle=False`. |
| **Takeaway** | Negative edges violate the "closest popped node is final" assumption (and in larger graphs cause exponential re-pushes or wrong answers). | Relaxing all edges across `V - 1` rounds discovers the cheaper detour `0 -> 2 -> 1` cleanly and checks for negative cycles on round `V`. |

---

## Interview Talk-Track & Common Curveballs

When you finish implementing the core template in a live interview, interviewers frequently toss one of these follow-ups to test depth:

1. **Path reconstruction:** *"Great, you returned the shortest distance—now return the actual list of nodes."* Keep a `parent: dict[T, T | None]` map and set `parent[v] = u` whenever an edge relaxation improves `dist[v]`. Afterward, walk backward from `target` to `start` and reverse the list.
2. **`0-1 BFS` optimization:** *"What if every edge weight is strictly `0` or `1`?"* You no longer need a `heapq` or the `log V` factor. Use a `collections.deque`, push `0`-weight transitions to the **front** (`appendleft`), and push `1`-weight transitions to the **back** (`append`) to achieve `O(V + E)` time.
3. **Minimum-effort grid (modified Dijkstra):** *"You are crossing a 2D height grid where a path's cost is the maximum elevation jump along it, not the sum."* Keep the exact same Dijkstra skeleton, simply replacing `nd = d + w` with `nd = max(d, abs(grid[nr][nc] - grid[r][c]))`.
4. **Disconnected graph check in Kruskal:** Always confirm whether the prompt guarantees a connected graph. Checking `len(chosen) == n - 1` catches disconnected components cleanly in one line.

---

## Runnable Verification Tests

Paste this self-check block directly beneath the five implementations above (or run the file with `py <filename>.py`) to verify every pattern and edge case locally.

```python
def _run_self_tests() -> None:
    # 1. Dijkstra: normal shortest path, stale-heap skip, and unreachable node.
    weighted_graph = {
        "A": [("B", 4.0), ("C", 1.0)],
        "B": [("D", 1.0)],
        "C": [("B", 2.0), ("D", 5.0)],  # C->B (3.0) makes the earlier (4.0, B) heap entry stale.
        "E": [],  # Unreachable from A.
    }
    d_res = dijkstra(weighted_graph, "A")
    assert d_res == {"A": 0.0, "B": 3.0, "C": 1.0, "D": 4.0, "E": math.inf}, d_res

    # Dijkstra: destination-only vertex ("Z" is never a top-level key).
    dest_only = {"A": [("Z", 7.0)]}
    assert dijkstra(dest_only, "A") == {"A": 0.0, "Z": 7.0}

    # 2. Bellman-Ford: negative edge succeeds without cycle.
    bf_edges = [(0, 1, 4.0), (0, 2, 5.0), (2, 1, -3.0)]
    bf_dist, bf_cycle = bellman_ford(3, bf_edges, 0)
    assert bf_dist == [0.0, 2.0, 5.0] and not bf_cycle, (bf_dist, bf_cycle)

    # Bellman-Ford: reachable negative-weight cycle detected on the N-th pass.
    neg_cycle_edges = [(0, 1, 1.0), (1, 2, -2.0), (2, 1, -1.0)]
    _, has_cycle = bellman_ford(3, neg_cycle_edges, 0)
    assert has_cycle is True

    # 3. Floyd-Warshall: all-pairs shortest path with unreachable node (index 3).
    inf = math.inf
    mat = [
        [0.0, 3.0, inf, inf],
        [inf, 0.0, 1.0, inf],
        [2.0, inf, 0.0, inf],
        [inf, inf, inf, 0.0],
    ]
    fw = floyd_warshall(mat)
    assert fw[0][2] == 4.0 and fw[2][1] == 5.0 and fw[0][3] == inf, fw

    # 4. DSU: union, find, cycle detection, and component count.
    dsu = DSU(4)
    assert dsu.components == 4
    assert dsu.union(0, 1) is True
    assert dsu.union(1, 2) is True
    assert dsu.find(0) == dsu.find(2)
    assert dsu.union(0, 2) is False  # Already connected -> cycle.
    assert dsu.components == 2

    # 5. Kruskal: connected MST picks n - 1 edges with minimum total weight.
    mst_edges = [(1.0, 0, 1), (4.0, 0, 2), (2.0, 1, 2), (3.0, 2, 3), (10.0, 1, 3)]
    total, chosen, connected = kruskal(4, mst_edges)
    assert connected is True and total == 6.0 and len(chosen) == 3, (total, chosen, connected)

    # Kruskal: disconnected graph reports is_connected=False.
    disc_total, disc_chosen, disc_connected = kruskal(4, [(2.0, 0, 1)])
    assert disc_connected is False and disc_total == 2.0 and len(disc_chosen) == 1

    print("All Week 09 weighted-graph self-tests passed!")


if __name__ == "__main__":
    _run_self_tests()
```

---

## Practice Ladder

- **Must solve:** Start with Network Delay Time (Dijkstra), a directed prerequisite/cycle review (Bellman-Ford or topological sort), basic MST construction (Kruskal), and dynamic connectivity count (DSU).
- **Should solve:** Level up with counting shortest paths, Path With Minimum Effort (modified Dijkstra on a 2D grid), and negative-cycle detection drills.
- **Optional stretch:** Explore all-pairs path reconstruction with a `next_hop` matrix and compare sparse Kruskal against dense Prim on benchmark inputs.

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
