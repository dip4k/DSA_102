# 📘 WEEK 11 FULL PLAYBOOK: DYNAMIC PROGRAMMING II — TREES, DAGS & ADVANCED

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
> 
> 💡 **Instructor Note:** *This Comprehensive Playbook provides a high-density, integrated synthesis. Not all sections are mandatory; use it as a modular reference to solidify invariants and review pattern transitions.*

---

**Duration:** 5 days (120 min each) | **Total:** 600 minutes (10 hours)  
**Difficulty Level:** 🔴 Advanced  
**Prerequisites:** Week 10 (Basic DP), Weeks 8-9 (Trees/Graphs), Weeks 4-5 (Bit Manipulation)

---

## 📌 WEEK 11 OVERVIEW

### Weekly Goal
Extend Dynamic Programming to more complex structures. Master DP on trees, DAGs, bitmasks, and advanced optimization patterns. Develop ability to recognize DP problems and design solutions under constraints.

### Weekly Outcomes
- ✅ Solve tree DP problems (diameter, maximum independent set)
- ✅ Apply DP to DAGs (longest/shortest paths, critical paths)
- ✅ Solve bitmask DP problems (TSP, subset selection)
- ✅ Optimize DP using state compression and pruning

### Weekly Mastery Indicators
By end of Week 11, you'll:
- Design DP solutions for unfamiliar problems in 20 minutes
- Recognize DP problems despite disguised language
- Choose between memoization/tabulation/pruning based on state space
- Understand when DP is NOT the right approach
- Connect DP to real production systems

---

## 📚 WEEK 11 STRUCTURE


### 📌 WEEK 11 DYNAMIC PROGRAMMING II

- **DAY 1: DP ON TREES (120 min)**
  - Post-order traversal, independent set, tree diameter, coloring, rerooting
- **DAY 2: DP ON DAGS (120 min)**
  - Topological ordering, longest/shortest paths, critical paths
- **DAY 3: BITMASK & SUBSET DP (120 min)**
  - Bitmask representation, TSP, subset sum, independent set (small graphs)
- **DAY 4: STATE COMPRESSION & OPTIMIZATIONS (90 min) [OPTIONAL]**
  - Sliding window, dimension reduction, memoization vs tabulation, pruning
- **DAY 5: MIXED DP PROBLEMS (90 min) [OPTIONAL]**
  - Recognition framework, multi-concept problems, problem-solving strategy



---

# 📅 DAY 1: DP ON TREES

**Duration:** 120 minutes | **Core Topics:** Tree DP Framework, Maximum Independent Set, Tree Diameter, Subtree Computation, Tree Coloring, Rerooting

## 🎯 Learning Objectives
- Understand post-order traversal as foundation of tree DP
- Design DP states for tree problems
- Implement tree DP for optimization and counting problems
- Recognize when tree structure enables efficient DP

---

## CHAPTER 1: THE CRISIS — Tree DP in Production

### The Real-World Problem

You're building a family tree recommendation system for a genealogy app. Users upload their family structure (500-5000 people), and you need to find:

1. **Maximum Independent Set**: The largest group of family members with no direct blood relationships (parent-child), useful for group events where certain relatives can't attend together
2. **Tree Diameter**: The longest path between any two family members, showing the "span" of the family
3. **Coloring**: Assigning roles (executor, witness, advisor) using only k colors such that related members get different roles

A naive approach: try all possible assignments or paths.
- Maximum independent set: 2^n subsets to check
- Tree diameter: For each node, check all other nodes (O(n²))
- Coloring: Try all k^n colorings

For a 5000-person family tree, this is computationally impossible.

**The elegant insight:** *Trees have structure.* Unlike general graphs, each node has exactly one parent. This structure enables a post-order traversal (solve children, then combine at parent) that solves all these problems in O(n) time.

This is **tree DP**, and it's pervasive in real systems:
- **Organizational hierarchies:** Finding max independent teams (no direct reports of each other)
- **File systems:** Computing subtree sizes, disk usage per directory
- **DOM trees (HTML):** Computing rendered size, finding optimal reflow boundaries
- **Skill trees (gaming):** Assigning points optimally under dependency constraints
- **Taxonomies:** Organizing products by categories while respecting hierarchy constraints

---

## CHAPTER 2: BUILDING THE MENTAL MODEL

### The Core Analogy: Building a Building from Blueprints (Bottom-Up)

Imagine you're constructing a building with multiple floors. Each floor depends on floors below it. You don't start at the roof (top-down); you start at the foundation (bottom-up).

Similarly, **tree DP is bottom-up construction**:
1. Solve the **leaves** (simplest: answer is the node itself)
2. Combine **leaf solutions** to solve their parent
3. Propagate upward until you reach the root

The key: *each node's solution depends only on its children's solutions*, not on its parent or siblings.

### 🖼 Visualizing Tree DP

**Example tree:**

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    A["A (Root)"]:::rootNode --> B["B"]:::internalNode
    A --> C["C (Leaf)"]:::leafNode
    B --> D["D (Leaf)"]:::leafNode
    B --> E["E (Leaf)"]:::leafNode

    classDef rootNode fill:#0d47a1,stroke:#82b1ff,stroke-width:2px,color:#ffffff
    classDef internalNode fill:#37474f,stroke:#90a4ae,stroke-width:2px,color:#ffffff
    classDef leafNode fill:#1b5e20,stroke:#81c784,stroke-width:2px,color:#ffffff
```

**Post-order traversal order:** `D -> E -> B -> C -> A`

**Bottom-Up DP Evaluation:**
1. `D (leaf)` -> `dp[D] = base_val`
2. `E (leaf)` -> `dp[E] = base_val`
3. `B (combine D, E)` -> `dp[B] = f(dp[D], dp[E])`
4. `C (leaf)` -> `dp[C] = base_val`
5. `A (combine B, C)` -> `dp[A] = f(dp[B], dp[C])`

**Key invariant:** When computing dp[node], all children's DP values are already computed. No circular dependencies.

---

## CHAPTER 3: MECHANICS & OPERATIONS

### 🔧 Operation 1: Maximum Independent Set

**Problem:** Select subset of nodes such that no two are adjacent (connected by an edge), maximizing total node values.

**State Design:**
```
dp[node][0] = max value of independent set in subtree of node,
              NOT including node itself
dp[node][1] = max value including node
```

**Why two states?** We need to track whether the current node is included because:
- If node is included: children CANNOT be included (they're adjacent to node)
- If node is NOT included: children CAN be included (they're not adjacent to node)

**Transitions:**
```
dp[node][0] = sum of max(dp[child][0], dp[child][1]) for all children
              (node not included, so children can be included or not)

dp[node][1] = node.value + sum of dp[child][0] for all children
              (node included, so children must NOT be included)

Answer: max(dp[root][0], dp[root][1])
```

**Inline Trace: Tree with Values**

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    TA["A (10)"]:::rootNode --> TB["B (5)"]:::internalNode
    TA --> TC["C (3)"]:::leafNode
    TB --> TD["D (2)"]:::leafNode
    TB --> TE["E (4)"]:::leafNode

    classDef rootNode fill:#0d47a1,stroke:#82b1ff,stroke-width:2px,color:#ffffff
    classDef internalNode fill:#37474f,stroke:#90a4ae,stroke-width:2px,color:#ffffff
    classDef leafNode fill:#1b5e20,stroke:#81c784,stroke-width:2px,color:#ffffff
```

| Post-Order Step | Node (Value) | `dp[node][0]` (Exclude Node) | `dp[node][1]` (Include Node) | Reasoning |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `D (2)` | `0` | `2` | Leaf node: either skip (`0`) or take (`2`) |
| 2 | `E (4)` | `0` | `4` | Leaf node: either skip (`0`) or take (`4`) |
| 3 | `B (5)` | `max(0,2) + max(0,4) = 6` | `5 + 0 + 0 = 5` | If `B` is skipped, take best of `D` and `E` (`2 + 4 = 6`); if `B` is taken, skip `D` and `E` |
| 4 | `C (3)` | `0` | `3` | Leaf node: either skip (`0`) or take (`3`) |
| 5 | `A (10)` | `max(6,5) + max(0,3) = 9` | `10 + dp[B][0] + dp[C][0] = 16` | If `A` is taken, `B` and `C` are skipped, so we use `dp[B][0] = 6` (`D + E`) and `dp[C][0] = 0` |

**Answer:** `max(dp[A][0], dp[A][1]) = max(9, 16) = 16` (optimal set: `{A, D, E}` with values `10 + 2 + 4 = 16`).

Time: O(n) | Space: O(n)

---

### 🔧 Operation 2: Tree Diameter via DP

**Problem:** Find the longest path between any two nodes in a tree.

**State Design:**
```
dp[node] = longest path that starts at node and goes DOWN to its subtree
```

**Key insight:** The diameter can pass through any node. For each node, the diameter could be:
- A path entirely in left subtree
- A path entirely in right subtree
- A path that goes UP from left subtree, through node, to right subtree

The third case is when node is the "turning point".

**Transitions:**
```
For each node, compute longest paths going down:
  dp[node] = max(1 + dp[child] for each child)
  
The diameter through this node is:
  diameter_at_node = 1 + dp[leftmost_child] + dp[rightmost_child]
  (if node has 2+ children; adjust for 0-1 children)
  
Answer: max(diameter_at_node for all nodes)
```

**Inline Trace:**

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    D_A["A (dp: 2)"]:::rootNode --> D_B["B (dp: 1, diam: 2)"]:::internalNode
    D_A --> D_C["C (dp: 0)"]:::leafNode
    D_B --> D_D["D (dp: 0)"]:::leafNode
    D_B --> D_E["E (dp: 0)"]:::leafNode

    classDef rootNode fill:#0d47a1,stroke:#82b1ff,stroke-width:2px,color:#ffffff
    classDef internalNode fill:#37474f,stroke:#90a4ae,stroke-width:2px,color:#ffffff
    classDef leafNode fill:#1b5e20,stroke:#81c784,stroke-width:2px,color:#ffffff
```

**Post-Order Evaluation:**
- **Leaves `D, E, C`:** `dp[node] = 0` (leaf has downward path length 0).
- **Node `B`:** `dp[B] = max(1 + 0, 1 + 0) = 1`. Subtree diameter through `B`: `1 + 1 = 2` edges (path `D - B - E`).
- **Node `A`:** `dp[A] = max(1 + 1, 1 + 0) = 2`. Subtree diameter through `A`: `1 + dp[B] + 1 + dp[C] = 1 + 1 + 0 = 2` edges.
- **Overall Diameter:** `2` edges (path `D - B - E`).

Time: `O(N)` | Space: `O(N)`

---

### 🔧 Operation 3: Subtree Computation

**Problem:** For each node, compute sum of values in subtree.

**State Design:**
```
dp[node] = sum of all node values in subtree rooted at node
         (including node itself)
```

**Transitions:**
```
dp[node] = node.value + sum(dp[child] for each child)
```

**This is the simplest tree DP pattern.** It's foundational for more complex problems.

---

### 🔧 Operation 4: Tree Coloring (k Colors)

**Problem:** Color nodes with `k` colors such that parent and child have different colors. Count the number of valid colorings.

**State Design:**
```
dp[node][color] = number of valid colorings of subtree rooted at node
                  where node has the specified color
```

**Transitions:**
```
For each node with color c:
  For each child:
    child can have any color except c
    dp[node][c] *= sum(dp[child][c'] for all c' != c)
```

**Inline Trace:**

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    CA["A"]:::rootNode --> CB["B (Leaf)"]:::leafNode
    CA --> CC["C (Leaf)"]:::leafNode

    classDef rootNode fill:#0d47a1,stroke:#82b1ff,stroke-width:2px,color:#ffffff
    classDef leafNode fill:#1b5e20,stroke:#81c784,stroke-width:2px,color:#ffffff
```

For `k = 2` colors (Red, Blue):
- `dp[B][Red] = 1`, `dp[B][Blue] = 1`
- `dp[C][Red] = 1`, `dp[C][Blue] = 1`
- `dp[A][Red] = dp[B][Blue] * dp[C][Blue] = 1 * 1 = 1` (A=Red, B=Blue, C=Blue)
- `dp[A][Blue] = dp[B][Red] * dp[C][Red] = 1 * 1 = 1` (A=Blue, B=Red, C=Red)
- **Total Valid Colorings:** `1 + 1 = 2`.

Time: `O(N * K)` | Space: `O(N * K)`

---

### 💻 Complete Idiomatic Code: Tree DP (C# & Python)

Below are complete, runnable implementations of **Maximum Independent Set on a Tree** (LeetCode 337 pattern) and **Tree Diameter** using post-order DFS.

#### C# (.NET 8/9)
```csharp
using System;
using System.Collections.Generic;

public sealed class TreeNode
{
    public int Val { get; }
    public List<TreeNode> Children { get; } = new();

    public TreeNode(int val) => Val = val;
}

public static class TreeDpSolver
{
    /// <summary>
    /// Computes the Maximum Independent Set sum on a general tree in O(N) time.
    /// </summary>
    public static int MaxIndependentSet(TreeNode? root)
    {
        if (root is null) return 0;
        var (excludeRoot, includeRoot) = DfsMis(root);
        return Math.Max(excludeRoot, includeRoot);
    }

    private static (int Exclude, int Include) DfsMis(TreeNode node)
    {
        // Base/accumulate: if we include this node, we start with its value.
        // If we exclude this node, we start at 0 and take the best of each child.
        int exclude = 0;
        int include = node.Val;

        foreach (var child in node.Children)
        {
            var (childExclude, childInclude) = DfsMis(child);

            // Node excluded -> children are free to be included or excluded
            exclude += Math.Max(childExclude, childInclude);

            // Node included -> children MUST be excluded to avoid adjacent selection
            include += childExclude;
        }

        return (exclude, include);
    }

    /// <summary>
    /// Computes the Tree Diameter (longest path in edges) in O(N) time.
    /// </summary>
    public static int TreeDiameter(TreeNode? root)
    {
        if (root is null) return 0;
        int maxDiameter = 0;
        DfsHeight(root, ref maxDiameter);
        return maxDiameter;
    }

    private static int DfsHeight(TreeNode node, ref int maxDiameter)
    {
        // Track the top two deepest downward paths from this node's children
        int top1 = 0;
        int top2 = 0;

        foreach (var child in node.Children)
        {
            int branchEdges = 1 + DfsHeight(child, ref maxDiameter);
            if (branchEdges >= top1)
            {
                top2 = top1;
                top1 = branchEdges;
            }
            else if (branchEdges > top2)
            {
                top2 = branchEdges;
            }
        }

        // Longest path turning at this node connects its two deepest child branches
        maxDiameter = Math.Max(maxDiameter, top1 + top2);
        return top1;
    }
}
```

#### Python (3.11+)
```python
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class TreeNode:
    val: int
    children: list["TreeNode"] = field(default_factory=list)


def max_independent_set(root: Optional[TreeNode]) -> int:
    """Computes the Maximum Independent Set sum on a general tree in O(N) time."""
    if root is None:
        return 0

    def dfs(node: TreeNode) -> tuple[int, int]:
        # Returns (exclude_node_best, include_node_best)
        exclude = 0
        include = node.val

        for child in node.children:
            child_exclude, child_include = dfs(child)
            # If node is excluded, children can either be included or excluded
            exclude += max(child_exclude, child_include)
            # If node is included, children must be excluded
            include += child_exclude

        return exclude, include

    return max(dfs(root))


def tree_diameter(root: Optional[TreeNode]) -> int:
    """Computes the Tree Diameter (longest path in edges) in O(N) time."""
    if root is None:
        return 0

    max_diameter = 0

    def dfs_height(node: TreeNode) -> int:
        nonlocal max_diameter
        # Track the two deepest downward edge counts among children
        top1 = 0
        top2 = 0

        for child in node.children:
            branch_edges = 1 + dfs_height(child)
            if branch_edges >= top1:
                top2 = top1
                top1 = branch_edges
            elif branch_edges > top2:
                top2 = branch_edges

        # Path turning through `node` combines the two deepest child branches
        max_diameter = max(max_diameter, top1 + top2)
        return top1

    dfs_height(root)
    return max_diameter
```

---

## CHAPTER 4: REAL SYSTEMS & PERFORMANCE

### Case Study 1: Organizational Hierarchy (LinkedIn)

LinkedIn stores org charts as trees (departments, teams, managers). A common query: "Find the maximum number of non-conflicting people for a task" (e.g., people with no manager-subordinate relationship).

**The Problem (Maximum Independent Set):**
- 50,000 person org chart
- Find max people with no direct manager-subordinate relationships

**Naive approach:** 2^50000 subsets → infeasible

**DP solution:** Tree DP
- Time: O(50,000) = <1ms
- Space: O(50,000) = ~1 MB
- Can run instantly for interactive queries

**Impact:** LinkedIn's org-view APIs use tree DP to compute diverse team recommendations in milliseconds.

---

### Case Study 2: File System Disk Usage (Google Drive)

Google Drive computes "how much disk storage used by this folder" efficiently using tree DP.

**The Problem (Subtree Computation):**
- User has 50,000 files in 10,000 folders (tree structure)
- Need to show "folder size" for UI display

**Naive approach:** For each folder, scan all nested files → O(n²)

**DP solution:** Tree DP with single pass
- Time: O(10,000) = <1ms
- Space: O(10,000) = computed on-the-fly
- Can recompute in real-time as files change

**Implementation:** Google Drive caches `dp[folder]` (subtree size) and invalidates cache up the tree when a file changes. This is tree DP with update propagation.

---

### Case Study 3: DOM Rendering (Chrome/Firefox)

HTML is a tree (DOM tree). Browsers compute "how much vertical space does this element need" using tree DP.

**The Problem (Tree Diameter for Reflow):**
- Webpage has 10,000 DOM nodes
- Need to compute optimal layout boundaries

**Naive approach:** Recompute entire layout → reflow stalls

**DP solution:** Tree DP with memoization
- Time: O(10,000) = <10ms (fast enough for 60 FPS)
- Space: O(10,000) = cached layout values
- Invalidate cache selectively when CSS changes

**Impact:** Browser rendering is fundamentally tree DP. Fast DP = smooth scrolling. Slow DP = janky UX.

---

## CHAPTER 5: INTEGRATION & MASTERY

### Connection to Prior Weeks
- **Week 10 (Basic DP):** Tree DP is DP applied to tree structure; same principles (optimal substructure, overlapping subproblems)
- **Weeks 8-9 (Trees/Graphs):** Understanding tree structure (parent, child, leaf) is prerequisite
- **Week 2-3 (Recursion):** Post-order traversal is recursion applied to trees

### Connection to Future Weeks
- **Day 2 (DAG DP):** DAGs are generalizations of trees; tree DP is a special case
- **Day 3 (Bitmask DP):** Bitmask DP also uses post-order thinking (compute small subsets first)
- **Week 12+ (Advanced):** Complex DP problems often reduce to tree DP on subproblems

### Recognition Framework
Ask yourself: "Does this problem have tree structure?" If yes:
- ✅ Likely solvable with tree DP in O(n) time
- ✅ Define state based on "what's the answer for this subtree?"
- ✅ Combine children's answers at each node

---

### 🏋️ Practice Problems

| Problem | Source | Difficulty | Key Concept |
| :--- | :--- | :--- | :--- |
| House Robber III | LeetCode 337 | 🟡 Medium | Tree DP with two states |
| Diameter of Binary Tree | LeetCode 543 | 🟡 Medium | Tree diameter via DP |
| Maximum Path Sum | LeetCode 124 | 🔴 Hard | Path DP on trees |
| Number of Good Leaf Nodes Pairs | LeetCode 1530 | 🔴 Hard | Complex state tracking |
| Balanced Binary Tree | LeetCode 110 | 🟡 Medium | Simple subtree check |
| Tree DP: Maximum Independent Set | Interview | 🔴 Hard | Full tree DP problem |
| Rerooting Problem | Interview | 🔴 Hard | Advanced: change root |
| Tree Coloring | Interview | 🟡 Medium | Combinatorial DP |

---

### 🎙️ Interview Questions

1. **Q: Define "tree DP" and why it works for trees but not general graphs.**
   - Follow-up: Can you generalize tree DP to DAGs?
   - Follow-up: What breaks if the graph has cycles?

2. **Q: Design DP for maximum independent set. Explain your state and transitions.**
   - Follow-up: How would you reconstruct the actual set, not just the max value?
   - Follow-up: What if node values are negative?

3. **Q: Explain tree diameter DP. Why is it O(n) and not O(n²)?**
   - Follow-up: How would you find the actual longest path?
   - Follow-up: What if the tree is unweighted vs weighted?

4. **Q: Can you solve "maximum path sum" using tree DP?**
   - Follow-up: What's the state definition?
   - Follow-up: How do you avoid counting the same path twice?

---

### ❌ Common Mistakes

1. **Mistake:** Using memoization with wrong base case for leaves
   - **Fix:** For leaves (no children), dp[leaf] should be `leaf.value`, not 0

2. **Mistake:** Forgetting to combine children's answers
   - **Fix:** Always sum/max/combine children's DP values at each node

3. **Mistake:** Computing tree DP top-down without memoization (exponential)
   - **Fix:** Use bottom-up (post-order) or memoization (top-down with caching)

4. **Mistake:** Treating tree DP as top-down (wrong traversal order)
   - **Fix:** Always solve leaves first, then propagate upward

---

# 📅 DAY 2: DP ON DAGS

**Duration:** 120 minutes | **Core Topics:** DAG Structure, Topological Ordering, Longest/Shortest Paths, Critical Path Method

## 🎯 Learning Objectives
- Understand DAGs and why cycles break DP
- Design DP on DAG using topological order
- Apply DP to project scheduling (critical path)
- Recognize DAG patterns in real problems

---

## CHAPTER 1: THE CRISIS — DAG DP in Production

### The Real-World Problem

You're managing a construction project with 100+ tasks:
- Foundation (0 days, blocker for everything)
- Framing (10 days, needs foundation)
- Electrical (8 days, needs framing)
- Drywall (5 days, needs framing and electrical)
- Painting (3 days, needs drywall)
- ... and 95 more tasks

Critical question: **What's the minimum time to complete the project?** (The answer is the critical path—the longest sequence of dependent tasks.)

A naive approach: try all possible orderings. But with 100 tasks, that's 100! permutations—infeasible.

**The elegant insight:** Tasks have **dependencies** but **no cycles** (you can't depend on something that depends on you, or you'd have circular work). This forms a DAG (Directed Acyclic Graph). DAGs enable topological ordering, which enables DP.

This is **DAG DP**, and it's ubiquitous:
- **Project management (critical path):** Construction, software releases, product launches
- **Supply chains:** Raw materials → components → products → distribution
- **Compilation:** Source files depend on headers depend on libraries (no cycles)
- **Data pipelines:** ETL workflows with dependencies
- **Recommendation systems:** Ranking products based on dependencies (price, features, etc.)

---

## CHAPTER 2: BUILDING THE MENTAL MODEL

### The Core Analogy: Factory Assembly Line (Dependency Order)

Imagine a factory making cars. You have stages:
1. **Make engine** (2 days)
2. **Make chassis** (1 day)
3. **Assemble engine + chassis** (3 days, needs both stages 1-2)
4. **Paint** (2 days, needs stage 3)
5. **Detailing** (1 day, needs stage 4)

You can't do stage 3 until stages 1 AND 2 are done. You can't start stage 4 until stage 3 is complete. This order is **topological ordering**.

**DAG DP** solves: "What's the minimum time to complete all stages?" by computing values in topological order.

### 🖼 Visualizing Topological Order

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    F["Foundation (0d)"]:::rootNode --> Fr["Framing (10d)"]:::internalNode
    Fr --> E["Electrical (8d)"]:::internalNode
    Fr --> P["Plumbing (7d)"]:::internalNode
    E --> D["Drywall (5d)"]:::internalNode
    P --> D
    D --> Pa["Paint (3d)"]:::leafNode

    classDef rootNode fill:#0d47a1,stroke:#82b1ff,stroke-width:2px,color:#ffffff
    classDef internalNode fill:#37474f,stroke:#90a4ae,stroke-width:2px,color:#ffffff
    classDef leafNode fill:#1b5e20,stroke:#81c784,stroke-width:2px,color:#ffffff
```

**Topological order:** `Foundation -> Framing -> {Electrical, Plumbing} -> Drywall -> Paint`
*(Note: Electrical and Plumbing can run in parallel after Framing, and both must finish before Drywall.)*

**DP State:**
```
dp[task] = minimum time to reach this task (max of all prerequisites + task duration)
```

**Computation in topological order:**
```
Foundation: dp[F] = 0 + 0 = 0
Framing:    dp[Fr] = 0 + 10 = 10
Elec:       dp[E] = dp[Fr] + 8 = 10 + 8 = 18
Plumb:      dp[P] = dp[Fr] + 7 = 10 + 7 = 17
Drywall:    dp[D] = max(dp[E], dp[P]) + 5 = max(18, 17) + 5 = 23
Paint:      dp[Pa] = dp[D] + 3 = 23 + 3 = 26

Critical path = 26 days (longest path through graph)
```

---

## CHAPTER 3: MECHANICS & OPERATIONS

### 🔧 Operation 1: Longest Path in DAG

**Problem:** Find longest path from source to any sink node.

**Algorithm:**
1. **Topological sort** (O(V + E))
2. **DP in topo order** (O(V + E))

**DP State:**
```
dp[node] = longest path starting at node and going downward
```

**Transitions:**
```
For each node in reverse topological order (from sinks to sources):
  dp[node] = 1 + max(dp[neighbor] for each outgoing neighbor)
  (if node has no outgoing neighbors, dp[node] = 0)

Answer: max(dp[source] or all sources if multiple)
```

**Time:** O(V + E) | **Space:** O(V)

---

### 🔧 Operation 2: Shortest Path in DAG with Negative Weights

**Problem:** Find shortest path from source to sink, allowing negative edge weights.

**Why DAG enables efficiency:** In general graphs with negative weights, Bellman-Ford takes O(VE). In DAGs, we can use topological sort:

```
Algorithm:
1. Topological sort (O(V + E))
2. For each node in topological order:
     For each outgoing edge (u, v):
       dist[v] = min(dist[v], dist[u] + weight(u, v))

Time: O(V + E) instead of O(VE)
```

---

### 🔧 Operation 3: Critical Path Method (CPM)

**Problem:** Given tasks with durations and dependencies, find the minimum time to complete all tasks.

**Insight:** The critical path is the **longest path** in the DAG (longest sequence of dependent tasks).

**Algorithm:**
1. **Forward pass:** Compute earliest start time for each task
   ```
   ES[task] = max(EF[predecessor] for all predecessors)
   EF[task] = ES[task] + duration[task]
   ```

2. **Backward pass:** Compute latest start time (what's the latest we can start without delaying project?)
   ```
   LF[task] = min(LS[successor] for all successors)
   LS[task] = LF[task] - duration[task]
   ```

3. **Slack:** Slack[task] = LS[task] - ES[task]
   - Slack = 0 means critical path (any delay cascades)
   - Slack > 0 means some flexibility

**Inline Trace:**
```
Tasks:
  A: 5 days (no dependency)
  B: 3 days (needs A)
  C: 4 days (needs A)
  D: 2 days (needs B and C)

Forward pass (earliest start/finish):
  A: ES=0, EF=5
  B: ES=5, EF=8 (can start when A finishes)
  C: ES=5, EF=9
  D: ES=max(8,9)=9, EF=11

Backward pass (latest start/finish) - work backward from end:
  Project finishes at 11 (from D)
  
  D: LF=11, LS=11-2=9
  B: LF=LS[D]=9, LS=9-3=6
  C: LF=LS[D]=9, LS=9-4=5
  A: LF=min(LS[B], LS[C])=min(6,5)=5, LS=5-5=0

Slack:
  A: LS-ES=0-0=0 (critical)
  B: 6-5=1 (can delay 1 day)
  C: 5-5=0 (critical)
  D: 9-9=0 (critical)

Critical path: A → C → D (total time = 11 days)
```

---

### 💻 Complete Idiomatic Code: DAG DP / Critical Path (C# & Python)

Below are complete, runnable implementations of **Critical Path (Longest Weighted Path in a DAG)** using Kahn's Topological Sort in `O(V + E)` time.

#### C# (.NET 8/9)
```csharp
using System;
using System.Collections.Generic;

public static class DagDpSolver
{
    /// <summary>
    /// Computes the minimum project completion time (critical path length)
    /// given task durations and directed dependency edges (u -> v means u must finish before v).
    /// Throws InvalidOperationException if a cycle is detected.
    /// </summary>
    public static int CriticalPathDuration(int n, int[] duration, IReadOnlyList<(int U, int V)> dependencies)
    {
        if (n <= 0) return 0;

        var adj = new List<int>[n];
        for (int i = 0; i < n; i++) adj[i] = new List<int>();

        int[] inDegree = new int[n];
        foreach (var (u, v) in dependencies)
        {
            adj[u].Add(v);
            inDegree[v]++;
        }

        // Earliest finish time for each task
        int[] earliestFinish = new int[n];
        var queue = new Queue<int>();

        for (int i = 0; i < n; i++)
        {
            if (inDegree[i] == 0)
            {
                earliestFinish[i] = duration[i];
                queue.Enqueue(i);
            }
        }

        int processed = 0;
        int projectEnd = 0;

        while (queue.Count > 0)
        {
            int u = queue.Dequeue();
            processed++;
            projectEnd = Math.Max(projectEnd, earliestFinish[u]);

            foreach (int v in adj[u])
            {
                // Task v cannot start until all prerequisites u have finished
                earliestFinish[v] = Math.Max(earliestFinish[v], earliestFinish[u] + duration[v]);
                inDegree[v]--;
                if (inDegree[v] == 0)
                {
                    queue.Enqueue(v);
                }
            }
        }

        if (processed != n)
            throw new InvalidOperationException("Cycle detected: graph is not a valid DAG.");

        return projectEnd;
    }
}
```

#### Python (3.11+)
```python
from collections import deque


def critical_path_duration(n: int, duration: list[int], dependencies: list[tuple[int, int]]) -> int:
    """
    Computes the minimum project completion time (critical path length) in O(V + E) time.
    Raises ValueError if the dependency graph contains a cycle.
    """
    if n <= 0:
        return 0

    adj: list[list[int]] = [[] for _ in range(n)]
    in_degree = [0] * n

    for u, v in dependencies:
        adj[u].append(v)
        in_degree[v] += 1

    # Earliest finish time for each task
    earliest_finish = [0] * n
    queue: deque[int] = deque()

    for i in range(n):
        if in_degree[i] == 0:
            earliest_finish[i] = duration[i]
            queue.append(i)

    processed = 0
    project_end = 0

    while queue:
        u = queue.popleft()
        processed += 1
        project_end = max(project_end, earliest_finish[u])

        for v in adj[u]:
            # v can only finish after its slowest prerequisite finishes plus v's own duration
            earliest_finish[v] = max(earliest_finish[v], earliest_finish[u] + duration[v])
            in_degree[v] -= 1
            if in_degree[v] == 0:
                queue.append(v)

    if processed != n:
        raise ValueError("Cycle detected: graph is not a valid DAG.")

    return project_end
```

---

## CHAPTER 4: REAL SYSTEMS & PERFORMANCE

### Case Study 1: npm Dependency Resolution

npm (Node.js package manager) uses DAG DP to resolve dependencies and compute optimal installation order.

**The Problem:**
- Package "react" depends on "react-dom"
- "react-dom" depends on "scheduler"
- etc. (100+ packages with complex dependencies)
- Need to install in correct order, and find conflicts

**DAG DP Solution:**
- Topological sort determines install order
- DP tracks which versions are compatible
- Time: O(packages + dependencies) = O(1000) → <1 second

**Impact:** npm install would take hours without DAG DP. With it, seconds.

---

### Case Study 2: Build Systems (Make, Bazel)

Build systems track file dependencies. "main.cpp depends on header.h, which depends on config.h". This forms a DAG.

**The Problem:**
- Large C++ project: 10,000 files, 50,000 dependencies
- Recompile only what changed
- Find critical path (slowest compilation sequence)

**DAG DP Solution:**
- Topological sort determines compilation order
- DP tracks "when can this file be done compiling?" (critical path)
- Parallel builds: schedule tasks with no slack value on critical path first

**Impact:** Bazel uses DAG DP to parallelize builds. Google's monorepo (45M lines) compiles in hours, not days.

---

### Case Study 3: Data Pipeline Scheduling (Airflow)

Apache Airflow manages data workflows (ETL). Each task depends on others (extract → transform → load).

**The Problem:**
- Data pipeline with 1000+ tasks
- Some tasks take 1 hour, others 5 minutes
- Find critical path (which task delays the entire pipeline?)

**DAG DP Solution:**
- Topological sort from data sources
- Forward/backward passes compute slack
- Prioritize critical path tasks for reliability (SLA)

**Impact:** Airflow users optimize pipelines by targeting critical path. Common optimization: 20% time saved by identifying and optimizing 3-4 critical tasks.

---

## CHAPTER 5: INTEGRATION & MASTERY

### Connection to Prior Weeks
- **Week 10 (Basic DP):** DAG DP is DP applied to DAG; same principles
- **Week 8-9 (Graph Algorithms):** Understanding graphs and traversal is prerequisite
- **Weeks 6-7 (Sorting):** Topological sort uses similar ideas to other sorts

### Connection to Future Weeks
- **Day 3 (Bitmask DP):** Both use "build from small to large" thinking
- **Day 4 (Optimizations):** DAG DP space can be optimized with dimension reduction

---

### 🏋️ Practice Problems

| Problem | Source | Difficulty | Key Concept |
| :--- | :--- | :--- | :--- |
| Topological Sort (Kahn's) | LeetCode 207 | 🟡 Medium | DAG ordering |
| Longest Increasing Path in Matrix | LeetCode 329 | 🔴 Hard | DAG DP on grid |
| Sequence Reconstruction | LeetCode 444 | 🔴 Hard | DAG dependency check |
| Course Schedule | LeetCode 207 | 🟡 Medium | Detect cycles in DAG |
| Minimum Height Trees | LeetCode 310 | 🔴 Hard | DAG DP on special structure |
| Critical Path (CPM) | Interview | 🔴 Hard | Full CPM algorithm |
| Parallel Task Scheduling | Interview | 🔴 Hard | DAG DP with scheduling |

---

### 🎙️ Interview Questions

1. **Q: Explain topological sort. Why is it O(V+E)?**
   - Follow-up: How do you detect cycles during topo sort?
   - Follow-up: Can you modify topo sort to compute DP values in order?

2. **Q: Design longest path in DAG. What's the key insight for efficiency?**
   - Follow-up: What if edges have weights?
   - Follow-up: Why can't you use Dijkstra with negative weights?

3. **Q: Explain the critical path method. Forward and backward passes?**
   - Follow-up: What does "slack" mean and why does it matter?
   - Follow-up: How would you identify tasks to optimize?

---

# 📅 DAY 3: BITMASK & SUBSET DP

**Duration:** 120 minutes | **Core Topics:** Bitmask Representation, TSP, Subset Sum, Independent Set (Small Graphs)

## 🎯 Learning Objectives
- Understand bitmask representation of subsets
- Implement TSP using bitmask DP
- Recognize feasibility boundaries (n ≤ 20)
- Apply optimization techniques (precomputation, pruning)

---

## CHAPTER 1: THE CRISIS — Traveling Salesman Problem

### The Real-World Problem

You're optimizing delivery routes for a logistics company. You have 15 delivery stops and need to find the shortest route that visits all stops exactly once, returning to the depot.

**Naive approach:** Try all orderings. 15! = 1.3 trillion permutations. Even at 1 billion permutations per second, this takes 20+ minutes. Your customers need answers in seconds.

**The elegant insight:** Instead of thinking about **orderings**, think about **states**. At any point, you've visited some subset of stops and are at some stop. There are only 2^15 × 15 = 500K states. DP can solve this in seconds.

This is **bitmask DP**, used for:
- **Delivery route optimization:** TSP variants
- **Airline crew scheduling:** Assign crews to flight sequences
- **Tournament brackets:** All-pairs combinations
- **Graph coloring:** Small graphs with constraints

---

## CHAPTER 2: BUILDING THE MENTAL MODEL

### The Core Analogy: The Party Guest List

Imagine planning a party with 10 friends. Some guests can't both attend (conflicts).

**Naive:** Try all 2^10 = 1024 subsets, check conflicts, pick best. OK for 10.
**Scale to 20 friends:** 2^20 = 1M subsets. Still OK.
**Scale to 30 friends:** 2^30 = 1B subsets. Slow.
**Scale to 40 friends:** 2^40 = 1T subsets. Infeasible.

**Key insight:** Bitmask DP works only for small n (≤ 20, marginal for ≤ 25).

### 🖼 Visualizing Bitmask Representation

For cities `0, 1, 2, 3`, each bit represents whether a city has been visited:

| Bitmask (Binary) | Cities in Subset |
| :--- | :--- |
| `0000` | `{ }` |
| `0001` | `{0}` |
| `0010` | `{1}` |
| `0011` | `{0, 1}` |
| `0100` | `{2}` |
| `1111` | `{0, 1, 2, 3}` (all visited) |

**DP State for TSP:**
```
dp[mask][last] = minimum cost to visit all cities in mask,
                 ending at city last
```

**Transitions:**
```
For each unvisited city next (bit not set in mask):
  dp[mask | (1 << next)][next] = min(dp[mask | (1 << next)][next],
                                      dp[mask][last] + cost[last][next])
```

**Answer:**
```
min(dp[(1 << n) - 1][c] + cost[c][0] for all cities c)
(tour visited all cities and returned to start)
```

---

## CHAPTER 3: MECHANICS & OPERATIONS

### 🔧 Operation 1: TSP with Bitmask DP

**Inline Trace: 4 Cities, Minimize Distance**

```
Distance matrix:
     0  1  2  3
  0 [∞  1  4  5]
  1 [1  ∞  2  6]
  2 [4  2  ∞  1]
  3 [5  6  1  ∞]

Initialize:
  dp[0b0001][0] = 0 (start at city 0)
  All others = ∞

Iteration (order by mask value):

Mask = 0b0001 (only city 0):
  From 0, can go to 1, 2, 3:
    dp[0b0011][1] = 0 + 1 = 1
    dp[0b0101][2] = 0 + 4 = 4
    dp[0b1001][3] = 0 + 5 = 5

Mask = 0b0011 (cities 0, 1):
  From 1, can go to 2, 3:
    dp[0b0111][2] = 1 + 2 = 3
    dp[0b1011][3] = 1 + 6 = 7

Mask = 0b0101 (cities 0, 2):
  From 2, can go to 1, 3:
    dp[0b0111][1] = 4 + 2 = 6 (or min with previous?)
    dp[0b1101][3] = 4 + 1 = 5

Continue...

Final state (all cities):
  Mask = 0b1111 (all 4 cities):
    dp[0b1111][1], dp[0b1111][2], dp[0b1111][3] computed

Return to start (city 0):
  Tour cost = min(dp[0b1111][c] + cost[c][0] for c in {1,2,3})
  
Example:
  dp[0b1111][1] + cost[1][0] = ? + 1
  dp[0b1111][2] + cost[2][0] = ? + 4
  dp[0b1111][3] + cost[3][0] = ? + 5
```

**Time:** O(2^n × n²) | **Space:** O(2^n × n)

---

### 🔧 Operation 2: Subset Sum DP

**Problem:** Count subsets with sum exactly S.

```
DP:
  dp[sum] = number of subsets with this sum

Iteration:
  For each item:
    For sum from S down to item_value:
      dp[sum] += dp[sum - item_value]
      (add item; exclude from backward iteration to avoid double-counting)

Example: Items [2, 3, 5], target = 5
  Initially: dp[0] = 1 (empty subset)
  
  Item 2:
    dp[2] += dp[0] = 1 (subset {2})
  
  Item 3:
    dp[5] += dp[2] = 1 (subset {2, 3})
    dp[3] += dp[0] = 1 (subset {3})
  
  Item 5:
    dp[5] += dp[0] = 1 (subset {5})
  
  Result: dp[5] = 2 (subsets {2,3} and {5})
```

---

### 💻 Complete Idiomatic Code: Bitmask DP — TSP (C# & Python)

Below are complete, runnable implementations of the **Traveling Salesman Problem (TSP)** using Bitmask DP in `O(2^N * N^2)` time.

#### C# (.NET 8/9)
```csharp
using System;

public static class BitmaskDpSolver
{
    private const int Inf = int.MaxValue / 4;

    /// <summary>
    /// Solves the Traveling Salesman Problem starting and ending at city 0.
    /// Returns the minimum tour cost, or -1 if no complete tour exists.
    /// </summary>
    public static int TravelingSalesman(int[][] cost)
    {
        int n = cost.Length;
        if (n == 0) return 0;
        if (n == 1) return cost[0][0];

        int totalMasks = 1 << n;
        int[,] dp = new int[totalMasks, n];

        for (int mask = 0; mask < totalMasks; mask++)
            for (int i = 0; i < n; i++)
                dp[mask, i] = Inf;

        // Base case: start at city 0 with only city 0 visited
        dp[1, 0] = 0;

        for (int mask = 1; mask < totalMasks; mask++)
        {
            for (int last = 0; last < n; last++)
            {
                if ((mask & (1 << last)) == 0 || dp[mask, last] >= Inf)
                    continue;

                for (int next = 0; next < n; next++)
                {
                    // Skip already visited cities or unreachable edges
                    if ((mask & (1 << next)) != 0 || cost[last][next] >= Inf)
                        continue;

                    int nextMask = mask | (1 << next);
                    dp[nextMask, next] = Math.Min(
                        dp[nextMask, next],
                        dp[mask, last] + cost[last][next]);
                }
            }
        }

        int fullMask = totalMasks - 1;
        int bestTour = Inf;

        for (int last = 1; last < n; last++)
        {
            if (dp[fullMask, last] < Inf && cost[last][0] < Inf)
            {
                bestTour = Math.Min(bestTour, dp[fullMask, last] + cost[last][0]);
            }
        }

        return bestTour >= Inf ? -1 : bestTour;
    }
}
```

#### Python (3.11+)
```python
def traveling_salesman(cost: list[list[int]]) -> int:
    """
    Solves the Traveling Salesman Problem starting and ending at city 0
    using Bitmask DP in O(2^N * N^2) time. Returns -1 if no tour exists.
    """
    n = len(cost)
    if n == 0:
        return 0
    if n == 1:
        return cost[0][0]

    inf = 10**12
    total_masks = 1 << n
    dp = [[inf] * n for _ in range(total_masks)]

    # Base case: start at city 0 with only bit 0 set
    dp[1][0] = 0

    for mask in range(1, total_masks):
        for last in range(n):
            if not (mask & (1 << last)) or dp[mask][last] >= inf:
                continue

            for nxt in range(n):
                if (mask & (1 << nxt)) or cost[last][nxt] >= inf:
                    continue

                next_mask = mask | (1 << nxt)
                candidate = dp[mask][last] + cost[last][nxt]
                if candidate < dp[next_mask][nxt]:
                    dp[next_mask][nxt] = candidate

    full_mask = total_masks - 1
    best_tour = min(
        (dp[full_mask][last] + cost[last][0] for last in range(1, n) if cost[last][0] < inf),
        default=inf,
    )
    return -1 if best_tour >= inf else best_tour
```

---

## CHAPTER 4: REAL SYSTEMS & PERFORMANCE

### Case Study 1: Delivery Route Optimization

Companies like DHL, FedEx use TSP variants for route optimization.

**Real scenario:**
- 15 delivery stops per route
- TSP DP finds optimal route in <100ms
- 1000 routes per day = 100 seconds total

**Without DP (naive):**
- 15! = 1.3 trillion permutations per route
- 1000 routes = 1.3E15 operations
- Takes hours (infeasible)

**With DP:**
- 2^15 × 15² = 7.3M states
- 1000 routes = 7.3B operations
- 100 seconds (feasible)

**Impact:** TSP DP enables real-time route optimization for logistics companies, saving fuel costs and delivery times.

---

### Case Study 2: Graph Coloring (VLSI Design)

Chip designers color circuit nodes such that no two connected nodes share a color (limited registers).

**Real scenario:**
- 15-20 nodes in critical circuit section
- Find optimal coloring with k colors

**DP solution:**
- Enumerate all 2^n subsets
- Check if subset is valid independent set
- Use this to compute optimal k-coloring

**Time:** 2^20 subsets = 1M, feasible

---

## CHAPTER 5: INTEGRATION & MASTERY

### 🏋️ Practice Problems

| Problem | Source | Difficulty | Key Concept |
| :--- | :--- | :--- | :--- |
| Traveling Salesman (TSP) | LeetCode 943 (variant) | 🔴 Hard | Classic bitmask DP |
| Optimal Assignment | LeetCode 1947 | 🔴 Hard | Bitmask + assignment |
| Partition to K Equal Subsets | LeetCode 698 | 🔴 Hard | Subset enumeration |
| Maximum Weight Independent Set | Interview | 🔴 Hard | Bitmask validity check |
| Distinct Subsequences | LeetCode 115 | 🔴 Hard | DP without bitmask (for comparison) |

---

# 📅 DAY 4: STATE COMPRESSION & OPTIMIZATIONS [OPTIONAL]

**Duration:** 90 minutes | **Core Topics:** Sliding Window, Dimension Reduction, Memoization vs Tabulation, Pruning

## 🎯 Learning Objectives
- Reduce DP space from O(state_space) to O(necessary_state)
- Choose between memoization and tabulation
- Apply pruning to exponential search

---

## CHAPTER 1: THE CRISIS — Memory Bottleneck

### Real-World Problem

You're building a trading system optimizing portfolios with:
- 10,000 time periods
- 1,000 assets

**Naive DP:**
```
dp[time][asset][position] = optimal value
Space: 10,000 × 1,000 × 100 = 1 billion states × 8 bytes = 8 GB
```

Your servers have 64 GB shared across 1000 traders. A single computation can't use 8 GB.

**Optimization:**
```
Key insight: At time t, you only need values from time t-1.
  dp[position] = current time's optimal
  dp_prev[position] = previous time's optimal

Space: 1,000 × 100 = 100K states = 800 KB (1000× reduction!)
```

This is **state compression**—eliminating unnecessary dimensions.

---

## CHAPTER 2: OPTIMIZATION TECHNIQUES

### 🔧 Technique 1: Sliding Window (2D → 1D)

```
Problem: Coin change
  dp[coin][amount] = min coins to make amount using coins[0..coin]
  Space: O(n_coins × target) = O(100 × 1,000,000) = 100M integers
  
Compression:
  dp[amount] = min coins to make amount (iterate coins)
  For each coin, update dp from high to low (no overwrite)
  Space: O(target) = 1M integers (100× reduction)
  
Time unchanged: O(n_coins × target) = O(100 × 1,000,000)
```

---

### 🔧 Technique 2: Dimension Reduction (3D → 2D)

```
Problem: Unbounded knapsack with item limits
  dp[item][capacity][count] = max value
  Space: O(n × W × max_count)
  
Optimization:
  Process items sequentially
  For each item, update dp[capacity] with all possible counts
  Space: O(W) for one item at a time
  
Benefit: W might be 1M, but n × W × count could be 100B
```

---

### 🔧 Technique 3: Memoization vs Tabulation

**Memoization (Top-Down):**
```
Pros:
  - Compute only reachable states
  - Space: O(reachable_states) << O(total_states)
  
Cons:
  - Recursion overhead
  - Hash lookup slower than array
  - Cache misses (random access)
```

**Tabulation (Bottom-Up):**
```
Pros:
  - No recursion overhead
  - Array access faster than hash
  - Sequential access = cache-friendly
  
Cons:
  - Compute all states (even unreachable)
  - Space: O(total_states)
```

**Decision:** If state space is sparse, memoization. If dense, tabulation.

---

### 🔧 Technique 4: Pruning (Branch-and-Bound)

```
Example: 0/1 Knapsack with pruning

Best approach:
  current_best = 0
  
  def explore(item, remaining_capacity, current_value):
    if current_value + upper_bound(item, capacity) <= current_best:
      return  # Prune: can't improve
    
    if item == n:
      current_best = max(current_best, current_value)
      return
    
    # Try including item
    if weight[item] <= remaining_capacity:
      explore(item+1, remaining_capacity - weight[item], 
              current_value + value[item])
    
    # Try excluding item
    explore(item+1, remaining_capacity, current_value)
  
Upper bound: Assume we can fractionally fill remaining capacity
  upper = current_value + (remaining_capacity / best_value_per_weight)
  
Effect:
  Worst case: still O(2^n)
  Best case: O(n) with tight bounds
  Average: 10-50× speedup
```

---

### 💻 Complete Idiomatic Code: 1D State-Compressed DP (C# & Python)

Below are complete, runnable implementations of **Space-Compressed Subset Sum / Coin Change** reducing 2D `O(N * Target)` space down to `O(Target)`.

#### C# (.NET 8/9)
```csharp
using System;

public static class SpaceCompressedDp
{
    /// <summary>
    /// Counts the number of subsets summing to `target` using O(target) space.
    /// Iterates backward over sums to ensure each item is used at most once (0/1 Knapsack).
    /// </summary>
    public static int CountSubsetsWithSum(int[] nums, int target)
    {
        if (target < 0) return 0;

        int[] dp = new int[target + 1];
        dp[0] = 1; // One way to form sum 0: empty subset

        foreach (int num in nums)
        {
            if (num < 0 || num > target) continue;

            // Backward iteration prevents reusing `num` multiple times in the same pass
            for (int s = target; s >= num; s--)
            {
                dp[s] += dp[s - num];
            }
        }

        return dp[target];
    }

    /// <summary>
    /// Minimum coins to make `amount` (Unbounded Knapsack) using O(amount) space.
    /// Iterates forward over sums to allow unlimited reuse of each coin.
    /// </summary>
    public static int MinCoins(int[] coins, int amount)
    {
        if (amount < 0) return -1;
        int inf = amount + 1;
        int[] dp = new int[amount + 1];
        Array.Fill(dp, inf);
        dp[0] = 0;

        foreach (int coin in coins)
        {
            if (coin <= 0) continue;

            // Forward iteration allows reusing the same coin multiple times
            for (int a = coin; a <= amount; a++)
            {
                dp[a] = Math.Min(dp[a], dp[a - coin] + 1);
            }
        }

        return dp[amount] > amount ? -1 : dp[amount];
    }
}
```

#### Python (3.11+)
```python
def count_subsets_with_sum(nums: list[int], target: int) -> int:
    """
    Counts subsets summing to `target` in O(target) space.
    Backward iteration ensures each item is used at most once.
    """
    if target < 0:
        return 0

    dp = [0] * (target + 1)
    dp[0] = 1  # Empty subset

    for num in nums:
        if num < 0 or num > target:
            continue
        # Iterate backward so dp[s - num] reflects the previous item's state
        for s in range(target, num - 1, -1):
            dp[s] += dp[s - num]

    return dp[target]


def min_coins(coins: list[int], amount: int) -> int:
    """
    Minimum coins to make `amount` in O(amount) space.
    Forward iteration allows unlimited reuse of each coin.
    """
    if amount < 0:
        return -1

    inf = amount + 1
    dp = [inf] * (amount + 1)
    dp[0] = 0

    for coin in coins:
        if coin <= 0:
            continue
        # Iterate forward so a coin can build upon itself
        for a in range(coin, amount + 1):
            dp[a] = min(dp[a], dp[a - coin] + 1)

    return -1 if dp[amount] > amount else dp[amount]
```

---

## CHAPTER 3: REAL SYSTEMS

### Case Study: Machine Learning (Gradient Checkpointing)

Training neural networks requires storing intermediate activations for backpropagation.

**Naive approach:**
```
Store all activations across 1000 layers × 32 batch size
Space: 1000 × 32 × (layer_size) = terabytes
```

**Optimization (gradient checkpointing):**
```
Store only activations at checkpoint layers (every 100 layers)
Recompute intermediate layers during backprop
Space: (1000/100) × 32 × layer_size = hundreds of GB

Trade-off:
  Space: 100× reduction
  Time: 10-20% slowdown (recomputation cost)
  Worth it: Enables training on single GPU
```

---

# 📅 DAY 5: MIXED DP PROBLEMS [OPTIONAL]

**Duration:** 90 minutes | **Core Topics:** Recognition Framework, Multi-Concept Problems, Problem-Solving Strategy

## 🎯 Learning Objectives
- Recognize DP problems despite disguised language
- Combine DP with other algorithms (greedy, binary search)
- Develop problem-solving intuition
- Design DP solutions under time pressure

---

## CHAPTER 1: THE RECOGNITION FRAMEWORK

### Three Key Questions

**Question 1: Overlapping Subproblems?**
- Will the same subproblem be computed multiple times?
- Fibonacci: YES (compute F(3) twice in F(5))
- LIS: YES (naively, compute LIS(i) for all i)

**Question 2: Optimal Substructure?**
- Can optimal solution be built from optimal subproblems?
- Shortest path: YES (optimal path uses optimal sub-paths)
- Longest simple path: NO (longest path to A doesn't help longest from A)

**Question 3: Reasonable State Space?**
- How many unique subproblems?
- Fibonacci(n): n subproblems → Reasonable
- All orderings of n items: n! subproblems → Unreasonable

**If all three YES: DP likely solves it efficiently.**

---

## CHAPTER 2: PROBLEM TAXONOMY

### Six DP Problem Classes

```
1. OPTIMIZATION (maximize/minimize)
   - Longest increasing subsequence
   - Minimum edit distance
   - Maximum sum rectangle
   → State: position or configuration
   → Transition: extend or exclude

2. COUNTING (count ways/configs)
   - Paths in grid
   - Distinct subsequences
   → State: position or subset
   → Transition: sum counts

3. DECISION (feasibility)
   - Can we make sum S?
   - Can we partition equally?
   → State: partial solution
   → Transition: feasible moves

4. ORDERING (sequence with constraints)
   - Matrix chain multiplication
   - Burst balloons
   → State: interval [i,j]
   → Transition: split point

5. GRAPH (paths, substructures)
   - Shortest path in DAG
   - TSP
   → State: (position, visited)
   → Transition: valid moves

6. HYBRID (multi-concept)
   - DP + greedy
   - DP + binary search
   → Recognize sub-problem class
   → Apply technique to each part
```

---

## CHAPTER 3: THE FIVE-STEP STRATEGY

**Use under time pressure (interviews, competitions):**

**Step 1: Recognize Subproblems (1-2 min)**
- What's a simpler version of this problem?
- Write it down explicitly

**Step 2: Define State (1-2 min)**
- Write: "dp[...] = [what does it represent?]"
- Be precise, not generic

**Step 3: Base Cases (1 min)**
- What's the answer for simplest inputs?
- Verify they're correct

**Step 4: Transitions (2-3 min)**
- How to compute state from previous states?
- Write recurrence relation
- Check every state is reachable

**Step 5: Implement & Verify (5-10 min)**
- Code (bottom-up preferred)
- Test on small example
- Optimize space if time permits

**Total: 10-20 minutes (manageable for interviews)**

---

## CHAPTER 4: INTEGRATION & MASTERY

### Building Intuition

Intuition comes from **exposure**, not tricks:
- 50 DP problems → recognize patterns
- 100 DP problems → state design is natural
- 200 DP problems → problem-solving is instinctive

**To accelerate:**
1. **Solve diverse problems** (different problem classes)
2. **Categorize as you solve** ("this is path-counting DP")
3. **Analyze failures** (why did this approach fail?)
4. **Discuss with others** (alternative solutions teach flexibility)

### Mastery Progression

```
Level 1: Recognizer (Weeks 10-11 end)
  - Can solve standard DP problems
  - Takes 30-45 minutes for medium problems
  
Level 2: Designer (Weeks 12-13 with practice)
  - Design DP for novel problems
  - Takes 15-20 minutes
  
Level 3: Optimizer (Weeks 13-14)
  - Optimize space/time
  - Takes 10-15 minutes
  
Level 4: Master (Weeks 15+ with breadth)
  - Combine DP with other algorithms
  - Takes 5-10 minutes
  - Can teach others
```

---

## 🎙️ Interview Questions (Mixed-Concept)

1. **Q: Walk me through your approach to solving an unfamiliar DP problem.**
   - Follow-up: How do you verify correctness?
   - Follow-up: How do you optimize space?

2. **Q: When would you use greedy instead of DP?**
   - Follow-up: Give examples where greedy is optimal
   - Follow-up: How do you verify greedy correctness?

3. **Q: Combine DP with binary search. When is this useful?**

4. **Q: Design DP for [novel problem]. Assume 30 minutes.**

---
## 📊 WEEK 11 SUMMARY

### Mastery Checklist

By end of Week 11, you should:

- ✅ **Tree DP:** Solve independent set, diameter, coloring in O(n)
- ✅ **DAG DP:** Use topological sort for longest paths and critical paths
- ✅ **Bitmask DP:** TSP and subset problems for n ≤ 20
- ✅ **Optimizations:** Apply sliding window, pruning, memoization
- ✅ **Recognition:** Identify DP problems from problem language
- ✅ **Integration:** Connect DP to real production systems
- ✅ **Problem-Solving:** 5-step strategy under time pressure

---

### Complexity Reference

| Technique | Time | Space | Feasible |
| :--- | :--- | :--- | :--- |
| Tree DP | O(n) | O(n) | Yes |
| DAG DP | O(V + E) | O(V) | Yes |
| Bitmask DP | O(2^n × n²) | O(2^n × n) | n ≤ 20 |
| With pruning | O(c × 2^n × n²) | O(2^n × n) | c << 1, n ≤ 20 |
| Optimized | O(same) | O(n) or O(W) | Yes |

---

### Key Insights

1. **DP is structural, not magical.** If you understand optimal substructure, everything flows from that.

2. **Recognition matters more than implementation.** Once you see the DP, coding is straightforward.

3. **Trade-offs are real.** Space compression, pruning, memoization all have costs. Choose based on constraints.

4. **Real systems use DP everywhere.** From compilers to databases to logistics, DP is fundamental.

5. **Intuition builds gradually.** Solve many problems before intuition kicks in.

---

## 📚 EXTERNAL RESOURCES

**Books:**
- "Algorithm Design Manual" by Skiena (chapters on DP)
- "Competitive Programming" by Halim & Halim (extensive DP problems)

**Online:**
- Codeforces DP blog
- LeetCode DP tag (500+ problems)
- TopCoder DP tutorials

**Practice:**
- Solve 50+ DP problems across all categories
- Categorize each problem (optimization, counting, decision, etc.)
- Time yourself and track improvement

---

## 🎯 WHAT COMES NEXT

After Week 11, you're ready for:
- **Weeks 12-14:** Advanced algorithms (approximation, greedy, metaheuristics)
- **Week 15:** Complexity theory and NP-hardness (understand DP's limits)
- **Week 16:** Competitive programming (apply everything at speed)
- **Week 17+:** Specialized topics (game theory, advanced optimization)

---

**WEEK 11 COMPLETE** ✅

**Total Content:** 5 days (Core Days 1–3 + Optional Days 4–5)  
**Visuals:** Mermaid diagrams, structured trace tables, and complete C# & Python implementations  
**Practice:** 40+ problems across difficulty levels  
**Integration:** Real systems, production scenarios, mastery progression

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
