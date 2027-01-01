# 15. Ride-Hailing System (Uber / Ola / Lyft Lite)

> **Problem Scope:** Design an in-memory dispatch engine for a Ride-Hailing platform supporting geospatial driver matching, surge pricing strategies, atomic trip lifecycle transitions (`Requested -> Accepted -> DriverArrived -> InProgress -> Completed`), and race-condition-free driver assignment.

---

## 💡 Intuitive Hook & Everyday Analogy

Imagine a busy city taxi dispatcher standing over a giant wall map divided into a checkerboard of neighborhood squares, holding a tray of magnetic ride tickets. When a rider calls for a cab near a downtown intersection, the dispatcher does **not** shout every single driver's name across the entire city. Instead, they glance only at the rider's square and its **8 surrounding neighbor squares** to spot the closest open cabs in seconds.

To prevent mix-ups during rush hour, the dispatcher uses one simple physical rule with magnets: **each driver has a single magnetic badge, and each ride ticket has one open slot.** To pair them, the dispatcher locks the ride ticket first and then snaps the driver's badge onto it in one unbroken motion. If two dispatchers reach for the same cab at the exact same instant, only one badge-snap succeeds—the other immediately sees the slot is empty and moves on. That physical picture captures the two hardest engineering problems in this system: **fast spatial filtering** and **race-free double-booking prevention**.

---

## 🏛️ Phase 1: Requirements & Non-Functional Requirements (NFRs)

Before sketching classes or writing locks, we want to lock in the smallest set of behaviors that defines a believable Ride-Hailing dispatch engine. Clear boundaries keep the interview focused on real concurrency and design trade-offs instead of sprawling into payments, maps UI, or driver onboarding workflows.

### Functional Requirements
1. **Rider & Driver Profiles:** Riders can request trips by specifying a pickup location, a dropoff location, and a vehicle category (`Economy`, `Sedan`, `SUV`, `Bike`). Drivers can toggle their availability and continuously broadcast GPS coordinates so the dispatch board stays fresh.
2. **Geospatial Matching (Strategy Pattern):** Locate available nearby drivers within a search radius (for example, 5 km) using swappable selection rules such as `Nearest` or `HighestRated`, so product teams can change ranking logic without rewriting the dispatcher.
3. **Dynamic Surge Pricing (Strategy Pattern):** Compute trip fares dynamically from a base fare, trip distance, vehicle tier, and localized demand surge multiplier, keeping pricing rules decoupled from matching and trip state management.
4. **Trip Lifecycle State Machine:** Enforce strict one-way transitions across `Requested -> Accepted -> DriverArrived -> InProgress -> Completed` (or `Cancelled` before the ride starts), so invalid jumps like completing an unassigned ride are rejected immediately.
5. **Atomic Assignment:** Guarantee that only one driver can claim a given trip and that one driver can never be assigned to two active trips at the same time. If two requests race for the same driver simultaneously, exactly one succeeds and the other receives a clean conflict rejection.

### Non-Functional Requirements
1. **Concurrency & Thread Safety:** Prevent both **trip double-assignment** (two drivers accepting the same trip) and **driver double-booking** (two concurrent trips claiming the same driver) under heavy multi-threaded load, without risking deadlocks.
2. **Low-Latency Spatial Search:** Avoid `O(N)` full scans across every registered driver in the city. Partition coordinates with **Spatial Grid Partitioning** so lookups inspect only the rider's grid square and its surrounding neighbor squares (`O(1)` bucket lookup plus `O(K)` local candidate evaluation).
3. **Numeric Precision & Type Choice:** Use `double` (Python `float`) for GPS latitude/longitude coordinates, because geographic distance is already a smooth physical approximation where tiny floating-point rounding is harmless over meters. Use `decimal` (Python `Decimal`) for currency fares so exact base-10 arithmetic prevents penny drift when multiplying rates and rounding totals.

---

## 🏛️ Phase 2: Core Domain Contracts

In Phase 2, we define thin, focused interfaces before committing to concrete classes. Keeping matching (`IDriverMatchingStrategy`), pricing (`IPricingStrategy`), and location lookup (`ISpatialIndex`) behind small contracts follows the **Interface Segregation Principle**: each concern can be swapped, mocked in unit tests, or evolved independently—for example, replacing our in-memory grid index with a distributed Redis geospatial store later without touching `RideHailingService`.

```csharp
public enum TripStatus { Requested, Accepted, DriverArrived, InProgress, Completed, Cancelled }
public enum VehicleType { Economy, Sedan, SUV, Bike }

// Coordinates use double because geographic distance is a physical approximation
// where sub-millimeter floating-point rounding does not affect dispatch decisions.
public readonly record struct Location(double Latitude, double Longitude);

public interface IDriverMatchingStrategy
{
    Driver? FindBestDriver(TripRequest request, IReadOnlyList<Driver> candidates);
}

public interface IPricingStrategy
{
    // Fares use decimal to guarantee exact base-10 money math with zero binary rounding drift.
    decimal CalculateFare(Location pickup, Location dropoff, VehicleType vehicleType, double surgeMultiplier);
}

public interface ISpatialIndex
{
    void UpdateDriverLocation(string driverId, Location location);
    IReadOnlyList<string> FindNearbyDriverIds(Location center, double radiusKm);
}
```

---

## 🏛️ Phase 3: Class & State Modeling

With the contracts locked in, the next step is visualizing **how a trip evolves over time** and **how the core objects collaborate**. Starting with a state machine prevents illegal status transitions from sneaking into scattered `if` statements, while the class diagram makes ownership and dependency inversion immediately clear to an interviewer.

### Trip Lifecycle State Machine

A `Trip` starts in `Requested` as soon as a rider confirms a quote. Notice that `Cancelled` is reachable before pickup (`Requested` and `Accepted`) with different fee rules, while once the ride begins (`InProgress`), cancellation is blocked to protect both billing and rider safety.

```mermaid
stateDiagram-v2
    [*] --> Requested: Rider requests ride
    Requested --> Accepted: Driver assigned (Trip + Driver locks)
    Requested --> Cancelled: Rider cancels (No fee)
    Accepted --> DriverArrived: Driver arrives at pickup
    Accepted --> Cancelled: Rider cancels (Cancellation fee applies)
    DriverArrived --> InProgress: StartTrip(OTP verified)
    InProgress --> Completed: CompleteTrip(Dropoff reached)
    Completed --> [*]
    Cancelled --> [*]
```

### Domain Class Diagram

Notice how `RideHailingService` depends only on the three interfaces (`ISpatialIndex`, `IDriverMatchingStrategy`, `IPricingStrategy`) rather than concrete implementations. That decoupling lets us plug in new pricing tiers, matching heuristics, or spatial indexes cleanly while keeping `Trip` focused on guarding its own lifecycle invariants.

```mermaid
classDiagram
    direction TB

    class Driver {
        +string Id
        +VehicleType Vehicle
        +double Rating
        +Location CurrentLocation
        +bool IsAvailable
        +TryReserve() bool
        +Release()
    }

    class Trip {
        +Guid Id
        +Rider Rider
        +Driver Driver
        +decimal EstimatedFare
        +TripStatus Status
        +TryAssignDriver(Driver driver) bool
        +NotifyDriverArrived()
        +StartTrip()
        +CompleteTrip()
        +Cancel()
    }

    class ISpatialIndex {
        <<interface>>
        +UpdateDriverLocation(string, Location)
        +FindNearbyDriverIds(Location, double) List~string~
    }

    class GridSpatialIndex {
        -double _cellSizeDegrees
        +UpdateDriverLocation(string, Location)
        +FindNearbyDriverIds(Location, double) List~string~
    }

    class IDriverMatchingStrategy {
        <<interface>>
        +FindBestDriver(TripRequest, List~Driver~) Driver
    }

    class IPricingStrategy {
        <<interface>>
        +CalculateFare(Location, Location, VehicleType, double) decimal
    }

    class RideHailingService {
        -ISpatialIndex _spatialIndex
        -IDriverMatchingStrategy _matchingStrategy
        -IPricingStrategy _pricingStrategy
        +RegisterDriver(Driver)
        +UpdateDriverLocation(string, Location)
        +RequestRide(...) Trip
    }

    GridSpatialIndex ..|> ISpatialIndex
    Trip o-- Driver
    RideHailingService o-- ISpatialIndex
    RideHailingService o-- IDriverMatchingStrategy
    RideHailingService o-- IPricingStrategy
```

---

## 🏛️ Phase 4: Patterns & Concurrency Architecture

In a real dispatch engine, correctness under concurrency matters just as much as clean OOP structure. This phase ties together our design patterns, plain-English geospatial intuition, and exact lock-ordering guarantee so the code in Phase 5 has zero hidden race conditions.

1. **Encapsulated State Guards on `Trip`:** The `Trip` entity protects its status transitions behind a private `_stateLock` so no caller can jump directly from `Requested` to `Completed` or assign two drivers to the same trip.
2. **Per-Driver Synchronization & Strict Lock Ordering (Prevents Double-Booking & Deadlocks):** Reading `driver.IsAvailable` during candidate selection is only an *optimistic hint*, because another thread can claim that driver a millisecond later. To eliminate the double-booking race condition, `Driver` owns its own private availability lock with atomic `TryReserve()` and `Release()` methods. Whenever both entities must be locked together—in `TryAssignDriver`, `CompleteTrip`, and `Cancel`—the code **always locks `Trip` first and `Driver` second**. Because `Driver` never acquires a `Trip` lock, an AB-BA deadlock cycle is structurally impossible.
3. **Strategy Pattern Decoupling:** Matching and pricing vary far more often than core trip orchestration. Isolating `NearestDriverMatchingStrategy` (or a future `HighestRatedDriverMatchingStrategy`) and `DynamicSurgePricingStrategy` keeps business policy changes localized, easy to unit test, and open for extension without modifying `RideHailingService`.
4. **Spatial Grid Partitioning:** Think of **Spatial Grid Partitioning** as laying a checkerboard over the city map using `0.05`-degree latitude/longitude squares (roughly 5.5 km tall at the equator). Instead of scanning every driver across the whole city, `GridSpatialIndex` hashes the rider's coordinates into one square and inspects only that square plus its 8 immediate neighbors, followed by an exact distance filter using the **Great-circle Haversine approximation**—a formula that measures straight-line distance along a curved Earth rather than a flat paper map.

---

## 🏛️ Phase 5: Production-Ready Idiomatic Implementations

Below are complete, runnable implementations in both C# (.NET 8/9) and Python (3.11+). Notice how every contract declared in Phase 2—including `ISpatialIndex` via `GridSpatialIndex`—is actually wired into `RideHailingService`, and both languages enforce the exact same **Trip -> Driver** lock ordering.

### C# (.NET 8 / 9) Primary Implementation

```csharp
using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Linq;

namespace RideHailingEngine;

public enum TripStatus { Requested, Accepted, DriverArrived, InProgress, Completed, Cancelled }
public enum VehicleType { Economy, Sedan, SUV, Bike }

public readonly record struct Location(double Latitude, double Longitude)
{
    public double DistanceToKm(Location other)
    {
        // Great-circle Haversine approximation: measures shortest distance along a curved Earth
        // rather than treating latitude/longitude like a flat paper grid.
        const double EarthRadiusKm = 6371.0;
        var dLat = (other.Latitude - Latitude) * Math.PI / 180.0;
        var dLon = (other.Longitude - Longitude) * Math.PI / 180.0;

        var a = Math.Sin(dLat / 2) * Math.Sin(dLat / 2) +
                Math.Cos(Latitude * Math.PI / 180.0) * Math.Cos(other.Latitude * Math.PI / 180.0) *
                Math.Sin(dLon / 2) * Math.Sin(dLon / 2);

        var c = 2 * Math.Atan2(Math.Sqrt(a), Math.Sqrt(1 - a));
        return EarthRadiusKm * c;
    }
}

public class Driver
{
    // Dedicated lock guards availability so two concurrent trips can never reserve the same driver.
    // Driver never acquires a Trip lock, guaranteeing strict Trip -> Driver lock ordering.
    private readonly object _availabilityLock = new();
    private bool _isAvailable = true;

    public string Id { get; }
    public string Name { get; }
    public VehicleType Vehicle { get; }
    public double Rating { get; }
    public Location CurrentLocation { get; set; }

    public bool IsAvailable
    {
        get
        {
            lock (_availabilityLock)
            {
                return _isAvailable;
            }
        }
    }

    public Driver(string id, string name, VehicleType vehicle, double rating, Location location)
    {
        Id = id ?? throw new ArgumentNullException(nameof(id));
        Name = name;
        Vehicle = vehicle;
        Rating = rating;
        CurrentLocation = location;
    }

    // Atomic check-and-reserve: returns true for exactly one winning caller at a time.
    public bool TryReserve()
    {
        lock (_availabilityLock)
        {
            if (!_isAvailable)
                return false;

            _isAvailable = false;
            return true;
        }
    }

    public void Release()
    {
        lock (_availabilityLock)
        {
            _isAvailable = true;
        }
    }

    public void SetAvailability(bool isAvailable)
    {
        lock (_availabilityLock)
        {
            _isAvailable = isAvailable;
        }
    }
}

public class Rider
{
    public string Id { get; }
    public string Name { get; }
    public Location CurrentLocation { get; set; }

    public Rider(string id, string name, Location location)
    {
        Id = id ?? throw new ArgumentNullException(nameof(id));
        Name = name;
        CurrentLocation = location;
    }
}

// -------------------- Spatial Grid Index --------------------
public interface ISpatialIndex
{
    void UpdateDriverLocation(string driverId, Location location);
    IReadOnlyList<string> FindNearbyDriverIds(Location center, double radiusKm);
}

public class GridSpatialIndex : ISpatialIndex
{
    // 0.05 degrees is roughly 5.5 km tall at the equator.
    private const double ApproxKmPerDegree = 111.0;
    private readonly double _cellSizeDegrees;
    private readonly object _indexLock = new();
    private readonly Dictionary<(int LatCell, int LonCell), HashSet<string>> _buckets = new();
    private readonly Dictionary<string, (int LatCell, int LonCell)> _driverCells = new();

    public GridSpatialIndex(double cellSizeDegrees = 0.05)
    {
        if (cellSizeDegrees <= 0)
            throw new ArgumentOutOfRangeException(nameof(cellSizeDegrees), "Cell size must be positive.");
        _cellSizeDegrees = cellSizeDegrees;
    }

    private (int LatCell, int LonCell) ToCell(Location location) =>
        ((int)Math.Floor(location.Latitude / _cellSizeDegrees),
         (int)Math.Floor(location.Longitude / _cellSizeDegrees));

    public void UpdateDriverLocation(string driverId, Location location)
    {
        var newCell = ToCell(location);
        lock (_indexLock)
        {
            // Remove the driver from their previous checkerboard square before inserting into the new one.
            if (_driverCells.TryGetValue(driverId, out var oldCell))
            {
                if (oldCell == newCell)
                    return;

                if (_buckets.TryGetValue(oldCell, out var oldBucket))
                {
                    oldBucket.Remove(driverId);
                    if (oldBucket.Count == 0)
                        _buckets.Remove(oldCell);
                }
            }

            if (!_buckets.TryGetValue(newCell, out var newBucket))
            {
                newBucket = new HashSet<string>();
                _buckets[newCell] = newBucket;
            }

            newBucket.Add(driverId);
            _driverCells[driverId] = newCell;
        }
    }

    public IReadOnlyList<string> FindNearbyDriverIds(Location center, double radiusKm)
    {
        var centerCell = ToCell(center);
        var approxKmPerCell = _cellSizeDegrees * ApproxKmPerDegree;
        // For a 5 km search with ~5.5 km cells, cellSpan = 1 inspects the center square + 8 neighbors (3x3).
        var cellSpan = Math.Max(1, (int)Math.Ceiling(radiusKm / approxKmPerCell));
        var nearby = new List<string>();

        lock (_indexLock)
        {
            for (var dLat = -cellSpan; dLat <= cellSpan; dLat++)
            {
                for (var dLon = -cellSpan; dLon <= cellSpan; dLon++)
                {
                    var key = (centerCell.LatCell + dLat, centerCell.LonCell + dLon);
                    if (_buckets.TryGetValue(key, out var bucket))
                    {
                        nearby.AddRange(bucket);
                    }
                }
            }
        }

        return nearby;
    }
}

// -------------------- Strategy Pattern --------------------
public record TripRequest(Rider Rider, Location Pickup, Location Dropoff, VehicleType VehicleType, double SurgeMultiplier);

public interface IDriverMatchingStrategy
{
    Driver? FindBestDriver(TripRequest request, IReadOnlyList<Driver> candidates);
}

public class NearestDriverMatchingStrategy : IDriverMatchingStrategy
{
    public Driver? FindBestDriver(TripRequest request, IReadOnlyList<Driver> candidates)
    {
        // Filtering IsAvailable here is only an optimistic pre-filter to reduce wasted attempts;
        // the authoritative check-and-reserve happens atomically inside Trip.TryAssignDriver.
        return candidates
            .Where(d => d.IsAvailable && d.Vehicle == request.VehicleType)
            .OrderBy(d => d.CurrentLocation.DistanceToKm(request.Pickup))
            .FirstOrDefault();
    }
}

public interface IPricingStrategy
{
    decimal CalculateFare(Location pickup, Location dropoff, VehicleType vehicleType, double surgeMultiplier);
}

public class DynamicSurgePricingStrategy : IPricingStrategy
{
    private static readonly Dictionary<VehicleType, decimal> BaseFares = new()
    {
        [VehicleType.Bike] = 1.50m,
        [VehicleType.Economy] = 2.50m,
        [VehicleType.Sedan] = 3.50m,
        [VehicleType.SUV] = 5.00m
    };

    private static readonly Dictionary<VehicleType, decimal> PerKmRates = new()
    {
        [VehicleType.Bike] = 0.75m,
        [VehicleType.Economy] = 1.25m,
        [VehicleType.Sedan] = 1.75m,
        [VehicleType.SUV] = 2.50m
    };

    public decimal CalculateFare(Location pickup, Location dropoff, VehicleType vehicleType, double surgeMultiplier)
    {
        // Cast to decimal before monetary multiplication so cents stay exact (no binary float drift).
        var distanceKm = (decimal)pickup.DistanceToKm(dropoff);
        var baseFare = BaseFares.GetValueOrDefault(vehicleType, 2.50m);
        var ratePerKm = PerKmRates.GetValueOrDefault(vehicleType, 1.25m);

        var total = (baseFare + (distanceKm * ratePerKm)) * (decimal)Math.Max(1.0, surgeMultiplier);
        return Math.Round(total, 2, MidpointRounding.AwayFromZero);
    }
}

// -------------------- Trip Aggregate Root --------------------
public class Trip
{
    private readonly object _stateLock = new();

    public Guid Id { get; } = Guid.NewGuid();
    public Rider Rider { get; }
    public Driver? Driver { get; private set; }
    public Location Pickup { get; }
    public Location Dropoff { get; }
    public decimal EstimatedFare { get; }
    public TripStatus Status { get; private set; } = TripStatus.Requested;
    public DateTime CreatedAtUtc { get; } = DateTime.UtcNow;

    public Trip(Rider rider, Location pickup, Location dropoff, decimal estimatedFare)
    {
        Rider = rider ?? throw new ArgumentNullException(nameof(rider));
        Pickup = pickup;
        Dropoff = dropoff;
        EstimatedFare = estimatedFare;
    }

    public bool TryAssignDriver(Driver candidate)
    {
        // Lock ordering rule: always acquire Trip._stateLock FIRST, then Driver._availabilityLock
        // (via candidate.TryReserve()). Because Driver never locks Trip, AB-BA deadlocks cannot occur.
        lock (_stateLock)
        {
            // Atomic transition guard: ensures only the first thread to reach Requested wins.
            if (Status != TripStatus.Requested)
                return false;

            // Atomically reserve the driver so another concurrent trip cannot double-book them.
            if (!candidate.TryReserve())
                return false;

            Driver = candidate;
            Status = TripStatus.Accepted;
            return true;
        }
    }

    public void NotifyDriverArrived()
    {
        lock (_stateLock)
        {
            if (Status != TripStatus.Accepted)
                throw new InvalidOperationException($"Cannot mark arrived from status {Status}.");
            Status = TripStatus.DriverArrived;
        }
    }

    public void StartTrip()
    {
        lock (_stateLock)
        {
            if (Status != TripStatus.DriverArrived)
                throw new InvalidOperationException($"Cannot start trip from status {Status}.");
            Status = TripStatus.InProgress;
        }
    }

    public void CompleteTrip()
    {
        // Maintains the same Trip -> Driver lock ordering when releasing the driver.
        lock (_stateLock)
        {
            if (Status != TripStatus.InProgress)
                throw new InvalidOperationException($"Cannot complete trip from status {Status}.");
            Status = TripStatus.Completed;
            Driver?.Release();
        }
    }

    public void Cancel()
    {
        // Maintains the same Trip -> Driver lock ordering when freeing an assigned driver.
        lock (_stateLock)
        {
            if (Status == TripStatus.InProgress || Status == TripStatus.Completed)
                throw new InvalidOperationException("Cannot cancel active or finished trips.");
            Status = TripStatus.Cancelled;
            Driver?.Release();
        }
    }
}

// -------------------- Ride Hailing Service Orchestrator --------------------
public class RideHailingService
{
    private readonly ConcurrentDictionary<string, Driver> _drivers = new();
    private readonly ConcurrentDictionary<Guid, Trip> _trips = new();
    private readonly ISpatialIndex _spatialIndex;
    private readonly IDriverMatchingStrategy _matchingStrategy;
    private readonly IPricingStrategy _pricingStrategy;

    public RideHailingService(
        ISpatialIndex? spatialIndex = null,
        IDriverMatchingStrategy? matchingStrategy = null,
        IPricingStrategy? pricingStrategy = null)
    {
        _spatialIndex = spatialIndex ?? new GridSpatialIndex();
        _matchingStrategy = matchingStrategy ?? new NearestDriverMatchingStrategy();
        _pricingStrategy = pricingStrategy ?? new DynamicSurgePricingStrategy();
    }

    public void RegisterDriver(Driver driver)
    {
        _drivers[driver.Id] = driver;
        _spatialIndex.UpdateDriverLocation(driver.Id, driver.CurrentLocation);
    }

    public void UpdateDriverLocation(string driverId, Location location)
    {
        if (_drivers.TryGetValue(driverId, out var driver))
        {
            driver.CurrentLocation = location;
            _spatialIndex.UpdateDriverLocation(driverId, location);
        }
    }

    public Trip? RequestRide(
        Rider rider,
        Location dropoff,
        VehicleType vehicleType,
        double surgeMultiplier = 1.0,
        double searchRadiusKm = 5.0)
    {
        // Calculate the fare BEFORE matching or locking any driver:
        // this fails fast on bad inputs and freezes the quote without holding contention locks.
        var fare = _pricingStrategy.CalculateFare(rider.CurrentLocation, dropoff, vehicleType, surgeMultiplier);
        var request = new TripRequest(rider, rider.CurrentLocation, dropoff, vehicleType, surgeMultiplier);
        var trip = new Trip(rider, rider.CurrentLocation, dropoff, fare);

        // Query only the rider's grid square and surrounding neighbors instead of scanning all drivers.
        var nearbyIds = _spatialIndex.FindNearbyDriverIds(rider.CurrentLocation, searchRadiusKm);
        var localCandidates = nearbyIds
            .Select(id => _drivers.GetValueOrDefault(id))
            .Where(d => d is not null
                        && d.IsAvailable
                        && d.CurrentLocation.DistanceToKm(rider.CurrentLocation) <= searchRadiusKm)
            .Cast<Driver>()
            .ToList();

        var matchedDriver = _matchingStrategy.FindBestDriver(request, localCandidates);
        if (matchedDriver == null)
            return null; // No driver found in radius

        // Even if matchedDriver looked available a moment ago, TryAssignDriver locks Trip -> Driver
        // and verifies both states atomically. In production, loop over remaining candidates on false.
        if (trip.TryAssignDriver(matchedDriver))
        {
            _trips[trip.Id] = trip;
            return trip;
        }

        return null;
    }

    public Trip? GetTrip(Guid tripId) => _trips.GetValueOrDefault(tripId);
}
```

---

### Python (3.11+) Secondary Implementation

```python
from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from enum import Enum
import math
import threading
from typing import Dict, List, Optional, Set, Tuple
import uuid


class TripStatus(Enum):
    REQUESTED = "REQUESTED"
    ACCEPTED = "ACCEPTED"
    DRIVER_ARRIVED = "DRIVER_ARRIVED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


class VehicleType(Enum):
    ECONOMY = "ECONOMY"
    SEDAN = "SEDAN"
    SUV = "SUV"
    BIKE = "BIKE"


@dataclass(frozen=True)
class Location:
    # Coordinates use float because GPS positions are continuous approximations.
    latitude: float
    longitude: float

    def distance_to_km(self, other: Location) -> float:
        # Great-circle Haversine approximation: measures straight-line distance along a curved Earth
        # rather than assuming a flat map.
        earth_radius_km = 6371.0
        d_lat = math.radians(other.latitude - self.latitude)
        d_lon = math.radians(other.longitude - self.longitude)
        a = (math.sin(d_lat / 2) ** 2 +
             math.cos(math.radians(self.latitude)) * math.cos(math.radians(other.latitude)) *
             math.sin(d_lon / 2) ** 2)
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        return earth_radius_km * c


class Driver:
    def __init__(
        self,
        id: str,
        name: str,
        vehicle: VehicleType,
        rating: float,
        current_location: Location,
        is_available: bool = True,
    ):
        self.id = id
        self.name = name
        self.vehicle = vehicle
        self.rating = rating
        self.current_location = current_location
        self._is_available = is_available
        # Dedicated per-driver lock prevents two concurrent trips from double-booking this driver.
        # Driver never acquires a Trip lock, so Trip -> Driver lock ordering cannot deadlock.
        self._availability_lock = threading.RLock()

    @property
    def is_available(self) -> bool:
        with self._availability_lock:
            return self._is_available

    def try_reserve(self) -> bool:
        # Atomic check-and-set: exactly one racing caller wins reservation.
        with self._availability_lock:
            if not self._is_available:
                return False
            self._is_available = False
            return True

    def release(self) -> None:
        with self._availability_lock:
            self._is_available = True

    def set_availability(self, is_available: bool) -> None:
        with self._availability_lock:
            self._is_available = is_available


@dataclass
class Rider:
    id: str
    name: str
    current_location: Location


@dataclass(frozen=True)
class TripRequest:
    rider: Rider
    pickup: Location
    dropoff: Location
    vehicle_type: VehicleType
    surge_multiplier: float


# -------------------- Spatial Grid Index --------------------
class SpatialIndex(ABC):
    @abstractmethod
    def update_driver_location(self, driver_id: str, location: Location) -> None:
        pass

    @abstractmethod
    def find_nearby_driver_ids(self, center: Location, radius_km: float) -> List[str]:
        pass


class GridSpatialIndex(SpatialIndex):
    APPROX_KM_PER_DEGREE = 111.0

    def __init__(self, cell_size_degrees: float = 0.05):
        if cell_size_degrees <= 0:
            raise ValueError("cell_size_degrees must be positive")
        self._cell_size_degrees = cell_size_degrees
        self._lock = threading.RLock()
        self._buckets: Dict[Tuple[int, int], Set[str]] = {}
        self._driver_cells: Dict[str, Tuple[int, int]] = {}

    def _to_cell(self, location: Location) -> Tuple[int, int]:
        return (
            math.floor(location.latitude / self._cell_size_degrees),
            math.floor(location.longitude / self._cell_size_degrees),
        )

    def update_driver_location(self, driver_id: str, location: Location) -> None:
        new_cell = self._to_cell(location)
        with self._lock:
            old_cell = self._driver_cells.get(driver_id)
            if old_cell == new_cell:
                return
            if old_cell is not None:
                old_bucket = self._buckets.get(old_cell)
                if old_bucket is not None:
                    old_bucket.discard(driver_id)
                    if not old_bucket:
                        del self._buckets[old_cell]

            self._buckets.setdefault(new_cell, set()).add(driver_id)
            self._driver_cells[driver_id] = new_cell

    def find_nearby_driver_ids(self, center: Location, radius_km: float) -> List[str]:
        center_cell = self._to_cell(center)
        approx_km_per_cell = self._cell_size_degrees * self.APPROX_KM_PER_DEGREE
        # cell_span = 1 checks the rider's checkerboard square and all 8 surrounding squares (3x3).
        cell_span = max(1, math.ceil(radius_km / approx_km_per_cell))
        nearby: List[str] = []

        with self._lock:
            for d_lat in range(-cell_span, cell_span + 1):
                for d_lon in range(-cell_span, cell_span + 1):
                    bucket = self._buckets.get((center_cell[0] + d_lat, center_cell[1] + d_lon))
                    if bucket:
                        nearby.extend(bucket)

        return nearby


# -------------------- Strategy Pattern --------------------
class DriverMatchingStrategy(ABC):
    @abstractmethod
    def find_best_driver(self, request: TripRequest, candidates: List[Driver]) -> Optional[Driver]:
        pass


class NearestDriverMatchingStrategy(DriverMatchingStrategy):
    def find_best_driver(self, request: TripRequest, candidates: List[Driver]) -> Optional[Driver]:
        # Optimistic pre-filter only; authoritative reservation happens inside Trip.try_assign_driver.
        eligible = [
            d for d in candidates
            if d.is_available and d.vehicle == request.vehicle_type
        ]
        if not eligible:
            return None
        return min(eligible, key=lambda d: d.current_location.distance_to_km(request.pickup))


class PricingStrategy(ABC):
    @abstractmethod
    def calculate_fare(self, pickup: Location, dropoff: Location, vehicle_type: VehicleType, surge_multiplier: float) -> Decimal:
        pass


class DynamicSurgePricingStrategy(PricingStrategy):
    BASE_FARES = {
        VehicleType.BIKE: Decimal("1.50"),
        VehicleType.ECONOMY: Decimal("2.50"),
        VehicleType.SEDAN: Decimal("3.50"),
        VehicleType.SUV: Decimal("5.00"),
    }
    PER_KM_RATES = {
        VehicleType.BIKE: Decimal("0.75"),
        VehicleType.ECONOMY: Decimal("1.25"),
        VehicleType.SEDAN: Decimal("1.75"),
        VehicleType.SUV: Decimal("2.50"),
    }

    def calculate_fare(self, pickup: Location, dropoff: Location, vehicle_type: VehicleType, surge_multiplier: float) -> Decimal:
        # Use Decimal for currency so base-10 rounding stays exact with zero binary float drift.
        dist_km = Decimal(str(round(pickup.distance_to_km(dropoff), 2)))
        base = self.BASE_FARES.get(vehicle_type, Decimal("2.50"))
        per_km = self.PER_KM_RATES.get(vehicle_type, Decimal("1.25"))
        surge = Decimal(str(max(1.0, surge_multiplier)))

        fare = (base + (dist_km * per_km)) * surge
        return fare.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


# -------------------- Trip Aggregate Root --------------------
class Trip:
    def __init__(self, rider: Rider, pickup: Location, dropoff: Location, estimated_fare: Decimal):
        self.id = uuid.uuid4()
        self.rider = rider
        self.pickup = pickup
        self.dropoff = dropoff
        self.estimated_fare = estimated_fare
        self.status = TripStatus.REQUESTED
        self.driver: Optional[Driver] = None
        self.created_at = datetime.now(timezone.utc)
        self._lock = threading.RLock()

    def try_assign_driver(self, candidate: Driver) -> bool:
        # Strict lock ordering: ALWAYS lock Trip first, then Driver (via try_reserve).
        # Because Driver never acquires Trip._lock, AB-BA deadlocks are structurally impossible.
        with self._lock:
            # Atomic transition guard: only the first caller seeing REQUESTED can assign a driver.
            if self.status != TripStatus.REQUESTED:
                return False
            # Atomically reserve the driver so another concurrent trip cannot double-book them.
            if not candidate.try_reserve():
                return False

            self.driver = candidate
            self.status = TripStatus.ACCEPTED
            return True

    def notify_driver_arrived(self) -> None:
        with self._lock:
            if self.status != TripStatus.ACCEPTED:
                raise ValueError(f"Cannot mark arrived from {self.status.name}")
            self.status = TripStatus.DRIVER_ARRIVED

    def start_trip(self) -> None:
        with self._lock:
            if self.status != TripStatus.DRIVER_ARRIVED:
                raise ValueError(f"Cannot start trip from {self.status.name}")
            self.status = TripStatus.IN_PROGRESS

    def complete_trip(self) -> None:
        # Preserves the exact same Trip -> Driver lock ordering when releasing the driver.
        with self._lock:
            if self.status != TripStatus.IN_PROGRESS:
                raise ValueError(f"Cannot complete trip from {self.status.name}")
            self.status = TripStatus.COMPLETED
            if self.driver:
                self.driver.release()

    def cancel(self) -> None:
        # Preserves the exact same Trip -> Driver lock ordering when freeing an assigned driver.
        with self._lock:
            if self.status in (TripStatus.IN_PROGRESS, TripStatus.COMPLETED):
                raise ValueError("Cannot cancel active or completed trips.")
            self.status = TripStatus.CANCELLED
            if self.driver:
                self.driver.release()


# -------------------- Service Orchestrator --------------------
class RideHailingService:
    def __init__(
        self,
        spatial_index: Optional[SpatialIndex] = None,
        matching_strategy: Optional[DriverMatchingStrategy] = None,
        pricing_strategy: Optional[PricingStrategy] = None,
    ):
        self._drivers: Dict[str, Driver] = {}
        self._trips: Dict[uuid.UUID, Trip] = {}
        self._lock = threading.RLock()
        self._spatial_index = spatial_index or GridSpatialIndex()
        self._matching_strategy = matching_strategy or NearestDriverMatchingStrategy()
        self._pricing_strategy = pricing_strategy or DynamicSurgePricingStrategy()

    def register_driver(self, driver: Driver) -> None:
        with self._lock:
            self._drivers[driver.id] = driver
        self._spatial_index.update_driver_location(driver.id, driver.current_location)

    def update_driver_location(self, driver_id: str, location: Location) -> None:
        with self._lock:
            driver = self._drivers.get(driver_id)
            if driver is None:
                return
            driver.current_location = location
        self._spatial_index.update_driver_location(driver_id, location)

    def request_ride(
        self,
        rider: Rider,
        dropoff: Location,
        vehicle_type: VehicleType,
        surge_multiplier: float = 1.0,
        search_radius_km: float = 5.0,
    ) -> Optional[Trip]:
        # Compute the fare BEFORE driver matching so invalid pricing fails fast
        # and the rider's quote is frozen without holding any driver or trip lock.
        fare = self._pricing_strategy.calculate_fare(
            rider.current_location, dropoff, vehicle_type, surge_multiplier
        )
        request = TripRequest(rider, rider.current_location, dropoff, vehicle_type, surge_multiplier)
        trip = Trip(rider, rider.current_location, dropoff, fare)

        # Look up only drivers in the rider's grid square and surrounding neighbors.
        nearby_ids = self._spatial_index.find_nearby_driver_ids(rider.current_location, search_radius_km)
        with self._lock:
            candidates = [
                self._drivers[d_id]
                for d_id in nearby_ids
                if d_id in self._drivers
                and self._drivers[d_id].is_available
                and self._drivers[d_id].current_location.distance_to_km(rider.current_location) <= search_radius_km
            ]

        matched = self._matching_strategy.find_best_driver(request, candidates)
        if not matched:
            return None

        # Even if matched looked free moments ago, try_assign_driver locks Trip -> Driver
        # and validates both states atomically. In production, retry the next ranked driver on False.
        if trip.try_assign_driver(matched):
            with self._lock:
                self._trips[trip.id] = trip
            return trip

        return None
```

---

## 🏛️ Phase 6: Extensibility Drill & Edge Cases

| Edge Case | Failure Mode / Trap | Production Solution |
| :--- | :--- | :--- |
| **Driver Acceptance Race** | Two drivers accept the same ride within 5ms. | The `Trip.TryAssignDriver` method holds the trip instance lock and checks `Status == Requested` atomically. Only the first wins; the second receives `false`. |
| **Concurrent Driver Double-Booking** | Two riders request rides at the exact same moment and both see the same `driver.IsAvailable == true`. | `Trip.TryAssignDriver` acquires `Trip` lock first and then calls `Driver.TryReserve()` under `Driver._availabilityLock`. Exactly one trip succeeds; the other gets `false` and can retry the next candidate. |
| **Driver Drops Out After Accept** | Driver cancels after accepting, leaving rider stranded. | Trip reverts from `Accepted` back to `Requested`; automatic re-dispatch triggered with prior driver blacklisted for this request. |
| **Surge Price Bait-and-Switch** | Surge multiplier jumps between ride quotation and driver confirmation. | Freeze the quoted fare for 2 minutes using an idempotent `QuoteToken`. |
| **Zero Nearby Drivers** | System hangs or throws null reference. | Return `null` gracefully; client UI displays "No drivers available. Retrying...". |
| **GPS Jitter & Fake Telemetry** | Driver reports coordinates across the world due to GPS glitch. | Validate maximum plausible vehicle speed (`<= 150 km/h`); discard anomalous updates exceeding speed thresholds. |

### What to Say in the Interview

- **Spatial Grid vs. Geohash vs. QuadTree vs. H3:**
  > *"For an in-memory interview prototype, a fixed-size **Spatial Grid** is simple, fast (`O(1)` bucket math), and easy to reason about. At production scale, **Geohash** gives compact string prefixes that work nicely in Redis sorted sets, though you still have to query 8 neighbors to avoid boundary misses. **QuadTrees** adapt well when driver density varies wildly between Manhattan and rural highways, at the cost of rebalancing complexity under frequent GPS writes. **Uber H3** replaces squares with **hexagons**, so every neighbor is equidistant from the center cell—no awkward diagonal corners—which is why modern ride-hailing platforms favor it for both matching and surge-pricing zones."*
- **Idempotent `QuoteToken` Fare Locking:**
  > *"Notice we calculate the fare before matching a driver. In production, the quote endpoint returns an immutable `QuoteToken` (for example, a signed payload or short-lived Redis record with a 2-minute TTL containing pickup, dropoff, vehicle type, locked fare, and an idempotency key). When the rider taps Confirm, the dispatch service verifies the token rather than recalculating surge on the fly, so a sudden demand spike never surprises the rider—and double-tapping Confirm replays the same trip instead of booking two rides."*
