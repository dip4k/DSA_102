# Phase 09: Binary Trees & BST

> **Focus:** Recursive Tree Invariants, Bottom-Up Post-Order DP, Level-Order Queue Snapshots, BST Validation Ranges, Lowest Common Ancestors, and Iterative In-Order Early Stopping.  
> **Source Curriculum:** [`Senior_dsa_question_list.md`](../Senior_dsa_question_list.md) — Phase 9 (Problems #48–#55)

---

## TreeNode Definition (C# & Python)

```csharp
public class TreeNode
{
    public int val;
    public TreeNode left;
    public TreeNode right;
    public TreeNode(int val = 0, TreeNode left = null, TreeNode right = null)
    {
        this.val = val;
        this.left = left;
        this.right = right;
    }
}
```

```python
from typing import Optional


class TreeNode:
    def __init__(
        self,
        val: int = 0,
        left: Optional["TreeNode"] = None,
        right: Optional["TreeNode"] = None,
    ) -> None:
        self.val = val
        self.left = left
        self.right = right
```

---

## 48. Maximum Depth of Binary Tree (LeetCode #104)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟢 Easy |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#binary-tree` `#dfs-recursion` `#bfs-queue` `#tree-depth` |
| **LeetCode Link** | [Maximum Depth of Binary Tree](https://leetcode.com/problems/maximum-depth-of-binary-tree/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given the `root` of a binary tree, return its maximum depth. Maximum depth is the number of nodes along the longest path from the root node down to the farthest leaf node.
- **Key Constraints:**
  - Number of nodes in range [0, 10^4].
  - Node values in range [-100, 100].
- **Senior Edge Cases to Defend:**
  - Empty tree (`root == null` => 0).
  - Degenerate single-line skewed tree (height equals N; risks call stack overflow in recursive DFS without deep stack capacity).
  - Single-node tree (`root.left == null && root.right == null` => 1).
  - Completely balanced full binary tree of height H = log_2 N.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** The height of any node is 1 + max(Height(left), Height(right)). Equivalently, depth is the count of BFS concentric levels until the queue empties.
- **Sample 1:**
  - **Input:** `root = [3, 9, 20, null, null, 15, 7]`
  - **Output:** `3`
- **Sample 2:**
  - **Input:** `root = [1, null, 2]`
  - **Output:** `2`

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)
- **3.1 The Intuitive Spark & Conceptual Metaphor:**
  - *Subtree Bubble-Up vs Concentric Ripple Expansion:* A parent node cannot determine its own height in isolation; it must wait for the acoustic echoes from its left and right subtrees. The left child returns the maximum depth of its territory, the right child returns the maximum depth of its territory, and the parent aggregates: 1 + max(h_L, h_R).
  - *Concentric Wavefront:* In BFS, depth is measured like water ripples expanding from the epicenter (root). Each discrete wave consumes an entire generation before advancing to the next layer.
- **3.2 The Naive Bottleneck & Redundant Computation:**
  - A naive top-down path enumeration approach traverses from root to every leaf individually, repeatedly visiting ancestor nodes O(H) times, yielding O(N * H) work.
  - By shifting to bottom-up post-order DP or level-order batching, each node and edge is traversed exactly once, eliminating redundant ancestor re-scans.
- **3.3 The Breakthrough Insight & Why It Works:**
  Instead of walking from the root down to every leaf one path at a time, flip the direction of your thinking. Ask each node a simple question: *"If I know how deep my left subtree is and how deep my right subtree is, how deep am I?"*
  - If a node is `null`, there is nothing there, so its depth is `0`.
  - Otherwise, its depth is `1 + max(leftDepth, rightDepth)`.
  - Why does this always work? Because a tree has no cycles and branches never cross each other. Any longest path starting at a node must step into either its left child or its right child, and from there it just follows the longest path inside that subtree. Once both children report back their answers, the parent combines them in one step and never needs to be revisited.
- **3.4 Visual Model & Partition Architecture:**

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Root["🌳 Node u (Wait for children)"] --> Left["⬅️ Left Subtree: h_L"]
    Root --> Right["➡️ Right Subtree: h_R"]
    Left --> Merge["🔄 Merge: 1 + max(h_L, h_R)"]
    Right --> Merge

    style Root fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Left fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style Right fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style Merge fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

  **How the Two Traversals Work:**
  1. **Recursive DFS:** You pause at each node, wait for the left child to return its depth, wait for the right child to return its depth, and then return `1 + max(leftDepth, rightDepth)` to your caller.
  2. **Iterative BFS:** At the start of each level, you record `levelSize = queue.Count` so you only drain the nodes currently on that level while their children line up behind them for the next level.
- **3.5 Decision Rules & How to Step Through It:**
  - When you land on a `null` pointer in DFS, you have hit the bottom of a branch, so return `0` immediately.
  - Once both recursive calls return, combine them with `1 + Math.Max(leftDepth, rightDepth)` and pass that result up.
  - In the BFS version, always snapshot `levelSize = queue.Count` before running the inner `for` loop. That snapshot is what keeps nodes from the current level separated from their children.
- **3.6 Concrete Step-by-Step State Trace (Happy Path & Edge Cases):**
  - **Happy Path Input:** `[3, 9, 20, null, null, 15, 7]`
  
  | Step | Event / Node | Call Stack / Queue State | Computed Left / Right | Returned Depth |
  | :--- | :--- | :--- | :--- | :--- |
  | 1 | Visit 3 | Call `MaxDepth(3)` | Waiting... | Pending |
  | 2 | Visit 9 | Call `MaxDepth(9)` | Left = 0, Right = 0 | 1 + max(0,0) = 1 |
  | 3 | Visit 20 | Call `MaxDepth(20)` | Waiting on 15, 7 | Pending |
  | 4 | Visit 15 | Call `MaxDepth(15)` | Left = 0, Right = 0 | 1 + max(0,0) = 1 |
  | 5 | Visit 7 | Call `MaxDepth(7)` | Left = 0, Right = 0 | 1 + max(0,0) = 1 |
  | 6 | Unwind 20 | Both children resolved | Left = 1, Right = 1 | 1 + max(1,1) = 2 |
  | 7 | Unwind 3 | Both children resolved | Left = 1, Right = 2 | 1 + max(1,2) = 3 |

  - **Edge Case 1 — Empty Tree (`root = null`):**
    1. **Step 1:** `MaxDepth(null)` hits the base check `root == null` right away.
    2. **Step 2:** It returns `0` with zero recursive calls or queue allocations.
  - **Edge Case 2 — Single-Node Tree (`root = [1]`):**
    1. **Step 1:** `MaxDepth(1)` calls `MaxDepth(null)` on the left, which returns `0`.
    2. **Step 2:** It calls `MaxDepth(null)` on the right, which also returns `0`.
    3. **Step 3:** It returns `1 + max(0, 0) = 1`.
- **3.7 Pattern Recognition Trigger (How to Spot This in Unseen Problems):**
  Reach for **bottom-up post-order DFS** whenever a problem asks for a property of a node (like height, size, balance, or sum) that depends purely on combining the answers from its left and right subtrees. If the interviewer hints that the tree could be very deep or skewed (risking a stack overflow), pivot to **level-order BFS with a queue snapshot**.

### 4. Approach & Complexity Deconstruction
- **4.1 Anchor Points & Approach Selection Criteria:**
  - **Approach 1 (Recursive Post-Order DFS):** Ideal for general interview scenarios due to concise 4-line implementation. Trade-off: Vulnerable to `StackOverflowException` if the tree degrades into an unbranched linked list of depth N = 10^4.
  - **Approach 2 (Iterative BFS Queue):** Preferred in production systems processing untrusted, potentially highly unbalanced topologies. Heap-allocated queue memory is bounded by tree width (W <= ceil(N/2)).
  - **Approach 3 (Iterative DFS with Stack):** Emulates recursion stack on the managed heap using an explicit `Stack<(TreeNode, int)>`.
- **4.2 Step-by-Step Natural Progression Flow:**
  1. **Handle the empty tree first:** If `root` is `null`, return `0` immediately so you never dereference a null pointer.
  2. **Explore both subtrees:** Either recurse into `root.left` and `root.right` (DFS), or seed a queue with `root` and snapshot `queue.Count` at the start of each level (BFS).
  3. **Protect your queue or stack:** In BFS, only enqueue children that are non-null so you do not waste work or miscount levels.
  4. **Combine and return:** In DFS, return `1 + max(leftDepth, rightDepth)` upward; in BFS, increment `depth` once per outer loop iteration and return it when the queue empties.
- **4.3 Alternative Approaches Analysis:**
  - Morris Traversal computes depth in O(1) auxiliary space by modifying tree pointers, but adds substantial pointer mutation complexity with two traversals per edge.
- **4.4 Multi-Dimensional Complexity & Trade-Off Matrix:**

| Approach | Time (Best/Avg/Worst) | Aux Space (Avg) | Aux Space (Worst) | Output Space | Cache Locality | Streaming Suitability |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Recursive Post-Order DFS** | O(N) | O(log N) stack | O(N) stack | O(1) | High (call stack) | Low (requires full tree) |
| **Iterative BFS Queue** | O(N) | O(W) ~ O(N/2) | O(N/2) | O(1) | Medium (Queue heap) | High (Level streaming) |
| **Iterative DFS Stack** | O(N) | O(log N) heap | O(N) heap | O(1) | Medium | Low |

- **4.5 What to Say Out Loud (Interview Talk Track):**
  > *"First, let me confirm: an empty tree has depth 0, and a single node has depth 1. A brute-force way would be to enumerate every root-to-leaf path, which could re-visit upper nodes many times in O(N * H) work. Instead, notice that a node's depth is just `1 + max(depth(left), depth(right))`. With bottom-up post-order DFS, we visit each node once in O(N) time. Auxiliary space is O(H) for the recursion stack—O(log N) if balanced, O(N) if skewed—and output space is O(1) since we just return an integer. If stack overflow on a skewed tree is a concern, we can swap to an iterative BFS queue with level-size snapshots."*

### 5. Production Implementations (C# & Python)

#### C# (.NET 8/9)

```csharp
// ============================================================================
// ARCHITECTURE ANCHOR: Maximum Depth of Binary Tree
// Primary: Recursive Post-Order DFS (Minimalist, O(N) Time, O(H) Auxiliary Stack)
// Secondary: Iterative Queue BFS (Stack-Safe, O(N) Time, O(W) Auxiliary Queue)
// Invariant: Depth(u) = 1 + max(Depth(u.left), Depth(u.right))
// ============================================================================

public class Solution
{
    /// <summary>
    /// Computes maximum depth using recursive bottom-up post-order DFS.
    /// Eliminates redundant path traversals by solving subproblems bottom-up.
    /// </summary>
    public int MaxDepth(TreeNode root)
    {
        // Decision Gate: Base case: Null pointer represents an empty subtree of depth 0
        if (root == null)
        {
            return 0;
        }

        // Subproblem Exploration: Compute heights of left and right child subtrees
        int leftDepth = MaxDepth(root.left);
        int rightDepth = MaxDepth(root.right);

        // Core Rule: Current node depth is 1 plus max child branch depth
        return 1 + Math.Max(leftDepth, rightDepth);
    }
}

public class SolutionBfs
{
    /// <summary>
    /// Computes maximum depth using queue-based level order traversal (BFS).
    /// Stack-safe against degenerate skewed binary trees.
    /// </summary>
    public int MaxDepth(TreeNode root)
    {
        // Edge Gate: Empty tree contains zero levels
        if (root == null)
        {
            return 0;
        }

        // Queue holds active frontier nodes of the current level
        var queue = new Queue<TreeNode>();
        queue.Enqueue(root);
        int depth = 0;

        while (queue.Count > 0)
        {
            // Snapshot Gate: Freeze queue count to consume exactly one horizontal level
            int levelSize = queue.Count;
            depth++;

            for (int i = 0; i < levelSize; i++)
            {
                TreeNode current = queue.Dequeue();

                // Frontier Expansion: Only enqueue non-null children
                if (current.left != null)
                {
                    queue.Enqueue(current.left);
                }

                if (current.right != null)
                {
                    queue.Enqueue(current.right);
                }
            }
        }

        return depth;
    }
}
```

#### Python (3.11+)

```python
from collections import deque
from typing import Optional


class Solution:
    """Computes maximum depth using bottom-up post-order DFS."""

    def maxDepth(self, root: Optional[TreeNode]) -> int:
        # Base Gate: An empty subtree has depth 0
        if root is None:
            return 0

        # Subproblem Exploration: Query left and right subtree heights
        left_depth = self.maxDepth(root.left)
        right_depth = self.maxDepth(root.right)

        # Core Rule: Current depth is 1 plus the deeper child branch
        return 1 + max(left_depth, right_depth)


class SolutionBfs:
    """Computes maximum depth using iterative level-order BFS (stack-safe)."""

    def maxDepth(self, root: Optional[TreeNode]) -> int:
        if root is None:
            return 0

        queue: deque[TreeNode] = deque([root])
        depth = 0

        while queue:
            # Snapshot Gate: Drain exactly the nodes belonging to the current level
            level_size = len(queue)
            depth += 1

            for _ in range(level_size):
                current = queue.popleft()
                if current.left is not None:
                    queue.append(current.left)
                if current.right is not None:
                    queue.append(current.right)

        return depth
```

---

## 49. Same Tree (LeetCode #100)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟢 Easy |
| **Priority** | ⚪ Reinforcement |
| **Pattern Tags** | `#binary-tree` `#structural-dfs` `#parallel-traversal` `#isomorphism` |
| **LeetCode Link** | [Same Tree](https://leetcode.com/problems/same-tree/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given the roots of two binary trees `p` and `q`, determine if they are structurally identical and have the exact same node values.
- **Key Constraints:**
  - Number of nodes in both trees in [0, 100].
  - Node values in range [-10^4, 10^4].
- **Senior Edge Cases to Defend:**
  - Both trees empty (`p == null && q == null` => true).
  - Asymmetric structure (`p == null ^ q == null` => false).
  - Matching topologies with mismatched node values (`p.val != q.val` => false).
  - Mirrored structures (left/right children transposed => false).

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Simultaneous synchronized lockstep traversal over two tree topologies. Early short-circuiting on the first structural or value divergence.
- **Sample 1:**
  - **Input:** `p = [1, 2, 3]`, `q = [1, 2, 3]` => `true`
- **Sample 2:**
  - **Input:** `p = [1, 2]`, `q = [1, null, 2]` => `false`

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)
- **3.1 The Intuitive Spark & Conceptual Metaphor:**
  - *Dual-Robot Synchronized Exploration:* Two robots start at `root(p)` and `root(q)`. At every tick, both robots inspect their current node:
    1. Do both stand in empty space? Match.
    2. Does one stand in empty space while the other stands on a node? Structural breach.
    3. Do the values on their ground match? If not, value breach.
    4. Both step left simultaneously, then both step right simultaneously.
- **3.2 The Naive Bottleneck & Redundant Computation:**
  - Serializing both trees into pre-order strings with null markers and comparing strings allocates O(N) string memory and cannot short-circuit on root mismatch.
  - Direct paired traversal terminates at the exact first point of divergence in O(1) best-case time.
- **3.3 The Breakthrough Insight & Why It Works:**
  Two trees are identical if and only if they match right where you are standing *and* their left and right subtrees also match:
  - If both `p` and `q` are `null`, you have reached the exact same empty boundary in both trees, so return `true`.
  - If only one of them is `null`, one tree has a node where the other has empty space, so return `false`.
  - If both exist but `p.val != q.val`, the values disagree, so return `false`.
  - Otherwise, check the left children together and the right children together. Because `&&` short-circuits, the moment any mismatch is found in the left subtree, we stop immediately without ever touching the right subtree.
- **3.4 Decision Table for Paired Pointers `(currP, currQ)`:**

  | Condition | Interpretation & Action |
  | :--- | :--- |
  | `currP == null && currQ == null` | Identical empty boundaries -> Return `true` |
  | `currP == null || currQ == null` | Structural divergence -> Return `false` |
  | `currP.val != currQ.val` | Value divergence -> Return `false` |
  | `currP.val == currQ.val` | Matched -> Recurse left AND right |
- **3.5 Decision Rules & How to Step Through It:**
  Walk through the four checks in strict order:
  1. Are both pointers `null`? Return `true`.
  2. Is only one pointer `null`? Return `false`.
  3. Do their `.val` fields differ? Return `false`.
  4. If all three pass, return `IsSameTree(p.left, q.left) && IsSameTree(p.right, q.right)`.
- **3.6 Concrete Step-by-Step State Trace (Happy Path & Edge Cases):**
  - **Happy Path / Structural Mismatch Input:** `p = [1, 2]`, `q = [1, null, 2]`

  | Step | Node Pair `(p, q)` | Nullity Check | Value Check | Outcome / Action |
  | :--- | :--- | :--- | :--- | :--- |
  | 1 | `(1, 1)` | Both non-null | 1 == 1 (Pass) | Recurse left `(p.left, q.left)` |
  | 2 | `(2, null)` | `p != null, q == null` | N/A | **FAIL**: Structural divergence detected. Return `false` immediately. |

  - **Edge Case 1 — Both Trees Empty (`p = null, q = null`):**
    1. **Step 1:** Gate 1 (`p == null && q == null`) triggers immediately and returns `true`.
  - **Edge Case 2 — Same Shape, Mismatched Values (`p = [1, 2], q = [1, 3]`):**
    1. **Step 1:** `(1, 1)` passes nullity and `1 == 1`, so we recurse left to `(2, 3)`.
    2. **Step 2:** `(2, 3)` passes nullity, but `2 != 3` fails Gate 3 and returns `false` right away.
- **3.7 Pattern Recognition Trigger (How to Spot This in Unseen Problems):**
  Reach for **synchronized dual-pointer tree DFS** whenever you need to compare two trees (or two subtrees of the same tree, like *Symmetric Tree* or *Subtree of Another Tree*) node-by-node in lockstep. Passing `(nodeA, nodeB)` together lets you bail out on the very first structural or value mismatch.

### 4. Approach & Complexity Deconstruction
- **4.1 Anchor Points & Approach Selection Criteria:**
  - **Recursive DFS:** Default choice for readability and immediate short-circuiting.
  - **Iterative BFS (Paired Queue):** Production choice when tree depth is unbounded and stack overflow is a risk.
- **4.2 Step-by-Step Natural Progression Flow:**
  1. **Check empty boundaries first:** Handle the cases where both nodes are `null` (`true`) or only one is `null` (`false`).
  2. **Compare current values:** If `p.val != q.val`, return `false` immediately before doing any deeper work.
  3. **Recurse or enqueue pairs:** Check `(p.left, q.left)` and `(p.right, q.right)` together.
  4. **Combine results:** Return `true` only if both the left pair and the right pair match.
- **4.3 Alternative Approaches Analysis:**
  - Iterative DFS with dual stacks: Behaves identically to BFS queue, with LIFO traversal order.
- **4.4 Multi-Dimensional Complexity & Trade-Off Matrix:**

| Approach | Time (Best) | Time (Avg) | Time (Worst) | Aux Space (Avg) | Aux Space (Worst) | Output Space | Cache Locality |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Recursive DFS** | O(1) | O(min(N, M)) | O(min(N, M)) | O(log(min(N, M))) | O(min(N, M)) | O(1) | High |
| **Iterative Paired BFS** | O(1) | O(min(N, M)) | O(min(N, M)) | O(min(W_1, W_2)) | O(min(N, M)) | O(1) | Medium |

- **4.5 What to Say Out Loud (Interview Talk Track):**
  > *"A naive approach would serialize both trees with null markers into strings or arrays and compare them, which allocates O(N + M) extra memory and can't stop early if the roots already differ. Instead, I can walk both trees in lockstep with two pointers `(p, q)`. At each step, if both are null they match; if only one is null or their values differ, we short-circuit and return `false` right away. Otherwise, we recurse on `(p.left, q.left)` and `(p.right, q.right)`. That runs in O(min(N, M)) time, O(min(H1, H2)) auxiliary stack space, and O(1) output space."*

### 5. Production Implementations (C# & Python)

#### C# (.NET 8/9)

```csharp
// ============================================================================
// ARCHITECTURE ANCHOR: Same Tree
// Primary: Recursive Synchronized DFS (O(min(N, M)) Time, O(min(H1, H2)) Stack)
// Secondary: Iterative Paired Queue BFS (Stack-Safe, Explicit State)
// ============================================================================

public class Solution
{
    /// <summary>
    /// Evaluates topological and value identity using synchronized recursive DFS.
    /// Short-circuits at the first point of divergence.
    /// </summary>
    public bool IsSameTree(TreeNode p, TreeNode q)
    {
        // Gate 1: Both nodes null confirms identical empty boundary
        if (p == null && q == null)
        {
            return true;
        }

        // Gate 2: Exactly one node null confirms structural asymmetry
        if (p == null || q == null)
        {
            return false;
        }

        // Gate 3: Node values must match exactly
        if (p.val != q.val)
        {
            return false;
        }

        // Gate 4: Both left subtrees AND both right subtrees must match
        return IsSameTree(p.left, q.left) && IsSameTree(p.right, q.right);
    }
}

public class SolutionIterative
{
    /// <summary>
    /// Evaluates tree identity iteratively using a synchronized paired FIFO queue.
    /// Completely immune to call stack overflow.
    /// </summary>
    public bool IsSameTree(TreeNode p, TreeNode q)
    {
        var queue = new Queue<(TreeNode NodeP, TreeNode NodeQ)>();
        queue.Enqueue((p, q));

        while (queue.Count > 0)
        {
            var (nodeP, nodeQ) = queue.Dequeue();

            // Matched leaves: nothing further to explore below this branch
            if (nodeP == null && nodeQ == null)
            {
                continue;
            }

            // Asymmetric presence detected
            if (nodeP == null || nodeQ == null)
            {
                return false;
            }

            // Value divergence detected
            if (nodeP.val != nodeQ.val)
            {
                return false;
            }

            // Enqueue synchronized left children and right children
            queue.Enqueue((nodeP.left, nodeQ.left));
            queue.Enqueue((nodeP.right, nodeQ.right));
        }

        return true;
    }
}
```

#### Python (3.11+)

```python
from collections import deque
from typing import Optional


class Solution:
    """Checks structural and value equality using synchronized recursive DFS."""

    def isSameTree(self, p: Optional[TreeNode], q: Optional[TreeNode]) -> bool:
        # Gate 1: Both empty boundaries match
        if p is None and q is None:
            return True

        # Gate 2: One empty and one non-empty means structural mismatch
        if p is None or q is None:
            return False

        # Gate 3: Values must match at the current position
        if p.val != q.val:
            return False

        # Gate 4: Short-circuiting AND checks left subtrees then right subtrees
        return self.isSameTree(p.left, q.left) and self.isSameTree(p.right, q.right)


class SolutionIterative:
    """Checks tree equality iteratively using a paired FIFO queue."""

    def isSameTree(self, p: Optional[TreeNode], q: Optional[TreeNode]) -> bool:
        queue: deque[tuple[Optional[TreeNode], Optional[TreeNode]]] = deque([(p, q)])

        while queue:
            node_p, node_q = queue.popleft()

            if node_p is None and node_q is None:
                continue
            if node_p is None or node_q is None:
                return False
            if node_p.val != node_q.val:
                return False

            queue.append((node_p.left, node_q.left))
            queue.append((node_p.right, node_q.right))

        return True
```

---

## 50. Invert Binary Tree (LeetCode #226)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟢 Easy |
| **Priority** | ⚪ Reinforcement |
| **Pattern Tags** | `#binary-tree` `#dfs-postorder` `#bfs-queue` `#pointer-rewiring` |
| **LeetCode Link** | [Invert Binary Tree](https://leetcode.com/problems/invert-binary-tree/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given the `root` of a binary tree, invert the tree (produce its mirror reflection) and return its root.
- **Key Constraints:**
  - Number of nodes in [0, 100].
  - Node values in [-100, 100].
- **Senior Edge Cases to Defend:**
  - Empty tree (`root == null` => null).
  - Single node tree => return unchanged.
  - Skewed tree (all left children become all right children).

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** At every node in the tree, swap its left child reference with its right child reference, and recursively or iteratively repeat for all subtrees.
- **Sample 1:**
  - **Input:** `root = [4, 2, 7, 1, 3, 6, 9]`
  - **Output:** `[4, 7, 2, 9, 6, 3, 1]`

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)
- **3.1 The Intuitive Spark & Conceptual Metaphor:**
  - *Bilateral Joint Reflection:* Imagine each node is a swivel joint connecting two mechanical arms. Inverting the tree simply means visiting every joint and flipping the left and right arms across the vertical midline.
- **3.2 The Naive Bottleneck & Redundant Computation:**
  - Constructing a new tree allocates O(N) extra heap nodes and triggers GC pressure. In-place pointer rewiring transforms the tree with zero heap allocation.
- **3.3 The Breakthrough Insight & Why It Works:**
  To mirror an entire tree, you only need to do two things at every node: invert its left subtree, invert its right subtree, and swap the two child pointers (`root.left` and `root.right`).
  - You can do the swap *after* recursing (post-order) or *before* recursing (pre-order) — both produce the exact same mirror image.
  - Just avoid doing the swap *in between* the left and right recursive calls (in-order)! If you recurse left, swap `left` and `right`, and then recurse into the *new* `right` (which was the original `left`), you end up inverting one side twice and leaving the other side untouched.
- **3.4 Visual Pointer Swap at Node `u`:**

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    U1["🌳 Node u (Before)"] --> L1["⬅️ Old Left"]
    U1 --> R1["➡️ Old Right"]
    U2["🪞 Node u (After)"] --> R2["⬅️ Inverted Old Right"]
    U2 --> L2["➡️ Inverted Old Left"]

    style U1 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style U2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style L1 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style R1 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style R2 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style L2 fill:#fff3e0,stroke:#ef6c00,color:#e65100
```
- **3.5 Decision Rules & How to Step Through It:**
  - If `root == null`, there is nothing to flip, so return `null`.
  - Otherwise, recursively invert `root.left` and `root.right`, then swap them: `root.left = invertedRight; root.right = invertedLeft;`.
  - In the iterative BFS version, dequeue a node, swap its `left` and `right` pointers on the spot, and enqueue whichever children are non-null.
- **3.6 Concrete Step-by-Step State Trace (Happy Path & Edge Cases):**
  - **Happy Path Input:** `[4, 2, 7]`

  | Step | Active Node | Pre-Swap Left / Right | Post-Swap Left / Right | Recursive Status |
  | :--- | :--- | :--- | :--- | :--- |
  | 1 | 4 | Left: 2, Right: 7 | Wait for children first | Drill into Left (2) |
  | 2 | 2 | Left: null, Right: null | Left -> null, Right -> null | Return 2 |
  | 3 | 7 | Left: null, Right: null | Left -> null, Right -> null | Return 7 |
  | 4 | 4 | Left: 2, Right: 7 | Swap: Left -> 7, Right -> 2 | Complete. Return 4 |

  - **Edge Case 1 — Empty Tree (`root = null`):**
    1. **Step 1:** `InvertTree(null)` hits `if (root == null) return null;` and returns `null` immediately.
  - **Edge Case 2 — Skewed Left-Only Tree (`[1, 2, null, 3]`):**
    1. **Step 1:** At `3` (leaf), `left` and `right` are `null`, so `3` returns unchanged.
    2. **Step 2:** At `2`, `left` was `3` and `right` was `null`. Swapping sets `2.left = null` and `2.right = 3`.
    3. **Step 3:** At `1`, `left` was `2` and `right` was `null`. Swapping sets `1.left = null` and `1.right = 2`, turning the left-skewed chain into a right-skewed chain `[1, null, 2, null, 3]`.
- **3.7 Pattern Recognition Trigger (How to Spot This in Unseen Problems):**
  Reach for **in-place recursive pointer rewiring** whenever a problem asks you to reshape, mirror, flatten, or prune an existing tree without allocating a brand-new copy. Always check whether the rewiring order matters (pre-order vs. post-order vs. in-order) so you never accidentally traverse a pointer you just overwrote.

### 4. Approach & Complexity Deconstruction
- **4.1 Anchor Points & Approach Selection Criteria:**
  - **Recursive Post-Order DFS:** Most idiomatic and mathematically clean.
  - **Iterative BFS Queue:** Recommended if the call stack limit is a concern, performing local pointer swaps level-by-level.
- **4.2 Step-by-Step Natural Progression Flow:**
  1. **Guard against empty subtrees:** If `root == null`, return `null` immediately.
  2. **Transform the children:** Recursively invert `root.left` and `root.right` (or enqueue them in BFS).
  3. **Rewire the current node:** Swap `root.left` and `root.right` so the inverted right subtree becomes the new left child and vice versa.
  4. **Return the root:** Hand the updated `root` back to the caller.
- **4.3 Alternative Approaches Analysis:**
  - Pre-order traversal swaps pointers first, then recursively inverts `root.left` and `root.right`. Time and space are identical to post-order.
- **4.4 Multi-Dimensional Complexity & Trade-Off Matrix:**

| Approach | Time (Best/Avg/Worst) | Aux Space (Avg) | Aux Space (Worst) | Output Space | In-Place Mutability |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Recursive DFS** | O(N) | O(log N) stack | O(N) stack | O(1) | Yes (Mutates input) |
| **Iterative BFS** | O(N) | O(W) ~ O(N/2) | O(N/2) | O(1) | Yes (Mutates input) |

- **4.5 What to Say Out Loud (Interview Talk Track):**
  > *"First, let me confirm whether we are allowed to mutate the tree in-place rather than cloning new nodes. Cloning would allocate O(N) extra heap nodes, whereas rewiring pointers in-place uses zero heap allocations for nodes. At every node, I just need to invert its left and right subtrees and swap the two child pointers. Doing this with post-order DFS visits every node once in O(N) time, uses O(H) auxiliary recursion stack space, and O(1) output space since we return the original root reference."*

### 5. Production Implementations (C# & Python)

#### C# (.NET 8/9)

```csharp
// ============================================================================
// ARCHITECTURE ANCHOR: Invert Binary Tree
// Primary: Recursive Bottom-Up DFS (O(N) Time, O(H) Stack)
// Secondary: Iterative Queue BFS (O(N) Time, O(W) Queue)
// Invariant: For every node u, u.left = Invert(oldRight) and u.right = Invert(oldLeft)
// ============================================================================

public class Solution
{
    /// <summary>
    /// Inverts binary tree in-place using recursive post-order DFS.
    /// </summary>
    public TreeNode InvertTree(TreeNode root)
    {
        // Base Gate: Empty subtree requires no transformation
        if (root == null)
        {
            return null;
        }

        // Subtree Inversion: Invert child subtrees before rewiring parent pointers
        TreeNode invertedLeft = InvertTree(root.left);
        TreeNode invertedRight = InvertTree(root.right);

        // Cross-wire the inverted child branches
        root.left = invertedRight;
        root.right = invertedLeft;

        return root;
    }
}

public class SolutionBfs
{
    /// <summary>
    /// Inverts binary tree iteratively level-by-level using a FIFO queue.
    /// </summary>
    public TreeNode InvertTree(TreeNode root)
    {
        if (root == null)
        {
            return null;
        }

        var queue = new Queue<TreeNode>();
        queue.Enqueue(root);

        while (queue.Count > 0)
        {
            TreeNode current = queue.Dequeue();

            // Local In-Place Swap of child references
            TreeNode temp = current.left;
            current.left = current.right;
            current.right = temp;

            // Enqueue non-null children to continue iterative reflection
            if (current.left != null)
            {
                queue.Enqueue(current.left);
            }

            if (current.right != null)
            {
                queue.Enqueue(current.right);
            }
        }

        return root;
    }
}
```

#### Python (3.11+)

```python
from collections import deque
from typing import Optional


class Solution:
    """Inverts a binary tree in-place using recursive post-order DFS."""

    def invertTree(self, root: Optional[TreeNode]) -> Optional[TreeNode]:
        # Base Gate: Empty subtree needs no swap
        if root is None:
            return None

        # Invert both subtrees first, then swap child pointers
        inverted_left = self.invertTree(root.left)
        inverted_right = self.invertTree(root.right)
        root.left, root.right = inverted_right, inverted_left

        return root


class SolutionBfs:
    """Inverts a binary tree iteratively level-by-level using a queue."""

    def invertTree(self, root: Optional[TreeNode]) -> Optional[TreeNode]:
        if root is None:
            return None

        queue: deque[TreeNode] = deque([root])
        while queue:
            current = queue.popleft()
            # Swap left and right references in-place
            current.left, current.right = current.right, current.left

            if current.left is not None:
                queue.append(current.left)
            if current.right is not None:
                queue.append(current.right)

        return root
```

---

## 51. Binary Tree Level Order Traversal (LeetCode #102)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#binary-tree` `#bfs` `#queue-snapshot` `#level-partitioning` |
| **LeetCode Link** | [Binary Tree Level Order Traversal](https://leetcode.com/problems/binary-tree-level-order-traversal/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given the `root` of a binary tree, return the level order traversal of its nodes' values (i.e., from left to right, level by level as a list of lists).
- **Key Constraints:**
  - Number of nodes in [0, 2000].
  - Node values in [-1000, 1000].
- **Senior Edge Cases to Defend:**
  - Empty tree (`root == null` => return empty list `[]`, not `[[]]`).
  - Skewed tree (each level contains exactly one element; list of N singleton lists).
  - Unbalanced tree with unequal branch depths.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Walk the tree breadth-first with a queue, and capture the queue's size at the start of each level so you know exactly how many nodes belong to the current row before their children get mixed in.
- **Sample 1:**
  - **Input:** `root = [3, 9, 20, null, null, 15, 7]`
  - **Output:** `[[3], [9, 20], [15, 7]]`

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)
- **3.1 The Intuitive Spark & Conceptual Metaphor:**
  - *Generational Staging Area:* Think of a FIFO queue as an airport terminal boarding lounge. Before boarding starts for Flight d, we count how many passengers are currently seated (`levelSize = queue.Count`). We process exactly that many passengers onto the plane. Any companions or children they bring are escorted to the seating area for Flight d+1.
- **3.2 The Naive Bottleneck & Redundant Computation:**
  - Running K separate depth-targeted DFS traversals (e.g. `PrintLevel(d)`) recalculates ancestor paths repeatedly, taking O(N * H) = O(N^2) time.
  - A single-pass BFS with queue snapshotting achieves guaranteed O(N) linear time.
- **3.3 The Breakthrough Insight & Why It Works:**
  In a plain BFS queue, nodes from the current level and the next level sit right next to each other. The trick is to take a quick headcount (`levelSize = queue.Count`) at the start of each outer loop iteration:
  - Everything currently in the queue belongs to the current level.
  - As you dequeue those `levelSize` nodes one by one, you append their non-null left and right children to the back of the queue.
  - Because you stop the inner loop after exactly `levelSize` pops, none of the newly added children are touched until the next outer iteration. Every level comes out cleanly grouped in left-to-right order in a single O(N) pass.
- **3.4 How the Level Snapshot Works:**
  1. **Before the inner loop:** The queue contains only the nodes of the current level, and `levelSize` records their exact count.
  2. **During the inner loop (`levelSize` steps):** Pop each node from the front, add its value to `currentLevel`, and push its non-null left and right children to the back of the queue.
  3. **After the inner loop:** All nodes from the current level are done, and the queue now holds only the nodes for the very next level.
- **3.5 Decision Rules & How to Step Through It:**
  - Keep looping while the queue is non-empty (`while (queue.Count > 0)`).
  - At the top of each outer iteration, freeze `int levelSize = queue.Count;`.
  - Only enqueue `node.left` and `node.right` when they are non-null so `null` placeholders never pollute the level count.
- **3.6 Concrete Step-by-Step State Trace (Happy Path & Edge Cases):**
  - **Happy Path Input:** `[3, 9, 20, null, null, 15, 7]`

  | Outer Iteration | Queue Snapshot (`levelSize`) | Dequeued Values | Enqueued Children | Appended Level List |
  | :--- | :--- | :--- | :--- | :--- |
  | Iter 1 | 1 (`[3]`) | 3 | 9, 20 | `[3]` |
  | Iter 2 | 2 (`[9, 20]`) | 9, 20 | 15, 7 | `[9, 20]` |
  | Iter 3 | 2 (`[15, 7]`) | 15, 7 | None | `[15, 7]` |
  | Terminate | 0 | None | None | Return `[[3], [9, 20], [15, 7]]` |

  - **Edge Case 1 — Empty Tree (`root = null`):**
    1. **Step 1:** The guard `if (root == null) return result;` triggers immediately.
    2. **Step 2:** It returns `[]` (an empty list, *not* `[[]]`).
  - **Edge Case 2 — Right-Skewed Tree (`[1, null, 2, null, 3]`):**
    1. **Iter 1:** `levelSize = 1` (`[1]`), pops `1`, enqueues `2`, appends `[1]`.
    2. **Iter 2:** `levelSize = 1` (`[2]`), pops `2`, enqueues `3`, appends `[2]`.
    3. **Iter 3:** `levelSize = 1` (`[3]`), pops `3`, enqueues nothing, appends `[3]`.
    4. **Result:** `[[1], [2], [3]]`.
- **3.7 Pattern Recognition Trigger (How to Spot This in Unseen Problems):**
  Reach for **BFS with a queue-size snapshot** whenever a problem cares about *rows, depths, or level boundaries*—for example: zigzag level order, right-side view of a tree, average of levels, minimum depth, or connecting next-right pointers. Anytime you need to know "where one level ends and the next begins," snapshot `queue.Count` before the inner loop.

### 4. Approach & Complexity Deconstruction
- **4.1 Anchor Points & Approach Selection Criteria:**
  - **Approach 1 (Iterative Queue BFS):** Standard industry paradigm. Highly intuitive, preserves strict left-to-right temporal order naturally.
  - **Approach 2 (Recursive DFS with Level Index):** Uses the result list index `level` to bucket values during DFS. Useful when BFS queue allocation is prohibited.
- **4.2 Step-by-Step Natural Progression Flow:**
  1. **Handle the empty tree:** If `root == null`, return an empty list `[]` right away.
  2. **Seed the queue and snapshot the level:** Push `root` into the queue, and at the top of each outer loop, record `levelSize = queue.Count`.
  3. **Pre-allocate and drain:** Create `currentLevel` with capacity `levelSize` (avoiding dynamic array resizing), then pop `levelSize` nodes, record their values, and enqueue non-null children.
  4. **Save the completed level:** Append `currentLevel` to `result` and repeat until the queue is empty.
- **4.3 Alternative Approaches Analysis:**
  - DFS recursion passing `level`: If `level == result.Count`, append a new empty list. Then `result[level].Add(node.val)`. Traverses left before right to maintain horizontal order.
- **4.4 Multi-Dimensional Complexity & Trade-Off Matrix:**

| Approach | Time (Best/Avg/Worst) | Aux Space (Avg) | Aux Space (Worst) | Output Space | Cache Locality |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Iterative BFS Queue** | O(N) | O(W) ~ O(N/2) | O(N/2) | O(N) | Medium |
| **Recursive DFS with Level** | O(N) | O(log N) stack | O(N) stack | O(N) | High |

- **4.5 What to Say Out Loud (Interview Talk Track):**
  > *"A naive approach would run a separate depth-limited DFS for each level `0, 1, 2, ...`, which re-walks upper nodes and takes O(N * H) time. Instead, we can do a single Breadth-First Search with a queue. The key trick is capturing `levelSize = queue.Count` at the start of each level so we only drain the current generation while their children queue up behind them. That visits every node once in O(N) time. Auxiliary space is O(W) for the queue—up to O(N/2) on the bottom level of a full tree—and output space is O(N) for the returned list of lists."*

### 5. Production Implementations (C# & Python)

#### C# (.NET 8/9)

```csharp
// ============================================================================
// ARCHITECTURE ANCHOR: Binary Tree Level Order Traversal
// Primary: Iterative Queue BFS with Frozen Level Horizon (O(N) Time, O(W) Aux)
// Secondary: Recursive DFS with Level Indexing (O(N) Time, O(H) Stack)
// ============================================================================

public class Solution
{
    /// <summary>
    /// Performs level order traversal using a FIFO queue with frozen level-size horizons.
    /// Pre-allocates inner lists to optimize GC heap allocations.
    /// </summary>
    public IList<IList<int>> LevelOrder(TreeNode root)
    {
        var result = new List<IList<int>>();
        if (root == null)
        {
            return result;
        }

        var queue = new Queue<TreeNode>();
        queue.Enqueue(root);

        while (queue.Count > 0)
        {
            // Snapshot queue count to isolate generation d from d+1
            int levelSize = queue.Count;
            var currentLevel = new List<int>(capacity: levelSize);

            for (int i = 0; i < levelSize; i++)
            {
                TreeNode node = queue.Dequeue();
                currentLevel.Add(node.val);

                // Child Frontier Expansion: Left-to-right order guaranteed
                if (node.left != null)
                {
                    queue.Enqueue(node.left);
                }

                if (node.right != null)
                {
                    queue.Enqueue(node.right);
                }
            }

            result.Add(currentLevel);
        }

        return result;
    }
}

public class SolutionDfs
{
    /// <summary>
    /// Performs level order traversal using recursive pre-order DFS with level indexing.
    /// </summary>
    public IList<IList<int>> LevelOrder(TreeNode root)
    {
        var result = new List<IList<int>>();
        DfsHelper(root, 0, result);
        return result;
    }

    private static void DfsHelper(TreeNode node, int level, List<IList<int>> result)
    {
        if (node == null)
        {
            return;
        }

        // Allocate a new level bucket when visiting this depth for the first time
        if (level == result.Count)
        {
            result.Add(new List<int>());
        }

        result[level].Add(node.val);

        // Recurse left first to ensure left-to-right horizontal ordering
        DfsHelper(node.left, level + 1, result);
        DfsHelper(node.right, level + 1, result);
    }
}
```

#### Python (3.11+)

```python
from collections import deque
from typing import Optional


class Solution:
    """Level-order traversal using a FIFO queue with level-size snapshots."""

    def levelOrder(self, root: Optional[TreeNode]) -> list[list[int]]:
        if root is None:
            return []

        result: list[list[int]] = []
        queue: deque[TreeNode] = deque([root])

        while queue:
            # Snapshot Gate: Isolate current generation from newly enqueued children
            level_size = len(queue)
            current_level: list[int] = []

            for _ in range(level_size):
                node = queue.popleft()
                current_level.append(node.val)

                if node.left is not None:
                    queue.append(node.left)
                if node.right is not None:
                    queue.append(node.right)

            result.append(current_level)

        return result


class SolutionDfs:
    """Level-order traversal using recursive pre-order DFS with depth buckets."""

    def levelOrder(self, root: Optional[TreeNode]) -> list[list[int]]:
        result: list[list[int]] = []

        def dfs(node: Optional[TreeNode], level: int) -> None:
            if node is None:
                return
            # Create a new bucket the first time we reach this depth
            if level == len(result):
                result.append([])
            result[level].append(node.val)
            dfs(node.left, level + 1)
            dfs(node.right, level + 1)

        dfs(root, 0)
        return result
```

---

## 52. Diameter of Binary Tree (LeetCode #543)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟢 Easy |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#binary-tree` `#tree-dp` `#dfs-postorder` `#bottom-up-height` |
| **LeetCode Link** | [Diameter of Binary Tree](https://leetcode.com/problems/diameter-of-binary-tree/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Return the length of the diameter of the tree. The diameter is the length of the longest path between any two nodes in a tree (measured in number of edges). The path does not necessarily need to pass through the root.
- **Key Constraints:**
  - Number of nodes in [1, 10^4].
  - Node values in [-100, 100].
- **Senior Edge Cases to Defend:**
  - Diameter path does NOT pass through root (e.g. concentrated in an unbalanced, deep left branch).
  - Single node tree => diameter is 0 edges (path between a node and itself has 0 edges).
  - Star tree where root connects to two deep leaf paths.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Tree DP with Dual Responsibility: At every node, compute its subtree height 1 + max(h_L, h_R) to return upwards to its parent, while simultaneously testing the candidate diameter passing through itself (h_L + h_R) against the global maximum.
- **Sample 1:**
  - **Input:** `root = [1, 2, 3, 4, 5]`
  - **Output:** `3` (path length between nodes 4 and 3: 4 -> 2 -> 1 -> 3, containing 3 edges).

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)
- **3.1 The Intuitive Spark & Conceptual Metaphor:**
  - *The Inverted Pendulum / Longest Arm Junction:* Every valid path between two nodes in a tree reaches a unique highest point: its lowest common turning ancestor. At that turning point u, the path consists of two downward arms: the longest downward branch into the left subtree, and the longest downward branch into the right subtree. The total edge count through u is simply Height(u.left) + Height(u.right).
- **3.2 The Naive Bottleneck & Redundant Computation:**
  - A brute-force approach calls `MaxDepth(node.left)` and `MaxDepth(node.right)` at every node, recalculating heights of subtrees over and over => O(N^2) time.
  - Post-order DP computes height bottom-up in a single pass => O(N) time.
- **3.3 The Breakthrough Insight & Why It Works:**
  Every simple path between two nodes in a tree goes *up* to some highest node `u` and then *down* into its left and right branches. That means every candidate path has a unique "turning point" `u`:
  - At any node `u`, the longest path that bends through `u` uses the deepest downward branch on its left (`leftH` edges) plus the deepest downward branch on its right (`rightH` edges), giving `leftH + rightH` edges total.
  - Meanwhile, `u`'s parent only cares about how far *downward* `u` can reach in a single straight arm, which is `1 + max(leftH, rightH)`.
  - So as we unwind from the leaves back up to the root in one post-order pass, each node does two jobs at once: it updates our global `maxDiameter` with `leftH + rightH`, and it returns `1 + max(leftH, rightH)` to its parent.
- **3.4 Visual Turning-Point Model:**

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    U["🎯 Turning Point u<br/>Candidate = h_L + h_R"] -->|"h_L edges"| L["⬅️ Left Subtree (L)"]
    U -->|"h_R edges"| R["➡️ Right Subtree (R)"]
    Parent["⬆️ Return to Parent:<br/>1 + max(h_L, h_R)"] -.-> U

    style U fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style L fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style R fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style Parent fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```
- **3.5 Decision Rules & How to Step Through It:**
  - If `node == null`, return `0` (an empty child adds `0` edges).
  - Recurse left and right to get `leftH` and `rightH`.
  - Test `leftH + rightH` against `maxDiameter` and keep the larger value.
  - Return `1 + Math.Max(leftH, rightH)` to the parent so it can compute its own arm length.
- **3.6 Concrete Step-by-Step State Trace (Happy Path & Edge Cases):**
  - **Happy Path Input:** `[1, 2, 3, 4, 5]`

  | Step | Node | Left Height | Right Height | Turning Diameter (h_L + h_R) | Global `maxDiameter` | Returned Height |
  | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
  | 1 | 4 | 0 | 0 | 0 | 0 | 1 |
  | 2 | 5 | 0 | 0 | 0 | 0 | 1 |
  | 3 | 2 | 1 (from 4) | 1 (from 5) | 2 | 2 | 2 |
  | 4 | 3 | 0 | 0 | 0 | 2 | 1 |
  | 5 | 1 | 2 (from 2) | 1 (from 3) | 3 | **3** | 3 |

  - **Edge Case 1 — Single-Node Tree (`root = [1]`):**
    1. **Step 1:** Both `1.left` and `1.right` are `null`, so `leftH = 0` and `rightH = 0`.
    2. **Step 2:** `maxDiameter = max(0, 0 + 0) = 0`. It returns `0` edges.
  - **Edge Case 2 — Diameter Does NOT Pass Through Root (`[1, 2, null, 3, 4, 5, null, null, 6]`):**
    1. **Step 1:** `5` returns height `1`; `3` (with child `5`) has `leftH = 1, rightH = 0`, updates `maxDiameter = 1`, returns height `2`.
    2. **Step 2:** `6` returns height `1`; `4` (with child `6`) has `leftH = 0, rightH = 1`, updates `maxDiameter = 1`, returns height `2`.
    3. **Step 3:** Node `2` sees `leftH = 2` (from `3`) and `rightH = 2` (from `4`). Its turning diameter is `2 + 2 = 4`, so `maxDiameter` jumps to `4`, and `2` returns height `3`.
    4. **Step 4:** Root `1` sees `leftH = 3, rightH = 0`. Its turning diameter is only `3 + 0 = 3`, which does *not* beat `4`. Final answer is `4`, proving the global tracker catches paths tucked inside a single subtree.
- **3.7 Pattern Recognition Trigger (How to Spot This in Unseen Problems):**
  Reach for **dual-purpose post-order Tree DP** whenever a problem asks for the best path *anywhere* in the tree (not necessarily through the root)—like *Binary Tree Maximum Path Sum*, *Longest Univalue Path*, or *Balanced Binary Tree*. The giveaway is that each node must return one value to its parent (a single downward branch) while updating a global answer using *both* branches combined.

### 4. Approach & Complexity Deconstruction
- **4.1 Anchor Points & Approach Selection Criteria:**
  - **Approach 1 (Post-Order with `ref int` Max):** High-performance, zero heap allocation, idiomatic in C#.
  - **Approach 2 (Pure Functional Tuple Return):** Returns `(Height, Diameter)` struct/tuple. Completely thread-safe and stateless, ideal in concurrent or functional programming paradigms.
- **4.2 Step-by-Step Natural Progression Flow:**
  1. **Initialize the global tracker:** Start with `maxDiameter = 0`.
  2. **Walk bottom-up:** Call your post-order height helper on `root`.
  3. **Track two numbers at each node:** Update `maxDiameter` with `leftHeight + rightHeight`, then return `1 + max(leftHeight, rightHeight)` to the caller.
  4. **Return the final record:** Once the recursion finishes at `root`, return `maxDiameter`.
- **4.3 Alternative Approaches Analysis:**
  - Pure functional approach avoids mutable outer variables by returning `(int Height, int MaxDiameter)` records.
- **4.4 Multi-Dimensional Complexity & Trade-Off Matrix:**

| Approach | Time (Best/Avg/Worst) | Aux Space (Avg) | Aux Space (Worst) | Output Space | Thread-Safety | Cache Locality |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Post-Order with Ref** | O(N) | O(log N) stack | O(N) stack | O(1) | Requires local state | High |
| **Functional Tuple Return** | O(N) | O(log N) stack | O(N) stack | O(1) | Fully Thread-Safe | High |

- **4.5 What to Say Out Loud (Interview Talk Track):**
  > *"A naive solution would stand at every node, compute the max depth of its left and right subtrees, and take `leftH + rightH`, which re-computes heights repeatedly in O(N^2) time. Notice that we are doing the exact same height work twice. Instead, I can combine both jobs into a single post-order DFS: each node returns its height `1 + max(leftH, rightH)` to its parent while simultaneously checking `leftH + rightH` against a global `maxDiameter`. That drops the runtime to O(N), uses O(H) auxiliary recursion stack space, and O(1) output space."*

### 5. Production Implementations (C# & Python)

#### C# (.NET 8/9)

```csharp
// ============================================================================
// ARCHITECTURE ANCHOR: Diameter of Binary Tree
// Primary: Post-Order DFS with Ref Global Max (O(N) Time, O(H) Stack)
// Secondary: Pure Functional Tuple Return (Thread-Safe, O(N) Time, O(H) Stack)
// Invariant: Diameter at u = Height(left) + Height(right)
// ============================================================================

public class Solution
{
    /// <summary>
    /// Computes tree diameter in a single post-order pass using a ref parameter.
    /// Avoids separate redundant height recalculations.
    /// </summary>
    public int DiameterOfBinaryTree(TreeNode root)
    {
        int maxDiameter = 0;
        ComputeHeight(root, ref maxDiameter);
        return maxDiameter;
    }

    private static int ComputeHeight(TreeNode node, ref int maxDiameter)
    {
        // Base Gate: Null leaves have zero height and contribute 0 edges
        if (node == null)
        {
            return 0;
        }

        // Post-Order Subtree Traversal: Bottom-up height calculation
        int leftHeight = ComputeHeight(node.left, ref maxDiameter);
        int rightHeight = ComputeHeight(node.right, ref maxDiameter);

        // Update global diameter if path turning at this node exceeds record
        maxDiameter = Math.Max(maxDiameter, leftHeight + rightHeight);

        // Return upward: Height of current subtree is 1 plus deepest branch
        return 1 + Math.Max(leftHeight, rightHeight);
    }
}

public class SolutionFunctional
{
    /// <summary>
    /// Pure functional formulation returning immutable value-tuples.
    /// Eliminates mutable reference state for full thread-safety.
    /// </summary>
    public int DiameterOfBinaryTree(TreeNode root)
    {
        return PostOrder(root).Diameter;
    }

    private static (int Height, int Diameter) PostOrder(TreeNode node)
    {
        if (node == null)
        {
            return (0, 0);
        }

        var (leftH, leftD) = PostOrder(node.left);
        var (rightH, rightD) = PostOrder(node.right);

        int height = 1 + Math.Max(leftH, rightH);
        int diameterThroughCurrent = leftH + rightH;
        int maxDiameter = Math.Max(diameterThroughCurrent, Math.Max(leftD, rightD));

        return (height, maxDiameter);
    }
}
```

#### Python (3.11+)

```python
from typing import Optional


class Solution:
    """Computes tree diameter in one post-order DFS pass."""

    def diameterOfBinaryTree(self, root: Optional[TreeNode]) -> int:
        max_diameter = 0

        def height(node: Optional[TreeNode]) -> int:
            nonlocal max_diameter
            if node is None:
                return 0

            left_h = height(node.left)
            right_h = height(node.right)

            # Candidate longest path turning at this node
            max_diameter = max(max_diameter, left_h + right_h)
            return 1 + max(left_h, right_h)

        height(root)
        return max_diameter


class SolutionFunctional:
    """Stateless tuple-returning post-order formulation (thread-safe)."""

    def diameterOfBinaryTree(self, root: Optional[TreeNode]) -> int:
        def post_order(node: Optional[TreeNode]) -> tuple[int, int]:
            if node is None:
                return (0, 0)

            left_h, left_d = post_order(node.left)
            right_h, right_d = post_order(node.right)

            curr_h = 1 + max(left_h, right_h)
            curr_d = max(left_h + right_h, left_d, right_d)
            return (curr_h, curr_d)

        return post_order(root)[1]
```

---

## 53. Validate Binary Search Tree (LeetCode #98)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#bst` `#dfs-range` `#inorder-traversal` `#bst-invariant` |
| **LeetCode Link** | [Validate Binary Search Tree](https://leetcode.com/problems/validate-binary-search-tree/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given the `root` of a binary tree, determine if it is a valid binary search tree (BST).
  - The left subtree of a node contains only nodes with keys strictly less than the node's key.
  - The right subtree of a node contains only nodes with keys strictly greater than the node's key.
  - Both left and right subtrees must also be valid binary search trees.
- **Key Constraints:**
  - Number of nodes in [1, 10^4].
  - Node values in range [-2^31, 2^31 - 1] (`int.MinValue` to `int.MaxValue`).
- **Senior Edge Cases to Defend:**
  - Nodes with values equal to `int.MinValue` or `int.MaxValue`. Initializing bounds to `int.MinValue` or `int.MaxValue` leads to false negatives. Must widen bounds to 64-bit `long` or use nullable `int?`.
  - Duplicate keys (`node.val == child.val` is invalid in strict BST definition).
  - Ancestor violations deep in subtrees (e.g. a node in the right subtree of the root whose value is smaller than the root).

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Either propagate permissible open intervals (low, high) top-down, or verify that an in-order traversal produces a strictly monotonically increasing sequence.
- **Sample 1:**
  - **Input:** `root = [2, 1, 3]` => `true`
- **Sample 2:**
  - **Input:** `root = [5, 1, 4, null, null, 3, 6]` => `false` (node 4 is in the right subtree of 5, but 4 < 5).

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)
- **3.1 The Intuitive Spark & Conceptual Metaphor:**
  - *The Narrowing Corridor:* Imagine walking down a tunnel where the left and right walls close in on you. At the root, the walls are at (-infinity, +infinity). When you take a left turn at a node u, the right wall snaps inward to u.val. When you take a right turn at node v, the left wall snaps inward to v.val. Every node must fit comfortably inside its corridor: low < node.val < high.
- **3.2 The Naive Bottleneck & Redundant Computation:**
  - Checking only local child relationships (node.left.val < node.val < node.right.val) is a classic trap: it fails to catch global ancestor violations (e.g. [5, 4, 6, null, null, 3, 7] where 3 is in 5's right subtree).
  - Computing subtree max and min for every node takes O(N^2) unless done bottom-up or via top-down range restriction.
- **3.3 The Breakthrough Insight & Why It Works:**
  Checking only a node's immediate children (`left.val < node.val < right.val`) is not enough because a node deep in the right subtree could still be smaller than the root. You have two clean ways to enforce the global rule:
  - **Top-Down Range Propagation:** Pass a strict open range `(minBound, maxBound)` down from the root, starting at `(-infinity, +infinity)`. Every time you turn left at `node`, `node.val` becomes the new ceiling (`maxBound`). Every time you turn right, `node.val` becomes the new floor (`minBound`). If any node falls outside `(minBound, maxBound)`, the BST is invalid.
  - **In-Order Monotonicity:** If you walk a valid BST in-order (`Left -> Root -> Right`), the values come out strictly sorted from smallest to largest. Tracking the previously visited node `prev` and checking `current.val <= prev.val` catches any violation immediately without needing `long` bounds.
- **3.4 Visual Corridor-Narrowing Model:**

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Root["🌳 Node 5<br/>(-inf, +inf)"] -->|"Left: upper bound = 5"| Left["✅ Node 1<br/>(-inf, 5)"]
    Root -->|"Right: lower bound = 5"| Right["❌ Node 4<br/>(5, +inf) — 4 &lt;= 5!"]

    style Root fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Left fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Right fill:#ffebee,stroke:#c62828,color:#b71c1c
```
- **3.5 Decision Rules & How to Step Through It:**
  - If `node == null`, return `true` (an empty subtree is always valid).
  - Check whether `node.val <= minBound || node.val >= maxBound`; if so, return `false` immediately.
  - Recurse left with `(minBound, node.val)` and recurse right with `(node.val, maxBound)`. Both must return `true`.
- **3.6 Concrete Step-by-Step State Trace (Happy Path & Edge Cases):**
  - **Happy Path / Invalid Ancestor Violation Input:** `[5, 1, 4, null, null, 3, 6]`

  | Step | Node | Permissible Range `(minBound, maxBound)` | In-Range Check | Decision / Next Action |
  | :--- | :--- | :--- | :--- | :--- |
  | 1 | 5 | (-infinity, +infinity) | -infinity < 5 < +infinity (Pass) | Recurse left with (-infinity, 5) |
  | 2 | 1 | (-infinity, 5) | -infinity < 1 < 5 (Pass) | Left/Right null => True |
  | 3 | 4 | (5, +infinity) | 4 <= 5 (**FAIL**) | **VIOLATION**: Node 4 violates lower bound 5. Return `false` immediately. |

  - **Edge Case 1 — `int.MinValue` Single-Node Tree (`root = [-2147483648]`):**
    1. **Step 1:** We start with `minBound = long.MinValue` (which is strictly less than `int.MinValue`) and `maxBound = long.MaxValue`.
    2. **Step 2:** `long.MinValue < -2147483648 < long.MaxValue` is `true`! (Had we used `int.MinValue` as the initial lower bound, `-2147483648 <= int.MinValue` would have falsely returned `false`.)
    3. **Step 3:** Both children are `null` (`true`), so we return `true`.
  - **Edge Case 2 — Duplicate Values (`[2, 2, 2]`):**
    1. **Step 1:** Root `2` passes `(-inf, +inf)`, recurses left with `(-inf, 2)`.
    2. **Step 2:** Left child `2` is checked against `(-inf, 2)`. Since `2 >= 2`, the strict inequality fails and returns `false`.
- **3.7 Pattern Recognition Trigger (How to Spot This in Unseen Problems):**
  Reach for **top-down range propagation `(low, high)`** whenever a parent node imposes a constraint on *all* descendants in a subtree (such as BST validation, reconstructing a BST from preorder, or finding nodes within a range). Reach for **in-order traversal with a `prev` pointer** whenever a BST problem asks about sorted order, duplicates, or adjacent elements (like *Minimum Absolute Difference in BST* or *Recover BST*).

### 4. Approach & Complexity Deconstruction
- **4.1 Anchor Points & Approach Selection Criteria:**
  - **Approach 1 (Top-Down Range DFS with `long`):** Extremely fast, prunes invalid subtrees high up in the tree. Defends against `int.MinValue` using 64-bit integer widening.
  - **Approach 2 (Iterative In-Order with `prev` pointer):** Avoids 64-bit integer widening completely; works purely on node-to-node comparison `prev.val < curr.val`. Supports early termination.
- **4.2 Step-by-Step Natural Progression Flow:**
  1. **Start with wide-open bounds:** Call `Validate(root, long.MinValue, long.MaxValue)` so even `int.MinValue` and `int.MaxValue` nodes fit inside the interval.
  2. **Check the current node against its corridor:** If `node.val <= minBound` or `node.val >= maxBound`, bail out with `false`.
  3. **Tighten the bounds as you descend:** Going left caps `maxBound` at `node.val`; going right raises `minBound` to `node.val`.
  4. **Require both subtrees to pass:** Return `true` only if both left and right calls succeed.
- **4.3 Alternative Approaches Analysis:**
  - Iterative in-order using explicit stack tracks `TreeNode prev`. Emits `false` the moment `prev != null && curr.val <= prev.val`.
- **4.4 Multi-Dimensional Complexity & Trade-Off Matrix:**

| Approach | Time (Best) | Time (Avg/Worst) | Aux Space (Avg) | Aux Space (Worst) | Output Space | Integer Overflow Risk |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Top-Down Range DFS (long)** | O(1) | O(N) | O(log N) stack | O(N) stack | O(1) | None (widened to 64-bit) |
| **Iterative In-Order Stack** | O(1) | O(N) | O(log N) stack | O(N) stack | O(1) | None (direct comparison) |

- **4.5 What to Say Out Loud (Interview Talk Track):**
  > *"A classic trap here is only checking `left.val < node.val < right.val`, which misses a node deep in the right subtree that's smaller than the root. A brute-force fix would scan each subtree for its min and max, taking O(N^2) time. Instead, we can pass a shrinking `(minBound, maxBound)` range down from the root—using 64-bit `long` bounds so `int.MinValue` and `int.MaxValue` don't cause false negatives. Every node is checked once in O(N) time, O(H) auxiliary stack space, and O(1) output space."*

### 5. Production Implementations (C# & Python)

#### C# (.NET 8/9)

```csharp
// ============================================================================
// ARCHITECTURE ANCHOR: Validate Binary Search Tree
// Primary: Top-Down Range Inheritance (O(N) Time, O(H) Stack, 64-bit bounds)
// Secondary: Iterative In-Order Traversal (O(N) Time, O(H) Stack, Zero Widening)
// Invariant: u.val in (low, high); left in (low, u.val); right in (u.val, high)
// ============================================================================

public class Solution
{
    /// <summary>
    /// Validates BST using top-down open range propagation.
    /// Employs 64-bit long bounds to defend against int.MinValue / int.MaxValue edge cases.
    /// </summary>
    public bool IsValidBST(TreeNode root)
    {
        return Validate(root, long.MinValue, long.MaxValue);
    }

    private static bool Validate(TreeNode node, long minBound, long maxBound)
    {
        // Base Gate: Empty subtree is unconditionally valid
        if (node == null)
        {
            return true;
        }

        // Range Gate: Node value must strictly reside inside open interval (minBound, maxBound)
        if (node.val <= minBound || node.val >= maxBound)
        {
            return false;
        }

        // Subtree Range Tightening:
        // Left child bounded from above by current node value
        // Right child bounded from below by current node value
        return Validate(node.left, minBound, node.val) &&
               Validate(node.right, node.val, maxBound);
    }
}

public class SolutionInOrder
{
    /// <summary>
    /// Validates BST by asserting strictly increasing order during iterative in-order walk.
    /// Completely avoids integer widening.
    /// </summary>
    public bool IsValidBST(TreeNode root)
    {
        var stack = new Stack<TreeNode>();
        TreeNode current = root;
        TreeNode prev = null;

        while (current != null || stack.Count > 0)
        {
            // Drill down to leftmost unvisited descendant
            while (current != null)
            {
                stack.Push(current);
                current = current.left;
            }

            current = stack.Pop();

            // In-order traversal of a strict BST must be strictly increasing
            if (prev != null && current.val <= prev.val)
            {
                return false;
            }

            prev = current;
            current = current.right;
        }

        return true;
    }
}
```

#### Python (3.11+)

```python
import math
from typing import Optional


class Solution:
    """Validates BST using top-down open interval bounds (-inf, +inf)."""

    def isValidBST(self, root: Optional[TreeNode]) -> bool:
        def validate(node: Optional[TreeNode], low: float, high: float) -> bool:
            if node is None:
                return True

            # Strict BST rule: node.val must sit strictly inside (low, high)
            if not (low < node.val < high):
                return False

            return validate(node.left, low, node.val) and validate(
                node.right, node.val, high
            )

        return validate(root, -math.inf, math.inf)


class SolutionInOrder:
    """Validates BST iteratively by checking strictly increasing in-order values."""

    def isValidBST(self, root: Optional[TreeNode]) -> bool:
        stack: list[TreeNode] = []
        current = root
        prev: Optional[TreeNode] = None

        while current is not None or stack:
            while current is not None:
                stack.append(current)
                current = current.left

            current = stack.pop()

            if prev is not None and current.val <= prev.val:
                return False

            prev = current
            current = current.right

        return True
```

---

## 54. Lowest Common Ancestor of a Binary Tree (LeetCode #236)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#binary-tree` `#dfs-postorder` `#lca` `#ancestor-search` |
| **LeetCode Link** | [Lowest Common Ancestor of a Binary Tree](https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-tree/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given a binary tree, find the lowest common ancestor (LCA) of two given nodes `p` and `q`. The LCA is defined between two nodes p and q as the lowest node T that has both p and q as descendants (where a node can be a descendant of itself).
- **Key Constraints:**
  - Number of nodes in [2, 10^5].
  - All `Node.val` are unique.
  - p != q, and both p and q are guaranteed to exist in the tree.
- **Senior Edge Cases to Defend:**
  - Direct ancestor-descendant relationship (p is the direct parent or ancestor of q; LCA is p).
  - Target nodes reside in opposite subtrees of the root (LCA is `root`).
  - Skewed tree where targets are at the bottom of a deep linked-list chain.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Bottom-up convergence: When a node's left recursion returns non-null and right recursion returns non-null, that node is the unique fork point (LCA).
- **Sample 1:**
  - **Input:** `root = [3, 5, 1, 6, 2, 0, 8, null, null, 7, 4]`, `p = 5`, `q = 1`
  - **Output:** `3`
- **Sample 2:**
  - **Input:** `root = [3, 5, 1, 6, 2, 0, 8, null, null, 7, 4]`, `p = 5`, `q = 4`
  - **Output:** `5` (since node 5 is an ancestor of 4).

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)
- **3.1 The Intuitive Spark & Conceptual Metaphor:**
  - *Rescue Flares at River Confluence:* Two search targets p and q launch distress flares upward. The signals travel up the branches toward the root.
    - If a junction receives a flare from its left branch AND a flare from its right branch, it is the lowest confluence where both paths converge => It is the LCA!
    - If a junction receives only one flare, it forwards that flare upward to its parent.
    - If a node is itself p or q, it starts the flare signal immediately and returns itself upward.
- **3.2 The Naive Bottleneck & Redundant Computation:**
  - Finding paths from root to p and root to q, storing them in lists, and finding the last common element requires O(N) extra memory for path storage and multiple traversals.
  - Post-order propagation requires zero auxiliary collections and identifies the LCA in a single pass.
- **3.3 The Breakthrough Insight & Why It Works:**
  Think about what each recursive call returns upward as a signal:
  - If you hit `null`, return `null` (neither target was found down this branch).
  - If you land directly on `p` or `q`, stop searching deeper and return that node immediately.
  - Otherwise, ask your left child (`left`) and your right child (`right`) what they found:
    - If *both* `left` and `right` return non-null, then `p` is in one subtree and `q` is in the other—so the current node is the exact fork where they meet (the LCA).
    - If only one side is non-null, forward that single signal upward (`left ?? right`).
  - **Why is it safe to stop searching below `p` if we hit `p` first?** Because there are only two possibilities for `q`: either `q` is tucked inside `p`'s subtree (in which case `p` itself is the LCA, so returning `p` is right), or `q` lives somewhere else in the tree (in which case `p` needs to bubble up to meet `q`'s signal at their shared ancestor, so returning `p` is *still* right!).
- **3.4 Visual Signal Confluence Model:**

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart BT
    L["🔦 Left Signal: Found p"] -->|"left != null"| U["🎯 Node u = LCA!"]
    R["🔦 Right Signal: Found q"] -->|"right != null"| U
    P1["🔦 Single Signal: p"] -->|"right == null"| Parent["⬆️ Parent forwards p upward"]

    style U fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style L fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style R fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style P1 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Parent fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
```
- **3.5 Decision Rules & How to Step Through It:**
  - If `root == null || root == p || root == q`, return `root` right away.
  - Search both subtrees: `left = LowestCommonAncestor(root.left, p, q)` and `right = LowestCommonAncestor(root.right, p, q)`.
  - If both `left` and `right` are non-null, you have found the fork—return `root`.
  - Otherwise, return whichever child returned a non-null node (`left ?? right`).
- **3.6 Concrete Step-by-Step State Trace (Happy Path & Edge Cases):**
  - **Happy Path Input:** `root = [3, 5, 1, 6, 2, 0, 8]`, `p = 5`, `q = 1`

  | Step | Node | Event / Condition | Returned Value Upward |
  | :--- | :--- | :--- | :--- |
  | 1 | 5 | Matches target `p` | Return node `5` |
  | 2 | 1 | Matches target `q` | Return node `1` |
  | 3 | 3 | `left = 5`, `right = 1` (Both non-null!) | Fork detected! Return node `3` (LCA) |

  - **Edge Case — Direct Ancestor-Descendant (`root = [3, 5, 1, 6, 2, 0, 8, null, null, 7, 4]`, `p = 5`, `q = 4`):**
    1. **Step 1:** At root `3`, we recurse left into `5`.
    2. **Step 2:** Node `5` matches `p`, so it immediately returns `5` upward without ever visiting `6`, `2`, `7`, or `4`.
    3. **Step 3:** Back at root `3`, we recurse right into `1` -> `0` and `8`. Neither is `p` or `q`, so `right` returns `null`.
    4. **Step 4:** At root `3`, `left = 5` and `right = null`. Since only one side is non-null, `3` forwards `left` (`5`) as the final answer—which is exact because `5` is an ancestor of `4`.
- **3.7 Pattern Recognition Trigger (How to Spot This in Unseen Problems):**
  Reach for **post-order signal bubbling** whenever you need to locate the meeting point of two target nodes in an *arbitrary* binary tree (no BST ordering). Remember: if the tree *is* a BST, you don't need to search both sides—you can steer left or right in O(H) time and O(1) space using value comparisons (`p.val < root.val && q.val < root.val`).

### 4. Approach & Complexity Deconstruction
- **4.1 Anchor Points & Approach Selection Criteria:**
  - **Approach 1 (Post-Order Recursive DFS):** The gold standard for LCA in arbitrary binary trees. O(N) time, O(H) stack, zero heap allocation.
  - **Approach 2 (Parent Map with Ancestor HashSet):** Used when nodes have `parent` pointers or when multiple online LCA queries must be answered over a static tree.
- **4.2 Step-by-Step Natural Progression Flow:**
  1. **Check for a target or empty branch:** If `root` is `null`, `p`, or `q`, return `root` immediately.
  2. **Search both subtrees:** Recurse on `root.left` and `root.right` to see which targets live below.
  3. **Detect the fork:** If both `left` and `right` return non-null, `root` is the lowest common ancestor—return `root`.
  4. **Bubble up a single signal:** Otherwise, return whichever side found a target (`left ?? right`).
- **4.3 Alternative Approaches Analysis:**
  - Parent pointer dictionary: Traverse with BFS/DFS recording parent pointers until both p and q are visited. Walk p up to root populating `HashSet<TreeNode>`. Walk q up until hitting the first node in the set.
- **4.4 Multi-Dimensional Complexity & Trade-Off Matrix:**

| Approach | Time (Best) | Time (Avg/Worst) | Aux Space (Avg) | Aux Space (Worst) | Output Space | Allocations |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Recursive DFS** | O(1) | O(N) | O(log N) stack | O(N) stack | O(1) | Zero heap |
| **Parent Pointer Map** | O(depth) | O(N) | O(N) heap | O(N) heap | O(1) | Dictionary + HashSet |

- **4.5 What to Say Out Loud (Interview Talk Track):**
  > *"A naive way would be to record the full root-to-node path for `p` and `q` in two lists and scan for the last matching node, which allocates O(N) extra path memory. Instead, I can solve this in a single post-order pass with zero extra collections. If a node is `null`, `p`, or `q`, I return it immediately. Otherwise I search left and right: if both sides return non-null, this node is the exact fork where `p` and `q` meet; if only one side is non-null, I bubble that signal upward. That runs in O(N) time, O(H) auxiliary recursion stack space, and O(1) output space."*

### 5. Production Implementations (C# & Python)

#### C# (.NET 8/9)

```csharp
// ============================================================================
// ARCHITECTURE ANCHOR: Lowest Common Ancestor of a Binary Tree
// Primary: Post-Order Recursive DFS (O(N) Time, O(H) Stack, Zero Allocations)
// Secondary: Parent Pointer Map + Ancestor HashSet (O(N) Time, O(N) Space)
// Invariant: If left != null && right != null, current node is the LCA confluence
// ============================================================================

public class Solution
{
    /// <summary>
    /// Finds LCA in a binary tree using bottom-up post-order signal propagation.
    /// </summary>
    public TreeNode LowestCommonAncestor(TreeNode root, TreeNode p, TreeNode q)
    {
        // Base Gate: Null reached OR current node matches one of the search targets
        if (root == null || root == p || root == q)
        {
            return root;
        }

        // Subtree Exploration: Search both left and right territories
        TreeNode left = LowestCommonAncestor(root.left, p, q);
        TreeNode right = LowestCommonAncestor(root.right, p, q);

        // Fork Confluence Gate: If both branches returned non-null, this node is the LCA
        if (left != null && right != null)
        {
            return root;
        }

        // Bubble Gate: Forward whichever target signal was discovered below
        return left ?? right;
    }
}

public class SolutionParentMap
{
    /// <summary>
    /// Finds LCA using parent pointers and an ancestor hash set.
    /// Ideal for scenarios with persistent trees or explicit parent pointers.
    /// </summary>
    public TreeNode LowestCommonAncestor(TreeNode root, TreeNode p, TreeNode q)
    {
        var parentMap = new Dictionary<TreeNode, TreeNode>();
        var stack = new Stack<TreeNode>();

        parentMap[root] = null;
        stack.Push(root);

        // Traverse until both p and q have their lineage captured
        while (!parentMap.ContainsKey(p) || !parentMap.ContainsKey(q))
        {
            TreeNode node = stack.Pop();

            if (node.left != null)
            {
                parentMap[node.left] = node;
                stack.Push(node.left);
            }

            if (node.right != null)
            {
                parentMap[node.right] = node;
                stack.Push(node.right);
            }
        }

        // Collect all ancestors of p into a hash set
        var ancestors = new HashSet<TreeNode>();
        TreeNode currP = p;
        while (currP != null)
        {
            ancestors.Add(currP);
            currP = parentMap[currP];
        }

        // Ascend from q; first intersection with p's ancestor set is the LCA
        TreeNode currQ = q;
        while (!ancestors.Contains(currQ))
        {
            currQ = parentMap[currQ];
        }

        return currQ;
    }
}
```

#### Python (3.11+)

```python
from typing import Optional


class Solution:
    """Finds LCA using bottom-up post-order DFS signal propagation."""

    def lowestCommonAncestor(
        self, root: Optional[TreeNode], p: TreeNode, q: TreeNode
    ) -> Optional[TreeNode]:
        # Base Gate: Stop if we hit None or either target node
        if root is None or root is p or root is q:
            return root

        left = self.lowestCommonAncestor(root.left, p, q)
        right = self.lowestCommonAncestor(root.right, p, q)

        # Fork Confluence: Both subtrees found a target -> current node is LCA
        if left is not None and right is not None:
            return root

        # Forward whichever non-None signal was found
        return left if left is not None else right


class SolutionParentMap:
    """Finds LCA iteratively using parent pointers and an ancestor set."""

    def lowestCommonAncestor(
        self, root: TreeNode, p: TreeNode, q: TreeNode
    ) -> TreeNode:
        parent_map: dict[TreeNode, Optional[TreeNode]] = {root: None}
        stack: list[TreeNode] = [root]

        # Walk until both p and q have recorded parents
        while p not in parent_map or q not in parent_map:
            node = stack.pop()
            if node.left is not None:
                parent_map[node.left] = node
                stack.append(node.left)
            if node.right is not None:
                parent_map[node.right] = node
                stack.append(node.right)

        ancestors: set[TreeNode] = set()
        curr: Optional[TreeNode] = p
        while curr is not None:
            ancestors.add(curr)
            curr = parent_map[curr]

        curr = q
        while curr not in ancestors:
            curr = parent_map[curr]  # type: ignore[assignment]

        return curr
```

---

## 55. Kth Smallest Element in a BST (LeetCode #230)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | 🔥 High |
| **Pattern Tags** | `#bst` `#inorder-traversal` `#stack` `#early-stopping` `#morris-traversal` |
| **LeetCode Link** | [Kth Smallest Element in a BST](https://leetcode.com/problems/kth-smallest-element-in-a-bst/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given the `root` of a binary search tree, and an integer `k`, return the k-th smallest value (1-indexed) of all node values in the tree.
- **Key Constraints:**
  - Number of nodes in range [1, 10^4].
  - 1 <= k <= n <= 10^4.
  - Node values in range [0, 10^4].
- **Senior Edge Cases to Defend:**
  - k = 1 (minimum element in BST => leftmost descendant; should stop immediately without visiting remainder of tree).
  - k = N (maximum element => rightmost leaf).
  - Completely unbalanced linear tree (height H = N).
  - Frequent follow-up: Tree is modified often and k-th smallest queries are frequent => Augment tree nodes with `subtreeSize` for O(H) order-statistic lookups.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** In-order traversal of a BST visits nodes in strictly increasing order. Simulate in-order traversal using an explicit stack and terminate the exact instant the k-th node is popped.
- **Sample 1:**
  - **Input:** `root = [3, 1, 4, null, 2]`, `k = 1`
  - **Output:** `1`
- **Sample 2:**
  - **Input:** `root = [5, 3, 6, 2, 4, null, null, 1]`, `k = 3`
  - **Output:** `3`

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)
- **3.1 The Intuitive Spark & Conceptual Metaphor:**
  - *The Sorted Conveyor Belt:* An in-order traversal turns a BST into a sorted conveyor belt rolling elements off one by one in ascending order. Instead of letting all N items roll off into an array, stand beside the belt with a counter initialized to k. As each element rolls past, decrement k. When k reaches 0, snatch the element and shut down the factory.
- **3.2 The Naive Bottleneck & Redundant Computation:**
  - Traversing the entire tree to collect all N nodes into a list and returning `list[k - 1]` wastes O(N) memory and spends O(N) time even when k = 1.
  - An iterative stack traversal visits only H + k nodes, terminating in O(H + k) time.
- **3.3 The Breakthrough Insight & Why It Works:**
  Because a BST stores smaller values on the left and larger values on the right, an in-order walk (`Left -> Node -> Right`) always visits nodes in sorted ascending order. Instead of building a full sorted array of all `N` nodes, you can simulate that walk with an explicit stack and stop the very instant you pop the `k`-th node:
  - As you push every left child down the left spine, the top of the stack is guaranteed to be the smallest unexplored node in the tree.
  - Each time you pop a node, decrement `k`. The moment `k == 0`, you have found the `k`-th smallest value and can return immediately without touching the rest of the tree.
- **3.4 In-Order Stack Progression Steps:**
  1. **Drill Left:** Push the left spine onto the stack until `current` hits `null`, so the top of the stack is the smallest unvisited node.
  2. **Pop & Count:** Pop the top node and decrement `k` by 1.
  3. **Early Stop or Advance:** If `k == 0`, return `current.val` immediately; otherwise step into `current.right` and repeat from Step 1.
- **3.5 Decision Rules & How to Step Through It:**
  - While `current != null`, push `current` onto the stack and move `current = current.left`.
  - Pop `current = stack.Pop()` and decrement `k--`.
  - If `k == 0`, return `current.val` right away.
  - Otherwise move `current = current.right` so the next iteration explores the right subtree in sorted order.
- **3.6 Concrete Step-by-Step State Trace (Happy Path & Edge Cases):**
  - **Edge Case 1 / Minimum (`k = 1`):** Input: `root = [3, 1, 4, null, 2]`, `k = 1`

  | Step | `current` | Stack Contents | Action | `k` Remaining | Output |
  | :--- | :--- | :--- | :--- | :--- | :--- |
  | 1 | 3 | `[3]` | Push 3, drill left | 1 | Pending |
  | 2 | 1 | `[3, 1]` | Push 1, drill left (hits null) | 1 | Pending |
  | 3 | Pop `1` | `[3]` | Decrement k => 0 | 0 | **Return 1 immediately** (never visits 2 or 4) |

  - **Edge Case 2 / Maximum (`k = N = 4`):** Input: `root = [3, 1, 4, null, 2]`, `k = 4`

  | Step | Popped Node | `k` After Pop | Action |
  | :--- | :--- | :--- | :--- |
  | 1 | `1` (after drilling `[3, 1]`) | `3` | Move to `1.right` (`2`) |
  | 2 | `2` (after pushing `[3, 2]`) | `2` | `2.right` is `null` |
  | 3 | `3` | `1` | Move to `3.right` (`4`) |
  | 4 | `4` (after pushing `[4]`) | `0` | **Return 4** (largest element in BST) |

- **3.7 Pattern Recognition Trigger (How to Spot This in Unseen Problems):**
  Reach for **iterative in-order traversal with early stopping** whenever a BST problem asks for the *k-th smallest element*, *range sum*, or *sorted iterator* (like *BST Iterator*) where you want to pause or exit before scanning all `N` nodes. If the interviewer adds a follow-up that the tree is modified often and `k`-th queries run frequently, mention augmenting each node with `subtreeSize` so you can binary-search down in O(H) time.

### 4. Approach & Complexity Deconstruction
- **4.1 Anchor Points & Approach Selection Criteria:**
  - **Approach 1 (Iterative Stack with Early Stopping):** Optimal standard approach. Halts after visiting O(H + k) nodes; auxiliary space O(H).
  - **Approach 2 (Morris In-Order Traversal):** Uses temporary threaded pointers to achieve O(1) auxiliary space. Temporarily mutates tree, but restores original structure before completing.
- **4.2 Step-by-Step Natural Progression Flow:**
  1. **Initialize your cursor and stack:** Create an empty stack and set `current = root`.
  2. **Drill down the left spine:** Push `current` and move left until `current` is `null`, placing the next smallest node on top of the stack.
  3. **Pop and check for early exit:** Pop `current`, decrement `k`, and return `current.val` the instant `k == 0`.
  4. **Step right to continue:** If `k > 0`, set `current = current.right` and repeat until `k` hits `0`.
- **4.3 Alternative Approaches Analysis:**
  - Morris Traversal finds the in-order predecessor of `current`. If `pred.right == null`, creates a temporary thread `pred.right = current` and moves left. If thread exists, removes thread, visits `current`, and moves right.
- **4.4 Multi-Dimensional Complexity & Trade-Off Matrix:**

| Approach | Time (Best) | Time (Avg) | Time (Worst) | Aux Space | Output Space | Tree Mutability |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Iterative Stack DFS** | O(H) (when k=1) | O(H + k) | O(N) | O(H) | O(1) | Read-Only |
| **Morris Traversal** | O(N) | O(N) | O(N) | O(1) | O(1) | Temporary mutation |

- **4.5 What to Say Out Loud (Interview Talk Track):**
  > *"A naive approach would do a full in-order traversal into a list of size N and return `list[k - 1]`, which always spends O(N) time and O(N) memory even if `k = 1`. Instead, I can run an iterative in-order traversal with an explicit stack and stop the exact moment I pop the `k`-th node. That visits only `H + k` nodes—so O(H + k) time—uses O(H) auxiliary stack space, and O(1) output space. And if the tree is modified frequently with many `k`-th queries, we could augment each node with its subtree size to answer in O(H) time."*

### 5. Production Implementations (C# & Python)

#### C# (.NET 8/9)

```csharp
// ============================================================================
// ARCHITECTURE ANCHOR: Kth Smallest Element in a BST
// Primary: Iterative Stack with Early Stopping (O(H + k) Time, O(H) Aux Stack)
// Secondary: Morris In-Order Traversal (O(N) Time, O(1) Auxiliary Space)
// Invariant: In-order traversal produces strictly ascending values; stop at k == 0
// ============================================================================

public class Solution
{
    /// <summary>
    /// Finds k-th smallest element using iterative in-order stack traversal.
    /// Halts execution the exact instant the k-th node is popped.
    /// </summary>
    public int KthSmallest(TreeNode root, int k)
    {
        var stack = new Stack<TreeNode>();
        TreeNode current = root;

        // In-order traversal visits nodes in ascending order
        while (current != null || stack.Count > 0)
        {
            // Drill Gate: Push left spine nodes onto the stack
            while (current != null)
            {
                stack.Push(current);
                current = current.left;
            }

            // Consumption Gate: Pop the current global minimum of unexplored nodes
            current = stack.Pop();
            k--;

            // Decision Gate: Early stopping when k-th smallest element is reached
            if (k == 0)
            {
                return current.val;
            }

            // Exploration Gate: Move into the right subtree
            current = current.right;
        }

        throw new ArgumentException("k exceeds total node count in BST.");
    }
}

public class SolutionMorris
{
    /// <summary>
    /// Finds k-th smallest element in O(1) auxiliary space using Morris Threaded Traversal.
    /// Restores all modified tree pointers before returning.
    /// </summary>
    public int KthSmallest(TreeNode root, int k)
    {
        TreeNode current = root;
        int result = -1;

        while (current != null)
        {
            if (current.left == null)
            {
                // Visit Gate: No left child means current node is the next in-order element
                k--;
                if (k == 0)
                {
                    result = current.val;
                }

                current = current.right;
            }
            else
            {
                // Find in-order predecessor (rightmost node in left subtree)
                TreeNode predecessor = current.left;
                while (predecessor.right != null && predecessor.right != current)
                {
                    predecessor = predecessor.right;
                }

                if (predecessor.right == null)
                {
                    // Establish temporary back-link thread
                    predecessor.right = current;
                    current = current.left;
                }
                else
                {
                    // Thread already exists: Remove thread and visit current node
                    predecessor.right = null;
                    k--;
                    if (k == 0)
                    {
                        result = current.val;
                    }

                    current = current.right;
                }
            }
        }

        return result;
    }
}
```

#### Python (3.11+)

```python
from typing import Optional


class Solution:
    """Finds k-th smallest element using iterative in-order stack with early exit."""

    def kthSmallest(self, root: Optional[TreeNode], k: int) -> int:
        stack: list[TreeNode] = []
        current = root

        while current is not None or stack:
            # Drill down the left spine to reach the smallest unexplored node
            while current is not None:
                stack.append(current)
                current = current.left

            current = stack.pop()
            k -= 1
            if k == 0:
                return current.val

            current = current.right

        raise ValueError("k exceeds total node count in BST.")


class SolutionMorris:
    """Finds k-th smallest element in O(1) extra space using Morris Traversal."""

    def kthSmallest(self, root: Optional[TreeNode], k: int) -> int:
        current = root
        result = -1

        while current is not None:
            if current.left is None:
                k -= 1
                if k == 0:
                    result = current.val
                current = current.right
            else:
                # Locate in-order predecessor
                predecessor = current.left
                while predecessor.right is not None and predecessor.right is not current:
                    predecessor = predecessor.right

                if predecessor.right is None:
                    # Create temporary thread back to current
                    predecessor.right = current
                    current = current.left
                else:
                    # Remove temporary thread and visit current
                    predecessor.right = None
                    k -= 1
                    if k == 0:
                        result = current.val
                    current = current.right

        return result
```
