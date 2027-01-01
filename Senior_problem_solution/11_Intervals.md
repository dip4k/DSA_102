# Phase 11: Intervals

Interval problems look intimidating when pairs arrive in arbitrary order, because any two intervals might collide. The unifying trick across this entire chapter is simple: **establish a clean timeline ordering first**, so every decision only needs to look at the immediate frontier instead of scanning backward across the whole input.

> **Focus:** Interval Sorting, Contiguous Merging, Disjoint 3-Zone Sweeps, Earliest-Deadline Scheduling, and Concurrency Peak Tracking (Min-Heap vs. Chronological Event Sweep).  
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

Given an array `intervals` where each element is `[start_i, end_i]`, merge all overlapping intervals and return an array of non-overlapping intervals that cover the exact same ranges as the input. Touching endpoints such as `[1, 4]` and `[4, 5]` are considered overlapping and must be combined into `[1, 5]`.

The input array contains between `1` and `10^4` intervals, every interval has length `2`, and endpoints satisfy `0 <= start_i <= end_i <= 10^4`. In a senior interview, you should proactively call out four tricky cases before coding: fully subsumed intervals such as `[1, 10]` covering `[2, 5]`, identical start times with diverging end times such as `[1, 4]` and `[1, 8]`, zero-length point intervals such as `[1, 1]` touching `[1, 2]`, and whether the caller allows you to mutate the input array in place.

### 2. Summary & Sample Input / Output

Sort the intervals in ascending order by start time, then walk through them once while maintaining a single active interval. Whenever the incoming candidate starts on or before the active interval ends (`candidate.start <= active.end`), stretch the active end boundary to `max(active.end, candidate.end)`. Otherwise, seal the active interval into the output and start a fresh active interval with the candidate.

- **Sample 1:** `intervals = [[1, 3], [2, 6], [8, 10], [15, 18]]` produces `[[1, 6], [8, 10], [15, 18]]`.
- **Sample 2:** `intervals = [[1, 4], [4, 5]]` produces `[[1, 5]]` because touching endpoints merge.

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor

Think of a **rolling snowball moving forward across a 1D timeline**. By sorting intervals by start time, you guarantee that as time moves forward, no upcoming interval can ever appear behind where the snowball currently is. As the snowball rolls over each new interval `[start, end]`, there are only two possibilities. If the next interval begins inside or right on the edge of the snowball (`next.start <= active.end`), the snowball absorbs it and expands its far edge to `max(active.end, next.end)`. If the next interval begins in empty space past the snowball (`next.start > active.end`), the current snowball freezes permanently into the final answer, and you start a brand-new snowball at `next`.

#### 3.2 The Naive Bottleneck & Redundant Computation

In an unsorted array, any interval could potentially overlap with any other interval anywhere in the list. Discovering every connected cluster without sorting forces you to compare all pairs in `O(N^2)` time or build an explicit overlap graph for BFS, DFS, or Disjoint-Set Union.

Sorting by `start` time in `O(N log N)` time straightens out the timeline. Once the pairs are ordered left to right, each interval only needs to be checked against the single active interval directly behind it, collapsing the merge step from `O(N^2)` down to one clean `O(N)` pass.

#### 3.3 The Breakthrough Insight (Why Sorting Eliminates Backward Checks)

After sorting all intervals so that `start_i <= start_j` whenever `i < j`, you never have to look backward at already-sealed intervals. If the current candidate starts strictly after the active interval ends (`candidate.start > active.end`), then every interval that comes *later* in the sorted array also starts strictly after `active.end`. No future interval can ever reach back and touch `active`, so it is completely safe to lock `active` into the result list and move on.

#### 3.4 Decision Flow & State Partition

As the loop advances left to right, the timeline is always partitioned into three clean regions: settled merges that are permanently sealed in `result`, the single active expanding interval (`active`), and the unexplored intervals still ahead.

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

#### 3.5 State Transition Triggers & Decision Gates

Every iteration applies exactly one binary gate. If `candidate[0] <= active[1]`, the two intervals overlap (or touch at a shared boundary), so you widen the active interval with `active[1] = Math.Max(active[1], candidate[1])`. Using `max` rather than blindly assigning `candidate[1]` is what protects you when a shorter interval like `[2, 5]` sits completely inside `[1, 10]`. Otherwise, `candidate[0] > active[1]` means there is a real gap between them, so you commit the sealed active interval and advance `active` to `candidate`.

#### 3.6 Concrete Step-by-Step State Trace

Tracing `[[1, 3], [2, 6], [8, 10], [15, 18]]` (already sorted by start time) shows how each interval is either absorbed into the active snowball or triggers a flush.

| Step | Candidate Interval | Active Interval Before | Overlap Check (`s_next <= e_act`) | Updated Active Interval | Settled Result List |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Init | `[1, 3]` | `[1, 3]` | Baseline | `[1, 3]` | `[]` |
| 1 | `[2, 6]` | `[1, 3]` | `2 <= 3` (Overlap) | `[1, max(3, 6)] = [1, 6]` | `[]` |
| 2 | `[8, 10]` | `[1, 6]` | `8 > 6` (Disjoint) | Commit `[1, 6]`; New active: `[8, 10]` | `[[1, 6]]` |
| 3 | `[15, 18]` | `[8, 10]` | `15 > 10` (Disjoint) | Commit `[8, 10]`; New active: `[15, 18]` | `[[1, 6], [8, 10]]` |
| End | None | `[15, 18]` | Loop exit | Flush final active: `[15, 18]` | `[[1, 6], [8, 10], [15, 18]]` |

#### 3.7 What to Say Out Loud (45-Minute Interview Talk Track)

> "Without sorting, any interval could overlap with any other, which forces an `O(N^2)` pairwise check. If I sort by start time first, I can picture a snowball rolling left to right. Because every upcoming interval starts at or after the current one, I never have to look backward—if the next interval starts after my active end, nothing later can ever touch my active interval either, so I can safely seal it and start a new one. I will also ask whether touching endpoints like `[1, 4]` and `[4, 5]` should merge, and whether I should avoid mutating the caller's input array."

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria

The standard interview solution is **Sort + Dynamic List Sweep**, which copies intervals into a fresh result list so the caller's inner arrays stay intact. If memory overhead is tightly constrained and mutating the input is acceptable, **In-Place Output Compaction** reuses the sorted input array via a `writeIndex` cursor and drops auxiliary memory to `O(1)` (ignoring sort stack overhead and the final returned slice).

#### 4.2 Step-by-Step Natural Progression Flow

Start by guarding empty or single-interval inputs so they return immediately. Next, sort the intervals in ascending order by start time (leaving original inner arrays untouched in the non-mutating version). Seed the active interval with the first element, then scan from index `1` to `N - 1`. On each step, either expand `active.end` with `max` on overlap or seal `active` and start a new one when a gap appears. Finally, return the collected result array.

#### 4.3 Alternative Approaches Analysis

Modeling intervals as graph vertices with edges between overlapping pairs works conceptually, because each merged interval corresponds to a connected component. However, constructing that graph requires checking all pairs in `O(N^2)` time and up to `O(N^2)` space, which is strictly worse than sorting by start time.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Approach | Time (Best/Avg/Worst) | Aux Space | Output Space | Mutates Input | Cache Locality |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Sort + List Sweep (Cloned)** | `O(N log N)` | `O(N)` (list + copy) | `O(N)` | No (clones outer & inner arrays) | High |
| **In-Place Compaction** | `O(N log N)` | `O(1)` (plus sort stack) | `O(N)` | Yes (mutates input) | Optimal |
| **Graph DSU / BFS** | `O(N^2)` | `O(N^2)` | `O(N)` | No | Poor |

### 5. Production C# & Python Implementations

#### C# (.NET 8/9)
```csharp
// ============================================================================
// ARCHITECTURE ANCHOR: Merge Intervals
// Primary: Sort by Start Time + Non-Mutating Single-Pass Sweep (O(N log N) Time)
// Secondary: In-Place Array Compaction (O(N log N) Time, O(1) Extra Space)
// Why it works: Sorted start times ensure the active interval can only overlap
//               with intervals directly ahead, eliminating all backward checks.
// ============================================================================

public class Solution
{
    /// <summary>
    /// Merges overlapping intervals without mutating the caller's input array
    /// or inner [start, end] pairs.
    /// </summary>
    public int[][] Merge(int[][] intervals)
    {
        // Boundary guard: null, empty, or single-interval inputs need no merging
        if (intervals == null || intervals.Length <= 1)
        {
            return intervals ?? Array.Empty<int[]>();
        }

        // Shallow-copy outer array so sorting does not reorder caller's input
        int[][] sorted = new int[intervals.Length][];
        Array.Copy(intervals, sorted, intervals.Length);

        // Sort ascending by start time.
        // Identical start times (e.g., [1, 4] and [1, 8]) become adjacent;
        // tie-breaking by end time is unnecessary because max() keeps the wider end.
        Array.Sort(sorted, (a, b) => a[0].CompareTo(b[0]));

        var result = new List<int[]>(sorted.Length);
        // Clone the first pair so later end-boundary updates do not mutate caller data
        int[] activeInterval = new int[] { sorted[0][0], sorted[0][1] };
        result.Add(activeInterval);

        for (int i = 1; i < sorted.Length; i++)
        {
            int[] current = sorted[i];

            // Overlap check uses <= so touching endpoints like [1, 4] and [4, 5] merge.
            // Zero-length point intervals like [1, 1] and [1, 2] also merge cleanly.
            if (current[0] <= activeInterval[1])
            {
                // Math.Max defends against fully subsumed intervals such as [1, 10] and [2, 5]
                activeInterval[1] = Math.Max(activeInterval[1], current[1]);
            }
            else
            {
                // Gap found: no future interval can start <= activeInterval[1],
                // so activeInterval is permanently sealed. Start a new cloned active range.
                activeInterval = new int[] { current[0], current[1] };
                result.Add(activeInterval);
            }
        }

        return result.ToArray();
    }
}

public class SolutionInPlace
{
    /// <summary>
    /// Merges intervals in place by overwriting the sorted input array via writeIndex.
    /// Trade-off: Saves allocation overhead (O(1) extra space) but mutates caller input.
    /// </summary>
    public int[][] Merge(int[][] intervals)
    {
        if (intervals == null || intervals.Length <= 1)
        {
            return intervals ?? Array.Empty<int[]>();
        }

        // Mutates outer array order; safe only when caller permits destructive updates
        Array.Sort(intervals, (a, b) => a[0].CompareTo(b[0]));

        // writeIndex always points to the latest active merged interval
        int writeIndex = 0;

        for (int i = 1; i < intervals.Length; i++)
        {
            // Merge overlapping or touching endpoints ([1, 4] with [4, 5])
            if (intervals[i][0] <= intervals[writeIndex][1])
            {
                // Preserve the farther endpoint when one interval subsumes another
                intervals[writeIndex][1] = Math.Max(intervals[writeIndex][1], intervals[i][1]);
            }
            else
            {
                // Disjoint gap: advance write cursor and adopt the new interval reference
                writeIndex++;
                intervals[writeIndex] = intervals[i];
            }
        }

        // Copy only the compacted prefix into the exact-sized result array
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
    """Merges overlapping intervals in O(N log N) time without mutating caller input."""

    def merge(self, intervals: List[List[int]]) -> List[List[int]]:
        # Boundary guard: empty or single-interval inputs require no merging
        if not intervals or len(intervals) <= 1:
            return [iv[:] for iv in intervals] if intervals else []

        # Build a sorted copy so we neither reorder nor mutate the caller's list.
        # Sorting by start time puts identical starts (e.g., [1, 4] and [1, 8]) side by side
        # and guarantees no later interval can ever reach back behind merged[-1].
        sorted_intervals = sorted(intervals, key=lambda x: x[0])

        # Copy the first inner pair so expanding merged[-1][1] leaves caller data untouched
        merged: List[List[int]] = [sorted_intervals[0][:]]

        for start, end in sorted_intervals[1:]:
            # Use <= so touching endpoints like [1, 4] and [4, 5] merge into [1, 5]
            if start <= merged[-1][1]:
                # max() preserves the outer boundary when a shorter interval is fully subsumed
                # (e.g., [1, 10] absorbing [2, 5])
                merged[-1][1] = max(merged[-1][1], end)
            else:
                # Strict gap: merged[-1] is permanently sealed; start a new active interval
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

Given an array `intervals` of non-overlapping intervals sorted in ascending order by `start_i`, insert `newInterval = [start, end]` so that the resulting list stays sorted and free of overlaps. Merge any existing intervals that collide with `newInterval`, including intervals that only share a boundary endpoint.

The existing array has between `0` and `10^4` intervals, each pair has length `2`, and endpoints satisfy `0 <= start_i <= end_i <= 10^5`. Key edge cases to verify during your dry run include an empty input array (which must return `[newInterval]`), a `newInterval` that falls completely before the head or completely after the tail, touching endpoints like `[1, 4]` and `[4, 5]`, and a massive `newInterval` that swallows every existing interval into one range.

### 2. Summary & Sample Input / Output

Because the input is already sorted and disjoint, you can sweep through the timeline in three sequential phases: copy every interval strictly to the left of `newInterval`, melt every overlapping interval into `newInterval`, and then append every remaining interval strictly to the right.

- **Sample 1:** `intervals = [[1, 3], [6, 9]]`, `newInterval = [2, 5]` produces `[[1, 5], [6, 9]]`.
- **Sample 2:** `intervals = [[1, 2], [3, 5], [6, 7], [8, 10], [12, 16]]`, `newInterval = [4, 8]` produces `[[1, 2], [3, 10], [12, 16]]`.

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor

Picture dropping `newInterval` onto an already-sorted timeline like a **3-zone map**. To the west (Zone 1) lie intervals that finish completely before `newInterval` even begins (`end_i < new.start`); they cannot possibly collide, so you copy them straight through. In the center (Zone 2) lies the collision zone, where every interval starts on or before the expanding `new.end` (`start_i <= new.end`); each one melts into `newInterval` by widening its boundaries to `[min(new.start, start_i), max(new.end, end_i)]`. To the east (Zone 3) lie intervals that start strictly after the melted `newInterval` ends (`start_i > new.end`); you simply copy the rest untouched.

#### 3.2 The Naive Bottleneck & Redundant Computation

Appending `newInterval` to the end and calling a general sort followed by Merge Intervals works, but it costs `O(N log N)` time and throws away the biggest gift in the problem statement: the input is already sorted and non-overlapping. A three-phase linear sweep honors that precondition and finishes in guaranteed `O(N)` time with zero sorting.

#### 3.3 The Breakthrough Insight (Why the Three Zones Never Interleave)

Because the existing intervals are sorted in ascending order and do not overlap, their start and end times move monotonically forward. Once you leave Zone 1 (you meet an interval whose end is `>= new.start`), no later interval can ever drop back into Zone 1. Similarly, once you leave Zone 2 (you meet an interval whose start is `> new.end`), every remaining interval starts even later, so no future overlap is possible. That strict ordering lets three simple `while` loops handle every single edge case without tangled `if/else` flags.

#### 3.4 Decision Flow & 3-Zone Partition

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

#### 3.5 State Transition Triggers & Decision Gates

The cursor `i` moves strictly forward from `0` to `n` across three consecutive loops. Zone 1 advances while `i < n && intervals[i][1] < newStart`. Zone 2 advances while `i < n && intervals[i][0] <= newEnd`, folding each overlapping interval into `[newStart, newEnd]`, and commits the merged interval right after the loop exits (even if Zone 2 ran zero times, which cleanly inserts a disjoint `newInterval` in the exact right slot). Zone 3 copies every remaining element while `i < n`.

#### 3.6 Concrete Step-by-Step State Trace

Tracing `intervals = [[1, 2], [3, 5], [6, 7], [8, 10], [12, 16]]` with `newInterval = [4, 8]` shows how the three phases hand off cleanly at index `1` and index `4`.

| Phase | Index `i` | Current `intervals[i]` | Condition Evaluated | Action Taken | `[newStart, newEnd]` | Result Buffer |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Phase 1 | 0 | `[1, 2]` | `2 < 4` (True) | Add `[1, 2]` | `[4, 8]` | `[[1, 2]]` |
| Phase 1 | 1 | `[3, 5]` | `5 < 4` (False) | Exit Phase 1 | `[4, 8]` | `[[1, 2]]` |
| Phase 2 | 1 | `[3, 5]` | `3 <= 8` (True) | Melt: `min(4, 3), max(8, 5)` | `[3, 8]` | `[[1, 2]]` |
| Phase 2 | 2 | `[6, 7]` | `6 <= 8` (True) | Melt: `min(3, 6), max(8, 7)` | `[3, 8]` | `[[1, 2]]` |
| Phase 2 | 3 | `[8, 10]` | `8 <= 8` (True) | Melt: `min(3, 8), max(8, 10)` | `[3, 10]` | `[[1, 2]]` |
| Phase 2 | 4 | `[12, 16]` | `12 <= 10` (False) | Exit Phase 2; Commit melted | `[3, 10]` | `[[1, 2], [3, 10]]` |
| Phase 3 | 4 | `[12, 16]` | In bounds | Add `[12, 16]` | Done | `[[1, 2], [3, 10], [12, 16]]` |

#### 3.7 What to Say Out Loud (45-Minute Interview Talk Track)

> "Because the input is already sorted and non-overlapping, I want to avoid re-sorting in `O(N log N)`. Instead, I can split the array into three clean regions with a single index cursor. First, anything ending strictly before `newInterval` starts goes straight into the result. Second, anything starting on or before `newInterval`'s end overlaps with it, so I merge all of them into one running interval and commit it once that zone ends. Third, every remaining interval starts strictly after my merged range, so I copy the rest straight through in `O(N)` total time."

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria

The **Three-Phase Linear Sweep** is the cleanest and fastest approach in practice because it runs in one straight `O(N)` pass with almost no branching mistakes. You can use binary search to locate the boundaries of Zone 2 in `O(log N)` time, but building and copying the new output array still costs `O(N)` time, so binary search adds complexity without improving asymptotic runtime unless you are only counting overlaps rather than returning the merged array.

#### 4.2 Step-by-Step Natural Progression Flow

First, handle an empty `intervals` array by returning a single-element array containing a copy of `newInterval`. Next, initialize local `newStart` and `newEnd` variables so the caller's `newInterval` array is never mutated, and set `i = 0`. Run the Zone 1 loop for strictly left intervals, the Zone 2 loop for overlapping intervals (followed by committing `[newStart, newEnd]`), and the Zone 3 loop for strictly right intervals. Return the result array.

#### 4.3 Alternative Approaches Analysis

Appending `newInterval` and delegating to Merge Intervals reuses existing code, which is handy if you want a quick sanity check, but it degrades runtime from `O(N)` to `O(N log N)` and misses the whole point of the sorted, disjoint precondition.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Approach | Time Complexity | Auxiliary Space | Output Space | Precondition Exploitation |
| :--- | :--- | :--- | :--- | :--- |
| **Three-Phase Linear Sweep** | `O(N)` | `O(1)` extra | `O(N)` | Full (Exploits sorted & disjoint) |
| **Binary Search + Slice** | `O(log N + N)` | `O(1)` extra | `O(N)` | Full |
| **Append & Re-Sort** | `O(N log N)` | `O(N)` | `O(N)` | None (Discards sorted guarantee) |

### 5. Production C# & Python Implementations

#### C# (.NET 8/9)
```csharp
// ============================================================================
// ARCHITECTURE ANCHOR: Insert Interval
// Primary: Three-Phase Linear Sweep (O(N) Time, O(1) Extra Space)
// Why it works: Pre-sorted disjoint input splits cleanly into 3 non-interleaving zones:
//   Zone 1: curr.end < newStart   (Strictly left, untouched)
//   Zone 2: curr.start <= newEnd  (Overlapping or touching, melted together)
//   Zone 3: curr.start > newEnd   (Strictly right, untouched)
// ============================================================================

public class Solution
{
    /// <summary>
    /// Inserts newInterval into sorted non-overlapping intervals in O(N) time
    /// without mutating either the caller's intervals or newInterval array.
    /// </summary>
    public int[][] Insert(int[][] intervals, int[] newInterval)
    {
        ArgumentNullException.ThrowIfNull(newInterval);

        // Work with local scalars so we never mutate the caller's newInterval array
        int newStart = newInterval[0];
        int newEnd = newInterval[1];

        // Edge case: empty input returns a fresh copy of newInterval
        if (intervals == null || intervals.Length == 0)
        {
            return new int[][] { new int[] { newStart, newEnd } };
        }

        // Pre-allocate worst-case capacity (no merges -> N + 1 intervals)
        var result = new List<int[]>(intervals.Length + 1);
        int i = 0;
        int n = intervals.Length;

        // Zone 1 (Strictly Left): Copy every interval ending before newStart.
        // Using strict < ensures touching endpoints (e.g., [1, 4] and [4, 5]) fall into Zone 2.
        while (i < n && intervals[i][1] < newStart)
        {
            result.Add(new int[] { intervals[i][0], intervals[i][1] });
            i++;
        }

        // Zone 2 (Overlap & Touching): Merge every interval starting on or before newEnd.
        // Handles identical start times, fully subsumed intervals, and swallowing all inputs.
        while (i < n && intervals[i][0] <= newEnd)
        {
            newStart = Math.Min(newStart, intervals[i][0]);
            newEnd = Math.Max(newEnd, intervals[i][1]);
            i++;
        }
        // Always commit [newStart, newEnd], even if Zone 2 executed zero times
        result.Add(new int[] { newStart, newEnd });

        // Zone 3 (Strictly Right): All remaining intervals start strictly after newEnd
        while (i < n)
        {
            result.Add(new int[] { intervals[i][0], intervals[i][1] });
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
        # Track local scalars so we never mutate the caller's newInterval list
        new_start, new_end = newInterval[0], newInterval[1]

        # Zone 1: Copy intervals that end strictly before new_start.
        # Strict < guarantees touching endpoints (e.g., [1, 4] and [4, 5]) enter Zone 2.
        while i < n and intervals[i][1] < new_start:
            result.append(intervals[i][:])
            i += 1

        # Zone 2: Merge all overlapping or touching intervals into [new_start, new_end].
        # Also handles full subsumption and identical start times safely via min/max.
        while i < n and intervals[i][0] <= new_end:
            new_start = min(new_start, intervals[i][0])
            new_end = max(new_end, intervals[i][1])
            i += 1
        # Commit once here so a completely disjoint newInterval is still inserted in order
        result.append([new_start, new_end])

        # Zone 3: Append every remaining interval strictly to the right
        while i < n:
            result.append(intervals[i][:])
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

Given an array `intervals` where each element is `[start_i, end_i]`, return the minimum number of intervals you must remove so the remaining intervals do not overlap. Unlike Merge Intervals, intervals that touch at a single endpoint—such as `[1, 2]` and `[2, 3]`—are considered **non-overlapping**, so both can be kept.

The input has between `1` and `10^5` intervals, each pair has length `2`, and endpoints satisfy `-5 * 10^4 <= start_i < end_i <= 5 * 10^4`. Watch out for three classic edge cases: touching endpoints `[1, 2]` and `[2, 3]` (zero removals), identical duplicate intervals `[1, 2]` and `[1, 2]` (must remove one), and long outer intervals such as `[1, 100]` covering `[2, 3]`, `[3, 4]`, and `[4, 5]` (remove the single long interval to keep three short ones).

### 2. Summary & Sample Input / Output

Removing the fewest possible intervals is the exact flip side of **keeping the most possible non-overlapping intervals**. Sort by earliest end time, keep the first interval, and greedily accept every subsequent interval whose start time is at or after the last kept interval's end time. Count every skipped conflict as a removal.

- **Sample 1:** `intervals = [[1, 2], [2, 3], [3, 4], [1, 3]]` produces `1` (remove `[1, 3]`).
- **Sample 2:** `intervals = [[1, 2], [1, 2], [1, 2]]` produces `2`.

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor

Imagine you manage a single **conference hall** and want to fit as many events into one day as humanly possible. When multiple events compete for the room, which one should you book first? Always the event that **finishes earliest**. Finishing early frees up the room sooner, leaving the largest possible chunk of the day open for future events. Booking an event that drags on longer can only shrink your remaining options.

#### 3.2 The Naive Bottleneck & Redundant Computation

Checking every subset of intervals via backtracking takes exponential `O(2^N)` time, which immediately times out for `N = 10^5`. Treating it as a Longest Increasing Subsequence style Dynamic Programming problem improves things to `O(N^2)`, but that is still too slow for large inputs. The greedy earliest-finish choice finds the exact same optimal count in a single linear scan right after sorting in `O(N log N)`.

#### 3.3 The Breakthrough Insight (Why Earliest Finish Always Wins)

Suppose two overlapping intervals fight for the same time slot: one ends at `t = 3` and the other ends at `t = 10`. Keeping the one ending at `t = 3` leaves the entire timeline from `3` onward available, while keeping the one ending at `10` blocks everything between `3` and `10`. Because the earlier finish strictly preserves a superset of future choices, sorting by **end time** and dropping any later-finishing conflict is always safe and globally optimal.

#### 3.4 Decision Flow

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

#### 3.5 State Transition Triggers & Decision Gates

Maintain `prevEnd` as the finish time of the most recently accepted interval. On each candidate, if `intervals[i][0] >= prevEnd`, there is no overlap (touching boundaries are allowed), so you keep the interval and advance `prevEnd = intervals[i][1]`. Otherwise, the candidate starts before `prevEnd`, which means it overlaps a kept interval that already finishes at or earlier; you discard the candidate and increment `removals`.

#### 3.6 Concrete Step-by-Step State Trace

Sorting `[[1, 2], [2, 3], [3, 4], [1, 3]]` by end time produces `[1, 2], [2, 3], [1, 3], [3, 4]`. Walking through the sorted list reveals the single conflict immediately.

| Step | Candidate Interval | `prevEnd` Before | Check (`start >= prevEnd`) | Action | `prevEnd` After | Total Removals |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Init | `[1, 2]` | `-infinity` | Baseline | Accept | `2` | `0` |
| 1 | `[2, 3]` | `2` | `2 >= 2` (Pass) | Accept | `3` | `0` |
| 2 | `[1, 3]` | `3` | `1 < 3` (Conflict) | Remove | `3` | `1` |
| 3 | `[3, 4]` | `3` | `3 >= 3` (Pass) | Accept | `4` | `1` |

#### 3.7 What to Say Out Loud (45-Minute Interview Talk Track)

> "Minimizing the intervals I remove is the same as maximizing the non-overlapping intervals I keep. That is the classic conference-hall scheduling problem: between any two conflicting meetings, I always want to keep the one that ends earliest because it leaves the most room for later meetings. If I sort by end time, I only need one pass with a `prevEnd` tracker—any interval starting at or after `prevEnd` fits, and any interval starting before `prevEnd` must finish later (or tie), so I safely drop it and increment my removal count."

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria

**Greedy Sort by End Time** is the cleanest choice because its decision rule is effortless to explain and verify: keep the first interval, then keep every later interval starting at or after `prevEnd`. **Greedy Sort by Start Time** is an equally fast `O(N log N)` alternative, though when two intervals collide you must explicitly retain whichever ends earlier via `prevEnd = Math.Min(prevEnd, current[1])`.

#### 4.2 Step-by-Step Natural Progression Flow

Start with a boundary guard returning `0` for null, empty, or single-interval inputs. Sort the intervals ascending by end time (or on a shallow copy if you want to keep the caller's array untouched). Initialize `prevEnd` to the first interval's end time and `removals` to `0`. Scan from index `1` onward, advancing `prevEnd` when `start >= prevEnd` and incrementing `removals` on overlap. Return `removals`.

#### 4.3 Alternative Approaches Analysis

Sorting by start time works by noticing that on a conflict (`current.start < prevEnd`), eliminating the interval with the larger end time preserves more room ahead. Dynamic Programming computes the maximum chain of compatible intervals and subtracts from `N`, but requires `O(N^2)` time and `O(N)` memory.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Approach | Time Complexity | Aux Space | Code Complexity |
| :--- | :--- | :--- | :--- |
| **Greedy Sort by End Time** | `O(N log N)` | `O(1)` in-place or `O(N)` non-mutating copy | Minimal |
| **Greedy Sort by Start Time** | `O(N log N)` | `O(1)` in-place or `O(N)` non-mutating copy | Requires `Math.Min` on conflict |
| **Dynamic Programming (LIS)** | `O(N^2)` | `O(N)` | High |

### 5. Production C# & Python Implementations

#### C# (.NET 8/9)
```csharp
// ============================================================================
// ARCHITECTURE ANCHOR: Non-overlapping Intervals
// Primary: Greedy Earliest Finish Time (O(N log N) Time, O(N) non-mutating copy)
// Secondary: Greedy Sort by Start Time with Minimum End Pruning
// Why it works: Keeping the interval that finishes earliest always leaves the
//               widest remaining timeline for future non-overlapping choices.
// ============================================================================

public class Solution
{
    /// <summary>
    /// Computes minimum removals by sorting ascending by END time.
    /// Clones the outer array so the caller's input order is preserved.
    /// </summary>
    public int EraseOverlapIntervals(int[][] intervals)
    {
        if (intervals == null || intervals.Length <= 1)
        {
            return 0;
        }

        // Shallow copy avoids mutating the caller's outer array order
        int[][] sorted = new int[intervals.Length][];
        Array.Copy(intervals, sorted, intervals.Length);

        // Sort ascending by END time so earliest-finishing intervals are tried first
        Array.Sort(sorted, (a, b) => a[1].CompareTo(b[1]));

        int removals = 0;
        // The first interval finishes earliest, so keeping it is always optimal
        int prevEnd = sorted[0][1];

        for (int i = 1; i < sorted.Length; i++)
        {
            // Non-overlap check uses >= because touching endpoints (e.g., [1, 2] and [2, 3])
            // do NOT count as overlapping in this problem.
            if (sorted[i][0] >= prevEnd)
            {
                // Safe to keep: advance our occupied horizon
                prevEnd = sorted[i][1];
            }
            else
            {
                // Overlap (including duplicates like [1, 2] and [1, 2], or subsuming ranges
                // like [1, 100] appearing after [2, 3]): current finishes at or after prevEnd,
                // so discarding current leaves the most space for future intervals.
                removals++;
            }
        }

        return removals;
    }
}

public class SolutionSortByStart
{
    /// <summary>
    /// Alternative greedy approach sorting by start time (mutates outer array order for O(1) extra space).
    /// On collision, explicitly retains whichever interval finishes earlier.
    /// </summary>
    public int EraseOverlapIntervals(int[][] intervals)
    {
        if (intervals == null || intervals.Length <= 1)
        {
            return 0;
        }

        // Sorting by start time places identical starts (e.g., [1, 2] and [1, 100]) adjacent
        Array.Sort(intervals, (a, b) => a[0].CompareTo(b[0]));

        int removals = 0;
        int prevEnd = intervals[0][1];

        for (int i = 1; i < intervals.Length; i++)
        {
            // Strict < means touching endpoints ([1, 2] and [2, 3]) do not conflict
            if (intervals[i][0] < prevEnd)
            {
                // Conflict: remove one interval and keep the smaller end boundary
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

        # sorted() leaves the caller's list order intact.
        # Ordering by end time guarantees we always keep the interval freeing the timeline earliest.
        sorted_intervals = sorted(intervals, key=lambda x: x[1])

        removals = 0
        prev_end = sorted_intervals[0][1]

        for start, end in sorted_intervals[1:]:
            # Use >= because touching endpoints like [1, 2] and [2, 3] are non-overlapping
            if start >= prev_end:
                prev_end = end
            else:
                # Overlap (including duplicate [1, 2] or long outer interval [1, 100]):
                # drop the current interval since its end is >= prev_end
                removals += 1

        return removals


class SolutionSortByStart:
    """Alternative greedy approach sorting by start time and pruning the farther end on overlap."""

    def eraseOverlapIntervals(self, intervals: List[List[int]]) -> int:
        if not intervals or len(intervals) <= 1:
            return 0

        sorted_intervals = sorted(intervals, key=lambda x: x[0])
        removals = 0
        prev_end = sorted_intervals[0][1]

        for start, end in sorted_intervals[1:]:
            if start < prev_end:
                # Must drop one interval; keep the smaller end time to protect future space
                removals += 1
                prev_end = min(prev_end, end)
            else:
                prev_end = end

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

Given an array of meeting time intervals `intervals` where each element is `[start_i, end_i]`, return the minimum number of conference rooms required so every meeting can run without conflict. That count is identical to the **peak number of meetings running concurrently** at any instant on the timeline.

The input has between `1` and `10^4` meetings, with `0 <= start_i < end_i <= 10^6`. Be ready to discuss three key boundary conditions: back-to-back meetings that touch at endpoints (such as `[0, 10]` and `[10, 20]`) can share the same room immediately, completely disjoint meetings require only `1` room regardless of `N`, and `N` completely overlapping or identical meetings require `N` rooms.

### 2. Summary & Sample Input / Output

You can measure peak concurrency in two equally clean `O(N log N)` ways: track active room checkout times in a **Min-Heap**, or decouple all start times and end times into two sorted arrays and sweep across them with **two pointers**.

- **Sample 1:** `intervals = [[0, 30], [5, 10], [15, 20]]` produces `2`.
- **Sample 2:** `intervals = [[7, 10], [2, 4]]` produces `1`.

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor

Two everyday analogies capture the two classic solutions. For the **Min-Heap**, picture a hotel manager assigning room keys: whenever a new guest checks in, glance at the room whose current guest checks out earliest (the top of the min-heap). If the new guest arrives at or after that checkout time, recycle that exact key; otherwise, open a brand-new room.

For the **Chronological Sweep-Line**, picture an airport turnstile counting people in a building. Every meeting start pushes one person in (`+1`), and every meeting end lets one person leave (`-1`). Because you only care about the peak headcount, you can separate the entry times and exit times into two sorted timelines and walk them together.

#### 3.2 The Naive Bottleneck & Redundant Computation

Checking how many other intervals overlap each interval by brute force costs `O(N^2)` time. Sorting the start and end events drops the work to `O(N log N)` for sorting plus a single `O(N)` pass—with zero dynamic heap overhead if you choose the two-pointer array sweep.

#### 3.3 The Breakthrough Insight (Why Decoupling Start & End Times Works)

A conference room has no memory of *which* specific meeting just vacated it; it only cares whether *any* ongoing meeting has already ended before the next meeting begins. That insight lets you split the intervals into two completely independent sorted arrays: `starts` and `ends`. Whenever `starts[startPtr] < ends[endPtr]`, the next meeting starts before the earliest ongoing meeting wraps up, so no room is free and you must allocate one (`roomsNeeded++`). Otherwise, an existing meeting has finished, so you advance `endPtr` and reuse that freed room without raising the peak count.

#### 3.4 Decision Flow (Chronological Sweep-Line)

```mermaid
flowchart TD
    A["📦 Sort startTimes & endTimes"] --> B["🔍 Compare starts[s] vs ends[e]"]
    B --> C{"starts[s] &lt; ends[e]?"}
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

#### 3.5 State Transition Triggers & Decision Gates

As `startPtr` marches forward through every meeting start from `0` to `n - 1`, compare `startTimes[startPtr]` against `endTimes[endPtr]`. If `startTimes[startPtr] < endTimes[endPtr]`, increment `roomsNeeded` because no room has freed up yet. Otherwise (`startTimes[startPtr] >= endTimes[endPtr]`), at least one room has cleared—including the exact boundary case where one meeting ends at `10` and the next starts at `10`—so increment `endPtr` to reuse that room and keep `roomsNeeded` steady.

#### 3.6 Concrete Step-by-Step State Trace

Tracing `[[0, 30], [5, 10], [15, 20]]` gives `starts = [0, 5, 15]` and `ends = [10, 20, 30]`. Because the `for` loop advances `startPtr` on every iteration, all three meetings are processed in three clean steps.

| Step | `startPtr` | `endPtr` | `starts[startPtr]` | `ends[endPtr]` | Check (`s < e`) | Action Taken | `roomsNeeded` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `0` | `0` | `0` | `10` | `0 < 10` (True) | No meeting ended yet -> Allocate room | `1` |
| 2 | `1` | `0` | `5` | `10` | `5 < 10` (True) | Still before first end -> Allocate room | `2` |
| 3 | `2` | `0` | `15` | `10` | `15 < 10` (False) | Meeting ending at `10` finished -> Reuse room (`endPtr++`) | `2` |
| End | `3` | `1` | Done | `20` | Loop exit | Return peak room count | `2` |

#### 3.7 What to Say Out Loud (45-Minute Interview Talk Track)

> "Finding the minimum number of conference rooms is the same as finding the peak number of meetings happening at the same time. I have two `O(N log N)` options. A min-heap of active end times is very natural because when a meeting starts, I just check whether the earliest-ending room is free and reuse it if so. Even cleaner for memory locality, I can split start times and end times into two sorted arrays and sweep them with two pointers—if the next meeting starts before the earliest ongoing meeting ends, I need another room; otherwise, I reuse the freed room and move the end pointer forward."

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria

Choose the **Chronological Sweep-Line (Two Pointers)** when raw speed and cache locality matter, because sorting two flat primitive arrays avoids per-element heap operations and never mutates the caller's `intervals` array. Choose the **Min-Heap Room Allocator** when the interviewer asks follow-ups about *which* specific room ID to assign or how to handle a live stream of bookings arriving in real time.

#### 4.2 Step-by-Step Natural Progression Flow

Start with a guard returning `0` when the input is null or empty. For the two-pointer sweep, extract `startTimes` and `endTimes` into separate length-`N` arrays and sort both ascending. Loop `startPtr` from `0` to `N - 1`: if `startTimes[startPtr] < endTimes[endPtr]`, increment `roomsNeeded`; otherwise, increment `endPtr`. Return `roomsNeeded`.

#### 4.3 Alternative Approaches Analysis

You can also collect event deltas (`+1` at start, `-1` at end) inside a sorted map and track the maximum running prefix sum. It runs in `O(N log N)` time as well, though hash/tree map entries allocate more memory than flat arrays and require careful tie-breaking so `-1` events execute before `+1` events at identical timestamps.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Approach | Time Complexity | Auxiliary Space | Cache Locality | Streaming Friendly |
| :--- | :--- | :--- | :--- | :--- |
| **Chronological Sweep (Two Pointers)** | `O(N log N)` | `O(N)` (2 flat arrays, non-mutating) | Optimal (contiguous RAM) | No |
| **Min-Heap Allocator** | `O(N log N)` | `O(N)` (heap + optional copy) | Moderate | Yes (streaming) |
| **Event Map / Prefix Sum** | `O(N log N)` | `O(N)` (map entries) | Low | Yes |

### 5. Production C# & Python Implementations

#### C# (.NET 8/9)
```csharp
// ============================================================================
// ARCHITECTURE ANCHOR: Meeting Rooms II
// Primary: Chronological Sweep-Line with Two Pointers (O(N log N), Non-Mutating)
// Secondary: Min-Heap Resource Allocator (O(N log N), Streaming-Friendly)
// Why it works: Rooms do not care which meeting just vacated them—only whether
//               the earliest ongoing meeting has finished before the next starts.
// ============================================================================

public class Solution
{
    /// <summary>
    /// Computes minimum conference rooms using decoupled sorted start/end arrays.
    /// Does not mutate the caller's input array and offers optimal cache locality.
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

        // Decouple pairs into independent flat arrays (leaves caller input untouched)
        for (int i = 0; i < n; i++)
        {
            startTimes[i] = intervals[i][0];
            endTimes[i] = intervals[i][1];
        }

        Array.Sort(startTimes);
        Array.Sort(endTimes);

        int roomsNeeded = 0;
        int endPtr = 0;

        for (int startPtr = 0; startPtr < n; startPtr++)
        {
            // Strict < is critical:
            // - Touching endpoints (e.g., [0, 10] and [10, 20]): 10 < 10 is false, so room is reused.
            // - Identical start times (e.g., [5, 10] and [5, 20]): both evaluate true, needing 2 rooms.
            if (startTimes[startPtr] < endTimes[endPtr])
            {
                roomsNeeded++;
            }
            else
            {
                // Earliest ending meeting has cleared; reuse its room for this meeting
                endPtr++;
            }
        }

        return roomsNeeded;
    }
}

public class SolutionHeap
{
    /// <summary>
    /// Simulates room allocation using a Min-Heap of active room end times.
    /// Preferred when extending the problem to return assigned room IDs or handle streams.
    /// </summary>
    public int MinMeetingRooms(int[][] intervals)
    {
        if (intervals == null || intervals.Length == 0)
        {
            return 0;
        }

        // Shallow copy before sorting so caller input order is not mutated
        int[][] sorted = new int[intervals.Length][];
        Array.Copy(intervals, sorted, intervals.Length);
        Array.Sort(sorted, (a, b) => a[0].CompareTo(b[0]));

        // Min-heap tracks the earliest checkout time among all occupied rooms.
        // Handles subsumed meetings like [0, 30] and [5, 10] naturally because 10 surfaces first.
        var minHeap = new PriorityQueue<int, int>();

        foreach (var meeting in sorted)
        {
            int start = meeting[0];
            int end = meeting[1];

            // Use >= so touching endpoints ([0, 10] followed by [10, 20]) reuse the freed room
            if (minHeap.Count > 0 && start >= minHeap.Peek())
            {
                minHeap.Dequeue();
            }

            // Enqueue the new end time for either the reused room or a newly opened room
            minHeap.Enqueue(end, end);
        }

        // Heap size never shrinks below the peak concurrency reached so far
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

        # Decouple start and end times into separate sorted lists (non-mutating)
        starts = sorted(interval[0] for interval in intervals)
        ends = sorted(interval[1] for interval in intervals)

        rooms_needed = 0
        end_ptr = 0

        for start in starts:
            # Strict < allows touching meetings ([0, 10] and [10, 20]) to share a room,
            # while identical start times allocate separate rooms as expected.
            if start < ends[end_ptr]:
                rooms_needed += 1
            else:
                # At least one meeting has finished; reuse its room and advance end_ptr
                end_ptr += 1

        return rooms_needed


class SolutionHeap:
    """Streaming-friendly alternative using a Min-Heap of occupied room end times."""

    def minMeetingRooms(self, intervals: List[List[int]]) -> int:
        if not intervals:
            return 0

        # Sort a copy by start time so caller input is preserved
        sorted_intervals = sorted(intervals, key=lambda x: x[0])
        min_heap: List[int] = []

        for start, end in sorted_intervals:
            # Use >= so a room ending exactly at `start` is immediately reusable.
            # Subsumed meetings ([0, 30] and [5, 10]) pop 10 first, freeing that room accurately.
            if min_heap and start >= min_heap[0]:
                heapq.heappop(min_heap)
            heapq.heappush(min_heap, end)

        return len(min_heap)
```
