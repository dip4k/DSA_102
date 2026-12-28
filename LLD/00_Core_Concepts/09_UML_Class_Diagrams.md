# Layer 1: UML Class Diagrams & Visual Modeling

UML class diagrams are the universal language of Low-Level Design (LLD) interviews. In a 45-minute Object-Oriented Design (OOD) round—or when authoring an engineering design spec—you need to read and sketch clean, unambiguous class diagrams within minutes.

> [!TIP]
> **Senior Interview Rule:** Spend the first 5 to 8 minutes sketching your core domain model and relationships *before* writing a single line of code. Interviewers reward candidates who establish ownership boundaries, interfaces, and concurrency locks visually upfront instead of coding themselves into a corner.

---

## 1. Class Box Notation, Visibility & Stereotypes

A UML class diagram is not just a pretty picture; it is a **contractual blueprint** of your system's memory layout, encapsulation boundaries, and extension points.

```mermaid
classDiagram
    class ParkingSpot {
        -Guid _id
        #SpotSize _size
        ~bool _isReservedForMaintenance
        +bool IsOccupied
        +Park(vehicle: Vehicle) bool
        +Vacate() void
        -ValidateCompatibility(vehicle: Vehicle) bool
    }
```

Every UML class box has three horizontal compartments from top to bottom:
1. **Top Compartment — Type Name & Stereotype:** The class or interface name. Concrete classes stand alone, while abstractions carry a stereotype label such as `<<interface>>` or `<<abstract>>`.
2. **Middle Compartment — Attributes (Fields & Properties):** Data owned by the object, written as `visibility name: type`.
3. **Bottom Compartment — Operations (Methods):** Behavior exposed by the object, written as `visibility name(param: type): returnType`.

### Why Visibility Modifiers Matter in Production

Visibility symbols are not cosmetic—they enforce **encapsulation**, which is how you protect an object's invariants from accidental corruption by callers. If a `ParkingSpot`'s `IsOccupied` flag were publicly writable (`+set`), any external service could flip it without updating the assigned `Vehicle` or releasing a lock. Keeping internal state private (`-`) and exposing controlled state transitions (`+Park()`, `+Vacate()`) guarantees that invariants hold under both single-threaded and multi-threaded access.

| Symbol | Visibility | C# Equivalent | Python Equivalent | Architectural Purpose |
| :---: | :--- | :--- | :--- | :--- |
| `+` | **Public** | `public` | `def method(self):` | Forms the stable API contract that external callers and unit tests depend on. |
| `-` | **Private** | `private` | `self._field` / `self.__field` | Hides internal state and locks (`_syncLock`) so callers cannot bypass invariants. |
| `#` | **Protected** | `protected` | `_protected_method(self)` | Exposes extension hooks exclusively to subclasses in a template-method hierarchy. |
| `~` | **Package / Internal** | `internal` | Module-level (`_helper`) | Restricts helper types or factory hooks to the same assembly or module boundary. |

### Why UML Stereotypes Signal Seniority

Stereotypes tell an interviewer *how* a type behaves in memory and polymorphism before you write any code:
- **`<<interface>>`:** A pure behavioral contract (C# `interface`, Python `Protocol` or `ABC`) with zero mutable state. Using interfaces decouples orchestration services from concrete implementations, making unit testing with mocks trivial.
- **`<<abstract>>`:** A partial base class that shares common state or template logic while forcing subclasses to implement specific steps.
- **`<<enum>>`:** A closed, compile-time-safe set of discrete constants (e.g., `SpotSize.Compact`, `SpotSize.Large`), eliminating fragile magic strings.
- **`<<record>>`:** An immutable value object (C# `record`, Python `@dataclass(frozen=True)`) compared by value rather than reference—ideal for `Money`, `Coordinates`, or `ParkingTicket` snapshots that can be safely shared across threads without locks.

---

## 2. Relationship Arrows & Why They Matter

Choosing the wrong arrow in a UML diagram is one of the fastest ways to signal a gap in object-oriented thinking. Each arrow communicates **lifecycle ownership**, **garbage-collection/database impact**, and **testability**.

| Relationship | Visual Style | Mermaid Syntax | Meaning & Example | Production & Testing Impact |
| :--- | :--- | :--- | :--- | :--- |
| **Inheritance** | Solid line, hollow triangle | `<\|--` | **is-a:** `ElectricCar` extends `Vehicle` | Tightly couples child to parent. Prefer shallow hierarchies (1–2 levels max). |
| **Realization** | Dashed line, hollow triangle | `<\|..` | **implements:** `BestFitStrategy` implements `IParkingStrategy` | Enables polymorphism and Dependency Injection; swap real implementations for fakes in tests. |
| **Composition** | Solid line, filled diamond | `*--` | **owns-a (strict):** `ParkingLot` owns `ParkingSpot` | **Shared lifetime:** Parent creates and destroys child. Deleting parent triggers GC / DB cascade delete. |
| **Aggregation** | Solid line, hollow diamond | `o--` | **has-a (shared):** `Department` has `Employee` | **Independent lifetime:** Child is injected from outside and survives if the parent is destroyed. |
| **Association** | Solid line, open arrow | `-->` | **knows-a:** `ParkingLot` holds `IParkingStrategy` | Long-lived field reference (`private readonly`). Arrow points *from* holder *to* target. |
| **Dependency** | Dashed line, open arrow | `..>` | **uses transiently:** `ParkingLot` generates `ParkingTicket` | Short-lived parameter, local variable, or return value. No field stored on the class. |

### Composition (`*--`) vs. Aggregation (`o--`) vs. Association (`-->`)

In an interview, explicitly state *why* you chose Composition over Aggregation:
- **Use Composition (`*--`)** when the child cannot meaningfully exist without the parent. For example, a `ParkingSpot` belongs exclusively to one `ParkingLot`—if the lot is demolished, its spots cease to exist. In code, `ParkingLot` constructs or strictly owns the lifecycle of its `ParkingSpot` collection.
- **Use Aggregation (`o--`)** when the parent groups objects that are created elsewhere and have independent lifecycles. For example, a `ParkingSpot` may temporarily hold a reference to a `Vehicle`, or a `Department` may contain `Employee` objects. If the `Department` is dissolved, the `Employee` records still exist in the company directory.
- **Use Association (`-->`)** when Class A holds a long-lived reference to Class B (such as a `ParkingLot` storing an `IParkingStrategy` field via constructor injection) without owning B's entire lifecycle.
- **Use Dependency (`..>`)** when Class A merely accepts or returns Class B inside a method (for example, `ParkVehicleAsync` returns a `ParkingTicket`, or a service uses a `ILogger` parameter) without keeping a permanent reference.

### Multiplicity (Cardinality) Notation

Always annotate both ends of structural relationships so scale and nullability assumptions are crystal clear:

| Label | Meaning | Concrete Example |
| :---: | :--- | :--- |
| `"1"` | Exactly one (non-null) | Every `ParkingTicket` references exactly `1` `ParkingSpot`. |
| `"0..1"` | Zero or one (nullable/optional) | A `ParkingSpot` holds `0..1` `Vehicle` at any moment. |
| `"*"` or `"0..*"` | Zero or more | A `Customer` has `0..*` historical `ParkingTicket` records. |
| `"1..*"` | One or more (non-empty) | A `ParkingLot` must contain `1..*` `ParkingSpot` instances. |

---

## 3. Architectural Evolution & Core Problem Templates

Senior candidates do not magically draw a final, pattern-heavy diagram on the first stroke. Instead, they **evolve** the design in three deliberate stages:
1. **Stage 1 — Naive MVP:** Start with the core domain entities (`ParkingLot`, `ParkingSpot`, `Vehicle`) and put the selection logic directly inside `ParkingLot`.
2. **Stage 2 — Domain Contracts & Patterns (SOLID 'I' & 'O'):** Spot what will change tomorrow (e.g., spot-allocation rules, pricing, or state transitions) and extract an `<<interface>>` (`IParkingStrategy`, `IVendingState`) so new rules can be added without modifying the orchestrator.
3. **Stage 3 — Concurrency & Production Hardening:** Add thread-safety primitives (`SemaphoreSlim`, `ConcurrentDictionary`, `threading.Lock`) and immutable value objects (`<<record>>` like `Money` or `ParkingTicket`) so concurrent requests cannot double-allocate a spot or corrupt a balance.

```mermaid
flowchart LR
    S1["1. Naive MVP<br/>Concrete classes only"] --> S2["2. Domain Contracts<br/>Extract interfaces & patterns"]
    S2 --> S3["3. Concurrency Hardening<br/>Locks, immutable records & guards"]

    style S1 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style S2 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style S3 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

Below are three reusable Mermaid `classDiagram` templates for the most common FAANG LLD problem families, along with how each handles **extensibility curveballs**.

---

### Template 1: Allocation & Concurrency (Parking Lot / Meeting Rooms)

```mermaid
classDiagram
    class ParkingLot {
        -string _id
        -ConcurrentDictionary~SpotSize, List~ParkingSpot~~ _buckets
        -ConcurrentDictionary~Guid, ParkingTicket~ _activeTickets
        -IParkingStrategy _strategy
        -SemaphoreSlim _allocationLock
        +ParkVehicleAsync(vehicle: Vehicle) Task~ParkingTicket?~
        +VacateSpotAsync(ticketId: Guid) Task~decimal~
    }

    class IParkingStrategy {
        <<interface>>
        +FindSpot(spots: IReadOnlyList~ParkingSpot~, vehicle: Vehicle) ParkingSpot?
    }

    class NearestFirstStrategy {
        +FindSpot(spots: IReadOnlyList~ParkingSpot~, vehicle: Vehicle) ParkingSpot?
    }

    class BestFitStrategy {
        +FindSpot(spots: IReadOnlyList~ParkingSpot~, vehicle: Vehicle) ParkingSpot?
    }

    class ParkingSpot {
        +Guid Id
        +SpotSize Size
        +bool IsOccupied
        -Vehicle? _currentVehicle
        +TryPark(vehicle: Vehicle) bool
        +Vacate() void
    }

    class ParkingTicket {
        <<record>>
        +Guid Id
        +Guid SpotId
        +string LicensePlate
        +DateTimeOffset IssuedAt
    }

    class Vehicle {
        <<record>>
        +string LicensePlate
        +SpotSize RequiredSize
    }

    ParkingLot "1" *-- "1..*" ParkingSpot : owns
    ParkingLot "1" --> "1" IParkingStrategy : delegates to
    IParkingStrategy <|.. NearestFirstStrategy : implements
    IParkingStrategy <|.. BestFitStrategy : implements
    ParkingLot ..> ParkingTicket : generates
    ParkingSpot "0..1" o-- "0..1" Vehicle : holds
```

**Extensibility Curveballs (Open/Closed Principle in Action):**
- **Curveball 1 — "What if we need VIP or EV-charging spots tomorrow?"** Add a `SpotType` capability check or a new `EvPriorityStrategy : IParkingStrategy` without touching a single line inside `ParkingLot.ParkVehicleAsync`.
- **Curveball 2 — "What if we switch from flat hourly pricing to dynamic surge pricing?"** Inject an `IPricingStrategy` into `ParkingLot` alongside `IParkingStrategy`—keep `ParkingLot` focused strictly on coordination, not tariff math.

---

### Template 2: Financial & Double-Entry Ledger (Digital Wallet)

```mermaid
classDiagram
    class WalletAccount {
        +Guid AccountId
        +Money Balance
        +SemaphoreSlim SyncLock
        +Debit(amount: Money) void
        +Credit(amount: Money) void
    }

    class LedgerEntry {
        <<record>>
        +Guid EntryId
        +Guid TransactionId
        +Guid AccountId
        +EntryType Type
        +Money Amount
        +DateTimeOffset Timestamp
    }

    class TransactionCoordinator {
        -ILedgerRepository _ledgerRepo
        +TransferFundsAsync(sourceId: Guid, targetId: Guid, amount: Money) Task~bool~
    }

    class ILedgerRepository {
        <<interface>>
        +AppendAsync(entries: IReadOnlyList~LedgerEntry~) Task
    }

    class Money {
        <<record>>
        +decimal Amount
        +string Currency
        +Add(other: Money) Money
        +Subtract(other: Money) Money
    }

    TransactionCoordinator "1" --> "1" ILedgerRepository : persists via
    TransactionCoordinator ..> WalletAccount : locks in ID order
    TransactionCoordinator ..> LedgerEntry : appends
    WalletAccount "1" *-- "1" Money : holds
    LedgerEntry "1" *-- "1" Money : records
```

**Extensibility Curveballs (Open/Closed Principle in Action):**
- **Curveball 1 — "How do you prevent deadlocks when A transfers to B while B transfers to A?"** `TransactionCoordinator` always acquires `WalletAccount.SyncLock` in deterministic `AccountId` order (smaller `Guid` first, larger `Guid` second).
- **Curveball 2 — "What if we add multi-currency FX conversion or idempotency keys?"** Introduce an `IFxRateProvider` dependency on `TransactionCoordinator` and an idempotency check inside `ILedgerRepository.AppendAsync`, leaving `WalletAccount` and `Money` untouched.

---

### Template 3: Stateful Workflow Engine (Vending Machine / ATM)

```mermaid
classDiagram
    class VendingMachineContext {
        -IVendingState _currentState
        -decimal _collectedMoney
        +TransitionTo(newState: IVendingState) void
        +InsertCoin(amount: decimal) void
        +SelectProduct(code: string) void
        +Dispense() void
        +Refund() void
    }

    class IVendingState {
        <<interface>>
        +InsertCoin(context: VendingMachineContext, amount: decimal) void
        +SelectProduct(context: VendingMachineContext, code: string) void
        +Dispense(context: VendingMachineContext) void
        +Refund(context: VendingMachineContext) void
    }

    class IdleState {
        +InsertCoin(context: VendingMachineContext, amount: decimal) void
    }

    class HasMoneyState {
        +SelectProduct(context: VendingMachineContext, code: string) void
        +Refund(context: VendingMachineContext) void
    }

    class DispensingState {
        +Dispense(context: VendingMachineContext) void
    }

    VendingMachineContext "1" --> "1" IVendingState : delegates to
    IVendingState <|.. IdleState : implements
    IVendingState <|.. HasMoneyState : implements
    IVendingState <|.. DispensingState : implements
```

**Extensibility Curveballs (Open/Closed Principle in Action):**
- **Curveball 1 — "What if we add a `MaintenanceState` or `OutOfStockState`?"** Create a new class implementing `IVendingState` and update only the transition edge that enters it—no giant `switch (state)` blocks scattered across the codebase.
- **Curveball 2 — "What if we support contactless tap-to-pay alongside coins?"** Abstract payment intake behind an `IPaymentMethod` interface or add an `AuthorizingPaymentState` that transitions directly to `DispensingState` once approved.

---

## 4. Whiteboard Speed Modeling Blueprint (With End-to-End Walkthrough)

When the interviewer gives you an open-ended prompt, use this 6-step protocol to move cleanly from ambiguous requirements to extensible, thread-safe code:

1. **Scope & NFRs:** Lock in 3–4 core use cases and ask about concurrency, scale, and persistence.
2. **Extract Nouns & Verbs:** Turn nouns into candidate classes/records and verbs into service/entity methods.
3. **Classify Ownership & Multiplicity:** Decide `*--` (strict ownership) vs. `o--` (shared) vs. `-->` (association) and label `1`, `0..1`, `1..*`.
4. **Extract Variance & Add Concurrency:** Isolate changing business rules behind `<<interface>>` and place locks at the narrowest safe boundary.
5. **Translate to Code:** Map each UML box directly to classes, interfaces, and fields.
6. **Run an Extensibility Drill:** Stress-test the design against a realistic "What if we add X tomorrow?" follow-up.

### Concrete Mini-Walkthrough: Meeting Room Scheduler

Let's walk through all 6 steps on a classic 20-minute prompt: *"Design an in-memory Meeting Room Scheduler for an office."*

- **Step 1 — Scope & NFRs:**
  - *Functional:* Book an available room for a `[Start, End)` time range, cancel a booking, and list bookings for a room.
  - *Non-Functional:* Multiple employees may try to book the same room concurrently; prevent double-booking in memory without blocking unrelated rooms.
- **Step 2 — Noun & Verb Extraction:**
  - *Nouns:* `MeetingScheduler` (orchestrator), `MeetingRoom` (entity), `TimeSlot` (value object `<<record>>`), `Booking` (entity/record), `IRoomSelectionStrategy` (interface).
  - *Verbs:* `BookRoom(capacity, slot)`, `CancelBooking(bookingId)`, `ConflictsWith(otherSlot)`.
- **Step 3 & 4 — Class Model, Patterns & Concurrency:**
  - `MeetingScheduler` owns `1..*` `MeetingRoom` instances (`*--`), delegates room picking to `IRoomSelectionStrategy` (`-->`), and each `MeetingRoom` owns its own `SemaphoreSlim` / `threading.Lock` so booking Room A never blocks Room B.

```mermaid
classDiagram
    class MeetingScheduler {
        -IReadOnlyList~MeetingRoom~ _rooms
        -IRoomSelectionStrategy _strategy
        +BookRoom(minCapacity: int, slot: TimeSlot) Booking?
        +CancelBooking(bookingId: Guid) bool
    }

    class IRoomSelectionStrategy {
        <<interface>>
        +SelectRoom(candidates: IReadOnlyList~MeetingRoom~, minCapacity: int, slot: TimeSlot) MeetingRoom?
    }

    class SmallestFitRoomStrategy {
        +SelectRoom(candidates: IReadOnlyList~MeetingRoom~, minCapacity: int, slot: TimeSlot) MeetingRoom?
    }

    class MeetingRoom {
        +Guid Id
        +int Capacity
        -SemaphoreSlim _roomLock
        -List~Booking~ _bookings
        +TryBook(slot: TimeSlot) Booking?
    }

    class TimeSlot {
        <<record>>
        +DateTimeOffset Start
        +DateTimeOffset End
        +Overlaps(other: TimeSlot) bool
    }

    MeetingScheduler "1" *-- "1..*" MeetingRoom : owns
    MeetingScheduler "1" --> "1" IRoomSelectionStrategy : delegates to
    IRoomSelectionStrategy <|.. SmallestFitRoomStrategy : implements
    MeetingRoom ..> TimeSlot : checks overlap
```

- **Step 5 — Code Translation:**
  - Each `-` attribute becomes a `private readonly` field in C# (or `self._field` in Python), `<<record>>` becomes `public sealed record TimeSlot(...)` (or `@dataclass(frozen=True)`), and `TryBook` acquires `_roomLock` before checking `Overlaps` and appending the `Booking`.
- **Step 6 — Extensibility & Edge-Case Drill:**
  - *Edge Case:* Back-to-back bookings `[10:00, 11:00)` and `[11:00, 12:00)` must **not** conflict (`a.Start < b.End && b.Start < a.End` handles half-open intervals cleanly).
  - *Curveball ("What if we add a 15-minute cleaning buffer between meetings?"):* Implement a `BufferedRoomStrategy` or pass a `TimeSpan buffer` into `TimeSlot.OverlapsWithBuffer(...)` without changing `MeetingScheduler`.

---

## 5. Complete Dual-Language Implementation (Template 1: Parking Lot)

Below is the complete, runnable, thread-safe implementation of **Template 1 (`ParkingLot`)** in both **C# (.NET 8/9)** and **Python (3.11+)**. Notice how every UML visibility symbol (`-`, `+`), relationship (`*--`, `-->`, `<|..`, `..>`, `o--`), and stereotype (`<<interface>>`, `<<record>>`, `<<enum>>`) maps directly to idiomatic code.

### C# (.NET 8/9) Implementation

```csharp
using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;

namespace ParkingLotDesign;

// UML <<enum>>: Closed set of sizes prevents invalid magic strings.
public enum SpotSize
{
    Compact = 1,
    Regular = 2,
    Large = 3
}

// UML <<record>>: Immutable value object; safe to pass across threads without locks.
public sealed record Vehicle(string LicensePlate, SpotSize RequiredSize);

// UML <<record>>: Returned transiently by ParkingLot (Dependency: ..>).
public sealed record ParkingTicket(
    Guid Id,
    Guid SpotId,
    string LicensePlate,
    DateTimeOffset IssuedAt);

// UML <<interface>>: Decouples spot-selection policy from ParkingLot (OCP).
public interface IParkingStrategy
{
    ParkingSpot? FindSpot(IReadOnlyList<ParkingSpot> spots, Vehicle vehicle);
}

// UML Realization (<|..): Picks the first available spot that fits.
public sealed class NearestFirstStrategy : IParkingStrategy
{
    public ParkingSpot? FindSpot(IReadOnlyList<ParkingSpot> spots, Vehicle vehicle)
    {
        foreach (var spot in spots)
        {
            if (!spot.IsOccupied && spot.Size >= vehicle.RequiredSize)
            {
                return spot;
            }
        }
        return null;
    }
}

// UML Realization (<|..): Picks the smallest available spot that fits (minimizes waste).
public sealed class BestFitStrategy : IParkingStrategy
{
    public ParkingSpot? FindSpot(IReadOnlyList<ParkingSpot> spots, Vehicle vehicle)
    {
        ParkingSpot? best = null;
        foreach (var spot in spots)
        {
            if (!spot.IsOccupied && spot.Size >= vehicle.RequiredSize)
            {
                if (best is null || spot.Size < best.Size)
                {
                    best = spot;
                }
            }
        }
        return best;
    }
}

public sealed class ParkingSpot
{
    // UML '+' public properties; setters are private to protect invariants.
    public Guid Id { get; }
    public SpotSize Size { get; }

    // UML '-' private field: external callers cannot mutate vehicle reference directly.
    // UML Aggregation (o--): Vehicle exists independently of the ParkingSpot.
    private Vehicle? _currentVehicle;

    public bool IsOccupied => _currentVehicle is not null;

    public ParkingSpot(Guid id, SpotSize size)
    {
        Id = id;
        Size = size;
    }

    public bool TryPark(Vehicle vehicle)
    {
        if (IsOccupied || vehicle.RequiredSize > Size)
        {
            return false;
        }
        _currentVehicle = vehicle;
        return true;
    }

    public void Vacate()
    {
        _currentVehicle = null;
    }
}

public sealed class ParkingLot : IDisposable
{
    // UML '-' private fields: encapsulated state and concurrency primitives.
    private readonly string _id;

    // UML Composition (*--): ParkingLot owns the lifecycle of all ParkingSpot instances.
    private readonly List<ParkingSpot> _spots;
    private readonly ConcurrentDictionary<Guid, ParkingTicket> _activeTickets = new();

    // UML Association (-->): Long-lived injected strategy reference.
    private readonly IParkingStrategy _strategy;

    // Invariant guard: ensures FindSpot + TryPark happen atomically across async callers.
    private readonly SemaphoreSlim _allocationLock = new(1, 1);

    public ParkingLot(string id, IEnumerable<ParkingSpot> spots, IParkingStrategy strategy)
    {
        _id = string.IsNullOrWhiteSpace(id)
            ? throw new ArgumentException("Lot ID is required.", nameof(id))
            : id;
        _spots = spots?.ToList() ?? throw new ArgumentNullException(nameof(spots));
        if (_spots.Count == 0)
        {
            throw new ArgumentException("ParkingLot must own at least one spot.", nameof(spots));
        }
        _strategy = strategy ?? throw new ArgumentNullException(nameof(strategy));
    }

    public async Task<ParkingTicket?> ParkVehicleAsync(
        Vehicle vehicle,
        CancellationToken ct = default)
    {
        ArgumentNullException.ThrowIfNull(vehicle);

        await _allocationLock.WaitAsync(ct).ConfigureAwait(false);
        try
        {
            // Strategy runs inside the lock so two threads cannot pick the same spot.
            var spot = _strategy.FindSpot(_spots, vehicle);
            if (spot is null || !spot.TryPark(vehicle))
            {
                return null;
            }

            var ticket = new ParkingTicket(
                Id: Guid.NewGuid(),
                SpotId: spot.Id,
                LicensePlate: vehicle.LicensePlate,
                IssuedAt: DateTimeOffset.UtcNow);

            _activeTickets[ticket.Id] = ticket;
            return ticket;
        }
        finally
        {
            _allocationLock.Release();
        }
    }

    public async Task<decimal> VacateSpotAsync(
        Guid ticketId,
        CancellationToken ct = default)
    {
        await _allocationLock.WaitAsync(ct).ConfigureAwait(false);
        try
        {
            if (!_activeTickets.TryRemove(ticketId, out var ticket))
            {
                throw new KeyNotFoundException($"Active ticket {ticketId} not found.");
            }

            var spot = _spots.First(s => s.Id == ticket.SpotId);
            spot.Vacate();

            var hours = Math.Max(1m, Math.Ceiling((decimal)(DateTimeOffset.UtcNow - ticket.IssuedAt).TotalHours));
            return hours * 5.00m;
        }
        finally
        {
            _allocationLock.Release();
        }
    }

    public void Dispose() => _allocationLock.Dispose();
}

// Minimal runnable verification
public static class Program
{
    public static async Task Main()
    {
        var spots = new[]
        {
            new ParkingSpot(Guid.NewGuid(), SpotSize.Compact),
            new ParkingSpot(Guid.NewGuid(), SpotSize.Large)
        };

        using var lot = new ParkingLot("LOT-A1", spots, new BestFitStrategy());
        var car = new Vehicle("ABC-123", SpotSize.Compact);

        var ticket = await lot.ParkVehicleAsync(car);
        Console.WriteLine($"Parked {car.LicensePlate} -> Ticket: {ticket?.Id}, Spot: {ticket?.SpotId}");

        if (ticket is not null)
        {
            var fee = await lot.VacateSpotAsync(ticket.Id);
            Console.WriteLine($"Vacated -> Fee: ${fee:F2}");
        }
    }
}
```

### Python (3.11+) Implementation

```python
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from enum import IntEnum
import math
import threading
from typing import Optional
from uuid import UUID, uuid4


# UML <<enum>>: IntEnum allows natural size comparison (Compact <= Large).
class SpotSize(IntEnum):
    COMPACT = 1
    REGULAR = 2
    LARGE = 3


# UML <<record>>: frozen=True enforces immutability for thread-safe sharing.
@dataclass(frozen=True)
class Vehicle:
    license_plate: str
    required_size: SpotSize


# UML <<record>>: Returned transiently by ParkingLot (Dependency: ..>).
@dataclass(frozen=True)
class ParkingTicket:
    id: UUID
    spot_id: UUID
    license_plate: str
    issued_at: datetime


# UML <<interface>>: Abstract Base Class defining the spot-selection contract (OCP).
class IParkingStrategy(ABC):
    @abstractmethod
    def find_spot(self, spots: list[ParkingSpot], vehicle: Vehicle) -> Optional[ParkingSpot]:
        ...


# UML Realization (<|..): Picks the first available spot that fits.
class NearestFirstStrategy(IParkingStrategy):
    def find_spot(self, spots: list[ParkingSpot], vehicle: Vehicle) -> Optional[ParkingSpot]:
        for spot in spots:
            if not spot.is_occupied and spot.size >= vehicle.required_size:
                return spot
        return None


# UML Realization (<|..): Picks the smallest available spot that fits.
class BestFitStrategy(IParkingStrategy):
    def find_spot(self, spots: list[ParkingSpot], vehicle: Vehicle) -> Optional[ParkingSpot]:
        best: Optional[ParkingSpot] = None
        for spot in spots:
            if not spot.is_occupied and spot.size >= vehicle.required_size:
                if best is None or spot.size < best.size:
                    best = spot
        return best


class ParkingSpot:
    def __init__(self, spot_id: UUID, size: SpotSize) -> None:
        # UML '+' public attributes
        self.id: UUID = spot_id
        self.size: SpotSize = size
        # UML '-' private field (convention); Aggregation (o--) with Vehicle.
        self._current_vehicle: Optional[Vehicle] = None

    @property
    def is_occupied(self) -> bool:
        return self._current_vehicle is not None

    def try_park(self, vehicle: Vehicle) -> bool:
        if self.is_occupied or vehicle.required_size > self.size:
            return False
        self._current_vehicle = vehicle
        return True

    def vacate(self) -> None:
        self._current_vehicle = None


class ParkingLot:
    def __init__(
        self,
        lot_id: str,
        spots: list[ParkingSpot],
        strategy: IParkingStrategy,
    ) -> None:
        if not lot_id.strip():
            raise ValueError("Lot ID is required.")
        if not spots:
            raise ValueError("ParkingLot must own at least one spot.")

        # UML '-' private fields: encapsulated state and lock.
        self._id: str = lot_id
        # UML Composition (*--): ParkingLot owns its spots collection.
        self._spots: list[ParkingSpot] = list(spots)
        self._active_tickets: dict[UUID, ParkingTicket] = {}
        # UML Association (-->): Injected strategy reference.
        self._strategy: IParkingStrategy = strategy
        # Invariant guard: serializes find_spot + try_park to prevent double-booking.
        self._allocation_lock = threading.Lock()

    def park_vehicle(self, vehicle: Vehicle) -> Optional[ParkingTicket]:
        with self._allocation_lock:
            spot = self._strategy.find_spot(self._spots, vehicle)
            if spot is None or not spot.try_park(vehicle):
                return None

            ticket = ParkingTicket(
                id=uuid4(),
                spot_id=spot.id,
                license_plate=vehicle.license_plate,
                issued_at=datetime.now(timezone.utc),
            )
            self._active_tickets[ticket.id] = ticket
            return ticket

    def vacate_spot(self, ticket_id: UUID) -> Decimal:
        with self._allocation_lock:
            ticket = self._active_tickets.pop(ticket_id, None)
            if ticket is None:
                raise KeyError(f"Active ticket {ticket_id} not found.")

            spot = next(s for s in self._spots if s.id == ticket.spot_id)
            spot.vacate()

            elapsed_hours = (datetime.now(timezone.utc) - ticket.issued_at).total_seconds() / 3600.0
            billable_hours = max(1, math.ceil(elapsed_hours))
            return Decimal(billable_hours) * Decimal("5.00")


if __name__ == "__main__":
    spots = [
        ParkingSpot(uuid4(), SpotSize.COMPACT),
        ParkingSpot(uuid4(), SpotSize.LARGE),
    ]
    lot = ParkingLot("LOT-A1", spots, BestFitStrategy())
    car = Vehicle("ABC-123", SpotSize.COMPACT)

    ticket = lot.park_vehicle(car)
    print(f"Parked {car.license_plate} -> Ticket: {ticket.id if ticket else None}")

    if ticket is not None:
        fee = lot.vacate_spot(ticket.id)
        print(f"Vacated -> Fee: ${fee:.2f}")
```

---

## 6. Common Visual Anti-Patterns to Avoid

Even strong coders lose points in LLD interviews when their class diagram communicates muddled ownership or missing abstractions. Watch out for these five pitfalls:

| Anti-Pattern | Why Evaluators Penalize It | Clean Correction |
| :--- | :--- | :--- |
| **Missing Arrow Labels** | Unlabeled lines leave interviewers guessing who calls whom and whether the relationship is 1-to-1 or 1-to-many. | Always label multiplicity (`1`, `1..*`, `0..1`) and a short verb (`owns`, `delegates to`). |
| **Composition (`*--`) Everywhere** | Claiming `ParkingSpot *-- Vehicle` implies destroying the spot destroys the car, showing confusion about object lifetimes. | Reserve `*--` for strict ownership; use `o--` when the child is injected and outlives the parent. |
| **Omitting `<<interface>>` Boxes** | Connecting `ParkingLot` directly to concrete classes signals tight coupling and a lack of Open/Closed Principle awareness. | Extract `<<interface>>` contracts for every policy or external dependency so strategies can be swapped or mocked. |
| **God Class Diagram** | Cramming 25+ fields and methods into a single `SystemManager` box shows poor separation of concerns. | Split responsibilities: keep domain entities focused on state invariants and services focused on orchestration. |
| **Reversed Association Arrows** | Pointing the arrow *from* the callee *to* the caller contradicts standard dependency flow. | Point the arrow **from** the class holding the reference **to** the target it depends on. |
