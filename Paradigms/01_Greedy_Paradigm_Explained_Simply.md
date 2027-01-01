# ⚡ The Greedy Paradigm: Explained Simply

> *"Grab the biggest slice of pizza right now, and never think twice."*

---

## 💥 The War Story: The Black Friday Cloud Disaster

It was 11:58 PM on Thanksgiving night. The e-commerce platform of a retail giant was bracing for 500,000 concurrent shoppers hitting the Black Friday flash sales. 

A newly hired backend engineer had been tasked with building the **Cloud Auto-Scaler** that provisions computing servers across multiple cloud zones to handle traffic spikes within a strict \$100,000 infrastructure budget.

The engineer wrote a simple algorithm:
> *"Whenever we need capacity, greedily pick the cloud zone that offers the largest single server size for the lowest upfront hourly price."*

At 12:02 AM, traffic exploded. The auto-scaler kicked in. Following its greedy rule, it instantly bought up massive 128-core monster servers in the US-East region. 

Then disaster struck:
1. The 128-core servers were huge, but the payment service was single-threaded and memory-bound. Over 80% of those expensive CPU cores sat completely idle (0% CPU utilization).
2. The budget ran dry in 14 minutes.
3. When the database needed 5 small, memory-optimized worker instances to process payment transactions, the auto-scaler crashed with: `Error: BudgetExceededException`.
4. The checkout pipeline backed up. Transactions timed out. Shoppers saw "504 Gateway Timeout", and the company lost \$1.8 million in uncompleted orders in under 30 minutes.

### The Post-Mortem Lesson:
The engineer assumed that **grabbing the biggest apparent local bargain** would yield the overall cheapest system. But because the workloads had diverse memory, CPU, and network requirements, early greedy purchases stranded critical resources and starved downstream services.

**The Golden Takeaway:** Greedy algorithms are blindingly fast, but they are unforgiving. If you use greedy where choices have cascading dependencies, your system will fail. But when a problem satisfies the **"No Regrets"** property, Greedy is the fastest, cleanest algorithm on earth.

---

## 🍪 1. The Everyday Hook: What is "Greedy"?

Imagine you're at a birthday party, and a tray of fresh cookies comes out. You are told:
*"You can take 3 cookies, one at a time."*

A **greedy** person doesn't pull out a calculator or plan 10 steps ahead. They simply look at the tray and grab the biggest cookie available right now. Then they repeat for the second and third cookies.

In computer science, a **Greedy Algorithm** builds a solution piece by piece by always choosing the option that offers the **most obvious, immediate benefit at that exact moment**. It never reconsiders its past choices, and it never backtracks.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    S1["🍪 Pick Best Local Option"] --> S2["🔒 Commit Without Backtracking"]
    S2 --> D{"🤔 No Regrets Check:<br/>Can a swapped choice<br/>beat this later?"}
    D -->|"No (Safe)"| S3["✅ Optimal Global Solution"]
    D -->|"Yes (Trap)"| S4["⚠️ Fails! Use DP or Search"]

    style S1 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style S2 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style D fill:#fff8e1,stroke:#f57f17,color:#e65100
    style S3 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style S4 fill:#ffebee,stroke:#c62828,color:#b71c1c
```

### The "No Regrets" Sanity Check
In textbooks and academic lectures, you might hear this rule dressed up with fancy terms like **Matroid Theory** or the **Exchange Argument**. Don't let those names intimidate you—in plain English, **Matroid Theory** is just the formal math framework that tells you when picking the best available option one step at a time is guaranteed to build the best overall answer without ever needing to backtrack.

In real interviews, proving a greedy strategy works boils down to a simple **swap test** (what textbooks call an *exchange argument*). Ask yourself one plain-English question:

> *"If I make this greedy choice right now, could trading it for any other choice open up a better future for me?"*
>
> If swapping your greedy choice with any alternative either keeps the final result the same or makes it worse, you have **zero regret**. That means committing to the greedy pick is completely safe!

---

## 🎯 2. The 5 Essential Interview Variations of Greedy

In FAANG interviews, Greedy problems almost always fall into one of these **5 primary variations**:

| Variation | Core Pattern | Classic Interview Problems |
| :--- | :--- | :--- |
| **1. Intervals & Scheduling** | Sort by earliest end time or sweep chronological start/end events | Activity Selection, Meeting Rooms II, Merge Intervals |
| **2. Farthest Reach** | Track the maximum reachable boundary within a sliding window | Jump Game I & II, Video Stitching |
| **3. Running Balance & Reset** | Track cumulative surplus; reset candidate start when balance drops below zero | Gas Station (Circular), Partition Labels |
| **4. Frequency & Weights** | Prioritize highest-frequency or highest-ratio items first | Task Scheduler, Huffman Coding, Fractional Knapsack |
| **5. Graph Shortest Path / MST** | Expand the cheapest known frontier edge or vertex next | Dijkstra's Algorithm, Kruskal's & Prim's MST |

Let's master every single one of these variations with visual traces and production-grade code.

---

## 📅 Variation 1: Interval Scheduling (Activity Selection)

### The FAANG Problem
Given a collection of meetings with `[start, end]` times, find the **maximum number of meetings** a single conference room can hold without any overlap.

### Clarifying Bounds & Contracts
- **Input Size:** Typically `0 <= N <= 10^5` intervals.
- **Coordinate Ranges:** `start` and `end` fit in 32-bit signed integers (`0 <= start < end <= 10^9`), so `end` comparisons will not overflow.
- **Boundary Rule:** Touching intervals like `[1, 2]` and `[2, 3]` are **non-overlapping** (`next.Start >= prev.End` is valid).
- **Edge Cases:** `null` or empty array returns `0`; a single interval returns `1`.

### From Naive Baseline to Greedy Pivot
- **Naive Baseline:** Enumerate every subset of meetings (`O(2^N)`) and keep the largest subset with no overlaps, or sort by start time and run Longest Increasing Subsequence-style Dynamic Programming (`O(N^2)` time, `O(N)` space).
- **The Bottleneck:** Both approaches repeatedly re-evaluate overlapping combinations and branch on choices that are strictly worse than finishing earlier.
- **The Pattern Pivot (Greedy):** Instead of testing all subsets, sort once by **earliest finish time** (`O(N log N)`) and scan linearly (`O(N)`).

### The Intuitive Hook: Why "Earliest Finish Time"?
- Sort by start time? ❌ A meeting starting at 8:00 AM might last until 11:00 PM, blocking the whole day!
- Sort by shortest duration? ❌ A short meeting from `[12:00, 1:00]` could clash with `[11:30, 12:30]` and `[12:30, 1:30]`, giving 1 meeting instead of 2.
- **Sort by Earliest Finish Time?** ✅ **YES!** Freeing up the room as early as humanly possible leaves the maximum possible open time for future meetings. You can never regret freeing up the room early!

> **What to Say Out Loud:** *"A brute-force subset check takes `O(2^N)` and DP takes `O(N^2)` because we branch on which meeting to pick next. If we sort by end time first, picking the meeting that finishes earliest is always safe because it leaves the most remaining timeline for future meetings, dropping our complexity to `O(N log N)` time and `O(1)` auxiliary space."*

### Visual Napkin Trace (Happy Path)
Sorted by end time ascending:

| Meeting | Window | Room Free At | Decision |
| :--- | :--- | :--- | :--- |
| **A** | `[1, 4]` | `0` | ✅ **Pick!** Room is now free at `4`. (`count = 1`) |
| **B** | `[3, 5]` | `4` | ❌ **Skip.** Starts at `3 < 4` (overlaps with A). |
| **C** | `[0, 6]` | `4` | ❌ **Skip.** Starts at `0 < 4` (overlaps with A). |
| **D** | `[5, 7]` | `4` | ✅ **Pick!** Starts at `5 >= 4`. Room free at `7`. (`count = 2`) |
| **E** | `[3, 9]` | `7` | ❌ **Skip.** Starts at `3 < 7` (overlaps with D). |
| **F** | `[8, 11]` | `7` | ✅ **Pick!** Starts at `8 >= 7`. Room free at `11`. (`count = 3`) |

**Result:** `3` meetings picked (`[1, 4]`, `[5, 7]`, `[8, 11]`).

### Edge-Case Dry Runs
- **Empty / Null Input (`[]`):** Guard clause returns `0` immediately without sorting.
- **All-Overlapping Intervals (`[[1, 10], [2, 9], [3, 8]]`):** Sorted by end time -> `[3, 8]`, `[2, 9]`, `[1, 10]`. Pick `[3, 8]` (`lastEnd = 8`). Both `2 < 8` and `1 < 8` fail the check, so we return `1`.
- **Touching Boundaries (`[[1, 2], [2, 3]]`):** Pick `[1, 2]` (`lastEnd = 2`). Next starts at `2 >= 2`, so we pick `[2, 3]` and return `2`.

### C# (.NET 8/9) Code
```csharp
namespace Paradigms.Greedy;

public static class IntervalScheduler
{
    public readonly record struct Interval(int Start, int End);

    public static int MaxNonOverlapping(Interval[] intervals)
    {
        // Guard against null or empty input before indexing intervals[0]
        if (intervals is null || intervals.Length == 0) return 0;

        // Sort by end time ascending so the earliest-finishing meeting comes first,
        // maximizing the remaining timeline for all subsequent meetings
        Array.Sort(intervals, static (a, b) => a.End.CompareTo(b.End));

        // Always pick the first meeting because it finishes earliest
        int count = 1;
        int lastEnd = intervals[0].End;

        for (int i = 1; i < intervals.Length; i++)
        {
            // Touching boundaries (Start == lastEnd) are non-overlapping
            if (intervals[i].Start >= lastEnd)
            {
                count++;
                // Advance the room-free boundary to the newly selected meeting's end
                lastEnd = intervals[i].End;
            }
        }

        return count;
    }
}
```

### Python (3.11+) Code
```python
from typing import List, Tuple

def max_non_overlapping(intervals: List[Tuple[int, int]]) -> int:
    # Guard against empty or None input before accessing index 0
    if not intervals:
        return 0

    # Sort by end time ascending: freeing the room earliest maximizes future capacity
    sorted_intervals = sorted(intervals, key=lambda x: x[1])

    # Greedily commit to the earliest-finishing meeting
    count = 1
    last_end = sorted_intervals[0][1]

    for start, end in sorted_intervals[1:]:
        # Non-overlapping if this meeting starts at or after the previous one ends
        if start >= last_end:
            count += 1
            # Update the earliest time the room becomes available again
            last_end = end

    return count
```

- **Interview Curveball (Weighted Intervals):** If each meeting now carries a profit/weight (like Weighted Job Scheduling, LeetCode 1235), greedy earliest-finish breaks because one long, high-value meeting can outearn two short ones. To extend cleanly, keep the end-time sort and pivot from greedy scanning to Dynamic Programming paired with binary search (`O(N log N)`) to find the latest compatible prior meeting.

---

## 🏢 Variation 2: Meeting Rooms II (Chronological Resource Timeline)

### The FAANG Problem
Given an array of meeting time intervals, find the **minimum number of conference rooms** required to host all meetings.

### Clarifying Bounds & Contracts
- **Input Size:** Typically `0 <= N <= 10^4` meetings.
- **Coordinate Ranges:** `0 <= start < end <= 10^6` (fits comfortably in 32-bit `int`).
- **Boundary Rule:** If one meeting ends at `t` and another starts at `t`, they can share the same room (`starts[i] >= ends[j]` reuses a room).
- **Edge Cases:** `null` or empty array returns `0`; single meeting returns `1`.

### From Naive Baseline to Greedy Pivot
- **Naive Baseline:** For every meeting, compare it against every other meeting (`O(N^2)`) to count how many intervals overlap at its start time, or maintain a list of room end-times and scan linearly for a free room (`O(N^2)`).
- **The Bottleneck:** Re-scanning all active rooms or all other intervals for each new meeting wastes `O(N)` work per meeting.
- **The Pattern Pivot (Greedy Sweep):** Separate start and end timestamps into two sorted arrays (`O(N log N)`), then use two pointers (`O(N)`) to track the earliest finishing room without scanning every room.

### The Intuitive Hook: The Hotel Reception Counter
Think of people checking into and checking out of hotel rooms:
- When someone starts a meeting, we need **+1 room**.
- When someone finishes a meeting, a room becomes **free (-1 room)**.
- If we look at starts and finishes as separate events in chronological order, the **peak number of active meetings at any one time** is the exact number of rooms we need!

> **What to Say Out Loud:** *"A brute-force overlap check or linear room scan takes `O(N^2)`. Notice we don't care which specific meeting occupies which room—only whether any room has finished before the next meeting starts. By sorting start and end times separately and walking them with two pointers, we find the peak overlap in `O(N log N)` time and `O(N)` auxiliary space."*

### Visual Napkin Trace (Happy Path)
Meetings: `[0, 30]`, `[5, 10]`, `[15, 20]`
- **Sorted Start Times:** `[0, 5, 15]`
- **Sorted End Times:** `[10, 20, 30]`

| Time | Event | Change | Rooms in Use | Peak |
| :--- | :--- | :--- | :--- | :--- |
| `0` | Meeting starts | `+1` | `1` | `1` |
| `5` | Meeting starts | `+1` | `2` | `2` |
| `10` | Meeting ends | `-1` | `1` | `2` |
| `15` | Meeting starts | `+1` | `2` | `2` |
| `20` | Meeting ends | `-1` | `1` | `2` |
| `30` | Meeting ends | `-1` | `0` | `2` |

**Max Rooms Needed:** `2`.

### Edge-Case Dry Runs
- **Empty / Null Input (`[]`):** Guard returns `0` immediately.
- **All-Overlapping Meetings (`[[1, 10], [2, 8], [3, 6]]`):** `starts = [1, 2, 3]`, `ends = [6, 8, 10]`. Every start (`1, 2, 3`) is `< 6` (`ends[0]`), so `endPtr` never advances and `roomsNeeded` increments to `3`.
- **Back-to-Back Non-Overlapping (`[[1, 5], [5, 10]]`):** `starts = [1, 5]`, `ends = [5, 10]`. At `start = 1`, `1 < 5` -> `roomsNeeded = 1`. At `start = 5`, `5 >= 5` -> reuse room (`endPtr` advances to `1`), returning `1`.

### C# (.NET 8/9) Code
```csharp
namespace Paradigms.Greedy;

public static class MeetingRoomsSolver
{
    public static int MinMeetingRooms(int[][] intervals)
    {
        // Guard against null or empty input
        if (intervals is null || intervals.Length == 0) return 0;

        int n = intervals.Length;
        int[] starts = new int[n];
        int[] ends = new int[n];

        // Decouple start and end events because we only care about peak concurrency,
        // not which specific room a meeting is assigned to
        for (int i = 0; i < n; i++)
        {
            starts[i] = intervals[i][0];
            ends[i] = intervals[i][1];
        }

        // Sort both timelines chronologically
        Array.Sort(starts);
        Array.Sort(ends);

        int roomsNeeded = 0;
        int endPtr = 0;

        for (int startPtr = 0; startPtr < n; startPtr++)
        {
            // If the earliest finishing meeting ended at or before this one starts,
            // we reuse that freed room instead of allocating a new one
            if (starts[startPtr] >= ends[endPtr])
            {
                endPtr++;
            }
            else
            {
                // All currently occupied rooms are still busy; allocate a new room
                roomsNeeded++;
            }
        }

        return roomsNeeded;
    }
}
```

### Python (3.11+) Code
```python
from typing import List

def min_meeting_rooms(intervals: List[List[int]]) -> int:
    # Guard against empty or None input
    if not intervals:
        return 0

    # Separate and sort start/end events to process the timeline chronologically
    starts = sorted(interval[0] for interval in intervals)
    ends = sorted(interval[1] for interval in intervals)

    rooms_needed = 0
    end_ptr = 0

    for start in starts:
        # Reuse a room if the earliest-ending meeting has already finished
        if start >= ends[end_ptr]:
            end_ptr += 1
        else:
            # No room is free yet, so peak concurrent demand increases by 1
            rooms_needed += 1

    return rooms_needed
```

- **Interview Curveball (Actual Room Assignments & Capacity Tiers):** If the interviewer asks *which* room each meeting gets—or adds room capacities/maintenance windows—decoupling `starts` and `ends` drops the meeting-to-room identity. Swap the two-pointer counter for a Min-Heap keyed by `(endTime, roomId)` (or a Strategy-based room allocator) so you can return concrete assignments in `O(N log N)` time.

---

## 🦘 Variation 3: Jump Game (Farthest Reach Boundary)

### The FAANG Problem
Given an integer array `nums` where `nums[i]` is your maximum jump length from position `i`, determine if you can reach the last index (`Jump Game I`), and find the minimum jumps needed (`Jump Game II`).

### Clarifying Bounds & Contracts
- **Input Size:** `1 <= N <= 10^4` elements.
- **Value Ranges:** `0 <= nums[i] <= 1000` (non-negative jump lengths).
- **Reachability Assumption:** Jump Game II guarantees the last index is reachable; Jump Game I checks reachability (where a `0` can trap you).
- **Edge Cases:** `null` or `Length <= 1` requires `0` jumps (you are already at the last index).

### From Naive Baseline to Greedy Pivot
- **Naive Baseline:** Use Dynamic Programming (`dp[i] = min(dp[j] + 1)` for all `j` that can reach `i`) or BFS exploring every reachable index from `i`, which takes `O(N^2)` time and `O(N)` space.
- **The Bottleneck:** Both DP and BFS repeatedly scan overlapping ranges of indices (`[i + 1 ... i + nums[i]]`) that were already discovered by earlier jumps.
- **The Pattern Pivot (Greedy):** Treat each jump as a BFS level represented by a single boundary (`currentWindowEnd`). Track `farthestReach` across the current window in one linear pass (`O(N)` time, `O(1)` space).

### The Intuitive Hook: The Flashlight Beam
Imagine walking down a dark road with stepping stones:
- At each stone `i`, you shine a flashlight forward as far as `i + nums[i]`.
- You record the **farthest stone your light can reach**.
- As you take steps, you only need to jump when you reach the boundary of your current flashlight beam!

> **What to Say Out Loud:** *"An `O(N^2)` DP or BFS solution checks every reachable index from each stone, re-scanning the same intervals. Instead, we can think of each jump as expanding a BFS frontier window `[0 ... currentWindowEnd]`. While walking through the current window, we track `farthestReach`; only when `i == currentWindowEnd` do we commit to the next jump in `O(N)` time and `O(1)` space."*

### Visual Napkin Trace (Happy Path)
Input: `nums = [2, 3, 1, 1, 4]` (target index is `4`).

| Index `i` | `nums[i]` | Reach (`i + nums[i]`) | Farthest Reach | Current Window End | Jumps | Action |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `0` | `2` | `2` | `2` | `0` -> `2` | `1` | Hit window end `0`; jump to `2`. |
| `1` | `3` | `4` | `4` | `2` | `1` | Update `farthestReach = 4`. |
| `2` | `1` | `3` | `4` | `2` -> `4` | `2` | Hit window end `2`; jump to `4` (>= target, break!). |

**Result:** `2` jumps (`0 -> 1 -> 4`).

### Edge-Case Dry Runs
- **Single Element (`nums = [0]`):** Guard `Length <= 1` returns `0` immediately because you start at the destination.
- **One Giant Jump (`nums = [5, 1, 1, 1]`):** At `i = 0`, `farthestReach = 5`, `i == currentWindowEnd (0)` triggers `jumps = 1`, `currentWindowEnd = 5 >= 3`, and breaks immediately, returning `1`.
- **Zero-Value Stone (`nums = [2, 0, 1, 1]`):** At `i = 0`, `currentWindowEnd = 2`, `jumps = 1`. At `i = 1`, `nums[1] = 0` does not hurt because `farthestReach` stays `2`. At `i = 2`, `farthestReach = 3`, `i == 2` triggers `jumps = 2` and reaches target `3`. (In Jump Game I, if `i > farthestReach` ever occurs, such as `[3, 2, 1, 0, 4]` at `i = 4`, return `false`.)

### C# (.NET 8/9) Code (Jump Game II - Minimum Jumps)
```csharp
namespace Paradigms.Greedy;

public static class JumpGameSolver
{
    public static int MinJumps(int[] nums)
    {
        // Guard: 0 or 1 elements means we are already at the last index (0 jumps needed)
        if (nums is null || nums.Length <= 1) return 0;

        int jumps = 0;
        int currentWindowEnd = 0;
        int farthestReach = 0;

        // Stop at Length - 2 because once we reach or pass Length - 1, no further jump is needed
        for (int i = 0; i < nums.Length - 1; i++)
        {
            // Expand the best possible next-jump boundary from anywhere in the current window
            farthestReach = Math.Max(farthestReach, i + nums[i]);

            // Only commit to a jump when we exhaust the current reachable window;
            // this guarantees the fewest jumps by maximizing each window's span
            if (i == currentWindowEnd)
            {
                jumps++;
                currentWindowEnd = farthestReach;

                // Early exit as soon as the new window covers the final index
                if (currentWindowEnd >= nums.Length - 1)
                {
                    break;
                }
            }
        }

        return jumps;
    }
}
```

### Python (3.11+) Code
```python
from typing import List

def min_jumps(nums: List[int]) -> int:
    # Guard: already at the last index when length is 0 or 1
    if not nums or len(nums) <= 1:
        return 0

    jumps = 0
    current_window_end = 0
    farthest_reach = 0

    # Iterate up to the second-to-last index; reaching the last index needs no extra jump
    for i in range(len(nums) - 1):
        # Track the farthest index reachable from any stone inside the current jump window
        farthest_reach = max(farthest_reach, i + nums[i])

        # Reaching current_window_end forces us to take the next jump to the farthest reach found
        if i == current_window_end:
            jumps += 1
            current_window_end = farthest_reach

            # Stop early once our jump window covers the target index
            if current_window_end >= len(nums) - 1:
                break

    return jumps
```

- **Interview Curveball (Backward Jumps or Jump Costs):** If each stone has a variable cost or allows jumping backward as well as forward, the greedy "farthest reach" window breaks because hitting the farthest index no longer guarantees the cheapest or shortest path. Pivot to 0/1 BFS (for unit-cost graphs with backward edges) or Dijkstra's algorithm / DP (for weighted jump costs).

---

## ⛽ Variation 4: Gas Station (Running Balance & Reset)

### The FAANG Problem
There are `n` gas stations along a circular route. You are given `gas[i]` (gas available) and `cost[i]` (gas required to travel to station `i + 1`). Return the starting station index from which you can travel around the circuit once, or `-1` if impossible.

### Clarifying Bounds & Contracts
- **Input Size:** `1 <= N <= 10^5` stations; `gas.Length == cost.Length`.
- **Value Ranges:** `0 <= gas[i], cost[i] <= 10^4` (non-negative integers; sum fits in 32-bit `int` for `N <= 10^5`, or use `long` if values can reach `10^9`).
- **Uniqueness:** If a valid starting station exists, it is guaranteed to be unique.
- **Edge Cases:** `null`, empty, or mismatched-length arrays return `-1`.

### From Naive Baseline to Greedy Pivot
- **Naive Baseline:** Try starting at every station `i` from `0` to `N - 1` and simulate driving around the entire circle (`O(N^2)` time, `O(1)` space).
- **The Bottleneck:** When starting at station `A` fails at station `B`, the brute-force loop restarts from `A + 1`, re-simulating the exact same failed prefix `[A + 1 ... B]`.
- **The Pattern Pivot (Greedy Reset):** Because every station between `A` and `B` was entered with a non-negative tank, starting at any of them with `0` gas would fail even sooner at or before `B`. Thus we skip straight to `B + 1` in a single `O(N)` pass.

### The Intuitive Hook: The Running Deficit
1. If the total gas across all stations is less than the total cost to drive around the ring, it is **physically impossible** (`TotalGas < TotalCost`).
2. If total gas >= total cost, a solution is **guaranteed to exist**!
3. If you start at station `A` and run out of gas at station `B`, then **no station between A and B could possibly be the valid start either** (because you arrived at each intermediate station with positive or zero surplus).
4. Therefore, greedily reset your candidate start to `B + 1`!

> **What to Say Out Loud:** *"Simulating a full circuit from each of the `N` stations takes `O(N^2)`. However, if starting at `A` runs out of gas at `B`, we can prove no station between `A` and `B` can reach `B + 1` either—since we arrived at them with `>= 0` gas. That lets us reset the candidate start directly to `B + 1` and solve it in one `O(N)` pass with `O(1)` space."*

### Visual Napkin Trace (Happy Path)
Input: `gas = [1, 2, 3, 4, 5]`, `cost = [3, 4, 5, 1, 2]`

| Station `i` | `gas[i]` | `cost[i]` | Net (`gas - cost`) | Current Tank | Total Surplus | Action |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `0` | `1` | `3` | `-2` | `-2` -> `0` | `-2` | Tank < 0: reset `startStation = 1`. |
| `1` | `2` | `4` | `-2` | `-2` -> `0` | `-4` | Tank < 0: reset `startStation = 2`. |
| `2` | `3` | `5` | `-2` | `-2` -> `0` | `-6` | Tank < 0: reset `startStation = 3`. |
| `3` | `4` | `1` | `+3` | `3` | `-3` | Positive tank; keep `startStation = 3`. |
| `4` | `5` | `2` | `+3` | `6` | `0` | `totalSurplus >= 0` -> **Return `3`!** |

### Edge-Case Dry Runs
- **Impossible Circuit (`gas = [2, 3, 4], cost = [3, 4, 3]`):** Net values are `[-1, -1, +1]`. `totalSurplus` ends at `-1 < 0`, so we return `-1`.
- **Empty / Null / Mismatched Input (`gas = []`, `cost = []`):** Guard returns `-1` immediately.
- **Single Station (`gas = [5], cost = [4]` vs `gas = [2], cost = [4]`):** `[5], [4]` has `net = +1`, `totalSurplus = 1 >= 0`, returning `0`. `[2], [4]` has `totalSurplus = -2 < 0`, returning `-1`.

### C# (.NET 8/9) Code
```csharp
namespace Paradigms.Greedy;

public static class GasStationSolver
{
    public static int CanCompleteCircuit(int[] gas, int[] cost)
    {
        // Guard against null, empty, or mismatched arrays
        if (gas is null || cost is null || gas.Length == 0 || gas.Length != cost.Length)
        {
            return -1;
        }

        int totalSurplus = 0;
        int currentTank = 0;
        int startStation = 0;

        for (int i = 0; i < gas.Length; i++)
        {
            int net = gas[i] - cost[i];
            totalSurplus += net;
            currentTank += net;

            // Invariant: if tank drops below 0 at i, no station in [startStation ... i]
            // can reach i + 1 (we entered each with >= 0 gas), so resetting to i + 1 is safe
            if (currentTank < 0)
            {
                startStation = i + 1;
                currentTank = 0;
            }
        }

        // If total gas >= total cost, the surviving candidate startStation is guaranteed valid
        return totalSurplus >= 0 ? startStation : -1;
    }
}
```

### Python (3.11+) Code
```python
from typing import List

def can_complete_circuit(gas: List[int], cost: List[int]) -> int:
    # Guard against empty, None, or mismatched-length inputs
    if not gas or not cost or len(gas) != len(cost):
        return -1

    total_surplus = 0
    current_tank = 0
    start_station = 0

    for i in range(len(gas)):
        net = gas[i] - cost[i]
        total_surplus += net
        current_tank += net

        # If current_tank < 0, every station from start_station through i fails to pass i,
        # so the next viable candidate must start at i + 1 with an empty tank
        if current_tank < 0:
            start_station = i + 1
            current_tank = 0

    # A full circuit is possible if and only if total gas >= total cost
    return start_station if total_surplus >= 0 else -1
```

- **Interview Curveball (Bounded Tank Capacity or Non-Unique Starts):** If the car has a fixed maximum tank size (`maxTank`), arriving at an intermediate station no longer preserves unlimited surplus, so resetting straight to `i + 1` needs careful capping (`currentTank = min(maxTank, currentTank + gas[i])`) and a full-circle verification pass. Similarly, if multiple valid starts exist and the interviewer asks for *all* of them, locate the minimum prefix-sum index rather than stopping at the first surviving candidate.

---

## 🗜️ Variation 5: Frequency Merging — Task Scheduler (LeetCode 621)

### The FAANG Problem
Given a list of CPU tasks and a cooldown period `n`, find the **minimum number of CPU intervals** required to finish all tasks (**Task Scheduler, LeetCode 621**). For the companion frequency-merging pattern that builds optimal prefix-free binary trees, see [`Week_12_Day_03_Huffman_Coding_And_Optimal_Trees_Instructional.md`](../week_12_greedy_and_paradigms/Week_12_Day_03_Huffman_Coding_And_Optimal_Trees_Instructional.md).

### Clarifying Bounds & Contracts
- **Input Size:** `1 <= tasks.Length <= 10^4`; tasks are uppercase English letters `'A'`–`'Z'` (`K <= 26` distinct types).
- **Cooldown Range:** `0 <= n <= 100`.
- **Edge Cases:** `null` or empty `tasks` returns `0`; `n = 0` means zero cooldown, so the answer is always `tasks.Length`.

### From Naive Baseline to Greedy Pivot
- **Naive Baseline:** Simulate CPU execution slot-by-slot using a Max-Heap + cooldown queue (`O(N log K)` where `K = 26` distinct tasks) or brute-force task permutations.
- **The Bottleneck:** When you only need the **minimum total time** (not the actual schedule string), simulating every individual idle and active tick does redundant heap pushes/pops.
- **The Pattern Pivot (Greedy Math):** The most frequent task(s) lock in the minimum frame length `(maxFreq - 1) * (n + 1) + maxCount`. Every other task fills idle slots, or if tasks overflow the idle slots, no idle time is needed (`tasks.Length`).

### The Intuitive Hook: The Heavy Rock First
In scheduling tasks with cooldowns:
- The task with the **highest frequency** dictates the total time. It creates the skeleton of the schedule.
- All smaller tasks simply fill the idle gaps between the most frequent tasks.

> **What to Say Out Loud:** *"We could simulate every CPU cycle with a Max-Heap and cooldown queue in `O(N log K)` time, which is great if we need the exact schedule. Since we only need the minimum interval count, the highest-frequency tasks determine the frame size `(maxFreq - 1) * (n + 1) + maxCount`, and taking `max(tasks.Length, frameSize)` handles the no-idle overflow case in `O(N)` time and `O(1)` space."*

### Visual Napkin Trace (Happy Path)
Input: `tasks = ['A', 'A', 'A', 'B', 'B', 'B']`, cooldown `n = 2`

1. **Step 1 (Build Skeleton):** The highest frequency is `3` (for both `A` and `B`). Place the most frequent task `A` with `n = 2` cooldown slots between occurrences:
   `[A, _, _, A, _, _, A]`
2. **Step 2 (Fill Gaps):** There are `2` full chunks of size `n + 1 = 3` (`[A, _, _]`), plus `2` tasks (`A` and `B`) that tie for the maximum frequency at the very end:
   `[A, B, _, A, B, _, A, B]`
3. **Step 3 (Calculate Total):** `(maxFreq - 1) * (n + 1) + countOfMaxFreqTasks = (3 - 1) * (2 + 1) + 2 = 8`. Because `8 >= tasks.Length (6)`, the answer is `8` total intervals.

### Edge-Case Dry Runs
- **Zero Cooldown (`tasks = ['A', 'A', 'B'], n = 0`):** `maxFreq = 2`, `maxCount = 1`, `scheduledSlots = (2 - 1) * (0 + 1) + 1 = 2`. `Math.Max(3, 2)` returns `3` (zero idle slots).
- **Tasks Overflow All Idle Slots (`tasks = ['A', 'A', 'A', 'B', 'B', 'B', 'C', 'D', 'E'], n = 2`):** `scheduledSlots = 8`, but `tasks.Length = 9`. `Math.Max(9, 8)` returns `9` because extra tasks widen the frames with zero idle time.
- **Empty / Null Input (`[]`):** Guard returns `0` immediately.

### C# (.NET 8/9) Code (Task Scheduler)
```csharp
namespace Paradigms.Greedy;

public static class TaskSchedulerSolver
{
    public static int LeastInterval(char[] tasks, int n)
    {
        // Guard against null or empty task list
        if (tasks is null || tasks.Length == 0) return 0;

        // Fixed 26-bucket frequency table for 'A'..'Z' keeps auxiliary space O(1)
        int[] freq = new int[26];
        int maxFreq = 0;

        foreach (char task in tasks)
        {
            int idx = task - 'A';
            freq[idx]++;
            if (freq[idx] > maxFreq)
            {
                maxFreq = freq[idx];
            }
        }

        // Count how many distinct tasks share the maximum frequency;
        // they all appear in the final tail group after the (maxFreq - 1) full frames
        int maxCount = 0;
        foreach (int count in freq)
        {
            if (count == maxFreq)
            {
                maxCount++;
            }
        }

        // Skeleton length vs total tasks: if tasks overflow all idle slots,
        // frames simply expand and zero idle intervals are needed
        int scheduledSlots = (maxFreq - 1) * (n + 1) + maxCount;
        return Math.Max(tasks.Length, scheduledSlots);
    }
}
```

### Python (3.11+) Code (Task Scheduler)
```python
from collections import Counter
from typing import List

def least_interval(tasks: List[str], n: int) -> int:
    # Guard against empty or None input
    if not tasks:
        return 0

    # Count task frequencies (bounded by 26 uppercase letters -> O(1) space)
    counts = Counter(tasks)
    max_freq = max(counts.values())

    # Count how many tasks tie for max_freq; each occupies a slot in the final tail group
    max_count = sum(1 for c in counts.values() if c == max_freq)

    # Compute the minimum frame length dictated by the most frequent task(s)
    scheduled_slots = (max_freq - 1) * (n + 1) + max_count

    # If total tasks exceed scheduled_slots, no idle slots remain so len(tasks) is the exact answer
    return max(len(tasks), scheduled_slots)
```

- **Interview Curveball (Negative/Arbitrary Cooldowns & Concrete Schedules):** Guard against invalid negative cooldown inputs (clamp `n = Math.Max(0, n)` or reject per API contract) so `(n + 1)` never shrinks or negates frame math. If the interviewer changes the requirement from "minimum time" to "output the actual execution schedule" or introduces per-task cooldown lengths, frame math cannot emit the ordering—pivot to a Max-Heap paired with a cooldown FIFO queue (`O(N log K)`).

---

## ⚠️ When Greedy Breaks: The Failure Traps

| Problem | Greedy Approach | Result | Why It Failed | Correct Paradigm |
| :--- | :--- | :--- | :--- | :--- |
| **Coin Change** (Coins: `[1, 3, 4]`, Target `6`) | Pick `4`, then `1`, `1` | ❌ 3 coins | Early choice `4` blocked the optimal pair `3 + 3` (2 coins). | **Dynamic Programming** |
| **0/1 Knapsack** (Indivisible items) | Pick highest value/weight ratio | ❌ Suboptimal | Leaving empty dead space in backpack ruins greedy choices. | **Dynamic Programming** |
| **Longest Path in Graph** | Pick longest outgoing edge | ❌ Trap | Greedy choice may lead directly to a dead end. | **DFS / Topological Sort DP** |

---

## 📊 Complexity Summary of Greedy Variations

| Variation | Time Complexity | Auxiliary Space | Output Space | Dominant Operation |
| :--- | :--- | :--- | :--- | :--- |
| **Interval Scheduling** | `O(N log N)` | `O(1)` (C# in-place) / `O(N)` (Python `sorted`) | `O(1)` (scalar `int`) | Sorting by finish time |
| **Meeting Rooms II** | `O(N log N)` | `O(N)` | `O(1)` (scalar `int`) | Sorting start and end points |
| **Jump Game I & II** | `O(N)` | `O(1)` | `O(1)` (scalar `int`/`bool`) | Single linear pass maintaining reach |
| **Gas Station** | `O(N)` | `O(1)` | `O(1)` (scalar `int`) | Single linear pass with deficit tracking |
| **Task Scheduler** | `O(N)` | `O(1)` (26 chars) | `O(1)` (scalar `int`) | Frequency counting and max math |
