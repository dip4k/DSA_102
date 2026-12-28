# 06. Sliding Window Traversal Mastery Guide

Sliding window turns brute-force `O(N^2)` or `O(N * K)` subarray scans into `O(N)` single-pass solutions by reusing overlapping work instead of recalculating from scratch. Use the summary table and decision tree below to spot which window pattern fits an unseen interview problem.

## Summary Table

| Level | Mental Model | Pointer / State | Drill Problems |
| --- | --- | --- | --- |
| 1. Fixed Window | Moving a rigid picture frame of size `k` across a row of tiles. Subtract outgoing, add incoming. | `left = i - k`, `right = i` | [LeetCode 643: Maximum Average Subarray I] (Easy) |
| 2. Dynamic Window (Expand & Shrink) | Stretching a rubber band to include elements, then snapping the left end forward when it stretches too far. | `left`, `right`, running sum/frequency | [LeetCode 209: Minimum Size Subarray Sum] (Medium), [LeetCode 3: Longest Substring Without Repeating Characters] (Medium) |
| 3. String Anagram Windows | Sliding a fixed-size letter tray over a row of tiles to match a target bag of letters. | `left`, `right`, `char_count` | [LeetCode 438: Find All Anagrams in a String] (Medium), [LeetCode 76: Minimum Window Substring] (Hard) |
| 4. Exactly-K via At-Most-K | Counting all overlapping groups of size up to `K`, then subtracting groups of size up to `K - 1`. | `atMost(K) - atMost(K - 1)` | [LeetCode 992: Subarrays with K Different Integers] (Hard), [LeetCode 930: Binary Subarrays With Sum] (Medium) |

## Pattern Selection Decision Tree

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start["🔍 Contiguous Subarray / Substring Problem"] --> Q1{"📏 Fixed Window Size k?"}
    Q1 -->|"Yes"| L1["⚡ Level 1: Fixed Window<br/>Add right, drop left"]
    Q1 -->|"No"| Q2{"🔤 Exact Char Frequencies / Anagram?"}
    Q2 -->|"Yes"| L3["🧩 Level 3: Anagram Window<br/>Fixed freq map match"]
    Q2 -->|"No"| Q3{"🎯 Count 'Exactly K' Subarrays?"}
    Q3 -->|"Yes"| L4["➗ Level 4: At-Most-K Trick<br/>atMost(K) - atMost(K - 1)"]
    Q3 -->|"No"| L2["🩹 Level 2: Dynamic Window<br/>Expand right, shrink left"]

    style Start fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style L1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style L2 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style L3 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style L4 fill:#fce4ec,stroke:#c2185b,color:#880e4f
```

---

## Level 1: Fixed Window

### 1. Clarifying Bounds & Contracts
Before writing a single line of code, lock down the boundaries with your interviewer:
*   **Array vs. `k` size:** What if `nums` is empty, `k <= 0`, or `k > len(nums)`? We should guard against invalid inputs and return `0.0` (or throw/handle per contract).
*   **Value range:** Can `nums` contain negative numbers? Yes—so never initialize `max_sum` to `0`, because the best subarray sum could be negative. Initialize `max_sum` to the sum of the first window.
*   **Precision & overflow:** Could summing `k` integers overflow a 32-bit `int`? If values reach `10^4` and `k <= 10^5`, the max sum is `10^9`, which fits in a 32-bit `int`, though `long` is safer if constraints are larger.

### 2. Naive Baseline -> Bottleneck -> Pattern Pivot
*   **Naive Baseline:** Loop over every starting index `i` from `0` to `N - k`, and run an inner loop summing the next `k` elements. That takes `O(N * K)` time.
*   **The Bottleneck:** When you shift the window one step to the right, `k - 1` elements in the middle are identical to the previous window. Re-adding all `k` elements from scratch wastes `k - 1` additions on every single step.
*   **The Physical Analogy & Pattern Pivot:** Imagine sliding a rigid wooden picture frame of width `k` across a row of numbered floor tiles. As you nudge the frame one tile to the right, you don't re-count every tile inside the frame—you simply **add the one new tile** entering on the right (`nums[i]`) and **subtract the one old tile** leaving on the left (`nums[i - k]`). That single swap keeps the window sum exact in `O(1)` time per step.

### 3. What to Say Out Loud (Interview Talk Track)
> "A brute-force approach would re-sum `k` elements at every starting index for `O(N * K)` time. Since adjacent windows share `k - 1` elements, I can maintain a running `windowSum` and slide a fixed frame of size `k` across the array—adding the incoming right element and dropping the outgoing left element in `O(1)` per step, bringing total time down to `O(N)`."

### 4. Visual Proof & Trace
Example: `nums = [1, 12, -5, -6, 50, 3]`, `k = 4`

| Step | Action (Add `nums[i]`) | Action (Drop `nums[i-k]`) | Window Sum | Best `max_sum` |
| --- | --- | --- | --- | --- |
| Init `i=0..3` | Add `1, 12, -5, -6` | N/A | `2` | `2` |
| `i=4` | Add `50` | Drop `1` | `2 + 50 - 1 = 51` | `51` |
| `i=5` | Add `3` | Drop `12` | `51 + 3 - 12 = 42` | `51` |

Result: `51 / 4 = 12.75`. Because every step adds one element and drops one element, the frame always holds exactly `k` elements and finishes in a single pass.

### 5. Explicit Complexity
*   **Time Complexity:** `O(N)` — we touch each element at most twice (once when it enters the frame, once when it leaves).
*   **Auxiliary Space:** `O(1)` — only two scalar variables (`window_sum` and `max_sum`).
*   **Output Space:** `O(1)` — returns a single floating-point number.

### 6. Idiomatic Code (C# & Python)

**Problem:** Given an integer array `nums` and an integer `k`, find a contiguous subarray of length `k` that has the maximum average value and return it.

```csharp
using System;

public class Solution {
    public double FindMaxAverage(int[] nums, int k) {
        // 1. Guard clause: return 0.0 if input is empty, k is non-positive, or window exceeds array
        if (nums == null || nums.Length == 0 || k <= 0 || nums.Length < k) {
            return 0.0;
        }

        // 2. Initialize window: compute the sum of the first k elements
        int windowSum = 0;
        for (int i = 0; i < k; i++) {
            windowSum += nums[i];
        }

        // 3. Track the best sum seen so far (never initialize to 0 in case all numbers are negative)
        int maxSum = windowSum;

        // 4. Slide the fixed frame from index k onward
        for (int i = k; i < nums.Length; i++) {
            // Add incoming right element, subtract outgoing left element
            windowSum += nums[i] - nums[i - k];
            maxSum = Math.Max(maxSum, windowSum);
        }

        // 5. Return result: single floating-point division at the end avoids precision drift
        return (double)maxSum / k;
    }
}
```

```python
def findMaxAverage(nums: list[int], k: int) -> float:
    # 1. Guard clause: handle empty array, non-positive k, or window larger than array
    if not nums or k <= 0 or len(nums) < k:
        return 0.0

    # 2. Initialize window: compute the sum of the first k elements
    window_sum = sum(nums[:k])
    # 3. Track the best sum seen so far (handles negative sums safely)
    max_sum = window_sum

    # 4. Slide the fixed frame: add incoming element, subtract outgoing element
    for i in range(k, len(nums)):
        window_sum += nums[i] - nums[i - k]
        max_sum = max(max_sum, window_sum)

    # 5. Return result: divide only once at the end to preserve precision
    return max_sum / k
```

### 7. Edge-Case Dry Runs
*   **Single element (`nums = [-5]`, `k = 1`):** Guard passes, `window_sum = -5`, `max_sum = -5`, loop `range(1, 1)` does not run. Returns `-5.0`.
*   **All negative values (`nums = [-10, -2, -3]`, `k = 2`):** Initial `max_sum = -12`. At `i = 2`, `window_sum = -12 + (-3) - (-10) = -5`, `max_sum = -5`. Returns `-2.5`.
*   **Invalid `k` (`nums = [1, 2]`, `k = 5`):** Guard triggers immediately and returns `0.0` without an out-of-bounds error.

### ⚠️ Gotchas & Pitfalls
*   **Off-by-one errors in initialization:** Calculating the sum for the first `k` elements stops at index `k - 1`. Ensure the main loop starts at `i = k`.
*   **Initializing `max_sum = 0`:** Fails whenever all numbers are negative. Always seed `max_sum` with the first window's sum.
*   **Repeated division:** Dividing by `k` inside the loop introduces unnecessary floating-point operations. Track the integer sum and divide once at the end.

---

## Level 2: Dynamic Window (Expand & Shrink)

### 1. Clarifying Bounds & Contracts
*   **Positivity guarantee:** Are all numbers in `nums` strictly positive? Yes, for LeetCode 209 (`nums[i] >= 1`). That guarantee is critical—if negative numbers were allowed, shrinking from the left could actually *increase* the sum, breaking the dynamic window.
*   **Target & empty cases:** What if `nums` is empty, `target <= 0`, or the sum of the entire array is still less than `target`? Return `0`.

### 2. Naive Baseline -> Bottleneck -> Pattern Pivot
*   **Naive Baseline:** Test every possible `(left, right)` pair and compute the subarray sum from `left` to `right`. That takes `O(N^2)` time.
*   **The Bottleneck:** Once a window `[left, right]` already has `sum >= target`, extending `right` further can only make the window *longer* (and since we want the *minimum* length, any longer window starting at `left` is strictly worse). Conversely, if `[left, right]` has `sum < target`, no shorter window ending at `right` can reach `target`.
*   **The Physical Analogy & Pattern Pivot:** Think of stretching a rubber band across the array. You pull the **right end** forward to collect enough sum (`window_sum >= target`). The moment the sum is big enough, you snap the **left end** forward as far as possible to make the band as short as you can while still meeting the target. Because both `left` and `right` only ever move forward—never backward—each element enters the band once and leaves at most once, giving `O(N)` total work.

### 3. What to Say Out Loud (Interview Talk Track)
> "Because all numbers are positive, adding elements on the right always increases the sum, and removing elements on the left always decreases it. That lets me use a two-pointer dynamic window: I expand `right` until `windowSum >= target`, then shrink `left` as much as possible to minimize the length. Even though there's a `while` loop inside the `for` loop, `left` and `right` each advance at most `N` times total, so the runtime is `O(N)` amortized."

### 4. Visual Proof & Trace
Example: `nums = [2, 3, 1, 2, 4, 3]`, `target = 7`

| Step | Action (`right++`) | Condition `sum >= 7`? | Action (`left++`) | Best `min_len` |
| --- | --- | --- | --- | --- |
| `r=0..3` | Add `2, 3, 1, 2` (`sum=8`) | Yes | Record `len=4`, drop `2` (`l=1`, `sum=6`) | `4` |
| `r=4` | Add `4` (`sum=10`) | Yes | Record `len=4`, drop `3` (`l=2`, `sum=7`)<br>Record `len=3`, drop `1` (`l=3`, `sum=6`) | `3` |
| `r=5` | Add `3` (`sum=9`) | Yes | Record `len=3`, drop `2` (`l=4`, `sum=7`)<br>Record `len=2`, drop `4` (`l=5`, `sum=3`) | `2` |

### 5. Explicit Complexity
*   **Time Complexity:** `O(N)` — `right` steps `N` times, and `left` steps at most `N` times across the entire execution (`2N` total pointer moves).
*   **Auxiliary Space:** `O(1)` — only integer variables for `left`, `window_sum`, and `min_len`.
*   **Output Space:** `O(1)` — returns a single integer.

### 6. Idiomatic Code (C# & Python)

**Problem:** Given an array of positive integers `nums` and a positive integer `target`, find the minimal length of a contiguous subarray whose sum is greater than or equal to `target`. Return `0` if no such subarray exists.

```csharp
using System;

public class Solution {
    public int MinSubArrayLen(int target, int[] nums) {
        // 1. Guard clause: empty input or non-positive target has no valid subarray
        if (nums == null || nums.Length == 0 || target <= 0) {
            return 0;
        }

        // 2. Initialize pointers and state: left boundary, running sum, best length
        int left = 0;
        int windowSum = 0;
        int minLen = int.MaxValue;

        // 3. Expand window: move right boundary across the array
        for (int right = 0; right < nums.Length; right++) {
            windowSum += nums[right];

            // 4. Shrink window: while the condition is met, record and contract from left
            while (windowSum >= target) {
                minLen = Math.Min(minLen, right - left + 1);
                windowSum -= nums[left];
                left++;
            }
        }

        // 5. Return result: MaxValue means no valid subarray was found
        return minLen == int.MaxValue ? 0 : minLen;
    }
}
```

```python
def minSubArrayLen(target: int, nums: list[int]) -> int:
    # 1. Guard clause: empty input or non-positive target has no valid subarray
    if not nums or target <= 0:
        return 0

    # 2. Initialize pointers and state: left boundary, running sum, best length
    left = 0
    window_sum = 0
    min_len = float('inf')

    # 3. Expand window: move right boundary across the array
    for right in range(len(nums)):
        window_sum += nums[right]

        # 4. Shrink window: while the condition is met, record and contract from left
        while window_sum >= target:
            min_len = min(min_len, right - left + 1)
            window_sum -= nums[left]
            left += 1

    # 5. Return result: inf means no valid subarray was found
    return min_len if min_len != float('inf') else 0
```

### 7. Edge-Case Dry Runs
*   **No valid window (`nums = [1, 1, 1]`, `target = 10`):** `window_sum` reaches `3`, the `while` loop never executes, `min_len` stays `inf`/`MaxValue`, returns `0`.
*   **Single element meets target (`nums = [8]`, `target = 7`):** At `r = 0`, `sum = 8 >= 7`, `min_len` becomes `1`, `left` becomes `1`, `sum = 0`. Returns `1`.
*   **Empty array (`nums = []`, `target = 5`):** Guard clause returns `0` immediately.

### ⚠️ Gotchas & Pitfalls
*   **Incorrect update placement:** For "shortest valid window" problems (like LeetCode 209), update the answer *inside* the `while` loop while the window is valid. For "longest valid window" problems (like LeetCode 3), shrink until valid, then update the answer *outside* the `while` loop.
*   **Stuck `left` pointer:** Forgetting `left += 1` inside the `while` loop causes an infinite loop.
*   **Negative numbers:** Standard dynamic sliding window fails if arrays contain negative numbers when looking for a target sum (use Prefix Sum + HashMap instead).

---

## Level 3: String Anagram Windows

### 1. Clarifying Bounds & Contracts
*   **Character set:** Are strings `s` and `p` strictly lowercase English letters (`'a'`–`'z'`)? Yes for LeetCode 438, which lets us use a fixed 26-slot integer array. If Unicode or mixed ASCII is allowed, switch to a `Dictionary<char, int>` / `Counter`.
*   **Length mismatch:** What if `p` is longer than `s`, or either string is empty? No anagram can exist, so return an empty list `[]`.

### 2. Naive Baseline -> Bottleneck -> Pattern Pivot
*   **Naive Baseline:** Slice every substring of length `len(p)` from `s` and sort it (or build a fresh frequency map) to compare against `p`. That takes `O(N * K log K)` or `O(N * K)` time, where `K = len(p)`.
*   **The Bottleneck:** Adjacent substrings of length `K` share `K - 1` characters, so rebuilding or re-sorting `K` characters from scratch repeats almost all the work.
*   **The Physical Analogy & Pattern Pivot:** Imagine sliding a letter tray of exact width `len(p)` across a row of Scrabble tiles. Instead of dumping and recounting the whole tray at every step, you drop **one new tile** into the tray on the right and lift **one old tile** out on the left. Because our frequency array has a fixed size of 26, comparing the tray against `p`'s target counts takes `O(26) = O(1)` time per step.

### 3. What to Say Out Loud (Interview Talk Track)
> "An anagram is just a substring of length `len(p)` with the exact same character counts as `p`. Rather than slicing and sorting every substring, I'll slide a fixed-size window of length `len(p)` over `s`, updating a 26-slot frequency array in `O(1)` per character and checking array equality in `O(26)` time—giving `O(N)` total time and `O(1)` auxiliary space."

### 4. Visual Proof & Trace
Example: `s = "cbaebabacd"`, `p = "abc"` (`len(p) = 3`)

| Step | Action (`right` char) | Action (`left` char) | Current Window | Matches `p` (`a:1, b:1, c:1`)? | Result Recorded |
| --- | --- | --- | --- | --- | --- |
| `r=0..2` | Add `c, b, a` | N/A (`l=0`) | `"cba"` | Yes | Index `0` |
| `r=3` | Add `e` | Drop `c` (`l=1`) | `"bae"` | No | None |
| `r=4` | Add `b` | Drop `b` (`l=2`) | `"aeb"` | No | None |
| `r=5` | Add `a` | Drop `a` (`l=3`) | `"eba"` | No | None |
| `r=6` | Add `b` | Drop `e` (`l=4`) | `"bab"` | No | None |
| `r=7` | Add `a` | Drop `b` (`l=5`) | `"aba"` | No | None |
| `r=8` | Add `c` | Drop `b` (`l=6`) | `"bac"` | Yes | Index `6` |
| `r=9` | Add `d` | Drop `a` (`l=7`) | `"acd"` | No | None |

### 5. Explicit Complexity
*   **Time Complexity:** `O(N)` — we build `p_count` in `O(K)` (`K <= N`) and slide `right` across `s` in `N` steps, doing `O(26) = O(1)` work per step.
*   **Auxiliary Space:** `O(1)` — two fixed-size integer arrays of length `26`.
*   **Output Space:** `O(N)` — in the worst case (e.g., `s = "aaaa"`, `p = "a"`), the result list stores up to `N` indices.

### 6. Idiomatic Code (C# & Python)

**Problem:** Given two strings `s` and `p`, find all start indices of `p`'s anagrams in `s`. An anagram is a rearrangement using all original letters exactly once.

```csharp
using System;
using System.Collections.Generic;
using System.Linq;

public class Solution {
    public IList<int> FindAnagrams(string s, string p) {
        var res = new List<int>();
        // 1. Guard clause: pattern longer than string (or empty) means no anagrams possible
        if (string.IsNullOrEmpty(s) || string.IsNullOrEmpty(p) || p.Length > s.Length) {
            return res;
        }

        // 2. Build target frequency map: count each lowercase letter in pattern p
        int[] pCount = new int[26];
        int[] sCount = new int[26];
        foreach (char c in p) {
            pCount[c - 'a']++;
        }

        int left = 0;
        // 3. Expand window: slide right boundary across string s
        for (int right = 0; right < s.Length; right++) {
            // Add incoming character to window frequency map
            sCount[s[right] - 'a']++;

            // 4. Enforce fixed window size: if window exceeds p.Length, drop leftmost char
            if (right - left + 1 > p.Length) {
                sCount[s[left] - 'a']--;
                left++;
            }

            // 5. Check match: SequenceEqual compares 26 ints in O(1) time
            if (sCount.SequenceEqual(pCount)) {
                res.Add(left);
            }
        }

        return res;
    }
}
```

```python
def findAnagrams(s: str, p: str) -> list[int]:
    # 1. Guard clause: empty strings or pattern longer than string means no anagrams possible
    if not s or not p or len(p) > len(s):
        return []

    # 2. Build target frequency map: count each lowercase letter in pattern p
    p_count = [0] * 26
    s_count = [0] * 26
    for char in p:
        p_count[ord(char) - ord('a')] += 1

    res = []
    left = 0
    # 3. Expand window: slide right boundary across string s
    for right in range(len(s)):
        # Add incoming character to window frequency map
        s_count[ord(s[right]) - ord('a')] += 1

        # 4. Enforce fixed window size: if window exceeds len(p), drop leftmost char
        if right - left + 1 > len(p):
            s_count[ord(s[left]) - ord('a')] -= 1
            left += 1

        # 5. Check match: comparing two 26-element lists takes O(1) time
        if s_count == p_count:
            res.append(left)

    return res
```

### 7. Edge-Case Dry Runs
*   **`p` longer than `s` (`s = "ab"`, `p = "abc"`):** Guard triggers immediately, returns `[]`.
*   **All identical characters (`s = "aaaa"`, `p = "aa"`):** Window matches at `r = 1` (`l = 0`), `r = 2` (`l = 1`), `r = 3` (`l = 2`). Returns `[0, 1, 2]`.
*   **No anagrams (`s = "abcdef"`, `p = "xyz"`):** `s_count` never matches `p_count`. Returns `[]`.

### ⚠️ Gotchas & Pitfalls
*   **Dictionary vs. fixed array:** Comparing hash maps takes `O(U)` where `U` is unique keys, and requires deleting keys whose count drops to `0` so equality checks don't fail. Fixed-size arrays of `26` (or `128` for ASCII) avoid both issues.
*   **Window size enforcement:** Always advance `left` when `right - left + 1 > len(p)` *before* checking if the counts match.

---

## Level 4: Exactly-K via At-Most-K Decomposition

### 1. Clarifying Bounds & Contracts
*   **Value bounds:** For LeetCode 992, `1 <= nums[i] <= nums.Length` and `1 <= k <= nums.Length`. Because values are bounded by `nums.Length`, we can use a fast `int[nums.Length + 1]` frequency array in C# (or a dictionary if values could be arbitrary or negative).
*   **Edge values of `k`:** What if `k == 1`? Then `k - 1 = 0`, so `atMost(0)` must cleanly return `0`. What if `k > total distinct elements`? Then `atMost(k)` and `atMost(k - 1)` return the same count, so their difference is `0`.

### 2. Naive Baseline -> Bottleneck -> Pattern Pivot
*   **Naive Baseline:** Check every subarray `[left, right]` with a hash set to count distinct integers, incrementing the answer whenever the set size equals `k`. That takes `O(N^2)` time.
*   **The Bottleneck (Why Direct Sliding Window Fails):** A standard two-pointer window needs a clear, one-way rule for shrinking `left`. With "exactly `K` distinct elements", shrinking `left` can jump from valid (`K`) to invalid (`K - 1`), and expanding `right` can jump from valid (`K`) to invalid (`K + 1`), so you wouldn't know when to stop moving `left` without missing valid shorter subarrays that also end at `right`.
*   **The Physical Analogy & Pattern Pivot:** Think of counting overlapping groups: if you want to know how many people in a room are **exactly 30 years old**, you can count everyone **30 or younger** and subtract everyone **29 or younger**. The exact same trick works here:
    ```text
    Count(exactly K) = Count(at most K) - Count(at most K - 1)
    ```
    Why does "at most `K`" work cleanly with a sliding window? Because if a window `[left, right]` has at most `K` distinct numbers, then **every** shorter subarray ending at `right` (starting at `left`, `left + 1`, ..., `right`) *also* has at most `K` distinct numbers—removing elements from the left can never create *new* distinct values! That means at each `right`, there are exactly `right - left + 1` valid subarrays ending at `right`, with zero double-counting.

### 3. What to Say Out Loud (Interview Talk Track)
> "A direct sliding window doesn't work for 'exactly K' because shrinking `left` can drop below `K` and miss valid subarrays. Instead, I can rewrite `exactly(K)` as `atMost(K) - atMost(K - 1)`. For `atMost(K)`, shrinking `left` preserves validity, and at every `right` index, all `right - left + 1` subarrays ending at `right` are valid. Running this twice gives `O(N)` time."

### 4. Visual Proof & Trace
Example: `nums = [1, 2, 1, 2, 3]`, `k = 2`

Computing `atMost(k = 2)`:

| `right` | `nums[right]` | Window Freq Map | Action on `left` | Window `[left, right]` | Subarrays Ending at `r` (`r - l + 1`) |
| --- | --- | --- | --- | --- | --- |
| `0` | `1` | `{1: 1}` (1 distinct <= 2) | None (`left=0`) | `[1]` | `1` (`[1]`) |
| `1` | `2` | `{1: 1, 2: 1}` (2 distinct <= 2) | None (`left=0`) | `[1, 2]` | `2` (`[1,2]`, `[2]`) |
| `2` | `1` | `{1: 2, 2: 1}` (2 distinct <= 2) | None (`left=0`) | `[1, 2, 1]` | `3` (`[1,2,1]`, `[2,1]`, `[1]`) |
| `3` | `2` | `{1: 2, 2: 2}` (2 distinct <= 2) | None (`left=0`) | `[1, 2, 1, 2]` | `4` (`[1,2,1,2]`, `[2,1,2]`, `[1,2]`, `[2]`) |
| `4` | `3` | `{1: 2, 2: 2, 3: 1}` (3 distinct > 2) | Drop `1`, `2`, `1` (`left=3`) | `[2, 3]` | `2` (`[2,3]`, `[3]`) |

Total `atMost(2)` = `1 + 2 + 3 + 4 + 2 = 12`.
Similarly, `atMost(1)` = `1 + 1 + 1 + 1 + 1 = 5` (only single-element windows).
Therefore, `exactly(2) = 12 - 5 = 7`.

### 5. Explicit Complexity
*   **Time Complexity:** `O(N)` — `AtMost` runs twice, and in each pass `left` and `right` each advance at most `N` times.
*   **Auxiliary Space:** `O(N)` — the frequency array/map stores at most `N` entries.
*   **Output Space:** `O(1)` — returns a single integer count.

### 6. Idiomatic Code (C# & Python)

**Problem (LeetCode 992 - Hard):** Given an integer array `nums` and an integer `k`, return the number of good subarrays of `nums`. A good array is an array where the number of different integers in that array is exactly `k`.

```csharp
public class Solution {
    public int SubarraysWithKDistinct(int[] nums, int k) {
        // Guard clause: empty input or non-positive k cannot form valid subarrays
        if (nums == null || nums.Length == 0 || k <= 0) {
            return 0;
        }

        // Core identity: exactly(k) = atMost(k) - atMost(k - 1)
        return AtMost(nums, k) - AtMost(nums, k - 1);
    }

    private int AtMost(int[] nums, int maxDistinct) {
        if (maxDistinct <= 0) {
            return 0;
        }

        // LeetCode 992 guarantees 1 <= nums[i] <= nums.Length, making a fixed array safe and fast.
        // If values could be negative or arbitrary, swap this for Dictionary<int, int>.
        int[] freq = new int[nums.Length + 1];
        int distinctCount = 0;
        int left = 0;
        int totalSubarrays = 0;

        // Expand window with right pointer
        for (int right = 0; right < nums.Length; right++) {
            if (freq[nums[right]] == 0) {
                distinctCount++;
            }
            freq[nums[right]]++;

            // Contract window from left while distinct count exceeds target
            while (distinctCount > maxDistinct) {
                freq[nums[left]]--;
                if (freq[nums[left]] == 0) {
                    distinctCount--;
                }
                left++;
            }

            // Every subarray ending at 'right' and starting in [left, right] has <= maxDistinct values
            totalSubarrays += (right - left + 1);
        }

        return totalSubarrays;
    }
}
```

```python
from collections import defaultdict

def subarraysWithKDistinct(nums: list[int], k: int) -> int:
    # Guard clause: empty input or non-positive k cannot form valid subarrays
    if not nums or k <= 0:
        return 0

    # Helper function: counts subarrays with AT MOST max_distinct unique integers
    def atMost(max_distinct: int) -> int:
        if max_distinct <= 0:
            return 0

        freq: dict[int, int] = defaultdict(int)
        left = 0
        total_subarrays = 0

        # Expand window: slide right pointer over the entire array
        for right in range(len(nums)):
            freq[nums[right]] += 1

            # Shrink window: if unique elements exceed max_distinct, advance left
            while len(freq) > max_distinct:
                freq[nums[left]] -= 1
                if freq[nums[left]] == 0:
                    del freq[nums[left]]
                left += 1

            # All subarrays ending at 'right' starting in [left, right] are valid
            total_subarrays += (right - left + 1)

        return total_subarrays

    # Core identity: exactly(k) = atMost(k) - atMost(k - 1)
    return atMost(k) - atMost(k - 1)
```

### 7. Edge-Case Dry Runs
*   **`k = 1` with duplicates (`nums = [1, 1, 1]`, `k = 1`):** `atMost(1)` counts `1 + 2 + 3 = 6`, `atMost(0)` returns `0`. Result: `6 - 0 = 6`.
*   **`k` larger than distinct count (`nums = [1, 2]`, `k = 3`):** `atMost(3)` counts `3`, `atMost(2)` counts `3`. Result: `3 - 3 = 0`.
*   **Single element (`nums = [5]`, `k = 1`):** `atMost(1) = 1`, `atMost(0) = 0`. Result: `1`.

### ⚠️ Gotchas & Pitfalls
*   **Base case `k - 1 == 0`:** When `k = 1`, `atMost(0)` must immediately return `0` without entering the loop.
*   **When the `atMost(K) - atMost(K - 1)` trick applies:** Only use this reduction when shrinking a valid window keeps it valid (such as "at most `K` distinct elements" in LC 992 / LC 340, or "sum at most `S`" with non-negative numbers in LC 930 / LC 1248).
*   **Array vs. `Dictionary<int, int>` in C#:** Using `new int[nums.Length + 1]` works when `1 <= nums[i] <= nums.Length` and avoids hashing overhead, whereas `Dictionary<int, int>` is needed if inputs can be negative or larger than `nums.Length`.
