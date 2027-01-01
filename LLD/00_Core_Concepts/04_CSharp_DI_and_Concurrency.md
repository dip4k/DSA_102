# Layer 5 & 6: Dependency Injection & Concurrency Architecture

In Senior and Lead software engineering interviews, concurrency and dependency lifecycles are the ultimate filters. A mid-level engineer writes code that operates correctly on a single thread; a Senior/Staff engineer designs systems that survive high-throughput contention without thread-pool starvation, deadlocks, or memory leaks.

> [!TIP]
> **Everyday Analogy — A Busy Restaurant Kitchen:**
> Think of **Dependency Injection lifetimes** like items in a restaurant:
> - **Transient (Disposable Cup):** Every guest who asks gets a brand-new cup, uses it once, and throws it away.
> - **Scoped (Restaurant Table Check):** One bill tracks every dish for a single dining party from arrival to checkout, then gets closed and cleared when the table leaves.
> - **Singleton (Kitchen Stove):** One heavy appliance serves the entire restaurant all day long—great for shared work, dangerous if it accidentally holds onto one customer's half-finished table check.
>
> And think of **`lock` vs. `SemaphoreSlim`** like waiting for a phone delivery outside a restroom:
> - **`lock` (Blocking Wait):** You lock yourself inside the single bathroom stall while waiting 10 minutes on the phone for a delivery. Nobody else can use the stall, and you're completely stuck holding the room hostage.
> - **`SemaphoreSlim` / `asyncio.Lock` (Async Wait):** You step aside and let other workers keep serving tables while you wait for the delivery callback to tap you on the shoulder.

---

## 🧭 1. Dependency Injection Lifetimes & The Captive Dependency Trap

Modern backend frameworks (.NET `Microsoft.Extensions.DependencyInjection`, Python dependency injectors) provide three fundamental service lifetimes. Mapping each service to the right analogy—**Disposable Cup (Transient)**, **Table Check (Scoped)**, or **Kitchen Stove (Singleton)**—keeps memory predictable and prevents cross-request state leaks:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    subgraph DI_Lifetimes["Service Lifetimes"]
        TR["⚡ Transient (Disposable Cup)<br/>New instance every time requested<br/>Best for: Lightweight, stateless utilities"]
        SC["🔄 Scoped (Table Check)<br/>One instance per HTTP Request / Unit of Work<br/>Best for: DbContext, Current User Context"]
        SG["👑 Singleton (Kitchen Stove)<br/>One instance per application process<br/>Best for: Caches, Channels, HttpClientFactory"]
    end
    style TR fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style SC fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style SG fill:#fff3e0,stroke:#ef6c00,color:#e65100
```

### ⚠️ The Captive Dependency Bug
A **Captive Dependency** occurs when a longer-lived service (the Kitchen Stove) traps a shorter-lived dependency (a single customer's Table Check)—for example, a **Singleton** background worker injecting a **Scoped** `DbContext`. Because the Singleton never ends until the process shuts down, that `DbContext` is never disposed.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    Worker["👑 Background Worker<br/>(Singleton / Kitchen Stove)"] -->|"Traps & retains forever"| DB["🔄 ApplicationDbContext<br/>(Scoped / Table Check)"]
    DB -->|"Result:"| Bug["💥 Memory Leak,<br/>Stale Cached Entities,<br/>Concurrent Thread Crash"]
    style Worker fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style DB fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Bug fill:#ffebee,stroke:#c62828,color:#b71c1c
```

#### ❌ The Bug in C#
```csharp
// CRITICAL BUG: DbContext is trapped inside a Singleton!
public class OrderProcessingBackgroundWorker : BackgroundService
{
    private readonly ApplicationDbContext _dbContext; // Captive dependency!

    public OrderProcessingBackgroundWorker(ApplicationDbContext dbContext)
    {
        // FAILURE MODE: DbContext is never disposed, so its change tracker grows unboundedly
        // (memory leak), returns stale cached rows, and throws InvalidOperationException on parallel access.
        _dbContext = dbContext;
    }

    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        while (!stoppingToken.IsCancellationRequested)
        {
            // FAILURE MODE: EF Core DbContext is NOT thread-safe; overlapping calls crash the worker.
            await _dbContext.Orders.ToListAsync(stoppingToken);
            await Task.Delay(5000, stoppingToken);
        }
    }
}
```

#### ✅ The Production Fix: `IServiceScopeFactory` in C#
```csharp
public class OrderProcessingBackgroundWorker : BackgroundService
{
    private readonly IServiceScopeFactory _scopeFactory;

    public OrderProcessingBackgroundWorker(IServiceScopeFactory scopeFactory)
    {
        // Inject the stateless factory (Singleton-safe) instead of the Scoped DbContext directly.
        _scopeFactory = scopeFactory;
    }

    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        while (!stoppingToken.IsCancellationRequested)
        {
            // Explicitly open a fresh "table check" (scope) per execution cycle.
            using (var scope = _scopeFactory.CreateScope())
            {
                var dbContext = scope.ServiceProvider.GetRequiredService<ApplicationDbContext>();
                await dbContext.Orders.ToListAsync(stoppingToken);
            } // DbContext is cleanly disposed here, clearing memory and change-tracker state.

            await Task.Delay(TimeSpan.FromSeconds(5), stoppingToken);
        }
    }
}
```

#### ✅ The Python Scope Management Equivalent
In Python, asynchronous background workers enforce the same unit-of-work boundary with an asynchronous context manager so every cycle gets a fresh session and always closes it—even if an exception fires:

```python
import asyncio


class Session:
    async def query_orders(self) -> list[dict]:
        return []

    async def close(self) -> None:
        pass


class SessionContext:
    async def __aenter__(self) -> Session:
        # Fresh session per iteration (analogous to opening a DI scope).
        self.session = Session()
        return self.session

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        # FAILURE MODE prevented: Always closes/returns the DB connection to the pool,
        # even when query_orders() raises an exception (no connection leak).
        await self.session.close()


class SessionFactory:
    def create_session(self) -> SessionContext:
        return SessionContext()


class OrderProcessingWorker:
    def __init__(self, session_factory: SessionFactory):
        self._session_factory = session_factory

    async def run(self, stop_event: asyncio.Event) -> None:
        while not stop_event.is_set():
            async with self._session_factory.create_session() as session:
                _orders = await session.query_orders()
            await asyncio.sleep(5)
```

---

## ⚡ 2. Synchronization Primitives Comparison Matrix

| Primitive (.NET / C#) | Python Equivalent | Scope | Supports Async? | Best Used For |
| :--- | :--- | :---: | :---: | :--- |
| **`lock` (`Monitor`)** | `threading.Lock` | In-Process | ❌ No | Fast, short CPU-bound critical sections. **Never use over await**. |
| **`SemaphoreSlim`** | `asyncio.Semaphore` | In-Process | ✅ Yes | Throttling concurrent I/O or protecting async critical sections. |
| **`ReaderWriterLockSlim`**| Custom RWLock / RLock | In-Process | ❌ No | High read-to-write ratio (95% reads, 5% writes) caches and trie trees. |
| **`Interlocked`** | `threading.atomic` / GIL | CPU Atomic | N/A | High-speed, lock-free counters, flags, and sequence generators. |
| **`Channel<T>`** | `asyncio.Queue` | In-Process | ✅ Yes | High-performance, lock-free Producer-Consumer messaging with backpressure. |
| **Distributed Lock** | Redis Redlock | Distributed | ✅ Yes | Multi-pod / multi-instance cluster mutual exclusion. |

---

## ⚠️ 3. The Golden Rule of Async: Never `lock` with `await`

### Why `lock(obj)` Cannot Be Used Across Async Calls
Remember the bathroom-stall analogy: in .NET, a `lock` statement binds ownership directly to the executing OS thread ID using `Monitor.Enter(obj)`. When you `await` an asynchronous I/O call, the thread is released back to the pool and the continuation often resumes on a **completely different thread**. If a different thread tries to exit the lock, `Monitor.Exit(obj)` throws `SynchronizationLockException`—or worse, in manual locking patterns, hangs the process in deadlock.

By contrast, `SemaphoreSlim(1, 1)` and `asyncio.Lock` are **task-aware** gates: waiting callers suspend asynchronously without pinning a worker thread, freeing the thread pool to keep processing other requests.

#### ❌ The Deadlock / Crash Trap
```csharp
// FAILURE MODE: Compile error CS1996 in modern C# (and SynchronizationLockException/deadlock if using manual Monitor).
lock (_gate)
{
    await _paymentService.ChargeAsync(); // Cannot await in body of lock statement
}
```

#### ✅ The Async Synchronization Pattern

##### C# (.NET 8/9 with `SemaphoreSlim`)
```csharp
public class AsyncOrderProcessor : IDisposable
{
    // Initial count = 1, max count = 1 turns SemaphoreSlim into an async-safe mutual exclusion lock.
    private readonly SemaphoreSlim _mutex = new(1, 1);

    public async Task ProcessOrderSafelyAsync(Guid orderId, CancellationToken ct)
    {
        // Non-blocking wait: yields the worker thread back to the thread pool while waiting.
        await _mutex.WaitAsync(ct);
        try
        {
            await ExecuteExternalPaymentAsync(orderId, ct);
        }
        finally
        {
            // FAILURE MODE prevented: Releasing in finally guarantees an exception never permanently
            // deadlocks every future caller waiting on this semaphore.
            _mutex.Release();
        }
    }

    private Task ExecuteExternalPaymentAsync(Guid orderId, CancellationToken ct) => Task.CompletedTask;

    public void Dispose() => _mutex.Dispose();
}
```

##### Python (3.11+ with `asyncio.Lock`)
```python
import asyncio


class AsyncOrderProcessor:
    def __init__(self) -> None:
        # Event-loop-aware lock: suspends only the coroutine, never blocks the OS thread.
        self._mutex = asyncio.Lock()

    async def process_order_safely(self, order_id: str) -> None:
        # FAILURE MODE prevented: "async with" releases the lock even if payment raises or cancels.
        # Never substitute threading.Lock here—it would freeze the entire asyncio event loop!
        async with self._mutex:
            await self._execute_external_payment(order_id)

    async def _execute_external_payment(self, order_id: str) -> None:
        await asyncio.sleep(0.05)
```

---

## 🔒 4. Lock-Free Atomic Operations with `Interlocked`

When all you need is an atomic increment, decrement, or state toggle, taking a mutex or lock incurs unnecessary context-switching overhead (~20-50 ns vs ~1 ns hardware instruction).

### C# Lock-Free Sequence Generator
```csharp
public class AtomicSequenceGenerator
{
    private long _currentId = 0;

    public long GetNextId()
    {
        // Executes atomic CPU assembly instruction (LOCK XADD).
        // FAILURE MODE prevented: Plain "_currentId++" is read-modify-write and loses updates across cores.
        return Interlocked.Increment(ref _currentId);
    }

    public bool TryUpdateThreshold(long expectedValue, long newValue)
    {
        // Atomic Compare-And-Swap (CAS): succeeds only if no other thread changed _currentId in the meantime.
        return Interlocked.CompareExchange(ref _currentId, newValue, expectedValue) == expectedValue;
    }
}
```

### Python Thread-Safe Counter (GIL & Explicit Lock)
```python
import threading


class ThreadSafeCounter:
    def __init__(self) -> None:
        self._value = 0
        self._lock = threading.Lock()

    def increment(self) -> int:
        # FAILURE MODE prevented: Even with the GIL, "+=" compiles to multiple bytecode steps
        # (LOAD_ATTR, LOAD_CONST, BINARY_OP, STORE_ATTR); two threads can still lose increments without a lock.
        with self._lock:
            self._value += 1
            return self._value
```

---

## 🚀 5. Modern Producer-Consumer with `System.Threading.Channels`

In senior backend systems, polling loops with `ConcurrentQueue` waste CPU cycles. Use `System.Threading.Channels` in C# or `asyncio.Queue` in Python to provide built-in backpressure against fast producers.

### C# High-Throughput Bounded Channel
```csharp
using System.Threading.Channels;

public class EventPipeline<T>
{
    private readonly Channel<T> _channel;

    public EventPipeline(int capacity = 1000)
    {
        // FAILURE MODE prevented: CreateUnbounded() lets fast producers exhaust process RAM (OOM crash).
        var options = new BoundedChannelOptions(capacity)
        {
            FullMode = BoundedChannelFullMode.Wait, // Backpressure: awaits when buffer is full.
            SingleWriter = false,
            SingleReader = false
        };
        _channel = Channel.CreateBounded<T>(options);
    }

    public async ValueTask ProduceAsync(T item, CancellationToken ct = default)
    {
        await _channel.Writer.WriteAsync(item, ct);
    }

    public IAsyncEnumerable<T> ConsumeAllAsync(CancellationToken ct = default)
    {
        return _channel.Reader.ReadAllAsync(ct);
    }
}
```

### Python High-Throughput Async Queue
```python
import asyncio
from typing import AsyncGenerator, Generic, TypeVar

T = TypeVar("T")


class EventPipeline(Generic[T]):
    def __init__(self, maxsize: int = 1000) -> None:
        # FAILURE MODE prevented: maxsize=0 creates an unbounded queue that can OOM under traffic spikes.
        self._queue: asyncio.Queue[T] = asyncio.Queue(maxsize=maxsize)

    async def produce(self, item: T) -> None:
        # Applies backpressure by suspending the producer once maxsize is reached.
        await self._queue.put(item)

    async def consume(self) -> AsyncGenerator[T, None]:
        while True:
            item = await self._queue.get()
            try:
                yield item
            finally:
                # FAILURE MODE prevented: Always mark the item done so queue.join() never hangs.
                self._queue.task_done()
```

---

## ⚖️ 6. Database Concurrency: Optimistic vs. Pessimistic

| Strategy | Contention Profile | Mechanism | Trade-off |
| :--- | :--- | :--- | :--- |
| **Optimistic Concurrency Control (OCC)** | Low to Moderate (Standard web applications) | `RowVersion` / Timestamp token checked at commit time (`WHERE Version = @expected`). | Zero lock overhead; must handle conflict retries when two updates collide. |
| **Pessimistic Concurrency Control (PCC)** | High (Flash sales, airline seat booking) | Database lock acquired at query time (`SELECT ... FOR UPDATE` or `WITH (UPDLOCK)`). | Prevents conflicts completely; holds database locks, reducing throughput. |

### C# Optimistic Concurrency Handling (Bounded Retry Loop)
```csharp
public class InventoryItem
{
    public Guid Id { get; init; }
    public int AvailableStock { get; set; }

    [Timestamp]
    public byte[] RowVersion { get; set; } = null!;
}

public async Task<bool> TryReserveStockAsync(
    ApplicationDbContext dbContext,
    Guid itemId,
    int requestedCount,
    int maxRetries = 3,
    CancellationToken ct = default)
{
    for (int attempt = 1; attempt <= maxRetries; attempt++)
    {
        var item = await dbContext.Inventory.FindAsync([itemId], ct);
        if (item is null || item.AvailableStock < requestedCount)
        {
            return false; // Business guard: item missing or insufficient stock.
        }

        item.AvailableStock -= requestedCount;

        try
        {
            // EF Core appends "WHERE Id = @id AND RowVersion = @originalVersion".
            await dbContext.SaveChangesAsync(ct);
            return true;
        }
        catch (DbUpdateConcurrencyException ex)
        {
            // FAILURE MODE prevented: Without reloading the tracked entry, the next retry
            // would re-submit the stale RowVersion and fail every single time.
            await ex.Entries.Single().ReloadAsync(ct);

            if (attempt == maxRetries)
            {
                return false; // Exhausted retries; caller can return HTTP 409 Conflict.
            }

            // Short jittered delay reduces retry storms when many requests collide at once.
            await Task.Delay(Random.Shared.Next(10, 40) * attempt, ct);
        }
    }

    return false;
}
```

### Python (3.11+) Optimistic Concurrency Version-Check Loop
```python
from dataclasses import dataclass
import asyncio
import random


@dataclass
class InventoryRow:
    item_id: str
    available_stock: int
    version: int


class ConcurrencyConflictError(Exception):
    """Raised when another writer incremented the row version before commit."""


class InMemoryInventoryStore:
    def __init__(self, row: InventoryRow) -> None:
        self._row = row

    async def load(self) -> InventoryRow:
        # Return a copy so callers cannot mutate committed state directly.
        return InventoryRow(self._row.item_id, self._row.available_stock, self._row.version)

    async def compare_and_save(self, expected_version: int, new_stock: int) -> None:
        # Simulates: UPDATE inventory SET available_stock = %s, version = version + 1
        #            WHERE item_id = %s AND version = %s
        if self._row.version != expected_version:
            raise ConcurrencyConflictError("Row version changed concurrently.")
        self._row.available_stock = new_stock
        self._row.version += 1


async def try_reserve_stock(
    store: InMemoryInventoryStore,
    requested_count: int,
    max_retries: int = 3,
) -> bool:
    for attempt in range(1, max_retries + 1):
        snapshot = await store.load()
        if snapshot.available_stock < requested_count:
            return False  # Insufficient stock; retrying cannot fix a business rule failure.

        try:
            await store.compare_and_save(
                expected_version=snapshot.version,
                new_stock=snapshot.available_stock - requested_count,
            )
            return True
        except ConcurrencyConflictError:
            # FAILURE MODE prevented: Always reload a fresh snapshot after conflict and cap retries
            # so a hot flash-sale item cannot trigger an infinite spin loop or thundering herd.
            if attempt == max_retries:
                return False
            await asyncio.sleep(random.uniform(0.01, 0.04) * attempt)

    return False
```

---

## 🏎️ 7. Zero-Allocation Memory Awareness (`Span<T>` & `memoryview`)

In high-throughput backend systems (e.g. Stock Matching Engine, Rate Limiter, Log Parser), minimizing heap allocations and Garbage Collection (GC) pauses is critical.

### C# (.NET 8/9): `string.Substring()` vs. `ReadOnlySpan<char>`
```csharp
// FAILURE MODE: Allocates a brand-new string on the managed heap for every slice inside a hot loop,
// driving Gen0/Gen1 GC pressure and tail-latency spikes under load.
string allocatedTimestamp = logEntry.Substring(0, 19);

// Stack-only view over existing memory with ZERO heap allocation.
// NOTE: ReadOnlySpan<T> is a ref struct, so it cannot cross async/await boundaries or live in class fields.
ReadOnlySpan<char> span = logEntry.AsSpan();
ReadOnlySpan<char> timestamp = span.Slice(0, 19);
```

### Python (3.11+): Byte Slicing vs. `memoryview` (Zero-Copy)
In Python, slicing a `bytes` object (`log_bytes[0:19]`) allocates and copies a new `bytes` object every time. Wrapping a buffer-protocol object (`bytes`, `bytearray`) in `memoryview` gives you zero-copy slicing—similar in spirit to `ReadOnlySpan<byte>`:

```python
raw_log = b"2027-01-01T14:30:00Z INFO order=42 processed"

# FAILURE MODE: Standard slicing copies bytes into a brand-new object on every iteration.
copied_timestamp: bytes = raw_log[0:19]

# Zero-copy view: no byte payload is copied when slicing.
# Keep views short-lived—a memoryview holds a reference that keeps the underlying buffer alive
# (and blocks resizing a bytearray until view.release() is called).
with memoryview(raw_log) as view:
    timestamp_view = view[0:19]
    # Decode only when you genuinely need a Python str object.
    timestamp_text = bytes(timestamp_view).decode("ascii")
```

> [!NOTE]
> `memoryview` only works on buffer-protocol types (`bytes`, `bytearray`, `array.array`), not Python `str` (whose internal character width varies across ASCII, Latin-1, and Unicode). For hot network/log parsing pipelines in Python, keep frames as `bytes` as long as possible before decoding.

---

## 🗣️ Senior Interviewer Defense Scripts & Curveball Drills

### ✅ "What to Say Out Loud" Concurrency Checklist
When solving any LLD concurrency question, walk through these five checkpoints verbally before writing code:
1. **Shared State:** *"First, let me identify which state is actually mutable and shared across threads or requests."*
2. **Thread-Safe Boundary:** *"Next, I'll pick the narrowest primitive that fits: `Interlocked` for counters, `lock` for short CPU work, `SemaphoreSlim` / `asyncio.Lock` for async I/O, or `Channel<T>` / `asyncio.Queue` for producer-consumer pipelines."*
3. **Failure & Cleanup:** *"Every acquired lock or scope goes inside `try/finally` or `using` / `async with` so exceptions never leak permits or connections."*
4. **Deadlock & Contention:** *"If two locks are ever needed together, I'll enforce one global lock acquisition order and bound retries with jitter."*
5. **Lifecycle Ownership:** *"No Singleton will hold a Scoped dependency like `DbContext`; background workers open a fresh scope per unit of work."*

### Trap: "What causes thread pool starvation in .NET?"
> *"Thread pool starvation happens when asynchronous code is blocked synchronously using `.Result` or `.GetAwaiter().GetResult()`, or when long-running CPU-bound tasks occupy thread pool worker threads. The thread pool injects new threads slowly (roughly 1-2 threads per second). As pending requests queue up behind blocked threads, latency spikes exponentially across the entire application."*

### Curveball 1: "Two threads transfer money between Account A and Account B simultaneously. How do you diagnose and prevent a deadlock?"
- **Diagnosis:** A deadlock happens when Thread 1 holds `lock(A)` and waits for `lock(B)`, while Thread 2 holds `lock(B)` and waits for `lock(A)` (a circular wait). In production, you spot it via thread dumps (`dotnet-dump` / `py-spy`) showing two threads stuck waiting on mutually held locks while CPU sits near zero.
- **Prevention (Global Lock Ordering):** Sort the two lock objects by a stable, unique key (such as `Account.Id`) and always acquire the smaller ID first:

```csharp
var (first, second) = from.Id.CompareTo(to.Id) < 0 ? (from, to) : (to, from);
lock (first.Gate)
{
    lock (second.Gate)
    {
        // Safe: every thread acquires locks in the exact same ascending ID order,
        // making a circular wait mathematically impossible.
        from.Balance -= amount;
        to.Balance += amount;
    }
}
```

### Curveball 2: "Why can `ReaderWriterLockSlim` still cause trouble in read-heavy caches?"
- **Write Starvation:** Under a constant stream of overlapping readers, a waiting writer may be delayed for a long time if new readers keep jumping in before the read count hits zero. `ReaderWriterLockSlim` in .NET mitigates this by favoring waiting writers, but you should still measure tail latency under load.
- **The Upgradeable Read Lock Trap:** If a thread holds `EnterUpgradeableReadLock()`, only **one** thread can hold an upgradeable read lock at a time—which prevents the classic deadlock where two regular readers both try to upgrade to a write lock simultaneously. However, never assume `EnterUpgradeableReadLock` is "free": it serializes all potential writers. If you only rarely write, keep read and write paths cleanly separated, or prefer an immutable snapshot swap / `ConcurrentDictionary`.

### Curveball 3: "Flash sale! 50,000 users click 'Buy' on the last 100 sneakers. Do you pick Optimistic `RowVersion` or Pessimistic `SELECT ... FOR UPDATE`?"
- **Why pure Optimistic OCC struggles:** 49,900 users fail their `RowVersion` check and retry at the same time, creating a retry storm that hammers the database CPU and still yields high abort rates.
- **Why pure Pessimistic PCC struggles:** `SELECT ... FOR UPDATE` prevents wasted retries, but serializes all 50,000 requests on a single hot row lock, exhausting DB connection pools and spiking latency for unrelated queries.
- **Staff-Level Answer:** Start with **pessimistic locking** (or an atomic conditional update like `UPDATE inventory SET stock = stock - 1 WHERE id = @id AND stock > 0`) for the final commit of scarce stock—it avoids the OCC retry storm in one round trip. In front of the database, add an **admission gate** (Redis atomic `DECR` / bounded queue / virtual waiting room) so only ~100–200 contenders ever hit the primary database row at once.
