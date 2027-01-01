# Week 07 Extended Python Complete v13

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
>
> 💡 **Instructor Note:** *This Python 3.11+ companion guide provides typed, annotated reference implementations, classic Python complexity pitfalls, visual traces, and runnable `assert`-based verification tests for binary trees and Binary Search Trees (BSTs). Use it alongside your daily practice to build clean, interview-ready muscle memory.*

---

This guide is designed to build fluent Python problem-solving habits for binary trees, Binary Search Trees (BSTs), balanced-tree reasoning, and bottom-up recursive patterns. Rather than treating each problem as an isolated trick, we will move step by step from the shape of a single node to recursive and iterative traversals, ordered BST pruning, and finally bottom-up postorder patterns where child results bubble up to answer parent questions in a single pass.

## Focus Roadmap

For your **must-know** interview foundation, prioritize writing bug-free preorder, inorder, and postorder traversals, reasoning through BST search, insertion, deletion, and range validation, and mastering bottom-up tree problems such as diameter, path sums, and lowest common ancestor (LCA). Once those feel natural, your **should-know** stretch goals are balanced BST height reasoning (why keeping height near `O(log N)` prevents operations from degrading to linked-list speed), tree serialization/deserialization, and kth-smallest queries using inorder traversal. As an **optional** extension for Staff-level discussions, you can explore how augmented BSTs track subtree sizes for order statistics and how Python's ecosystem fills the gap for ordered maps and sets.

## Python Mindset for Week 07

In coding interviews, trees are almost always given as custom node classes rather than built-in containers, which means you will work directly with object references (`node.left` and `node.right`) instead of array indices. Recursion is the most natural way to mirror a tree's self-similar structure, yet Python has a relatively conservative default recursion limit (roughly 1,000 stack frames). Whenever an interviewer warns that a tree could be heavily skewed into a single chain, be ready to pivot to an explicit stack so your solution never crashes with a `RecursionError`. Finally, keep in mind that Python's standard library does not ship with a built-in balanced BST (unlike C++'s `std::map` or Java's `TreeMap`), so interviewers expect you to understand the pointer logic and height trade-offs yourself rather than reaching for an external package.

## Node Template and Sample Tree

Every pattern in this guide builds on the same lightweight `TreeNode` class, annotated with Python 3.11+ type hints so your function signatures clearly communicate where a branch can terminate with `None`.

```python
from __future__ import annotations
from typing import Optional


class TreeNode:
    """Represents a single node in a binary tree."""

    def __init__(
        self,
        val: int = 0,
        left: Optional[TreeNode] = None,
        right: Optional[TreeNode] = None,
    ) -> None:
        self.val = val
        self.left = left
        self.right = right
```

To make the upcoming traversals, BST searches, and stack traces concrete, picture this small balanced BST with root `4`.

```mermaid
flowchart TD
    N4["🌳 4 (root)"] --> N2["2"]
    N4 --> N6["6"]
    N2 --> N1["1"]
    N2 --> N3["3"]

    style N4 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style N2 fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
    style N6 fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
    style N1 fill:#fff8e1,stroke:#f57f17,color:#e65100
    style N3 fill:#fff8e1,stroke:#f57f17,color:#e65100
```

Now that we know how a node links to its children, the first skill we need is visiting every node systematically without wasting time or memory on hidden list copies.

## Pattern 1: Recursive Traversals (and the Hidden `O(N^2)` Trap)

A classic Python interview mistake is writing recursive traversals that concatenate freshly built lists at every node. It looks clean and short, which is exactly why it slips past quick reviews.

```python
# ❌ WRONG: list concatenation copies all elements from left and right subtrees at every node.
def preorder_slow(root: Optional[TreeNode]) -> list[int]:
    if not root:
        return []
    return [root.val] + preorder_slow(root.left) + preorder_slow(root.right)
```

> [!WARNING]
> **Why list concatenation silently degrades to `O(N^2)`:** Every `+` expression allocates a brand-new list and copies every element returned by the child calls. On a skewed chain of `N` nodes, the work sums to `1 + 2 + ... + N = O(N^2)` time and extra allocations—turning a linear traversal into a quadratic bottleneck.

The fix is straightforward: allocate **one** shared result list up front and pass control into a small inner helper that appends each value in `O(1)` amortized time. That keeps the total traversal strictly `O(N)` regardless of tree shape.

```python
# ✅ CORRECT: shared accumulator list avoids repeated copying and runs in strict O(N) time.
def preorder(root: Optional[TreeNode]) -> list[int]:
    """Return node values in root -> left -> right order using O(N) work."""
    out: list[int] = []

    def dfs(node: Optional[TreeNode]) -> None:
        if node is None:
            return
        # Visit parent before children: ideal for cloning or serializing a tree.
        out.append(node.val)
        dfs(node.left)
        dfs(node.right)

    dfs(root)
    return out


def inorder(root: Optional[TreeNode]) -> list[int]:
    """Return node values in left -> root -> right order (sorted for a BST)."""
    out: list[int] = []

    def dfs(node: Optional[TreeNode]) -> None:
        if node is None:
            return
        dfs(node.left)
        # Visit parent between subtrees: emits keys in ascending order when the tree is a BST.
        out.append(node.val)
        dfs(node.right)

    dfs(root)
    return out


def postorder(root: Optional[TreeNode]) -> list[int]:
    """Return node values in left -> right -> root order using O(N) work."""
    out: list[int] = []

    def dfs(node: Optional[TreeNode]) -> None:
        if node is None:
            return
        dfs(node.left)
        dfs(node.right)
        # Visit parent last: ideal for bottom-up cleanup, heights, diameter, and LCA.
        out.append(node.val)

    dfs(root)
    return out
```

Recursive traversals are effortless to read, yet they rely on Python's call stack. What if the tree is a skewed chain of 10,000 nodes, or the interviewer asks you to pause and resume an inorder walk? That brings us directly to the iterative version.

## Pattern 2: Iterative Inorder Traversal

Think of the explicit stack like **tucking bookmarks into the left spine of a book**: every time you step to a left child, you leave a bookmark on the parent so you can come back to it after finishing everything to its left. When you finally hit `None`, you pull off the most recent bookmark, record its value, and step once into its right subtree to repeat the process.

The core loop relies on one simple promise: **the stack always holds the unvisited ancestors along the path to the next smallest inorder node**.

```python
def inorder_iter(root: Optional[TreeNode]) -> list[int]:
    """Return inorder traversal values iteratively to avoid Python recursion limits."""
    stack: list[TreeNode] = []
    curr: Optional[TreeNode] = root
    out: list[int] = []

    # Continue while there is either a subtree to explore (curr) or bookmarked parents waiting (stack).
    while stack or curr is not None:
        # Walk as far left as possible, bookmarking each ancestor along the way.
        while curr is not None:
            stack.append(curr)
            curr = curr.left

        # The top bookmark has no unvisited left descendants left, so it is safe to record now.
        curr = stack.pop()
        out.append(curr.val)

        # Now pivot into the right subtree to handle values that belong after curr.
        curr = curr.right

    return out
```

### Step-by-Step Stack Trace (`[4, 2, 6, 1, 3]`)

Walking the sample tree from earlier shows exactly how bookmarks push and pop without recursion:

| Step | `curr` (entering loop) | Stack (bottom -> top) | Action | `out` |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `4` | `[4, 2, 1]` | Push left spine starting at `4` until `curr` becomes `None`. | `[]` |
| 2 | `None` | `[4, 2]` | Pop `1`, record `1`, move `curr` to `1.right` (`None`). | `[1]` |
| 3 | `None` | `[4]` | Pop `2`, record `2`, move `curr` to `2.right` (`3`). | `[1, 2]` |
| 4 | `3` | `[4, 3]` | Push `3` and walk to `3.left` (`None`). | `[1, 2]` |
| 5 | `None` | `[4]` | Pop `3`, record `3`, move `curr` to `3.right` (`None`). | `[1, 2, 3]` |
| 6 | `None` | `[]` | Pop `4`, record `4`, move `curr` to `4.right` (`6`). | `[1, 2, 3, 4]` |
| 7 | `6` | `[6]` | Push `6` and walk to `6.left` (`None`). | `[1, 2, 3, 4]` |
| 8 | `None` | `[]` | Pop `6`, record `6`, move `curr` to `6.right` (`None`). Loop ends. | `[1, 2, 3, 4, 6]` |

Traversing every node takes `O(N)` time because we cannot ignore any branch of a general binary tree. Once the tree obeys the **BST ordering rule**, however, we can skip entire subtrees on every single decision.

## Pattern 3: BST Search and Range Validation

Searching a BST feels just like **looking up a word in a sorted dictionary**. You open to the middle entry (the current node): if your target comes earlier alphabetically, you discard the entire right half immediately; if it comes later, you discard the left half. Because each step moves down one level without ever backtracking, the search runs iteratively in `O(H)` time and `O(1)` auxiliary space, where `H` is the tree height.

```python
def bst_search(root: Optional[TreeNode], target: int) -> Optional[TreeNode]:
    """Search a BST iteratively in O(H) time and O(1) extra space."""
    curr: Optional[TreeNode] = root

    while curr is not None:
        if curr.val == target:
            return curr
        # BST ordering lets us safely discard an entire half at every step.
        if target < curr.val:
            curr = curr.left
        else:
            curr = curr.right

    return None
```

A frequent follow-up in interviews is verifying whether a given tree actually obeys the BST rule. Checking only immediate children (`node.left.val < node.val < node.right.val`) is a classic trap because a node buried deep inside a left subtree could still exceed the root. Instead, carry an allowed open interval `(low, high)` down from the ancestors so every node is checked against **all** of its ancestors at once.

```python
def validate_bst(root: Optional[TreeNode]) -> bool:
    """Return True if every node strictly satisfies the global BST min/max bounds."""

    def dfs(node: Optional[TreeNode], low: float, high: float) -> bool:
        if node is None:
            return True
        # Strict inequality rejects duplicates, matching standard LeetCode 98 rules.
        if not (low < node.val < high):
            return False
        # Going left tightens the upper bound; going right tightens the lower bound.
        return dfs(node.left, low, node.val) and dfs(node.right, node.val, high)

    return dfs(root, float("-inf"), float("inf"))
```

### Reasoning About BST Insert, Delete, and Balance

The same pruning rule powers BST insertion and deletion. To **insert**, follow the search path until you hit `None` and attach the new leaf there. To **delete**, handle three cases: a leaf simply disappears, a node with one child gets bypassed by that child, and a node with two children borrows its inorder successor (the leftmost node in its right subtree) to preserve the sorted order before deleting that successor from below.

Notice that search, insert, and delete all cost `O(H)`. On a **balanced BST** (such as an AVL or Red-Black tree where left and right subtree heights stay within a tight bound), `H` stays `O(log N)`. On an **unbalanced skewed BST** built from already-sorted input, `H` stretches to `O(N)` and the tree behaves no better than a linked list. That height guarantee is the entire reason self-balancing trees exist.

While BSTs prune top-down, many interview problems require information from *both* subtrees before a parent can decide its answer. That shifts us to **bottom-up postorder DFS**, exemplified by `diameter` and `lca`.

## Pattern 4: Tree Diameter (Bottom-Up Postorder DFS)

The **diameter** of a binary tree is the length (counted in **edges**) of the longest path between any two nodes. That path may or may not pass through the root.

### Naive -> Bottleneck -> Optimal Progression

- **Naive approach (`O(N^2)`):** At every node, call a separate `height()` helper on its left and right subtrees, then track `max(left_h + right_h)`.
- **Bottleneck:** Recomputing heights from scratch at every node repeats the exact same work for deep subtrees over and over again.
- **Optimal approach (`O(N)`):** Flip the calculation into a single bottom-up postorder DFS. Each call returns its subtree's height (in nodes) to its parent while updating a shared `best` variable with `left_h + right_h` (the longest path passing *through* that node, measured in edges).

```python
def diameter(root: Optional[TreeNode]) -> int:
    """Return the longest path length in edges between any two nodes in O(N) time."""
    best = 0

    def dfs(node: Optional[TreeNode]) -> int:
        nonlocal best
        if node is None:
            return 0

        # Compute child heights once in postorder so no subtree is ever visited twice.
        left_height = dfs(node.left)
        right_height = dfs(node.right)

        # Longest path curving through `node` uses both downward arms (edge count = left_h + right_h).
        best = max(best, left_height + right_height)

        # Return this subtree's height so the parent can extend its own longest arm.
        return 1 + max(left_height, right_height)

    dfs(root)
    return best
```

> [!TIP]
> Always clarify with your interviewer whether diameter is defined by the number of **edges** (standard LeetCode 543, where a single node has diameter `0`) or the number of **nodes** (where you would return `best + 1` for a non-empty tree).

## Pattern 5: Lowest Common Ancestor (LCA)

Picture **two family-tree lines tracing upward toward the root**: the Lowest Common Ancestor of `p` and `q` is the very first person where both lines converge. In a general binary tree (not necessarily a BST, so we cannot prune by value), we ask both subtrees whether they contain `p` or `q`.

If a node matches `p` or `q` by **object identity** (`is`), it reports itself upward immediately. If a parent receives a non-`None` signal from *both* its left and right subtrees, that parent is the exact split point where the two family lines meet—so it returns itself. Otherwise, it simply forwards whichever side found a match.

```python
def lca(
    root: Optional[TreeNode],
    p: Optional[TreeNode],
    q: Optional[TreeNode],
) -> Optional[TreeNode]:
    """Return the lowest common ancestor of nodes p and q assuming both exist in the tree."""
    # Base case: empty branch, or we hit p/q directly (using identity `is`, not value `==`).
    if root is None or root is p or root is q:
        return root

    left = lca(root.left, p, q)
    right = lca(root.right, p, q)

    # One target sits in the left subtree and the other in the right -> root is the split point.
    if left is not None and right is not None:
        return root

    # Otherwise propagate whichever subtree found a target (or None if neither did).
    return left if left is not None else right
```

## Complexity Breakdown

Because tree memory usage depends heavily on shape, always state both the **balanced** (`H = log N`) and **skewed** (`H = N`) cases in interviews.

| Pattern / Function | Time Complexity | Auxiliary Space (Balanced / Skewed) | Output Space |
| :--- | :--- | :--- | :--- |
| `preorder` / `inorder` / `postorder` | `O(N)` | `O(log N)` / `O(N)` call stack | `O(N)` result list |
| `inorder_iter` | `O(N)` | `O(log N)` / `O(N)` explicit stack | `O(N)` result list |
| `bst_search` | `O(H)` -> `O(log N)` / `O(N)` | `O(1)` (iterative pointer only) | `O(1)` node reference |
| `validate_bst` | `O(N)` | `O(log N)` / `O(N)` call stack | `O(1)` boolean |
| `diameter` | `O(N)` | `O(log N)` / `O(N)` call stack | `O(1)` integer |
| `lca` | `O(N)` | `O(log N)` / `O(N)` call stack | `O(1)` node reference |

*(By contrast, the naive `preorder_slow` concatenation pattern and the naive height-recomputing diameter approach both degrade to `O(N^2)` time.)*

## Quick Practice Ladder

Start by implementing `preorder`, `inorder`, and `postorder` with a shared accumulator, then add `max_depth`, `validate_bst`, `diameter`, `path_sum`, and `lca` until you can write them cleanly without peeking. Once those core problems feel automatic, step up to serializing and deserializing a binary tree, finding the `k`th smallest element in a BST using an early-stopping iterative inorder walk, and checking whether a tree is height-balanced in a single bottom-up pass. Finally, if you are targeting Senior or Staff loops, practice talking through how an augmented BST caches subtree sizes to answer rank and order-statistic queries in `O(log N)` time.

## Common Python Pitfalls and Interview Curveballs

1. **Ignoring recursion depth on skewed trees:** A valid binary tree with `N = 2000` arranged in a single right-leaning chain will exceed Python's default recursion limit (~1,000 frames) and crash with a `RecursionError`. Mention that risk proactively and know how to convert DFS to an explicit stack like `inorder_iter`.
2. **Assuming inorder traversal is always sorted:** Inorder traversal emits values in ascending order *only* when the tree satisfies the BST invariant. On a general binary tree, inorder simply reflects left-to-right structural positioning.
3. **Confusing node identity (`is`) with node value (`==`):** In LCA and tree-intersection questions, two distinct nodes can share the same integer `val` when duplicates are allowed. Comparing `root is p` checks that you found the exact node reference, whereas `root.val == p.val` could stop early at the wrong duplicate.
4. **Curveball — what if `p` or `q` does not exist in the tree for `lca`?** The standard `lca` above assumes both `p` and `q` are present: if `p` exists and `q` is missing, the base case returns `p` immediately and falsely reports `p` as the LCA. If an interviewer introduces that curveball, track two booleans (`found_p` and `found_q`) across a full postorder traversal and only return the candidate node if **both** flags are `True`.
5. **Hidden `O(N^2)` list concatenation:** Always accumulate traversal output with `out.append(...)` rather than `[root.val] + dfs(root.left) + dfs(root.right)`.

## Runnable Verification Tests

Paste this block beneath the code above (or run the file directly with `python`) to verify every pattern across balanced, empty, single-node, invalid-BST, and skewed-tree edge cases.

```python
def run_tests() -> None:
    # Balanced BST:
    # root=4, left=2 (children 1, 3), right=6
    n1 = TreeNode(1)
    n3 = TreeNode(3)
    n2 = TreeNode(2, n1, n3)
    n6 = TreeNode(6)
    root = TreeNode(4, n2, n6)

    # 1. Traversals (balanced, empty, single node)
    assert preorder(root) == [4, 2, 1, 3, 6]
    assert inorder(root) == [1, 2, 3, 4, 6]
    assert postorder(root) == [1, 3, 2, 6, 4]
    assert inorder_iter(root) == [1, 2, 3, 4, 6]
    assert preorder(None) == []
    assert inorder_iter(None) == []
    single = TreeNode(42)
    assert preorder(single) == [42]
    assert inorder_iter(single) == [42]
    assert postorder(single) == [42]

    # 2. BST search (hit, miss, empty, single node)
    assert bst_search(root, 3) is n3
    assert bst_search(root, 6) is n6
    assert bst_search(root, 99) is None
    assert bst_search(None, 4) is None
    assert bst_search(single, 42) is single

    # 3. Validate BST (valid, deep ancestor violation, duplicate, empty)
    assert validate_bst(root) is True
    assert validate_bst(None) is True
    assert validate_bst(single) is True
    # 5 sits inside the left subtree of root=4, violating the global upper bound.
    invalid_bst = TreeNode(4, TreeNode(2, TreeNode(1), TreeNode(5)), TreeNode(6))
    assert validate_bst(invalid_bst) is False
    duplicate_bst = TreeNode(4, TreeNode(4), None)
    assert validate_bst(duplicate_bst) is False

    # 4. Diameter (balanced, empty, single node, skewed chain)
    assert diameter(root) == 3  # 1 -> 2 -> 4 -> 6 (3 edges)
    assert diameter(None) == 0
    assert diameter(single) == 0

    # Skewed right-leaning chain: 1 -> 2 -> 3 -> 4
    s4 = TreeNode(4)
    s3 = TreeNode(3, None, s4)
    s2 = TreeNode(2, None, s3)
    s1 = TreeNode(1, None, s2)
    assert diameter(s1) == 3
    assert inorder_iter(s1) == [1, 2, 3, 4]
    assert preorder(s1) == [1, 2, 3, 4]
    assert postorder(s1) == [4, 3, 2, 1]
    assert bst_search(s1, 4) is s4

    # 5. Lowest Common Ancestor (split point, ancestor-descendant, skewed, empty)
    assert lca(root, n1, n3) is n2
    assert lca(root, n1, n6) is root
    assert lca(root, n2, n3) is n2
    assert lca(s1, s2, s4) is s2
    assert lca(None, n1, n3) is None

    print("All Week 07 Python tree tests passed!")


if __name__ == "__main__":
    run_tests()
```

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
