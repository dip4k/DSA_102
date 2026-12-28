# Phase 19: Union-Find / Disjoint Set

> **Focus:** Dynamic Grouping & Connectivity, Path Compression, Union by Rank/Size, Near-Constant Amortized Time (`O(alpha(N))`), Integer Account Indexing, and Valid Tree Rules.  
> **Source Curriculum:** [`Senior_dsa_question_list.md`](../Senior_dsa_question_list.md) — Phase 19 (Problems #102–#105)

## How to Spot Union-Find in Unseen Interview Problems

Before we dive into the four problems, let's build your pattern-recognition radar. In a 45-minute interview, you rarely hear the phrase "use Union-Find." Instead, you will hear clues like:
- **"Dynamic connectivity" or streaming edges:** Connections arrive one by one, and you need to merge groups or answer "are A and B connected?" on the fly without rebuilding a graph every time.
- **"Grouping" or "equivalence classes":** Items belong to the same group if they share a trait (like two accounts sharing an email, or two cities linked by a road), and membership is transitive (if A matches B and B matches C, then A, B, and C belong together).
- **"Cycle detection in an undirected graph":** You want to know the exact moment a new undirected edge connects two nodes that already have a path between them.

**When to choose Union-Find vs. DFS/BFS:**
- Reach for **Union-Find** when edges are given as a stream or flat edge list, when you only care about *which group* a node belongs to (not the shortest path or actual route), or when you need to detect cycles incrementally as edges arrive.
- Reach for **DFS/BFS** when you need the actual path, shortest distance (BFS), or topological order in a *directed* graph (Union-Find does not model directed reachability).

---

## 102. Number of Provinces (LeetCode #547)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | 🔥 High |
| **Pattern Tags** | `#union-find` `#disjoint-set` `#connected-components` `#equivalence-classes` |
| **LeetCode Link** | [Number of Provinces](https://leetcode.com/problems/number-of-provinces/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** There are n cities. Some of them are connected directly, while others are connected indirectly. Given an n x n matrix `isConnected` where `isConnected[i][j] = 1` if city i and city j are directly connected, return the total number of provinces (connected components).
- **Key Constraints:**
  - 1 <= n <= 200.
  - isConnected[i][i] == 1.
  - isConnected[i][j] == isConnected[j][i].
  - The graph is undirected and represented as an adjacency matrix.
- **Senior Edge Cases to Defend:**
  - Fully disconnected graph (identity matrix => n provinces).
  - Fully connected complete graph (K_n => 1 province).
  - Multi-city linear chain (0-1-2-...-n-1 => 1 province).

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Think of each city as starting in its own independent group. We scan the upper triangle of the `isConnected` matrix (`j > i`) so we only inspect each undirected road once, and whenever two cities are directly connected, we merge their groups. Every time we merge two previously separate groups, the total province count drops by 1.
- **Sample 1:**
  - **Input:** `isConnected = [[1,1,0],[1,1,0],[0,0,1]]`
  - **Output:** `2` (Province 1: `{0, 1}`, Province 2: `{2}`).

---

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine `n` independent city-states at the dawn of civilization. Each city-state hoists its own flag and starts as its own province, so `total provinces = n`. As diplomats read through bilateral treaties (`isConnected`), whenever a treaty connects City `i` and City `j`, we check whether they already swear fealty to the same high king (their group root). If they already belong to the same alliance, the treaty changes nothing. If they belong to different kingdoms, the smaller kingdom lowers its flag and joins the larger kingdom, reducing the number of independent provinces by 1.

#### 3.2 The Naive Bottleneck & Redundant Computation
A brute-force approach might repeatedly run a full BFS or DFS from every city to discover all reachable pairs, or check every pair of cities over and over to build a full reachability table (`O(N^3)` time). Even in an adjacency matrix, scanning all `N^2` cells without tracking merged groups leads to redundant work. With Disjoint Set Union, we only check each undirected pair once (the upper triangle where `j > i`) and merge groups in near-constant amortized time (`O(alpha(N))`).

#### 3.3 The Breakthrough Insight & Mathematical Invariant
- **Why Union-Find is Near `O(1)` (`O(alpha(N))`):** Two simple tricks keep the trees almost completely flat:
  1. **Path Compression** in `Find`: Whenever we walk up to find a node's root, we point every node along that path directly to the root so future lookups take a single hop.
  2. **Union by Rank** in `Union`: When merging two groups, we always attach the shallower tree under the deeper tree's root so chains never grow tall.
  Together, these give an amortized cost of `O(alpha(N))` per operation, where `alpha(N) <= 4` for any practical input size.
- **Component Decrement Rule:** We start with `Count = n`. Whenever `isConnected[i][j] == 1` and `Find(i) != Find(j)`, `Union(i, j)` merges two distinct groups into one and decrements `Count` by 1. If `Find(i) == Find(j)`, they are already in the same province, so `Count` stays the same.

#### 3.4 Union-Find Decision & Compression Flow

```mermaid
flowchart TD
    E["🔍 Check Pair (i, j): isConnected["i"][j] == 1?"] -->|"No"| S["⏭️ Skip Pair"]
    E -->|"Yes"| F["🌳 Find(i) & Find(j) with Path Compression"]
    F --> C{"🤔 Same Root? rootI == rootJ"}
    C -->|"Yes"| R["✅ Already Connected (No-Op)"]
    C -->|"No"| U["🔗 Attach Shallower Tree Under Deeper Root"]
    U --> D["📉 Decrement Province Count (-1)"]

    style E fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style F fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style C fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style R fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style U fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style D fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style S fill:#f5f5f5,stroke:#616161,color:#212121
```

#### 3.5 State Transition Triggers & Decision Gates
- Loop i from 0 to n - 1:
  - Loop j from i + 1 to n - 1:
    - **Matrix Gate:** If `isConnected[i][j] == 1`:
      - `rootI = Find(i)`
      - `rootJ = Find(j)`
      - **DSU Gate:** If `rootI != rootJ`:
        - Update parent pointer based on rank.
        - `Count--`.

#### 3.6 Concrete Step-by-Step State Trace

**Main Trace (`isConnected = [[1,1,0],[1,1,0],[0,0,1]]`, `n = 3`):**
Initial state: `parent = [0, 1, 2]`, `rank = [0, 0, 0]`, `Count = 3`. We only scan upper-triangle pairs `(i, j)` with `j > i`.

| Step | Pair `(i, j)` | `isConnected[i][j]` | `Find(i)` vs `Find(j)` | Action & `parent` / `rank` Update | `Count` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `(0, 1)` | `1` | `0 != 1` (different roots) | `rank[0] == rank[1]`, so set `parent[1] = 0`, `rank[0] = 1` | `2` |
| 2 | `(0, 2)` | `0` | — | No direct road; skip | `2` |
| 3 | `(1, 2)` | `0` | — | No direct road; skip | `2` |

Loops complete. Final `Count = 2`.

**Edge-Case Dry Run: Disconnected `n = 3` Identity Matrix (`[[1,0,0],[0,1,0],[0,0,1]]`):**
- Initial state: `parent = [0, 1, 2]`, `Count = 3`.
- Step 1: Pair `(0, 1)` has `isConnected[0][1] == 0` -> skip.
- Step 2: Pair `(0, 2)` has `isConnected[0][2] == 0` -> skip.
- Step 3: Pair `(1, 2)` has `isConnected[1][2] == 0` -> skip.
- Result: No unions occur, so `Count` stays `3`, correctly returning `3` isolated provinces.

#### 3.7 What to Say Out Loud (Interview Talk Track)
> "Since `isConnected` is an undirected adjacency matrix, I only need to check the upper triangle (`j > i`) to inspect each road once. I can start with `n` separate provinces in a Union-Find structure, and every time I find a `1` between two cities in different groups, I union them and decrement my province counter by 1. That takes `O(N^2 * alpha(N))` time—essentially `O(N^2)`—and `O(N)` auxiliary space. If the graph were static and we wanted the shortest possible code, a simple DFS over a `visited` array also runs in `O(N^2)` time and `O(N)` space, so I can walk through either—Union-Find shines if edges ever arrive dynamically."

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **When to choose Approach 1 (Disjoint Set Union):** Mandatory when edges arrive in an online/streaming fashion or dynamic connectivity queries are required. Provides reusable data structure architecture for senior interviews.
- **When to choose Approach 2 (DFS Matrix Traversal):** Simplest to write from scratch in time-pressured interviews when graph topology is static (O(N^2) time, O(N) visited space).

#### 4.2 Step-by-Step Natural Progression Flow
1. **Setup & Boundaries:** Instantiate `DisjointSet(n)`.
2. **Main Exploration Loop:** Iterate strictly over the upper triangle (0 <= i < n, i < j < n).
3. **Invariant Maintenance & Condition Gates:** If isConnected[i][j] == 1, call `Union(i, j)`.
4. **Resolution & Return:** Return `dsu.Count`.

#### 4.3 Alternative Approaches Analysis
- **DFS Component Flood-Fill:** An array `bool[] visited = new bool[n]`. For each unvisited i, increment province count and recursively mark all j where isConnected[i][j] == 1. Takes O(N^2) time and O(N) stack space.

#### 4.4 Complexity & Trade-Off Matrix

Let `N` be the number of cities (`isConnected.Length`).

| Metric | Approach 1: Disjoint Set Union (DSU) | Approach 2: DFS Matrix Traversal |
| :--- | :--- | :--- |
| **Time Complexity** | `O(N^2 * alpha(N))` (effectively `O(N^2)`) | `O(N^2)` |
| **Auxiliary Space** | `O(N)` (`parent` and `rank` arrays) | `O(N)` (`visited` array + recursion stack) |
| **Output Space** | `O(1)` (returns a single integer) | `O(1)` (returns a single integer) |
| **Dynamic Streaming** | High (handles new edges in `O(alpha(N))`) | Poor (requires re-running DFS) |
| **Pair Scanning** | `N * (N - 1) / 2` upper-triangle pairs | Up to `N^2` full row scans |

---

### 5. Production C# & Python Implementations

```csharp
// ============================================================================
// HEADER ANCHOR BLOCK: Number of Provinces (#102)
// Selection Heuristic: 
//   - Approach 1 (DSU): Standard pattern for dynamic equivalence partitioning.
//   - Approach 2 (DFS): Minimal code footprint for static adjacency matrix traversal.
// Invariant: Each successful union between distinct roots decrements the total province count by 1.
// ============================================================================
```

#### Approach 1: Disjoint Set Union (Optimal Dynamic Architecture)
```csharp
public class Solution
{
    public int FindCircleNum(int[][] isConnected)
    {
        int n = isConnected.Length;
        var dsu = new DisjointSet(n);

        // Scan strictly the upper triangle (j > i) to avoid redundant symmetric evaluations
        for (int i = 0; i < n; i++)
        {
            for (int j = i + 1; j < n; j++)
            {
                // Gate: Direct connection between city i and city j
                if (isConnected[i][j] == 1)
                {
                    dsu.Union(i, j);
                }
            }
        }

        return dsu.Count;
    }

    private sealed class DisjointSet
    {
        private readonly int[] _parent;
        private readonly int[] _rank;
        public int Count { get; private set; }

        public DisjointSet(int n)
        {
            Count = n;
            _parent = new int[n];
            _rank = new int[n];
            // Initialize each element as its own representative root
            for (int i = 0; i < n; i++) _parent[i] = i;
        }

        // Path Compression: Flattens the lookup path by pointing nodes directly to the root
        public int Find(int x)
        {
            if (_parent[x] != x)
            {
                _parent[x] = Find(_parent[x]);
            }
            return _parent[x];
        }

        // Union by Rank: Attaches the shallower tree beneath the deeper tree
        public bool Union(int x, int y)
        {
            int rootX = Find(x);
            int rootY = Find(y);

            // Cycle Guard: Already belong to the same component
            if (rootX == rootY) return false;

            if (_rank[rootX] < _rank[rootY])
            {
                _parent[rootX] = rootY;
            }
            else if (_rank[rootX] > _rank[rootY])
            {
                _parent[rootY] = rootX;
            }
            else
            {
                _parent[rootY] = rootX;
                _rank[rootX]++;
            }

            // Invariant: Unifying two distinct components reduces total province count
            Count--;
            return true;
        }
    }
}
```

#### Approach 2: Boolean DFS Matrix Traversal (O(N^2))
```csharp
public class SolutionDfs
{
    public int FindCircleNum(int[][] isConnected)
    {
        int n = isConnected.Length;
        bool[] visited = new bool[n];
        int provinceCount = 0;

        for (int i = 0; i < n; i++)
        {
            if (!visited[i])
            {
                provinceCount++;
                Dfs(i, isConnected, visited, n);
            }
        }

        return provinceCount;
    }

    private static void Dfs(int city, int[][] isConnected, bool[] visited, int n)
    {
        visited[city] = true;

        for (int neighbor = 0; neighbor < n; neighbor++)
        {
            if (isConnected[city][neighbor] == 1 && !visited[neighbor])
            {
                Dfs(neighbor, isConnected, visited, n);
            }
        }
    }
}
```

#### Python Implementation (DSU + DFS)
```python
from typing import List


class DisjointSet:
    def __init__(self, n: int) -> None:
        # Initially, every city is its own independent province
        self.parent = list(range(n))
        self.rank = [0] * n
        self.count = n

    def find(self, x: int) -> int:
        # Path compression: rewire nodes directly to the root on unwind
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])
        return self.parent[x]

    def union(self, x: int, y: int) -> bool:
        root_x = self.find(x)
        root_y = self.find(y)

        # Already in the same province; no merge needed
        if root_x == root_y:
            return False

        # Union by rank: attach the shallower tree under the deeper tree
        if self.rank[root_x] < self.rank[root_y]:
            self.parent[root_x] = root_y
        elif self.rank[root_x] > self.rank[root_y]:
            self.parent[root_y] = root_x
        else:
            self.parent[root_y] = root_x
            self.rank[root_x] += 1

        # Merging two distinct provinces reduces the total count by 1
        self.count -= 1
        return True


class Solution:
    def findCircleNum(self, isConnected: List[List[int]]) -> int:
        n = len(isConnected)
        dsu = DisjointSet(n)

        # Scan only pairs where j > i because the matrix is symmetric
        for i in range(n):
            for j in range(i + 1, n):
                if isConnected[i][j] == 1:
                    dsu.union(i, j)

        return dsu.count


class SolutionDfs:
    def findCircleNum(self, isConnected: List[List[int]]) -> int:
        n = len(isConnected)
        visited = [False] * n
        provinces = 0

        def dfs(city: int) -> None:
            visited[city] = True
            for neighbor in range(n):
                if isConnected[city][neighbor] == 1 and not visited[neighbor]:
                    dfs(neighbor)

        for i in range(n):
            if not visited[i]:
                provinces += 1
                dfs(i)

        return provinces
```

---

## 103. Redundant Connection (LeetCode #684)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#union-find` `#cycle-detection` `#disjoint-set` `#spanning-tree` |
| **LeetCode Link** | [Redundant Connection](https://leetcode.com/problems/redundant-connection/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given an undirected graph that started as a tree with n nodes labeled from 1 to n, with one additional edge added, return an edge that can be removed so that the resulting graph is a tree. If there are multiple answers, return the edge that occurs last in the input.
- **Key Constraints:**
  - n == edges.Length in [3, 1000].
  - edges[i] = [u_i, v_i] where 1 <= u_i < v_i <= n.
  - No repeated edges; the given graph is connected.
- **Senior Edge Cases to Defend:**
  - 1-indexed node identifiers: Arrays must be allocated with size n + 1.
  - Discarding the correct edge: If multiple cycle edges exist, the problem explicitly demands the edge that appears **last** in the input array. Processing edges chronologically with DSU naturally identifies the exact edge that closes the cycle.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** A valid tree with `n` nodes always has `n - 1` edges, so adding one extra edge creates a single loop. If we process the edges in order using Union-Find, the very first edge whose two endpoints already share the same group root is the one that closes the loop—and because we scan left to right, it is guaranteed to be the last edge in that cycle.
- **Sample 1:**
  - **Input:** `edges = [[1, 2], [1, 3], [2, 3]]`
  - **Output:** `[2, 3]`

---

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine assembling a suspension bridge using modular steel trusses. You bolt trusses into place one after another to form a single rigid tree structure. Each truss connects two joints. If you try to install a truss between Joint `u` and Joint `v`, and you see that Joint `u` and Joint `v` are already linked through previously bolted trusses, this new truss creates a redundant closed loop (a cycle). Because you install trusses in the exact order they are given, the first truss that bridges two already-connected points is the redundant one.

#### 3.2 The Naive Bottleneck & Redundant Computation
A brute-force approach would remove each edge from last to first and run a full BFS or DFS across the remaining edges to check if the graph stays connected. That takes `O(N^2)` time. Union-Find solves this in a single pass of near-constant amortized operations (`O(N * alpha(N))`).

#### 3.3 The Breakthrough Insight & Mathematical Invariant
- **Why Only One Loop Exists:** A tree of `N` nodes has `N - 1` edges, so adding 1 extra edge connects two nodes that already have a path between them and creates exactly one loop.
- **Chronological Detection Rule:** Every edge before the cycle-closing edge connects two separate components. The moment we see an edge `[u, v]` where `Find(u) == Find(v)`, both endpoints are already in the same component, so `[u, v]` closes the loop and must be the answer.

#### 3.4 Cycle Detection Decision Flow

```mermaid
flowchart LR
    E["📦 Next Edge [u, v]"] --> F["🔍 rootU = Find(u), rootV = Find(v)"]
    F --> G{"🤔 rootU == rootV?"}
    G -->|"No"| U["🔗 Union(rootU, rootV) — Safe Tree Edge"]
    G -->|"Yes"| C["🛑 Cycle Closed! Return [u, v]"]

    style E fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style F fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style G fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style U fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style C fill:#ffebee,stroke:#c62828,color:#b71c1c
```

#### 3.5 State Transition Triggers & Decision Gates
- For each `edge` in `edges`:
  - `rootU = Find(edge[0])`
  - `rootV = Find(edge[1])`
  - **Cycle Gate:** If `rootU == rootV`, return `edge`.
  - **Union Gate:** If `rootU != rootV`, perform union by rank and proceed.

#### 3.6 Concrete Step-by-Step State Trace

**Main Trace (`edges = [[1, 2], [2, 3], [3, 4], [1, 4], [1, 5]]`):**
Initial state (1-indexed, size `n + 1 = 6`): `parent = [0, 1, 2, 3, 4, 5]`, `rank = [0, 0, 0, 0, 0, 0]`.

| Step | Edge `[u, v]` | `Find(u)` vs `Find(v)` | Action |
| :--- | :--- | :--- | :--- |
| 1 | `[1, 2]` | `1 != 2` | `Union(1, 2)` -> `parent[2] = 1, rank[1] = 1` |
| 2 | `[2, 3]` | `1 != 3` | `Union(2, 3)` -> `parent[3] = 1` |
| 3 | `[3, 4]` | `1 != 4` | `Union(3, 4)` -> `parent[4] = 1` |
| 4 | `[1, 4]` | `1 == 1` | **Cycle detected!** Return `[1, 4]` immediately (`[1, 5]` is not needed) |

**Edge-Case Dry Run: 1-Indexed Bounds & Last Cycle Edge Wins (`edges = [[1, 2], [1, 3], [2, 3]]`):**
- Notice the node labels are `1..3` (1-indexed), so allocating `parent` and `rank` with size `n + 1 = 4` prevents `IndexOutOfRangeException` on node `3`.
- Step 1: `[1, 2]` -> `Find(1) = 1 != Find(2) = 2` -> `Union(1, 2)`.
- Step 2: `[1, 3]` -> `Find(1) = 1 != Find(3) = 3` -> `Union(1, 3)`.
- Step 3: `[2, 3]` -> `Find(2) = 1 == Find(3) = 1` -> Cycle closed!
- Even though removing `[1, 2]`, `[1, 3]`, or `[2, 3]` would all leave a valid tree, processing edges in order guarantees we return `[2, 3]`, which is the one that occurs last in the input.

#### 3.7 What to Say Out Loud (Interview Talk Track)
> "Because the graph started as a tree of `n` nodes and got one extra edge, there is guaranteed to be one cycle, and any edge in that cycle could be removed—except the prompt asks for the one that appears *last* in `edges`. If I process the edges from left to right with Union-Find, the first edge whose endpoints already share the same root is the exact edge that completes the cycle, which means it's also the last cycle edge in the input. Note that nodes are 1-indexed (`1..n`), so I'll size my `parent` and `rank` arrays to `n + 1`. That gives `O(N * alpha(N))` time—effectively `O(N)`—and `O(N)` auxiliary space."

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **When to choose Approach 1 (DSU):** Universally optimal. Processes edges in one pass, uses O(N) space, requires zero graph reconstruction, and directly halts on the closing edge.

#### 4.2 Step-by-Step Natural Progression Flow
1. **Setup & Boundaries:** Allocate 1-indexed `parent` and `rank` arrays of size n + 1.
2. **Main Exploration Loop:** Iterate sequentially through `edges`.
3. **Invariant Maintenance & Condition Gates:** Compare `Find(u)` and `Find(v)`. Return if equal; union if distinct.
4. **Resolution & Return:** Guaranteed to return within n iterations.

#### 4.3 Alternative Approaches Analysis
- **Incremental DFS Cycle Search:** Maintain an adjacency list. Before adding edge (u, v), run DFS from u searching for v. If v is reachable, (u, v) creates a cycle. Time: O(N^2).

#### 4.4 Complexity & Trade-Off Matrix

Let `N` be the number of edges (which equals the number of nodes in this problem).

| Metric | Approach 1: Disjoint Set Union (DSU) | Approach 2: Incremental DFS Cycle Search |
| :--- | :--- | :--- |
| **Time Complexity** | `O(N * alpha(N))` (effectively `O(N)`) | `O(N^2)` |
| **Auxiliary Space** | `O(N)` (`parent` and `rank` arrays of size `N + 1`) | `O(N)` (adjacency list + `visited` set) |
| **Output Space** | `O(1)` (returns a 2-element array `int[2]`) | `O(1)` (returns a 2-element array `int[2]`) |

---

### 5. Production C# & Python Implementations

```csharp
// ============================================================================
// HEADER ANCHOR BLOCK: Redundant Connection (#103)
// Selection Heuristic: 
//   - Approach 1 (DSU): Optimal single-pass cycle detection via path compression and rank.
// Invariant: The first edge whose endpoints share an identical DSU root is the redundant edge.
// ============================================================================
```

#### Approach 1: Disjoint Set Union (Path Compression + Union by Rank)
```csharp
public class Solution
{
    public int[] FindRedundantConnection(int[][] edges)
    {
        int n = edges.Length;
        // 1-indexed data structures to match vertex numbering 1 .. n
        int[] parent = new int[n + 1];
        int[] rank = new int[n + 1];
        for (int i = 1; i <= n; i++) parent[i] = i;

        // Find with recursive path compression: Directly re-parents visited nodes to root
        int Find(int x)
        {
            if (parent[x] != x)
            {
                parent[x] = Find(parent[x]);
            }
            return parent[x];
        }

        foreach (var edge in edges)
        {
            int rootU = Find(edge[0]);
            int rootV = Find(edge[1]);

            // Invariant Gate: Both vertices already share the same representative root.
            // Adding this edge closes the unique fundamental cycle!
            if (rootU == rootV)
            {
                return edge;
            }

            // Union by Rank: Attach smaller tree under root of larger tree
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

#### Python Implementation (DSU Cycle Detection)
```python
from typing import List


class Solution:
    def findRedundantConnection(self, edges: List[List[int]]) -> List[int]:
        n = len(edges)
        # Allocate n + 1 slots because node labels are 1-indexed (1 .. n)
        parent = list(range(n + 1))
        rank = [0] * (n + 1)

        def find(x: int) -> int:
            if parent[x] != x:
                parent[x] = find(parent[x])
            return parent[x]

        for u, v in edges:
            root_u = find(u)
            root_v = find(v)

            # Both endpoints are already connected; this edge closes the cycle
            if root_u == root_v:
                return [u, v]

            # Union by rank to keep trees shallow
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

## 104. Accounts Merge (LeetCode #721)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | 💡 Advanced |
| **Pattern Tags** | `#union-find` `#email-graph` `#connected-components` `#string-grouping` |
| **LeetCode Link** | [Accounts Merge](https://leetcode.com/problems/accounts-merge/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given a list of `accounts` where each entry is `accounts[i] = [name, email1, email2, ...]`, merge accounts belonging to the same person. Two accounts definitely belong to the same person if they share at least one common email address. Return the merged accounts with sorted emails and the person's name as the first element.
- **Key Constraints:**
  - 1 <= accounts.Length <= 1000.
  - 2 <= accounts[i].Length <= 10.
  - Total emails across all accounts <= 10^4.
  - Emails consist of lowercase English letters and periods.
- **Senior Edge Cases to Defend:**
  - Name Collision with Distinct People: Two different people may share the exact same name (e.g., "John"), but have completely disjoint email sets. They must NOT be merged!
  - Transitive Email Chaining: Account 0 shares an email with Account 1, and Account 1 shares a different email with Account 2. All three accounts must be merged into one.
  - Duplicate emails within the same account: Must be deduplicated.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Instead of unioning thousands of email strings directly, we treat each account index (`0 .. n - 1`) as a node in our Union-Find structure. As we scan each email, we record the first account index that owns it; if we see that email again in another account, we union the two account indices, then gather, deduplicate, and sort all emails per root account.
- **Sample 1:**
  - **Input:** `accounts = [["John","johnsmith@mail.com","john_newyork@mail.com"],["John","johnsmith@mail.com","john00@mail.com"],["Mary","mary@mail.com"],["John","johnnybravo@mail.com"]]`
  - **Output:** `[["John","john00@mail.com","john_newyork@mail.com","johnsmith@mail.com"],["Mary","mary@mail.com"],["John","johnnybravo@mail.com"]]`

---

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine an identity verification system at a global bank. Customers open multiple bank accounts over decades under the name "John". Each account lists several verified email addresses. To unify customer profiles, we treat each bank account index (0 ... n-1) as an identity dossier. As we review dossiers, we register each email into a master phonebook (`emailToAccountIndex`). If an email on Dossier i was previously seen on Dossier j, we know Dossier i and Dossier j belong to the exact same human being. We clip Dossier i and Dossier j together into the same folder (DSU union). Once all dossiers are reviewed, we gather all emails belonging to each unified folder, sort them lexicographically, and affix the account holder's name.

#### 3.2 The Naive Bottleneck & Redundant Computation
A naive implementation treats each unique email string as a DSU node, maintaining `Dictionary<string, string> parent`. With 10,000 emails, hashing strings repeatedly during path compression and union operations creates massive CPU overhead and high GC pressure. Pairwise account comparisons (O(N^2 * K)) perform redundant string equality tests across unrelated users.

#### 3.3 The Breakthrough Insight & Mathematical Invariant
- **Integer-Indexed DSU Architecture:** The number of accounts N <= 1000 is small. Operating a Disjoint Set Union directly over **account indices 0 ... N - 1** eliminates string hashing inside the DSU entirely!
- **Email-to-First-Account Mapping Invariant:** Maintain a single lookup map `Dictionary<string, int> emailToAccount`. For each email in account i:
  - If the email is already in the map with account index j, execute `dsu.Union(i, j)`.
  - Otherwise, record `emailToAccount[email] = i`.
- **Component Root Grouping:** After unioning, every email in account i belongs to the component identified by `dsu.Find(i)`. We group emails into `Dictionary<int, HashSet<string>>` keyed by the component root index.

#### 3.4 Three-Stage Account Merging Pipeline

```mermaid
flowchart TD
    S1["1️⃣ Scan Accounts & Emails"] --> G{"🤔 Email Seen Before?"}
    G -->|"No"| M["📝 Record emailToAccount["email"] = i"]
    G -->|"Yes"| U["🔗 DSU.Union(i, prevAccount)"]
    M --> S2["2️⃣ Group Emails by dsu.Find(i)"]
    U --> S2
    S2 --> S3["3️⃣ Sort Emails & Prepend Name"]

    style S1 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style G fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style M fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style U fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style S2 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style S3 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

#### 3.5 State Transition Triggers & Decision Gates
- **Phase 1 (Union Accounts):** For account i in [0, N-1], for email e in `accounts[i]`:
  - Gate: If `emailToAccount.TryGetValue(e, out int prevAcc)`:
    - Action: `dsu.Union(i, prevAcc)`.
  - Else:
    - Action: `emailToAccount[e] = i`.
- **Phase 2 (Group Emails):** For account i in [0, N-1]:
  - `root = dsu.Find(i)`.
  - Add all emails of account i to `rootToEmails[root]`.
- **Phase 3 (Format):** For each `(root, emailSet)` in `rootToEmails`:
  - Sort `emailSet` lexicographically.
  - Prepend `accounts[root][0]` (account holder's name).

#### 3.6 Concrete Step-by-Step State Trace

**Main Trace (`[["John", "a@mail", "b@mail"], ["John", "c@mail", "d@mail"], ["John", "a@mail", "c@mail"]]`):**

| Step | Account | Email Scanned | `emailToFirstAccount` Lookup | DSU Action |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Acc `0` | `"a@mail"`, `"b@mail"` | Neither seen before | Record `"a@mail" -> 0`, `"b@mail" -> 0` |
| 2 | Acc `1` | `"c@mail"`, `"d@mail"` | Neither seen before | Record `"c@mail" -> 1`, `"d@mail" -> 1` |
| 3 | Acc `2` | `"a@mail"` | Already mapped to `0` | `Union(2, 0)` (merges `{0}` and `{2}`) |
| 4 | Acc `2` | `"c@mail"` | Already mapped to `1` | `Union(2, 1)` (merges `{0, 2}` and `{1}`) |

Next, we group every account's emails under `dsu.Find(i)`. Since accounts `0`, `1`, and `2` all share the same root, their emails collect into one set `{"a@mail", "b@mail", "c@mail", "d@mail"}`, which we sort and prepend with `"John"`.

**Edge-Case Dry Run: Two Different People Both Named `"John"` with Disjoint Emails:**
- Input: `[["John", "john1@mail.com"], ["John", "john2@mail.com"]]`
- Step 1 (Acc `0`): `"john1@mail.com"` is unseen -> `emailToFirstAccount["john1@mail.com"] = 0`.
- Step 2 (Acc `1`): `"john2@mail.com"` is unseen -> `emailToFirstAccount["john2@mail.com"] = 1`.
- Notice we *never* key `emailToFirstAccount` or `dsu` by the person's name! Because the two accounts share zero emails, `Union` is never called, `Find(0) = 0` and `Find(1) = 1` stay separate, and the output correctly keeps them as two distinct `"John"` entries.

#### 3.7 What to Say Out Loud (Interview Talk Track)
> "Two people can share the exact same name like `'John'`, so I can't group by name—only shared emails prove two accounts belong to the same person. Instead of running Union-Find over every email string, which adds string-hashing overhead, I'll run Union-Find over the integer account indices `0 .. N - 1`. I'll keep a dictionary mapping each email to the first account index that owns it. Whenever an email shows up again, I union the current account index with that stored index. Afterward, I group all emails by each account's `Find(i)` root into a set to deduplicate them, sort each set lexicographically, and prepend the account holder's name."

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **When to choose Approach 1 (Integer DSU over Account Indices):** The gold standard for enterprise production. Restricts DSU memory to a flat array of size N <= 1000, avoiding thousands of string allocations.
- **When to choose Approach 2 (Email Graph DFS):** Build an explicit adjacency list where vertices are email strings. Explore components using DFS. Conceptually standard, but creates heavy graph node allocation.

#### 4.2 Step-by-Step Natural Progression Flow
1. **Setup & Boundaries:** Initialize `DisjointSet(n)` and `emailToAccount = new Dictionary<string, int>()`.
2. **Main Exploration Loop:** Iterate over accounts and emails to perform unions.
3. **Invariant Maintenance & Condition Gates:** Group emails by `dsu.Find(i)` into `HashSet<string>` buckets.
4. **Resolution & Return:** Sort each email set with `StringComparer.Ordinal` and build final list with name prepended.

#### 4.3 Alternative Approaches Analysis
- **Direct String DSU:** `Dictionary<string, string> parent`. While it avoids account index tracking, it creates a large dictionary footprint and frequent string equality checks on every `Find` call.

#### 4.4 Complexity & Trade-Off Matrix

Let `N` be the number of accounts and `K` be the maximum number of emails in a single account (so total emails `M <= N * K`).

| Metric | Approach 1: Integer DSU over Accounts | Approach 2: Email Graph DFS | Approach 3: String-Based DSU |
| :--- | :--- | :--- | :--- |
| **Time Complexity** | `O(N * K * alpha(N) + M log M)` -> `O(N * K log(N * K))` | `O(N * K log(N * K))` | `O(N * K log(N * K))` |
| **Auxiliary Space** | `O(N)` for DSU (`parent` + `rank`) + `O(N * K)` for email maps | `O(N * K)` (adjacency list + `visited` set) | `O(N * K)` (string `parent` map) |
| **Output Space** | `O(N * K)` (returned merged account lists) | `O(N * K)` (returned merged account lists) | `O(N * K)` (returned merged account lists) |
| **String Allocations** | Zero inside DSU (only integer indices) | High (adjacency lists per email) | High (string keys in DSU) |

---

### 5. Production C# & Python Implementations

```csharp
// ============================================================================
// HEADER ANCHOR BLOCK: Accounts Merge (#104)
// Selection Heuristic: 
//   - Approach 1 (Integer DSU): High-performance enterprise pattern; DSU operates on account indices.
//   - Approach 2 (Email Graph DFS): Traditional graph traversal over email adjacency lists.
// Invariant: Mapping email -> firstAccountIndex allows O(1) integer unions, bypassing string mutations.
// ============================================================================
```

#### Approach 1: Integer DSU over Account Indices (Optimal Architecture)
```csharp
public class Solution
{
    public IList<IList<string>> AccountsMerge(IList<IList<string>> accounts)
    {
        int n = accounts.Count;
        var dsu = new DisjointSet(n);
        // Map email string to the earliest account index that registered it
        var emailToFirstAccount = new Dictionary<string, int>();

        // Stage 1: Union account indices that share at least one email address
        for (int i = 0; i < n; i++)
        {
            var acc = accounts[i];
            // Skip index 0 which holds the user's name
            for (int j = 1; j < acc.Count; j++)
            {
                string email = acc[j];
                // Decision Gate: If email was already seen, union current account with previous account
                if (emailToFirstAccount.TryGetValue(email, out int prevAccIndex))
                {
                    dsu.Union(i, prevAccIndex);
                }
                else
                {
                    emailToFirstAccount[email] = i;
                }
            }
        }

        // Stage 2: Aggregate all emails into buckets keyed by the component root account index
        var rootToEmails = new Dictionary<int, HashSet<string>>();
        for (int i = 0; i < n; i++)
        {
            int root = dsu.Find(i);
            if (!rootToEmails.TryGetValue(root, out var emailSet))
            {
                emailSet = new HashSet<string>();
                rootToEmails[root] = emailSet;
            }

            var acc = accounts[i];
            for (int j = 1; j < acc.Count; j++)
            {
                emailSet.Add(acc[j]);
            }
        }

        // Stage 3: Format output with account name followed by lexicographically sorted emails
        var result = new List<IList<string>>(rootToEmails.Count);
        foreach (var kvp in rootToEmails)
        {
            int rootIndex = kvp.Key;
            var sortedEmails = kvp.Value.ToList();
            // Invariant: Problem requires emails sorted in ASCII / ordinal order
            sortedEmails.Sort(StringComparer.Ordinal);

            var mergedAccount = new List<string>(sortedEmails.Count + 1)
            {
                accounts[rootIndex][0] // Account holder name from canonical root account
            };
            mergedAccount.AddRange(sortedEmails);
            result.Add(mergedAccount);
        }

        return result;
    }

    private sealed class DisjointSet
    {
        private readonly int[] _parent;
        private readonly int[] _rank;

        public DisjointSet(int n)
        {
            _parent = new int[n];
            _rank = new int[n];
            for (int i = 0; i < n; i++) _parent[i] = i;
        }

        public int Find(int x)
        {
            if (_parent[x] != x)
            {
                _parent[x] = Find(_parent[x]); // Path compression
            }
            return _parent[x];
        }

        public void Union(int x, int y)
        {
            int rootX = Find(x);
            int rootY = Find(y);
            if (rootX == rootY) return;

            // Union by rank keeps trees shallow alongside path compression
            if (_rank[rootX] < _rank[rootY])
            {
                _parent[rootX] = rootY;
            }
            else if (_rank[rootX] > _rank[rootY])
            {
                _parent[rootY] = rootX;
            }
            else
            {
                _parent[rootY] = rootX;
                _rank[rootX]++;
            }
        }
    }
}
```

#### Approach 2: Email Graph DFS Component Walk
```csharp
public class SolutionDfs
{
    public IList<IList<string>> AccountsMerge(IList<IList<string>> accounts)
    {
        var adj = new Dictionary<string, List<string>>();
        var emailToName = new Dictionary<string, string>();

        // Build undirected graph of emails
        foreach (var acc in accounts)
        {
            string name = acc[0];
            string firstEmail = acc[1];

            for (int i = 1; i < acc.Count; i++)
            {
                string email = acc[i];
                emailToName[email] = name;

                if (!adj.ContainsKey(email)) adj[email] = new List<string>();
                if (!adj.ContainsKey(firstEmail)) adj[firstEmail] = new List<string>();

                adj[firstEmail].Add(email);
                adj[email].Add(firstEmail);
            }
        }

        var visited = new HashSet<string>();
        var result = new List<IList<string>>();

        foreach (string email in adj.Keys)
        {
            if (!visited.Contains(email))
            {
                var componentEmails = new List<string>();
                Dfs(email, adj, visited, componentEmails);
                componentEmails.Sort(StringComparer.Ordinal);

                var merged = new List<string>(componentEmails.Count + 1)
                {
                    emailToName[email]
                };
                merged.AddRange(componentEmails);
                result.Add(merged);
            }
        }

        return result;
    }

    private static void Dfs(string email, Dictionary<string, List<string>> adj, HashSet<string> visited, List<string> component)
    {
        visited.Add(email);
        component.Add(email);

        foreach (string neighbor in adj[email])
        {
            if (!visited.Contains(neighbor))
            {
                Dfs(neighbor, adj, visited, component);
            }
        }
    }
}
```

#### Python Implementation (Integer-Indexed DSU)
```python
from collections import defaultdict
from typing import Dict, List, Set


class Solution:
    def accountsMerge(self, accounts: List[List[str]]) -> List[List[str]]:
        n = len(accounts)
        parent = list(range(n))
        rank = [0] * n

        def find(x: int) -> int:
            if parent[x] != x:
                parent[x] = find(parent[x])
            return parent[x]

        def union(x: int, y: int) -> None:
            root_x = find(x)
            root_y = find(y)
            if root_x == root_y:
                return

            # Union by rank keeps trees shallow alongside path compression
            if rank[root_x] < rank[root_y]:
                parent[root_x] = root_y
            elif rank[root_x] > rank[root_y]:
                parent[root_y] = root_x
            else:
                parent[root_y] = root_x
                rank[root_x] += 1

        # Stage 1: Map each email to the first account index that owns it,
        # and union any subsequent account sharing that email.
        email_to_account: Dict[str, int] = {}
        for i, acc in enumerate(accounts):
            for email in acc[1:]:
                if email in email_to_account:
                    union(i, email_to_account[email])
                else:
                    email_to_account[email] = i

        # Stage 2: Group all unique emails by their canonical root account index
        root_to_emails: Dict[int, Set[str]] = defaultdict(set)
        for i, acc in enumerate(accounts):
            root = find(i)
            root_to_emails[root].update(acc[1:])

        # Stage 3: Sort emails lexicographically and prepend the account holder's name
        result: List[List[str]] = []
        for root_idx, emails in root_to_emails.items():
            name = accounts[root_idx][0]
            result.append([name] + sorted(emails))

        return result
```

---

## 105. Graph Valid Tree (LeetCode #261)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#union-find` `#tree-definition` `#cycle-detection` `#connected-components` |
| **LeetCode Link** | [Graph Valid Tree](https://leetcode.com/problems/graph-valid-tree/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** You have a graph of n nodes labeled from 0 to n - 1. You are given an integer n and a list of `edges` where edges[i] = [a_i, b_i]. Check whether these edges make up a valid tree.
- **Key Constraints:**
  - 1 <= n <= 2000.
  - 0 <= edges.Length <= 5000.
  - All edges are undirected and unique (a_i != b_i).
- **Senior Edge Cases to Defend:**
  - Fast Pruning Guard: If edges.Length != n - 1, it is mathematically impossible to be a tree => return `false` in O(1) immediately!
  - Disconnected Components with Cycle: n = 5, edges = [[0, 1], [1, 2], [2, 0], [3, 4]]. Has 4 edges (n - 1), but forms a cycle and 2 components. Must reject.
  - Degenerate single-node tree: n = 1, edges = [] => 0 == 1 - 1 => true.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** A graph of `n` nodes is a valid tree if and only if two simple rules hold: it has *no cycles* and *all nodes are connected* into one piece. Even better, if we first check that `edges.Length == n - 1`, then proving there are no cycles with Union-Find automatically proves the whole graph is connected in a single tree.
- **Sample 1:**
  - **Input:** `n = 5, edges = [[0, 1], [0, 2], [0, 3], [1, 4]]` => `true`
- **Sample 2:**
  - **Input:** `n = 5, edges = [[0, 1], [1, 2], [2, 3], [1, 3], [1, 4]]` => `false` (Cycle between 1, 2, 3).

---

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine designing a structural truss for a roof. An architect knows that a minimally rigid, non-redundant structure over `n` anchor joints requires *exactly* `n - 1` struts. If you have fewer than `n - 1` struts, parts of the roof will float freely without support (a disconnected graph). If you have more than `n - 1` struts, some struts form closed structural triangles or rings (cycles). By first counting the struts (`edges.Length == n - 1`), you immediately filter out non-trees. Then, as you assemble the struts using Union-Find, if any strut tries to connect two joints that are already in the same rigid assembly, a cycle exists and the roof is disqualified.

#### 3.2 The Naive Bottleneck & Redundant Computation
A naive approach might run a full cycle-detection DFS followed by a second full BFS to count reachable nodes and verify connectivity, ignoring the edge-count rule. Evaluating connectivity when `edges.Length != n - 1` is completely wasted work—checking `edges.Length == n - 1` takes `O(1)` time and eliminates over 90% of invalid graph instances instantly.

#### 3.3 The Breakthrough Insight & Mathematical Invariant
- **Why Two Checks Are Enough:** For any undirected graph with `n` nodes, a valid tree always satisfies three properties: it has `n - 1` edges, it is fully connected, and it has zero cycles. The neat trick is that **any two of these three properties automatically guarantee the third**.
- **Our Two-Gate Shortcut:**
  - **Gate 1:** Check `edges.Length == n - 1`. If not, return `false` immediately in `O(1)` time.
  - **Gate 2:** Now that we know there are `n - 1` edges, we only need to check for cycles using Union-Find! Starting from `n` separate nodes, every edge that doesn't create a cycle merges two components and reduces the component count by 1. After `n - 1` cycle-free merges, `n - (n - 1) = 1` single connected tree remains.

#### 3.4 Tree Validation Decision Pipeline

```mermaid
flowchart TD
    G1{"📏 Edge Count == n - 1?"} -->|"No"| F1["❌ Return false (O(1) Reject)"]
    G1 -->|"Yes"| L["🔁 Process Each Edge [u, v]"]
    L --> G2{"🤔 Find(u) == Find(v)?"}
    G2 -->|"Yes"| F2["🛑 Cycle Found -&gt; Return false"]
    G2 -->|"No"| U["🔗 Union(u, v) & Continue"]
    U --> T["✅ All Edges Acyclic -&gt; Valid Tree!"]

    style G1 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style F1 fill:#ffebee,stroke:#c62828,color:#b71c1c
    style L fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style G2 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style F2 fill:#ffebee,stroke:#c62828,color:#b71c1c
    style U fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style T fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

#### 3.5 State Transition Triggers & Decision Gates
- **Initial Guard:** If `edges.Length != n - 1`, return `false`.
- **DSU Edge Processing:** For each `[u, v]` in `edges`:
  - `rootU = Find(u)`
  - `rootV = Find(v)`
  - **Decision Gate:** If `rootU == rootV`, return `false`.
  - Otherwise: `parent[rootU] = rootV`.
- If all edges are processed without a cycle, return `true`.

#### 3.6 Concrete Step-by-Step State Trace

**Main Trace (`n = 5`, `edges = [[0, 1], [0, 2], [0, 3], [1, 4]]`):**
- Edge count check: `edges.Length == 4 == 5 - 1` -> Pass!
- Initial state: `parent = [0, 1, 2, 3, 4]`, `rank = [0, 0, 0, 0, 0]`.

| Step | Edge `[u, v]` | `Find(u)` vs `Find(v)` | Action |
| :--- | :--- | :--- | :--- |
| 1 | `[0, 1]` | `0 != 1` | `Union(0, 1)` -> `parent[1] = 0, rank[0] = 1` |
| 2 | `[0, 2]` | `0 != 2` | `Union(0, 2)` -> `parent[2] = 0` |
| 3 | `[0, 3]` | `0 != 3` | `Union(0, 3)` -> `parent[3] = 0` |
| 4 | `[1, 4]` | `0 != 4` | `Union(1, 4)` -> `parent[4] = 0` |

All 4 edges are processed with zero cycles, so we return `true`.

**Edge-Case Dry Runs:**
1. **Single-node degenerate tree (`n = 1, edges = []`):**
   - Edge count check: `edges.Length == 0 == 1 - 1` -> Pass!
   - The `edges` loop runs 0 times, finds no cycles, and returns `true` (a single isolated node with no edges is a valid tree).
2. **Disconnected graph with `n - 1` edges containing a cycle (`n = 5, edges = [[0, 1], [1, 2], [2, 0], [3, 4]]`):**
   - Edge count check: `edges.Length == 4 == 5 - 1` -> Pass! (This is why Gate 1 alone isn't enough.)
   - Step 1: `[0, 1]` -> `Find(0) = 0 != Find(1) = 1` -> `Union(0, 1)`.
   - Step 2: `[1, 2]` -> `Find(1) = 0 != Find(2) = 2` -> `Union(1, 2)`.
   - Step 3: `[2, 0]` -> `Find(2) = 0 == Find(0) = 0` -> **Cycle detected!** Immediately return `false` before even reaching `[3, 4]`.

#### 3.7 What to Say Out Loud (Interview Talk Track)
> "For a graph of `n` nodes to be a valid tree, it must be fully connected and have no cycles—which also means it must have *exact* edge count `n - 1`. So first, I'll add an `O(1)` guard: if `edges.Length != n - 1`, I return `false` immediately. Once we know there are `n - 1` edges, if I stream them into Union-Find and never see an edge whose endpoints already share the same root, then all `n - 1` unions succeeded—which mathematically guarantees all `n` nodes are connected into a single acyclic tree. That runs in `O(N * alpha(N))` time—effectively `O(N)`—with `O(N)` auxiliary space and zero adjacency list allocations."

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **When to choose Approach 1 (DSU + Early Edge Count Guard):** The undisputed optimal solution. O(1) early exit on edge count, near-linear O(N * alpha(N)) cycle detection, and minimal lines of code.
- **When to choose Approach 2 (Adjacency List BFS/DFS):** When graph structures are already materialized as adjacency lists. Checks visited count to ensure all n nodes were reached from node 0.

#### 4.2 Step-by-Step Natural Progression Flow
1. **Setup & Boundaries:** Guard `edges.Length != n - 1`. Allocate `parent` array.
2. **Main Exploration Loop:** Iterate through edges.
3. **Invariant Maintenance & Condition Gates:** Return `false` if `Find(u) == Find(v)`.
4. **Resolution & Return:** Return `true` after all edges pass.

#### 4.3 Alternative Approaches Analysis
- **DFS Visited Set:** Build adjacency list. Start DFS from 0, tracking `visited`. If DFS encounters an already-visited neighbor that is not the parent, a cycle exists. At end, verify `visited.Count == n`. Complexity: O(V + E) time and space.

#### 4.4 Complexity & Trade-Off Matrix

Let `N` be the number of nodes (`n`). Because of the `edges.Length == n - 1` guard, we process at most `N - 1` edges.

| Metric | Approach 1: DSU + Edge Count Check | Approach 2: BFS Visited + Edge Count Check |
| :--- | :--- | :--- |
| **Time Complexity** | `O(N * alpha(N))` (effectively `O(N)`) | `O(N)` |
| **Auxiliary Space** | `O(N)` (`parent` and `rank` arrays) | `O(N)` (adjacency list + `visited` set + queue) |
| **Output Space** | `O(1)` (returns a single `bool`) | `O(1)` (returns a single `bool`) |
| **Early Rejection** | `O(1)` when `edges.Length != n - 1` | `O(1)` when `edges.Length != n - 1` |
| **Graph Construction** | Zero (streams edges directly) | Required (allocates adjacency lists) |

---

### 5. Production C# & Python Implementations

```csharp
// ============================================================================
// HEADER ANCHOR BLOCK: Graph Valid Tree (#105)
// Selection Heuristic: 
//   - Approach 1 (DSU + Guard): The definitive optimal standard; O(1) early rejection + O(N * alpha(N)) cycle check.
// Invariant: If |E| == n - 1 and all edges are acyclic, the graph is mathematically guaranteed to be a single tree.
// ============================================================================
```

#### Approach 1: DSU with Early Edge Count Guard (Optimal Standard)
```csharp
public class Solution
{
    public bool ValidTree(int n, int[][] edges)
    {
        // Invariant Guard 1: A valid tree of n nodes MUST have exactly n - 1 edges.
        // If edges.Length != n - 1, it either has cycles or is disconnected.
        if (edges.Length != n - 1)
        {
            return false;
        }

        int[] parent = new int[n];
        int[] rank = new int[n];
        for (int i = 0; i < n; i++) parent[i] = i;

        int Find(int x)
        {
            if (parent[x] != x)
            {
                parent[x] = Find(parent[x]); // Path compression
            }
            return parent[x];
        }

        // Invariant Guard 2: Given |E| == n - 1, the absence of cycles strictly guarantees a single connected tree
        foreach (var edge in edges)
        {
            int rootU = Find(edge[0]);
            int rootV = Find(edge[1]);

            // Cycle Decision Gate: If endpoints already share a root, adding this edge creates a cycle
            if (rootU == rootV)
            {
                return false;
            }

            // Union by rank keeps trees shallow alongside path compression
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

        return true;
    }
}
```

#### Approach 2: BFS Connectivity & Cycle Traversal
```csharp
public class SolutionBfs
{
    public bool ValidTree(int n, int[][] edges)
    {
        // Invariant Guard: Fast check on edge count
        if (edges.Length != n - 1) return false;

        var adj = new List<int>[n];
        for (int i = 0; i < n; i++) adj[i] = new List<int>();

        foreach (var edge in edges)
        {
            adj[edge[0]].Add(edge[1]);
            adj[edge[1]].Add(edge[0]);
        }

        var visited = new HashSet<int>();
        var queue = new Queue<int>();

        queue.Enqueue(0);
        visited.Add(0);

        while (queue.Count > 0)
        {
            int curr = queue.Dequeue();

            foreach (int neighbor in adj[curr])
            {
                // In BFS on an undirected graph with E == n - 1,
                // simply enqueuing unvisited neighbors is sufficient.
                if (!visited.Contains(neighbor))
                {
                    visited.Add(neighbor);
                    queue.Enqueue(neighbor);
                }
            }
        }

        // Invariant: If all n nodes are reached from node 0, the graph is connected (hence a valid tree)
        return visited.Count == n;
    }
}
```

#### Python Implementation (DSU + Early Edge Guard)
```python
from typing import List


class Solution:
    def validTree(self, n: int, edges: List[List[int]]) -> bool:
        # Guard 1: A tree with n nodes must have exactly n - 1 edges.
        # Fewer edges means disconnected; more edges means at least one cycle.
        if len(edges) != n - 1:
            return False

        parent = list(range(n))
        rank = [0] * n

        def find(x: int) -> int:
            if parent[x] != x:
                parent[x] = find(parent[x])
            return parent[x]

        # Guard 2: With n - 1 edges, verifying no cycles guarantees a single connected tree
        for u, v in edges:
            root_u = find(u)
            root_v = find(v)

            if root_u == root_v:
                return False

            # Union by rank keeps trees shallow alongside path compression
            if rank[root_u] < rank[root_v]:
                parent[root_u] = root_v
            elif rank[root_u] > rank[root_v]:
                parent[root_v] = root_u
            else:
                parent[root_v] = root_u
                rank[root_u] += 1

        return True
```
