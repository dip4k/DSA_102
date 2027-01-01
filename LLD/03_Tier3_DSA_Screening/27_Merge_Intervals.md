# 27. Enterprise Calendar Scheduling & Interval Merging Engine

> **Problem Scope:** Design an Enterprise Calendar and Meeting Scheduling Engine (inspired by Google Calendar / Outlook and LeetCode 56/252/253/729/731) supporting streaming meeting insertions, conflict detection, multi-attendee schedule merging, and available free-slot discovery.

> [!TIP]
> **One-Minute Intuition:** Picture a daily paper planner with translucent highlighter stripes drawn across each person's meetings. Whenever two stripes overlap—even if they come from different attendees—they visually fuse into one solid busy block, because no one can double-book that time. Once you merge every overlapping stripe, the blank white gaps left inside your working hours are the exact open windows where everyone is free to meet.

---

## 🏛️ Phase 1: Requirements & Non-Functional Requirements (NFRs)

Before sketching classes or picking data structures, start by locking down what the calendar must do and which performance guarantees matter most in a 45-minute interview.

### Functional Requirements
1. **Meeting Creation & Booking:** Users can schedule meetings with a title, start time, end time, and list of participants. Every booking must validate that the end time is not earlier than the start time so inverted intervals never enter the system.
2. **Conflict Detection (`HasConflict`):** Given a proposed meeting slot, the engine checks whether it collides with any existing appointment on a specific user's or conference room's calendar before committing the booking.
3. **Multi-Calendar Interval Merging (`MergeSchedules`):** Given schedules gathered from multiple participants, the engine merges all overlapping or touching occupied blocks into a minimal sorted list of non-overlapping busy intervals (LeetCode 56).
4. **Free Slot Finder (`FindCommonFreeSlots`):** Given a working window such as `[09:00, 17:00)`, the engine scans the consolidated busy timeline and returns every continuous idle gap of at least `minDuration` where all mandatory attendees are available.
5. **Streaming Insertions (`TryBook`):** The engine must support inserting new appointments dynamically one by one, checking for conflicts in `O(log N)` time rather than re-sorting the entire calendar on every booking.

### Non-Functional Requirements
1. **Algorithmic Bounds:** Static batch merging across `N` intervals should run in `O(N log N)` time and `O(N)` auxiliary space, dominated by the initial sort. Dynamic per-calendar conflict checks should run in `O(log N)` time using a self-balancing Binary Search Tree (`SortedSet<TimeInterval>` in C#).
2. **Half-Open Interval Convention:** Every booking uses the half-open notation `[Start, End)`, meaning the start minute belongs to the meeting while the exact end minute does not.
3. **Thread Safety & Contention:** The service uses per-calendar lock striping (`ReaderWriterLockSlim` in C# and `threading.RLock` in Python) so concurrent bookings for unrelated users proceed in parallel without blocking each other.

**Why Half-Open Intervals `[Start, End)` Matter:** Think of a meeting room booked from `[9:00, 10:00)` and a second team stepping in from `[10:00, 11:00)`. With closed intervals, both teams would claim the exact instant `10:00` and falsely trigger a conflict. With half-open intervals, two meetings `[S1, E1)` and `[S2, E2)` overlap if and only if `S1 < E2 && S2 < E1`. When `E1 == S2`, the two meetings simply sit shoulder to shoulder—no conflict occurs during booking, yet the schedule merger can still fuse them into one continuous busy block `[9:00, 11:00)` when searching for open gaps.

### Interview Talk Track: Static Batch Merging vs. Streaming Calendar Bookings

| Scenario | Problem Pattern | Core Data Structure | Time Complexity per Operation |
| :--- | :--- | :--- | :--- |
| **Batch report / "Find common free slots"** (LeetCode 56) | Static list of intervals known up front | Sort array + single greedy linear scan | `O(N log N)` once, then `O(N)` scan |
| **Live single-booking calendar** (LeetCode 729) | Streaming `TryBook` calls arriving one at a time | Balanced BST (`SortedSet<TimeInterval>`) ordered by `Start` | `O(log N)` conflict check + `O(log N)` insert |
| **Allowing double-bookings but blocking triples** (LeetCode 731) | Streaming overlap counter | Track separate booked & double-booked lists, or sweep-line delta map | `O(N)` simple list or `O(log N)` / `O(N)` sweep line |

> **How to say this out loud:** "If an interviewer hands me all meetings at once, sorting and running a greedy single-pass merge is optimal and easiest to reason about. The moment bookings arrive one at a time over an API—like Google Calendar—re-sorting on every request wastes work. That is when I switch to a balanced BST keyed by `Start`, because only the immediate predecessor and immediate successor can ever collide with a new booking."

---

## 🏛️ Phase 2: Core Domain Contracts

Isolating value objects and thin interfaces keeps the scheduling rules testable and easy to swap out. `TimeInterval` is an immutable `readonly record struct` so comparisons stay zero-allocation, while `IScheduleMerger` and `IFreeSlotFinder` keep merging logic decoupled from locking and storage.

```csharp
public readonly record struct TimeInterval(DateTimeOffset Start, DateTimeOffset End)
{
    public TimeSpan Duration => End - Start;
    public bool Overlaps(TimeInterval other) => Start < other.End && other.Start < End;
}

public record Meeting(Guid Id, string Title, TimeInterval Interval, IReadOnlyList<string> AttendeeIds);

public interface IScheduleMerger
{
    IReadOnlyList<TimeInterval> MergeIntervals(IEnumerable<TimeInterval> intervals);
}

public interface IFreeSlotFinder
{
    IReadOnlyList<TimeInterval> FindFreeSlots(
        IEnumerable<TimeInterval> busyIntervals,
        TimeInterval window,
        TimeSpan minDuration
    );
}
```

---

## 🏛️ Phase 3: Class & Flow Modeling

### Interval Merge & Free Slot Discovery Flowchart

This flowchart traces the exact pipeline from raw attendee schedules to usable meeting slots.

```mermaid
flowchart TD
    Raw["📦 Raw Busy Intervals<br/>A: [9:00, 10:30), [13:00, 14:00)<br/>B: [10:00, 11:30), [13:30, 15:00)"] --> Sort["🔀 Sort by Start Ascending"]
    Sort --> Merge{"🔍 Overlap or Abut?<br/>Current.End >= Next.Start"}
    Merge -->|"✅ Yes: Fuse"| Consolidated["🧱 Consolidated Busy Blocks<br/>[9:00, 11:30), [13:00, 15:00)"]
    Consolidated --> Invert["🔄 Invert Against Window<br/>[9:00, 17:00)"]
    Invert --> Filter{"🎯 Gap >= MinDuration?<br/>(e.g. 30 mins)"}
    Filter -->|"✅ Keep"| FreeSlots["📅 Common Free Slots<br/>[11:30, 13:00) (90m)<br/>[15:00, 17:00) (120m)"]

    style Raw fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Sort fill:#fff8e1,stroke:#f9a825,color:#e65100
    style Merge fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style Consolidated fill:#ede7f6,stroke:#512da8,color:#311b92
    style Invert fill:#e0f7fa,stroke:#00838f,color:#006064
    style Filter fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style FreeSlots fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

### Domain Class Diagram

Notice how `CalendarSchedulerService` owns the per-user calendars while delegating interval math to injected strategies. `UserCalendar` implements `IDisposable` because it wraps an unmanaged synchronization primitive (`ReaderWriterLockSlim`).

```mermaid
classDiagram
    direction TB

    class TimeInterval {
        <<struct>>
        +DateTimeOffset Start
        +DateTimeOffset End
        +TimeSpan Duration
        +Overlaps(TimeInterval other) bool
        +CompareTo(TimeInterval other) int
    }

    class Meeting {
        +Guid Id
        +string Title
        +TimeInterval Interval
        +IReadOnlyList~string~ AttendeeIds
    }

    class UserCalendar {
        +string UserId
        -SortedSet~TimeInterval~ _busyIntervals
        -ReaderWriterLockSlim _calendarLock
        +HasConflict(TimeInterval proposed) bool
        +TryBook(TimeInterval interval) bool
        +GetBusyIntervals() IReadOnlyList~TimeInterval~
        +Dispose() void
    }

    class IScheduleMerger {
        <<interface>>
        +MergeIntervals(IEnumerable~TimeInterval~) IReadOnlyList~TimeInterval~
    }

    class GreedyScheduleMerger {
        +MergeIntervals(IEnumerable~TimeInterval~) IReadOnlyList~TimeInterval~
    }

    class IFreeSlotFinder {
        <<interface>>
        +FindFreeSlots(busy, window, minDuration) IReadOnlyList~TimeInterval~
    }

    class CalendarSchedulerService {
        -ConcurrentDictionary~string, UserCalendar~ _calendars
        -IScheduleMerger _merger
        -IFreeSlotFinder _slotFinder
        +BookMeeting(...) Meeting
        +FindCommonFreeSlots(...) IReadOnlyList~TimeInterval~
    }

    Meeting *-- TimeInterval
    UserCalendar o-- TimeInterval
    GreedyScheduleMerger ..|> IScheduleMerger
    CalendarSchedulerService o-- UserCalendar
    CalendarSchedulerService o-- IScheduleMerger
    CalendarSchedulerService o-- IFreeSlotFinder
```

---

## 🏛️ Phase 4: Algorithmic & Concurrency Patterns

### Why Sorting by `Start` Unlocks a Single-Pass Greedy Merge

Without sorting, checking whether any two intervals overlap forces you to compare every pair, which costs `O(N^2)` work and produces confusing merge chains when a late-appearing interval bridges two earlier ones. Sorting all intervals by `Start` ascending changes the game completely: once you process them from left to right, the current merged block `current` is guaranteed to start no later than every interval you have not seen yet. Therefore, the *only* way the next interval `next` can overlap or touch `current` is if `next.Start <= current.End`. If it does, you simply stretch `current.End = max(current.End, next.End)` and keep walking. If `next.Start > current.End`, then `current` is permanently finished because no future interval can start earlier than `next.Start`. This invariant turns an `O(N^2)` mess into a clean `O(N log N)` sort followed by a single `O(N)` pass.

### Inverting Busy Blocks Against the Work Window to Find Free Slots

Once every attendee's busy blocks are fused into one sorted, non-overlapping list, discovering free time becomes a straightforward left-to-right cursor walk across the requested work window `[WindowStart, WindowEnd)`. Think of a bookmark cursor starting at `WindowStart`. Every time you encounter a busy block `[B.Start, B.End)`, the space sitting strictly between `cursor` and the clamped `B.Start` is guaranteed to be completely empty for every attendee. If that gap is at least `minDuration`, you emit `[cursor, B.Start)` as a valid meeting slot. You then slide `cursor` forward to `max(cursor, B.End)` so nested or trailing edges never pull the cursor backward. After the loop finishes, one final check captures any open time between `cursor` and `WindowEnd`.

### Dynamic Conflict Detection via Balanced BST (`O(log N)`)

When bookings arrive one at a time, storing a user's *non-overlapping* meetings in a self-balancing Red-Black Tree (`SortedSet<TimeInterval>` ordered by `Start`, then `End`) eliminates full linear scans. Because existing meetings never overlap each other, a newly proposed meeting `[Start, End)` can only collide with at most two neighbors:

1. **Immediate Predecessor:** The meeting with the largest `Start <= proposed.Start`. If its `End` spills past `proposed.Start`, the two meetings overlap.
2. **Immediate Successor:** The meeting with the smallest `Start >= proposed.Start`. If it starts before `proposed.End`, the two meetings overlap.

In C#, `SortedSet<TimeInterval>.GetViewBetween(lower, upper)` creates a lightweight range view over the Red-Black Tree without copying elements into a list. Reading `.Max` on the lower view and `.Min` on the upper view traverses straight down the tree in `O(log N)` time, giving true logarithmic conflict detection.

---

## 🏛️ Phase 5: Production-Ready Idiomatic Implementations

### C# (.NET 8 / 9) Primary Implementation

In the C# implementation below, notice three deliberate production choices: `UserCalendar.HasConflict` and `TryBook` share a true `O(log N)` `GetViewBetween` predecessor/successor helper instead of running an `O(N)` LINQ scan; `UserCalendar` implements `IDisposable` to clean up its `ReaderWriterLockSlim`; and `FreeSlotFinder` clamps busy blocks to the query window boundaries before measuring gaps.

```csharp
using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Linq;
using System.Threading;

namespace CalendarSchedulingEngine;

public readonly record struct TimeInterval : IComparable<TimeInterval>
{
    public DateTimeOffset Start { get; }
    public DateTimeOffset End { get; }

    public TimeSpan Duration => End - Start;

    public TimeInterval(DateTimeOffset start, DateTimeOffset end)
    {
        if (end < start)
            throw new ArgumentException("End time cannot be earlier than start time.");
        Start = start;
        End = end;
    }

    // Half-open [Start, End) overlap check: touching boundaries (E1 == S2) do not conflict.
    public bool Overlaps(TimeInterval other) => Start < other.End && other.Start < End;

    public int CompareTo(TimeInterval other)
    {
        var startComparison = Start.CompareTo(other.Start);
        return startComparison != 0 ? startComparison : End.CompareTo(other.End);
    }
}

public record Meeting(Guid Id, string Title, TimeInterval Interval, IReadOnlyList<string> AttendeeIds);

// -------------------- Strategy: Interval Merger --------------------
public interface IScheduleMerger
{
    IReadOnlyList<TimeInterval> MergeIntervals(IEnumerable<TimeInterval> intervals);
}

public class GreedyScheduleMerger : IScheduleMerger
{
    public IReadOnlyList<TimeInterval> MergeIntervals(IEnumerable<TimeInterval> intervals)
    {
        var sorted = intervals.OrderBy(i => i.Start).ToList();
        if (sorted.Count <= 1) return sorted;

        var merged = new List<TimeInterval>();
        var current = sorted[0];

        for (var i = 1; i < sorted.Count; i++)
        {
            var next = sorted[i];

            if (current.End >= next.Start)
            {
                // Overlapping or abutting: merge into one block by keeping the farther end time.
                var newEnd = current.End > next.End ? current.End : next.End;
                current = new TimeInterval(current.Start, newEnd);
            }
            else
            {
                // Disjoint gap found: finalize current block and advance to next.
                merged.Add(current);
                current = next;
            }
        }

        merged.Add(current);
        return merged;
    }
}

// -------------------- Free Slot Finder --------------------
public interface IFreeSlotFinder
{
    IReadOnlyList<TimeInterval> FindFreeSlots(
        IEnumerable<TimeInterval> busyIntervals,
        TimeInterval window,
        TimeSpan minDuration
    );
}

public class FreeSlotFinder : IFreeSlotFinder
{
    private readonly IScheduleMerger _merger;

    public FreeSlotFinder(IScheduleMerger? merger = null)
    {
        _merger = merger ?? new GreedyScheduleMerger();
    }

    public IReadOnlyList<TimeInterval> FindFreeSlots(
        IEnumerable<TimeInterval> busyIntervals,
        TimeInterval window,
        TimeSpan minDuration)
    {
        // Ignore busy blocks completely outside the requested window before sorting/merging.
        var consolidated = _merger.MergeIntervals(
            busyIntervals.Where(b => b.Overlaps(window))
        );

        var freeSlots = new List<TimeInterval>();
        var cursor = window.Start;

        foreach (var busy in consolidated)
        {
            // Clamp the busy block to [window.Start, window.End) so meetings that began
            // before work hours or run past closing time cannot emit out-of-window gaps.
            var effectiveBusyStart = busy.Start < window.Start ? window.Start : busy.Start;
            var effectiveBusyEnd = busy.End > window.End ? window.End : busy.End;

            // Any empty span strictly between cursor and the clamped busy start is free.
            if (effectiveBusyStart > cursor)
            {
                var gap = effectiveBusyStart - cursor;
                if (gap >= minDuration)
                {
                    freeSlots.Add(new TimeInterval(cursor, effectiveBusyStart));
                }
            }

            // Advance cursor only forward so nested/short blocks never rewind it.
            if (effectiveBusyEnd > cursor)
            {
                cursor = effectiveBusyEnd;
            }
        }

        // Capture any trailing free time left between the last busy block and window.End.
        if (window.End - cursor >= minDuration)
        {
            freeSlots.Add(new TimeInterval(cursor, window.End));
        }

        return freeSlots;
    }
}

// -------------------- User Calendar Entity --------------------
public sealed class UserCalendar : IDisposable
{
    private static readonly TimeInterval MinSentinel = new(DateTimeOffset.MinValue, DateTimeOffset.MinValue);
    private static readonly TimeInterval MaxSentinel = new(DateTimeOffset.MaxValue, DateTimeOffset.MaxValue);

    public string UserId { get; }
    private readonly SortedSet<TimeInterval> _busyIntervals = new();
    private readonly ReaderWriterLockSlim _calendarLock = new();
    private bool _disposed;

    public UserCalendar(string userId)
    {
        UserId = userId ?? throw new ArgumentNullException(nameof(userId));
    }

    public bool HasConflict(TimeInterval proposed)
    {
        ObjectDisposedException.ThrowIf(_disposed, this);

        _calendarLock.EnterReadLock();
        try
        {
            return HasConflictUnsafe(proposed);
        }
        finally
        {
            _calendarLock.ExitReadLock();
        }
    }

    public bool TryBook(TimeInterval interval)
    {
        ObjectDisposedException.ThrowIf(_disposed, this);

        _calendarLock.EnterWriteLock();
        try
        {
            if (HasConflictUnsafe(interval))
                return false;

            _busyIntervals.Add(interval);
            return true;
        }
        finally
        {
            _calendarLock.ExitWriteLock();
        }
    }

    public IReadOnlyList<TimeInterval> GetBusyIntervals()
    {
        ObjectDisposedException.ThrowIf(_disposed, this);

        _calendarLock.EnterReadLock();
        try
        {
            return _busyIntervals.ToList();
        }
        finally
        {
            _calendarLock.ExitReadLock();
        }
    }

    // Must be called while holding either the read lock or write lock.
    // Runs in O(log N) by checking only the immediate predecessor and successor in the Red-Black Tree.
    private bool HasConflictUnsafe(TimeInterval proposed)
    {
        // Predecessor: largest interval with Start <= proposed.Start.
        // If no element exists in the view, .Max returns default(TimeInterval) which never overlaps.
        var predUpper = new TimeInterval(proposed.Start, DateTimeOffset.MaxValue);
        var predecessor = _busyIntervals.GetViewBetween(MinSentinel, predUpper).Max;
        if (predecessor.Overlaps(proposed))
            return true;

        // Successor: smallest interval with Start >= proposed.Start.
        // Using proposed.Start as both fields ensures any interval starting at proposed.Start is included.
        var succLower = new TimeInterval(proposed.Start, proposed.Start);
        var successor = _busyIntervals.GetViewBetween(succLower, MaxSentinel).Min;
        return successor.Overlaps(proposed);
    }

    public void Dispose()
    {
        if (_disposed) return;
        _disposed = true;
        _calendarLock.Dispose();
    }
}

// -------------------- Calendar Scheduling Service --------------------
public sealed class CalendarSchedulerService : IDisposable
{
    private readonly ConcurrentDictionary<string, UserCalendar> _calendars = new();
    private readonly IScheduleMerger _merger;
    private readonly IFreeSlotFinder _slotFinder;
    private bool _disposed;

    public CalendarSchedulerService(
        IScheduleMerger? merger = null,
        IFreeSlotFinder? slotFinder = null)
    {
        _merger = merger ?? new GreedyScheduleMerger();
        _slotFinder = slotFinder ?? new FreeSlotFinder(_merger);
    }

    public UserCalendar GetOrCreateCalendar(string userId)
    {
        ObjectDisposedException.ThrowIf(_disposed, this);
        return _calendars.GetOrAdd(userId, id => new UserCalendar(id));
    }

    public Meeting? BookMeeting(string title, TimeInterval interval, List<string> attendeeIds)
    {
        ObjectDisposedException.ThrowIf(_disposed, this);

        var affectedCalendars = attendeeIds.Select(GetOrCreateCalendar).ToList();

        // Lexicographical lock ordering eliminates cross-calendar deadlocks.
        var orderedCalendars = affectedCalendars.OrderBy(c => c.UserId).ToList();

        // 1. Check all attendees for conflicts before mutating any calendar.
        if (orderedCalendars.Any(c => c.HasConflict(interval)))
            return null;

        // 2. Commit bookings. (In production, acquire all write locks in UserId order
        //    across both check and commit phases so the entire multi-attendee booking is atomic.)
        foreach (var cal in orderedCalendars)
        {
            if (!cal.TryBook(interval))
            {
                return null;
            }
        }

        return new Meeting(Guid.NewGuid(), title, interval, attendeeIds);
    }

    public IReadOnlyList<TimeInterval> FindCommonFreeSlots(
        IEnumerable<string> attendeeIds,
        TimeInterval window,
        TimeSpan minDuration)
    {
        ObjectDisposedException.ThrowIf(_disposed, this);

        var allBusy = new List<TimeInterval>();
        foreach (var id in attendeeIds)
        {
            if (_calendars.TryGetValue(id, out var cal))
            {
                allBusy.AddRange(cal.GetBusyIntervals());
            }
        }

        return _slotFinder.FindFreeSlots(allBusy, window, minDuration);
    }

    public void Dispose()
    {
        if (_disposed) return;
        _disposed = true;
        foreach (var calendar in _calendars.Values)
        {
            calendar.Dispose();
        }
    }
}
```

---

### Python (3.11+) Secondary Implementation

Python's standard library does not ship a Red-Black Tree, so `UserCalendar` keeps its intervals sorted and uses `bisect.bisect_left` to perform the exact same `O(log N)` predecessor/successor conflict check. Note that inserting into a contiguous Python `list` shifts trailing elements in `O(N)` time, whereas C#'s `SortedSet<T>` inserts in `O(log N)` time.

```python
from __future__ import annotations
import bisect
from dataclasses import dataclass
from datetime import datetime, timedelta
import threading
from typing import Dict, List, Optional
import uuid


@dataclass(frozen=True)
class TimeInterval:
    start: datetime
    end: datetime

    def __post_init__(self) -> None:
        if self.end < self.start:
            raise ValueError("End time must be after start time.")

    @property
    def duration(self) -> timedelta:
        return self.end - self.start

    def overlaps(self, other: TimeInterval) -> bool:
        # Half-open [start, end) overlap check: touching edges do not conflict.
        return self.start < other.end and other.start < self.end

    def __lt__(self, other: TimeInterval) -> bool:
        return (self.start, self.end) < (other.start, other.end)


@dataclass
class Meeting:
    id: uuid.UUID
    title: str
    interval: TimeInterval
    attendee_ids: List[str]


# -------------------- Greedy Schedule Merger --------------------
class GreedyScheduleMerger:
    def merge(self, intervals: List[TimeInterval]) -> List[TimeInterval]:
        if len(intervals) <= 1:
            return list(intervals)

        sorted_intervals = sorted(intervals, key=lambda i: i.start)
        merged: List[TimeInterval] = []
        curr = sorted_intervals[0]

        for nxt in sorted_intervals[1:]:
            if curr.end >= nxt.start:
                # Overlapping or abutting: extend the active busy block.
                curr = TimeInterval(curr.start, max(curr.end, nxt.end))
            else:
                merged.append(curr)
                curr = nxt

        merged.append(curr)
        return merged


# -------------------- Free Slot Finder --------------------
class FreeSlotFinder:
    def __init__(self, merger: Optional[GreedyScheduleMerger] = None):
        self.merger = merger or GreedyScheduleMerger()

    def find_free_slots(
        self,
        busy_intervals: List[TimeInterval],
        window: TimeInterval,
        min_duration: timedelta,
    ) -> List[TimeInterval]:
        relevant = [b for b in busy_intervals if b.overlaps(window)]
        consolidated = self.merger.merge(relevant)

        free_slots: List[TimeInterval] = []
        cursor = window.start

        for busy in consolidated:
            # Clamp busy blocks to [window.start, window.end) to avoid out-of-window gaps.
            b_start = max(busy.start, window.start)
            b_end = min(busy.end, window.end)

            if b_start > cursor and (b_start - cursor) >= min_duration:
                free_slots.append(TimeInterval(cursor, b_start))

            if b_end > cursor:
                cursor = b_end

        if (window.end - cursor) >= min_duration:
            free_slots.append(TimeInterval(cursor, window.end))

        return free_slots


# -------------------- User Calendar Entity --------------------
class UserCalendar:
    def __init__(self, user_id: str):
        self.user_id = user_id
        self._busy: List[TimeInterval] = []
        self._starts: List[datetime] = []
        self._lock = threading.RLock()

    def _has_conflict_unlocked(self, interval: TimeInterval) -> bool:
        # O(log N) binary search for insertion position by start time.
        idx = bisect.bisect_left(self._starts, interval.start)

        # Check immediate predecessor (starts before interval.start).
        if idx > 0 and self._busy[idx - 1].overlaps(interval):
            return True

        # Check immediate successor (starts at or after interval.start).
        if idx < len(self._busy) and self._busy[idx].overlaps(interval):
            return True

        return False

    def has_conflict(self, interval: TimeInterval) -> bool:
        with self._lock:
            return self._has_conflict_unlocked(interval)

    def try_book(self, interval: TimeInterval) -> bool:
        with self._lock:
            if self._has_conflict_unlocked(interval):
                return False

            idx = bisect.bisect_left(self._starts, interval.start)
            self._starts.insert(idx, interval.start)
            self._busy.insert(idx, interval)
            return True

    def get_busy_intervals(self) -> List[TimeInterval]:
        with self._lock:
            return list(self._busy)


# -------------------- Service Orchestrator --------------------
class CalendarSchedulerService:
    def __init__(self):
        self._calendars: Dict[str, UserCalendar] = {}
        self._merger = GreedyScheduleMerger()
        self._slot_finder = FreeSlotFinder(self._merger)
        self._global_lock = threading.RLock()

    def get_or_create_calendar(self, user_id: str) -> UserCalendar:
        with self._global_lock:
            if user_id not in self._calendars:
                self._calendars[user_id] = UserCalendar(user_id)
            return self._calendars[user_id]

    def book_meeting(
        self, title: str, interval: TimeInterval, attendee_ids: List[str]
    ) -> Optional[Meeting]:
        # Sort attendee IDs deterministically before acquiring locks to prevent deadlocks.
        sorted_attendee_ids = sorted(attendee_ids)
        cals = [self.get_or_create_calendar(uid) for uid in sorted_attendee_ids]

        with self._global_lock:
            if any(c.has_conflict(interval) for c in cals):
                return None
            for c in cals:
                c.try_book(interval)

        return Meeting(uuid.uuid4(), title, interval, attendee_ids)

    def find_common_free_slots(
        self,
        attendee_ids: List[str],
        window: TimeInterval,
        min_duration: timedelta,
    ) -> List[TimeInterval]:
        busy: List[TimeInterval] = []
        for uid in attendee_ids:
            cal = self._calendars.get(uid)
            if cal:
                busy.extend(cal.get_busy_intervals())
        return self._slot_finder.find_free_slots(busy, window, min_duration)
```

---

## 🏛️ Phase 6: Extensibility Drill & Edge Cases

Interviewers routinely push on subtle boundary conditions after you finish coding. Walk through each row below proactively so you catch bugs before they do.

| Edge Case | Failure Mode / Trap | Production Solution |
| :--- | :--- | :--- |
| **Abutting / Consecutive Meetings** | Meeting 1 ends at `10:00` while Meeting 2 starts at `10:00`, triggering a false conflict under `<=`. | The half-open overlap rule `S1 < E2 && S2 < E1` returns `false`, so consecutive meetings touch cleanly without conflict. |
| **Enclosed / Nested Intervals** | Meeting A spans `[09:00, 11:00)` and Meeting B sits completely inside at `[09:30, 10:00)`. | Using `max(current.End, next.End)` absorbs the shorter meeting without shrinking the merged block's end boundary. |
| **Cross-Calendar Deadlock** | Alice books Alice + Bob at the exact same moment Bob books Bob + Alice, creating a circular wait. | Sort participant calendars deterministically by `UserId` ascending before acquiring locks so lock order is always identical. |
| **Zero Common Free Slots** | Attendees hold disjoint busy blocks that cover the entire requested window `[09:00, 17:00)`. | `FindCommonFreeSlots` returns an empty list gracefully, allowing the API caller or UI to suggest the next available day. |
| **Dynamic Recurring Meetings (RRULE)** | Materializing a weekly meeting across several years floods storage with hundreds of rows. | Persist the recurrence rule and expand it into concrete `[Start, End)` instances lazily only for the requested query window. |
