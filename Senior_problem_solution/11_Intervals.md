# Phase 11: Intervals

> **Focus:** Interval Sorting Invariants, Contiguous Merging, Disjoint 3-Zone Sweeps, Earliest-Deadline Scheduling, and Concurrency Peak Tracking (Min-Heap vs Chronological Event Sweep).  
> **Source Curriculum:** [`Senior_dsa_question_list.md`](../Senior_dsa_question_list.md) — Phase 11 (Problems #60–#63)

---

## 60. Merge Intervals (LeetCode #56)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#intervals` `#sorting` `#contiguous-merging` |
| **LeetCode Link** | [Merge Intervals](https://leetcode.com/problems/merge-intervals/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given an array of `intervals` where intervals[i] = [start_i, end_i], merge all overlapping intervals, and return an array of the non-overlapping intervals that cover all intervals in the input.
- **Key Constraints:**
  - 1 <= intervals.Length <= 10^4.
  - intervals[i].Length == 2.
  - 0 <= start_i <= end_i <= 10^4.
- **Senior Edge Cases to Defend:**
  - Fully subsumed intervals ([1, 10] completely covers [2, 5]).
  - Identical start times with diverging end times ([1, 4] and [1, 8]).
  - Zero-length / point intervals ([1, 1] touching [1, 2]).
  - Pre-sorted vs reverse-sorted inputs.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Sort intervals ascending by start time. Compare the running active interval with each incoming candidate: if `candidate.start <= active.end`, expand `active.end = max(active.end, candidate.end)`. Otherwise, commit `active` to the results and adopt `candidate` as the new active interval.
- **Sample 1:**
  - **Input:** `intervals = [[1, 3], [2, 6], [8, 10], [15, 18]]`
  - **Output:** `[[1, 6], [8, 10], [15, 18]]`
- **Sample 2:**
  - **Input:** `intervals = [[1, 4], [4, 5]]`
  - **Output:** `[[1, 5]]`

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)
- **3.1 The Intuitive Spark & Conceptual Metaphor:**
  - *The Rolling Snowball on a 1D Timeline:* Imagine a snowball rolling forward across a 1D timeline. By sorting intervals by start time, we ensure that as time advances, no upcoming interval can ever start behind where we currently are. As the snowball rolls forward over the interval [start, end], if the next interval starts inside or at the boundary of the snowball (`next.start <= end`), the snowball absorbs it, expanding its reach to `max(end, next.end)`. If the next interval starts in empty space beyond the snowball (`next.start > end`), the current snowball freezes into an unalterable monument (committed to the result), and a brand-new snowball is initiated.
- **3.2 The Naive Bottleneck & Redundant Computation:**
  - In an unsorted array, any interval could potentially overlap with ANY other interval in the entire collection. Finding connected components across all intervals requires an all-pairs intersection graph with O(N^2) edge checks or Disjoint-Set Union (DSU).
  - Sorting by `start` time in O(N log N) time linearizes the timeline: each interval only needs to be compared against the immediate active predecessor, collapsing the search from O(N^2) to a single O(N) pass.
- **3.3 The Breakthrough Insight (Why Sorting Works):**
  - **Sorted Start Times Guarantee Safety:** Once we sort all intervals by their start time (`start_i <= start_j` for `i < j`), we never have to look backward.
  - **Safe Sealing Rule:** If the next interval starts *after* our current active interval ends (`start_j > active.end`), then every future interval after `j` will also start after `active.end`. That means no future interval can ever overlap with `active`, so it is 100% safe to lock `active` into our final answer and move on.
- **3.4 Decision Flow & State Partition:**

```mermaid
flowchart TD
    A["📦 Sort Intervals by Start Time"] --> B["🔍 Inspect Next Interval"]
    B --> C{"next.start &lt;= active.end?"}
    C -->|"Yes (Overlap)"| D["🔄 Expand active.end = max(active.end, next.end)"]
    C -->|"No (Disjoint)"| E["✅ Seal active & Set active = next"]
    D --> B
    E --> B
    style A fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style C fill:#fff9c4,stroke:#fbc02d,color:#f57f17
    style D fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
    style E fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
```

  As we sweep from left to right, the timeline is always split into three clean regions: **Settled & Sealed Merges** (already in `result`), the **Active Expanding Horizon** (`activeInterval`), and **Unexplored Future Intervals**.
- **3.5 State Transition Triggers & Decision Gates:**
  - Overlap Condition Gate: `if (candidate[0] <= active[1])`
    - Action: `active[1] = Math.Max(active[1], candidate[1]);`
  - Disjoint Condition Gate: `else`
    - Action: Commit `active`, set `active = candidate`.
- **3.6 Concrete Step-by-Step State Trace:**
  - Input: `[[1, 3], [2, 6], [8, 10], [15, 18]]` (Already sorted by start)

  | Step | Candidate Interval | Active Interval Before | Overlap Check (s_next <= e_act) | Updated Active Interval | Settled Result List |
  | :--- | :--- | :--- | :--- | :--- | :--- |
  | Init | `[1, 3]` | `[1, 3]` | Baseline | `[1, 3]` | `[]` |
  | 1 | `[2, 6]` | `[1, 3]` | 2 <= 3 (Overlap!) | `[1, max(3, 6)] = [1, 6]` | `[]` |
  | 2 | `[8, 10]` | `[1, 6]` | 8 > 6 (Disjoint!) | Commit `[1, 6]`; New active: `[8, 10]` | `[[1, 6]]` |
  | 3 | `[15, 18]`| `[8, 10]` | 15 > 10 (Disjoint!) | Commit `[8, 10]`; New active: `[15, 18]`| `[[1, 6], [8, 10]]` |
  | End | None | `[15, 18]` | Loop exit | Flush final active: `[15, 18]` | `[[1, 6], [8, 10], [15, 18]]` |

### 4. Approach & Complexity Deconstruction
- **4.1 Anchor Points & Approach Selection Criteria:**
  - **Approach 1 (Sort + Dynamic List Sweep):** Standard idiomatic approach. Collects merged results into a `List<int[]>`. Memory footprint is O(N) for the result.
  - **Approach 2 (In-Place Output Compaction):** Operates directly on the sorted `intervals` array using a `writeIndex` pointer. Overwrites merged intervals in-place, achieving O(1) auxiliary space (excluding the output array). Ideal for memory-constrained embedded environments.
- **4.2 Step-by-Step Natural Progression Flow:**
  - *Step 1: Setup & Boundaries:* Handle empty or single-interval inputs. Sort array by `start` ascending.
  - *Step 2: Main Exploration Loop:* Initialize `active` with first interval. Iterate from index 1 to N - 1.
  - *Step 3: Invariant Maintenance & Condition Gates:* Check overlap with `active`. Either expand `active.end` or commit and reassign.
  - *Step 4: Resolution & Return:* Flush the trailing `active` interval into the result list. Return `result.ToArray()`.
- **4.3 Alternative Approaches Analysis:**
  - Connected Components (Graph BFS/DFS): Treats each interval as a node and adds edges between overlapping pairs. Finding connected components takes O(N^2) time and O(N^2) space—strictly inferior to sorting.
- **4.4 Multi-Dimensional Complexity & Trade-Off Matrix:**

| Approach | Time (Best/Avg/Worst) | Aux Space | Output Space | Mutates Input | Cache Locality |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Sort + List Sweep** | O(N log N) | O(N) | O(N) | No (clones) | High |
| **In-Place Compaction** | O(N log N) | O(1) | O(N) | Yes (mutates input) | Optimal |
| **Graph DSU / BFS** | O(N^2) | O(N^2) | O(N) | No | Poor |

### 5. Production C# & Python Implementations

#### C# (.NET 8/9)
```csharp
// ============================================================================
// ARCHITECTURE ANCHOR: Merge Intervals
// Primary: Sort by Start Time + Single-Pass Sweep (O(N log N) Time, O(N) Space)
// Secondary: In-Place Array Compaction (O(N log N) Time, O(1) Extra Space)
// Invariant: Sorted start times guarantee active interval can only overlap with immediate successors
// ============================================================================

public class Solution
{
    /// <summary>
    /// Merges overlapping intervals by sorting on start time and executing a linear sweep.
    /// Non-destructive to original array references if cloned.
    /// </summary>
    public int[][] Merge(int[][] intervals)
    {
        // Boundary Gate: Trivial inputs require no merging
        if (intervals == null || intervals.Length <= 1)
        {
            return intervals ?? Array.Empty<int[]>();
        }

        // Structural Invariant: Sort intervals ascending by start time
        Array.Sort(intervals, (a, b) => a[0].CompareTo(b[0]));

        var result = new List<int[]>();
        // Initialize the active interval with the first chronologically ordered interval
        int[] activeInterval = intervals[0];
        result.Add(activeInterval);

        for (int i = 1; i < intervals.Length; i++)
        {
            int[] current = intervals[i];

            // Overlap Gate: Current interval starts before or at active interval's end
            if (current[0] <= activeInterval[1])
            {
                // Invariant Expansion: Extend active interval's end boundary if current reaches farther
                activeInterval[1] = Math.Max(activeInterval[1], current[1]);
            }
            else
            {
                // Disjoint Gate: Active interval is permanently sealed; initiate a new active horizon
                activeInterval = current;
                result.Add(activeInterval);
            }
        }

        return result.ToArray();
    }
}

public class SolutionInPlace
{
    /// <summary>
    /// Merges intervals in-place by overwriting the input array using a write pointer.
    /// Achieves O(1) auxiliary memory.
    /// </summary>
    public int[][] Merge(int[][] intervals)
    {
        if (intervals == null || intervals.Length <= 1)
        {
            return intervals ?? Array.Empty<int[]>();
        }

        // Sort ascending by start time
        Array.Sort(intervals, (a, b) => a[0].CompareTo(b[0]));

        // writeIndex tracks the position of the latest merged interval
        int writeIndex = 0;

        for (int i = 1; i < intervals.Length; i++)
        {
            // Overlap check against the interval at writeIndex
            if (intervals[i][0] <= intervals[writeIndex][1])
            {
                intervals[writeIndex][1] = Math.Max(intervals[writeIndex][1], intervals[i][1]);
            }
            else
            {
                // Advance write cursor and record new distinct interval
                writeIndex++;
                intervals[writeIndex] = intervals[i];
            }
        }

        // Allocate only the exact final compacted result
        int[][] result = new int[writeIndex + 1][];
        Array.Copy(intervals, result, writeIndex + 1);
        return result;
    }
}
```

#### Python (3.11+)
```python
from typing import List


class Solution:
    """Merges all overlapping intervals in O(N log N) time."""

    def merge(self, intervals: List[List[int]]) -> List[List[int]]:
        # Boundary guard: empty or single interval needs no merging
        if not intervals or len(intervals) <= 1:
            return intervals

        # Sort by start time so we only ever need to check the latest active interval
        intervals.sort(key=lambda x: x[0])

        # Copy the first interval to avoid mutating caller's inner list
        merged: List[List[int]] = [intervals[0][:]]

        for start, end in intervals[1:]:
            # If the current interval starts on or before the active interval ends, they overlap
            if start <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], end)
            else:
                # Disjoint: seal the previous interval and start a new active one
                merged.append([start, end])

        return merged
```

---

## 61. Insert Interval (LeetCode #57)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | 🔥 High |
| **Pattern Tags** | `#intervals` `#linear-sweep` `#three-phase-partition` |
| **LeetCode Link** | [Insert Interval](https://leetcode.com/problems/insert-interval/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given an array of non-overlapping intervals `intervals` sorted in ascending order by start_i, insert `newInterval = [start, end]` such that `intervals` is still sorted in ascending order and has no overlapping intervals (merge overlapping intervals if necessary).
- **Key Constraints:**
  - 0 <= intervals.Length <= 10^4.
  - intervals[i].Length == 2, newInterval.Length == 2.
  - 0 <= start_i <= end_i <= 10^5.
  - Existing `intervals` are sorted in ascending order by start_i with NO overlaps.
- **Senior Edge Cases to Defend:**
  - Empty existing array => return `[newInterval]`.
  - `newInterval` is completely before all existing intervals (no overlap, inserted at head).
  - `newInterval` is completely after all existing intervals (no overlap, inserted at tail).
  - `newInterval` completely spans and swallows all existing intervals into a single super-interval.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** 3-Zone Linear Partition: Because the input is pre-sorted and non-overlapping, sequentially process the timeline in three clean phases: (1) Add intervals strictly to the left of `newInterval`, (2) Merge all overlapping intervals into `newInterval`, (3) Add intervals strictly to the right.
- **Sample 1:**
  - **Input:** `intervals = [[1, 3], [6, 9]]`, `newInterval = [2, 5]`
  - **Output:** `[[1, 5], [6, 9]]`
- **Sample 2:**
  - **Input:** `intervals = [[1, 2], [3, 5], [6, 7], [8, 10], [12, 16]]`, `newInterval = [4, 8]`
  - **Output:** `[[1, 2], [3, 10], [12, 16]]`

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)
- **3.1 The Intuitive Spark & Conceptual Metaphor:**
  - *The 3-Zone Timeline Continent:* Inserting `newInterval` into an already-sorted disjoint timeline splits the timeline into three geographical territories:
    1. *Zone 1 (Western Territory - Strictly Left):* Intervals that end before `newInterval` begins (end_i < new.start). They are completely immune to collisions. Copy them directly.
    2. *Zone 2 (Collision Horizon - Melting Zone):* Any interval whose start is <= new.end. Every interval in this zone collides with `newInterval`. They melt together into one single entity: new.start = min(new.start, start_i) and new.end = max(new.end, end_i).
    3. *Zone 3 (Eastern Territory - Strictly Right):* Intervals that start after the melted `newInterval` ends (start_i > new.end). Copy them directly.
- **3.2 The Naive Bottleneck & Redundant Computation:**
  - Appending `newInterval` to the end of the array and invoking a full `Array.Sort` costs O(N log N) and throws away the valuable precondition that `intervals` was ALREADY sorted and non-overlapping.
  - A 3-zone linear sweep runs in guaranteed O(N) time with zero comparison sorting.
- **3.3 The Breakthrough Insight (3-Zone Partition):**
  - **Zone 1 (Strictly Left):** `intervals[i].end < newInterval.start` means the current interval ends completely before `newInterval` begins—no overlap is possible.
  - **Zone 2 (Overlap & Melt):** `intervals[i].start <= newInterval.end` means the current interval collides with `newInterval`, so we absorb it by expanding `newInterval` to `[min(start), max(end)]`.
  - **Zone 3 (Strictly Right):** `intervals[i].start > newInterval.end` means we have passed the collision zone. Because the input is already sorted, every remaining interval is guaranteed to be disjoint and to the right.
- **3.4 Decision Flow & 3-Zone Partition:**

```mermaid
flowchart TD
    A["📦 Scan Sorted Intervals"] --> B{"curr.end &lt; new.start?"}
    B -->|"Yes (Zone 1: Left)"| C["✅ Add curr Directly"]
    B -->|"No"| D{"curr.start &lt;= new.end?"}
    D -->|"Yes (Zone 2: Overlap)"| E["🔄 Merge curr into newInterval"]
    D -->|"No (Zone 3: Right)"| F["🎯 Commit newInterval & Add Remaining"]
    style A fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style B fill:#fff9c4,stroke:#fbc02d,color:#f57f17
    style D fill:#fff9c4,stroke:#fbc02d,color:#f57f17
    style C fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
    style E fill:#ffe0b2,stroke:#f57c00,color:#e65100
    style F fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
```
- **3.5 State Transition Triggers & Decision Gates:**
  - Phase 1 While Gate: `while (i < n && intervals[i][1] < newInterval[0])`
  - Phase 2 While Gate: `while (i < n && intervals[i][0] <= newInterval[1])`
  - Phase 3 While Gate: `while (i < n)`
- **3.6 Concrete Step-by-Step State Trace:**
  - Input: `intervals = [[1, 2], [3, 5], [6, 7], [8, 10], [12, 16]]`, `newInterval = [4, 8]`

  | Phase | Index `i` | Current `intervals[i]` | Condition Evaluated | Action Taken | `newInterval` State | Result Buffer |
  | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
  | Phase 1 | 0 | `[1, 2]` | 2 < 4 (True) | Add `[1, 2]` | `[4, 8]` | `[[1, 2]]` |
  | Phase 1 | 1 | `[3, 5]` | 5 < 4 (False) | Exit Phase 1 | `[4, 8]` | `[[1, 2]]` |
  | Phase 2 | 1 | `[3, 5]` | 3 <= 8 (True) | Melt: min(4,3), max(8,5) | `[3, 8]` | `[[1, 2]]` |
  | Phase 2 | 2 | `[6, 7]` | 6 <= 8 (True) | Melt: min(3,6), max(8,7) | `[3, 8]` | `[[1, 2]]` |
  | Phase 2 | 3 | `[8, 10]`| 8 <= 8 (True) | Melt: min(3,8), max(8,10)| `[3, 10]` | `[[1, 2]]` |
  | Phase 2 | 4 | `[12, 16]`| 12 <= 10 (False) | Exit Phase 2; Commit melted | `[3, 10]` | `[[1, 2], [3, 10]]` |
  | Phase 3 | 4 | `[12, 16]`| In bounds | Add `[12, 16]` | Done | `[[1, 2], [3, 10], [12, 16]]` |

### 4. Approach & Complexity Deconstruction
- **4.1 Anchor Points & Approach Selection Criteria:**
  - **Approach 1 (Three-Phase Linear Sweep):** Optimal O(N) single pass, intuitive structure, zero complex edge cases.
  - **Approach 2 (Binary Search for Overlap Boundaries):** Uses binary search to locate the start and end of Zone 2 in O(log N) time. However, slicing and splicing the resulting array in memory still requires O(N) copy operations.
- **4.2 Step-by-Step Natural Progression Flow:**
  - *Step 1: Setup & Boundaries:* Handle empty array by returning `[newInterval]`. Initialize result list and cursor `i = 0`.
  - *Step 2: Phase 1 Loop:* While `intervals[i].end < newInterval.start`, append `intervals[i]`.
  - *Step 3: Phase 2 Loop:* While `intervals[i].start <= newInterval.end`, expand `newInterval`. Then append `newInterval`.
  - *Step 4: Phase 3 Loop:* Append all remaining intervals from `i` to n - 1. Return array.
- **4.3 Alternative Approaches Analysis:**
  - Append & Sort: Add `newInterval` to end, call `Array.Sort`, then call `Merge`. Simpler code reuse, but degrades performance to O(N log N).
- **4.4 Multi-Dimensional Complexity & Trade-Off Matrix:**

| Approach | Time Complexity | Auxiliary Space | Output Space | Precondition Exploitation |
| :--- | :--- | :--- | :--- | :--- |
| **Three-Phase Linear Sweep** | O(N) | O(1) extra | O(N) | Full (Exploits sorted & disjoint) |
| **Binary Search + Slice** | O(log N + N) | O(1) extra | O(N) | Full |
| **Append & Re-Sort** | O(N log N) | O(N) | O(N) | None (Discards sorted guarantee) |

### 5. Production C# & Python Implementations

#### C# (.NET 8/9)
```csharp
// ============================================================================
// ARCHITECTURE ANCHOR: Insert Interval
// Primary: Three-Phase Linear Sweep (Guaranteed O(N) Time, O(1) Extra Space)
// Invariant: Exploits pre-sorted disjoint guarantee across three sequential zones:
//   Zone 1: curr.end < new.start (Strictly Left)
//   Zone 2: curr.start <= new.end (Overlap & Melt)
//   Zone 3: curr.start > new.end (Strictly Right)
// ============================================================================

public class Solution
{
    /// <summary>
    /// Inserts newInterval into sorted non-overlapping intervals in optimal O(N) time.
    /// </summary>
    public int[][] Insert(int[][] intervals, int[] newInterval)
    {
        ArgumentNullException.ThrowIfNull(newInterval);

        // Edge Gate: Empty existing collection immediately yields single interval
        if (intervals == null || intervals.Length == 0)
        {
            return new int[][] { newInterval };
        }

        var result = new List<int[]>();
        int i = 0;
        int n = intervals.Length;

        // Phase 1 (Zone 1): Collect all intervals strictly preceding newInterval
        // Invariant: No overlap is mathematically possible when curr.end < new.start
        while (i < n && intervals[i][1] < newInterval[0])
        {
            result.Add(intervals[i]);
            i++;
        }

        // Phase 2 (Zone 2): Melt all overlapping intervals into newInterval
        // Invariant: Overlap exists as long as curr.start <= new.end
        while (i < n && intervals[i][0] <= newInterval[1])
        {
            newInterval[0] = Math.Min(newInterval[0], intervals[i][0]);
            newInterval[1] = Math.Max(newInterval[1], intervals[i][1]);
            i++;
        }
        // Commit the fully expanded composite interval
        result.Add(newInterval);

        // Phase 3 (Zone 3): Collect all intervals strictly succeeding the merged entity
        // Invariant: All remaining intervals have curr.start > new.end
        while (i < n)
        {
            result.Add(intervals[i]);
            i++;
        }

        return result.ToArray();
    }
}
```

#### Python (3.11+)
```python
from typing import List


class Solution:
    """Inserts newInterval into sorted non-overlapping intervals in O(N) time."""

    def insert(self, intervals: List[List[int]], newInterval: List[int]) -> List[List[int]]:
        result: List[List[int]] = []
        i = 0
        n = len(intervals)
        # Work on a local copy so we don't mutate the caller's input list
        new_start, new_end = newInterval[0], newInterval[1]

        # Zone 1: Add all intervals that end strictly before newInterval starts
        while i < n and intervals[i][1] < new_start:
            result.append(intervals[i])
            i += 1

        # Zone 2: Merge all intervals that overlap with [new_start, new_end]
        while i < n and intervals[i][0] <= new_end:
            new_start = min(new_start, intervals[i][0])
            new_end = max(new_end, intervals[i][1])
            i += 1
        result.append([new_start, new_end])

        # Zone 3: Add all remaining intervals strictly to the right
        while i < n:
            result.append(intervals[i])
            i += 1

        return result
```

---

## 62. Non-overlapping Intervals (LeetCode #435)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | 🔥 High |
| **Pattern Tags** | `#intervals` `#greedy` `#interval-scheduling` `#earliest-finish-time` |
| **LeetCode Link** | [Non-overlapping Intervals](https://leetcode.com/problems/non-overlapping-intervals/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given an array of intervals `intervals` where intervals[i] = [start_i, end_i], return the minimum number of intervals you need to remove to make the rest of the intervals non-overlapping.
- **Key Constraints:**
  - 1 <= intervals.Length <= 10^5.
  - intervals[i].Length == 2.
  - -5 x 10^4 <= start_i < end_i <= 5 x 10^4.
- **Senior Edge Cases to Defend:**
  - Adjacent boundary points touching: [1, 2] and [2, 3] are non-overlapping by definition (they touch at a single point, which does not constitute an overlap).
  - Concentric identical intervals: [1, 2] and [1, 2] (must remove one).
  - Highly nested intervals: [1, 100], [2, 3], [3, 4], [4, 5] (removing [1, 100] preserves 3 intervals).

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Dual Formulation Equivalence: Minimizing intervals removed is mathematically identical to MAXIMIZING intervals retained. Classical Greedy Interval Scheduling: Sort intervals by earliest end time; greedily retain the interval that finishes earliest to leave maximal space for future intervals.
- **Sample 1:**
  - **Input:** `intervals = [[1, 2], [2, 3], [3, 4], [1, 3]]`
  - **Output:** `1` (Remove `[1, 3]`)
- **Sample 2:**
  - **Input:** `intervals = [[1, 2], [1, 2], [1, 2]]`
  - **Output:** `2`

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)
- **3.1 The Intuitive Spark & Conceptual Metaphor:**
  - *The Greedy Conference Hall / Timeline Real Estate:* If you have a conference hall and want to host the greatest number of events possible, which event do you book first? You always book the event that **ends earliest**! The earlier the first event finishes, the more time remains available for subsequent events. Booking an event that finishes later can only reduce or equal your future choices.
- **3.2 The Naive Bottleneck & Redundant Computation:**
  - Exhaustive search (backtracking over 2^N subsets of intervals) takes exponential time O(2^N).
  - Dynamic Programming (LIS-style longest non-overlapping chain) takes O(N^2) time.
  - Greedy choice property allows optimal decisions in a single pass after O(N log N) sorting.
- **3.3 The Breakthrough Insight (Why Earliest Finish Always Wins):**
  - Imagine two overlapping intervals competing for the same slot. One finishes at `t = 3` and the other finishes at `t = 10`. Keeping the one that finishes at `t = 3` leaves the entire timeline from `3` onward wide open, whereas keeping the one ending at `10` blocks everything between `3` and `10`.
  - Therefore, sorting by **end time** and greedily keeping the earliest-finishing interval is always optimal—it can never hurt our future choices.
- **3.4 Decision Flow:**

```mermaid
flowchart TD
    A["📦 Sort Intervals by End Time"] --> B["🔍 Inspect Next Interval"]
    B --> C{"next.start &gt;= prevEnd?"}
    C -->|"Yes (No Conflict)"| D["✅ Keep Interval & Update prevEnd"]
    C -->|"No (Overlap)"| E["❌ Remove Interval (removals++)"]
    D --> B
    E --> B
    style A fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style C fill:#fff9c4,stroke:#fbc02d,color:#f57f17
    style D fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
    style E fill:#ffebee,stroke:#d32f2f,color:#b71c1c
```
- **3.5 State Transition Triggers & Decision Gates:**
  - Non-Conflict Gate: `if (intervals[i][0] >= prevEnd)`
    - Action: Keep interval; update `prevEnd = intervals[i][1]`.
  - Conflict Gate: `else`
    - Action: Conflict detected; increment `removals++`. (Implicitly discard `intervals[i]`).
- **3.6 Concrete Step-by-Step State Trace:**
  - Input: `[[1, 2], [2, 3], [3, 4], [1, 3]]`
  - Sorted by End Time: `[1, 2]`, `[2, 3]`, `[1, 3]`, `[3, 4]`

  | Step | Candidate Interval | `prevEnd` Before | Check (start >= prevEnd) | Action | `prevEnd` After | Total Removals |
  | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
  | Init | `[1, 2]` | -infinity | Baseline | Accept | 2 | 0 |
  | 1 | `[2, 3]` | 2 | 2 >= 2 (Pass) | Accept | 3 | 0 |
  | 2 | `[1, 3]` | 3 | 1 < 3 (**Conflict**) | Remove | 3 | **1** |
  | 3 | `[3, 4]` | 3 | 3 >= 3 (Pass) | Accept | 4 | 1 |

  *Result:* 1 interval removed.

### 4. Approach & Complexity Deconstruction
- **4.1 Anchor Points & Approach Selection Criteria:**
  - **Approach 1 (Sort by End Time):** The standard textbook Greedy Interval Scheduling formulation. Most direct proof and implementation.
  - **Approach 2 (Sort by Start Time):** When sorting by start time, on collision you must greedily eliminate the interval with the *larger* end time: `prevEnd = Math.Min(prevEnd, current[1])`.
- **4.2 Step-by-Step Natural Progression Flow:**
  - *Step 1:* Guard against empty/single array. Sort ascending by `end` time.
  - *Step 2:* Initialize `prevEnd = intervals[0][1]`, `removals = 0`.
  - *Step 3:* Iterate from index 1. If start is >= prevEnd, advance `prevEnd`. Else, increment `removals`.
  - *Step 4:* Return `removals`.
- **4.3 Alternative Approaches Analysis:**
  - Sorting by start time: If curr.start < prevEnd, increment removals and set prevEnd = min(prevEnd, curr.end). Both approaches have O(N log N) time.
- **4.4 Multi-Dimensional Complexity & Trade-Off Matrix:**

| Approach | Time Complexity | Aux Space | Code Complexity |
| :--- | :--- | :--- | :--- |
| **Greedy Sort by End Time** | O(N log N) | O(1) or O(log N) sort | Minimal |
| **Greedy Sort by Start Time** | O(N log N) | O(1) or O(log N) sort | Requires `Math.Min` on conflict |
| **Dynamic Programming (LIS)** | O(N^2) | O(N) | High |

### 5. Production C# & Python Implementations

#### C# (.NET 8/9)
```csharp
// ============================================================================
// ARCHITECTURE ANCHOR: Non-overlapping Intervals
// Primary: Greedy Earliest Finish Time (O(N log N) Time, O(1) Extra Space)
// Secondary: Greedy Sort by Start Time with Minimum End Pruning
// Invariant: Greedily picking earliest finishing intervals leaves maximum space
// ============================================================================

public class Solution
{
    /// <summary>
    /// Computes minimum removals by maximizing non-overlapping intervals via Earliest Finish Time.
    /// </summary>
    public int EraseOverlapIntervals(int[][] intervals)
    {
        if (intervals == null || intervals.Length <= 1)
        {
            return 0;
        }

        // Mathematical Invariant: Sort intervals ascending by their END time
        Array.Sort(intervals, (a, b) => a[1].CompareTo(b[1]));

        int removals = 0;
        // The first interval finishes earliest, so it is unconditionally accepted
        int prevEnd = intervals[0][1];

        for (int i = 1; i < intervals.Length; i++)
        {
            // Non-Conflict Gate: Current starts after or exactly when previous ends
            if (intervals[i][0] >= prevEnd)
            {
                // Accept interval and advance horizon
                prevEnd = intervals[i][1];
            }
            else
            {
                // Conflict Gate: Overlap detected. Greedily discard current interval
                removals++;
            }
        }

        return removals;
    }
}

public class SolutionSortByStart
{
    /// <summary>
    /// Alternative greedy approach sorting by start time.
    /// When collision occurs, greedily keeps the interval with smaller end time.
    /// </summary>
    public int EraseOverlapIntervals(int[][] intervals)
    {
        if (intervals == null || intervals.Length <= 1) return 0;

        Array.Sort(intervals, (a, b) => a[0].CompareTo(b[0]));

        int removals = 0;
        int prevEnd = intervals[0][1];

        for (int i = 1; i < intervals.Length; i++)
        {
            if (intervals[i][0] < prevEnd)
            {
                // Overlap: Must eliminate one interval. Greedily eliminate the one that extends farther
                removals++;
                prevEnd = Math.Min(prevEnd, intervals[i][1]);
            }
            else
            {
                prevEnd = intervals[i][1];
            }
        }

        return removals;
    }
}
```

#### Python (3.11+)
```python
from typing import List


class Solution:
    """Finds the minimum number of intervals to remove so the rest are non-overlapping."""

    def eraseOverlapIntervals(self, intervals: List[List[int]]) -> int:
        if not intervals or len(intervals) <= 1:
            return 0

        # Sort by end time so we always keep the interval that frees the timeline earliest
        intervals.sort(key=lambda x: x[1])

        removals = 0
        prev_end = intervals[0][1]

        for start, end in intervals[1:]:
            # Non-overlapping: current starts at or after the previous kept interval ends
            if start >= prev_end:
                prev_end = end
            else:
                # Overlap: discard the current interval (it finishes later than prev_end)
                removals += 1

        return removals
```

---

## 63. Meeting Rooms II (LeetCode #253)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#intervals` `#min-heap` `#sweep-line` `#two-pointers` `#concurrency` |
| **LeetCode Link** | [Meeting Rooms II](https://leetcode.com/problems/meeting-rooms-ii/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given an array of meeting time intervals `intervals` where intervals[i] = [start_i, end_i], return the minimum number of conference rooms required (equivalent to the peak number of concurrent overlapping meetings).
- **Key Constraints:**
  - 1 <= intervals.Length <= 10^4.
  - 0 <= start_i < end_i <= 10^6.
- **Senior Edge Cases to Defend:**
  - Meetings touching at boundaries ([0, 10] and [10, 20] can reuse the exact same conference room without collision).
  - All meetings completely disjoint (N meetings => 1 room).
  - All meetings completely concurrent (N identical meetings => N rooms).

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Track peak overlapping intervals on a continuous timeline. Can be solved either via a Min-Heap tracking active room end times, or a Chronological Event Sweep-Line comparing separate sorted start and end arrays.
- **Sample 1:**
  - **Input:** `intervals = [[0, 30], [5, 10], [15, 20]]`
  - **Output:** `2`
- **Sample 2:**
  - **Input:** `intervals = [[7, 10], [2, 4]]`
  - **Output:** `1`

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)
- **3.1 The Intuitive Spark & Conceptual Metaphor:**
  - *Hotel Room Key Reuse vs Airport Turnstile:*
    - *Metaphor A (Min-Heap Room Reuse):* You are a hotel manager. When a guest arrives, you look at the room whose current occupant will check out earliest (root of the min-heap). If the guest arrives at or after checkout time, you hand them that room's key (reuse room; dequeue old checkout, enqueue new checkout). If not, you must build a new room!
    - *Metaphor B (Turnstile Chronological Sweep):* Every meeting start is a person entering a room through a turnstile (+1). Every meeting end is a person leaving through a turnstile (-1). If you decouple start times and end times into two sorted timelines, you can simulate time advancing. The maximum number of people inside the building at any instant is your answer.
- **3.2 The Naive Bottleneck & Redundant Computation:**
  - Testing all pairs of intervals for concurrency takes O(N^2) time.
  - Sorting starts and ends independently reduces the problem to O(N log N) sorting and an O(N) two-pointer sweep with zero heap allocations.
- **3.3 The Breakthrough Insight (Why Decoupling Start & End Times Works):**
  - A conference room does not care *which* specific meeting took place in it previously—it only cares whether *any* meeting has finished before the next one starts!
  - Because of that, we can split the intervals into two separate sorted arrays: `starts = [s_1 <= s_2 <= ... <= s_N]` and `ends = [e_1 <= e_2 <= ... <= e_N]`.
  - If `starts[startPtr] < ends[endPtr]`, a new meeting begins before the earliest ongoing meeting finishes, so we need a new room (`roomsNeeded++`). Otherwise, an ongoing meeting has ended, so we advance `endPtr++` and reuse that freed room.
- **3.4 Decision Flow (Chronological Sweep-Line):**

```mermaid
flowchart TD
    A["📦 Sort startTimes & endTimes"] --> B["🔍 Compare starts["s"] vs ends["e"]"]
    B --> C{"starts["s"] &lt; ends["e"]?"}
    C -->|"Yes (No Room Free)"| D["⚡ Allocate New Room (rooms++)"]
    C -->|"No (Room Freed)"| E["🔄 Reuse Freed Room (e++)"]
    D --> F["👉 Advance s++"]
    E --> F
    style A fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style C fill:#fff9c4,stroke:#fbc02d,color:#f57f17
    style D fill:#ffe0b2,stroke:#f57c00,color:#e65100
    style E fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
    style F fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
```
- **3.5 State Transition Triggers & Decision Gates:**
  - New Room Gate: `if (startTimes[startPtr] < endTimes[endPtr]) roomsNeeded++;`
  - Reuse Room Gate: `else endPtr++;`
- **3.6 Concrete Step-by-Step State Trace:**
  - Input: `[[0, 30], [5, 10], [15, 20]]`
  - `starts = [0, 5, 15]`, `ends = [10, 20, 30]`

  | Step | `startPtr` | `endPtr` | `starts[startPtr]` | `ends[endPtr]` | Check (s < e) | Action Taken | `roomsNeeded` |
  | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
  | 1 | 0 | 0 | 0 | 10 | 0 < 10 (True) | Meeting starts before any end => Allocate room | 1 |
  | 2 | 1 | 0 | 5 | 10 | 5 < 10 (True) | Meeting starts before any end => Allocate room | **2** |
  | 3 | 2 | 0 | 15 | 10 | 15 >= 10 (False)| Meeting ended! Reuse room => `endPtr++` | 2 |
  | 4 | 2 | 1 | 15 | 20 | 15 < 20 (True) | Meeting starts before next end => Allocate room | **2** (Reused) |

  *Result:* Maximum concurrent rooms = 2.

### 4. Approach & Complexity Deconstruction
- **4.1 Anchor Points & Approach Selection Criteria:**
  - **Approach 1 (Chronological Sweep-Line with Two Pointers):** Optimal cache locality. Uses flat 1D primitive arrays (`int[]`), avoiding heap objects. The gold standard in high-performance computing.
  - **Approach 2 (Min-Heap Room Allocator):** Natural object-oriented simulation. Preferred when meetings arrive dynamically in a real-time stream.
- **4.2 Step-by-Step Natural Progression Flow:**
  - *Step 1:* Guard against empty input. Extract `startTimes` and `endTimes` arrays.
  - *Step 2:* Sort both arrays independently.
  - *Step 3:* Iterate `startPtr` from 0 to n - 1. If `starts[startPtr] < ends[endPtr]`, increment rooms; else advance `endPtr`.
  - *Step 4:* Return `roomsNeeded`.
- **4.3 Alternative Approaches Analysis:**
  - Event Coordinate Compression with TreeMap / Dictionary: Collect events as `+1` (start) and `-1` (end). Walk keys in sorted order tracking prefix sum. O(N log N) but higher memory allocations.
- **4.4 Multi-Dimensional Complexity & Trade-Off Matrix:**

| Approach | Time Complexity | Auxiliary Space | Cache Locality | Streaming Friendly |
| :--- | :--- | :--- | :--- | :--- |
| **Chronological Sweep (Two Pointers)**| O(N log N) | O(N) (1D arrays) | Optimal (contiguous RAM) | No |
| **Min-Heap Allocator** | O(N log N) | O(N) (heap nodes) | Moderate | Yes (streaming) |
| **Event Map / Prefix Sum** | O(N log N) | O(N) (map entries) | Low | Yes |

### 5. Production C# & Python Implementations

#### C# (.NET 8/9)
```csharp
// ============================================================================
// ARCHITECTURE ANCHOR: Meeting Rooms II
// Primary: Chronological Sweep-Line with Two Pointers (O(N log N) Time, Optimal Cache)
// Secondary: Min-Heap Resource Allocator (O(N log N) Time, Streaming-Safe)
// Invariant: Peak concurrency equals rooms needed; start/end decoupling preserves correctness
// ============================================================================

public class Solution
{
    /// <summary>
    /// Computes minimum conference rooms using chronological sweep-line over decoupled start/end arrays.
    /// Delivers superior cache performance compared to heap-based allocation.
    /// </summary>
    public int MinMeetingRooms(int[][] intervals)
    {
        if (intervals == null || intervals.Length == 0)
        {
            return 0;
        }

        int n = intervals.Length;
        int[] startTimes = new int[n];
        int[] endTimes = new int[n];

        // Decouple interval pairs into independent temporal boundary arrays
        for (int i = 0; i < n; i++)
        {
            startTimes[i] = intervals[i][0];
            endTimes[i] = intervals[i][1];
        }

        // Sort both primitive arrays independently
        Array.Sort(startTimes);
        Array.Sort(endTimes);

        int roomsNeeded = 0;
        int endPtr = 0;

        // Invariant: Whenever a meeting starts before the earliest ending meeting finishes,
        // concurrency increases and a new room must be provisioned.
        for (int startPtr = 0; startPtr < n; startPtr++)
        {
            if (startTimes[startPtr] < endTimes[endPtr])
            {
                // Concurrency spike: Need a new room
                roomsNeeded++;
            }
            else
            {
                // An existing meeting finished; reuse its room and advance end pointer
                endPtr++;
            }
        }

        return roomsNeeded;
    }
}

public class SolutionHeap
{
    /// <summary>
    /// Simulates room allocation using a Min-Heap tracking active room checkout times.
    /// Natural model for online streaming room reservation systems.
    /// </summary>
    public int MinMeetingRooms(int[][] intervals)
    {
        if (intervals == null || intervals.Length == 0) return 0;

        // Sort meetings chronologically by start time
        Array.Sort(intervals, (a, b) => a[0].CompareTo(b[0]));

        // Min-heap tracking the earliest end time among all active rooms
        var minHeap = new PriorityQueue<int, int>();

        foreach (var meeting in intervals)
        {
            int start = meeting[0];
            int end = meeting[1];

            // Invariant Gate: If earliest meeting finished before current starts, reuse room
            if (minHeap.Count > 0 && start >= minHeap.Peek())
            {
                minHeap.Dequeue();
            }

            // Allocate or renew room with current meeting's end time
            minHeap.Enqueue(end, end);
        }

        // The remaining size of the heap represents the peak concurrent rooms required
        return minHeap.Count;
    }
}
```

#### Python (3.11+)
```python
import heapq
from typing import List


class Solution:
    """Computes minimum conference rooms via two-pointer chronological sweep."""

    def minMeetingRooms(self, intervals: List[List[int]]) -> int:
        if not intervals:
            return 0

        # Decouple start and end times so we can track events chronologically
        starts = sorted(interval[0] for interval in intervals)
        ends = sorted(interval[1] for interval in intervals)

        rooms_needed = 0
        end_ptr = 0

        for start in starts:
            # A meeting starts before the earliest ongoing meeting finishes -> need a new room
            if start < ends[end_ptr]:
                rooms_needed += 1
            else:
                # An earlier meeting has ended -> reuse its room
                end_ptr += 1

        return rooms_needed


class SolutionHeap:
    """Alternative streaming-friendly solution using a Min-Heap of end times."""

    def minMeetingRooms(self, intervals: List[List[int]]) -> int:
        if not intervals:
            return 0

        intervals.sort(key=lambda x: x[0])
        min_heap: List[int] = []  # Tracks end times of currently occupied rooms

        for start, end in intervals:
            # If the earliest-finishing room is free by `start`, reuse it
            if min_heap and start >= min_heap[0]:
                heapq.heappop(min_heap)
            heapq.heappush(min_heap, end)

        return len(min_heap)
```
