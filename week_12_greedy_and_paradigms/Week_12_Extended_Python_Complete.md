# Week 12 Extended Python Complete v13

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 C# Companion](Week_12_Extended_CSharp_Complete.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
>
> 💡 **Instructor Note:** *This Python (3.11+) companion guide provides type-hinted reference implementations, edge-case guards, worked greedy proofs, interview talk tracks, and a runnable `unittest` suite. Pair it with [Week_12_Extended_CSharp_Complete.md](Week_12_Extended_CSharp_Complete.md) when translating between Python rapid prototyping and production C#.*

---

## Why Greedy Works (and When It Fails)

This guide helps you build lasting fluency with the four core greedy patterns you are most likely to see in a 45-minute technical interview: **activity selection**, **meeting rooms (sweep line)**, **fractional knapsack**, and **Huffman merging**. Rather than memorizing code templates, focus on recognizing *why* making the locally best choice right now never traps you in a worse overall answer later.

Greedy algorithms shine when a problem satisfies two practical checks: you can sort or prioritize your choices by one clear rule, and committing to the top choice leaves behind a smaller version of the exact same problem without needing to undo past decisions. Whenever committing early could block a much better combination down the road—such as weighted intervals where a long meeting pays ten times more than two short ones, or 0/1 knapsack where items cannot be split—greedy breaks down. In those cases, you must step up to dynamic programming (to remember overlapping subproblems) or backtracking (to explore valid combinations).

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start["🧩 Optimization Problem"] --> Q1{"Can one local rule<br/>never block a better answer?"}
    Q1 -->|"Yes"| G["⚡ Greedy Algorithm<br/>Sort or use a Min-Heap"]
    Q1 -->|"No"| Q2{"Do subproblems<br/>repeat and overlap?"}
    Q2 -->|"Yes"| DP["🗂️ Dynamic Programming<br/>Memoize or tabulate"]
    Q2 -->|"No"| BT["🔍 Backtracking<br/>Explore and prune choices"]

    style Start fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Q1 fill:#fff8e1,stroke:#f9a825,color:#5d4037
    style Q2 fill:#fff8e1,stroke:#f9a825,color:#5d4037
    style G fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style DP fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style BT fill:#fce4ec,stroke:#c2185b,color:#880e4f
```

Across Week 12, start by mastering the **must-know** sort-and-scan families: activity selection, interval allocation, meeting rooms, and fractional knapsack. Once those feel automatic, move on to **should-know** priority-queue greedy problems like Huffman coding and deadline scheduling, where the "best next choice" shifts dynamically after every merge or pick. Finally, treat **optional** extensions such as set-cover approximation as intuition builders for hard NP-complete problems where greedy gives a fast, "good enough" answer rather than a guaranteed global optimum.

---

## Complexity Summary

Sorting drives the runtime for all four patterns at `O(N log N)`. Notice how we separate **auxiliary space** (temporary working structures created inside the function) from **output space** (the data returned to the caller).

| Pattern | Core Technique | Time Complexity | Auxiliary Space | Output Space | Alternatives & Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Activity Selection** | Sort by end time + linear scan | `O(N log N)` | `O(N)` (Timsort copy/buffer) | `O(K)` where `K <= N` | Sorting dominates; the scan itself is `O(N)`. |
| **Meeting Rooms (Sweep Line)** | Event endpoints + sort + running sum | `O(N log N)` | `O(N)` (`2N` event tuples) | `O(1)` (single integer) | Alternative: sort starts + min-heap of active end times is also `O(N log N)` worst-case, and supports streaming online arrivals with `O(K)` heap space. |
| **Fractional Knapsack** | Sort by value-per-weight ratio + scan | `O(N log N)` | `O(N)` (sorted list copy) | `O(1)` (single float) | Guard against `weight <= 0` to prevent division by zero. |
| **Huffman Merge Cost** | Min-heap (`heapq`) repeated pair merge | `O(N log N)` | `O(N)` (heap copy) | `O(1)` (single integer) | `heapify` is `O(N)`, followed by `N - 1` rounds of two pops and one push at `O(log N)` each. |

---

## Pattern 1: Activity Selection (Earliest Finish Time)

**Everyday Analogy:** Imagine you manage one conference room for a day and twenty teams send meeting requests. To fit as many meetings as possible into that single room, you do not pick the earliest meeting or the shortest one—you pick the meeting that **finishes earliest**. Freeing up the room as quickly as possible leaves the maximum amount of remaining time for every future team.

### Evolution: Naive -> Bottleneck -> Optimal
- **Naive:** Try every subset of meetings, discard subsets that overlap, and keep the largest valid set. Checking all subsets takes `O(2^N)` time, which explodes past roughly 25 meetings.
- **Bottleneck:** Most subsets waste effort re-evaluating pairs of meetings that leave less remaining calendar time than an alternative ending sooner.
- **Optimal:** Sort all intervals by their end time in ascending order, then sweep through once, accepting a meeting whenever its start time is greater than or equal to the last chosen meeting's end time. This runs in `O(N log N)` time.

### Implementation (Python 3.11+)

```python
from math import inf


def activity_selection(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Return the maximum number of non-overlapping intervals using earliest finish time.

    Back-to-back intervals like (1, 2) and (2, 3) are treated as compatible.
    Empty input returns an empty list.
    """
    if not intervals:
        return []

    # Sort by finish time ascending so each pick frees the room as early as possible.
    # Breaking ties by start time keeps output deterministic across runs.
    ordered = sorted(intervals, key=lambda interval: (interval[1], interval[0]))

    chosen: list[tuple[int, int]] = []
    last_end: float = -inf

    for start, end in ordered:
        if end < start:
            raise ValueError(f"Invalid interval ({start}, {end}): end must be >= start.")
        # Using >= allows back-to-back scheduling where one meeting ends right as the next starts.
        if start >= last_end:
            chosen.append((start, end))
            last_end = end

    return chosen
```

### Trace Example: `[(1, 4), (3, 5), (0, 6), (5, 7), (3, 8), (5, 9)]`

| Step | Candidate `(start, end)` | `last_end` Before | Condition `start >= last_end` | Action | `chosen` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `(1, 4)` | `-inf` | `1 >= -inf` (True) | Pick; update `last_end = 4` | `[(1, 4)]` |
| 2 | `(3, 5)` | `4` | `3 >= 4` (False) | Skip (overlaps) | `[(1, 4)]` |
| 3 | `(0, 6)` | `4` | `0 >= 4` (False) | Skip (overlaps) | `[(1, 4)]` |
| 4 | `(5, 7)` | `4` | `5 >= 4` (True) | Pick; update `last_end = 7` | `[(1, 4), (5, 7)]` |
| 5 | `(3, 8)` | `7` | `3 >= 7` (False) | Skip (overlaps) | `[(1, 4), (5, 7)]` |
| 6 | `(5, 9)` | `7` | `5 >= 7` (False) | Skip (overlaps) | `[(1, 4), (5, 7)]` |

### Interview Talk Track & Curveballs
- **Edge cases to mention aloud:** Empty list (`[]`), a single meeting (`[(2, 5)]`), back-to-back meetings (`[(1, 2), (2, 3)]`), identical duplicate intervals, and invalid ranges where `end < start`.
- **Common curveball:** *"What if every meeting has a different dollar profit and you want maximum profit instead of maximum count?"* Immediately pivot away from greedy and explain that **Weighted Interval Scheduling** requires dynamic programming (usually combined with binary search to find the last compatible meeting in `O(log N)`).

---

## Pattern 2: Meeting Rooms (Sweep Line)

**Everyday Analogy:** Picture standing at the doorway of a building with a handheld clicker to measure the peak crowd size during the day. Every time someone walks out, you click **-1**; every time someone walks in, you click **+1**. If one person leaves at 10:00 and another arrives at 10:00, you let the outgoing person exit *before* counting the newcomer so you do not briefly overcount the room as needing an extra chair.

### Evolution: Naive -> Bottleneck -> Optimal
- **Naive:** For every meeting, compare it against every other meeting to count how many overlap at its start time. That takes `O(N^2)` comparisons.
- **Bottleneck:** Re-scanning the full list for each interval repeats overlap checks across timestamps that have already finished.
- **Optimal:** Split each interval into two events—`(start, +1)` and `(end, -1)`—sort all `2N` events by time, and track the running sum and peak value in a single linear pass (`O(N log N)` total).

### Implementation (Python 3.11+)

```python
def min_rooms(intervals: list[tuple[int, int]]) -> int:
    """Return the minimum number of meeting rooms needed for all intervals.

    Back-to-back meetings like (1, 5) and (5, 8) reuse the same room.
    Empty input returns 0.
    """
    if not intervals:
        return 0

    events: list[tuple[int, int]] = []
    for start, end in intervals:
        if end < start:
            raise ValueError(f"Invalid interval ({start}, {end}): end must be >= start.")
        events.append((start, 1))
        events.append((end, -1))

    # Sort primarily by timestamp (x[0]), and secondarily by delta (x[1]).
    # Because -1 < +1, end events are ALWAYS processed before start events at the
    # same timestamp. That ensures a meeting ending at 5 frees its room before a
    # meeting starting at 5 requests one.
    events.sort(key=lambda event: (event[0], event[1]))

    current_rooms = 0
    peak_rooms = 0

    for _, delta in events:
        current_rooms += delta
        if current_rooms > peak_rooms:
            peak_rooms = current_rooms

    return peak_rooms
```

### Trace Example: `[(0, 5), (1, 5), (5, 8)]`

Sorted events: `[(0, +1), (1, +1), (5, -1), (5, -1), (5, +1), (8, -1)]`

| Step | Event `(time, delta)` | Why This Order | `current_rooms` | `peak_rooms` |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `(0, +1)` | Meeting 1 starts | `1` | `1` |
| 2 | `(1, +1)` | Meeting 2 starts | `2` | `2` |
| 3 | `(5, -1)` | Meeting 1 ends (`-1` before `+1`) | `1` | `2` |
| 4 | `(5, -1)` | Meeting 2 ends (`-1` before `+1`) | `0` | `2` |
| 5 | `(5, +1)` | Meeting 3 starts after both freed | `1` | `2` |
| 6 | `(8, -1)` | Meeting 3 ends | `0` | `2` |

### Interview Talk Track & Curveballs
- **Edge cases to mention aloud:** Empty schedule (`0` rooms), single meeting (`1` room), back-to-back meetings sharing a boundary timestamp (must reuse the room, not allocate a second one), and all meetings starting at the same time.
- **Common curveball:** *"What if meetings arrive as a real-time stream sorted by start time, or you also need to assign each meeting to a specific room ID?"* Switch to a **min-heap of active end times** (storing `(end_time, room_id)`). That lets you inspect or reuse the earliest-finishing room on the fly without building the full `events` array upfront.

---

## Pattern 3: Fractional Knapsack (Highest Value per Weight)

**Everyday Analogy:** Imagine you have a backpack with a fixed weight limit and several jars of valuable liquids—olive oil, honey, and saffron extract. Because you can pour any fraction of a jar, the smartest move is simple: always pour in as much as possible of the liquid with the **highest price per liter** first. Once that jar runs empty, move to the next best price per liter until your backpack hits its weight limit.

### Evolution: Naive -> Bottleneck -> Optimal
- **Naive:** Search over possible split percentages across all items. Because fractions are continuous, brute-force enumeration is not even finite without discretizing weights.
- **Bottleneck:** Taking the highest total-profit item first wastes backpack space if that item is extremely heavy.
- **Optimal:** Sort items by value-to-weight density (`profit / weight`) descending, take the full item when it fits, and take only the remaining fraction of the last item that fills the bag (`O(N log N)` time).

### Implementation (Python 3.11+)

```python
def fractional_knapsack(items: list[tuple[float, float]], capacity: float) -> float:
    """Return maximum total profit when items (profit, weight) can be split fractionally.

    Raises ValueError if capacity is negative or if any item has non-positive weight
    (preventing division by zero and undefined profit-per-weight ratios).
    """
    if capacity < 0:
        raise ValueError(f"Capacity must be non-negative, got {capacity}.")
    if not items or capacity == 0:
        return 0.0

    for profit, weight in items:
        if weight <= 0:
            raise ValueError(
                f"Item weight must be > 0 to compute value density, got ({profit}, {weight})."
            )

    # Sort highest profit-per-unit-weight first so every unit of capacity earns the most value.
    ordered = sorted(items, key=lambda item: item[0] / item[1], reverse=True)

    total_value = 0.0
    remaining = float(capacity)

    for profit, weight in ordered:
        if remaining == 0:
            break
        take = min(weight, remaining)
        total_value += profit * (take / weight)
        remaining -= take

    return total_value
```

> **Note on zero-weight interview variants:** Raising `ValueError` for `weight <= 0` prevents silent division-by-zero bugs. If an interviewer explicitly allows free zero-weight items, ask whether negative profits should be ignored and simply add every zero-weight item with `profit > 0` before sorting the positive-weight items.

### Trace Example: `items = [(60, 10), (100, 20), (120, 30)]`, `capacity = 50`

Ratios: `(60, 10) -> 6.0`, `(100, 20) -> 5.0`, `(120, 30) -> 4.0`.

| Step | Item `(profit, weight)` | Density | `take` | Added Value | `total_value` | `remaining` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `(60, 10)` | `6.0` | `10` (full) | `60.0` | `60.0` | `40.0` |
| 2 | `(100, 20)` | `5.0` | `20` (full) | `100.0` | `160.0` | `20.0` |
| 3 | `(120, 30)` | `4.0` | `20` (fraction `2/3`) | `80.0` | `240.0` | `0.0` |

### Interview Talk Track & Curveballs
- **Edge cases to mention aloud:** Zero capacity (`0.0`), empty item list (`0.0`), total weight of all items less than capacity (take everything), and zero or negative weight causing division-by-zero errors.
- **Common curveball:** *"What if items are indivisible—you must take all or nothing (0/1 Knapsack)?"* Greedy fails immediately because a slightly less dense item might fill the bag completely without leaving wasted gap space. Switch to dynamic programming (`O(N * W)`).

---

## Pattern 4: Huffman Merge Cost (Two Smallest First)

**Everyday Analogy:** Imagine merging many small zip archives into one single master archive, where the effort of each merge equals the combined size of the two files you zip together. Any file merged early gets re-zipped inside bigger archives again and again. By always merging the **two smallest files first**, you keep the heaviest files near the top so they are touched as few times as possible.

### Evolution: Naive -> Bottleneck -> Optimal
- **Naive:** Try every possible binary merge tree shape over `N` frequencies. The number of distinct trees grows exponentially (Catalan numbers), making brute force unusable.
- **Bottleneck:** Sorting the array from scratch after every single merge takes `O(N^2 log N)` total time.
- **Optimal:** Maintain a min-heap (`heapq`). Pop the two smallest frequencies, add their sum to the running cost, and push the merged sum back into the heap until only one node remains. Total time is `O(N log N)`.

### Implementation (Python 3.11+)

```python
import heapq


def huffman_cost(freqs: list[int]) -> int:
    """Return the minimum total merge cost for combining frequencies into one tree.

    Empty input ([]) and single-element input ([x]) require zero merges and return 0.
    Raises ValueError if any frequency is negative.
    """
    if len(freqs) <= 1:
        if freqs and freqs[0] < 0:
            raise ValueError(f"Frequencies must be non-negative, got {freqs[0]}.")
        return 0

    for freq in freqs:
        if freq < 0:
            raise ValueError(f"Frequencies must be non-negative, got {freq}.")

    # Copy so we never mutate the caller's list when heapifying in place.
    heap = freqs[:]
    heapq.heapify(heap)

    total_cost = 0
    while len(heap) > 1:
        # Pop the two smallest weights so large weights stay shallow in the merge tree.
        first = heapq.heappop(heap)
        second = heapq.heappop(heap)
        merged = first + second
        total_cost += merged
        heapq.heappush(heap, merged)

    return total_cost
```

### Trace Example: `freqs = [2, 3, 4, 6]`

| Step | Popped Pair `(first, second)` | `merged` | `total_cost` | Heap After Push |
| :--- | :--- | :--- | :--- | :--- |
| Init | — | — | `0` | `[2, 3, 4, 6]` |
| 1 | `(2, 3)` | `5` | `5` | `[4, 5, 6]` |
| 2 | `(4, 5)` | `9` | `14` | `[6, 9]` |
| 3 | `(6, 9)` | `15` | `29` | `[15]` |

### Interview Talk Track & Curveballs
- **Edge cases to mention aloud:** Empty input (`0`), single-element input (`0` merge cost—note that if an interviewer instead asks for the actual Huffman bitstring encoding of a single symbol, you assign it a 1-bit code like `"0"` by convention), duplicate frequencies, and zero frequencies.
- **Common curveball:** *"What if you need to return the actual binary prefix codes instead of just the integer merge cost?"* Wrap each heap entry as `(freq, tie_breaker, node)` using a monotonically increasing integer `tie_breaker` so Python's `heapq` never tries to compare two custom tree nodes when frequencies tie.

---

## Worked Proof Answers & Counterexamples

In a senior interview, you are rarely asked for a formal textbook proof, but you *are* expected to defend your greedy rule in plain English in under 60 seconds. Use these three worked answers as your template.

### 1. State the Greedy Rule Explicitly
For **Activity Selection**, the rule is: *repeatedly choose the remaining compatible interval with the smallest finish time.*

### 2. Walk Through the Exchange Argument (Activity Selection)
Think of the exchange argument as a clean "swap test." Suppose you want to prove your greedy schedule `G` contains at least as many meetings as some hypothetical optimal schedule `O`:

1. Line up the meetings of both schedules in chronological order: `G = [g1, g2, ..., gm]` and `O = [o1, o2, ..., ok]`.
2. Find the very first position `i` where `G` and `O` pick different meetings. Because our greedy rule *always* chose the earliest finishing compatible option, `g_i` finishes no later than `o_i` (`end(g_i) <= end(o_i)`).
3. Swap `o_i` out of the optimal schedule and drop `g_i` into its place. Does the modified optimal schedule stay valid? Yes! It cannot collide with `o_{i-1}` (since `g_i` was compatible with `g_{i-1} = o_{i-1}`), and it cannot collide with `o_{i+1}` (since `g_i` finishes at or before `o_i`).
4. The total count of meetings in `O` did not shrink—we traded one meeting for one meeting—and now `O` agrees with `G` one step further. Repeating this swap until there are no differences shows `G` achieves the exact same optimal count as `O`.

### 3. Concrete Counterexamples When Tempting Rules Fail
Showing why a *wrong* rule fails proves you actually understand the problem:

- **Why "earliest start time first" fails:** Consider `[(0, 10), (1, 2), (2, 3)]`. Picking the earliest start grabs `(0, 10)` and blocks the entire day, returning **1** meeting instead of the optimal **2** meetings (`(1, 2)` and `(2, 3)`).
- **Why "shortest duration first" fails:** Consider `[(0, 4), (3, 5), (4, 8)]`. The shortest meeting is `(3, 5)` (length 2). Picking it blocks both `(0, 4)` and `(4, 8)`, returning **1** meeting instead of the optimal **2** meetings (`(0, 4)` and `(4, 8)`).

---

## Practice Ladder & Next Steps

Once you can write and explain these four patterns cold, work through these progressions in order:

- **Must-Master Core:** Activity selection, non-overlapping interval removal (LeetCode 435), meeting rooms II (LeetCode 253), and fractional knapsack.
- **Should-Master Extensions:** Huffman coding, job sequencing with deadlines, and comparing greedy minimum spanning trees (Kruskal's vs. Prim's).
- **Optional Stretch:** Set-cover greedy intuition, where picking the set that covers the most uncovered elements gives a practical `O(log N)` approximation when finding the exact optimum is too slow.

For the C# (.NET 8/9) production-oriented counterpart, continue directly to [Week_12_Extended_CSharp_Complete.md](Week_12_Extended_CSharp_Complete.md).

---

## Runnable Verification Suite (`unittest`)

Save the implementations above alongside the test class below (for example, as `test_week12_greedy.py`) and run `py -m unittest test_week12_greedy.py` to verify normal cases, empty inputs, single-element inputs, back-to-back boundaries, tie-breaking, and invalid-input guards.

```python
import unittest


class TestWeek12GreedyPatterns(unittest.TestCase):
    # --- Activity Selection ---
    def test_activity_selection_normal(self) -> None:
        intervals = [(1, 4), (3, 5), (0, 6), (5, 7), (3, 8), (5, 9)]
        self.assertEqual(activity_selection(intervals), [(1, 4), (5, 7)])

    def test_activity_selection_empty_and_single(self) -> None:
        self.assertEqual(activity_selection([]), [])
        self.assertEqual(activity_selection([(2, 5)]), [(2, 5)])

    def test_activity_selection_back_to_back_and_ties(self) -> None:
        # Back-to-back boundaries should both be selected.
        self.assertEqual(activity_selection([(1, 2), (2, 3), (3, 4)]), [(1, 2), (2, 3), (3, 4)])
        # Same finish time tie-break keeps earliest start first deterministically.
        self.assertEqual(activity_selection([(2, 4), (1, 4), (4, 6)]), [(1, 4), (4, 6)])

    def test_activity_selection_beats_wrong_heuristics(self) -> None:
        # Defeats earliest-start-first:
        self.assertEqual(activity_selection([(0, 10), (1, 2), (2, 3)]), [(1, 2), (2, 3)])
        # Defeats shortest-duration-first:
        self.assertEqual(activity_selection([(0, 4), (3, 5), (4, 8)]), [(0, 4), (4, 8)])

    # --- Meeting Rooms / Sweep Line ---
    def test_min_rooms_normal(self) -> None:
        self.assertEqual(min_rooms([(0, 30), (5, 10), (15, 20)]), 2)

    def test_min_rooms_empty_and_single(self) -> None:
        self.assertEqual(min_rooms([]), 0)
        self.assertEqual(min_rooms([(4, 9)]), 1)

    def test_min_rooms_back_to_back_reuses_room(self) -> None:
        # End event (-1) must sort before start event (+1) at timestamp 5.
        self.assertEqual(min_rooms([(0, 5), (1, 5), (5, 8)]), 2)
        self.assertEqual(min_rooms([(1, 5), (5, 8), (8, 10)]), 1)

    def test_min_rooms_all_simultaneous(self) -> None:
        self.assertEqual(min_rooms([(2, 6), (2, 6), (2, 6)]), 3)

    # --- Fractional Knapsack ---
    def test_fractional_knapsack_normal(self) -> None:
        items = [(60, 10), (100, 20), (120, 30)]
        self.assertAlmostEqual(fractional_knapsack(items, 50), 240.0)

    def test_fractional_knapsack_empty_and_zero_capacity(self) -> None:
        self.assertAlmostEqual(fractional_knapsack([], 50), 0.0)
        self.assertAlmostEqual(fractional_knapsack([(60, 10)], 0), 0.0)

    def test_fractional_knapsack_capacity_exceeds_total_weight(self) -> None:
        self.assertAlmostEqual(fractional_knapsack([(50, 10), (30, 5)], 100), 80.0)

    def test_fractional_knapsack_zero_weight_guard(self) -> None:
        with self.assertRaises(ValueError):
            fractional_knapsack([(100, 0)], 10)
        with self.assertRaises(ValueError):
            fractional_knapsack([(100, -5)], 10)
        with self.assertRaises(ValueError):
            fractional_knapsack([(100, 10)], -1)

    # --- Huffman Merge Cost ---
    def test_huffman_cost_normal(self) -> None:
        self.assertEqual(huffman_cost([2, 3, 4, 6]), 29)
        self.assertEqual(huffman_cost([5, 9, 12, 13, 16, 45]), 224)

    def test_huffman_cost_empty_and_single(self) -> None:
        self.assertEqual(huffman_cost([]), 0)
        self.assertEqual(huffman_cost([42]), 0)

    def test_huffman_cost_does_not_mutate_input(self) -> None:
        data = [6, 2, 4, 3]
        self.assertEqual(huffman_cost(data), 29)
        self.assertEqual(data, [6, 2, 4, 3])

    def test_huffman_cost_negative_guard(self) -> None:
        with self.assertRaises(ValueError):
            huffman_cost([-1, 5])


if __name__ == "__main__":
    unittest.main()
```

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 C# Companion](Week_12_Extended_CSharp_Complete.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
