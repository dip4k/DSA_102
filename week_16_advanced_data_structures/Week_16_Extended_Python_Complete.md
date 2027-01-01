# Week 16 Extended Python Complete v13

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
>
> 💡 **Instructor Note:** *This Python (3.11+) guide provides complete, runnable reference implementations and mental models for advanced data structures that sit just beyond the standard interview core. Use it to strengthen your intuition for randomized balancing and immutable versioned state.*

---

Most day-to-day coding interviews rely on arrays, hash maps, heaps, and standard trees. Yet Senior and Staff interviews frequently push into territory where those everyday tools start to crack—especially when you need ordered dynamic sets without the bookkeeping pain of Red-Black trees, or when you need time-travel rollback across historical versions of data without copying everything in memory.

This guide builds practical Python intuition for three high-leverage structures: **Skip Lists**, **Treaps**, and **Persistent Path-Copying Trees**. Rather than memorizing textbook proofs, we will ground each structure in an everyday physical analogy, trace why the naive solution hits a wall, and walk through clean, type-hinted Python 3.11+ implementations that you can actually run and modify.

## Focus Tags & Learning Goals

- **Must-know core:** Build clear, explainable intuition for how Skip List express lanes speed up ordered search, how a Treap uses random priorities to stay balanced on average, and how path copying enables immutable version history without duplicating untouched subtrees.
- **Should-know implementation fluency:** Be comfortable writing working Python sketches for randomized insertion, left and right tree rotations, `split` and `merge` operations, and immutable path-copying updates that preserve previous roots.
- **Optional Staff-level depth:** Connect these ideas to production systems such as memtables, Redis sorted sets, copy-on-write filesystems, and dynamic-tree or cache-oblivious workloads where memory locality matters as much as asymptotic bounds.

---

## Everyday Analogies & Intuitive Hooks

Before looking at a single line of code, anchor each structure to a physical system you already understand:

- **Skip List — Express Subway Lines:** Imagine traveling from Station 1 to Station 96 on a local train that stops at every single platform. It is painfully slow. Now imagine a subway system stacked vertically: Level 0 is the local train hitting every station, Level 1 skips a few stations at a time, Level 2 skips whole neighborhoods, and Level 3 hops across the city. You start on the highest express line, ride forward until the next express stop would overshoot your destination, and drop down one floor to continue. Flipping a coin when a new station is added decides how many express lines it joins.
- **Treap — Coin-Flip Balancing:** A classic Binary Search Tree (BST) works like a well-organized bookshelf, except its shape depends entirely on the order in which books arrive. If books arrive already sorted, the shelf collapses into a tall, wobbly stack. A Treap (Tree + Heap) attaches a random lottery ticket number (priority) to every inserted key. Keys stay sorted left-to-right like a BST, while priorities follow a max-heap rule where higher numbers bubble upward toward the root. Because priorities are random, the tree behaves just as if the keys had arrived in a completely shuffled order, preventing worst-case collapse.
- **Persistent Path-Copying Tree — Git Commits & Copy-on-Write Snapshots:** When you edit a single file inside a project folder containing 10,000 files, Git does not clone the other 9,999 untouched files. It creates a brand-new commit object, rewrites only the directory chain leading down to the edited file, and points straight to the unchanged subtrees from the previous commit. A persistent tree applies that exact rule in memory: because every node is **immutable** (never modified after creation), old roots remain permanently frozen as trustworthy historical snapshots, and every update only needs to allocate the tiny slice of nodes along the root-to-leaf path.

---

## Progression: Naive -> Bottleneck -> Optimal

Understanding *why* an advanced structure exists is far more useful than memorizing its methods. Here is how both families evolve when naive approaches fail under scale.

### Track A: Ordered Dynamic Sets (Randomized Balancing)

1. **Naive Baseline — Plain Unbalanced BST:** Inserting keys into a simple Binary Search Tree takes only a few lines of code and gives `O(log N)` search when inputs are randomly shuffled. However, real-world inputs are rarely random: sorted timestamps, auto-incrementing user IDs, or sequential log keys turn the tree into a single linked list.
2. **The Bottleneck — Worst-Case Linear Height:** Once the BST degenerates into a skewed chain of height `N`, every lookup, insert, and delete degrades to `O(N)`. Deterministic fixes like AVL or Red-Black trees solve this, but their multi-case recoloring and double-rotation rules are notoriously error-prone to write under live interview pressure.
3. **Optimal Practical Fix — Skip Lists & Treaps:** Instead of rigid deterministic rules, both Skip Lists and Treaps use lightweight randomness to keep expected height at `O(log N)`. A Skip List layers forward express pointers over a sorted linked list, making search and insert straightforward loops. A Treap keeps BST ordering on keys and max-heap ordering on random priorities using just two short rotations (`rotate_right` and `rotate_left`) or a remarkably clean `split` and `merge` pair.

### Track B: Historical Versioning (Persistent Data Structures)

1. **Naive Baseline — Full Snapshot Cloning:** Whenever a user saves an edit and you need to support undo/redo or time-travel queries, the simplest solution is to deep-copy the entire array or tree before applying the change.
2. **The Bottleneck — `O(N)` Time and Memory Per Edit:** Cloning a dataset of `1,000,000` elements takes `O(N)` time and `O(N)` fresh memory for *every single update*. Even a modest history of `1,000` edits would balloon memory to a billion entries and stall latency on every write.
3. **Optimal Practical Fix — Structural Sharing via Path Copying:** Store the sequence in a balanced binary tree (or segment-tree layout) made strictly of **immutable nodes**. Because no existing node is ever overwritten, historical roots can safely share untouched subtrees with newer roots. Updating one element only creates a single new path of nodes from the root down to that leaf—just `O(log N)` new allocations and `O(log N)` time per version, while every older root continues to reflect its exact historical state.

---

## Visualizing Persistent Structural Sharing

In the diagram below, **Version 0** represents `[10, 20, 30, 40]`. When we update index `2` from `30` to `99`, **Version 1** allocates only three new nodes along the updated path (highlighted in amber) and directly reuses the untouched left subtree (highlighted in green).

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    V0["🕰️ Version 0 Root<br/>[10, 20, 30, 40]"] --> L0["🟢 Shared Left Subtree<br/>[10, 20]"]
    V0 --> R0["📦 Old Right Subtree<br/>[30, 40]"]
    R0 --> A0["Leaf [2]: 30"]
    R0 --> B0["🟢 Shared Leaf [3]: 40"]

    V1["✨ Version 1 Root<br/>[10, 20, 99, 40]"] --> L0
    V1 --> R1["🟡 New Right Subtree<br/>[99, 40]"]
    R1 --> A1["🟡 New Leaf [2]: 99"]
    R1 --> B0

    style V0 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style R0 fill:#eceff1,stroke:#455a64,color:#263238
    style A0 fill:#eceff1,stroke:#455a64,color:#263238
    style V1 fill:#fff8e1,stroke:#ef6c00,color:#e65100
    style R1 fill:#fff8e1,stroke:#ef6c00,color:#e65100
    style A1 fill:#fff8e1,stroke:#ef6c00,color:#e65100
    style L0 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style B0 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

Because `L0` and `B0` are immutable, neither Version 0 nor Version 1 can accidentally corrupt the other. This is *why* immutability is non-negotiable for persistence: if any thread mutated `L0` in place, both historical versions would silently change at once.

---

## Pattern 1: Skip List (Search & Insert in Python 3.11+)

A Skip List keeps all keys sorted on level `0` while probabilistically promoting nodes to higher express lanes. During `search` and `insert`, we walk right on the current level while the next node's key is strictly smaller than our target, then drop down a level.

```python
from __future__ import annotations

import random
from dataclasses import dataclass, field


@dataclass
class SkipListNode:
    """Single node holding a key and forward pointers for each express level."""

    key: int
    # forward[i] points to the next node on express level i (level 0 is the local lane).
    forward: list[SkipListNode | None] = field(default_factory=list)


class SkipList:
    """Randomized ordered set supporting expected O(log N) search and insert."""

    def __init__(self, max_level: int = 16, promotion_prob: float = 0.5) -> None:
        if max_level < 1:
            raise ValueError("max_level must be at least 1.")
        if not (0.0 < promotion_prob < 1.0):
            raise ValueError("promotion_prob must be strictly between 0 and 1.")

        self.max_level = max_level
        self.promotion_prob = promotion_prob
        self.current_level = 0
        # Sentinel head node avoids None-checks at the front of every express lane.
        self.head = SkipListNode(key=-10**18, forward=[None] * max_level)

    def _random_level(self) -> int:
        """Flip a biased coin to decide how many express lanes a new node joins."""
        level = 0
        while level < self.max_level - 1 and random.random() < self.promotion_prob:
            level += 1
        return level

    def search(self, target: int) -> bool:
        """Return True if target exists in the skip list."""
        current = self.head
        # Start from the highest active express lane and drop down whenever the next stop overshoots.
        for level in range(self.current_level, -1, -1):
            while current.forward[level] is not None and current.forward[level].key < target:
                current = current.forward[level]

        # Step onto the immediate candidate on level 0 (the complete sorted list).
        candidate = current.forward[0]
        return candidate is not None and candidate.key == target

    def insert(self, key: int) -> bool:
        """Insert key into the skip list. Returns False if key is already present."""
        # update[i] remembers the last node strictly less than key on level i.
        update: list[SkipListNode] = [self.head] * self.max_level
        current = self.head

        for level in range(self.current_level, -1, -1):
            while current.forward[level] is not None and current.forward[level].key < key:
                current = current.forward[level]
            update[level] = current

        # Guard against duplicate keys so this structure behaves cleanly as a set.
        existing = current.forward[0]
        if existing is not None and existing.key == key:
            return False

        new_level = self._random_level()
        # If the new node reaches a higher lane than seen so far, link from the sentinel head.
        if new_level > self.current_level:
            for level in range(self.current_level + 1, new_level + 1):
                update[level] = self.head
            self.current_level = new_level

        new_node = SkipListNode(key=key, forward=[None] * (new_level + 1))
        for level in range(new_level + 1):
            # Splice new_node right after update[level] without disturbing lower or upper lanes.
            new_node.forward[level] = update[level].forward[level]
            update[level].forward[level] = new_node

        return True
```

**Why this stays simple:** Every express lane is just an ordinary singly linked list sorted in ascending order. Splicing a new node requires no tree rotations and no parent pointers—only the `update` array capturing the predecessor on each level.

---

## Pattern 2: Treap (Rotations, Insert, Split & Merge in Python 3.11+)

A Treap enforces two invariants simultaneously:

1. **BST invariant on `key`:** Everything in `node.left` is strictly smaller than `node.key`, and everything in `node.right` is strictly greater than `node.key`.
2. **Max-heap invariant on `priority`:** A node's random priority is always greater than or equal to the priorities of both of its children.

Notice how rotations fix priority violations **without** breaking the BST order on keys. When a newly inserted child has a higher priority than its parent, a single rotation pulls the child upward while sliding the parent downward.

```python
from __future__ import annotations

import random
from dataclasses import dataclass


@dataclass
class TreapNode:
    """Randomized BST node pairing a comparable key with a random max-heap priority."""

    key: int
    priority: float
    left: TreapNode | None = None
    right: TreapNode | None = None


def rotate_right(root: TreapNode | None) -> TreapNode | None:
    """Promote root.left to become the new subtree root while preserving BST key order."""
    # Guard against empty roots or missing left child to avoid AttributeError.
    if root is None or root.left is None:
        return root

    new_root = root.left
    # Subtree B (new_root.right) holds keys strictly between new_root.key and root.key.
    root.left = new_root.right
    new_root.right = root
    return new_root


def rotate_left(root: TreapNode | None) -> TreapNode | None:
    """Promote root.right to become the new subtree root while preserving BST key order."""
    # Guard against empty roots or missing right child.
    if root is None or root.right is None:
        return root

    new_root = root.right
    # Subtree B (new_root.left) holds keys strictly between root.key and new_root.key.
    root.right = new_root.left
    new_root.left = root
    return new_root


def treap_insert(root: TreapNode | None, key: int, priority: float | None = None) -> TreapNode:
    """Insert key into the Treap, rotating upward to maintain the max-heap priority invariant."""
    if root is None:
        node_priority = random.random() if priority is None else priority
        return TreapNode(key=key, priority=node_priority)

    if key < root.key:
        root.left = treap_insert(root.left, key, priority)
        # If the left child now outranks root, rotate right so the higher priority floats up.
        if root.left.priority > root.priority:
            rotated = rotate_right(root)
            assert rotated is not None
            return rotated
    elif key > root.key:
        root.right = treap_insert(root.right, key, priority)
        # If the right child now outranks root, rotate left so the higher priority floats up.
        if root.right.priority > root.priority:
            rotated = rotate_left(root)
            assert rotated is not None
            return rotated
    # Duplicate key: ignore to preserve strict BST uniqueness (or update a payload/count here).
    return root


def treap_split(root: TreapNode | None, key: int) -> tuple[TreapNode | None, TreapNode | None]:
    """Split root into (left_tree with keys <= key, right_tree with keys > key)."""
    if root is None:
        return None, None

    if key < root.key:
        # Everything in root and root.right belongs in the right half; recursively split root.left.
        left_part, root.left = treap_split(root.left, key)
        return left_part, root

    # Everything in root and root.left belongs in the left half; recursively split root.right.
    root.right, right_part = treap_split(root.right, key)
    return root, right_part


def treap_merge(left: TreapNode | None, right: TreapNode | None) -> TreapNode | None:
    """Merge two Treaps assuming ALL keys in left are strictly less than ALL keys in right."""
    if left is None:
        return right
    if right is None:
        return left

    # The node with the higher priority must stay on top to preserve the max-heap invariant.
    if left.priority >= right.priority:
        left.right = treap_merge(left.right, right)
        return left

    right.left = treap_merge(left, right.left)
    return right
```

**Why `split` and `merge` are a Staff-level superpower:** Once you have `treap_split` and `treap_merge`, you can split a dynamic ordered set at *any* boundary, splice whole intervals together, or build an **implicit Treap** (indexing by subtree size instead of key) to support `O(log N)` sequence reversals and range moves.

---

## Pattern 3: Persistent Versioned Array (Path Copying in Python 3.11+)

When you mutate an ordinary Python `list` in place, the previous state is gone forever. If you want full time-travel history without copying the entire list on every write, represent the array as the leaves of an immutable binary tree.

Using `@dataclass(frozen=True)` forces Python to reject accidental in-place mutation. Every call to `update(root, idx, val)` leaves the old tree completely untouched, creates a single fresh chain of `O(log N)` nodes from the new root down to the updated leaf, and reuses the untouched sibling subtree at every level.

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PersistentNode:
    """Immutable binary-tree node representing the array slice [start, end]."""

    start: int
    end: int
    value: int | None = None
    left: PersistentNode | None = None
    right: PersistentNode | None = None


def build_persistent(values: list[int], start: int, end: int) -> PersistentNode:
    """Build Version 0 of an immutable tree over values[start..end]."""
    if start == end:
        return PersistentNode(start=start, end=end, value=values[start])

    mid = start + (end - start) // 2
    left_child = build_persistent(values, start, mid)
    right_child = build_persistent(values, mid + 1, end)
    return PersistentNode(start=start, end=end, left=left_child, right=right_child)


def update_persistent(root: PersistentNode | None, idx: int, new_val: int) -> PersistentNode:
    """Return a NEW root with index idx set to new_val while keeping root completely intact."""
    if root is None:
        raise ValueError("Cannot update an empty persistent tree.")
    if idx < root.start or idx > root.end:
        raise IndexError(f"Index {idx} out of bounds for range [{root.start}, {root.end}].")

    # Base case: leaf node for idx; allocate a brand-new leaf instead of mutating root.
    if root.start == root.end:
        return PersistentNode(start=root.start, end=root.end, value=new_val)

    mid = root.start + (root.end - root.start) // 2
    if idx <= mid:
        # Path goes left: allocate a new left child, and reuse root.right untouched.
        new_left = update_persistent(root.left, idx, new_val)
        return PersistentNode(start=root.start, end=root.end, left=new_left, right=root.right)

    # Path goes right: reuse root.left untouched, and allocate a new right child.
    new_right = update_persistent(root.right, idx, new_val)
    return PersistentNode(start=root.start, end=root.end, left=root.left, right=new_right)


def query_persistent(root: PersistentNode | None, idx: int) -> int:
    """Read the value at idx from any historical version root in O(log N) time."""
    if root is None:
        raise ValueError("Cannot query an empty persistent tree.")
    if idx < root.start or idx > root.end:
        raise IndexError(f"Index {idx} out of bounds for range [{root.start}, {root.end}].")

    current = root
    while current.start != current.end:
        mid = current.start + (current.end - current.start) // 2
        if idx <= mid:
            assert current.left is not None
            current = current.left
        else:
            assert current.right is not None
            current = current.right

    assert current.value is not None
    return current.value


class VersionedArray:
    """User-friendly manager holding an append-only list of historical tree roots."""

    def __init__(self, initial_values: list[int]) -> None:
        self._length = len(initial_values)
        self._versions: list[PersistentNode | None] = [
            build_persistent(initial_values, 0, self._length - 1) if self._length > 0 else None
        ]

    @property
    def latest_version(self) -> int:
        return len(self._versions) - 1

    def get(self, version: int, idx: int) -> int:
        """Read idx as it existed at a specific historical version."""
        if version < 0 or version >= len(self._versions):
            raise IndexError(f"Version {version} does not exist (valid: 0..{self.latest_version}).")
        return query_persistent(self._versions[version], idx)

    def set(self, base_version: int, idx: int, new_val: int) -> int:
        """Branch a new version from base_version with idx updated; returns the new version ID."""
        if base_version < 0 or base_version >= len(self._versions):
            raise IndexError(
                f"Base version {base_version} does not exist (valid: 0..{self.latest_version})."
            )
        new_root = update_persistent(self._versions[base_version], idx, new_val)
        self._versions.append(new_root)
        return self.latest_version
```

**Why only `O(log N)` nodes are allocated:** At every level of the balanced binary tree, `idx` falls into *either* the left half *or* the right half—never both. Therefore, one child pointer walks down to a newly allocated node while the other child pointer simply points straight to the existing immutable sibling from the previous version. For an array of `1,000,000` elements, a single update creates only about `21` new node objects instead of copying `1,000,000` items.

---

## Hand-Trace: Path-Copying Update (Version 0 vs. Version 1)

Suppose Version 0 stores `[10, 20, 30, 40]` across indices `[0..3]`, and we call `set(base_version=0, idx=2, new_val=99)` to produce Version 1.

| Step | Range `[start, end]` | `mid` | Branch Taken for `idx = 2` | Version 0 Pointer | Version 1 Pointer | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `[0, 3]` | `1` | Right (`2 > 1`) | `Node_A(left=L0, right=R0)` | `Node_A'(left=L0, right=R1)` | New root allocated; left child `L0` (`[10, 20]`) **reused** |
| 2 | `[2, 3]` | `2` | Left (`2 <= 2`) | `R0(left=Leaf2_30, right=B0)` | `R1(left=Leaf2_99, right=B0)` | New internal node allocated; right child `B0` (`40`) **reused** |
| 3 | `[2, 2]` | — | Base case (Leaf) | `Leaf2_30(value=30)` | `Leaf2_99(value=99)` | New leaf allocated with value `99` |

After those three steps:
- Querying `get(version=0, idx=2)` follows `Node_A -> R0 -> Leaf2_30` and still returns **`30`**.
- Querying `get(version=1, idx=2)` follows `Node_A' -> R1 -> Leaf2_99` and returns **`99`**.
- Querying `get(version=1, idx=1)` follows `Node_A' -> L0 -> Leaf1_20` and returns **`20`** using shared memory.

---

## Explicit Complexity Breakdown

In the table below, `N` is the number of elements and `V` is the total number of updates/versions created. Notice the dramatic difference between naive full cloning and persistent path copying when recording version history.

| Data Structure / Approach | Search / Read Time | Insert / Update Time | Auxiliary Working Space (per op) | Output / Stored Space (`V` versions) |
| :--- | :--- | :--- | :--- | :--- |
| **Plain Unbalanced BST** | `O(log N)` avg / `O(N)` worst | `O(log N)` avg / `O(N)` worst | `O(H)` recursion stack (`O(N)` worst) | `O(N)` (no history kept) |
| **Naive Full Array Clone** | `O(1)` | `O(N)` | `O(N)` temporary copy buffer | `O(V * N)` |
| **Skip List** | `O(log N)` expected / `O(N)` worst | `O(log N)` expected / `O(N)` worst | `O(log N)` expected `update` array | `O(N)` expected pointers |
| **Treap (Randomized BST)** | `O(log N)` expected / `O(N)` worst | `O(log N)` expected / `O(N)` worst | `O(log N)` expected recursion stack | `O(N)` nodes |
| **Persistent Path-Copying Tree** | `O(log N)` worst-case | `O(log N)` worst-case | `O(log N)` recursion stack | `O(N + V log N)` |

> **Practical Python Note:** While path copying saves massive asymptotic memory compared to `O(V * N)` full cloning, each Python object carries extra header overhead compared to a packed C array or `list`. In production systems, engineers reduce this constant factor by using higher branching factors (for example, 32-way tries/vectors as in Clojure and Scala immutable collections), which turns `log_2(N)` into `log_32(N)`.

---

## Edge-Case Checklist

Before calling an implementation done in an interview, walk through these boundary conditions:

- **Empty tree or empty array (`N == 0`):** Guard `root is None` in `rotate_right`, `rotate_left`, `treap_split`, `treap_merge`, `update_persistent`, and `query_persistent`. `VersionedArray([])` should initialize cleanly with `None` as Version 0 rather than crashing with `end = -1`.
- **Single-node tree (`N == 1`):** Rotations return the node unchanged because `root.left` or `root.right` is `None`. In `update_persistent`, `start == end` immediately returns a single new leaf node.
- **Duplicate keys:** Decide explicitly whether the structure is a **set** (ignore duplicates, as shown in `SkipList.insert` and `treap_insert`) or a **multiset/map** (update the value or increment a frequency counter on collision).
- **Missing or negative version index:** Reject `version < 0` or `version >= len(self._versions)` with a clear `IndexError`—do not accidentally let Python's negative list indexing return the latest version when a caller passes `-1` by mistake.
- **Out-of-bounds element index:** Validate `idx < root.start or idx > root.end` before recursing so invalid indices fail loudly instead of silently clamping.
- **Recursion depth:** For persistent trees and Treaps, expected height is `O(log N)` (well under Python's default recursion limit of `1000`). If you ever construct a deterministic deep path or test adversarial priorities, switch `query_persistent` and `SkipList` traversal to iterative loops.

---

## Guided Practice Ladder

Work through these drills sequentially and verify each one by hand or in Python.

1. **Must — Conceptual Check & Invariant Explanation:**
   - **Drill:** Without looking at the code, explain out loud (a) how a Skip List finds a key using express lanes, (b) the two invariants a Treap maintains simultaneously, and (c) why path copying requires immutable nodes.
   - **Expected outcome:** You can state all three clearly in plain English within 90 seconds, highlighting expected `O(log N)` vs. worst-case `O(N)` bounds.
2. **Should — Hand-Trace Rotations & Version History:**
   - **Drill:** Insert `(10, pri=0.3)`, `(20, pri=0.8)`, `(15, pri=0.9)` into an empty Treap and draw which rotation fires at each step. Then extend the `VersionedArray` example above by branching **Version 2** from **Version 0** (setting `idx=0` to `77`) rather than from Version 1.
   - **Expected outcome:** You confirm that `15` rises to the Treap root while keeping `10 < 15 < 20`, and that `get(0, 0) == 10`, `get(1, 2) == 99`, `get(2, 0) == 77`, and `get(2, 2) == 30` all coexist simultaneously as a version DAG.
3. **Optional — Staff-Level Extension (Range Sum & High Branching Factor):**
   - **Drill:** Add a `subtree_sum` field to `PersistentNode` so `range_sum(version, left, right)` answers historical range-sum queries in `O(log N)` time. Then sketch how replacing binary nodes with a branching factor of `32` slashes tree depth for a `1,000,000`-element persistent vector from `20` levels down to just `4`.
   - **Expected outcome:** You understand how persistent segment trees power point-in-time analytics and how real-world functional languages make immutable collections fast in practice.

---

## Quick Runnable Verification Block

Run this script alongside the three modules above to confirm every invariant works end to end:

```python
if __name__ == "__main__":
    # 1. Verify Skip List set semantics.
    sl = SkipList()
    for val in [30, 10, 50, 20, 40]:
        assert sl.insert(val) is True
    assert sl.insert(20) is False  # Duplicate ignored.
    assert sl.search(30) is True
    assert sl.search(99) is False

    # 2. Verify Treap BST + max-heap invariants after inserts, split, and merge.
    treap_root: TreapNode | None = None
    for k, p in [(10, 0.3), (20, 0.8), (15, 0.9), (5, 0.5)]:
        treap_root = treap_insert(treap_root, k, priority=p)
    assert treap_root is not None and treap_root.key == 15  # Highest priority floats to root.

    left_t, right_t = treap_split(treap_root, 12)
    merged_t = treap_merge(left_t, right_t)
    assert merged_t is not None and merged_t.key == 15

    # 3. Verify Persistent VersionedArray immutability and branching history.
    va = VersionedArray([10, 20, 30, 40])
    v1 = va.set(base_version=0, idx=2, new_val=99)
    v2 = va.set(base_version=0, idx=0, new_val=77)
    assert va.get(0, 2) == 30 and va.get(0, 0) == 10
    assert va.get(v1, 2) == 99 and va.get(v1, 0) == 10
    assert va.get(v2, 0) == 77 and va.get(v2, 2) == 30

    print("All Skip List, Treap, and Persistent VersionedArray checks passed.")
```

---

## Interview Talk-Track & Senior/Staff Curveballs

### 45-Second Interview Talk-Track

> "When I need an ordered dynamic set in an interview and want to avoid the tricky rebalancing cases of Red-Black trees, I reach for either a **Skip List** or a **Treap**. Both use lightweight randomness to keep expected height at `O(log N)` with minimal code. If the problem also asks for undo/redo, branching timelines, or point-in-time historical reads, naive full-copying blows up to `O(V * N)` memory. Instead, I use **immutable path copying**: every update allocates only the `O(log N)` nodes on the root-to-leaf path and safely reuses untouched subtrees, giving `O(log N)` time and space per version while keeping every historical root intact."

### Curveball 1: Memory Growth & Garbage Collection in Long-Lived Histories

- **Question:** *"Path copying is `O(log N)` per write, which beats `O(N)`. Still, after 100 million writes, won't memory eventually run out?"*
- **Strong Answer:** Yes—`O(N + V log N)` still grows monotonically if you keep references to every version root forever. In production, you bound retention with **version compaction or sliding-window expiration** (similar to Git garbage collection or MVCC vacuuming in PostgreSQL): drop references to obsolete roots so standard garbage collection reclaims unreachable path nodes while keeping any nodes still referenced by newer snapshots alive.

### Curveball 2: Concurrency — Why Production Engines Often Prefer Skip Lists Over Treaps

- **Question:** *"Skip Lists and Treaps both give expected `O(log N)`. Why do LevelDB, RocksDB, and Redis Sorted Sets lean heavily on Skip Lists instead of Treaps?"*
- **Strong Answer:** Under heavy concurrency, a Treap rotation reshapes parent and child pointers near the top of the tree, which forces coarse locking or complex retry logic for concurrent readers and writers. In contrast, a Skip List only performs localized forward-pointer splices without restructuring the whole spine. That makes **lock-free or fine-grained concurrent Skip Lists** much simpler to engineer, while also making range scans on level 0 a straight sequential linked-list walk.

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
