# Phase 03: Sliding Window

> **Focus:** Fixed-Size Windows, Dynamic Variable-Size Windows, Frequency Counters, Fast Index Boundary Jumps, Rolling Validity Indicators, and Sparse String Pre-filtering.  
> **Source Curriculum:** [`Senior_dsa_question_list.md`](../Senior_dsa_question_list.md) — Phase 3 (Problems #14–#18)

### Sliding Window Pattern Decision Guide

```mermaid
flowchart TD
    Start["🔍 Contiguous Subarray or Substring Problem"] --> Q1{"📏 Is window size k fixed?"}
    Q1 -->|"Yes"| Fixed["🪟 Fixed-Size Window<br/>Add nums["i"], evict nums["i - k"]"]
    Q1 -->|"No (Dynamic)"| Q2{"🎯 Maximize or Minimize length?"}
    Q2 -->|"Maximize (Longest valid)"| Long["📈 Expand right; shrink or slide left<br/>when window becomes invalid"]
    Q2 -->|"Minimize (Shortest valid)"| Short["📉 Expand right until valid;<br/>shrink left while still valid"]

    style Start fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Q1 fill:#fff8e1,stroke:#f9a825,color:#e65100
    style Q2 fill:#fff8e1,stroke:#f9a825,color:#e65100
    style Fixed fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Long fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style Short fill:#fce4ec,stroke:#c2185b,color:#880e4f
```

---

## 14. Maximum Average Subarray I (LeetCode #643)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟢 Easy |
| **Priority** | ⚪ Reinforcement |
| **Pattern Tags** | `#sliding-window` `#fixed-size` `#array` `#running-accumulator` |
| **LeetCode Link** | [Maximum Average Subarray I](https://leetcode.com/problems/maximum-average-subarray-i/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given an integer array `nums` consisting of `n` elements, and an integer `k`, find a contiguous subarray whose length is equal to `k` that has the maximum average value, and return this value. Any answer with a calculation error less than `10^-5` will be accepted.
- **Key Constraints:**
  - `n == nums.Length`
  - `1 <= k <= n <= 10^5`
  - `-10^4 <= nums[i] <= 10^4`
- **Senior Edge Cases to Defend:**
  - `k == n`: The entire array is the only valid window, so we just compute the initial sum and return it divided by `k`.
  - All negative numbers (for example, `nums = [-5, -3, -10, -2]`, `k = 2`): If you initialize `maxSum` to `0`, your code will wrongly return `0` instead of the best negative sum (`-5`). Always initialize `maxSum` to the sum of the very first window.
  - Integer overflow: Here `10^5 * 10^4 = 10^9` fits in a 32-bit `int`, but using a 64-bit `long` for the running sum is a great habit so larger input ranges never silently overflow.
  - Repeated division: Dividing by `k` inside the loop wastes `O(N)` floating-point divisions. Since `k` is positive and constant, we only need to maximize the integer sum and divide by `k` once at the very end.

### 2. Summary & Sample Input / Output
- **Core Idea:** Keep a running sum of a fixed-size window of width `k`. As you slide one step to the right, add the new element entering on the right and subtract the old element leaving on the left.
- **Sample 1:**
  - **Input:** `nums = [1, 12, -5, -6, 50, 3]`, `k = 4`
  - **Window Evaluations:**
    - Window `[0..3]`: `1 + 12 + (-5) + (-6) = 2`
    - Window `[1..4]`: `2 + 50 - 1 = 51`
    - Window `[2..5]`: `51 + 3 - 12 = 42`
  - **Output:** `12.75000` (from `max(2, 51, 42) / 4 = 51 / 4`)

### 3. How the Window Moves & Pattern Trigger

#### 3.1 How to Spot This Pattern in Unseen Problems
When you read a problem and see **"contiguous subarray"** paired with a **fixed length `k`**, your radar should immediately light up for a **Fixed-Size Sliding Window**. Notice an important distinction here: `nums` can contain negative numbers! Normally, negative numbers break variable-size sliding windows because adding or removing an element no longer changes the sum in a predictable direction (which is when you would reach for Prefix Sum + Hash Map). Here, however, the window size is locked to `k`, so we never have to guess when to shrink or grow—we always add one element and drop one element.

#### 3.2 The Intuitive Spark
Imagine holding a cardboard cutout of width `k` over a row of numbers. As you slide that cutout one spot to the right, almost everything inside it stays the same. Only one number peeks in on the right edge, and one number slips out on the left edge. Instead of re-adding all `k` numbers from scratch, you just adjust your running total by subtracting the number that left and adding the number that arrived.

#### 3.3 The Naive Bottleneck & Why This Works
If we take the brute-force route, we start at every index `i` from `0` to `n - k` and sum the next `k` elements. Because neighboring windows share `k - 1` elements in common, we end up adding the same middle numbers over and over again. That costs `(n - k + 1) * k` additions, which degrades to `O(N^2)` when `k` is around `N / 2`.

By keeping a single running sum variable (`windowSum`), each slide updates in `O(1)` time:
`newWindowSum = oldWindowSum + nums[i] - nums[i - k]`
And because `k` never changes, maximizing `windowSum / k` is the exact same thing as maximizing `windowSum`.

#### 3.4 Window Regions & Pointers
At any step `i >= k`, the array is split into clear regions:

| Region | Index Range | Role in Algorithm |
| :--- | :--- | :--- |
| **Already Processed** | `[0 ... i - k - 1]` | Slid past and no longer in the window |
| **Leaving Element** | `[i - k]` | Subtracted from `windowSum` on this step |
| **Unchanged Middle** | `[(i - k + 1) ... i - 1]` | Carried over from the previous window |
| **Entering Element** | `[i]` | Added to `windowSum` on this step |
| **Not Yet Seen** | `[i + 1 ... N - 1]` | Waiting ahead of the window |

#### 3.5 Step-by-Step Transition Rules
1. **Build the first window (`0 <= i < k`):** Add the first `k` elements into `windowSum`, and set `maxSum = windowSum`.
2. **Slide across the array (`k <= i < n`):**
   - **Update the window sum:** Add `nums[i]` and subtract `nums[i - k]`.
   - **Update the best answer:** If `windowSum > maxSum`, update `maxSum = windowSum`.
3. **Return the average:** Once the loop finishes, return `(double)maxSum / k`.

#### 3.6 Concrete Step-by-Step State Trace & Edge-Case Dry Runs

**Happy Path Trace:** `nums = [1, 12, -5, -6, 50, 3]`, `k = 4`.

| Step / Index `i` | Action | Entering | Leaving | `windowSum` Calc | `windowSum` | `maxSum` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **0..3** | Init | `1, 12, -5, -6` | — | `1 + 12 - 5 - 6` | `2` | `2` |
| **4** | Slide | `50` (idx 4) | `1` (idx 0) | `2 + 50 - 1` | `51` | `51` |
| **5** | Slide | `3` (idx 5) | `12` (idx 1) | `51 + 3 - 12` | `42` | `51` |

Result: `51 / 4.0 = 12.75000`.

**Edge-Case Dry Run 1 (All-Negative Array):** `nums = [-5, -3, -10, -2]`, `k = 2`.
- **Init (`0..1`):** `windowSum = -5 + (-3) = -8`. We set `maxSum = -8` (not `0`!).
- **`i = 2`:** `windowSum = -8 + (-10) - (-5) = -13`. Since `-13 < -8`, `maxSum` stays `-8`.
- **`i = 3`:** `windowSum = -13 + (-2) - (-3) = -12`. Since `-12 < -8`, `maxSum` stays `-8`.
- **Result:** `-8 / 2.0 = -4.0`. Notice how initializing `maxSum` to `0` would have wrongly returned `0.0`.

**Edge-Case Dry Run 2 (`k == n`):** `nums = [5]`, `k = 1`.
- **Init (`0..0`):** `windowSum = 5`, `maxSum = 5`.
- **Slide loop:** `i` starts at `k = 1`, which is not `< 1`, so the loop is skipped cleanly.
- **Result:** `5 / 1.0 = 5.0`.

---

### 4. Approach, Complexity & Interview Talk Track

#### 4.1 Approach Selection
- **Approach 1 (Fixed Sliding Window - Optimal):** Runs in `O(N)` time and `O(1)` auxiliary space. It reads the array sequentially in a single pass with zero extra allocations.
- **Approach 2 (Prefix Sum Array):** Precomputes a prefix sum array of size `N + 1` and queries each window in `O(1)`. That costs `O(N)` extra memory and is only worth it if you have to answer many queries with *different* `k` values on the same static array.

#### 4.2 Complexity & Trade-Off Matrix

| Dimension | Approach 1: Rolling Window (Optimal) | Approach 2: Prefix Sum Array |
| :--- | :--- | :--- |
| **Time (Best / Avg / Worst)** | `O(N)` / `O(N)` / `O(N)` | `O(N)` / `O(N)` / `O(N)` |
| **Auxiliary Space** | `O(1)` (a few scalar variables) | `O(N)` (prefix sum array) |
| **Output Space** | `O(1)` (single `double`) | `O(1)` (single `double`) |
| **Cache Locality** | Optimal (single sequential scan) | Good (two array passes) |
| **Streaming Suitability** | Yes (can process a live stream) | No (needs full array upfront) |

#### 4.3 What to Say Out Loud (Interview Talk Track)
> "First, let me confirm the constraints: `k` is always between `1` and `n`, and numbers can be negative, right? Good—that tells me I shouldn't initialize my maximum sum to `0`, because an all-negative array would give a wrong answer.
>
> A brute-force approach would sum every window of size `k` from scratch, taking `O(N * k)` time because we keep re-adding the `k - 1` overlapping elements. Instead, since the window size is fixed, I can compute the sum of the first `k` elements, set `maxSum` to that initial sum, and then slide the window one step at a time—adding `nums[i]` and subtracting `nums[i - k]`. I'll use a `long` for the running sum to stay safe from overflow, and only divide by `k` once at the end. That gives us `O(N)` time, `O(1)` auxiliary space, and `O(1)` output space."

---

### 5. Production Implementations (C# & Python)

#### C# (.NET 8/9)

```csharp
// ============================================================================
// Maximum Average Subarray I (#643)
// Pattern: Fixed-Size Sliding Window
// Complexity: O(N) Time, O(1) Auxiliary Space, O(1) Output Space
// ============================================================================

public class Solution
{
    public double FindMaxAverage(int[] nums, int k)
    {
        // Guard against null arrays or invalid window sizes
        if (nums == null || nums.Length < k || k <= 0)
        {
            throw new ArgumentException("Array must contain at least k elements, and k must be positive.");
        }

        // Step 1: Sum the very first window [0 .. k - 1].
        // We use 'long' to prevent integer overflow if inputs are scaled up.
        long windowSum = 0;
        for (int i = 0; i < k; i++)
        {
            windowSum += nums[i];
        }

        // Initialize maxSum to the first window's sum so all-negative arrays work correctly
        long maxSum = windowSum;

        // Step 2: Slide the window from index k to the end of the array.
        // Each step adds the entering element and subtracts the leaving element.
        for (int i = k; i < nums.Length; i++)
        {
            windowSum += nums[i] - nums[i - k];

            if (windowSum > maxSum)
            {
                maxSum = windowSum;
            }
        }

        // Step 3: Divide by k only once at the end to avoid repeated floating-point divisions
        return (double)maxSum / k;
    }
}
```

#### Python (3.11+)

```python
from typing import List


class Solution:
    def findMaxAverage(self, nums: List[int], k: int) -> float:
        # Guard against invalid inputs or window sizes
        if not nums or k <= 0 or len(nums) < k:
            raise ValueError("Array must contain at least k elements, and k must be positive.")

        # Step 1: Compute the sum of the first window [0 .. k - 1].
        # Initializing max_sum to window_sum handles all-negative arrays safely.
        window_sum = sum(nums[:k])
        max_sum = window_sum

        # Step 2: Slide the window forward one element at a time.
        # Add nums[i] (entering) and subtract nums[i - k] (leaving).
        for i in range(k, len(nums)):
            window_sum += nums[i] - nums[i - k]
            if window_sum > max_sum:
                max_sum = window_sum

        # Step 3: Divide once at the end
        return max_sum / k
```

---

## 15. Longest Substring Without Repeating Characters (LeetCode #3)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#sliding-window` `#variable-size` `#hash-table` `#last-seen-map` |
| **LeetCode Link** | [Longest Substring Without Repeating Characters](https://leetcode.com/problems/longest-substring-without-repeating-characters/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given a string `s`, find the length of the longest substring without duplicate characters.
- **Key Constraints:**
  - `0 <= s.Length <= 5 * 10^4`
  - `s` consists of English letters, digits, symbols, and spaces.
- **Senior Edge Cases to Defend:**
  - `s = ""` (empty string): Must immediately return `0`.
  - `s = " "` (single space) or `s = "a"`: Must return `1`.
  - All identical characters (for example, `"bbbbb"`): Must return `1`.
  - All distinct characters (for example, `"abcdef"`): The window expands across the entire string and returns `s.Length`.
  - Stale `lastSeen` indices (for example, `"abba"`): When `right` sees `'a'` again at index `3`, `'a'` was previously at index `0`, which is already outside our current window (`left = 2`). We must never let `left` jump backward!

### 2. Summary & Sample Input / Output
- **Core Idea:** Keep a variable-size window `[left, right]` that always holds unique characters. Whenever `s[right]` is already inside the current window, jump `left` directly past the previous occurrence of `s[right]`.
- **Sample 1:**
  - **Input:** `s = "abcabcbb"` -> `3` (`"abc"`)
- **Sample 2:**
  - **Input:** `s = "pwwkew"` -> `3` (`"wke"`; note that `"pwke"` is a subsequence, not a contiguous substring)

### 3. How the Window Moves & Pattern Trigger

#### 3.1 How to Spot This Pattern in Unseen Problems
Whenever a problem asks for the **longest or shortest contiguous substring** with a rule that stays monotonic as you shrink the window (here: "no duplicate characters"—removing characters from a valid window keeps it valid, and adding a duplicate breaks it), think **Variable-Size Sliding Window**. Unlike Prefix Sum + Hash Map (which you need for arbitrary integer sums with negatives), uniqueness is purely additive and monotonic: once a duplicate appears at `right`, no substring starting at or before that duplicate's earlier index can ever be valid.

#### 3.2 The Intuitive Spark
Picture a flexible window frame sliding across the string. The right edge (`right`) keeps stretching forward one character at a time. As soon as `right` lands on a character that is already inside the frame, the window has a duplicate. Instead of inching `left` forward one character at a time to clear out the duplicate, we remember where we last saw that character and snap `left` straight to `lastSeen[c] + 1` in a single jump.

#### 3.3 The Naive Bottleneck & Why This Works
A brute-force solution checks every possible substring `s[i..j]` and scans it for duplicates using a set. Checking all `O(N^2)` substrings takes `O(N^3)` time (or `O(N^2)` if you reuse the set for each starting index `i`). That is far too slow for `N = 5 * 10^4`.

Why can we skip all starting positions between `left` and `lastSeen[c]`? Suppose `s[right]` is `'a'`, and `'a'` also sits at index `k` inside our current window `[left, right - 1]`. Any substring starting at `left, left + 1, ..., k` and ending at `right` will contain **both** `'a'`s, so none of them can be valid. Moving `left` straight to `k + 1` skips all those doomed starting points safely. And by taking `left = max(left, lastSeen[c] + 1)`, we guarantee `left` never moves backward if `lastSeen[c]` points to an old character we already left behind.

#### 3.4 Window Regions & Pointers

| Region | Index Range | Role in Algorithm |
| :--- | :--- | :--- |
| **Discarded Prefix** | `[0 ... left - 1]` | Characters we already moved past to avoid earlier duplicates |
| **Active Window** | `[left ... right]` | Guaranteed to contain only unique characters |
| **Not Yet Seen** | `[right + 1 ... N - 1]` | Remaining characters waiting to be scanned |

- `right`: Moves forward one character at a time from `0` to `N - 1`.
- `left`: Jumps forward past any duplicate inside `[left, right - 1]`.
- `lastSeen`: A simple lookup table of size 128 (`Span<int>` on the stack in C#, or a `dict` in Python) mapping each character to the last index where we saw it, initialized to `-1`.

```mermaid
flowchart LR
    Read["👉 Read c = s["right"]"] --> Check{"🔍 lastSeen["c"] &gt;= left?"}
    Check -->|"Yes (Collision inside window)"| Jump["⚡ Jump left = lastSeen["c"] + 1"]
    Check -->|"No (Stale or unseen)"| Keep["✅ Keep left unchanged"]
    Jump --> Update["📝 lastSeen["c"] = right<br/>Update maxLength"]
    Keep --> Update

    style Read fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Check fill:#fff8e1,stroke:#f9a825,color:#e65100
    style Jump fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style Keep fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Update fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
```

#### 3.5 Step-by-Step Transition Rules
1. **Read the next character:** `c = s[right]`.
2. **Check for a duplicate inside the active window:**
   - If `lastSeen[c] >= left`, that previous occurrence is inside our window, so jump `left = lastSeen[c] + 1`.
   - Otherwise, `c` is either new or its old index is already to the left of `left`, so leave `left` alone.
3. **Record and measure:** Set `lastSeen[c] = right` and update `maxLength = max(maxLength, right - left + 1)`.

#### 3.6 Concrete Step-by-Step State Trace & Edge-Case Dry Runs

**Happy Path Trace:** `s = "abcabcbb"`

| `right` | Char `s[right]` | `lastSeen[c]` | Duplicate in Window? | `left` Action | Window Range | Window String | Length | `maxLength` |
| :---: | :---: | :---: | :---: | :--- | :---: | :---: | :---: | :---: |
| **0** | `'a'` | `-1` | No | Keep `left = 0` | `[0..0]` | `"a"` | 1 | 1 |
| **1** | `'b'` | `-1` | No | Keep `left = 0` | `[0..1]` | `"ab"` | 2 | 2 |
| **2** | `'c'` | `-1` | No | Keep `left = 0` | `[0..2]` | `"abc"` | 3 | **3** |
| **3** | `'a'` | `0` | Yes (`0 >= 0`) | Jump `left = 0 + 1 = 1` | `[1..3]` | `"bca"` | 3 | 3 |
| **4** | `'b'` | `1` | Yes (`1 >= 1`) | Jump `left = 1 + 1 = 2` | `[2..4]` | `"cab"` | 3 | 3 |
| **5** | `'c'` | `2` | Yes (`2 >= 2`) | Jump `left = 2 + 1 = 3` | `[3..5]` | `"abc"` | 3 | 3 |
| **6** | `'b'` | `4` | Yes (`4 >= 3`) | Jump `left = 4 + 1 = 5` | `[5..6]` | `"cb"` | 2 | 3 |
| **7** | `'b'` | `6` | Yes (`6 >= 5`) | Jump `left = 6 + 1 = 7` | `[7..7]` | `"b"` | 1 | 3 |

Result: `3`.

**Edge-Case Dry Run 1 (Stale `lastSeen` Index):** `s = "abba"`

| `right` | Char `s[right]` | `lastSeen[c]` | Check `lastSeen[c] >= left` | `left` Action | Window | `maxLength` |
| :---: | :---: | :---: | :--- | :--- | :---: | :---: |
| **0** | `'a'` | `-1` | `-1 >= 0` is False | `left = 0` | `"a"` | 1 |
| **1** | `'b'` | `-1` | `-1 >= 0` is False | `left = 0` | `"ab"` | 2 |
| **2** | `'b'` | `1` | `1 >= 0` is True | Jump `left = 1 + 1 = 2` | `"b"` | 2 |
| **3** | `'a'` | `0` | `0 >= 2` is **False (Stale!)** | Keep `left = 2` (do NOT jump back to `1`!) | `"ba"` | **2** |

Notice how at `right = 3`, `'a'`'s old index `0` is already behind `left = 2`. Guarding with `lastSeen[c] >= left` prevents `left` from moving backward to `1` (which would have included the duplicate `'b'`s!).

**Edge-Case Dry Run 2 (Empty String):** `s = ""`
- The initial guard immediately returns `0` before allocating or looping.

---

### 4. Approach, Complexity & Interview Talk Track

#### 4.1 Approach Selection
- **Approach 1 (Last-Seen Index Jump - Optimal):** Uses a 128-slot `Span<int>` on the stack in C# (or a `dict` in Python). Runs in `N` loop iterations with zero heap allocations in C#.
- **Approach 2 (Sliding Window with `HashSet`):** Shrinks `left` one step at a time inside a `while` loop until the duplicate is removed. It is also `O(N)` time (up to `2N` pointer steps), but requires heap allocations and extra loop iterations when a duplicate sits near the right end of a long window.

#### 4.2 Complexity & Trade-Off Matrix

| Dimension | Approach 1: Last-Seen Index Jump | Approach 2: Sliding Window with HashSet |
| :--- | :--- | :--- |
| **Time (Best / Avg / Worst)** | `O(N)` / `O(N)` / `O(N)` (strictly `N` steps) | `O(N)` / `O(N)` / `O(N)` (up to `2N` steps) |
| **Auxiliary Space** | `O(1)` for ASCII (`128` ints on stack) or `O(min(N, M))` for Unicode | `O(min(N, M))` on heap (`M` = alphabet size) |
| **Output Space** | `O(1)` (single `int`) | `O(1)` (single `int`) |
| **GC Pressure** | Zero heap allocations (with `stackalloc`) | Heap allocations for `HashSet` |
| **Streaming Suitability** | Yes | Yes |

#### 4.3 What to Say Out Loud (Interview Talk Track)
> "Let me check the character set first—can `s` contain any ASCII character like spaces and symbols, or full Unicode? Since it's ASCII, I can use a fixed array of size 128 (or a hash map if we want general Unicode support).
>
> Brute force would check all `O(N^2)` substrings for duplicates, taking `O(N^3)` or `O(N^2)` time. Instead, I'll use a variable-size sliding window `[left, right]` that always contains unique characters. When `right` sees a character that's already inside the current window, I don't need to shrink `left` one character at a time—I can store each character's last seen index and jump `left` straight to `lastSeen[c] + 1`, making sure I only jump if `lastSeen[c] >= left` so `left` never moves backward. This runs in `O(N)` time, `O(1)` auxiliary space for ASCII (or `O(min(N, M))` for general alphabets), and `O(1)` output space."

---

### 5. Production Implementations (C# & Python)

#### C# (.NET 8/9)

```csharp
// ============================================================================
// Longest Substring Without Repeating Characters (#3)
// Pattern: Variable-Size Sliding Window with Fast Index Jump
// Complexity: O(N) Time, O(1) Auxiliary Stack Space (ASCII), O(1) Output Space
// ============================================================================

public class Solution
{
    public int LengthOfLongestSubstring(string s)
    {
        // Guard against null or empty strings
        if (string.IsNullOrEmpty(s))
        {
            return 0;
        }

        // Stack-allocate a 128-slot lookup table for standard ASCII characters.
        // Using stackalloc avoids heap allocations and garbage collection overhead.
        Span<int> lastSeen = stackalloc int[128];
        lastSeen.Fill(-1);

        int left = 0;
        int maxLength = 0;

        for (int right = 0; right < s.Length; right++)
        {
            char c = s[right];

            if (c < 128)
            {
                int prevIndex = lastSeen[c];

                // Only jump 'left' if the previous occurrence is inside the active window.
                // Stale indices (prevIndex < left) are ignored so 'left' never moves backward.
                if (prevIndex >= left)
                {
                    left = prevIndex + 1;
                }

                lastSeen[c] = right;
            }

            int currentLength = right - left + 1;
            if (currentLength > maxLength)
            {
                maxLength = currentLength;
            }
        }

        return maxLength;
    }
}

// ----------------------------------------------------------------------------
// Approach 2: Sliding Window with HashSet (Helpful for Unicode or Comparison)
// ----------------------------------------------------------------------------
public class SolutionHashSet
{
    public int LengthOfLongestSubstring(string s)
    {
        if (string.IsNullOrEmpty(s)) return 0;

        var set = new HashSet<char>();
        int left = 0;
        int maxLength = 0;

        for (int right = 0; right < s.Length; right++)
        {
            // Shrink from the left one step at a time until s[right] is no longer in the window
            while (set.Contains(s[right]))
            {
                set.Remove(s[left]);
                left++;
            }

            set.Add(s[right]);
            maxLength = Math.Max(maxLength, right - left + 1);
        }

        return maxLength;
    }
}
```

#### Python (3.11+)

```python
class Solution:
    def lengthOfLongestSubstring(self, s: str) -> int:
        # Guard against empty string
        if not s:
            return 0

        # Maps each character to its most recently seen 0-based index
        last_seen: dict[str, int] = {}
        left = 0
        max_length = 0

        for right, ch in enumerate(s):
            # Only jump 'left' if the previous occurrence is inside the active window.
            # Stale occurrences (last_seen[ch] < left) are ignored automatically.
            if ch in last_seen and last_seen[ch] >= left:
                left = last_seen[ch] + 1

            # Record the latest index of ch and update best window length
            last_seen[ch] = right
            current_length = right - left + 1
            if current_length > max_length:
                max_length = current_length

        return max_length
```

---

## 16. Longest Repeating Character Replacement (LeetCode #424)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#sliding-window` `#variable-size` `#frequency-map` `#monotonic-expansion` |
| **LeetCode Link** | [Longest Repeating Character Replacement](https://leetcode.com/problems/longest-repeating-character-replacement/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** You are given a string `s` and an integer `k`. You can choose any character of the string and change it to any other uppercase English character. You can perform this operation at most `k` times. Return the length of the longest substring containing the same letter you can get after performing the above operations.
- **Key Constraints:**
  - `1 <= s.Length <= 10^5`
  - `s` consists of only uppercase English letters (`'A'` through `'Z'`).
  - `0 <= k <= s.Length`
- **Senior Edge Cases to Defend:**
  - `k >= s.Length`: We can replace every character if needed, so the answer is immediately `s.Length`.
  - `k == 0`: No replacements are allowed, so the problem becomes finding the longest run of identical characters.
  - All characters already identical (for example, `"AAAA"`, `k = 2`): The window simply expands across the entire string without ever needing to shrink.

### 2. Summary & Sample Input / Output
- **Core Idea:** Keep a window `[left, right]` where the number of characters we would have to replace is at most `k`:
  `replacementsNeeded = windowLength - maxFreq = (right - left + 1) - maxFreq <= k`
- **Sample 1:**
  - **Input:** `s = "AABABBA"`, `k = 1`
  - **Output:** `4` (Both `"AABA"` and `"ABBA"` can become 4 identical letters with 1 replacement.)

### 3. How the Window Moves & Pattern Trigger

#### 3.1 How to Spot This Pattern in Unseen Problems
Look for **"longest substring"** combined with **"at most `k` changes/flips/replacements"**. Because character frequencies are non-negative and shrinking a window never increases the number of replacements needed, the validity rule `(windowLength - maxFreq) <= k` is monotonic. That tells you immediately that a **Variable-Size Sliding Window** works in `O(N)` time, without needing binary search or `O(N^2)` prefix checks.

#### 3.2 The Intuitive Spark
Imagine an elastic band holding a group of letters, and you have `k` wildcard tokens in your pocket. Inside the band, whichever letter appears most often is the "majority letter" (with count `maxFreq`), and you want to convert every other letter in the band to match it. As long as the number of non-majority letters (`windowLength - maxFreq`) is `<= k`, your band is valid. If it exceeds `k`, you've run out of wildcard tokens, so you slide `left` forward to drop a letter.

#### 3.3 The Naive Bottleneck & Why `maxFreq` Never Needs to Shrink
A brute-force approach checks every substring `(i, j)` from `0` to `N - 1`, counts all 26 letters, finds the most frequent letter, and checks if `(j - i + 1) - maxFreq <= k`. That takes `O(26 * N^2)` time, which times out for `N = 10^5`.

Now here is the clever trick that makes the sliding window `O(N)` without rescanning all 26 counts when `left` moves: **we never decrement `maxFreq`**. Why is that safe?
1. Suppose we have already found a valid window of size `W` using a majority count of `maxFreq`.
2. When the window becomes invalid and we move `left` forward, the true majority count inside the window might drop below `maxFreq`.
3. However, we are only looking for a window **strictly longer** than `W`! A smaller majority count can never beat our existing record `W`—a new record window can only happen when some letter's frequency climbs *above* the highest `maxFreq` we have ever seen.
4. Keeping `maxFreq` at its historical high acts as a simple, rock-solid filter that never over-reports a better answer.

#### 3.4 Window Regions & Pointers

| Region | Index Range | Role in Algorithm |
| :--- | :--- | :--- |
| **Dropped Prefix** | `[0 ... left - 1]` | Characters slid past after exceeding replacement budget `k` |
| **Active Window** | `[left ... right]` | Candidate window of length `L` with historical peak `maxFreq` |
| **Not Yet Seen** | `[right + 1 ... N - 1]` | Remaining characters waiting to be scanned |

- `right`: Expands the window, increments `counts[s[right] - 'A']`, and updates `maxFreq`.
- `left`: Advances by `1` whenever `(right - left + 1) - maxFreq > k`.
- `counts[26]`: Tracks how many times each uppercase letter appears in the current window.

#### 3.5 Step-by-Step Transition Rules
1. **Expand right:** Add `s[right]` to `counts` and update `maxFreq = max(maxFreq, counts[s[right] - 'A'])`.
2. **Check the replacement budget:** Compute `replacements = (right - left + 1) - maxFreq`.
3. **Slide left if over budget:** If `replacements > k`, decrement `counts[s[left] - 'A']` and increment `left`. Notice that because `right` only grew by `1`, sliding `left` by `1` keeps the window at its largest achieved size (non-shrinking window), so at the end `s.Length - left` equals the maximum valid window length!

#### 3.6 Concrete Step-by-Step State Trace & Edge-Case Dry Runs

**Happy Path Trace:** `s = "AABABBA"`, `k = 1`.

| `right` | Char | `counts` State | `maxFreq` | Window Len | Replacements (`L - maxFreq`) | Valid? (`<= 1`) | `left` Action | Active Window |
| :---: | :---: | :--- | :---: | :---: | :---: | :---: | :--- | :---: |
| **0** | `'A'` | `A:1` | 1 | 1 | `1 - 1 = 0` | Yes | Keep `left = 0` | `"A"` |
| **1** | `'A'` | `A:2` | 2 | 2 | `2 - 2 = 0` | Yes | Keep `left = 0` | `"AA"` |
| **2** | `'B'` | `A:2, B:1` | 2 | 3 | `3 - 2 = 1` | Yes | Keep `left = 0` | `"AAB"` |
| **3** | `'A'` | `A:3, B:1` | 3 | 4 | `4 - 3 = 1` | Yes | Keep `left = 0` | `"AABA"` |
| **4** | `'B'` | `A:3, B:2` | 3 | 5 | `5 - 3 = 2` | **No** | Evict `s[0]` (`'A'`), `left = 1` | `"ABAB"` |
| **5** | `'B'` | `A:2, B:3` | 3 | 5 | `5 - 3 = 2` | **No** | Evict `s[1]` (`'A'`), `left = 2` | `"BABB"` |
| **6** | `'A'` | `A:2, B:3` | 3 | 5 | `5 - 3 = 2` | **No** | Evict `s[2]` (`'B'`), `left = 3` | `"ABBA"` |

At the end, `len(s) - left = 7 - 3 = 4`.

**Edge-Case Dry Run (`k = 0`):** `s = "AABBA"`, `k = 0`.
- **`right = 0` (`'A'`):** `maxFreq = 1`, len `1`, replacements `0 <= 0` -> valid, `left = 0` (window size `1`).
- **`right = 1` (`'A'`):** `maxFreq = 2`, len `2`, replacements `0 <= 0` -> valid, `left = 0` (window size `2`).
- **`right = 2` (`'B'`):** `counts = {A:2, B:1}`, `maxFreq = 2`, len `3`, replacements `3 - 2 = 1 > 0` -> invalid! Evict `s[0]` (`'A'`), `left = 1` (window size stays `2`).
- **`right = 3` (`'B'`):** `counts = {A:1, B:2}`, `maxFreq = 2`, len `3`, replacements `3 - 2 = 1 > 0` -> invalid! Evict `s[1]` (`'A'`), `left = 2` (window size stays `2`).
- **`right = 4` (`'A'`):** `counts = {A:1, B:2}`, `maxFreq = 2`, len `3`, replacements `3 - 2 = 1 > 0` -> invalid! Evict `s[2]` (`'B'`), `left = 3` (window size stays `2`).
- **Result:** `5 - 3 = 2` (the longest identical run `"AA"` or `"BB"`).

---

### 4. Approach, Complexity & Interview Talk Track

#### 4.1 Approach Selection
- **Approach 1 (Dynamic Shrinking Window with `while` loop):** Easy to explain first because the window is always valid at the end of every iteration.
- **Approach 2 (Non-Shrinking Window with `if` branch - Optimal):** Replaces `while` with `if`. Once the window reaches a valid length `W`, it never shrinks—it only slides forward or grows. It runs in `N` loop steps with one simple `if` check per character.

#### 4.2 Complexity & Trade-Off Matrix

| Dimension | Approach 1: Dynamic Shrinking (`while`) | Approach 2: Non-Shrinking (`if`) |
| :--- | :--- | :--- |
| **Time Complexity** | `O(N)` amortized (up to `2N` steps) | `O(N)` (exactly `N` steps) |
| **Auxiliary Space** | `O(1)` (`26` integers on stack) | `O(1)` (`26` integers on stack) |
| **Output Space** | `O(1)` (single `int`) | `O(1)` (single `int`) |
| **Branch Predictability** | Inner `while` loop | Uniform single `if` per character |
| **Readability** | Very intuitive | Slightly subtle `maxFreq` invariant |

#### 4.3 What to Say Out Loud (Interview Talk Track)
> "Let me verify the alphabet—`s` only contains uppercase English letters `'A'` to `'Z'`, and `k` can be `0` up to `s.Length`, right?
>
> For any window `[left, right]`, the best letter to keep is whichever one appears most often (`maxFreq`). Everyone else in the window has to be replaced, so the window is valid whenever `(right - left + 1) - maxFreq <= k`.
>
> A neat optimization here is that we don't need to decrement `maxFreq` when we move `left`. Even if the true `maxFreq` drops, a smaller `maxFreq` can never produce a window longer than the best valid one we already found. So we can just slide `left` forward by 1 with an `if` check whenever `(right - left + 1) - maxFreq > k`, and return `s.Length - left` at the end. That runs in `O(N)` time, `O(1)` auxiliary space for the 26-letter array, and `O(1)` output space."

---

### 5. Production Implementations (C# & Python)

#### C# (.NET 8/9)

```csharp
// ============================================================================
// Longest Repeating Character Replacement (#424)
// Pattern: Variable-Size Sliding Window with Monotonic maxFreq
// Complexity: O(N) Time, O(1) Auxiliary Stack Space, O(1) Output Space
// ============================================================================

public class Solution
{
    public int CharacterReplacement(string s, int k)
    {
        // Guard against empty string or k covering the entire string
        if (string.IsNullOrEmpty(s)) return 0;
        if (s.Length <= k) return s.Length;

        // Stack-allocated 26-slot frequency table for 'A'..'Z' (zero heap allocations)
        Span<int> charCounts = stackalloc int[26];

        int left = 0;
        int maxFreq = 0;
        int maxWindow = 0;

        for (int right = 0; right < s.Length; right++)
        {
            int charIndex = s[right] - 'A';
            charCounts[charIndex]++;

            // Keep track of the highest single-letter frequency seen so far.
            // We never need to lower maxFreq when shrinking left, because a smaller
            // frequency can never beat the longest valid window we already found.
            if (charCounts[charIndex] > maxFreq)
            {
                maxFreq = charCounts[charIndex];
            }

            // If replacements needed exceed k, shrink from the left
            while ((right - left + 1) - maxFreq > k)
            {
                charCounts[s[left] - 'A']--;
                left++;
            }

            int currentLength = right - left + 1;
            if (currentLength > maxWindow)
            {
                maxWindow = currentLength;
            }
        }

        return maxWindow;
    }
}

// ----------------------------------------------------------------------------
// Approach 2: Non-Shrinking Window (Strictly N Steps)
// ----------------------------------------------------------------------------
public class SolutionNonShrinking
{
    public int CharacterReplacement(string s, int k)
    {
        if (string.IsNullOrEmpty(s)) return 0;
        if (s.Length <= k) return s.Length;

        Span<int> counts = stackalloc int[26];
        int left = 0;
        int maxFreq = 0;

        for (int right = 0; right < s.Length; right++)
        {
            maxFreq = Math.Max(maxFreq, ++counts[s[right] - 'A']);

            // If invalid, slide the window forward by 1 without shrinking its width
            if ((right - left + 1) - maxFreq > k)
            {
                counts[s[left] - 'A']--;
                left++;
            }
        }

        return s.Length - left;
    }
}
```

#### Python (3.11+)

```python
class Solution:
    def characterReplacement(self, s: str, k: int) -> int:
        # Guard against empty string or budget covering the entire string
        if not s:
            return 0
        if len(s) <= k:
            return len(s)

        # Fixed 26-slot frequency table for 'A'..'Z'
        counts = [0] * 26
        left = 0
        max_freq = 0

        for right, ch in enumerate(s):
            idx = ord(ch) - ord("A")
            counts[idx] += 1

            # Track the highest single-character frequency seen in any window so far.
            # We never need to shrink max_freq because a smaller frequency cannot beat
            # the longest valid window already discovered.
            if counts[idx] > max_freq:
                max_freq = counts[idx]

            # If replacements needed exceed k, slide the window forward by 1 (non-shrinking)
            if (right - left + 1) - max_freq > k:
                counts[ord(s[left]) - ord("A")] -= 1
                left += 1

        # Window size at the end equals the maximum valid window length found
        return len(s) - left
```

---

## 17. Permutation in String (LeetCode #567)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | 🔥 High |
| **Pattern Tags** | `#sliding-window` `#fixed-size` `#frequency-matching` `#scalar-matches` |
| **LeetCode Link** | [Permutation in String](https://leetcode.com/problems/permutation-in-string/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given two strings `s1` and `s2`, return `true` if `s2` contains a permutation of `s1`, or `false` otherwise. In other words, return `true` if one of `s1`'s permutations is a substring of `s2`.
- **Key Constraints:**
  - `1 <= s1.Length, s2.Length <= 10^4`
  - `s1` and `s2` consist of lowercase English letters.
- **Senior Edge Cases to Defend:**
  - `s1.Length > s2.Length`: A longer string can never fit inside a shorter string, so return `false` right away.
  - `s1.Length == 1`: Reduces to a simple single-character search with a window of size `1`.
  - Duplicate characters in `s1` (for example, `s1 = "aab"`, `s2 = "baab"`): We must match exact character counts, not just whether each unique character is present.

### 2. Summary & Sample Input / Output
- **Core Idea:** Slide a fixed-size window of width `k = s1.Length` across `s2`. Maintain a `matches` counter that tells us how many of the 26 letters currently have the exact same frequency in both `s1` and our active window. When `matches == 26`, we found a permutation!
- **Sample 1:**
  - **Input:** `s1 = "ab"`, `s2 = "eidbaooo"` -> `true` (`s2` contains `"ba"`, which is a permutation of `"ab"`).
- **Sample 2:**
  - **Input:** `s1 = "ab"`, `s2 = "eidboaoo"` -> `false`.

### 3. How the Window Moves & Pattern Trigger

#### 3.1 How to Spot This Pattern in Unseen Problems
Whenever a problem asks whether a **permutation or anagram** of string `s1` appears as a **contiguous substring** of `s2`, you know two things immediately:
1. Order inside the substring does not matter—only exact character frequencies matter.
2. Any valid substring must have the exact length `k = s1.Length`.

That locks in a **Fixed-Size Sliding Window** with a frequency table.

#### 3.2 The Intuitive Spark
Imagine a spice rack with 26 labeled jars (`'a'` through `'z'`). `s1` gives us the exact recipe for how many pinches of each letter we need. As we slide a frame of width `k = s1.Length` across `s2`, instead of checking all 26 jars from scratch after every single step, we keep a scoreboard called `matches` that tracks how many of the 26 jars currently match the recipe (including jars where both `s1` and the window have `0`). When the frame moves one step right, only two jars change—the entering letter and the leaving letter. The moment `matches` hits `26`, all 26 jars match and we return `true`.

#### 3.3 The Naive Bottleneck & Why `matches` Makes Every Slide `O(1)`
A brute-force approach extracts every substring of length `k` from `s2` and sorts it to compare against sorted `s1`. That costs `O((N - k) * k log k)` time. Even if you use two 26-element frequency arrays and compare all 26 slots on every slide, you still do `26` comparisons per character.

By tracking `matches` (a single `int` from `0` to `26`), each slide updates in `O(1)` time:
1. **Entering character (`inChar`):** Increment `s2Map[inChar]`.
   - If `s2Map[inChar] == s1Map[inChar]`, it just hit the exact target -> `matches++`.
   - Else if `s2Map[inChar] == s1Map[inChar] + 1`, it was matching before and just went over -> `matches--`.
2. **Leaving character (`outChar`):** Decrement `s2Map[outChar]`.
   - If `s2Map[outChar] == s1Map[outChar]`, it just dropped back down to the exact target -> `matches++`.
   - Else if `s2Map[outChar] == s1Map[outChar] - 1`, it was matching before and just fell short -> `matches--`.

#### 3.4 Window Regions & Pointers

| Region | Index Range | Role in Algorithm |
| :--- | :--- | :--- |
| **Already Processed** | `[0 ... i - k - 1]` | Slid past and no longer in the window |
| **Leaving Element** | `[i - k]` | Decremented in `s2Map` on this step |
| **Unchanged Middle** | `[(i - k + 1) ... i - 1]` | Carried over from the previous window |
| **Entering Element** | `[i]` | Incremented in `s2Map` on this step |
| **Not Yet Seen** | `[i + 1 ... N - 1]` | Waiting ahead of the window |

#### 3.5 Step-by-Step Transition Rules
1. **Seed the first window (`0 <= i < k`):** Count letters for `s1` into `s1Map` and the first `k` letters of `s2` into `s2Map`.
2. **Count initial matches:** Loop `0..25` and increment `matches` wherever `s1Map[i] == s2Map[i]`. If `matches == 26`, return `true`.
3. **Slide across `s2` (`k <= i < s2.Length`):**
   - Update `s2Map` and `matches` for the entering character `s2[i]`.
   - Update `s2Map` and `matches` for the leaving character `s2[i - k]`.
   - If `matches == 26`, return `true` immediately.
4. **No match found:** Return `false`.

#### 3.6 Concrete Step-by-Step State Trace & Edge-Case Dry Runs

**Happy Path Trace:** `s1 = "ab"`, `s2 = "eidbaooo"`, `k = 2`.  
Target `s1Map`: `a:1, b:1`, and the other 24 letters are `0`.  
Initially on `"ei"` (`e:1, i:1`), **4** letters mismatch (`a`, `b`, `e`, `i`), while the other **22** letters match (`0 == 0`). So `matches` starts at `22`.

| Window / Step `i` | Entering Char | Leaving Char | `s2Map` Changes | `matches` Update | Total `matches` | Found? |
| :--- | :---: | :---: | :--- | :--- | :---: | :---: |
| **Init (`0..1`) `"ei"`** | `e, i` | — | `e:1, i:1` | `a, b, e, i` mismatch (26 - 4) | **22** | No (`22 != 26`) |
| **`i = 2` `"id"`** | `'d'` (idx 2) | `'e'` (idx 0) | `d:1`, `e:0` | `'d'` breaks (`-1`), `'e'` restores (`+1`) | **22** | No |
| **`i = 3` `"db"`** | `'b'` (idx 3) | `'i'` (idx 1) | `b:1`, `i:0` | `'b'` matches (`+1`), `'i'` restores (`+1`) | **24** | No |
| **`i = 4` `"ba"`** | `'a'` (idx 4) | `'d'` (idx 2) | `a:1`, `d:0` | `'a'` matches (`+1`), `'d'` restores (`+1`) | **26** | **YES! Return `true`** |

**Edge-Case Dry Run 1 (No-Match Case):** `s1 = "ab"`, `s2 = "eidboaoo"`.
- **Init (`0..1`) `"ei"`:** `matches = 22`.
- **`i = 2` (`"id"`):** `matches = 22`.
- **`i = 3` (`"db"`):** `'b'` matches (`+1`), `'i'` restores (`+1`) -> `matches = 24`.
- **`i = 4` (`"bo"`):** `'o'` breaks (`-1`), `'d'` restores (`+1`) -> `matches = 24`.
- **`i = 5` (`"oa"`):** `'a'` matches (`+1`), `'b'` breaks (`-1`) -> `matches = 24`.
- **`i = 6` (`"ao"`):** `'o'` goes `1 -> 2` (was already mismatched, no change to `matches`), `'o'`? No, leaving is `'o'` at idx 4! `'o'` goes `2 -> 1` (still mismatched, no change) -> `matches = 24`.
- **`i = 7` (`"oo"`):** `'o'` goes `1 -> 2` (no change), `'a'` leaves (`1 -> 0`, breaks `'a'`, `-1`) -> `matches = 23`.
- Loop ends without hitting `26`, so we return `false`.

**Edge-Case Dry Run 2 (`s1.Length > s2.Length`):** `s1 = "abc"`, `s2 = "ab"`.
- The initial guard immediately returns `false` because `"ab"` cannot contain a 3-letter substring.

---

### 4. Approach, Complexity & Interview Talk Track

#### 4.1 Approach Selection
- **Approach 1 (Scalar `matches` Counter - Optimal):** Runs in `O(|s1| + |s2|)` time with strictly `O(1)` work per slide (at most 4 integer checks) and `O(1)` stack space.
- **Approach 2 (26-Slot Array Comparison):** Compares all 26 entries on each step (`O(26 * |s2|)`). Slightly shorter to write, but does 26 checks per slide instead of updating `matches` in `O(1)`.
- **Note on Prime Product Hashing:** Mapping each letter to a prime and comparing products sounds clever, but products overflow 64-bit integers quickly for strings of length `10^4` and require fragile modular arithmetic. Stick to frequency counts.

#### 4.2 Complexity & Trade-Off Matrix

| Dimension | Approach 1: Scalar `matches` Counter (Optimal) | Approach 2: 26-Slot Array Equality |
| :--- | :--- | :--- |
| **Time Complexity** | `O(|s1| + |s2|)` (`O(1)` per slide) | `O(|s1| + 26 * |s2|)` |
| **Auxiliary Space** | `O(1)` (`52` integers on stack) | `O(1)` (`52` integers on stack) |
| **Output Space** | `O(1)` (single `bool`) | `O(1)` (single `bool`) |
| **Work per Slide** | At most 4 integer comparisons | 26 integer comparisons |
| **Streaming Suitability** | Yes | Yes |

#### 4.3 What to Say Out Loud (Interview Talk Track)
> "Since both strings only contain lowercase English letters `'a'` to `'z'`, a permutation of `s1` in `s2` is just a contiguous substring of length `s1.Length` that has the exact same letter counts as `s1`.
>
> Instead of sorting every substring (`O(N * k log k)`) or comparing all 26 frequency slots on every shift, I'll slide a fixed window of size `k = s1.Length` across `s2` and maintain a `matches` counter—how many of the 26 letters currently have identical counts in both maps. When a character enters or leaves, I only update `matches` for those two letters in `O(1)` time. If `matches` ever reaches `26`, I return `true` immediately. That gives `O(|s1| + |s2|)` time, `O(1)` auxiliary space, and `O(1)` output space."

---

### 5. Production Implementations (C# & Python)

#### C# (.NET 8/9)

```csharp
// ============================================================================
// Permutation in String (#567)
// Pattern: Fixed-Size Sliding Window with O(1) Scalar Match Counter
// Complexity: O(|s1| + |s2|) Time, O(1) Auxiliary Stack Space, O(1) Output Space
// ============================================================================

public class Solution
{
    public bool CheckInclusion(string s1, string s2)
    {
        // Guard: a longer pattern can never appear inside a shorter string
        if (string.IsNullOrEmpty(s1) || string.IsNullOrEmpty(s2) || s1.Length > s2.Length)
        {
            return false;
        }

        // Stack-allocate frequency maps for lowercase English letters ('a' - 'z')
        Span<int> s1Map = stackalloc int[26];
        Span<int> s2Map = stackalloc int[26];
        int k = s1.Length;

        // Step 1: Seed the frequency maps for s1 and the first window of s2
        for (int i = 0; i < k; i++)
        {
            s1Map[s1[i] - 'a']++;
            s2Map[s2[i] - 'a']++;
        }

        // Step 2: Count how many of the 26 letters already match in frequency
        int matches = 0;
        for (int i = 0; i < 26; i++)
        {
            if (s1Map[i] == s2Map[i])
            {
                matches++;
            }
        }

        if (matches == 26) return true;

        // Step 3: Slide the window across s2 and update 'matches' in O(1) per step
        for (int i = k; i < s2.Length; i++)
        {
            int inChar = s2[i] - 'a';
            int outChar = s2[i - k] - 'a';

            // Process entering character s2[i]
            s2Map[inChar]++;
            if (s2Map[inChar] == s1Map[inChar])
            {
                matches++;
            }
            else if (s2Map[inChar] == s1Map[inChar] + 1)
            {
                matches--;
            }

            // Process leaving character s2[i - k]
            s2Map[outChar]--;
            if (s2Map[outChar] == s1Map[outChar])
            {
                matches++;
            }
            else if (s2Map[outChar] == s1Map[outChar] - 1)
            {
                matches--;
            }

            if (matches == 26)
            {
                return true;
            }
        }

        return false;
    }
}
```

#### Python (3.11+)

```python
class Solution:
    def checkInclusion(self, s1: str, s2: str) -> bool:
        # Guard: s1 cannot be a permutation substring if it is longer than s2
        if not s1 or not s2 or len(s1) > len(s2):
            return False

        k = len(s1)
        s1_map = [0] * 26
        s2_map = [0] * 26

        # Step 1: Seed frequency counts for s1 and the initial window of s2
        for i in range(k):
            s1_map[ord(s1[i]) - ord("a")] += 1
            s2_map[ord(s2[i]) - ord("a")] += 1

        # Step 2: Count how many of the 26 letter slots match initially
        matches = sum(1 for i in range(26) if s1_map[i] == s2_map[i])
        if matches == 26:
            return True

        # Step 3: Slide the fixed window and update 'matches' in O(1) per step
        for i in range(k, len(s2)):
            in_idx = ord(s2[i]) - ord("a")
            out_idx = ord(s2[i - k]) - ord("a")

            # Entering character s2[i]
            s2_map[in_idx] += 1
            if s2_map[in_idx] == s1_map[in_idx]:
                matches += 1
            elif s2_map[in_idx] == s1_map[in_idx] + 1:
                matches -= 1

            # Leaving character s2[i - k]
            s2_map[out_idx] -= 1
            if s2_map[out_idx] == s1_map[out_idx]:
                matches += 1
            elif s2_map[out_idx] == s1_map[out_idx] - 1:
                matches -= 1

            if matches == 26:
                return True

        return False
```

---

## 18. Minimum Window Substring (LeetCode #76)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🔴 Hard |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#sliding-window` `#variable-size` `#frequency-map` `#match-counter` `#sparse-filtering` |
| **LeetCode Link** | [Minimum Window Substring](https://leetcode.com/problems/minimum-window-substring/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given two strings `s` and `t` of lengths `m` and `n` respectively, return the minimum window substring of `s` such that every character in `t` (including duplicates) is included in the window. If there is no such substring, return the empty string `""`.
- **Key Constraints:**
  - `m == s.Length, n == t.Length`
  - `1 <= m, n <= 10^5`
  - `s` and `t` consist of uppercase and lowercase English letters.
- **Senior Edge Cases to Defend:**
  - `m < n`: It is impossible for `s` to contain all characters of `t`, so return `""` immediately.
  - `s == t`: Returns `s`.
  - Duplicate characters in `t` (for example, `t = "AABC"`): The window must contain at least two `'A'`s, one `'B'`, and one `'C'`.
  - No matching window exists: Return `""` cleanly (watch out for returning `s` by mistake when `minLen` was never updated).

### 2. Summary & Sample Input / Output
- **Core Idea:** Use a two-pointer variable-size window. Expand `right` until the window contains all required character counts from `t`, then shrink `left` as far as possible while keeping the window valid so we catch the shortest enclosing substring.
- **Sample 1:**
  - **Input:** `s = "ADOBECODEBANC"`, `t = "ABC"` -> `"BANC"`
- **Sample 2:**
  - **Input:** `s = "a"`, `t = "aa"` -> `""`

### 3. How the Window Moves & Pattern Trigger

#### 3.1 How to Spot This Pattern in Unseen Problems
Whenever a problem asks for the **shortest contiguous substring** that **covers a target set or target character counts**, think **Variable-Size Sliding Window (Expand until valid, Shrink while valid)**. Why does sliding window work here? Because character counts are non-negative: expanding `right` can only help satisfy missing requirements, and shrinking `left` can only drop characters. Once `[left, right]` is valid, extending `right` further can never make it shorter, so we are guaranteed we can safely advance `left` to find the tightest window ending at `right`.

#### 3.2 The Intuitive Spark
Imagine walking down a street (`s`) with a shopping list (`t`).
- **Hunt (`right` moves forward):** You toss items into your basket as you pass them until you have at least the required quantity of every item on your list.
- **Trim the excess (`left` moves forward):** Now that your basket is complete, you look back at the start of your path and drop any extra items you don't need—either items not on your list at all, or extras beyond what the list asked for. You keep trimming from the left until dropping one more item would make your basket incomplete. Right before that drop, you record the shortest distance. Then you drop that one item and let `right` start hunting again.

#### 3.3 The Naive Bottleneck & Why `formed == required` Works
A brute-force approach checks all `O(M^2)` substrings of `s` and counts their characters to see if they cover `t`, taking `O(M^3)` time.

To make the sliding window `O(M + N)`, we avoid comparing the whole frequency map on every step by tracking two integers:
1. `required`: The number of **distinct** characters in `t`.
2. `formed`: How many of those distinct characters currently meet or exceed their target count in our active window.

When `windowMap[c]` reaches `targetMap[c]` (hitting the exact target count), we increment `formed`. Whenever `formed == required`, our window is valid! When we evict `s[left]` and `windowMap[s[left]]` drops below `targetMap[s[left]]`, we decrement `formed` and stop shrinking.

#### 3.4 Window Regions & Pointers

| Region | Index Range | Role in Algorithm |
| :--- | :--- | :--- |
| **Trimmed Prefix** | `[0 ... left - 1]` | Extra or earlier characters already dropped from the window |
| **Active Window** | `[left ... right]` | Valid/shrinking candidate whenever `formed == required` |
| **Not Yet Seen** | `[right + 1 ... M - 1]` | Remaining characters waiting to be scanned |

```mermaid
flowchart TD
    Expand["👉 Expand right: add s["right"] to windowMap"] --> Match{"🎯 formed == required?"}
    Match -->|"No (Need more chars)"| Expand
    Match -->|"Yes (Valid window)"| Record["📏 Update minLen & bestStart<br/>Evict s["left"], increment left"]
    Record --> Match

    style Expand fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Match fill:#fff8e1,stroke:#f9a825,color:#e65100
    style Record fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

#### 3.5 Step-by-Step Transition Rules
1. **Expand `right`:** Add `c = s[right]` to `windowMap`. If `targetMap[c] > 0` and `windowMap[c] == targetMap[c]`, increment `formed`.
2. **Shrink `left` while valid (`formed == required`):**
   - If `right - left + 1 < minLen`, record `minLen = right - left + 1` and `bestStart = left`.
   - Remove `s[left]` from `windowMap`.
   - If `targetMap[s[left]] > 0` and `windowMap[s[left]] < targetMap[s[left]]`, decrement `formed`.
   - Increment `left`.
3. **Return the result:** If `minLen` is still `int.MaxValue`, return `""`; otherwise return `s.Substring(bestStart, minLen)`.

#### 3.6 Concrete Step-by-Step State Trace & Edge-Case Dry Runs

**Happy Path Trace:** `s = "ADOBECODEBANC"`, `t = "ABC"`. Target: `A:1, B:1, C:1` (`required = 3`).

| `right` | Char `s[right]` | `formed` | Valid? (`== 3`) | Shrinking Actions (`left`) | Candidate Window | Best Window So Far |
| :---: | :---: | :---: | :---: | :--- | :---: | :---: |
| **0..4** | `A,D,O,B,E` | 2 (`A, B`) | No | None (`left = 0`) | — | — |
| **5** | `'C'` | **3** (`A, B, C`) | **Yes** | Record `[0..5]`; drop `'A'` at `0` -> `formed = 2`, `left = 1` | `"ADOBEC"` (len 6) | `"ADOBEC"` (len 6) |
| **6..9** | `O,D,E,B` | 2 (`B, C`) | No | None (`left = 1`) | — | `"ADOBEC"` |
| **10** | `'A'` | **3** | **Yes** | Drop `D,O,B,E` (`1..4`); at `left = 5` (`'C'`), record `[5..10]`; drop `'C'` -> `formed = 2`, `left = 6` | `"CODEBA"` (len 6) | `"ADOBEC"` (len 6) |
| **11** | `'N'` | 2 | No | None (`left = 6`) | — | `"ADOBEC"` |
| **12** | `'C'` | **3** | **Yes** | Drop `O,D,E` (`6..8`); at `left = 9` (`'B'`), record `[9..12]`; drop `'B'` -> `formed = 2`, `left = 10` | `"BANC"` (len 4) | **`"BANC"` (len 4)** |

Result: `"BANC"`.

**Edge-Case Dry Run 1 (No-Match Case):** `s = "a"`, `t = "aa"`.
- `s.Length (1) < t.Length (2)` triggers the early guard and returns `""`.
- Even if `s = "ab"` and `t = "ac"`, `targetMap` has `required = 2`, `formed` only ever reaches `1` (`'a'`), the `while` loop never runs, `minLen` stays `int.MaxValue`, and we return `""`.

**Edge-Case Dry Run 2 (Duplicate Target Characters):** `s = "AAABBC"`, `t = "AABC"`.
- `targetMap`: `A:2, B:1, C:1`, so `required = 3`.
- At `right = 1` (`"AA"`): `windowMap['A'] == 2 == targetMap['A']` -> `formed = 1`.
- At `right = 2` (`"AAA"`): `windowMap['A'] == 3 != 2`, so `formed` stays `1` (we don't double-count `'A'`!).
- At `right = 3` (`"AAAB"`): `formed = 2`.
- At `right = 5` (`"AAABBC"`): `formed = 3`. Now `left` drops the extra `'A'` at index `0` (`windowMap['A']` goes `3 -> 2`, still valid!), then at `left = 1` records `"AABBC"` (len 5), and dropping `'A'` at `1` breaks `formed` to `2`. Result: `"AABBC"`.

---

### 4. Approach, Complexity & Interview Talk Track

#### 4.1 Approach Selection
- **Approach 1 (Direct ASCII Sliding Window - Optimal):** Uses two 128-slot `Span<int>` arrays on the stack in C# (or dictionaries in Python). Runs in `O(|S| + |T|)` time with zero heap allocations for the frequency tables.
- **Approach 2 (Filtered String Optimization):** If `s` is huge (e.g., `10^6` chars) and almost none of its characters appear in `t`, pre-filtering `s` into `(index, char)` pairs of only relevant characters skips scanning irrelevant characters during the `left` contraction phase.

#### 4.2 Complexity & Trade-Off Matrix

| Dimension | Approach 1: Direct ASCII Sliding Window | Approach 2: Filtered String Optimization |
| :--- | :--- | :--- |
| **Time Complexity** | `O(|S| + |T|)` | `O(|S| + |T|)` (faster constant factor when matches are sparse) |
| **Auxiliary Space** | `O(1)` (`128` ints on stack for ASCII) or `O(|T|)` | `O(|S_filtered| + |T|)` on heap |
| **Output Space** | `O(minLen)` (up to `O(|S|)` for the returned substring) | `O(minLen)` (up to `O(|S|)` for the returned substring) |
| **GC Pressure** | Zero heap allocations (except final `Substring`) | Allocates filtered list |
| **Streaming Suitability** | Yes | No (needs pre-filtering pass) |

#### 4.3 What to Say Out Loud (Interview Talk Track)
> "First, let me check: `s` and `t` can have both uppercase and lowercase letters, and `t` can have duplicates, right? If `s` is shorter than `t`, we can immediately return `""`.
>
> Instead of checking all `O(M^2)` substrings, I'll use a variable-size sliding window. I'll count the required frequencies of `t` and track `required`—the number of distinct characters in `t`. Then I'll expand `right` across `s`, incrementing `formed` whenever a character's count in the window hits its exact target count. Once `formed == required`, the window is valid, so I'll shrink `left` in a `while` loop to find the shortest valid window ending at `right`, updating `minLen` and `bestStart` before evicting `s[left]`. Each pointer moves at most `|S|` times, so this runs in `O(|S| + |T|)` time, `O(1)` auxiliary space for ASCII, and `O(|S|)` worst-case output space for the returned substring."

---

### 5. Production Implementations (C# & Python)

#### C# (.NET 8/9)

```csharp
// ============================================================================
// Minimum Window Substring (#76)
// Pattern: Variable-Size Sliding Window with Distinct Match Counter
// Complexity: O(|S| + |T|) Time, O(1) Auxiliary Stack Space, O(|S|) Output Space
// ============================================================================

public class Solution
{
    public string MinWindow(string s, string t)
    {
        // Guard: impossible if s is shorter than t or either string is empty
        if (string.IsNullOrEmpty(s) || string.IsNullOrEmpty(t) || s.Length < t.Length)
        {
            return string.Empty;
        }

        // Stack-allocated ASCII lookup tables (0-127 covers all upper/lower English letters)
        Span<int> targetMap = stackalloc int[128];
        int requiredMatches = 0;

        // Step 1: Build target frequency table and count distinct characters in t
        foreach (char c in t)
        {
            if (targetMap[c] == 0)
            {
                requiredMatches++;
            }
            targetMap[c]++;
        }

        Span<int> windowMap = stackalloc int[128];
        int formedMatches = 0;

        int left = 0;
        int minLen = int.MaxValue;
        int bestStart = 0;

        // Step 2: Expand the window with 'right'
        for (int right = 0; right < s.Length; right++)
        {
            char rightChar = s[right];
            windowMap[rightChar]++;

            // Increment formedMatches only when rightChar reaches its exact target count
            if (targetMap[rightChar] > 0 && windowMap[rightChar] == targetMap[rightChar])
            {
                formedMatches++;
            }

            // Step 3: Shrink 'left' while the window still covers all required characters
            while (formedMatches == requiredMatches)
            {
                int currentLen = right - left + 1;

                if (currentLen < minLen)
                {
                    minLen = currentLen;
                    bestStart = left;
                }

                char leftChar = s[left];
                windowMap[leftChar]--;

                // If removing leftChar drops its count below the target, the window is no longer valid
                if (targetMap[leftChar] > 0 && windowMap[leftChar] < targetMap[leftChar])
                {
                    formedMatches--;
                }

                left++;
            }
        }

        return minLen == int.MaxValue ? string.Empty : s.Substring(bestStart, minLen);
    }
}

// ----------------------------------------------------------------------------
// Approach 2: Filtered List Sliding Window
// Useful when |s| >>> |t| and matching characters are very sparse.
// ----------------------------------------------------------------------------
public class SolutionFilteredString
{
    public string MinWindow(string s, string t)
    {
        if (string.IsNullOrEmpty(s) || string.IsNullOrEmpty(t) || s.Length < t.Length)
        {
            return string.Empty;
        }

        var targetMap = new Dictionary<char, int>();
        foreach (char c in t)
        {
            targetMap[c] = targetMap.GetValueOrDefault(c, 0) + 1;
        }

        // Pre-filter: keep only characters from s that actually appear in t
        var filtered = new List<(int Index, char CharVal)>();
        for (int i = 0; i < s.Length; i++)
        {
            if (targetMap.ContainsKey(s[i]))
            {
                filtered.Add((i, s[i]));
            }
        }

        int required = targetMap.Count;
        var windowCounts = new Dictionary<char, int>();
        int formed = 0;
        int l = 0;
        int minLen = int.MaxValue;
        int bestStart = 0;

        for (int r = 0; r < filtered.Count; r++)
        {
            char c = filtered[r].CharVal;
            windowCounts[c] = windowCounts.GetValueOrDefault(c, 0) + 1;

            if (windowCounts[c] == targetMap[c])
            {
                formed++;
            }

            while (formed == required && l <= r)
            {
                int startIdx = filtered[l].Index;
                int endIdx = filtered[r].Index;
                int len = endIdx - startIdx + 1;

                if (len < minLen)
                {
                    minLen = len;
                    bestStart = startIdx;
                }

                char leftChar = filtered[l].CharVal;
                windowCounts[leftChar]--;
                if (windowCounts[leftChar] < targetMap[leftChar])
                {
                    formed--;
                }

                l++;
            }
        }

        return minLen == int.MaxValue ? string.Empty : s.Substring(bestStart, minLen);
    }
}
```

#### Python (3.11+)

```python
from collections import Counter


class Solution:
    def minWindow(self, s: str, t: str) -> str:
        # Guard: impossible if s is shorter than t or either string is empty
        if not s or not t or len(s) < len(t):
            return ""

        target_counts = Counter(t)
        required = len(target_counts)

        window_counts: dict[str, int] = {}
        formed = 0

        left = 0
        min_len = float("inf")
        best_start = 0

        for right, ch in enumerate(s):
            window_counts[ch] = window_counts.get(ch, 0) + 1

            # Increment 'formed' only when ch reaches its exact required count
            if ch in target_counts and window_counts[ch] == target_counts[ch]:
                formed += 1

            # Shrink from the left while the window still covers every character in t
            while formed == required:
                current_len = right - left + 1
                if current_len < min_len:
                    min_len = current_len
                    best_start = left

                left_ch = s[left]
                window_counts[left_ch] -= 1
                if left_ch in target_counts and window_counts[left_ch] < target_counts[left_ch]:
                    formed -= 1

                left += 1

        return "" if min_len == float("inf") else s[best_start : best_start + int(min_len)]
```
