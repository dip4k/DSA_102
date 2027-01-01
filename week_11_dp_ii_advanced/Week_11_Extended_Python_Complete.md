# Week 11 Extended Python Complete v13

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
>
> 💡 **Instructor Note:** *This Python 3.11+ guide is your practical coding blueprint for advanced dynamic programming on trees, directed acyclic graphs (DAGs), and bitmask subsets. Every pattern pairs plain-English intuition with typed, commented implementations and runnable self-tests you can execute directly.*

---

## Overview & The Shared Mental Model

In basic dynamic programming, you usually walk left to right across an array or top to bottom through a grid. Those problems feel approachable because the order of subproblems is obvious: index `i` only depends on smaller indices that you have already finished. Advanced DP gets interesting the moment your data stops sitting in a neat line.

Every pattern in this guide shares one core goal: **choose a state representation and an evaluation order that guarantee zero cycles while keeping memory small enough to fit in time and RAM.** Once you see that shared thread, four seemingly separate topics snap together into a single toolkit:

- **Trees** already have no cycles, so a single post-order depth-first search lets every child finish before its parent reads the result.
- **Directed acyclic graphs (DAGs)** can have multiple paths leading into the same node, so you sort the nodes in topological order (or reverse topological order) to make sure every dependency is ready before you combine it.
- **Bitmasks** handle small general graphs where paths *could* revisit nodes if you are not careful. Packing the visited set into a single integer turns "which nodes have I used so far?" into a fast array index that strictly grows as you add nodes, eliminating cycles from the state graph.
- **State compression and rerooting** trim wasted work and memory once the base recurrence is correct, letting you shift a tree's root in `O(1)` per edge or drop extra DP dimensions you no longer need.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 18}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start["🧩 Advanced DP Problem"] --> Q1{"Is the graph acyclic?"}
    Q1 -->|Yes| Q2{"Is it a tree?"}
    Q2 -->|Yes| TreeDP["🌳 Tree DP<br/>Post-order DFS"]
    Q2 -->|No| DagDP["🧭 DAG DP<br/>Topological Order"]
    Q1 -->|No, cycles exist| Q3{"Small N (<= 18-20)?"}
    Q3 -->|Yes| Bitmask["💡 Bitmask DP<br/>Visited Set as Integer"]
    Q3 -->|No| StateComp["⚙️ Rethink State<br/>or Non-DP Approach"]

    style Start fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style TreeDP fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style DagDP fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Bitmask fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style StateComp fill:#ffebee,stroke:#c62828,color:#b71c1c
```

## Focus Roadmap

Before diving into code, here is how to prioritize your practice time for this week:

- **Must-know core:** Build muscle memory for tree DP (post-order height and diameter recurrences), DAG DP with Kahn's topological sort, and subset/bitmask DP for small `N`. You should also be comfortable explaining why compressing a visited set into an integer keeps state transitions cheap.
- **Should-know extensions:** Practice rerooting DP so you can compute an answer for *every* node as the root in a single linear pass rather than repeating DFS `N` times. Also learn to recognize path-count DP on DAGs and basic state-size optimization (rolling rows or dropping redundant dimensions).
- **Optional stretch:** Once the core patterns feel automatic, tackle mixed advanced variants that combine bitmasks with digit DP, tree DP with extra knapsack budgets, or multi-constraint graph problems.

---

## Pattern 1: Tree DP (Binary Tree Diameter)

### Everyday Analogy
Imagine a plumbing network shaped like a tree, where water enters from a main junction and branches downward. You want to find the longest continuous pipe run between any two endpoints. Standing at any junction, you ask your left and right crews for the longest single pipe hanging below them. Passing through your junction connects those two lengths into one candidate span (`left + right`), while you report only the *single* deeper side (`1 + max(left, right)`) back up to your supervisor because a continuous path cannot split into a "Y" shape above you.

### From Naive to Optimal
1. **Naive baseline:** For every node in the tree, compute the height of its left and right subtrees from scratch to test `left_height + right_height`. On a skewed tree of `N` nodes, repeatedly walking downward takes `O(N^2)` time.
2. **Spot the bottleneck:** You are re-measuring the exact same subtree heights over and over again for every ancestor.
3. **Optimal approach:** Run one post-order DFS that returns each subtree's height to its parent *while simultaneously* updating a shared `best` diameter. Every node is visited exactly once.

### Convention Check: Edge Count vs. Node Count
Always clarify this upfront in an interview. The implementation below counts **edges** along the longest path between two nodes (matching LeetCode 543, Diameter of Binary Tree). Under this convention, an empty tree has diameter `0`, a single-node tree has diameter `0`, and a path `A - B - C` has diameter `2`. If an interviewer asks for **node count** instead, simply return `best + 1` for non-empty trees (and `0` for an empty tree).

### Python 3.11+ Implementation

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class TreeNode:
    """Minimal binary tree node for tree DP demonstrations."""

    val: int
    left: TreeNode | None = None
    right: TreeNode | None = None


def diameter(root: TreeNode | None) -> int:
    """Return the binary tree diameter measured in number of edges.

    A single node (or an empty tree) has diameter 0 because there are
    no edges connecting two distinct nodes.
    """
    best = 0

    def dfs(node: TreeNode | None) -> int:
        # Return the node-count height of the subtree rooted at `node`
        # so that a parent can add left + right to get edge count through it.
        nonlocal best
        if node is None:
            return 0

        left = dfs(node.left)
        right = dfs(node.right)

        # Path turning at `node` traverses `left` edges down the left side
        # and `right` edges down the right side.
        best = max(best, left + right)

        # A parent can only extend ONE branch downward without creating a fork.
        return 1 + max(left, right)

    dfs(root)
    return best
```

### Complexity & Scaling Limits
- **Time Complexity:** `O(N)`, where `N` is the number of nodes in the tree, because each node is visited once in post-order.
- **Auxiliary Space:** `O(H)`, where `H` is the height of the tree, for the recursive call stack. This is `O(log N)` for a balanced tree and `O(N)` in the worst case for a completely skewed tree.
- **Output Space:** `O(1)` (a single integer).

> [!TIP]
> In Python, the default recursion limit is around `1000`. If an interviewer warns you that `N` can reach `10^5` on a skewed tree, mention right away that you can replace the recursive DFS with an explicit stack doing iterative post-order traversal.

---

## Pattern 2: DAG DP with Topological Order (Longest Path)

### Everyday Analogy
Think of a university course catalog where arrows point from a course to the advanced courses that depend on it. If you want to know the longest prerequisite chain starting from each course, you cannot compute the chain length for *Algorithms 101* until you already know the longest chain starting from *Systems* and *Compilers*. Topological order lines up the courses so every prerequisite appears before the courses that require it. Walking that order **in reverse** guarantees that when you stand at course `u`, every course `v` you can jump to already has its final `dp[v]` locked in.

### From Naive to Optimal
1. **Naive baseline:** Launch a fresh DFS from every node and explore all outgoing paths without caching. In a diamond-shaped DAG where each layer has two choices, the number of distinct paths explodes to `O(2^N)`.
2. **Spot the bottleneck:** Overlapping subpaths are re-solved exponentially many times because you do not cache or order the evaluations.
3. **Optimal approach:** Run Kahn's algorithm (BFS with in-degrees) to produce a topological ordering and verify the graph really is a DAG. Then iterate over `reversed(topo)` so every outgoing neighbor `v` of `u` is finalized before `dp[u]` is computed.

### Python 3.11+ Implementation

```python
from __future__ import annotations

from collections import deque


def longest_path_dag(n: int, edges: list[tuple[int, int]]) -> list[int]:
    """Compute the longest directed path length (in edges) starting at each node.

    Raises:
        ValueError: If `n` is negative or if the directed graph contains a cycle.
    """
    if n < 0:
        raise ValueError("Number of nodes n must be non-negative.")

    graph: list[list[int]] = [[] for _ in range(n)]
    indegree = [0] * n

    for u, v in edges:
        graph[u].append(v)
        indegree[v] += 1

    # Kahn's algorithm: start with every node that has zero incoming dependencies.
    queue: deque[int] = deque(i for i in range(n) if indegree[i] == 0)
    topo: list[int] = []

    while queue:
        u = queue.popleft()
        topo.append(u)
        for v in graph[u]:
            indegree[v] -= 1
            if indegree[v] == 0:
                queue.append(v)

    # Nodes trapped inside or downstream of a cycle never reach in-degree 0,
    # so a short topological order proves the graph is not a DAG.
    if len(topo) != n:
        raise ValueError("Cycle detected: longest path DP requires a DAG.")

    dp = [0] * n
    # Reverse topological order guarantees that for every edge u -> v,
    # node v appears earlier in the loop, so dp[v] is already finalized.
    for u in reversed(topo):
        for v in graph[u]:
            dp[u] = max(dp[u], 1 + dp[v])

    return dp
```

### Concrete Trace: 4-Node DAG
Consider `n = 4` and `edges = [(0, 1), (0, 2), (1, 3), (2, 3)]` (a diamond where `0` reaches `3` via `1` or `2`):
- **Topological order (`topo`):** `[0, 1, 2, 3]`
- **Evaluation order (`reversed(topo)`):** `3 -> 2 -> 1 -> 0`

| Step | Node `u` | Outgoing Neighbors `v` | Transition | Updated `dp` Array |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `3` | none | Sink node stays `0` | `[0, 0, 0, 0]` |
| 2 | `2` | `3` | `max(0, 1 + dp[3]) = 1` | `[0, 0, 1, 0]` |
| 3 | `1` | `3` | `max(0, 1 + dp[3]) = 1` | `[0, 1, 1, 0]` |
| 4 | `0` | `1, 2` | `max(0, 1 + 1, 1 + 1) = 2` | `[2, 1, 1, 0]` |

### Complexity & Scaling Limits
- **Time Complexity:** `O(V + E)`, where `V = n` and `E = len(edges)`. Every node enters and leaves the queue once, and every edge is inspected once during Kahn's sort and once during the DP relaxation.
- **Auxiliary Space:** `O(V + E)` for the adjacency list, plus `O(V)` for `indegree`, `queue`, and `topo`.
- **Output Space:** `O(V)` for the returned `dp` array.

---

## Pattern 3: Bitmask DP (Traveling Salesperson Problem)

### Everyday Analogy
Picture a **panel of `N` light switches** on a wall—one switch for each city. Switch `k` is flipped **ON** (bit `1`) if you have already visited city `k`, and **OFF** (bit `0`) if you have not. The entire integer `mask` captures the exact set of cities you have visited so far. Rather than carrying around a slow Python `set` or `frozenset` as a dictionary key, you use that integer directly as an index into a flat list.

### From Naive `O(N!)` to Bitmask DP `O(N^2 * 2^N)`
1. **Naive baseline:** Try every permutation of the `N - 1` remaining cities, compute the round-trip cost, and take the minimum. With `N = 15`, `14!` is over `87` billion permutations—completely hopeless.
2. **Spot the bottleneck:** Suppose two different partial routes both visit `{0, 1, 2, 3}` and both end at city `3`. The remaining cities and the best way to finish the tour from city `3` are **identical** for both routes! Remembering the exact order of `{1, 2}` wastes massive effort; only the *visited set* (`mask`) and the *current city* (`u`) matter.
3. **Optimal approach:** Define `dp[mask][u]` as the minimum cost to start at city `0`, visit exactly the set of cities encoded in `mask`, and finish at city `u`. There are `2^N` masks and `N` ending cities, and each state tries up to `N` next cities `v`. That collapses `O(N!)` down to `O(N^2 * 2^N)`.

### Practical Interview Threshold
Bitmask DP trades factorial explosion for exponential memory. Here is the rough rule of thumb for live coding interviews:
- `N <= 16`: Comfortable in Python (`2^16 = 65,536` masks; ~1 million `(mask, u)` states).
- `N = 18` to `20`: Right at the practical ceiling (`2^20 = 1,048,576` masks). You will need careful memory layout or a lower-level language if the inner loop is heavy.
- `N > 20`: Bitmask DP is almost certainly the wrong tool unless additional pruning or problem structure reduces the reachable states.

### Python 3.11+ Implementation

```python
from __future__ import annotations


def tsp_dp(dist: list[list[int]]) -> int:
    """Return the minimum cost of a Hamiltonian cycle visiting every city once.

    Assumes `dist` is an n x n matrix where `dist[u][v]` is the directed cost
    from city `u` to city `v`. Supports asymmetric distance matrices.

    Raises:
        ValueError: If `dist` is empty or not square.
    """
    n = len(dist)
    if n == 0:
        raise ValueError("Distance matrix must contain at least one city.")
    if any(len(row) != n for row in dist):
        raise ValueError("Distance matrix must be square (n x n).")
    if n == 1:
        # With one city, staying put costs dist[0][0] (typically 0).
        return dist[0][0]

    inf = 10**18
    dp = [[inf] * n for _ in range(1 << n)]

    # Symmetry breaking: every closed tour visits city 0, so we fix city 0
    # as the starting point to avoid counting N identical rotated cycles.
    # Binary mask 1 (0b00...01) means only city 0 has been visited so far.
    dp[1][0] = 0

    for mask in range(1 << n):
        # Skip masks that do not include the starting city 0.
        if not (mask & 1):
            continue
        for u in range(n):
            current_cost = dp[mask][u]
            if current_cost == inf:
                continue
            for v in range(n):
                # Bit check: skip city v if its switch is already ON in mask.
                if mask & (1 << v):
                    continue
                # Bit transition: flip city v's switch ON. Because nxt > mask,
                # the outer loop always visits nxt strictly after mask.
                nxt = mask | (1 << v)
                candidate = current_cost + dist[u][v]
                if candidate < dp[nxt][v]:
                    dp[nxt][v] = candidate

    # All switches ON: e.g., for n = 3, (1 << 3) - 1 == 0b111 == 7.
    full = (1 << n) - 1
    return min(dp[full][u] + dist[u][0] for u in range(1, n))
```

### Concrete Trace: 3-Node Asymmetric TSP
Consider the asymmetric cost matrix:
```python
dist = [
    [0, 2, 9],
    [1, 0, 6],
    [3, 7, 0],
]
```
The optimal tour must start at `0`, visit `1` and `2`, and return to `0`.

| Step | `mask` (Binary) | Visited Set | End City `u` | `dp[mask][u]` | Next Transition |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `001` (`1`) | `{0}` | `0` | `0` | Go to `1` (`cost 2`), go to `2` (`cost 9`) |
| 2 | `011` (`3`) | `{0, 1}` | `1` | `2` | Go to `2`: `2 + dist[1][2] = 2 + 6 = 8` |
| 3 | `101` (`5`) | `{0, 2}` | `2` | `9` | Go to `1`: `9 + dist[2][1] = 9 + 7 = 16` |
| 4 | `111` (`7`) | `{0, 1, 2}` | `2` | `8` | Return to `0`: `8 + dist[2][0] = 8 + 3 = 11` |
| 5 | `111` (`7`) | `{0, 1, 2}` | `1` | `16` | Return to `0`: `16 + dist[1][0] = 16 + 1 = 17` |

The minimum closed tour is `0 -> 1 -> 2 -> 0` with total cost **`11`**. Notice how the direction mattered: the reverse tour `0 -> 2 -> 1 -> 0` costs `17`.

### Complexity & Scaling Limits
- **Time Complexity:** `O(N^2 * 2^N)` — there are `2^N` subsets, up to `N` ending cities, and up to `N` outgoing transitions per state.
- **Auxiliary Space:** `O(N * 2^N)` for the `dp` table.
- **Output Space:** `O(1)` (a single minimum integer cost).

---

## Bridging the Extra Focus Tags: Rerooting & State Compression

The Focus Roadmap also calls out **rerooting** and **state compression**. Here is the core intuition and a compact runnable snippet for each so you can recognize them immediately when they appear in an interview.

### Rerooting Intuition (Sum of Distances in a Tree)
Suppose you want the sum of distances from **every** node in an undirected tree to all other nodes. Running a separate DFS from each node takes `O(N^2)`. With **rerooting**, you compute the exact answer for node `0` in one bottom-up DFS while recording each subtree's size `sub[v]`. Then you do a second top-down DFS that slides the root across an edge from `u` to its child `v`:
- Every node inside `v`'s subtree (`sub[v]` nodes) gets **1 step closer**.
- Every other node in the tree (`n - sub[v]` nodes) gets **1 step farther**.

That gives the `O(1)` shift formula: `ans[v] = ans[u] - sub[v] + (n - sub[v])`.

```python
from __future__ import annotations


def sum_of_distances_in_tree(n: int, edges: list[tuple[int, int]]) -> list[int]:
    """Compute the sum of distances from every node to all others in O(N)."""
    if n <= 0:
        return []

    adj: list[list[int]] = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)

    sub = [1] * n
    ans = [0] * n

    def post_order(u: int, parent: int) -> None:
        for v in adj[u]:
            if v == parent:
                continue
            post_order(v, u)
            sub[u] += sub[v]
            # Every node in v's subtree is 1 edge farther from u than from v.
            ans[u] += ans[v] + sub[v]

    def pre_order(u: int, parent: int) -> None:
        for v in adj[u]:
            if v == parent:
                continue
            # Slide the root from u to v in O(1).
            ans[v] = ans[u] - sub[v] + (n - sub[v])
            pre_order(v, u)

    post_order(0, -1)
    pre_order(0, -1)
    return ans
```

- **Time Complexity:** `O(N)` (two linear passes).
- **Auxiliary Space:** `O(N)` for the adjacency list, `sub`, and recursion stack.
- **Output Space:** `O(N)` for `ans`.

### State Compression Intuition
"State compression" shows up in two related ways during interviews:
1. **Set compression (Bitmasks):** Packing a boolean array like `[True, False, True, False]` into an integer (`0b0101 = 5`) so you can index a table in `O(1)` and flip flags with `mask | (1 << v)`.
2. **Dimension compression (Rolling State):** When a DP transition only looks back at the immediately previous layer, drop the extra dimension. For example, in Tree House Robber (pick non-adjacent nodes), you do not need a global `dp[node][take]` map—each DFS call simply returns a 2-tuple `(skip_node, take_node)` and lets its parent discard the child tuple once combined. That keeps working memory tied to tree height rather than storing extra tables.

---

## Interview Talk Track & Common Curveballs

### How to Narrate These Patterns in a Live Interview
- **Name the cycle check early:** Say *"First, I want to verify whether dependencies can form a cycle. Because this is a tree/DAG, I can evaluate subproblems bottom-up without memoizing visited sets."*
- **State the exact convention:** Before coding `diameter`, confirm *"Should I return edge count (LeetCode 543) or node count?"* Before coding `tsp_dp`, confirm *"Can the distance matrix be asymmetric, and is the graph complete?"*
- **Quote the scaling wall:** For bitmask DP, explicitly tell the interviewer *"This runs in `O(N^2 * 2^N)` time and `O(N * 2^N)` space, which is ideal for `N <= 18` to `20`. If `N` were larger, I would switch to a heuristic or look for extra structure."*

### Common Curveballs
1. **"Can you return the actual optimal TSP tour instead of just the cost?"**
   - Keep a second table `parent[mask][u]` recording which previous city `prev_u` produced the best value for `dp[mask][u]`. After finding the best ending city `last_u` at `full`, walk backward: `prev_u = parent[mask][curr]`, clear `curr`'s bit with `mask ^= (1 << curr)`, and reverse the collected path at the end.
2. **"Your tree DP crashed with `RecursionError` on a 100,000-node skewed tree. How do you fix it?"**
   - Replace recursive `dfs` with an explicit stack producing nodes in reverse post-order (visit root, push children, reverse the order list), then loop through that list to compute `heights[node]` and `best` iteratively with zero recursion depth.
3. **"What if the DAG has negative edge weights or disconnected components?"**
   - Kahn's topological order still works identically with negative edge weights because it orders by *dependencies*, not weight magnitude. For disconnected components, initialize `dp` properly: use `0` if any node can start or end a path, or `-inf` if the problem requires starting from a specific source node `s`.

---

## Runnable Verification Tests

Save this file (or copy the code blocks above) and run it directly with `python3` or `py` to verify all four implementations, including edge cases like cycles in `longest_path_dag` and `n = 1` or asymmetric matrices in `tsp_dp`.

```python
def run_verification_tests() -> None:
    """Self-contained smoke and edge-case tests for all Week 11 patterns."""
    # 1. Tree diameter (edge count convention)
    assert diameter(None) == 0
    assert diameter(TreeNode(1)) == 0
    # Balanced tree: path 4 -> 2 -> 1 -> 3 has 3 edges
    balanced = TreeNode(1, TreeNode(2, TreeNode(4), TreeNode(5)), TreeNode(3))
    assert diameter(balanced) == 3
    # Skewed tree: 1 -> 2 -> 3 -> 4 has 3 edges
    skewed = TreeNode(1, TreeNode(2, TreeNode(3, TreeNode(4))))
    assert diameter(skewed) == 3

    # 2. Longest path in a DAG
    assert longest_path_dag(0, []) == []
    assert longest_path_dag(3, []) == [0, 0, 0]
    assert longest_path_dag(4, [(0, 1), (0, 2), (1, 3), (2, 3)]) == [2, 1, 1, 0]
    # Disconnected components: 0 -> 1 -> 2 and 3 -> 4
    assert longest_path_dag(5, [(0, 1), (1, 2), (3, 4)]) == [2, 1, 0, 1, 0]
    # Cycle detection must raise ValueError
    try:
        longest_path_dag(3, [(0, 1), (1, 2), (2, 0)])
    except ValueError:
        pass
    else:
        raise AssertionError("Expected ValueError for a cyclic graph.")

    # 3. Traveling Salesperson Problem (Bitmask DP)
    assert tsp_dp([[0]]) == 0
    assert tsp_dp([[7]]) == 7
    # Small asymmetric 3-node matrix: optimal tour 0 -> 1 -> 2 -> 0 = 2 + 6 + 3 = 11
    asym_3 = [
        [0, 2, 9],
        [1, 0, 6],
        [3, 7, 0],
    ]
    assert tsp_dp(asym_3) == 11
    # Classic symmetric 4-node matrix: optimal tour cost = 80
    sym_4 = [
        [0, 10, 15, 20],
        [10, 0, 35, 25],
        [15, 35, 0, 30],
        [20, 25, 30, 0],
    ]
    assert tsp_dp(sym_4) == 80

    # 4. Rerooting: sum of distances in a tree (LeetCode 834 example)
    assert sum_of_distances_in_tree(
        6, [(0, 1), (0, 2), (2, 3), (2, 4), (2, 5)]
    ) == [8, 12, 6, 10, 10, 10]

    print("All Week 11 extended Python verification tests passed.")


if __name__ == "__main__":
    run_verification_tests()
```

---

## Practice Ladder

- **Must complete first:** Implement Binary Tree Diameter and House Robber III to cement post-order tree DP, solve Longest Increasing Path in a Matrix or Course Schedule using topological DP, and write a clean subset/bitmask DP loop from scratch without peeking.
- **Should complete next:** Solve All Paths from Source to Target or Number of Ways in a DAG, implement Sum of Distances in Tree to lock in rerooting, and extend `tsp_dp` above with a `parent` table to reconstruct the winning tour.
- **Optional stretch:** Tackle aggressive state compression (rolling arrays or compact bit-packed DP states) and mixed-constraint problems that combine tree DP with capacity limits.

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
