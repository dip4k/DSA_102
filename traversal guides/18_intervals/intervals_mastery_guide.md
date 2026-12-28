# 18. Intervals & Line Sweep Mastery Guide

## Summary Table

| Level | Mental Model | Pointer/State | Drill Problems |
| :--- | :--- | :--- | :--- |
| **1. Merge Intervals** | Sort by start, expand active interval | `prev` interval reference | [LeetCode 56: Merge Intervals] (Medium) |
| **2. Insert Interval** | 3 Phases: Left (keep), Middle (merge), Right (keep) | index `i` | [LeetCode 57: Insert Interval] (Medium) |
| **3. Sweep Line** | Chronological timeline of +1 (start) and -1 (end) events | `active_count`, `max_count` | [LeetCode 253: Meeting Rooms II] (Medium) |
| **4. Min Arrows** | Greedy: Sort by end time, shoot at earliest end | `last_arrow_pos` | [LeetCode 452: Minimum Number of Arrows to Burst Balloons] (Medium) |

> [!NOTE]
> Interval scheduling and non-overlapping interval selection are solved using greedy choice paradigms. For the theoretical proof (Exchange Argument) and conflict resolution, see the [Greedy Traversal Mastery Guide](../19_greedy/greedy_mastery_guide.md#level-2-sorting-based-greedy-intervals).

## Pattern Selection Flowchart

Use this decision tree to quickly identify which interval pattern fits an unseen interview problem:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start["📅 Interval Problem"] --> Q1{"What is the goal?"}
    Q1 -->|"Combine overlaps"| Q2{"Already sorted<br/>+ 1 new interval?"}
    Q2 -->|"No"| M1["🔀 Level 1: Merge Intervals<br/>Sort by start, expand prev.end"]
    Q2 -->|"Yes"| M2["➕ Level 2: Insert Interval<br/>3-Phase scan: Left, Merge, Right"]
    Q1 -->|"Count max concurrent"| M3["📊 Level 3: Sweep Line<br/>Sort +1 start / -1 end events"]
    Q1 -->|"Min arrows / max non-overlapping"| M4["🎯 Level 4: Greedy by End<br/>Sort by end, shoot at earliest end"]

    style Start fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Q1 fill:#fff8e1,stroke:#f57f17,color:#e65100
    style Q2 fill:#fff8e1,stroke:#f57f17,color:#e65100
    style M1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style M2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style M3 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style M4 fill:#fce4ec,stroke:#c2185b,color:#880e4f
```

---

## Level 1: Merge Intervals

Imagine you are cleaning up a messy day-planner filled with sticky notes for meetings, where some meetings overlap and others sit back-to-back. Your goal is to consolidate any overlapping sticky notes into single, solid blocks of busy time.

If the sticky notes are scattered randomly on your desk, you would have to compare every note against every other note. However, the moment you line them up chronologically by their **start time**, the problem becomes effortless: you only ever need to look at the **most recent merged block** (`prev`) and the **next meeting** (`curr`) in line. If `curr` starts before or right when `prev` ends (`curr.start <= prev.end`), they overlap, so you stretch `prev.end` to cover `max(prev.end, curr.end)`. Otherwise, `curr` starts cleanly after `prev` finishes, so you lock `prev` in and start a new active block with `curr`.

### Clarifying Questions & Bounds
Before coding, confirm these details with your interviewer:
1. **Closed vs. Half-Open Intervals:** Are touching intervals like `[1, 4]` and `[4, 5]` considered overlapping? (In LeetCode 56, intervals are closed `[start, end]`, so sharing endpoint `4` counts as overlapping and merges into `[1, 5]`.)
2. **Input Ordering & Mutability:** Is the input array guaranteed to be sorted? (Usually no.) Can we sort the input array in place, or should we avoid mutating the caller's inner arrays?
3. **Bounds & Empty Input:** Can `intervals` be empty? Can coordinates be negative or as large as `INT_MIN` / `INT_MAX`?

### Naive Baseline -> Bottleneck -> Pattern Pivot
- **Naive Baseline (`O(N^2)`):** Pick an interval and scan the entire remaining list to find any interval that overlaps with it, merge them, and repeat until no more merges happen. Because merging two intervals can create a wider interval that now overlaps with something you already skipped, you may have to re-scan multiple times.
- **The Bottleneck:** Unsorted intervals force you to check every pair because an interval that overlaps with your current block could be hiding anywhere in the array.
- **The Pattern Pivot (`O(N log N)`):** **Sorting by start time** eliminates backward lookups. Once `intervals` is sorted by `start`, every future interval starts at or after `prev.start`. Therefore, if `curr.start > prev.end`, *no* subsequent interval can possibly overlap with `prev` either, because every interval after `curr` starts even later (`>= curr.start > prev.end`). That single guarantee lets us finish in one linear pass after sorting.

### What to Say Out Loud (Interview Talk-Track)
> "If the intervals are unsorted, checking every pair for overlaps would take `O(N^2)` time. Instead, I will sort the intervals by their start time in `O(N log N)` time. Once sorted, any interval that overlaps with our current merged block must appear immediately next, so we can sweep through once in `O(N)` time, either extending the last block's end with `max(prev.end, curr.end)` or appending a new block."

### Visual State Transitions

Intervals: `[[1,3], [2,6], [8,10], [15,18]]`

| Step | `curr` | `prev` in Result | Overlap? | Action | `result` State |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Initial | - | - | - | Copy & add first | `[[1,3]]` |
| `i=1` | `[2,6]` | `[1,3]` | Yes (`2 <= 3`) | Update `prev.end = max(3, 6)` | `[[1,6]]` |
| `i=2` | `[8,10]` | `[1,6]` | No (`8 > 6`) | Add `curr` | `[[1,6], [8,10]]` |
| `i=3` | `[15,18]` | `[8,10]` | No (`15 > 10`) | Add `curr` | `[[1,6], [8,10], [15,18]]` |

### Complexity Deconstruction
- **Time Complexity:** `O(N log N)` dominated by sorting the `N` intervals. The linear merge scan takes `O(N)`.
- **Auxiliary Space:** `O(log N)` to `O(N)` depending on the language's sorting implementation (Timsort in Python uses `O(N)` worst-case; Quicksort/IntroSort in .NET uses `O(log N)` stack space).
- **Output Space:** `O(N)` in the worst case when no intervals overlap and all `N` intervals appear in the returned list.

### Code Snippets

```python
# Problem: Given an array of intervals, merge all overlapping intervals and return an array of the non-overlapping intervals that cover all the intervals in the input.
def merge(intervals: list[list[int]]) -> list[list[int]]:
    # 1. Guard against empty input
    if not intervals:
        return []

    # 2. Sort by start time so any potential overlap appears immediately next
    intervals.sort(key=lambda x: x[0])

    # 3. Copy the first interval to avoid mutating the caller's inner list
    res = [[intervals[0][0], intervals[0][1]]]

    # 4. Scan remaining intervals once
    for start, end in intervals[1:]:
        prev = res[-1]

        # 5. Closed-interval overlap check: touching endpoints (start == prev[1]) merge
        if start <= prev[1]:
            # Use max() because the current interval may be fully nested inside prev
            prev[1] = max(prev[1], end)
        else:
            # Disjoint interval: copy and start a new active block
            res.append([start, end])

    return res
```

```csharp
// Problem: Given an array of intervals, merge all overlapping intervals and return an array of the non-overlapping intervals that cover all the intervals in the input.
public int[][] Merge(int[][] intervals) {
    // 1. Guard against null or empty input
    if (intervals == null || intervals.Length == 0) {
        return Array.Empty<int[]>();
    }

    // 2. Sort by start time using CompareTo to prevent integer overflow
    Array.Sort(intervals, (a, b) => a[0].CompareTo(b[0]));

    // 3. Copy the first interval so we do not mutate the caller's inner array
    var res = new List<int[]> { new int[] { intervals[0][0], intervals[0][1] } };

    // 4. Scan remaining intervals once without LINQ allocations
    for (int i = 1; i < intervals.Length; i++) {
        int[] curr = intervals[i];
        int[] prev = res[^1];

        // 5. Closed-interval overlap check: touching endpoints merge
        if (curr[0] <= prev[1]) {
            // Use Math.Max because curr may be completely nested inside prev
            prev[1] = Math.Max(prev[1], curr[1]);
        } else {
            // Disjoint interval: copy and start a new active block
            res.Add(new int[] { curr[0], curr[1] });
        }
    }

    return res.ToArray();
}
```

### Edge-Case Dry Run
1. **Empty Array (`[]`):** The guard clause immediately returns `[]` without indexing out of bounds.
2. **Single Interval (`[[5, 10]]`):** `res` starts with `[[5, 10]]`, the loop does not run, and `[[5, 10]]` is returned.
3. **Touching Boundaries (`[[1, 4], [4, 5]]`):** At `i = 1`, `4 <= 4` is true, so `prev[1]` updates to `max(4, 5) = 5`, returning `[[1, 5]]`.
4. **Fully Nested (`[[1, 10], [2, 3]]`):** At `i = 1`, `2 <= 10` is true, and `max(10, 3)` keeps `prev[1]` at `10`, returning `[[1, 10]]`.
5. **Extreme Bounds (`[[-2147483648, 0], [0, 2147483647]]`):** Using `CompareTo` in C# avoids `a[0] - b[0]` overflow, and both merge cleanly into `[[-2147483648, 2147483647]]`.

### Gotchas & Pitfalls
- **Forgetting to Sort First:** If the input is not sorted by start time, an interval like `[0, 2]` appearing at the end of the array will never be merged with `[1, 3]` at the beginning.
- **Overwriting `prev[1]` Instead of Taking `max`:** Writing `prev[1] = curr[1]` breaks nested intervals like `[1, 10]` followed by `[2, 3]`, accidentally shrinking the merged block down to `[1, 3]`.
- **Comparator Integer Overflow:** In C# or Java, writing `(a, b) => a[0] - b[0]` overflows when comparing `INT_MIN` and `INT_MAX`. Always use `a[0].CompareTo(b[0])`.

### Drill Problems
- `[LeetCode 56: Merge Intervals] (Medium)`

---

## Level 2: Insert Interval

Think of this as sliding a **new appointment** into a calendar that is **already clean, sorted, and free of overlaps**. Because the existing schedule is already in order, you do not need to dump all the appointments on the floor and re-sort them.

Instead, you walk through your calendar from morning to evening in three natural phases:
1. **Left Phase (Strictly Before):** Any meeting that finishes completely before your new appointment starts (`curr.end < new.start`) is untouched—copy it straight into the new schedule.
2. **Middle Phase (The Collision Zone):** Every meeting that starts before or right as your new appointment ends (`curr.start <= new.end`) collides with your new appointment. You absorb all of them into `merged` by stretching `merged.start = min(merged.start, curr.start)` and `merged.end = max(merged.end, curr.end)`. Once you pass the collision zone, drop `merged` into the schedule.
3. **Right Phase (Strictly After):** Every remaining meeting starts after `merged` finishes, so copy the rest straight over.

### Clarifying Questions & Bounds
1. **Pre-Sorted & Non-Overlapping Guarantee:** Is `intervals` guaranteed to be sorted by `start` and already non-overlapping? (Yes, that is the core contract of LeetCode 57.)
2. **Touching Boundaries:** Does `[1, 3]` overlap with a new interval `[3, 5]`? (Yes, closed intervals share `3` and merge into `[1, 5]`.)
3. **Input Mutation:** Should we avoid mutating the caller's `newInterval` array in place? (Yes—copying `[newInterval[0], newInterval[1]]` prevents unexpected side effects.)

### Naive Baseline -> Bottleneck -> Pattern Pivot
- **Naive Baseline (`O(N log N)`):** Append `newInterval` to `intervals` and run Level 1's Merge Intervals (sort + scan).
- **The Bottleneck:** Re-sorting an array that is *already* sorted wastes `O(N log N)` time just to place a single element.
- **The Pattern Pivot (`O(N)`):** Because `intervals` is already sorted and disjoint, all intervals overlapping `newInterval` form **one contiguous slice** in the middle. A single three-phase `while` loop partitions the array into Left, Middle, and Right in `O(N)` time with zero sorting.

### What to Say Out Loud (Interview Talk-Track)
> "We could append `newInterval` and run Merge Intervals in `O(N log N)`, but since the input is already sorted and non-overlapping, we can do this in a single `O(N)` pass. I'll use three sequential `while` loops: first copy intervals ending strictly before `newInterval` starts, then merge all overlapping intervals where `curr.start <= merged.end` into a copy of `newInterval`, append the merged result, and finally copy the remaining intervals."

### Visual State Transitions

Intervals: `[[1,2], [3,5], [6,7], [8,10], [12,16]]`, New: `[4,8]`

| Phase | `curr` | Condition | Action / `merged` State | Result State |
| :--- | :--- | :--- | :--- | :--- |
| 1 (Left) | `[1,2]` | `2 < 4` | Add `[1,2]` | `[[1,2]]` |
| 2 (Merge) | `[3,5]` | `3 <= 8` | `merged = [min(3,4), max(5,8)]` -> `[3,8]` | `[[1,2]]` |
| 2 (Merge) | `[6,7]` | `6 <= 8` | `merged = [min(6,3), max(7,8)]` -> `[3,8]` | `[[1,2]]` |
| 2 (Merge) | `[8,10]` | `8 <= 8` | `merged = [min(8,3), max(10,8)]` -> `[3,10]` | `[[1,2]]` |
| End 2 | - | `12 > 10` | Add `merged` `[3,10]` | `[[1,2], [3,10]]` |
| 3 (Right) | `[12,16]` | Remaining | Add `[12,16]` | `[[1,2], [3,10], [12,16]]` |

### Complexity Deconstruction
- **Time Complexity:** `O(N)` because index `i` only moves forward from `0` to `N - 1` across the three `while` loops.
- **Auxiliary Space:** `O(1)` extra working memory (only index `i`, `n`, and the two-element `merged` copy).
- **Output Space:** `O(N)` for the returned list of intervals.

### Code Snippets

```python
# Problem: Insert a new interval into a sorted array of non-overlapping intervals, merging any overlapping intervals to maintain the sorted, non-overlapping property.
def insert(intervals: list[list[int]], newInterval: list[int]) -> list[list[int]]:
    res = []
    i, n = 0, len(intervals)
    # Copy newInterval so we never mutate the caller's input in place
    merged = [newInterval[0], newInterval[1]]

    # 1. Phase 1 (Left): Add all intervals that end strictly before merged starts
    while i < n and intervals[i][1] < merged[0]:
        res.append(intervals[i])
        i += 1

    # 2. Phase 2 (Middle): Merge all intervals that overlap with merged
    while i < n and intervals[i][0] <= merged[1]:
        merged[0] = min(merged[0], intervals[i][0])
        merged[1] = max(merged[1], intervals[i][1])
        i += 1
    # Append the fully expanded merged interval
    res.append(merged)

    # 3. Phase 3 (Right): Add all remaining intervals that start after merged ends
    while i < n:
        res.append(intervals[i])
        i += 1

    return res
```

```csharp
// Problem: Insert a new interval into a sorted array of non-overlapping intervals, merging any overlapping intervals to maintain the sorted, non-overlapping property.
public int[][] Insert(int[][] intervals, int[] newInterval) {
    var res = new List<int[]>();
    int i = 0, n = intervals.Length;
    // Copy newInterval so we never mutate the caller's input array
    int[] merged = new int[] { newInterval[0], newInterval[1] };

    // 1. Phase 1 (Left): Add all intervals that end strictly before merged starts
    while (i < n && intervals[i][1] < merged[0]) {
        res.Add(intervals[i++]);
    }

    // 2. Phase 2 (Middle): Merge all intervals that overlap with merged
    while (i < n && intervals[i][0] <= merged[1]) {
        merged[0] = Math.Min(merged[0], intervals[i][0]);
        merged[1] = Math.Max(merged[1], intervals[i][1]);
        i++;
    }
    // Append the fully expanded merged interval
    res.Add(merged);

    // 3. Phase 3 (Right): Add all remaining intervals that start after merged ends
    while (i < n) {
        res.Add(intervals[i++]);
    }

    return res.ToArray();
}
```

### Edge-Case Dry Run
1. **Empty Initial List (`intervals = []`, `newInterval = [5, 7]`):** Phase 1 and Phase 2 loops skip (`i < 0` is false), `merged` `[5, 7]` is appended, Phase 3 skips, returning `[[5, 7]]`.
2. **New Interval Before All (`intervals = [[3, 5]]`, `newInterval = [1, 2]`):** Phase 1 skips (`5 < 1` is false), Phase 2 skips (`3 <= 2` is false), `[1, 2]` is appended, Phase 3 adds `[3, 5]`, returning `[[1, 2], [3, 5]]`.
3. **Touching Boundaries (`intervals = [[1, 4], [6, 8]]`, `newInterval = [4, 6]`):** Phase 1 skips `[1, 4]` because `4 < 4` is false. Phase 2 merges both `[1, 4]` and `[6, 8]` into `[1, 8]`, returning `[[1, 8]]`.
4. **Fully Nested Inside Existing (`intervals = [[1, 10]]`, `newInterval = [2, 3]`):** Phase 1 skips (`10 < 2` is false), Phase 2 merges `[1, 10]` with `[2, 3]` -> `[1, 10]`, returning `[[1, 10]]`.

### Gotchas & Pitfalls
- **Forgetting to Append `merged` After Phase 2:** Even if Phase 2's `while` loop executes zero times (meaning `newInterval` sits cleanly in a gap without overlapping anything), you still *must* append `merged` right after Phase 2.
- **Using `<` Instead of `<=` in Phase 2:** Because intervals are closed, `intervals[i][0] == merged[1]` is an overlap. Using `<` instead of `<=` would fail to merge touching intervals like `[1, 4]` and `[4, 6]`.
- **Mutating `newInterval` In Place:** Updating `newInterval[0]` and `newInterval[1]` directly alters the caller's input array; always copy it into a local `merged` pair first.

### Drill Problems
- `[LeetCode 57: Insert Interval] (Medium)`

---

## Level 3: Meeting Rooms (Sweep Line)

Imagine standing at the door of a busy conference center with a mechanical clicker in your hand. Every time a meeting starts, someone walks in and you click **+1**. Every time a meeting ends, someone walks out and you click **-1**. The highest number your clicker ever shows during the day is the exact minimum number of rooms the building needs so nobody ever has to wait in the hallway.

That is the **Sweep Line** pattern: instead of wrestling with two-dimensional `[start, end]` intervals all at once, you break every interval into two independent timeline events—`(start, +1)` and `(end, -1)`—and walk through time in chronological order.

### Clarifying Questions & Bounds
1. **Back-to-Back Meetings:** If Meeting A ends at `10` and Meeting B starts at `10`, can they share the same room? (Yes, in Meeting Rooms II, `[0, 10]` and `[10, 20]` only require `1` room.)
2. **Empty Input:** What should we return if `intervals` is empty? (`0` rooms.)
3. **Coordinate Bounds:** Can timestamps be negative or span up to `INT_MAX`? (Sorting with tuple comparison or `CompareTo` handles any 32-bit integer safely.)

### Naive Baseline -> Bottleneck -> Pattern Pivot
- **Naive Baseline (`O(N^2)`):** For every meeting, count how many other meetings overlap with its start time, or maintain an unsorted list of active rooms and scan all rooms to find a free one for each new meeting.
- **The Bottleneck:** Repeatedly scanning active rooms or checking all pairs wastes `O(N)` work per meeting.
- **The Pattern Pivot (`O(N log N)`):** Decomposing each interval into `(start, +1)` and `(end, -1)` events and sorting them chronologically turns concurrency counting into a simple running sum. **Crucial tie-breaking rule:** when an end event and a start event occur at the exact same timestamp `T`, `-1` **must** be processed before `+1`. Why? Because the departing meeting vacates the room *at* time `T`, freeing it before the arriving meeting claims it—if you processed `+1` first, you would temporarily overcount `active_rooms` by `1` and falsely allocate an extra room.

### What to Say Out Loud (Interview Talk-Track)
> "To find the peak number of concurrent meetings, I'll use a sweep line. I'll split each `[start, end]` interval into two events: `(start, +1)` and `(end, -1)`, then sort all `2N` events by timestamp. On timestamp ties, I'll sort `-1` before `+1` so a room freed at time `T` is immediately available for a meeting starting at `T`. Then a single `O(N)` pass tracking `activeRooms` and `maxRooms` gives the answer in `O(N log N)` time."

### Visual State Transitions

Intervals: `[[0, 30], [5, 10], [15, 20]]`
Events: `(0, +1), (30, -1), (5, +1), (10, -1), (15, +1), (20, -1)`
Sorted: `(0, +1), (5, +1), (10, -1), (15, +1), (20, -1), (30, -1)`

| Time | Event Type | `active_count` | `max_count` |
| :--- | :--- | :--- | :--- |
| 0 | Start (`+1`) | 1 | 1 |
| 5 | Start (`+1`) | 2 | 2 |
| 10 | End (`-1`) | 1 | 2 |
| 15 | Start (`+1`) | 2 | 2 |
| 20 | End (`-1`) | 1 | 2 |
| 30 | End (`-1`) | 0 | 2 |

### Complexity Deconstruction
- **Time Complexity:** `O(N log N)` to sort `2N` events, followed by an `O(N)` linear sweep.
- **Auxiliary Space:** `O(N)` to store the `2N` events list. (Note: You can also sort separate `starts` and `ends` arrays with two pointers—still `O(N)` space unless sorting copies in place—which avoids tuple allocations.)
- **Output Space:** `O(1)` (returns a single integer).

### Code Snippets

```python
# Problem: Given an array of meeting time intervals, find the minimum number of conference rooms required by tracking concurrent meetings.
def minMeetingRooms(intervals: list[list[int]]) -> int:
    if not intervals:
        return 0

    events = []

    # 1. Decompose each interval into a start (+1) and end (-1) event
    for start, end in intervals:
        events.append((start, 1))
        events.append((end, -1))

    # 2. Sort by time; on ties, -1 (end) naturally sorts before +1 (start)
    # This frees a room before allocating a new one at the exact same timestamp
    events.sort(key=lambda x: (x[0], x[1]))

    max_rooms = active_rooms = 0

    # 3. Sweep chronologically across the timeline
    for _, delta in events:
        active_rooms += delta
        max_rooms = max(max_rooms, active_rooms)

    return max_rooms
```

```csharp
// Problem: Given an array of meeting time intervals, find the minimum number of conference rooms required by tracking concurrent meetings.
public int MinMeetingRooms(int[][] intervals) {
    if (intervals == null || intervals.Length == 0) {
        return 0;
    }

    var events = new List<(int time, int delta)>(intervals.Length * 2);

    // 1. Decompose each interval into a start (+1) and end (-1) event
    foreach (var interval in intervals) {
        events.Add((interval[0], 1));
        events.Add((interval[1], -1));
    }

    // 2. Sort by time; on ties, -1 (end) sorts before +1 (start)
    // This ensures a departing meeting frees its room before a new one enters
    events.Sort((a, b) => {
        int timeCmp = a.time.CompareTo(b.time);
        return timeCmp != 0 ? timeCmp : a.delta.CompareTo(b.delta);
    });

    int maxRooms = 0, activeRooms = 0;

    // 3. Sweep chronologically across the timeline
    foreach (var ev in events) {
        activeRooms += ev.delta;
        maxRooms = Math.Max(maxRooms, activeRooms);
    }

    return maxRooms;
}
```

### Edge-Case Dry Run
1. **Empty Array (`[]`):** Returns `0` immediately.
2. **Single Meeting (`[[7, 10]]`):** Events `[(7, +1), (10, -1)]` -> `active_rooms` peaks at `1`, returning `1`.
3. **Touching Boundaries (`[[1, 4], [4, 8]]`):** Events sort as `(1, +1), (4, -1), (4, +1), (8, -1)`. At `t = 4`, `active_rooms` drops from `1` to `0` before rising back to `1`, so `max_rooms` stays `1`.
4. **Fully Nested (`[[1, 10], [2, 3], [4, 5]]`):** `active_rooms` hits `2` at `t = 2`, drops to `1` at `t = 3`, hits `2` at `t = 4`, and returns `2`.

### Gotchas & Pitfalls
- **Wrong Tie-Breaker Order:** If you process `+1` before `-1` at the same timestamp, back-to-back meetings like `[1, 4]` and `[4, 8]` will temporarily push `active_rooms` to `2` and return the wrong answer.
- **Zero-Length Meetings:** If a problem allows `[5, 5]`, sorting `-1` before `+1` treats it as freeing before starting (`0` concurrency), whereas some problem variants consider `[5, 5]` to occupy a room—always clarify zero-length intervals if relevant.

### Drill Problems
- `[LeetCode 253: Meeting Rooms II] (Medium)`

---

## Level 4: Minimum Number of Arrows

Imagine a row of wide balloons pinned horizontally along a wall, each spanning from `x_start` to `x_end`. You fire arrows straight up from below; any balloon whose span covers your arrow's `x`-coordinate pops. Your mission is to pop every balloon using the **fewest arrows possible**.

Think about the balloon that **ends earliest** (the leftmost right edge). You *must* shoot an arrow at or before that balloon's right edge—otherwise, it will never get popped. And if you wait until the very last possible moment—shooting directly at `first.end`—you still pop that first balloon while giving your arrow the maximum possible chance to pierce other balloons that started before `first.end`.

### Clarifying Questions & Bounds
1. **Touching Edges:** If one balloon is `[1, 6]` and another is `[6, 10]`, does an arrow at `x = 6` burst both? (Yes! In LeetCode 452, an arrow at `x` bursts any balloon where `x_start <= x <= x_end`.)
2. **Extreme Coordinates:** Can coordinates reach `-2^31` and `2^31 - 1` (`INT_MIN` and `INT_MAX`)? (Yes—this is a classic LeetCode 452 trap that breaks naive subtraction comparators.)
3. **Empty Input:** What if `points` is empty? (Return `0`.)

### Naive Baseline -> Bottleneck -> Pattern Pivot
- **Naive Baseline (`O(2^N)` or `O(N^2)`):** Trying all subsets of arrow positions or greedily picking the point with the most overlapping balloons and removing them repeatedly takes `O(N^2)` time.
- **The Bottleneck:** Searching for the "densest" coordinate repeatedly ignores the fact that the leftmost ending balloon imposes a hard deadline you cannot postpone.
- **The Pattern Pivot (`O(N log N)`):** **Sort by end time (`x_end`), not start time.** Why is sorting by start time broken here? Suppose a huge balloon `[1, 100]` starts first and a tiny balloon `[2, 3]` is nested inside it. If you sorted by start time and shot at `100`, you would completely miss `[2, 3]`. Sorting by **end time** puts `[2, 3]` first, forcing you to shoot at `3`—which pops *both* `[2, 3]` and `[1, 100]` with a single arrow. After shooting at `last_arrow = first.end`, you skip every subsequent balloon whose `start <= last_arrow` and only fire a new arrow when `start > last_arrow`.

### What to Say Out Loud (Interview Talk-Track)
> "This is a greedy interval-piercing problem. If we sort the balloons by their end coordinate `x_end`, the first balloon forces us to fire an arrow no later than `points[0][1]`. Firing right at `points[0][1]` is always optimal because it pops the first balloon while maximizing overlap with any balloons that started earlier or at that point. Then we scan forward, skipping every balloon with `start <= lastArrow`, and firing a new arrow at `end` whenever `start > lastArrow`. We'll also use `CompareTo` instead of subtraction when sorting so `INT_MIN`/`INT_MAX` coordinates don't overflow."

### Visual State Transitions

Intervals: `[[10,16], [2,8], [1,6], [7,12]]`
Sorted by END: `[[1,6], [2,8], [7,12], [10,16]]`

| `curr` Interval | `last_arrow` | Condition: `start > last_arrow` | Action | `arrows` Count |
| :--- | :--- | :--- | :--- | :--- |
| `[1,6]` | Initial | First balloon | Shoot at `6`, `last_arrow = 6` | 1 |
| `[2,8]` | `6` | No (`2 <= 6`) | Skip (already popped) | 1 |
| `[7,12]` | `6` | Yes (`7 > 6`) | Shoot at `12`, `last_arrow = 12` | 2 |
| `[10,16]` | `12` | No (`10 <= 12`) | Skip (already popped) | 2 |

### Complexity Deconstruction
- **Time Complexity:** `O(N log N)` for sorting by end coordinate, plus `O(N)` for the single greedy pass.
- **Auxiliary Space:** `O(log N)` to `O(N)` for the language's sorting stack/buffer, plus `O(1)` for `arrows` and `last_arrow`.
- **Output Space:** `O(1)` (returns a single integer).

### Code Snippets

```python
# Problem: Find the minimum number of arrows required to burst all balloons, where an arrow shot at x bursts all balloons that span across x.
def findMinArrowShots(points: list[list[int]]) -> int:
    if not points:
        return 0

    # 1. Sort strictly by end coordinate so the earliest deadline comes first
    points.sort(key=lambda x: x[1])

    # 2. Fire the first arrow at the earliest end coordinate
    arrows = 1
    last_arrow = points[0][1]

    # 3. Scan remaining balloons
    for start, end in points[1:]:
        # 4. Touching boundaries (start == last_arrow) are already popped;
        # only a strictly greater start requires a new arrow
        if start > last_arrow:
            arrows += 1
            last_arrow = end

    return arrows
```

```csharp
// Problem: Find the minimum number of arrows required to burst all balloons, where an arrow shot at x bursts all balloons that span across x.
public int FindMinArrowShots(int[][] points) {
    if (points == null || points.Length == 0) {
        return 0;
    }

    // 1. Sort strictly by end coordinate using CompareTo to prevent INT_MIN/INT_MAX overflow
    Array.Sort(points, (a, b) => a[1].CompareTo(b[1]));

    // 2. Fire the first arrow at the earliest end coordinate
    int arrows = 1;
    int lastArrow = points[0][1];

    // 3. Scan remaining balloons
    for (int i = 1; i < points.Length; i++) {
        // 4. Only a strictly greater start requires a new arrow; touching edges share the arrow
        if (points[i][0] > lastArrow) {
            arrows++;
            lastArrow = points[i][1];
        }
    }

    return arrows;
}
```

### Edge-Case Dry Run
1. **Empty Array (`[]`):** Returns `0` immediately.
2. **Single Balloon (`[[1, 5]]`):** Initializes `arrows = 1, last_arrow = 5`, loop skips, returns `1`.
3. **Touching Boundaries (`[[1, 2], [2, 3], [3, 4]]`):** First arrow at `2` pops `[1, 2]` and `[2, 3]` (`2 <= 2`). For `[3, 4]`, `3 > 2` is true, so a second arrow is fired at `4`. Returns `2`.
4. **Fully Nested (`[[1, 10], [2, 3]]`):** Sorted by end time, `[2, 3]` comes first. Arrow at `3` pops `[2, 3]` and also pops `[1, 10]` (`1 <= 3`). Returns `1`.
5. **Extreme Bounds (`[[-2147483646, -2147483645], [2147483646, 2147483647]]`):** `CompareTo` sorts without integer overflow; `2147483646 > -2147483645` triggers a second arrow, returning `2`.

### Gotchas & Pitfalls
- **Sorting by Start Time Instead of End Time:** Sorting by start time fails on nested balloons like `[[1, 10], [2, 3]]` because shooting at `10` misses `[2, 3]` unless you track and shrink the intersection—sorting by end time makes the greedy choice automatic.
- **Integer Overflow in Comparators:** LeetCode 452 includes test cases with `-2147483646` and `2147483646`. Subtracting `a[1] - b[1]` in C# or Java overflows and corrupts the sort order; always use `a[1].CompareTo(b[1])`.
- **Using `>=` Instead of `>`:** Balloons touching at `last_arrow` (e.g., `[1, 2]` and `[2, 3]` with an arrow at `2`) are both burst by the same arrow, so only fire a new arrow when `start > last_arrow`.

### Drill Problems
- `[LeetCode 452: Minimum Number of Arrows to Burst Balloons] (Medium)`
