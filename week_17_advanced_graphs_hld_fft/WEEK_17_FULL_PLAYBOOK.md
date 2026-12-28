# 📘 Week 17 Complete Playbook: Advanced Algorithms & DP Optimization

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
> 
> 💡 **Instructor Note:** *Not all sections are required on day one. Use this playbook as a high-clarity reference to connect the mental models, pattern triggers, trade-offs, and production code across Week 17.*

---

## 🎯 Executive Summary & Pattern Map

In entry-level interviews, Dynamic Programming (DP) usually stops at a 2D table (`dp[i][j]`) where each state checks all previous states in `O(N^2)` total time. In Senior, Staff, and Quantitative Engineering interviews, `N` often jumps to `10^5` or `10^6`, which makes `O(N^2)` time out immediately.

Week 17 is about **breaking the quadratic barrier** and **taming combinatorial state spaces**. Every technique here replaces brute-force enumeration with a structural shortcut:

1. **Convex Hull Trick (CHT):** Imagine stretching several straight ski ramps across a valley at different tilts and heights. Looking up from the ground, you only ever touch the lowest roof overhead—a **canopy (or tent) of ramps** where any ramp that stays completely above the others can be thrown away. Formally, when a DP transition looks like `dp[i] = min(m_j * x_i + b_j)` over earlier choices `j < i`, each choice `j` is a straight line `y = m_j * x + b_j`. Instead of testing every line at every step, we maintain only the lines on that lowest roof (the **lower envelope**)—turning `O(N^2)` into `O(N)` (when slopes and queries are monotonic) or `O(N log N)`.
2. **Slope Trick:** Imagine bending a **flexible wire into a V-shaped valley** that settles at the lowest possible height. Instead of measuring the wire's height at every single point along the floor, you only need to record the **kinks (or bend points)** where the wire's tilt changes. Formally, when a DP state tracks a convex **piecewise-linear** cost function (such as minimizing total adjustments to make an array non-decreasing), we store only the **inflection points** where the slope changes by `+1` using a priority queue, reducing `O(N^2)` to `O(N log N)`.
3. **Combinatorial Game Theory (Nimbers):** Imagine simplifying any complicated two-player board game into **equivalent piles of Nim stones**. For any position, you look at the pile sizes your legal moves can reach and pick the **smallest non-negative pile size that isn't already taken**—formally called the **Minimum Excluded Value (MEX)**. Once the Sprague-Grundy theorem assigns each independent subgame a single equivalent pile size (a Grundy number), you combine all subgames with bitwise XOR (`^`) just like standard Nim.
4. **Combinatorics & Counting:** Rather than generating all valid arrangements, we count them directly using Stars & Bars, Inclusion-Exclusion (PIE), and Lucas' Theorem (for massive coordinates up to `N <= 10^18` under a prime modulus).
5. **Catalan Numbers:** Problems involving balanced parentheses, Unique Binary Search Trees (LeetCode 96), and non-crossing paths all share the same recurrence and closed-form count `C(2N, N) / (N + 1)`.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start["🔍 Unseen Advanced Problem"] --> Q1{"DP transition is<br/>min(m_j * x_i + b_j)?"}
    Q1 -->|"Yes"| CHT["📐 Convex Hull Trick<br/>Monotonic Deque: O(N)"]
    Q1 -->|"No"| Q2{"Convex piecewise<br/>cost function?"}
    Q2 -->|"Yes"| ST["⛰️ Slope Trick<br/>Priority Queue: O(N log N)"]
    Q2 -->|"No"| Q3{"Two-player impartial<br/>DAG game?"}
    Q3 -->|"Yes"| GT["🎮 Sprague-Grundy<br/>MEX + XOR Nim-Sum"]
    Q3 -->|"No"| Q4{"Exact count of<br/>structures or paths?"}
    Q4 -->|"Parentheses / BSTs"| CAT["🌳 Catalan Numbers<br/>C(2N, N) / (N + 1)"]
    Q4 -->|"Partitions / Massive N"| COMB["🧮 Stars & Bars /<br/>PIE / Lucas' Theorem"]

    style Start fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style CHT fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style ST fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style GT fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style CAT fill:#f3e5f5,stroke:#8e24aa,color:#4a148c
    style COMB fill:#f3e5f5,stroke:#8e24aa,color:#4a148c
```

---

## 🧠 Pattern Decision Matrix & Evolution

| Problem Indicator | Naive Baseline | Optimal Approach | Time Complexity | Auxiliary Space | Output Space |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `dp[i] = min(m_j * x_i + b_j)` with monotonic `m_j` and `x_i` | Check all `j < i` (`O(N^2)`) | **Convex Hull Trick** (Monotonic Deque + Integer Cross-Product) | `O(N)` | `O(N)` | `O(1)` per query (`O(N)` for full DP array) |
| Make array non-decreasing with minimum `sum(\|a_i - b_i\|)` | 2D DP over value range (`O(N * V)`) | **Slope Trick** (Max-Heap of inflection points) | `O(N log N)` | `O(N)` | `O(1)` |
| Two-player turn-based game on independent piles/DAGs | Minimax / DFS game tree (`O(2^N)`) | **Sprague-Grundy** (Memoized MEX + XOR Nim-Sum) | `O(V + E)` | `O(V)` | `O(1)` |
| Count combinations with `N <= 10^18` mod prime `P` | Pascal's Triangle (`O(N^2)`) | **Lucas' Theorem** (Base-`P` digit decomposition) | `O(P + log_P N)` | `O(P)` | `O(1)` |
| Unique BSTs, balanced parentheses, non-crossing chords | Backtracking enumeration (`O(4^N / N^(3/2))`) | **Catalan Formula** with Modular Inverse | `O(N)` | `O(1)` | `O(1)` |

### How to Spot and Evolve From Naive to Optimal

1. **Start with the Brute-Force Recurrence:** Write down the exact `O(N^2)` DP formula first. Never try to jump straight to CHT or Slope Trick in an interview without showing the quadratic baseline—interviewers want to see *why* the optimization is valid.
2. **Spot the Bottleneck:** Look at the inner loop over `j`. If `i` and `j` only interact through a single product `m_j * x_i`, that is a line evaluation! If the inner loop is taking a prefix minimum over a continuous cost `|x - a_i|`, the cost curve behaves like a bendable V-shaped valley (convex and piecewise-linear)—that is Slope Trick!
3. **Verify Monotonicity & Bounds Before Coding:** For deque-based CHT, confirm three things with your interviewer:
   - **Slope monotonicity:** Are new slopes `m_j` strictly decreasing (for min-hull) or strictly increasing (for max-hull)?
   - **Query monotonicity:** Are query points `x_i` monotonic? If yes, you get `O(N)` with a simple deque. If not, you binary search the hull (`O(N log N)`).
   - **64-bit coordinate bounds:** Can slopes, intercepts, or `x_i` reach `10^9`? If so, cross-multiplying `(b3 - b1) * (m1 - m2)` can exceed `long.MaxValue` (`9.22 * 10^18`), so use `Int128` in C# (or arbitrary-precision `int` in Python) instead of floating-point division.

### Visual Proof & Why It Works

* **Why CHT Can Permanently Discard a Middle Line (`Intersection(l1, l3) <= Intersection(l1, l2)`):**
  Suppose we add three lines `l1`, `l2`, `l3` in strictly decreasing slope order (`m1 > m2 > m3`). Because `l1` is steepest on the left and `l3` is flattest/steepest-downward on the right, `l2` only has a narrow window where it could possibly be the lowest line—specifically, after it overtakes `l1` at `Intersection(l1, l2)` and before `l3` overtakes it. However, if `Intersection(l1, l3) <= Intersection(l1, l2)`, then `l3` already drops below `l1` *before* `l2` ever catches up to `l1`. To the left of `Intersection(l1, l3)`, `l1` beats `l2`; to the right of it, `l3` already beats `l1` and drops faster than `l2` (`m3 < m2`). That means `l2` sits strictly above the canopy everywhere and can **never** be optimal for any `x`, so popping `l2` is 100% permanent and safe. Likewise, for non-decreasing queries `x`, once `l_head+1` beats `l_head`, `l_head` can never catch back up for any larger `x`, giving `O(1)` amortized queries.
* **Why Slope Trick's Max-Heap Replaces a 2D DP Table:**
  In a 2D DP `dp[i][v]` (the minimum cost to make the first `i` elements non-decreasing ending at value `v`), each step takes the prefix minimum `min_{u <= v} dp[i-1][u]` (which flattens the right side of the valley to slope `0`) and adds a V-shaped cost `|v - x|` (slope `-1` for `v < x`, slope `+1` for `v > x`). Adding `|v - x|` shifts the valley's slope by `-1` on the left and `+1` on the right. Whenever `x` falls to the left of the valley's rightmost slope-0 boundary (`peak`), dragging that flat floor down to `x` adds `peak - x` to the minimum cost and moves the bend point from `peak` to `x`. Because the valley's slope only ever changes in unit integer steps, storing just those `N` bend points in a max-heap captures the entire continuous curve without materializing an `O(N * V)` 2D table.

### What to Say Out Loud (Interview Talk Track)

> *"My first instinct is an `O(N^2)` DP where `dp[i]` checks every previous choice `j < i`. Since `N` can be `10^5`, `O(N^2)` will time out. Looking at the inner transition `m_j * x_i + b_j`, `i` and `j` only interact through a linear term—each prior choice `j` is just a straight line `y = m_j * x + b_j`. Before I code, let me confirm two bounds: are the slopes `m_j` and queries `x_i` monotonic, and can coordinates reach `10^9`? Assuming monotonic slopes and queries, I can maintain just the lower canopy of lines in a monotonic deque and advance a head pointer, dropping the runtime from `O(N^2)` to `O(N)` with `O(N)` auxiliary space and `O(1)` output space per query. And to avoid precision loss or 64-bit overflow at `10^9` coordinates, I'll check line dominance using `Int128` cross-multiplication instead of floating-point division."*

---

## 💻 Complete Production-Ready Implementations (C# & Python)

Below are complete, runnable implementations of the two flagship DP optimizations from Week 17:
1. **Convex Hull Trick (Monotonic Lower Envelope)** using overflow-safe integer cross-multiplication (zero floating-point precision bugs).
2. **Slope Trick (Minimum Cost to Make Array Non-Decreasing)** using a max-heap to track slope inflection points.

### 1. C# (.NET 8/9) — Idiomatic, Overflow-Safe Implementation

```csharp
using System;
using System.Collections.Generic;

namespace Week17.Playbook;

/// <summary>
/// Represents a linear function y = Slope * x + Intercept for Convex Hull Trick.
/// </summary>
public readonly record struct Line(long Slope, long Intercept)
{
    public long Evaluate(long x) => Slope * x + Intercept;
}

/// <summary>
/// Monotonic Convex Hull Trick maintaining the lower envelope of lines.
/// Assumes:
/// 1. Lines are added in strictly decreasing order of Slope.
/// 2. Queries are evaluated in non-decreasing order of x.
/// Time: O(1) amortized per AddLine and Query. Auxiliary Space: O(N).
/// </summary>
public sealed class MonotonicConvexHull
{
    // A circular buffer or list-backed deque avoids per-node heap allocations.
    private readonly List<Line> _hull = new();
    private int _head = 0;

    /// <summary>
    /// Returns true if line2 is completely dominated (never optimal) between line1 and line3.
    /// Uses Int128 cross-multiplication to avoid floating-point rounding errors and 64-bit overflow.
    /// Intersection(l1, l2) = (b2 - b1) / (m1 - m2).
    /// We check if Intersection(l1, l3) <= Intersection(l1, l2).
    /// </summary>
    private static bool IsRedundant(Line l1, Line l2, Line l3)
    {
        Int128 lhs = (Int128)(l3.Intercept - l1.Intercept) * (l1.Slope - l2.Slope);
        Int128 rhs = (Int128)(l2.Intercept - l1.Intercept) * (l1.Slope - l3.Slope);
        return lhs <= rhs;
    }

    public void AddLine(long slope, long intercept)
    {
        var newLine = new Line(slope, intercept);

        // Handle identical slopes: keep only the line with the smaller intercept.
        if (_hull.Count - _head >= 1 && _hull[^1].Slope == newLine.Slope)
        {
            if (newLine.Intercept >= _hull[^1].Intercept)
                return;

            _hull.RemoveAt(_hull.Count - 1);
        }

        // Pop lines from the back that are overshadowed by the new line.
        while (_hull.Count - _head >= 2 && IsRedundant(_hull[^2], _hull[^1], newLine))
        {
            _hull.RemoveAt(_hull.Count - 1);
        }

        _hull.Add(newLine);
    }

    public long Query(long x)
    {
        if (_head >= _hull.Count)
            throw new InvalidOperationException("Cannot query an empty convex hull.");

        // Because queries are non-decreasing, advance _head while the next line is better or equal.
        while (_hull.Count - _head >= 2 && _hull[_head + 1].Evaluate(x) <= _hull[_head].Evaluate(x))
        {
            _head++;
        }

        return _hull[_head].Evaluate(x);
    }
}

public static class Week17Algorithms
{
    /// <summary>
    /// Slope Trick: Minimum cost to make an array non-decreasing where each unit change costs 1.
    /// Invariant: The max-heap stores the inflection points where the optimal cost slope increases by 1.
    /// Time: O(N log N). Auxiliary Space: O(N).
    /// </summary>
    public static long MinCostMakeNonDecreasing(ReadOnlySpan<long> nums)
    {
        if (nums.Length <= 1) return 0;

        // .NET PriorityQueue is a min-heap by default; invert priority (-val) for a max-heap.
        var maxHeap = new PriorityQueue<long, long>(nums.Length);
        long totalCost = 0;

        foreach (long x in nums)
        {
            // Push x twice conceptually? No: for |b_i - x| with prefix minimum,
            // we push x once; if x < current max peak, we pay (peak - x) and replace peak with x.
            maxHeap.Enqueue(x, -x);

            if (maxHeap.TryPeek(out long peak, out _) && x < peak)
            {
                totalCost += peak - x;
                maxHeap.Dequeue();
                maxHeap.Enqueue(x, -x);
            }
        }

        return totalCost;
    }
}
```

### 2. Python (3.11+) — Clean, Whiteboard-Ready Implementation

```python
from collections import deque
from dataclasses import dataclass
import heapq
from typing import Sequence


@dataclass(frozen=True, slots=True)
class Line:
    """Represents y = slope * x + intercept."""
    slope: int
    intercept: int

    def evaluate(self, x: int) -> int:
        return self.slope * x + self.intercept


class MonotonicConvexHull:
    """
    Monotonic Convex Hull Trick maintaining the lower envelope of lines.
    Assumes:
      1. Lines are added in strictly decreasing order of slope.
      2. Queries are evaluated in non-decreasing order of x.
    Time: O(1) amortized per operation. Auxiliary Space: O(N).
    """

    def __init__(self) -> None:
        self._hull: deque[Line] = deque()

    @staticmethod
    def _is_redundant(l1: Line, l2: Line, l3: Line) -> bool:
        # Python ints have arbitrary precision, so cross-multiplication never overflows
        # and avoids floating-point rounding bugs completely.
        lhs = (l3.intercept - l1.intercept) * (l1.slope - l2.slope)
        rhs = (l2.intercept - l1.intercept) * (l1.slope - l3.slope)
        return lhs <= rhs

    def add_line(self, slope: int, intercept: int) -> None:
        new_line = Line(slope, intercept)

        # If slopes tie, keep only the line with the smaller y-intercept.
        if self._hull and self._hull[-1].slope == new_line.slope:
            if new_line.intercept >= self._hull[-1].intercept:
                return
            self._hull.pop()

        # Remove lines from the back that are completely dominated by new_line.
        while len(self._hull) >= 2 and self._is_redundant(
            self._hull[-2], self._hull[-1], new_line
        ):
            self._hull.pop()

        self._hull.append(new_line)

    def query(self, x: int) -> int:
        if not self._hull:
            raise ValueError("Cannot query an empty convex hull.")

        # Because query x-values are non-decreasing, lines popped from the front
        # will never be optimal again for any future query.
        while len(self._hull) >= 2 and (
            self._hull[1].evaluate(x) <= self._hull[0].evaluate(x)
        ):
            self._hull.popleft()

        return self._hull[0].evaluate(x)


def min_cost_make_non_decreasing(nums: Sequence[int]) -> int:
    """
    Slope Trick: Minimum total |b_i - nums[i]| to make array non-decreasing.
    Uses a max-heap (via negated values) to track slope inflection points.
    Time: O(N log N). Auxiliary Space: O(N).
    """
    if len(nums) <= 1:
        return 0

    max_heap: list[int] = []
    total_cost = 0

    for x in nums:
        # Push current value onto the max-heap (negated for heapq min-heap).
        heapq.heappush(max_heap, -x)
        peak = -max_heap[0]

        # If x is smaller than the rightmost optimal slope-0 boundary (peak),
        # shifting the boundary down to x costs (peak - x) and replaces peak with x.
        if x < peak:
            total_cost += peak - x
            heapq.heapreplace(max_heap, -x)

    return total_cost
```

---

## 🧪 Concrete Edge-Case Dry Run (Slope Trick)

Let's trace `MinCostMakeNonDecreasing` on `nums = [3, 1, 5, 2]` to see why the max-heap invariant works without a 2D DP table.

| Step | Input `x` | Heap Before (Max-First) | `x < peak`? | Action Taken | `totalCost` | Heap After (Max-First) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Step 1** | `3` | `[]` | No | Push `3` | `0` | `[3]` |
| **Step 2** | `1` | `[3]` (`peak = 3`) | Yes (`1 < 3`) | Add `3 - 1 = 2`; replace `3` with `1`, push `1` | `2` | `[1, 1]` |
| **Step 3** | `5` | `[1, 1]` (`peak = 1`) | No | Push `5` | `2` | `[5, 1, 1]` |
| **Step 4** | `2` | `[5, 1, 1]` (`peak = 5`) | Yes (`2 < 5`) | Add `5 - 2 = 3`; replace `5` with `2`, push `2` | `5` | `[2, 2, 1, 1]` |

**Result:** `5` (transforming `[3, 1, 5, 2]` into `[1, 1, 2, 2]` or `[2, 2, 2, 2]` costs `|3-1| + |1-1| + |5-2| + |2-2| = 5`, or `|3-2| + |1-2| + |5-2| + |2-2| = 5`).

### Edge Cases to Always Verify in Interviews
- **Empty or single-element input (`N <= 1`):** Both CHT and Slope Trick guard against empty inputs (`totalCost = 0` for Slope Trick; explicit exception on querying an empty CHT).
- **Duplicate slopes in CHT:** If two lines have the exact same slope `m`, `l1.Slope - l2.Slope` becomes `0`, which can break naive intersection checks. Always handle equal slopes first by keeping only the line with the smaller intercept.
- **64-bit integer overflow in CHT cross-multiplication:** Even when `Slope`, `Intercept`, and `x` fit in 64-bit `long`, multiplying `(b3 - b1) * (m1 - m2)` can exceed `long.MaxValue` (`9.22 * 10^18`). Using `Int128` in C# and arbitrary-precision `int` in Python prevents silent overflow.

---

## 🛠️ Senior Trade-offs & Production Guards

1. **Zero-Float Exactness Over Floating-Point Division:** Never compute line intersections using `double` (`(b2 - b1) / (double)(m1 - m2)`). Precision loss on large coordinates (`10^9`) causes wrong lines to be popped from the hull. Integer cross-multiplication with `Int128` (C#) or `int` (Python) is both faster and exact.
2. **Memory Locality & GC Pressure:** In C#, backing `MonotonicConvexHull` with a `List<Line>` and a `_head` index avoids `LinkedList<Line>` node allocations and keeps the hull contiguous in CPU cache.
3. **Recursion Limits in Game Theory:** When computing Grundy numbers on deep DAGs (`V <= 10^5`), replace recursive DFS + memoization with an explicit iterative topological sort or explicit stack to prevent `StackOverflowException` in .NET and `RecursionError` in Python.

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
