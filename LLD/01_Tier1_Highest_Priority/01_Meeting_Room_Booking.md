# 01. Meeting Room Booking System (Family 1: Allocation & Concurrency)

The Meeting Room Booking System is the benchmark question for **Family 1 (Allocation & Concurrency Conflicts)**. In Senior and Staff-level interviews (Google, Microsoft, Uber, Amazon), this problem evaluates whether you can model complex calendar time intervals, eliminate double-booking under high-concurrency race conditions, and articulate trade-offs between application locks, database constraints, and distributed locking.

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

## 💡 Intuitive Hook & Everyday Analogy

Before diving into interfaces and locks, picture a busy hotel front desk with **one physical reservation clipboard hanging behind the desk for each room**. When Alice wants to reserve Room A and Bob wants to reserve Room B at the exact same moment, they each talk to a clerk holding a different clipboard, so neither guest ever waits for the other. However, if both Alice and Bob ask for Room A for overlapping hours, only one clerk is allowed to hold Room A's clipboard at a time. That clerk reads the existing time slots on the sheet, confirms there is no collision, writes Alice's name down, and hangs the clipboard back up before the second clerk can check Bob's request. Every design decision in this guide—per-room lock striping, half-open time intervals, and check-then-act safety inside a critical section—is just a clean software version of that front-desk clipboard rule.

---

## Phase 1: Scope & Non-Functional Requirements (NFRs)

In a 45-minute Low-Level Design interview, your first five minutes should lock down exactly what the system promises to do and what you are intentionally deferring. Clear boundaries keep you from over-engineering a recurring-event calendar engine when the interviewer really wants to see how you prevent double-bookings under contention. The requirements below capture the core contract for a production meeting room scheduler.

### Functional Requirements (In-Scope)
1. **Book Room:** A user can reserve a specific meeting room for a continuous, half-open time interval `[StartTime, EndTime)`, meaning the room is occupied starting at `StartTime` and becomes free right at `EndTime`.
2. **Interval Overlap Validation:** The system strictly prevents overlapping bookings for the same room. Two meetings overlap if and only if `StartA < EndB && EndA > StartB`, so back-to-back meetings that touch at an endpoint remain completely valid.
3. **Cancel Booking:** A user who owns an active booking can cancel it before the meeting starts, immediately freeing that slot for other teams.
4. **Search Available Rooms:** A caller can query for every active room that fits at least `N` attendees and has no overlapping active bookings inside a requested time window.

### Non-Functional Requirements (NFRs)
- **Concurrency & Race Conditions:** When multiple users simultaneously try to book the same room for overlapping slots, the system must guarantee zero double-bookings. Exactly one request succeeds and the competing requests receive a clean conflict response.
- **Latency & Throughput:** In-memory interval overlap checks should finish in sub-millisecond time while avoiding unnecessary global blocking between unrelated rooms.
- **Precision & Time Zones:** All timestamps must be stored and compared in UTC (`DateTimeOffset` in C#, `datetime` with `timezone.utc` in Python) so daylight-saving transitions and regional clients never skew overlap math.
- **Pluggable Persistence & Testability:** The core booking workflow should talk to thin repository interfaces and an injected clock abstraction so you can swap an in-memory store for SQL later and write deterministic unit tests without sleeping on real wall-clock time.

### Out of Scope (For 45-Minute Scope)
- Recurring calendar invites (daily or weekly rule engines that expand series into occurrences).
- Audio and video hardware inventory allocation across rooms.
- Email calendar invite attachments (`.ics` file generation and delivery).

---

## Phase 2: Core Domain Model & Interface Contracts

Before writing orchestration logic, it helps to separate the concepts that change rarely (your domain rules and time math) from the infrastructure details that change often (how rooms and bookings are stored). Keeping `TimeInterval` immutable guarantees that a validated booking window can never be mutated behind the service's back after it passes an overlap check.

### Domain Entities & Value Objects
- **`TimeInterval` (Value Object):** An immutable, half-open time span `[Start, End)` that enforces the invariant `Start < End` at construction time and encapsulates the `OverlapsWith(other)` check.
- **`MeetingRoom` (Entity):** A bookable physical room identified by `Id`, carrying its display `Name`, maximum `Capacity`, and an `IsActive` flag for maintenance windows.
- **`Booking` (Aggregate Root):** A reservation identified by `Id` that binds a `RoomId`, a `UserId`, a validated `TimeInterval`, and a mutable `BookingStatus` lifecycle.

### Segregated Interfaces (SOLID 'I')

Notice how the persistence contract is intentionally split into `IBookingRepository` and `IRoomRepository` rather than one giant `ICalendarStore`. Segregating these interfaces follows the Interface Segregation Principle: rooms are slow-changing catalog data that you might serve from a distributed cache or read replica, while bookings are high-churn transactional records that require strict write consistency. Keeping the two contracts separate lets you swap either backing store independently—for example, pairing a cached `IRoomRepository` with a PostgreSQL-backed `IBookingRepository`—and makes unit tests far lighter to mock.

```csharp
public interface IBookingService
{
    Task<Result<Guid>> BookRoomAsync(BookRoomRequest request, CancellationToken ct = default);
    Task<Result<bool>> CancelBookingAsync(Guid bookingId, string userId, CancellationToken ct = default);
    Task<IReadOnlyList<MeetingRoom>> GetAvailableRoomsAsync(DateTimeOffset start, DateTimeOffset end, int minCapacity, CancellationToken ct = default);
}

public interface IBookingRepository
{
    Task<bool> HasOverlappingBookingAsync(Guid roomId, TimeInterval interval, CancellationToken ct = default);
    Task AddBookingAsync(Booking booking, CancellationToken ct = default);
    Task<Booking?> GetByIdAsync(Guid bookingId, CancellationToken ct = default);
    Task UpdateAsync(Booking booking, CancellationToken ct = default);
}

public interface IRoomRepository
{
    Task<MeetingRoom?> GetByIdAsync(Guid roomId, CancellationToken ct = default);
    Task<IReadOnlyList<MeetingRoom>> GetRoomsByCapacityAsync(int minCapacity, CancellationToken ct = default);
}
```

---

## Phase 3: Class & State Modeling

Visualizing ownership and runtime interaction together makes concurrency bugs jump out before you write a single line of code. The class diagram below shows how `Booking` owns its `TimeInterval` by composition while referencing `MeetingRoom` loosely by `RoomId`, and how `BookingService` coordinates the two segregated repositories, an injected `TimeProvider`, and the per-room semaphore dictionary. Because `BookingService` creates `SemaphoreSlim` instances, it also implements `IDisposable` to clean up unmanaged wait handles on shutdown.

### Class Diagram

```mermaid
classDiagram
    class MeetingRoom {
        +Guid Id
        +string Name
        +int Capacity
        +bool IsActive
    }

    class TimeInterval {
        <<record>>
        +DateTimeOffset Start
        +DateTimeOffset End
        +OverlapsWith(other) bool
        +Duration TimeSpan
    }

    class Booking {
        +Guid Id
        +Guid RoomId
        +string UserId
        +TimeInterval Interval
        +BookingStatus Status
        +Cancel(now) void
    }

    class BookingStatus {
        <<enum>>
        Active
        Cancelled
        Completed
    }

    class IBookingService {
        <<interface>>
        +BookRoomAsync(request) Task~Result~Guid~~
        +CancelBookingAsync(bookingId, userId) Task~Result~bool~~
        +GetAvailableRoomsAsync(start, end, capacity) Task
    }

    class BookingService {
        -IBookingRepository _bookingRepo
        -IRoomRepository _roomRepo
        -TimeProvider _timeProvider
        -ConcurrentDictionary~Guid, SemaphoreSlim~ _roomLocks
        +Dispose() void
    }

    Booking "1" *-- "1" TimeInterval : defines
    Booking "1" --> "1" BookingStatus : has
    Booking --> MeetingRoom : references RoomId
    BookingService ..|> IBookingService : implements
    BookingService --> IBookingRepository : persists via
    BookingService --> IRoomRepository : queries via
```

### Concurrent Booking Sequence Diagram

To see why per-room locking prevents a classic check-then-act race condition, trace what happens when Alice requests Room 1 from `10:00` to `11:00` at the exact same instant Bob requests Room 1 from `10:30` to `11:30`. Without a lock, both threads could call `HasOverlappingBookingAsync`, both see `false`, and both insert a booking. With lock striping, Alice enters Room 1's critical section first, checks the repository, persists her booking, and releases the semaphore. Only after Alice releases does Bob acquire Room 1's semaphore, where his overlap check now sees Alice's newly persisted reservation and safely returns `409 Conflict`.

```mermaid
sequenceDiagram
    autonumber
    actor Alice
    actor Bob
    participant Service as BookingService
    participant LockMap as ConcurrentDictionary~Guid, SemaphoreSlim~
    participant Repo as IBookingRepository

    Alice->>Service: BookRoom(Room1, 10:00-11:00)
    Bob->>Service: BookRoom(Room1, 10:30-11:30)
    
    Service->>LockMap: GetOrAdd(Room1) -> Semaphore
    Service->>Service: Alice acquires Room1 lock
    Service->>Repo: HasOverlappingBooking(Room1, 10:00-11:00)
    Repo-->>Service: false (Available)
    Service->>Repo: AddBooking(AliceBooking)
    Service-->>Alice: 201 Created (BookingId)
    Service->>Service: Alice releases Room1 lock
    
    Service->>Service: Bob acquires Room1 lock
    Service->>Repo: HasOverlappingBooking(Room1, 10:30-11:30)
    Repo-->>Service: true (Collision with Alice!)
    Service->>Service: Bob releases Room1 lock
    Service-->>Bob: 409 Conflict ("Room already booked for this slot")
```

---

## Phase 4: Patterns & Concurrency Strategy

Once your domain model is solid, the next interview question is always about how the system behaves when dozens of users click "Book" at the exact same millisecond. Instead of reaching for a heavy global mutex that slows down the entire building, you partition synchronization along the natural conflict boundary: the individual room.

### 1. Fine-Grained Lock Striping & Lock Lifecycle
- **Anti-Pattern (Global Lock):** Putting a single `lock` or `SemaphoreSlim` across the entire `BookingService` forces someone booking Room 204 to wait behind someone booking Room 101. Under heavy load, unrelated requests queue behind each other and cause unnecessary latency spikes and thread-pool starvation.
- **Production Solution (Lock Striping by `RoomId`):** Store one async-friendly `SemaphoreSlim(1, 1)` per room inside a `ConcurrentDictionary<Guid, SemaphoreSlim>`. Requests for Room 1 and Room 2 execute completely in parallel, while concurrent requests targeting the same room serialize cleanly.
- **Lifecycle & `IDisposable` Hygiene:** `SemaphoreSlim` holds an optional OS wait handle (`AvailableWaitHandle`) and implements `IDisposable`. Because `BookingService` owns the `_roomLocks` dictionary, it should implement `IDisposable` and dispose each semaphore during shutdown—or in a service that manages thousands of ephemeral rooms, pair the dictionary with a bounded eviction strategy (for example, reference counting or an idle cleanup timer) so the map cannot grow without bound. Avoid using `GetOrAdd(id, _ => new SemaphoreSlim(1, 1))` carelessly if you worry about racing factory calls allocating a discarded semaphore; when strict single allocation matters, wrap creation or use `Lazy<SemaphoreSlim>` or dispose any losing instance.

### 2. The Interval Overlap Invariant (Two Rulers Side by Side)

Imagine laying **two rulers side by side** along a timeline—one representing meeting A from `S1` to `E1`, and the other representing meeting B from `S2` to `E2`. Instead of enumerating all the messy ways they can collide, ask when they *definitely do not* overlap: either ruler A ends at or before ruler B begins (`E1 <= S2`), or ruler B ends at or before ruler A begins (`E2 <= S1`). Flipping that condition with plain logic gives the single overlap formula for half-open intervals `[S1, E1)` and `[S2, E2)`: `S1 < E2 && E1 > S2`.

Because the intervals are **half-open** (`Start` is included, `End` is excluded), two back-to-back meetings sharing an endpoint are treated as non-overlapping. The table below walks through every case you should verify in unit tests:

| Case | Meeting A `[S1, E1)` | Meeting B `[S2, E2)` | `S1 < E2 && E1 > S2` | Overlaps? | Why It Behaves This Way |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Back-to-back touching** | `10:00–11:00` | `11:00–12:00` | `10:00 < 12:00 && 11:00 > 11:00` | `false` | `E1 == S2`, so Meeting A vacates the room the instant Meeting B starts. |
| **Partial overlap** | `10:00–11:00` | `10:30–11:30` | `10:00 < 11:30 && 11:00 > 10:30` | `true` | Both rulers share the `10:30–11:00` span. |
| **Subset (inside)** | `10:00–12:00` | `10:30–11:00` | `10:00 < 11:00 && 12:00 > 10:30` | `true` | Meeting B sits completely inside Meeting A. |
| **Superset (wraps)** | `10:30–11:00` | `10:00–12:00` | `10:30 < 12:00 && 11:00 > 10:00` | `true` | Meeting A sits completely inside Meeting B. |
| **Disjoint (separate)** | `09:00–10:00` | `13:00–14:00` | `09:00 < 14:00 && 10:00 > 13:00` | `false` | `E1 <= S2`, so there is a clear gap between the two rulers. |

### 3. Deterministic Time Testing with `TimeProvider`
Calling `DateTimeOffset.UtcNow` directly inside `Booking.Cancel()` couples your domain logic to the server's wall clock, making boundary tests (such as "can a user cancel one second before the meeting starts?") slow or flaky. Passing `DateTimeOffset now` into `Booking.Cancel(now)` and injecting .NET 8's built-in `TimeProvider` into `BookingService` (defaulting to `TimeProvider.System` in production) keeps the domain model pure and lets unit tests plug in a `FakeTimeProvider` to jump forward or backward deterministically.

---

## Phase 5: Idiomatic Production Code

### C# (.NET 8/9 Implementation)

```csharp
namespace MeetingRoomBooking;

using System.Collections.Concurrent;

// 1. Immutable Value Object: TimeInterval
public record TimeInterval
{
    public DateTimeOffset Start { get; }
    public DateTimeOffset End { get; }

    public TimeInterval(DateTimeOffset start, DateTimeOffset end)
    {
        // Half-open interval [Start, End): Start is inclusive and End is exclusive,
        // so zero-length or reversed spans are rejected up front.
        if (end <= start)
            throw new ArgumentException("End time must be strictly after start time.", nameof(end));

        Start = start;
        End = end;
    }

    public bool OverlapsWith(TimeInterval other)
    {
        ArgumentNullException.ThrowIfNull(other);
        // Strict inequalities (< and >) treat back-to-back meetings where
        // End == other.Start as non-overlapping.
        return Start < other.End && End > other.Start;
    }

    public TimeSpan Duration => End - Start;
}

// 2. Domain Models
public enum BookingStatus { Active, Cancelled, Completed }

public class MeetingRoom
{
    public Guid Id { get; }
    public string Name { get; }
    public int Capacity { get; }
    public bool IsActive { get; private set; }

    public MeetingRoom(Guid id, string name, int capacity)
    {
        if (string.IsNullOrWhiteSpace(name)) throw new ArgumentException("Name required.", nameof(name));
        if (capacity <= 0) throw new ArgumentOutOfRangeException(nameof(capacity), "Capacity must be positive.");

        Id = id;
        Name = name;
        Capacity = capacity;
        IsActive = true;
    }
}

public class Booking
{
    public Guid Id { get; }
    public Guid RoomId { get; }
    public string UserId { get; }
    public TimeInterval Interval { get; }
    public BookingStatus Status { get; private set; }

    public Booking(Guid roomId, string userId, TimeInterval interval)
    {
        if (string.IsNullOrWhiteSpace(userId)) throw new ArgumentException("UserId required.", nameof(userId));
        ArgumentNullException.ThrowIfNull(interval);

        Id = Guid.NewGuid();
        RoomId = roomId;
        UserId = userId;
        Interval = interval;
        Status = BookingStatus.Active;
    }

    public void Cancel(DateTimeOffset now)
    {
        if (Status != BookingStatus.Active)
            throw new InvalidOperationException($"Cannot cancel booking in status: {Status}");
        // Accept current UTC time from the caller (via TimeProvider) instead of
        // calling DateTimeOffset.UtcNow directly, keeping boundary tests deterministic.
        if (Interval.Start <= now)
            throw new InvalidOperationException("Cannot cancel an in-progress or past meeting.");

        Status = BookingStatus.Cancelled;
    }
}

// 3. Application DTOs & Result
public record BookRoomRequest(Guid RoomId, string UserId, DateTimeOffset StartTime, DateTimeOffset EndTime);

public record Result<T>(bool IsSuccess, T? Value, string? Error)
{
    public static Result<T> Success(T value) => new(true, value, null);
    public static Result<T> Failure(string error) => new(false, default, error);
}

// 4. In-Memory Thread-Safe Repository
public class InMemoryBookingRepository : IBookingRepository
{
    private readonly ConcurrentDictionary<Guid, Booking> _bookings = new();

    public Task<bool> HasOverlappingBookingAsync(Guid roomId, TimeInterval interval, CancellationToken ct = default)
    {
        bool hasOverlap = _bookings.Values.Any(b =>
            b.RoomId == roomId &&
            b.Status == BookingStatus.Active &&
            b.Interval.OverlapsWith(interval));

        return Task.FromResult(hasOverlap);
    }

    public Task AddBookingAsync(Booking booking, CancellationToken ct = default)
    {
        _bookings.TryAdd(booking.Id, booking);
        return Task.CompletedTask;
    }

    public Task<Booking?> GetByIdAsync(Guid bookingId, CancellationToken ct = default)
    {
        _bookings.TryGetValue(bookingId, out var booking);
        return Task.FromResult(booking);
    }

    public Task UpdateAsync(Booking booking, CancellationToken ct = default)
    {
        _bookings[booking.Id] = booking;
        return Task.CompletedTask;
    }
}

// 5. Booking Orchestration Service (disposes owned SemaphoreSlim instances on shutdown)
public class BookingService : IBookingService, IDisposable
{
    private readonly IBookingRepository _bookingRepo;
    private readonly IRoomRepository _roomRepo;
    private readonly TimeProvider _timeProvider;
    private readonly ConcurrentDictionary<Guid, SemaphoreSlim> _roomLocks = new();
    private bool _disposed;

    public BookingService(
        IBookingRepository bookingRepo,
        IRoomRepository roomRepo,
        TimeProvider? timeProvider = null)
    {
        _bookingRepo = bookingRepo;
        _roomRepo = roomRepo;
        // Default to the real system clock in production while allowing FakeTimeProvider in tests.
        _timeProvider = timeProvider ?? TimeProvider.System;
    }

    public async Task<Result<Guid>> BookRoomAsync(BookRoomRequest request, CancellationToken ct = default)
    {
        ObjectDisposedException.ThrowIf(_disposed, this);

        // 1. Validate Room Existence & Active Status (safe outside the per-room lock)
        var room = await _roomRepo.GetByIdAsync(request.RoomId, ct);
        if (room == null || !room.IsActive)
            return Result<Guid>.Failure("Meeting room not found or inactive.");

        TimeInterval interval;
        try
        {
            interval = new TimeInterval(request.StartTime, request.EndTime);
        }
        catch (ArgumentException ex)
        {
            return Result<Guid>.Failure(ex.Message);
        }

        // 2. Lock Striping on RoomId (Async-Safe SemaphoreSlim; unrelated rooms never block each other)
        var roomLock = _roomLocks.GetOrAdd(request.RoomId, _ => new SemaphoreSlim(1, 1));
        await roomLock.WaitAsync(ct);
        try
        {
            // 3. Check-then-act protection: overlap validation and insertion must execute
            // together inside the per-room lock so two concurrent callers cannot both see "free".
            bool isOverlapping = await _bookingRepo.HasOverlappingBookingAsync(request.RoomId, interval, ct);
            if (isOverlapping)
                return Result<Guid>.Failure("Room is already booked for this time interval.");

            // 4. Create and Persist while still holding this room's semaphore
            var booking = new Booking(request.RoomId, request.UserId, interval);
            await _bookingRepo.AddBookingAsync(booking, ct);

            return Result<Guid>.Success(booking.Id);
        }
        finally
        {
            roomLock.Release();
        }
    }

    public async Task<Result<bool>> CancelBookingAsync(Guid bookingId, string userId, CancellationToken ct = default)
    {
        ObjectDisposedException.ThrowIf(_disposed, this);

        var booking = await _bookingRepo.GetByIdAsync(bookingId, ct);
        if (booking == null)
            return Result<bool>.Failure("Booking not found.");

        if (booking.UserId != userId)
            return Result<bool>.Failure("Unauthorized to cancel this booking.");

        var roomLock = _roomLocks.GetOrAdd(booking.RoomId, _ => new SemaphoreSlim(1, 1));
        await roomLock.WaitAsync(ct);
        try
        {
            // Mutate status under the same per-room lock so a concurrent booking check
            // sees a consistent view of whether this slot is Active or Cancelled.
            booking.Cancel(_timeProvider.GetUtcNow());
            await _bookingRepo.UpdateAsync(booking, ct);
            return Result<bool>.Success(true);
        }
        catch (InvalidOperationException ex)
        {
            return Result<bool>.Failure(ex.Message);
        }
        finally
        {
            roomLock.Release();
        }
    }

    public async Task<IReadOnlyList<MeetingRoom>> GetAvailableRoomsAsync(
        DateTimeOffset start, DateTimeOffset end, int minCapacity, CancellationToken ct = default)
    {
        ObjectDisposedException.ThrowIf(_disposed, this);

        var interval = new TimeInterval(start, end);
        var eligibleRooms = await _roomRepo.GetRoomsByCapacityAsync(minCapacity, ct);

        var availableRooms = new List<MeetingRoom>();
        foreach (var room in eligibleRooms)
        {
            bool hasOverlap = await _bookingRepo.HasOverlappingBookingAsync(room.Id, interval, ct);
            if (!hasOverlap)
            {
                availableRooms.Add(room);
            }
        }

        return availableRooms;
    }

    public void Dispose()
    {
        if (_disposed) return;
        _disposed = true;

        // Release SemaphoreSlim instances cleanly when the owning service shuts down.
        foreach (var semaphore in _roomLocks.Values)
        {
            semaphore.Dispose();
        }
        _roomLocks.Clear();
    }
}
```

---

### Python (3.11+ Implementation)

```python
import asyncio
from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum
from typing import Dict, List, Optional
import uuid

# 1. Immutable Value Object: TimeInterval
@dataclass(frozen=True)
class TimeInterval:
    start: datetime
    end: datetime

    def __post_init__(self):
        # Half-open interval [start, end): start is included, end is excluded,
        # so zero-duration or backwards spans are rejected immediately.
        if self.end <= self.start:
            raise ValueError("End time must be strictly after start time.")

    def overlaps_with(self, other: "TimeInterval") -> bool:
        # Strict inequalities (< and >) allow back-to-back meetings where
        # self.end == other.start without reporting a conflict.
        return self.start < other.end and self.end > other.start

    @property
    def duration_seconds(self) -> float:
        return (self.end - self.start).total_seconds()

# 2. Domain Models
class BookingStatus(Enum):
    ACTIVE = "ACTIVE"
    CANCELLED = "CANCELLED"
    COMPLETED = "COMPLETED"

class MeetingRoom:
    def __init__(self, room_id: str, name: str, capacity: int):
        if capacity <= 0:
            raise ValueError("Capacity must be positive.")
        self.id = room_id
        self.name = name
        self.capacity = capacity
        self.is_active = True

class Booking:
    def __init__(self, room_id: str, user_id: str, interval: TimeInterval):
        self.id = str(uuid.uuid4())
        self.room_id = room_id
        self.user_id = user_id
        self.interval = interval
        self.status = BookingStatus.ACTIVE

    def cancel(self, now: Optional[datetime] = None) -> None:
        if self.status != BookingStatus.ACTIVE:
            raise RuntimeError(f"Cannot cancel booking with status {self.status.value}")
        # Accept an explicit clock value so unit tests stay deterministic without mocking globals.
        current_time = now if now is not None else datetime.now(timezone.utc)
        if self.interval.start <= current_time:
            raise RuntimeError("Cannot cancel an in-progress or past meeting.")
        self.status = BookingStatus.CANCELLED

# 3. Application Service with Lock Striping
class BookingService:
    def __init__(self, rooms: List[MeetingRoom]):
        self._rooms: Dict[str, MeetingRoom] = {r.id: r for r in rooms}
        self._bookings: Dict[str, Booking] = {}
        self._room_locks: Dict[str, asyncio.Lock] = {}
        self._global_lock = asyncio.Lock()

    async def _get_room_lock(self, room_id: str) -> asyncio.Lock:
        # _global_lock protects ONLY the dictionary lookup/creation of the per-room lock,
        # never the booking critical section itself. That keeps unrelated rooms running in parallel.
        async with self._global_lock:
            if room_id not in self._room_locks:
                self._room_locks[room_id] = asyncio.Lock()
            return self._room_locks[room_id]

    async def book_room(self, room_id: str, user_id: str, start: datetime, end: datetime) -> str:
        room = self._rooms.get(room_id)
        if not room or not room.is_active:
            raise ValueError("Meeting room not found or inactive.")

        interval = TimeInterval(start, end)
        lock = await self._get_room_lock(room_id)

        async with lock:
            # Check-then-act protection: both the overlap scan and the insert execute
            # inside this room's lock so two coroutines cannot double-book the same slot.
            for b in self._bookings.values():
                if b.room_id == room_id and b.status == BookingStatus.ACTIVE:
                    if b.interval.overlaps_with(interval):
                        raise RuntimeError("Room already booked for this time interval.")

            booking = Booking(room_id, user_id, interval)
            self._bookings[booking.id] = booking
            return booking.id

    async def cancel_booking(self, booking_id: str, user_id: str, now: Optional[datetime] = None) -> bool:
        booking = self._bookings.get(booking_id)
        if not booking:
            raise ValueError("Booking not found.")
        if booking.user_id != user_id:
            raise PermissionError("Unauthorized to cancel this booking.")

        lock = await self._get_room_lock(booking.room_id)
        async with lock:
            booking.cancel(now)
            return True

    async def get_available_rooms(self, start: datetime, end: datetime, min_capacity: int) -> List[MeetingRoom]:
        interval = TimeInterval(start, end)
        available = []
        for room in self._rooms.values():
            if room.capacity < min_capacity or not room.is_active:
                continue

            has_overlap = False
            for b in self._bookings.values():
                if b.room_id == room.id and b.status == BookingStatus.ACTIVE:
                    if b.interval.overlaps_with(interval):
                        has_overlap = True
                        break

            if not has_overlap:
                available.append(room)

        return available
```

---

## Phase 6: Extensibility Drill & Interview Defense

### Staff Curveball 1: "What if 10,000 users try to book Room 1 simultaneously across 20 server instances?"
- **The Problem:** In-memory `SemaphoreSlim` only guards requests routed to the *same* physical server. If Alice hits Pod A and Bob hits Pod B, both pods acquire their own local semaphore and still double-book the room.
- **Staff Solution:**
  1. **Distributed Mutex (Redis RedLock):** Acquire `SET lock:room:{id} {uuid} NX PX 3000` before checking overlaps and inserting, and release it with a compare-and-delete Lua script. This reduces contention on the database during flash-sale spikes, though it adds a failure mode if the lock TTL expires mid-transaction.
  2. **Database Exclusion Constraint (PostgreSQL):**
     ```sql
     ALTER TABLE Bookings ADD CONSTRAINT exclude_overlapping_bookings
     EXCLUDE USING gist (
         RoomId WITH =,
         tsrange(StartTime, EndTime) WITH &&
     ) WHERE (Status = 'Active');
     ```
     The database enforces non-overlapping active intervals at the storage-engine level; any concurrent overlapping insert throws a constraint violation that the application translates to `409 Conflict`.

> [!TIP]
> **What to Say in the Interview (30-Second Talk Track):**
> "In a single-node in-memory prototype, I use per-room `SemaphoreSlim` lock striping so unrelated rooms never block each other. Once we scale to 20 stateless pods, local semaphores stop protecting us across machines. My **source of truth for correctness** becomes a PostgreSQL `EXCLUDE USING gist` constraint on `(RoomId, tsrange(StartTime, EndTime))`, because the database cannot lose its lock due to a GC pause or network hiccup. If we also need to absorb extreme hot-room bursts without hammering PostgreSQL, I layer **Redis RedLock** in front as a best-effort traffic shaper—never as the sole guarantee of preventing double-bookings."

### Staff Curveball 2: "Can we optimize searching available rooms from `O(R * B)` to `O(R log B)`?"
- **The Optimization:** Store each room's active bookings in an **Interval Tree** (such as a Red-Black augmented interval tree) rather than scanning every booking linearly. Checking whether a candidate window overlaps drops from `O(B)` linear scan per room to `O(log B + K)`, where `K` is the number of overlapping meetings.
