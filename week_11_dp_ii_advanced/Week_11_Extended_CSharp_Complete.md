# 📘 WEEK 11: EXTENDED C# & PYTHON DP PROBLEM-SOLVING GUIDE

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
>
> 💡 **Instructor Note:** *This guide pairs production-grade C# (.NET 8/9) implementations with idiomatic Python (3.11+) companions for advanced Dynamic Programming. Every section walks from plain intuition to the Naive -> Bottleneck -> Optimal evolution, complete with visual diagrams, explicit complexity breakdowns, and FAANG interview scripts.*

---

**Languages:** C# (.NET 8/9) & Python (3.11+) | **Difficulty:** 🔴 Advanced  
**Focus:** Tree DP, DAG DP, Bitmask DP, state compression, and interview-ready reasoning

---

## 📌 OVERVIEW

Dynamic Programming stops feeling like a magic trick once you realize it always follows the same rule: **solve small independent subproblems once, remember their answers, and combine them in an order where every dependency is already ready.**

On a linear array, that order is simply left to right. In this guide, you apply that exact same habit to three harder shapes that show up constantly in senior interviews:

- **Trees (Part 1):** There are no cycles, so children never depend on their parents' subtrees. You process leaves first and roll answers upward in post-order.
- **Directed Acyclic Graphs / DAGs (Part 2):** Dependencies can merge and split, so a simple tree traversal is not enough. You run Kahn's topological sort first to line nodes up in a safe evaluation order.
- **Small Sets via Bitmasks (Part 3):** When `N` is small (typically `N <= 20`), an entire subset of visited items fits inside a single integer. Bitwise operations let you turn "which items have I used?" into an ordinary array index.
- **Space Compression & Practical Patterns (Parts 4–5):** Once the core transition works, you shrink 2D tables down to 1D rows, eliminate recursion stack limits, and dodge classic DP bugs.

---

## 🔧 PART 1: TREE DP IMPLEMENTATIONS

When a problem asks for an optimal value or count over a tree, think like a **corporate budget manager**. You cannot finalize a department's total budget until every sub-team beneath it reports its own summary. In code, that means solving each child subtree first and combining the results at the parent—a bottom-up **post-order DFS**.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    L1["🍃 Leaf D<br/>(returns base pair)"] --> C1["🧩 Child B<br/>(combines D & E)"]
    L2["🍃 Leaf E<br/>(returns base pair)"] --> C1
    C1 --> R["🎯 Root A<br/>(aggregates B & C)"]
    C2["🍃 Leaf C<br/>(returns base pair)"] --> R

    style L1 fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
    style L2 fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
    style C2 fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
    style C1 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style R fill:#fff3e0,stroke:#f57c00,color:#e65100
```

---

### 1.1 Maximum Independent Set in Trees

Imagine you are inviting employees to an office party where each person brings a fun score, and **no one wants to attend alongside their direct manager**. Your goal is to pick a guest list with the highest total score. (This is the exact tree version of LeetCode 337, *House Robber III*.)

- **Naive Baseline:** Try every possible subset of nodes (`2^N` subsets) and reject any subset where a parent and child are both selected.
- **Computational Bottleneck:** Two huge subtrees can be evaluated over and over under different choices made higher up in the tree. Even with a plain include/exclude recursion without returning both states together, sibling choices trigger exponential recomputation.
- **Optimal Approach:** For every node, return a pair `(excludeMax, includeMax)`. If you **skip** a node, each child is free to be either included or excluded (`max(childExclude, childInclude)`). If you **invite** a node, every direct child must be skipped (`childExclude`). Computing both answers in a single post-order pass visits each node exactly once.

#### Sample Tree & Trace Table

Consider a 5-node tree where Root (`10`) has children Left (`5`) and Right (`3`), and Left (`5`) has children Left-Left (`2`) and Left-Right (`4`).

| Step | Node | Children Results `(excl, incl)` | `excludeMax` (Skip Node) | `includeMax` (Take Node) | Meaning |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `2` (leaf) | None | `0` | `2` | Leaf base case |
| 2 | `4` (leaf) | None | `0` | `4` | Leaf base case |
| 3 | `5` | `(0, 2)`, `(0, 4)` | `max(0, 2) + max(0, 4) = 6` | `5 + 0 + 0 = 5` | Skipping `5` beats taking it |
| 4 | `3` (leaf) | None | `0` | `3` | Leaf base case |
| 5 | `10` (root) | `(6, 5)`, `(0, 3)` | `max(6, 5) + max(0, 3) = 9` | `10 + 6 + 0 = 16` | Take `10`, skip `5` & `3`, take `2` & `4` |

**C# Implementation (.NET 8/9):**

```csharp
using System;
using System.Collections.Generic;

public class TreeNode
{
    public int Value { get; set; }
    public List<TreeNode> Children { get; set; }

    public TreeNode(int value)
    {
        Value = value;
        Children = new List<TreeNode>();
    }
}

public class MaximumIndependentSetDP
{
    /// <summary>
    /// Computes (excludeMax, includeMax) for the subtree rooted at <paramref name="root"/>.
    /// Returning both states together guarantees each node is visited exactly once.
    /// </summary>
    public static (int Exclude, int Include) ComputeMaxIndependentSet(TreeNode? root)
    {
        if (root == null)
            return (0, 0);

        // Base case: a leaf has no children to restrict its choice.
        if (root.Children.Count == 0)
            return (0, root.Value);

        int excludeMax = 0;           // Best total if we skip this node
        int includeMax = root.Value;  // Best total if we take this node

        foreach (var child in root.Children)
        {
            var (childExclude, childInclude) = ComputeMaxIndependentSet(child);

            // Skipping the parent leaves every child free to take its better option.
            excludeMax += Math.Max(childExclude, childInclude);

            // Taking the parent forces every direct child to be skipped.
            includeMax += childExclude;
        }

        return (excludeMax, includeMax);
    }

    public static int GetMaximumIndependentSetValue(TreeNode? root)
    {
        var (exclude, include) = ComputeMaxIndependentSet(root);
        return Math.Max(exclude, include);
    }

    /// <summary>
    /// Reconstructs one optimal set of nodes in two clean passes:
    /// Pass 1 memoizes (exclude, include) bottom-up once per node.
    /// Pass 2 walks top-down once per node without re-computing or double-visiting.
    /// </summary>
    public static HashSet<TreeNode> ReconstructSet(TreeNode? root)
    {
        var result = new HashSet<TreeNode>();
        if (root == null)
            return result;

        var memo = new Dictionary<TreeNode, (int Exclude, int Include)>();
        ComputeMemoized(root, memo);

        // Start at the root with parentTaken = false so the root is free to be chosen.
        CollectSelectedNodes(root, parentTaken: false, memo, result);
        return result;
    }

    private static (int Exclude, int Include) ComputeMemoized(
        TreeNode node,
        Dictionary<TreeNode, (int Exclude, int Include)> memo)
    {
        if (memo.TryGetValue(node, out var cached))
            return cached;

        int excludeMax = 0;
        int includeMax = node.Value;

        foreach (var child in node.Children)
        {
            var (childExclude, childInclude) = ComputeMemoized(child, memo);
            excludeMax += Math.Max(childExclude, childInclude);
            includeMax += childExclude;
        }

        var pair = (excludeMax, includeMax);
        memo[node] = pair;
        return pair;
    }

    private static void CollectSelectedNodes(
        TreeNode node,
        bool parentTaken,
        Dictionary<TreeNode, (int Exclude, int Include)> memo,
        HashSet<TreeNode> result)
    {
        var (excludeVal, includeVal) = memo[node];

        // Choose this node only if its parent was skipped AND taking it is at least as good.
        bool takeCurrent = !parentTaken && includeVal >= excludeVal;
        if (takeCurrent)
            result.Add(node);

        foreach (var child in node.Children)
        {
            CollectSelectedNodes(child, parentTaken: takeCurrent, memo, result);
        }
    }
}

public class MisExample
{
    public static void Main()
    {
        var root = new TreeNode(10);
        var left = new TreeNode(5);
        var right = new TreeNode(3);
        var leftLeft = new TreeNode(2);
        var leftRight = new TreeNode(4);

        root.Children.Add(left);
        root.Children.Add(right);
        left.Children.Add(leftLeft);
        left.Children.Add(leftRight);

        int maxValue = MaximumIndependentSetDP.GetMaximumIndependentSetValue(root);
        var chosen = MaximumIndependentSetDP.ReconstructSet(root);
        Console.WriteLine($"Maximum Independent Set Value: {maxValue}"); // Expected: 16
        Console.WriteLine($"Chosen node values: {string.Join(", ", chosen.Select(n => n.Value))}");
        // Expected: 10, 2, 4 (in hash set order)

        var single = new TreeNode(42);
        Console.WriteLine($"Single Node Max: {MaximumIndependentSetDP.GetMaximumIndependentSetValue(single)}"); // Expected: 42
    }
}
```

**Python Companion (3.11+):**

```python
from __future__ import annotations
from dataclasses import dataclass, field


@dataclass(eq=False)
class TreeNode:
    """Tree node using identity equality so nodes can be stored safely in sets/dicts."""
    value: int
    children: list[TreeNode] = field(default_factory=list)


def compute_mis(root: TreeNode | None) -> tuple[int, int]:
    """Returns (exclude_max, include_max) for the subtree rooted at root."""
    if root is None:
        return (0, 0)

    exclude_max = 0
    include_max = root.value

    for child in root.children:
        child_excl, child_incl = compute_mis(child)
        # Skipping root lets children pick whichever option scores higher.
        exclude_max += max(child_excl, child_incl)
        # Taking root forces every direct child to be skipped.
        include_max += child_excl

    return (exclude_max, include_max)


def reconstruct_mis(root: TreeNode | None) -> list[int]:
    """Two-pass memoized DP + top-down reconstruction without double-visiting nodes."""
    if root is None:
        return []

    memo: dict[TreeNode, tuple[int, int]] = {}

    def solve(node: TreeNode) -> tuple[int, int]:
        excl, incl = 0, node.value
        for child in node.children:
            c_excl, c_incl = solve(child)
            excl += max(c_excl, c_incl)
            incl += c_excl
        memo[node] = (excl, incl)
        return memo[node]

    solve(root)

    chosen: list[int] = []

    def collect(node: TreeNode, parent_taken: bool) -> None:
        excl, incl = memo[node]
        take_current = (not parent_taken) and (incl >= excl)
        if take_current:
            chosen.append(node.value)
        for child in node.children:
            collect(child, take_current)

    collect(root, parent_taken=False)
    return chosen
```

**Explicit Complexity Deconstruction:**
- **Time Complexity:** `O(N)` — every node and edge is visited once for `GetMaximumIndependentSetValue`, and twice (one post-order pass + one pre-order pass) for `ReconstructSet`.
- **Auxiliary Space:** `O(H)` for value-only computation (recursion call stack where `H` is tree height, worst-case `O(N)` for a skewed chain); `O(N)` for `ReconstructSet` due to the `memo` dictionary.
- **Output Space:** `O(1)` for the scalar maximum value; `O(N)` worst-case for the reconstructed set of selected nodes.

---

### 1.2 Tree Diameter via DP

Picture stretching a string taut between the two farthest rooms inside a building with no hallways that loop back. That longest path (measured in number of edges) is the **tree diameter** (LeetCode 543 for binary trees, generalized here to N-ary trees).

- **Naive Baseline:** Run a BFS or DFS from every single node to find its farthest neighbor, taking `O(N^2)` time.
- **Computational Bottleneck:** Starting a fresh traversal from every node walks over the same middle branches repeatedly.
- **Optimal Approach:** Every longest path bends at one highest node (its lowest common ancestor). As you return bottom-up from each child, track the **top two downward edge-depths** (`maxDepth1` and `maxDepth2`) below the current node. The longest path bending through this node is simply `maxDepth1 + maxDepth2`. Compare that against the best diameter already seen inside any child subtree.

> [!NOTE]
> **Watch the off-by-two trap:** Because `currentDepth = childMaxDepth + 1` already counts the edge connecting the current node to its child, two downward branches contribute `maxDepth1 + maxDepth2` edges—NOT `maxDepth1 + maxDepth2 + 2`.

**C# Implementation (.NET 8/9):**

```csharp
using System;

public class TreeDiameterDP
{
    public class DiameterResult
    {
        public int MaxDepth { get; set; }  // Longest downward path in edges from this node
        public int Diameter { get; set; }  // Longest path in edges inside this entire subtree
    }

    public static DiameterResult ComputeDiameter(TreeNode? root)
    {
        if (root == null)
            return new DiameterResult { MaxDepth = -1, Diameter = 0 };

        // Base case: a single leaf has 0 downward edges and diameter 0.
        if (root.Children.Count == 0)
            return new DiameterResult { MaxDepth = 0, Diameter = 0 };

        int maxDepth1 = -1;  // Longest downward branch (in edges) including edge to child
        int maxDepth2 = -1;  // Second longest downward branch
        int maxDiameter = 0;

        foreach (var child in root.Children)
        {
            var childResult = ComputeDiameter(child);

            // Candidate 1: the longest path stays entirely inside this child's subtree.
            maxDiameter = Math.Max(maxDiameter, childResult.Diameter);

            // Track the top two child branches to test Candidate 2 (path bending through root).
            int branchDepth = childResult.MaxDepth + 1;
            if (branchDepth > maxDepth1)
            {
                maxDepth2 = maxDepth1;
                maxDepth1 = branchDepth;
            }
            else if (branchDepth > maxDepth2)
            {
                maxDepth2 = branchDepth;
            }
        }

        // If at least two children exist, join the top two branches through this node.
        // If only one child exists, the best path through this node is just maxDepth1.
        int throughRoot = maxDepth2 >= 0 ? maxDepth1 + maxDepth2 : maxDepth1;
        maxDiameter = Math.Max(maxDiameter, throughRoot);

        return new DiameterResult
        {
            MaxDepth = maxDepth1,
            Diameter = maxDiameter
        };
    }

    public static int GetDiameter(TreeNode? root) => ComputeDiameter(root).Diameter;
}
```

**Python Companion (3.11+):**

```python
def tree_diameter(root: TreeNode | None) -> int:
    """Returns the longest path (in edges) between any two nodes in an N-ary tree."""
    if root is None:
        return 0

    best_diameter = 0

    def dfs(node: TreeNode) -> int:
        nonlocal best_diameter
        top1 = 0  # Longest edge-depth downward from node
        top2 = 0  # Second longest edge-depth downward from node

        for child in node.children:
            branch = dfs(child) + 1
            if branch > top1:
                top2 = top1
                top1 = branch
            elif branch > top2:
                top2 = branch

        # Update global best with the path bending through this node.
        best_diameter = max(best_diameter, top1 + top2)
        return top1

    dfs(root)
    return best_diameter
```

**Explicit Complexity Deconstruction:**
- **Time Complexity:** `O(N)` — single post-order traversal visiting every node and edge once.
- **Auxiliary Space:** `O(H)` — recursion stack depth where `H` is tree height (`O(N)` worst-case on a skewed chain, `O(log N)` on a balanced tree).
- **Output Space:** `O(1)` — returns a single integer (or a constant-sized `DiameterResult`).

---

### 1.3 Subtree Computation (Size, Sum, Weight)

Before tackling hard tree DP problems, you need the muscle memory of rolling up basic subtree metrics—like adding up total headcount or total budget for every manager in an org chart.

- **Naive Baseline:** Re-run a full traversal beneath every node `u` whenever a query asks for `u`'s subtree sum or size (`O(N^2)` across all nodes).
- **Computational Bottleneck:** Lower nodes get counted repeatedly by every ancestor above them.
- **Optimal Approach:** Compute each child's size or sum once in post-order, add the current node's own contribution (`1` for size, `node.Value` for sum), and optionally save it back onto the node or into a dictionary.

**C# Implementation (.NET 8/9):**

```csharp
public class SubtreeComputation
{
    public static int ComputeSubtreeSum(TreeNode? node)
    {
        if (node == null) return 0;

        int sum = node.Value;
        foreach (var child in node.Children)
        {
            sum += ComputeSubtreeSum(child);
        }
        return sum;
    }

    public static int ComputeSubtreeSize(TreeNode? node)
    {
        if (node == null) return 0;

        int size = 1;
        foreach (var child in node.Children)
        {
            size += ComputeSubtreeSize(child);
        }
        return size;
    }

    /// <summary>
    /// Overwrites each node's Value with the sum of its entire subtree.
    /// Useful when you need O(1) subtree-sum queries afterward (if mutating is allowed).
    /// </summary>
    public static void PopulateSubtreeSums(TreeNode? node)
    {
        if (node == null) return;

        int sum = node.Value;
        foreach (var child in node.Children)
        {
            PopulateSubtreeSums(child);
            sum += child.Value; // Child already holds its completed subtree sum.
        }
        node.Value = sum;
    }
}
```

**Explicit Complexity Deconstruction:**
- **Time Complexity:** `O(N)` — every node is visited once.
- **Auxiliary Space:** `O(H)` — recursion stack depth (`H` = tree height; `O(N)` worst-case for a skewed tree).
- **Output Space:** `O(1)` — scalar result or in-place node update.

---

### 1.4 Tree Coloring with K Colors

Suppose you are painting rooms in a tree-shaped house using `K` paint colors, and **no two connected rooms may share the same color**. How many valid paint jobs exist?

- **Naive Baseline:** Try assigning all `K` colors to every node (`K^N` combinations) and check every edge for collisions.
- **Computational Bottleneck:** Repeating the same subtree count for every color choice of the parent wastes huge amounts of work—and calling the child recursion *inside* the outer `color` loop accidentally causes exponential blowup even when you intended to use DP!
- **Optimal Approach:** Compute each child's `childDp[0..K-1]` array **once** before you loop over the parent's colors. Even better, notice that for a fixed child, the sum of ways where `childColor != parentColor` is simply `totalChildWays - childDp[parentColor]`. That drops the per-edge work from `O(K^2)` down to `O(K)`!

**C# Implementation (.NET 8/9):**

```csharp
using System.Collections.Generic;
using System.Linq;

public class TreeColoring
{
    private const long Mod = 1_000_000_007L;

    /// <summary>
    /// Counts valid K-colorings of a tree where no parent and child share a color.
    /// Computes each child's DP array exactly ONCE before combining across parent colors,
    /// avoiding exponential re-recursion.
    /// </summary>
    public static long CountValidColorings(TreeNode? root, int numColors)
    {
        if (root == null || numColors <= 0)
            return 0;

        long[] rootDp = ComputeColoringDP(root, numColors);

        long total = 0;
        for (int c = 0; c < numColors; c++)
            total = (total + rootDp[c]) % Mod;

        return total;
    }

    private static long[] ComputeColoringDP(TreeNode node, int numColors)
    {
        var dp = new long[numColors];

        // Base case: a leaf can take any single color in exactly 1 way.
        if (node.Children.Count == 0)
        {
            for (int c = 0; c < numColors; c++)
                dp[c] = 1;
            return dp;
        }

        // Start with 1 way per color before multiplying across independent children.
        for (int c = 0; c < numColors; c++)
            dp[c] = 1;

        // Compute each child ONCE outside the color loop.
        foreach (var child in node.Children)
        {
            long[] childDp = ComputeColoringDP(child, numColors);

            // Total ways for this child across all colors.
            long childTotal = 0;
            for (int c = 0; c < numColors; c++)
                childTotal = (childTotal + childDp[c]) % Mod;

            // If parent uses color c, child can use any color EXCEPT c.
            for (int c = 0; c < numColors; c++)
            {
                long validChildWays = (childTotal - childDp[c] + Mod) % Mod;
                dp[c] = (dp[c] * validChildWays) % Mod;
            }
        }

        return dp;
    }
}
```

**Python Companion (3.11+):**

```python
MOD = 1_000_000_007


def count_valid_colorings(root: TreeNode | None, num_colors: int) -> int:
    """Counts valid K-colorings modulo 10^9 + 7 in O(N * K) time."""
    if root is None or num_colors <= 0:
        return 0

    def dfs(node: TreeNode) -> list[int]:
        dp = [1] * num_colors
        for child in node.children:
            child_dp = dfs(child)
            child_total = sum(child_dp) % MOD
            # Subtract child_dp[c] so parent and child never share color c.
            for c in range(num_colors):
                valid_ways = (child_total - child_dp[c]) % MOD
                dp[c] = (dp[c] * valid_ways) % MOD
        return dp

    return sum(dfs(root)) % MOD
```

**Explicit Complexity Deconstruction:**
- **Time Complexity:** `O(N * K)` — each node's child is solved exactly once, and subtracting from `childTotal` updates all `K` colors in `O(K)` per edge (down from the naive `O(K^N)` and the unmemoized `O(K^H)` bug).
- **Auxiliary Space:** `O(H * K)` — recursion depth `H` holds one `long[K]` array per active ancestor frame.
- **Output Space:** `O(1)` — returns a single count modulo `1_000_000_007`.

---

## 🔧 PART 2: DAG DP IMPLEMENTATIONS

On a Directed Acyclic Graph (DAG), nodes can have multiple parents (prerequisites), like **university courses** or **software build targets**. Before you can compute the DP answer for a course or build step, all of its prerequisites must be finished first. **Kahn's Topological Sort** gives you that safe order automatically.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    Q["📥 Zero In-Degree<br/>Queue"] --> P["⚙️ Pop Node u &<br/>Relax Edges u -> v"]
    P --> D["📉 Decrement<br/>inDegree[v]"]
    D --> C{"inDegree[v] == 0?"}
    C -->|Yes| Q
    C -->|No| W["⏳ Wait for<br/>other parents"]

    style Q fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
    style P fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style D fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style C fill:#fff3e0,stroke:#f57c00,color:#e65100
    style W fill:#fce4ec,stroke:#c2185b,color:#880e4f
```

---

### 2.1 Topological Sort (Kahn's Algorithm)

Think of peeling stickers off a board where a node can only be peeled once every arrow pointing into it has been removed. Each time you pop a ready node from a queue, you cross off its outgoing arrows and enqueue any neighbor whose remaining prerequisites hit zero.

- **Naive Baseline:** Repeatedly scan all `V` nodes to find one with zero remaining prerequisites, taking `O(V^2 + E)` time.
- **Computational Bottleneck:** Scanning the entire vertex list on every step when only a handful of neighbors changed.
- **Optimal Approach:** Keep an `inDegree` array and a queue of nodes currently at `inDegree == 0`. Whenever `processedCount < numNodes` at the end, you also instantly prove the graph contains a cycle.

**C# Implementation (.NET 8/9):**

```csharp
using System;
using System.Collections.Generic;

public class TopologicalSort
{
    /// <summary>
    /// Computes a topological ordering using Kahn's BFS algorithm.
    /// Throws InvalidOperationException if a cycle prevents ordering all nodes.
    /// </summary>
    public static List<int> KahnTopologicalSort(int numNodes, List<(int From, int To)> edges)
    {
        var graph = new List<int>[numNodes];
        var inDegree = new int[numNodes];

        for (int i = 0; i < numNodes; i++)
            graph[i] = new List<int>();

        foreach (var (from, to) in edges)
        {
            graph[from].Add(to);
            inDegree[to]++;
        }

        // Seed the queue with every node that has no prerequisites.
        var queue = new Queue<int>();
        for (int i = 0; i < numNodes; i++)
        {
            if (inDegree[i] == 0)
                queue.Enqueue(i);
        }

        var result = new List<int>(numNodes);

        while (queue.Count > 0)
        {
            int node = queue.Dequeue();
            result.Add(node);

            foreach (int neighbor in graph[node])
            {
                inDegree[neighbor]--;
                if (inDegree[neighbor] == 0)
                    queue.Enqueue(neighbor);
            }
        }

        // A cycle leaves participating nodes stuck with inDegree > 0.
        if (result.Count != numNodes)
            throw new InvalidOperationException("Graph contains a cycle.");

        return result;
    }

    public static bool HasCycle(int numNodes, List<(int From, int To)> edges)
    {
        try
        {
            KahnTopologicalSort(numNodes, edges);
            return false;
        }
        catch (InvalidOperationException)
        {
            return true;
        }
    }
}
```

**Explicit Complexity Deconstruction:**
- **Time Complexity:** `O(V + E)` — every vertex enters and leaves the queue at most once, and every directed edge is decremented once.
- **Auxiliary Space:** `O(V + E)` — stores the adjacency list, `inDegree` array, and BFS queue.
- **Output Space:** `O(V)` — returns the ordered list of vertices (or `O(1)` for `HasCycle`).

---

### 2.2 Longest Path in a DAG

In a general graph with cycles, finding the longest simple path is NP-hard. On a DAG, however, the lack of cycles means you can never loop back to inflate a path—so **relaxing edges in forward topological order** solves the longest path in linear time.

- **Naive Baseline:** DFS with backtracking from `source` to explore every possible path (exponential on diamond-shaped DAGs).
- **Computational Bottleneck:** A diamond graph with `K` chained diamonds has `2^K` distinct paths, all converging on the same downstream nodes.
- **Optimal Approach:** Compute the topological order first. Set `dist[source] = 0` and all other nodes to `int.MinValue` (unreachable). Walk through `topoOrder` **forward**: whenever a node is reachable, push `dist[node] + 1` to every outgoing neighbor.

**C# Implementation (.NET 8/9):**

```csharp
using System;
using System.Collections.Generic;
using System.Linq;

public class LongestPathDAG
{
    /// <summary>
    /// Finds the longest directed path (in edge count) reachable from <paramref name="source"/>.
    /// Returns 0 if source has no outgoing edges. Throws if the graph contains a cycle.
    /// </summary>
    public static int FindLongestPath(int numNodes, List<(int From, int To)> edges, int source)
    {
        if (numNodes <= 0)
            return 0;
        if (source < 0 || source >= numNodes)
            throw new ArgumentOutOfRangeException(nameof(source));

        var graph = new List<int>[numNodes];
        for (int i = 0; i < numNodes; i++)
            graph[i] = new List<int>();

        foreach (var (from, to) in edges)
            graph[from].Add(to);

        // Reuse Kahn's sort so cycles are caught immediately.
        var topoOrder = TopologicalSort.KahnTopologicalSort(numNodes, edges);

        var dist = new int[numNodes];
        Array.Fill(dist, int.MinValue);
        dist[source] = 0;

        // Forward topological order ensures every incoming parent of 'node' is finalized first.
        foreach (int node in topoOrder)
        {
            if (dist[node] == int.MinValue)
                continue; // Skip nodes unreachable from source (handles disconnected DAGs safely).

            foreach (int neighbor in graph[node])
            {
                dist[neighbor] = Math.Max(dist[neighbor], dist[node] + 1);
            }
        }

        return dist.Max();
    }
}
```

**Python Companion (3.11+):**

```python
from collections import deque


def longest_path_dag(num_nodes: int, edges: list[tuple[int, int]], source: int) -> int:
    """Finds the longest edge-count path from source in a DAG using Kahn's sort + DP."""
    if num_nodes <= 0:
        return 0
    if not (0 <= source < num_nodes):
        raise ValueError(f"source {source} out of range [0, {num_nodes - 1}]")

    graph: list[list[int]] = [[] for _ in range(num_nodes)]
    in_degree = [0] * num_nodes
    for u, v in edges:
        graph[u].append(v)
        in_degree[v] += 1

    queue = deque(i for i in range(num_nodes) if in_degree[i] == 0)
    topo: list[int] = []
    while queue:
        u = queue.popleft()
        topo.append(u)
        for v in graph[u]:
            in_degree[v] -= 1
            if in_degree[v] == 0:
                queue.append(v)

    if len(topo) != num_nodes:
        raise ValueError("Graph contains a cycle.")

    # Use None or negative infinity sentinel to ignore disconnected components.
    neg_inf = float("-inf")
    dist = [neg_inf] * num_nodes
    dist[source] = 0

    for u in topo:
        if dist[u] == neg_inf:
            continue
        for v in graph[u]:
            if dist[u] + 1 > dist[v]:
                dist[v] = dist[u] + 1

    return int(max(dist))
```

**Explicit Complexity Deconstruction:**
- **Time Complexity:** `O(V + E)` — topological sort plus one forward relaxation pass over all edges.
- **Auxiliary Space:** `O(V + E)` — adjacency list, `inDegree`, queue, `topoOrder`, and `dist` array.
- **Output Space:** `O(1)` — returns a single integer representing the longest path length.

---

### 2.3 Critical Path Method (CPM)

Every project manager asks the same question: **"Which tasks have zero wiggle room—where even a 1-day delay pushes back the whole launch?"** That zero-slack chain is the **Critical Path**, and it is simply a two-pass DAG DP: one forward pass for earliest start/finish, and one backward pass for latest start/finish.

- **Naive Baseline:** Enumerate every start-to-finish chain of tasks and compute its total duration.
- **Computational Bottleneck:** Parallel task branches create exponentially many full schedules to check.
- **Optimal Approach:** Process tasks in topological order to compute `EarliestStart` and `EarliestFinish`. Then reverse that order to compute `LatestFinish` and `LatestStart`. Any task with `Slack == LatestStart - EarliestStart == 0` sits on the critical path.

**C# Implementation (.NET 8/9):**

```csharp
using System;
using System.Collections.Generic;
using System.Linq;

public class CriticalPathMethod
{
    public class TaskInfo
    {
        public int Id { get; set; }
        public int Duration { get; set; }
        public int EarliestStart { get; set; }
        public int EarliestFinish { get; set; }
        public int LatestStart { get; set; }
        public int LatestFinish { get; set; }
        public int Slack => LatestStart - EarliestStart;
        public bool IsCritical => Slack == 0;
    }

    public static List<TaskInfo> ComputeCriticalPath(
        Dictionary<int, int> taskDuration,
        Dictionary<int, List<int>> dependencies)
    {
        if (taskDuration.Count == 0)
            return new List<TaskInfo>();

        var tasks = new Dictionary<int, TaskInfo>();
        foreach (var (id, duration) in taskDuration)
            tasks[id] = new TaskInfo { Id = id, Duration = duration };

        // Build reverse adjacency (task -> tasks that depend on it) for O(V + E) backward pass.
        var successors = new Dictionary<int, List<int>>();
        foreach (int id in taskDuration.Keys)
            successors[id] = new List<int>();

        foreach (var (taskId, preds) in dependencies)
        {
            foreach (int predId in preds)
                successors[predId].Add(taskId);
        }

        // Forward pass: a task can start only after ALL its prerequisites finish.
        var topoOrder = TopologicalSortTasks(taskDuration, dependencies);
        foreach (int taskId in topoOrder)
        {
            int earliestStart = 0;
            if (dependencies.TryGetValue(taskId, out var preds))
            {
                foreach (int predId in preds)
                    earliestStart = Math.Max(earliestStart, tasks[predId].EarliestFinish);
            }

            tasks[taskId].EarliestStart = earliestStart;
            tasks[taskId].EarliestFinish = earliestStart + taskDuration[taskId];
        }

        int projectEnd = tasks.Values.Max(t => t.EarliestFinish);

        // Backward pass: a task must finish before the earliest LatestStart of its successors.
        for (int i = topoOrder.Count - 1; i >= 0; i--)
        {
            int taskId = topoOrder[i];
            int latestFinish = projectEnd;

            if (successors[taskId].Count > 0)
                latestFinish = successors[taskId].Min(s => tasks[s].LatestStart);

            tasks[taskId].LatestFinish = latestFinish;
            tasks[taskId].LatestStart = latestFinish - taskDuration[taskId];
        }

        return tasks.Values.ToList();
    }

    private static List<int> TopologicalSortTasks(
        Dictionary<int, int> taskDuration,
        Dictionary<int, List<int>> dependencies)
    {
        var result = new List<int>();
        var visited = new HashSet<int>();

        foreach (int taskId in taskDuration.Keys)
        {
            if (!visited.Contains(taskId))
                Dfs(taskId, visited, result, dependencies);
        }

        return result;
    }

    private static void Dfs(
        int task,
        HashSet<int> visited,
        List<int> result,
        Dictionary<int, List<int>> dependencies)
    {
        visited.Add(task);
        if (dependencies.TryGetValue(task, out var preds))
        {
            foreach (int pred in preds)
            {
                if (!visited.Contains(pred))
                    Dfs(pred, visited, result, dependencies);
            }
        }
        // Adding after visiting all predecessors guarantees valid forward topological order.
        result.Add(task);
    }
}
```

**Explicit Complexity Deconstruction:**
- **Time Complexity:** `O(V + E)` — building the `successors` map removes the quadratic lookup from the backward pass.
- **Auxiliary Space:** `O(V + E)` — stores task info, reverse adjacency lists, `visited` set, and topological order.
- **Output Space:** `O(V)` — returns one `TaskInfo` record per task.

---

## 🔧 PART 3: BITMASK DP IMPLEMENTATIONS

Think of a **row of light switches** on a wall, one switch per city or item. If switch `i` is ON (`1`), you have already visited city `i`; if it is OFF (`0`), you have not. Packing those switches into a single integer (`mask`) lets you index a DP table directly with subsets—as long as `N <= 20`.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    S0["🏁 mask=0001<br/>last=0 (cost 0)"] --> S1["🏙️ mask=0011<br/>last=1 (0->1)"]
    S0 --> S2["🏙️ mask=0101<br/>last=2 (0->2)"]
    S1 --> S3["🏙️ mask=0111<br/>last=2 (1->2)"]
    S2 --> S4["🏙️ mask=0111<br/>last=1 (2->1)"]
    S3 --> F["🎯 mask=1111<br/>return to 0"]
    S4 --> F

    style S0 fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
    style S1 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style S2 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style S3 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style S4 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style F fill:#fff3e0,stroke:#f57c00,color:#e65100
```

---

### 3.1 Traveling Salesman Problem (TSP)

A delivery driver must start at city `0`, visit every other city **exactly once**, and drive back to city `0` for the lowest total distance.

- **Naive Baseline:** Check every permutation of the remaining `N - 1` cities, taking `O((N - 1)!)` time—completely unusable once `N >= 13`.
- **Computational Bottleneck:** Two routes that visit the exact same set of cities `{0, 1, 2}` and end at city `2` (`0 -> 1 -> 2` vs. wait, with 4 cities: `0 -> 1 -> 2 -> 3` vs. `0 -> 2 -> 1 -> 3`) share the exact same remaining future choices. You only need to keep the cheaper one!
- **Optimal Approach:** Define `dp[mask, last]` as the minimum cost to visit the cities in `mask` and end at city `last`. Transition by flipping one unvisited bit `next` from `0` to `1`: `newMask = mask | (1 << next)`. At the end, close the loop by adding `distanceMatrix[last, 0]` to `dp[fullMask, last]`.

**C# Implementation (.NET 8/9):**

```csharp
using System;
using System.Collections.Generic;

public class TravelingSalesmanDP
{
    /// <summary>
    /// Solves TSP using Held-Karp bitmask DP.
    /// dp[mask, last] = minimum cost to visit all cities in mask, finishing at last.
    /// </summary>
    public static int SolveTSP(int[,] distanceMatrix)
    {
        int n = distanceMatrix.GetLength(0);
        if (n <= 1)
            return 0;

        const int Inf = int.MaxValue / 2; // Avoid overflow when adding distances
        int totalMasks = 1 << n;
        var dp = new int[totalMasks, n];

        for (int mask = 0; mask < totalMasks; mask++)
            for (int last = 0; last < n; last++)
                dp[mask, last] = Inf;

        // Base case: start at city 0 with only bit 0 turned on.
        dp[1, 0] = 0;

        for (int mask = 1; mask < totalMasks; mask++)
        {
            for (int last = 0; last < n; last++)
            {
                if (dp[mask, last] == Inf || (mask & (1 << last)) == 0)
                    continue;

                // Try stepping to any unvisited city.
                for (int next = 0; next < n; next++)
                {
                    if ((mask & (1 << next)) != 0)
                        continue;

                    int newMask = mask | (1 << next);
                    int candidate = dp[mask, last] + distanceMatrix[last, next];
                    if (candidate < dp[newMask, next])
                        dp[newMask, next] = candidate;
                }
            }
        }

        // Close the tour by returning from each final city back to city 0.
        int fullMask = totalMasks - 1;
        int minTourCost = Inf;
        for (int last = 1; last < n; last++)
            minTourCost = Math.Min(minTourCost, dp[fullMask, last] + distanceMatrix[last, 0]);

        return minTourCost;
    }

    public static List<int> ReconstructTour(int[,] distanceMatrix)
    {
        int n = distanceMatrix.GetLength(0);
        if (n == 0) return new List<int>();
        if (n == 1) return new List<int> { 0, 0 };

        const int Inf = int.MaxValue / 2;
        int totalMasks = 1 << n;
        var dp = new int[totalMasks, n];
        var parent = new int[totalMasks, n];

        for (int mask = 0; mask < totalMasks; mask++)
        {
            for (int last = 0; last < n; last++)
            {
                dp[mask, last] = Inf;
                parent[mask, last] = -1;
            }
        }

        dp[1, 0] = 0;

        for (int mask = 1; mask < totalMasks; mask++)
        {
            for (int last = 0; last < n; last++)
            {
                if (dp[mask, last] == Inf || (mask & (1 << last)) == 0)
                    continue;

                for (int next = 0; next < n; next++)
                {
                    if ((mask & (1 << next)) != 0)
                        continue;

                    int newMask = mask | (1 << next);
                    int newCost = dp[mask, last] + distanceMatrix[last, next];
                    if (newCost < dp[newMask, next])
                    {
                        dp[newMask, next] = newCost;
                        parent[newMask, next] = last;
                    }
                }
            }
        }

        int fullMask = totalMasks - 1;
        int minCost = Inf;
        int lastCity = -1;
        for (int last = 1; last < n; last++)
        {
            int cost = dp[fullMask, last] + distanceMatrix[last, 0];
            if (cost < minCost)
            {
                minCost = cost;
                lastCity = last;
            }
        }

        var tour = new List<int>();
        int currentMask = fullMask;
        int current = lastCity;
        while (current != -1)
        {
            tour.Add(current);
            int prev = parent[currentMask, current];
            currentMask ^= (1 << current);
            current = prev;
        }

        tour.Reverse();
        tour.Add(0); // Return to starting city
        return tour;
    }
}
```

**Python Companion (3.11+):**

```python
def solve_tsp(distances: list[list[int]]) -> int:
    """Held-Karp bitmask DP for TSP in O(2^N * N^2) time."""
    n = len(distances)
    if n <= 1:
        return 0

    inf = 10**15
    total_masks = 1 << n
    dp = [[inf] * n for _ in range(total_masks)]
    dp[1][0] = 0

    for mask in range(1, total_masks):
        for last in range(n):
            if dp[mask][last] == inf or not (mask & (1 << last)):
                continue
            for nxt in range(n):
                if mask & (1 << nxt):
                    continue
                new_mask = mask | (1 << nxt)
                cost = dp[mask][last] + distances[last][nxt]
                if cost < dp[new_mask][nxt]:
                    dp[new_mask][nxt] = cost

    full_mask = total_masks - 1
    return min(dp[full_mask][last] + distances[last][0] for last in range(1, n))
```

**Explicit Complexity Deconstruction:**
- **Time Complexity:** `O(2^N * N^2)` — iterates over `2^N` masks, up to `N` ending cities, and up to `N` next cities. Practical ceiling: `N <= 20`.
- **Auxiliary Space:** `O(2^N * N)` — stores the `dp` table (and `parent` table when reconstructing the tour).
- **Output Space:** `O(1)` for minimum cost; `O(N)` for the reconstructed tour list.

---

### 3.2 Subset Sum DP

Think of packing a suitcase with exact weight `target` using items that can each be used **at most once** (0/1 Knapsack without values, like LeetCode 416 *Partition Equal Subset Sum*).

- **Naive Baseline:** Branch recursively on take/skip for every item (`O(2^N)` subsets).
- **Computational Bottleneck:** Many different combinations of earlier items add up to the exact same running sum `s`, causing redundant exploration of the remaining items.
- **Optimal Approach:** Store a 1D array `dp[sum]` representing whether `sum` is reachable (or how many subsets produce it). **Walk `sum` backwards from `target` down to `item`** so each item is only counted once per iteration rather than reused infinitely.

**C# Implementation (.NET 8/9):**

```csharp
using System.Collections.Generic;

public class SubsetSumDP
{
    public static int CountSubsetSum(int[] items, int target)
    {
        if (target < 0) return 0;

        var dp = new int[target + 1];
        dp[0] = 1; // The empty subset always achieves sum 0.

        foreach (int item in items)
        {
            if (item < 0) continue; // Non-negative items assumed for 0..target indexing
            // Walk backwards so this item cannot be picked multiple times.
            for (int sum = target; sum >= item; sum--)
                dp[sum] += dp[sum - item];
        }

        return dp[target];
    }

    public static bool CanAchieveSum(int[] items, int target)
    {
        if (target < 0) return false;
        if (target == 0) return true;

        var dp = new bool[target + 1];
        dp[0] = true;

        foreach (int item in items)
        {
            if (item < 0) continue;
            for (int sum = target; sum >= item; sum--)
            {
                if (dp[sum - item])
                    dp[sum] = true;
            }
        }

        return dp[target];
    }

    public static List<int> ReconstructSubsetSum(int[] items, int target)
    {
        if (target <= 0) return new List<int>();

        var dp = new bool[target + 1];
        var itemUsed = new int[target + 1];
        dp[0] = true;

        foreach (int item in items)
        {
            if (item <= 0) continue;
            for (int sum = target; sum >= item; sum--)
            {
                if (!dp[sum] && dp[sum - item])
                {
                    dp[sum] = true;
                    itemUsed[sum] = item;
                }
            }
        }

        var result = new List<int>();
        if (!dp[target]) return result; // Target unreachable

        int currentSum = target;
        while (currentSum > 0)
        {
            int item = itemUsed[currentSum];
            result.Add(item);
            currentSum -= item;
        }

        return result;
    }
}
```

**Python Companion (3.11+):**

```python
def can_achieve_sum(items: list[int], target: int) -> bool:
    """Returns True if a subset of non-negative items sums to target."""
    if target < 0:
        return False
    dp = [False] * (target + 1)
    dp[0] = True

    for item in items:
        if item < 0:
            continue
        # Reverse iteration prevents reusing the same item twice.
        for s in range(target, item - 1, -1):
            if dp[s - item]:
                dp[s] = True

    return dp[target]


def count_subset_sum(items: list[int], target: int) -> int:
    """Counts how many subsets of non-negative items sum exactly to target."""
    if target < 0:
        return 0
    dp = [0] * (target + 1)
    dp[0] = 1

    for item in items:
        if item < 0:
            continue
        for s in range(target, item - 1, -1):
            dp[s] += dp[s - item]

    return dp[target]
```

**Explicit Complexity Deconstruction:**
- **Time Complexity:** `O(N * W)` — where `N` is the number of items and `W` is `target`.
- **Auxiliary Space:** `O(W)` — 1D rolling DP array (plus `O(W)` for `itemUsed` when reconstructing).
- **Output Space:** `O(1)` for boolean/count answers; `O(N)` worst-case for a reconstructed subset list.

---

### 3.3 Bitmask Enumeration Utilities

Keep these one-line bitwise helpers in your pocket during interviews—they turn verbose boolean-array juggling into clean, constant-time integer operations.

**C# Implementation (.NET 8/9):**

```csharp
using System.Collections.Generic;
using System.Numerics;

public class BitMaskUtilities
{
    public static bool IsBitSet(int mask, int i) => (mask & (1 << i)) != 0;
    public static int SetBit(int mask, int i) => mask | (1 << i);
    public static int ClearBit(int mask, int i) => mask & ~(1 << i);
    public static int ToggleBit(int mask, int i) => mask ^ (1 << i);
    public static int PopCount(int mask) => BitOperations.PopCount((uint)mask);
    public static int GetRightmostBit(int mask) => mask & -mask;

    /// <summary>
    /// Visits every submask of <paramref name="mask"/> in descending order, including 0.
    /// Running this across all masks takes O(3^N) total instead of O(4^N).
    /// </summary>
    public static IEnumerable<int> IterateSubmasks(int mask)
    {
        for (int submask = mask; submask > 0; submask = (submask - 1) & mask)
            yield return submask;
        yield return 0;
    }

    public static IEnumerable<int> EnumerateElements(int mask)
    {
        for (int i = 0; i < 32; i++)
        {
            if ((mask & (1 << i)) != 0)
                yield return i;
        }
    }
}
```

**Explicit Complexity Deconstruction:**
- **Time Complexity:** `O(1)` per single-bit helper; `O(2^popcount(mask))` for `IterateSubmasks`.
- **Auxiliary Space:** `O(1)` — lazy iterator with zero heap allocations for arrays.
- **Output Space:** `O(1)` per yielded element.

---

## 🔧 PART 4: STATE COMPRESSION TECHNIQUES

Most 2D DP tables only look back at the **immediately previous row**. Keeping the entire grid in memory is like keeping every old draft of a spreadsheet open when you only ever copy from yesterday's sheet.

### 4.1 Sliding Window Optimization (2D -> 1D)

- **Naive Baseline:** Allocate a full `(M + 1) x (N + 1)` grid (`O(M * N)` memory).
- **Computational Bottleneck:** Large string pairs (`M = N = 10,000`) allocate 400 MB when only two rows (`80 KB`) are actually active.
- **Optimal Approach:** Keep just `prev` and `curr` 1D arrays and swap their references at the end of each outer loop pass.

**C# Implementation (.NET 8/9):**

```csharp
using System;

public class SlidingWindowDP
{
    public static int LCS_SpaceOptimized(string s1, string s2)
    {
        int m = s1.Length;
        int n = s2.Length;

        var prev = new int[n + 1];
        var curr = new int[n + 1];

        for (int i = 1; i <= m; i++)
        {
            for (int j = 1; j <= n; j++)
            {
                if (s1[i - 1] == s2[j - 1])
                    curr[j] = prev[j - 1] + 1;
                else
                    curr[j] = Math.Max(prev[j], curr[j - 1]);
            }

            (prev, curr) = (curr, prev);
        }

        return prev[n];
    }

    public static int EditDistance_SpaceOptimized(string s1, string s2)
    {
        int m = s1.Length;
        int n = s2.Length;

        var prev = new int[n + 1];
        var curr = new int[n + 1];

        for (int j = 0; j <= n; j++)
            prev[j] = j;

        for (int i = 1; i <= m; i++)
        {
            curr[0] = i;

            for (int j = 1; j <= n; j++)
            {
                if (s1[i - 1] == s2[j - 1])
                    curr[j] = prev[j - 1];
                else
                    curr[j] = 1 + Math.Min(Math.Min(prev[j], curr[j - 1]), prev[j - 1]);
            }

            (prev, curr) = (curr, prev);
        }

        return prev[n];
    }
}
```

**Explicit Complexity Deconstruction:**
- **Time Complexity:** `O(M * N)` for both LCS and Edit Distance.
- **Auxiliary Space:** `O(N)` (or `O(min(M, N))` if you swap inputs so `s2` is always shorter).
- **Output Space:** `O(1)` — returns a single integer.

---

### 4.2 Memoization vs. Tabulation

Use **top-down memoization** when you only visit a sparse subset of states or when the recursion matches the problem statement naturally. Switch to **bottom-up tabulation** when you want zero recursion overhead, tight cache locality, or 1D space compression.

**C# Implementation (.NET 8/9):**

```csharp
using System;
using System.Collections.Generic;
using System.Diagnostics;

public class MemoizationVsTabulation
{
    public class FibonacciMemoization
    {
        private readonly Dictionary<int, long> _memo = new();

        public long Compute(int n)
        {
            if (n <= 1) return n;
            if (_memo.TryGetValue(n, out long cached)) return cached;

            long result = Compute(n - 1) + Compute(n - 2);
            _memo[n] = result;
            return result;
        }
    }

    public class FibonacciTabulation
    {
        public long Compute(int n)
        {
            if (n <= 1) return n;
            var dp = new long[n + 1];
            dp[1] = 1;
            for (int i = 2; i <= n; i++)
                dp[i] = dp[i - 1] + dp[i - 2];
            return dp[n];
        }
    }

    public class FibonacciSpaceOptimized
    {
        public long Compute(int n)
        {
            if (n <= 1) return n;
            long prev = 0, curr = 1;
            for (int i = 2; i <= n; i++)
            {
                long next = prev + curr;
                prev = curr;
                curr = next;
            }
            return curr;
        }
    }
}
```

**Explicit Complexity Deconstruction:**
- **Time Complexity:** `O(N)` for all three approaches.
- **Auxiliary Space:** `O(N)` for memoization and tabulation; `O(1)` for space-optimized iteration.
- **Output Space:** `O(1)` — returns a single `long`.

---

### 4.3 Pruning & Branch-and-Bound

When a knapsack-style problem has huge capacities where `O(N * W)` tables run out of memory, **branch-and-bound** uses a quick optimistic upper bound (fractional knapsack) to abandon branches that can never beat the best answer found so far.

**C# Implementation (.NET 8/9):**

```csharp
using System;
using System.Collections.Generic;

public class BranchAndBound
{
    public static int KnapsackWithPruning(int[] weights, int[] values, int capacity)
    {
        var items = new List<(int Weight, int Value)>(weights.Length);
        for (int i = 0; i < weights.Length; i++)
            items.Add((weights[i], values[i]));

        // Sort descending by value-to-weight ratio without floating-point rounding drift.
        items.Sort((a, b) => (b.Value * a.Weight).CompareTo(a.Value * b.Weight));

        int bestValue = 0;

        void Branch(int index, int remainingCapacity, int currentValue)
        {
            bestValue = Math.Max(bestValue, currentValue);

            // Optimistic fractional upper bound for the remaining items.
            int upperBound = currentValue;
            int tempCapacity = remainingCapacity;
            for (int i = index; i < items.Count && tempCapacity > 0; i++)
            {
                if (items[i].Weight <= tempCapacity)
                {
                    upperBound += items[i].Value;
                    tempCapacity -= items[i].Weight;
                }
                else
                {
                    upperBound += (int)((double)items[i].Value * tempCapacity / items[i].Weight);
                    tempCapacity = 0;
                }
            }

            if (upperBound <= bestValue || index == items.Count)
                return;

            if (items[index].Weight <= remainingCapacity)
                Branch(index + 1, remainingCapacity - items[index].Weight, currentValue + items[index].Value);

            Branch(index + 1, remainingCapacity, currentValue);
        }

        Branch(0, capacity, 0);
        return bestValue;
    }
}
```

**Explicit Complexity Deconstruction:**
- **Time Complexity:** `O(2^N)` worst-case, though fractional-bound pruning cuts the search tree drastically on typical inputs.
- **Auxiliary Space:** `O(N)` — sorted item list plus recursion depth.
- **Output Space:** `O(1)` — returns a single integer.

---

## 🔧 PART 5: ADVANCED PATTERNS & ANTI-PATTERNS

Most DP bugs in live interviews do not come from exotic math—they come from **missing base cases, evaluating states in the wrong order, or blowing the call stack on a skewed tree**.

### 5.1 Common DP Anti-Patterns

> [!WARNING]
> **The 3 Fastest Ways to Break a DP Solution:**
> 1. **Forgetting the base case** causes infinite recursion or reads an uninitialized zero where `int.MinValue` / `Inf` belonged.
> 2. **Re-recursing inside a state loop** (like our fixed `TreeColoring` bug) silently turns linear DP back into exponential recursion.
> 3. **Iterating forward on 0/1 Subset Sum** accidentally lets you pick the same item multiple times (turning 0/1 Knapsack into Unbounded Knapsack).

```csharp
// ❌ WRONG: Re-computing child DP inside the parent's color loop -> exponential blowup!
for (int color = 0; color < numColors; color++)
{
    foreach (var child in node.Children)
    {
        var childDp = ComputeColoringDP(child, numColors); // Called numColors times per child!
    }
}

// ✅ CORRECT: Compute each child once, then combine across all parent colors.
foreach (var child in node.Children)
{
    var childDp = ComputeColoringDP(child, numColors); // Called exactly once!
    long childTotal = childDp.Sum() % Mod;
    for (int color = 0; color < numColors; color++)
        dp[color] = (dp[color] * ((childTotal - childDp[color] + Mod) % Mod)) % Mod;
}
```

### 5.2 Iterative Tree DP (Stack-Overflow Guard)

On a skewed tree with `N = 100,000` nodes, recursive DFS can hit a `StackOverflowException` in C# (or `RecursionError` in Python). Swapping the call stack for an explicit `Stack<(TreeNode, bool)>` keeps the exact same post-order logic safely on the heap.

**C# Implementation (.NET 8/9):**

```csharp
using System.Collections.Generic;

public class PerformanceOptimizations
{
    /// <summary>
    /// Computes the root's subtree sum iteratively in post-order.
    /// Avoids StackOverflowException on deeply skewed trees (N >= 50,000).
    /// </summary>
    public static int TreeSubtreeSumIterative(TreeNode? root)
    {
        if (root == null) return 0;

        var stack = new Stack<(TreeNode Node, bool ChildrenProcessed)>();
        var values = new Dictionary<TreeNode, int>();
        stack.Push((root, false));

        while (stack.Count > 0)
        {
            var (node, processed) = stack.Pop();
            if (processed)
            {
                int sum = node.Value;
                foreach (var child in node.Children)
                    sum += values[child];
                values[node] = sum;
            }
            else
            {
                stack.Push((node, true));
                for (int i = node.Children.Count - 1; i >= 0; i--)
                    stack.Push((node.Children[i], false));
            }
        }

        return values[root];
    }
}
```

**Explicit Complexity Deconstruction:**
- **Time Complexity:** `O(N)` — every node is pushed and popped twice (once to expand, once to aggregate).
- **Auxiliary Space:** `O(N)` — explicit stack and `values` dictionary on the heap.
- **Output Space:** `O(1)` — returns a single integer.

---

## 📊 PART 6: COMPLEXITY REFERENCE TABLE

| Problem | Pattern | Time Complexity | Auxiliary Space | Output Space | Practical Limit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Max Independent Set | Tree DP | `O(N)` | `O(H)` value / `O(N)` recon | `O(1)` / `O(N)` | `N <= 10^5` |
| Tree Diameter | Tree DP | `O(N)` | `O(H)` | `O(1)` | `N <= 10^5` |
| Tree Coloring (`K` colors) | Tree DP | `O(N * K)` | `O(H * K)` | `O(1)` | `N * K <= 10^7` |
| Topological Sort (Kahn) | DAG DP | `O(V + E)` | `O(V + E)` | `O(V)` | `V + E <= 10^6` |
| Longest Path in DAG | DAG DP | `O(V + E)` | `O(V + E)` | `O(1)` | `V + E <= 10^6` |
| Critical Path Method | DAG DP | `O(V + E)` | `O(V + E)` | `O(V)` | `V + E <= 10^6` |
| Traveling Salesman (TSP) | Bitmask DP | `O(2^N * N^2)` | `O(2^N * N)` | `O(1)` / `O(N)` | `N <= 20` |
| Subset Sum (0/1) | 1D Rolling DP | `O(N * W)` | `O(W)` | `O(1)` / `O(N)` | `N * W <= 10^7` |
| LCS / Edit Distance | 2D -> 1D Row | `O(M * N)` | `O(min(M, N))` | `O(1)` | `M * N <= 10^7` |
| Fibonacci | Memo / Tab / Opt | `O(N)` | `O(N)` / `O(N)` / `O(1)` | `O(1)` | `N <= 92` (for `long`) |

---

## 🎙️ PART 7: INTERVIEW TALK TRACK & EDGE-CASE DRY RUN

### What to Say Out Loud

- **When recognizing Tree DP:** *"Because a tree has no cycles, a parent's decision never loops back to change a child's subtree. I can return a small tuple of states from each child in post-order—like `(exclude, include)`—so every node is visited exactly once in `O(N)` time."*
- **When recognizing DAG DP:** *"Before computing DP transitions on a directed graph, I need an order where every prerequisite is finished first. Kahn's BFS topological sort gives me that order in `O(V + E)` time and catches cycles automatically if fewer than `V` nodes are processed."*
- **When recognizing Bitmask DP:** *"Since `N` is small (`N <= 20`), the subset of visited items fits inside one integer bitmask. I can index `dp[mask, last]` directly instead of exploring `N!` permutations, dropping the runtime to `O(2^N * N^2)`."*
- **When defending Space Complexity:** *"On recursive tree DP, I should call out that `O(H)` stack space is `O(log N)` for balanced trees but degrades to `O(N)` for a skewed chain—so in production .NET or Python I would switch to an explicit stack if `N` can exceed ~50,000."*

### Edge-Case Dry-Run Table

| Edge Case | Affected Problems | Expected Behavior | How Our Code Handles It |
| :--- | :--- | :--- | :--- |
| Null / empty tree (`root == null`) | MIS, Diameter, Subtree, Coloring | Return `0` (or `(0, 0)`) without throwing | Guard clause at the top of every entry point |
| Single-node tree (`val = 42`) | MIS, Diameter, Coloring | MIS = `42`, Diameter = `0`, Coloring = `K` | Leaf base case handles `Children.Count == 0` cleanly |
| Deeply skewed tree (chain of `10^5` nodes) | All Tree DPs | Risk of stack overflow in recursive DFS | Use iterative `TreeSubtreeSumIterative` pattern when depth is unbounded |
| Disconnected DAG / unreachable node | Longest Path in DAG | Unreachable nodes must NOT corrupt `dist[source]` | `dist` starts at `int.MinValue`; loop skips `dist[node] == int.MinValue` |
| Directed graph with a cycle | Kahn's Sort, Longest Path | Must detect cycle and fail loudly | Throws `InvalidOperationException` / `ValueError` when `result.Count != numNodes` |
| Subset Sum with `target = 0` or empty array | Subset Sum DP | `CanAchieveSum` = `true`, `CountSubsetSum` = `1` | `dp[0] = true` / `dp[0] = 1` before the outer loop |
| TSP with `N = 1` | TSP Bitmask DP | Tour cost = `0`, path = `[0, 0]` | Early return when `n <= 1` avoids accessing empty `last = 1..n-1` loop |

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
