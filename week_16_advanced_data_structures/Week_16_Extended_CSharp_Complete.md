# 💻 Week 16 Extended C# Complete Reference (.NET 8/9)

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [🐍 Python Companion](Week_16_Extended_Python_Complete.md)
>
> 💡 **Instructor Note:** *In this guide, we move beyond standard library collections like `Dictionary<TKey, TValue>` and `SortedDictionary<TKey, TValue>` to build three high-leverage advanced structures in idiomatic .NET 8/9 C#: a Randomized Skip List, a Treap, and a Persistent Segment Tree. Focus on why each invariant keeps operations fast without complex manual rebalancing.*

---

## 🎯 Focus & Interview Scope

Most 45-minute FAANG coding rounds stick to arrays, hash maps, heaps, and standard trees. You reach for Week 16 structures when a follow-up question pushes past a standard collection's sweet spot: fast concurrent-friendly ordered lists without red-black tree lock contention, randomized balanced trees that support range splits and merges in a few lines, or time-travel queries that inspect historical snapshots without cloning the entire dataset.

- **Must know:** How Skip List levels accelerate searches, how a Treap combines a binary search tree with a max-heap priority, and how persistent path copying reuses unchanged subtrees.
- **Should implement:** Clean, guard-railed C# implementations of leveled forward pointers, `RotateRight` / `RotateLeft`, `Split` / `Merge`, and immutable `record`-based path copying.
- **Good to discuss:** Trade-offs against .NET built-ins (`SortedDictionary<K, V>`, `ImmutableDictionary<K, V>`), garbage-collection pressure, and lock-free snapshot reads.

---

## 🧠 Intuitive Hooks: Everyday Analogies

Before looking at a single line of C#, anchor each data structure to a picture you already understand.

1. **Skip List — Express Train Stops:** Imagine riding a commuter rail line across a huge city. If the train stopped at every single neighborhood station, crossing town would take forever. Instead, express trains jump ten stations at a time, regional trains jump three stations at a time, and local trains stop at every block. When you search for a destination key, you ride the highest express line until the next stop would overshoot your target, then step down one track and keep going.
2. **Treap — Priority Queue Glued onto a Sorted Bookshelf:** Picture a bookshelf where every book must stay strictly in alphabetical order from left to right (that is the Binary Search Tree rule). Now imagine each book also has a random priority sticker, and heavier-priority books must always float higher than lower-priority ones (that is the Max-Heap rule). Whenever a newly shelved book has a higher priority than its parent, you gently rotate the pair to lift the high-priority book upward without ever breaking alphabetical order. Because the priorities are random, the shelf naturally stays balanced without complex red-black color rules.
3. **Persistent Tree — Git Commits Sharing Unchanged Folders:** When you edit a single file in a large repository and run `git commit`, Git does not copy the entire project folder. It creates a new snapshot node for the file you changed and the parent folders directly above it, while pointing straight to every untouched folder from the previous commit. A persistent segment tree works the exact same way: every version gets its own root reference, and unchanged subtrees are safely shared forever because nodes are immutable.

---

## 📈 From Naive to Optimal: Why These Structures Matter

Let us walk through the exact **Naive -> Bottleneck -> Optimal** progression for versioned range queries, which captures the core long-term thinking behind advanced data structures.

- **Naive Baseline (Full Copy Per Update):** Suppose you need to answer range-sum queries on an array of `N` elements and also support querying any past version after `U` updates. The simplest approach is to clone the entire array (or entire segment tree) every time a single value changes. That works mentally, yet each update costs `O(N)` time and `O(N)` extra memory. After `100,000` updates on a `100,000`-element dataset, you burn roughly `10^10` slots of RAM and trigger massive garbage-collection pauses.
- **Spotting the Bottleneck:** When you change index `i` from `5` to `12`, almost the entire tree is completely unchanged. Only the single chain of ancestor nodes leading from the root down to leaf `i` has a different sum. Cloning the untouched left and right subtrees wastes 99% of your CPU cycles and heap allocations.
- **Optimal Leap (Immutable Path Copying):** Make every tree node immutable using a C# `sealed record`. On an update, allocate brand-new nodes *only* along the root-to-leaf path (`log2(N)` nodes) and point each new node's untouched sibling reference directly at the existing node from the previous version. Every historical version remains 100% valid, reads require zero locks, and each update drops from `O(N)` to `O(log N)` time and `O(log N)` auxiliary space.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 18}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    R0["📦 Root v0<br/>Sum: 36"] --> L0["🟢 Left [0..3]<br/>Sum: 10 (Reused)"]
    R0 --> R0R["🔵 Right [4..7]<br/>Sum: 26"]
    R1["✨ Root v1<br/>Sum: 43 (New)"] --> L0
    R1 --> R1R["✨ Right v1 [4..7]<br/>Sum: 33 (New)"]
    R1R --> C1["🟢 [4..5] Reused"]
    R1R --> C2["✨ [6..7] New"]

    style R0 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style L0 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style R0R fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style R1 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style R1R fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style C1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style C2 fill:#fff3e0,stroke:#ef6c00,color:#e65100
```

*Notice how `Root v1` shares the entire green left subtree `[0..3]` and green child `[4..5]` directly with `Root v0`. Only the orange path from root to the updated leaf is newly allocated.*

---

## ⏱️ Explicit Complexity Breakdown

| Data Structure & Operation | Time (Average) | Time (Worst-Case) | Auxiliary Space | Output Space |
| :--- | :--- | :--- | :--- | :--- |
| **Skip List — Search** | `O(log N)` | `O(N)` (astronomically rare) | `O(1)` | `O(1)` |
| **Skip List — Insert / Delete** | `O(log N)` | `O(N)` | `O(MaxLevel)` update array, `O(1)` expected new pointers | `O(1)` |
| **Treap — `RotateLeft` / `RotateRight`** | `O(1)` | `O(1)` | `O(1)` | `O(1)` |
| **Treap — `Split` / `Merge`** | `O(log N)` | `O(N)` (unlucky priorities) | `O(log N)` recursion stack | `O(1)` (returns node refs) |
| **Persistent SegTree — Build (v0)** | `O(N)` | `O(N)` | `O(log N)` recursion stack | `O(N)` immutable nodes |
| **Persistent SegTree — Update (new version)** | `O(log N)` | `O(log N)` | `O(log N)` new path nodes + stack | `O(1)` (returns version ID) |
| **Persistent SegTree — Range Query (any version)** | `O(log N)` | `O(log N)` | `O(log N)` recursion stack | `O(1)` (`long` sum) |

> [!NOTE]
> For a Persistent Segment Tree, **auxiliary space per update** is `O(log N)` nodes on the copied path—dramatically better than `O(N)` full-tree cloning. Total memory after `U` updates on an array of size `N` is `O(N + U log N)`.

---

## 🧱 Production-Grade C# Implementations (.NET 8/9)

The complete code below is self-contained and ready to compile on .NET 8 or .NET 9. Every structure includes guard clauses, overflow-safe arithmetic, and comments explaining *why* each invariant holds.

```csharp
using System;
using System.Collections.Generic;

namespace Week_16.Reference;

/// <summary>
/// Production algorithmic templates for Week 16: Advanced Data Structures.
/// Includes a Randomized Skip List, a Treap (BST + Max-Heap), and an
/// immutable path-copying Persistent Segment Tree.
/// </summary>
public static class Week16Engine
{
    /// <summary>
    /// Quick smoke test exercising all three Week 16 structures end to end.
    /// </summary>
    public static void RunVerificationDemo()
    {
        // 1. Randomized Skip List
        var skipList = new RandomizedSkipList<int, string>();
        skipList.Insert(10, "ten");
        skipList.Insert(20, "twenty");
        skipList.Insert(15, "fifteen");
        bool found = skipList.TryGetValue(15, out string? val);
        Console.WriteLine($"SkipList[15] found={found}, value={val}");

        // 2. Treap (BST on key + Max-Heap on random priority)
        var treap = new Treap<int>();
        foreach (int k in new[] { 30, 10, 50, 20, 40 })
        {
            treap.Insert(k);
        }
        Console.WriteLine($"Treap contains 20: {treap.Contains(20)}, count={treap.Count}");

        // 3. Persistent Segment Tree (immutable path copying)
        var pst = new PersistentSegmentTree(new[] { 1, 2, 3, 4, 5, 6, 7, 8 });
        int v1 = pst.Update(baseVersion: 0, index: 6, newValue: 14);
        Console.WriteLine($"PST v0 sum [0..7] = {pst.QuerySum(0, 0, 7)}"); // 36
        Console.WriteLine($"PST v1 sum [0..7] = {pst.QuerySum(v1, 0, 7)}"); // 43
    }
}

// ============================================================================
// 1. RANDOMIZED SKIP LIST (Leveled Forward Pointers)
// ============================================================================

/// <summary>
/// Sorted key-value map backed by probabilistic express lanes.
/// Invariant: Every level i is a sorted singly linked list, and every node
/// present at level i also appears at all lower levels [0 .. i - 1].
/// </summary>
public sealed class RandomizedSkipList<TKey, TValue> where TKey : IComparable<TKey>
{
    private const int DefaultMaxLevel = 16; // Supports ~65,536 elements efficiently with p = 0.5
    private const double PromotionProbability = 0.5;

    private sealed class SkipNode
    {
        public TKey Key { get; }
        public TValue Value { get; set; }
        public SkipNode?[] Forward { get; }

        public SkipNode(TKey key, TValue value, int level)
        {
            Key = key;
            Value = value;
            // Level is 0-based, so level 0 needs 1 slot, level L needs L + 1 slots.
            Forward = new SkipNode?[level + 1];
        }
    }

    private readonly int _maxLevel;
    private readonly SkipNode _head; // Sentinel node anchors all express lanes
    private int _currentLevel;
    public int Count { get; private set; }

    public RandomizedSkipList(int maxLevel = DefaultMaxLevel)
    {
        if (maxLevel < 1 || maxLevel > 32)
        {
            throw new ArgumentOutOfRangeException(nameof(maxLevel), "maxLevel must be between 1 and 32.");
        }

        _maxLevel = maxLevel;
        _head = new SkipNode(default!, default!, _maxLevel);
        _currentLevel = 0;
    }

    /// <summary>
    /// Searches from the highest express lane down to level 0.
    /// </summary>
    public bool TryGetValue(TKey key, out TValue value)
    {
        ArgumentNullException.ThrowIfNull(key);

        SkipNode current = _head;

        // Ride the highest express lane until the next node would overshoot key.
        for (int level = _currentLevel; level >= 0; level--)
        {
            while (current.Forward[level] is { } next && next.Key.CompareTo(key) < 0)
            {
                current = next;
            }
        }

        // Only level 0 contains every key, so step forward once at level 0 to check exact match.
        SkipNode? candidate = current.Forward[0];
        if (candidate is not null && candidate.Key.CompareTo(key) == 0)
        {
            value = candidate.Value;
            return true;
        }

        value = default!;
        return false;
    }

    /// <summary>
    /// Inserts a new key-value pair, or overwrites the value if the key already exists.
    /// </summary>
    public void Insert(TKey key, TValue value)
    {
        ArgumentNullException.ThrowIfNull(key);

        // Remember the rightmost predecessor strictly less than key on every level.
        var update = new SkipNode[_maxLevel + 1];
        SkipNode current = _head;

        for (int level = _currentLevel; level >= 0; level--)
        {
            while (current.Forward[level] is { } next && next.Key.CompareTo(key) < 0)
            {
                current = next;
            }
            update[level] = current;
        }

        SkipNode? existing = current.Forward[0];
        if (existing is not null && existing.Key.CompareTo(key) == 0)
        {
            // Duplicate key policy: update value in place without allocating extra links.
            existing.Value = value;
            return;
        }

        int newLevel = RollRandomLevel();
        if (newLevel > _currentLevel)
        {
            // Any newly opened express lane starts from the sentinel head.
            for (int level = _currentLevel + 1; level <= newLevel; level++)
            {
                update[level] = _head;
            }
            _currentLevel = newLevel;
        }

        var newNode = new SkipNode(key, value, newLevel);

        // Splice newNode into levels [0 .. newLevel], preserving sorted order on every lane.
        for (int level = 0; level <= newLevel; level++)
        {
            newNode.Forward[level] = update[level].Forward[level];
            update[level].Forward[level] = newNode;
        }

        Count++;
    }

    /// <summary>
    /// Deletes a key if present and collapses empty top express lanes.
    /// </summary>
    public bool Remove(TKey key)
    {
        ArgumentNullException.ThrowIfNull(key);

        var update = new SkipNode[_maxLevel + 1];
        SkipNode current = _head;

        for (int level = _currentLevel; level >= 0; level--)
        {
            while (current.Forward[level] is { } next && next.Key.CompareTo(key) < 0)
            {
                current = next;
            }
            update[level] = current;
        }

        SkipNode? target = current.Forward[0];
        if (target is null || target.Key.CompareTo(key) != 0)
        {
            return false;
        }

        // Unlink target from every lane where it appears.
        for (int level = 0; level <= _currentLevel; level++)
        {
            if (update[level].Forward[level] != target)
            {
                break; // Because levels are contiguous from 0 upward, higher lanes cannot point to target.
            }
            update[level].Forward[level] = target.Forward[level];
        }

        // Trim unused empty express lanes so future searches do not scan nulls.
        while (_currentLevel > 0 && _head.Forward[_currentLevel] is null)
        {
            _currentLevel--;
        }

        Count--;
        return true;
    }

    /// <summary>
    /// Flips a fair coin repeatedly using thread-safe Random.Shared to pick node height.
    /// </summary>
    private int RollRandomLevel()
    {
        int level = 0;
        while (level < _maxLevel && Random.Shared.NextDouble() < PromotionProbability)
        {
            level++;
        }
        return level;
    }
}

// ============================================================================
// 2. TREAP (BST on Key + Max-Heap on Random Priority)
// ============================================================================

/// <summary>
/// Randomized balanced binary search tree supporting O(log N) expected
/// Insert, Delete, Contains, Split, and Merge operations.
/// Invariant 1 (BST): Left subtree keys &lt; node.Key &lt; Right subtree keys.
/// Invariant 2 (Max-Heap): node.Priority &gt;= child.Priority for all children.
/// </summary>
public sealed class Treap<TKey> where TKey : IComparable<TKey>
{
    public sealed class TreapNode
    {
        public TKey Key { get; }
        public double Priority { get; }
        public int Size { get; set; }
        public TreapNode? Left { get; set; }
        public TreapNode? Right { get; set; }

        public TreapNode(TKey key, double priority)
        {
            Key = key;
            Priority = priority;
            Size = 1;
        }
    }

    private TreapNode? _root;
    public int Count => GetSize(_root);

    private static int GetSize(TreapNode? node) => node?.Size ?? 0;

    private static void RefreshSize(TreapNode node)
    {
        // Maintain accurate subtree counts after every structural pointer change.
        node.Size = 1 + GetSize(node.Left) + GetSize(node.Right);
    }

    /// <summary>
    /// Rotates left child upward while strictly preserving BST in-order sequence.
    /// </summary>
    public static TreapNode RotateRight(TreapNode root)
    {
        ArgumentNullException.ThrowIfNull(root);
        if (root.Left is null) return root;

        TreapNode newRoot = root.Left;
        root.Left = newRoot.Right;
        newRoot.Right = root;

        // Refresh the lower node first so newRoot computes the updated total.
        RefreshSize(root);
        RefreshSize(newRoot);
        return newRoot;
    }

    /// <summary>
    /// Rotates right child upward while strictly preserving BST in-order sequence.
    /// </summary>
    public static TreapNode RotateLeft(TreapNode root)
    {
        ArgumentNullException.ThrowIfNull(root);
        if (root.Right is null) return root;

        TreapNode newRoot = root.Right;
        root.Right = newRoot.Left;
        newRoot.Left = root;

        RefreshSize(root);
        RefreshSize(newRoot);
        return newRoot;
    }

    /// <summary>
    /// Splits the tree into (Left: keys &lt; pivot, Right: keys &gt;= pivot).
    /// </summary>
    public static (TreapNode? Left, TreapNode? Right) Split(TreapNode? root, TKey pivot)
    {
        if (root is null)
        {
            return (null, null);
        }

        if (root.Key.CompareTo(pivot) < 0)
        {
            // root and its entire left subtree belong to the Left partition.
            var (subLeft, subRight) = Split(root.Right, pivot);
            root.Right = subLeft;
            RefreshSize(root);
            return (root, subRight);
        }
        else
        {
            // root and its entire right subtree belong to the Right partition.
            var (subLeft, subRight) = Split(root.Left, pivot);
            root.Left = subRight;
            RefreshSize(root);
            return (subLeft, root);
        }
    }

    /// <summary>
    /// Merges two treaps where every key in left is strictly less than every key in right.
    /// </summary>
    public static TreapNode? Merge(TreapNode? left, TreapNode? right)
    {
        if (left is null) return right;
        if (right is null) return left;

        // Whichever root has the higher random priority stays on top to keep the Max-Heap rule.
        if (left.Priority >= right.Priority)
        {
            left.Right = Merge(left.Right, right);
            RefreshSize(left);
            return left;
        }
        else
        {
            right.Left = Merge(left, right.Left);
            RefreshSize(right);
            return right;
        }
    }

    public bool Contains(TKey key)
    {
        ArgumentNullException.ThrowIfNull(key);

        TreapNode? current = _root;
        while (current is not null)
        {
            int cmp = key.CompareTo(current.Key);
            if (cmp == 0) return true;
            current = cmp < 0 ? current.Left : current.Right;
        }
        return false;
    }

    public void Insert(TKey key)
    {
        ArgumentNullException.ThrowIfNull(key);
        _root = InsertInternal(_root, key, Random.Shared.NextDouble());
    }

    private static TreapNode InsertInternal(TreapNode? node, TKey key, double priority)
    {
        if (node is null)
        {
            return new TreapNode(key, priority);
        }

        int cmp = key.CompareTo(node.Key);
        if (cmp == 0)
        {
            // Duplicate key guard: ignore duplicates to keep keys unique as a mathematical set.
            return node;
        }

        if (cmp < 0)
        {
            node.Left = InsertInternal(node.Left, key, priority);
            // If child's random priority violates Max-Heap, rotate right to bubble it up.
            if (node.Left.Priority > node.Priority)
            {
                return RotateRight(node);
            }
        }
        else
        {
            node.Right = InsertInternal(node.Right, key, priority);
            // If child's random priority violates Max-Heap, rotate left to bubble it up.
            if (node.Right.Priority > node.Priority)
            {
                return RotateLeft(node);
            }
        }

        RefreshSize(node);
        return node;
    }

    public bool Remove(TKey key)
    {
        ArgumentNullException.ThrowIfNull(key);
        bool removed = false;
        _root = RemoveInternal(_root, key, ref removed);
        return removed;
    }

    private static TreapNode? RemoveInternal(TreapNode? node, TKey key, ref bool removed)
    {
        if (node is null) return null;

        int cmp = key.CompareTo(node.Key);
        if (cmp < 0)
        {
            node.Left = RemoveInternal(node.Left, key, ref removed);
        }
        else if (cmp > 0)
        {
            node.Right = RemoveInternal(node.Right, key, ref removed);
        }
        else
        {
            removed = true;
            // Merging the left and right subtrees removes this node cleanly while keeping both invariants.
            return Merge(node.Left, node.Right);
        }

        RefreshSize(node);
        return node;
    }
}

// ============================================================================
// 3. PERSISTENT SEGMENT TREE (Immutable Path Copying via C# Record)
// ============================================================================

/// <summary>
/// Versioned range-sum structure backed by immutable path-copied nodes.
/// Every update returns a brand-new version ID while preserving all prior
/// versions untouched and safe for lock-free concurrent reads.
/// </summary>
public sealed class PersistentSegmentTree
{
    /// <summary>
    /// Immutable node record. Because fields cannot change after construction,
    /// multiple tree versions can safely share the exact same subtree references.
    /// </summary>
    private sealed record SegmentNode(long Sum, SegmentNode? Left, SegmentNode? Right);

    private readonly int _length;
    private readonly List<SegmentNode?> _versions = new();

    public int VersionCount => _versions.Count;

    public PersistentSegmentTree(ReadOnlySpan<int> initialValues)
    {
        _length = initialValues.Length;
        // Version 0 always exists, even for an empty input span (represented by a null root).
        SegmentNode? root = _length == 0 ? null : Build(initialValues, 0, _length - 1);
        _versions.Add(root);
    }

    private static SegmentNode Build(ReadOnlySpan<int> values, int left, int right)
    {
        if (left == right)
        {
            return new SegmentNode(values[left], null, null);
        }

        // Overflow-safe midpoint calculation.
        int mid = left + (right - left) / 2;
        SegmentNode leftChild = Build(values, left, mid);
        SegmentNode rightChild = Build(values, mid + 1, right);
        return new SegmentNode(leftChild.Sum + rightChild.Sum, leftChild, rightChild);
    }

    /// <summary>
    /// Creates a new version derived from baseVersion with index set to newValue.
    /// Copies only the O(log N) nodes along the root-to-leaf update path.
    /// </summary>
    public int Update(int baseVersion, int index, int newValue)
    {
        ValidateVersion(baseVersion);
        if (_length == 0 || index < 0 || index >= _length)
        {
            throw new ArgumentOutOfRangeException(nameof(index), "Index is out of range for the tree.");
        }

        SegmentNode newRoot = UpdatePath(_versions[baseVersion]!, 0, _length - 1, index, newValue);
        _versions.Add(newRoot);
        return _versions.Count - 1;
    }

    private static SegmentNode UpdatePath(SegmentNode current, int left, int right, int index, int newValue)
    {
        if (left == right)
        {
            // Allocate a brand-new leaf instead of mutating current.
            return new SegmentNode(newValue, null, null);
        }

        int mid = left + (right - left) / 2;
        if (index <= mid)
        {
            // Recurse left and allocate a new left branch; reuse current.Right directly.
            SegmentNode newLeft = UpdatePath(current.Left!, left, mid, index, newValue);
            return new SegmentNode(newLeft.Sum + current.Right!.Sum, newLeft, current.Right);
        }
        else
        {
            // Recurse right and allocate a new right branch; reuse current.Left directly.
            SegmentNode newRight = UpdatePath(current.Right!, mid + 1, right, index, newValue);
            return new SegmentNode(current.Left!.Sum + newRight.Sum, current.Left, newRight);
        }
    }

    /// <summary>
    /// Returns the inclusive sum over [queryLeft .. queryRight] at the specified historical version.
    /// Uses long to avoid 32-bit signed integer overflow across large ranges.
    /// </summary>
    public long QuerySum(int version, int queryLeft, int queryRight)
    {
        ValidateVersion(version);
        if (_length == 0)
        {
            return 0L;
        }
        if (queryLeft < 0 || queryRight >= _length || queryLeft > queryRight)
        {
            throw new ArgumentOutOfRangeException(nameof(queryLeft), "Invalid inclusive query range.");
        }

        return QueryInternal(_versions[version], 0, _length - 1, queryLeft, queryRight);
    }

    private static long QueryInternal(SegmentNode? node, int left, int right, int queryLeft, int queryRight)
    {
        if (node is null || queryLeft > right || queryRight < left)
        {
            return 0L; // Disjoint segment contributes nothing to the sum.
        }
        if (queryLeft <= left && right <= queryRight)
        {
            return node.Sum; // Segment completely covered; no need to descend further.
        }

        int mid = left + (right - left) / 2;
        return QueryInternal(node.Left, left, mid, queryLeft, queryRight)
             + QueryInternal(node.Right, mid + 1, right, queryLeft, queryRight);
    }

    private void ValidateVersion(int version)
    {
        if (version < 0 || version >= _versions.Count)
        {
            throw new ArgumentOutOfRangeException(nameof(version), $"Version {version} does not exist.");
        }
    }
}
```

---

## 🔍 Concrete Dry-Run Trace: Path-Copying Update

Let us trace `pst.Update(baseVersion: 0, index: 6, newValue: 14)` on the array `[1, 2, 3, 4, 5, 6, 7, 8]` (initial total sum `36`, old value at index `6` is `7`, delta is `+7`).

| Step | Range `[left..right]` | Mid | Branch Taken | Reused Node | Newly Allocated Node |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `[0..7]` | `3` | Right (`6 > 3`) | Left `[0..3]` (Sum `10`) | Root v1 `[0..7]` (Sum `43`) |
| 2 | `[4..7]` | `5` | Right (`6 > 5`) | Left `[4..5]` (Sum `11`) | Right v1 `[4..7]` (Sum `33`) |
| 3 | `[6..7]` | `6` | Left (`6 <= 6`) | Right `[7..7]` (Sum `8`) | Node v1 `[6..7]` (Sum `22`) |
| 4 | `[6..6]` | — | Base Case (Leaf) | None | Leaf v1 `[6..6]` (Sum `14`) |

Total nodes allocated: **4 nodes** (`log2(8) + 1`). Every other node from version 0 stays untouched and reachable through `_versions[0]`.

---

## 🎤 Senior / Staff Interview Talk-Track

Knowing *when not* to build an advanced structure is often what separates a Senior/Staff candidate from someone just reciting algorithms.

- **When to stick with .NET standard collections:**
  - If you simply need an ordered map in single-threaded code, say: *"I would default to `SortedDictionary<TKey, TValue>` in production since .NET maintains a battle-tested red-black tree with zero custom maintenance cost."*
  - If you want an immutable key-value snapshot map with modest update frequency, mention `ImmutableDictionary<TKey, TValue>` first before proposing a custom persistent tree.
- **When to propose a Week 16 structure:**
  - **Skip List:** Bring this up when designing a concurrent ordered index (similar to Java's `ConcurrentSkipListMap` or Redis sorted sets). Rebalancing a red-black tree locks broad sections of the tree; skip-list inserts only splice local forward pointers.
  - **Treap:** Bring this up when the problem requires splitting a sorted sequence at a pivot or merging two sequences quickly—operations that take `O(log N)` in roughly 15 lines of clean code without red-black recoloring cases.
  - **Persistent Segment Tree:** Bring this up when asked for **k-th smallest in a subarray `[L..R]`**, **offline/online time-travel queries**, or **lock-free historical snapshots** where copying the full array per write would blow past memory limits.

---

## 🧪 Practice Ladder, Edge-Case Drills & Curveballs

### Practice Ladder
- **Must:** Explain Skip List express-lane levels, the Treap dual invariant (BST key + max-heap priority), and why immutable path copying shares unchanged subtrees.
- **Should:** Hand-trace `RotateRight` on a 3-node subtree and verify that in-order traversal stays identical before and after rotation.
- **Optional:** Extend `Treap<TKey>` with `FindKthSmallest(int k)` using the `Size` field already maintained on every `TreapNode`.

### Edge-Case Drills
1. **Duplicate Keys:** In `RandomizedSkipList`, inserting an existing key overwrites its value in place so `Count` does not inflate. In `Treap`, duplicates are ignored cleanly—if a prompt asks for a *multiset*, ask whether to add a `Frequency` counter on `TreapNode` rather than allowing duplicate keys to complicate `Split`.
2. **Empty Root / Empty Input Span:** Constructing `new PersistentSegmentTree(ReadOnlySpan<int>.Empty)` still creates valid version `0` with a `null` root. `QuerySum(0, 0, 0)` returns `0L` safely, while `Update(0, 0, 5)` throws a clear `ArgumentOutOfRangeException`.
3. **Querying Version 0 After Multiple Updates:** Always verify that updating `v0 -> v1 -> v2` never mutates `v0`. In our C# code, `SegmentNode` is a `sealed record` with init-only properties, so the compiler physically prevents accidental mutation of old roots.

### Staff-Level Curveball Follow-Ups
1. **Thread-Safe Immutable Reads:** *"Hundreds of reader threads query historical versions while one writer creates new versions. How do you make this lock-free?"*
   - Answer: Because `SegmentNode` subtrees are completely immutable, readers querying any published version never need a lock. You only need safe publication of the version root array (for example, storing roots in an `ImmutableArray<SegmentNode?>` swapped via `Interlocked.Exchange`, or guarding only the tiny `List.Add` append with a lightweight lock while reads grab the reference snapshot).
2. **Memory Reclamation & GC Pressure:** *"Creating `O(log N)` new `record` objects per update allocates steadily on the managed heap. How do you keep .NET Garbage Collection pauses under control at high write rates?"*
   - Answer: First, notice that short-lived roots or discarded versions are collected cheaply in Gen 0; trouble starts only when thousands of old versions stay pinned in `_versions`, promoting millions of nodes into Gen 2. Mitigate this with a **version retention window** (evicting roots older than `T` minutes), **periodic checkpointing** (rebuilding a compact tree when `U > N`), or storing nodes in a flat struct-array arena indexed by `int` IDs when targeting ultra-low-latency systems with minimal GC overhead.

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [🐍 Python Companion](Week_16_Extended_Python_Complete.md)
