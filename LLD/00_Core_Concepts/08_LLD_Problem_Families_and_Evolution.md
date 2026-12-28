# 08. LLD Problem Families & Design Evolution (V1 -> V4)

One of the most powerful methodologies in Low-Level Design is recognizing that **there are no unique problems—only problem families**.

When an interviewer presents a seemingly novel problem (e.g. *"Design an electric vehicle charging station queue"* or *"Design a locker delivery kiosk"*), a senior engineer does not panic or design from scratch. Within 60 seconds, they map it to a **known Problem Family**, instantiate the standard design patterns for that family, and then evolve the solution from a baseline **V1 (Naive)** to **V4 (Senior Production)**.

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
- **The Core Tension:** Multiple concurrent users competing for a limited pool of resources (spots, rooms, seats, items, lockers).
- **Key Invariants:** No double-booking; atomic slot reservation with time-to-live (TTL).
- **GoF Patterns:** Strategy (Allocation algorithm: Nearest vs Best-Fit), Factory (Resource creation).
- **Senior Concurrency:** Pessimistic Locking (`SELECT ... FOR UPDATE`), Optimistic Concurrency (`RowVersion`), or Key-based In-Memory `SemaphoreSlim`.
- **Representative Problems:** [Parking Lot](../01_Tier1_Highest_Priority/06_Parking_Lot.md), [Meeting Room Booking](../01_Tier1_Highest_Priority/01_Meeting_Room_Booking.md), [Movie Ticket Booking](../02_Tier2_Classic_LLD/09_Movie_Booking.md), [Amazon Locker](../02_Tier2_Classic_LLD/19_Amazon_Locker_System.md), [Hotel Management](../02_Tier2_Classic_LLD/22_Hotel_Management_System.md), [Library Management](../02_Tier2_Classic_LLD/20_Library_Management_System.md).

---

### Family 2: Financial & Immutable Ledgers
- **The Core Tension:** Accurate monetary calculations, audit trails, and multi-resource balance updates without deadlocks.
- **Key Invariants:** Double-entry bookkeeping (Debits = Credits); no floating-point arithmetic (`decimal` only); immutable audit logs.
- **GoF Patterns:** Command (Atomic transactions), Strategy (Split calculations: Equal, Exact, Percent).
- **Senior Concurrency:** Consistent lock ordering (sorting Account IDs to prevent circular deadlocks), Idempotency Keys.
- **Representative Problems:** [Digital Wallet & Ledger](../04_Tier4_Senior_Backend/34_Digital_Wallet_Ledger.md), [Online Auction Engine](../04_Tier4_Senior_Backend/36_Online_Auction_System.md), [Splitwise](../02_Tier2_Classic_LLD/11_Splitwise.md), [Transactional KV Store](../04_Tier4_Senior_Backend/33_Transactional_Key_Value_Store.md).

---

### Family 3: Stateful Workflow & Transit Engines
- **The Core Tension:** An entity moves through rigid lifecycle states where valid actions depend strictly on the current state.
- **Key Invariants:** Invalid transitions rejected; side-effects emitted on state entry/exit.
- **GoF Patterns:** **State Pattern** (encapsulating state-specific behavior), Observer (notifying interested parties on state change).
- **Senior Concurrency:** State validation atomic compare-and-swap, state transition idempotency.
- **Representative Problems:** [Elevator System](../02_Tier2_Classic_LLD/10_Elevator.md), [Vending Machine](../02_Tier2_Classic_LLD/12_Vending_Machine.md), [ATM System](../02_Tier2_Classic_LLD/21_ATM_System.md), [Task Management System](../02_Tier2_Classic_LLD/14_Task_Management_System.md), [Ride-Hailing System](../02_Tier2_Classic_LLD/15_Ride_Hailing_System.md), [Food Delivery](../02_Tier2_Classic_LLD/16_Food_Delivery_System.md), [Board Game Engine](../02_Tier2_Classic_LLD/18_Board_Game_Engine.md).

---

### Family 4: Event-Driven, Messaging & Buffering
- **The Core Tension:** Decoupling producers from consumers while handling backpressure and avoiding data loss.
- **Key Invariants:** Guaranteed at-least-once delivery; backpressure bounds to prevent out-of-memory crashes.
- **GoF Patterns:** Observer, Factory, Chain of Responsibility.
- **Senior Concurrency:** Lock-free producer-consumer via `System.Threading.Channels` (C#) or `asyncio.Queue` (Python), Transactional Outbox Pattern with DB transactions.
- **Representative Problems:** [Pub/Sub Message Queue](../04_Tier4_Senior_Backend/32_Pub_Sub.md), [Generic Message Processor](../01_Tier1_Highest_Priority/02_Generic_Message_Processor.md), [DDD + Outbox Pattern](../01_Tier1_Highest_Priority/04_DDD_CQRS_AzureServiceBus.md), [Logger](../02_Tier2_Classic_LLD/13_Logger.md).

---

### Family 5: High-Performance In-Memory Data Structures
- **The Core Tension:** Sub-millisecond read/write latency under heavy multi-threading.
- **Key Invariants:** `O(1)` or `O(log N)` algorithmic operations; clean composite hierarchy.
- **GoF Patterns:** Composite, Iterator, Decorator, Trie, PriorityQueue.
- **Senior Concurrency:** `ReaderWriterLockSlim` (multi-reader single-writer), `ConcurrentDictionary`, custom `IComparer` on Red-Black trees (`SortedSet`).
- **Representative Problems:** [LRU & LFU Cache Mastery](../03_Tier3_DSA_Screening/26_LRU_and_LFU_Cache.md), [In-Memory File System](../02_Tier2_Classic_LLD/17_In_Memory_File_System.md), [Stock Matching Engine](../04_Tier4_Senior_Backend/35_Stock_Exchange_Matching_Engine.md), [Rate Limiter](../04_Tier4_Senior_Backend/31_Rate_Limiter.md).

---

### Family 6: Gateway, Resilience & Multi-Channel Dispatch
- **The Core Tension:** Handling slow or failing third-party dependencies without cascading outages.
- **Key Invariants:** Circuit breakers prevent hammering dead services; timeouts protect thread pools.
- **GoF Patterns:** Adapter (normalizing external APIs), Decorator (transparently adding Retry/Logging/Cache), Strategy (Channel dispatch).
- **Senior Concurrency:** `Task.WhenAll`, `HttpClientFactory`, Polly Policies, Token leasing.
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

In elite tech interviews (Google, Meta, Uber, Amazon), the interviewer does not expect a candidate to spit out a 500-line multi-threaded distributed architecture in the first 10 minutes. Doing so signals rehearsed memorization.

Instead, the highest-scoring candidates follow the **4-Stage Evolution**, intentionally starting with a working baseline and systematically evolving it as requirements and scale constraints are introduced:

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

---

### Concrete Code Walkthrough: Allocation Engine Evolution (V1 -> V4)

To see how this works in practice, let us evolve a **Parking Lot Allocation Engine** from a naive single-threaded prototype to a thread-safe, `O(1)` production design in both **C#** and **Python**.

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
Isolate the spot-selection rule behind a Strategy interface so new policies (Nearest-to-Exit, Best-Fit, VIP-First) can be added without modifying the parking lot class:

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
Replace the `O(N)` scan with pre-indexed queues grouped by `SpotSize` so every spot acquisition and release runs in `O(1)` amortized time:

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
In the final stage, we combine `O(1)` bucketing with **fine-grained lock striping** (one lock per `SpotSize` bucket instead of a global lock), **explicit `Result` error handling**, and **idempotent release guards** so two concurrent threads can never double-book or corrupt a spot.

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

## 🎯 4. Practical Script: How to Articulate the 4-Stage Evolution to the Interviewer

When starting the coding phase, verbally lay out your roadmap:

> *"I will structure our implementation across 4 progressive stages:*
> *First, in **V1**, I will establish the clean domain entities and verify the core happy path.*
> *Next, in **V2**, I will isolate variation points—like allocation and pricing rules—using the Strategy and Factory patterns to keep our design compliant with the Open/Closed Principle.*
> *In **V3**, we'll optimize the data structures from linear scans to indexed O(1) lookups to ensure algorithmic efficiency.*
> *Finally, in **V4**, we'll harden the system for high-concurrency production by introducing fine-grained thread synchronization, deadlock-free lock ordering, and the Result pattern for error handling.*
> *Shall we start with V1?"*

This proactive framing instantly signals senior engineering maturity, takes command of the interview pacing, and reassures the interviewer that you have a comprehensive mastery of the problem.
