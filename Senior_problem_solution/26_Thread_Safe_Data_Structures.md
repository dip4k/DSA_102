# Phase 26: Thread-Safe Data Structures & Concurrency Bridges

> **Focus:** High-Throughput Thread-Safe LRU Cache, Bounded Blocking Queue (Producer-Consumer), and Burst-Tolerant Token Bucket Rate Limiter.  
> **Target Level:** Senior / Staff Software Engineer (.NET & Polyglot Concurrency)  
> **Core Philosophy:** Bridge the gap between algorithmic data structures (`O(1)` amortized complexities) and production-grade low-level systems (lock contention, memory fences, deadlocks, spurious wakeups, and race conditions).

In a standard algorithmic interview, you only have to worry about a single thread stepping through your code one line at a time. In a Senior or Staff interview, the interviewer will often ask: *"Great, your `O(1)` data structure works—now what happens when 64 threads hit it at the exact same millisecond?"* In this guide, you and I will walk through the three most frequently tested thread-safe data structures, starting from physical everyday analogies, evolving from naive baselines to optimal designs, and finishing with production-ready C# and Python implementations.

---

## 🧭 Concurrency Mechanics Comparison

Before we dive into the three problems, let us align on the synchronization primitives you will reach for in interviews and when each one shines.

| Metric / Attribute | Coarse Mutex (`lock` / `Monitor`) | Reader-Writer Lock (`ReaderWriterLockSlim`) | Condition Variable (`Monitor.Wait/Pulse`) | Lock-Free / CAS (`Interlocked`) |
| :--- | :--- | :--- | :--- | :--- |
| **Throughput Model** | Strictly serialized (1 thread at a time) | High read concurrency; exclusive writes | Event-driven thread parking & waking | Maximum hardware parallelism |
| **Context Switching** | Kernel transition upon contention | User-mode spinning then kernel wait | Thread suspended in OS wait-sleep set | Zero thread suspension (hardware bus lock) |
| **Deadlock Risk** | Low (if single monitor) | Moderate (lock inversion, upgrade deadlock) | Moderate (missed pulses if not guarded) | Extremely low (ABA problem if pointer-based) |
| **Primary Use Case** | Small critical sections | Read-heavy in-memory lookups | Bounded buffer, Producer-Consumer | High-throughput atomic counters, rates |

---

## 1. Thread-Safe LRU Cache

### 1.1 Intuitive Hook & Physical Analogy
Imagine a small spice rack on your kitchen counter that only holds 4 jars. Whenever you cook with a spice (`TryGet`), you don't put it back in the middle—you place it right at the front of the rack so it is the easiest to grab next time. Later, when you buy a brand-new spice (`Put`) and the rack is full, you don't have to guess which jar you haven't touched in ages: you simply toss out the dusty jar sitting at the very back.

Now imagine two cooks sharing that same tiny spice rack in a busy restaurant kitchen. If Cook A reaches in to move the cumin jar to the front at the exact same moment Cook B is tossing out the paprika from the back, jars get knocked over and the order of the rack becomes corrupted. That is the exact challenge of a thread-safe LRU Cache: **every read is also a physical rearrangement**.

### 1.2 Clarifying Inputs, Boundaries & Contracts
Before writing a single line of code in an interview, lock down these boundaries with your interviewer:
- **Capacity Bounds:** `capacity` must be strictly positive (`capacity >= 1`). What happens if `capacity == 1`? Every new key immediately evicts the single existing key—our dummy head and tail sentinel nodes must handle this cleanly without null-pointer dereferences.
- **Duplicate Keys on `Put`:** Updating an existing key must overwrite its value and promote it to Most Recently Used (MRU) *without* triggering an eviction, even if the cache is currently at full capacity.
- **Missing Keys on `TryGet`:** Must return `false` (C#) or `None` (Python) without modifying the recency order.
- **Complexity Target:** Both `TryGet` and `Put` must run in `O(1)` average time.

### 1.3 Naive Baseline -> Bottleneck -> Pattern Pivot
- **Naive Baseline:** Store entries in a thread-safe hash map (`ConcurrentDictionary`) alongside a `lastAccessedTimestamp` per entry. On `Put` when full, scan all `N` entries to find the oldest timestamp and evict it. That makes `TryGet` fast, but eviction takes `O(N)` time under a global scan.
- **Spot the Bottleneck:** Scanning `N` items on every eviction kills throughput at scale, and even if you pair a `ConcurrentDictionary` with a separate `LinkedList`, updating the dictionary and splicing the list are two separate steps—a thread can get preempted right between them, leaving orphaned nodes or cycles.
- **Pattern Pivot & Trigger:** Whenever you see *"O(1) lookup + O(1) recency/order maintenance under concurrency"*, reach for **Hash Map + Doubly Linked List inside a Unified Synchronization Domain** (and mention **Lock Striping / Sharding** as the scale-out optimization). A single lock wraps both structures so pointer splicing and map updates happen atomically.

#### The "Read-Requires-Write" Dilemma in LRU
In standard caches, reading a value is a non-mutating operation. In an LRU cache, **every read is also a mutation**:
- `TryGet(key)` must promote the accessed node to the Head of the Doubly Linked List (Most Recently Used position).
- If multiple threads attempt to read concurrently while modifying pointers, the doubly linked list pointers (`node.Prev`, `node.Next`) will corrupt instantly without proper synchronization.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef threadOp fill:#e1f5fe,stroke:#0288d1,color:#01579b
    classDef listNode fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    classDef raceAlert fill:#ffebee,stroke:#c62828,color:#b71c1c

    T1["🧵 Thread T1: Get(A)"]:::threadOp
    T2["🧵 Thread T2: Get(B)"]:::threadOp
    DLL["🔗 Shared Doubly Linked List<br/>HEAD &lt;-&gt; Node A &lt;-&gt; Node B &lt;-&gt; TAIL"]:::listNode
    Race["❌ Race Condition:<br/>T1 &amp; T2 splice concurrently<br/>(Pointer cycles &amp; orphaned nodes)"]:::raceAlert

    T1 -->|"Splices A to Head"| DLL
    T2 -->|"Splices B to Head"| DLL
    DLL --> Race
```

### 1.4 Synchronization Strategy & State Transition Flow
You have three practical synchronization options to discuss with your interviewer:
1. **Coarse `lock`:** Simplest and zero deadlock risk, though all callers serialize on one mutex.
2. **`ReaderWriterLockSlim` with Write Lock on Promotion:** Guarantees absolute consistency during `TryGet` and `Put` pointer splicing while allowing concurrent `Count` reads.
3. **Striped Segmented LRU (Scale-Out):** Partition the key space across `K` distinct LRU shards (e.g., `key.GetHashCode() & (K - 1)`). Each shard owns its own independent lock, cutting contention by a factor of `K`.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef readOp fill:#e1f5fe,stroke:#0288d1,color:#01579b
    classDef writeOp fill:#fff3e0,stroke:#f57c00,color:#e65100
    classDef checkOp fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    classDef alertOp fill:#ffebee,stroke:#c62828,color:#b71c1c

    Start["📥 Request &amp; 🔒 Acquire Write Lock"]:::writeOp --> Op{"❓ Operation Type"}:::checkOp
    Op -->|"TryGet"| Hit{"🔍 Key in Map?"}:::checkOp
    Hit -->|"Yes"| Promote["⬆️ Splice Node to Head"]:::writeOp
    Hit -->|"No"| Miss["❌ Return False / None"]:::readOp

    Op -->|"Put (Exists)"| Promote
    Op -->|"Put (New)"| Cap{"📦 Count &gt;= Capacity?"}:::checkOp
    Cap -->|"Yes"| Evict["🗑️ Evict Tail.Prev &amp; Map Key"]:::alertOp
    Cap -->|"No"| Insert["➕ Insert New Node at Head"]:::writeOp
    Evict --> Insert

    Promote --> Done["🔓 Release Write Lock"]:::readOp
    Miss --> Done
    Insert --> Done
```

### 1.5 Explicit Complexity Deconstruction
- **Time Complexity:** `O(1)` average for both `TryGet` and `Put` (hash table lookup + constant-time pointer splicing). Under `M` concurrent threads contending on a single lock, worst-case wait time scales with lock queue depth unless sharded.
- **Auxiliary Space:** `O(Capacity)` for the dictionary entries, doubly linked list nodes, and two sentinel dummy nodes (`_head` and `_tail`).
- **Output Space:** `O(1)` per operation (returns a single value or boolean).

### 1.6 Production C# Implementation (.NET 8/10)

```csharp
namespace SeniorPractice.Phase11;

/// <summary>
/// Thread-Safe LRU Cache implementing IDisposable.
/// Uses ReaderWriterLockSlim to guarantee deterministic memory safety under concurrent loads.
/// </summary>
public class ThreadSafeLruCache<TKey, TValue> : IDisposable where TKey : notnull
{
    private sealed class Node
    {
        public TKey Key { get; }
        public TValue Value { get; set; }
        public Node? Prev { get; set; }
        public Node? Next { get; set; }

        public Node(TKey key, TValue value)
        {
            Key = key;
            Value = value;
        }
    }

    private readonly int _capacity;
    private readonly Dictionary<TKey, Node> _map;
    private readonly Node _head;
    private readonly Node _tail;
    // NoRecursion prevents accidental re-entrant lock upgrades that can deadlock.
    private readonly ReaderWriterLockSlim _rwLock = new(LockRecursionPolicy.NoRecursion);

    public int Capacity => _capacity;

    public ThreadSafeLruCache(int capacity)
    {
        if (capacity <= 0)
            throw new ArgumentOutOfRangeException(nameof(capacity), "Capacity must be positive.");

        _capacity = capacity;
        _map = new Dictionary<TKey, Node>(capacity);
        // Dummy head and tail sentinels eliminate null checks during Detach/AttachToHead,
        // even when capacity == 1 or the cache is empty.
        _head = new Node(default!, default!);
        _tail = new Node(default!, default!);
        _head.Next = _tail;
        _tail.Prev = _head;
    }

    public int Count
    {
        get
        {
            // Count is a pure read (no list mutation), so a shared ReadLock is safe.
            _rwLock.EnterReadLock();
            try { return _map.Count; }
            finally { _rwLock.ExitReadLock(); }
        }
    }

    public bool TryGet(TKey key, out TValue value)
    {
        // Even a read mutates the doubly linked list order (promoting to MRU),
        // so we must acquire an exclusive WriteLock to prevent pointer corruption.
        _rwLock.EnterWriteLock();
        try
        {
            if (_map.TryGetValue(key, out var node))
            {
                Detach(node);
                AttachToHead(node);
                value = node.Value;
                return true;
            }

            value = default!;
            return false;
        }
        finally
        {
            // Always release in finally so exceptions never leave the lock poisoned.
            _rwLock.ExitWriteLock();
        }
    }

    public void Put(TKey key, TValue value)
    {
        _rwLock.EnterWriteLock();
        try
        {
            // Update in-place if key already exists; do NOT trigger capacity eviction.
            if (_map.TryGetValue(key, out var existing))
            {
                existing.Value = value;
                Detach(existing);
                AttachToHead(existing);
                return;
            }

            // Cache is full: evict the Least Recently Used node sitting right before _tail.
            if (_map.Count >= _capacity)
            {
                var lru = _tail.Prev!;
                Detach(lru);
                _map.Remove(lru.Key);
            }

            var newNode = new Node(key, value);
            _map[key] = newNode;
            AttachToHead(newNode);
        }
        finally
        {
            _rwLock.ExitWriteLock();
        }
    }

    private void Detach(Node node)
    {
        // Bypass node by linking its neighbors directly to each other.
        node.Prev!.Next = node.Next;
        node.Next!.Prev = node.Prev;
    }

    private void AttachToHead(Node node)
    {
        // Splice node right after dummy _head (Most Recently Used position).
        node.Next = _head.Next;
        node.Prev = _head;
        _head.Next!.Prev = node;
        _head.Next = node;
    }

    public void Dispose()
    {
        // ReaderWriterLockSlim holds unmanaged OS sync primitives; dispose deterministically.
        _rwLock.Dispose();
        GC.SuppressFinalize(this);
    }
}
```

### 1.7 Idiomatic Python Implementation (3.11+)

```python
import threading
from typing import Generic, TypeVar, Optional

K = TypeVar('K')
V = TypeVar('V')

class Node(Generic[K, V]):
    def __init__(self, key: Optional[K] = None, val: Optional[V] = None):
        self.key = key
        self.val = val
        self.prev: Optional[Node[K, V]] = None
        self.next: Optional[Node[K, V]] = None

class ThreadSafeLruCache(Generic[K, V]):
    """
    Thread-Safe LRU Cache using Reentrant Lock (RLock).
    Guarantees atomic recency updates and bounded capacity under multi-threaded loads.
    """
    def __init__(self, capacity: int):
        if capacity <= 0:
            raise ValueError("Capacity must be positive")
        self.capacity = capacity
        self.map: dict[K, Node[K, V]] = {}
        # Dummy sentinels keep pointer splicing branch-free even at capacity == 1.
        self.head: Node[K, V] = Node()
        self.tail: Node[K, V] = Node()
        self.head.next = self.tail
        self.tail.prev = self.head
        # RLock protects both the dict and doubly linked list as one atomic domain.
        self.lock = threading.RLock()

    @property
    def count(self) -> int:
        with self.lock:
            return len(self.map)

    def get(self, key: K) -> Optional[V]:
        # A cache hit promotes the node to MRU, so the lock is required on reads too.
        with self.lock:
            if key not in self.map:
                return None
            node = self.map[key]
            self._detach(node)
            self._attach_head(node)
            return node.val

    def put(self, key: K, val: V) -> None:
        with self.lock:
            # Existing key: update value and refresh recency without evicting.
            if key in self.map:
                existing = self.map[key]
                existing.val = val
                self._detach(existing)
                self._attach_head(existing)
                return

            # Full cache: evict the node immediately before dummy tail (LRU).
            if len(self.map) >= self.capacity:
                lru = self.tail.prev
                assert lru is not None and lru.key is not None
                self._detach(lru)
                del self.map[lru.key]

            new_node = Node(key, val)
            self.map[key] = new_node
            self._attach_head(new_node)

    def _detach(self, node: Node[K, V]) -> None:
        assert node.prev is not None and node.next is not None
        node.prev.next = node.next
        node.next.prev = node.prev

    def _attach_head(self, node: Node[K, V]) -> None:
        assert self.head.next is not None
        node.next = self.head.next
        node.prev = self.head
        self.head.next.prev = node
        self.head.next = node
```

### 1.8 Edge-Case Dry Run (`capacity = 2` & `capacity = 1` Boundary)
Let's trace `capacity = 2` with concurrent-safe sequentialized steps to verify that updates don't evict and reads change eviction order:

| Step | Operation | List Order (MRU -> LRU) | Map Keys | Action & Result |
| :--- | :--- | :--- | :--- | :--- |
| **Step 1** | `Put(1, "A")` | `[1]` | `{1}` | Inserted `1` at head |
| **Step 2** | `Put(2, "B")` | `[2, 1]` | `{1, 2}` | Inserted `2` at head; `1` is now LRU |
| **Step 3** | `TryGet(1)` | `[1, 2]` | `{1, 2}` | Hit! Returns `"A"` and promotes `1` to head; `2` becomes LRU |
| **Step 4** | `Put(1, "A2")` | `[1, 2]` | `{1, 2}` | Duplicate key! Updates value to `"A2"`, no eviction triggered |
| **Step 5** | `Put(3, "C")` | `[3, 1]` | `{1, 3}` | Full (`2 == 2`): evicts `2` (`_tail.Prev`), inserts `3` at head |
| **Step 6** | `TryGet(2)` | `[3, 1]` | `{1, 3}` | Miss! Returns `false` / `None`; order unchanged |

**`capacity = 1` Edge Case:** Suppose `capacity = 1`, `Put(10, "X")` runs, and then `Put(20, "Y")` runs. On `Put(20, "Y")`, `_tail.Prev` points to node `10`. `Detach(10)` links `_head.Next = _tail` and `_tail.Prev = _head`, `_map.Remove(10)` clears the map, and `AttachToHead(20)` inserts `20` between `_head` and `_tail`. Zero null-pointer edge cases!

---

## 2. Bounded Blocking Queue (LeetCode #1188 Pattern)

### 2.1 Intuitive Hook & Physical Analogy
Picture a narrow pass-through counter between a restaurant kitchen (producers) and the dining-room servers (consumers) that only has space for 5 plates. When all 5 spots are occupied, the chef cannot set down a 6th plate—they have to pause and wait with the plate in hand until a server picks one up. Conversely, if the counter is completely empty, a server arriving for an order has to wait until a chef sets a fresh plate down.

Instead of the chef or server frantically checking the counter every millisecond (burning energy in a busy-wait loop), they simply wait for a bell (`Monitor.Wait` / `Condition.wait`) and ring the bell (`PulseAll` / `notify_all`) whenever they change the counter's state.

### 2.2 Clarifying Inputs, Boundaries & Contracts
- **Capacity Bounds:** `capacity >= 1`. A capacity of `0` or negative is invalid and must throw an exception at initialization.
- **`capacity == 1` Edge Case:** With a single slot, every `Enqueue` fills the buffer (`_tail` wraps `(0 + 1) % 1 = 0`) and forces subsequent producers to block until a `Dequeue` frees slot `0`.
- **Wrap-Around Limits:** `_head` and `_tail` advance modulo `_capacity`, so they wrap cleanly from `_capacity - 1` back to `0` without shifting elements.
- **Multi-Producer / Multi-Consumer & Spurious Wakeups:** Multiple threads may wait simultaneously, and OS kernels can wake a sleeping thread spuriously. Always re-check the wait condition in a `while` loop, never an `if`.

### 2.3 Naive Baseline -> Bottleneck -> Pattern Pivot
- **Naive Baseline:** Use a dynamic `List<T>` (or Python `list`) and have producers/consumers spin in a `while` loop with `Thread.Sleep(1)` when full or empty, shifting elements on `RemoveAt(0)`.
- **Spot the Bottleneck:** Two bottlenecks hurt you here: first, `RemoveAt(0)` is `O(N)` memory shifting on every dequeue; second, `Thread.Sleep` polling wastes CPU cycles and adds artificial latency.
- **Pattern Pivot & Trigger:** Whenever you see *"fixed-capacity producer-consumer buffer that blocks instead of failing or spinning"*, pivot to a **Circular Ring Buffer (`head`, `tail`, `count`) + Condition Variables (`while` loop guard)**. You get `O(1)` enqueue/dequeue with zero array shifting and event-driven thread parking.

#### The Spurious Wakeup Law
In POSIX and OS threading models, a thread blocked on `Monitor.Wait` or a condition variable can be awakened **without any thread calling signal/pulse** (due to OS kernel signal interrupts or multi-processor races).
- ❌ **Fatal Bug:** `if (_count == _capacity) Monitor.Wait(_lock);`
- ✅ **Defensive Invariant:** `while (_count == _capacity) Monitor.Wait(_lock);`

### 2.4 Circular Ring Buffer & State Machine

**Snapshot:** `Capacity = 5`, `Count = 3`, `_head = 1` (Dequeue point), `_tail = 4` (Next Enqueue point)

| Index | `0` | `1` | `2` | `3` | `4` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Data** | `-` | `A` | `B` | `C` | `-` |
| **Pointer** | | `_head` (Dequeue) | | | `_tail` (Next Enqueue) |

```mermaid
stateDiagram-v2
    [*] --> Idle: Queue Initialized

    state QueueFull {
        FullWait: Producer blocked in Monitor.Wait
    }

    state QueueEmpty {
        EmptyWait: Consumer blocked in Monitor.Wait
    }

    state Active {
        Ingest: Ingest item to buffer[_tail]
        Egest: Remove item from buffer[_head]
    }

    Idle --> Ingest: Enqueue called (Count &lt; Capacity)
    Idle --> FullWait: Enqueue called (Count == Capacity)
    Idle --> EmptyWait: Dequeue called (Count == 0)
    Idle --> Egest: Dequeue called (Count > 0)

    FullWait --> Ingest: Consumer calls PulseAll and frees slot
    EmptyWait --> Egest: Producer calls PulseAll and pushes item

    Ingest --> Idle: PulseAll waiting consumers
    Egest --> Idle: PulseAll waiting producers
```

### 2.5 Explicit Complexity Deconstruction
- **Time Complexity:** `O(1)` per `Enqueue`, `Dequeue`, and `Size` operation (excluding OS thread-blocking time when the queue is full or empty).
- **Auxiliary Space:** `O(Capacity)` for the pre-allocated fixed-size ring buffer array. Zero per-operation heap allocations.
- **Output Space:** `O(1)` per `Dequeue` call.

### 2.6 Production C# Implementation (.NET 8/10)

```csharp
namespace SeniorPractice.Phase11;

/// <summary>
/// High-Performance Bounded Blocking Queue with Zero GC allocations.
/// Employs a circular array ring buffer and Monitor condition synchronization.
/// Defends against spurious wakeups via rigorous while-loop predicate re-checks.
/// </summary>
public class BoundedBlockingQueue<T>
{
    private readonly T[] _buffer;
    private readonly int _capacity;
    private readonly object _lock = new();
    private int _head;
    private int _tail;
    private int _count;

    public int Capacity => _capacity;

    public BoundedBlockingQueue(int capacity)
    {
        if (capacity <= 0)
            throw new ArgumentOutOfRangeException(nameof(capacity), "Capacity must be positive.");

        _capacity = capacity;
        _buffer = new T[capacity];
        _head = 0;
        _tail = 0;
        _count = 0;
    }

    public void Enqueue(T item)
    {
        lock (_lock)
        {
            // While-loop guards against spurious wakeups and another producer stealing the freed slot.
            while (_count == _capacity)
            {
                Monitor.Wait(_lock);
            }

            _buffer[_tail] = item;
            // Modulo wraps _tail back to 0 when it reaches _capacity.
            _tail = (_tail + 1) % _capacity;
            _count++;

            // PulseAll wakes all waiting threads so consumers are never starved behind other producers.
            Monitor.PulseAll(_lock);
        }
    }

    public T Dequeue()
    {
        lock (_lock)
        {
            // Re-check _count == 0 in a loop in case another consumer grabbed the item first.
            while (_count == 0)
            {
                Monitor.Wait(_lock);
            }

            T item = _buffer[_head];
            // Clear reference so GC can reclaim the dequeued object immediately.
            _buffer[_head] = default!;
            _head = (_head + 1) % _capacity;
            _count--;

            // Wake waiting producers now that a slot is free.
            Monitor.PulseAll(_lock);
            return item;
        }
    }

    public int Size()
    {
        lock (_lock)
        {
            return _count;
        }
    }
}
```

### 2.7 Idiomatic Python Implementation (3.11+)

```python
import threading
from typing import Generic, TypeVar, Optional

T = TypeVar('T')

class BoundedBlockingQueue(Generic[T]):
    """
    Bounded Blocking Queue using threading.Condition and a circular array.
    """
    def __init__(self, capacity: int):
        if capacity <= 0:
            raise ValueError("Capacity must be positive")
        self.capacity = capacity
        # Pre-allocate fixed circular buffer to avoid list resizing and O(N) shifts.
        self.buffer: list[Optional[T]] = [None] * capacity
        self.head = 0
        self.tail = 0
        self.count = 0
        # Both Condition objects share the same underlying Lock for atomic state invariants.
        self.lock = threading.Lock()
        self.not_full = threading.Condition(self.lock)
        self.not_empty = threading.Condition(self.lock)

    def enqueue(self, item: T) -> None:
        with self.not_full:
            # While-loop defends against spurious wakeups and competing producers.
            while self.count == self.capacity:
                self.not_full.wait()

            self.buffer[self.tail] = item
            # Modulo wraps tail around to index 0 at buffer boundary.
            self.tail = (self.tail + 1) % self.capacity
            self.count += 1
            # Wake waiting consumers now that at least one item is available.
            self.not_empty.notify_all()

    def dequeue(self) -> T:
        with self.not_empty:
            # Re-check count == 0 after waking to prevent underflow under multi-consumer load.
            while self.count == 0:
                self.not_empty.wait()

            item = self.buffer[self.head]
            # Clear slot reference so Python's GC can reclaim the dequeued object immediately.
            self.buffer[self.head] = None
            self.head = (self.head + 1) % self.capacity
            self.count -= 1
            # Wake waiting producers now that a slot is free.
            self.not_full.notify_all()
            return item  # type: ignore[return-value]

    def size(self) -> int:
        with self.lock:
            return self.count
```

### 2.8 Edge-Case Dry Run (`capacity = 3`, Wrap-Around & Blocking)
Let's trace a `capacity = 3` queue across wrap-around and blocking boundaries:

| Step | Thread / Operation | `buffer` | `head` | `tail` | `count` | Outcome |
| :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **Step 1** | Producer: `Enqueue(A)` | `[A, -, -]` | `0` | `1` | `1` | Added `A`; `PulseAll` |
| **Step 2** | Producer: `Enqueue(B)` | `[A, B, -]` | `0` | `2` | `2` | Added `B`; `PulseAll` |
| **Step 3** | Consumer: `Dequeue()` | `[-, B, -]` | `1` | `2` | `1` | Returned `A`, cleared index `0` |
| **Step 4** | Producer: `Enqueue(C)` | `[-, B, C]` | `1` | `0` | `2` | Added `C`; `tail` wrapped `(2+1)%3 = 0` |
| **Step 5** | Producer: `Enqueue(D)` | `[D, B, C]` | `1` | `1` | `3` | Added `D` at index `0`; queue now full |
| **Step 6** | Producer: `Enqueue(E)` | `[D, B, C]` | `1` | `1` | `3` | `count == 3`: **Blocks** in `while` loop |
| **Step 7** | Consumer: `Dequeue()` | `[D, -, C]` | `2` | `1` | `2` | Returned `B`, freed slot `1`, wakes Producer |
| **Step 8** | Producer wakes & resumes | `[D, E, C]` | `2` | `2` | `3` | Re-checks `count < 3`, writes `E` at index `1` |

---

## 3. High-Throughput Token Bucket Rate Limiter

### 3.1 Intuitive Hook & Physical Analogy
Imagine a physical bucket at an amusement park arcade that can hold at most 10 tokens. A faucet drips new tokens into the bucket at a steady pace of 2 tokens per second, and any extra tokens that spill over the rim are discarded. Whenever a player wants to play a game (`TryConsume(k)`), they reach into the bucket and take `k` tokens.

Now here is the clever trick: instead of hiring an attendant to stand next to the bucket 24/7 dropping one token in every half-second, you only need a wall clock. Whenever a player walks up, you glance at the clock, multiply the elapsed seconds by 2 to see how many tokens *would* have dripped in since the last player, cap the total at 10, and check if there are enough tokens for the player's request.

### 3.2 Clarifying Inputs, Boundaries & Contracts
- **Configuration Bounds:** Both `capacity > 0` and `refillRatePerSecond > 0` must be strictly positive.
- **Non-Positive Token Requests (`tokens <= 0`):** Calling `TryConsume(0)` or `TryConsume(-5)` is invalid—if unguarded, subtracting a negative number would *add* tokens to the bucket and bypass the rate limit! Guard against `tokens <= 0` immediately.
- **Excess Requests (`tokens > capacity`):** A request asking for more tokens than the bucket can ever hold will always return `false` without draining existing tokens.
- **Monotonic Clock Requirement:** Never use wall-clock time (`DateTime.UtcNow` or `time.time()`), which can jump backward during NTP syncs. Always use monotonic high-resolution timers (`Stopwatch.GetTimestamp()` in C#, `time.monotonic()` in Python).

### 3.3 Naive Baseline -> Bottleneck -> Pattern Pivot
- **Naive Baseline (Background Daemon Anti-Pattern):** Spawn a background thread running `while (true) { Thread.Sleep(100); AddTokens(); }`.
- **Spot the Bottleneck:** This burns CPU cycles even when traffic is zero, suffers from OS timer jitter (e.g., ~15ms resolution on Windows), and introduces unnecessary lock contention between the timer thread and request threads.
- **Pattern Pivot & Trigger:** Whenever you see *"time-based replenishment, TTL expiration, or continuous rate limiting"*, pivot to **Lazy Time-Differential Replenishment**. Compute `(now - lastRefillTimestamp) * refillRate` on demand inside the request's critical section, clamping at `Capacity`. Work occurs *only* when requests arrive.

### 3.4 Token Flow Dynamics

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef refillOp fill:#e1f5fe,stroke:#0288d1,color:#01579b
    classDef bucketOp fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    classDef checkOp fill:#fff3e0,stroke:#f57c00,color:#e65100
    classDef allowOp fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    classDef denyOp fill:#ffebee,stroke:#c62828,color:#b71c1c

    Refill["⏱️ Lazy Refill on Request<br/>Tokens = Min(Capacity, N + Elapsed * R)"]:::refillOp
    Overflow["💧 Excess Overflow Dropped<br/>(Capped at Capacity)"]:::bucketOp
    Check{"🔍 TryConsume(K):<br/>Are Tokens &gt;= K?"}:::checkOp
    Allow["✅ Yes: Tokens -= K<br/>Allow Request (HTTP 200)"]:::allowOp
    Deny["❌ No: Tokens Unchanged<br/>Deny Request (HTTP 429)"]:::denyOp

    Refill -->|"Clamps at Max"| Overflow
    Refill --> Check
    Check -->|"Yes"| Allow
    Check -->|"No"| Deny
```

### 3.5 Explicit Complexity Deconstruction
- **Time Complexity:** `O(1)` per `TryConsume` call (a monotonic clock read, a few floating-point operations, and a single short lock).
- **Auxiliary Space:** `O(1)` (stores only capacity, refill rate, current token count, and last refill timestamp).
- **Output Space:** `O(1)` (returns a single boolean).

### 3.6 Production C# Implementation (.NET 8/10)

```csharp
namespace SeniorPractice.Phase11;

using System.Diagnostics;

/// <summary>
/// High-Throughput Burst-Tolerant Token Bucket Rate Limiter.
/// Employs lazy time-differential replenishment via Stopwatch.GetTimestamp()
/// ensuring sub-microsecond latency and zero background thread overhead.
/// </summary>
public class TokenBucketRateLimiter
{
    private readonly double _capacity;
    private readonly double _refillRatePerSecond;
    private double _tokens;
    private long _lastRefillTimestampTicks;
    private readonly object _lock = new();

    public double Capacity => _capacity;
    public double RefillRatePerSecond => _refillRatePerSecond;

    public TokenBucketRateLimiter(double capacity, double refillRatePerSecond)
    {
        if (capacity <= 0)
            throw new ArgumentOutOfRangeException(nameof(capacity), "Capacity must be positive.");
        if (refillRatePerSecond <= 0)
            throw new ArgumentOutOfRangeException(nameof(refillRatePerSecond), "Refill rate must be positive.");

        _capacity = capacity;
        _refillRatePerSecond = refillRatePerSecond;
        // Start with a full bucket so immediate initial bursts are allowed.
        _tokens = capacity;
        // Use monotonic Stopwatch ticks instead of DateTime.UtcNow to avoid NTP clock-jump bugs.
        _lastRefillTimestampTicks = Stopwatch.GetTimestamp();
    }

    /// <summary>
    /// Attempts to consume the specified number of tokens.
    /// Thread-safe and non-blocking.
    /// </summary>
    public bool TryConsume(double tokens = 1.0)
    {
        // Guard against zero or negative requests; negative tokens would otherwise add tokens to the bucket.
        if (tokens <= 0)
            throw new ArgumentOutOfRangeException(nameof(tokens), "Tokens to consume must be positive.");

        lock (_lock)
        {
            // Lazily credit any tokens earned since the last request before checking availability.
            Refill();

            if (_tokens >= tokens)
            {
                _tokens -= tokens;
                return true;
            }

            // Insufficient tokens: leave _tokens unchanged and reject the request.
            return false;
        }
    }

    private void Refill()
    {
        long nowTicks = Stopwatch.GetTimestamp();
        double elapsedSeconds = (double)(nowTicks - _lastRefillTimestampTicks) / Stopwatch.Frequency;

        if (elapsedSeconds > 0)
        {
            double newTokens = elapsedSeconds * _refillRatePerSecond;
            // Clamp at _capacity so idle periods never accumulate unbounded burst credit.
            _tokens = Math.Min(_capacity, _tokens + newTokens);
            _lastRefillTimestampTicks = nowTicks;
        }
    }
}
```

### 3.7 Idiomatic Python Implementation (3.11+)

```python
import time
import threading

class TokenBucketRateLimiter:
    """
    High-Throughput Token Bucket Rate Limiter using monotonic time and lazy refill.
    """
    def __init__(self, capacity: float, refill_rate_per_second: float):
        if capacity <= 0 or refill_rate_per_second <= 0:
            raise ValueError("Capacity and refill rate must be positive")
        self.capacity = capacity
        self.refill_rate = refill_rate_per_second
        # Start full to support immediate burst traffic.
        self.tokens = capacity
        # time.monotonic() cannot go backward on system clock adjustments.
        self.last_refill = time.monotonic()
        self.lock = threading.Lock()

    def try_consume(self, tokens: float = 1.0) -> bool:
        # Guard against zero/negative tokens so callers cannot artificially inflate bucket balance.
        if tokens <= 0:
            raise ValueError("Tokens to consume must be positive")

        with self.lock:
            # Lazily compute earned tokens only when a request arrives.
            self._refill()
            if self.tokens >= tokens:
                self.tokens -= tokens
                return True
            return False

    def _refill(self) -> None:
        now = time.monotonic()
        elapsed = now - self.last_refill
        if elapsed > 0:
            # Cap tokens at capacity so excess tokens spill over.
            self.tokens = min(self.capacity, self.tokens + elapsed * self.refill_rate)
            self.last_refill = now
```

### 3.8 Edge-Case Dry Run (`capacity = 5`, `refillRate = 2/sec`)
Let's trace a burst, an oversized request, an invalid negative request, and a lazy refill clamp:

| Step | Elapsed Time | Operation | Tokens After Refill | Result & Remaining Tokens |
| :--- | :---: | :--- | :---: | :--- |
| **Step 1** | `t = 0.0s` | Init (`cap=5, rate=2`) | `5.0` | Bucket starts full (`5.0`) |
| **Step 2** | `t = 0.0s` | `TryConsume(3)` | `5.0` | Allowed (`true`); `2.0` left |
| **Step 3** | `t = 0.0s` | `TryConsume(4)` | `2.0` | Denied (`false`); `2.0` unchanged |
| **Step 4** | `t = 0.0s` | `TryConsume(-1)` | `2.0` | Throws `ArgumentOutOfRangeException` / `ValueError` |
| **Step 5** | `t = 1.0s` | `TryConsume(3)` | `min(5, 2 + 1.0 * 2) = 4.0` | Allowed (`true`); `1.0` left |
| **Step 6** | `t = 10.0s` | `TryConsume(1)` | `min(5, 1 + 9.0 * 2) = 5.0` | Clamped at `5.0`; Allowed (`true`); `4.0` left |

---

## 4. Senior Interview Talk Track & Architectural Trade-Offs

When asked these questions in a FAANG Senior/Staff technical interview:

1. **"Why not use `ConcurrentDictionary` for LRU Cache?"**
   - *Senior Answer:* `ConcurrentDictionary` provides thread-safe key-value operations, but it possesses **no concept of ordering or recency**. Combining `ConcurrentDictionary` with a separate doubly linked list still requires synchronizing the two data structures atomically. If a thread updates the dictionary but crashes or gets context-switched before splicing the list, the cache invariants break. Hence, a unified synchronization domain or segmented lock is mandatory.

2. **"How do you eliminate lock contention under millions of requests per second?"**
   - *Senior Answer:* **Lock Striping / Sharding**. Divide the key space into 32 or 64 independent shards using `GetHashCode() & 31`. Each shard maintains its own `ThreadSafeLruCache` with its own lock. Contention is reduced by a factor of 32x.
   - For Rate Limiting: Use distributed Redis token buckets with Lua scripts, or local in-memory token buckets with thread-local batching.

3. **"Why use `Monitor.PulseAll` instead of `Monitor.Pulse` in Bounded Blocking Queue?"**
   - *Senior Answer:* If multiple producers and consumers are waiting on the same lock object, `Pulse` wakes only a single arbitrary thread. If a producer finishes and calls `Pulse`, it might wake another producer instead of a consumer. The awakened producer checks the condition, sees the queue is still full, and goes back to sleep—resulting in **deadlock / lost wakeups**. Calling `PulseAll` ensures both waiting producers and consumers get a chance to make progress.
