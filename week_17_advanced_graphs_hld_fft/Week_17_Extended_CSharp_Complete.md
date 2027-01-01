# 💻 Week 17 Extended C# Complete Reference (.NET 8/9)

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [🐍 Python Companion](Week_17_Extended_Python_Complete.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
>
> 💡 **Instructor Note:** *This guide provides complete, runnable C# (.NET 8/9) implementations for all five Week 17 patterns: Convex Hull Trick (zero-float `Int128` cross-multiplication), Slope Trick (dual `PriorityQueue<long, long>`), Sprague-Grundy MEX and XOR Nim-sums, Combinatorics (Stars & Bars, Inclusion-Exclusion, modular `nCr`, and Lucas' Theorem), and Catalan Numbers (DP, modular closed form, and exact `BigInteger`).*
>
> 📁 **Directory Note:** *The folder name `week_17_advanced_graphs_hld_fft` is a legacy slug preserved so existing curriculum links do not break. The actual Week 17 syllabus in [README.md](README.md) focuses on **Advanced Algorithms & Dynamic Programming Optimization** (CHT, Slope Trick, Combinatorial Game Theory, Combinatorics, and Catalan Numbers).*

---

## 🎯 Why This Guide Exists

In standard coding interviews, dynamic programming usually stops at a 2D table that runs in `O(N^2)` time. In Senior, Staff, and Quantitative Engineering interviews (Citadel, Jane Street, Jump Trading, Google Core, and Meta Infrastructure), `O(N^2)` often times out when `N` reaches `10^5` or `10^6`. The interviewer is usually looking for one key move: recognize the hidden structure in the recurrence or counting problem and drop an entire factor of `N` cleanly, without introducing floating-point bugs or integer overflows.

This reference pairs directly with the daily instructional modules in [README.md](README.md) and the rapid whiteboard equivalents in [Week_17_Extended_Python_Complete.md](Week_17_Extended_Python_Complete.md). Every module below follows a practical learning path: an everyday analogy, the evolution from naive baseline to optimal algorithm, a compact trace table, runnable commented C# code, edge-case drills, and a 45-minute interview talk-track.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    D1["📈 Day 1: CHT<br/>O(N^2) -> O(N)"] --> D2["📉 Day 2: Slope Trick<br/>O(N^2) -> O(N log N)"]
    D2 --> D3["🎲 Day 3: Game Theory<br/>MEX & XOR Nim-Sum"]
    D3 --> D4["🧮 Day 4: Combinatorics<br/>PIE, Stars & Bars, Lucas"]
    D4 --> D5["🧩 Day 5: Catalan<br/>O(N^2) -> O(N)"]

    style D1 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style D2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style D3 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style D4 fill:#f3e5f5,stroke:#8e24aa,color:#4a148c
    style D5 fill:#ffebee,stroke:#c62828,color:#b71c1c
```

---

## 📊 Complexity Overview: Naive vs. Optimal

Always distinguish between **Time Complexity**, **Auxiliary Space** (internal working memory like deques, heaps, or tables), and **Output Space** (the returned structure, if any).

| Pattern | Naive Baseline | Optimized Time | Auxiliary Space | Output Space | Trigger Signal |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Convex Hull Trick (CHT)** | `O(N^2)` loop over all previous `j < i` | `O(N)` amortized (monotone slopes & queries) | `O(N)` deque / list of lines | `O(1)` per query (`O(N)` for DP array) | `dp[i] = min(m_j * x_i + b_j)` |
| **2. Slope Trick** | `O(N^2)` DP over discretized target values | `O(N log N)` dual heaps | `O(N)` two priority queues | `O(1)` minimum cost | Piecewise linear convex DP (`|x - a|`) |
| **3. Sprague-Grundy / Nim** | `O(b^d)` full game tree search | `O(V + E)` DAG DP, `O(N)` Nim-sum | `O(V)` memo table + `O(deg)` MEX array | `O(V)` Grundy values or `O(1)` move | Impartial 2-player game, independent piles |
| **4. Combinatorics (`nCr`, PIE, Lucas)** | `O(N * R)` Pascal table or brute-force scan | `O(1)` query after `O(N)` precompute; `O(2^K)` PIE; `O(p + log_p N)` Lucas | `O(N)` factorials (`O(p)` for Lucas) | `O(1)` count | Count partitions, avoid overlaps, `N <= 10^18` |
| **5. Catalan Numbers** | `O(2^N)` recursive generation | `O(N)` closed form or recurrence (`O(N^2)` DP) | `O(N)` factorials (`O(1)` iterative) | `O(N)` sequence (`O(1)` single `C[n]`) | Balanced parens, unique BSTs, non-crossing |

---

## 📈 Module 1 (Day 1): Convex Hull Trick (CHT) — Lower Envelope Deque

> 🐍 **Python Pairing:** See [Week_17_Extended_Python_Complete.md](Week_17_Extended_Python_Complete.md#pattern-1-dp-optimization-recognition) for the quick whiteboard pattern trigger.

### Everyday Analogy: Choosing the Cheapest Taxi Company

Imagine you are comparing taxi companies for future trips of growing distance `x`. Each company charges a fixed base fare `b` plus a per-mile rate `m`, so your fare is `y = m * x + b`. If company A charges a higher base fare *and* a higher per-mile rate than company B, you will never ride with company A at any distance. Even trickier, a middle-priced company can become completely useless if the high-base/low-rate company overtakes the low-base/high-rate company before the middle company ever becomes the cheapest. Convex Hull Trick simply keeps only the winning companies along the bottom silhouette of those price lines and discards every dominated company forever.

### Naive -> Bottleneck -> Optimal

- **Naive Baseline:** At each index `i`, scan every earlier index `j < i` and evaluate `dp[j] + m_j * x_i + b_j`. That takes `O(N^2)` time.
- **Bottleneck:** We repeatedly re-evaluate earlier lines that are already beaten for all future queries `x_i`.
- **Optimal:** When slopes `m_j` arrive in non-increasing order (`m_1 >= m_2 >= m_3`) and queries `x_i` arrive in non-decreasing order, store the surviving lower-envelope lines in a list with a moving head cursor (acting as a deque). Each line is pushed once and popped at most once, reducing total runtime to `O(N)`. Using `Int128` cross-multiplication eliminates floating-point precision loss completely.

### Concrete Trace Table (Lower Envelope Pruning)

Suppose we insert three lines in decreasing slope order and then query `x = 1`, `x = 4`, and `x = 6`:

| Step | Action | Envelope Lines `(m, b)` | Check / Intersection | Result |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Add `L1: (3, 0)` | `[(3, 0)]` | Fewer than 2 lines | Keep `L1` |
| 2 | Add `L2: (2, 5)` | `[(3, 0), (2, 5)]` | Crosses `L1` at `x = 5` | Keep `L1, L2` |
| 3 | Add `L3: (1, 6)` | `[(3, 0), (1, 6)]` | `(5-0)*(2-1) = 5 >= (6-5)*(3-2) = 1` (`x12=5 >= x23=1`) | Pop dominated `L2`, keep `L1, L3` |
| 4 | Query `x = 1` | `[(3, 0), (1, 6)]` | `L1(1) = 3 < L3(1) = 7` | Return `3` |
| 5 | Query `x = 4` | `[(1, 6)]` | `L1(4) = 12 >= L3(4) = 10` (advance head) | Return `10` |
| 6 | Query `x = 6` | `[(1, 6)]` | Only `L3` remains: `L3(6) = 12` | Return `12` |

### C# Implementation (.NET 8/9)

```csharp
using System;
using System.Collections.Generic;

namespace Week_17.Reference;

/// <summary>
/// Monotone Convex Hull Trick (CHT) for minimizing y = m * x + b.
/// Requires lines added in non-increasing slope order (m1 >= m2 >= ...)
/// and queries made in non-decreasing x order (x1 <= x2 <= ...).
/// Uses Int128 cross-multiplication to avoid floating-point rounding bugs.
/// </summary>
public sealed class MonotoneLowerConvexHull
{
    public readonly record struct Line(long Slope, long Intercept)
    {
        public long Evaluate(long x) => checked((long)((Int128)Slope * x + Intercept));
    }

    // List + head index gives O(1) amortized deque operations with better cache locality than LinkedList.
    private readonly List<Line> _hull = new();
    private int _head;

    public int ActiveLineCount => _hull.Count - _head;

    /// <summary>
    /// Adds a new line y = slope * x + intercept.
    /// Throws if slopes violate non-increasing monotonicity so bugs fail loudly.
    /// </summary>
    public void AddLine(long slope, long intercept)
    {
        if (_hull.Count > 0 && slope > _hull[^1].Slope)
        {
            throw new InvalidOperationException(
                $"Slopes must be non-increasing. Received {slope} after {_hull[^1].Slope}. " +
                "Use a Li Chao Tree or sorted LineContainer (multiset) for arbitrary slope order.");
        }

        var newLine = new Line(slope, intercept);

        // Handle parallel lines: keep only the one with the smaller y-intercept.
        while (_hull.Count > _head && _hull[^1].Slope == newLine.Slope)
        {
            if (newLine.Intercept >= _hull[^1].Intercept)
            {
                return; // New line is parallel and never strictly cheaper.
            }

            _hull.RemoveAt(_hull.Count - 1);
        }

        // Remove the middle line whenever newLine overtakes earlier lines before the middle line ever wins.
        while (_hull.Count - _head >= 2 && IsMiddleLineRedundant(_hull[^2], _hull[^1], newLine))
        {
            _hull.RemoveAt(_hull.Count - 1);
        }

        _hull.Add(newLine);
    }

    /// <summary>
    /// Queries min(m * x + b) assuming x is non-decreasing across calls.
    /// </summary>
    public long QueryMin(long x)
    {
        if (_head >= _hull.Count)
        {
            throw new InvalidOperationException("Cannot query an empty convex hull.");
        }

        // Because queries only move right, once the second line ties or beats the first,
        // the first line can never win again and is permanently popped.
        while (_head + 1 < _hull.Count && _hull[_head].Evaluate(x) >= _hull[_head + 1].Evaluate(x))
        {
            _head++;
        }

        return _hull[_head].Evaluate(x);
    }

    /// <summary>
    /// Queries min(m * x + b) when x values are NOT monotone, without advancing _head.
    /// Runs in O(log H) time via binary search over intersection order.
    /// </summary>
    public long QueryMinArbitraryX(long x)
    {
        if (_head >= _hull.Count)
        {
            throw new InvalidOperationException("Cannot query an empty convex hull.");
        }

        int low = _head;
        int high = _hull.Count - 1;
        while (low < high)
        {
            int mid = low + ((high - low) >> 1);
            // If hull[mid + 1] is strictly better than hull[mid] at x, the minimum lies to the right.
            if (_hull[mid].Evaluate(x) >= _hull[mid + 1].Evaluate(x))
            {
                low = mid + 1;
            }
            else
            {
                high = mid;
            }
        }

        return _hull[low].Evaluate(x);
    }

    /// <summary>
    /// Checks whether intersect(l1, l2) >= intersect(l2, l3) without division.
    /// Algebra:
    ///   (b2 - b1) / (m1 - m2) >= (b3 - b2) / (m2 - m3)
    /// Because m1 > m2 > m3, both denominators are strictly positive, so multiplying
    /// both sides preserves the inequality direction.
    /// </summary>
    private static bool IsMiddleLineRedundant(Line l1, Line l2, Line l3)
    {
        Int128 lhs = ((Int128)l2.Intercept - l1.Intercept) * ((Int128)l2.Slope - l3.Slope);
        Int128 rhs = ((Int128)l3.Intercept - l2.Intercept) * ((Int128)l1.Slope - l2.Slope);
        return lhs >= rhs;
    }
}
```

### Edge-Case Drills & Interview Talk-Track

- **Edge Case 1 — Integer Overflow:** With `m` and `b` around `10^12`, multiplying `(b2 - b1) * (m2 - m3)` reaches `10^24`, overflowing 64-bit `long` (`~9.2 * 10^18`). Casting to `Int128` keeps the math exact.
- **Edge Case 2 — Parallel Lines:** If `m1 == m2`, the denominator `m1 - m2` is zero. Always handle equal slopes before calling `IsMiddleLineRedundant`.
- **Edge Case 3 — Non-Monotone Queries vs. Non-Monotone Slopes:** If only queries `x` are unsorted, keep the deque and use `QueryMinArbitraryX` in `O(log N)`. If slopes `m` are unsorted, tell the interviewer you would switch to a **Li Chao Segment Tree** (`O(log Range)`) or a balanced BST / sorted `LineContainer`.
- **45-Min Talk-Track:** *"My naive transition is `dp[i] = min(dp[j] + m_j * x_i + b_j)`, which is `O(N^2)`. Because the dependency on `i` and `j` factors cleanly into a line `m_j * x_i + b_j`, and my slopes decrease monotonically, I can maintain only the lower convex envelope with an `Int128` cross-product check to avoid floating-point drift. That brings time down to `O(N)`."*
- **Curveball Follow-Up:** *"What if we want to maximize instead of minimize?"* Either negate both `slope` and `intercept` and negate the query answer, or insert lines in non-decreasing slope order and flip the inequality.

---

## 📉 Module 2 (Day 2): Slope Trick — Dual Priority Queue Inflection Tracking

> 🐍 **Python Pairing:** Pair this with the DP optimization recognition notes in [Week_17_Extended_Python_Complete.md](Week_17_Extended_Python_Complete.md#pattern-1-dp-optimization-recognition) when prototyping heap transitions on a whiteboard (`heapq`).

### Everyday Analogy: Folding a Rubber Sheet at Crease Points

Think of your DP cost function `f(x)` as a long flexible sheet of paper shaped like a bowl. Every time a new data point arrives and adds an absolute cost `|x - a|`, you bend the sheet downward on the left of `a` and upward on the right of `a`. Instead of storing the height of the sheet at every single integer `x` on the number line, you only write down the `x`-coordinates of the **creases** where the slope changes by 1. A max-heap (`left`) holds all creases to the left of the flat bottom valley, and a min-heap (`right`) holds all creases to the right of the valley.

### Naive -> Bottleneck -> Optimal

- **Naive Baseline:** Discretize every possible target height `v` and fill `dp[i][v] = min_{u <= v} dp[i-1][u] + |a[i] - v|`. Even with coordinate compression, that takes `O(N^2)` time.
- **Bottleneck:** Recomputing the entire curve at every value `v` when each transition only adds two linear rays (`max(0, a - x)` and `max(0, x - a)`) and flattens the right side.
- **Optimal:** Track the minimum value `minY` and only the slope-change points in two heaps (`_left` max-heap and `_right` min-heap). Each element causes at most two heap pushes and one pop, bringing total runtime down to `O(N log N)`.

### Concrete Trace Table (`MinCostNonDecreasing` on `[3, 1, 2]`)

| Step | Input `x` | `_left` (max-heap) | `_right` (min-heap) | `minY` | Why `minY` Changed |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Init | — | `[]` | `[]` | `0` | Flat zero cost curve |
| 1 | `3` | `[3]` | `[]` (cleared) | `0` | Prefix min chops right slope above `3` |
| 2 | `1` | `[1]` | `[]` (cleared) | `2` | `1 < leftTop (3)`, so valley rises by `3 - 1 = 2` |
| 3 | `2` | `[2, 1]` | `[]` (cleared) | `2` | `2 >= leftTop (1)`, so no penalty added |

Result: `minY = 2` (for example, turning `[3, 1, 2]` into `[1, 1, 2]` or `[2, 2, 2]`).

### C# Implementation (.NET 8/9)

```csharp
using System;
using System.Collections.Generic;

namespace Week_17.Reference;

/// <summary>
/// General Slope Trick structure for convex piecewise-linear functions with integer slopes.
/// Supports adding |x - a|, taking prefix/suffix minimums, and shifting the domain in O(log N).
/// </summary>
public sealed class SlopeTrick
{
    private static readonly IComparer<long> DescendingComparer =
        Comparer<long>.Create((a, b) => b.CompareTo(a));

    // _left stores breakpoints where slope jumps by +1 up to the flat minimum (stored as max-heap).
    private readonly PriorityQueue<long, long> _left = new(DescendingComparer);

    // _right stores breakpoints where slope jumps by +1 past the flat minimum (stored as min-heap).
    private readonly PriorityQueue<long, long> _right = new();

    private long _leftShift;
    private long _rightShift;

    /// <summary>
    /// The current global minimum value of the represented convex function.
    /// </summary>
    public long MinValue { get; private set; }

    /// <summary>
    /// Adds f(x) += max(0, a - x), which decreases slope by 1 for all x &lt; a.
    /// </summary>
    public void AddLeftSlope(long a)
    {
        if (_right.Count > 0 && a > GetRightTop())
        {
            // Pulling the slope down to the right of the current valley pushes the minimum upward.
            long rightTop = PopRight();
            MinValue = checked(MinValue + (a - rightTop));
            PushLeft(rightTop);
            PushRight(a);
        }
        else
        {
            PushLeft(a);
        }
    }

    /// <summary>
    /// Adds f(x) += max(0, x - a), which increases slope by 1 for all x &gt; a.
    /// </summary>
    public void AddRightSlope(long a)
    {
        if (_left.Count > 0 && a < GetLeftTop())
        {
            // Raising the slope to the left of the current valley pushes the minimum upward.
            long leftTop = PopLeft();
            MinValue = checked(MinValue + (leftTop - a));
            PushRight(leftTop);
            PushLeft(a);
        }
        else
        {
            PushRight(a);
        }
    }

    /// <summary>
    /// Adds f(x) += |x - a| = max(0, a - x) + max(0, x - a).
    /// </summary>
    public void AddAbs(long a)
    {
        AddLeftSlope(a);
        AddRightSlope(a);
    }

    /// <summary>
    /// Applies g(x) = min_{u &lt;= x} f(u), flattening every positive slope on the right.
    /// </summary>
    public void ApplyPrefixMin()
    {
        _right.Clear();
    }

    /// <summary>
    /// Applies g(x) = min_{u &gt;= x} f(u), flattening every negative slope on the left.
    /// </summary>
    public void ApplySuffixMin()
    {
        _left.Clear();
    }

    /// <summary>
    /// Applies sliding-window minimum: g(x) = min_{x - rightDelta &lt;= u &lt;= x - leftDelta} f(u).
    /// Uses lazy offsets so shifting all breakpoints takes O(1) time.
    /// </summary>
    public void ShiftDomain(long leftDelta, long rightDelta)
    {
        _leftShift = checked(_leftShift + leftDelta);
        _rightShift = checked(_rightShift + rightDelta);
    }

    /// <summary>
    /// Classic FAANG/Quant DP: minimum sum |values[i] - target[i]| so target is non-decreasing.
    /// </summary>
    public static long MinCostNonDecreasing(ReadOnlySpan<long> values)
    {
        var trick = new SlopeTrick();
        foreach (long v in values)
        {
            trick.AddAbs(v);
            trick.ApplyPrefixMin();
        }

        return trick.MinValue;
    }

    /// <summary>
    /// Variant: minimum sum |values[i] - target[i]| so target is strictly increasing.
    /// Shifting by index i converts strict inequality (t[i] &gt; t[i-1]) into non-decreasing.
    /// </summary>
    public static long MinCostStrictlyIncreasing(ReadOnlySpan<long> values)
    {
        var trick = new SlopeTrick();
        for (int i = 0; i < values.Length; i++)
        {
            trick.AddAbs(checked(values[i] - i));
            trick.ApplyPrefixMin();
        }

        return trick.MinValue;
    }

    private long GetLeftTop() => checked(_left.Peek() + _leftShift);
    private long GetRightTop() => checked(_right.Peek() + _rightShift);
    private void PushLeft(long x) => _left.Enqueue(checked(x - _leftShift), checked(x - _leftShift));
    private void PushRight(long x) => _right.Enqueue(checked(x - _rightShift), checked(x - _rightShift));
    private long PopLeft() => checked(_left.Dequeue() + _leftShift);
    private long PopRight() => checked(_right.Dequeue() + _rightShift);
}
```

### Edge-Case Drills & Interview Talk-Track

- **Edge Case 1 — Negation Overflow:** Never build a max-heap by pushing `-x` into a min-heap, because `-long.MinValue` overflows. Passing a `DescendingComparer` avoids that trap cleanly.
- **Edge Case 2 — Duplicate Breakpoints:** Two identical values in `_left` represent a slope change of `+2` at that coordinate. Because `PriorityQueue` keeps duplicates, multiplicity is tracked automatically.
- **Edge Case 3 — Non-Convex Costs:** Slope Trick only works if the stage cost is convex (such as `|x - a|` or `max(0, x - a)`). If the cost is concave or arbitrary, fall back to standard DP or divide-and-conquer optimization.
- **45-Min Talk-Track:** *"Each DP layer takes a prefix minimum and adds `|x - a|`. Both operations preserve convexity and keep integer slopes. By storing only the slope inflection points in a left max-heap and a right min-heap, I never need to discretize the value axis, dropping time from `O(N^2)` to `O(N log N)`."*
- **Curveball Follow-Up:** *"What if we also need to reconstruct the actual optimal array `target[]`?"* Store `opt[i] = trick.GetLeftTop()` during the forward pass, then sweep backward clamping `target[i] = Math.Min(target[i + 1], opt[i])`.

---

## 🎲 Module 3 (Day 3): Combinatorial Game Theory — Sprague-Grundy MEX & XOR Nim-Sum

> 🐍 **Python Pairing:** Compare `ComputeMex` with the concise `mex(values)` function in [Week_17_Extended_Python_Complete.md](Week_17_Extended_Python_Complete.md#pattern-2-grundy-recurrence).

### Everyday Analogy: Turning Every Puzzle into a Stack of Poker Chips

Imagine playing three different turn-based board games at once where, on your turn, you pick *one* board and make a legal move. Checking every combined move across all three boards explodes exponentially. The Sprague-Grundy theorem gives you a magic translation: every independent impartial board position acts identically to a single pile of poker chips of size `g` (its Grundy number or "nimber"). Once every board is translated to a single integer `g`, combining the games is just bitwise XOR (`g1 ^ g2 ^ g3`): if identical bit powers pair up and cancel to zero, the player about to move is trapped in a losing position.

### Naive -> Bottleneck -> Optimal

- **Naive Baseline:** Run minimax DFS across the Cartesian product of all game states. Branching factors multiply, yielding exponential time `O(b^d)`.
- **Bottleneck:** Re-solving identical sub-positions and combining independent sub-games multiplicatively instead of independently.
- **Optimal:** Memoize each sub-game's Grundy number using `mex` (smallest non-negative integer absent from reachable next states) in `O(V + E)` time, then combine independent sub-games with XOR in `O(N)` time.

### Concrete Trace Table (Nim-Sum & Winning Move on Piles `[3, 4, 5]`)

`3 ^ 4 ^ 5 = 011 ^ 100 ^ 101 = 010` (binary `2 != 0`, so Player 1 has a winning move).

| Pile Index | Current Size `p` | `p ^ nimSum` (`p ^ 2`) | Strictly Smaller (`p ^ 2 < p`)? | Move Action |
| :--- | :--- | :--- | :--- | :--- |
| 0 | `3` (`011`) | `1` (`001`) | Yes (`1 < 3`) | Remove `2` chips from pile 0 -> `[1, 4, 5]` (`1^4^5 = 0`) |
| 1 | `4` (`100`) | `6` (`110`) | No (`6 > 4`) | Invalid (would add chips) |
| 2 | `5` (`101`) | `7` (`111`) | No (`7 > 5`) | Invalid (would add chips) |

### C# Implementation (.NET 8/9)

```csharp
using System;
using System.Collections.Generic;

namespace Week_17.Reference;

/// <summary>
/// Sprague-Grundy theorem helpers for two-player impartial games under normal play
/// (last player able to make a legal move wins).
/// </summary>
public static class GameTheoryEngine
{
    public readonly record struct NimAnalysis(
        bool IsFirstPlayerWinning,
        int NimSum,
        int WinningPileIndex,
        int RemoveCount);

    /// <summary>
    /// Computes MEX (minimum excluded non-negative integer) in O(K) time and O(K) space.
    /// Any reachable value >= values.Length can be ignored because the answer is at most values.Length.
    /// </summary>
    public static int ComputeMex(ReadOnlySpan<int> reachableValues)
    {
        int n = reachableValues.Length;
        Span<bool> seen = n <= 256 ? stackalloc bool[n + 1] : new bool[n + 1];

        foreach (int val in reachableValues)
        {
            if (val >= 0 && val <= n)
            {
                seen[val] = true;
            }
        }

        for (int g = 0; g <= n; g++)
        {
            if (!seen[g])
            {
                return g;
            }
        }

        return n + 1;
    }

    /// <summary>
    /// Computes the Grundy number (nimber) for every node in an impartial DAG game.
    /// Terminal nodes (no outgoing edges) automatically receive Grundy value 0 (losing position).
    /// </summary>
    public static int[] ComputeDagGrundyNumbers(int nodeCount, IReadOnlyList<int[]> adjacency)
    {
        int[] grundy = new int[nodeCount];
        Array.Fill(grundy, -1);

        int Solve(int node)
        {
            if (grundy[node] != -1)
            {
                return grundy[node];
            }

            int[] neighbors = adjacency[node];
            if (neighbors.Length == 0)
            {
                return grundy[node] = 0;
            }

            int[] childValues = new int[neighbors.Length];
            for (int i = 0; i < neighbors.Length; i++)
            {
                childValues[i] = Solve(neighbors[i]);
            }

            return grundy[node] = ComputeMex(childValues);
        }

        for (int i = 0; i < nodeCount; i++)
        {
            Solve(i);
        }

        return grundy;
    }

    /// <summary>
    /// Evaluates a classic Nim position (or combined Grundy values of independent sub-games).
    /// If winning, also returns the exact pile index and number of chips to remove.
    /// </summary>
    public static NimAnalysis AnalyzeNimState(ReadOnlySpan<int> piles)
    {
        int nimSum = 0;
        foreach (int pile in piles)
        {
            if (pile < 0)
            {
                throw new ArgumentOutOfRangeException(nameof(piles), "Pile sizes must be non-negative.");
            }

            nimSum ^= pile;
        }

        if (nimSum == 0)
        {
            return new NimAnalysis(false, 0, -1, 0);
        }

        // At least one pile has the highest set bit of nimSum; XORing it reduces that pile strictly.
        for (int i = 0; i < piles.Length; i++)
        {
            int target = piles[i] ^ nimSum;
            if (target < piles[i])
            {
                return new NimAnalysis(true, nimSum, i, piles[i] - target);
            }
        }

        return new NimAnalysis(true, nimSum, -1, 0);
    }
}
```

### Edge-Case Drills & Interview Talk-Track

- **Edge Case 1 — Misère Play (Last Move Loses):** Standard XOR fails *only* when every pile has size `<= 1`. In that endgame, you want an odd number of `1`s left for your opponent; otherwise play normal Nim!
- **Edge Case 2 — Cycles in Graph Games:** Sprague-Grundy applies directly to DAGs. If the game graph has cycles, players may draw forever, requiring retrograde analysis (BFS from losing states) instead of simple DFS.
- **45-Min Talk-Track:** *"Because both players share the same legal moves and sub-games do not interfere, the Sprague-Grundy theorem guarantees each independent component reduces to its `mex` nimber. Combining components is just a bitwise XOR pass in `O(N)` time."*
- **Curveball Follow-Up:** *"What if the game is Partisan (Player A and Player B have different legal moves)?"* Explain that Sprague-Grundy no longer applies directly—you would need Surreal Numbers / game values or explicit `(node, turn)` state DP.

---

## 🧮 Module 4 (Day 4): Combinatorics — Stars & Bars, Inclusion-Exclusion, Modular `nCr` & Lucas' Theorem

> 🐍 **Python Pairing:** See [Week_17_Extended_Python_Complete.md](Week_17_Extended_Python_Complete.md#pattern-3-combinatorics-helper) for Python's built-in `math.comb` whiteboard shortcut.

### Everyday Analogy: Candies, Venn Diagrams, and an Odometer

- **Stars & Bars:** Imagine dropping `n` identical candies (`*`) into `k` labeled jars using `k - 1` cardboard dividers (`|`). Every arrangement of stars and bars maps 1-to-1 to a valid distribution, so the answer is simply choosing where the dividers go: `C(n + k - 1, k - 1)`.
- **Inclusion-Exclusion (PIE):** Imagine counting people who like coffee *or* tea by adding both circles of a Venn diagram. People who like both got counted twice, so you subtract the overlap; for three circles you add back the center triple-overlap, alternating signs at every depth.
- **Lucas' Theorem:** When `N` is astronomical (`10^18`) and you only need `C(N, R) mod p` for a small prime `p`, read `N` and `R` like base-`p` odometer digits and multiply the tiny single-digit combinations `C(n_i, r_i) mod p`.

### Naive -> Bottleneck -> Optimal

- **Naive Baseline:** Build Pascal's triangle in `O(N * R)` time, or loop from `1` to `N` checking divisibility in `O(N * K)` time.
- **Bottleneck:** Recomputing factorials for every query, overflowing 64-bit integers during multiplication, or iterating to `10^18`.
- **Optimal:** Precompute factorials and modular inverse factorials once in `O(maxN)` time so every `nCr` and Stars & Bars query runs in `O(1)`. Use PIE bitmasks in `O(2^K * log N)` for divisibility counting and Lucas' Theorem in `O(p + log_p N)` for massive coordinates.

### C# Implementation (.NET 8/9)

```csharp
using System;

namespace Week_17.Reference;

/// <summary>
/// Production combinatorics toolkit supporting modular nCr, Stars & Bars,
/// Inclusion-Exclusion (PIE) divisibility counting, and Lucas' Theorem for N &lt;= 10^18.
/// </summary>
public sealed class CombinatoricsHelper
{
    public long Mod { get; }
    private readonly long[] _fact;
    private readonly long[] _invFact;

    /// <summary>
    /// Precomputes factorials and inverse factorials up to maxN in O(maxN) time.
    /// Requires mod to be a prime number so Fermat's Little Theorem holds.
    /// </summary>
    public CombinatoricsHelper(int maxN, long primeMod = 1_000_000_007L)
    {
        if (maxN < 0) throw new ArgumentOutOfRangeException(nameof(maxN));
        Mod = primeMod;

        _fact = new long[maxN + 1];
        _invFact = new long[maxN + 1];

        _fact[0] = 1;
        for (int i = 1; i <= maxN; i++)
        {
            _fact[i] = (long)((Int128)_fact[i - 1] * i % Mod);
        }

        // Compute only a single modular inverse at maxN, then walk backward in O(1) per entry.
        _invFact[maxN] = ModPow(_fact[maxN], Mod - 2, Mod);
        for (int i = maxN - 1; i >= 0; i--)
        {
            _invFact[i] = (long)((Int128)_invFact[i + 1] * (i + 1) % Mod);
        }
    }

    /// <summary>
    /// Binary exponentiation with Int128 intermediate multiplication to prevent overflow.
    /// </summary>
    public static long ModPow(long baseVal, long exponent, long mod)
    {
        long result = 1 % mod;
        long cur = ((baseVal % mod) + mod) % mod;

        while (exponent > 0)
        {
            if ((exponent & 1) == 1)
            {
                result = (long)((Int128)result * cur % mod);
            }

            cur = (long)((Int128)cur * cur % mod);
            exponent >>= 1;
        }

        return result;
    }

    /// <summary>
    /// Returns C(n, r) mod Mod in O(1) time.
    /// </summary>
    public long NcrMod(int n, int r)
    {
        if (r < 0 || r > n) return 0;
        if (n >= _fact.Length)
        {
            throw new ArgumentOutOfRangeException(nameof(n), $"Precomputed limit is {_fact.Length - 1}.");
        }

        Int128 res = _fact[n];
        res = res * _invFact[r] % Mod;
        res = res * _invFact[n - r] % Mod;
        return (long)res;
    }

    /// <summary>
    /// Stars &amp; Bars: number of non-negative integer solutions to x_1 + ... + x_bins = items.
    /// </summary>
    public long StarsAndBarsMod(int items, int bins)
    {
        if (bins <= 0 || items < 0) return 0;
        return NcrMod(items + bins - 1, bins - 1);
    }

    /// <summary>
    /// Inclusion-Exclusion Principle (PIE): counts integers in [1..limit] divisible by
    /// at least one number in divisors. Runs in O(2^K * log(limit)) time.
    /// </summary>
    public static long CountDivisibleInRange(long limit, ReadOnlySpan<long> divisors)
    {
        if (limit <= 0 || divisors.IsEmpty) return 0;

        int k = divisors.Length;
        if (k > 30)
        {
            throw new ArgumentException("Bitmask PIE supports up to 30 divisors.", nameof(divisors));
        }

        long total = 0;
        int subsetCount = 1 << k;

        for (int mask = 1; mask < subsetCount; mask++)
        {
            Int128 currentLcm = 1;
            int bits = 0;
            bool exceedsLimit = false;

            for (int i = 0; i < k; i++)
            {
                if ((mask & (1 << i)) == 0) continue;

                bits++;
                long d = divisors[i];
                if (d <= 0)
                {
                    throw new ArgumentOutOfRangeException(nameof(divisors), "Divisors must be positive.");
                }

                long g = Gcd((long)(currentLcm > long.MaxValue ? long.MaxValue : currentLcm), d);
                currentLcm = (currentLcm / g) * d;

                // Stop multiplying early as soon as LCM passes limit (contribution is 0).
                if (currentLcm > limit)
                {
                    exceedsLimit = true;
                    break;
                }
            }

            if (exceedsLimit) continue;

            long count = (long)(limit / currentLcm);
            // Odd subset sizes add; even subset sizes subtract.
            total += (bits & 1) == 1 ? count : -count;
        }

        return total;
    }

    /// <summary>
    /// Lucas' Theorem: computes C(n, r) mod primeMod for huge n, r (up to 10^18)
    /// when primeMod is a relatively small prime.
    /// </summary>
    public static long NcrLucasMod(long n, long r, int primeMod)
    {
        if (r < 0 || r > n) return 0;

        var smallHelper = new CombinatoricsHelper(primeMod - 1, primeMod);
        long result = 1;

        while (n > 0 || r > 0)
        {
            int ni = (int)(n % primeMod);
            int ri = (int)(r % primeMod);
            if (ri > ni) return 0;

            result = (long)((Int128)result * smallHelper.NcrMod(ni, ri) % primeMod);
            n /= primeMod;
            r /= primeMod;
        }

        return result;
    }

    private static long Gcd(long a, long b)
    {
        while (b != 0)
        {
            long temp = a % b;
            a = b;
            b = temp;
        }

        return a;
    }
}
```

### Edge-Case Drills & Interview Talk-Track

- **Edge Case 1 — Composite Modulus:** Fermat's Little Theorem (`a^(p-2) mod p`) works only when `p` is prime. For a composite modulus, you must factor `mod` and combine answers via the Chinese Remainder Theorem (CRT).
- **Edge Case 2 — LCM Overflow in PIE:** Computing `lcm(a, b) = (a / gcd(a, b)) * b` in `Int128` and breaking immediately when `currentLcm > limit` prevents silent wrap-around bugs.
- **Edge Case 3 — Positive vs. Non-Negative Stars & Bars:** If every bin requires at least 1 item (`x_i >= 1`), subtract `bins` from `items` first (`items' = items - bins`), then apply the non-negative formula.
- **45-Min Talk-Track:** *"Because queries repeat across large `N`, I precompute factorials and a single inverse factorial at `maxN`, sweeping backward to fill the rest in `O(N)`. For massive `N` modulo a small prime `p`, I decompose `N` and `R` in base `p` with Lucas' Theorem."*
- **Curveball Follow-Up:** *"What if `N` is `10^18` and `p` is `10^9 + 7` (too large for Lucas' table)?"* Explain that you would either check whether `R` is small (`O(R)` direct numerator/denominator loop) or note that standard interview problems constrain either `N <= 10^6` or `p <= 10^5`.

---

## 🧩 Module 5 (Day 5): Catalan Numbers — DP, Modular Closed Form & Exact `BigInteger`

> 🐍 **Python Pairing:** Pair this with the Catalan-number practice ladder in [Week_17_Extended_Python_Complete.md](Week_17_Extended_Python_Complete.md#practice-ladder).

### Everyday Analogy: Safe Paths That Never Cross the Diagonal

Imagine walking from `(0, 0)` to `(n, n)` on a city grid by only going **Right** (an open parenthesis `(`) or **Up** (a close parenthesis `)`). You are forbidden from ever stepping above the diagonal line `y = x` because that means closing a parenthesis you never opened. By André's Reflection Principle, every illegal path that touches the forbidden diagonal `y = x + 1` can be flipped across it to map 1-to-1 to a path ending at `(n - 1, n + 1)`. Subtracting those illegal paths from all `C(2n, n)` paths yields the classic closed form `C(n) = C(2n, n) / (n + 1)`.

### Naive -> Bottleneck -> Optimal

- **Naive Baseline:** Generate every valid parenthesis string or binary search tree recursively. That takes `O(4^N / sqrt(N))` time.
- **Bottleneck:** Computing `C[n]` by looping over all split points `i = 0..n-1` takes `O(N^2)` total time when we only need the count.
- **Optimal:** Use the closed-form formula `C(2n, n) / (n + 1)` with precomputed factorials for `O(N)` modular generation, or the multiplicative recurrence `C[n] = C[n - 1] * 2 * (2n - 1) / (n + 1)` with `BigInteger` for exact arbitrary-precision counts.

### Concrete Trace Table (`C[0]` through `C[5]`)

| `n` | `C[n]` | Balanced Parentheses (LC 22) | Unique BSTs (LC 96) | Polygon Triangulations (`n+2`-gon) |
| :--- | :--- | :--- | :--- | :--- |
| 0 | `1` | `""` | Empty tree | — |
| 1 | `1` | `"()"` | 1 root | Triangle (1 way) |
| 2 | `2` | `"()()"`, `"(())"` | 2 trees | Square (2 ways) |
| 3 | `5` | 5 strings | 5 trees | Pentagon (5 ways) |
| 4 | `14` | 14 strings | 14 trees | Hexagon (14 ways) |
| 5 | `42` | 42 strings | 42 trees | Heptagon (42 ways) |

### C# Implementation (.NET 8/9)

```csharp
using System;
using System.Numerics;

namespace Week_17.Reference;

/// <summary>
/// Generates Catalan numbers using three interview-ready strategies:
/// 1. O(N^2) DP recurrence (matches Unique BSTs / LC 96 intuition).
/// 2. O(N) modular closed form C(2n, n) / (n + 1) mod p.
/// 3. O(N) exact arbitrary-precision BigInteger sequence (no overflow at N >= 36).
/// </summary>
public static class CatalanGenerator
{
    /// <summary>
    /// Computes C[0..maxN] mod primeMod via DP: C[n] = sum(C[i] * C[n - 1 - i]).
    /// Time: O(maxN^2), Auxiliary/Output Space: O(maxN).
    /// </summary>
    public static long[] GenerateDpMod(int maxN, long primeMod = 1_000_000_007L)
    {
        if (maxN < 0) throw new ArgumentOutOfRangeException(nameof(maxN));

        long[] catalan = new long[maxN + 1];
        catalan[0] = 1;

        for (int n = 1; n <= maxN; n++)
        {
            Int128 sum = 0;
            for (int left = 0; left < n; left++)
            {
                int right = n - 1 - left;
                sum += (Int128)catalan[left] * catalan[right];
                if (sum >= (Int128)primeMod * primeMod)
                {
                    sum %= primeMod;
                }
            }

            catalan[n] = (long)(sum % primeMod);
        }

        return catalan;
    }

    /// <summary>
    /// Computes C[0..maxN] mod primeMod using C[n] = C(2n, n) * inv(n + 1) mod primeMod.
    /// Time: O(maxN), Auxiliary Space: O(maxN) for factorials, Output Space: O(maxN).
    /// </summary>
    public static long[] GenerateClosedFormMod(int maxN, long primeMod = 1_000_000_007L)
    {
        if (maxN < 0) throw new ArgumentOutOfRangeException(nameof(maxN));

        var comb = new CombinatoricsHelper(2 * maxN, primeMod);
        long[] catalan = new long[maxN + 1];

        for (int n = 0; n <= maxN; n++)
        {
            long centralBinom = comb.NcrMod(2 * n, n);
            long invNPlusOne = CombinatoricsHelper.ModPow(n + 1, primeMod - 2, primeMod);
            catalan[n] = (long)((Int128)centralBinom * invNPlusOne % primeMod);
        }

        return catalan;
    }

    /// <summary>
    /// Computes exact Catalan numbers C[0..maxN] using BigInteger so values never overflow
    /// (64-bit signed long overflows starting at C[36]).
    /// Recurrence: C[n] = C[n - 1] * 2 * (2n - 1) / (n + 1).
    /// </summary>
    public static BigInteger[] GenerateExactBigInt(int maxN)
    {
        if (maxN < 0) throw new ArgumentOutOfRangeException(nameof(maxN));

        BigInteger[] catalan = new BigInteger[maxN + 1];
        catalan[0] = BigInteger.One;

        for (int n = 1; n <= maxN; n++)
        {
            // Division is always exact because every Catalan number is an integer.
            catalan[n] = catalan[n - 1] * 2 * (2 * n - 1) / (n + 1);
        }

        return catalan;
    }
}
```

### Edge-Case Drills & Interview Talk-Track

- **Edge Case 1 — Rapid Growth & Overflow:** Catalan numbers grow roughly like `4^N / (N^(3/2) * sqrt(pi))`. Signed 64-bit `long` overflows at `C[36]`, so always use modular arithmetic or `BigInteger`.
- **Edge Case 2 — Modular Division:** Never write `C(2n, n) / (n + 1) % mod`. Always multiply by the modular inverse `ModPow(n + 1, mod - 2, mod)`.
- **45-Min Talk-Track:** *"Whenever I see structures split cleanly into independent left and right sub-structures of sizes `i` and `n - 1 - i`—like BST roots or balanced parentheses—I recognize the Catalan recurrence immediately. For counting up to `N = 10^5`, I jump straight to `C(2n, n) * inv(n + 1) mod p` in `O(N)`."*
- **Curveball Follow-Up:** *"What if the interviewer asks you to actually enumerate all strings (LC 22), not just count them?"* Explain that counting takes `O(N)` via Catalan numbers, while enumerating all valid strings has an output lower bound of `O(N * C[N])` and requires backtracking with `open <= n` and `close <= open`.

---

## 🧪 Minimal Runnable Verification Harness

Paste this driver into a .NET 8/9 console project alongside the classes above to sanity-check every module locally:

```csharp
using System;
using Week_17.Reference;

// 1. Convex Hull Trick check
var cht = new MonotoneLowerConvexHull();
cht.AddLine(3, 0);
cht.AddLine(2, 5); // dominated by (3,0) and (1,6)
cht.AddLine(1, 6);
Console.WriteLine($"CHT x=1 -> {cht.QueryMin(1)} (expected 3)");
Console.WriteLine($"CHT x=4 -> {cht.QueryMin(4)} (expected 10)");
Console.WriteLine($"CHT x=6 -> {cht.QueryMin(6)} (expected 12)");

// 2. Slope Trick check
Console.WriteLine($"SlopeTrick [3,1,2] -> {SlopeTrick.MinCostNonDecreasing(new long[] { 3, 1, 2 })} (expected 2)");

// 3. Sprague-Grundy / Nim check
var nim = GameTheoryEngine.AnalyzeNimState(new[] { 3, 4, 5 });
Console.WriteLine($"Nim [3,4,5] winning={nim.IsFirstPlayerWinning}, remove {nim.RemoveCount} from pile {nim.WinningPileIndex}");

// 4. Combinatorics check
var comb = new CombinatoricsHelper(20);
Console.WriteLine($"Stars&Bars(5 items, 3 bins) -> {comb.StarsAndBarsMod(5, 3)} (expected 21)");
Console.WriteLine($"PIE [1..100] div by 2 or 3 -> {CombinatoricsHelper.CountDivisibleInRange(100, new long[] { 2, 3 })} (expected 67)");
Console.WriteLine($"Lucas C(1000, 3) mod 7 -> {CombinatoricsHelper.NcrLucasMod(1000, 3, 7)}");

// 5. Catalan check
var cat = CatalanGenerator.GenerateClosedFormMod(5);
Console.WriteLine($"Catalan[0..5] -> [{string.Join(", ", cat)}] (expected [1, 1, 2, 5, 14, 42])");
```

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [🐍 Python Companion](Week_17_Extended_Python_Complete.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
