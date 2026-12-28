# 12. Tree Traversal Mastery Guide

**Goal:** Master traversal and navigation across tree variants (binary, BST, N-ary, tries, implicit/array trees, and rooted trees from edges) with rock-solid invariants, interview-ready communication, and production-grade C# and Python code.

---

## 1. Quick Revision Summary

| Level | Topic | Mental Model | Pointer State / Invariant | Drill Problems |
|---|---|---|---|---|
| **1** | **Recursive DFS Basics** | Delegate subtree work to trusted assistants and combine their answers. | `root`: Current valid sub-problem. Invariant: Every call returns the complete subtree answer. | LC 144, LC 94, LC 145, LC 104 |
| **2** | **Representations (Pointers vs. Arrays)** | Same family tree, two storage layouts: object references or contiguous array math. | Pointer `node` or index `i`; Left `2i + 1`, Right `2i + 2` with `i < n` bounds check. | LC 226, LC 114 |
| **3** | **Iterative DFS & BFS Waves** | Stand at the edge of a ripple (BFS queue wave) or keep your own bookmark stack (DFS). | Snapshot `level_size = len(queue)` before looping so waves never mix. | LC 102, LC 103, LC 199 |
| **4** | **Path & Coordinate Traversals** | Carry a backpack of breadcrumbs down a path, or plot nodes on a 2D `(row, col)` map. | Add before recursing, pop on return (backtrack). Left is `(r + 1, c - 1)`, Right is `(r + 1, c + 1)`. | LC 112, LC 113, LC 314 |
| **5** | **Advanced Control & Tree DP** | Report one clean metric up to your boss (local return) while updating a shared scoreboard (global state). | `dfs(node)` returns single-branch state; global tracker captures forked paths. | LC 543, LC 236, LC 124, LC 99 |
| **Appx** | **Graphs, Serialization & Tries** | Walk an undirected tree without turning back (`neighbor != parent`), encode nulls with `#`, or branch by character. | `child != parent` prevents cycles; `#` sentinel disambiguates null children. | LC 208, LC 834, LC 297 |

---

## 2. Pattern Selection & Complexity Reference

When you see a tree problem in an interview, use the decision tree below to pick the right traversal family before writing any code.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start["🌳 Tree Problem"] --> Q1{"Need level-by-level<br/>or shortest path?"}
    Q1 -->|"Yes"| BFS["🌊 BFS Queue Waves<br/>(Level Order / Right View)"]
    Q1 -->|"No"| Q2{"Need root-to-leaf<br/>paths or coordinates?"}
    Q2 -->|"Yes"| Path["🧭 DFS + Backtracking<br/>or (row, col) Grid"]
    Q2 -->|"No"| Q3{"Need subtree info<br/>or global max/LCA?"}
    Q3 -->|"Yes"| DP["🔴 Bottom-Up Tree DP<br/>(Local Return + Global State)"]
    Q3 -->|"No"| DFS["🟢 Standard DFS<br/>(Pre / In / Postorder)"]

    style Start fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style BFS fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Path fill:#f3e5f5,stroke:#8e24aa,color:#4a148c
    style DP fill:#ffebee,stroke:#c62828,color:#b71c1c
    style DFS fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

### Explicit Time & Space Complexity Overview

In tree interviews, always separate **Auxiliary Space** (the call stack, queue, or working buffer) from **Output Space** (the result structure you return). Here `N` is the number of nodes, `H` is the tree height (`O(log N)` for a balanced tree, `O(N)` for a skewed tree), and `W` is the maximum width of any level (up to `N / 2` in a complete binary tree).

| Traversal Pattern | Time Complexity | Auxiliary Space | Output Space |
|---|---|---|---|
| **Recursive DFS (Sum / Validate BST)** | `O(N)` (visits every node once) | `O(H)` (recursion call stack) | `O(1)` (single scalar or boolean) |
| **Implicit Array Tree Navigation** | `O(1)` per parent/child jump; `O(N)` full scan | `O(1)` (index arithmetic only) | `O(1)` (or `O(N)` if returning traversal list) |
| **BFS Queue Waves (Level Order)** | `O(N)` (each node enqueued/dequeued once) | `O(W)` (up to `O(N)` at deepest level) | `O(N)` (nested list of all node values) |
| **Iterative DFS (Explicit Stack)** | `O(N)` (each node pushed/popped once) | `O(H)` (explicit stack of ancestors) | `O(N)` (list of visited node values) |
| **Path Backtracking (Path Sum II)** | `O(N * H)` worst case (copying valid paths) | `O(H)` (recursion stack + `current_path`) | `O(N * H)` (up to `O(N)` paths of length `H`) |
| **Coordinate Traversal (Vertical Order)** | `O(N)` with BFS + min/max column tracking | `O(N)` (queue + column map) | `O(N)` (grouped node values) |
| **Tree DP & LCA (Diameter / LCA)** | `O(N)` (single post-order pass) | `O(H)` (recursion call stack) | `O(1)` (single integer or node reference) |
| **Graph DFS / Serialization / Trie** | `O(N)` (tree/serialization) or `O(L)` (Trie word length `L`) | `O(N)` (adjacency list / Trie nodes) | `O(N)` (serialized string / distance array) |

---

## Level 1: 🟢 Recursive DFS Basics

### Clarifying Questions & Bounds
Before coding any recursive DFS or BST problem, lock down these contracts with your interviewer:
- **Empty & Single-Node Trees:** Can `root` be `null`? What should we return for an empty tree (`0`, `true`, `[]`)?
- **Value Ranges & Overflow:** Can node values be negative, zero, or near `int.MinValue` / `int.MaxValue`? (In BST validation, `int.MinValue` or `int.MaxValue` as node values will break `int` sentinel bounds unless you use `long` or nullable bounds.)
- **Duplicates in BST:** Does the BST allow duplicates, or is it strictly `left < root < right`?
- **Tree Height & Stack Depth:** Could `N` reach `10^5` in a completely skewed chain? (In C#, deep recursion can overflow the default stack around ~10,000 frames, so mention iterative DFS as a production fallback.)

### Mental Model & Invariants
Think of recursive DFS as delegating work to trusted assistants: you stand at `node` (the root of the current valid subtree), ask your left and right children to solve their subtrees completely, and combine their answers. You never peek two levels down or micro-manage grandchildren. The **invariant** is that every recursive call returns the complete, accurate result for the entire subtree rooted at `node`, assuming its children do the same.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    N1["1 (Root)<br/>Pre: 1st | In: 2nd | Post: 3rd"] --> N2["2 (Left)<br/>Leaf"]
    N1 --> N3["3 (Right)<br/>Leaf"]

    style N1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style N2 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style N3 fill:#e1f5fe,stroke:#0288d1,color:#01579b
```

### Naive -> Bottleneck -> Pattern Pivot -> Visual Proof (BST Validation)
- **Naive Approach:** For every node, check `node.left.val < node.val < node.right.val`. Or, for each node, scan its entire left subtree to find the max and its entire right subtree to find the min.
- **Computational Bottleneck:** Checking only immediate children is **wrong** because a node deep in the left-right subtree (for example, `5 -> 1` and `5 -> 4 -> (3, 6)` where `6` sits in `5`'s right subtree—or `10 -> (5, 15)` where `15` has left child `6`, which is `< 10`) violates the global BST rule even though `6 < 15` locally. Scanning the full subtree at every node fixes correctness but degrades time complexity to `O(N^2)` on skewed trees.
- **Pattern Pivot:** Instead of pulling min/max values *up* repeatedly, push valid `(low, high)` bounds *down* from the root in a single top-down pass. Every step left tightens the ceiling (`high = node.val`), and every step right raises the floor (`low = node.val`).
- **How to Recognize This Pattern:** Look for cues like *"every node in the left subtree"*, *"validate a global property at every node"*, or *"aggregate subtree totals"*.

### What to Say Out Loud
> "I'll solve this in a single `O(N)` recursive pass. Rather than checking only immediate children—which misses a deep descendant violating an ancestor's bound—I'll pass a valid `(low, high)` interval down the recursion. Using `long` bounds in C# (or `-inf` / `+inf` in Python) safely handles edge cases where a node's value equals `int.MinValue` or `int.MaxValue`."

### Edge-Case Dry Run (BST Validation)
Let's trace `root = [10, 5, 15, null, null, 6, 20]` (invalid BST because `6` is in the right subtree of `10`) plus empty and single-node edge cases:

| Case / Step | Node | Bounds `(low, high)` | Check `low < val < high` | Action / Return |
|---|---|---|---|---|
| **Edge: Empty** | `null` | `(-inf, +inf)` | Base case | Return `true` |
| **Edge: Single** | `10` | `(-inf, +inf)` | `-inf < 10 < +inf` (Pass) | Children `null` -> Return `true` |
| **Step 1** | `10` | `(-inf, +inf)` | `-inf < 10 < +inf` (Pass) | Recurse Left `(5)` and Right `(15)` |
| **Step 2** | `5` | `(-inf, 10)` | `-inf < 5 < 10` (Pass) | Both children `null` -> Return `true` |
| **Step 3** | `15` | `(10, +inf)` | `10 < 15 < +inf` (Pass) | Recurse Left `(6)` with `(10, 15)` |
| **Step 4** | `6` | `(10, 15)` | `10 < 6 < 15` (**Fail!**) | Immediately return `false` up the stack |

### Code Snippets
Problem: Calculate the sum of all node values in a binary tree using recursive depth-first search.
```python
def dfs(node):
    # Base case: an empty subtree contributes 0 to the total sum.
    if not node:
        return 0
    # Trust the recursion to return the complete sum of each child subtree.
    left_val = dfs(node.left)
    right_val = dfs(node.right)
    # Post-order aggregation: combine left, right, and current node value.
    return left_val + right_val + node.val
```
```csharp
public int DFS(TreeNode? node) {
    // Base case: an empty subtree contributes 0 to the total sum.
    if (node == null) return 0;
    // Trust the recursion to return the complete sum of each child subtree.
    int leftVal = DFS(node.left);
    int rightVal = DFS(node.right);
    // Post-order aggregation: combine left, right, and current node value.
    return leftVal + rightVal + node.val;
}
```

Problem: Validate whether a binary tree is a valid Binary Search Tree (BST) using bounds propagation.
```python
def is_valid_bst(root: TreeNode | None) -> bool:
    def validate(node: TreeNode | None, low: float, high: float) -> bool:
        # Base case: an empty subtree satisfies any valid interval.
        if not node:
            return True
        # Strict inequality rejects duplicates and out-of-range ancestors.
        if not (low < node.val < high):
            return False
        # Going left tightens the upper bound; going right raises the lower bound.
        return (
            validate(node.left, low, node.val)
            and validate(node.right, node.val, high)
        )

    return validate(root, float("-inf"), float("inf"))
```
```csharp
public bool IsValidBST(TreeNode? root) {
    // Use long bounds so int.MinValue / int.MaxValue node values do not collide with sentinels.
    return Validate(root, long.MinValue, long.MaxValue);
}

private bool Validate(TreeNode? node, long low, long high) {
    // Base case: an empty subtree satisfies any valid interval.
    if (node == null) return true;
    // Strict inequality rejects duplicates and out-of-range ancestors.
    if (node.val <= low || node.val >= high) return false;
    // Going left tightens the upper bound; going right raises the lower bound.
    return Validate(node.left, low, node.val) && Validate(node.right, node.val, high);
}
```

### Complexity Analysis (Recursive DFS & BST Validation)
- **Time Complexity:** `O(N)` — Every node in the tree is visited at most once, and each visit performs `O(1)` comparison and arithmetic work.
- **Auxiliary Space:** `O(H)` — Driven by the recursion call stack, where `H` is the height of the tree (`O(log N)` for a balanced tree, `O(N)` for a completely skewed tree).
- **Output Space:** `O(1)` — Both subtree sum and BST validation return a single primitive value without allocating extra collections.

### ⚠️ Gotchas & Pitfalls
- **Null Node Crash:** Failing to handle `if not node:` as the base case leads to Null Reference Exceptions when traversing leaves.
- **32-bit Sentinel Trap:** Using `int.MinValue` / `int.MaxValue` as initial BST bounds fails when the tree legitimately contains `-2147483648` or `2147483647`.
- **Lost Returns:** Forgetting to `return` the recursive call's result to the parent, returning `None`/`null` by mistake.

### Drill Problems
- **Easy:** [LeetCode 144: Binary Tree Preorder Traversal](https://leetcode.com/problems/binary-tree-preorder-traversal/), [LeetCode 94: Binary Tree Inorder Traversal](https://leetcode.com/problems/binary-tree-inorder-traversal/), [LeetCode 145: Binary Tree Postorder Traversal](https://leetcode.com/problems/binary-tree-postorder-traversal/)
- **Medium:** [LeetCode 104: Maximum Depth of Binary Tree](https://leetcode.com/problems/maximum-depth-of-binary-tree/)

---

## Level 2: 🔵 Representations (Pointers vs. Arrays)

### Clarifying Questions & Bounds
- **Indexing Convention:** Is the array representation 0-indexed (`2i + 1`, `2i + 2`) or 1-indexed (`2i`, `2i + 1`) like many textbook heaps?
- **Missing Nodes / Null Placeholders:** Does the array represent a *complete* binary tree (like a binary heap with no gaps), or a sparse tree with `null` / `None` placeholders?
- **Bounds & Integer Overflow:** Can `2 * i + 2` overflow 32-bit integers if `i` is near `int.MaxValue / 2`? (Usually `N <= 10^5`, so `int` is safe, but always guard `idx < n` before indexing.)

### Mental Model & Invariants
Think of pointer-based trees and array-based trees as two ways of storing the exact same family tree. In a pointer tree, each person holds the phone numbers of their left and right children (`node.left`, `node.right`). In an array tree, everyone sits in numbered stadium seats: seat `0` is the root, and from any seat `i`, you can find your left child at `2i + 1`, your right child at `2i + 2`, and your parent at `(i - 1) // 2` without storing a single pointer. The **invariant** is simple: every computed index must stay strictly inside `[0, n - 1]` (and skip `null` sentinels if the tree is sparse).

### Naive -> Bottleneck -> Pattern Pivot -> Visual Proof
- **Naive Approach:** Whenever you receive a level-order array (like LeetCode's serialized input `[1, 2, 3, null, 4]`), people often build an entire `TreeNode` object graph in memory before traversing it.
- **Computational Bottleneck:** Allocating `N` heap objects with left/right pointer fields wastes memory and hurts CPU cache locality, especially for complete trees (heaps, segment trees, Fenwick trees) where structure is fixed.
- **Pattern Pivot:** When the tree is complete (or dense), keep it in a flat contiguous array and jump directly with index arithmetic (`2i + 1`, `2i + 2`, `(i - 1) // 2`). You get `O(1)` parent navigation—something pointer trees cannot even do without extra parent pointers—and contiguous cache-friendly scans.
- **How to Recognize This Pattern:** Look for *"complete binary tree"*, *"binary heap"*, *"segment tree"*, or *"find parent/children from flat array"*.

### What to Say Out Loud
> "Because this is a complete (or level-packed) binary tree in a 0-indexed array, I don't need to allocate `TreeNode` objects. From index `i`, left is `2i + 1` and right is `2i + 2`. I'll guard every child jump with `idx < n` and skip `null` entries so we never hit an out-of-bounds error."

### Visual State Transitions (Implicit Array Tree) & Edge-Case Dry Run
Consider `tree = [10, 20, 30, None, 50]` (`n = 5`). Let's trace a Preorder DFS using index arithmetic:

| Step | Index `i` | Value | Left `2i + 1` | Right `2i + 2` | Action / Invariant |
|---|---|---|---|---|---|
| **Edge: Empty** | `-` | `-` | `-` | `-` | `n == 0` -> return `[]` immediately |
| **Step 1** | `0` | `10` | `1` (in bounds) | `2` (in bounds) | Visit `10`, recurse left (`1`) |
| **Step 2** | `1` | `20` | `3` (in bounds) | `4` (in bounds) | Visit `20`, recurse left (`3`) |
| **Step 3** | `3` | `None` | `-` | `-` | Sentinel `None` -> return without recursing |
| **Step 4** | `4` | `50` | `9` (`>= 5` OOB) | `10` (`>= 5` OOB) | Visit `50`, both children out of bounds -> return |
| **Step 5** | `2` | `30` | `5` (`>= 5` OOB) | `6` (`>= 5` OOB) | Visit `30`, both children out of bounds -> return |

Result: `[10, 20, 50, 30]`.

### Code Snippets (Complete Array-Tree Navigation & Traversal)
Problem: Perform Preorder DFS and Level-Order BFS directly on an implicit 0-indexed array-backed binary tree (supporting optional `None`/`null` placeholders), without allocating `TreeNode` objects.
```python
def left_child(i: int) -> int:
    return 2 * i + 1


def right_child(i: int) -> int:
    return 2 * i + 2


def parent(i: int) -> int:
    return (i - 1) // 2


def preorder_array_tree(tree: list[int | None]) -> list[int]:
    n = len(tree)
    result: list[int] = []

    def dfs(i: int) -> None:
        # Guard both array bounds and null placeholders before reading tree[i].
        if i >= n or tree[i] is None:
            return
        result.append(tree[i])
        dfs(left_child(i))
        dfs(right_child(i))

    dfs(0)
    return result


def bfs_array_tree(tree: list[int | None]) -> list[int]:
    # In a flat level-packed array, a linear scan skipping nulls IS level-order BFS.
    return [val for val in tree if val is not None]
```
```csharp
public static int LeftChild(int i) => 2 * i + 1;
public static int RightChild(int i) => 2 * i + 2;
public static int Parent(int i) => (i - 1) / 2;

public List<int> PreorderArrayTree(int?[] tree) {
    var result = new List<int>();
    DFS(tree, 0, result);
    return result;
}

private void DFS(int?[] tree, int i, List<int> result) {
    // Guard both array bounds and null placeholders before reading tree[i].
    if (i >= tree.Length || tree[i] == null) return;

    result.Add(tree[i].Value);
    DFS(tree, LeftChild(i), result);
    DFS(tree, RightChild(i), result);
}

public List<int> BfsArrayTree(int?[] tree) {
    var result = new List<int>();
    // In a flat level-packed array, a linear scan skipping nulls IS level-order BFS.
    foreach (int? val in tree) {
        if (val.HasValue) result.Add(val.Value);
    }
    return result;
}
```

### Complexity Analysis (Implicit Array Tree)
- **Time Complexity:** `O(1)` for any single parent-to-child or child-to-parent index calculation; `O(N)` to traverse all `N` elements in the array.
- **Auxiliary Space:** `O(H)` for recursive DFS on the implicit array (`O(1)` for index math or linear BFS scan).
- **Output Space:** `O(N)` when returning the list of visited node values (`O(1)` for single index queries).

### ⚠️ Gotchas & Pitfalls
- **Out-of-Bounds Errors:** Not explicitly checking `i >= tree.Length` before accessing `tree[i]`.
- **Missing Nodes Mapping:** In implicit array trees, missing nodes still consume indices. Skipping them shifts the entire left/right child math and corrupts the tree structure.
- **0-Index vs. 1-Index Math:** Mixing up equations. 1-indexed math is `2i` and `2i + 1`, whereas 0-indexed math is `2i + 1` and `2i + 2`.

### Drill Problems
- **Easy:** [LeetCode 226: Invert Binary Tree](https://leetcode.com/problems/invert-binary-tree/)
- **Medium:** [LeetCode 114: Flatten Binary Tree to Linked List](https://leetcode.com/problems/flatten-binary-tree-to-linked-list/)

---

## Level 3: 🟠 Iterative DFS & BFS Waves

### Clarifying Questions & Bounds
- **Empty Tree:** If `root == null`, should we return `[]`?
- **Output Format:** Does the interviewer want a flat list, a list of levels (`List<List<int>>`), or only one node per level (like Right Side View)?
- **Traversal Order:** Left-to-right on every level, or alternating zigzag?
- **Memory Constraints:** Can the tree be a wide complete binary tree (`N = 10^5`), where the bottom level holds `~50,000` nodes in the queue at once?

### Mental Model & Invariants
Imagine dropping a pebble into a still pond: each ripple expands outward one ring at a time. In **BFS Waves**, the queue holds the current ring of nodes waiting to be processed. Before you touch any node in the current ring, you count how many nodes are standing in line right now (`level_size = len(queue)`). That snapshot is your **invariant**: as you pop those `level_size` nodes and push their children to the back of the line, the newly arrived children wait behind the fence for the *next* wave so levels never bleed together.

In **Iterative DFS**, you replace the hidden call stack with your own physical bookmark stack—essential when a skewed tree could blow up the recursion stack.

### Naive -> Bottleneck -> Pattern Pivot -> Visual Proof
- **Naive Approach:** To group nodes by depth, someone might run DFS and pass `depth` to insert into a hash map of lists, or process `while queue:` without recording `level_size`.
- **Computational Bottleneck:** Processing `while queue:` without a `level_size` snapshot mixes nodes from depth `d` and depth `d + 1` in the same loop, losing level boundaries. Meanwhile, recursive DFS for shortest-path-to-leaf problems must explore the entire deep left branch before discovering a leaf at depth 1 on the right.
- **Pattern Pivot:** Snapshot `level_size = len(queue)` at the start of every outer `while` iteration. Now the inner `for` loop processes *strictly* one depth level, and the first leaf you hit in BFS is guaranteed to be at minimum depth.
- **How to Recognize This Pattern:** Look for *"level by level"*, *"minimum depth / shortest path"*, *"right/left side view"*, *"zigzag order"*, or *"avoid recursion stack overflow"*.

### What to Say Out Loud
> "Since we need nodes grouped strictly by depth, I'll use a queue for BFS. The key invariant is taking a `levelSize = queue.Count` snapshot at the top of each `while` loop so we only pop nodes belonging to the current wave while enqueuing the next wave's children at the back."

### Visual State Transitions & Edge-Case Dry Run (BFS Wave)
Trace `root = [1, 2, 3, null, 5]` (skewed/sparse tree):

| Step | Queue Content | Wave Size `level_size` | Action / Invariant |
|---|---|---|---|
| **Edge: Empty** | `[]` | `-` | `root == null` -> return `[]` |
| **Edge: Single** | `[1]` | `1` | Pop `1`, no children -> return `[[1]]` |
| **Wave 1** | `[1]` | `1` | Pop `1`, enqueue `2`, `3`. `levels = [[1]]` |
| **Wave 2 (a)** | `[2, 3]` | `2` | Pop `2`, `2.left` is null, enqueue `5`. |
| **Wave 2 (b)** | `[3, 5]` | `2` (1 left in wave) | Pop `3`, no children. Wave 2 ends -> `levels = [[1], [2, 3]]` |
| **Wave 3** | `[5]` | `1` | Pop `5`, no children -> `levels = [[1], [2, 3], [5]]` |

### Code Snippets (BFS Wave & Iterative DFS)
Problem: Traverse a binary tree level-by-level (BFS) to group all node values by their depth.
```python
from collections import deque

def level_order(root: TreeNode | None) -> list[list[int]]:
    # Guard empty tree so we never enqueue None.
    if not root:
        return []

    queue = deque([root])
    levels: list[list[int]] = []

    while queue:
        # INVARIANT: Snapshot the current wave size before adding children for the next wave.
        level_size = len(queue)
        current_level: list[int] = []

        for _ in range(level_size):
            node = queue.popleft()
            current_level.append(node.val)
            if node.left:
                queue.append(node.left)
            if node.right:
                queue.append(node.right)

        levels.append(current_level)

    return levels
```
```csharp
public IList<IList<int>> LevelOrder(TreeNode? root) {
    var res = new List<IList<int>>();
    // Guard empty tree so we never enqueue null.
    if (root == null) return res;

    var queue = new Queue<TreeNode>();
    queue.Enqueue(root);

    while (queue.Count > 0) {
        // INVARIANT: Snapshot the current wave size before adding children for the next wave.
        int levelSize = queue.Count;
        var currentLevel = new List<int>(levelSize);

        for (int i = 0; i < levelSize; i++) {
            var node = queue.Dequeue();
            currentLevel.Add(node.val);
            if (node.left != null) queue.Enqueue(node.left);
            if (node.right != null) queue.Enqueue(node.right);
        }

        res.Add(currentLevel);
    }
    return res;
}
```

Problem: Traverse a binary tree in-order using an explicit stack (Iterative DFS).
```python
def inorder_traversal(root: TreeNode | None) -> list[int]:
    res: list[int] = []
    stack: list[TreeNode] = []
    curr = root

    # Continue while there is an unvisited subtree OR pending ancestors on the stack.
    while curr or stack:
        # Slide all the way down the left spine, bookmarking ancestors.
        while curr:
            stack.append(curr)
            curr = curr.left

        # Pop the leftmost unresolved node (In-Order visit) and pivot to its right subtree.
        curr = stack.pop()
        res.append(curr.val)
        curr = curr.right

    return res
```
```csharp
public IList<int> InorderTraversal(TreeNode? root) {
    var res = new List<int>();
    var stack = new Stack<TreeNode>();
    var curr = root;

    // Continue while there is an unvisited subtree OR pending ancestors on the stack.
    while (curr != null || stack.Count > 0) {
        // Slide all the way down the left spine, bookmarking ancestors.
        while (curr != null) {
            stack.Push(curr);
            curr = curr.left;
        }

        // Pop the leftmost unresolved node (In-Order visit) and pivot to its right subtree.
        curr = stack.Pop();
        res.Add(curr.val);
        curr = curr.right;
    }
    return res;
}
```

### Complexity Analysis (BFS Waves & Iterative DFS)
- **Time Complexity:** `O(N)` — Both BFS and iterative DFS enqueue/push and dequeue/pop each node exactly once.
- **Auxiliary Space:** `O(W)` for BFS (where `W` is the maximum width of the tree, up to `N / 2` = `O(N)` at the bottom level) and `O(H)` for iterative DFS (the explicit stack holds at most `H` ancestor nodes along the current root-to-leaf path).
- **Output Space:** `O(N)` — The returned list stores all `N` node values.

### ⚠️ Gotchas & Pitfalls
- **Snapshot Omission:** Processing `while queue:` without capturing `level_size = len(queue)` first, mixing current and next levels.
- **Infinite Loops with Graphs:** Treating a cyclic graph like a tree without a `visited` set or parent tracking.
- **Queue Memory Bloat:** Queues can hold up to `N / 2` nodes at the deepest level of a balanced tree.

### Drill Problems
- **Medium:** [LeetCode 102: Binary Tree Level Order Traversal](https://leetcode.com/problems/binary-tree-level-order-traversal/), [LeetCode 103: Binary Tree Zigzag Level Order Traversal](https://leetcode.com/problems/binary-tree-zigzag-level-order-traversal/), [LeetCode 199: Binary Tree Right Side View](https://leetcode.com/problems/binary-tree-right-side-view/)

---

## Level 4: 🟣 Path & Coordinate Traversals

### Clarifying Questions & Bounds
- **Root-to-Leaf Definition:** Does a valid path have to end at a true leaf (`left == null && right == null`), or can it stop mid-tree? (A node with only one child is *not* a leaf!)
- **Negative Values:** Can node values or `targetSum` be negative? (If yes, never prune early when `remainingSum < 0`—a negative node further down could bring the sum back to 0!)
- **Coordinate Tie-Breaking:** In Vertical Order Traversal, if two nodes share the exact same `(row, col)`, should they be ordered left-to-right (BFS order) or sorted by value (LeetCode 987)?

### Mental Model & Invariants
There are two classic ways to carry extra context as you walk a tree.
1. **Path Backtracking:** Imagine hiking through a branching trail with a single shared backpack (`current_path`). Every time you step onto a node, you drop its value into your backpack and subtract it from `remaining_sum`. Before you step back up to the parent to try another fork, you **must** take that node back out (`pop()`). Whatever you add on the way down, you remove on the way up.
2. **Coordinate Grid Mapping:** Imagine pinning the root at `(row = 0, col = 0)` on graph paper. Every step to a left child moves down one row and one column left `(row + 1, col - 1)`, and every step to a right child moves down one row and one column right `(row + 1, col + 1)`. Grouping by `col` from `min_col` to `max_col` gives you vertical slices without needing to sort column keys!

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    R["Root (0, 0)<br/>val: 3"] --> L["Left (1, -1)<br/>val: 9"]
    R --> R1["Right (1, +1)<br/>val: 20"]
    R1 --> RL["Left (2, 0)<br/>val: 15"]
    R1 --> RR["Right (2, +2)<br/>val: 7"]

    style R fill:#f3e5f5,stroke:#8e24aa,color:#4a148c
    style L fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style R1 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style RL fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style RR fill:#fff3e0,stroke:#ef6c00,color:#e65100
```

### Naive -> Bottleneck -> Pattern Pivot -> Visual Proof
- **Naive Approach:** For Path Sum II, passing a brand-new copied list `current_path + [node.val]` into every recursive call, or calling `sum(current_path)` at every leaf. For Vertical Order, collecting `(col, row, val)` tuples and sorting all `N` nodes at the end.
- **Computational Bottleneck:** Copying lists at *every* node allocates `O(N * H)` even for non-matching branches, and `sum(current_path)` adds `O(H)` work at leaves. Sorting `(col, row, val)` costs `O(N log N)` when BFS already visits rows in top-to-bottom order.
- **Pattern Pivot:** Mutate a single shared `current_path` buffer with `append`/`pop` backtracking, and pass `remaining_sum - node.val` as an integer parameter so every node check is `O(1)`. For Vertical Order, use BFS with `(node, col)` and track `min_col` / `max_col` so you can read columns out of a hash map in `O(N)` total time.
- **How to Recognize This Pattern:** Look for *"all root-to-leaf paths"*, *"vertical order"*, *"top/bottom view"*, or *"2D grid projection"*.

### What to Say Out Loud
> "For Path Sum II, I'll pass `remainingSum - node.val` down so each leaf check is `O(1)` instead of re-summing the path, and I'll backtrack by popping from one shared `currentPath` list—only deep-copying when a leaf actually matches. For Vertical Order, I'll run BFS with `(node, col)` and track `minCol` and `maxCol` so we preserve top-to-bottom, left-to-right order in `O(N)` without sorting."

### Edge-Case Dry Run (Path Sum II with Negative Values)
Trace `root = [1, -2, 3, 4]`, `target_sum = 3` (note negative value `-2` on the path `1 -> -2 -> 4`):

| Step | Node | `remaining_sum` (after subtracting) | `current_path` | Leaf? | Action / Invariant |
|---|---|---|---|---|---|
| **Edge: Empty** | `null` | `3` | `[]` | `-` | Return immediately -> `[]` |
| **Step 1** | `1` | `3 - 1 = 2` | `[1]` | No | Recurse left (`-2`) |
| **Step 2** | `-2` | `2 - (-2) = 4` | `[1, -2]` | No | Recurse left (`4`) |
| **Step 3** | `4` | `4 - 4 = 0` | `[1, -2, 4]` | **Yes** | `remaining == 0` -> append copy `[1, -2, 4]`, pop `4` |
| **Step 4** | `-2` | `4` | `[1, -2]` | No | Right child `null` -> pop `-2` |
| **Step 5** | `3` | `2 - 3 = -1` | `[1, 3]` | **Yes** | `remaining != 0` -> pop `3`, pop `1` |

Result: `[[1, -2, 4]]`. Notice why we could *not* stop at `-2` even though `1 + (-2) = -1 < 3`: node `4` restored the sum!

### Code Snippets (Backtracking Path & Coordinate Traversal)
Problem 1: Find all root-to-leaf paths where the sum of node values equals `targetSum`, using `O(1)` running `remainingSum` tracking and backtracking.
```python
def path_sum(root: TreeNode | None, target_sum: int) -> list[list[int]]:
    res: list[list[int]] = []
    current_path: list[int] = []

    def backtrack(node: TreeNode | None, remaining: int) -> None:
        if not node:
            return

        # Choose: add current node to the shared path and update remaining target in O(1).
        current_path.append(node.val)
        next_remaining = remaining - node.val

        # Only record a deep copy at a true leaf whose remaining sum hits 0.
        if not node.left and not node.right and next_remaining == 0:
            res.append(list(current_path))
        else:
            backtrack(node.left, next_remaining)
            backtrack(node.right, next_remaining)

        # Un-choose (Backtrack): restore shared path before returning to parent.
        current_path.pop()

    backtrack(root, target_sum)
    return res
```
```csharp
public IList<IList<int>> PathSum(TreeNode? root, int targetSum) {
    var res = new List<IList<int>>();
    var currentPath = new List<int>();
    Backtrack(root, targetSum, currentPath, res);
    return res;
}

private void Backtrack(TreeNode? node, int remaining, List<int> currentPath, List<IList<int>> res) {
    if (node == null) return;

    // Choose: add current node to the shared path and update remaining target in O(1).
    currentPath.Add(node.val);
    int nextRemaining = remaining - node.val;

    // Only record a deep copy at a true leaf whose remaining sum hits 0.
    if (node.left == null && node.right == null && nextRemaining == 0) {
        res.Add(new List<int>(currentPath));
    } else {
        Backtrack(node.left, nextRemaining, currentPath, res);
        Backtrack(node.right, nextRemaining, currentPath, res);
    }

    // Un-choose (Backtrack): restore shared path before returning to parent.
    currentPath.RemoveAt(currentPath.Count - 1);
}
```

Problem 2: Return the vertical order traversal of a binary tree using `(node, col)` BFS coordinates (LeetCode 314).
```python
from collections import defaultdict, deque

def vertical_order(root: TreeNode | None) -> list[list[int]]:
    if not root:
        return []

    col_table: dict[int, list[int]] = defaultdict(list)
    queue = deque([(root, 0)])
    min_col = max_col = 0

    # BFS guarantees top-to-bottom, left-to-right ordering within each column.
    while queue:
        node, col = queue.popleft()
        col_table[col].append(node.val)
        min_col = min(min_col, col)
        max_col = max(max_col, col)

        if node.left:
            queue.append((node.left, col - 1))
        if node.right:
            queue.append((node.right, col + 1))

    # Iterate min_col..max_col directly in O(N) instead of sorting dictionary keys.
    return [col_table[c] for c in range(min_col, max_col + 1)]
```
```csharp
public IList<IList<int>> VerticalOrder(TreeNode? root) {
    var res = new List<IList<int>>();
    if (root == null) return res;

    var colTable = new Dictionary<int, List<int>>();
    var queue = new Queue<(TreeNode node, int col)>();
    queue.Enqueue((root, 0));
    int minCol = 0, maxCol = 0;

    // BFS guarantees top-to-bottom, left-to-right ordering within each column.
    while (queue.Count > 0) {
        var (node, col) = queue.Dequeue();
        if (!colTable.TryGetValue(col, out var list)) {
            list = new List<int>();
            colTable[col] = list;
        }
        list.Add(node.val);
        minCol = Math.Min(minCol, col);
        maxCol = Math.Max(maxCol, col);

        if (node.left != null) queue.Enqueue((node.left, col - 1));
        if (node.right != null) queue.Enqueue((node.right, col + 1));
    }

    // Iterate minCol..maxCol directly in O(N) instead of sorting dictionary keys.
    for (int c = minCol; c <= maxCol; c++) {
        res.Add(colTable[c]);
    }
    return res;
}
```

### Complexity Analysis (Path Backtracking & Coordinate Traversal)
- **Time Complexity:** `O(N * H)` worst case for Path Sum II (copying up to `O(N)` matching paths of length `H`, while `remaining` keeps each node check `O(1)`), and `O(N)` for Vertical Order BFS using `min_col..max_col` bounds.
- **Auxiliary Space:** `O(H)` for Path Sum II (call stack + `current_path`), and `O(N)` for Vertical Order (queue + `col_table`).
- **Output Space:** `O(N * H)` for Path Sum II and `O(N)` for Vertical Order.

### ⚠️ Gotchas & Pitfalls
- **Reference Sharing / Shallow Copy:** Appending `current_path` directly to `res` instead of copying it (`list(current_path)` / `new List<int>(currentPath)`), leaving all stored paths empty after backtracking finishes.
- **Missing Backtrack:** Forgetting to `.pop()` after returning from recursive calls, leaking stale nodes into sibling branches.
- **Negative Columns:** Going left repeatedly produces negative column indices; always use a hash map keyed by `col` rather than a fixed 0-based array.

### Drill Problems
- **Easy:** [LeetCode 112: Path Sum](https://leetcode.com/problems/path-sum/)
- **Medium:** [LeetCode 113: Path Sum II](https://leetcode.com/problems/path-sum-ii/), [LeetCode 314: Binary Tree Vertical Order Traversal](https://leetcode.com/problems/binary-tree-vertical-order-traversal/)

---

## Level 5: 🔴 Advanced Control & Tree DP

### Clarifying Questions & Bounds
- **Empty & Single-Node Trees:** What is the diameter of a single-node tree (`0` edges) vs. an empty tree? What is the max path sum of a single-node tree with value `-3` (`-3`, not `0`)?
- **Negative Node Values:** Can node values be negative in Max Path Sum? (If yes, initialize the global best to `float('-inf')` / `int.MinValue`, and clamp negative child gains with `max(0, gain)`.)
- **LCA Guarantees:** In Lowest Common Ancestor, are `p` and `q` guaranteed to exist in the tree? Can `p` be an ancestor of `q`?

### Mental Model & Invariants
Think of Tree DP as a company reporting structure. Each manager (`node`) can only report **one clean straight-line metric** up to their boss (for example, *"the longest single branch down from me"* or *"the best single-branch sum starting at me"*). Why? Because if a path forks at `node` (going down *both* `node.left` and `node.right`), your boss cannot extend that forked path upward without creating a Y-shape—and a simple tree path cannot split! So at every `node`, you do two separate jobs:
1. **Global Update (The Scoreboard):** Check if *bending* a path through `node` (`left + right + node` or `left_height + right_height`) beats the global record.
2. **Local Return (To Your Boss):** Return only the *single best straight branch* (`1 + max(left, right)`).

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Boss["🔼 Parent<br/>Receives 1 + max(L, R)"]
    Node["🔴 Current Node<br/>Global = max(Global, L + R)"]
    L["🌿 Left Subtree<br/>Returns L"]
    R["🌿 Right Subtree<br/>Returns R"]

    Node -.->|"Local Return (Single Branch)"| Boss
    L -->|"Height L"| Node
    R -->|"Height R"| Node

    style Boss fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Node fill:#ffebee,stroke:#c62828,color:#b71c1c
    style L fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style R fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

### Naive -> Bottleneck -> Pattern Pivot -> Visual Proof
- **Naive Approach:** For Diameter of Binary Tree, at every node compute `height(node.left) + height(node.right)` by calling a separate `height()` helper.
- **Computational Bottleneck:** Re-computing `height()` from scratch at every node visits lower nodes over and over again, taking `O(N^2)` time on a skewed tree.
- **Pattern Pivot:** Compute height bottom-up in a single post-order DFS. While each call returns its single-branch height to its parent, it simultaneously updates a global `max_diam` with `left_height + right_height`.
- **How to Recognize This Pattern:** Look for *"longest/maximum path between any two nodes"*, *"path does not need to pass through root"*, or *"lowest common ancestor"*.

### What to Say Out Loud
> "The key insight in Tree DP is separating what a node **returns** to its parent from what it **records** globally. A parent can only extend a single non-forking branch, so `dfs(node)` returns `1 + max(left, right)`. Meanwhile, the longest path *turning* at `node` uses `left + right`, which updates our global maximum in `O(1)` per node for a single `O(N)` pass."

### Edge-Case Dry Run (Diameter & Max Path Sum with Negatives)
Trace **Diameter** on a skewed chain `1 -> 2 -> 3` (left-only) and **Max Path Sum** on `[-10, 9, 20, null, null, 15, 7]` (and all-negative `[-3]`):

| Problem / Case | Node | Left Return | Right Return | Global Update | Local Return to Parent |
|---|---|---|---|---|---|
| **Diameter: Single `[1]`** | `1` | `0` | `0` | `max(0, 0 + 0) = 0` | `1` (Final `max_diam = 0`) |
| **Diameter: Skewed `1->2->3`** | `3` -> `2` -> `1` | `0` -> `1` -> `2` | `0` -> `0` -> `0` | `0` -> `1` -> `2` | `1` -> `2` -> `3` (Final `max_diam = 2`) |
| **Max Path: All-Negative `[-3]`** | `-3` | `max(0, 0) = 0` | `max(0, 0) = 0` | `max(-inf, -3 + 0 + 0) = -3` | `-3 + 0 = -3` (Final `max = -3`) |
| **Max Path: Node `20`** | `20` | `15` | `7` | `max(-inf, 20 + 15 + 7) = 42` | `20 + max(15, 7) = 35` |
| **Max Path: Root `-10`** | `-10` | `9` | `35` | `max(42, -10 + 9 + 35) = 42` | `-10 + 35 = 25` (Final `max = 42`) |

### Code Snippets (Tree DP & LCA)
Problem 1: Compute the diameter of a binary tree (longest path in edges between any two nodes).
```python
class Solution:
    def diameter_of_binary_tree(self, root: TreeNode | None) -> int:
        # Global tracker captures the best forked path turning at any node.
        self.max_diam = 0

        def dfs(node: TreeNode | None) -> int:
            if not node:
                return 0

            left_height = dfs(node.left)
            right_height = dfs(node.right)

            # Global update: path turning through `node` uses both branches.
            self.max_diam = max(self.max_diam, left_height + right_height)

            # Local return: parent can only extend the deeper single branch.
            return 1 + max(left_height, right_height)

        dfs(root)
        return self.max_diam
```
```csharp
public class Solution {
    private int maxDiam = 0;

    public int DiameterOfBinaryTree(TreeNode? root) {
        maxDiam = 0;
        DFS(root);
        return maxDiam;
    }

    private int DFS(TreeNode? node) {
        if (node == null) return 0;

        int leftHeight = DFS(node.left);
        int rightHeight = DFS(node.right);

        // Global update: path turning through `node` uses both branches.
        maxDiam = Math.Max(maxDiam, leftHeight + rightHeight);

        // Local return: parent can only extend the deeper single branch.
        return 1 + Math.Max(leftHeight, rightHeight);
    }
}
```

Problem 2: Find the lowest common ancestor (LCA) of two given nodes `p` and `q` in a binary tree.
```python
def lowest_common_ancestor(
    root: TreeNode | None, p: TreeNode, q: TreeNode
) -> TreeNode | None:
    # Base cases: null node, or found either target node.
    if not root or root == p or root == q:
        return root

    left = lowest_common_ancestor(root.left, p, q)
    right = lowest_common_ancestor(root.right, p, q)

    # If both subtrees found a target, `root` is the split point (LCA).
    if left and right:
        return root

    # Otherwise propagate whichever side found a target (or None).
    return left if left else right
```
```csharp
public TreeNode? LowestCommonAncestor(TreeNode? root, TreeNode p, TreeNode q) {
    // Base cases: null node, or found either target node.
    if (root == null || root == p || root == q) return root;

    TreeNode? left = LowestCommonAncestor(root.left, p, q);
    TreeNode? right = LowestCommonAncestor(root.right, p, q);

    // If both subtrees found a target, `root` is the split point (LCA).
    if (left != null && right != null) return root;

    // Otherwise propagate whichever side found a target (or null).
    return left ?? right;
}
```

### Complexity Analysis (Tree DP & LCA)
- **Time Complexity:** `O(N)` — A single post-order DFS pass visits each node once and performs `O(1)` work combining left and right child results.
- **Auxiliary Space:** `O(H)` — The recursion call stack reaches a maximum depth equal to the tree height `H` (`O(log N)` balanced, `O(N)` skewed).
- **Output Space:** `O(1)` — Returns a single integer (diameter) or node reference (LCA).

### ⚠️ Gotchas & Pitfalls
- **Misaligned Sub-problems:** Returning a forked path (`left + right + node.val`) to the parent in Tree DP instead of a single-branch path (`node.val + max(left, right)`).
- **Negative Values:** In Max Path Sum DP, forgetting to clamp negative child gains at `0` (`max(0, dfs(child))`) drags down the global sum.
- **Initialization Danger:** Initializing global max trackers to `0` when the tree contains only negative numbers (always initialize to `-inf` / `int.MinValue` for sum problems).

### Drill Problems
- **Easy:** [LeetCode 543: Diameter of Binary Tree](https://leetcode.com/problems/diameter-of-binary-tree/)
- **Medium:** [LeetCode 236: Lowest Common Ancestor of a Binary Tree](https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-tree/)
- **Hard:** [LeetCode 124: Binary Tree Maximum Path Sum](https://leetcode.com/problems/binary-tree-maximum-path-sum/), [LeetCode 99: Recover Binary Search Tree](https://leetcode.com/problems/recover-binary-search-tree/)

---

## 🌐 Appendix: Graphs, Serialization, Tries

### Clarifying Questions & Bounds
- **Tree-as-Graph:** Are edges undirected (`[u, v]`), and are node labels `0..N-1`? Is the graph guaranteed connected and acyclic (a true tree)?
- **Serialization:** Can node values be negative or multi-digit? (Requires a delimiter like `,` plus a null sentinel like `#`.)
- **Trie:** Is the alphabet fixed (lowercase `a-z`) or arbitrary Unicode? (Use a `Dictionary<char, TrieNode>` / `dict` for sparse or Unicode alphabets, or `[26]` arrays only for dense lowercase ASCII.)

### Mental Model & Invariants
These three structures extend your core tree toolkit into graphs, storage, and strings:
- **Tree as an Undirected Graph:** When a tree is given as an edge list instead of `left`/`right` pointers, you build an adjacency list and walk it with `dfs(node, parent)`. Think of holding a rope behind you—passing `parent` ensures you never turn around and walk back into the room you just came from (`if neighbor == parent: continue`), eliminating cycles without needing a `visited` hash set.
- **Serialization (Tree <-> String):** Think of writing down a family tree as a flat sentence. Preorder alone is ambiguous unless you write `#` every time a child is missing, and separate values with commas (so `12,3` never blurs into `1,23`). During deserialization, reading tokens left-to-right from an iterator reconstructs the exact tree in one pass.
- **Trie (Prefix Tree):** Think of a dictionary thumb-index where each edge is a letter. Shared prefixes (`"app"` and `"apple"`) share the exact same path from the root, and a boolean `is_end` flag marks where a complete word stops.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    T0["🌱 Trie Root"] -->|"a"| T1["a"]
    T1 -->|"p"| T2["p"]
    T2 -->|"p"| T3["p ✅<br/>(app)"]
    T3 -->|"l"| T4["l"]
    T4 -->|"e"| T5["e ✅<br/>(apple)"]

    style T0 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style T3 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style T5 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

### Naive -> Bottleneck -> Pattern Pivot -> Visual Proof
- **Naive Approach:** Creating a `visited` set for every tree-edge traversal, storing only preorder values without `#` sentinels during serialization, or storing a `HashSet<string>` of all words and scanning every word to answer `startsWith(prefix)`.
- **Computational Bottleneck:** Scanning a word list for `startsWith` takes `O(W * L)` per query; preorder without `#` cannot distinguish `[1, 2, null]` from `[1, null, 2]`.
- **Pattern Pivot:** Use `dfs(node, parent)` for undirected trees, `preorder + "," + "#"` for unambiguous `O(N)` serialization, and a Trie for `O(L)` prefix queries independent of dictionary size `W`.
- **How to Recognize This Pattern:** Look for *"n nodes and n - 1 edges"*, *"encode/decode tree over network"*, or *"autocomplete / prefix search"*.

### What to Say Out Loud
> "Because an undirected tree has no cycles, passing `parent` into `dfs(node, parent)` prevents backtracking without needing a `visited` set. For serialization, I'll use comma-delimited preorder with `#` for nulls so `deserialize` can consume tokens in a single `O(N)` pass. And for prefix lookups, a Trie gives `O(L)` lookup per word regardless of how many words are stored."

### Edge-Case Dry Run (Serialization & Tree-as-Graph)
Trace **Serialization** on `[1, null, 2]` and **Tree-as-Graph** `dfs(0, -1)` on edges `[[0, 1], [0, 2]]`:

| Pattern / Step | Input / Token | State | Action / Invariant |
|---|---|---|---|
| **Serialize: Empty** | `root = null` | `""` | Output `"#"` -> Deserialize sees `"#"` and returns `null` |
| **Serialize: `[1, null, 2]`** | `1`, `#`, `2`, `#`, `#` | `"1,#,2,#,#"` | `#` explicitly marks `1.left = null`, preventing `2` from attaching to `1.left` |
| **Graph DFS: `0`** | `parent = -1` | `adj[0] = [1, 2]` | Visit `0`, recurse `1` (`parent = 0`), then `2` (`parent = 0`) |
| **Graph DFS: `1`** | `parent = 0` | `adj[1] = [0]` | Neighbor `0 == parent` -> skipped (`continue`), no infinite loop! |

### Code Snippets (Graph DFS, Serialization, Trie)
Problem 1: Compute subtree sizes of an undirected tree given `n` nodes and `edges` using `dfs(node, parent)`.
```python
def subtree_sizes(n: int, edges: list[list[int]]) -> list[int]:
    adj: list[list[int]] = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)

    sizes = [0] * n

    def dfs(node: int, parent: int) -> int:
        total = 1
        for neighbor in adj[node]:
            # INVARIANT: Never walk back up the edge we arrived from.
            if neighbor == parent:
                continue
            total += dfs(neighbor, node)
        sizes[node] = total
        return total

    dfs(0, -1)
    return sizes
```
```csharp
public int[] SubtreeSizes(int n, int[][] edges) {
    var adj = new List<int>[n];
    for (int i = 0; i < n; i++) adj[i] = new List<int>();
    foreach (var e in edges) {
        adj[e[0]].Add(e[1]);
        adj[e[1]].Add(e[0]);
    }

    var sizes = new int[n];

    int DFS(int node, int parent) {
        int total = 1;
        foreach (int neighbor in adj[node]) {
            // INVARIANT: Never walk back up the edge we arrived from.
            if (neighbor == parent) continue;
            total += DFS(neighbor, node);
        }
        sizes[node] = total;
        return total;
    }

    DFS(0, -1);
    return sizes;
}
```

Problem 2: Serialize and Deserialize a Binary Tree using comma-delimited Preorder + `#` null sentinels.
```python
class Codec:
    def serialize(self, root: TreeNode | None) -> str:
        tokens: list[str] = []

        def dfs(node: TreeNode | None) -> None:
            if not node:
                tokens.append("#")
                return
            tokens.append(str(node.val))
            dfs(node.left)
            dfs(node.right)

        dfs(root)
        # Comma delimiter prevents multi-digit or negative values from merging.
        return ",".join(tokens)

    def deserialize(self, data: str) -> TreeNode | None:
        tokens = iter(data.split(","))

        def build() -> TreeNode | None:
            val = next(tokens)
            if val == "#":
                return None
            node = TreeNode(int(val))
            node.left = build()
            node.right = build()
            return node

        return build()
```
```csharp
public class Codec {
    public string serialize(TreeNode? root) {
        var sb = new System.Text.StringBuilder();

        void DFS(TreeNode? node) {
            if (node == null) {
                sb.Append("#,");
                return;
            }
            sb.Append(node.val).Append(',');
            DFS(node.left);
            DFS(node.right);
        }

        DFS(root);
        return sb.ToString();
    }

    public TreeNode? deserialize(string data) {
        var tokens = new Queue<string>(
            data.Split(',', StringSplitOptions.RemoveEmptyEntries)
        );

        TreeNode? Build() {
            string val = tokens.Dequeue();
            if (val == "#") return null;
            var node = new TreeNode(int.Parse(val));
            node.left = Build();
            node.right = Build();
            return node;
        }

        return Build();
    }
}
```

Problem 3: Implement a Trie (Prefix Tree) with `insert`, `search`, and `startsWith`.
```python
class TrieNode:
    def __init__(self) -> None:
        self.children: dict[str, TrieNode] = {}
        self.is_end: bool = False


class Trie:
    def __init__(self) -> None:
        self.root = TrieNode()

    def insert(self, word: str) -> None:
        curr = self.root
        for ch in word:
            if ch not in curr.children:
                curr.children[ch] = TrieNode()
            curr = curr.children[ch]
        curr.is_end = True

    def search(self, word: str) -> bool:
        node = self._find_prefix(word)
        return node is not None and node.is_end

    def starts_with(self, prefix: str) -> bool:
        return self._find_prefix(prefix) is not None

    def _find_prefix(self, text: str) -> TrieNode | None:
        curr = self.root
        for ch in text:
            if ch not in curr.children:
                return None
            curr = curr.children[ch]
        return curr
```
```csharp
public class TrieNode {
    public Dictionary<char, TrieNode> Children { get; } = new();
    public bool IsEnd { get; set; }
}

public class Trie {
    private readonly TrieNode root = new();

    public void Insert(string word) {
        var curr = root;
        foreach (char ch in word) {
            if (!curr.Children.TryGetValue(ch, out var next)) {
                next = new TrieNode();
                curr.Children[ch] = next;
            }
            curr = next;
        }
        curr.IsEnd = true;
    }

    public bool Search(string word) {
        var node = FindPrefix(word);
        return node != null && node.IsEnd;
    }

    public bool StartsWith(string prefix) => FindPrefix(prefix) != null;

    private TrieNode? FindPrefix(string text) {
        var curr = root;
        foreach (char ch in text) {
            if (!curr.Children.TryGetValue(ch, out var next)) return null;
            curr = next;
        }
        return curr;
    }
}
```

### ⚠️ Gotchas & Pitfalls
- **Back-edge Infinite Recursion:** Not checking `if neighbor == parent: continue` during DFS on undirected trees.
- **Double-Digit & Negative Strings:** When serializing, failing to use delimiters (like commas) merges `1,23` into `123`.
- **Memory Overhead in Tries:** Allocating fixed-size arrays (`[26]`) for every node in a Trie fragments memory on sparse tries; use a dictionary (`dict` / `Dictionary<char, TrieNode>`) unless throughput demands array indexing.

### Drill Problems
- **Medium:** [LeetCode 208: Implement Trie (Prefix Tree)](https://leetcode.com/problems/implement-trie-prefix-tree/), [LeetCode 834: Sum of Distances in Tree](https://leetcode.com/problems/sum-of-distances-in-tree/)
- **Hard:** [LeetCode 297: Serialize and Deserialize Binary Tree](https://leetcode.com/problems/serialize-and-deserialize-binary-tree/)
