# 📘 Week 19 Complete Playbook: Mock Interviews & Senior Interview Mastery

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [Day 1 →](Week_19_Day_01_Mock_Arrays_Strings_Instructional.md)
> 
> 💡 **Instructor Note:** *This playbook serves as the operational command center for Tier-1 algorithmic mock interviews. It codifies the 4-pillar senior evaluation rubric, 3-tiered hint progressions, 45-minute verbal pacing, and weakness diagnosis remediation strategies.*

---

## 🎯 Executive Summary & 5-Day Roadmap

Think of this playbook as your command center for the final stretch of interview prep. Instead of memorizing isolated solutions, you and I are going to focus on how senior engineers actually *execute* under 45-minute interview pressure: clarifying boundaries early, spotting the core pattern from first principles, defending time and space trade-offs, and writing clean, defensive code.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    D1["📅 Day 1<br/>Arrays & Strings<br/>(LC 42, LC 3)"] --> D2["🌳 Day 2<br/>Trees & Graphs<br/>(Binary Lifting, Topo Sort)"]
    D2 --> D3["⚡ Day 3<br/>DP & Greedy<br/>(LC 72, LC 45)"]
    D3 --> D4["⚙️ Day 4<br/>Mixed & Systems<br/>(Sliding Max, LRU)"]
    D4 --> D5["🎯 Day 5<br/>Diagnosis & Strategy<br/>(LC 4, Offer Bar)"]

    style D1 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style D2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style D3 fill:#fff8e1,stroke:#f57c00,color:#e65100
    style D4 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style D5 fill:#fce4ec,stroke:#c2185b,color:#880e4f
```

- **Day 1 — Arrays, Strings & Two-Pointers:** Build speed on in-place pointer scans and zero-allocation sliding windows using **Trapping Rain Water (LC 42)** and **Longest Substring Without Repeating Characters (LC 3)** (`O(N)` time, `O(1)` or stack-allocated space).
- **Day 2 — Trees & Directed Graphs:** Master **Binary Lifting LCA** (`O(log N)` ancestor queries) and **Kahn's Topological Sort** with explicit cycle-detection checks.
- **Day 3 — Dynamic Programming & Greedy:** Compress 2D DP tables down to cache-friendly 1D rolling arrays in **Edit Distance (LC 72)** and prove greedy step choices in **Jump Game II (LC 45)**.
- **Day 4 — Mixed Paradigms & Systems Scaling:** Combine monotonic deques for **Sliding Window Maximum** with sentinel-backed doubly-linked lists for **LRU Cache** hygiene.
- **Day 5 — Weakness Diagnosis & Offer Strategy:** Conquer **Median of Two Sorted Arrays (LC 4)** using binary search partition cuts (`O(log(min(M, N)))`) and eliminate the 6 most common senior interview failure modes.

---

## 🧠 Pattern Decision Matrix

When you read a new problem in a live interview, your first job is to match the problem's clues to the right tool. Use this table as a quick-reference cheat sheet to connect what the prompt is asking for with the pattern, complexity target, and senior-level proof interviewers expect to hear.

| Problem Indicator / Systems Requirement | Recommended Approach | Time Complexity | Auxiliary Space | Key Architectural Anchor | Senior Interview Calibration Bar |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Water Trapping / Container Boundaries** | **Opposing Two-Pointers** | `O(N)` | `O(1)` strict | Stream elevation pooling, financial volatility bounds | **L5 Bar: Prove water level is bounded by strictly shorter wall.** |
| **Unique Substrings / Streaming Windows** | **Direct-Address Sliding Window** | `O(N)` | `O(Sigma)` (stackalloc) | Network packet inspection, string deduplication | **L5 Bar: Zero-allocation stackalloc ASCII table.** |
| **Static Tree Path LCA Under Heavy Query Load**| **Binary Lifting Ancestors** | `O(N log N)` prep, `O(log N)` query | `O(N log N)` (~7 MB) | Distributed organizational hierarchy permissions | **L5 Bar: Power-of-two binary decomposition jumps.** |
| **Dependency Resolution / Build Order** | **Kahn's Topological Sort** | `O(V + E)` | `O(V + E)` queue | Package managers (npm, NuGet), build graphs (Bazel) | **L5 Bar: Explicit cycle detection invariant check.** |
| **String Alignment / Edit Distance** | **1D Rolling Array DP** | `O(M * N)` | `O(min(M, N))` (~20 KB)| DNA sequencing, fuzzy query matching | **L5 Bar: 100% L1 cache residency, scalar diagonal swap.** |
| **Interval Reaching / Minimum Steps** | **Greedy Horizon Expansion** | `O(N)` | `O(1)` (3 registers) | Network packet hopping, routing hops | **L5 Bar: Exchange argument proving global optimality.** |
| **Sliding Window Extremes (Min/Max)** | **Monotonic Deque** | `O(N)` total (`O(1)` amortized) | `O(K)` indices | Time-series outlier detection, trading tick max | **L5 Bar: Domination principle, amortized 2N operations.** |
| **In-Memory Cache with Fast Eviction** | **DLL + Hash Map with Sentinels**| `O(1)` get and put | `O(Capacity)` nodes | Storage buffer pools, memcached slabs | **L5 Bar: Sentinel dummy nodes, clean contract safety.** |
| **Median of Two Sorted Data Streams** | **Binary Search Partition Cut** | `O(log(min(M, N)))` | `O(1)` strict | Distributed database run-merging (RocksDB) | **L5/L6 Bar: Sentinel +/-inf, binary search shorter array.** |

---

## 📊 The 4-Pillar Senior Evaluation Rubric Master Matrix

At the senior and staff levels (Google L5/L6, Meta E5/E6, Amazon SDE-III, Stripe L3/L4), passing all test cases is only the baseline. Hiring committees grade you across four specific pillars—use this rubric after every mock session to spot whether you are operating at Level 3 (Senior) or still slipping into Level 2 habits.

| Evaluation Dimension | Unsatisfactory (Level 1) | Developing (Level 2) | Senior Standard (Level 3 - L5 Bar) | Staff / Principal Bar (Level 4 - L6 Bar) |
| :--- | :--- | :--- | :--- | :--- |
| **1. Problem Formulation** | Jumps into random coding without proving correctness; misses problem core. | Proposes brute force; arrives at optimal pattern only with heavy hints. | **Proactively derives optimal invariant aloud; verifies Big-O before touching code.** | Formulates problem as domain primitive; discusses generalized variants or distributed streaming extensions. |
| **2. Boundary Questioning** | Ignores array bounds, null contracts, empty inputs, and integer overflow. | Asks generic questions ("What are the constraints?") without deduction. | **Identifies specific edge cases (empty inputs, single elements, odd/even parity, 64-bit limits).** | Quantifies hardware cache lines, branch prediction penalty, and memory alignment constraints. |
| **3. Space/Time Trade-offs** | Implements quadratic or exponential solutions; unable to optimize space. | Achieves optimal time but accepts excessive heap allocations (`O(N)` where `O(1)` is possible). | **Compresses auxiliary memory to `O(1)` or L1 cache resident buffers; proves amortized bounds.** | Proves mathematical lower bounds; evaluates lock-free atomics and vectorization potential. |
| **4. Clean Code & Hygiene** | Spaghetti conditional branches; off-by-one errors; memory leaks; unhandled nulls. | Working code but repeats logic; clumsy naming; redundant nested loops. | **Production-grade code: sentinel nodes, modular helpers, descriptive names, zero unhandled nulls.** | Idiomatic modern code (.NET 8/9 spans, Pythonic typing), zero GC pressure, defensive contract assertions. |

---

## 🧭 The 3-Tiered Hint Request Protocol

During live interviews, getting stuck is normal; freezing or guessing blindly is fatal. Senior candidates leverage hints strategically without signaling dependency by framing questions around constraints, invariants, and concrete mechanics:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    L1["🔍 Level 1: Gentle Nudge<br/>Verify performance goals (e.g., Q = 10^5 -&gt; sub-linear?)<br/>Signals architectural intentionality"] --> L2["🧱 Level 2: Structural Anchor<br/>Confirm row/state compression direction<br/>Demonstrates mastery while aligning with interviewer"]
    L2 --> L3["🛠️ Level 3: Tactical Code Unblock<br/>Trace virtual sentinels (-inf / +inf) together<br/>Turns a potential bug into collaborative design"]

    style L1 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style L2 fill:#fff8e1,stroke:#f57c00,color:#e65100
    style L3 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

---

## 🎙️ The 45-Minute Senior Interview Execution Timeline

A 45-minute interview moves fast, and pacing mistakes are one of the easiest ways to lose points on a problem you actually know how to solve. Use this time-boxed breakdown so you never spend 25 minutes on brute force or run out of time before testing edge cases.

| Time Window | Phase | Candidate Action & Verbal Script |
| :--- | :--- | :--- |
| `00:00 - 05:00` | **Clarification & Invariant Gate** | Restate the problem in your own words. Probe constraints (input sizes, negative values, null/empty inputs) and state the input/output contract defensively. |
| `05:00 - 15:00` | **Formulation & Architecture Defense** | State the brute-force Big-O aloud first, then derive the optimal invariant (domination, partition, monotonic scan). Agree on target Time and Space bounds before writing any code. |
| `15:00 - 30:00` | **Live Defensive Implementation** | Write fast-path guard clauses first, keep helpers modular, use sentinel nodes where helpful to eliminate null checks, and narrate your intent line by line. |
| `30:00 - 40:00` | **Edge Cases & Dry Run** | Step through a non-trivial example manually, then verify empty inputs, single elements, duplicates, and extreme bounds. Fix off-by-one bugs proactively. |
| `40:00 - 45:00` | **Systems Scaling & Synthesis** | Summarize final Time and Space bounds rigorously, propose distributed extensions (sharding, caching, locks), and ask 2–3 thoughtful architectural questions. |

---

## 💻 Senior Interview Reference Implementation (Live Defensive Coding Standard)

To see how these habits look in practice, let's walk through **Trapping Rain Water (LC 42)** together from first principles before writing a single line of code.

### 1. Physical Analogy & Naive Baseline
Imagine looking at a row of uneven canyon walls during a rainstorm. Water can only pool above a bar if there is a taller wall on *both* its left and its right—just like filling a bucket where the **shorter rim** determines when water spills over. At any index `i`, the water trapped directly above bar `i` is `min(max_left, max_right) - height[i]` (or `0` if that value is negative).

- **Naive Baseline:** For every index `i`, scan left to find `max_left` and scan right to find `max_right`. That works, but it takes `O(N^2)` time because we keep re-scanning the exact same bars over and over.
- **Better (`O(N)` Time, `O(N)` Space):** Precompute two arrays (`prefixMax` and `suffixMax`) in two passes. That eliminates the repeated scans, but still allocates `O(N)` extra heap memory.

### 2. Pattern Pivot & Visual Proof (`O(1)` Space)
Can we do better? Instead of storing full `prefixMax` and `suffixMax` arrays, place two opposing pointers at the outer edges: `left = 0` and `right = N - 1`, tracking `leftMax` and `rightMax` as we walk inward.

Why is it safe to advance only one pointer at a time? Suppose `height[left] <= height[right]`. Because `height[right]` is already at least as tall as `height[left]` (and `leftMax` only grows from bars on the left), we know for certain that *some* wall on the right is at least as tall as `leftMax` whenever `leftMax <= height[right]`. More directly, if `height[left] <= height[right]`, then `leftMax` is the guaranteed bottleneck for `left`—the water level at `left` cannot possibly be limited by the right side! Symmetrically, when `height[right] < height[left]`, `rightMax` is the guaranteed bottleneck for `right`. Each step advances one pointer inward until `left == right`, so every bar is processed once.

### 3. Explicit Complexity Breakdown
- **Time Complexity:** `O(N)` — `left` and `right` together take `N - 1` steps across the array.
- **Auxiliary Space:** `O(1)` — only 5 scalar variables (`left`, `right`, `leftMax`, `rightMax`, `totalWater`).
- **Output Space:** `O(1)` — returns a single integer total.

### 4. What to Say Out Loud
> *"I can precompute prefix and suffix maximums in `O(N)` time and `O(N)` space, but we can compress space to `O(1)` using two pointers from both ends. Because trapped water is always capped by the shorter bounding wall, whenever `height[left] <= height[right]`, I know the right side already has a wall tall enough to support `leftMax`, so I can safely compute water at `left` and advance inward."*

### 5. Concrete Dry-Run Trace (`height = [0, 1, 0, 2, 1, 0, 1, 3]`)

| Step | `left` | `right` | Comparison (`h[left]` vs `h[right]`) | `leftMax` | `rightMax` | Action & Water Added | `totalWater` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `1` | `0` | `7` | `0 <= 3` (process `left`) | `0 -> 0` | `0` | `0 >= leftMax`: update `leftMax = 0`, `left++` | `0` |
| `2` | `1` | `7` | `1 <= 3` (process `left`) | `0 -> 1` | `0` | `1 >= leftMax`: update `leftMax = 1`, `left++` | `0` |
| `3` | `2` | `7` | `0 <= 3` (process `left`) | `1` | `0` | `0 < 1`: add `1 - 0 = 1`, `left++` | `1` |
| `4` | `3` | `7` | `2 <= 3` (process `left`) | `1 -> 2` | `0` | `2 >= leftMax`: update `leftMax = 2`, `left++` | `1` |
| `5` | `4` | `7` | `1 <= 3` (process `left`) | `2` | `0` | `1 < 2`: add `2 - 1 = 1`, `left++` | `2` |
| `6` | `5` | `7` | `0 <= 3` (process `left`) | `2` | `0` | `0 < 2`: add `2 - 0 = 2`, `left++` | `4` |
| `7` | `6` | `7` | `1 <= 3` (process `left`) | `2` | `0` | `1 < 2`: add `2 - 1 = 1`, `left++` | `5` |
| `8` | `7` | `7` | `left == right` (stop) | `2` | `0` | Loop terminates, return `5` | `5` |

- **Edge Cases Checked:** Empty array `[]` and fewer than 3 bars (e.g., `[5, 2]`) return `0` immediately via the guard clause; 64-bit accumulation prevents overflow on large bar heights.

### C# (.NET 8/9) — `O(N)` Time, `O(1)` Auxiliary Space

```csharp
using System;
using System.Diagnostics;

namespace Week19.MockMastery;

public static class RainWaterSolver
{
    /// <summary>
    /// Computes total trapped rainwater using opposing two-pointers.
    /// Invariant: Water above a bar is strictly bounded by min(leftMax, rightMax).
    /// By always advancing the pointer on the side with the smaller max wall,
    /// we guarantee that the opposite side already has a wall at least as tall.
    /// </summary>
    public static int Trap(ReadOnlySpan<int> height)
    {
        // Fast-path guard clause: fewer than 3 bars cannot form a basin.
        if (height.Length < 3)
        {
            return 0;
        }

        int left = 0;
        int right = height.Length - 1;
        int leftMax = 0;
        int rightMax = 0;
        long totalWater = 0; // Accumulate in 64-bit to guard against intermediate overflow.

        while (left < right)
        {
            if (height[left] <= height[right])
            {
                // leftMax is guaranteed <= height[right] <= rightMax, so leftMax is the bottleneck.
                if (height[left] >= leftMax)
                {
                    leftMax = height[left];
                }
                else
                {
                    totalWater += leftMax - height[left];
                }
                left++;
            }
            else
            {
                // rightMax is strictly the bottleneck for the right pointer.
                if (height[right] >= rightMax)
                {
                    rightMax = height[right];
                }
                else
                {
                    totalWater += rightMax - height[right];
                }
                right--;
            }
        }

        return checked((int)totalWater);
    }

    public static void Main()
    {
        Debug.Assert(Trap(Array.Empty<int>()) == 0, "Empty input should trap 0");
        Debug.Assert(Trap(new[] { 5, 2 }) == 0, "Fewer than 3 bars should trap 0");
        Debug.Assert(Trap(new[] { 0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1 }) == 6, "Standard LC 42 case");
        Debug.Assert(Trap(new[] { 4, 2, 0, 3, 2, 5 }) == 9, "Deep valley case");
        Console.WriteLine("C# RainWaterSolver: All edge-case assertions passed.");
    }
}
```

### Python (3.11+) — `O(N)` Time, `O(1)` Auxiliary Space

```python
from typing import Sequence


def trap_rain_water(height: Sequence[int]) -> int:
    """
    Compute total trapped rainwater using opposing two-pointers in O(N) time and O(1) space.

    Why it works:
    Water at any index is bounded by min(max_left, max_right) - height[i].
    Whenever height[left] <= height[right], the right side already has a wall
    at least as tall as height[left], so left_max alone determines the water level at left.
    """
    # Fast-path guard clause: fewer than 3 bars cannot hold water.
    if not height or len(height) < 3:
        return 0

    left = 0
    right = len(height) - 1
    left_max = 0
    right_max = 0
    total_water = 0

    while left < right:
        if height[left] <= height[right]:
            # left_max is the guaranteed bottleneck for position `left`.
            if height[left] >= left_max:
                left_max = height[left]
            else:
                total_water += left_max - height[left]
            left += 1
        else:
            # right_max is the guaranteed bottleneck for position `right`.
            if height[right] >= right_max:
                right_max = height[right]
            else:
                total_water += right_max - height[right]
            right -= 1

    return total_water


if __name__ == "__main__":
    assert trap_rain_water([]) == 0, "Empty input should trap 0"
    assert trap_rain_water([5, 2]) == 0, "Fewer than 3 bars should trap 0"
    assert trap_rain_water([0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]) == 6, "Standard LC 42 case"
    assert trap_rain_water([4, 2, 0, 3, 2, 5]) == 9, "Deep valley case"
    print("Python trap_rain_water: All edge-case assertions passed.")
```

---

## 🛠️ The 6 Senior Failure Archetypes & Remediations

1. **The Brute-Force Rusher:** Implements naive recursion immediately without thinking.
   - *Remediation:* Enforce the **5-Minute Invariant Gate**. Write Big-O bounds on paper before code.
2. **The Silent Implementer:** Types silently for 15 minutes, surprising the interviewer with broken code.
   - *Remediation:* Speak in **Intent-Action pairs**: "I am now writing the while loop to contract the left window pointer."
3. **The Off-By-One Magnet:** Struggles with `<` vs `<=`, `mid` vs `mid + 1`.
   - *Remediation:* Always define whether search intervals are closed `[low, high]` or half-open `[low, high)`, and test with `N = 1` and `N = 2`.
4. **The Over-Engineer:** Implements complex trees when two pointers suffice.
   - *Remediation:* **Occam's Algorithmic Razor**. Always start with the simplest primitive matching the asymptotic requirement.
5. **The Complexity Guesser:** Hesitates or guesses Big-O bounds.
   - *Remediation:* **Operation Accounting**. Explicitly tally insertions, deletions, and loop iterations to prove amortized bounds.
6. **The Frozen Staller:** Shuts down when an invariant fails.
   - *Remediation:* Fall back to the **3-Tiered Hint Protocol**. State what is known, what is failing, and ask a targeted structural question.

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [Day 1 →](Week_19_Day_01_Mock_Arrays_Strings_Instructional.md)
