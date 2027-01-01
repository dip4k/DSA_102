# 06. Parking Lot (Family 1: Allocation & Concurrency Conflicts)

The Parking Lot is the quintessential Object-Oriented Design (OOD) problem. In Senior and Staff-level FAANG rounds (Amazon, Google, Microsoft, Uber, Flipkart), interviewers use this problem to evaluate **Composition over Inheritance**, **Strategy Pattern** (dynamic allocation and tiered billing), **Algorithmic Lookups** (`O(1)` spot allocation instead of `O(N)` scans), and **High-Concurrency Lock Striping** across multiple physical entry gates.

---

## 🏛️ The 6-Phase Architectural Arc

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    P1["1. Scope & NFRs"] --> P2["2. Core Domain Contracts"]
    P2 --> P3["3. Class & State Modeling"]
    P3 --> P4["4. Patterns & Concurrency"]
    P4 --> P5["5. Idiomatic Code (C# & Python)"]
    P5 --> P6["6. Extensibility Drill"]
```

---

## Phase 1: Scope & Non-Functional Requirements (NFRs)

Before sketching a single class, Senior engineers lock down both the functional boundary and the non-functional pressures the system must survive at peak traffic. During a morning rush hour, dozens of drivers arrive across multiple gates at the exact same moment. If every arrival triggers an `O(N)` linear scan over thousands of spot records, the server burns CPU cycles re-checking occupied spaces and forces waiting cars to pile up at the barrier while threads contend for access. Capturing latency, concurrency, and currency precision goals up front ensures our data structures are designed for peak load from the very first line of code.

### Functional Requirements (In-Scope)
1. **Multi-Type Vehicles & Spots:** Supports Motorcycle, Compact (Car), Large (Truck/Bus), and Electric vehicles. Spots map strictly to compatible vehicle sizes.
2. **Dynamic Spot Allocation:** System assigns an optimal available spot upon entry based on pluggable strategies (e.g. `NearestToEntrance`, `BestFit`).
3. **Ticket Issuance:** Generates a unique, tamper-proof `ParkingTicket` with entry timestamp and assigned spot metadata.
4. **Checkout & Tiered Pricing:** When exiting, calculates the exact fee based on duration and vehicle-type pricing strategies (e.g. Flat, Hourly with grace period).
5. **Real-Time Capacity Telemetry:** Query available spots per type/floor instantly in `O(1)` time.

### Non-Functional Requirements (NFRs)
- **High Concurrency:** 20+ entry gates processing vehicles simultaneously must never double-assign the same parking spot.
- **Latency Target:** Spot acquisition and ticket generation must execute under 5 milliseconds.
- **Zero Heap Overhead on Hot Paths:** Avoid `O(N)` list traversals across thousands of spots; maintain pre-indexed concurrent bucket queues.
- **Precision:** All monetary amounts must use exact base-10 currency representations (`decimal` in C#, `Decimal` or integer cents in Python) so billing never suffers from binary floating-point rounding drift.

---

## Phase 2: Core Domain Model & Interface Contracts

With requirements locked in, the next step is carving out small, cohesive domain objects and thin interfaces so business rules stay decoupled from orchestration logic. Rather than building a deep inheritance hierarchy of vehicle classes (`Car`, `ElectricCar`, `Truck`, `ElectricTruck`) that explodes every time a new attribute is introduced, we model `Vehicle` with composition: a lightweight immutable record carrying a `VehicleSize` enum (and extensible amenity tags when needed). Meanwhile, `ParkingSpot` and `ParkingTicket` own their own state invariants, ensuring an already-occupied spot can never be silently overwritten and a closed ticket cannot record invalid timestamps or negative charges.

### Domain Entities & Value Objects
- **`Vehicle` (Value Object):** Immutable record capturing `LicensePlate` and `VehicleSize`.
- **`ParkingSpot` (Entity):** Identity-driven (`SpotId`), tracks `SpotSize`, `FloorNumber`, `IsOccupied`, and `CurrentVehicle`. Protects its own `Park()` and `Vacate()` invariants.
- **`ParkingTicket` (Aggregate Root):** Captures `TicketId`, `SpotId`, `LicensePlate`, `EntryTime`, `ExitTime`, and `AmountPaid`.

### Interface Contracts

```csharp
public interface IParkingLotService
{
    Task<Result<ParkingTicket>> ParkVehicleAsync(Vehicle vehicle, CancellationToken ct = default);
    Task<Result<decimal>> VacateSpotAsync(Guid ticketId, CancellationToken ct = default);
    int GetAvailableSpotCount(SpotSize size);
}

public interface ISpotAllocationStrategy
{
    ParkingSpot? SelectSpot(IReadOnlyList<ParkingSpot> availableSpots, Vehicle vehicle);
}

public interface IPricingStrategy
{
    decimal CalculateFee(VehicleSize vehicleSize, TimeSpan duration);
}
```

---

## Phase 3: Class & State Modeling

### Class Diagram

```mermaid
classDiagram
    class ParkingLot {
        -string _id
        -ConcurrentDictionary~SpotSize, ConcurrentQueue~ParkingSpot~~ _availableBuckets
        -ConcurrentDictionary~SpotSize, SemaphoreSlim~ _gateLocks
        -ConcurrentDictionary~Guid, ParkingTicket~ _activeTickets
        +ParkVehicleAsync(vehicle) Task~Result~
        +VacateSpotAsync(ticketId) Task~Result~
        +GetAvailableSpotCount(size) int
    }

    class ParkingSpot {
        +string Id
        +int Floor
        +SpotSize Size
        +bool IsOccupied
        +Vehicle? CurrentVehicle
        +Park(vehicle) void
        +Vacate() void
    }

    class Vehicle {
        <<record>>
        +string LicensePlate
        +VehicleSize Size
    }

    class ParkingTicket {
        +Guid Id
        +string SpotId
        +string LicensePlate
        +DateTimeOffset EntryTime
        +DateTimeOffset? ExitTime
        +decimal? AmountPaid
        +Close(exitTime, amount) void
    }

    class IPricingStrategy {
        <<interface>>
        +CalculateFee(size, duration) decimal
    }

    class HourlyPricingStrategy {
        +CalculateFee(size, duration) decimal
    }

    ParkingLot "1" *-- "1..*" ParkingSpot : contains
    ParkingLot "1" --> "1" IPricingStrategy : delegates fee calculation
    ParkingLot ..> ParkingTicket : creates & manages
    ParkingSpot "1" o-- "0..1" Vehicle : holds
    IPricingStrategy <|.. HourlyPricingStrategy : implements
```

---

## Phase 4: Patterns & Concurrency Strategy

Think of our parking garage like a multi-lane highway toll plaza with dedicated lanes for motorcycles, passenger cars, and freight trucks. If every vehicle is forced through a single toll booth, a stalled truck fumbling for change at Gate 1 holds up a motorcycle that could have glided straight through Gate 3 in two seconds. That is exactly what happens in software when you wrap the entire parking lot in a single global lock: every unrelated entry and exit stalls behind the slowest thread. By pairing segregated `ConcurrentQueue<ParkingSpot>` buckets with per-size `SemaphoreSlim` lock striping, we give each vehicle class its own independent express lane while keeping spot allocation strictly `O(1)`.

### 1. Composition over Inheritance
- **Trap:** Creating rigid hierarchies like `Car : Vehicle`, `ElectricCar : Car`, and `Truck : Vehicle`. Every new vehicle trait multiplies subclasses and makes combinations like electric motorcycles impossible without duplicating code.
- **Senior Solution:** Model `Vehicle` as an immutable record carrying a `VehicleSize` enum. Special capabilities (such as electric charging or handicap access) attach via composable tags or attributes without touching the core type hierarchy.

### 2. Lock Striping by Spot Size
- **Coarse Lock Bottleneck:** A single global lock forces a compact car at Gate 2 to sit idle while a truck gate is busy updating a ticket or completing checkout. Under peak load, thread contention turns a 2-millisecond operation into a cascading queue backlog.
- **Partitioned Concurrency:** Store a `ConcurrentDictionary<SpotSize, SemaphoreSlim>` keyed by spot size. Gates parking Motorcycles acquire only the Motorcycle lane lock, so Compact and Large car gates continue running completely unblocked in parallel.

### 3. O(1) Indexing via Concurrent Queues
Scanning 5,000 spots with LINQ `.Where(s => !s.IsOccupied)` degrades linearly as the lot grows and keeps threads inside the critical section longer, amplifying lock contention at rush hour. Instead, we maintain segregated `ConcurrentQueue<ParkingSpot>` buckets per `SpotSize`. Acquiring the next available space becomes a single atomic `TryDequeue()` operation in `O(1)` time, keeping lock hold times measured in microseconds rather than milliseconds.

---

## Phase 5: Idiomatic Production Code

### C# (.NET 8/9 Implementation)

```csharp
namespace ParkingLot;

using System.Collections.Concurrent;

// 1. Domain Enums & Value Objects
public enum VehicleSize { Motorcycle = 1, Compact = 2, Large = 3 }
public enum SpotSize { Motorcycle = 1, Compact = 2, Large = 3 }

public record Vehicle(string LicensePlate, VehicleSize Size);

public record Result<T>(bool IsSuccess, T? Value, string? Error)
{
    public static Result<T> Success(T val) => new(true, val, null);
    public static Result<T> Failure(string err) => new(false, default, err);
}

// 2. Domain Entity: ParkingSpot
public class ParkingSpot
{
    public string Id { get; }
    public int Floor { get; }
    public SpotSize Size { get; }
    public bool IsOccupied { get; private set; }
    public Vehicle? CurrentVehicle { get; private set; }

    public ParkingSpot(string id, int floor, SpotSize size)
    {
        Id = id;
        Floor = floor;
        Size = size;
        IsOccupied = false;
    }

    public bool CanFit(Vehicle vehicle) => !IsOccupied && (int)Size >= (int)vehicle.Size;

    public void Park(Vehicle vehicle)
    {
        ArgumentNullException.ThrowIfNull(vehicle);
        // Protect spot invariants locally so no caller can overwrite an active vehicle.
        if (IsOccupied) throw new InvalidOperationException($"Spot {Id} is already occupied.");
        if (!CanFit(vehicle)) throw new InvalidOperationException($"Spot {Size} cannot accommodate vehicle {vehicle.Size}.");

        CurrentVehicle = vehicle;
        IsOccupied = true;
    }

    public void Vacate()
    {
        // Guard against double-vacate bugs that would enqueue the same spot twice.
        if (!IsOccupied) throw new InvalidOperationException($"Spot {Id} is already vacant.");
        CurrentVehicle = null;
        IsOccupied = false;
    }
}

// 3. Domain Entity: ParkingTicket
public class ParkingTicket
{
    public Guid Id { get; } = Guid.NewGuid();
    public string SpotId { get; }
    public string LicensePlate { get; }
    public DateTimeOffset EntryTime { get; }
    public DateTimeOffset? ExitTime { get; private set; }
    public decimal? AmountPaid { get; private set; }

    public ParkingTicket(string spotId, string licensePlate, DateTimeOffset entryTime)
    {
        SpotId = spotId;
        LicensePlate = licensePlate;
        EntryTime = entryTime;
    }

    public void Close(DateTimeOffset exitTime, decimal amount)
    {
        // Enforce valid lifecycle ordering and non-negative exact decimal billing.
        if (exitTime < EntryTime) throw new ArgumentException("Exit time cannot precede entry time.");
        if (amount < 0) throw new ArgumentOutOfRangeException(nameof(amount), "Amount cannot be negative.");

        ExitTime = exitTime;
        AmountPaid = amount;
    }
}

// 4. Strategy: Tiered Hourly Pricing
public interface IPricingStrategy
{
    decimal CalculateFee(VehicleSize size, TimeSpan duration);
}

public class TieredHourlyPricingStrategy : IPricingStrategy
{
    private static readonly Dictionary<VehicleSize, decimal> BaseRates = new()
    {
        [VehicleSize.Motorcycle] = 10m,
        [VehicleSize.Compact] = 20m,
        [VehicleSize.Large] = 40m
    };

    public decimal CalculateFee(VehicleSize size, TimeSpan duration)
    {
        // 15-minute grace period edge case: exact boundary (15:00) and shorter stays
        // are free so quick drop-offs or drivers leaving due to no spaces are not billed.
        if (duration.TotalMinutes <= 15) return 0m;

        // Round any partial hour past the grace period up to the next full billable hour
        // (e.g. 16 minutes bills as 1 hour, 61 minutes bills as 2 hours) using exact decimal math.
        int billableHours = (int)Math.Ceiling(duration.TotalHours);
        decimal rate = BaseRates[size];
        return billableHours * rate;
    }
}

// 5. Parking Lot Service Orchestrator
public class ParkingLotService
{
    private readonly ConcurrentDictionary<SpotSize, ConcurrentQueue<ParkingSpot>> _availableBuckets = new();
    private readonly ConcurrentDictionary<string, ParkingSpot> _allSpots = new();
    private readonly ConcurrentDictionary<Guid, ParkingTicket> _activeTickets = new();
    private readonly ConcurrentDictionary<SpotSize, SemaphoreSlim> _gateLocks = new();
    private readonly IPricingStrategy _pricingStrategy;

    public ParkingLotService(IEnumerable<ParkingSpot> spots, IPricingStrategy pricingStrategy)
    {
        _pricingStrategy = pricingStrategy;

        foreach (SpotSize size in Enum.GetValues<SpotSize>())
        {
            _availableBuckets[size] = new ConcurrentQueue<ParkingSpot>();
            _gateLocks[size] = new SemaphoreSlim(1, 1);
        }

        foreach (var spot in spots)
        {
            _allSpots[spot.Id] = spot;
            _availableBuckets[spot.Size].Enqueue(spot);
        }
    }

    public async Task<Result<ParkingTicket>> ParkVehicleAsync(Vehicle vehicle, CancellationToken ct = default)
    {
        ArgumentNullException.ThrowIfNull(vehicle);

        // Map vehicle size to compatible spot sizes (Best-fit order)
        var compatibleSizes = Enum.GetValues<SpotSize>()
            .Where(s => (int)s >= (int)vehicle.Size)
            .OrderBy(s => (int)s);

        foreach (var size in compatibleSizes)
        {
            var gateLock = _gateLocks[size];
            await gateLock.WaitAsync(ct);
            try
            {
                // Atomic O(1) dequeue inside the per-size lane lock ensures no two gates
                // can claim the same spot without scanning all spots in the lot.
                if (_availableBuckets[size].TryDequeue(out var spot))
                {
                    spot.Park(vehicle);
                    var ticket = new ParkingTicket(spot.Id, vehicle.LicensePlate, DateTimeOffset.UtcNow);
                    _activeTickets[ticket.Id] = ticket;
                    return Result<ParkingTicket>.Success(ticket);
                }
            }
            finally
            {
                gateLock.Release();
            }
        }

        return Result<ParkingTicket>.Failure($"No available parking spots found for vehicle size: {vehicle.Size}.");
    }

    public async Task<Result<decimal>> VacateSpotAsync(Guid ticketId, CancellationToken ct = default)
    {
        if (!_activeTickets.TryRemove(ticketId, out var ticket))
            return Result<decimal>.Failure("Invalid or inactive parking ticket.");

        if (!_allSpots.TryGetValue(ticket.SpotId, out var spot))
            return Result<decimal>.Failure("Associated parking spot not found.");

        var exitTime = DateTimeOffset.UtcNow;
        var duration = exitTime - ticket.EntryTime;
        var fee = _pricingStrategy.CalculateFee((VehicleSize)spot.Size, duration);

        var gateLock = _gateLocks[spot.Size];
        await gateLock.WaitAsync(ct);
        try
        {
            spot.Vacate();
            ticket.Close(exitTime, fee);
            _availableBuckets[spot.Size].Enqueue(spot);
            return Result<decimal>.Success(fee);
        }
        finally
        {
            gateLock.Release();
        }
    }

    public int GetAvailableSpotCount(SpotSize size) => _availableBuckets[size].Count;
}
```

---

### Python (3.11+ Implementation)

```python
import asyncio
from collections import deque
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from enum import IntEnum
import math
from typing import Deque, Dict, List, Optional
import uuid

# 1. Enums & Value Objects
class VehicleSize(IntEnum):
    MOTORCYCLE = 1
    COMPACT = 2
    LARGE = 3

class SpotSize(IntEnum):
    MOTORCYCLE = 1
    COMPACT = 2
    LARGE = 3

@dataclass(frozen=True)
class Vehicle:
    license_plate: str
    size: VehicleSize

# 2. Domain Models
class ParkingSpot:
    def __init__(self, spot_id: str, floor: int, size: SpotSize):
        self.id = spot_id
        self.floor = floor
        self.size = size
        self.is_occupied = False
        self.current_vehicle: Optional[Vehicle] = None

    def can_fit(self, vehicle: Vehicle) -> bool:
        return not self.is_occupied and int(self.size) >= int(vehicle.size)

    def park(self, vehicle: Vehicle) -> None:
        # Protect spot invariants locally so no caller can overwrite an active vehicle.
        if self.is_occupied:
            raise RuntimeError(f"Spot {self.id} is occupied.")
        if not self.can_fit(vehicle):
            raise ValueError(f"Spot size {self.size} cannot fit vehicle {vehicle.size}.")
        self.current_vehicle = vehicle
        self.is_occupied = True

    def vacate(self) -> None:
        # Guard against double-vacate bugs that would return the same spot to the queue twice.
        if not self.is_occupied:
            raise RuntimeError(f"Spot {self.id} is already free.")
        self.current_vehicle = None
        self.is_occupied = False

class ParkingTicket:
    def __init__(self, spot_id: str, license_plate: str, entry_time: datetime):
        self.id = str(uuid.uuid4())
        self.spot_id = spot_id
        self.license_plate = license_plate
        self.entry_time = entry_time
        self.exit_time: Optional[datetime] = None
        self.amount_paid: Optional[Decimal] = None

    def close(self, exit_time: datetime, amount: Decimal) -> None:
        # Enforce valid lifecycle ordering and non-negative exact Decimal billing.
        if exit_time < self.entry_time:
            raise ValueError("Exit time cannot precede entry time.")
        if amount < Decimal("0.00"):
            raise ValueError("Amount cannot be negative.")
        self.exit_time = exit_time
        self.amount_paid = amount

# 3. Pricing Strategy
class TieredHourlyPricingStrategy:
    # Store rates as exact Decimal values to avoid binary floating-point rounding errors.
    RATES: Dict[VehicleSize, Decimal] = {
        VehicleSize.MOTORCYCLE: Decimal("10.00"),
        VehicleSize.COMPACT: Decimal("20.00"),
        VehicleSize.LARGE: Decimal("40.00"),
    }

    def calculate_fee(self, size: VehicleSize, duration_seconds: float) -> Decimal:
        # 15-minute grace period edge case: exact boundary (900s) and shorter stays
        # are free so quick drop-offs or drivers leaving immediately are not billed.
        if duration_seconds <= 900:
            return Decimal("0.00")

        # Round any partial hour past the grace period up to the next full billable hour.
        hours = math.ceil(duration_seconds / 3600.0)
        return Decimal(hours) * self.RATES[size]

# 4. Thread-Safe Parking Lot Service
class ParkingLotService:
    def __init__(self, spots: List[ParkingSpot]):
        self._pricing_strategy = TieredHourlyPricingStrategy()
        self._all_spots: Dict[str, ParkingSpot] = {s.id: s for s in spots}
        # Segregated deque buckets per SpotSize mirror separate toll lanes with true O(1) popleft().
        self._available_buckets: Dict[SpotSize, Deque[ParkingSpot]] = {
            size: deque() for size in SpotSize
        }
        self._gate_locks: Dict[SpotSize, asyncio.Lock] = {
            size: asyncio.Lock() for size in SpotSize
        }
        self._active_tickets: Dict[str, ParkingTicket] = {}

        for spot in spots:
            self._available_buckets[spot.size].append(spot)

    async def park_vehicle(self, vehicle: Vehicle) -> ParkingTicket:
        compatible_sizes = sorted([s for s in SpotSize if int(s) >= int(vehicle.size)])

        for size in compatible_sizes:
            lock = self._gate_locks[size]
            async with lock:
                bucket = self._available_buckets[size]
                if bucket:
                    # True O(1) atomic-style removal inside the per-size lane lock.
                    spot = bucket.popleft()
                    spot.park(vehicle)
                    ticket = ParkingTicket(spot.id, vehicle.license_plate, datetime.now(timezone.utc))
                    self._active_tickets[ticket.id] = ticket
                    return ticket

        raise RuntimeError(f"Parking full for vehicle size: {vehicle.size.name}")

    async def vacate_spot(self, ticket_id: str) -> Decimal:
        ticket = self._active_tickets.pop(ticket_id, None)
        if not ticket:
            raise ValueError("Invalid ticket ID.")

        spot = self._all_spots[ticket.spot_id]
        exit_time = datetime.now(timezone.utc)
        duration = (exit_time - ticket.entry_time).total_seconds()
        fee = self._pricing_strategy.calculate_fee(VehicleSize(spot.size), duration)

        lock = self._gate_locks[spot.size]
        async with lock:
            spot.vacate()
            ticket.close(exit_time, fee)
            self._available_buckets[spot.size].append(spot)
            return fee

    def get_available_count(self, size: SpotSize) -> int:
        return len(self._available_buckets[size])
```

---

## Phase 6: Extensibility Drill & Interview Defense

### Staff Curveball 1: "How do we support Electric Vehicles (EV) that require a charger?"
- **Bad Extension:** Creating `class ElectricSpot : ParkingSpot`. Violates composition.
- **Production Solution:** Attach a `Set<SpotAmenity>` to `ParkingSpot` (e.g. `SpotAmenity.EVCharger_Level2`). The `Vehicle` specifies required amenities (`RequiredAmenities: [EVCharger]`). The allocation queue filters by both `Size` and `Amenities` without altering inheritance hierarchies.

### Staff Curveball 2: "What if 100 cars enter simultaneously across 10 gates?"
- **Concurrency Defense:**
  1. We partitioned locks per `SpotSize`. Entries for compact cars do not wait on entries for trucks.
  2. Within each bucket, spot assignment is a sub-microsecond atomic queue dequeue (`TryDequeue`), keeping critical section holding times under 50 microseconds.
  3. Under multi-node Kubernetes deployments, replace in-memory locks with atomic Redis set operations: `RPOP available_spots:compact`.
