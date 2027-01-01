# 08. LLD Problem Families & Design Evolution (V1 -> V4)

One of the most powerful habits in Low-Level Design is simple. **There are no truly unique problems—only problem families.**

Suppose an interviewer asks for an *"electric vehicle charging queue"* or a *"locker delivery kiosk."* Do not panic or invent a design from scratch. Within 60 seconds, map the prompt to a **known Problem Family**. Reuse the proven patterns for that family. Then evolve your code from **V1 (Naive)** to **V4 (Senior Production)**.

---

## 🧭 1. The 6 Reusable Problem Archetypes (Families)

Every machine coding or LLD interview question asked in tech falls into one of these 6 families:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    subgraph Families["The 6 Core Problem Families"]
        F1["Family 1: Allocation & Concurrency<br/>(Parking Lot, Meeting Room, Lockers)"]
        F2["Family 2: Financial & Ledgers<br/>(Digital Wallet, Splitwise, Auction)"]
        F3["Family 3: Stateful Workflows<br/>(Elevator, Vending Machine, ATM)"]
        F4["Family 4: Event-Driven & Buffering<br/>(Pub/Sub, Message Queue, Logger)"]
        F5["Family 5: In-Memory Data Structures<br/>(LRU/LFU Cache, File System, Rate Limiter)"]
        F6["Family 6: Gateway & Resilience<br/>(API Aggregator, Notification System)"]
    end
```

| Family | Core Engineering Archetype | Canonical FAANG / Tier-1 Interview Problems |
| :--- | :--- | :--- |
| **Family 1: Allocation & Concurrency** | Resource pools, slot contention, time-to-live (TTL) | Parking Lot, Meeting Room Booking, Movie Ticket, Hotel, EV Charging Station |
| **Family 2: Financial & Ledgers** | Double-entry bookkeeping, auditability, decimal safety | Digital Wallet, Splitwise, Transactional KV Store, Bank Transfer, Auction |
| **Family 3: Stateful Workflows** | Finite state machines (FSM), lifecycle transitions | Elevator System, Vending Machine, Ride-Hailing, Food Delivery, Board Games |
| **Family 4: Event-Driven & Streaming** | Decoupled pub/sub, backpressure, idempotency | Pub/Sub Message Queue, Generic Message Processor, Azure Service Bus Outbox, Logger |
| **Family 5: In-Memory Data Structures** | Sub-millisecond latency, algorithmic `O(1)`/`O(log N)` | LRU/LFU Cache, In-Memory File System, Stock Matching Engine, Rate Limiter |
| **Family 6: Gateway & Resilience** | Circuit breakers, retries, rate limiting, dispatch | API Aggregator, Multi-Channel Notification, Resilient HTTP Client |

---

### Family 1: Allocation & Concurrency Conflicts
- **The Core Tension:** Multiple users compete at the same time for limited slots. Common examples are parking spots, rooms, seats, and lockers.
- **Key Invariants:** Prevent double-booking at all costs. Make every slot hold atomic with a clear time-to-live (TTL).
- **GoF Patterns:** Use Strategy for allocation rules (Nearest vs. Best-Fit). Use Factory to create resource types cleanly.
- **Senior Concurrency:** Reach for Pessimistic Locking (`SELECT ... FOR UPDATE`) or Optimistic Concurrency (`RowVersion`). In memory, use key-based `SemaphoreSlim` locks.
- **Interview Talk-Track:** *"I will separate spot lookup from reservation. That way, I can swap allocation rules without risking double-booking."*
- **Edge Case & Curveball:** What happens if a user holds a seat and abandons checkout? Add a TTL reaper job that releases expired holds idempotently.
- **Hybrid Family Alert:** **Movie Ticket Booking** pairs Family 1 (seat holds) with **Family 2 (payments and refunds)**. Lock the seat first, then run the ledger charge with an idempotency key.
- **Representative Problems:** [Parking Lot](../01_Tier1_Highest_Priority/06_Parking_Lot.md), [Meeting Room Booking](../01_Tier1_Highest_Priority/01_Meeting_Room_Booking.md), [Movie Ticket Booking](../02_Tier2_Classic_LLD/09_Movie_Booking.md), [Amazon Locker](../02_Tier2_Classic_LLD/19_Amazon_Locker_System.md), [Hotel Management](../02_Tier2_Classic_LLD/22_Hotel_Management_System.md), [Library Management](../02_Tier2_Classic_LLD/20_Library_Management_System.md).

---

### Family 2: Financial & Immutable Ledgers
- **The Core Tension:** Money must never vanish, drift, or deadlock during multi-account updates. Every change needs a complete audit trail.
- **Key Invariants:** Enforce double-entry bookkeeping where debits equal credits. Never use floating-point math—always use `decimal`. Treat ledger rows as append-only.
- **GoF Patterns:** Use Command for atomic transfers. Use Strategy for split policies such as Equal, Exact, or Percent.
- **Senior Concurrency:** Sort Account IDs before locking to break circular deadlocks. Require an idempotency key on every write request.
- **Interview Talk-Track:** *"Balances are derived or updated alongside an immutable ledger. I will sort account locks by ID to eliminate deadlocks."*
- **Edge Case & Curveball:** What if the same transfer request retries after a network timeout? Deduplicate on the idempotency key and return the original receipt.
- **Hybrid Family Alert:** **Online Auction** blends Family 2 (escrow and balance holds) with **Family 3 (auction lifecycle states)**. Reject late bids cleanly once the state moves to `Closed`.
- **Representative Problems:** [Digital Wallet & Ledger](../04_Tier4_Senior_Backend/34_Digital_Wallet_Ledger.md), [Online Auction Engine](../04_Tier4_Senior_Backend/36_Online_Auction_System.md), [Splitwise](../02_Tier2_Classic_LLD/11_Splitwise.md), [Transactional KV Store](../04_Tier4_Senior_Backend/33_Transactional_Key_Value_Store.md).

---

### Family 3: Stateful Workflow & Transit Engines
- **The Core Tension:** An entity moves through strict lifecycle phases. Valid actions depend directly on its current state.
- **Key Invariants:** Reject invalid transitions immediately. Emit side effects only when a transition actually succeeds.
- **GoF Patterns:** Apply the **State Pattern** to isolate state-specific behavior. Pair it with Observer to notify downstream listeners on state change.
- **Senior Concurrency:** Guard transitions with atomic compare-and-swap checks. Make repeated transition triggers safe and idempotent.
- **Interview Talk-Track:** *"Instead of growing nested if-else blocks, each state will own its allowed actions. Invalid transitions will fail fast with explicit errors."*
- **Edge Case & Curveball:** What if two actors cancel and complete an order at the exact same millisecond? Only one compare-and-swap wins; the loser reads the new state and aborts.
- **Hybrid Family Alert:** **Ride-Hailing** mixes Family 3 (trip states) with **Family 1 (matching a single driver to one rider)**. Guard driver assignment atomically before moving the trip to `Accepted`.
- **Representative Problems:** [Elevator System](../02_Tier2_Classic_LLD/10_Elevator.md), [Vending Machine](../02_Tier2_Classic_LLD/12_Vending_Machine.md), [ATM System](../02_Tier2_Classic_LLD/21_ATM_System.md), [Task Management System](../02_Tier2_Classic_LLD/14_Task_Management_System.md), [Ride-Hailing System](../02_Tier2_Classic_LLD/15_Ride_Hailing_System.md), [Food Delivery](../02_Tier2_Classic_LLD/16_Food_Delivery_System.md), [Board Game Engine](../02_Tier2_Classic_LLD/18_Board_Game_Engine.md).

---

### Family 4: Event-Driven, Messaging & Buffering
- **The Core Tension:** Producers and consumers run at different speeds. The system must absorb spikes without losing data or crashing memory.
- **Key Invariants:** Guarantee at-least-once delivery. Bound every queue to apply backpressure and avoid out-of-memory failures.
- **GoF Patterns:** Combine Observer for fan-out, Factory for handler creation, and Chain of Responsibility for message middleware.
- **Senior Concurrency:** Use `System.Threading.Channels` (C#) or `asyncio.Queue` (Python) for lock-free pipelines. Pair database writes with the Transactional Outbox Pattern.
- **Interview Talk-Track:** *"I will place a bounded queue between producers and workers. When it fills up, backpressure protects memory while consumers stay idempotent."*
- **Edge Case & Curveball:** What if a poison message crashes the consumer repeatedly? Move it to a dead-letter queue after a bounded retry count.
- **Hybrid Family Alert:** **Notification System** combines Family 4 (async buffering) with **Family 6 (multi-channel dispatch and retries)**. Buffer incoming alerts in a queue, then send them through resilient channel adapters.
- **Representative Problems:** [Pub/Sub Message Queue](../04_Tier4_Senior_Backend/32_Pub_Sub.md), [Generic Message Processor](../01_Tier1_Highest_Priority/02_Generic_Message_Processor.md), [DDD + Outbox Pattern](../01_Tier1_Highest_Priority/04_DDD_CQRS_AzureServiceBus.md), [Logger](../02_Tier2_Classic_LLD/13_Logger.md).

---

### Family 5: High-Performance In-Memory Data Structures
- **The Core Tension:** Reads and writes must finish in sub-millisecond time. Heavy multi-threading makes naive locking unacceptable.
- **Key Invariants:** Maintain `O(1)` or `O(log N)` time per operation. Keep internal pointers and hierarchies strictly consistent.
- **GoF Patterns:** Use Composite for tree structures, Iterator for traversal, Decorator for cross-cutting hooks, and Tries or Priority Queues for indexing.
- **Senior Concurrency:** Use `ReaderWriterLockSlim` for read-heavy workloads. Pair `ConcurrentDictionary` with custom `IComparer` rules on `SortedSet` when ordering matters.
- **Interview Talk-Track:** *"First I will guarantee the exact Big-O invariant in single-threaded code. Then I will choose the narrowest lock that protects those coupled structures."*
- **Edge Case & Curveball:** What if two threads evict and read the same cache key simultaneously? Update the map and doubly linked list together inside one short critical section.
- **Hybrid Family Alert:** **Rate Limiter** combines Family 5 (token bucket or sliding-window counters) with **Family 6 (gateway protection)**. Keep the per-key state compact in memory, and return fast fail-open or fail-closed decisions.
- **Representative Problems:** [LRU & LFU Cache Mastery](../03_Tier3_DSA_Screening/26_LRU_and_LFU_Cache.md), [In-Memory File System](../02_Tier2_Classic_LLD/17_In_Memory_File_System.md), [Stock Matching Engine](../04_Tier4_Senior_Backend/35_Stock_Exchange_Matching_Engine.md), [Rate Limiter](../04_Tier4_Senior_Backend/31_Rate_Limiter.md).

---

### Family 6: Gateway, Resilience & Multi-Channel Dispatch
- **The Core Tension:** External dependencies can stall or fail unexpectedly. One slow partner must never take down your entire thread pool.
- **Key Invariants:** Open circuit breakers quickly to stop hammering dead services. Enforce strict per-call timeouts to bound latency.
- **GoF Patterns:** Use Adapter to normalize third-party APIs. Wrap calls with Decorator for retries, caching, or logging, and use Strategy for channel selection.
- **Senior Concurrency:** Coordinate parallel calls with `Task.WhenAll` and reuse sockets via `HttpClientFactory`. Apply Polly policies and bounded token leasing.
- **Interview Talk-Track:** *"I will isolate every external dependency behind a thin adapter. Then I can layer timeouts, retries, and circuit breakers cleanly via decorators."*
- **Edge Case & Curveball:** What if retries amplify traffic during a partial outage? Add exponential backoff with jitter and cap total retry budgets.
- **Hybrid Family Alert:** **Resilient API Aggregator** pairs Family 6 (timeouts and circuit breakers) with **Family 5 (short-lived response caching)**. Serve stale cached data when a downstream circuit opens.
- **Representative Problems:** [Resilient API Aggregator](../01_Tier1_Highest_Priority/05_Resilient_API_Aggregator.md), [Notification System](../01_Tier1_Highest_Priority/08_Notification_System.md), [URL Shortener (TinyURL)](../04_Tier4_Senior_Backend/37_URL_Shortener.md).

---

## ⚡ 2. The 60-Second Problem Classifier Decision Flow

When you hear a new prompt, run through these six triage questions in order to classify the problem within the first minute:

1. **Is money, credit, or a shared balance moving between parties?**
   - **Yes:** Route to **Family 2 (Financial & Ledgers)**. Prioritize `decimal` precision, double-entry records, and deadlock-free lock ordering.
2. **Are multiple users competing for physical or virtual slots that cannot overlap?**
   - **Yes:** Route to **Family 1 (Allocation & Concurrency)**. Prioritize atomic slot acquisition, TTL holds, and fine-grained locking.
3. **Does the core entity move through strict lifecycle phases (for example, `Requested -> Accepted -> Completed`)?**
   - **Yes:** Route to **Family 3 (Stateful Workflows)**. Prioritize the State pattern and atomic state-transition guards.
4. **Is the system ingesting async events, logs, or background jobs?**
   - **Yes:** Route to **Family 4 (Event-Driven & Buffering)**. Prioritize bounded queues, backpressure, and idempotent consumers.
5. **Does the prompt demand `O(1)` / `O(log N)` lookups, hierarchical trees, or an order book?**
   - **Yes:** Route to **Family 5 (In-Memory Data Structures)**. Prioritize hash maps paired with doubly linked lists, tries, or balanced trees under reader-writer locks.
6. **Are we fanning out to flaky external APIs or dispatching across Email, SMS, and Push?**
   - **Yes:** Route to **Family 6 (Gateway & Resilience)**. Prioritize adapters, decorators for retries/circuit breakers, and bounded timeouts.

---

## 🔄 3. The "V1 -> V2 -> V3 -> V4" Design Evolution Model

Interviewers do not expect a 500-line distributed design in the first 10 minutes. Jumping straight to V4 looks like memorized boilerplate.

High-scoring candidates use the **4-Stage Evolution**. Start with a clean, working baseline. Then upgrade the design as new scale or concurrency constraints arrive.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    subgraph V1["V1: Naive (Happy-Path)"]
        direction TB
        V1_1["Basic Entity Models<br/>(Public getters/setters)"]
        V1_2["Linear Scans O(N)<br/>Flat List(T)"]
        V1_3["Hardcoded Logic<br/>Single Class Coordination"]
    end

    subgraph V2["V2: Pattern Decoupling"]
        direction TB
        V2_1["Extract Interfaces<br/>(Strategy / Factory)"]
        V2_2["Open/Closed Principle<br/>Polymorphic Dispatch"]
        V2_3["Domain Encapsulation<br/>(Private setters, Invariants)"]
    end

    subgraph V3["V3: Algorithmic Scalability"]
        direction TB
        V3_1["O(1) Indexed Maps<br/>(Composite Keys)"]
        V3_2["Balanced Trees / Heaps<br/>(SortedSet, PriorityQueue)"]
        V3_3["O(log N) Sub-ms Lookups"]
    end

    subgraph V4["V4: Production Concurrency"]
        direction TB
        V4_1["Thread Safety<br/>(ConcurrentDictionary, CAS)"]
        V4_2["Fine-Grained Locks<br/>(Deadlock-Free Ordering)"]
        V4_3["Fault Tolerance<br/>(Result(T), Idempotency)"]
    end

    V1 -->|"Refactor for Extensibility"| V2
    V2 -->|"Optimize Data Structures"| V3
    V3 -->|"Harden for Multi-Threading"| V4
```

### ⏱️ When to Stop in a 45-Minute Round

Do not force full V4 code if time is running short. Use this quick pacing rule to stay in control:

| Clock Mark | Target Stage | Code vs. Talk Guidance |
| :--- | :--- | :--- |
| **Minutes 0–15** | **V1: Working Baseline** | Code clean entities and the happy path. Verify contracts and edge cases early. |
| **Minutes 15–28** | **V2: Pattern Decoupling** | Extract Strategy, State, or Factory interfaces. Prove your design is open for extension. |
| **Minutes 28–38** | **V3: `O(1)` / `O(log N)` Structures** | Code indexed maps or heaps only where scale hurts. Otherwise, state the Big-O swap verbally. |
| **Minutes 38–45** | **V4: Concurrency & Faults** | Guard the single hottest critical section in code. Discuss distributed locks and retries verbally. |

> [!TIP]
> **Avoid Over-Coding Trap:** If you reach minute 38 with clean V2 code, stop refactoring minor helpers. Verbally walk through V3 indexing and V4 lock striping to collect senior credit without leaving broken code.

---

### Concrete Code Walkthrough: Allocation Engine Evolution (V1 -> V4)

Let us evolve a **Parking Lot Allocation Engine** across all four stages. We start single-threaded and naive, then reach an `O(1)` thread-safe design in both **C#** and **Python**.

#### Stage V1: Naive Working Baseline
Start with a simple linear scan over a flat collection to prove the core happy path works before optimizing:

```csharp
// V1 (C#): Simple working list with O(N) linear scan
public class NaiveParkingLot
{
    private readonly List<ParkingSpot> _spots = new();

    public ParkingSpot? Park(Vehicle vehicle)
    {
        // Linear scan is acceptable in V1 to validate basic matching rules first
        var spot = _spots.FirstOrDefault(s => !s.IsOccupied && s.Size >= vehicle.Size);
        if (spot != null) spot.MarkOccupied();
        return spot;
    }
}
```

```python
# V1 (Python): Simple working list with O(N) linear scan
class NaiveParkingLot:
    def __init__(self, spots: list["ParkingSpot"]) -> None:
        self._spots = spots

    def park(self, vehicle: "Vehicle") -> "ParkingSpot | None":
        # Linear scan validates the core matching rule before premature optimization
        for spot in self._spots:
            if not spot.is_occupied and spot.size >= vehicle.size:
                spot.mark_occupied()
                return spot
        return None
```

#### Stage V2: Pattern Decoupling & Invariant Protection
Hide the spot-selection rule behind a Strategy interface. Now you can add Nearest-to-Exit, Best-Fit, or VIP-First policies without editing the parking lot class.

```csharp
// V2 (C#): Decoupled via Strategy Pattern so allocation rules vary independently
public interface IParkingStrategy
{
    ParkingSpot? FindSpot(IEnumerable<ParkingSpot> spots, Vehicle vehicle);
}

public sealed class BestFitParkingStrategy : IParkingStrategy
{
    public ParkingSpot? FindSpot(IEnumerable<ParkingSpot> spots, Vehicle vehicle)
    {
        // Pick the smallest available spot that fits to preserve larger spots for bigger vehicles
        return spots
            .Where(s => !s.IsOccupied && s.Size >= vehicle.Size)
            .OrderBy(s => s.Size)
            .FirstOrDefault();
    }
}
```

```python
# V2 (Python): Decoupled via Strategy Pattern using abc.ABC
from abc import ABC, abstractmethod

class ParkingStrategy(ABC):
    @abstractmethod
    def find_spot(self, spots: list["ParkingSpot"], vehicle: "Vehicle") -> "ParkingSpot | None":
        ...

class BestFitParkingStrategy(ParkingStrategy):
    def find_spot(self, spots: list["ParkingSpot"], vehicle: "Vehicle") -> "ParkingSpot | None":
        # Pick the smallest available spot that fits to preserve larger spots
        candidates = [s for s in spots if not s.is_occupied and s.size >= vehicle.size]
        return min(candidates, key=lambda s: s.size, default=None)
```

#### Stage V3: Algorithmic Scalability (`O(1)` Bucketing)
Replace the `O(N)` scan with pre-indexed queues grouped by `SpotSize`. Now every spot acquisition and release runs in `O(1)` amortized time.

```csharp
// V3 (C#): O(1) Spot Lookups by SpotSize
public class ScalableParkingLot
{
    // Indexed by SpotSize so we never scan occupied spots during peak traffic
    private readonly Dictionary<SpotSize, Queue<ParkingSpot>> _availableBuckets = new();

    public ParkingSpot? AcquireSpot(SpotSize size)
    {
        if (_availableBuckets.TryGetValue(size, out var queue) && queue.TryDequeue(out var spot))
        {
            spot.MarkOccupied();
            return spot;
        }
        return null;
    }
}
```

```python
# V3 (Python): O(1) Spot Lookups using collections.deque per SpotSize
from collections import defaultdict, deque

class ScalableParkingLot:
    def __init__(self) -> None:
        # Pre-partitioned queues eliminate O(N) scans across occupied spots
        self._available_buckets: dict["SpotSize", deque["ParkingSpot"]] = defaultdict(deque)

    def acquire_spot(self, size: "SpotSize") -> "ParkingSpot | None":
        bucket = self._available_buckets.get(size)
        if bucket:
            spot = bucket.popleft()
            spot.mark_occupied()
            return spot
        return None
```

#### Stage V4: Complete Production Implementation (Concurrency & Fault Tolerance)
In V4, we combine `O(1)` bucketing with **fine-grained lock striping**—one lock per `SpotSize` bucket instead of a global lock. We also add **explicit `Result` error handling** and **idempotent release guards**. Together, these changes ensure two concurrent threads can never double-book or corrupt a spot.

##### Complete C# (.NET 8/9) Implementation

```csharp
using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Threading;
using System.Threading.Tasks;

namespace ParkingLotEvolution;

public enum SpotSize
{
    Compact = 1,
    Regular = 2,
    Large = 3
}

public sealed record Vehicle(string LicensePlate, SpotSize Size);

public sealed record ParkingTicket(Guid TicketId, string SpotId, SpotSize AllocatedSize, DateTimeOffset IssuedAt);

public sealed class Result<T>
{
    public bool IsSuccess { get; }
    public T? Value { get; }
    public string? Error { get; }

    private Result(bool isSuccess, T? value, string? error)
    {
        IsSuccess = isSuccess;
        Value = value;
        Error = error;
    }

    public static Result<T> Success(T value) => new(true, value, null);
    public static Result<T> Failure(string error) => new(false, default, error);
}

public sealed class ParkingSpot
{
    public string Id { get; }
    public SpotSize Size { get; }
    public bool IsOccupied { get; private set; }

    public ParkingSpot(string id, SpotSize size)
    {
        if (string.IsNullOrWhiteSpace(id))
            throw new ArgumentException("Spot ID cannot be empty.", nameof(id));
        Id = id;
        Size = size;
    }

    // Encapsulated state transitions prevent external callers from corrupting occupancy invariants
    public void MarkOccupied()
    {
        if (IsOccupied)
            throw new InvalidOperationException($"Spot {Id} is already occupied.");
        IsOccupied = true;
    }

    public void MarkAvailable()
    {
        if (!IsOccupied)
            throw new InvalidOperationException($"Spot {Id} is already available.");
        IsOccupied = false;
    }
}

public sealed class ConcurrentParkingLot
{
    // O(1) available spot queues partitioned by size
    private readonly ConcurrentDictionary<SpotSize, ConcurrentQueue<ParkingSpot>> _buckets = new();
    // Fine-grained lock per SpotSize so Compact and Large vehicles never block each other
    private readonly ConcurrentDictionary<SpotSize, SemaphoreSlim> _sizeLocks = new();
    // Active tickets tracked for O(1) exit and double-release protection
    private readonly ConcurrentDictionary<Guid, ParkingSpot> _activeTickets = new();

    public ConcurrentParkingLot(IEnumerable<ParkingSpot> initialSpots)
    {
        ArgumentNullException.ThrowIfNull(initialSpots);

        foreach (SpotSize size in Enum.GetValues<SpotSize>())
        {
            _buckets[size] = new ConcurrentQueue<ParkingSpot>();
            _sizeLocks[size] = new SemaphoreSlim(1, 1);
        }

        foreach (var spot in initialSpots)
        {
            _buckets[spot.Size].Enqueue(spot);
        }
    }

    public async Task<Result<ParkingTicket>> ParkVehicleAsync(
        Vehicle vehicle,
        CancellationToken ct = default)
    {
        ArgumentNullException.ThrowIfNull(vehicle);

        // Best-fit search: try exact size first, then larger sizes so big vehicles aren't starved
        foreach (SpotSize candidateSize in Enum.GetValues<SpotSize>())
        {
            if (candidateSize < vehicle.Size) continue;

            var gateLock = _sizeLocks[candidateSize];
            await gateLock.WaitAsync(ct);
            try
            {
                if (_buckets[candidateSize].TryDequeue(out var spot))
                {
                    spot.MarkOccupied();
                    var ticket = new ParkingTicket(Guid.NewGuid(), spot.Id, candidateSize, DateTimeOffset.UtcNow);
                    _activeTickets[ticket.TicketId] = spot;
                    return Result<ParkingTicket>.Success(ticket);
                }
            }
            finally
            {
                gateLock.Release();
            }
        }

        return Result<ParkingTicket>.Failure($"No parking spots available for size {vehicle.Size}.");
    }

    public async Task<Result<string>> ReleaseSpotAsync(Guid ticketId, CancellationToken ct = default)
    {
        // Atomic removal guarantees two concurrent exit requests cannot double-enqueue the same spot
        if (!_activeTickets.TryRemove(ticketId, out var spot))
        {
            return Result<string>.Failure($"Ticket {ticketId} is invalid or already closed.");
        }

        var gateLock = _sizeLocks[spot.Size];
        await gateLock.WaitAsync(ct);
        try
        {
            spot.MarkAvailable();
            _buckets[spot.Size].Enqueue(spot);
            return Result<string>.Success(spot.Id);
        }
        finally
        {
            gateLock.Release();
        }
    }
}
```

##### Complete Python (3.11+) Implementation

```python
from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass
from datetime import datetime, timezone
from enum import IntEnum
import threading
from typing import Generic, TypeVar
import uuid

T = TypeVar("T")


class SpotSize(IntEnum):
    COMPACT = 1
    REGULAR = 2
    LARGE = 3


@dataclass(frozen=True)
class Vehicle:
    license_plate: str
    size: SpotSize


@dataclass(frozen=True)
class ParkingTicket:
    ticket_id: uuid.UUID
    spot_id: str
    allocated_size: SpotSize
    issued_at: datetime


@dataclass(frozen=True)
class Result(Generic[T]):
    is_success: bool
    value: T | None = None
    error: str | None = None

    @classmethod
    def success(cls, value: T) -> Result[T]:
        return cls(is_success=True, value=value)

    @classmethod
    def failure(cls, error: str) -> Result[T]:
        return cls(is_success=False, error=error)


class ParkingSpot:
    def __init__(self, spot_id: str, size: SpotSize) -> None:
        if not spot_id or not spot_id.strip():
            raise ValueError("Spot ID cannot be empty.")
        self.spot_id = spot_id
        self.size = size
        self._is_occupied = False

    @property
    def is_occupied(self) -> bool:
        return self._is_occupied

    # Encapsulated transitions prevent callers from mutating occupancy directly
    def mark_occupied(self) -> None:
        if self._is_occupied:
            raise RuntimeError(f"Spot {self.spot_id} is already occupied.")
        self._is_occupied = True

    def mark_available(self) -> None:
        if not self._is_occupied:
            raise RuntimeError(f"Spot {self.spot_id} is already available.")
        self._is_occupied = False


class ConcurrentParkingLot:
    def __init__(self, initial_spots: list[ParkingSpot]) -> None:
        # O(1) available queues partitioned by SpotSize
        self._buckets: dict[SpotSize, deque[ParkingSpot]] = defaultdict(deque)
        # Fine-grained lock per SpotSize avoids global contention across unrelated vehicle sizes
        self._size_locks: dict[SpotSize, threading.Lock] = {
            size: threading.Lock() for size in SpotSize
        }
        # Lock protecting active ticket lookup/removal so a ticket can only be closed once
        self._tickets_lock = threading.Lock()
        self._active_tickets: dict[uuid.UUID, ParkingSpot] = {}

        for spot in initial_spots:
            self._buckets[spot.size].append(spot)

    def park_vehicle(self, vehicle: Vehicle) -> Result[ParkingTicket]:
        # Best-fit search: try exact size first, then larger sizes
        for candidate_size in SpotSize:
            if candidate_size < vehicle.size:
                continue

            with self._size_locks[candidate_size]:
                bucket = self._buckets[candidate_size]
                if bucket:
                    spot = bucket.popleft()
                    spot.mark_occupied()
                    ticket = ParkingTicket(
                        ticket_id=uuid.uuid4(),
                        spot_id=spot.spot_id,
                        allocated_size=candidate_size,
                        issued_at=datetime.now(timezone.utc),
                    )
                    with self._tickets_lock:
                        self._active_tickets[ticket.ticket_id] = spot
                    return Result.success(ticket)

        return Result.failure(f"No parking spots available for size {vehicle.size.name}.")

    def release_spot(self, ticket_id: uuid.UUID) -> Result[str]:
        # Pop atomically under _tickets_lock so duplicate exit requests cannot double-release
        with self._tickets_lock:
            spot = self._active_tickets.pop(ticket_id, None)

        if spot is None:
            return Result.failure(f"Ticket {ticket_id} is invalid or already closed.")

        with self._size_locks[spot.size]:
            spot.mark_available()
            self._buckets[spot.size].append(spot)
            return Result.success(spot.spot_id)


if __name__ == "__main__":
    lot = ConcurrentParkingLot([
        ParkingSpot("C1", SpotSize.COMPACT),
        ParkingSpot("L1", SpotSize.LARGE),
    ])
    park_res = lot.park_vehicle(Vehicle("KA-01-1234", SpotSize.COMPACT))
    assert park_res.is_success and park_res.value is not None
    release_res = lot.release_spot(park_res.value.ticket_id)
    assert release_res.is_success and release_res.value == "C1"
```

---

## 🎯 4. Practical Script: How to Articulate the 4-Stage Evolution

When coding begins, lay out your roadmap in four short sentences:

> *"I will build this across four quick stages.*
> *In **V1**, I will model the core entities and prove the happy path works.*
> *In **V2**, I will extract variation points—like allocation or pricing rules—behind Strategy and Factory interfaces.*
> *In **V3**, I will replace linear scans with indexed `O(1)` lookups if scale requires it.*
> *In **V4**, I will lock down the hottest critical section with fine-grained concurrency and explicit `Result` errors.*
> *If we run low on time, I can cover V3 and V4 trade-offs verbally. Shall I start with V1?"*

This framing signals senior judgment right away. It takes charge of the clock and shows you can ship working code before optimizing.
