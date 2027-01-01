# 22. Hotel Management System: Date Range Overlaps, Dynamic Pricing & State Lifecycle

> **Problem Scope:** Design a Hotel Management System managing room inventory across tiers (`Standard`, `Deluxe`, `Suite`), concurrent date range reservations (`[CheckIn, CheckOut)` interval overlap), dynamic pricing strategies (seasonal rates, VIP loyalty discounts), and room housekeeping lifecycles (`Available -> Reserved -> Occupied -> Cleaning`).

---

## 🏛️ Phase 1: Requirements & Non-Functional Requirements (NFRs)

A hotel management system follows a guest through a clear, end-to-end journey: first searching for an open room across a desired date range, then locking in a reservation at a calculated price, checking in on arrival day, checking out when the stay ends, and handing the room over to housekeeping so it can welcome the next visitor. Before writing any code, we need to separate the core booking rules from the concurrency and precision guarantees that keep a busy front desk accurate under peak traffic.

Picture a classic front-desk pegboard and timeline calendar behind the reception counter. Every physical room gets its own hook and binder clip holding a stack of sticky-note bookings. Each sticky note represents a guest's stay, starting on check-in afternoon and ending on check-out morning. Because check-out happens in the morning and the next guest's check-in happens in the afternoon, the outgoing guest's final morning is naturally freed up for the incoming guest without leaving an artificial gap day in between. That physical rule maps directly to the half-open date interval `[CheckIn, CheckOut)`, where the check-in date is included and the check-out date is excluded.

> 💭 **Thinking Out Loud:** "Before jumping into classes, I want to confirm that our reservation dates are half-open intervals `[CheckIn, CheckOut)` so back-to-back stays on the same turnover day never collide. I also want to clarify whether pricing rules change frequently—if they do, isolating pricing behind a strategy interface keeps `Room` and `Reservation` stable. Finally, for money and concurrency, I will use 128-bit `decimal` / `Decimal` to avoid floating-point rounding drift and synchronize booking checks per room so two guests cannot reserve the same room simultaneously."

### Functional Requirements
1. **Room Inventory & Categorization:** Rooms have numbers, floor levels, categories (`Standard`, `Deluxe`, `Suite`), base nightly rates, and operational states.
2. **Date Range Availability Search:** Guests can query rooms available for a continuous date window `[CheckIn, CheckOut)`.
3. **Double-Booking Prevention:** Prevent overlapping reservations for the same physical room across identical or intersecting dates.
4. **Dynamic Pricing (Strategy Pattern):** Compute nightly stay prices based on base price, duration, seasonal multipliers (e.g. summer peak surcharge), and guest loyalty tier discounts.
5. **Room Lifecycle State Machine:** Transitions: `Available -> Reserved -> Occupied (CheckedIn) -> Cleaning (CheckedOut) -> Available`.
6. **Cancellation & Refunds:** Guests can cancel confirmed reservations; the room interval is freed for future bookings.

### Non-Functional Requirements
1. **Thread Safety & Race Conditions:** Room reservation check and append must be atomic to eliminate double-booking when multiple guests attempt booking the same room concurrently.
2. **Interval Collision Invariant:** Two intervals `[A_start, A_end)` and `[B_start, B_end)` overlap if and only if `A_start < B_end and B_start < A_end`.
3. **Monetary Precision:** Strictly 128-bit `decimal` / Python `Decimal`.

---

## 🏛️ Phase 2: Core Domain Contracts

Good domain modeling starts by giving every real-world concept a crisp, unambiguous type before wiring up orchestration logic. Here, `DateRange` is defined as an immutable `readonly record struct` because a stay window is purely a pair of calendar dates with value semantics—comparing two date ranges should compare their start and end dates, not object references. `Guest` is similarly modeled as an immutable record carrying identity and loyalty status, while `RoomType`, `RoomState`, and `ReservationStatus` use explicit enums so invalid states cannot sneak in as arbitrary strings.

Keeping `IPricingStrategy` and `IHousekeepingNotifier` as thin, single-purpose interfaces protects the core domain from churn. When the business introduces weekend surge pricing, corporate discounts, or an event-driven housekeeping alert queue, we can plug in a new implementation without modifying the room inventory or reservation lifecycle code. Note that `Room.BasePrice` and `IPricingStrategy.CalculatePrice` strictly use 128-bit `decimal` (Python `Decimal`) rather than binary floating point so percentages and nightly totals never accumulate hidden rounding errors.

```csharp
public enum RoomType { Standard, Deluxe, Suite }
public enum RoomState { Available, Reserved, Occupied, Cleaning, OutOfService }
public enum ReservationStatus { Confirmed, CheckedIn, CheckedOut, Cancelled }

public readonly record struct DateRange(DateOnly CheckIn, DateOnly CheckOut);

public record Guest(Guid Id, string Name, string Email, bool IsVip);

public interface IPricingStrategy
{
    decimal CalculatePrice(Room room, DateRange stay, Guest guest);
}

public interface IHousekeepingNotifier
{
    void NotifyRoomRequiresCleaning(int roomNumber);
}
```

---

## 🏛️ Phase 3: Class & State Modeling

Separating a room's physical lifecycle (`RoomState`) from a booking's contract lifecycle (`ReservationStatus`) is one of the most important modeling choices in a hotel system. A room is a reusable physical asset that cycles through `Available -> Reserved -> Occupied -> Cleaning -> Available` over and over again, and can also be pulled into `OutOfService` if a pipe bursts or an air conditioner fails. A reservation, on the other hand, is a one-time agreement for a specific date window that moves linearly from `Confirmed` to `CheckedIn` and `CheckedOut`, or branches early to `Cancelled`.

In the class diagram below, `Room` acts as the aggregate root that owns its list of `_bookedRanges`—just like each hook on the front-desk pegboard owns its own binder clip of non-overlapping sticky-note bookings. `HotelService` coordinates high-level workflows across rooms, reservations, and pricing strategies without reaching directly into a room's internal booking list.

> 💭 **Thinking Out Loud:** "I am keeping `_bookedRanges` private inside `Room` so no caller can read availability and then append a booking in two separate steps. That also highlights a subtle edge case to watch in `Reservation.Cancel()`: because a single room can hold multiple non-overlapping future reservations—or even an active occupied stay while a later booking is cancelled—blindly resetting `Room.State` to `Available` on cancellation can overwrite the room's true physical status. In production, I would derive the next room state from whether another stay is currently active."

### Room Lifecycle State Machine
```mermaid
stateDiagram-v2
    [*] --> Available: Room Ready
    Available --> Reserved: Reservation Confirmed
    Reserved --> Occupied: Guest Checks In
    Reserved --> Available: Guest Cancels Reservation
    Occupied --> Cleaning: Guest Checks Out
    Cleaning --> Available: Housekeeping completes cleaning & inspection
    Available --> OutOfService: Maintenance Required
    OutOfService --> Available: Maintenance Finished
```

### Domain Class Diagram
```mermaid
classDiagram
    direction TB

    class Room {
        +int RoomNumber
        +RoomType Type
        +decimal BasePrice
        +RoomState State
        -List~DateRange~ _bookedRanges
        +IsAvailableFor(DateRange range) bool
        +TryReserve(DateRange range) bool
        +ReleaseReservation(DateRange range)
        +SetState(RoomState next)
    }

    class DateRange {
        <<struct>>
        +DateOnly CheckIn
        +DateOnly CheckOut
        +int Days
        +Overlaps(DateRange other) bool
    }

    class Reservation {
        +Guid ReservationId
        +Guest Guest
        +Room Room
        +DateRange StayDuration
        +decimal TotalPrice
        +ReservationStatus Status
        +CheckIn()
        +CheckOut()
        +Cancel()
    }

    class IPricingStrategy {
        <<interface>>
        +CalculatePrice(Room, DateRange, Guest) decimal
    }

    class HotelService {
        -List~Room~ _rooms
        -ConcurrentDictionary~Guid, Reservation~ _reservations
        -IPricingStrategy _pricingStrategy
        +SearchAvailableRooms(...) List~Room~
        +BookRoom(...) Reservation
        +CheckIn(Guid id)
        +CheckOut(Guid id)
        +Cancel(Guid id)
    }

    Room *-- DateRange
    Reservation o-- Guest
    Reservation o-- Room
    Reservation o-- DateRange
    HotelService o-- Room
    HotelService o-- Reservation
    HotelService o-- IPricingStrategy
```

---

## 🏛️ Phase 4: Patterns & Concurrency Architecture

Three focused design decisions carry most of the weight in a hotel reservation engine: exact interval geometry, pluggable pricing rules, and fine-grained per-room locking.

1. **Half-Open Interval Overlap Geometry:** Treating every stay as `[CheckIn, CheckOut)` includes check-in day and excludes check-out day, mirroring how real hotels turn over rooms between check-out morning and check-in afternoon. Two half-open intervals `[CheckIn_1, CheckOut_1)` and `[CheckIn_2, CheckOut_2)` overlap if and only if:
   `CheckIn_1 < CheckOut_2 && CheckIn_2 < CheckOut_1`
   Because both comparisons are strictly less-than (`<`), consecutive stays share a boundary cleanly without colliding: if Guest A checks out on July 10 and Guest B checks in on July 10, `CheckIn_B < CheckOut_A` is `July 10 < July 10`, which evaluates to `false`. That eliminates false conflicts and lets hotels maximize occupancy on busy turnover dates.
2. **Strategy Pattern (`IPricingStrategy`):** Encapsulates seasonal demand shifts and loyalty discounts behind a single `CalculatePrice` contract. Because `HotelService` delegates price calculation to the injected strategy, adding weekend multipliers, coupon codes, or dynamic demand curves requires zero edits to `Room` or `Reservation`.
3. **Lock Striping per Room:** A naive solution would wrap the entire `HotelService.BookRoom` call in a single global lock, forcing a guest booking Suite 401 to wait behind a guest booking Standard Room 102. Instead, each `Room` instance owns its own private lock (`_roomLock` in C#, `self._lock` in Python), just like having an individual binder clip per room hook on the front-desk pegboard. Two clerks can update different rooms in parallel with zero contention, while two concurrent requests for the *same* room serialize inside `TryReserve` so checking for overlaps and appending the new `DateRange` execute as one atomic step.

> 💭 **Thinking Out Loud:** "Per-room lock striping eliminates global contention while keeping the check-and-append step atomic on `_bookedRanges`. One subtle implementation parity detail to keep in mind: the Python `HotelService` guards its `_rooms` list with `self._lock`, whereas the C# `HotelService` stores rooms in a plain `List<Room>` and assumes rooms are registered during startup before concurrent traffic begins. If rooms can be added dynamically at runtime in C#, I would protect `_rooms` with a `ReaderWriterLockSlim` or swap it for a `ConcurrentDictionary<int, Room>`."

> [!WARNING]
> **Known Edge-Case Subtlety in `Reservation.Cancel()`:** Both implementations below intentionally keep `Cancel()` concise, which means cancelling a *future* confirmed reservation unconditionally sets `Room.State` back to `Available` without checking whether another guest is currently `Occupied` in the room or holding an earlier active stay. In a production hotel system, `Room` should either keep `RoomState` strictly for physical housekeeping/occupancy status (independent of future calendar bookings) or check active stays before transitioning back to `Available`.

---

## 🏛️ Phase 5: Production-Ready Idiomatic Implementations

### C# (.NET 8 / 9) Primary Implementation

```csharp
using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Linq;

namespace HotelManagementEngine;

public enum RoomType { Standard, Deluxe, Suite }
public enum RoomState { Available, Reserved, Occupied, Cleaning, OutOfService }
public enum ReservationStatus { Confirmed, CheckedIn, CheckedOut, Cancelled }

public readonly record struct DateRange(DateOnly CheckIn, DateOnly CheckOut)
{
    public int Days => CheckOut.DayNumber - CheckIn.DayNumber;

    // Half-open [CheckIn, CheckOut) overlap test: strict '<' ensures a guest
    // checking out on July 10 never conflicts with another checking in on July 10.
    public bool Overlaps(DateRange other) =>
        CheckIn < other.CheckOut && other.CheckIn < CheckOut;
}

public record Guest(Guid Id, string Name, string Email, bool IsVip);

// -------------------- Dynamic Pricing Strategy --------------------
public interface IPricingStrategy
{
    decimal CalculatePrice(Room room, DateRange stay, Guest guest);
}

public class SeasonalPricingStrategy : IPricingStrategy
{
    public decimal CalculatePrice(Room room, DateRange stay, Guest guest)
    {
        var multiplier = 1.0m;
        // Peak summer surcharge (June through August), keyed on check-in month
        if (stay.CheckIn.Month >= 6 && stay.CheckIn.Month <= 8)
        {
            multiplier = 1.35m;
        }

        // Use 128-bit decimal arithmetic throughout to avoid binary float drift
        var total = room.BasePrice * stay.Days * multiplier;

        // VIP 15% loyalty discount applied after seasonal multiplier
        if (guest.IsVip)
        {
            total *= 0.85m;
        }

        // Standard commercial rounding (half cents round away from zero)
        // so billing matches Python's ROUND_HALF_UP policy for positive amounts.
        return Math.Round(total, 2, MidpointRounding.AwayFromZero);
    }
}

// -------------------- Room Aggregate Root --------------------
public class Room
{
    private readonly List<DateRange> _bookedRanges = new();
    private readonly object _roomLock = new();

    public int RoomNumber { get; }
    public RoomType Type { get; }
    public decimal BasePrice { get; }
    public RoomState State { get; private set; } = RoomState.Available;

    public Room(int roomNumber, RoomType type, decimal basePrice)
    {
        RoomNumber = roomNumber;
        Type = type;
        BasePrice = basePrice;
    }

    public bool IsAvailableFor(DateRange range)
    {
        lock (_roomLock)
        {
            if (State == RoomState.OutOfService) return false;
            return !_bookedRanges.Any(b => b.Overlaps(range));
        }
    }

    public bool TryReserve(DateRange range)
    {
        // Per-room lock striping: acquire only this room's monitor so bookings
        // for different rooms proceed in parallel with zero global contention.
        lock (_roomLock)
        {
            // Atomic check-and-append invariant: Monitor is re-entrant, so calling
            // IsAvailableFor inside the same lock guarantees no other thread can
            // insert an overlapping stay between the check and the Add.
            if (!IsAvailableFor(range)) return false;
            _bookedRanges.Add(range);
            return true;
        }
    }

    public void ReleaseReservation(DateRange range)
    {
        lock (_roomLock)
        {
            _bookedRanges.Remove(range);
        }
    }

    public void SetState(RoomState newState)
    {
        lock (_roomLock)
        {
            State = newState;
        }
    }
}

// -------------------- Reservation Entity --------------------
public class Reservation
{
    public Guid ReservationId { get; } = Guid.NewGuid();
    public Guest Guest { get; }
    public Room Room { get; }
    public DateRange StayDuration { get; }
    public decimal TotalPrice { get; }
    public ReservationStatus Status { get; private set; } = ReservationStatus.Confirmed;

    public Reservation(Guest guest, Room room, DateRange stayDuration, decimal totalPrice)
    {
        Guest = guest ?? throw new ArgumentNullException(nameof(guest));
        Room = room ?? throw new ArgumentNullException(nameof(room));
        StayDuration = stayDuration;
        TotalPrice = totalPrice;
    }

    public void CheckIn()
    {
        if (Status != ReservationStatus.Confirmed)
            throw new InvalidOperationException($"Cannot check-in reservation in state {Status}.");

        Status = ReservationStatus.CheckedIn;
        Room.SetState(RoomState.Occupied);
    }

    public void CheckOut()
    {
        if (Status != ReservationStatus.CheckedIn)
            throw new InvalidOperationException("Cannot check-out a reservation that is not active.");

        Status = ReservationStatus.CheckedOut;
        Room.SetState(RoomState.Cleaning);
    }

    public void Cancel()
    {
        if (Status != ReservationStatus.Confirmed)
            throw new InvalidOperationException("Only confirmed reservations can be cancelled.");

        Status = ReservationStatus.Cancelled;
        Room.ReleaseReservation(StayDuration);
        // Note: Unconditionally resets RoomState to Available without checking
        // whether another guest is currently Occupied or has an active stay.
        // In production, derive room state from active/occupied stays instead.
        Room.SetState(RoomState.Available);
    }
}

// -------------------- Hotel Orchestrator Service --------------------
public class HotelService
{
    // Parity note: unlike the Python HotelService (which guards _rooms with self._lock),
    // C# relies on caller safety / startup-only room registration for List<Room>.
    // Use ReaderWriterLockSlim or ConcurrentDictionary<int, Room> if adding rooms at runtime.
    private readonly List<Room> _rooms = new();
    private readonly ConcurrentDictionary<Guid, Reservation> _reservations = new();
    private readonly IPricingStrategy _pricingStrategy;

    public HotelService(IPricingStrategy? pricingStrategy = null)
    {
        _pricingStrategy = pricingStrategy ?? new SeasonalPricingStrategy();
    }

    public void AddRoom(Room room) => _rooms.Add(room);

    public IReadOnlyList<Room> SearchAvailableRooms(RoomType type, DateOnly checkIn, DateOnly checkOut)
    {
        var range = new DateRange(checkIn, checkOut);
        return _rooms
            .Where(r => r.Type == type && r.IsAvailableFor(range))
            .ToList();
    }

    public Reservation? BookRoom(Guest guest, int roomNumber, DateOnly checkIn, DateOnly checkOut)
    {
        var range = new DateRange(checkIn, checkOut);
        if (range.Days <= 0)
            throw new ArgumentException("Check-out date must be strictly after check-in date.");

        var room = _rooms.FirstOrDefault(r => r.RoomNumber == roomNumber);
        if (room == null)
            throw new KeyNotFoundException($"Room {roomNumber} does not exist.");

        if (!room.TryReserve(range))
            return null; // Room unavailable for date range

        var price = _pricingStrategy.CalculatePrice(room, range, guest);
        var reservation = new Reservation(guest, room, range, price);
        _reservations[reservation.ReservationId] = reservation;
        return reservation;
    }

    public void CheckIn(Guid reservationId)
    {
        if (!_reservations.TryGetValue(reservationId, out var reservation))
            throw new KeyNotFoundException("Reservation not found.");
        reservation.CheckIn();
    }

    public void CheckOut(Guid reservationId)
    {
        if (!_reservations.TryGetValue(reservationId, out var reservation))
            throw new KeyNotFoundException("Reservation not found.");
        reservation.CheckOut();
    }

    public void Cancel(Guid reservationId)
    {
        if (!_reservations.TryGetValue(reservationId, out var reservation))
            throw new KeyNotFoundException("Reservation not found.");
        reservation.Cancel();
    }
}
```

---

### Python (3.11+) Secondary Implementation

```python
from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from enum import Enum
import threading
from typing import Dict, List, Optional
import uuid

class RoomType(Enum):
    STANDARD = "STANDARD"
    DELUXE = "DELUXE"
    SUITE = "SUITE"

class RoomState(Enum):
    AVAILABLE = "AVAILABLE"
    RESERVED = "RESERVED"
    OCCUPIED = "OCCUPIED"
    CLEANING = "CLEANING"
    OUT_OF_SERVICE = "OUT_OF_SERVICE"

class ReservationStatus(Enum):
    CONFIRMED = "CONFIRMED"
    CHECKED_IN = "CHECKED_IN"
    CHECKED_OUT = "CHECKED_OUT"
    CANCELLED = "CANCELLED"

@dataclass(frozen=True)
class DateRange:
    check_in: date
    check_out: date

    @property
    def days(self) -> int:
        return (self.check_out - self.check_in).days

    def overlaps(self, other: DateRange) -> bool:
        # Half-open [check_in, check_out) interval check: strict '<' permits
        # back-to-back stays on the same turnover day without conflict.
        return self.check_in < other.check_out and other.check_in < self.check_out

@dataclass(frozen=True)
class Guest:
    id: uuid.UUID
    name: str
    email: str
    is_vip: bool = False

# -------------------- Strategy Pattern --------------------
class PricingStrategy(ABC):
    @abstractmethod
    def calculate_price(self, room: Room, stay: DateRange, guest: Guest) -> Decimal:
        pass

class SeasonalPricingStrategy(PricingStrategy):
    def calculate_price(self, room: Room, stay: DateRange, guest: Guest) -> Decimal:
        # Apply 35% summer peak surcharge when check-in falls in June-August
        multiplier = Decimal("1.35") if (6 <= stay.check_in.month <= 8) else Decimal("1.00")
        total = room.base_price * Decimal(stay.days) * multiplier

        # Apply 15% VIP loyalty discount after the seasonal multiplier
        if guest.is_vip:
            total *= Decimal("0.85")

        # ROUND_HALF_UP matches C#'s MidpointRounding.AwayFromZero for positive totals
        return total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

# -------------------- Room Aggregate Root --------------------
class Room:
    def __init__(self, room_number: int, room_type: RoomType, base_price: Decimal):
        self.room_number = room_number
        self.room_type = room_type
        self.base_price = base_price
        self.state = RoomState.AVAILABLE
        self._booked_ranges: List[DateRange] = []
        # RLock (re-entrant lock) enables per-room lock striping and allows
        # try_reserve to safely call is_available_for while already holding the lock.
        self._lock = threading.RLock()

    def is_available_for(self, stay_range: DateRange) -> bool:
        with self._lock:
            if self.state == RoomState.OUT_OF_SERVICE:
                return False
            return not any(b.overlaps(stay_range) for b in self._booked_ranges)

    def try_reserve(self, stay_range: DateRange) -> bool:
        with self._lock:
            # Atomic check-and-append: no other thread can reserve an overlapping
            # stay on this room between checking availability and appending below.
            if not self.is_available_for(stay_range):
                return False
            self._booked_ranges.append(stay_range)
            return True

    def release_reservation(self, stay_range: DateRange) -> None:
        with self._lock:
            if stay_range in self._booked_ranges:
                self._booked_ranges.remove(stay_range)

    def set_state(self, new_state: RoomState) -> None:
        with self._lock:
            self.state = new_state

# -------------------- Reservation Entity --------------------
class Reservation:
    def __init__(self, guest: Guest, room: Room, stay_duration: DateRange, total_price: Decimal):
        self.reservation_id = uuid.uuid4()
        self.guest = guest
        self.room = room
        self.stay_duration = stay_duration
        self.total_price = total_price
        self.status = ReservationStatus.CONFIRMED

    def check_in(self) -> None:
        if self.status != ReservationStatus.CONFIRMED:
            raise ValueError(f"Cannot check-in with status {self.status.name}")
        self.status = ReservationStatus.CHECKED_IN
        self.room.set_state(RoomState.OCCUPIED)

    def check_out(self) -> None:
        if self.status != ReservationStatus.CHECKED_IN:
            raise ValueError("Reservation is not currently checked in.")
        self.status = ReservationStatus.CHECKED_OUT
        self.room.set_state(RoomState.CLEANING)

    def cancel(self) -> None:
        if self.status != ReservationStatus.CONFIRMED:
            raise ValueError("Only confirmed reservations can be cancelled.")
        self.status = ReservationStatus.CANCELLED
        self.room.release_reservation(self.stay_duration)
        # Note: Unconditionally resets room state to AVAILABLE without checking
        # other active or occupied stays. Production code should inspect active stays first.
        self.room.set_state(RoomState.AVAILABLE)

# -------------------- Hotel Service --------------------
class HotelService:
    def __init__(self, pricing_strategy: Optional[PricingStrategy] = None):
        self._rooms: List[Room] = []
        self._reservations: Dict[uuid.UUID, Reservation] = {}
        self._pricing_strategy = pricing_strategy or SeasonalPricingStrategy()
        # Synchronizes _rooms and _reservations access in Python. By contrast,
        # the C# HotelService relies on caller safety for _rooms (List<Room>)
        # and uses ConcurrentDictionary only for _reservations.
        self._lock = threading.RLock()

    def add_room(self, room: Room) -> None:
        with self._lock:
            self._rooms.append(room)

    def search_available_rooms(self, room_type: RoomType, check_in: date, check_out: date) -> List[Room]:
        stay_range = DateRange(check_in, check_out)
        # Hold _lock only to read the room list safely; each room checks its
        # own booked ranges under its striped per-room lock.
        with self._lock:
            return [r for r in self._rooms if r.room_type == room_type and r.is_available_for(stay_range)]

    def book_room(self, guest: Guest, room_number: int, check_in: date, check_out: date) -> Optional[Reservation]:
        stay_range = DateRange(check_in, check_out)
        if stay_range.days <= 0:
            raise ValueError("Check-out date must be strictly after check-in date.")

        # Release the service-level lock before calling room.try_reserve so
        # we never nest HotelService._lock outside Room._lock unnecessarily
        # during the booking check-and-append critical section.
        with self._lock:
            room = next((r for r in self._rooms if r.room_number == room_number), None)
            if not room:
                raise KeyError(f"Room {room_number} does not exist.")

        if not room.try_reserve(stay_range):
            return None

        price = self._pricing_strategy.calculate_price(room, stay_range, guest)
        reservation = Reservation(guest, room, stay_range, price)
        with self._lock:
            self._reservations[reservation.reservation_id] = reservation
        return reservation

    def check_in(self, reservation_id: uuid.UUID) -> None:
        with self._lock:
            reservation = self._reservations.get(reservation_id)
            if not reservation:
                raise KeyError("Reservation not found.")
        reservation.check_in()

    def check_out(self, reservation_id: uuid.UUID) -> None:
        with self._lock:
            reservation = self._reservations.get(reservation_id)
            if not reservation:
                raise KeyError("Reservation not found.")
        reservation.check_out()

    def cancel(self, reservation_id: uuid.UUID) -> None:
        with self._lock:
            reservation = self._reservations.get(reservation_id)
            if not reservation:
                raise KeyError("Reservation not found.")
        reservation.cancel()
```

---

## 🏛️ Phase 6: Extensibility Drill & Edge Cases

Interviewers often finish a Hotel Management System interview by probing boundary cases and scale bottlenecks. Walking through these edge cases methodically shows that your design holds up under real traffic, not just on the happy path. The table below pairs each common failure mode with the production guard or architectural upgrade that resolves it, followed by two follow-up trade-offs worth calling out proactively.

| Edge Case | Failure Mode / Trap | Production Solution |
| :--- | :--- | :--- |
| **Back-to-Back Consecutive Stays** | Guest A checks out July 10; Guest B checks in July 10. | Interval comparison `CheckIn < Other.CheckOut && Other.CheckIn < CheckOut` evaluates to `false` when `A.CheckOut == B.CheckIn`. Zero conflict detected; back-to-back allowed. |
| **Same Day Checkout (`Days <= 0`)** | Guest inputs Check-out equal to or before Check-in. | Guard clause asserts `CheckOut > CheckIn`; throws `ArgumentException`. |
| **Concurrent Double-Booking Race** | Two guests submit reservation for the same Deluxe room simultaneously. | `Room.TryReserve` synchronizes on internal room lock. The first request appends to `_bookedRanges`; the second receives `false`. |
| **Cancelling a Future Booking** | `Reservation.Cancel()` unconditionally sets `RoomState.Available` even if another guest currently occupies the room. | Separate physical room occupancy state from future booking intervals, or check remaining active stays before resetting the room state. |
| **Room Out-of-Service During Existing Booking** | Pipe burst renders room uninhabitable for upcoming booked dates. | Transition room to `OutOfService`; trigger automated compensation event to reassign affected guests to equivalent or upgraded rooms. |
| **Scale Across Millions of Rooms** | `O(N)` linear search over all rooms becomes a query bottleneck. | Index inventory via Segment Trees / Interval Trees per room type or replicate availability bitmaps into Redis. |

As your property count grows from a single boutique hotel to a global booking platform, the first bottleneck shifts from concurrency inside a single `Room` to read latency across millions of rooms and cross-region write conflicts. Moving availability queries into Redis bitmaps or per-room-type interval trees keeps search fast, while database-level exclusion constraints or distributed leases replace the in-memory `_roomLock` once multiple API servers process reservations simultaneously.
