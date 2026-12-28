# 📚 WEEK 04: TIER 1 CORE PROBLEM-SOLVING PATTERNS I

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
>
> 💡 **Instructor Note:** *This comprehensive playbook is your integrated reference for the five core optimization patterns. Read through each day sequentially to build your intuition from first principles, or jump directly to a specific pattern's trace table, code template, and interview talk track when reviewing.*

---

## Two-Pointers, Sliding Windows (Fixed & Variable), Divide & Conquer, Binary Search as Pattern

**Phase:** B (Patterns)

---

## 🎯 Learning Objectives

After completing this week, you will be able to:

1. ✅ **Apply Two-Pointer Patterns** — Choose between same-direction and opposite-direction pointers, define their invariant, and solve merge, deduplication, and pair-search problems in `O(1)` auxiliary space.
2. ✅ **Master Fixed-Size Sliding Windows** — Maintain running sums, averages, and monotonic deques to eliminate redundant `O(N * K)` work.
3. ✅ **Master Variable-Size Sliding Windows** — Use expand-and-shrink loops with frequency maps to solve substring and constraint-satisfaction problems in `O(N)` time.
4. ✅ **Decompose with Divide & Conquer** — Split problems into independent subproblems, analyze recurrences intuitively with the Master Theorem, and combine cross-boundary results cleanly.
5. ✅ **Use Binary Search on Answer Space** — Turn optimization problems ("find the minimum capacity" or "maximize the minimum distance") into monotonic feasibility checks.
6. ✅ **Communicate Like a Senior Engineer** — Articulate clarifying bounds, naive baselines, bottlenecks, invariants, and edge-case dry runs out loud in a 45-minute interview.

---

## 📖 WEEK 04 OVERVIEW

Week 04 teaches **five fundamental problem-solving patterns** that appear in more than 70% of medium-level coding interviews. Rather than memorizing isolated solutions, you are learning reusable templates that systematically turn `O(N^2)` brute-force loops into `O(N)` or `O(N log N)` production-grade algorithms.

| Pattern | Real-World Engineering Use Case | Typical Scale | Complexity Improvement |
| :--- | :--- | :--- | :--- |
| **Two-Pointers** | Merging sorted shards, in-place deduplication, resource allocation | 1B records | `O(N^2)` -> `O(N)` |
| **Fixed Sliding Window** | Stream processing, rolling moving averages, real-time telemetry | 1B events/day | `O(N * K)` -> `O(N)` |
| **Variable Sliding Window** | Log filtering, substring matching, rate-limit burst windows | 1B characters | `O(N^2)` -> `O(N)` |
| **Divide & Conquer** | External sorting, inversion/volatility counting, parallel reduction | 1B items | `O(N^2)` -> `O(N log N)` |
| **Binary Search on Answer** | Auto-scaling VM capacity, logistics scheduling, threshold tuning | Answer range | `O(N * R)` -> `O(N log R)` |

**Prerequisites & What Comes Next:**
- **Prerequisites:** Familiarity with Big-O notation (Week 1), array indexing and loops (Week 2), and sorting or hash maps (Week 3).
- **What Comes Next:** Week 5 builds monotonic stacks and partitioning on top of these pointer mechanics, and Weeks 6–11 weave sliding windows and binary search into trees, graphs, and dynamic programming.

---

# ⬅️➡️ DAY 1: TWO-POINTER PATTERNS AND INVARIANTS

## 🎓 Context: Efficient Manipulation of Sorted or Structured Arrays

### Engineering Problem: Merging Two Sorted Databases

Imagine you are leading a database migration where two separate shards—each containing 500 million sorted user records—must be merged into a single ordered dataset without blowing past your server's memory budget.

If you load both tables into a single buffer and run a general-purpose sort, you pay `O((N + M) log(N + M))` time and risk an out-of-memory crash. Instead, because both inputs are already sorted, you can place one pointer at the front of each stream, compare the current values, and write the smaller record forward. That two-pointer scan finishes in `O(N + M)` time using `O(1)` auxiliary space beyond the output itself.

### Clarifying Questions & Bounds (Interview Checklist)

Before writing a single line of code on a two-pointer problem, ask your interviewer:
- **Order & Mutability:** Is the input array already sorted, and am I allowed to modify it in-place?
- **Array Bounds & Nullability:** Can the array be empty, have length 1, or be `null`?
- **Value Range & Overflow:** Can summing two integers overflow a 32-bit signed `int` (e.g., `2 * 10^9 + 2 * 10^9`), or should we use `long`?
- **Duplicates & Return Format:** Are duplicate values allowed, and should pair indices be 0-indexed or 1-indexed?

> 🗣️ **What to Say Out Loud:** *"Since the input is sorted, a brute-force nested loop would re-check pairs we can already rule out in `O(N^2)` time. Let's use two pointers to eliminate impossible candidates on every step and bring this down to `O(N)` time and `O(1)` extra space."*

### Two-Pointer Pattern Framework

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start["⬅️➡️ Two-Pointer Problem"] --> Q{"What is the goal?"}
    Q -->|"Deduplicate, partition, or merge"| Same["👉👉 Same-Direction Pointers<br/>writeIdx tracks valid prefix; readIdx explores"]
    Q -->|"Find pair, check palindrome, or maximize span"| Opp["👉 👈 Opposite-Direction Pointers<br/>left starts at 0; right starts at N - 1"]
    Same --> Inv1["✅ Invariant: [0..writeIdx] is always valid"]
    Opp --> Inv2["✅ Invariant: Optimal answer lies inside [left..right]"]

    style Start fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Same fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Opp fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Inv1 fill:#f1f8e9,stroke:#558b2f,color:#33691e
    style Inv2 fill:#fff8e1,stroke:#f9a825,color:#f57f17
```

---

## 💡 Mental Model: Two Pointers as Bookmarks vs. Calipers

Keep the two sub-patterns mentally separate so you never mix up their invariants:

- **Same-Direction Pointers (Two Bookmarks):** Picture reading a messy list with two bookmarks. Your **writer bookmark** (`i` or `writeIdx`) stays at the end of the clean, finalized section on the left. Your **reader bookmark** (`j` or `readIdx`) scans ahead to inspect new items. Both move left-to-right, and `writeIdx <= readIdx` is always true. Everything at or before `writeIdx` is guaranteed valid.
- **Opposite-Direction Pointers (Closing Calipers):** Picture holding a pair of calipers at both ends of a sorted array (`left = 0`, `right = N - 1`). At each step, you inspect the pair `(left, right)` and close whichever jaw eliminates impossible candidates. The pointers move toward each other until `left >= right`, guaranteeing you never revisit a ruled-out region.

---

## 🔧 Mechanics: Complete Two-Pointer Implementations

### Pattern 1: Merge Sorted Arrays (In-Place from Back to Front)

- **Naive Baseline:** Append `nums2` into the empty tail of `nums1` and sort the whole array in `O((M + N) log(M + N))` time.
- **Computational Bottleneck:** Sorting discards the fact that `nums1[0..m-1]` and `nums2[0..n-1]` are already ordered.
- **Pattern Pivot:** If we merge from the front of `nums1`, we overwrite unread elements. Merging from the **back** (`k = m + n - 1`) writes into the empty buffer slots first, so no unread value is ever clobbered.
- **Complexity:** **Time** `O(M + N)` | **Auxiliary Space** `O(1)` | **Output Space** `O(1)` (in-place modification of `nums1`).

```csharp
public void MergeSortedArrays(int[] nums1, int m, int[] nums2, int n)
{
    // Guard: nothing to merge if nums2 is null/empty or nums1 lacks capacity
    if (nums1 == null || nums2 == null || n <= 0)
        return;

    int i = m - 1;      // Last valid element in nums1
    int j = n - 1;      // Last element in nums2
    int k = m + n - 1;  // Write position at the very end of nums1

    // Merge from back to front so we never overwrite unread elements in nums1
    while (i >= 0 && j >= 0)
    {
        if (nums1[i] > nums2[j])
        {
            nums1[k] = nums1[i];
            i--;
        }
        else
        {
            nums1[k] = nums2[j];
            j--;
        }
        k--;
    }

    // Copy any leftover elements from nums2 (remaining nums1 elements are already in place)
    while (j >= 0)
    {
        nums1[k] = nums2[j];
        j--;
        k--;
    }
}
```

```python
def merge_sorted_arrays(nums1: list[int], m: int, nums2: list[int], n: int) -> None:
    """Merge nums2 into nums1 in-place from back to front in O(M + N) time, O(1) space."""
    if not nums1 or not nums2 or n <= 0:
        return

    i = m - 1          # Last valid element in nums1
    j = n - 1          # Last element in nums2
    k = m + n - 1      # Write position at the end of nums1

    # Compare from the back so we never overwrite unread elements in nums1
    while i >= 0 and j >= 0:
        if nums1[i] > nums2[j]:
            nums1[k] = nums1[i]
            i -= 1
        else:
            nums1[k] = nums2[j]
            j -= 1
        k -= 1

    # Copy any remaining elements from nums2 (remaining nums1 elements are already in place)
    while j >= 0:
        nums1[k] = nums2[j]
        j -= 1
        k -= 1
```

**Trace Table:** `nums1 = [1, 2, 3, 0, 0, 0]`, `m = 3`, `nums2 = [2, 5, 6]`, `n = 3`

| Step | `i` (`nums1[i]`) | `j` (`nums2[j]`) | `k` | Comparison | Action & `nums1` State |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `2` (`3`) | `2` (`6`) | `5` | `3 <= 6` | Write `6` at `5`: `[1, 2, 3, 0, 0, 6]` |
| 2 | `2` (`3`) | `1` (`5`) | `4` | `3 <= 5` | Write `5` at `4`: `[1, 2, 3, 0, 5, 6]` |
| 3 | `2` (`3`) | `0` (`2`) | `3` | `3 > 2` | Write `3` at `3`: `[1, 2, 3, 3, 5, 6]` |
| 4 | `1` (`2`) | `0` (`2`) | `2` | `2 <= 2` | Write `2` at `2`: `[1, 2, 2, 3, 5, 6]` |
| 5 | `1` (`2`) | `-1` | `1` | `j < 0` | Loop ends; `nums1` is `[1, 2, 2, 3, 5, 6]` |

---

### Pattern 2: Remove Duplicates In-Place (Same-Direction)

- **Naive Baseline:** Allocate a `HashSet<int>` or new list, copy unique elements, and write them back—costing `O(N)` extra memory.
- **Computational Bottleneck:** Because the array is sorted, all duplicates are already adjacent; a hash set is wasted memory.
- **Pattern Pivot:** Use a slow `writeIdx` for the unique prefix and a fast `readIdx` to scan ahead. Whenever `nums[readIdx] != nums[writeIdx]`, advance `writeIdx` and copy.
- **Complexity:** **Time** `O(N)` | **Auxiliary Space** `O(1)` | **Output Space** `O(1)` (modifies input in-place).

```csharp
public int RemoveDuplicates(int[] nums)
{
    // Guard: null or empty array has 0 unique elements
    if (nums == null || nums.Length == 0)
        return 0;

    int writeIdx = 0;  // Marks the end of the deduplicated prefix [0..writeIdx]

    for (int readIdx = 1; readIdx < nums.Length; readIdx++)
    {
        // Only advance writeIdx when we discover a genuinely new value
        if (nums[readIdx] != nums[writeIdx])
        {
            writeIdx++;
            nums[writeIdx] = nums[readIdx];
        }
    }

    return writeIdx + 1;  // Length of the unique prefix
}
```

```python
def remove_duplicates(nums: list[int]) -> int:
    """Remove duplicates from a sorted list in-place; return count of unique elements."""
    if not nums:
        return 0

    write_idx = 0  # Marks the end of the deduplicated prefix

    for read_idx in range(1, len(nums)):
        if nums[read_idx] != nums[write_idx]:
            write_idx += 1
            nums[write_idx] = nums[read_idx]

    return write_idx + 1
```

**Trace Table:** `nums = [1, 1, 2, 2, 3]`

| Step | `writeIdx` | `readIdx` | `nums[readIdx]` vs `nums[writeIdx]` | Action |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `0` | `1` | `1 == 1` | Duplicate; skip |
| 2 | `0` | `2` | `2 != 1` | Increment `writeIdx` to `1`, set `nums[1] = 2` |
| 3 | `1` | `3` | `2 == 2` | Duplicate; skip |
| 4 | `1` | `4` | `3 != 2` | Increment `writeIdx` to `2`, set `nums[2] = 3` |
| End | `2` | — | — | Return `writeIdx + 1 = 3` (`[1, 2, 3]`) |

---

### Pattern 3: Container With Most Water (Opposite-Direction)

- **Naive Baseline:** Test every pair `(i, j)` with nested loops and compute `min(height[i], height[j]) * (j - i)` in `O(N^2)` time.
- **Computational Bottleneck:** Checking pairs where one wall is already shorter than the other and the width is shrinking cannot beat the current pair.
- **Pattern Pivot & Why Moving the Shorter Wall Never Misses the Optimal Pair:** Suppose `height[left] < height[right]`. The container's height is capped by `height[left]`, and its width is `right - left`. If we kept `left` fixed and moved `right` inward, the width would strictly shrink, and the height could *never* exceed `height[left]` (because `min(height[left], anything) <= height[left]`). Therefore, *every* pair `(left, k)` with `k < right` is strictly worse than `(left, right)`. We can safely discard `left` (`left++`) without missing the global optimum.
- **Complexity:** **Time** `O(N)` | **Auxiliary Space** `O(1)` | **Output Space** `O(1)`.

```csharp
public int MaxArea(int[] height)
{
    // Guard: need at least two walls to hold water
    if (height == null || height.Length < 2)
        return 0;

    int left = 0;
    int right = height.Length - 1;
    int maxArea = 0;

    while (left < right)
    {
        int width = right - left;
        int h = Math.Min(height[left], height[right]);
        maxArea = Math.Max(maxArea, width * h);

        // Always advance the shorter wall: keeping it fixed while shrinking width can never yield a larger area
        if (height[left] < height[right])
        {
            left++;
        }
        else
        {
            right--;
        }
    }

    return maxArea;
}
```

```python
def max_area(height: list[int]) -> int:
    """Find maximum water container area using opposite-direction pointers in O(N) time."""
    if not height or len(height) < 2:
        return 0

    left, right = 0, len(height) - 1
    best_area = 0

    while left < right:
        width = right - left
        h = min(height[left], height[right])
        best_area = max(best_area, width * h)

        # Move the shorter wall inward; keeping it fixed while width shrinks can never beat current area
        if height[left] < height[right]:
            left += 1
        else:
            right -= 1

    return best_area
```

**Trace Table:** `height = [1, 8, 6, 2, 5, 4, 8, 3, 7]`

| Step | `left` (`h[left]`) | `right` (`h[right]`) | Width | `min(h)` | Area | `maxArea` | Next Move |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `0` (`1`) | `8` (`7`) | `8` | `1` | `8` | `8` | `1 < 7` -> `left++` |
| 2 | `1` (`8`) | `8` (`7`) | `7` | `7` | `49` | `49` | `8 >= 7` -> `right--` |
| 3 | `1` (`8`) | `7` (`3`) | `6` | `3` | `18` | `49` | `8 >= 3` -> `right--` |
| 4 | `1` (`8`) | `6` (`8`) | `5` | `8` | `40` | `49` | `8 >= 8` -> `right--` |
| ... | ... | ... | ... | ... | ... | `49` | Terminates with `49` |

---

### Pattern 4: Two Sum in Sorted Array (Opposite-Direction)

- **Naive Baseline:** Check all pairs `(i, j)` in `O(N^2)` time, or build a `O(N)` hash map (which ignores that the input is already sorted).
- **Computational Bottleneck:** A hash map spends `O(N)` extra memory when sorted order already tells us which direction changes the sum.
- **Pattern Pivot:** Place `left = 0` and `right = N - 1`. If `nums[left] + nums[right] < target`, any pair with `left` and a smaller `right` would be even smaller, so `left` is too small (`left++`). Symmetrically, if the sum exceeds `target`, `right` is too large (`right--`).
- **Complexity:** **Time** `O(N)` | **Auxiliary Space** `O(1)` | **Output Space** `O(1)`.

```csharp
public int[] TwoSumSorted(int[] nums, int target)
{
    // Guard: need at least two numbers to form a pair
    if (nums == null || nums.Length < 2)
        return new int[] { -1, -1 };

    int left = 0;
    int right = nums.Length - 1;

    while (left < right)
    {
        // Use long to prevent 32-bit integer overflow when adding extreme values
        long sum = (long)nums[left] + nums[right];

        if (sum == target)
        {
            return new int[] { left + 1, right + 1 };  // 1-indexed per convention
        }
        else if (sum < target)
        {
            left++;   // Sum is too small; move left pointer to a larger value
        }
        else
        {
            right--;  // Sum is too large; move right pointer to a smaller value
        }
    }

    return new int[] { -1, -1 };
}
```

```python
def two_sum_sorted(nums: list[int], target: int) -> list[int]:
    """Return 1-indexed positions of two numbers summing to target in a sorted list."""
    if not nums or len(nums) < 2:
        return [-1, -1]

    left, right = 0, len(nums) - 1

    while left < right:
        current_sum = nums[left] + nums[right]
        if current_sum == target:
            return [left + 1, right + 1]
        elif current_sum < target:
            left += 1   # Need a larger sum
        else:
            right -= 1  # Need a smaller sum

    return [-1, -1]
```

**Trace Table:** `nums = [2, 7, 11, 15]`, `target = 9`

| Step | `left` (`nums[left]`) | `right` (`nums[right]`) | `sum` | Comparison vs `9` | Action |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `0` (`2`) | `3` (`15`) | `17` | `17 > 9` | `right--` |
| 2 | `0` (`2`) | `2` (`11`) | `13` | `13 > 9` | `right--` |
| 3 | `0` (`2`) | `1` (`7`) | `9` | `9 == 9` | Return `[1, 2]` |

---

### Pattern 5: Valid Palindrome (Opposite-Direction with Skip)

- **Naive Baseline:** Filter out non-alphanumeric characters into a new string, reverse it, and compare in `O(N)` time and `O(N)` space.
- **Computational Bottleneck:** Allocating a cleaned string and a reversed copy wastes `O(N)` heap memory.
- **Pattern Pivot:** Walk `left` forward and `right` backward in-place, skipping non-alphanumeric characters on the fly and comparing lowercased characters until the pointers meet.
- **Complexity:** **Time** `O(N)` | **Auxiliary Space** `O(1)` | **Output Space** `O(1)`.

```csharp
public bool IsPalindrome(string s)
{
    // Guard: null or single-character strings are trivially palindromic (or invalid if null)
    if (string.IsNullOrEmpty(s))
        return true;

    int left = 0;
    int right = s.Length - 1;

    while (left < right)
    {
        // Skip punctuation/spaces from the left while staying within bounds
        while (left < right && !char.IsLetterOrDigit(s[left]))
            left++;

        // Skip punctuation/spaces from the right while staying within bounds
        while (left < right && !char.IsLetterOrDigit(s[right]))
            right--;

        if (char.ToLowerInvariant(s[left]) != char.ToLowerInvariant(s[right]))
            return false;

        left++;
        right--;
    }

    return true;
}
```

```python
def is_palindrome(s: str) -> bool:
    """Check if string is a palindrome considering only alphanumeric characters."""
    if not s:
        return True

    left, right = 0, len(s) - 1

    while left < right:
        while left < right and not s[left].isalnum():
            left += 1
        while left < right and not s[right].isalnum():
            right -= 1

        if s[left].lower() != s[right].lower():
            return False

        left += 1
        right -= 1

    return True
```

**Trace Table:** `s = "A man, a plan, a canal: Panama"`

| Step | `left` | `s[left]` | `right` | `s[right]` | Action |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `0` | `'A'` | `29` | `'a'` | Lowercase `'a' == 'a'` -> match, `left=1`, `right=28` |
| 2 | `1 -> 2` | `' '` -> `'m'` | `28` | `'m'` | Skipped space at `1`; `'m' == 'm'` -> match |
| ... | ... | ... | ... | ... | Continues inward until `left >= right`, returns `true` |

### Edge-Case Dry Run (Day 1)
- **Empty or `null` input:** `RemoveDuplicates(new int[0])` returns `0`; `MaxArea(new int[] { 5 })` returns `0` because two walls are required.
- **All duplicates:** `[7, 7, 7]` in `RemoveDuplicates` keeps `writeIdx = 0` and returns `1`.
- **All punctuation:** `IsPalindrome(".,!")` advances `left` until `left == right`, exits cleanly, and returns `true`.

---

## ⚠️ Common Failure Modes: Day 1

### Failure 1: Moving the Wrong Pointer in Container With Most Water

**❌ WRONG — Advances the taller wall:**
```csharp
if (height[left] < height[right])
{
    right--;  // Width shrinks AND height is still capped by height[left]!
}
```

**✅ CORRECT — Move the shorter wall:**
```csharp
if (height[left] < height[right])
{
    left++;  // Only way to possibly find a taller limiting wall
}
```

### Failure 2: Comparing Punctuation Before Skipping

**❌ WRONG — Compares raw characters:**
```csharp
while (left < right) {
    if (s[left] != s[right])  // Fails on spaces or commas
        return false;
    left++;
    right--;
}
```

**✅ CORRECT — Skip non-alphanumeric characters with `left < right` guards:**
```csharp
while (left < right && !char.IsLetterOrDigit(s[left]))
    left++;
while (left < right && !char.IsLetterOrDigit(s[right]))
    right--;
```

### Failure 3: Breaking the Invariant Before Checking

**❌ WRONG — Overwrites before verifying uniqueness:**
```csharp
nums[writeIdx] = nums[readIdx];
writeIdx++;
```

**✅ CORRECT — Check uniqueness first, then advance `writeIdx`:**
```csharp
if (nums[readIdx] != nums[writeIdx]) {
    writeIdx++;
    nums[writeIdx] = nums[readIdx];
}
```

---

## 💾 Real Systems: PostgreSQL External Merge During Migration

During large-scale PostgreSQL migrations or external sort-merge joins, two sorted table partitions of 500 million records each cannot fit into RAM simultaneously. The storage engine opens a sequential read cursor on each partition, compares the head keys, and streams the smaller row directly to the output buffer. By advancing only the cursor that yielded the smaller row, the database completes the merge in a single `O(N + M)` sequential I/O pass with `O(1)` working memory.

---

## 🎯 Key Takeaways: Day 1

1. ✅ **Same-direction pointers** separate a validated prefix (`writeIdx`) from an exploration cursor (`readIdx`).
2. ✅ **Opposite-direction pointers** converge from both ends (`left = 0`, `right = N - 1`) by safely discarding impossible candidates.
3. ✅ **Always state your invariant** before coding: what is guaranteed true about `[0..writeIdx]` or `[left..right]`?
4. ✅ **Guard against overflow and short inputs** (`nums.Length < 2`, `long` sums).

## ✅ Day 1 Quiz

1. For *Container With Most Water*, if `height[left] < height[right]`, which pointer should move?
   - A) Move `left` right (`left++`) ✅
   - B) Move `right` left (`right--`)
   - C) Move both
   - D) Exit loop
2. In *Remove Duplicates*, what is the invariant for `writeIdx`?
   - A) The array is unsorted
   - B) Elements `[0..writeIdx]` are strictly unique ✅
   - C) `readIdx` never exceeds `writeIdx`
   - D) Every duplicate is deleted from memory
3. In *Valid Palindrome*, why do we include `left < right` inside the inner skip `while` loops?
   - A) To speed up the comparison
   - B) To prevent `left` or `right` from going out of bounds on all-punctuation strings ✅
   - C) To count spaces
   - D) To lowercase characters

---

# 🪟 DAY 2: SLIDING WINDOW FIXED SIZE PATTERNS

## 🎓 Context: Computing Statistics on Fixed-Size Subarrays

### Engineering Problem: Real-Time Moving Average Computation

Consider a stock-analytics platform ingesting 1 billion price ticks per day that must compute a 100-tick rolling average in real time.

If you slice out the last 100 ticks and sum them from scratch on every new tick, you perform `O(N * K)` operations—roughly `10^11` additions per day. By recognizing that consecutive windows share 99 out of 100 elements, you can maintain a running sum: subtract the oldest tick leaving the left edge and add the newest tick entering the right edge. That turns each update into `O(1)` work and drops the full pass to `O(N)`.

### Clarifying Questions & Bounds (Interview Checklist)

- **Window Size `k`:** Can `k` be `0`, negative, or larger than `nums.Length`?
- **Empty or Null Input:** What should we return if `nums` is `null` or empty?
- **Integer Overflow:** Can the sum of `k` elements exceed `int.MaxValue`? (Use `long` for large sums.)
- **Return Type:** Does the caller expect a single scalar (max sum) or an array of length `N - k + 1`?

> 🗣️ **What to Say Out Loud:** *"A brute-force approach recomputes every `k`-element window from scratch in `O(N * K)` time. Since adjacent windows overlap by `k - 1` elements, we can slide a fixed frame across the array—updating our state in `O(1)` amortized time per step for `O(N)` total time."*

### Fixed-Size Window Mechanics

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    Init["1. 🏗️ Build First Window<br/>Indices [0 .. k - 1]"] --> Record["2. 📝 Record Initial Metric<br/>maxSum or deque.First"]
    Record --> Slide["3. ➡️ Slide Frame to i<br/>Add nums["i"], Drop nums["i - k"]"]
    Slide --> Check{"More elements<br/>i &lt; N?"}
    Check -->|"Yes"| Record
    Check -->|"No"| Done["✅ Return Result"]

    style Init fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Record fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Slide fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Done fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
```

---

## 💡 Mental Model: Fixed Window as a Train Car

Imagine a train car of fixed length `K` rolling along a track of numbers. At any moment, only the `K` passengers inside the car are visible. When the train advances by one station (`i`), the passenger at `i - k` steps off the back door and the passenger at `i` steps onto the front door. You never recount the `K - 1` passengers who stayed seated.

---

## 🔧 Mechanics: Complete Fixed Window Implementations

### Pattern 1: Maximum Sum of K-Length Subarray

- **Naive Baseline:** Loop over every starting index `i` from `0` to `N - k` and sum `k` elements in `O(N * K)` time.
- **Computational Bottleneck:** Re-adding the `k - 1` overlapping elements on every step.
- **Pattern Pivot:** Compute the first window sum `[0..k-1]`, then for each `i >= k`, update `windowSum += nums[i] - nums[i - k]`.
- **Complexity:** **Time** `O(N)` | **Auxiliary Space** `O(1)` | **Output Space** `O(1)`.

```csharp
public int MaxSumKSubarray(int[] nums, int k)
{
    // Guard: cannot form a valid window if array is null/empty or k is out of range
    if (nums == null || nums.Length == 0 || k <= 0 || k > nums.Length)
        return 0;

    // 1. Compute the initial window [0 .. k - 1]
    int windowSum = 0;
    for (int i = 0; i < k; i++)
    {
        windowSum += nums[i];
    }

    int maxSum = windowSum;

    // 2. Slide forward: drop the element leaving at (i - k), add the element entering at i
    for (int i = k; i < nums.Length; i++)
    {
        windowSum = windowSum - nums[i - k] + nums[i];
        maxSum = Math.Max(maxSum, windowSum);
    }

    return maxSum;
}
```

```python
def max_sum_k_subarray(nums: list[int], k: int) -> int:
    """Find the maximum sum of any contiguous subarray of length k in O(N) time."""
    if not nums or k <= 0 or k > len(nums):
        return 0

    window_sum = sum(nums[:k])
    max_sum = window_sum

    # Slide the window: subtract the element leaving on the left, add the new right element
    for i in range(k, len(nums)):
        window_sum += nums[i] - nums[i - k]
        max_sum = max(max_sum, window_sum)

    return max_sum
```

**Trace Table:** `nums = [1, 3, 2, 4, 5, 1, 2]`, `k = 3`

| Step | Window Indices | Elements | Update Formula | `windowSum` | `maxSum` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Init | `[0..2]` | `[1, 3, 2]` | `1 + 3 + 2` | `6` | `6` |
| `i=3` | `[1..3]` | `[3, 2, 4]` | `6 - 1 + 4` | `9` | `9` |
| `i=4` | `[2..4]` | `[2, 4, 5]` | `9 - 3 + 5` | `11` | `11` |
| `i=5` | `[3..5]` | `[4, 5, 1]` | `11 - 2 + 1` | `10` | `11` |
| `i=6` | `[4..6]` | `[5, 1, 2]` | `10 - 4 + 2` | `8` | `11` |

---

### Pattern 2: K-Radius Subarray Averages

- **Naive Baseline:** For each center `i`, sum `[i - k .. i + k]` in `O(N * K)` time.
- **Computational Bottleneck:** Recomputing the `2k + 1` centered sum at every index.
- **Pattern Pivot:** Treat the centered radius `k` as a fixed window of size `2k + 1` starting at `0`, centered at `k`. As `i` advances from `2k + 1` to `N - 1`, the window center is `i - k` and the outgoing element is `i - (2k + 1)`.
- **Complexity:** **Time** `O(N)` | **Auxiliary Space** `O(1)` | **Output Space** `O(N)` for the returned averages array.

```csharp
public double[] GetAverages(int[] nums, int k)
{
    if (nums == null || nums.Length == 0)
        return Array.Empty<double>();

    int n = nums.Length;
    double[] result = new double[n];
    Array.Fill(result, -1);

    // Guard: negative radius or window size 2k + 1 larger than array leaves all -1
    if (k < 0)
        return result;

    long windowSize = 2L * k + 1;
    if (windowSize > n)
        return result;

    int winLen = (int)windowSize;
    long windowSum = 0;  // Use long to prevent overflow on large arrays
    for (int i = 0; i < winLen; i++)
    {
        windowSum += nums[i];
    }

    result[k] = (double)windowSum / winLen;

    for (int i = winLen; i < n; i++)
    {
        windowSum = windowSum - nums[i - winLen] + nums[i];
        result[i - k] = (double)windowSum / winLen;
    }

    return result;
}
```

```python
def get_averages(nums: list[int], k: int) -> list[float]:
    """Compute centered window averages of radius k (size 2k + 1) in O(N) time."""
    if not nums:
        return []

    n = len(nums)
    result = [-1.0] * n
    if k < 0:
        return result

    window_size = 2 * k + 1
    if window_size > n:
        return result

    window_sum = sum(nums[:window_size])
    result[k] = window_sum / window_size

    for i in range(window_size, n):
        window_sum += nums[i] - nums[i - window_size]
        result[i - k] = window_sum / window_size

    return result
```

---

### Pattern 3: Maximum in Sliding Window (Monotonic Deque)

- **Naive Baseline:** Scan each `k`-element window to find its maximum in `O(N * K)` time, or use a max-heap with lazy deletion in `O(N log N)`.
- **Computational Bottleneck:** When the current maximum leaves the window, we need the next largest candidate immediately without rescanning `k` elements.
- **Pattern Pivot:** Maintain a double-ended queue (`deque`) of **indices** whose values are strictly decreasing from front to back. Any older element smaller than the incoming `nums[i]` can *never* be the maximum again (since `nums[i]` is both larger and stays in the window longer), so we pop it from the back. The front of the deque is always the current window maximum.
- **Complexity:** **Time** `O(N)` (each index enters and leaves the deque at most once) | **Auxiliary Space** `O(K)` | **Output Space** `O(N - K + 1)`.

```csharp
public int[] MaxSlidingWindow(int[] nums, int k)
{
    // Guard: return empty array on invalid input or non-positive window size
    if (nums == null || nums.Length == 0 || k <= 0)
        return Array.Empty<int>();

    if (k > nums.Length)
        k = nums.Length;

    int[] result = new int[nums.Length - k + 1];
    LinkedList<int> deque = new();  // Stores indices in decreasing order of nums[index]

    for (int i = 0; i < nums.Length; i++)
    {
        // Evict the front index if it has slid out of the left boundary (i - k + 1)
        if (deque.Count > 0 && deque.First!.Value < i - k + 1)
            deque.RemoveFirst();

        // Pop smaller elements from the back: they are both smaller and older than nums[i]
        while (deque.Count > 0 && nums[deque.Last!.Value] < nums[i])
            deque.RemoveLast();

        deque.AddLast(i);

        // Record the window maximum once the first full window [0..k-1] is formed
        if (i >= k - 1)
            result[i - k + 1] = nums[deque.First!.Value];
    }

    return result;
}
```

```python
from collections import deque


def max_sliding_window(nums: list[int], k: int) -> list[int]:
    """Return the maximum in each k-sized sliding window using a monotonic deque in O(N) time."""
    if not nums or k <= 0:
        return []

    k = min(k, len(nums))
    result: list[int] = []
    dq: deque[int] = deque()  # Stores indices; values are strictly decreasing

    for i, val in enumerate(nums):
        # Drop indices that have fallen out of the left side of the window
        if dq and dq[0] < i - k + 1:
            dq.popleft()

        # Drop smaller elements from the back; they can never become the window maximum
        while dq and nums[dq[-1]] < val:
            dq.pop()

        dq.append(i)

        if i >= k - 1:
            result.append(nums[dq[0]])

    return result
```

**Trace Table:** `nums = [1, 3, -1, -3, 5, 3, 6, 7]`, `k = 3`

| `i` | `nums[i]` | Evict Out-of-Bounds | Pop Smaller Back | Deque Indices (Values) | Recorded Max |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `0` | `1` | — | — | `[0]` (`[1]`) | — |
| `1` | `3` | — | Pop `0` (`1 < 3`) | `[1]` (`[3]`) | — |
| `2` | `-1` | — | — | `[1, 2]` (`[3, -1]`) | `3` |
| `3` | `-3` | — | — | `[1, 2, 3]` (`[3, -1, -3]`) | `3` |
| `4` | `5` | — | Pop `3, 2, 1` | `[4]` (`[5]`) | `5` |
| `5` | `3` | — | — | `[4, 5]` (`[5, 3]`) | `5` |
| `6` | `6` | — | Pop `5, 4` | `[6]` (`[6]`) | `6` |
| `7` | `7` | — | Pop `6` | `[7]` (`[7]`) | `7` |

---

### Pattern 4: First Negative Integer in Every K-Length Window

- **Naive Baseline:** Scan each window of size `k` from left to right until you hit a negative number in `O(N * K)` time.
- **Computational Bottleneck:** Repeatedly scanning positive numbers across overlapping windows.
- **Pattern Pivot:** Enqueue only the indices of negative numbers. As the window slides, dequeue any index `< i - k + 1`; the front of the queue is the first negative number in the current window (or `0` if the queue is empty).
- **Complexity:** **Time** `O(N)` | **Auxiliary Space** `O(K)` | **Output Space** `O(N - K + 1)`.

```csharp
public long[] FirstNegativeInKWindows(int[] nums, int k)
{
    // Guard: return empty array if input is null/empty or window size k is invalid
    if (nums == null || nums.Length == 0 || k <= 0 || k > nums.Length)
        return Array.Empty<long>();

    long[] result = new long[nums.Length - k + 1];
    Queue<int> negativeIndices = new();

    // Process first window [0 .. k - 1]
    for (int i = 0; i < k; i++)
    {
        if (nums[i] < 0)
            negativeIndices.Enqueue(i);
    }

    result[0] = negativeIndices.Count > 0 ? nums[negativeIndices.Peek()] : 0;

    // Slide window from k to N - 1
    for (int i = k; i < nums.Length; i++)
    {
        // Remove indices that fell out of the left edge (i - k + 1)
        while (negativeIndices.Count > 0 && negativeIndices.Peek() < i - k + 1)
            negativeIndices.Dequeue();

        if (nums[i] < 0)
            negativeIndices.Enqueue(i);

        result[i - k + 1] = negativeIndices.Count > 0 ? nums[negativeIndices.Peek()] : 0;
    }

    return result;
}
```

```python
def first_negative_in_k_windows(nums: list[int], k: int) -> list[int]:
    """Find the first negative integer in every k-sized window in O(N) time."""
    if not nums or k <= 0 or k > len(nums):
        return []

    neg_indices: deque[int] = deque()
    result: list[int] = []

    for i in range(k):
        if nums[i] < 0:
            neg_indices.append(i)

    result.append(nums[neg_indices[0]] if neg_indices else 0)

    for i in range(k, len(nums)):
        while neg_indices and neg_indices[0] < i - k + 1:
            neg_indices.popleft()

        if nums[i] < 0:
            neg_indices.append(i)

        result.append(nums[neg_indices[0]] if neg_indices else 0)

    return result
```

**Trace Table:** `nums = [-8, 2, 3, -6, 10]`, `k = 2`

| Step | Window | `negativeIndices` | First Negative (`result`) |
| :--- | :--- | :--- | :--- |
| Init (`[0..1]`) | `[-8, 2]` | `[0]` | `-8` |
| `i=2` (`[1..2]`) | `[2, 3]` | `[]` (evicted `0`) | `0` |
| `i=3` (`[2..3]`) | `[3, -6]` | `[3]` | `-6` |
| `i=4` (`[3..4]`) | `[-6, 10]` | `[3]` | `-6` |

### Edge-Case Dry Run (Day 2)
- **`k <= 0` or `k > N`:** `MaxSumKSubarray([1, 2], 5)` and `FirstNegativeInKWindows([1, 2], 0)` return `0` / empty array immediately without throwing `IndexOutOfRangeException`.
- **All negative numbers:** `MaxSumKSubarray([-5, -2, -8], 2)` initializes `maxSum = -7` from the first window rather than `0`, so it correctly returns `-7`.

---

## ⚠️ Common Failure Modes: Day 2

### Failure 1: Forgetting to Compute the First Window

**❌ WRONG — Starts loop at `k` with `windowSum = 0`:**
```csharp
int windowSum = 0;
for (int i = k; i < nums.Length; i++)  // Misses the initial window sum!
{
    windowSum = windowSum - nums[i - k] + nums[i];
}
```

**✅ CORRECT — Initialize `windowSum` over `[0 .. k - 1]` first:**
```csharp
int windowSum = 0;
for (int i = 0; i < k; i++)
    windowSum += nums[i];
int maxSum = windowSum;

for (int i = k; i < nums.Length; i++)
    windowSum = windowSum - nums[i - k] + nums[i];
```

### Failure 2: Off-by-One Window Boundary Removal

**❌ WRONG — Confuses the outgoing index:**
```csharp
// At position i, the new window is [i - k + 1 .. i].
// Subtracting nums[i - k - 1] removes the wrong element!
windowSum = windowSum - nums[i - k - 1] + nums[i];
```

**✅ CORRECT — Use `nums[i - k]`:**
```csharp
// At position i, the previous window was [i - k .. i - 1], so the outgoing element is at i - k.
windowSum = windowSum - nums[i - k] + nums[i];
```

### Failure 3: Breaking the Monotonic Deque Invariant

**❌ WRONG — Appends without popping smaller elements first:**
```csharp
deque.AddLast(i);  // Breaks decreasing order if older elements are smaller than nums[i]!
```

**✅ CORRECT — Pop all smaller values from the back before appending:**
```csharp
while (deque.Count > 0 && nums[deque.Last!.Value] < nums[i])
    deque.RemoveLast();
deque.AddLast(i);
```

---

## 💾 Real Systems: Real-Time Stock Moving Averages

High-frequency market data pipelines ingest billions of price ticks per day. Rather than storing and re-summing the last 100 ticks for every incoming quote, stream processors (such as Apache Flink or Kafka Streams) keep a fixed-size ring buffer of length `K` and a single running sum. Each new tick evicts the oldest value from the ring buffer, updates the sum in `O(1)` time, and emits the updated moving average in sub-microsecond latency.

---

## 🎯 Key Takeaways: Day 2

1. ✅ **Compute the first window `[0..k-1]`** before starting the slide loop at `i = k`.
2. ✅ **Slide in `O(1)`** by subtracting `nums[i - k]` and adding `nums[i]`.
3. ✅ **Use a monotonic deque** when you need the sliding maximum or minimum in `O(N)` total time.
4. ✅ **Guard `k <= 0` and `k > N`** up front so array allocations never fail.

## ✅ Day 2 Quiz

1. For a fixed window of size `k`, when advancing to index `i >= k`, which element leaves the window?
   - A) `nums[i - k]` ✅
   - B) `nums[i - 1]`
   - C) `nums[i - k - 1]`
   - D) `nums[0]`
2. What invariant does the monotonic deque maintain for *Maximum in Sliding Window*?
   - A) Values at stored indices are strictly decreasing from front to back ✅
   - B) Values at stored indices are strictly increasing
   - C) Front is always the smallest value
   - D) Size is always exactly `k`
3. Why does initializing `maxSum = windowSum` (after computing the first window) matter?
   - A) It is required for `all-negative` arrays where `0` would be an invalid maximum ✅
   - B) It saves `O(N)` space
   - C) It avoids sorting
   - D) It is optional

---

# 📏 DAY 3: SLIDING WINDOW VARIABLE SIZE PATTERNS

## 🎓 Context: Finding Constraints in Dynamic Windows

### Engineering Problem: Minimum Window Substring with Character Constraints

Imagine building a search-snippet highlighter for a document engine indexing 1 billion files. When a user searches for a set of required tokens (say, `"A"`, `"B"`, `"C"`), you want to highlight the **shortest** contiguous passage in the document that contains every required character.

Testing every possible start and end index takes `O(N^2)` time, which grinds to a halt on large documents. Instead, you can expand a dynamic window to the right until all required characters are inside, then shrink it from the left as far as possible while still keeping the window valid.

### Clarifying Questions & Bounds (Interview Checklist)

- **Character Set:** Are characters limited to lowercase English letters (`a-z`), ASCII, or full Unicode? (Determines array vs. dictionary sizing.)
- **Case Sensitivity & Duplicates:** Is `'A'` distinct from `'a'`? If `t = "AA"`, must the window contain two `'A'`s?
- **Empty or Impossible Inputs:** What should we return if `s` is shorter than `t`, or if no valid window exists?

> 🗣️ **What to Say Out Loud:** *"Checking all substrings takes `O(N^2)` time. Because adding characters to a window never makes a missing-character constraint harder to satisfy, we can expand `right` until the window is valid, then shrink `left` to minimize its length—visiting each character at most twice in `O(N)` time."*

### Variable-Size Window State Machine

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    Expand["📈 Expand right++<br/>Add s["right"] to frequency map"] --> Check{"Window satisfies<br/>constraint?"}
    Check -->|"No (need more)"| Expand
    Check -->|"Yes (valid)"| Record["📝 Update best length"]
    Record --> Shrink["📉 Shrink left++<br/>Remove s["left"] from map"]
    Shrink --> Check

    style Expand fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Record fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Shrink fill:#fff3e0,stroke:#ef6c00,color:#e65100
```

---

## 💡 Mental Model: An Elastic Band Around Valid Data

Picture a rubber band stretched between `left` and `right`. You pull the right end forward (`right++`) to scoop up characters until your constraint is met (for example, all target characters are covered). Once the band holds everything you need, you pull the left end forward (`left++`) to squeeze out any slack until the constraint breaks—recording the tightest valid span along the way.

---

## 🔧 Mechanics: Complete Variable Window Implementations

### Pattern 1: Minimum Window Substring

- **Naive Baseline:** Generate all `O(N^2)` substrings of `s` and check each against `t`'s character counts in `O(N^3)` or `O(N^2 * M)` time.
- **Computational Bottleneck:** Re-counting characters from scratch for every `(left, right)` pair.
- **Pattern Pivot:** Track `targetFreq` for `t` and `windowFreq` for the current window. Maintain a `formed` counter that increments only when a character's count in `windowFreq` reaches its exact count in `targetFreq`. When `formed == required`, shrink `left` while updating the minimum length.
- **Complexity:** **Time** `O(N + M)` | **Auxiliary Space** `O(M + U)` where `U` is unique characters in `s` | **Output Space** `O(N)` for the returned substring.

```csharp
public string MinimumWindowSubstring(string s, string t)
{
    // Guard: empty inputs or t longer than s cannot produce a valid window
    if (string.IsNullOrEmpty(t) || string.IsNullOrEmpty(s) || s.Length < t.Length)
        return "";

    Dictionary<char, int> targetFreq = new();
    foreach (char c in t)
        targetFreq[c] = targetFreq.GetValueOrDefault(c, 0) + 1;

    Dictionary<char, int> windowFreq = new();
    int left = 0;
    int minLength = int.MaxValue;
    int minStart = 0;
    int required = targetFreq.Count;
    int formed = 0;

    for (int right = 0; right < s.Length; right++)
    {
        char rightChar = s[right];
        windowFreq[rightChar] = windowFreq.GetValueOrDefault(rightChar, 0) + 1;

        if (targetFreq.ContainsKey(rightChar) && windowFreq[rightChar] == targetFreq[rightChar])
            formed++;

        // Shrink from the left while the window still covers all characters of t
        while (left <= right && formed == required)
        {
            if (right - left + 1 < minLength)
            {
                minLength = right - left + 1;
                minStart = left;
            }

            char leftChar = s[left];
            windowFreq[leftChar]--;
            if (targetFreq.ContainsKey(leftChar) && windowFreq[leftChar] < targetFreq[leftChar])
                formed--;

            left++;
        }
    }

    return minLength == int.MaxValue ? "" : s.Substring(minStart, minLength);
}
```

```python
from collections import Counter


def minimum_window_substring(s: str, t: str) -> str:
    """Find the shortest substring of s containing all characters of t in O(N + M) time."""
    if not s or not t or len(s) < len(t):
        return ""

    target_freq = Counter(t)
    window_freq: dict[str, int] = {}
    required = len(target_freq)
    formed = 0

    left = 0
    min_len = float("inf")
    min_start = 0

    for right, ch in enumerate(s):
        window_freq[ch] = window_freq.get(ch, 0) + 1

        if ch in target_freq and window_freq[ch] == target_freq[ch]:
            formed += 1

        # Shrink from the left while all required character counts are satisfied
        while left <= right and formed == required:
            if right - left + 1 < min_len:
                min_len = right - left + 1
                min_start = left

            left_ch = s[left]
            window_freq[left_ch] -= 1
            if left_ch in target_freq and window_freq[left_ch] < target_freq[left_ch]:
                formed -= 1
            left += 1

    return "" if min_len == float("inf") else s[min_start : min_start + int(min_len)]
```

**Trace Table:** `s = "ADOBECODEBANC"`, `t = "ABC"`

| `right` | Window `[left..right]` | `formed / required` | Shrink Action & Best Window |
| :--- | :--- | :--- | :--- |
| `0..4` | `"ADOBE"` | `2 / 3` | Still missing `'C'`, keep expanding |
| `5` | `"ADOBEC"` | `3 / 3` | Valid! Best = `"ADOBEC"` (len 6). Shrink `left` -> `"DOBEC"` (`formed=2`) |
| `6..9` | `"DOBECODEBA"` | `2 / 3` -> `3 / 3` | Valid at `9` (`'A'`). Shrink `left` -> `"CODEBA"` (len 6) -> `"ODEBA"` (`formed=2`) |
| `10..12` | `"ODEBANC"` | `3 / 3` | Valid at `12` (`'C'`). Shrink `left` past `"BANC"` (len 4) -> `"ANC"` (`formed=2`) |
| End | — | — | Return `"BANC"` |

---

### Pattern 2: Longest Substring with At Most K Distinct Characters

- **Naive Baseline:** Check all `O(N^2)` substrings and count distinct characters in each.
- **Computational Bottleneck:** Re-scanning the substring to count unique characters.
- **Pattern Pivot:** Expand `right` and increment `charFreq[s[right]]`. Whenever `charFreq.Count > k`, shrink `left` and **delete** keys whose count drops to `0` until `charFreq.Count <= k` again.
- **Complexity:** **Time** `O(N)` | **Auxiliary Space** `O(K)` | **Output Space** `O(1)`.

```csharp
public int MaxLengthWithKDistinct(string s, int k)
{
    // Guard: empty string or k <= 0 cannot form a non-empty valid substring
    if (string.IsNullOrEmpty(s) || k <= 0)
        return 0;

    Dictionary<char, int> charFreq = new();
    int left = 0;
    int maxLength = 0;

    for (int right = 0; right < s.Length; right++)
    {
        char rightChar = s[right];
        charFreq[rightChar] = charFreq.GetValueOrDefault(rightChar, 0) + 1;

        // Shrink from the left until at most k distinct characters remain
        while (charFreq.Count > k)
        {
            char leftChar = s[left];
            charFreq[leftChar]--;
            if (charFreq[leftChar] == 0)
                charFreq.Remove(leftChar);  // Must remove so charFreq.Count stays accurate
            left++;
        }

        maxLength = Math.Max(maxLength, right - left + 1);
    }

    return maxLength;
}
```

```python
def max_length_with_k_distinct(s: str, k: int) -> int:
    """Find the longest substring with at most k distinct characters in O(N) time."""
    if not s or k <= 0:
        return 0

    char_freq: dict[str, int] = {}
    left = 0
    max_len = 0

    for right, ch in enumerate(s):
        char_freq[ch] = char_freq.get(ch, 0) + 1

        while len(char_freq) > k:
            left_ch = s[left]
            char_freq[left_ch] -= 1
            if char_freq[left_ch] == 0:
                del char_freq[left_ch]
            left += 1

        max_len = max(max_len, right - left + 1)

    return max_len
```

**Trace Table:** `s = "eceba"`, `k = 2`

| `right` | `s[right]` | `charFreq` | Distinct > `2`? | Window `[left..right]` | `maxLength` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `0` | `'e'` | `{e:1}` | No | `"e"` | `1` |
| `1` | `'c'` | `{e:1, c:1}` | No | `"ec"` | `2` |
| `2` | `'e'` | `{e:2, c:1}` | No | `"ece"` | `3` |
| `3` | `'b'` | `{e:1, b:1}` | Yes (shrunk `'e'`, `'c'`) | `"eb"` | `3` |
| `4` | `'a'` | `{b:1, a:1}` | Yes (shrunk `'e'`) | `"ba"` | `3` |

---

### Pattern 3: Longest Substring with At Least K Repeating Characters

- **Naive Baseline:** Check all `O(N^2)` substrings and verify every character's frequency is `>= k`.
- **Computational Bottleneck & Why Fixing `targetUnique` Restores Monotonicity:** A standard sliding window fails here because we don't know *when* to shrink `left`: if a window has `'a'` (count 2) and `'b'` (count 1) with `k = 3`, expanding `right` might add another `'a'` or `'b'`, and shrinking `left` might drop `'b'` and make the window valid! There is no monotonic rule. **The breakthrough:** there are at most `maxUnique` (up to 26) distinct characters in `s`. If we **fix** `targetUnique = 1, 2, ..., maxUnique` in an outer loop, the shrink rule becomes strictly monotonic: *whenever `charFreq.Count > targetUnique`, shrink `left`!*
- **Complexity:** **Time** `O(maxUnique * N)` which is `O(26 * N) = O(N)` | **Auxiliary Space** `O(26) = O(1)` | **Output Space** `O(1)`.

```csharp
public int LongestSubstringWithKRepeating(string s, int k)
{
    // Guard: empty string or k <= 0 has no valid non-empty substring (if k <= 1, whole string is valid)
    if (string.IsNullOrEmpty(s))
        return 0;
    if (k <= 1)
        return s.Length;

    int maxLength = 0;
    int maxUnique = new HashSet<char>(s).Count;

    // Fix targetUnique (1..maxUnique) so shrinking when unique count exceeds targetUnique is monotonic
    for (int targetUnique = 1; targetUnique <= maxUnique; targetUnique++)
    {
        Dictionary<char, int> charFreq = new();
        int left = 0;
        int atLeastK = 0;

        for (int right = 0; right < s.Length; right++)
        {
            char rightChar = s[right];
            charFreq[rightChar] = charFreq.GetValueOrDefault(rightChar, 0) + 1;
            if (charFreq[rightChar] == k)
                atLeastK++;

            // Shrink when unique character count exceeds targetUnique
            while (charFreq.Count > targetUnique)
            {
                char leftChar = s[left];
                if (charFreq[leftChar] == k)
                    atLeastK--;
                charFreq[leftChar]--;
                if (charFreq[leftChar] == 0)
                    charFreq.Remove(leftChar);
                left++;
            }

            if (charFreq.Count == targetUnique && atLeastK == targetUnique)
                maxLength = Math.Max(maxLength, right - left + 1);
        }
    }

    return maxLength;
}
```

```python
def longest_substring_with_k_repeating(s: str, k: int) -> int:
    """Find longest substring where every character appears at least k times in O(26 * N) time."""
    if not s:
        return 0
    if k <= 1:
        return len(s)

    max_len = 0
    max_unique = len(set(s))

    for target_unique in range(1, max_unique + 1):
        char_freq: dict[str, int] = {}
        left = 0
        at_least_k = 0

        for right, ch in enumerate(s):
            char_freq[ch] = char_freq.get(ch, 0) + 1
            if char_freq[ch] == k:
                at_least_k += 1

            while len(char_freq) > target_unique:
                left_ch = s[left]
                if char_freq[left_ch] == k:
                    at_least_k -= 1
                char_freq[left_ch] -= 1
                if char_freq[left_ch] == 0:
                    del char_freq[left_ch]
                left += 1

            if len(char_freq) == target_unique and at_least_k == target_unique:
                max_len = max(max_len, right - left + 1)

    return max_len
```

**Trace Table:** `s = "aaabb"`, `k = 3`

| `targetUnique` | Window Evaluated | `charFreq` | `atLeastK` | Valid? | `maxLength` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `1` | `"aaa"` (`[0..2]`) | `{a:3}` | `1` | Yes (`1 == 1`) | `3` |
| `1` | `"b"` (`[3..3]`, shrunk `'a'`s) | `{b:1}` | `0` | No | `3` |
| `2` | `"aaabb"` (`[0..4]`) | `{a:3, b:2}` | `1` | No (`1 != 2`) | `3` |

### Edge-Case Dry Run (Day 3)
- **No valid window:** `MinimumWindowSubstring("abc", "z")` never reaches `formed == required`, so `minLength` remains `int.MaxValue` and it returns `""`.
- **`k <= 0` in `MaxLengthWithKDistinct`:** Returns `0` immediately via the guard clause.

---

## ⚠️ Common Failure Modes: Day 3

### Failure 1: Leaving Zero-Count Keys in the Dictionary

**❌ WRONG — `charFreq.Count` stays inflated after decrementing:**
```csharp
charFreq[s[left]]--;
// If charFreq[s[left]] == 0, charFreq.Count still counts that character!
```

**✅ CORRECT — Remove the key when its count hits `0`:**
```csharp
charFreq[s[left]]--;
if (charFreq[s[left]] == 0)
    charFreq.Remove(s[left]);
```

### Failure 2: Recording the Answer Inside the Wrong Loop

For **minimum** window problems, you record the answer **inside** the `while (valid)` shrink loop because you want the tightest valid window. For **maximum** window problems ("at most K distinct"), you record the answer **after** the `while (invalid)` shrink loop once the window is guaranteed valid again.

### Failure 3: Incrementing `formed` on Every Duplicate Occurrence

In `MinimumWindowSubstring`, `formed` tracks how many *unique* target characters have met their required count. Increment `formed` only when `windowFreq[c] == targetFreq[c]`, not `>=`, so extra copies of `'A'` do not falsely satisfy `'B'`.

---

## 💾 Real Systems: Full-Text Search Snippet Highlighting

Search engines like Elasticsearch scan candidate documents to generate compact preview snippets containing all query terms. Using a token-level variable sliding window, the highlighter expands the right boundary until every query token is present, then shrinks the left boundary to find the shortest matching passage in `O(N)` time per document.

---

## 🎯 Key Takeaways: Day 3

1. ✅ **Minimum-window problems** expand until valid, then record inside the shrink loop.
2. ✅ **Maximum-window problems** expand, shrink while invalid, then record outside the shrink loop.
3. ✅ **Delete zero-count keys** from frequency maps so `.Count` / `len()` stays accurate.
4. ✅ **Fix `targetUnique`** when a constraint lacks natural monotonicity.

## ✅ Day 3 Quiz

1. In *Minimum Window Substring*, when do we update `minLength`?
   - A) Before checking `formed == required`
   - B) Inside the `while (formed == required)` shrink loop ✅
   - C) Only at the end of the string
   - D) Never
2. When a character's frequency in `charFreq` drops to `0`, what must you do?
   - A) Leave it at `0`
   - B) Remove the key from the dictionary ✅
   - C) Reset `right`
   - D) Decrement `k`
3. Why does *Longest Substring with K Repeating Characters* loop over `targetUnique` from `1` to `maxUnique`?
   - A) To sort the string
   - B) To restore a monotonic shrink condition (`charFreq.Count > targetUnique`) ✅
   - C) To use `O(N^2)` space
   - D) To avoid using a dictionary

---

# ✂️ DAY 4: DIVIDE & CONQUER PATTERN

## 🎓 Context: Solving via Recursive Decomposition

### Engineering Problem: Counting Inversions in Stock Prices

Imagine you are building a market-volatility analyzer processing 1 million daily stock prices. One classic way to measure how "disordered" a price series is compared to a steady uptrend is to count **inversions**—pairs of days `(i, j)` where `i < j` (earlier day) yet `price[i] > price[j]` (higher earlier price).

Checking every pair `(i, j)` takes `O(N^2)` time, which means ~500 billion comparisons for 1 million days. Using Divide & Conquer (piggybacking on Merge Sort), you can split the array in half, count inversions inside each half, and count cross-half inversions during the merge step in `O(N log N)` total time.

### Clarifying Questions & Bounds (Interview Checklist)

- **Integer Overflow:** For `N = 10^5`, the maximum number of inversions is `N * (N - 1) / 2 ≈ 5 * 10^9`, which overflows a 32-bit `int`. Always return `long` in C#.
- **Mutation Allowed?** Can we sort the input array in-place while counting inversions, or should we clone it first?
- **Empty or Single-Element Input:** What should happen for `null`, `[]`, or `[x]`?

> 🗣️ **What to Say Out Loud:** *"Checking all pairs takes `O(N^2)` time. If we split the array in half recursively, any inversion is either wholly inside the left half, wholly inside the right half, or spans across both. During the sorted merge step, whenever `right[j] < left[i]`, it forms an inversion with `left[i]` and every element after it in `left`—giving us `O(N log N)` time."*

### Understanding the Recurrence & Master Theorem Intuitively

When you split a problem of size `N` into `a` subproblems of size `N / b`, and spend `f(N)` work combining them, the recurrence is `T(N) = a * T(N / b) + f(N)`.

Think of the recursion as a tree of depth `log_b(N)`:
1. **Top-heavy (`f(N)` dominates):** If the combine work at the root is much larger than the sum of all leaves (for example, `f(N) = O(N^2)` while `a = 2, b = 2`), total work is just `O(f(N))`.
2. **Balanced (`f(N)` equals leaf work):** In Merge Sort (`a = 2, b = 2, f(N) = O(N)`), every level of the tree does `O(N)` total merge work across all subproblems. With `log_2(N)` levels, total work is `O(N log N)`.
3. **Bottom-heavy (leaves dominate):** If the number of leaves `N^(log_b a)` grows faster than `f(N)`, the leaves dominate and total work is `O(N^(log_b a))`.

---

## 💡 Mental Model: Divide & Conquer as a Pyramid

Picture a pyramid built from the bottom up. You start at the peak with one giant unsorted array, slice it down into halves until every piece is a single element (trivially sorted), and then merge neighboring pairs upward—each level doing clean, linear work until the full solution snaps together at the top.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Root["📦 [1, 5, 2, 4, 3, 8, 7, 6]"] --> L1["✂️ Left: [1, 5, 2, 4]"]
    Root --> R1["✂️ Right: [3, 8, 7, 6]"]
    L1 --> L2["[1, 5]"]
    L1 --> L3["[2, 4]"]
    R1 --> R2["[3, 8]"]
    R1 --> R3["[7, 6]"]
    L2 --> M1["✅ Combine -&gt; [1, 2, 4, 5]"]
    L3 --> M1
    R2 --> M2["✅ Combine -&gt; [3, 6, 7, 8]"]
    R3 --> M2

    style Root fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style M1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style M2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

---

## 🔧 Mechanics: Complete Divide & Conquer Implementations

### Pattern 1: Merge Sort

- **Naive Baseline:** Insertion Sort or Selection Sort in `O(N^2)` time.
- **Computational Bottleneck:** Shifting or scanning `O(N)` elements for each of `N` insertions.
- **Pattern Pivot:** Recursively split the array at `mid`, sort both halves, and merge them in `O(N)` time per level.
- **Complexity:** **Time** `O(N log N)` | **Auxiliary Space** `O(N)` (temporary merge buffer + `O(log N)` call stack) | **Output Space** `O(1)` in-place (C#) / `O(N)` new list (Python).

```csharp
public void MergeSort(int[] arr, int left, int right)
{
    // Guard: null array or single/empty range is already sorted
    if (arr == null || arr.Length <= 1 || left >= right)
        return;

    int mid = left + (right - left) / 2;

    // Divide: sort left and right halves
    MergeSort(arr, left, mid);
    MergeSort(arr, mid + 1, right);

    // Combine: merge the two sorted halves
    Merge(arr, left, mid, right);
}

private void Merge(int[] arr, int left, int mid, int right)
{
    int[] temp = new int[right - left + 1];
    int i = left, j = mid + 1, k = 0;

    while (i <= mid && j <= right)
    {
        if (arr[i] <= arr[j])
            temp[k++] = arr[i++];
        else
            temp[k++] = arr[j++];
    }

    while (i <= mid)
        temp[k++] = arr[i++];
    while (j <= right)
        temp[k++] = arr[j++];

    Array.Copy(temp, 0, arr, left, temp.Length);
}
```

```python
def merge_sort(arr: list[int]) -> list[int]:
    """Sort a list using Divide & Conquer Merge Sort in O(N log N) time, O(N) space."""
    if not arr or len(arr) <= 1:
        return arr

    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])

    return _merge(left, right)


def _merge(left: list[int], right: list[int]) -> list[int]:
    merged: list[int] = []
    i = j = 0

    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged
```

---

### Pattern 2: Counting Inversions

- **Naive Baseline:** Nested loops checking `arr[i] > arr[j]` for all `i < j` in `O(N^2)` time.
- **Computational Bottleneck:** Comparing every pair individually instead of batch-counting against a sorted subarray.
- **Pattern Pivot:** During the merge of two sorted halves, if `arr[j] < arr[i]`, then `arr[j]` is also smaller than `arr[i+1 .. mid]` because the left half is sorted. That single comparison lets us add `(mid - i + 1)` inversions at once.
- **Complexity:** **Time** `O(N log N)` | **Auxiliary Space** `O(N)` | **Output Space** `O(1)`.

```csharp
public long CountInversions(int[] arr)
{
    // Guard: fewer than 2 elements cannot form any inversion pair
    if (arr == null || arr.Length < 2)
        return 0;

    return MergeSortCount(arr, 0, arr.Length - 1);
}

private long MergeSortCount(int[] arr, int left, int right)
{
    if (left >= right)
        return 0;

    int mid = left + (right - left) / 2;
    long invCount = 0;

    invCount += MergeSortCount(arr, left, mid);
    invCount += MergeSortCount(arr, mid + 1, right);
    invCount += MergeCount(arr, left, mid, right);

    return invCount;
}

private long MergeCount(int[] arr, int left, int mid, int right)
{
    long invCount = 0;
    int i = left, j = mid + 1, k = 0;
    int[] temp = new int[right - left + 1];

    while (i <= mid && j <= right)
    {
        if (arr[i] <= arr[j])
        {
            temp[k++] = arr[i++];
        }
        else
        {
            // arr[j] < arr[i], and because left[i..mid] is sorted, arr[j] is smaller than all of them
            invCount += (mid - i + 1);
            temp[k++] = arr[j++];
        }
    }

    while (i <= mid)
        temp[k++] = arr[i++];
    while (j <= right)
        temp[k++] = arr[j++];

    Array.Copy(temp, 0, arr, left, temp.Length);
    return invCount;
}
```

```python
def count_inversions(arr: list[int]) -> int:
    """Count total inversions (i < j and arr[i] > arr[j]) in O(N log N) time."""
    if not arr or len(arr) < 2:
        return 0

    _, inversions = _merge_sort_count(arr)
    return inversions


def _merge_sort_count(arr: list[int]) -> tuple[list[int], int]:
    if len(arr) <= 1:
        return arr, 0

    mid = len(arr) // 2
    left, left_inv = _merge_sort_count(arr[:mid])
    right, right_inv = _merge_sort_count(arr[mid:])

    merged: list[int] = []
    split_inv = 0
    i = j = 0

    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            merged.append(left[i])
            i += 1
        else:
            # right[j] is smaller than left[i] and all remaining elements in left
            split_inv += len(left) - i
            merged.append(right[j])
            j += 1

    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged, left_inv + right_inv + split_inv
```

**Trace Table:** `arr = [2, 4, 1, 3, 5]`

| Step | Subproblem / Merge | Comparisons & Inversion Count | Running Total |
| :--- | :--- | :--- | :--- |
| 1 | Left `[2, 4, 1]` splits into `[2, 4]` and `[1]` | `1 < 2` -> `mid - i + 1 = 2` (`(2,1)` and `(4,1)`) | `2` |
| 2 | Right `[3, 5]` | `3 <= 5` -> `0` inversions | `2` |
| 3 | Merge `[1, 2, 4]` and `[3, 5]` | `1 <= 3` (0), `2 <= 3` (0), `3 < 4` -> `1` (`(4,3)`) | `3` |

---

### Pattern 3: Maximum Subarray (Divide & Conquer)

- **Naive Baseline:** Check all `O(N^2)` subarrays.
- **Pattern Pivot:** The maximum subarray either lies wholly in the left half, wholly in the right half, or **crosses** the midpoint `mid`. To find the crossing maximum in `O(N)`, scan outward from `mid` to `left` and from `mid + 1` to `right` and add the two best suffixes/prefixes. (Note: Kadane's algorithm solves this in `O(N)`, while this demonstrates the cross-boundary combine step.)
- **Complexity:** **Time** `O(N log N)` | **Auxiliary Space** `O(log N)` (recursion stack) | **Output Space** `O(1)`.

```csharp
public int MaxSubArrayDC(int[] nums)
{
    // Guard: empty or null array has no subarray
    if (nums == null || nums.Length == 0)
        return 0;

    return MaxSubArrayHelper(nums, 0, nums.Length - 1);
}

private int MaxSubArrayHelper(int[] nums, int left, int right)
{
    if (left == right)
        return nums[left];  // Base case: single element

    int mid = left + (right - left) / 2;

    int leftMax = MaxSubArrayHelper(nums, left, mid);
    int rightMax = MaxSubArrayHelper(nums, mid + 1, right);
    int crossingMax = MaxCrossingSum(nums, left, mid, right);

    return Math.Max(Math.Max(leftMax, rightMax), crossingMax);
}

private int MaxCrossingSum(int[] nums, int left, int mid, int right)
{
    int leftSum = int.MinValue;
    int sum = 0;
    for (int i = mid; i >= left; i--)
    {
        sum += nums[i];
        leftSum = Math.Max(leftSum, sum);
    }

    int rightSum = int.MinValue;
    sum = 0;
    for (int i = mid + 1; i <= right; i++)
    {
        sum += nums[i];
        rightSum = Math.Max(rightSum, sum);
    }

    return leftSum + rightSum;
}
```

```python
def max_sub_array_dc(nums: list[int]) -> int:
    """Find maximum subarray sum using Divide & Conquer in O(N log N) time."""
    if not nums:
        return 0

    def helper(left: int, right: int) -> int:
        if left == right:
            return nums[left]

        mid = (left + right) // 2
        left_best = helper(left, mid)
        right_best = helper(mid + 1, right)
        cross_best = _max_crossing_sum(nums, left, mid, right)
        return max(left_best, right_best, cross_best)

    return helper(0, len(nums) - 1)


def _max_crossing_sum(nums: list[int], left: int, mid: int, right: int) -> int:
    left_sum = float("-inf")
    running = 0
    for i in range(mid, left - 1, -1):
        running += nums[i]
        left_sum = max(left_sum, running)

    right_sum = float("-inf")
    running = 0
    for i in range(mid + 1, right + 1):
        running += nums[i]
        right_sum = max(right_sum, running)

    return int(left_sum + right_sum)
```

### Edge-Case Dry Run (Day 4)
- **Already sorted array (`[1, 2, 3, 4]`):** `CountInversions` never hits the `else` branch in `MergeCount`, returning `0`.
- **All negative numbers (`[-5, -2, -8]`):** `MaxSubArrayDC` initializes `leftSum` and `rightSum` to `int.MinValue` (not `0`), so it returns `-2` rather than `0`.

---

## ⚠️ Common Failure Modes: Day 4

### Failure 1: Missing or Wrong Base Case

**❌ WRONG — Infinite recursion:**
```csharp
private int Helper(int[] arr, int left, int right) {
    int mid = left + (right - left) / 2;  // No base case when left >= right!
    return Helper(arr, left, mid);
}
```

**✅ CORRECT — Stop when `left >= right`:**
```csharp
if (left >= right)
    return arr[left];
```

### Failure 2: Forgetting the Cross-Boundary Combine Step

**❌ WRONG — Only takes `max(leftMax, rightMax)`:**
```csharp
return Math.Max(leftMax, rightMax);  // Misses subarrays that span across mid!
```

**✅ CORRECT — Include `crossingMax`:**
```csharp
return Math.Max(Math.Max(leftMax, rightMax), crossingMax);
```

### Failure 3: 32-Bit Integer Overflow in Inversion Counts

**❌ WRONG — Returns `int`:**
```csharp
public int CountInversions(int[] arr) // Overflows when N = 10^5 (max ~5 * 10^9)
```

**✅ CORRECT — Return `long`:**
```csharp
public long CountInversions(int[] arr)
```

---

## 💾 Real Systems: Quantitative Volatility & External Sorting

In quantitative finance, rank-correlation metrics like Kendall's Tau measure how closely two asset rankings agree by counting inversions in `O(N log N)` time. Similarly, distributed data warehouses (like Spark and BigQuery) sort multi-terabyte tables by splitting partitions across worker nodes, sorting each chunk in memory, and running a multi-way merge—the exact Divide & Conquer pattern scaled across a cluster.

---

## 🎯 Key Takeaways: Day 4

1. ✅ **Follow the 3-step template:** Divide -> Solve subproblems -> Combine (including cross-boundary work).
2. ✅ **Always write the base case first** (`left >= right`) to guarantee termination.
3. ✅ **Use `long` for pair counts** like inversions on large arrays.
4. ✅ **Analyze recurrences** by asking: how many levels, and how much work per level?

## ✅ Day 4 Quiz

1. Merge Sort's recurrence `T(N) = 2 * T(N / 2) + O(N)` evaluates to:
   - A) `O(N)`
   - B) `O(N log N)` ✅
   - C) `O(N^2)`
   - D) `O(N!)`
2. Every Divide & Conquer function must include:
   - A) A base case (`left >= right`) ✅
   - B) Three recursive calls
   - C) A hash table
   - D) Sorting
3. Combining *Maximum Subarray* across halves requires:
   - A) Only `leftMax` and `rightMax`
   - B) `leftMax`, `rightMax`, AND `crossingMax` ✅
   - C) The average of both halves
   - D) Kadane's array

---

# 🧭 DAY 5: BINARY SEARCH AS A PATTERN

## 🎓 Context: Beyond Traditional Binary Search

### Engineering Problem: Job Scheduling with Capacity Constraints

Imagine you run a cloud job scheduler with `numMachines` identical workers. You have a queue of contiguous jobs with known CPU costs, and you want to find the **minimum** per-machine capacity so all jobs finish without exceeding `numMachines` machines.

Testing every possible capacity from `max(jobs)` up to `sum(jobs)` one by one takes `O(N * sum(jobs))` time. Instead, notice a crucial property: if capacity `C` works, then every capacity `C + 1, C + 2, ...` also works. That monotonic `False -> False -> True -> True` boundary means we can **binary search the answer space** in `O(N log(sum(jobs)))` time!

### Clarifying Questions & Bounds (Interview Checklist)

- **Monotonicity:** If answer `X` is feasible, are all answers `> X` (for minimization) or `< X` (for maximization) also feasible?
- **Exact Bounds:** What is the tightest valid `[left, right]` range? (For scheduling/shipping, `left = max(items)` and `right = sum(items)`; starting at `0` wastes iterations or breaks feasibility.)
- **Contiguous vs. Arbitrary Partitioning:** Must jobs/packages be assigned in their given order, or can we reorder them? (Our greedy linear scan assumes contiguous order.)
- **Invalid Inputs:** What if `numMachines <= 0`, `numCows < 2`, or the array is empty?

> 🗣️ **What to Say Out Loud:** *"Instead of searching an array, we can binary search the range of possible capacities `[max(jobs), sum(jobs)]`. Because feasibility is monotonic—if capacity `C` works, any larger capacity also works—we can test `mid` with a linear greedy check and cut the search space in half each step."*

### Traditional vs. Answer-Space Binary Search

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start["🧭 Binary Search Pattern"] --> Type{"Searching an array<br/>or an answer range?"}
    Type -->|"Sorted Array / Matrix"| Trad["🔍 Index Search<br/>Compare nums["mid"] vs target"]
    Type -->|"Min/Max Optimal Value"| Ans["🎯 Answer-Space Search<br/>Test IsFeasible(mid)"]
    Ans --> Min["Minimize Answer:<br/>If feasible -&gt; record & right = mid - 1"]
    Ans --> Max["Maximize Answer:<br/>If feasible -&gt; record & left = mid + 1"]

    style Start fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Trad fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Ans fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Min fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style Max fill:#fce4ec,stroke:#c2185b,color:#880e4f
```

---

## 💡 Mental Model: Guessing a Number with a Yes/No Oracle

Picture playing "guess the threshold" with an oracle that only answers **Yes** or **No** to *"Can we pull this off with budget `X`?"* If the oracle says **Yes**, you know `X` works, so you save it and test a smaller budget (`right = mid - 1`). If it says **No**, you must raise your budget (`left = mid + 1`). Each question slices the remaining budget range in half.

---

## 🔧 Mechanics: Complete Binary Search Pattern Implementations

### Pattern 1: Minimizing Maximum Machine Load

- **Naive Baseline:** Try every capacity from `max(jobs)` to `sum(jobs)` linearly in `O(N * sum(jobs))` time.
- **Pattern Pivot:** Binary search `capacity` in `[max(jobs), sum(jobs)]` and greedily pack contiguous jobs into `numMachines` machines.
- **Complexity:** **Time** `O(N log(sum(jobs) - max(jobs)))` | **Auxiliary Space** `O(1)` | **Output Space** `O(1)`.

```csharp
public int MinCapacityToSchedule(int[] jobs, int numMachines = 3)
{
    // Guard: empty jobs need 0 capacity; non-positive machine count cannot schedule anything
    if (jobs == null || jobs.Length == 0 || numMachines <= 0)
        return 0;

    int left = jobs.Max();   // Minimum capacity must hold the largest single job
    int right = jobs.Sum();  // Maximum capacity runs all jobs on 1 machine
    int result = right;

    while (left <= right)
    {
        int mid = left + (right - left) / 2;

        if (CanScheduleWithCapacity(jobs, mid, numMachines))
        {
            result = mid;     // Capacity works; try to minimize further
            right = mid - 1;
        }
        else
        {
            left = mid + 1;   // Too small; need more capacity
        }
    }

    return result;
}

private bool CanScheduleWithCapacity(int[] jobs, int capacity, int numMachines)
{
    int machineLoad = 0;
    int machinesNeeded = 1;

    foreach (int job in jobs)
    {
        if (machineLoad + job <= capacity)
        {
            machineLoad += job;
        }
        else
        {
            machinesNeeded++;
            machineLoad = job;

            if (machinesNeeded > numMachines)
                return false;
        }
    }

    return true;
}
```

```python
def min_capacity_to_schedule(jobs: list[int], num_machines: int = 3) -> int:
    """Binary search on answer space to find minimum machine capacity in O(N log sum)."""
    if not jobs or num_machines <= 0:
        return 0

    left, right = max(jobs), sum(jobs)
    result = right

    while left <= right:
        mid = left + (right - left) // 2
        if _can_schedule_with_capacity(jobs, mid, num_machines):
            result = mid
            right = mid - 1  # Try smaller capacity
        else:
            left = mid + 1   # Need larger capacity

    return result


def _can_schedule_with_capacity(jobs: list[int], capacity: int, num_machines: int) -> bool:
    machine_load = 0
    machines_needed = 1

    for job in jobs:
        if machine_load + job <= capacity:
            machine_load += job
        else:
            machines_needed += 1
            machine_load = job
            if machines_needed > num_machines:
                return False

    return True
```

**Trace Table:** `jobs = [10, 20, 30, 40]`, `numMachines = 2` (Search space: `[40, 100]`)

| Step | `left` | `right` | `mid` | `CanSchedule` (`machinesNeeded <= 2`?) | Update |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `40` | `100` | `70` | `[10+20+30=60]`, `[40]` -> `2 <= 2` (Yes) | `result = 70`, `right = 69` |
| 2 | `40` | `69` | `54` | `[10+20=30]`, `[30]`, `[40]` -> `3 > 2` (No) | `left = 55` |
| 3 | `55` | `69` | `62` | `[10+20+30=60]`, `[40]` -> `2 <= 2` (Yes) | `result = 62`, `right = 61` |
| 4 | `55` | `61` | `58` | `3 > 2` (No) -> ... converges to `60` | Returns `60` |

---

### Pattern 2: Aggressive Cows (Maximizing Minimum Distance)

- **Naive Baseline:** Try every distance `d` from `1` up to `(max - min) / (numCows - 1)`.
- **Pattern Pivot:** Sort the stall positions, then binary search the minimum gap `mid`. Greedily place the first cow at `positions[0]` and each next cow at the earliest stall at least `mid` units away. If `mid` works, try a **larger** distance (`left = mid + 1`).
- **Complexity:** **Time** `O(N log N + N log(max_distance))` | **Auxiliary Space** `O(1)` (or `O(N)` if not mutating input) | **Output Space** `O(1)`.

```csharp
public int MaxMinDistanceBetweenCows(int[] positions, int numCows)
{
    // Guard: need at least 2 stalls and 2 cows to define a distance between cows
    if (positions == null || positions.Length < 2 || numCows < 2 || numCows > positions.Length)
        return 0;

    Array.Sort(positions);

    int left = 1;
    int right = (positions[positions.Length - 1] - positions[0]) / (numCows - 1);
    int result = 0;

    while (left <= right)
    {
        int mid = left + (right - left) / 2;

        if (CanPlaceCowsWithDistance(positions, numCows, mid))
        {
            result = mid;    // Distance is feasible; try a larger minimum gap
            left = mid + 1;
        }
        else
        {
            right = mid - 1; // Too far apart; reduce gap
        }
    }

    return result;
}

private bool CanPlaceCowsWithDistance(int[] positions, int numCows, int distance)
{
    int cowsPlaced = 1;
    int lastPosition = positions[0];

    for (int i = 1; i < positions.Length; i++)
    {
        if (positions[i] - lastPosition >= distance)
        {
            cowsPlaced++;
            lastPosition = positions[i];

            if (cowsPlaced == numCows)
                return true;
        }
    }

    return false;
}
```

```python
def max_min_distance_between_cows(positions: list[int], num_cows: int) -> int:
    """Maximize the minimum distance between placed cows via binary search on distance."""
    if not positions or len(positions) < 2 or num_cows < 2 or num_cows > len(positions):
        return 0

    positions = sorted(positions)
    left = 1
    right = (positions[-1] - positions[0]) // (num_cows - 1)
    result = 0

    while left <= right:
        mid = left + (right - left) // 2
        if _can_place_cows(positions, num_cows, mid):
            result = mid
            left = mid + 1   # Try a larger minimum distance
        else:
            right = mid - 1  # Too far apart; reduce distance

    return result


def _can_place_cows(positions: list[int], num_cows: int, distance: int) -> bool:
    cows_placed = 1
    last_pos = positions[0]

    for pos in positions[1:]:
        if pos - last_pos >= distance:
            cows_placed += 1
            last_pos = pos
            if cows_placed == num_cows:
                return True

    return False
```

---

### Pattern 3: Capacity to Ship Packages Within D Days

- **Naive Baseline:** Linearly test every ship capacity from `max(packages)` to `sum(packages)`.
- **Pattern Pivot:** Binary search `capacity` in `[max(packages), sum(packages)]`. Greedily load packages in order until adding the next package exceeds `capacity`, then start a new day.
- **Complexity:** **Time** `O(N log(sum(packages)))` | **Auxiliary Space** `O(1)` | **Output Space** `O(1)`.

```csharp
public int MinShippingDays(int[] packages, int maxDays)
{
    // Guard: empty packages or non-positive day budget cannot form a valid schedule
    if (packages == null || packages.Length == 0 || maxDays <= 0)
        return 0;

    int left = packages.Max();   // Must fit the heaviest single package
    int right = packages.Sum();  // Ships everything in 1 day
    int result = right;

    while (left <= right)
    {
        int mid = left + (right - left) / 2;

        if (CanShipInDays(packages, mid, maxDays))
        {
            result = mid;     // Feasible; try smaller capacity
            right = mid - 1;
        }
        else
        {
            left = mid + 1;   // Needs larger capacity
        }
    }

    return result;
}

private bool CanShipInDays(int[] packages, int capacity, int maxDays)
{
    int daysUsed = 1;
    int currentLoad = 0;

    foreach (int package in packages)
    {
        if (currentLoad + package <= capacity)
        {
            currentLoad += package;
        }
        else
        {
            daysUsed++;
            currentLoad = package;

            if (daysUsed > maxDays)
                return false;
        }
    }

    return true;
}
```

```python
def min_shipping_capacity(packages: list[int], max_days: int) -> int:
    """Find minimum ship capacity to deliver all packages within max_days."""
    if not packages or max_days <= 0:
        return 0

    left, right = max(packages), sum(packages)
    result = right

    while left <= right:
        mid = left + (right - left) // 2
        if _can_ship_in_days(packages, mid, max_days):
            result = mid
            right = mid - 1
        else:
            left = mid + 1

    return result


def _can_ship_in_days(packages: list[int], capacity: int, max_days: int) -> bool:
    days_used = 1
    current_load = 0

    for pkg in packages:
        if current_load + pkg <= capacity:
            current_load += pkg
        else:
            days_used += 1
            current_load = pkg
            if days_used > max_days:
                return False

    return True
```

---

### Pattern 4: Binary Search in a Sorted 2D Matrix

- **Naive Baseline:** Scan every row and column in `O(R * C)` time.
- **Pattern Pivot:** Because each row is sorted and the first element of row `r + 1` is greater than the last element of row `r`, the matrix is logically a single sorted 1D array of length `R * C`. Map 1D index `mid` back to `(mid / cols, mid % cols)`.
- **Complexity:** **Time** `O(log(R * C))` | **Auxiliary Space** `O(1)` | **Output Space** `O(1)`.

```csharp
public bool SearchInSortedMatrix(int[,] matrix, int target)
{
    if (matrix == null || matrix.Length == 0)
        return false;

    int rows = matrix.GetLength(0);
    int cols = matrix.GetLength(1);
    int left = 0;
    int right = rows * cols - 1;

    while (left <= right)
    {
        int mid = left + (right - left) / 2;
        int val = matrix[mid / cols, mid % cols];

        if (val == target)
            return true;
        else if (val < target)
            left = mid + 1;
        else
            right = mid - 1;
    }

    return false;
}
```

```python
def search_in_sorted_matrix(matrix: list[list[int]], target: int) -> bool:
    """Binary search a row-wise and column-wise sorted 2D matrix in O(log(M * N)) time."""
    if not matrix or not matrix[0]:
        return False

    rows, cols = len(matrix), len(matrix[0])
    left, right = 0, rows * cols - 1

    while left <= right:
        mid = left + (right - left) // 2
        val = matrix[mid // cols][mid % cols]

        if val == target:
            return True
        elif val < target:
            left = mid + 1
        else:
            right = mid - 1

    return False
```

### Edge-Case Dry Run (Day 5)
- **Single-element array:** `MinCapacityToSchedule(new int[] { 42 }, 3)` sets `left = 42`, `right = 42`, checks `mid = 42` (returns `true`), and exits with `42`.
- **Invalid cow count:** `MaxMinDistanceBetweenCows(new int[] { 1, 5, 10 }, 1)` returns `0` immediately instead of dividing by `(numCows - 1) = 0`.

---

## ⚠️ Common Failure Modes: Day 5

### Failure 1: Starting `left` at `0` for Partitioning Problems

**❌ WRONG — `left = 0` allows capacities smaller than the largest job:**
```csharp
int left = 0;  // CanScheduleWithCapacity will fail if capacity < jobs.Max()
```

**✅ CORRECT — Set `left = jobs.Max()`:**
```csharp
int left = jobs.Max();   // Smallest valid capacity must hold the largest single item
int right = jobs.Sum();
```

### Failure 2: Mixing Up Minimization vs. Maximization Search Direction

When **minimizing** (e.g., capacity), a feasible `mid` means "try smaller" (`right = mid - 1`). When **maximizing** (e.g., cow distance), a feasible `mid` means "try larger" (`left = mid + 1`). Reversing this sends the search into the wrong half.

### Failure 3: Integer Overflow in `mid` Calculation

**❌ WRONG — `(left + right) / 2` can overflow `int.MaxValue`:**
```csharp
int mid = (left + right) / 2;
```

**✅ CORRECT — Use `left + (right - left) / 2`:**
```csharp
int mid = left + (right - left) / 2;
```

---

## 💾 Real Systems: Cloud Auto-Scaler Capacity Tuning

Cloud orchestrators (like Kubernetes HPA or batch-job schedulers) often need to pick the smallest VM tier that can drain a queued workload within an SLA deadline. By modeling the problem as binary search on VM capacity paired with a greedy bin-packing feasibility check, the scheduler finds the exact cost-optimal instance size in logarithmic steps.

---

## 🎯 Key Takeaways: Day 5

1. ✅ **Search the answer space** whenever a problem asks for the minimum or maximum value that satisfies a monotonic condition.
2. ✅ **Tighten `[left, right]`** to `[max(item), sum(items)]` for partitioning/shipping problems.
3. ✅ **Match pointer updates to the goal:** `right = mid - 1` when minimizing, `left = mid + 1` when maximizing.
4. ✅ **Guard division by zero** (`numCows < 2`, `numMachines <= 0`).

## ✅ Day 5 Quiz

1. For *Machine Scheduling*, what is the tightest valid search space `[left, right]`?
   - A) `[0, max(jobs)]`
   - B) `[max(jobs), sum(jobs)]` ✅
   - C) `[1, N]`
   - D) `[sum(jobs), 2 * sum(jobs)]`
2. If capacity `X` is feasible for scheduling, what else is guaranteed?
   - A) `X - 1` is also feasible
   - B) `X + 1` is also feasible ✅
   - C) Nothing else is feasible
   - D) Only `2 * X` is feasible
3. What is the role of the feasibility function `CanScheduleWithCapacity`?
   - A) Verify whether a candidate answer `mid` satisfies all constraints in `O(N)` time ✅
   - B) Sort the input array
   - C) Return the optimal answer directly
   - D) Compute `mid`

---

# 🎓 WEEK 04: COMPLETE INTEGRATION & SYNTHESIS

## 📊 Week 4 Complexity Reference Table

| Day | Pattern | Time | Auxiliary Space | Output Space | Real-World Impact |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | Same-direction merge | `O(N + M)` | `O(1)` | `O(1)` (in-place) | Database shard migration |
| **1** | Remove duplicates | `O(N)` | `O(1)` | `O(1)` (in-place) | Data deduplication |
| **1** | Container with most water | `O(N)` | `O(1)` | `O(1)` | Resource span optimization |
| **1** | Two sum (sorted) | `O(N)` | `O(1)` | `O(1)` | Pair matching |
| **1** | Valid palindrome | `O(N)` | `O(1)` | `O(1)` | Input validation |
| **2** | Max K-length sum | `O(N)` | `O(1)` | `O(1)` | Rolling metrics |
| **2** | K-radius averages | `O(N)` | `O(1)` | `O(N)` | Streaming analytics |
| **2** | Max sliding window (deque) | `O(N)` | `O(K)` | `O(N - K + 1)` | Real-time peak queries |
| **2** | First negative in K-window | `O(N)` | `O(K)` | `O(N - K + 1)` | Signal anomaly detection |
| **3** | Min window substring | `O(N + M)` | `O(M + U)` | `O(N)` | Search snippet highlighting |
| **3** | At most K distinct | `O(N)` | `O(K)` | `O(1)` | Log/stream filtering |
| **3** | K repeating characters | `O(26 * N)` | `O(1)` | `O(1)` | Pattern frequency matching |
| **4** | Merge sort | `O(N log N)` | `O(N)` | `O(1)` / `O(N)` | External sorting |
| **4** | Count inversions | `O(N log N)` | `O(N)` | `O(1)` | Market volatility analysis |
| **4** | Max subarray (D&C) | `O(N log N)` | `O(log N)` | `O(1)` | Recursive split-combine |
| **5** | Machine load scheduling | `O(N log sum)` | `O(1)` | `O(1)` | Cloud auto-scaling |
| **5** | Aggressive cows | `O(N log dist)` | `O(1)` | `O(1)` | Facility placement |
| **5** | Shipping capacity | `O(N log sum)` | `O(1)` | `O(1)` | Logistics planning |
| **5** | Sorted 2D matrix search | `O(log(R * C))` | `O(1)` | `O(1)` | Indexed grid lookup |

---

## 🔗 Cross-Week Connections

- **Week 3 -> Week 4:** Sorting and hash maps from Week 3 unlock this week's optimizations. Sorting makes opposite-direction two-pointers and binary search possible, while hash maps power variable-window frequency tracking.
- **Week 4 -> Week 5+:** Next week builds monotonic stacks and partitioning on top of these pointer mechanics. Weeks 6–11 apply sliding windows and binary search inside trees, graphs, and dynamic programming.

---

## 🎯 Pattern Selection Decision Tree

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start["🎯 Identify Problem Shape"] --> Q1{"Sorted array or<br/>pair/in-place?"}
    Q1 -->|"Yes"| TP["⬅️➡️ Two Pointers<br/>Same or Opposite Direction"]
    Q1 -->|"No"| Q2{"Contiguous subarray<br/>or substring?"}
    Q2 -->|"Fixed K"| SWF["🪟 Fixed Sliding Window<br/>Sum or Monotonic Deque"]
    Q2 -->|"Variable Constraint"| SWV["📏 Variable Sliding Window<br/>Expand & Shrink + Freq Map"]
    Q2 -->|"No"| Q3{"Split into halves<br/>and combine?"}
    Q3 -->|"Yes"| DC["✂️ Divide & Conquer<br/>Merge / Inversion Count"]
    Q3 -->|"No"| BS["🧭 Binary Search on Answer<br/>Monotonic Feasibility Check"]

    style Start fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style TP fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style SWF fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style SWV fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style DC fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style BS fill:#fce4ec,stroke:#c2185b,color:#880e4f
```

---

## 🚀 Week 4 Mastery Checklist

Verify you can implement each pattern cleanly from scratch in both C# and Python:

- [ ] Merge two sorted arrays in-place from back to front
- [ ] Remove duplicates from a sorted array in-place
- [ ] Container with most water (and explain why moving the shorter wall is safe)
- [ ] Two sum on a sorted array with overflow protection
- [ ] Valid palindrome with alphanumeric skipping
- [ ] Maximum sum of a K-length subarray
- [ ] K-radius subarray averages
- [ ] Maximum in every sliding window using a monotonic deque
- [ ] First negative integer in every K-length window
- [ ] Minimum window substring
- [ ] Longest substring with at most K distinct characters
- [ ] Longest substring with at least K repeating characters (fixing `targetUnique`)
- [ ] Merge sort and counting inversions
- [ ] Maximum subarray via Divide & Conquer
- [ ] Minimize machine capacity, maximize cow distance, and minimize shipping days via binary search on answer space
- [ ] Search in a sorted 2D matrix

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
