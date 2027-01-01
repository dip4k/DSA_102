# 📚 WEEK 07 FULL PLAYBOOK
> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
> 
> 💡 **Instructor Note:** *This Comprehensive Playbook provides a high-density, integrated synthesis. Not all sections are mandatory; use it as a modular reference to solidify invariants and review pattern transitions.*

---

## Trees & Balanced Search Trees – Complete Curriculum Guide

**Curriculum Alignment:** COMPLETE_SYLLABUS.md  
**Phase:** C – Trees, Graphs, Dynamic Programming (Week 7)  

---

## 🎯 WEEK 07 OVERVIEW & LEARNING ROADMAP

### Primary Goal

**Understand tree structures, traversals, BST operations, and balanced BSTs conceptually and practically.** Master the mental models that power ordered data structures from simple binary trees to production-grade red-black trees. By week's end, you'll recognize tree patterns in new problems, trace operations from memory layout to algorithm outcome, and explain why systems like Java TreeMap chose specific balance strategies.

### Why This Week Comes Here

Trees generalize linear structures into hierarchies. BSTs and balanced BSTs are **central to ordered data**—they appear in databases, file systems, language libraries, and any system that needs fast lookups with maintained order. Without tree mastery, dynamic programming becomes disconnected from structure; graphs lose their root-level intuition.

### MIT 6.006 / 6.046 Alignment

- **6.006 Core:** Binary trees, traversals, BST operations, balance basics (AVL/Red-Black overview)  
- **6.046 Advanced:** Augmented trees, order-statistics, amortized analysis of rotations (optional Day 5)

### Learning Arc This Week

| Day | Topic | Focus | Output |
|-----|-------|-------|--------|
| **Day 1** | Binary Trees & Traversals | Foundation – structure, height, all 4 traversal orders | Hand traces, tree diagrams |
| **Day 2** | Binary Search Trees | Operations – search, insert, delete; BST invariant | Code-ready understanding |
| **Day 3** | Balanced BSTs | Balance strategy – AVL vs Red-Black; rotations | Rotation mechanics mastered |
| **Day 4** | Tree Patterns | Algorithms – diameter, LCA, path sum, serialization | Pattern recognition |
| **Day 5** | Augmented Trees (Optional) | Advanced – order-statistics, range queries | Production-level depth |

---

## 📖 CHAPTER 1: CONTEXT & MOTIVATION

### The Engineering Challenge

Imagine you're designing a **contact management system** for a smartphone with 10,000 entries. Users expect:
- **Instant search:** Type "J" → see all contacts starting with J in <100ms  
- **Sorted display:** All contacts always in alphabetical order  
- **Frequent updates:** Add/remove contacts during use, maintain order  
- **Memory efficiency:** No wasted space, fast even on older phones  

**Naive approach (sorted array):**
- Search: ✅ Binary search = O(log n) = 14 comparisons for 10,000  
- Insert/Delete: ❌ Shift elements = O(n) = 10,000 moves per operation  
- **Reality:** Typing 10 letters with 10 insert operations = 100,000 element shifts. Phone lags. Users angry.

**Naive approach (unsorted linked list):**
- Search: ❌ O(n) = 10,000 comparisons to find anything  
- Insert/Delete: ✅ O(1) if you have the position, but finding costs O(n)  
- **Reality:** Searching is glacially slow. Not viable.

**The Tree Solution:**
- Search: O(log n) = 14 comparisons  
- Insert/Delete: O(log n) = 14 repositioning operations  
- Maintain sorted order: By design through the BST invariant  
- **Reality:** Thousands of operations per second, always responsive.

### The Elegant Insight

🔑 **A tree is a sorted container that stays sorted as you modify it, with logarithmic guarantees on every operation.** It's the bridge between the speed of arrays and the flexibility of lists.

---

## 🧠 CHAPTER 2: BUILDING THE MENTAL MODEL

### 2.1 Tree Anatomy – The Foundation

#### What Is a Tree?

A **tree** is a connected, acyclic graph with a designated **root** node. Every other node has exactly one parent (except the root). The structure naturally forms a hierarchy: root at top, edges pointing downward to children, leaves at the bottom.

**Real-world analogy:**
Think of a **family genealogy tree**:
- Root = your earliest ancestor  
- Edges = parent-child relationships  
- Leaves = youngest generation  
- Height = generations from ancestor to furthest descendant  

In algorithms:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    N5["5 (Root, Depth 0,<br/>Height<br/>2)"]:::rootNode
    N3["3 (Internal, Depth<br/>1,<br/>Height 1)"]:::internalNode
    N7["7 (Internal, Depth<br/>1,<br/>Height 1)"]:::internalNode
    N1["1 (Leaf, Depth 2,<br/>Height<br/>0)"]:::leafNode
    N4["4 (Leaf, Depth 2,<br/>Height<br/>0)"]:::leafNode
    N8["8 (Leaf, Depth 2,<br/>Height<br/>0)"]:::leafNode

    N5 --> N3
    N5 --> N7
    N3 --> N1
    N3 --> N4
    N7 --> N8

    classDef rootNode fill:#0d47a1,stroke:#82b1ff,stroke-width:2px,color:#ffffff
    classDef internalNode fill:#37474f,stroke:#90a4ae,stroke-width:2px,color:#ffffff
    classDef leafNode fill:#1b5e20,stroke:#81c784,stroke-width:2px,color:#ffffff
```

#### Key Terminology

**Height:** Longest path from node to any leaf (leaf = 0, not 1)  
- Height of node 5: 2 (path 5→3→1)  
- Height of node 3: 1 (path 3→1)  
- Height of node 1: 0 (it's a leaf)  
- **Formula:** `height(node) = 1 + max(height(left), height(right))`  

**Depth:** Distance from root to node  
- Depth of 5: 0 (it's the root)  
- Depth of 3: 1  
- Depth of 1: 2  

**Why This Matters:**
- Height determines **operation time** in tree operations: `O(height)`  
- In a balanced tree, `height ≈ log2(n)`, so operations are `O(log n)`  
- In a degenerate tree (like a linked list), `height = n`, degrading operations to `O(n)`

#### Tree Classifications

- **Full Tree:** Every node has 0 or 2 children (no single-child nodes).
- **Complete Tree:** All levels are completely filled except possibly the last, which fills strictly left-to-right.
- **Balanced Tree:** Heights of left and right subtrees differ by `<= 1` at every node (AVL definition).
- **Degenerate Tree:** Every parent has only one child, forming an effective linked list (`height = n`).

#### Part A: Full & Complete Trees

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef valid fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20

    subgraph FullTree["✅ Full Tree (0 or 2 Children)"]
        F1["1"]:::valid --> F2["2"]:::valid
        F1 --> F3["3"]:::valid
        F2 --> F4["4"]:::valid
        F2 --> F5["5"]:::valid
    end

    subgraph CompleteTree["✅ Complete Tree (Left-to-Right)"]
        C1["1"]:::valid --> C2["2"]:::valid
        C1 --> C3["3"]:::valid
        C2 --> C4["4"]:::valid
        C2 --> C5["5"]:::valid
        C3 --> C6["6"]:::valid
    end
```

#### Part B: Balanced & Degenerate Trees

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef valid fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
    classDef invalid fill:#ffebee,stroke:#c62828,stroke-width:2px,color:#b71c1c

    subgraph BalancedTree["✅ Balanced Tree (|Δh| <= 1)"]
        B1["1"]:::valid --> B2["2"]:::valid
        B1 --> B3["3"]:::valid
        B2 --> B4["4"]:::valid
        B2 --> B5["5"]:::valid
    end

    subgraph DegenerateTree["❌ Degenerate Tree (Height = N)"]
        D1["1"]:::invalid --> D2["2"]:::invalid
        D2 --> D3["3"]:::invalid
        D3 --> D4["4"]:::invalid
    end
```

---

### 2.2 Traversals – Four Routes Through the Tree

A **traversal** visits every node in a tree exactly once, in a specific order. The order determines what data you extract.

#### Preorder (Parent → Left → Right)

Visit the parent **before** going to children. Used for **copying trees** and **serialization**.

**Mental model:** "Process parent first, then explore its left branch completely, then right branch."

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    P5["1️⃣ Visit 5 (Root)"]:::stepNode
    P3["2️⃣ Visit 3 (Left<br/>Sub-Root)"]:::stepNode
    P1["3️⃣ Visit 1 (Leaf)"]:::stepNode
    P4["4️⃣ Visit 4 (Leaf)"]:::stepNode
    P7["5️⃣ Visit 7 (Right<br/>Sub-Root)"]:::stepNode
    P8["6️⃣ Visit 8 (Leaf)"]:::stepNode

    P5 --> P3
    P5 --> P7
    P3 --> P1
    P3 --> P4
    P7 --> P8

    classDef stepNode fill:#0d47a1,stroke:#82b1ff,stroke-width:2px,color:#ffffff
```

- **Output Order:** `[5, 3, 1, 4, 7, 8]`

**C# & Python Implementations:**
```csharp
public class TreeNode {
    public int Val;
    public TreeNode? Left;
    public TreeNode? Right;
    public TreeNode(int val = 0, TreeNode? left = null, TreeNode? right = null) {
        Val = val;
        Left = left;
        Right = right;
    }
}

void PreOrder(TreeNode? node) {
    if (node == null) return;       // Base case: empty subtree
    Console.WriteLine(node.Val);    // Process parent before children
    PreOrder(node.Left);            // Explore entire left subtree
    PreOrder(node.Right);           // Explore entire right subtree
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

def preorder(node: Optional[TreeNode]) -> None:
    if node is None:
        return  # Base case: empty subtree
    print(node.val)        # Process parent before children
    preorder(node.left)    # Explore entire left subtree
    preorder(node.right)   # Explore entire right subtree
```

**Why it matters:** If you reconstruct a tree from preorder + structure info, you can rebuild it uniquely. Parent comes first, so you know the root immediately.

---

#### Inorder (Left → Parent → Right)

Visit children **around** the parent. For BSTs, produces **sorted order**. Used to **extract sorted data**.

**Mental model:** "Visit left family, then the parent, then right family."

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    I5["4️⃣ Visit 5 (Root)"]:::stepNode
    I3["2️⃣ Visit 3"]:::stepNode
    I7["5️⃣ Visit 7"]:::stepNode
    I1["1️⃣ Visit 1"]:::stepNode
    I4["3️⃣ Visit 4"]:::stepNode
    I8["6️⃣ Visit 8"]:::stepNode

    I5 --> I3
    I5 --> I7
    I3 --> I1
    I3 --> I4
    I7 --> I8

    classDef stepNode fill:#1b5e20,stroke:#81c784,stroke-width:2px,color:#ffffff
```

- **Output Order:** `[1, 3, 4, 5, 7, 8]` *(Monotonically ascending sorted order!)*

**C# & Python Implementations:**
```csharp
void InOrder(TreeNode? node) {
    if (node == null) return;
    InOrder(node.Left);           // Visit all smaller nodes first (in a BST)
    Console.WriteLine(node.Val);  // Process parent in the middle
    InOrder(node.Right);          // Visit all larger nodes last (in a BST)
}
```

```python
def inorder(node: Optional[TreeNode]) -> None:
    if node is None:
        return
    inorder(node.left)   # Visit all smaller nodes first (in a BST)
    print(node.val)      # Process parent in the middle
    inorder(node.right)  # Visit all larger nodes last (in a BST)
```

**Why BSTs produce sorted output:** For a valid BST, all left descendants `< parent <` all right descendants. Inorder respects this exact projection onto a 1D number line.

---

#### Postorder (Left → Right → Parent)

Visit children **before** the parent. Used for **deleting trees**, **computing subtree properties**, and **bottom-up dynamic programming**.

**Mental model:** "Resolve both children first, then synthesize result at parent."

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    O5["6️⃣ Visit 5<br/>(Root Last)"]:::stepNode
    O3["3️⃣ Visit 3"]:::stepNode
    O7["5️⃣ Visit 7"]:::stepNode
    O1["1️⃣ Visit 1"]:::stepNode
    O4["2️⃣ Visit 4"]:::stepNode
    O8["4️⃣ Visit 8"]:::stepNode

    O5 --> O3
    O5 --> O7
    O3 --> O1
    O3 --> O4
    O7 --> O8

    classDef stepNode fill:#e65100,stroke:#ffb74d,stroke-width:2px,color:#ffffff
```

- **Output Order:** `[1, 4, 3, 8, 7, 5]`

**C# & Python Implementations:**
```csharp
void PostOrder(TreeNode? node) {
    if (node == null) return;
    PostOrder(node.Left);         // Resolve left subtree first
    PostOrder(node.Right);        // Resolve right subtree second
    Console.WriteLine(node.Val);  // Process parent only after both children finish
}
```

```python
def postorder(node: Optional[TreeNode]) -> None:
    if node is None:
        return
    postorder(node.left)   # Resolve left subtree first
    postorder(node.right)  # Resolve right subtree second
    print(node.val)        # Process parent only after both children finish
```

**Why it matters:** When deleting, you must delete children before parent (can't delete parent and still access children). In dynamic programming, you compute subtree properties from bottom-up.

---

#### Level-Order (BFS)

Visit nodes **layer-by-layer** left-to-right using a **FIFO Queue**. Used for **shortest path in unweighted trees** and **hierarchical serialization**.

**Mental model:** "Process everyone at depth 0, then depth 1, then depth 2."

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    subgraph BFSQueue["BFS Layer by Layer"]
        L5["Depth 0: (5)"]:::lvl0
        L3["Depth 1: (3)"]:::lvl1
        L7["Depth 1: (7)"]:::lvl1
        L1["Depth 2: (1)"]:::lvl2
        L4["Depth 2: (4)"]:::lvl2
        L8["Depth 2: (8)"]:::lvl2

        L5 --> L3
        L5 --> L7
        L3 --> L1
        L3 --> L4
        L7 --> L8
    end

    classDef lvl0 fill:#4a148c,stroke:#ce93d8,stroke-width:2px,color:#ffffff
    classDef lvl1 fill:#0d47a1,stroke:#82b1ff,stroke-width:2px,color:#ffffff
    classDef lvl2 fill:#1b5e20,stroke:#81c784,stroke-width:2px,color:#ffffff
```

- **Output Order:** `[5, 3, 7, 1, 4, 8]`

**C# & Python Implementations:**
```csharp
void LevelOrder(TreeNode? root) {
    if (root == null) return;  // Guard against empty tree
    var queue = new Queue<TreeNode>();
    queue.Enqueue(root);

    while (queue.Count > 0) {
        TreeNode node = queue.Dequeue();
        Console.WriteLine(node.Val);
        // Enqueue children left-to-right so each depth finishes before the next
        if (node.Left != null) queue.Enqueue(node.Left);
        if (node.Right != null) queue.Enqueue(node.Right);
    }
}
```

```python
from collections import deque

def level_order(root: Optional[TreeNode]) -> list[int]:
    if root is None:
        return []  # Guard against empty tree

    result: list[int] = []
    queue = deque([root])

    while queue:
        node = queue.popleft()
        result.append(node.val)
        # Enqueue children left-to-right so each depth finishes before the next
        if node.left is not None:
            queue.append(node.left)
        if node.right is not None:
            queue.append(node.right)

    return result
```

---

#### Traversal Summary Table

| Order | Visit Pattern | Use Case | Result (example) |
|-------|---------------|----------|------------------|
| **Preorder** | Parent, Left, Right | Copy, serialize | 5,3,1,4,7,8 |
| **Inorder** | Left, Parent, Right | BST sorted output | 1,3,4,5,7,8 |
| **Postorder** | Left, Right, Parent | Delete, subtree calc | 1,4,3,8,7,5 |
| **Level-order** | Layer by layer | BFS, printing by level | 5,3,7,1,4,8 |

---

### 2.3 Iterative Traversals – Without Recursion

Recursive traversals are intuitive but use call stack. **Iterative traversals** use an explicit stack and mimic the recursion.

#### Inorder Iterative (Cleanest Pattern)

**Algorithm Idea:**
1. Go left as far as possible, pushing each node  
2. When you hit null, pop and process  
3. Go right from the popped node  
4. Repeat  

**Mental model:** "Keep burrowing left; when you hit a dead end, back up, process the node, then go right."

```csharp
void InOrderIterative(TreeNode? root) {
    var stack = new Stack<TreeNode>();
    TreeNode? current = root;

    while (current != null || stack.Count > 0) {
        // Burrow left as far as possible, saving ancestors to revisit later
        while (current != null) {
            stack.Push(current);
            current = current.Left;
        }

        // Left subtree is exhausted; pop and process the parent
        current = stack.Pop();
        Console.WriteLine(current.Val);

        // Shift to the right subtree
        current = current.Right;
    }
}
```

```python
def inorder_iterative(root: Optional[TreeNode]) -> list[int]:
    result: list[int] = []
    stack: list[TreeNode] = []
    current = root

    while current is not None or stack:
        # Burrow left as far as possible, saving ancestors to revisit later
        while current is not None:
            stack.append(current)
            current = current.left

        # Left subtree is exhausted; pop and process the parent
        current = stack.pop()
        result.append(current.val)

        # Shift to the right subtree
        current = current.right

    return result
```

**Trace (tree with root `2`, left `1`, right `3`):**

| Step | Action | `current` | `stack` | Output |
|------|--------|-----------|---------|--------|
| **Step 0** | Start at root | `2` | `[]` | — |
| **Step 1** | Push `2`, move left | `1` | `[2]` | — |
| **Step 2** | Push `1`, move left (`null`) | `null` | `[2, 1]` | — |
| **Step 3** | Pop `1`, print `1`, move to `1.right` (`null`) | `null` | `[2]` | `1` |
| **Step 4** | Pop `2`, print `2`, move to `2.right` (`3`) | `3` | `[]` | `1, 2` |
| **Step 5** | Push `3`, move left (`null`) | `null` | `[3]` | `1, 2` |
| **Step 6** | Pop `3`, print `3`, move to `3.right` (`null`) | `null` | `[]` | `1, 2, 3` |

Result: `1, 2, 3` — valid sorted inorder sequence for this BST.

---

#### Postorder Iterative (Trickier – Need Previous Pointer)

**Challenge:** Can't process a node until both children are done. Need to distinguish:
- Visiting a node for the first time (push it)  
- Returning from left child (now process right)  
- Returning from right child (now process node)  

**Solution:** Track the **previous (last processed) node**. If previous is my child, I'm returning from that child. If previous is my parent, I'm visiting for the first time.

```csharp
void PostOrderIterative(TreeNode? root) {
    var stack = new Stack<TreeNode>();
    TreeNode? current = root;
    TreeNode? previous = null;

    while (stack.Count > 0 || current != null) {
        if (current != null) {
            stack.Push(current);
            current = current.Left;
        } else {
            TreeNode peek = stack.Peek();

            // If right child exists and hasn't been processed yet, explore it first
            if (peek.Right != null && peek.Right != previous) {
                current = peek.Right;
            } else {
                Console.WriteLine(peek.Val);  // Both subtrees done; process parent
                previous = stack.Pop();
            }
        }
    }
}
```

```python
def postorder_iterative(root: Optional[TreeNode]) -> list[int]:
    result: list[int] = []
    stack: list[TreeNode] = []
    current = root
    previous: Optional[TreeNode] = None

    while stack or current is not None:
        if current is not None:
            stack.append(current)
            current = current.left
        else:
            peek = stack[-1]
            # If right child exists and hasn't been processed yet, explore it first
            if peek.right is not None and peek.right is not previous:
                current = peek.right
            else:
                result.append(peek.val)  # Both subtrees done; process parent
                previous = stack.pop()

    return result
```

---

### 2.4 Recursive vs Iterative: When to Use Each

**Recursive Traversals:**
- ✅ Intuitive, matches algorithm description  
- ✅ Shorter code, less to manage  
- ❌ Uses call stack (max depth ≈ O(height) space)  
- ❌ Can overflow on very deep trees  

**Iterative Traversals:**
- ✅ Explicit stack control  
- ✅ Can process extremely deep trees  
- ❌ Postorder is complex (need previous pointer)  
- ❌ More code to manage  

**Rule:** Use recursive for clarity and normal trees. Use iterative if depth is extreme or you're in an embedded system.

---

## 🔧 CHAPTER 3: MECHANICS & IMPLEMENTATION

### 3.1 Binary Search Trees (BSTs) – The Ordered Container

#### The BST Invariant

🔑 **For every node:** All left descendants < node value < all right descendants

This **global constraint** (not just checking immediate children) is what enables efficient search.

**Visualize:**

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    subgraph ValidBST["✅ Valid BST"]
        V5["5"]
        V3["3"]
        V7["7"]
        V1["1"]
        V4["4"]
        V8["8"]
        V5 --> V3
        V5 --> V7
        V3 --> V1
        V3 --> V4
        V7 --> V8
    end

    subgraph InvalidBST["❌ Invalid BST (6 &lt; 5 in right subtree)"]
        I5["5"]
        I3["3"]
        I6["6"]
        I1["1"]
        I4["4"]
        I7["7"]
        I5 --> I3
        I5 --> I6
        I3 --> I1
        I3 --> I4
        I6 --> I7
    end

    classDef valid fill:#1b5e20,stroke:#81c784,stroke-width:2px,color:#ffffff
    classDef invalid fill:#b71c1c,stroke:#ff8a80,stroke-width:2px,color:#ffffff
    class V5,V3,V7,V1,V4,V8 valid
    class I5,I3,I6,I1,I4,I7 invalid
```

---

#### Search: Navigate the Tree

**Idea:** Compare target with current node. If smaller, go left. If larger, go right. Stop when found or reached null.

**C# & Python Implementations:**

```csharp
TreeNode? Search(TreeNode? root, int target) {
    if (root == null) return null;  // Base case: target not in tree

    if (root.Val == target) {
        return root;                          // Found!
    } else if (target < root.Val) {
        return Search(root.Left, target);     // Target must be in left subtree
    } else {
        return Search(root.Right, target);    // Target must be in right subtree
    }
}
```

```python
def search(root: Optional[TreeNode], target: int) -> Optional[TreeNode]:
    if root is None:
        return None  # Base case: target not in tree

    if root.val == target:
        return root
    if target < root.val:
        return search(root.left, target)   # Target must be in left subtree
    return search(root.right, target)      # Target must be in right subtree
```

**Trace (search for `4` in example tree):**

1. **Step 1:** Call `Search(5, 4)` -> `4 < 5`, so recurse left to node `3`.
2. **Step 2:** Call `Search(3, 4)` -> `4 > 3`, so recurse right to node `4`.
3. **Step 3:** Call `Search(4, 4)` -> `4 == 4`, target found! Return node `4`.

**Complexity:**
- **Best/Average:** `O(log N)` for balanced tree (`height ≈ log N`)  
- **Worst:** `O(N)` for degenerate tree (`height = N`)

---

#### Insert: Maintain the Invariant

**Idea:** Search for the correct position (where it should be if it existed), then create a new node there.

**C# & Python Implementations:**

```csharp
TreeNode Insert(TreeNode? root, int value) {
    if (root == null) {
        return new TreeNode(value);  // Found insertion slot; create new leaf
    }

    if (value < root.Val) {
        root.Left = Insert(root.Left, value);
    } else if (value > root.Val) {
        root.Right = Insert(root.Right, value);
    }
    // Duplicate values are ignored here to keep keys unique

    return root;
}
```

```python
def insert(root: Optional[TreeNode], value: int) -> TreeNode:
    if root is None:
        return TreeNode(value)  # Found insertion slot; create new leaf

    if value < root.val:
        root.left = insert(root.left, value)
    elif value > root.val:
        root.right = insert(root.right, value)
    # Duplicate values are ignored here to keep keys unique

    return root
```

**Trace (insert `2` into example tree):**

1. **Step 1:** Call `Insert(5, 2)` -> `2 < 5`, recurse left to node `3`.
2. **Step 2:** Call `Insert(3, 2)` -> `2 < 3`, recurse left to node `1`.
3. **Step 3:** Call `Insert(1, 2)` -> `2 > 1`, recurse right to `null`.
4. **Step 4:** Call `Insert(null, 2)` -> base case creates and returns `Node(2)`, which attaches as `node1.right = Node(2)`.

**Resulting Structure:**

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    N5["5"]
    N3["3"]
    N7["7"]
    N1["1"]
    N4["4"]
    N8["8"]
    N2["2 (Newly Inserted)"]:::newInserted

    N5 --> N3
    N5 --> N7
    N3 --> N1
    N3 --> N4
    N7 --> N8
    N1 --> N2

    classDef default fill:#1e293b,stroke:#3b82f6,stroke-width:2px,color:#ffffff
    classDef newInserted fill:#0d47a1,stroke:#82b1ff,stroke-width:2px,color:#ffffff
```

---

#### Delete: Three Cases

Deleting is trickier because you must maintain the tree structure and invariant.

**Case 1: Node is a leaf**  
Simply remove it. No restructuring needed.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    subgraph C1Before["Before"]
        direction TB
        B5_1["5"] --> B3_1["3"]
        B5_1 --> B7_1["7"]
        B3_1 --> B1_1["1 (Leaf to delete)"]:::deletedNode
        B7_1 --> B8_1["8"]
    end
    subgraph C1After["After"]
        direction TB
        A5_1["5"] --> A3_1["3"]
        A5_1 --> A7_1["7"]
        A7_1 --> A8_1["8"]
    end
    C1Before ==>|"Delete Leaf 1"| C1After

    classDef deletedNode fill:#b71c1c,stroke:#ff8a80,stroke-width:2px,color:#ffffff
    classDef default fill:#1e293b,stroke:#3b82f6,stroke-width:2px,color:#ffffff
```

**Case 2: Node has one child**  
Bypass the node (child directly replaces parent).

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    subgraph C2Before["Before"]
        direction TB
        B5_2["5"] --> B3_2["3 (To delete)"]:::deletedNode
        B5_2 --> B7_2["7"]
        B3_2 --> B4_2["4 (Single child)"]
        B7_2 --> B8_2["8"]
    end
    subgraph C2After["After"]
        direction TB
        A5_2["5"] --> A4_2["4 (Promoted child)"]:::promotedNode
        A5_2 --> A7_2["7"]
        A7_2 --> A8_2["8"]
    end
    C2Before ==>|"Bypass 3 with 4"| C2After

    classDef deletedNode fill:#b71c1c,stroke:#ff8a80,stroke-width:2px,color:#ffffff
    classDef promotedNode fill:#1b5e20,stroke:#81c784,stroke-width:2px,color:#ffffff
    classDef default fill:#1e293b,stroke:#3b82f6,stroke-width:2px,color:#ffffff
```

**Case 3: Node has two children**  
- **Problem:** Cannot simply sever the node; both left and right branches need a valid parent.
- **Solution:** Find the **inorder successor** (smallest value in right subtree, which is the leftmost node in that right subtree), copy its value to the target node, and recursively delete the successor from the right subtree.
- **Why successor works:** It is strictly greater than all nodes in the left subtree, and strictly less than all other nodes in the right subtree. Furthermore, the successor has at most one child (a right child), reducing its removal to Case 1 or 2!

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    subgraph C3Before["Before: Delete Root 5"]
        direction TB
        B5_3["5 (Target)"]:::deletedNode --> B3_3["3"]
        B5_3 --> B7_3["7 (Inorder<br/>Successor)"]:::promotedNode
        B3_3 --> B1_3["1"]
        B3_3 --> B4_3["4"]
        B7_3 --> B8_3["8"]
    end
    subgraph C3After["After: Successor 7 Replaces 5"]
        direction TB
        A7_3["7 (New Root)"]:::promotedNode --> A3_3["3"]
        A7_3 --> A8_3["8"]
        A3_3 --> A1_3["1"]
        A3_3 --> A4_3["4"]
    end
    C3Before ==>|"Copy 7 to root and delete old 7"| C3After

    classDef deletedNode fill:#b71c1c,stroke:#ff8a80,stroke-width:2px,color:#ffffff
    classDef promotedNode fill:#1b5e20,stroke:#81c784,stroke-width:2px,color:#ffffff
    classDef default fill:#1e293b,stroke:#3b82f6,stroke-width:2px,color:#ffffff
```

**C# & Python Implementations (All 3 Cases):**

```csharp
TreeNode? Delete(TreeNode? root, int value) {
    if (root == null) return null;

    if (value < root.Val) {
        root.Left = Delete(root.Left, value);
    } else if (value > root.Val) {
        root.Right = Delete(root.Right, value);
    } else {
        // Found node to delete
        if (root.Left == null) {
            return root.Right;  // Case 1 (leaf) or Case 2 (only right child)
        } else if (root.Right == null) {
            return root.Left;   // Case 2 (only left child)
        } else {
            // Case 3: Two children -> replace with smallest node in right subtree
            TreeNode successor = FindMin(root.Right);
            root.Val = successor.Val;
            root.Right = Delete(root.Right, successor.Val);
        }
    }
    return root;
}

TreeNode FindMin(TreeNode node) {
    while (node.Left != null) {
        node = node.Left;
    }
    return node;
}
```

```python
def find_min(node: TreeNode) -> TreeNode:
    while node.left is not None:
        node = node.left
    return node

def delete(root: Optional[TreeNode], value: int) -> Optional[TreeNode]:
    if root is None:
        return None

    if value < root.val:
        root.left = delete(root.left, value)
    elif value > root.val:
        root.right = delete(root.right, value)
    else:
        # Found node to delete
        if root.left is None:
            return root.right  # Case 1 (leaf) or Case 2 (only right child)
        if root.right is None:
            return root.left   # Case 2 (only left child)

        # Case 3: Two children -> replace with inorder successor
        successor = find_min(root.right)
        root.val = successor.val
        root.right = delete(root.right, successor.val)

    return root
```

---

#### Inorder Traversal Produces Sorted Output

For a valid BST, **inorder traversal gives you sorted values**. This is because:
- You visit left subtree first (all smaller)  
- Then the node itself  
- Then right subtree (all larger)  

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    N5["5"] --> N3["3"]
    N5 --> N7["7"]
    N3 --> N1["1"]
    N3 --> N4["4"]
    N7 --> N8["8"]

    classDef default fill:#1e293b,stroke:#3b82f6,stroke-width:2px,color:#ffffff
```

- **Inorder Sequence:** `[1, 3, 4, 5, 7, 8]` *(Monotonically sorted!)*

---

#### Degenerate BSTs – The Problem

Insert sorted input `[1, 2, 3, 4, 5]` into an unbalanced BST:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    D1["1 (Root)"] --> D2["2"]
    D2 --> D3["3"]
    D3 --> D4["4"]
    D4 --> D5["5 (Leaf)"]

    classDef default fill:#b71c1c,stroke:#ff8a80,stroke-width:2px,color:#ffffff
```

- **Height:** `5` (equal to `N`).
- **Operation Time:** Degrades from `O(log N)` to `O(N)`, behaving identically to a singly linked list.
- **Problem:** Without automated self-balancing, adversarial sorted or reverse-sorted input destroys logarithmic performance.

---

### 3.2 Balanced BSTs – The Fix

#### Why Balance?

A **balanced BST** maintains `height ≈ O(log N)` by self-rebalancing during insertion and deletion.

**Impact:**
- **Search:** `O(log N)` guaranteed  
- **Insert/Delete:** `O(log N)` guaranteed  
- **Sorted iteration:** `O(N)` (unaffected)  

Two primary self-balancing strategies:

- **AVL Trees (Strict Balance):**
  - Every node maintains `|height(left) - height(right)| <= 1`.
  - Tighter search paths (`~1.0 * log2(N)`), ideal for read-heavy workloads.
- **Red-Black Trees (Relaxed Balance):**
  - Colors nodes red or black and enforces 5 balance invariants.
  - Fewer rotations during updates, making it the de facto production standard (Java `TreeMap`, C++ `std::map`, Linux kernel CFS scheduler).

---

#### Rotations – The Rebalancing Tool

A **rotation** is a local tree restructuring that preserves the global BST invariant while adjusting subtree heights in `O(1)` time.

##### Right Rotation (Fixes Left-Heavy Trees)

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    subgraph RRBefore["Before: Left-Heavy (BF = -2)"]
        direction TB
        B5["5"] --> B3["3"]
        B3 --> B1["1"]
    end
    subgraph RRAfter["After: Rotate Right(5) (BF = 0)"]
        direction TB
        A3["3 (New Sub-Root)"] --> A1["1"]
        A3 --> A5["5"]
    end
    RRBefore ==>|"Rotate Right around 5"| RRAfter

    classDef default fill:#1e293b,stroke:#3b82f6,stroke-width:2px,color:#ffffff
```

**BST Invariant Verification:**
- Before: `1 < 3 < 5`
- After: `1 < 3 < 5` (strictly preserved)
- Height: Reduced from 2 to 1!

**Implementation:** Pure pointer reassignments in `O(1)` time:
```csharp
TreeNode RotateRight(TreeNode root) {
    TreeNode newRoot = root.Left!;
    root.Left = newRoot.Right;  // Preserve middle subtree (newRoot.Right < root)
    newRoot.Right = root;
    // Update heights bottom-up: root first, then newRoot
    return newRoot;
}

TreeNode RotateLeft(TreeNode root) {
    TreeNode newRoot = root.Right!;
    root.Right = newRoot.Left;  // Preserve middle subtree (root < newRoot.Left)
    newRoot.Left = root;
    // Update heights bottom-up: root first, then newRoot
    return newRoot;
}
```

```python
def rotate_right(root: TreeNode) -> TreeNode:
    new_root = root.left
    assert new_root is not None
    root.left = new_root.right  # Preserve middle subtree (new_root.right < root)
    new_root.right = root
    # Update heights bottom-up: root first, then new_root
    return new_root

def rotate_left(root: TreeNode) -> TreeNode:
    new_root = root.right
    assert new_root is not None
    root.right = new_root.left  # Preserve middle subtree (root < new_root.left)
    new_root.left = root
    # Update heights bottom-up: root first, then new_root
    return new_root
```

##### Left Rotation (Fixes Right-Heavy Trees)

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    subgraph LRBefore["Before: Right-Heavy (BF = +2)"]
        direction TB
        B1_L["1"] --> B3_L["3"]
        B3_L --> B5_L["5"]
    end
    subgraph LRAfter["After: Rotate Left(1) (BF = 0)"]
        direction TB
        A3_L["3 (New Sub-Root)"] --> A1_L["1"]
        A3_L --> A5_L["5"]
    end
    LRBefore ==>|"Rotate Left around 1"| LRAfter

    classDef default fill:#1e293b,stroke:#3b82f6,stroke-width:2px,color:#ffffff
```

---

#### AVL Trees – Balance Factor Approach

**Balance factor:** `BF(node) = height(right) - height(left)` (or `left - right`).

For AVL, `|BF| <= 1` at every node.

**Four imbalance cases:**
1. **LL (Left-Left):** Left child is left-heavy -> Single Right rotation.
2. **RR (Right-Right):** Right child is right-heavy -> Single Left rotation.
3. **LR (Left-Right):** Left child is right-heavy (zig-zag knee) -> Left rotate on child, then Right rotate on parent.
4. **RL (Right-Left):** Right child is left-heavy (zig-zag knee) -> Right rotate on child, then Left rotate on parent.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    subgraph LL["LL Imbalance -&gt; Single Right Rotate"]
        LL_B5["5"] --> LL_B3["3"]
        LL_B3 --> LL_B1["1"]
        LL_B5 -.->|"Right Rotate(5)"| LL_A3["3 (Root)"]
        LL_A3 --> LL_A1["1"]
        LL_A3 --> LL_A5["5"]
    end

    subgraph LR["LR Imbalance -&gt; Double Rotation"]
        LR_B5["5"] --> LR_B2["2"]
        LR_B2 --> LR_B3["3"]
        LR_B5 -.->|"1. Left Rotate(2)<br/>2. Right Rotate(5)"| LR_A3["3 (Root)"]
        LR_A3 --> LR_A2["2"]
        LR_A3 --> LR_A5["5"]
    end

    classDef default fill:#1e293b,stroke:#3b82f6,stroke-width:2px,color:#ffffff
```

---

#### Red-Black Trees – Production Standard

Instead of strict balance, use **colors** and **5 rules**:

1. Every node is red or black  
2. Root is black  
3. Leaves (null) are black  
4. No red-red adjacent (red node's children are black)  
5. Every path from node to leaves has same number of black nodes  

**Advantage:** Fewer rebalancing operations (relaxed balance).  
**Trade-off:** Slightly deeper worst-case (but still O(log n)).

**Why production systems prefer Red-Black trees:**
- **Fewer rotations on writes:** Relaxed height bounds mean insertions and deletions trigger fewer structural rotations, improving throughput under frequent updates.
- **Guaranteed `O(log N)` bounds:** Worst-case height stays within `2 * log2(N + 1)`, so lookups, inserts, and deletes remain logarithmic.
- **Battle-tested in standard libraries:** Java `TreeMap`, C++ `std::map`, and the Linux kernel CFS scheduler all rely on Red-Black trees.

---

## 📊 CHAPTER 4: TREE PATTERNS – CORE ALGORITHMS

### 4.1 Path Sum – Root-to-Leaf Paths (LeetCode 113)

**Problem:** Given a binary tree and a target sum, return all root-to-leaf paths whose node values sum to `targetSum`.

**Naive-to-Optimal Progression:**
1. **Naive Baseline:** Pass a brand-new copied list (`new List<int>(path)`) into every recursive call down the tree. On a skewed or deep tree with `N` nodes, copying partial prefixes at every step costs `O(N^2)` time and `O(N^2)` temporary heap allocations—even for branches that never match `targetSum`.
2. **Bottleneck:** Eagerly allocating and copying the prefix list at internal nodes wastes both CPU and memory on dead-end paths.
3. **Pattern Pivot (DFS + Backtracking):** Maintain a *single* shared `path` list as you walk down the tree. Push the current node on entry, copy `path` *only* when you reach a true leaf with `remainingSum == 0`, and `pop` the node on exit so sibling branches reuse the same buffer cleanly.

> [!TIP]
> **What to Say Out Loud (Interview Talk Track):**
> "Since I need every valid root-to-leaf path, I will run a top-down DFS with backtracking. Instead of cloning the path list at every recursive step, I will mutate a single shared `path` buffer—appending on entry, snapshotting only at a matching leaf, and popping on the way back up. That keeps our working memory to `O(H)` for the active branch instead of `O(N^2)`."

```csharp
void PathSum(TreeNode? root, int remainingSum, List<int> path,
             List<List<int>> allPaths) {
    if (root == null) return;

    // Choose: include current node in the active root-to-leaf path
    path.Add(root.Val);
    remainingSum -= root.Val;

    // Leaf check: only record when we hit a true leaf with zero remaining sum
    if (root.Left == null && root.Right == null) {
        if (remainingSum == 0) {
            allPaths.Add(new List<int>(path));  // Copy snapshot because path mutates
        }
    } else {
        PathSum(root.Left, remainingSum, path, allPaths);
        PathSum(root.Right, remainingSum, path, allPaths);
    }

    // Backtrack: undo choice before returning to parent
    path.RemoveAt(path.Count - 1);
}
```

```python
def path_sum(root: Optional[TreeNode], target_sum: int) -> list[list[int]]:
    all_paths: list[list[int]] = []
    path: list[int] = []

    def dfs(node: Optional[TreeNode], remaining: int) -> None:
        if node is None:
            return

        # Choose: include current node in the active root-to-leaf path
        path.append(node.val)
        remaining -= node.val

        # Leaf check: only record when we hit a true leaf with zero remaining sum
        if node.left is None and node.right is None:
            if remaining == 0:
                all_paths.append(list(path))  # Copy snapshot because path mutates
        else:
            dfs(node.left, remaining)
            dfs(node.right, remaining)

        # Backtrack: undo choice before returning to parent
        path.pop()

    dfs(root, target_sum)
    return all_paths
```

**Why backtrack?** After exploring the left subtree, the `path` list still holds nodes from that branch. Removing the current node on exit restores `path` to its exact parent state before exploring the right subtree.

**Complexity Breakdown:**
- **Time Complexity:** `O(N^2)` worst-case (when `O(N)` leaves match and copying each `O(H)` path takes `O(N)` time, e.g., a complete tree where all leaves sum to target); `O(N)` when few paths match.
- **Auxiliary Space:** `O(H)` for the recursion call stack and active `path` list (`O(log N)` balanced, `O(N)` skewed).
- **Output Space:** `O(K * H)` where `K` is the number of valid paths and `H` is tree height (`O(N^2)` worst-case).

**Example:**

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    N1["1 (Target = 5)"]:::rootNode
    N2["2 (Leaf)"]:::leafNode
    N3["3 (Leaf)"]:::leafNode

    N1 --> N2
    N1 --> N3

    classDef rootNode fill:#0d47a1,stroke:#82b1ff,stroke-width:2px,color:#ffffff
    classDef leafNode fill:#37474f,stroke:#90a4ae,stroke-width:2px,color:#ffffff
```

**Backtracking Trace:**
1. Call `PathSum(node=1, remaining=5, path=[])` -> Appends `1`, remaining sum = `4`.
2. Recurse left: `PathSum(node=2, remaining=4, path=[1])` -> Appends `2`, remaining sum = `2`.
   - Node `2` is a leaf, but remaining sum `2 != 0`. Path invalid.
   - **Backtrack:** Pop `2` from `path` (restores `path` to `[1]`).
3. Recurse right: `PathSum(node=3, remaining=4, path=[1])` -> Appends `3`, remaining sum = `1`.
   - Node `3` is a leaf, but remaining sum `1 != 0`. Path invalid.
   - **Backtrack:** Pop `3` from `path` (restores `path` to `[1]`).
4. Backtrack from root: Pop `1`. Returns empty result list.

**Edge-Case Dry Runs:**
- **Empty tree (`root == null`):** Guard `if (root == null) return;` exits immediately and returns `[]`.
- **Single-node tree (`[5], targetSum = 5`):** Appends `5`, `remainingSum = 0`, both children are `null` -> snapshots `[5]`, pops `5`, returns `[[5]]`.
- **Non-leaf prefix equals `targetSum`:** Suppose root `5` has child `0` (and `targetSum = 5`). At node `5`, `remainingSum` is `0`, but `root.Left != null`, so it does *not* record `[5]` early; it continues to the leaf `0` and records `[5, 0]`.
- **Skewed tree with negative values:** Do *not* prune early when `remainingSum < 0`, because a deeper negative node could bring the sum back up to `0`.

---

### 4.2 Tree Diameter – Longest Path (LeetCode 543)

**Problem:** Find the length (in edges) of the longest path between *any* two nodes in a binary tree (the path does not need to pass through the root).

**Naive-to-Optimal Progression:**
1. **Naive Baseline:** At each node, call a separate `GetHeight(node.Left)` and `GetHeight(node.Right)` helper to compute the longest path turning at that node (`leftH + rightH`), then recursively compute the diameter of `node.Left` and `node.Right`.
2. **Bottleneck:** Recomputing subtree heights top-down from scratch at every node repeats work on lower subtrees, degrading to `O(N^2)` time on a skewed tree.
3. **Pattern Pivot (Bottom-Up Postorder Tuple):** Compute `(height, maxDiameter)` in a **single postorder pass**. Each node receives its children's heights directly in the return tuple, computes `leftH + rightH` in `O(1)`, and bubbles up both its own height and the best diameter seen so far.

> [!TIP]
> **What to Say Out Loud (Interview Talk Track):**
> "The naive approach recomputes subtree heights at every node, which takes `O(N^2)` on a skewed tree. Instead, I can solve this in a single `O(N)` bottom-up postorder DFS: each recursive call returns a tuple of `(height, maxDiameter)` so a parent can compute the path turning through itself (`leftH + rightH`) in `O(1)` without ever re-visiting child nodes."

```csharp
(int height, int maxDiameter) DFS(TreeNode? node) {
    if (node == null) return (0, 0);

    var (leftH, leftD) = DFS(node.Left);
    var (rightH, rightD) = DFS(node.Right);

    int height = 1 + Math.Max(leftH, rightH);
    int diameterThroughNode = leftH + rightH;  // Longest path turning at this node
    int maxDiameter = Math.Max(diameterThroughNode, Math.Max(leftD, rightD));

    return (height, maxDiameter);
}
```

```python
def diameter_of_binary_tree(root: Optional[TreeNode]) -> int:
    def dfs(node: Optional[TreeNode]) -> tuple[int, int]:
        if node is None:
            return (0, 0)  # (height, max_diameter)

        left_h, left_d = dfs(node.left)
        right_h, right_d = dfs(node.right)

        height = 1 + max(left_h, right_h)
        diameter_through_node = left_h + right_h  # Longest path turning at this node
        max_diameter = max(diameter_through_node, left_d, right_d)
        return (height, max_diameter)

    _, best = dfs(root)
    return best
```

**Complexity Breakdown:**
- **Time Complexity:** `O(N)` — every node is visited once in postorder.
- **Auxiliary Space:** `O(H)` for the recursion call stack (`O(log N)` balanced, `O(N)` skewed).
- **Output Space:** `O(1)` — returns a single integer.

**Example:**

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    D1["1 (Height: 3,<br/>Diam: 3)"]:::rootNode
    D2["2 (Height: 2,<br/>Diam: 1)"]:::internalNode
    D3["3 (Height: 1,<br/>Diam: 0)"]:::leafNode
    D4["4 (Height: 1,<br/>Diam: 0)"]:::leafNode

    D1 --> D2
    D1 --> D3
    D2 --> D4

    classDef rootNode fill:#0d47a1,stroke:#82b1ff,stroke-width:2px,color:#ffffff
    classDef internalNode fill:#37474f,stroke:#90a4ae,stroke-width:2px,color:#ffffff
    classDef leafNode fill:#1b5e20,stroke:#81c784,stroke-width:2px,color:#ffffff
```

- At node `4`: `(height=1, diameter=0)`
- At node `2`: `(height=2, diameter=1)` (path through node: `1 + 0 = 1`)
- At node `3`: `(height=1, diameter=0)`
- At node `1`: `(height=3, diameter=3)` (path through node: `2 + 1 = 3`, longest path is `4 -> 2 -> 1 -> 3`)

**Edge-Case Dry Runs:**
- **Empty tree (`root == null`):** Base case returns `(0, 0)` -> diameter is `0`.
- **Single-node tree:** `left = (0, 0)`, `right = (0, 0)` -> `height = 1`, `diameterThroughNode = 0`, returns `(1, 0)` -> diameter is `0` edges.
- **Skewed chain (`1 -> 2 -> 3 -> 4`):** Each node has one `0`-height child, so `diameterThroughNode` at root is `3 + 0 = 3`, and stack depth is `O(N)`.
- **Longest path does not pass through root:** Suppose root `1` has a tiny right child `null` and a huge balanced left subtree `2` with `leftH = 4, rightH = 4`. Node `2` produces `diameter = 8`, which beats `1`'s `diameterThroughNode = 5` via `Math.Max(..., leftD)`.

---

### 4.3 Lowest Common Ancestor (LCA) – 3-Case DFS (LeetCode 236)

**Problem:** Given a binary tree and two nodes `p` and `q`, find the deepest node that is an ancestor of both `p` and `q` (a node is allowed to be a descendant of itself).

**Naive-to-Optimal Progression:**
1. **Naive Baseline:** Run two separate root-to-node DFS searches to store the full ancestor path to `p` and the full ancestor path to `q`, then walk both lists in parallel until the last matching node diverges (`O(N)` time, two passes, plus `O(H)` explicit path lists).
2. **Bottleneck:** Materializing full ancestor paths and scanning the tree multiple times is unnecessary when a single postorder traversal can propagate match signals upward.
3. **Pattern Pivot (3-Case Bottom-Up DFS):** Walk down in one pass:
   - If `root == null`, return `null`.
   - If `root == p || root == q`, return `root` immediately (if the other target sits below `root`, `root` itself is the LCA; if it sits in another branch, `root` bubbles up as a match signal).
   - Recurse left and right: if **both** sides return non-null, `p` and `q` live in opposite subtrees, so `root` is their split point (LCA). Otherwise, bubble up whichever side is non-null.
   - *(BST Special Case: If the tree is guaranteed to be a BST, we can prune one branch at every step in `O(H)` time and `O(1)` iterative space by checking whether both `p` and `q` are smaller or larger than `root`.)*

> [!TIP]
> **What to Say Out Loud (Interview Talk Track):**
> "Instead of recording two separate root-to-node paths and comparing them, I can find the LCA in one bottom-up DFS pass. Each subtree returns `null` if it contains neither target, or a non-null node if it found `p`, `q`, or their already-resolved LCA. The first node whose left and right recursive calls both return non-null is the split point—the Lowest Common Ancestor."

```csharp
TreeNode? LCA(TreeNode? root, TreeNode p, TreeNode q) {
    if (root == null) return null;
    if (root == p || root == q) return root;  // Found p or q; bubble up

    TreeNode? leftLCA = LCA(root.Left, p, q);
    TreeNode? rightLCA = LCA(root.Right, p, q);

    if (leftLCA != null && rightLCA != null) {
        // p and q live in opposite subtrees, so current node is their split point
        return root;
    }

    return leftLCA ?? rightLCA;
}
```

```python
def lowest_common_ancestor(
    root: Optional[TreeNode], p: TreeNode, q: TreeNode
) -> Optional[TreeNode]:
    if root is None:
        return None
    if root is p or root is q:
        return root  # Found p or q; bubble up

    left_lca = lowest_common_ancestor(root.left, p, q)
    right_lca = lowest_common_ancestor(root.right, p, q)

    if left_lca is not None and right_lca is not None:
        # p and q live in opposite subtrees, so current node is their split point
        return root

    return left_lca if left_lca is not None else right_lca
```

**Complexity Breakdown:**
- **Time Complexity:** `O(N)` — visits each node at most once.
- **Auxiliary Space:** `O(H)` for the recursion call stack (`O(log N)` balanced, `O(N)` skewed).
- **Output Space:** `O(1)` — returns a reference to an existing `TreeNode`.

**Edge-Case Dry Runs:**
- **Empty tree (`root == null`):** Returns `null` immediately.
- **One target is an ancestor of the other (`p` is above `q`):** When DFS hits `p`, it returns `p` right away without descending into `p`'s subtrees. The sibling branch returns `null`, so `p` bubbles all the way up as the LCA.
- **Single-node / skewed tree:** If `p == root` and `q` is at depth `N - 1`, `LCA` returns `root` in `O(1)` without even traversing the skewed chain; if both are at the bottom, recursion stack reaches `O(N)`.

---

### 4.4 Serialization & Deserialization (LeetCode 297)

**Problem:** Convert a binary tree into a compact string (`Serialize`) and rebuild the exact original tree structure from that string (`Deserialize`).

**Naive-to-Optimal Progression:**
1. **Naive Baseline:** Record both a `Preorder` and an `Inorder` traversal (omitting `null` children) and reconstruct the tree from the two arrays.
2. **Bottleneck:** Storing two full traversals doubles output size, requires `O(N)` extra index-lookup work during reconstruction, and **breaks completely if the tree contains duplicate values** (because you cannot tell which duplicate in `Inorder` is the root).
3. **Pattern Pivot (Preorder + Explicit Null Markers):** Emit `"null"` whenever you hit an empty child during a single preorder DFS. During deserialization, consume tokens left-to-right from a queue: every `"null"` immediately terminates a branch, uniquely determining the exact tree shape even with duplicate values.

> [!TIP]
> **What to Say Out Loud (Interview Talk Track):**
> "A single traversal without null markers is ambiguous, and storing Preorder plus Inorder breaks if the tree has duplicate values. By emitting explicit `"null"` markers in a single preorder pass, every node's left and right boundaries are self-describing. On deserialization, I consume tokens from a queue in the exact same preorder sequence in `O(N)` time."

```csharp
using System.Text;

string Serialize(TreeNode? root) {
    var result = new StringBuilder();
    SerializeDFS(root, result);
    return result.ToString();
}

void SerializeDFS(TreeNode? node, StringBuilder sb) {
    if (node == null) {
        sb.Append("null,");  // Explicit null marker preserves exact tree shape
        return;
    }

    sb.Append(node.Val).Append(',');
    SerializeDFS(node.Left, sb);
    SerializeDFS(node.Right, sb);
}

TreeNode? Deserialize(string data) {
    var queue = new Queue<string>(
        data.Split(',', StringSplitOptions.RemoveEmptyEntries)
    );
    return DeserializeDFS(queue);
}

TreeNode? DeserializeDFS(Queue<string> queue) {
    if (queue.Count == 0) return null;
    string val = queue.Dequeue();
    if (val == "null") return null;

    var node = new TreeNode(int.Parse(val));
    node.Left = DeserializeDFS(queue);
    node.Right = DeserializeDFS(queue);
    return node;
}
```

```python
from collections import deque

def serialize(root: Optional[TreeNode]) -> str:
    tokens: list[str] = []

    def dfs(node: Optional[TreeNode]) -> None:
        if node is None:
            tokens.append("null")  # Explicit null marker preserves exact tree shape
            return
        tokens.append(str(node.val))
        dfs(node.left)
        dfs(node.right)

    dfs(root)
    return ",".join(tokens)

def deserialize(data: str) -> Optional[TreeNode]:
    if not data:
        return None
    queue = deque(data.split(","))

    def dfs() -> Optional[TreeNode]:
        if not queue:
            return None
        token = queue.popleft()
        if token == "null":
            return None

        node = TreeNode(int(token))
        node.left = dfs()
        node.right = dfs()
        return node

    return dfs()
```

**Complexity Breakdown:**
- **Time Complexity:** `O(N)` for both `Serialize` and `Deserialize` — each of the `N` nodes and `N + 1` null slots is processed once.
- **Auxiliary Space:** `O(N)` for the token queue in `Deserialize` plus `O(H)` recursion call stack (`O(log N)` balanced, `O(N)` skewed).
- **Output Space:** `O(N)` — the serialized string stores `2N + 1` comma-separated tokens (`N` values + `N + 1` `"null"` markers).

**Example:**

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    S1["1"]:::rootNode
    S2["2"]:::leafNode
    S3["3"]:::leafNode

    S1 --> S2
    S1 --> S3

    classDef rootNode fill:#0d47a1,stroke:#82b1ff,stroke-width:2px,color:#ffffff
    classDef leafNode fill:#1b5e20,stroke:#81c784,stroke-width:2px,color:#ffffff
```

- **Serialize:** `"1,2,null,null,3,null,null,"`
  - Preorder order: `1`, then left subtree `2` (leaves `null`, `null`), then right subtree `3` (leaves `null`, `null`).
- **Deserialize:** Queue `[1, 2, null, null, 3, null, null]`
  - Dequeue `1` -> Instantiate `Node(1)`
  - Dequeue `2` -> Attach as `Node(1).left`
  - Dequeue `null`, `null` -> Children of `2` are null
  - Dequeue `3` -> Attach as `Node(1).right`
  - Dequeue `null`, `null` -> Children of `3` are null
- **Result:** Exact identical binary tree reconstructed in `O(N)` time.

**Edge-Case Dry Runs:**
- **Empty tree (`root == null`):** `Serialize` outputs `"null,"` (or `"null"` in Python). `Deserialize` dequeues `"null"` and returns `null`.
- **Single-node tree (`[42]`):** `Serialize` outputs `"42,null,null,"`. `Deserialize` creates `Node(42)` and sets both `Left` and `Right` to `null`.
- **Duplicate values & negative numbers:** Suppose root is `-1` with left child `-1`. `Serialize` emits `"-1,-1,null,null,null"`; because structure is encoded positionally via `"null"` markers, `Deserialize` rebuilds the exact shape without value collisions.
- **Skewed tree:** Stack depth in both `SerializeDFS` and `DeserializeDFS` reaches `O(N)`.

---

## 🎯 CHAPTER 5: PERFORMANCE, TRADE-OFFS & REAL SYSTEMS

### 5.1 Complexity Analysis

| Operation | Best/Avg | Worst | Space |
|-----------|----------|-------|-------|
| Search | O(log n) | O(n)* | O(log n) recursion |
| Insert | O(log n) | O(n)* | O(log n) recursion |
| Delete | O(log n) | O(n)* | O(log n) recursion |
| Traversal | O(n) | O(n) | O(log n) to O(n)** |

*Worst case in degenerate (unbalanced) tree  
**Recursive uses O(height) stack; iterative uses O(height) extra space

### 5.2 Real-World Systems Using Trees

#### Java TreeMap & TreeSet

```java
TreeMap<String, Integer> map = new TreeMap<>();
// Internally: Red-Black tree
// Guarantees: O(log n) get, put, remove
map.put("Alice", 100);   // O(log n)
map.get("Alice");        // O(log n)
```

**Why Red-Black?** More balanced insertions/deletions in typical workloads. Java prioritizes update efficiency.

#### C++ std::map and std::set

```cpp
std::map<string, int> map;  // Red-Black tree under the hood
map["Alice"] = 100;         // O(log n)
auto it = map.find("Bob");  // O(log n)
```

Same reasoning as Java – production systems need reliable performance for frequent updates.

#### Linux Kernel – CFS Scheduler

The CPU scheduler maintains a **Red-Black tree of runnable processes**, keyed by virtual runtime. This allows:
- O(log n) to find next process to run  
- O(log n) to add/remove processes  
- Handles thousands of processes efficiently  

#### PostgreSQL & Databases

B-Trees (generalization of BSTs) are used for:
- Indexes on columns  
- Fast lookups by value  
- Range queries (find all rows where age between 20 and 30)  

Chosen over balanced BSTs because B-Trees minimize disk I/O (multiple keys per node).

---

### 5.3 AVL vs Red-Black: Which One?

| Aspect | AVL | Red-Black |
|--------|-----|-----------|
| Balance | Strict (|height diff| ≤ 1) | Relaxed (color rules) |
| Rotations per insert | 1 on avg | ~1 on avg |
| Rotations per delete | Up to O(log n) | ~2 on avg |
| Search time | Tighter O(log n) | Slightly looser O(log n) |
| **Production use** | Less common | Java, C++, Linux ✓ |

**Rule:** AVL is theoretically tighter; Red-Black is practically simpler. Use Red-Black unless you have mostly searches (then AVL might be better).

---

## 📚 CHAPTER 6: OPTIONAL ADVANCED (Day 5) – AUGMENTED TREES & ORDER-STATISTICS

### 6.1 Why Augment?

**Idea:** Store extra info at each node (beyond just value) to answer queries faster.

**Example: Subtree Size**

Store `subtree_size` = number of nodes in subtree rooted here.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    A4["4 (size = 6)"]:::rootNode
    A2["2 (size = 3)"]:::internalNode
    A5["5 (size = 2)"]:::internalNode
    A1["1 (size = 1)"]:::leafNode
    A3["3 (size = 1)"]:::leafNode
    A6["6 (size = 1)"]:::leafNode

    A4 --> A2
    A4 --> A5
    A2 --> A1
    A2 --> A3
    A5 --> A6

    classDef rootNode fill:#0d47a1,stroke:#82b1ff,stroke-width:2px,color:#ffffff
    classDef internalNode fill:#37474f,stroke:#90a4ae,stroke-width:2px,color:#ffffff
    classDef leafNode fill:#1b5e20,stroke:#81c784,stroke-width:2px,color:#ffffff
```

**Size Recurrence:**
- `size[node] = 1 + size[node.left] + size[node.right]`
- `size[1] = 1`, `size[3] = 1`, `size[6] = 1`
- `size[2] = 1 + 1 + 1 = 3`
- `size[5] = 1 + 0 + 1 = 2`
- `size[4] = 1 + 3 + 2 = 6`

**Benefits:**
- Find `k`-th smallest in `O(log N)`
- Count elements in range in `O(log N)`
- Rank queries (count elements `<= x`) in `O(log N)`

### 6.2 Order-Statistics: Find Kth Smallest

**Without augmentation:** Full in-order traversal takes `O(N)` time.  
**With size augmentation:** Binary search down the tree in `O(height) = O(log N)` time.

```csharp
public class AugmentedNode {
    public int Val;
    public int Size;
    public AugmentedNode? Left;
    public AugmentedNode? Right;
    public AugmentedNode(int val, int size = 1) {
        Val = val;
        Size = size;
    }
}

AugmentedNode? KthSmallest(AugmentedNode? root, int k) {
    if (root == null || k <= 0 || k > root.Size) return null;  // Bounds guard
    int leftSize = root.Left?.Size ?? 0;

    if (leftSize >= k) {
        // k-th smallest lies entirely in left subtree
        return KthSmallest(root.Left, k);
    } else if (leftSize + 1 == k) {
        // Current node is the exact k-th smallest element
        return root;
    } else {
        // Skip leftSize + 1 nodes and search in right subtree
        return KthSmallest(root.Right, k - leftSize - 1);
    }
}
```

```python
class AugmentedNode:
    def __init__(
        self,
        val: int,
        size: int = 1,
        left: Optional["AugmentedNode"] = None,
        right: Optional["AugmentedNode"] = None,
    ) -> None:
        self.val = val
        self.size = size
        self.left = left
        self.right = right

def kth_smallest(root: Optional[AugmentedNode], k: int) -> Optional[AugmentedNode]:
    if root is None or k <= 0 or k > root.size:
        return None  # Bounds guard

    left_size = root.left.size if root.left is not None else 0

    if left_size >= k:
        # k-th smallest lies entirely in left subtree
        return kth_smallest(root.left, k)
    if left_size + 1 == k:
        # Current node is the exact k-th smallest element
        return root
    # Skip left_size + 1 nodes and search in right subtree
    return kth_smallest(root.right, k - left_size - 1)
```

**Step-by-Step Search Traces on Inorder Sequence `[1, 2, 3, 4, 5, 6]`:**

1. **Find 4th Smallest (`k = 4`):**
   - At root `4`: `leftSize = 3`.
   - `leftSize + 1 = 3 + 1 = 4 == k`.
   - **Found:** Returns node `4`!

2. **Find 5th Smallest (`k = 5`):**
   - At root `4`: `leftSize = 3`, `k = 5 > 4`.
   - Recurse right with adjusted `k' = 5 - 3 - 1 = 1`.
   - At node `5`: `leftSize = 0`.
   - `leftSize + 1 = 0 + 1 = 1 == k'`.
   - **Found:** Returns node `5`!

3. **Find 2nd Smallest (`k = 2`):**
   - At root `4`: `leftSize = 3`, `k = 2 <= 3`.
   - Recurse left with `k = 2`.
   - At node `2`: `leftSize = 1`.
   - `leftSize + 1 = 1 + 1 = 2 == k`.
   - **Found:** Returns node `2`!

---

### 6.3 Maintaining Augmentation During Updates

When you insert or delete, you must update `size` values bottom-up.

```csharp
AugmentedNode InsertAugmented(AugmentedNode? root, int value) {
    if (root == null) {
        return new AugmentedNode(value, size: 1);
    }

    if (value < root.Val) {
        root.Left = InsertAugmented(root.Left, value);
    } else if (value > root.Val) {
        root.Right = InsertAugmented(root.Right, value);
    }

    // Recompute subtree size bottom-up on the recursion unwind
    root.Size = 1 + (root.Left?.Size ?? 0) + (root.Right?.Size ?? 0);
    return root;
}
```

```python
def insert_augmented(root: Optional[AugmentedNode], value: int) -> AugmentedNode:
    if root is None:
        return AugmentedNode(value, size=1)

    if value < root.val:
        root.left = insert_augmented(root.left, value)
    elif value > root.val:
        root.right = insert_augmented(root.right, value)

    # Recompute subtree size bottom-up on the recursion unwind
    left_size = root.left.size if root.left is not None else 0
    right_size = root.right.size if root.right is not None else 0
    root.size = 1 + left_size + right_size
    return root
```

**Cost:** O(log n) per insertion (update all ancestors on path).

---

## ✅ WEEK 07 COMPREHENSIVE CHECKLIST

### Conceptual Mastery

By end of Week 7, verify:

- [ ] **Tree Anatomy:** Explain height, depth, full/complete/balanced/degenerate with examples  
- [ ] **All Traversals:** Hand-trace preorder, inorder, postorder, level-order on 5-node tree  
- [ ] **BST Invariant:** Explain global constraint and why it enables search  
- [ ] **BST Operations:** Code search, insert, delete (all 3 cases) from memory  
- [ ] **Deletion Mastery:** Explain successor finding and why it works  
- [ ] **Balance Concepts:** Explain why height matters, what balance guarantees  
- [ ] **AVL vs RB:** Compare rotations, trade-offs, production systems  
- [ ] **Tree Patterns:** Recognize and code diameter, LCA, path sum, serialization  
- [ ] **Iterative Traversals:** Code inorder iterative, understand postorder with previous pointer  

### Implementation Fluency

- [ ] **Recursive Traversals:** Preorder, inorder, postorder – clean, no bugs  
- [ ] **Iterative Inorder:** With explicit stack, < 10 minutes  
- [ ] **BST Search:** Navigate and return correct node  
- [ ] **BST Insert:** Maintain invariant, handle duplicates  
- [ ] **BST Delete:** All 3 cases, successor logic  
- [ ] **Diameter:** Return (height, max_diameter), trace on 3 trees  
- [ ] **LCA:** 3-case logic, trace through examples  
- [ ] **Path Sum:** DFS + backtracking, clean implementation  
- [ ] **Serialization:** Preorder + null, deserialize with queue  

### Problem-Solving

- [ ] **Pattern Recognition:** Given new problem, identify if it's diameter/LCA/path-sum-like  
- [ ] **Trade-off Analysis:** Explain why Red-Black used in Java, why B-Trees in databases  
- [ ] **Edge Cases:** Nulls, single nodes, degenerate trees, duplicates  
- [ ] **Complexity:** State time/space for each operation, best/avg/worst  
- [ ] **Interview Communication:** Explain not just code, but why the approach works  

### Interview Readiness

- [ ] **Mock interviews:** 30+ min session solving 2-3 tree problems  
- [ ] **Weak-point identification:** Which topics feel shaky?  
- [ ] **System explanation:** Explain why Java TreeMap uses Red-Black (not just "it does")  
- [ ] **Production awareness:** Name 3+ systems using trees, explain the choice  

---

## 🔄 WEEK 07 INTEGRATION & ROADMAP

### How Week 07 Fits Into Curriculum

**Depends On (Prior Weeks):**
- Week 1: Recursion mechanics (traversals use recursion)  
- Week 2: Arrays, linked lists (understand memory vs pointers)  
- Week 3: Sorting (understand comparison-based ordering)  

**Enables (Future Weeks):**
- Week 8: Graphs (trees are special graphs; traversals transfer)  
- Week 9: MST algorithms (use augmented trees for efficiency)  
- Week 10: DP on trees (tree structure + recurrence patterns)  
- Week 13: Advanced analysis (amortized cost of rotations)  

### Self-Scoring Rubric

For each category, rate yourself 1-5:

| Category | 1 (Lost) | 2 (Struggling) | 3 (Solid) | 4 (Strong) | 5 (Mastery) |
|----------|----------|---|---|---|---|
| **Tree Anatomy** | Can't define height | Define but confused depth/height | Define correctly | Explain why they matter | Design trees with specific properties |
| **Traversals** | Mix up orders | 50% correct on traces | 75% correct | 95%+ correct, know uses | Code all 4, explain edge cases |
| **BST Invariant** | Don't understand | Understand but can't check | Check locally only | Check with bounds | Explain why local checks fail |
| **Deletion** | Stuck on any case | Code 1-2 cases | Code all 3, some bugs | All 3 cases clean | Explain successor by heart, edge cases |
| **Balance** | Don't know why | Know it matters | Describe AVL/RB | Explain trade-offs | Design custom balance strategy |
| **Tree Patterns** | Can't recognize | Recognize but stuck | Code 2-3 patterns | Code most cleanly | Design pattern solutions from scratch |
| **Production Awareness** | Can't name systems | Name 1-2 systems | Name 3+, vague why | Explain Java TreeMap choice | Argue for/against balance strategy |

**Target:** Aim for 4+ in most categories by end of week.

---

## 📝 SELF-ASSESSMENT & NEXT STEPS

### If You're Not Ready

Spend extra time on:

1. **Weakest topic** (from rubric above)  
2. **Re-code** operations without notes (BST ops, key patterns)  
3. **Hand-trace** complex examples (10-node tree, delete with 2 children)  
4. **Interview practice** – solve 10 more tree problems, explain aloud  
5. **System research** – deep-dive on why Java chose Red-Black, how PostgreSQL uses B-Trees  

### If You're Ready for Week 08

✅ You're ready to move to **Week 08: Graphs** when:

- [ ] All daily checklists complete (Days 1-4 core, Day 5 optional)  
- [ ] You scored 4+ on most rubric categories  
- [ ] You can code all major operations without notes  
- [ ] You explained a tree concept aloud (to friend, recording, or interviewer)  
- [ ] You feel confident recognizing patterns in new problems  
- [ ] You understand why production systems chose specific balance strategies  

---

## 📊 WEEK 07 VISUAL SUMMARY TABLE

| Day | Core Topic | Complexity (Avg) | Key Mechanism | Mastery Signal |
|-----|-----------|---|---|---|
| **1** | Binary Trees & Traversals | O(n) traversal | 4 orders, recursive + iterative | Hand-trace all 4 on 10-node tree |
| **2** | Binary Search Trees | O(log n) ops* | BST invariant, 3 deletion cases | Delete node with 2 children cleanly |
| **3** | Balanced BSTs | O(log n) insert/delete | Rotations, AVL vs RB trade-offs | Rotate imbalanced tree, explain choice |
| **4** | Tree Patterns | O(log n) to O(n) | Diameter, LCA, path sum, serialize | Solve 5 pattern problems, identify quickly |
| **5** | Augmented Trees (Optional) | O(log n) queries | Subtree size, order-statistics | Find kth smallest in O(log n) |

*Best/average for balanced trees; O(n) for degenerate

---

## 🎓 RECOMMENDED LEARNING RESOURCES

### Practice & Problem Sets

1. **LeetCode (Tree Problems)** – https://leetcode.com/tag/tree/  
   - 300+ problems, difficulty ratings  
   - Discussions with explanations  

### Reading & Deep Dives

2. **MIT 6.006 Lecture Notes on Trees** – https://ocw.mit.edu/courses/introduction-to-algorithms/  
   - Official MIT course material  
   - Detailed proofs, balance analysis  

3. **CLRS (Intro to Algorithms)** – Chapters 12-13  
   - Formal definitions, proofs  
   - Augmented trees deep dive  

---

## 🏁 HOW TO USE THIS PLAYBOOK

### Scenario 1: Quick Revision (30 minutes)

1. Read **Chapter 1 (Context)** – 5 min (why trees matter)  
2. Review **Terminology** section – 5 min (height, depth, classifications)  
3. Read **Traversal Summary Table** – 5 min (all 4 orders)  
4. Hand-trace one preorder, one inorder, one postorder – 10 min  
5. Glance at **Tree Patterns** section – 5 min (pattern list)  

### Scenario 2: Deep Learning (3-4 hours)

1. **Day 1 focus:** Read Chapter 2.1-2.4 completely  
   - Understand every term  
   - Hand-trace all 4 traversals on 2-3 trees  
   - Code iterative inorder from scratch  

2. **Day 2 focus:** Read Chapter 3.1 completely  
   - Understand BST invariant deeply  
   - Code search, insert, delete  
   - Trace deletion on 3 examples (leaf, 1 child, 2 children)  

3. **Day 3 focus:** Read Chapter 3.2  
   - Understand why balance matters  
   - Learn AVL vs RB trade-offs  
   - Trace 2 rotations (LL, LR)  

4. **Day 4 focus:** Read Chapter 4 (Patterns)  
   - Code diameter, LCA, path sum  
   - Trace each on example tree  

5. **Day 5 (optional):** Read Chapter 6  
   - Understand augmentation concept  
   - Code kth smallest  

### Scenario 3: Interview Prep (1 hour intensive)

1. **Warm-up:** Hand-trace all 4 traversals – 10 min  
2. **Hot topics:** Review deletion cases (2 children focus) – 10 min  
3. **Patterns:** Code diameter + LCA without notes – 20 min  
4. **System knowledge:** Explain why Java chose Red-Black – 10 min  
5. **Speed:** Try 1 hard LeetCode tree problem – remaining time  

---

## ✨ FINAL CHECKLIST – READY FOR WEEK 08?

**Conceptual Mastery:**  
- [ ] Tree anatomy (height, depth, balance)  
- [ ] All 4 traversals  
- [ ] BST invariant enforcement  
- [ ] Deletion with successor  
- [ ] Balance purpose  

**Implementation:**  
- [ ] Recursive & iterative traversals  
- [ ] BST search, insert, delete  
- [ ] Tree patterns (diameter, LCA, path sum)  

**Interview Ready:**  
- [ ] Mock interview (30+ min, 2-3 problems)  
- [ ] Explain trade-offs (AVL vs RB, why production uses what)  
- [ ] Production awareness (Java TreeMap, Linux, PostgreSQL)  

**Progress Signal:**  
- [ ] Completed Days 1-4 core (Day 5 optional)  
- [ ] Rubric score: 4+ in most categories  
- [ ] Can code without notes  
- [ ] Explained aloud to someone  

---

## 📚 APPENDIX: COMMON MISTAKES & FIXES

### Mistake 1: Confusing Height and Depth

❌ **Wrong:** "Node 3 has height 1 because it's at depth 1"  
✅ **Right:** Height is distance to leaf; Depth is distance to root. Node 3: depth=1, height=1.

### Mistake 2: Local BST Check

❌ **Wrong:** Check only left < parent < right  
✅ **Right:** Check all left descendants < parent < all right descendants (use bounds)

### Mistake 3: Delete – Forgetting Successor Has No Left Child

❌ **Wrong:** Successor might have a left child to handle  
✅ **Right:** Successor is left-most of right subtree, so no left child; only handle right

### Mistake 4: Traversal Order Mix-up

❌ **Wrong:** Remember inorder = middle always, but confuse which subtree is which  
✅ **Right:** Inorder = LEFT, parent, RIGHT. Always left first.

### Mistake 5: Forgetting to Backtrack in DFS

❌ **Wrong:** Path list carries nodes from previous branches  
✅ **Right:** Remove from path after exploring subtree (backtrack)

---

## 🎯 CLOSING: THE BIGGER PICTURE

Trees are the **bridge between linear and graph structures**. By mastering trees, you:

1. **Understand ordered containers** – why systems use them, how they work  
2. **Build intuition for balance** – applies to hashing, segment trees, many structures  
3. **Recognize patterns** – diameter, LCA, path sum appear across problems  
4. **Read production code** – Java TreeMap, C++ std::map, databases all use these  

After this week, you're ready to:
- **Week 08:** Transfer traversals (DFS) to graphs  
- **Week 10:** Solve DP on tree problems  
- **Interviews:** Approach tree problems with confidence  
- **Production:** Understand why systems chose specific data structures  

---



### 📞 QUICK REFERENCE COMMANDS

**Find a specific topic:**  
- Binary Search Tree operations: Go to **Chapter 3.1**  
- Traversals: Go to **Chapter 2.2** (recursive) or **Chapter 2.3** (iterative)  
- Tree patterns: Go to **Chapter 4**  
- Balancing: Go to **Chapter 3.2**  
- Interview scenarios: Go to **Chapter 5**

**Practice problem recommendations:**  
- Easy: Traversals (all 4), basic BST search  
- Medium: Deletion with 2 children, path sum, diameter  
- Hard: Serialize/deserialize, augmented trees, complex patterns

---

**END OF WEEK 07 FULL PLAYBOOK**

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
