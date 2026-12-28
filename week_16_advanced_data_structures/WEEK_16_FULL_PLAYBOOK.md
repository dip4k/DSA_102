# 📘 Week 16 Complete Playbook: Advanced Data Structures

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
> 
> 💡 **Instructor Note:** *Use this playbook as a warm, interview-ready synthesis of Week 16's core patterns, first-principles trade-offs, and production implementations.*

---

## 🎯 Executive Summary & How to Think About Week 16

Let's be honest: in 90% of day-to-day coding, a standard `Dictionary` or `SortedSet` gets the job done. So why do Senior and Staff interviews bring up Skip Lists, Treaps, Link-Cut Trees, Persistent Segment Trees, Cache-Oblivious Structures, and Robin Hood Hashing?

Think of it this way: standard textbook structures start to groan when you push them into real-world production corners. Balanced binary trees need heavy rotations that lock entire subtrees under concurrent writes. Pointer-heavy trees scatter nodes across RAM, causing CPU cache misses on every hop. Standard hash tables can suffer nasty tail-latency spikes when keys cluster together. And normal segment trees overwrite their own past, making "time-travel" queries impossible.

Week 16 is all about **breaking past those four walls**—contention, cache misses, dynamic topology, and immutable history. Let's walk through how to spot these triggers in an unseen interview, ground each structure in a simple physical analogy, and build a rock-solid Skip List from first principles.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Q1{"Need ordered data<br/>with concurrent writes?"} -->|"Yes"| A1["🚄 Skip List<br/>(Lock-free express lanes)"]
    Q1 -->|"No"| Q2{"Need historical versions<br/>or range K-th queries?"}
    Q2 -->|"Yes"| A2["📓 Persistent Segment Tree<br/>(Copy-on-write path)"]
    Q2 -->|"No"| Q3{"Need dynamic tree<br/>link/cut + path queries?"}
    Q3 -->|"Yes"| A3["🚂 Link-Cut Tree<br/>(Preferred paths)"]
    Q3 -->|"No"| Q4{"Need sequence split/merge<br/>or low-latency hash?"}
    Q4 -->|"Sequence Split/Merge"| A4["🎲 Treap<br/>(BST + Heap priorities)"]
    Q4 -->|"Low P99 Hash"| A5["🚗 Robin Hood / Cuckoo<br/>(Bounded probe variance)"]

    style Q1 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Q2 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Q3 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Q4 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style A1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style A2 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style A3 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style A4 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style A5 fill:#f3e5f5,stroke:#8e24aa,color:#4a148c
```

---

## 🧠 Pattern Decision Matrix

| Problem Indicator (Interview Trigger) | Recommended Structure | Time Complexity | Auxiliary Space | Output Space |
| :--- | :--- | :--- | :--- | :--- |
| Concurrent ordered set / range scan without tree rotations | Skip List | `O(log N)` expected | `O(N)` expected | `O(1)` per op |
| Dynamic sequence split/merge or order statistics | Treap (Explicit / Implicit) | `O(log N)` expected | `O(N)` | `O(1)` per op |
| Online dynamic tree connectivity (link/cut + path queries) | Link-Cut Tree | `O(log N)` amortized | `O(N)` | `O(1)` per op |
| Time-travel queries / K-th smallest in subarray `[L..R]` | Persistent Segment Tree | `O(log N)` per version | `O(N + Q log N)` | `O(1)` per query |
| Unknown CPU cache line / block size with range scans | Cache-Oblivious Layout | `O(log_B N)` block transfers | `O(N)` | `O(1)` per query |
| Low P99 tail latency open-addressing hash map | Robin Hood / Cuckoo Hashing | `O(1)` expected / worst lookup | `O(N)` | `O(1)` per op |

---

## 🌍 Core Week 16 Mental Models (Analogy -> Progression -> Trade-offs)

Before we dive into code, let's build intuition for every structure in this week's toolkit. Notice how each one follows the exact same arc: **Naive Baseline -> Bottleneck -> Pattern Pivot**.

### 1. Skip Lists (Highway Express Lanes vs. Local Streets)
* **Physical Analogy:** Imagine driving across a country on a single local road with a traffic light at every town—you have to pass every single town to get anywhere. Now imagine adding an interstate highway above it that only stops at major cities, and an express airway above that. You take the fastest lane until the next exit would overshoot your destination, then drop down one level.
* **How to Spot the Trigger:** You need an ordered collection supporting fast search, insertion, and range scans, **and** the interviewer mentions high concurrency (multiple threads writing at once) or wants to avoid complex AVL/Red-Black rotations.
* **Progression:**
  * *Naive Baseline:* Sorted singly linked list (`O(N)` search, `O(N)` insert).
  * *Bottleneck:* Linked lists lack random access, so you cannot jump to the middle like binary search on an array.
  * *Pattern Pivot:* Layer probabilistic "express lanes" on top of the base linked list using a coin flip (`p = 0.5`).
* **Complexity:** `O(log N)` expected time (`O(N)` worst-case), `O(N)` expected auxiliary space for forward pointer towers, `O(1)` output space.

### 2. Treaps (A Binary Search Tree Wearing a Heap Hat)
* **Physical Analogy:** Think of organizing books on a shelf alphabetically by title (BST property), while simultaneously giving each book a random "VIP ticket number" so that higher-priority books sit closer to the eye-level middle shelf (Heap property). Because the VIP numbers are random, no single side of the shelf ever piles up too deep.
* **How to Spot the Trigger:** The problem asks you to **split** an array or ordered set at index `k`, **merge** two sequences, or reverse a subarray in `O(log N)` time (Implicit Treap).
* **Progression:**
  * *Naive Baseline:* Rebuild or slice a dynamic array on every split/merge (`O(N)` per operation).
  * *Bottleneck:* Shifting contiguous array elements or rebalancing a rigid AVL tree during bulk split/merge is slow and error-prone.
  * *Pattern Pivot:* Pair every key (or implicit index) with a random priority and maintain both BST order and Heap order via simple `split` and `merge` operations.
* **Complexity:** `O(log N)` expected time per split/merge/search, `O(N)` auxiliary space, `O(1)` output space.

### 3. Link-Cut Trees (Modular Train Tracks with Preferred Express Routes)
* **Physical Analogy:** Picture a rail network where tracks between stations can be bolted together (`link`) or unbolted (`cut`) live while trains are running. At any moment, each station highlights one "preferred" outgoing track that had the most recent train traffic, turning the active route into a single fast express line.
* **How to Spot the Trigger:** Edges in a forest are both **added and removed online**, and you must answer path queries (e.g., max edge weight or sum on path `u -> v`) or connectivity checks (`connected(u, v)`) between updates. (Note: if edges are only added, use Union-Find; if edges are never deleted, Heavy-Light Decomposition is simpler.)
* **Progression:**
  * *Naive Baseline:* Run BFS/DFS from `u` to `v` on every query (`O(N)` per query).
  * *Bottleneck:* Re-scanning static subtrees repeatedly when only one or two edges change.
  * *Pattern Pivot:* Decompose the dynamic tree into vertex-disjoint "preferred paths" backed by Splay Trees, using `access(u)` to bring any node's root-to-node path into a single balanced splay tree.
* **Complexity:** `O(log N)` amortized time per `link`, `cut`, and path query; `O(N)` auxiliary space; `O(1)` output space.

### 4. Persistent Segment Trees (Versioned Copy-on-Write Notebooks)
* **Physical Analogy:** Suppose you have a 1,000-page reference binder and you want to save a new edition after changing just one number on page 42. Instead of photocopying all 1,000 pages, you photocopy only page 42 and update the table of contents to point to the new page 42 while still pointing to the original 999 pages.
* **How to Spot the Trigger:** The prompt asks for **"time-travel" queries** (querying state at timestamp `t`), **undo/rollback**, or finding the **K-th smallest element in a static subarray `[L..R]`** without offline Mo's algorithm.
* **Progression:**
  * *Naive Baseline:* Deep-copy the entire `O(N)` Segment Tree before every update (`O(N)` time and space per version, totaling `O(Q * N)`).
  * *Bottleneck:* A single point update only modifies `O(log N)` nodes along the root-to-leaf path, so copying the other `N - log N` unchanged nodes is pure waste.
  * *Pattern Pivot:* Use **path copying**—allocate only `O(log N)` new nodes per update and share all unchanged subtrees with the previous version's root.
* **Complexity:** `O(log N)` time per update or query, `O(N + Q log N)` auxiliary space across `Q` updates, `O(1)` output space per query.

### 5. Cache-Oblivious Structures (Packing a Moving Van Without Knowing the Truck Size)
* **Physical Analogy:** Imagine packing books into boxes so they load efficiently onto *any* moving truck—whether the truck holds 8 boxes per row or 64—without measuring the truck beforehand. By recursively packing small clusters into medium clusters into large clusters (a van Emde Boas memory layout), related items always stay physically close together regardless of the hardware's exact cache-line size.
* **How to Spot the Trigger:** The interviewer asks about **hardware-friendly trees**, minimizing **CPU cache misses or disk I/O**, or **B-Tree performance without hardcoding block size `B`**.
* **Progression:**
  * *Naive Baseline:* Standard pointer-based BST allocated randomly on the heap (`O(log N)` cache misses because every parent-to-child pointer jump lands in a cold 64-byte cache line).
  * *Bottleneck:* RAM latency dwarfs CPU arithmetic; pointer chasing stalls the CPU pipeline.
  * *Pattern Pivot:* Recursively split the tree at half its height (top subtree + bottom subtrees) and lay out nodes contiguously in an array (van Emde Boas layout), achieving optimal `O(log_B N)` block transfers for *any* unknown block size `B`.
* **Complexity:** `O(log N)` CPU time and `O(log_B N)` cache/block transfers, `O(N)` auxiliary space, `O(1)` output space.

### 6. Robin Hood & Cuckoo Hashing (Parking Spot Etiquette vs. Two-Home Eviction)
* **Physical Analogy:**
  * **Robin Hood Hashing:** Imagine drivers looking for street parking. If you've been circling the block for 5 minutes and see a car parked in a spot that only circled for 30 seconds, you politely "bump" that car forward one spot and take its place. Nobody ends up waiting 20 minutes while someone else gets lucky immediately.
  * **Cuckoo Hashing:** Every key has **two** candidate nests (via two hash functions `h1(x)` and `h2(x)`). If nest 1 is full, you kick out the current occupant, forcing it to fly to its alternate nest—giving guaranteed `O(1)` worst-case lookup!
* **How to Spot the Trigger:** The interviewer asks how to **eliminate P99 tail-latency spikes** in an open-addressing hash table, or asks for **strict `O(1)` worst-case lookups** under high load factors.
* **Progression:**
  * *Naive Baseline:* Standard linear probing (`O(1)` average, but `O(N)` worst-case probe chains when keys cluster).
  * *Bottleneck:* Unbounded probe sequence length (PSL) ruins tail latency on lookups and misses.
  * *Pattern Pivot:* In Robin Hood Hashing, steal the slot whenever your probe distance exceeds the incumbent's distance, bounding probe variance to `O(log log N)` expected; in Cuckoo Hashing, bound lookups to exactly 2 probes (`h1` and `h2`).
* **Complexity:** `O(1)` expected lookup/insert (`O(1)` worst-case lookup for Cuckoo), `O(N)` auxiliary space, `O(1)` output space.

---

## 🛠️ Senior Trade-offs & Production Guards

1. **Memory Locality:** CPU cache misses (64-byte cache lines) often dominate asymptotic bounds on small-to-medium inputs. Flatten dynamic tree pointers into contiguous array buffers whenever possible.
2. **Recursion Limits:** Guard deep recursion against stack overflow by using explicit iterative loops (for example, iterative Skip List traversal) or bounded-depth probabilistic balancing.
3. **Concurrency:** When multiple threads read and write concurrently, Skip Lists allow fine-grained node-level locking or lock-free CAS (`CompareExchange`) on forward pointers, whereas balanced BST rotations lock large subtrees.

---

## 💻 Deep Dive & Complete Reference Implementation: Skip List (LeetCode 1206)

Let's walk through the **Skip List** end-to-end as if we were solving it together in a 45-minute FAANG interview.

### 1. Clarifying Inputs, Bounds & Contracts
Before writing a single line of code, establish these contracts with your interviewer:
* **Value Range & Scale:** Assume `N <= 10^5` operations (`Add`, `Erase`, `Search`) with integer keys in `[0, 2 * 10^4]` (or arbitrary 32-bit `int` values).
* **Duplicates:** Are duplicate values allowed? In LeetCode 1206, **yes**—adding `20` twice stores two nodes with value `20`, and `Erase(20)` removes **only one** occurrence.
* **Missing Keys:** `Search(x)` returns `false` if `x` is absent; `Erase(x)` returns `false` without mutating the structure if `x` is absent.
* **`MaxLevel` Sizing:** Why `MaxLevel = 16`? With promotion probability `p = 0.5`, a Skip List of `N <= 10^5` elements has an expected optimal height around `log2(10^5) ≈ 16.6`. Setting `MaxLevel = 16` (levels `0..15`) keeps memory overhead tight while supporting up to `~65,536` elements cleanly without wasted sentinel pointers.

### 2. First-Principles Progression (Naive -> Bottleneck -> Pattern Pivot)
1. **Naive Baseline:** Start with a **sorted singly linked list**. Insertion and deletion are `O(1)` once you have the predecessor, *but* finding that predecessor requires scanning from the head in `O(N)` time.
2. **The Bottleneck:** Unlike a sorted array, a linked list has no random access—you cannot jump straight to index `N / 2` for binary search.
3. **The Pattern Pivot:** What if we add **express lanes** above the base list? If level 1 skips every 2nd node, level 2 skips every 4th node, and so on, we can binary-search a linked list in `O(log N)` steps! Maintaining *exact* power-of-2 spacing on every insert/delete would require costly `O(N)` re-indexing, so we replace rigid spacing with a **coin flip (`p = 0.5`)** when a new node is born. Statistically, half of level-0 nodes reach level 1, a quarter reach level 2, and so on—preserving the `O(log N)` express-lane pyramid automatically.

### 3. Visual Proof & Search/Descent Flow

Here is how `Search(target)` navigates the express lanes from top to bottom:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    S["🏁 Start at Sentinel Head<br/>level = _currentMaxLevel"] --> C{"Next node at level<br/>exists AND val &lt; target?"}
    C -->|"Yes"| R["👉 Move Right:<br/>curr = curr.Forward["level"]"]
    R --> C
    C -->|"No"| D{"level &gt; 0?"}
    D -->|"Yes"| L["⬇️ Drop Down:<br/>level = level - 1"]
    L --> C
    D -->|"No"| E["🎯 Check curr.Forward["0"]<br/>== target?"]

    style S fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style C fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style R fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style D fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style L fill:#f3e5f5,stroke:#8e24aa,color:#4a148c
    style E fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

**Why It Works & Terminates:**
Every rightward step moves strictly closer to `target` without overshooting it (`Forward[level].Value < target`). Whenever the next express-lane stop would equal or exceed `target`, we drop down one level. Because `level` decreases by 1 each time we cannot move right, the outer loop terminates in at most `_currentMaxLevel + 1` drops, and at level 0 we land immediately before the first node `>= target`.

**Walkthrough Trace: `Search(20)` on `[10, 20, 30]`** (suppose `10` reached level 1, `20` reached level 0, `30` reached level 1, so `_currentMaxLevel = 1`):

1. **Step 1:** Start at `_head` on `level = 1`. `_head.Forward[1]` is `10`, and `10 < 20`, so advance right to `10`.
2. **Step 2:** At `10` on `level = 1`, `10.Forward[1]` is `30`. Since `30 >= 20`, we would overshoot—drop down to `level = 0`.
3. **Step 3:** At `10` on `level = 0`, `10.Forward[0]` is `20`. Since `20 >= 20` (not strictly `< 20`), stop moving right.
4. **Step 4:** Loop finishes. Inspect `curr.Forward[0]` (`20`). It equals `20`, so return `true`.

| Step | Level | Current Node | Next Node at Level | Condition (`next < 20`) | Action |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `1` | `_head (-inf)` | `10` | `10 < 20` (True) | Advance `curr` to `10` |
| 2 | `1` | `10` | `30` | `30 < 20` (False) | Drop to `level = 0` |
| 3 | `0` | `10` | `20` | `20 < 20` (False) | Exit loop |
| 4 | `0` | `10` | `20` | Exact match `20 == 20` | Return `true` |

### 4. Explicit Complexity Deconstruction
* **Time Complexity:** `O(log N)` expected for `Search`, `Add`, and `Erase` (with `p = 0.5`, each level skips roughly half the remaining distance). Worst-case is `O(N)` if the random number generator produces a pathological all-level-0 or all-max-level tower, though the probability of this for `N = 10^5` is astronomically small.
* **Auxiliary Space:** `O(N)` expected total heap space for the `Forward` pointer arrays (average `1 / (1 - p) = 2` pointers per node when `p = 0.5`). Per-operation stack/scratch space is `O(MaxLevel)` = `O(1)` for the fixed-size `update` array.
* **Output Space:** `O(1)` (returns a single `bool` or `void`).

### 5. "What to Say Out Loud" (Interview Talk Track)
> *"A sorted linked list gives us `O(1)` pointer splicing for inserts and deletes, but finding the insertion point takes `O(N)` because we can't binary-search without random access. To get `O(log N)` search without the rotation complexity of an AVL or Red-Black tree, I'll use a Skip List. We'll keep a sentinel head with `MaxLevel = 16`—enough for `N <= 10^5`—and promote each new node upward with a `50%` coin flip. When searching or modifying, we descend from the highest active express lane, recording the rightmost predecessor at each level in an `update` array so we can splice or unlink the node cleanly across all its levels."*

### 6. Idiomatic Code

#### C# (.NET 8/9) — Production-Grade Implementation

```csharp
using System;

namespace Week16.AdvancedDataStructures;

/// <summary>
/// Probabilistic Skip List supporting O(log N) expected Search, Add, and Erase.
/// Used in production systems like Redis Sorted Sets and RocksDB MemTables.
/// </summary>
public sealed class SkipList
{
    private const int MaxLevel = 16;
    private const double PromotionProbability = 0.5;

    private sealed class Node
    {
        public int Value { get; }
        public Node?[] Forward { get; }

        public Node(int value, int level)
        {
            Value = value;
            // Level is 0-indexed, so a node at `level` has `level + 1` forward pointers.
            Forward = new Node?[level + 1];
        }
    }

    private readonly Node _head = new(int.MinValue, MaxLevel - 1);
    private readonly Random _rng = new();
    private int _currentMaxLevel = 0;

    /// <summary>
    /// Searches for target in expected O(log N) time by dropping down express lanes.
    /// </summary>
    public bool Search(int target)
    {
        Node current = _head;

        // Start from the highest active express lane and drop down when the next node overshoots.
        for (int level = _currentMaxLevel; level >= 0; level--)
        {
            while (current.Forward[level] is not null && current.Forward[level]!.Value < target)
            {
                current = current.Forward[level]!;
            }
        }

        // Step forward one position at base level 0 to check for an exact match.
        Node? candidate = current.Forward[0];
        return candidate is not null && candidate.Value == target;
    }

    /// <summary>
    /// Inserts num into the Skip List in expected O(log N) time (allows duplicates).
    /// </summary>
    public void Add(int num)
    {
        Node[] update = new Node[MaxLevel];
        Node current = _head;

        // Record the rightmost predecessor at every level before we descend.
        for (int level = _currentMaxLevel; level >= 0; level--)
        {
            while (current.Forward[level] is not null && current.Forward[level]!.Value < num)
            {
                current = current.Forward[level]!;
            }
            update[level] = current;
        }

        int newLevel = RollRandomLevel();
        if (newLevel > _currentMaxLevel)
        {
            // Any newly unlocked levels point directly from the sentinel head.
            for (int level = _currentMaxLevel + 1; level <= newLevel; level++)
            {
                update[level] = _head;
            }
            _currentMaxLevel = newLevel;
        }

        Node newNode = new(num, newLevel);
        for (int level = 0; level <= newLevel; level++)
        {
            newNode.Forward[level] = update[level].Forward[level];
            update[level].Forward[level] = newNode;
        }
    }

    /// <summary>
    /// Removes a single occurrence of num if present; returns true if removed.
    /// </summary>
    public bool Erase(int num)
    {
        Node[] update = new Node[MaxLevel];
        Node current = _head;

        for (int level = _currentMaxLevel; level >= 0; level--)
        {
            while (current.Forward[level] is not null && current.Forward[level]!.Value < num)
            {
                current = current.Forward[level]!;
            }
            update[level] = current;
        }

        Node? target = current.Forward[0];
        if (target is null || target.Value != num)
        {
            return false;
        }

        // Unlink target from every level it participates in.
        for (int level = 0; level <= _currentMaxLevel; level++)
        {
            if (update[level].Forward[level] != target)
            {
                break;
            }
            update[level].Forward[level] = target.Forward[level];
        }

        // Shrink active express lanes if the top levels became empty.
        while (_currentMaxLevel > 0 && _head.Forward[_currentMaxLevel] is null)
        {
            _currentMaxLevel--;
        }

        return true;
    }

    private int RollRandomLevel()
    {
        int level = 0;
        while (level < MaxLevel - 1 && _rng.NextDouble() < PromotionProbability)
        {
            level++;
        }
        return level;
    }
}

public static class SkipListDemo
{
    public static void Run()
    {
        var list = new SkipList();
        list.Add(10);
        list.Add(20);
        list.Add(30);
        Console.WriteLine(list.Search(20)); // True
        Console.WriteLine(list.Erase(20));  // True
        Console.WriteLine(list.Search(20)); // False
    }
}
```

#### Python (3.11+) — Idiomatic Implementation

```python
import random
from typing import Optional


class _SkipNode:
    """Internal node storing a value and a tower of forward pointers."""

    __slots__ = ("val", "forward")

    def __init__(self, val: int, level: int) -> None:
        self.val: int = val
        # Level is 0-indexed, so we allocate `level + 1` express-lane pointers.
        self.forward: list[Optional[_SkipNode]] = [None] * (level + 1)


class SkipList:
    """Probabilistic Skip List with expected O(log N) search, insert, and delete."""

    MAX_LEVEL = 16
    PROMOTION_PROB = 0.5

    def __init__(self) -> None:
        self._head = _SkipNode(float("-inf"), self.MAX_LEVEL - 1)  # type: ignore[arg-type]
        self._current_max_level = 0

    def _roll_random_level(self) -> int:
        level = 0
        while level < self.MAX_LEVEL - 1 and random.random() < self.PROMOTION_PROB:
            level += 1
        return level

    def search(self, target: int) -> bool:
        """Return True if target exists in the Skip List."""
        curr = self._head
        # Descend from the highest active express lane down to level 0.
        for level in range(self._current_max_level, -1, -1):
            while curr.forward[level] is not None and curr.forward[level].val < target:
                curr = curr.forward[level]  # type: ignore[assignment]

        candidate = curr.forward[0]
        return candidate is not None and candidate.val == target

    def add(self, num: int) -> None:
        """Insert num into the Skip List (duplicates are permitted)."""
        update: list[_SkipNode] = [self._head] * self.MAX_LEVEL
        curr = self._head

        # Record the rightmost predecessor at each level before dropping down.
        for level in range(self._current_max_level, -1, -1):
            while curr.forward[level] is not None and curr.forward[level].val < num:
                curr = curr.forward[level]  # type: ignore[assignment]
            update[level] = curr

        new_level = self._roll_random_level()
        if new_level > self._current_max_level:
            # Newly activated top lanes start from the sentinel head.
            for level in range(self._current_max_level + 1, new_level + 1):
                update[level] = self._head
            self._current_max_level = new_level

        new_node = _SkipNode(num, new_level)
        for level in range(new_level + 1):
            new_node.forward[level] = update[level].forward[level]
            update[level].forward[level] = new_node

    def erase(self, num: int) -> bool:
        """Remove one occurrence of num; return False if num is not found."""
        update: list[_SkipNode] = [self._head] * self.MAX_LEVEL
        curr = self._head

        for level in range(self._current_max_level, -1, -1):
            while curr.forward[level] is not None and curr.forward[level].val < num:
                curr = curr.forward[level]  # type: ignore[assignment]
            update[level] = curr

        target = curr.forward[0]
        if target is None or target.val != num:
            return False

        # Splice target out of every level it occupies.
        for level in range(self._current_max_level + 1):
            if update[level].forward[level] is not target:
                break
            update[level].forward[level] = target.forward[level]

        # Reclaim empty top express lanes to keep future searches tight.
        while self._current_max_level > 0 and self._head.forward[self._current_max_level] is None:
            self._current_max_level -= 1

        return True


if __name__ == "__main__":
    sl = SkipList()
    sl.add(10)
    sl.add(20)
    sl.add(30)
    assert sl.search(20) is True
    assert sl.erase(20) is True
    assert sl.search(20) is False
```

### 7. Concrete Edge-Case Dry Runs

Before wrapping up in an interview, always walk through these four edge cases out loud:

| Edge Case | Operation | Expected Trace & Guard |
| :--- | :--- | :--- |
| **1. Empty Skip List** | `Search(10)` or `Erase(10)` | `_currentMaxLevel` is `0`, `_head.Forward[0]` is `null`. Loop finishes at `_head`, `candidate` is `null`, safely returns `false` without null-dereference. |
| **2. Missing Value** | `Search(25)` on `[10, 20, 30]` | Stops at `20` on level `0`. `candidate` is `30`. Since `30 != 25`, returns `false`. |
| **3. Duplicate vs. Non-Existent Erase** | `Add(20)`, `Add(20)`, `Erase(20)`, `Erase(99)` | First `Erase(20)` unlinks only the first `20` node (`target`) and returns `true`; `Search(20)` still returns `true` for the second copy. `Erase(99)` finds `null` at the tail and returns `false`. |
| **4. Promotion Above Current Max** | `Add(40)` rolls `newLevel = 3` when `_currentMaxLevel = 1` | Levels `2` and `3` in `update[]` are initialized to `_head`, `_currentMaxLevel` rises to `3`, and `40` is linked from `_head` at levels `2` and `3`. |

Let's trace **Edge Case 4** (`Add(40)` rolling `newLevel = 3` on `[10, 20, 30]` where `_currentMaxLevel = 1`, `10` and `30` are at level `1`):
1. **Step 1:** Descend from `level = 1` down to `0`. At `level = 1`, advance `_head -> 10 -> 30`, record `update[1] = 30`. At `level = 0`, `30.Forward[0]` is `null`, record `update[0] = 30`.
2. **Step 2:** `RollRandomLevel()` returns `3`. Since `3 > _currentMaxLevel (1)`, fill `update[2] = _head` and `update[3] = _head`, then set `_currentMaxLevel = 3`.
3. **Step 3:** Create `newNode(40, 3)` and splice it at levels `0..3`: `30.Forward[0] = 40`, `30.Forward[1] = 40`, `_head.Forward[2] = 40`, `_head.Forward[3] = 40`.

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
