# DSA Traversal & Problem Solving Curriculum 2.0

Welcome to the core traversal curriculum. Rather than memorizing isolated solutions, these guides train you to recognize **physical mental models**, **state transitions**, and **pointer rules** so you can derive optimal algorithms from first principles under live FAANG interview pressure.

Every guide in this sequence follows a consistent progression: start with a naive brute-force baseline, spot the repeated work, introduce an intuitive hook, trace it by hand, and finish with production-ready C# and Python implementations.

---

## How to Pick the Right Traversal Pattern

When you see an unfamiliar interview problem, start by asking what shape the data has and what the problem is asking you to track. Use this decision flowchart to narrow down the right guide before writing a single line of code:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start["🔍 Unseen Interview Problem"] --> Shape{"📦 What is the input shape?"}
    Shape -->|"Linear (Array / String)"| Linear{"🎯 Sorted or Contiguous?"}
    Shape -->|"Hierarchical / Network"| GraphType{"🌳 Tree or Graph?"}
    Shape -->|"Choices / Optimization"| Opt{"⚡ Greedy or Overlapping?"}

    Linear -->|"Sorted / Target Search"| BS["🧭 Binary Search / Two Pointers"]
    Linear -->|"Contiguous Subarray"| SW["🪟 Sliding Window / Prefix Sums"]
    GraphType -->|"Tree / Hierarchy"| Tree["🌲 DFS / BFS / Tries"]
    GraphType -->|"General Graph / Grid"| Graph["🕸️ BFS / DFS / Union-Find"]
    Opt -->|"All Combinations"| BT["🔀 Backtracking"]
    Opt -->|"Optimal Substructure"| DP["🧩 Greedy / Dynamic Programming"]

    style Start fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Shape fill:#fff3e0,stroke:#f57c00,color:#e65100
    style Linear fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style GraphType fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
    style Opt fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style BS fill:#e0f7fa,stroke:#00838f,color:#004d40
    style SW fill:#e0f7fa,stroke:#00838f,color:#004d40
    style Tree fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Graph fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style BT fill:#fff8e1,stroke:#fbc02d,color:#f57f17
    style DP fill:#fff8e1,stroke:#fbc02d,color:#f57f17
```

---

## Complete Mastery Guides (Ordered Study Sequence)

Work through the guides in order to build your pattern vocabulary layer by layer:

- **01. Arrays**: [arrays_mastery_guide.md](01_arrays/arrays_mastery_guide.md)
- **02. Strings**: [strings_mastery_guide.md](02_strings/strings_mastery_guide.md)
- **03. Hashing**: [hashing_mastery_guide.md](03_hashing/hashing_mastery_guide.md)
- **04. Linked Lists**: [linked_lists_mastery_guide.md](04_linked_lists/linked_lists_mastery_guide.md)
- **05. Two Pointers**: [two_pointers_mastery_guide.md](05_two_pointers/two_pointers_mastery_guide.md)
- **06. Sliding Window**: [sliding_window_mastery_guide.md](06_sliding_window/sliding_window_mastery_guide.md)
- **07. Binary Search**: [binary_search_mastery_guide.md](07_binary_search/binary_search_mastery_guide.md)
- **08. Prefix Sums**: [prefix_sums_mastery_guide.md](08_prefix_sums/prefix_sums_mastery_guide.md)
- **09. Stacks**: [stacks_mastery_guide.md](09_stacks/stacks_mastery_guide.md)
- **10. Monotonic Stack**: [monotonic_stack_mastery_guide.md](10_monotonic_stack/monotonic_stack_mastery_guide.md)
- **11. Queues**: [queues_mastery_guide.md](11_queues/queues_mastery_guide.md)
- **12. Trees**: [trees_mastery_guide.md](12_trees/trees_mastery_guide.md)
- **13. Graphs**: [graphs_mastery_guide.md](13_graphs/graphs_mastery_guide.md)
- **14. Heaps**: [heaps_mastery_guide.md](14_heaps/heaps_mastery_guide.md)
- **15. Tries**: [tries_mastery_guide.md](15_tries/tries_mastery_guide.md)
- **16. Union-Find**: [union_find_mastery_guide.md](16_union_find/union_find_mastery_guide.md)
- **17. Sorting**: [sorting_mastery_guide.md](17_sorting/sorting_mastery_guide.md)
- **18. Intervals**: [intervals_mastery_guide.md](18_intervals/intervals_mastery_guide.md)
- **19. Greedy**: [greedy_mastery_guide.md](19_greedy/greedy_mastery_guide.md)
- **20. Dynamic Programming**: [dynamic_programming_mastery_guide.md](20_dynamic_programming/dynamic_programming_mastery_guide.md)
- **21. Backtracking**: [backtracking_mastery_guide.md](21_backtracking/backtracking_mastery_guide.md)
- **22. Matrix**: [matrix_mastery_guide.md](22_matrix/matrix_mastery_guide.md)
- **23. Bit Manipulation**: [bit_manipulation_mastery_guide.md](23_bit_manipulation/bit_manipulation_mastery_guide.md)
- **Quick Reference**: [string_array_traversal_cheatsheet.md](string_array_traversal_cheatsheet.md)

---

## The Curriculum Method in Action: A Quick Traversal Warm-Up

To see how these guides turn a brute-force idea into an optimal linear pass, consider a classic warm-up: **Find the maximum sum of any contiguous subarray of size `K` in an integer array `nums`**.

### 1. From Naive to Optimal
- **Naive Baseline:** For every starting index `i` from `0` to `N - K`, loop through the next `K` elements and sum them up. Because each window recomputes `K - 1` overlapping additions, this takes `O(N * K)` time.
- **Spotting the Bottleneck:** When the window shifts right by one slot, `K - 1` elements stay the exact same. Only one element leaves on the left and one new element enters on the right.
- **Intuitive Hook (Sliding Window):** Imagine a physical picture frame of width `K` sliding across a row of numbers. Instead of recounting every number inside the frame after each step, subtract the number that just exited the left edge and add the number that just entered the right edge.

### 2. Step-by-Step Trace
Given `nums = [2, 1, 5, 1, 3, 2]` and `K = 3`:

| Step | Window Range | Window Elements | Current Sum | Max Sum | Action |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `[0..2]` | `[2, 1, 5]` | `8` | `8` | Build initial window of size `K` |
| 2 | `[1..3]` | `[1, 5, 1]` | `8 - 2 + 1 = 7` | `8` | Slide right: drop `nums[0]`, add `nums[3]` |
| 3 | `[2..4]` | `[5, 1, 3]` | `7 - 1 + 3 = 9` | `9` | Slide right: drop `nums[1]`, add `nums[4]` |
| 4 | `[3..5]` | `[1, 3, 2]` | `9 - 5 + 2 = 6` | `9` | Slide right: drop `nums[2]`, add `nums[5]` |

### 3. Explicit Complexity Analysis
- **Time Complexity:** `O(N)`, where `N` is the length of `nums`. Each element is added once and subtracted at most once, so the work per element is constant.
- **Auxiliary Space:** `O(1)`. Only a few scalar variables (`windowSum`, `maxSum`, loop index) are stored regardless of input size.
- **Output Space:** `O(1)` (a single `long` / `int` return value).

### 4. Complete Idiomatic Implementations

#### C# (.NET 8/9)
```csharp
using System;

public static class TraversalWarmup
{
    /// <summary>
    /// Computes the maximum sum of any contiguous subarray of length k.
    /// Uses long for the running sum to guard against 32-bit integer overflow.
    /// </summary>
    public static long MaxSubarraySumOfSizeK(int[] nums, int k)
    {
        // Guard clauses for invalid inputs or impossible window sizes.
        if (nums is null || nums.Length == 0)
        {
            throw new ArgumentException("Input array must not be null or empty.", nameof(nums));
        }

        if (k <= 0 || k > nums.Length)
        {
            throw new ArgumentOutOfRangeException(nameof(k), "Window size k must be between 1 and nums.Length.");
        }

        // Step 1: Build the initial window sum over indices [0 .. k - 1].
        long windowSum = 0;
        for (int i = 0; i < k; i++)
        {
            windowSum += nums[i];
        }

        long maxSum = windowSum;

        // Step 2: Slide the frame one step at a time from index k to nums.Length - 1.
        // Subtract the element leaving on the left (i - k) and add the incoming element (i).
        for (int i = k; i < nums.Length; i++)
        {
            windowSum += nums[i] - nums[i - k];
            if (windowSum > maxSum)
            {
                maxSum = windowSum;
            }
        }

        return maxSum;
    }
}
```

#### Python (3.11+)
```python
from typing import Sequence


def max_subarray_sum_of_size_k(nums: Sequence[int], k: int) -> int:
    """Return the maximum sum of any contiguous subarray of length k."""
    # Guard clauses for invalid inputs or impossible window sizes.
    if not nums:
        raise ValueError("Input sequence must not be empty.")
    if k <= 0 or k > len(nums):
        raise ValueError(f"Window size k ({k}) must be between 1 and {len(nums)}.")

    # Step 1: Build the initial window sum over indices [0 .. k - 1].
    window_sum = sum(nums[:k])
    max_sum = window_sum

    # Step 2: Slide the frame right, dropping nums[i - k] and adding nums[i].
    for i in range(k, len(nums)):
        window_sum += nums[i] - nums[i - k]
        if window_sum > max_sum:
            max_sum = window_sum

    return max_sum
```
