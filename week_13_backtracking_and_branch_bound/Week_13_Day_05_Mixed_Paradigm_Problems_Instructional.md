# 📘 WEEK 13 DAY 5: MIXED PARADIGM PROBLEMS — THE SENIOR INTERVIEW PLAYBOOK

> 🧭 **Navigation:** [← Previous Day](Week_13_Day_04_Amortized_Analysis_Instructional.md) • [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [Next: Week 14 →](../week_14_matrix_backtracking_bits/README.md)
> 
> 💡 **Instructor Note:** *In senior and Staff FAANG bar-raiser interviews, problems rarely yield to a single isolated paradigm. The difference between passing and failing is recognizing hybrid patterns: Meet-in-the-Middle (bisecting N=40 search spaces), Backtracking with Memoization (Top-Down DP with path recovery), and the 60-Second Constraint-to-Complexity Rosetta Stone.*

---

## 🎯 LEARNING OBJECTIVES

*By the end of this module, you will be able to:*

- 🧩 **Diagnose** combinatorial bottlenecks where single paradigms stall (pure backtracking times out, pure DP runs out of memory).
- ⚡ **Master** the **Meet-in-the-Middle** strategy to collapse exponential search spaces from `O(2^N)` down to `O(2^(N/2) * N)`.
- 🧠 **Synthesize** Backtracking with Memoization (Word Break II - LC 140) to eliminate overlapping suffix recomputations.
- 🗺️ **Apply** the 60-Second Paradigm Decision Tree to identify the optimal approach before touching the keyboard.
- 🛑 **Avoid** the 4 classic traps: running pure DFS on `N = 40`, allocating billion-element DP tables, linear scanning instead of binary search in Meet-in-the-Middle, and memoization key collisions.
- 🎙️ **Deliver** the exact 3-sentence verbal talk track to justify hybrid architectures under live interview pressure.
- ⚡ **Ship** production-grade C# (.NET 8/9) and Python (3.11+) implementations with zero memory churn.

---

## 🎬 PILLAR 1: THE 60-SECOND HOOK & EVERYDAY ANALOGIES

### Analogy 1: The Transcontinental Railroad (Meet-in-the-Middle)

In 1863, the United States wanted to build a 2,000-mile railroad linking California to Iowa across the Sierra Nevada mountains and deserts.

What if they had assigned one crew to start in California and build all 2,000 miles sequentially all the way to Iowa? A single crew working from one end across 2,000 miles would have taken 25 years—a complete economic failure.

Instead, what happened?
- **Crew 1 (Central Pacific)** started in Sacramento, California, building eastward.
- **Crew 2 (Union Pacific)** started in Omaha, Nebraska, building westward.
- They drove toward each other and met in the middle at **Promontory Summit, Utah**!

> [!IMPORTANT]
> **Meet-in-the-Middle Invariant:**
> If searching to depth `N` requires `O(2^N)` steps, do not search all the way to depth `N` from one side. Search to depth `N/2` from the start (`O(2^(N/2))`), search to depth `N/2` from the end (`O(2^(N/2))`), and merge the two halves using Sorting and Binary Search. Total operations collapse from `O(2^N)` down to `O(2^(N/2) * N)`.

Look at the astronomical numbers for `N = 40`:
- **Pure Backtracking:** `2^40 ≈ 1,099,511,627,776` operations -> **38 hours of CPU time (TLE!)**
- **Meet-in-the-Middle:** `2 * 2^20 + 2^20 * log2(2^20) ≈ 2 * 10^6 + 2 * 10^7 ≈ 2.2 * 10^7` operations -> **15 milliseconds!**

---

### Analogy 2: The Multi-Paradigm Failure Modes

Every classical algorithmic paradigm has a breaking point where it fails on its own:

| Paradigm | Failure Mode | Hybrid Solution |
| :--- | :--- | :--- |
| **Pure Backtracking** | Chokes on overlapping subproblems by recomputing identical subtrees. | Add a Memoization Table (Top-Down DP with path tracking). |
| **Pure Dynamic Programming** | Runs out of memory (OOM) when capacity or target `W >= 10^9`. | Branch and Bound with continuous relaxation bounds. |
| **Exponential Search** | `N = 40` is too large for `O(2^N)`, yet values are too large for DP. | Meet-in-the-Middle (bisect array + sort & binary search). |

---

## 🪜 PILLAR 2: THE SCAFFOLDING LADDER & TOY NAPKIN TRACES

### Scaffold Level 1: Meet-in-the-Middle (Subset Sum for `N = 40`)

**Problem:** Given an array of `N` integers and a target sum `T`, determine if any subset sums to exactly `T`. Constraints: `N <= 40`, elements can be up to `10^9`.

#### The Blueprint:
1. Divide `nums` into two halves: Left (`0 .. N/2`) and Right (`N/2 .. N`).
2. Generate all `2^(N/2)` subset sums for the Left half.
3. Generate all `2^(N/2)` subset sums for the Right half.
4. Sort `rightSums` in ascending order.
5. For each sum `s` in `leftSums`:
   - Compute complement: `target - s`.
   - Binary search for `target - s` in `rightSums`.
   - If found, return `true` immediately!

#### Toy Napkin Trace: `nums = [1, 3, 9, 2]`, `target = 5`

1. **Step 1 (Bisect the Array):** Split `N = 4` into two halves of size `2`: Left Half `[1, 3]` and Right Half `[9, 2]`.
2. **Step 2 (Generate Left Subset Sums, `2^2 = 4` sums):**
   - Exclude all -> `0`
   - Pick `1` -> `1`
   - Pick `3` -> `3`
   - Pick `1, 3` -> `4`
   - Result: `leftSums = [0, 1, 3, 4]`
3. **Step 3 (Generate Right Subset Sums, `2^2 = 4` sums):**
   - Exclude all -> `0`
   - Pick `9` -> `9`
   - Pick `2` -> `2`
   - Pick `9, 2` -> `11`
   - Result: `rightSums = [0, 9, 2, 11]`
4. **Step 4 (Sort Right Half):** Sort `rightSums` in ascending order -> `[0, 2, 9, 11]`.
5. **Step 5 (Binary Search Matching):**

| Step | Left Sum `s` | Complement (`target - s`) | Binary Search in `[0, 2, 9, 11]` | Outcome |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `0` | `5 - 0 = 5` | Not found | Continue |
| 2 | `1` | `5 - 1 = 4` | Not found | Continue |
| 3 | `3` | `5 - 3 = 2` | Found at index `1` | Return `true` (`{3} + {2} = 5`) |

---

### Scaffold Level 2: Word Break II (LeetCode 140) — Memoized Backtracking

**Problem:** Given a string `s` and a dictionary of words, add spaces to construct every possible valid sentence where every word is in the dictionary.

#### Why Pure Backtracking Dies:
Consider `s = "aaaaaaaaaa"`, `dict = ["a", "aa", "aaa"]`.
A pure DFS re-evaluates the suffix `"aaaa"` dozens of times from different combinations of `"a" + "aaa"` versus `"aa" + "aa"`. Runtime explodes to `O(2^N)`.

#### The Hybrid Invariant:
Cache the subproblem: `memo[startIndex] = list of valid sentences formable from s[startIndex .. end]`.
If `startIndex` has already been computed, return the cached list in `O(1)`!

#### Napkin Trace: `s = "catsanddog"`, `dict = ["cat", "cats", "and", "sand", "dog"]`

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    D0["🔍 Dfs(0): catsanddog"] -->|"Prefix 'cat'"| D3["Dfs(3): sanddog"]
    D0 -->|"Prefix 'cats'"| D4["Dfs(4): anddog"]
    D3 -->|"Prefix 'sand'"| D7["Dfs(7): dog"]
    D7 -->|"Prefix 'dog'"| D10["✅ Dfs(10): '' -&gt; ['']"]
    D4 -->|"Prefix 'and'"| Hit["⚡ Cache Hit: Dfs(7) -&gt; ['dog']"]

    style D0 fill:#fff3e0,stroke:#e65100,color:#bf360c
    style D3 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style D4 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style D7 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style D10 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Hit fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
```

1. **Step 1:** `Dfs(0)` matches `"cat"` and recurses into `Dfs(3)` (`"sanddog"`), which matches `"sand"` and calls `Dfs(7)` (`"dog"`).
2. **Step 2:** `Dfs(7)` matches `"dog"` and hits the base case `Dfs(10)` (`[""]`), caching `memo[7] = ["dog"]` and returning `["sand dog"]` -> `"cat sand dog"`.
3. **Step 3:** Back at `Dfs(0)`, the `"cats"` branch calls `Dfs(4)` (`"anddog"`), which matches `"and"` and calls `Dfs(7)`.
4. **Step 4:** `Dfs(7)` is an `O(1)` cache hit returning `["dog"]`, so `Dfs(4)` returns `["and dog"]` -> `"cats and dog"`.
5. **Final Solutions:** `["cat sand dog", "cats and dog"]`.

---

### 🧠 Pause & Predict Micro-Drill
**Question:** In a coding interview, you are given a problem where `N = 38` and array values are up to `10^12`. Which paradigm should you pitch within 15 seconds?
*Take 5 seconds to think.*
-
-
-
**Answer:** **Meet-in-the-Middle**! `N = 38` is far too large for `O(2^N)` backtracking (`2^38 ≈ 2.7 * 10^11` ops), and values up to `10^12` cause Dynamic Programming to run out of memory. `N ≈ 35 - 45` is the universal FAANG interview signature for Meet-in-the-Middle (`2^19 ≈ 5.2 * 10^5` states per half).

---

## 🎨 PILLAR 3: PRAGMATIC VISUAL MODELS

### The 60-Second Senior Paradigm Decision Tree

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start{"🎯 Problem<br/>Goal?"}

    Start -->|"All paths / combos"| PathAll["🔍 Backtracking<br/>(Subsets, N-Queens)"]
    Start -->|"Min / Max / Count"| PathOpt{"📊 Constraint<br/>N Size?"}
    Start -->|"Subarray / Range"| PathSeq{"🔍 Monotonic or<br/>Dynamic?"}

    PathOpt -->|"N &le; 20"| OptBitmask["🎭 Bitmask DP /<br/>Branch & Bound"]
    PathOpt -->|"N &le; 40"| OptMid["⚡ Meet-in-the-Middle<br/>(Bisect + Binary Search)"]
    PathOpt -->|"N &le; 2,000"| OptDP2D["📊 2D Dynamic<br/>Programming"]
    PathOpt -->|"N &ge; 10^5"| OptLarge["🎯 Greedy / Binary<br/>Search on Answer"]

    PathSeq -->|"Monotonic Window"| SeqWindow["🔍 Two Pointers /<br/>Sliding Window"]
    PathSeq -->|"Next Greater / Range"| SeqOther["📦 Monotonic Stack /<br/>Fenwick / DSU"]

    classDef default fill:#f8f9fa,stroke:#37474f,stroke-width:2px,color:#263238
    classDef checkNode fill:#fff3e0,stroke:#e65100,stroke-width:2px,color:#bf360c
    classDef actionNode fill:#e1f5fe,stroke:#0288d1,stroke-width:2px,color:#01579b

    class Start,PathOpt,PathSeq checkNode
    class PathAll,OptBitmask,OptMid,OptDP2D,OptLarge,SeqWindow,SeqOther actionNode
```

---

### The Constraint-to-Complexity Rosetta Stone

| Constraint Bound | Target Time Complexity | Intended Algorithmic Paradigm |
| :--- | :--- | :--- |
| `N <= 10 - 12` | `O(N!)` | Permutations, Traveling Salesperson Brute Force |
| `N <= 20` | `O(2^N)` or `O(N * 2^N)` | Subsets, Backtracking with Pruning, Bitmask DP |
| `N <= 35 - 45` | `O(2^(N/2) * N)` | Meet-in-the-Middle (bisect arrays, sort & binary search) |
| `N <= 100 - 400` | `O(N^3)` | Floyd-Warshall, 3D Dynamic Programming, Matrix Chain Multiplication |
| `N <= 2,000 - 3,000` | `O(N^2)` | 2D Grid DP, Edit Distance, Nested Two Pointers, Bellman-Ford |
| `N <= 10^5 - 10^6` | `O(N log N)` or `O(N)` | Sorting, Binary Search, Heaps, Sliding Window, Monotonic Stack |
| `N <= 10^9 - 10^18` | `O(log N)` or `O(1)` | Binary Search on Answer, Matrix Exponentiation, Math (GCD) |

---

## 🛑 PILLAR 4: THE ROOKIE TRAP ZONE

> [!WARNING]
> **Rookie Trap 1: Attempting Pure Backtracking on `N = 40`**
> - **Problem:** Writing standard DFS recursion when `N = 40`.
> - **Why it Fails:** `2^40` operations is over 1 trillion iterations. Your code will run for minutes and get aborted with Time Limit Exceeded (TLE).
> - **Senior Architect Fix:** Recognize the `N = 40` boundary as the signature for Meet-in-the-Middle. Split the array into two halves of size 20, keeping runtime under 20 milliseconds.

> [!WARNING]
> **Rookie Trap 2: Linear Scanning Instead of Binary Search in Meet-in-the-Middle**
> - **Problem:** Generating left sums and right sums, then using a nested loop (`for l in leftSums: for r in rightSums: if l + r == target`) to check all pairs.
> - **Why it Fails:** A nested loop evaluates `2^(N/2) * 2^(N/2) = 2^N` operations, completely negating the benefit of bisecting the array!
> - **Senior Architect Fix:** Sort `rightSums` and use Binary Search for `target - l` in `O(log(2^(N/2)))`, or use a Two-Pointer sweep if searching for the closest sum.

> [!WARNING]
> **Rookie Trap 3: Attempting DP Tables with Large Values (`target = 10^9`)**
> - **Problem:** Allocating `bool dp[target + 1]` when `target = 10^9`.
> - **Why it Fails:** A 1-billion element boolean array requires 1 GB to 4 GB of RAM, throwing an `OutOfMemoryException` instantly.
> - **Senior Architect Fix:** When values are large, value-indexed DP is invalid. Use Meet-in-the-Middle or Branch and Bound instead.

> [!WARNING]
> **Rookie Trap 4: Missing the Base Case in Word Break II Memoization**
> - **Problem:** Returning `null` or an empty list `[]` when reaching `start == s.Length`.
> - **Why it Fails:** If `start == s.Length` returns an empty list, the caller's `foreach` loop never executes, silently dropping valid complete sentences!
> - **Senior Architect Fix:** When `start == s.Length`, return a list containing an empty string `[""]`. This allows the parent caller to append the final word cleanly without trailing spaces.

---

## 🎙️ PILLAR 5: 45-MINUTE INTERVIEW TALK TRACK

When presenting a hybrid paradigm problem in a FAANG technical interview:

```
[00:00 - 05:00] Identifying Constraints & Triggering the Hybrid Signal
"Let's look at the input constraints:
 N is around 35 to 40, and the values can be up to 10^9.
 Standard O(2^N) backtracking will timeout with 10^12 operations.
 Dynamic Programming cannot allocate a table of size 10^9 without an Out-Of-Memory crash.
 This specific constraint pairing—N = 40 with large values—is the canonical signature for
 the Meet-in-the-Middle paradigm."

[05:00 - 10:00] Explaining the Meet-in-the-Middle Architecture
"I will divide the array into two halves of size N/2:
 1. For the left half, we generate all 2^(N/2) subset sums.
 2. For the right half, we generate all 2^(N/2) subset sums and sort them in ascending order.
 3. For each sum s in leftSums, our target complement is (target - s).
 4. We execute a Binary Search in rightSums for this complement in O(N/2) time.
 This collapses total runtime from 2^40 down to O(2^(N/2) * N), finishing in ~15 milliseconds."

[10:00 - 15:00] Writing Clean, Modular Functions
"I'll structure the implementation into two components:
 - A lightweight recursive DFS helper to generate subset sums of an array slice.
 - The driver method that generates left and right sums, sorts rightSums, and binary searches."

[15:00 - 35:00] Coding Implementation
(Write production C# / Python using Array.BinarySearch or bisect.)

[35:00 - 40:00] Dry Run on Small Input
(Trace nums = [1, 3, 9, 2], target = 5, showing exact halves and binary search hit.)

[40:00 - 45:00] Complexity Deconstruction
"Time Complexity: O(2^(N/2) * N) due to sorting 2^(N/2) elements and 2^(N/2) binary searches.
 Auxiliary Space: O(2^(N/2)) to store the subset sums in memory.
 For N = 40, 2^20 is only ~1 million 64-bit longs (~8MB RAM), which fits comfortably in L3 cache."
```

---

## ⚡ PILLAR 6: PRODUCTION DUAL-LANGUAGE IMPLEMENTATIONS

### Production C# (.NET 8/9 — Meet-in-the-Middle & Memoized Backtracking)

```csharp
namespace DsaMastery.MixedParadigms;

using System;
using System.Collections.Generic;

public static class MixedParadigmSolvers
{
    // =========================================================================
    // 1. MEET-IN-THE-MIDDLE (Subset Sum for N = 40)
    // Time: O(2^(N/2) * N) | Space: O(2^(N/2)) Heap Space
    // =========================================================================
    public static bool HasSubsetSum(int[] nums, long target)
    {
        ArgumentNullException.ThrowIfNull(nums);
        int n = nums.Length;

        // Guard: an empty array only has the empty subset, whose sum is 0
        if (n == 0) return target == 0;

        int mid = n / 2;

        // Use 64-bit long sums because up to 20 elements of 10^9 can sum to 2 * 10^10,
        // which silently overflows a 32-bit int.
        long[] leftSums = GenerateSubsetSums(nums, 0, mid);
        long[] rightSums = GenerateSubsetSums(nums, mid, n - mid);

        // Sort rightSums ascending so each complement lookup runs in O(log(2^(N/2))) = O(N) time
        Array.Sort(rightSums);

        foreach (long leftSum in leftSums)
        {
            long complement = target - leftSum;
            if (Array.BinarySearch(rightSums, complement) >= 0)
            {
                return true; // Valid split found: leftSum + rightSum == target
            }
        }

        return false;
    }

    private static long[] GenerateSubsetSums(int[] nums, int start, int count)
    {
        // Pre-size list to 2^count to avoid dynamic array resizing during DFS
        var sums = new List<long>(1 << count);

        void Dfs(int index, long currentSum)
        {
            // Base case: processed all elements in this half; record accumulated subset sum
            if (index == start + count)
            {
                sums.Add(currentSum);
                return;
            }

            // Branch 1: Include nums[index] (cast/add into long to prevent 32-bit overflow)
            Dfs(index + 1, currentSum + nums[index]);
            // Branch 2: Exclude nums[index]
            Dfs(index + 1, currentSum);
        }

        Dfs(start, 0L);
        return [.. sums];
    }

    // =========================================================================
    // 2. WORD BREAK II (LeetCode 140) — Backtracking + Memoization
    // Time: O(N^2 + 2^N) | Space: O(N * 2^N) Memo Cache
    // =========================================================================
    public static IList<string> WordBreak(string s, IList<string> wordDict)
    {
        ArgumentNullException.ThrowIfNull(s);
        ArgumentNullException.ThrowIfNull(wordDict);

        // O(1) dictionary lookups instead of scanning wordDict on every substring
        var wordSet = new HashSet<string>(wordDict);
        var memo = new Dictionary<int, List<string>>();

        List<string> Dfs(int start)
        {
            // Return cached suffix sentences (including empty [] for dead-end suffixes)
            if (memo.TryGetValue(start, out var cached))
            {
                return cached; // ⚡ Cache Hit: O(1) instant return
            }

            var results = new List<string>();

            // Invariant: start == s.Length means we consumed the entire string validly.
            // Return [""] (NOT []) so the caller's foreach loop executes and emits `prefix`
            // without appending a trailing space.
            if (start == s.Length)
            {
                results.Add(string.Empty);
                return results;
            }

            for (int end = start + 1; end <= s.Length; end++)
            {
                string prefix = s[start..end];
                if (wordSet.Contains(prefix))
                {
                    var suffixes = Dfs(end);
                    foreach (var suffix in suffixes)
                    {
                        // Omit space when suffix is "" (meaning prefix reached the end of s)
                        results.Add(string.IsNullOrEmpty(suffix) ? prefix : $"{prefix} {suffix}");
                    }
                }
            }

            // Cache both successful sentences and [] dead ends to prevent re-traversal
            memo[start] = results;
            return results;
        }

        return Dfs(0);
    }
}
```

---

### Production Python (3.11+ with `bisect` & Type Hints)

```python
from __future__ import annotations
import bisect
from typing import List, Dict


class MixedParadigmSolvers:
    # =========================================================================
    # 1. MEET-IN-THE-MIDDLE (Subset Sum for N = 40)
    # Time: O(2^(N/2) * N) | Space: O(2^(N/2))
    # =========================================================================
    @staticmethod
    def has_subset_sum(nums: List[int], target: int) -> bool:
        # Guard: an empty array only has the empty subset, whose sum is 0
        if not nums:
            return target == 0

        n = len(nums)
        mid = n // 2

        left_sums: List[int] = []
        right_sums: List[int] = []

        def generate_sums(start: int, count: int, current_sum: int, out: List[int]) -> None:
            # Base case: processed all `count` elements in this half
            if count == 0:
                out.append(current_sum)
                return
            # Branch 1: Include nums[start] in the current subset
            generate_sums(start + 1, count - 1, current_sum + nums[start], out)
            # Branch 2: Exclude nums[start] from the current subset
            generate_sums(start + 1, count - 1, current_sum, out)

        generate_sums(0, mid, 0, left_sums)
        generate_sums(mid, n - mid, 0, right_sums)

        # Sort right_sums ascending so each complement lookup runs in O(log(2^(N/2))) time
        right_sums.sort()

        for left_sum in left_sums:
            complement = target - left_sum
            # bisect_left finds the first index >= complement; verify exact equality
            idx = bisect.bisect_left(right_sums, complement)
            if idx < len(right_sums) and right_sums[idx] == complement:
                return True

        return False

    # =========================================================================
    # 2. WORD BREAK II (LeetCode 140) — Backtracking + Memoization
    # Time: O(N^2 + 2^N) | Space: O(N * 2^N)
    # =========================================================================
    @staticmethod
    def word_break(s: str, word_dict: List[str]) -> List[str]:
        # Hash set gives O(1) average lookup for candidate prefixes
        word_set = set(word_dict)
        memo: Dict[int, List[str]] = {}

        def dfs(start: int) -> List[str]:
            # Return cached suffix sentences (including [] for dead-end suffixes)
            if start in memo:
                return memo[start]  # ⚡ Cache Hit

            # Invariant: reaching len(s) is a valid complete segmentation.
            # Return [""] instead of [] so the parent's loop executes once and emits
            # `prefix` cleanly with no trailing space.
            if start == len(s):
                return [""]

            results: List[str] = []
            for end in range(start + 1, len(s) + 1):
                prefix = s[start:end]
                if prefix in word_set:
                    suffixes = dfs(end)
                    for suffix in suffixes:
                        # Skip space separator when suffix is "" (end of string)
                        results.append(prefix if not suffix else f"{prefix} {suffix}")

            # Memoize both valid sentences and [] dead ends to avoid exponential re-work
            memo[start] = results
            return results

        return dfs(0)
```

---

## 🧪 EDGE-CASE DRY RUNS (STEP 8)

Before declaring an implementation interview-ready, always trace boundary and failure inputs:

### 1. Empty Array (`nums = []`, `target = 0` vs `target = 5`)
- **Step 1:** `n = nums.Length = 0` hits the early guard `if (n == 0) return target == 0;`.
- **Step 2:** When `target = 0`, the empty subset `{}` sums to `0`, so the function returns `true`.
- **Step 3:** When `target = 5`, no subset can sum to `5`, so the function returns `false`.

### 2. Odd `N` with Negative Numbers (`nums = [-5, 10, 3]`, `target = -2`)
- **Step 1 (Asymmetric Split):** `n = 3`, `mid = 3 / 2 = 1`. Left half is `[-5]` (size `1`) and right half is `[10, 3]` (size `2`).
- **Step 2 (Generate Sums):** `leftSums = [0, -5]` and `rightSums = [0, 10, 3, 13]`.
- **Step 3 (Sort Right Half):** `rightSums` becomes `[0, 3, 10, 13]`.
- **Step 4 (Binary Search):**
  - For `leftSum = 0`, complement `-2 - 0 = -2` -> not found.
  - For `leftSum = -5`, complement `-2 - (-5) = 3` -> found at index `1`! Returns `true` (`{-5} + {3} = -2`).
- **Overflow Note:** Because sums are stored in 64-bit `long`, even if `nums` had 20 elements equal to `10^9`, `currentSum` reaches `2 * 10^10` without wrapping around.

### 3. Word Break II Dead-End String (`s = "catsandog"`, `dict = ["cat", "cats", "and", "sand", "dog"]`)
- **Step 1:** `Dfs(0)` matches `"cat"` and calls `Dfs(3)` (`"sandog"`), which matches `"sand"` and calls `Dfs(7)` (`"og"`).
- **Step 2:** At `Dfs(7)`, neither `"o"` nor `"og"` is in `wordSet`. `Dfs(7)` caches `memo[7] = []` and returns `[]`.
- **Step 3:** `Dfs(3)` receives `[]`, so its `foreach` loop runs zero times. It caches `memo[3] = []` and returns `[]`.
- **Step 4:** Back at `Dfs(0)`, the `"cats"` branch calls `Dfs(4)` (`"andog"`), which matches `"and"` and calls `Dfs(7)`.
- **Step 5 (Dead-End Cache Hit):** `Dfs(7)` hits `memo[7] = []` in `O(1)` and returns immediately without re-scanning `"og"`. Finally, `Dfs(0)` returns `[]`.

---

## 🔬 PERFORMANCE & COMPLEXITY DECONSTRUCTION

| Paradigm Pattern | Representative Problem | Time Complexity | Auxiliary Space | Optimal Use Case |
| :--- | :--- | :--- | :--- | :--- |
| **Meet-in-the-Middle** | Subset Sum (LC 416 variant) | `O(2^(N/2) * N)` | `O(2^(N/2))` | `N ≈ 35 - 45`, massive target values |
| **Backtracking + Memoization** | Word Break II (LC 140) | `O(N^2 + 2^N)` | `O(N * 2^N)` | Overlapping suffixes / substrings |
| **Greedy + Branch & Bound** | 0/1 Knapsack (`W = 10^9`) | `O(2^N)` pruned | `O(2^N)` heap | Discrete choices, massive capacity |
| **Fail-First Heuristic Search** | Sudoku Solver (LC 37) | `O(9^E)` pruned | `O(E)` | High-constraint satisfaction |

---

## ⚔️ PRACTICE DRILLS & MASTERY PROBLEMS

| # | Problem | Source | Difficulty | Target Paradigm |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Partition Array Into Two Arrays to Minimize Sum Difference | LeetCode 2035 | Hard | Meet-in-the-Middle with equal size constraint |
| 2 | Closest Subsequence Sum | LeetCode 1755 | Hard | Meet-in-the-Middle with two pointers |
| 3 | Word Break II | LeetCode 140 | Hard | Backtracking + Memoization |
| 4 | Expression Add Operators | LeetCode 282 | Hard | Backtracking with multiplication precedence |

---

> 🧭 **Navigation:** [← Previous Day](Week_13_Day_04_Amortized_Analysis_Instructional.md) • [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [Next: Week 14 →](../week_14_matrix_backtracking_bits/README.md)
