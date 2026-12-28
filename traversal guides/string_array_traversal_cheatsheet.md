# 🧭 String ↔ Array Traversal Cheatsheet

If you already know how to walk through an array, you already know how to solve almost every string traversal problem. Strings are simply arrays of characters—you can use the exact same pointer patterns, as long as you keep one clear rule true at every step.

Think of these traversal patterns using three everyday physical pictures:
- **Calipers / Bookends (Two Pointers from Ends):** Imagine holding a row of books between your two hands and moving one hand inward at a time. Everything outside your hands is already checked, so you never need to look back.
- **Slow Writer & Fast Scout (In-Place Compaction):** Imagine a fast scout running ahead to inspect every item while a slow writer stands at the front, stamping only the valid items into place.
- **A Physical Sliding Frame (Sliding Window):** Imagine a cardboard viewfinder gliding across a row of numbers. When you slide the frame one notch to the right, you don't re-count everything inside—you only add the one new item entering on the right and drop the one item leaving on the left.

In a 45-minute interview, moving from a **Naive** `O(N^2)` nested loop to an **Optimal** `O(N)` traversal comes down to eliminating that wasted re-scanning. A brute-force nested loop starts at every index and re-reads the middle elements over and over again. By keeping a small running state (like a sum or frequency map) and moving pointers forward without backing up, each element enters and leaves your view at most once, dropping the total work to `O(N)`.

---

## 🗺️ Pattern Decision Flowchart

Use this quick decision tree when you first read a string or array problem to pick the right traversal template in seconds.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 18}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Q1{"🔍 Exact pattern search<br/>in text?"}
    Q1 -->|"Yes"| KMP["🔎 KMP / Rolling Hash<br/>O(N + M)"]
    Q1 -->|"No"| Q2{"🪞 Symmetric ends or<br/>sorted pair check?"}
    Q2 -->|"Yes"| TP1["↔️ Two Pointers<br/>(Ends to Center)"]
    Q2 -->|"No"| Q3{"⏩ In-place filter,<br/>dedupe, or partition?"}
    Q3 -->|"Yes"| TP2["⏩ Slow / Fast<br/>Compaction"]
    Q3 -->|"No"| Q4{"🪟 Contiguous range<br/>with fixed size k?"}
    Q4 -->|"Yes"| SW1["🪟 Fixed Window<br/>(Size k)"]
    Q4 -->|"No"| SW2["📏 Variable Window<br/>or AtMost(k) - AtMost(k-1)"]

    style Q1 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Q2 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Q3 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Q4 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style KMP fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style TP1 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style TP2 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style SW1 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style SW2 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
```

---

## 🧩 Pattern Mapping (String vs. Array)

Notice how every string task has a direct array twin. The **Rule That Must Stay True** (the invariant) is what guarantees you can safely skip re-checking old elements.

| 🧠 Pattern | 🔤 String: Common Tasks | 🔢 Array: Common Tasks | 🧷 Rule That Must Stay True |
|---|---|---|---|
| ↔️ **Two pointers (ends → center)** | Palindrome checks, symmetric comparisons, selective reverse (e.g., reverse vowels) | Reverse array, pair checks in sorted arrays, two-sum on sorted | Everything outside `[L, R]` is already processed; move pointers inward without revisiting settled parts. |
| ⏩ **Two pointers (slow / fast)** | Filter/remove chars, compress, dedupe adjacent groups | Remove elements in-place, dedupe sorted array, partitioning | `fast` scouts ahead; `slow` marks the next write slot; prefix `[0 .. slow - 1]` stays valid. |
| 🪟 **Fixed-size sliding window (`k`)** | Metrics on all substrings of length `k` (vowel count, anagram window) | Metrics on all subarrays of length `k` (sum/avg, distinct count, window max/min) | Window size is always `k`; update in `O(1)` by adding the right item and removing the left item. |
| 📏 **Variable sliding window (at most `K`)** | Longest substring under constraint (no repeat, `<= k` distinct, `<= k` replacements) | Longest/shortest subarray under constraint (`<= k` distinct, sum bounds) | Expand `right`; while invalid, shrink `left` until valid; only record answers when the window is valid. |
| 🧮 **Frequency map (global / window)** | Anagrams, distinct counts, "can construct" problems | Distinct counts, frequency constraints in windows | The map or fixed-size array always reflects counts of items in the current scope. |
| 🎯 **Exactly `K` (via `AtMost` trick)** | Count substrings with exactly `k` distinct or special chars | Count subarrays with exactly `k` distinct numbers | `count(exactly k) = count(at most k) - count(at most k - 1)`. |

### 💡 Why `AtMost(k) - AtMost(k - 1)` Beats a Single `== k` Window

A common trap in interviews is trying to count "exact `k` distinct" subarrays with a single sliding window. Here is why that breaks down from first principles:
- A standard variable sliding window relies on **one-way validity**: when the window becomes invalid (`> k` distinct), shrinking `left` restores validity, and *every* shorter window inside `[left, right]` ending at `right` is also valid.
- With an exact equality constraint (`== k`), a valid window can contain **duplicate elements** on its left edge (for example, `[1, 2, 1]` has `2` distinct values, and its suffix `[2, 1]` *also* has `2` distinct values). If you shrink `left` to count `[2, 1]`, you lose the leading `1` that might be needed when `right` moves forward. If you don't shrink `left`, you miss `[2, 1]`.
- By rewriting `exactly(k)` as `atMost(k) - atMost(k - 1)`, both halves become clean one-way windows: for any valid `atMost(limit)` window `[left, right]`, all `right - left + 1` subarrays ending at `right` are guaranteed to have `<= limit` distinct elements. Subtracting `atMost(k - 1)` leaves only the subarrays with **exactly** `k` distinct elements.

---

## ⚡ Accelerators (Where Strings and Arrays Diverge)

- **Prefix Sums (Arrays):** Arrays frequently use a prefix-sum array to answer any range-sum query in `O(1)` time after `O(N)` preprocessing, turning repeated subarray sum checks into simple hash-map lookups.
- **KMP & Rolling Hash (Strings):** Exact substring search avoids `O(N * M)` backtracking by precomputing a Longest Prefix Suffix (LPS) table in KMP, or by comparing rolling hashes in `O(1)` per step (always verifying character-by-character on hash hits to guard against collisions).

---

## 🔁 For-Loop vs. While-Loop Decision Rules

Choosing the right loop structure makes your boundary invariant obvious to your interviewer and prevents off-by-one bugs.

### ✅ Prefer `for` when…
- **Deterministic step:** The index advances by one step per iteration, visiting each position once from left to right.
- **Expand-right windows:** Most sliding window solutions use `for (int right = 0; right < n; right++)` because the right boundary always advances steadily.
- **Table building:** You are populating prefix sums, LPS tables, or Z-arrays sequentially.

### ✅ Prefer `while` when…
- **Conditional skipping:** Pointer movement depends on the data and may skip multiple positions at once (e.g., skipping non-alphanumeric characters or shrinking a window until valid).
- **Independent two-end pointers:** Both `left` and `right` converge toward each other (`while (left < right)`).
- **Draining a structure:** You consume a stack, queue, or deque until it becomes empty.

---

## 🧱 Canonical Templates (Quick Picks)

| 🧠 Pattern | Outer Loop | Inner Loop | Why It Works |
|---|---|---|---|
| ↔️ Two pointers (ends) | `while left < right` | Optional "skip" `while` | Both pointers move based on content, not fixed steps. |
| ⏩ Slow / fast compaction | `for fast in ...` | None | `fast` visits each index once; `slow` advances only on valid writes. |
| 🪟 Fixed window (`k`) | `for i in range(k, n)` | None | One slide per step with predictable `i` and `i - k` indices. |
| 📏 Variable window (at most `K`) | `for right in ...` | `while invalid: left++` | `right` expands once; `left` advances monotonically to restore the invariant. |
| 🎯 Exactly `K` count | Two calls to `atMost()` | `while invalid: left++` | Converts an exact equality constraint into two standard `atMost` windows. |

---

## 💻 Complete Idiomatic Implementations (C# & Python)

Below are complete, runnable implementations of all five core traversal patterns in both C# (.NET 8/9) and Python (3.11+), including guard clauses and overflow protection.

### C# (.NET 8/9)

```csharp
using System;
using System.Collections.Generic;

public static class TraversalCheatsheet
{
    // 1. Two Pointers (Ends -> Center): Valid Palindrome ignoring non-alphanumeric chars
    // Time: O(N) | Auxiliary Space: O(1) | Output Space: O(1)
    public static bool IsPalindrome(ReadOnlySpan<char> s)
    {
        if (s.IsEmpty) return true;

        int left = 0;
        int right = s.Length - 1;

        while (left < right)
        {
            // Skip characters that do not participate in comparison
            while (left < right && !char.IsLetterOrDigit(s[left])) left++;
            while (left < right && !char.IsLetterOrDigit(s[right])) right--;

            if (char.ToLowerInvariant(s[left]) != char.ToLowerInvariant(s[right]))
            {
                return false;
            }

            left++;
            right--;
        }

        return true;
    }

    // 2. Two Pointers (Slow / Fast): In-place deduplication of a sorted array
    // Time: O(N) | Auxiliary Space: O(1) | Output Space: O(1)
    public static int RemoveDuplicates(int[] nums)
    {
        if (nums is null || nums.Length == 0) return 0;

        // slow marks the next write position; index 0 is always unique
        int slow = 1;
        for (int fast = 1; fast < nums.Length; fast++)
        {
            if (nums[fast] != nums[slow - 1])
            {
                nums[slow] = nums[fast];
                slow++;
            }
        }

        return slow;
    }

    // 3. Fixed-Size Sliding Window (size = k): Maximum sum of any subarray of length k
    // Time: O(N) | Auxiliary Space: O(1) | Output Space: O(1)
    public static long MaxSumFixedWindow(int[] nums, int k)
    {
        if (nums is null || k <= 0 || k > nums.Length)
        {
            throw new ArgumentException("Window size k must be between 1 and nums.Length.");
        }

        // Use long to guard against 32-bit integer overflow when summing elements
        long windowSum = 0;
        for (int i = 0; i < k; i++)
        {
            windowSum += nums[i];
        }

        long bestSum = windowSum;
        for (int i = k; i < nums.Length; i++)
        {
            // Cast nums[i] to long before subtracting so extreme int values cannot overflow 32-bit arithmetic
            windowSum += (long)nums[i] - nums[i - k];
            if (windowSum > bestSum)
            {
                bestSum = windowSum;
            }
        }

        return bestSum;
    }

    // 4. Variable Sliding Window (At Most K): Longest substring with at most k distinct chars
    // Time: O(N) | Auxiliary Space: O(min(N, K)) | Output Space: O(1)
    public static int LongestSubstringAtMostKDistinct(string s, int k)
    {
        if (string.IsNullOrEmpty(s) || k <= 0) return 0;

        var counts = new Dictionary<char, int>();
        int left = 0;
        int maxLen = 0;

        for (int right = 0; right < s.Length; right++)
        {
            char c = s[right];
            counts[c] = counts.GetValueOrDefault(c) + 1;

            // Shrink from left until the window invariant (distinct <= k) is restored
            while (counts.Count > k)
            {
                char leftChar = s[left];
                counts[leftChar]--;
                if (counts[leftChar] == 0)
                {
                    counts.Remove(leftChar);
                }
                left++;
            }

            // Record answer only while the window is guaranteed valid
            maxLen = Math.Max(maxLen, right - left + 1);
        }

        return maxLen;
    }

    // 5. Exactly K (via AtMost trick): Count subarrays with exactly k distinct integers
    // Time: O(N) | Auxiliary Space: O(N) | Output Space: O(1)
    public static long CountSubarraysExactlyKDistinct(int[] nums, int k)
    {
        if (nums is null || k <= 0) return 0;
        return CountAtMostKDistinct(nums, k) - CountAtMostKDistinct(nums, k - 1);
    }

    private static long CountAtMostKDistinct(int[] nums, int k)
    {
        if (k <= 0) return 0;

        var counts = new Dictionary<int, int>();
        int left = 0;
        long total = 0;

        for (int right = 0; right < nums.Length; right++)
        {
            int val = nums[right];
            counts[val] = counts.GetValueOrDefault(val) + 1;

            while (counts.Count > k)
            {
                int leftVal = nums[left];
                counts[leftVal]--;
                if (counts[leftVal] == 0)
                {
                    counts.Remove(leftVal);
                }
                left++;
            }

            // Every subarray ending at 'right' and starting in [left .. right] is valid
            total += right - left + 1;
        }

        return total;
    }

    public static void Main()
    {
        Console.WriteLine($"Palindrome: {IsPalindrome("A man, a plan, a canal: Panama")}"); // True
        int[] dedupeInput = { 1, 1, 2, 2, 3 };
        Console.WriteLine($"Unique Count: {RemoveDuplicates(dedupeInput)}"); // 3
        Console.WriteLine($"Max Fixed Sum: {MaxSumFixedWindow(new[] { 2, 1, 5, 1, 3, 2 }, 3)}"); // 9
        Console.WriteLine($"Longest AtMost 2: {LongestSubstringAtMostKDistinct("eceba", 2)}"); // 3
        Console.WriteLine($"Exactly 2 Distinct: {CountSubarraysExactlyKDistinct(new[] { 1, 2, 1, 2, 3 }, 2)}"); // 7
    }
}
```

### Python (3.11+)

```python
from collections import defaultdict


def is_palindrome(s: str) -> bool:
    """
    Two Pointers (Ends -> Center): Valid palindrome ignoring non-alphanumeric chars.
    Time: O(N) | Auxiliary Space: O(1) | Output Space: O(1)
    """
    left, right = 0, len(s) - 1

    while left < right:
        # Skip characters that do not participate in comparison
        while left < right and not s[left].isalnum():
            left += 1
        while left < right and not s[right].isalnum():
            right -= 1

        if s[left].lower() != s[right].lower():
            return False

        left += 1
        right -= 1

    return True


def remove_duplicates(nums: list[int]) -> int:
    """
    Two Pointers (Slow / Fast): In-place deduplication of a sorted array.
    Time: O(N) | Auxiliary Space: O(1) | Output Space: O(1)
    """
    if not nums:
        return 0

    # slow marks the next write position; index 0 is always unique
    slow = 1
    for fast in range(1, len(nums)):
        if nums[fast] != nums[slow - 1]:
            nums[slow] = nums[fast]
            slow += 1

    return slow


def max_sum_fixed_window(nums: list[int], k: int) -> int:
    """
    Fixed-Size Sliding Window (size = k): Maximum sum of any subarray of length k.
    Time: O(N) | Auxiliary Space: O(1) | Output Space: O(1)
    """
    if k <= 0 or k > len(nums):
        raise ValueError("Window size k must be between 1 and len(nums).")

    window_sum = sum(nums[:k])
    best_sum = window_sum

    for i in range(k, len(nums)):
        # Slide window right by adding nums[i] and dropping nums[i - k]
        window_sum += nums[i] - nums[i - k]
        if window_sum > best_sum:
            best_sum = window_sum

    return best_sum


def longest_substring_at_most_k_distinct(s: str, k: int) -> int:
    """
    Variable Sliding Window (At Most K): Longest substring with at most k distinct chars.
    Time: O(N) | Auxiliary Space: O(min(N, K)) | Output Space: O(1)
    """
    if not s or k <= 0:
        return 0

    counts: dict[str, int] = defaultdict(int)
    left = 0
    max_len = 0

    for right, ch in enumerate(s):
        counts[ch] += 1

        # Shrink from left until the window invariant (distinct <= k) is restored
        while len(counts) > k:
            left_ch = s[left]
            counts[left_ch] -= 1
            if counts[left_ch] == 0:
                del counts[left_ch]
            left += 1

        # Record answer only while the window is guaranteed valid
        max_len = max(max_len, right - left + 1)

    return max_len


def count_subarrays_exactly_k_distinct(nums: list[int], k: int) -> int:
    """
    Exactly K (via AtMost trick): Count subarrays with exactly k distinct integers.
    Time: O(N) | Auxiliary Space: O(N) | Output Space: O(1)
    """
    def at_most(limit: int) -> int:
        if limit <= 0:
            return 0
        counts: dict[int, int] = defaultdict(int)
        left = 0
        total = 0

        for right, val in enumerate(nums):
            counts[val] += 1
            while len(counts) > limit:
                left_val = nums[left]
                counts[left_val] -= 1
                if counts[left_val] == 0:
                    del counts[left_val]
                left += 1

            # Every subarray ending at 'right' and starting in [left .. right] is valid
            total += right - left + 1

        return total

    return at_most(k) - at_most(k - 1)


if __name__ == "__main__":
    assert is_palindrome("A man, a plan, a canal: Panama") is True
    sample = [1, 1, 2, 2, 3]
    assert remove_duplicates(sample) == 3
    assert max_sum_fixed_window([2, 1, 5, 1, 3, 2], 3) == 9
    assert longest_substring_at_most_k_distinct("eceba", 2) == 3
    assert count_subarrays_exactly_k_distinct([1, 2, 1, 2, 3], 2) == 7
    print("All traversal template assertions passed.")
```

---

## 🧠 Pattern Signals → Instant Choice

- **"Substring or subarray with constraint"** → Use a **sliding window** (`for right` + `while invalid`).
- **"Exactly `k` distinct / `k` special items"** → Use **`AtMost(k) - AtMost(k - 1)`**.
- **"Find pattern occurrences in text"** → Use **KMP / Z-algorithm / Rabin-Karp** (table-driven forward scan).
- **"Symmetric, palindrome, or sorted pair"** → Use **two pointers** (`while left < right`).
- **"Remove / filter / dedupe in-place"** → Use **slow / fast compaction** (`for fast`).

---

## 🎙️ What to Say Out Loud (Naive → Optimal Pivot)

In a live FAANG interview, narrate the bottleneck before jumping to the template:

> *"The brute-force approach checks every `(left, right)` pair and scans the slice between them, which takes `O(N^2)` time because we keep re-computing the same middle elements. Instead, we can maintain a running state—like a window sum or character frequency map—and move our pointers forward without ever backing up. Because each element enters and leaves our window at most once, the total time drops to `O(N)`."*

If the prompt asks for **exactly `k`** distinct items, add this one-liner:

> *"An `== k` window isn't monotonic when duplicates exist on the left edge, so I'll compute `atMost(k) - atMost(k - 1)`. Each helper is a standard `O(N)` sliding window where `right - left + 1` counts all valid subarrays ending at `right`."*

---

## 🧪 Concrete Dry-Run & Edge-Case Traces

### 1. Variable Window Trace: `LongestSubstringAtMostKDistinct("eceba", k = 2)`

| Step | `right` / Char | `counts` Map | Valid (`<= 2`)? | Action on `left` | Window `[left..right]` | `maxLen` |
|---|---|---|---|---|---|---|
| 1 | `0` (`'e'`) | `{e:1}` | Yes | Keep `left = 0` | `"e"` | `1` |
| 2 | `1` (`'c'`) | `{e:1, c:1}` | Yes | Keep `left = 0` | `"ec"` | `2` |
| 3 | `2` (`'e'`) | `{e:2, c:1}` | Yes | Keep `left = 0` | `"ece"` | `3` |
| 4 | `3` (`'b'`) | `{e:2, c:1, b:1}` | No (`3 > 2`) | Drop `'e'` (`left=1`), drop `'c'` (`left=2`) | `"eb"` | `3` |
| 5 | `4` (`'a'`) | `{e:1, b:1, a:1}` | No (`3 > 2`) | Drop `'e'` (`left=3`), drop `'b'` (`left=4`) | `"a"` | `3` |

Result: `3` (`"ece"`). Notice how `left` only moves forward (`0 -> 2 -> 4`), so the inner `while` loop runs at most `N` times total across the whole string.

### 2. Edge-Case Dry Runs

1. **Empty input (`s = ""` or `nums = []`):**
   - `IsPalindrome("")`: `s.IsEmpty` returns `true` immediately.
   - `RemoveDuplicates([])`: returns `0` before entering the loop.
   - `LongestSubstringAtMostKDistinct("", 2)`: guard `string.IsNullOrEmpty(s)` returns `0`.
2. **Boundary `k` (`k <= 0` or `k > N`):**
   - `MaxSumFixedWindow([1, 2], 3)`: `k > nums.Length` throws `ArgumentException` cleanly instead of indexing out of bounds.
   - `CountSubarraysExactlyKDistinct([1, 2], 0)`: returns `0` immediately; when `k = 1`, `CountAtMostKDistinct(nums, 0)` returns `0` cleanly.
3. **All duplicates (`nums = [2, 2, 2]`):**
   - `RemoveDuplicates([2, 2, 2])`: `slow` starts at `1`. For `fast = 1, 2`, `nums[fast] == nums[0]`, so `slow` never advances and returns `1`.
4. **32-bit integer overflow (`nums = [int.MinValue, int.MaxValue]`, `k = 1`):**
   - Step 1 (`i = 0`): `windowSum = -2147483648L`.
   - Step 2 (`i = 1`): `(long)int.MaxValue - int.MinValue` computes `2147483647L - (-2147483648L) = 4294967295L` in 64-bit arithmetic, avoiding 32-bit overflow before updating `windowSum` to `2147483647L`.
