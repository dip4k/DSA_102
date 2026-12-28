# 16. Union-Find (Disjoint Set) Mastery Guide

Imagine you and I are organizing a massive alumni mixer with thousands of guests. At the start of the evening, nobody knows who is in whose group—every person is essentially a group of one. Whenever two people realize they know each other, their two friend circles merge into one bigger circle. Halfway through the night, someone asks you: *"Hey, are Alice and Bob in the same friend circle yet?"* You don't need to know the exact chain of introductions connecting them; you just need a fast way to check if they belong to the same group, and a fast way to merge two groups together.

That is **Union-Find** (also called **Disjoint Set Union**, or **DSU**). Instead of storing every friendship link in a giant web, each group elects one person as its **group leader (root)**. Everyone else simply remembers who their "manager" is in an org chart pointing upward. To check if Alice and Bob are in the same circle, you and I just walk up their org charts until we hit their top leaders (`find`). If they share the same leader, they are connected. If not, we merge their circles by having one leader report to the other (`union`).

---

## 1. Summary Table

| Level | Mental Model | State/Index | Drill Problems |
|---|---|---|---|
| 1. Basic Union-Find | Tree of elements where root represents set ID. | `parent[i]`: Parent of node `i`. | [LeetCode 547: Number of Provinces] (Medium) |
| 2. Path Compression + Rank | Flatten trees for `O(1)` amortized ops. | `parent[i]`, `rank[i]` / `size[i]`. | [LeetCode 684: Redundant Connection] (Medium) |
| 3. Cycle Detection | If two nodes in an edge have same root, a cycle exists. | Node `u`, Node `v` in current edge. | [LeetCode 261: Graph Valid Tree] (Medium) |
| 4. Connected Components | Count distinct roots or track component sizes. | `components`: Active components. | [LeetCode 323: Number of Connected Components in an Undirected Graph] (Medium) |
| 5. Kruskal's MST | Greedily pick minimum weight edges that don't form cycles. | Sorted edges, `weight`. | [LeetCode 1584: Min Cost to Connect All Points] (Medium) |

```mermaid
flowchart TD
    Start["🔍 Call union(u, v)"] --> Find["🔎 Find rootU & rootV<br/>(with Path Compression)"]
    Find --> Check{"❓ rootU == rootV?"}
    Check -->|"Yes (Same Set)"| Cycle["🔄 Already Connected<br/>(Cycle Detected!)"]
    Check -->|"No (Disjoint)"| Rank{"⚖️ Compare Ranks"}
    Rank -->|"rank["rootU"] &gt; rank["rootV"]"| AttachV["🌳 Attach rootV under rootU"]
    Rank -->|"rank["rootU"] &lt; rank["rootV"]"| AttachU["🌳 Attach rootU under rootV"]
    Rank -->|"Equal Ranks"| AttachEq["🌳 Attach rootV under rootU<br/>& increment rank["rootU"]"]

    style Start fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Check fill:#fff8e1,stroke:#f57f17,color:#e65100
    style Rank fill:#fff8e1,stroke:#f57f17,color:#e65100
    style Cycle fill:#ffebee,stroke:#c62828,color:#b71c1c
    style AttachV fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style AttachU fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style AttachEq fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

---

## 2. Pattern Recognition & First-Principles Depth

### How to Spot Union-Find in an Unseen Interview Problem
When you read a problem prompt in a 45-minute interview, look for these four strong signals that point straight to Union-Find:
1. **Dynamic Connectivity (Streaming Edges):** Edges or relationships arrive one by one, and you are asked whether two nodes are connected *right now* or when they first become connected.
2. **Equivalence Grouping / Transitive Merging:** Phrases like *"if A is friends with B, and B is friends with C, then A and C are in the same group"* or *"merge accounts that share an email."*
3. **Undirected Cycle Detection:** You are building a graph edge by edge and need to know the exact edge that creates a loop (or verify that no loops exist).
4. **Static Component Counting Without Shortest Paths:** You only care about *which group* a node belongs to or *how many* groups exist—not the shortest path or exact distance between two nodes.

### Naive Baseline -> Bottleneck -> Pattern Pivot
Why does Union-Find beat repeated BFS/DFS or a flat group-ID array? Let's trace the evolution from first principles:

1. **Naive Baseline (Repeated BFS / DFS):**
   Whenever a new edge `(u, v)` arrives or someone asks *"are `u` and `v` connected?"*, you could run a BFS or DFS from `u` to see if you reach `v`.
   * **Bottleneck:** Each query or edge check traverses up to `O(V + E)` nodes and edges. Across `Q` streaming operations, that explodes to `O(Q * (V + E))` time—way too slow when `Q` and `V` are around `10^5`.
2. **Better Attempt (Flat Group-ID Array):**
   You could store `group[i]` for every node. Checking if `u` and `v` are connected becomes `O(1)` (`group[u] == group[v]`).
   * **Bottleneck:** When you merge two groups, you have to scan the entire array and overwrite every member of `u`'s group with `v`'s group ID. That makes every `union` take `O(N)` time, or `O(N^2)` across `N` merges.
3. **Optimal Pivot (Union-Find with Path Compression + Rank):**
   Instead of updating *every* member when two groups merge, we only update **one pointer**: the leader of the smaller group points to the leader of the larger group. That makes `union` an `O(1)` pointer swap once we know the leaders, and by flattening paths whenever we walk up to a leader (**Path Compression**) and keeping trees balanced (**Union by Rank**), both `find` and `union` run in essentially constant `O(alpha(N))` amortized time.

---

## Level 1: Basic Union-Find

### Intuition & How It Works
At this foundational level, you and I represent our friend circles as an upside-down forest of trees stored inside a single `parent` array. Every element `i` from `0` to `n - 1` starts as its own group leader, meaning `parent[i] == i`.

When we want to know which group element `i` belongs to, we call `find(i)` and follow the `parent` pointers upward until we hit a node that points to itself—that's the root leader. When we want to merge the groups containing `i` and `j`, we call `union(i, j)`: we first find both of their root leaders (`rootI` and `rootJ`). If they are already the same leader, they are already in the same group and we do nothing. Otherwise, we make one leader point to the other (`parent[rootI] = rootJ`), merging the two entire trees in one step.

### Visual State Transitions
Let's trace `union(0, 1)` followed by `union(1, 2)` on 4 elements (`0, 1, 2, 3`):

| Step | Action | `parent` Array | What Happened |
|---|---|---|---|
| Init | Initialize | `[0, 1, 2, 3]` | Each node points to itself as its own root leader. |
| 1 | `union(0, 1)` | `[0, 0, 2, 3]` | `find(0) = 0`, `find(1) = 1`. Root `1` now points to root `0` (or vice versa; here `parent[1] = 0`). |
| 2 | `union(1, 2)` | `[0, 0, 0, 3]` | `find(1) = 0`, `find(2) = 2`. Root `2` now points to root `0`, uniting `{0, 1, 2}`. |

### Clarifying Bounds & Interview Talk Track
* **Clarifying Questions to Ask:** Are node IDs `0`-indexed (`0` to `n - 1`) or `1`-indexed (`1` to `n`)? Can `n` be `0` or `1`? Can `union(x, x)` be called with the same node?
* **What to Say Out Loud:** *"I'll model each element as pointing to a parent in an array, initialized so every node is its own root. To check connectivity, I'll walk up to the root; to merge, I'll connect the two roots. Note that without balancing, this tree can skew into a chain of length `N`, so I'll optimize it with path compression and rank next."*

### Complexity Deconstruction
* **Time Complexity:** `O(N)` worst-case per `find` and `union` call if merges happen in a one-sided chain (e.g., `union(0, 1)`, `union(1, 2)`, ..., `union(N-2, N-1)`).
* **Auxiliary Space:** `O(N)` for the `parent` array of size `N`.
* **Output Space:** `O(1)`—`find` returns a single integer root ID and `union` mutates the structure in place.

### Code Snippets

```python
# Problem: Implement a basic Disjoint Set data structure to group elements and determine if they belong to the same set.
class UnionFind:
    def __init__(self, size: int):
        # Guard against negative sizes; size == 0 creates an empty structure safely.
        if size < 0:
            raise ValueError("Size cannot be negative.")
        # 1. Initialize state: Each node starts as its own parent (root leader).
        self.parent = list(range(size))

    def find(self, i: int) -> int:
        # 2. Walk up the tree until we reach the root (where parent[i] == i).
        while i != self.parent[i]:
            i = self.parent[i]
        return i

    def union(self, i: int, j: int) -> None:
        # 3. Always locate the root leaders first—never link raw nodes directly.
        root_i = self.find(i)
        root_j = self.find(j)
        # 4. If leaders differ, merge the two sets by pointing one root to the other.
        if root_i != root_j:
            self.parent[root_i] = root_j
```

```csharp
// Problem: Implement a basic Disjoint Set data structure to group elements and determine if they belong to the same set.
public class UnionFind {
    private readonly int[] parent;

    public UnionFind(int size) {
        // Guard against negative sizes; size == 0 creates an empty structure safely.
        if (size < 0) throw new ArgumentOutOfRangeException(nameof(size));
        // 1. Initialize state: Each node starts as its own parent (root leader).
        parent = new int[size];
        for (int i = 0; i < size; i++) {
            parent[i] = i;
        }
    }

    public int Find(int i) {
        // 2. Walk up the tree until we reach the root (where parent[i] == i).
        while (i != parent[i]) {
            i = parent[i];
        }
        return i;
    }

    public void Union(int i, int j) {
        // 3. Always locate the root leaders first—never link raw nodes directly.
        int rootI = Find(i);
        int rootJ = Find(j);
        // 4. If leaders differ, merge the two sets by pointing one root to the other.
        if (rootI != rootJ) {
            parent[rootI] = rootJ;
        }
    }
}
```

### Edge-Case Dry Run
* **`n = 0` or `n = 1`:** With `n = 0`, `parent` is empty `[]` and no indices exist. With `n = 1`, `parent = [0]`, `find(0)` immediately exits the `while` loop (`0 == parent[0]`) and returns `0`.
* **Self-loop `union(2, 2)`:** `rootI = find(2)` and `rootJ = find(2)` return the same root, so `rootI != rootJ` is `false` and the tree is untouched.

### ⚠️ Gotchas & Pitfalls
* **Linear Time Degradation:** Without rank or path compression, trees can become linked lists, making `find` `O(N)`.
* **Not Using `find` in `union`:** Mistakenly writing `parent[i] = j` instead of `parent[find(i)] = find(j)` breaks the tree and orphans `i`'s existing group.
* **Zero-based vs One-based Indexing:** Pay attention to node IDs. Initialize `size + 1` if nodes are `1`-indexed.

### Drill Problems
* [LeetCode 547: Number of Provinces] (Medium)

---

## Level 2: Path Compression + Union by Rank

### Intuition & How It Works
Basic Union-Find has one glaring flaw: if we blindly attach trees, we can accidentally build a tall, skinny chain that takes `O(N)` steps to climb. We fix this with two simple ideas working together:

1. **Path Compression (Flatten as you climb):** Whenever you call `find(i)` and walk up a chain of managers to reach the CEO, why not remember who the CEO is on your way back down? Path compression rewires every node along that lookup path to point **directly** to the root. The next time anyone asks about those nodes, the answer is one hop away.
2. **Union by Rank (Keep trees shallow):** Think of `rank[i]` as an upper bound on how tall tree `i` is. When merging two trees, we always attach the **shorter** tree under the **taller** tree's root. That way, the overall height doesn't grow unless both trees were already the exact same height—and even then, it only grows by 1.

### Visual State Transitions
*Operations: `find(3)` where the path is `3 -> 2 -> 1 -> 0`*

```mermaid
flowchart LR
    subgraph Before["🐢 Before find(3): O(N) Chain"]
        B3["Node 3"] --> B2["Node 2"] --> B1["Node 1"] --> B0["🎯 Root 0"]
    end
    subgraph After["⚡ After find(3): Flattened Tree"]
        A3["Node 3"] --> A0["🎯 Root 0"]
        A2["Node 2"] --> A0
        A1["Node 1"] --> A0
    end

    style B0 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style A0 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style B3 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style A3 fill:#e1f5fe,stroke:#0288d1,color:#01579b
```

| Step | Action | `parent` State | What Happened |
|---|---|---|---|
| 0 | Initial path | `[0, 0, 1, 2]` | Chain of height 3 (`3 -> 2 -> 1 -> 0`). |
| 1 | `find(3)` recurses up | Reaches root `0` | Calls `find(2) -> find(1) -> find(0)` and gets `0`. |
| 2 | Backtrack updates | `[0, 0, 0, 0]` | Every visited node now points straight to root `0`. |

### Clarifying Bounds & Interview Talk Track
* **Clarifying Questions to Ask:** Are we querying group sizes (which favors **Union by Size**) or just connectivity (where **Union by Rank** is great)? Could `N` exceed `10^5` where deep recursion might hit a stack limit?
* **What to Say Out Loud:** *"I'll add two optimizations: path compression in `find` to flatten lookup paths, and union by rank in `union` so we always attach the shorter tree under the taller one. Together, they give us `O(alpha(N))` amortized time per operation—practically `O(1)` for any real-world input. I'll also have `union` return a boolean indicating whether a merge actually happened, which makes cycle detection trivial."*

### Complexity Deconstruction
* **Time Complexity:** `O(alpha(N))` amortized per `find` and `union`. In plain English, `alpha(N)` is the **inverse Ackermann function**, which grows so unimaginably slowly that for any input size smaller than the number of atoms in the observable universe (`N <= 10^80`), `alpha(N)` is at most `4` or `5`. In interviews, you can state "`O(alpha(N))` amortized, which is effectively `O(1)`."
* **Auxiliary Space:** `O(N)` for the `parent` and `rank` arrays, plus `O(alpha(N))` amortized call-stack space for recursive `find` (or `O(1)` if written iteratively).
* **Output Space:** `O(1)`—`find` returns an integer root and `union` returns a boolean.

### Code Snippets

```python
# Problem: Optimize Union-Find using path compression for faster lookups and union by rank to keep trees shallow.
class UnionFindRank:
    def __init__(self, size: int):
        if size < 0:
            raise ValueError("Size cannot be negative.")
        # 1. Initialize state: Each node is its own root, and initial rank (height bound) is 1.
        self.parent = list(range(size))
        self.rank = [1] * size

    def find(self, i: int) -> int:
        # 2. Path compression: Recursively find the root and point every visited node directly to it.
        if self.parent[i] != i:
            self.parent[i] = self.find(self.parent[i])
        return self.parent[i]

    def union(self, i: int, j: int) -> bool:
        # 3. Locate the root leaders of both elements.
        root_i = self.find(i)
        root_j = self.find(j)

        # 4. If both share the same root, they are already connected; no merge occurred.
        if root_i == root_j:
            return False

        # 5. Union by rank: Attach the shorter tree under the root of the taller tree.
        if self.rank[root_i] > self.rank[root_j]:
            self.parent[root_j] = root_i
        elif self.rank[root_i] < self.rank[root_j]:
            self.parent[root_i] = root_j
        else:
            # 6. Only when ranks are equal does the resulting tree's height bound increase by 1.
            self.parent[root_j] = root_i
            self.rank[root_i] += 1
        return True
```

```csharp
// Problem: Optimize Union-Find using path compression for faster lookups and union by rank to keep trees shallow.
public class UnionFindRank {
    private readonly int[] parent;
    private readonly int[] rank;

    public UnionFindRank(int size) {
        if (size < 0) throw new ArgumentOutOfRangeException(nameof(size));
        // 1. Initialize state: Each node is its own root, and initial rank (height bound) is 1.
        parent = new int[size];
        rank = new int[size];
        for (int i = 0; i < size; i++) {
            parent[i] = i;
            rank[i] = 1;
        }
    }

    public int Find(int i) {
        // 2. Path compression: Recursively find the root and point every visited node directly to it.
        if (parent[i] != i) {
            parent[i] = Find(parent[i]);
        }
        return parent[i];
    }

    // Marked virtual so subclasses (like ComponentUF) can cleanly override Union.
    public virtual bool Union(int i, int j) {
        // 3. Locate the root leaders of both elements.
        int rootI = Find(i);
        int rootJ = Find(j);

        // 4. If both share the same root, they are already connected; no merge occurred.
        if (rootI == rootJ) return false;

        // 5. Union by rank: Attach the shorter tree under the root of the taller tree.
        if (rank[rootI] > rank[rootJ]) {
            parent[rootJ] = rootI;
        } else if (rank[rootI] < rank[rootJ]) {
            parent[rootI] = rootJ;
        } else {
            // 6. Only when ranks are equal does the resulting tree's height bound increase by 1.
            parent[rootJ] = rootI;
            rank[rootI]++;
        }
        return true;
    }
}
```

### Edge-Case Dry Run
* **Already-merged elements (`union(0, 1)` called twice):** First call returns `True` (`true`) and merges `0` and `1` with `rank[0] = 2`. Second call sees `find(0) == find(1) == 0`, returns `False` (`false`), and leaves `rank[0]` unchanged.
* **Single element (`n = 1`):** `parent = [0]`, `rank = [1]`. Calling `find(0)` hits the base case `parent[0] == 0` and returns `0` immediately.

### ⚠️ Gotchas & Pitfalls
* **Iterative vs Recursive Path Compression:** Deep recursive `find` can risk a stack overflow on extreme inputs before paths flatten; an iterative two-pass `find` (first walk to root, then walk again updating parents) avoids recursion overhead entirely.
* **Union by Size vs Rank:** Rank tracks a height upper bound; Size tracks exact node count. Both give `O(alpha(N))` time, so pick Size whenever the problem asks *"how big is the largest group?"*
* **Returning `false` on Redundant Union:** Always return `true` when a merge happens and `false` when the nodes were already in the same set—this boolean return value powers Level 3 and Level 5 cleanly.

### Drill Problems
* [LeetCode 684: Redundant Connection] (Medium)

---

## Level 3: Cycle Detection

### Intuition & How It Works
Suppose you and I are building a road network between cities, one bridge at a time. Before we build a bridge between city `u` and city `v`, we ask our Union-Find structure: *"Can you already drive from `u` to `v` using existing bridges?"*

If `find(u) == find(v)`, they are already in the same connected component—which means adding the edge `[u, v]` creates a **closed loop (cycle)**. Because `union(u, v)` returns `false` whenever `u` and `v` already share a root, detecting a cycle in an undirected graph is literally just checking `if not uf.union(u, v)`.

### Visual State Transitions
*Edges processed in order: `[0, 1]`, `[1, 2]`, `[0, 2]`*

| Step | Edge Processed | Root of `u`, Root of `v` | Action | Result |
|---|---|---|---|---|
| 1 | `[0, 1]` | `0`, `1` (different) | Merge `{0, 1}` | No cycle |
| 2 | `[1, 2]` | `0`, `2` (different) | Merge `{0, 1, 2}` | No cycle |
| 3 | `[0, 2]` | `0`, `0` (same!) | `union(0, 2)` returns `false` | **Cycle detected!** |

### Clarifying Bounds & Interview Talk Track
* **Clarifying Questions to Ask:** Is the graph **undirected**? (Union-Find cycle detection only works for undirected graphs!) Are node labels `1`-indexed (as in LeetCode 684) or `0`-indexed (as in LeetCode 261)? Can there be self-loops or duplicate edges?
* **What to Say Out Loud:** *"Since the graph is undirected, I can stream the edges into a Union-Find structure. If any edge `[u, v]` connects two nodes that already share the same root, that edge must close a cycle, so I'll return it immediately."*

### Complexity Deconstruction
* **Time Complexity:** `O(E * alpha(V))`, where `E` is the number of edges and `V` is the number of vertices. Each edge performs one `union` call.
* **Auxiliary Space:** `O(V)` for the `parent` and `rank` arrays inside `UnionFindRank`.
* **Output Space:** `O(1)` (returns a single 2-element edge array `[u, v]`, or an empty array if no cycle exists).

### Code Snippets

```python
# Problem: Detect redundant connections in an undirected graph by identifying if a new edge forms a cycle.
def findRedundantConnection(edges: list[list[int]]) -> list[int]:
    if not edges:
        return []
    # 1. Initialize Union-Find for 1-indexed nodes (1..N, where N = len(edges) in LeetCode 684).
    uf = UnionFindRank(len(edges) + 1)
    # 2. Process each edge in order to build the graph incrementally.
    for u, v in edges:
        # 3. If union returns False, u and v already share a root -> this edge creates a cycle.
        if not uf.union(u, v):
            return [u, v]
    return []
```

```csharp
// Problem: Detect redundant connections in an undirected graph by identifying if a new edge forms a cycle.
public int[] FindRedundantConnection(int[][] edges) {
    if (edges == null || edges.Length == 0) return Array.Empty<int>();
    // 1. Initialize Union-Find for 1-indexed nodes (1..N, where N = edges.Length in LeetCode 684).
    UnionFindRank uf = new UnionFindRank(edges.Length + 1);
    // 2. Process each edge in order to build the graph incrementally.
    foreach (var edge in edges) {
        // 3. If Union returns false, u and v already share a root -> this edge creates a cycle.
        if (!uf.Union(edge[0], edge[1])) {
            return edge;
        }
    }
    return Array.Empty<int>();
}
```

### Edge-Case Dry Run
* **Empty edge list (`edges = []`):** Guard clause returns `[]` immediately without allocating `UnionFindRank`.
* **Self-loop (`[2, 2]`):** `find(2) == find(2)`, so `union(2, 2)` immediately returns `false` and flags `[2, 2]` as a cycle.
* **No cycles (e.g., `edges = [[1, 2], [2, 3]]`):** Both `union` calls return `true`, the loop finishes, and `[]` is returned.

### ⚠️ Gotchas & Pitfalls
* **Directed Graphs:** Standard Union-Find only detects cycles in **undirected** graphs. In a directed graph (`0 -> 1`, `0 -> 2`, `1 -> 2`), Union-Find would falsely think `1 -> 2` is a cycle even though it's a valid DAG. Use DFS 3-color marking or Kahn's topological sort for directed graphs.
* **Multi-edges & Self-loops:** Union-Find immediately flags duplicate edges and self-loops as cycles, so clarify with your interviewer whether those can appear in the input.
* **Finding the Cycle Members:** Union-Find tells you *which edge* closed a cycle, not the full list of nodes on the cycle path.

### Drill Problems
* [LeetCode 261: Graph Valid Tree] (Medium)

---

## Level 4: Connected Components

### Intuition & How It Works
Imagine starting with `N` separate islands (`components = N`). Every time we build a bridge between two **previously disconnected** islands, two separate landmasses effectively become one connected region—so our total number of distinct components drops by exactly `1`. If we build a bridge between two cities that were *already* on the same landmass (`union` returns `false`), the component count doesn't change.

By tracking a single `components` counter inside our `ComponentUF` subclass, we can answer *"how many connected components exist right now?"* in `O(1)` time at any point, without ever scanning the `parent` array.

### Visual State Transitions
*Nodes = 5 (`0..4`). Edges: `[0, 1]`, `[1, 2]`, `[3, 4]`*

| Step | Action | `components` | Active Sets |
|---|---|---|---|
| Init | Initialize 5 nodes | `5` | `{0}, {1}, {2}, {3}, {4}` |
| 1 | `union(0, 1)` -> `true` | `4` | `{0, 1}, {2}, {3}, {4}` |
| 2 | `union(1, 2)` -> `true` | `3` | `{0, 1, 2}, {3}, {4}` |
| 3 | `union(3, 4)` -> `true` | `2` | `{0, 1, 2}, {3, 4}` |

### Clarifying Bounds & Interview Talk Track
* **Clarifying Questions to Ask:** Are there isolated nodes that never appear in the `edges` list? (Yes—initializing `components = n` handles isolated nodes automatically!) Can `n` be `0`?
* **What to Say Out Loud:** *"Instead of scanning the `parent` array at the end to count roots, I'll maintain a `components` counter initialized to `N`. Every successful `union` merges two distinct groups into one, so I'll decrement `components` by `1` whenever `union` returns `true`."*

### Complexity Deconstruction
* **Time Complexity:** `O(E * alpha(V))` to process `E` edges, and `O(1)` to query the component count at any moment.
* **Auxiliary Space:** `O(V)` for `parent` and `rank` arrays plus `O(1)` for the `components` integer.
* **Output Space:** `O(1)` (returns a single integer count).

### Code Snippets

```python
# Problem: Extend the Union-Find structure to keep track of the total number of disjoint components as edges are processed.
class ComponentUF(UnionFindRank):
    def __init__(self, size: int):
        super().__init__(size)
        # 1. Start with every node as its own isolated component.
        self.components = size

    def union(self, i: int, j: int) -> bool:
        # 2. Attempt to merge the two sets using the parent class's rank + path compression logic.
        merged = super().union(i, j)
        # 3. Only decrement when two previously separate components actually merged.
        if merged:
            self.components -= 1
        return merged
```

```csharp
// Problem: Extend the Union-Find structure to keep track of the total number of disjoint components as edges are processed.
public class ComponentUF : UnionFindRank {
    public int Components { get; private set; }

    public ComponentUF(int size) : base(size) {
        // 1. Start with every node as its own isolated component.
        Components = size;
    }

    // Override base.Union polymorphically so callers holding a UnionFindRank reference also update Components.
    public override bool Union(int i, int j) {
        // 2. Attempt to merge the two sets using the base rank + path compression logic.
        bool merged = base.Union(i, j);
        // 3. Only decrement when two previously separate components actually merged.
        if (merged) {
            Components--;
        }
        return merged;
    }
}
```

### Edge-Case Dry Run
* **`n = 4, edges = []` (All isolated nodes):** `components` starts at `4`, loop runs 0 times, returns `4`.
* **`n = 3, edges = [[0, 1], [1, 2], [0, 2]]` (Redundant edge):** `[0, 1]` drops `components` to `2`; `[1, 2]` drops it to `1`; `[0, 2]` returns `false`, so `components` stays `1` (never drops to `0`).

### ⚠️ Gotchas & Pitfalls
* **Scanning `parent` Post-Hoc:** Counting `parent[i] == i` at the end works, but maintaining a live `components` counter is cleaner, `O(1)`, and works mid-stream.
* **Isolated Nodes:** Always initialize `components` to total nodes `N`, not the number of unique nodes mentioned in `edges`.
* **Dynamic Size Queries:** If a problem asks for the *size of the largest component*, store a `size` array instead of `rank` and add `size[rootJ]` into `size[rootI]` on every merge.

### Drill Problems
* [LeetCode 323: Number of Connected Components in an Undirected Graph] (Medium)
* [LeetCode 200: Number of Islands] (Medium) - Can be done via UF!

---

## Level 5: Kruskal's Minimum Spanning Tree (MST)

### Intuition & How It Works
Suppose you want to connect all houses in a neighborhood with fiber-optic cable at the lowest total cost. You have a list of possible cable routes and their prices. What's the most natural greedy strategy?

**Sort all possible edges from cheapest to most expensive**, and inspect them one by one. For each edge `(weight, u, v)`, ask our `ComponentUF` structure: *"Are `u` and `v` already connected by a cheaper route?"* If **no** (`uf.union(u, v)` is `true`), we lay the cable, add `weight` to our total cost, and increment `edges_used`. If **yes**, adding that cable would create a redundant loop, so we skip it! As soon as `edges_used == n - 1` (meaning `uf.components == 1`), all `n` nodes are connected in a single Minimum Spanning Tree and we can stop early.

### Visual State Transitions
*Sorted Edges `(weight, u, v)`: `(1, 0, 1)`, `(2, 1, 2)`, `(3, 0, 2)` on 3 nodes*

| Step | Edge Examined | `u` & `v` Disjoint? | MST Cost | `components` | Action |
|---|---|---|---|---|---|
| 1 | `(1, 0, 1)` | Yes | `1` | `2` | Merge `0` and `1` |
| 2 | `(2, 1, 2)` | Yes | `3` | `1` | Merge `1` and `2` -> Stop (`edges_used == 2`) |
| 3 | `(3, 0, 2)` | (Skipped due to early break) | `3` | `1` | Already 1 component |

### Clarifying Bounds & Interview Talk Track
* **Clarifying Questions to Ask:** Can `n <= 1` (0 or 1 point, where cost is `0`)? Is the graph guaranteed to be connected, or should we return `-1` when no MST exists (as in LeetCode 1135)? Could edge weights or total MST cost overflow a 32-bit integer?
* **What to Say Out Loud:** *"I'll use Kruskal's algorithm: generate all pairwise edges, sort them by Manhattan distance ascending, and greedily union disjoint components using Union-Find. I'll terminate early as soon as `n - 1` edges are added, and for general graphs I'll verify `uf.components == 1` to ensure the graph was actually connected."*

### Complexity Deconstruction
* **Time Complexity:** `O(E log E)` in general, dominated by sorting the edges. For `MinCostConnectPoints` (a complete graph on `N` points), there are `E = N * (N - 1) / 2` edges, so sorting takes `O(N^2 log N)`. The Union-Find operations take `O(E * alpha(N))`, which is absorbed by sorting.
* **Auxiliary Space:** `O(E)` (`O(N^2)` for `MinCostConnectPoints`) to store the generated edge list, plus `O(N)` for `ComponentUF`.
* **Output Space:** `O(1)` (returns a single integer total MST cost).

### Code Snippets

```python
# Problem: Apply Kruskal's algorithm using Union-Find to find the minimum cost to connect all points in a plane.
def minCostConnectPoints(points: list[list[int]]) -> int:
    n = len(points)
    # Guard clause: 0 or 1 point requires 0 edges and 0 cost to connect.
    if n <= 1:
        return 0

    edges = []
    # 1. Generate all pairwise edges with their Manhattan distances (weights).
    for i in range(n):
        for j in range(i + 1, n):
            dist = abs(points[i][0] - points[j][0]) + abs(points[i][1] - points[j][1])
            edges.append((dist, i, j))

    # 2. Sort edges by weight ascending (greedy choice: cheapest valid edge first).
    edges.sort()
    uf = ComponentUF(n)
    mst_cost = 0
    edges_used = 0

    # 3. Process edges from smallest weight to largest.
    for weight, u, v in edges:
        # 4. Only add the edge if u and v are in different components (no cycle).
        if uf.union(u, v):
            mst_cost += weight
            edges_used += 1
            # 5. Early termination: A spanning tree on n nodes has exactly n - 1 edges.
            if edges_used == n - 1:
                break

    # 6. Verify full connectivity (essential for general/possibly disconnected MST problems).
    return mst_cost if uf.components == 1 else -1
```

```csharp
// Problem: Apply Kruskal's algorithm using Union-Find to find the minimum cost to connect all points in a plane.
public int MinCostConnectPoints(int[][] points) {
    int n = points.Length;
    // Guard clause: 0 or 1 point requires 0 edges and 0 cost to connect.
    if (n <= 1) return 0;

    var edges = new List<(int weight, int u, int v)>();

    // 1. Generate all pairwise edges with their Manhattan distances (weights).
    for (int i = 0; i < n; i++) {
        for (int j = i + 1; j < n; j++) {
            int dist = Math.Abs(points[i][0] - points[j][0]) + Math.Abs(points[i][1] - points[j][1]);
            edges.Add((dist, i, j));
        }
    }

    // 2. Sort edges by weight ascending (greedy choice: cheapest valid edge first).
    edges.Sort((a, b) => a.weight.CompareTo(b.weight));
    ComponentUF uf = new ComponentUF(n);
    int mstCost = 0;
    int edgesUsed = 0;

    // 3. Process edges from smallest weight to largest.
    foreach (var edge in edges) {
        // 4. Only add the edge if u and v are in different components (no cycle).
        if (uf.Union(edge.u, edge.v)) {
            mstCost += edge.weight;
            edgesUsed++;
            // 5. Early termination: A spanning tree on n nodes has exactly n - 1 edges.
            if (edgesUsed == n - 1) break;
        }
    }

    // 6. Verify full connectivity (essential for general/possibly disconnected MST problems).
    return uf.Components == 1 ? mstCost : -1;
}
```

### Edge-Case Dry Run
* **`points = [[0, 0]]` (`n = 1`):** Hits the `n <= 1` guard immediately and returns `0`.
* **Disconnected general graph (`n = 4`, edges only connect `{0, 1}` and `{2, 3}`):** Loop finishes with `edges_used = 2` and `uf.components = 2`. The `uf.components == 1` check catches that not all nodes were connected and returns `-1` instead of a partial tree cost.

### ⚠️ Gotchas & Pitfalls
* **Sorting Overhead on Dense Graphs:** Sorting dominates runtime at `O(E log E)`. For very dense graphs (`E` close to `V^2`) where memory is tight, **Prim's algorithm** avoids materializing all `O(V^2)` edges at once.
* **Disconnected Graphs:** Never assume an input graph is connected unless guaranteed. Always verify `uf.components == 1` (or `edges_used == n - 1`) before returning the MST cost.
* **Integer Overflow:** In problems with large coordinates or weights up to `10^9`, use `long` in C# for `mstCost` so accumulated costs don't overflow `int.MaxValue`.

### Drill Problems
* [LeetCode 1584: Min Cost to Connect All Points] (Medium)
* [LeetCode 1135: Connecting Cities With Minimum Cost] (Medium)
