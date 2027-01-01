# 19. Amazon Locker Management System: Best-Fit Allocation, State Machine & TTL Sweep

> **Problem Scope:** Design an automated Amazon Hub Locker / Smart Delivery Kiosk that matches packages to compartments using a Best-Fit Strategy, enforces safe compartment lifecycle transitions (`Available -> Reserved -> Occupied -> Expired`), issues time-bound cryptographic 6-digit OTP codes, and coordinates concurrent access through compartment-level locking.

> [!TIP]
> **One-Minute Intuition (Smart Post-Office Cubbies):** Imagine running a busy wall of smart post-office cubbies where couriers drop off envelopes and large suitcases all day. You would never tuck a thin letter into your last giant suitcase cubby, because the next person carrying a suitcase would be locked out and you would have to haul their box back to the depot. Instead, you always pick the tightest cubby that still fits the parcel—rotating the box if it is safe to do so. Just as importantly, each cubby door has its own independent latch, so two neighbors can open adjacent doors at the exact same moment without waiting for a single master key to be passed down the aisle.

---

## 🏛️ Phase 1: Requirements & Non-Functional Requirements (NFRs)

An automated parcel locker lives or dies by how well it protects its scarcest physical asset: Extra-Large compartment capacity. Every time a small envelope lands in an oversized slot, an expensive home redelivery becomes far more likely later that afternoon. Because the physical hardware is fixed once bolted to a grocery store wall, the allocation rules, expiration windows, and door-locking model must squeeze maximum throughput out of every square centimeter of steel while still keeping pickup simple and tamper-resistant.

### Functional Requirements
1. **Standardized Compartment Sizes:** Each kiosk contains a fixed bank of compartments grouped into four standard sizes: `Small`, `Medium`, `Large`, and `ExtraLarge`. Every compartment also records its exact internal `Width`, `Height`, and `Depth` in centimeters so allocation can validate real geometry instead of relying on rough labels alone.
2. **Best-Fit Allocation (Strategy Pattern):** When a courier scans a parcel, the system must assign the smallest available compartment that fits the package's 3D bounding dimensions. By default, a package may be rotated 90 degrees onto any side to find a tighter match, though callers can disable rotation for fragile `"This Side Up"` parcels.
3. **Cryptographic OTP Generation:** Upon deposit, the kiosk generates a secure, unpredictable 6-digit numeric pickup code that remains valid for a configurable Time-To-Live (TTL), typically 72 hours.
4. **Pickup Verification:** When a customer enters their locker ID and 6-digit code, the system verifies the code using a constant-time comparison, unlatches that compartment's door, clears the package metadata, and returns the locker to `Available` only after door sensors confirm the parcel was removed and the door shut.
5. **Expiration Sweep Worker:** A background worker periodically scans occupied compartments whose 72-hour pickup window has elapsed. Expired compartments transition to `Expired`, trigger customer and return-logistics notifications, and wait for courier collection before returning to service.

### Non-Functional Requirements
1. **Compartment Lock Striping:** Couriers dropping off packages and customers picking up orders at different doors must run in parallel without stalling behind a single kiosk-wide lock.
2. **Edge Hardware & Offline Tolerance:** A kiosk bolted outside a convenience store will occasionally lose cellular or Wi-Fi connectivity, so pickup verification should support deterministic HMAC-based offline validation without calling the cloud on every door unlock.
3. **Sensor Verification & Fault Safety:** Logical state transitions must reflect physical reality. A compartment should only become `Occupied` after optical sensors confirm the package is inside and the door latch is closed, and any stuck or ajar door must transition to `UnderMaintenance` rather than corrupting inventory.
4. **Deterministic Testability:** Time-dependent behaviors such as 72-hour TTL expirations should rely on an injected clock (`TimeProvider` in .NET or a clock callable in Python) rather than hard-coded system time calls, allowing unit tests to fast-forward days in milliseconds.

---

## 🏛️ Phase 2: Core Domain Contracts

Keeping the core domain contracts thin makes it easy to swap allocation rules, notification channels, or time sources without touching core locker state logic. Notice that `Dimensions` carries an explicit `allowRotation` option so the system can rotate standard cardboard boxes onto any orthogonal face while still respecting upright orientation rules for fragile items.

```csharp
public enum LockerSize { Small = 1, Medium = 2, Large = 3, ExtraLarge = 4 }
public enum LockerState { Available, Reserved, Occupied, Expired, UnderMaintenance }

public readonly record struct Dimensions(double WidthCm, double HeightCm, double DepthCm);

public interface ILockerAllocationStrategy
{
    Locker? SelectLocker(IEnumerable<Locker> candidateLockers, Package package);
}

public interface INotificationService
{
    Task SendPickupCodeAsync(string email, string lockerId, PickupCode code);
    Task SendExpiredNoticeAsync(string email, string packageId);
}
```

---

## 🏛️ Phase 3: Class & State Modeling

An explicit lifecycle state machine is what prevents two of the nastiest bugs in physical locker systems: **double-booking** and **ghost packages**. Double-booking happens when two couriers scan parcels at the same instant and both receive the same `Available` locker; introducing an intermediate `Reserved` state guarantees the first courier claims ownership immediately before walking to the door. Ghost packages happen when a courier walks away mid-drop-off or a door sensor fails to latch; because every transition is strictly guarded, a timed-out reservation automatically returns to `Available`, and a failed physical check quarantines the compartment in `UnderMaintenance` rather than leaving phantom inventory behind.

### Compartment Lifecycle State Machine
```mermaid
stateDiagram-v2
    [*] --> Available: Initialize or restock
    Available --> Reserved: Courier reserves slot
    Reserved --> Occupied: Package deposited and door shut
    Reserved --> Available: Reservation timeout after 15m
    Occupied --> Available: Valid OTP and door shut
    Occupied --> Expired: 72h pickup window elapsed
    Expired --> Available: Courier collects return
    Occupied --> UnderMaintenance: Door ajar or sensor fault
    UnderMaintenance --> Available: Technician clears fault
```

### Domain Class Diagram
```mermaid
classDiagram
    direction TB

    class Dimensions {
        <<struct>>
        +double WidthCm
        +double HeightCm
        +double DepthCm
        +FitsWithin(Dimensions container, bool allowRotation) bool
    }

    class Package {
        +string PackageId
        +Dimensions Dimensions
        +string CustomerEmail
        +bool AllowRotation
    }

    class PickupCode {
        +string Code
        +DateTimeOffset ExpiresAtUtc
        +IsValid(string input, DateTimeOffset nowUtc) bool
    }

    class Locker {
        <<IDisposable>>
        +string Id
        +LockerSize Size
        +Dimensions Dimensions
        +LockerState State
        +Package CurrentPackage
        +PickupCode CurrentPickupCode
        +SemaphoreSlim GateLock
        +Reserve() bool
        +ReleaseReservation()
        +Deposit(Package, PickupCode, DateTimeOffset)
        +VerifyAndPickup(string code, DateTimeOffset) bool
        +MarkExpired()
        +MarkUnderMaintenance()
        +Dispose()
    }

    class ILockerAllocationStrategy {
        <<interface>>
        +SelectLocker(IEnumerable~Locker~, Package) Locker
    }

    class BestFitAllocationStrategy {
        +SelectLocker(IEnumerable~Locker~, Package) Locker
    }

    class AmazonLockerKioskService {
        <<IDisposable>>
        -ConcurrentDictionary~string, Locker~ _lockers
        -ILockerAllocationStrategy _allocationStrategy
        -INotificationService _notificationService
        -TimeProvider _timeProvider
        -SemaphoreSlim _allocationMutex
        +DepositPackageAsync(Package, TimeSpan) Task~string~
        +PickupPackageAsync(string, string) Task~bool~
        +SweepExpiredPackagesAsync() Task
        +Dispose()
    }

    Locker o-- Dimensions
    Locker o-- Package
    Locker o-- PickupCode
    Package o-- Dimensions
    ILockerAllocationStrategy <|.. BestFitAllocationStrategy
    AmazonLockerKioskService o-- Locker
    AmazonLockerKioskService o-- ILockerAllocationStrategy
```

---

## 🏛️ Phase 4: Patterns & Concurrency Architecture

The biggest concurrency trap in a kiosk system is choosing between a single global lock that is too slow and lock-free updates that double-book compartments. A **two-tier locking design** solves both problems cleanly: the kiosk holds a brief global mutex only during the in-memory step of choosing an `Available` compartment and flipping it to `Reserved`. The moment that flag changes, the global mutex is released so other couriers can immediately claim different doors. Physical door operations, OTP generation, and notification calls happen under that single compartment's own `GateLock`, which means slow hardware latches or customer typing delays never freeze the rest of the wall.

1. **Strategy Pattern (`ILockerAllocationStrategy`):** Decoupling placement rules behind an interface lets the business switch between `BestFit`, waist-height accessibility preferences, or energy-efficient thermal zones without modifying the core kiosk orchestrator. In our primary strategy, `BestFitAllocationStrategy` filters to `Available` compartments that fit the package's dimensions (respecting 3D rotation rules) and sorts by `LockerSize` first and exact `VolumeCm3` second so oversized slots stay protected.
2. **Two-Tier Synchronization:** Tier 1 (`_allocationMutex`) guards candidate selection and the atomic `Available -> Reserved` transition in microseconds. Tier 2 (each `Locker`'s `GateLock`) stripes concurrency at the physical door level, allowing a courier to load Locker A1 while a customer unlocks Locker C4 at the same moment. Because both locks implement `SemaphoreSlim`, both `Locker` and `AmazonLockerKioskService` implement `IDisposable` to release OS wait handles cleanly on shutdown.
3. **Double-Checked Background Expiration Sweep:** A periodic worker scans for compartments past their 72-hour window without holding the global allocation mutex. It reads each locker's candidate state optimistically, then acquires that locker's `GateLock` and re-verifies that it is still `Occupied` and expired before marking it `Expired`. That double-check prevents a race where a customer successfully picks up a parcel a millisecond before the sweep sends an expiration email.
4. **3D Rotation Matching Rule:** When `allowRotation` is `true`, a box can be rotated orthogonally onto any of its six axis-aligned orientations. Rather than writing six messy `if` branches, sorting both the package's three edges `(p1, p2, p3)` and the container's three edges `(c1, c2, c3)` in ascending order reduces the check to three simple comparisons: `p1 <= c1 && p2 <= c2 && p3 <= c3`. If a package is labeled `"This Side Up"`, setting `allowRotation` to `false` falls back to strict axis-by-axis matching so height stays upright.

---

## 🏛️ Phase 5: Production-Ready Idiomatic Implementations

When translating the design into production code, two practical failure modes deserve special attention: **partial deposits** and **sensor or security faults**. A partial deposit happens when the allocation step reserves a locker, but the physical door fails to open or the courier abandons the parcel; wrapping the deposit block in error handling ensures the reservation rolls back to `Available` instead of leaking capacity. Likewise, security checks should never use short-circuit string equality for OTP verification, because subtle timing differences can leak matching prefixes to an attacker. Both implementations below therefore use constant-time comparison (`CryptographicOperations.FixedTimeEquals` in C# and `secrets.compare_digest` in Python) and inject a clock source (`TimeProvider` in .NET 8/9) so 72-hour expiration sweeps stay completely deterministic in automated tests.

### C# (.NET 8 / 9) Primary Implementation

```csharp
using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using System.Threading;
using System.Threading.Tasks;

namespace AmazonLockerEngine;

public enum LockerSize { Small = 1, Medium = 2, Large = 3, ExtraLarge = 4 }
public enum LockerState { Available, Reserved, Occupied, Expired, UnderMaintenance }

public readonly record struct Dimensions(double WidthCm, double HeightCm, double DepthCm)
{
    public double VolumeCm3 => WidthCm * HeightCm * DepthCm;

    // When allowRotation is true, we sort both sets of 3D edges so any 90-degree
    // orthogonal orientation is tested in O(1) without six branching permutations.
    public bool FitsWithin(Dimensions container, bool allowRotation = true)
    {
        if (!allowRotation)
        {
            return WidthCm <= container.WidthCm
                && HeightCm <= container.HeightCm
                && DepthCm <= container.DepthCm;
        }

        Span<double> pkg = [WidthCm, HeightCm, DepthCm];
        Span<double> box = [container.WidthCm, container.HeightCm, container.DepthCm];
        pkg.Sort();
        box.Sort();

        return pkg[0] <= box[0] && pkg[1] <= box[1] && pkg[2] <= box[2];
    }
}

public sealed record Package(
    string PackageId,
    Dimensions Dimensions,
    string CustomerEmail,
    bool AllowRotation = true);

public sealed record PickupCode
{
    public string Code { get; }
    public DateTimeOffset ExpiresAtUtc { get; }

    public PickupCode(string code, DateTimeOffset expiresAtUtc)
    {
        Code = code ?? throw new ArgumentNullException(nameof(code));
        ExpiresAtUtc = expiresAtUtc;
    }

    public static PickupCode Generate(TimeSpan validity, DateTimeOffset nowUtc)
    {
        // RandomNumberGenerator avoids predictable PRNG seeds used by System.Random.
        int num = RandomNumberGenerator.GetInt32(100_000, 1_000_000);
        return new PickupCode(num.ToString("D6"), nowUtc.Add(validity));
    }

    public bool IsValid(string inputCode, DateTimeOffset nowUtc)
    {
        if (nowUtc > ExpiresAtUtc || string.IsNullOrEmpty(inputCode))
            return false;

        // Constant-time comparison prevents timing side-channel leaks on prefix matches.
        byte[] expectedBytes = Encoding.UTF8.GetBytes(Code);
        byte[] actualBytes = Encoding.UTF8.GetBytes(inputCode);
        return expectedBytes.Length == actualBytes.Length
            && CryptographicOperations.FixedTimeEquals(expectedBytes, actualBytes);
    }
}

// -------------------- Domain Entity: Locker --------------------
public sealed class Locker : IDisposable
{
    private bool _disposed;

    public string Id { get; }
    public LockerSize Size { get; }
    public Dimensions Dimensions { get; }
    public LockerState State { get; private set; } = LockerState.Available;
    public Package? CurrentPackage { get; private set; }
    public PickupCode? CurrentPickupCode { get; private set; }
    public DateTimeOffset? DepositedAtUtc { get; private set; }

    // Per-compartment gate lock allows parallel door access across adjacent lockers.
    public SemaphoreSlim GateLock { get; } = new(1, 1);

    public Locker(string id, LockerSize size, Dimensions dimensions)
    {
        Id = id ?? throw new ArgumentNullException(nameof(id));
        Size = size;
        Dimensions = dimensions;
    }

    public bool CanFit(Package package) =>
        package.Dimensions.FitsWithin(Dimensions, package.AllowRotation);

    public bool Reserve()
    {
        if (State != LockerState.Available) return false;
        State = LockerState.Reserved;
        return true;
    }

    // Rolls back a reservation if the courier cancels or a physical door fault occurs.
    public void ReleaseReservation()
    {
        if (State == LockerState.Reserved)
            State = LockerState.Available;
    }

    public void Deposit(Package package, PickupCode code, DateTimeOffset nowUtc)
    {
        if (State != LockerState.Reserved && State != LockerState.Available)
            throw new InvalidOperationException($"Cannot deposit in locker {Id} in state {State}");

        CurrentPackage = package;
        CurrentPickupCode = code;
        DepositedAtUtc = nowUtc;
        State = LockerState.Occupied;
    }

    public bool VerifyAndPickup(string code, DateTimeOffset nowUtc)
    {
        if (State != LockerState.Occupied || CurrentPickupCode is null)
            return false;

        if (!CurrentPickupCode.IsValid(code, nowUtc))
            return false;

        CurrentPackage = null;
        CurrentPickupCode = null;
        DepositedAtUtc = null;
        State = LockerState.Available;
        return true;
    }

    public void MarkExpired()
    {
        if (State == LockerState.Occupied)
            State = LockerState.Expired;
    }

    public void MarkUnderMaintenance()
    {
        State = LockerState.UnderMaintenance;
    }

    public void Dispose()
    {
        if (_disposed) return;
        GateLock.Dispose();
        _disposed = true;
    }
}

// -------------------- Strategy Pattern --------------------
public interface ILockerAllocationStrategy
{
    Locker? SelectLocker(IEnumerable<Locker> candidateLockers, Package package);
}

public sealed class BestFitAllocationStrategy : ILockerAllocationStrategy
{
    public Locker? SelectLocker(IEnumerable<Locker> candidateLockers, Package package)
    {
        return candidateLockers
            .Where(l => l.State == LockerState.Available && l.CanFit(package))
            .OrderBy(l => l.Size)
            .ThenBy(l => l.Dimensions.VolumeCm3)
            .FirstOrDefault();
    }
}

// -------------------- Notification Service --------------------
public interface INotificationService
{
    Task SendPickupCodeAsync(string email, string lockerId, PickupCode code);
    Task SendExpiredNoticeAsync(string email, string packageId);
}

public sealed class ConsoleNotificationService : INotificationService
{
    public Task SendPickupCodeAsync(string email, string lockerId, PickupCode code)
    {
        Console.WriteLine($"[EMAIL -> {email}]: Locker {lockerId} assigned. Code: {code.Code} (Expires {code.ExpiresAtUtc:O})");
        return Task.CompletedTask;
    }

    public Task SendExpiredNoticeAsync(string email, string packageId)
    {
        Console.WriteLine($"[EMAIL -> {email}]: Package {packageId} pickup window expired. Marked for return.");
        return Task.CompletedTask;
    }
}

// -------------------- Kiosk Orchestration Service --------------------
public sealed class AmazonLockerKioskService : IDisposable
{
    private readonly ConcurrentDictionary<string, Locker> _lockers = new();
    private readonly ILockerAllocationStrategy _allocationStrategy;
    private readonly INotificationService _notificationService;
    private readonly TimeProvider _timeProvider;
    private readonly SemaphoreSlim _allocationMutex = new(1, 1);
    private bool _disposed;

    public AmazonLockerKioskService(
        IEnumerable<Locker> initialLockers,
        ILockerAllocationStrategy allocationStrategy,
        INotificationService notificationService,
        TimeProvider? timeProvider = null)
    {
        _allocationStrategy = allocationStrategy ?? throw new ArgumentNullException(nameof(allocationStrategy));
        _notificationService = notificationService ?? throw new ArgumentNullException(nameof(notificationService));
        // Injecting TimeProvider makes 72-hour TTL sweep tests instant and deterministic.
        _timeProvider = timeProvider ?? TimeProvider.System;

        foreach (var locker in initialLockers)
        {
            _lockers.TryAdd(locker.Id, locker);
        }
    }

    public async Task<string?> DepositPackageAsync(Package package, TimeSpan validity)
    {
        Locker? selectedLocker = null;

        // Tier 1: Hold global mutex only long enough to select and reserve a compartment.
        await _allocationMutex.WaitAsync();
        try
        {
            selectedLocker = _allocationStrategy.SelectLocker(_lockers.Values, package);
            if (selectedLocker is null) return null; // No suitable locker available
            selectedLocker.Reserve();
        }
        finally
        {
            _allocationMutex.Release();
        }

        // Tier 2: Acquire only this locker's gate lock so adjacent doors remain unblocked.
        await selectedLocker.GateLock.WaitAsync();
        try
        {
            DateTimeOffset nowUtc = _timeProvider.GetUtcNow();
            var code = PickupCode.Generate(validity, nowUtc);
            selectedLocker.Deposit(package, code, nowUtc);
            await _notificationService.SendPickupCodeAsync(package.CustomerEmail, selectedLocker.Id, code);
            return selectedLocker.Id;
        }
        catch
        {
            // Prevent ghost reservations if a deposit or notification step fails mid-flight.
            selectedLocker.ReleaseReservation();
            throw;
        }
        finally
        {
            selectedLocker.GateLock.Release();
        }
    }

    public async Task<bool> PickupPackageAsync(string lockerId, string pickupCode)
    {
        if (!_lockers.TryGetValue(lockerId, out var locker))
            return false;

        await locker.GateLock.WaitAsync();
        try
        {
            return locker.VerifyAndPickup(pickupCode, _timeProvider.GetUtcNow());
        }
        finally
        {
            locker.GateLock.Release();
        }
    }

    public async Task SweepExpiredPackagesAsync()
    {
        DateTimeOffset nowUtc = _timeProvider.GetUtcNow();
        foreach (var locker in _lockers.Values)
        {
            if (locker.State == LockerState.Occupied && locker.CurrentPickupCode is not null)
            {
                if (nowUtc > locker.CurrentPickupCode.ExpiresAtUtc)
                {
                    await locker.GateLock.WaitAsync();
                    try
                    {
                        // Double-check state inside the lock in case pickup completed concurrently.
                        if (locker.State == LockerState.Occupied
                            && locker.CurrentPickupCode is not null
                            && _timeProvider.GetUtcNow() > locker.CurrentPickupCode.ExpiresAtUtc)
                        {
                            var pkg = locker.CurrentPackage;
                            locker.MarkExpired();
                            if (pkg is not null)
                            {
                                await _notificationService.SendExpiredNoticeAsync(pkg.CustomerEmail, pkg.PackageId);
                            }
                        }
                    }
                    finally
                    {
                        locker.GateLock.Release();
                    }
                }
            }
        }
    }

    public void Dispose()
    {
        if (_disposed) return;
        _allocationMutex.Dispose();
        foreach (var locker in _lockers.Values)
        {
            locker.Dispose();
        }
        _disposed = true;
    }
}
```

---

### Python (3.11+) Secondary Implementation

```python
from __future__ import annotations
from abc import ABC, abstractmethod
import asyncio
from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
from enum import Enum
import secrets
from typing import Callable, Dict, List, Optional

class LockerSize(Enum):
    SMALL = 1
    MEDIUM = 2
    LARGE = 3
    EXTRA_LARGE = 4

class LockerState(Enum):
    AVAILABLE = "AVAILABLE"
    RESERVED = "RESERVED"
    OCCUPIED = "OCCUPIED"
    EXPIRED = "EXPIRED"
    UNDER_MAINTENANCE = "UNDER_MAINTENANCE"

@dataclass(frozen=True)
class Dimensions:
    width_cm: float
    height_cm: float
    depth_cm: float

    @property
    def volume_cm3(self) -> float:
        return self.width_cm * self.height_cm * self.depth_cm

    def fits_within(self, container: Dimensions, allow_rotation: bool = True) -> bool:
        # Sorting all three edges checks every 90-degree orthogonal rotation cleanly.
        if not allow_rotation:
            return (
                self.width_cm <= container.width_cm
                and self.height_cm <= container.height_cm
                and self.depth_cm <= container.depth_cm
            )
        pkg_edges = sorted((self.width_cm, self.height_cm, self.depth_cm))
        box_edges = sorted((container.width_cm, container.height_cm, container.depth_cm))
        return all(p <= c for p, c in zip(pkg_edges, box_edges))

@dataclass(frozen=True)
class Package:
    package_id: str
    dimensions: Dimensions
    customer_email: str
    allow_rotation: bool = True

@dataclass(frozen=True)
class PickupCode:
    code: str
    expires_at_utc: datetime

    @classmethod
    def generate(cls, validity: timedelta, now_utc: datetime) -> PickupCode:
        # secrets.randbelow uses OS cryptographic randomness rather than Mersenne Twister.
        code_int = secrets.randbelow(900_000) + 100_000
        return cls(code=f"{code_int:06d}", expires_at_utc=now_utc + validity)

    def is_valid(self, input_code: str, now_utc: datetime) -> bool:
        # compare_digest enforces constant-time comparison against timing attacks.
        return now_utc <= self.expires_at_utc and secrets.compare_digest(self.code, input_code)

# -------------------- Domain Entity: Locker --------------------
class Locker:
    def __init__(self, locker_id: str, size: LockerSize, dimensions: Dimensions):
        self.id = locker_id
        self.size = size
        self.dimensions = dimensions
        self.state = LockerState.AVAILABLE
        self.current_package: Optional[Package] = None
        self.current_pickup_code: Optional[PickupCode] = None
        self.deposited_at_utc: Optional[datetime] = None
        self.gate_lock = asyncio.Lock()

    def can_fit(self, package: Package) -> bool:
        return package.dimensions.fits_within(self.dimensions, package.allow_rotation)

    def reserve(self) -> bool:
        if self.state != LockerState.AVAILABLE:
            return False
        self.state = LockerState.RESERVED
        return True

    def release_reservation(self) -> None:
        if self.state == LockerState.RESERVED:
            self.state = LockerState.AVAILABLE

    def deposit(self, package: Package, code: PickupCode, now_utc: datetime) -> None:
        if self.state not in (LockerState.RESERVED, LockerState.AVAILABLE):
            raise ValueError(f"Cannot deposit in locker {self.id} with state {self.state}")
        self.current_package = package
        self.current_pickup_code = code
        self.deposited_at_utc = now_utc
        self.state = LockerState.OCCUPIED

    def verify_and_pickup(self, input_code: str, now_utc: datetime) -> bool:
        if self.state != LockerState.OCCUPIED or not self.current_pickup_code:
            return False
        if not self.current_pickup_code.is_valid(input_code, now_utc):
            return False

        self.current_package = None
        self.current_pickup_code = None
        self.deposited_at_utc = None
        self.state = LockerState.AVAILABLE
        return True

    def mark_expired(self) -> None:
        if self.state == LockerState.OCCUPIED:
            self.state = LockerState.EXPIRED

# -------------------- Strategy Pattern --------------------
class LockerAllocationStrategy(ABC):
    @abstractmethod
    def select_locker(self, candidates: List[Locker], package: Package) -> Optional[Locker]:
        pass

class BestFitAllocationStrategy(LockerAllocationStrategy):
    def select_locker(self, candidates: List[Locker], package: Package) -> Optional[Locker]:
        available_fitting = [
            l for l in candidates
            if l.state == LockerState.AVAILABLE and l.can_fit(package)
        ]
        if not available_fitting:
            return None
        return min(available_fitting, key=lambda l: (l.size.value, l.dimensions.volume_cm3))

# -------------------- Service Orchestrator --------------------
class AmazonLockerKioskService:
    def __init__(
        self,
        initial_lockers: List[Locker],
        allocation_strategy: LockerAllocationStrategy,
        clock: Optional[Callable[[], datetime]] = None,
    ):
        self._lockers: Dict[str, Locker] = {l.id: l for l in initial_lockers}
        self._strategy = allocation_strategy
        self._clock: Callable[[], datetime] = clock or (lambda: datetime.now(timezone.utc))
        self._allocation_mutex = asyncio.Lock()

    async def deposit_package(self, package: Package, validity: timedelta) -> Optional[str]:
        # Tier 1: Hold global allocation mutex briefly to avoid double-booking.
        async with self._allocation_mutex:
            selected = self._strategy.select_locker(list(self._lockers.values()), package)
            if not selected:
                return None
            selected.reserve()

        # Tier 2: Per-compartment lock keeps unrelated doors open concurrently.
        async with selected.gate_lock:
            try:
                now_utc = self._clock()
                code = PickupCode.generate(validity, now_utc)
                selected.deposit(package, code, now_utc)
                return selected.id
            except Exception:
                selected.release_reservation()
                raise

    async def pickup_package(self, locker_id: str, code: str) -> bool:
        locker = self._lockers.get(locker_id)
        if not locker:
            return False

        async with locker.gate_lock:
            return locker.verify_and_pickup(code, self._clock())

    async def sweep_expired_packages(self) -> List[str]:
        expired_ids: List[str] = []
        now_utc = self._clock()
        for locker in self._lockers.values():
            if locker.state == LockerState.OCCUPIED and locker.current_pickup_code:
                if now_utc > locker.current_pickup_code.expires_at_utc:
                    async with locker.gate_lock:
                        # Re-check inside the lock to avoid racing a concurrent pickup.
                        if (
                            locker.state == LockerState.OCCUPIED
                            and locker.current_pickup_code
                            and self._clock() > locker.current_pickup_code.expires_at_utc
                        ):
                            locker.mark_expired()
                            expired_ids.append(locker.id)
        return expired_ids
```

---

## 🏛️ Phase 6: Extensibility Drill, Offline Talk Track & Edge Cases

### Interview Talk Track: Offline HMAC Verification
When an interviewer asks *"What happens if the kiosk loses internet connectivity right before a customer arrives?"*, explain a shared-secret offline fallback clearly:

> "Rather than making every door unlock depend on a live cloud round-trip, the kiosk hardware can store a rotated daily symmetric secret provisioned during its last healthy sync. When the cloud assigns a package to Locker B4, it derives a deterministic 6-digit pickup code by hashing `PackageId + LockerId + ExpiryBucket` with `HMAC-SHA256` and truncating the digest. When the customer arrives offline, the kiosk computes the exact same HMAC locally using its sealed hardware secret and verifies the result in constant time—zero network call needed. The kiosk logs the unlock event into an append-only local journal, marks the door `Available` locally, and replays that pickup event to the cloud once connectivity returns."

### Production Edge Cases

| Edge Case | Failure Mode / Trap | Production Solution |
| :--- | :--- | :--- |
| **All Compatible Lockers Full** | A package cannot fit anywhere, causing an unhandled exception that stalls the courier app. | Return `null` gracefully and prompt the delivery workflow to reroute the parcel to a nearby kiosk or home delivery. |
| **Package Exceeds Declared Size** | A courier attempts to force an oversized box into a `Small` compartment using stale catalog dimensions. | Optical beam sensors detect the door obstruction, abort the deposit, call `ReleaseReservation()`, and re-run allocation for the next size tier up. |
| **Offline Kiosk Operation** | Cellular or Wi-Fi drops at the kiosk location while customers are waiting to pick up orders. | Validate OTPs locally using a truncated `HMAC-SHA256` token derived from a daily hardware secret, then sync unlock events when back online. |
| **Tampered / Guessed OTP** | An attacker brute-forces 6-digit codes or measures subtle comparison timing differences. | Compare codes in constant time (`CryptographicOperations.FixedTimeEquals` / `secrets.compare_digest`) and lock the compartment for 15 minutes after 3 failed attempts. |
| **Door Left Ajar After Pickup** | A customer grabs their package and walks away without pushing the latch closed. | Trigger an audible reminder after 30 seconds and transition the compartment to `UnderMaintenance` until the door-closed sensor resets. |
