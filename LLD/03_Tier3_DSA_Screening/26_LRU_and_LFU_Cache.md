# 26. LRU & LFU Cache Mastery (LeetCode 146 & 460)

## 📌 Architectural Context & Problem Framing

In modern software engineering, in-memory caches are the primary line of defense against database saturation and latency spikes. In technical interviews at top-tier firms (Citadel, Amazon, Google, Microsoft, Apple, Uber), cache design questions test both your algorithmic precision and your Low-Level Design (LLD) discipline:

1. **System & Concurrency Architecture (Machine Coding / Production LLD)**:
   - Tests clean abstractions (`ICache<TKey, TValue>`), thread safety (`ReaderWriterLockSlim`, `threading.RLock`), resource cleanup (`IDisposable`), and Open/Closed extensibility (e.g., adding TTL expiration or size-based eviction).
   - *Reference*: Implemented comprehensively in **[01_Tier1_Highest_Priority/07_Custom_Cache.md](../01_Tier1_Highest_Priority/07_Custom_Cache.md)**.
2. **Pure Data Structure Algorithmic Screening (DSA + OOP Hybrids)**:
   - Tests raw pointer manipulation and achieving strict **O(1)** average time complexity for both `Get` and `Put`.
   - **LeetCode 146 (LRU Cache)**: Medium — combines a Hash Map with a Doubly Linked List.
   - **LeetCode 460 (LFU Cache)**: Hard — combines two Hash Maps with frequency-bucketed Doubly Linked Lists, LRU tie-breaking, and dynamic minimum-frequency tracking.

This guide follows the **6-Phase Architectural Arc**: we lock down Scope & NFRs, define thin domain contracts, model the classes in Mermaid, build **thread-safe, production-grade C# (.NET 8) and Python (3.11+)** implementations, explore an Open/Closed extensibility drill, and verify everything with single-threaded and multi-threaded unit tests.

---

## 🎯 Phase 1: Scope, NFRs & Standardized Boundary Contract

### Functional Requirements
1. **Initialize (`Capacity`)**: Create a bounded in-memory cache with a strictly positive capacity (`capacity > 0`).
2. **Read (`Get` / `TryGet`)**: Return the cached value in **O(1)** time if the key exists, updating its recency (LRU) or access frequency (LFU); otherwise indicate a cache miss (`-1` or `false`).
3. **Write (`Put`)**: Insert a new key-value pair or update an existing key's value in **O(1)** time, updating its recency or frequency.
4. **Eviction**: When inserting into a full cache, evict the single least recently used item (LRU) or least frequently used item with LRU tie-breaking (LFU).

### Non-Functional Requirements (NFRs)
- **Strict O(1) Latency**: Every `Get` and `Put` operation must complete in constant average time—no sorting, no heap sift-downs (`O(log N)`), and no linear scans (`O(N)`).
- **Thread Safety**: Concurrent readers and writers must never corrupt internal hash maps or doubly linked list pointers.
- **Deterministic Resource Cleanup**: C# implementations holding `ReaderWriterLockSlim` must implement `IDisposable` to release OS/runtime lock handles cleanly.
- **Standardized `capacity <= 0` Contract**: All C# and Python cache constructors fail fast on invalid configuration:
  - **C#**: Throws `ArgumentOutOfRangeException` if `capacity <= 0`.
  - **Python**: Raises `ValueError` if `capacity <= 0`.
  - *(Note: If adapting specifically for LeetCode 460's `capacity = 0` edge test, explicitly relax the constructor guard and short-circuit `Get`/`Put` as no-ops.)*

---

## 📜 Phase 2: Core Domain Contracts & Class Modeling

Instead of coupling callers directly to concrete `LruCache` or `LfuCache` classes, we define a thin, segregated interface (`ICache<TKey, TValue>` in C#, `Cache[K, V]` ABC in Python) following the **Interface Segregation** and **Dependency Inversion** principles.

```mermaid
%%{init: {"themeCSS": "foreignObject { overflow: visible !important; }"}}%%
classDiagram
    class ICache~TKey, TValue~ {
        <<interface>>
        +int Capacity
        +int Count
        +TryGet(TKey key, out TValue value) bool
        +Put(TKey key, TValue value) void
    }

    class LruCache~TKey, TValue~ {
        -int _capacity
        -Dictionary~TKey, LruNode~ _cache
        -LruNode _head
        -LruNode _tail
        -ReaderWriterLockSlim _lock
        +Get(TKey key) TValue
        +TryGet(TKey key, out TValue value) bool
        +Put(TKey key, TValue value) void
        +Dispose() void
    }

    class LfuCache~TKey, TValue~ {
        -int _capacity
        -int _minFrequency
        -Dictionary~TKey, LfuNode~ _nodeMap
        -Dictionary~int, LfuDoublyLinkedList~ _freqMap
        -ReaderWriterLockSlim _lock
        +Get(TKey key) TValue
        +TryGet(TKey key, out TValue value) bool
        +Put(TKey key, TValue value) void
        +Dispose() void
    }

    class LruNode~TKey, TValue~ {
        +TKey Key
        +TValue Value
        +LruNode Prev
        +LruNode Next
    }

    class LfuNode~TKey, TValue~ {
        +TKey Key
        +TValue Value
        +int Frequency
        +LfuNode Prev
        +LfuNode Next
    }

    class LfuDoublyLinkedList~TKey, TValue~ {
        -LfuNode _head
        -LfuNode _tail
        +int Count
        +AddFirst(LfuNode node) void
        +Remove(LfuNode node) void
        +RemoveLast() LfuNode
    }

    ICache~TKey, TValue~ <|.. LruCache~TKey, TValue~
    ICache~TKey, TValue~ <|.. LfuCache~TKey, TValue~
    LruCache~TKey, TValue~ *-- LruNode~TKey, TValue~ : manages
    LfuCache~TKey, TValue~ *-- LfuNode~TKey, TValue~ : indexes
    LfuCache~TKey, TValue~ *-- LfuDoublyLinkedList~TKey, TValue~ : buckets
    LfuDoublyLinkedList~TKey, TValue~ o-- LfuNode~TKey, TValue~ : orders
```

---

## ⚖️ Eviction Policies At A Glance

| Metric / Policy | **FIFO (First In First Out)** | **LRU (Least Recently Used)** | **LFU (Least Frequently Used)** | **ARC (Adaptive Replacement Cache)** |
| :--- | :--- | :--- | :--- | :--- |
| **Eviction Metric** | Arrival time | Time of last access | Total access count | Dynamic balance of recency & frequency |
| **Time Complexity** | O(1) | O(1) | O(1) | O(1) |
| **Data Structures** | Queue / LinkedList | HashMap + Doubly LinkedList | 2 HashMaps + Frequency DLLs | 4 DLLs + 2 Ghost Caches + Adaptation parameter `p` |
| **Vulnerability** | Ignores access frequency | **Scan Resistance**: sequential scans evict entire hot working set | **Frequency Starvation**: historic items stay forever; new hot items evicted immediately | Higher memory overhead for tracking ghost entries |
| **Primary Use Cases** | Simple buffers | General caching, CPU cache line eviction, OS paging | Static asset caches, DNS lookups, heavy skewed read distributions | Enterprise storage controllers (IBM, ZFS, NetApp) |

---

## 🧱 PART 1: LeetCode 146 — LRU Cache (Least Recently Used)

### 1.1 Problem Specification
Design a thread-safe data structure that follows the constraints of a **Least Recently Used (LRU) cache**:
- `LRUCache(int capacity)`: Initialize the LRU cache with positive size `capacity` (`capacity > 0`).
- `int Get(int key)`: Return the value of the `key` if the key exists, otherwise return `-1`. Marks the key as **most recently used**.
- `void Put(int key, int value)`: Update the value of the `key` if the `key` exists. Otherwise, add the `key-value` pair to the cache. If the number of keys exceeds `capacity`, evict the **least recently used key**.
- Both `Get` and `Put` must run in **O(1)** average time complexity.

### 1.2 Data Structure Architecture

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    subgraph HashMap["_cache: Dictionary(int, LruNode)"]
        K1["Key: 1"] --> N1
        K2["Key: 2"] --> N2
        K3["Key: 3"] --> N3
    end

    subgraph DLL ["Doubly Linked List (Head = MRU, Tail = LRU)"]
        Head["Dummy _head"] <--> N1["Node (1, ValA)"]
        N1 <--> N2["Node (2, ValB)"]
        N2 <--> N3["Node (3, ValC)"]
        N3 <--> Tail["Dummy _tail"]
    end
```

- **Why a Hash Map alone fails**: Lookup is O(1), but ordering by recency requires O(N) scanning or shifting.
- **Why an Array / `List<T>` fails**: Moving an accessed item to the front requires O(N) element shifts.
- **Why a Doubly Linked List alone fails**: Insertion and deletion of a known node is O(1), but finding a key requires an O(N) linear traversal.
- **The Combined Solution**:
  1. A `Dictionary<TKey, LruNode>` provides instant O(1) lookup to any node pointer.
  2. A **Doubly Linked List** with dummy `_head` and `_tail` sentinel nodes enables O(1) node extraction and insertion without edge-case null checks.

### 1.3 Complete Thread-Safe C# 12 Implementation (Contract + LRU)

> [!IMPORTANT]
> Notice why both `Get` and `Put` acquire an exclusive **write lock** (`EnterWriteLock`) on `ReaderWriterLockSlim`: in an LRU or LFU cache, even a read (`Get`) mutates the doubly linked list order or frequency buckets. Using `EnterReadLock` for `Get` would cause race conditions and corrupted pointers under concurrent reads!

```csharp
using System.Diagnostics.CodeAnalysis;

namespace DSA.LLD.Cache;

/// <summary>
/// Thin domain contract for bounded in-memory caches (SOLID: Interface Segregation).
/// </summary>
public interface ICache<TKey, TValue> where TKey : notnull
{
    int Capacity { get; }
    int Count { get; }
    bool TryGet(TKey key, [MaybeNullWhen(false)] out TValue value);
    void Put(TKey key, TValue value);
}

/// <summary>
/// Doubly Linked List Node for LRU Cache.
/// </summary>
public sealed class LruNode<TKey, TValue> where TKey : notnull
{
    public TKey Key { get; }
    public TValue Value { get; set; }
    public LruNode<TKey, TValue>? Prev { get; set; }
    public LruNode<TKey, TValue>? Next { get; set; }

    public LruNode(TKey key, TValue value)
    {
        Key = key;
        Value = value;
    }
}

/// <summary>
/// Thread-safe LeetCode 146 LRU Cache implementation with strict O(1) Get and Put.
/// Implements ICache&lt;int, int&gt; and IDisposable for deterministic lock cleanup.
/// </summary>
public sealed class LruCache : ICache<int, int>, IDisposable
{
    private readonly int _capacity;
    private readonly Dictionary<int, LruNode<int, int>> _cache;
    private readonly ReaderWriterLockSlim _lock = new(LockRecursionPolicy.NoRecursion);
    private bool _disposed;

    // Sentinels (dummy boundary nodes) eliminate null checks during pointer rewiring
    private readonly LruNode<int, int> _head;
    private readonly LruNode<int, int> _tail;

    public int Capacity => _capacity;

    public int Count
    {
        get
        {
            _lock.EnterReadLock();
            try
            {
                return _cache.Count;
            }
            finally
            {
                _lock.ExitReadLock();
            }
        }
    }

    public LruCache(int capacity)
    {
        if (capacity <= 0)
        {
            throw new ArgumentOutOfRangeException(nameof(capacity), "Capacity must be greater than zero.");
        }

        _capacity = capacity;
        _cache = new Dictionary<int, LruNode<int, int>>(capacity);

        // Initialize empty sentinel ring: _head <-> _tail
        _head = new LruNode<int, int>(-1, -1);
        _tail = new LruNode<int, int>(-1, -1);
        _head.Next = _tail;
        _tail.Prev = _head;
    }

    /// <summary>
    /// LeetCode-compatible Get returning -1 on cache miss.
    /// </summary>
    public int Get(int key) => TryGet(key, out int value) ? value : -1;

    /// <summary>
    /// Thread-safe O(1) read. Acquires a write lock because accessing a key promotes it to MRU.
    /// </summary>
    public bool TryGet(int key, out int value)
    {
        _lock.EnterWriteLock();
        try
        {
            if (!_cache.TryGetValue(key, out var node))
            {
                value = default;
                return false;
            }

            // Key accessed: move to the MRU position (right after dummy head)
            MoveToHead(node);
            value = node.Value;
            return true;
        }
        finally
        {
            _lock.ExitWriteLock();
        }
    }

    /// <summary>
    /// Thread-safe O(1) insert or update with automatic LRU eviction when full.
    /// </summary>
    public void Put(int key, int value)
    {
        _lock.EnterWriteLock();
        try
        {
            if (_cache.TryGetValue(key, out var existingNode))
            {
                // Key exists: update payload and elevate to MRU without triggering eviction
                existingNode.Value = value;
                MoveToHead(existingNode);
                return;
            }

            if (_cache.Count >= _capacity)
            {
                // Evict Least Recently Used (node immediately preceding dummy tail)
                var lruNode = _tail.Prev!;
                RemoveNode(lruNode);
                _cache.Remove(lruNode.Key);
            }

            var newNode = new LruNode<int, int>(key, value);
            _cache[key] = newNode;
            AddToHead(newNode);
        }
        finally
        {
            _lock.ExitWriteLock();
        }
    }

    // --- O(1) Pointer Manipulation Helpers (Caller must hold write lock) ---

    private void AddToHead(LruNode<int, int> node)
    {
        var nextNode = _head.Next!;
        _head.Next = node;
        node.Prev = _head;
        node.Next = nextNode;
        nextNode.Prev = node;
    }

    private void RemoveNode(LruNode<int, int> node)
    {
        var prevNode = node.Prev!;
        var nextNode = node.Next!;
        prevNode.Next = nextNode;
        nextNode.Prev = prevNode;
    }

    private void MoveToHead(LruNode<int, int> node)
    {
        RemoveNode(node);
        AddToHead(node);
    }

    public void Dispose()
    {
        if (_disposed) return;
        _lock.Dispose();
        _disposed = true;
    }
}
```

---

## 🚀 PART 2: LeetCode 460 — LFU Cache (Least Frequently Used)

### 2.1 Problem Specification
Design and implement a thread-safe data structure for a **Least Frequently Used (LFU) cache**:
- `LFUCache(int capacity)`: Initializes the object with positive `capacity` (`capacity > 0`).
- `int Get(int key)`: Gets the value of the `key` if it exists in the cache. Otherwise, returns `-1`. Increments the access frequency of `key`.
- `void Put(int key, int value)`: Update the value of the `key` if present, or insert the `key` if not already present. When the cache reaches its `capacity`, invalidate and remove the **least frequently used** key before inserting a new item. When there is a **tie** (two or more keys share the same minimum frequency), invalidate the **least recently used** key among them.
- Both `Get` and `Put` functions must run in **O(1)** average time complexity.

### 2.2 Why Priority Queue (Min-Heap) Fails
A naive attempt uses a Min-Heap storing `(frequency, lastAccessedTimestamp, key)`.
- Evicting the minimum frequency is O(1) to peek, but `O(log N)` to delete.
- Every `Get(key)` or `Put(existingKey)` updates the frequency, requiring a heap reshuffle (`DecreaseKey` / sift-down), which takes `O(log N)` or `O(N)` in standard library heaps.
- Therefore, **a heap does NOT satisfy the LeetCode 460 requirement of strict O(1) time**.

### 2.3 The O(1) Two-HashMap Architecture
To achieve true O(1) operations, we combine:
1. `_nodeMap: Dictionary<int, LfuNode>`: Maps `key -> LfuNode` for direct O(1) lookup.
2. `_freqMap: Dictionary<int, LfuDoublyLinkedList>`: Maps `frequency ->` a dedicated Doubly Linked List holding all nodes that share that exact frequency.
   - Within each frequency list, nodes are kept in **LRU order**:
     - Head = Most recently used with that frequency.
     - Tail = Least recently used with that frequency (tie-breaker target).
3. `_minFrequency: int`: Tracks the lowest frequency currently present in the cache.
   - When a new key is inserted, its frequency is always 1 -> `_minFrequency` resets to 1.
   - When an existing key's frequency is promoted from `F` to `F + 1`, if `F == _minFrequency` and the frequency list for `F` becomes empty, `_minFrequency` simply increments by 1 (`_minFrequency++`).

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    subgraph Lookups["_nodeMap: Key -&gt; Node"]
        K1["Key 10"] --> N1["Node(K:10, V:A,<br/>Freq:1)"]
        K2["Key 20"] --> N2["Node(K:20, V:B,<br/>Freq:2)"]
        K3["Key 30"] --> N3["Node(K:30, V:C,<br/>Freq:2)"]
    end

    subgraph FreqBuckets["_freqMap: Frequency -&gt; DoublyLinkedList (LRU ordered)"]
        F1["Freq 1"] --> L1["DLL (Head ↔ Node<br/>10 ↔<br/>Tail)"]
        F2["Freq 2"] --> L2["DLL (Head ↔ Node<br/>30 (MRU)<br/>↔ Node 20 (LRU) ↔<br/>Tail)"]
    end

    MF["_minFrequency = 1"] -.-> F1
```

### 2.4 Complete Thread-Safe C# 12 Implementation (LeetCode 460)

```csharp
namespace DSA.LLD.Cache;

/// <summary>
/// Node holding key, value, access frequency, and doubly linked list pointers.
/// </summary>
public sealed class LfuNode
{
    public int Key { get; }
    public int Value { get; set; }
    public int Frequency { get; set; }
    public LfuNode? Prev { get; set; }
    public LfuNode? Next { get; set; }

    public LfuNode(int key, int value)
    {
        Key = key;
        Value = value;
        Frequency = 1;
    }
}

/// <summary>
/// A dedicated Doubly Linked List for a specific frequency bucket.
/// Maintains internal LRU order (Head = MRU, Tail = LRU).
/// </summary>
public sealed class LfuDoublyLinkedList
{
    private readonly LfuNode _head;
    private readonly LfuNode _tail;
    public int Count { get; private set; }

    public LfuDoublyLinkedList()
    {
        _head = new LfuNode(-1, -1);
        _tail = new LfuNode(-1, -1);
        _head.Next = _tail;
        _tail.Prev = _head;
        Count = 0;
    }

    /// <summary>
    /// Inserts the node right after Head (Most Recently Used position for this frequency).
    /// </summary>
    public void AddFirst(LfuNode node)
    {
        var nextNode = _head.Next!;
        _head.Next = node;
        node.Prev = _head;
        node.Next = nextNode;
        nextNode.Prev = node;
        Count++;
    }

    /// <summary>
    /// Removes an arbitrary node in O(1) and clears its stale pointers.
    /// </summary>
    public void Remove(LfuNode node)
    {
        var prevNode = node.Prev!;
        var nextNode = node.Next!;
        prevNode.Next = nextNode;
        nextNode.Prev = prevNode;
        node.Prev = null;
        node.Next = null;
        Count--;
    }

    /// <summary>
    /// Removes and returns the Least Recently Used node (immediately preceding Tail).
    /// Used for tie-breaker eviction.
    /// </summary>
    public LfuNode? RemoveLast()
    {
        if (Count == 0)
        {
            return null;
        }

        var lruNode = _tail.Prev!;
        Remove(lruNode);
        return lruNode;
    }
}

/// <summary>
/// Thread-safe LeetCode 460 LFU Cache with strict O(1) Get and Put.
/// Implements ICache&lt;int, int&gt; and IDisposable for deterministic lock cleanup.
/// </summary>
public sealed class LfuCache : ICache<int, int>, IDisposable
{
    private readonly int _capacity;
    private int _minFrequency;
    private readonly ReaderWriterLockSlim _lock = new(LockRecursionPolicy.NoRecursion);
    private bool _disposed;

    // Key -> Node lookup
    private readonly Dictionary<int, LfuNode> _nodeMap;

    // Frequency -> DoublyLinkedList of nodes sharing that frequency
    private readonly Dictionary<int, LfuDoublyLinkedList> _freqMap;

    public int Capacity => _capacity;

    public int Count
    {
        get
        {
            _lock.EnterReadLock();
            try
            {
                return _nodeMap.Count;
            }
            finally
            {
                _lock.ExitReadLock();
            }
        }
    }

    public LfuCache(int capacity)
    {
        if (capacity <= 0)
        {
            throw new ArgumentOutOfRangeException(nameof(capacity), "Capacity must be greater than zero.");
        }

        _capacity = capacity;
        _minFrequency = 0;
        _nodeMap = new Dictionary<int, LfuNode>(capacity);
        _freqMap = new Dictionary<int, LfuDoublyLinkedList>();
    }

    /// <summary>
    /// LeetCode-compatible Get returning -1 on cache miss.
    /// </summary>
    public int Get(int key) => TryGet(key, out int value) ? value : -1;

    /// <summary>
    /// Thread-safe O(1) read. Acquires a write lock because accessing a key promotes its frequency bucket.
    /// </summary>
    public bool TryGet(int key, out int value)
    {
        _lock.EnterWriteLock();
        try
        {
            if (!_nodeMap.TryGetValue(key, out var node))
            {
                value = default;
                return false;
            }

            // Accessing the node increases its frequency and moves it to the next frequency bucket
            UpdateNodeFrequency(node);
            value = node.Value;
            return true;
        }
        finally
        {
            _lock.ExitWriteLock();
        }
    }

    /// <summary>
    /// Thread-safe O(1) insert or update with automatic LFU (+ LRU tie-break) eviction when full.
    /// </summary>
    public void Put(int key, int value)
    {
        _lock.EnterWriteLock();
        try
        {
            if (_nodeMap.TryGetValue(key, out var existingNode))
            {
                existingNode.Value = value;
                UpdateNodeFrequency(existingNode);
                return;
            }

            // Eviction required if cache is full
            if (_nodeMap.Count >= _capacity)
            {
                var minFreqList = _freqMap[_minFrequency];
                var evictedNode = minFreqList.RemoveLast();

                if (evictedNode != null)
                {
                    _nodeMap.Remove(evictedNode.Key);
                }
            }

            // Insert new node with initial frequency = 1
            var newNode = new LfuNode(key, value);
            _nodeMap[key] = newNode;

            if (!_freqMap.TryGetValue(1, out var freqOneList))
            {
                freqOneList = new LfuDoublyLinkedList();
                _freqMap[1] = freqOneList;
            }

            freqOneList.AddFirst(newNode);

            // A brand-new item always has frequency = 1, so the global minimum resets to 1
            _minFrequency = 1;
        }
        finally
        {
            _lock.ExitWriteLock();
        }
    }

    /// <summary>
    /// Atomically removes node from its current frequency list, increments its frequency,
    /// and adds it to the target (frequency + 1) list. Updates _minFrequency if required.
    /// Caller must hold write lock.
    /// </summary>
    private void UpdateNodeFrequency(LfuNode node)
    {
        int currentFreq = node.Frequency;
        var currentList = _freqMap[currentFreq];
        currentList.Remove(node);

        // If the current list was the minimum frequency bucket and is now empty,
        // the new minimum frequency must be currentFreq + 1.
        if (currentFreq == _minFrequency && currentList.Count == 0)
        {
            _minFrequency++;
        }

        node.Frequency++;
        int newFreq = node.Frequency;

        if (!_freqMap.TryGetValue(newFreq, out var newList))
        {
            newList = new LfuDoublyLinkedList();
            _freqMap[newFreq] = newList;
        }

        newList.AddFirst(node);
    }

    public void Dispose()
    {
        if (_disposed) return;
        _lock.Dispose();
        _disposed = true;
    }
}
```

---

## 🐍 Production-Ready Python (3.11+) Secondary Implementation

Both Python implementations use `threading.RLock` (reentrant lock) so concurrent threads safely synchronize `get` and `put` operations without deadlocking if helper methods re-enter the lock.

```python
from __future__ import annotations
from abc import ABC, abstractmethod
import threading
from typing import Dict, Generic, Optional, TypeVar

K = TypeVar("K")
V = TypeVar("V")


class Cache(ABC, Generic[K, V]):
    """Thin domain contract for bounded in-memory caches (Interface Segregation)."""

    @property
    @abstractmethod
    def capacity(self) -> int:
        ...

    @abstractmethod
    def get(self, key: K) -> Optional[V]:
        ...

    @abstractmethod
    def put(self, key: K, value: V) -> None:
        ...


# ============================================================================
# PART 1: LEETCODE 146 - THREAD-SAFE LRU CACHE (PYTHON)
# ============================================================================

class LruNode:
    """Doubly linked list node storing key, value, and neighbor pointers."""

    def __init__(self, key: int = 0, value: int = 0) -> None:
        self.key = key
        self.value = value
        self.prev: Optional[LruNode] = None
        self.next: Optional[LruNode] = None


class LRUCache(Cache[int, int]):
    """Thread-safe O(1) Least Recently Used (LRU) cache."""

    def __init__(self, capacity: int) -> None:
        # Fail fast on invalid capacity to match the standardized boundary contract
        if capacity <= 0:
            raise ValueError("Capacity must be greater than zero.")

        self._capacity = capacity
        self._map: Dict[int, LruNode] = {}
        # RLock protects both the dictionary and doubly linked list pointer rewiring
        self._lock = threading.RLock()

        # Dummy sentinel nodes eliminate null-pointer edge cases at list boundaries
        self._head = LruNode()
        self._tail = LruNode()
        self._head.next = self._tail
        self._tail.prev = self._head

    @property
    def capacity(self) -> int:
        return self._capacity

    def get(self, key: int) -> int:
        # Must hold lock on reads because promoting a node to MRU mutates list pointers
        with self._lock:
            if key not in self._map:
                return -1
            node = self._map[key]
            self._move_to_head(node)
            return node.value

    def put(self, key: int, value: int) -> None:
        with self._lock:
            if key in self._map:
                # Key already exists: update value in place and promote to MRU without eviction
                node = self._map[key]
                node.value = value
                self._move_to_head(node)
                return

            if len(self._map) >= self._capacity:
                # Evict the node immediately preceding the dummy tail (Least Recently Used)
                lru = self._tail.prev
                assert lru is not None and lru is not self._head
                self._remove(lru)
                del self._map[lru.key]

            new_node = LruNode(key, value)
            self._map[key] = new_node
            self._add_to_head(new_node)

    def _add_to_head(self, node: LruNode) -> None:
        """Inserts node right after dummy _head (Most Recently Used position)."""
        assert self._head.next is not None
        node.next = self._head.next
        node.prev = self._head
        self._head.next.prev = node
        self._head.next = node

    def _remove(self, node: LruNode) -> None:
        """Unlinks node from its neighbors in O(1) without touching sentinel invariants."""
        assert node.prev is not None and node.next is not None
        node.prev.next = node.next
        node.next.prev = node.prev

    def _move_to_head(self, node: LruNode) -> None:
        """Promotes an existing node to the MRU position in O(1)."""
        self._remove(node)
        self._add_to_head(node)


# ============================================================================
# PART 2: LEETCODE 460 - THREAD-SAFE LFU CACHE (PYTHON)
# ============================================================================

class LfuNode:
    """Node tracking key, value, access frequency, and bucket list pointers."""

    def __init__(self, key: int = 0, value: int = 0) -> None:
        self.key = key
        self.value = value
        # Every newly inserted key starts with an access frequency of 1
        self.frequency = 1
        self.prev: Optional[LfuNode] = None
        self.next: Optional[LfuNode] = None


class LfuDoublyLinkedList:
    """Frequency bucket maintaining internal LRU order (Head = MRU, Tail = LRU)."""

    def __init__(self) -> None:
        # Sentinel ring invariant: _head <-> _tail when empty
        self._head = LfuNode()
        self._tail = LfuNode()
        self._head.next = self._tail
        self._tail.prev = self._head
        self.count = 0

    def add_first(self, node: LfuNode) -> None:
        """Inserts node at the MRU front of this frequency bucket."""
        assert self._head.next is not None
        node.next = self._head.next
        node.prev = self._head
        self._head.next.prev = node
        self._head.next = node
        self.count += 1

    def remove(self, node: LfuNode) -> None:
        """Unlinks node in O(1) and clears stale pointers to aid GC."""
        assert node.prev is not None and node.next is not None
        node.prev.next = node.next
        node.next.prev = node.prev
        node.prev = None
        node.next = None
        self.count -= 1

    def remove_last(self) -> Optional[LfuNode]:
        """Evicts the LRU item (right before _tail) for frequency tie-breaking."""
        if self.count == 0:
            return None
        last = self._tail.prev
        assert last is not None and last is not self._head
        self.remove(last)
        return last


class LFUCache(Cache[int, int]):
    """Thread-safe O(1) Least Frequently Used (LFU) cache with LRU tie-breaking."""

    def __init__(self, capacity: int) -> None:
        # Fail fast on invalid capacity to match the standardized boundary contract
        if capacity <= 0:
            raise ValueError("Capacity must be greater than zero.")

        self._capacity = capacity
        self._min_freq = 0
        self._node_map: Dict[int, LfuNode] = {}
        self._freq_map: Dict[int, LfuDoublyLinkedList] = {}
        # RLock serializes updates across both _node_map and _freq_map atomically
        self._lock = threading.RLock()

    @property
    def capacity(self) -> int:
        return self._capacity

    def get(self, key: int) -> int:
        with self._lock:
            if key not in self._node_map:
                return -1
            node = self._node_map[key]
            # Reading a key promotes its frequency bucket and may advance _min_freq
            self._update_freq(node)
            return node.value

    def put(self, key: int, value: int) -> None:
        with self._lock:
            if key in self._node_map:
                # Updating an existing key never evicts; it updates value and bumps frequency
                node = self._node_map[key]
                node.value = value
                self._update_freq(node)
                return

            if len(self._node_map) >= self._capacity:
                # Evict the least recently used node from the lowest-frequency bucket
                min_list = self._freq_map[self._min_freq]
                evicted = min_list.remove_last()
                if evicted:
                    del self._node_map[evicted.key]

            new_node = LfuNode(key, value)
            self._node_map[key] = new_node
            # Any brand-new key enters at frequency 1, so global _min_freq resets to 1
            self._min_freq = 1

            if 1 not in self._freq_map:
                self._freq_map[1] = LfuDoublyLinkedList()
            self._freq_map[1].add_first(new_node)

    def _update_freq(self, node: LfuNode) -> None:
        """Promotes node from freq F to F + 1 in O(1) and maintains _min_freq."""
        old_freq = node.frequency
        old_list = self._freq_map[old_freq]
        old_list.remove(node)

        # Only advance _min_freq if the emptied bucket was the global minimum
        if old_freq == self._min_freq and old_list.count == 0:
            self._min_freq += 1

        node.frequency += 1
        new_freq = node.frequency

        if new_freq not in self._freq_map:
            self._freq_map[new_freq] = LfuDoublyLinkedList()
        self._freq_map[new_freq].add_first(node)
```

### 2.5 Crucial Edge Cases & Defenses

1. **Capacity <= 0 (Standardized Boundary Contract)**:
   - Both C# (`LruCache`, `LfuCache`) and Python (`LRUCache`, `LFUCache`) enforce `capacity > 0` at construction time (`ArgumentOutOfRangeException` / `ValueError`), preventing silent misconfiguration in production services.
   - *LeetCode 460 Adaptation*: If an online judge explicitly tests `LFUCache(0)`, allow `capacity == 0` in the constructor and guard `Get`/`Put` with `if (_capacity == 0) return ...;` so `_freqMap[_minFrequency]` is never indexed on an empty cache.
2. **Updating an Existing Key with `Put`**:
   - Must **not** trigger eviction, even if `_nodeMap.Count == _capacity`.
   - Must update `Value` and increment `Frequency` identically to `Get`.
3. **Frequency Promotion & `_minFrequency` Increment**:
   - When a node is promoted from `F` to `F + 1`, `_minFrequency` **only** increments if:
     `currentFreq == _minFrequency && currentList.Count == 0`.
   - If other nodes still remain in `_freqMap[currentFreq]`, `_minFrequency` remains unchanged.
4. **Tie Breaking on Multiple Keys with the Same Minimum Frequency**:
   - Satisfied automatically because `LfuDoublyLinkedList.RemoveLast()` evicts from the tail of `_freqMap[_minFrequency]`, which is guaranteed to be the least recently accessed item among peers.

---

## 🔧 Phase 6: Open/Closed Extensibility Drill

In a Senior/Staff LLD interview, the interviewer will throw a curveball after your core implementation: *"How would you add TTL (Time-To-Live) expiration or byte-size eviction without modifying `LruCache` or `LfuCache`?"*

### Curveball 1: Adding TTL Expiration via the Decorator Pattern (Zero Changes to Core Caches)
Because both `LruCache` and `LfuCache` implement `ICache<TKey, TValue>`, we can wrap either cache in a `TtlCacheDecorator<TKey, TValue>` that stores `(TValue Value, DateTimeOffset ExpiresAt)` in the inner cache—preserving **O(1)** operations and **Open-Closed Principle (OCP)**:

```csharp
/// <summary>
/// Open/Closed extension: adds lazy TTL expiration around any ICache without modifying it.
/// </summary>
public sealed class TtlCacheDecorator<TKey, TValue> : ICache<TKey, (TValue Value, DateTimeOffset ExpiresAt)>
    where TKey : notnull
{
    private readonly ICache<TKey, (TValue Value, DateTimeOffset ExpiresAt)> _inner;
    private readonly TimeProvider _timeProvider;
    private readonly TimeSpan _defaultTtl;

    public int Capacity => _inner.Capacity;
    public int Count => _inner.Count;

    public TtlCacheDecorator(
        ICache<TKey, (TValue Value, DateTimeOffset ExpiresAt)> inner,
        TimeSpan defaultTtl,
        TimeProvider? timeProvider = null)
    {
        _inner = inner;
        _defaultTtl = defaultTtl;
        _timeProvider = timeProvider ?? TimeProvider.System;
    }

    public bool TryGet(TKey key, out (TValue Value, DateTimeOffset ExpiresAt) entry)
    {
        if (!_inner.TryGet(key, out entry))
            return false;

        if (_timeProvider.GetUtcNow() >= entry.ExpiresAt)
        {
            entry = default;
            return false; // Lazy expiration on read
        }

        return true;
    }

    public void Put(TKey key, (TValue Value, DateTimeOffset ExpiresAt) value) => _inner.Put(key, value);

    public void PutWithDefaultTtl(TKey key, TValue value)
        => _inner.Put(key, (value, _timeProvider.GetUtcNow().Add(_defaultTtl)));
}
```

### Curveball 2: Size-Based (Weighted) Eviction
If items have variable memory footprints (e.g., 10 KB thumbnails vs. 5 MB videos), replace the item count check (`_cache.Count >= _capacity`) with a weighted budget (`_currentWeight + itemWeight > _maxWeightBytes`), using an injected `Func<TValue, long> weightCalculator`. On `Put`, loop `while (_currentWeight + newWeight > _maxWeightBytes)` and evict from the tail until enough byte budget is freed.

---

## 🏛️ PART 3: Senior Architectural Tradeoffs & Production Deep-Dive

### 3.1 LRU vs. LFU vs. ARC (Adaptive Replacement Cache)

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Root["🎯 Cache Eviction Evolution"] --> LRU["🕒 Recency (LRU)"]
    Root --> LFU["📊 Frequency (LFU)"]
    LRU -->|"❌ Scan Resistance Flaw:<br/>Batch query flushes hot keys"| ARC["⚖️ ARC (Adaptive Replacement)<br/>Self-tuning p adapts dynamically<br/>between recency and frequency"]
    LFU -->|"❌ Frequency Starvation Flaw:<br/>Stale historical keys never leave"| ARC

    style Root fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style LRU fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style LFU fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style ARC fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

#### The Fundamental Flaws of Standard Algorithms
1. **The LRU Flaw (Poor Scan Resistance)**:
   - Suppose a database backup, daily analytics job, or sequential scan reads 1,000,000 cold records once.
   - In an LRU cache of capacity 100,000, that single scan completely flushes every single frequently accessed item out of the cache.
   - Subsequent production reads experience a devastating **cache miss storm**.
2. **The LFU Flaw (Historical Pollution & Frequency Starvation)**:
   - Suppose an e-commerce flash sale accesses Item X 50,000 times in 10 minutes. The sale ends, and Item X is never requested again.
   - In standard LFU, Item X has frequency 50,000 and will linger in the cache for weeks or months, preventing newly popular items (with frequency 1 or 2) from ever gaining a foothold.
   - **Production Remedy for LFU**:
     - **Decaying / Aging**: Periodically divide all frequencies by 2 (e.g., every minute or every `N` operations) or use a moving window.

#### The Industry Solution: ARC (Adaptive Replacement Cache)
Invented by **Nimrod Megiddo and Dharmendra S. Modha (IBM Almaden Research, 2003)**, ARC solves both problems by dynamically adjusting between recency and frequency:
- It maintains **two tracking lists**:
  - `L1`: Contains items accessed only **once** recently (recency).
  - `L2`: Contains items accessed at least **twice** (frequency).
- Each list is split into two halves:
  - Top half (`T1, T2`): Items currently held in physical cache memory.
  - Bottom half (`B1, B2`): **Ghost (phantom) caches** that store *only keys/metadata*, no values!
- **The Magic Parameter `p` (Target size for `T1`)**:
  - If a hit occurs in ghost cache `B1` (recency ghost), the cache realizes it needs more recency: it increases `p` (`p = min(p + max(1, |B2|/|B1|), c)`).
  - If a hit occurs in ghost cache `B2` (frequency ghost), it realizes it needs more frequency: it decreases `p`.
- ARC delivers near-optimal hit ratios across arbitrary workloads without requiring manual tuning or threshold guessing. *(Note: ARC was historically patented by IBM, which led to open-source alternatives like 2Q and TinyLFU).*

#### Modern Production Caching: W-TinyLFU
In modern systems (e.g., **Caffeine Cache** in Java, **BitFaster.Caching** in .NET):
- **Window TinyLFU (W-TinyLFU)** uses a small LRU "admission window" (typically 1% of capacity) for recency, coupled with a main segmented cache using a **Count-Min Sketch** (probabilistic frequency tracking with 4-bit counters).
- When an item is evicted from the admission window, it competes against the eviction candidate of the main cache. The item with the higher Count-Min frequency survives.
- This provides scan resistance, frequency protection, and memory efficiency without the pointer bloat of multiple doubly linked lists.

---

## 🗣️ Interviewer Discussion & Defense Strategies

### Question 1: "Why do we use custom `LruNode` and pointers instead of the built-in .NET `LinkedList<T>`?"
**Candidate Response:**
> "While .NET's `LinkedList<T>` provides O(1) operations if you hold a `LinkedListNode<T>`, using a custom internal node gives us three distinct advantages in an interview and in high-performance runtimes:
> 1. **Zero Allocations on Access**: `LinkedList<T>.AddFirst` creates a heap node wrapper if not reusing existing nodes. With a custom node, moving between lists or to the head is purely a pointer rewiring operation with zero memory allocations or GC pressure.
> 2. **Inlining & Cache Locality**: Custom nodes allow packing `Key`, `Value`, `Frequency`, and intrusive pointers into a single object, avoiding double pointer dereferencing.
> 3. **Demonstrating Mastery**: Interviewers specifically look for comfort with doubly linked list boundary operations and sentinel nodes."

### Question 2: "How would you scale thread safety beyond a single `ReaderWriterLockSlim` in a high-throughput .NET 8 service?"
**Candidate Response:**
> "Because both `Get` and `Put` mutate internal pointers, a single lock serializes all requests. Beyond the `ReaderWriterLockSlim` baseline in our code, we have two production scaling strategies:
> 1. **Lock Striping / Sharding**:
>    - Shard the cache into `N` independent partitions (e.g., 32 or 64 shards where `shardId = (uint)key.GetHashCode() % 32`), each protected by its own `ReaderWriterLockSlim`. This reduces thread contention by a factor of 32 while keeping each shard's eviction O(1).
> 2. **Asynchronous Ring-Buffer Updates (Caffeine / .NET BitFaster approach)**:
>    - Decouple reading from updating frequency. Reads only touch a `ConcurrentDictionary`. Instead of synchronously updating the DLL pointers, the thread writes the accessed key into a lock-free ring buffer (`Channel<TKey>`). A dedicated background worker drains the buffer in batches and updates the frequency lists, keeping read latency under 10 nanoseconds."

### Question 3: "If memory usage is constrained, what is the memory footprint of LeetCode 460?"
**Candidate Response:**
> "On a 64-bit .NET runtime:
> - Each `LfuNode` object overhead: Object header (8 bytes) + MethodTable pointer (8 bytes) + `Key` (4 bytes) + `Value` (4 bytes) + `Frequency` (4 bytes) + padding (4 bytes) + `Prev` pointer (8 bytes) + `Next` pointer (8 bytes) ~ **48 bytes**.
> - Each entry in `_nodeMap`: Dictionary Entry struct (16 bytes) + hash collision chain ~ **24 bytes**.
> - `_freqMap` and `LfuDoublyLinkedList` sentinels: proportional to distinct frequencies.
> - Total memory is approximately **72–96 bytes per cached item**.
> - If storing millions of items, this pointer overhead can exceed the payload size. In that scenario, moving to an unmanaged array-backed slab or a flat open-addressed hash table with 32-bit offset indices rather than 64-bit pointers halves the memory footprint."

---

## 🧪 Verification & Multi-Threaded Unit Test Suites

### C# Verification (xUnit + Concurrency Stress Tests)

```csharp
using DSA.LLD.Cache;
using Xunit;

public class CacheTests
{
    [Fact]
    public void LruCache_StandardEviction_WorksInO1()
    {
        using var lru = new LruCache(2);
        lru.Put(1, 1);
        lru.Put(2, 2);
        Assert.Equal(1, lru.Get(1));
        lru.Put(3, 3); // Evicts key 2
        Assert.Equal(-1, lru.Get(2));
        lru.Put(4, 4); // Evicts key 1
        Assert.Equal(-1, lru.Get(1));
        Assert.Equal(3, lru.Get(3));
        Assert.Equal(4, lru.Get(4));
    }

    [Fact]
    public void LfuCache_FrequencyAndTieBreakEviction_WorksInO1()
    {
        using var lfu = new LfuCache(2);
        lfu.Put(1, 1);
        lfu.Put(2, 2);
        Assert.Equal(1, lfu.Get(1)); // key 1 freq=2, key 2 freq=1
        lfu.Put(3, 3);               // Evicts key 2 (lowest freq=1)
        Assert.Equal(-1, lfu.Get(2));
        Assert.Equal(3, lfu.Get(3)); // key 3 freq=2
        Assert.Equal(1, lfu.Get(1)); // key 1 freq=3
        lfu.Put(4, 4);               // Evicts key 3 (freq=2 < freq=3)
        Assert.Equal(-1, lfu.Get(3));
        Assert.Equal(4, lfu.Get(4));
        Assert.Equal(1, lfu.Get(1));
    }

    [Theory]
    [InlineData(0)]
    [InlineData(-5)]
    public void Caches_InvalidCapacity_ThrowsArgumentOutOfRange(int invalidCapacity)
    {
        Assert.Throws<ArgumentOutOfRangeException>(() => new LruCache(invalidCapacity));
        Assert.Throws<ArgumentOutOfRangeException>(() => new LfuCache(invalidCapacity));
    }

    [Fact]
    public void Caches_ConcurrentReadsAndWrites_DoNotCorruptState()
    {
        using var lru = new LruCache(50);
        using var lfu = new LfuCache(50);

        Parallel.For(0, 16, threadId =>
        {
            for (int i = 0; i < 500; i++)
            {
                int key = (threadId * 17 + i) % 100;
                lru.Put(key, i);
                lfu.Put(key, i);
                _ = lru.Get(key);
                _ = lfu.Get(key);
            }
        });

        Assert.InRange(lru.Count, 1, 50);
        Assert.InRange(lfu.Count, 1, 50);
    }
}
```

### Python Verification (`unittest` + Multi-Threaded Stress Tests)

```python
import concurrent.futures
import unittest


class TestCaches(unittest.TestCase):
    def test_lru_eviction(self) -> None:
        lru = LRUCache(2)
        lru.put(1, 1)
        lru.put(2, 2)
        self.assertEqual(lru.get(1), 1)
        lru.put(3, 3)  # Evicts key 2
        self.assertEqual(lru.get(2), -1)
        lru.put(4, 4)  # Evicts key 1
        self.assertEqual(lru.get(1), -1)
        self.assertEqual(lru.get(3), 3)
        self.assertEqual(lru.get(4), 4)

    def test_lfu_eviction_and_tie_break(self) -> None:
        lfu = LFUCache(2)
        lfu.put(1, 1)
        lfu.put(2, 2)
        self.assertEqual(lfu.get(1), 1)  # key 1 freq=2, key 2 freq=1
        lfu.put(3, 3)  # Evicts key 2
        self.assertEqual(lfu.get(2), -1)
        self.assertEqual(lfu.get(3), 3)  # key 3 freq=2
        self.assertEqual(lfu.get(1), 1)  # key 1 freq=3
        lfu.put(4, 4)  # Evicts key 3
        self.assertEqual(lfu.get(3), -1)
        self.assertEqual(lfu.get(4), 4)
        self.assertEqual(lfu.get(1), 1)

    def test_invalid_capacity_raises_value_error(self) -> None:
        for bad_cap in (0, -1):
            with self.assertRaises(ValueError):
                LRUCache(bad_cap)
            with self.assertRaises(ValueError):
                LFUCache(bad_cap)

    def test_concurrent_reads_and_writes(self) -> None:
        lru = LRUCache(50)
        lfu = LFUCache(50)

        def worker(thread_id: int) -> None:
            for i in range(500):
                key = (thread_id * 17 + i) % 100
                lru.put(key, i)
                lfu.put(key, i)
                lru.get(key)
                lfu.get(key)

        with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool:
            futures = [pool.submit(worker, tid) for tid in range(16)]
            for future in futures:
                future.result()

        self.assertLessEqual(len(lru._map), 50)
        self.assertLessEqual(len(lfu._node_map), 50)


if __name__ == "__main__":
    unittest.main()
```
