# 07. Binary Search Traversal Mastery Guide

## Summary Table

| Level | Mental Model | Pointer/State | Drill Problems |
|---|---|---|---|
| Level 1: Standard BS | Target exists in a sorted array. Eliminate half based on midpoint. | `left`, `right`, `mid` | [LeetCode 704: Binary Search] (Easy) |
| Level 2: Lower/Upper Bounds | Find the first (lower) or first element greater (upper) in sorted array. | `left`, `right`, `mid`, `ans` | [LeetCode 35: Search Insert Position] (Easy), [LeetCode 34: Find First and Last Position of Element in Sorted Array] (Medium) |
| Level 3: Rotated Arrays | Array sorted but shifted. One half is always perfectly sorted. | `left`, `right`, `mid` | [LeetCode 33: Search in Rotated Sorted Array] (Medium), [LeetCode 153: Find Minimum in Rotated Sorted Array] (Medium) |
| Level 4: Matrix Search | 2D matrix mapped to 1D, or eliminating rows/columns. | `left`, `right` / `row`, `col` | [LeetCode 74: Search a 2D Matrix] (Medium), [LeetCode 240: Search a 2D Matrix II] (Medium) |
| Level 5: Binary Search on Answer | Monotonic search space based on a boolean predicate condition `isValid(x)`. | `low`, `high`, `mid` | [LeetCode 875: Koko Eating Bananas] (Medium), [LeetCode 410: Split Array Largest Sum] (Hard) |

---

## Pattern Selection Decision Tree

Use this decision flow when encountering a new problem to quickly identify which binary search variant applies:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start["🔍 Binary Search Problem"] --> Q1{"Searching over a<br/>range of answers?"}
    Q1 -->|"Yes"| L5["⚡ Level 5: BS on Answer<br/>Monotonic isValid(mid)"]
    Q1 -->|"No"| Q2{"Is the input<br/>a 2D Matrix?"}
    Q2 -->|"Yes"| L4["📊 Level 4: Matrix Search<br/>1D map or Staircase"]
    Q2 -->|"No"| Q3{"Is the array<br/>rotated?"}
    Q3 -->|"Yes"| L3["🔄 Level 3: Rotated Array<br/>Check which half is sorted"]
    Q3 -->|"No"| Q4{"Need first/last<br/>boundary match?"}
    Q4 -->|"Yes"| L2["📏 Level 2: Lower/Upper Bound<br/>Track ans and keep shrinking"]
    Q4 -->|"No"| L1["🎯 Level 1: Standard BS<br/>Exact target match"]

    style Start fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style L5 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style L4 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style L3 fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style L2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style L1 fill:#e1f5fe,stroke:#0288d1,color:#01579b
```

---

## Level 1: Standard Binary Search

### Physical Analogy & Intuition
Imagine I hand you a thick paper dictionary and ask you to find the word **"Mango"**. You would never start on page 1 and flip page by page until you hit "M". Instead, you open the book right down the middle. If you land on **"J"**, you immediately know "Mango" cannot possibly be in the first half, so you ignore the entire left half of the book and repeat the split on the right half.

That is the entire heart of Standard Binary Search. We keep two bookmarks, `left` and `right`, around the pages that could still contain our target. At every step, we check the middle page (`mid`). Because the data is sorted, checking one element tells us which half is guaranteed to be useless, letting us throw away 50% of the remaining work in a single comparison.

### Clarifying Bounds & Constraints
Before writing a single line of code in an interview, confirm these boundaries with your interviewer:
* **Is the input guaranteed to be sorted in ascending order?** (Descending order flips the `<` and `>` pointer updates.)
* **Can the array be empty or null?** Return `-1` immediately if there are no elements to search.
* **Are all elements distinct?** If duplicates exist and you only need *any* matching index, Standard Binary Search works. If you need the *first* or *last* match, pivot to Level 2.
* **What are the index/value limits?** For large arrays (`N <= 10^9` or index sums approaching `2^31 - 1`), `(left + right) / 2` can overflow in C#, so always use `left + (right - left) / 2`.

### From Naive to Optimal
* **Naive Baseline:** Walk through the array from index `0` to `N - 1` one element at a time until we see `target`. This takes `O(N)` time and `O(1)` auxiliary space.
* **The Bottleneck:** A linear scan treats a sorted array as if it were completely scrambled—it ignores the ordering information and checks elements we already know are too small or too large.
* **Pattern Pivot:** Because the array is sorted, any element `nums[mid] < target` means every element to the left of `mid` is also `< target`. We can safely discard `[left, mid]` and move `left = mid + 1`. Likewise, if `nums[mid] > target`, we discard `[mid, right]` and move `right = mid - 1`.

### Visual Proof & Why It Works
*Searching for `target = 9` in `nums = [-1, 0, 3, 5, 9, 12]`*

Why does this terminate and never miss the target? Our safety rule is simple: **if `target` exists in the array, it is always inside `[left, right]`**. Each iteration shrinks the interval `[left, right]` by at least 1 (in fact, by half), so `left <= right` is guaranteed to finish.

| Step | Action | State (`left`, `right`, `mid`) | Why This Step Is Safe |
|---|---|---|---|
| 1 | Test `mid = 2` (`nums[2] = 3`) | `L = 0, R = 5, mid = 2` | `target` (if present) is inside `[0, 5]`. |
| 2 | `3 < 9` -> `left = mid + 1 = 3` | `L = 3, R = 5, mid = 4` | Everything in `[0, 2]` is `<= 3 < 9`, so `target` must be in `[3, 5]`. |
| 3 | Test `mid = 4` (`nums[4] = 9`) | `L = 3, R = 5, mid = 4` | Exact match found at index `4`. |

### What to Say Out Loud (Interview Talk Track)
> "Since the array is sorted, a linear scan wastes `O(N)` time by ignoring the ordering. I'll maintain an inclusive search window `[left, right]` where `target` can still live. On each step, I'll check `mid = left + (right - left) / 2` to avoid integer overflow. If `nums[mid] < target`, I can safely discard the entire left half including `mid` by setting `left = mid + 1`. This cuts the search space in half each step, giving `O(log N)` time and `O(1)` space."

### Complexity Breakdown
* **Time Complexity:** `O(log N)` — each comparison cuts the remaining search window `[left, right]` in half.
* **Auxiliary Space:** `O(1)` — we only store three integer pointers (`left`, `right`, `mid`).
* **Output Space:** `O(1)` — returns a single integer index.

### Idiomatic Code

Problem: Find the exact index of a target value within a sorted array, returning `-1` if not found.

```python
def search(nums: list[int], target: int) -> int:
    # Guard against empty input before indexing
    if not nums:
        return -1

    # 1. Initialize inclusive pointers to the start and end of the array
    left, right = 0, len(nums) - 1

    # 2. Continue while the inclusive search window [left, right] has at least one element
    while left <= right:
        # 3. Calculate midpoint safely (good habit across all languages)
        mid = left + (right - left) // 2

        if nums[mid] == target:
            # 4. Target found, return its index immediately
            return mid
        elif nums[mid] < target:
            # 5. Everything at or left of mid is too small; discard [left, mid]
            left = mid + 1
        else:
            # 6. Everything at or right of mid is too large; discard [mid, right]
            right = mid - 1

    # 7. Window collapsed (left > right) without finding target
    return -1
```

```csharp
public int Search(int[] nums, int target)
{
    // Guard against null or empty input before indexing
    if (nums == null || nums.Length == 0) return -1;

    // 1. Initialize inclusive pointers to the start and end of the array
    int left = 0, right = nums.Length - 1;

    // 2. Continue while the inclusive search window [left, right] is non-empty
    while (left <= right)
    {
        // 3. Calculate midpoint without risking (left + right) integer overflow
        int mid = left + (right - left) / 2;

        if (nums[mid] == target)
            return mid; // 4. Target found

        if (nums[mid] < target)
            left = mid + 1; // 5. Discard left half including mid
        else
            right = mid - 1; // 6. Discard right half including mid
    }

    return -1; // 7. Search window exhausted; target not present
}
```

### Edge-Case Dry Run
* **Empty array (`nums = []`, `target = 5`):** Guard clause triggers immediately and returns `-1`.
* **Single element match (`nums = [5]`, `target = 5`):** `L = 0, R = 0`, `mid = 0`, `nums[0] == 5` -> returns `0`.
* **Single element miss (`nums = [5]`, `target = 2`):** `L = 0, R = 0`, `mid = 0`, `5 > 2` -> `R = -1`, loop ends (`0 <= -1` is false) -> returns `-1`.
* **Target out of range (`nums = [1, 3, 5]`, `target = 10`):** `left` advances past `right` (`L = 3, R = 2`), loop terminates cleanly -> returns `-1`.

### ⚠️ Gotchas & Pitfalls
* **Integer Overflow:** Calculating `mid = (left + right) / 2` can overflow in C#, Java, or C++ when `left + right > int.MaxValue`. Always use `left + (right - left) / 2`.
* **Loop Condition:** Using `while (left < right)` with inclusive bounds skips checking the final element when `left == right`. Pair `left <= right` with `left = mid + 1` and `right = mid - 1`.
* **Infinite Loops:** Forgetting the `+ 1` or `- 1` when updating `left` or `right` leaves `mid` stuck inside the window forever.

### Drill Problems
* [LeetCode 704: Binary Search] (Easy)

---

## Level 2: Lower/Upper Bounds

### Physical Analogy & Intuition
Imagine you are standing in front of a sorted bookshelf of numbered folders (`[1, 2, 4, 4, 4, 5]`), and you want the **very first** folder labeled `4` (Lower Bound), or the **first folder strictly greater** than `4` (Upper Bound).

If you use Standard Binary Search and stop the moment you touch any `4`, you might grab the middle `4` instead of the first `4`. So instead of stopping early when you see a valid folder, you **jot down its position on a sticky note (`ans = mid`)** and keep checking to the left (`right = mid - 1`) to see if an even earlier `4` exists. You only stop when there are no folders left to check.

### Clarifying Bounds & Constraints
Before coding, clarify these details with your interviewer:
* **What should be returned if every element is smaller than `target`?** By convention, Lower Bound returns `nums.Length` (the index where `target` would be inserted at the end).
* **What if `target` is smaller than every element?** It returns `0`.
* **Are we looking for `>= target` (Lower Bound) or `> target` (Upper Bound)?** Notice how clean this is: changing `nums[mid] >= target` to `nums[mid] > target` turns Lower Bound into Upper Bound, and combining both gives you the first and last position of any target (LeetCode 34).

### From Naive to Optimal
* **Naive Baseline:** Scan from left to right and return the first index `i` where `nums[i] >= target`. That takes `O(N)` time.
* **The Bottleneck:** When there are thousands of duplicates or a huge sorted array, walking element by element to find where the `4`s begin wastes linear time.
* **Pattern Pivot:** Whenever `nums[mid] >= target`, we know `mid` is a valid candidate for the first position, and everything to the right of `mid` is *not* earlier than `mid`. So we record `ans = mid` as our best answer so far and shrink `right = mid - 1` to hunt for an earlier index. Whenever `nums[mid] < target`, `mid` and everything before it are too small, so we advance `left = mid + 1`.

### Visual Proof & Why It Works
*Finding Lower Bound (`>= target`) for `target = 4` in `nums = [1, 2, 4, 4, 5]`*

Why can we safely discard `[mid, right]` when `nums[mid] >= target`? Because we already saved `mid` in `ans`. Even if no earlier index in `[left, mid - 1]` satisfies `>= target`, `ans` still holds `mid`. If an earlier index *does* satisfy `>= target`, `ans` gets overwritten with that smaller index.

| Step | Action | State (`left`, `right`, `mid`, `ans`) | Why This Step Is Safe |
|---|---|---|---|
| 1 | Test `mid = 2` (`nums[2] = 4`) | `L = 0, R = 4, mid = 2, ans = 5` | Searching full range `[0, 4]`. |
| 2 | `4 >= 4` -> save `ans = 2`, set `R = 1` | `L = 0, R = 1, mid = 0, ans = 2` | `2` is valid; check `[0, 1]` for an earlier match. |
| 3 | Test `mid = 0` (`nums[0] = 1`) | `L = 0, R = 1, mid = 0, ans = 2` | `1 < 4`, not valid. |
| 4 | `1 < 4` -> set `L = 1` | `L = 1, R = 1, mid = 1, ans = 2` | `[0, 0]` is too small; check `[1, 1]`. |
| 5 | Test `mid = 1` (`nums[1] = 2`) | `L = 1, R = 1, mid = 1, ans = 2` | `2 < 4`, not valid. |
| 6 | `2 < 4` -> set `L = 2` | `L = 2, R = 1` (Loop Ends) | `ans = 2` is the earliest index with `>= 4`. |

### What to Say Out Loud (Interview Talk Track)
> "Unlike standard binary search, I can't return immediately when I see `nums[mid] >= target` because an earlier match might exist to the left. Instead, I'll initialize `ans = nums.Length` as a fallback, and whenever `nums[mid] >= target`, I'll record `ans = mid` and keep shrinking `right = mid - 1` to push the boundary as far left as possible. This guarantees `O(log N)` time and `O(1)` space without tricky off-by-one loop conditions."

### Complexity Breakdown
* **Time Complexity:** `O(log N)` — the window halves on every iteration until `left > right`.
* **Auxiliary Space:** `O(1)` — only `left`, `right`, `mid`, and `ans` are stored.
* **Output Space:** `O(1)` — returns a single boundary index.

### Idiomatic Code

Problem: Find the first index where the element is greater than or equal to a target value (Lower Bound).

```python
# Lower Bound: First index where nums[i] >= target
def lower_bound(nums: list[int], target: int) -> int:
    # Guard against empty input: insertion point in an empty list is index 0
    if not nums:
        return 0

    # 1. Initialize inclusive pointers for the full array range
    left, right = 0, len(nums) - 1
    # 2. Default answer is len(nums) in case every element is smaller than target
    ans = len(nums)

    # 3. Exhaust the search window so we never miss an earlier valid index
    while left <= right:
        mid = left + (right - left) // 2

        # 4. Check if mid satisfies the lower-bound condition
        if nums[mid] >= target:
            # 5. Record candidate and keep looking left for an even earlier index
            ans = mid
            right = mid - 1
        else:
            # 6. nums[mid] is too small; boundary must lie strictly to the right
            left = mid + 1

    return ans
```

```csharp
public int LowerBound(int[] nums, int target)
{
    // Guard against null or empty input: insertion index is 0
    if (nums == null || nums.Length == 0) return 0;

    // 1. Initialize inclusive boundaries
    int left = 0, right = nums.Length - 1;
    // 2. Default answer if all elements are strictly smaller than target
    int ans = nums.Length;

    // 3. Search until the window is completely exhausted
    while (left <= right)
    {
        int mid = left + (right - left) / 2;

        if (nums[mid] >= target)
        {
            // 4. Valid candidate found: save it and keep shrinking left
            ans = mid;
            right = mid - 1;
        }
        else
        {
            // 5. Too small: valid boundary must be further right
            left = mid + 1;
        }
    }
    return ans;
}
```

### Edge-Case Dry Run
* **Empty array (`nums = []`, `target = 5`):** Guard clause returns `0`.
* **All duplicates matching target (`nums = [4, 4, 4, 4]`, `target = 4`):** `mid = 1` sets `ans = 1, R = 0`; `mid = 0` sets `ans = 0, R = -1`; loop ends and returns `0`.
* **Target larger than all elements (`nums = [1, 2, 3]`, `target = 10`):** `nums[mid] >= 10` is never true, so `ans` stays at its default `3` (`nums.Length`).
* **Target smaller than all elements (`nums = [5, 6, 7]`, `target = 1`):** `ans` shrinks down to `0` and returns `0`.

### ⚠️ Gotchas & Pitfalls
* **Forgetting to Save `ans`:** Doing `right = mid - 1` without `ans = mid` throws away the only valid match you found.
* **Infinite Loops in `left < right` Templates:** Writing `left = mid` with `mid = left + (right - left) / 2` hangs when `left + 1 == right`. Using the `ans` tracking pattern with `left <= right` eliminates this entire class of bugs.
* **Out-of-Bounds Read:** Remember that `lower_bound` can return `len(nums)`. Always check `idx < len(nums) and nums[idx] == target` before indexing into `nums`.

### Drill Problems
* [LeetCode 35: Search Insert Position] (Easy)
* [LeetCode 34: Find First and Last Position of Element in Sorted Array] (Medium)

---

## Level 3: Rotated Arrays

### Physical Analogy & Intuition
Imagine a sorted deck of numbered cards (`[0, 1, 2, 4, 5, 6, 7]`) where someone cut the deck and moved the top half to the bottom, leaving `[4, 5, 6, 7, 0, 1, 2]`. There is now a single "cliff" (between `7` and `0`), but everywhere else the cards are still in ascending order.

Here is the superpower of a rotated sorted array: **whenever you split it at `mid`, at least one of the two halves (`[left, mid]` or `[mid, right]`) does NOT contain the cliff, which means that half is guaranteed to be 100% sorted.** We can inspect that sorted half in `O(1)` time by checking its endpoints (`nums[left] <= nums[mid]`). Once we know which half is sorted, checking whether `target` sits inside its `[min, max]` range tells us immediately which side to keep.

### Clarifying Bounds & Constraints
Before coding, ask your interviewer:
* **Are all elements unique, or can there be duplicates?** This is the most important question for rotated arrays: unique elements guarantee `O(log N)` time, whereas duplicates (LeetCode 81) can degrade to `O(N)` worst-case time.
* **Can the array be rotated 0 times (already fully sorted)?** Our `nums[left] <= nums[mid]` check handles unrotated arrays naturally.
* **What about a 1-element or 2-element rotated array?** In a 2-element array like `[3, 1]`, `mid == left`, so we must use `<=` (not `<`) in `nums[left] <= nums[mid]` so `[left, mid]` is recognized as sorted.

### From Naive to Optimal
* **Naive Baseline:** Scan the array linearly from `0` to `N - 1` to find `target` in `O(N)` time, or first find the pivot in `O(N)` and then binary search.
* **The Bottleneck:** Scanning linearly ignores the fact that the array is made of two sorted segments. Even finding the pivot first takes two passes if you aren't careful.
* **Pattern Pivot:** On every step, at least one of `[left, mid]` or `[mid, right]` is strictly monotonic (free of the rotation cliff).
  * If `nums[left] <= nums[mid]`, the left half `[left, mid]` is sorted. If `nums[left] <= target < nums[mid]`, `target` must be in `[left, mid - 1]`; otherwise, discard the left half and search `[mid + 1, right]`.
  * Otherwise, `[mid, right]` is sorted. If `nums[mid] < target <= nums[right]`, `target` must be in `[mid + 1, right]`; otherwise, search `[left, mid - 1]`.
  * **With Duplicates (LeetCode 81):** If `nums[left] == nums[mid] == nums[right]` (e.g., `[1, 0, 1, 1, 1]`), we cannot tell which side holds the cliff. Since `nums[mid] != target` was already checked, neither `nums[left]` nor `nums[right]` can be `target`, so shrinking `left += 1` and `right -= 1` safely removes two useless endpoints.

### Visual Proof & Why It Works
*Searching for `target = 0` in `nums = [4, 5, 6, 7, 0, 1, 2]`*

| Step | Action | State (`left`, `right`, `mid`) | Why This Step Is Safe |
|---|---|---|---|
| 1 | Test `mid = 3` (`nums[3] = 7`) | `L = 0, R = 6, mid = 3` | `nums[0] (4) <= nums[3] (7)` -> left half `[0, 3]` is sorted. |
| 2 | Is `0` in `[4, 7)`? No -> `L = 4` | `L = 4, R = 6, mid = 5` | `0` cannot be in sorted `[4, 7]`, so search `[4, 6]`. |
| 3 | Test `mid = 5` (`nums[5] = 1`) | `L = 4, R = 6, mid = 5` | `nums[4] (0) <= nums[5] (1)` -> left half `[4, 5]` is sorted. |
| 4 | Is `0` in `[0, 1)`? Yes -> `R = 4` | `L = 4, R = 4, mid = 4` | `0` is bounded inside sorted `[0, 1]`, so discard `[5, 6]`. |
| 5 | Test `mid = 4` (`nums[4] = 0`) | `L = 4, R = 4, mid = 4` | Match found at index `4`. |

### What to Say Out Loud (Interview Talk Track)
> "Even though the array is rotated, splitting it at `mid` guarantees that at least one half has no rotation break and is completely sorted. First I'll check `nums[left] <= nums[mid]` to identify which half is sorted. Then I'll check if `target` falls within that sorted half's `[min, max]` range. If it does, I search that half; if not, I discard it and search the other half. That keeps us at `O(log N)` time and `O(1)` space."

### Complexity Breakdown
* **Time Complexity:** `O(log N)` for unique elements (LeetCode 33). For arrays with duplicates (LeetCode 81), average is `O(log N)`, worst-case is `O(N)` when almost all elements are identical (e.g., `[1, 1, 1, 0, 1]`).
* **Auxiliary Space:** `O(1)` — only pointer variables `left`, `right`, and `mid`.
* **Output Space:** `O(1)` — returns a single index or boolean.

### Idiomatic Code

Problem: Find a target value in an array that was originally sorted but has been cyclically rotated.

```python
def search_rotated(nums: list[int], target: int) -> int:
    # Guard against empty input
    if not nums:
        return -1

    left, right = 0, len(nums) - 1
    while left <= right:
        mid = left + (right - left) // 2
        if nums[mid] == target:
            return mid

        # 1. Check if the left half [left, mid] is sorted (use <= for 2-element slices)
        if nums[left] <= nums[mid]:
            # 2. Check if target sits inside the sorted left half's range
            if nums[left] <= target < nums[mid]:
                right = mid - 1  # Target is in the left half
            else:
                left = mid + 1   # Target cannot be in the left half; search right
        # 3. Otherwise, the right half [mid, right] must be sorted
        else:
            # 4. Check if target sits inside the sorted right half's range
            if nums[mid] < target <= nums[right]:
                left = mid + 1   # Target is in the right half
            else:
                right = mid - 1  # Target cannot be in the right half; search left

    return -1
```

```csharp
public int SearchRotated(int[] nums, int target)
{
    // Guard against null or empty input
    if (nums == null || nums.Length == 0) return -1;

    int left = 0, right = nums.Length - 1;
    while (left <= right)
    {
        int mid = left + (right - left) / 2;
        if (nums[mid] == target) return mid;

        // 1. Identify if left segment [left, mid] is sorted (<= handles left == mid)
        if (nums[left] <= nums[mid])
        {
            // 2. Check if target lies within the sorted left segment
            if (nums[left] <= target && target < nums[mid])
                right = mid - 1; // Search left
            else
                left = mid + 1; // Search right
        }
        // 3. Otherwise, right segment [mid, right] must be sorted
        else
        {
            // 4. Check if target lies within the sorted right segment
            if (nums[mid] < target && target <= nums[right])
                left = mid + 1; // Search right
            else
                right = mid - 1; // Search left
        }
    }
    return -1;
}
```

Problem: Search in a rotated sorted array that may contain duplicates. (LeetCode 81: Search in Rotated Sorted Array II)

```python
# Rotated Array with Duplicates [LeetCode 81]
def searchRotatedWithDuplicates(nums: list[int], target: int) -> bool:
    if not nums:
        return False

    left, right = 0, len(nums) - 1
    while left <= right:
        mid = left + (right - left) // 2
        if nums[mid] == target:
            return True

        # 1. Ambiguous case: both ends equal mid, so we cannot tell which half is sorted.
        # Since nums[mid] != target, neither nums[left] nor nums[right] is target.
        if nums[left] == nums[mid] == nums[right]:
            left += 1
            right -= 1
        elif nums[left] <= nums[mid]:
            # 2. Left half is sorted
            if nums[left] <= target < nums[mid]:
                right = mid - 1
            else:
                left = mid + 1
        else:
            # 3. Right half is sorted
            if nums[mid] < target <= nums[right]:
                left = mid + 1
            else:
                right = mid - 1
    return False
```

```csharp
// Rotated Array with Duplicates [LeetCode 81]
public bool SearchRotatedWithDuplicates(int[] nums, int target)
{
    if (nums == null || nums.Length == 0) return false;

    int left = 0, right = nums.Length - 1;
    while (left <= right)
    {
        int mid = left + (right - left) / 2;
        if (nums[mid] == target) return true;

        // 1. Ambiguous case: endpoints match mid; shrink both ends safely
        if (nums[left] == nums[mid] && nums[mid] == nums[right])
        {
            left++;
            right--;
        }
        else if (nums[left] <= nums[mid])
        {
            // 2. Left half is sorted
            if (nums[left] <= target && target < nums[mid])
                right = mid - 1;
            else
                left = mid + 1;
        }
        else
        {
            // 3. Right half is sorted
            if (nums[mid] < target && target <= nums[right])
                left = mid + 1;
            else
                right = mid - 1;
        }
    }
    return false;
}
```

### Edge-Case Dry Run
* **Empty array (`nums = []`, `target = 0`):** Returns `-1` (or `false` for LeetCode 81).
* **2-element rotated array (`nums = [3, 1]`, `target = 1`):** `L = 0, R = 1, mid = 0` (`nums[0] = 3`). `nums[0] <= nums[0]` is true (`3 <= 3`), `1` is not in `[3, 3)`, so `L = 1`. Next iteration `mid = 1`, `nums[1] == 1` -> returns `1`.
* **All duplicates miss (`nums = [2, 2, 2, 2]`, `target = 5`):** `nums[left] == nums[mid] == nums[right]` triggers `left++` and `right--` until `left > right` -> returns `false`.
* **Unrotated array (`nums = [1, 2, 3, 4]`, `target = 3`):** Left half `[1, 2]` is sorted; `3` is not in `[1, 2)`, so `L = 2`, finds `3` at index `2`.

### ⚠️ Gotchas & Pitfalls
* **Strict `<` vs `<=` on Sorted Check:** Comparing `nums[left] < nums[mid]` fails on 2-element subarrays where `left == mid`! Always use `nums[left] <= nums[mid]`.
* **Target Inclusion Bounds:** When testing if `target` is inside the sorted left half, `nums[left]` is inclusive and `nums[mid]` is exclusive (`nums[left] <= target < nums[mid]`), because we already checked `nums[mid] == target`.
* **Duplicates Trap:** Without the `nums[left] == nums[mid] == nums[right]` shrink step, `[1, 0, 1, 1, 1]` with `target = 0` will falsely think `[left, mid]` is sorted and discard `0`.

### Drill Problems
* [LeetCode 33: Search in Rotated Sorted Array] (Medium)
* [LeetCode 81: Search in Rotated Sorted Array II] (Medium)
* [LeetCode 153: Find Minimum in Rotated Sorted Array] (Medium)

---

## Level 4: Matrix Search

### Physical Analogy & Intuition
There are two very different "sorted" 2D grids you will see in interviews:
1. **The Wrapped Book (LeetCode 74):** Imagine taking one long sorted list of numbers and wrapping it onto a grid line-by-line like sentences on a page—the end of row 0 is strictly smaller than the start of row 1. Because it is really just one 1D array folded into `m` rows of `n` columns, we can run Standard Binary Search from `0` to `m * n - 1` and translate any 1D index `mid` back to `(mid // n, mid % n)`.
2. **The Staircase Grid (LeetCode 240):** Now imagine a grid where each row is sorted left-to-right and each column is sorted top-to-bottom, *but* row 1 can start smaller than where row 0 ended. A 1D flattening no longer works! Instead, picture standing at the **top-right corner** `(0, n - 1)`: every step **left** makes numbers smaller, and every step **down** makes numbers larger. That means a single comparison at `(row, col)` eliminates an entire column or an entire row!

### Clarifying Bounds & Constraints
Before coding, clarify:
* **Is the first element of each row strictly greater than the last element of the previous row?** If yes, use 1D Mapping (`O(log(m * n))`). If only individual rows and columns are sorted, use Staircase Search (`O(m + n)`).
* **Can the matrix be empty (`[]`) or contain empty rows (`[[]]`)?** Always guard both `len(matrix) == 0` and `len(matrix[0]) == 0`.
* **Could `m * n` overflow a 32-bit integer?** In constraints where `m, n <= 10^4`, `m * n <= 10^8` fits comfortably in `int`, though we still compute `mid = left + (right - left) / 2`.

### From Naive to Optimal
* **Naive Baseline:** Check every cell `(r, c)` in the matrix with nested loops, taking `O(m * n)` time.
* **The Bottleneck:** Nested loops ignore both row-level and column-level ordering.
* **Pattern Pivot:**
  * **For LeetCode 74 (Fully Sorted):** Treat the `m x n` grid as a virtual 1D array of length `m * n`. Decoding `mid` via `row = mid // n` and `col = mid % n` gives `O(log(m * n))` time without allocating extra memory.
  * **For LeetCode 240 (Row & Column Sorted):** Starting at the top-left `(0, 0)` is a dead end because both right and down increase—you wouldn't know which way to go. Starting at the **top-right** `(0, n - 1)` (or bottom-left `(m - 1, 0)`) creates a fork: if `val > target`, everything below `val` in that column is even larger, so eliminate the column (`col -= 1`); if `val < target`, everything to the left of `val` in that row is even smaller, so eliminate the row (`row += 1`).

### Visual Proof & Why It Works
*Searching `target = 3` in a strictly sorted `3 x 4` Matrix (1D Mapping)*

| Step | Action | State (`left`, `right`, `mid`) | Why This Step Is Safe |
|---|---|---|---|
| 1 | `L = 0, R = 11`, `mid = 5` | `row = 5 // 4 = 1, col = 5 % 4 = 1` | Maps `mid = 5` to `(1, 1)`. |
| 2 | `matrix[1][1] = 11 > 3` -> `R = 4` | `L = 0, R = 4, mid = 2` | Everything from index `5` to `11` is `>= 11 > 3`. |
| 3 | `row = 2 // 4 = 0, col = 2 % 4 = 2` | `matrix[0][2] = 3 == 3` | Exact match found at `(0, 2)`. |

### What to Say Out Loud (Interview Talk Track)
> "First, let me confirm whether the last element of each row is smaller than the first element of the next row. Since it is, the matrix is equivalent to one sorted 1D array of size `m * n`, so I can binary search `[0, m * n - 1]` and map `mid` to `(mid / n, mid % n)` in `O(log(m * n))` time. If rows and columns are only sorted independently, I'll start at the top-right corner instead, eliminating one row or column per step in `O(m + n)` time."

### Complexity Breakdown
* **Time Complexity:**
  * **1D Mapping (LeetCode 74):** `O(log(m * n))` — standard binary search over `m * n` elements.
  * **Staircase Search (LeetCode 240):** `O(m + n)` — each step eliminates either 1 row or 1 column, so at most `m + n` steps occur.
* **Auxiliary Space:** `O(1)` for both approaches — we never flatten or copy the matrix into a new array.
* **Output Space:** `O(1)` — returns a single boolean.

### Idiomatic Code

Problem: Search for a target value in a strictly sorted 2D matrix by conceptually flattening it into a 1D array.

```python
# Fully Sorted 2D Matrix (1D Mapping) [LeetCode 74]
def searchMatrix(matrix: list[list[int]], target: int) -> bool:
    # Guard against empty matrix or empty rows
    if not matrix or not matrix[0]:
        return False

    m, n = len(matrix), len(matrix[0])
    # 1. Define bounds as if the 2D matrix were a single 1D array
    left, right = 0, m * n - 1

    while left <= right:
        mid = left + (right - left) // 2

        # 2. Map the 1D midpoint back to 2D coordinates using column count n
        row, col = divmod(mid, n)

        if matrix[row][col] == target:
            return True
        elif matrix[row][col] < target:
            # 3. Target is greater; discard the left half
            left = mid + 1
        else:
            # 4. Target is smaller; discard the right half
            right = mid - 1

    return False
```

```csharp
// Fully Sorted 2D Matrix (1D Mapping) [LeetCode 74]
public bool SearchMatrix(int[][] matrix, int target)
{
    if (matrix == null || matrix.Length == 0 || matrix[0].Length == 0) return false;
    int m = matrix.Length, n = matrix[0].Length;

    // 1. Map entire matrix bounds to a virtual 1D range
    int left = 0, right = m * n - 1;

    while (left <= right)
    {
        int mid = left + (right - left) / 2;

        // 2. Decode the 1D mid index into 2D (row, col) using column count n
        int row = mid / n, col = mid % n;

        if (matrix[row][col] == target) return true;

        // 3. Adjust 1D bounds based on the mapped 2D value
        if (matrix[row][col] < target)
            left = mid + 1;
        else
            right = mid - 1;
    }
    return false;
}
```

Problem: Search for a target value in an `m x n` matrix where each row and each column are independently sorted in ascending order (Staircase Search). (LeetCode 240: Search a 2D Matrix II)

```python
# Staircase Search [LeetCode 240]
def searchMatrixII(matrix: list[list[int]], target: int) -> bool:
    if not matrix or not matrix[0]:
        return False

    # 1. Start from the top-right corner: (row 0, last column)
    row, col = 0, len(matrix[0]) - 1

    # 2. Invariant: every step eliminates an entire row or an entire column
    while row < len(matrix) and col >= 0:
        val = matrix[row][col]
        if val == target:
            return True
        elif val > target:
            # 3. Current value (and everything below it) is too large: eliminate column
            col -= 1
        else:
            # 4. Current value (and everything left of it) is too small: eliminate row
            row += 1

    return False
```

```csharp
// Staircase Search [LeetCode 240]
public bool SearchMatrixII(int[][] matrix, int target)
{
    if (matrix == null || matrix.Length == 0 || matrix[0].Length == 0) return false;

    // 1. Start from the top-right corner: (row 0, last column)
    int row = 0, col = matrix[0].Length - 1;

    // 2. Invariant: every step eliminates an entire row or an entire column
    while (row < matrix.Length && col >= 0)
    {
        int val = matrix[row][col];
        if (val == target) return true;
        if (val > target)
            col--; // Current value and everything below it are too large: eliminate column
        else
            row++; // Current value and everything left of it are too small: eliminate row
    }
    return false;
}
```

### Edge-Case Dry Run
* **Empty matrix (`[]` or `[[]]`):** Guard clause returns `false` immediately.
* **`1 x 1` matrix (`[[7]]`, `target = 7`):** 1D mapping: `L = 0, R = 0, mid = 0 -> (0, 0) == 7 -> true`. Staircase: `(0, 0) == 7 -> true`.
* **Target out of range (`[[1, 3], [5, 7]]`, `target = 10`):** 1D mapping exhausts `[0, 3]` and returns `false`. Staircase moves down from `(0, 1)` to `(1, 1)` then `row = 2` (out of bounds) -> returns `false`.

### ⚠️ Gotchas & Pitfalls
* **Dividing by `m` Instead of `n`:** Always divide and mod by the **number of columns** (`n`), never the number of rows (`m`): `row = mid // n`, `col = mid % n`.
* **Empty Matrix:** Always check both `matrix` and `matrix[0]` before accessing `matrix[0].Length`.
* **Wrong Corner in Staircase Search:** Starting at `(0, 0)` or `(m - 1, n - 1)` fails because both neighbor directions move values in the same direction. Always start at `(0, n - 1)` or `(m - 1, 0)`.

### Drill Problems
* [LeetCode 74: Search a 2D Matrix] (Medium)
* [LeetCode 240: Search a 2D Matrix II] (Medium)

---

## Level 5: Binary Search on Answer

### Physical Analogy & Intuition
Imagine you are organizing a road trip and want to rent the **smallest possible fuel tank** that still lets you finish the route without running dry. You don't have a sorted array of fuel tanks in front of you—you just know that a 1-gallon tank will fail (`False`), a 10-gallon tank might fail (`False`), a 15-gallon tank succeeds (`True`), and every tank larger than 15 gallons will also succeed (`True`).

Notice that pattern: `False, False, False, True, True, True`. Whenever you have a yes/no test `is_valid(x)` that flips from `False` to `True` at a single tipping point (and never flips back), **you don't need a sorted array in memory—the range of possible answers `[low, high]` IS your sorted array!**

### How to Spot the Trigger in Unseen Problems
Whenever an interview problem asks you to:
* **"Minimize the maximum..."** (e.g., minimize the largest subarray sum, minimize the maximum distance)
* **"Maximize the minimum..."** (e.g., maximize the minimum magnetic force between balls)
* **"Find the minimum speed / capacity / days such that..."**

Ask yourself: *"If I guess an answer `mid`, can I write a greedy `O(N)` helper `is_valid(mid)` to check if `mid` works?"* If yes, and larger (or smaller) values stay valid, you have a Level 5 problem.

### Clarifying Bounds & Constraints
Before coding, lock in:
* **What is the tightest valid `[left, right]` answer range?**
  * For Koko Eating Bananas: `left = 1` (eating 0 bananas/hour would divide by zero and never finish), `right = max(piles)` (eating the largest pile in 1 hour is always fast enough when `h >= len(piles)`).
* **Can `piles` be empty?** Return `0` if there are no piles to eat.
* **Can intermediate sums overflow?** In C#, summing hours across `10^4` piles of size `10^9` when `k = 1` exceeds `int.MaxValue`, so accumulate `hours` in a `long`.

### From Naive to Optimal
* **Naive Baseline:** Test every possible speed `k = 1, 2, 3, ...` up to `max(piles)` and return the first `k` where `is_valid(k)` is `True`. If `M = max(piles)`, this takes `O(N * M)` time—way too slow when `M = 10^9`.
* **The Bottleneck:** Linearly stepping `k` by `1` wastes billions of `is_valid(k)` checks on speeds that are obviously too slow or unnecessarily fast.
* **Pattern Pivot:** Because `is_valid(k)` is monotonic (once a speed `k` works, every speed `> k` also works), we apply **Level 2 Lower Bound** directly to the answer range `[1, max(piles)]`. Whenever `is_valid(mid)` is `True`, we save `ans = mid` and try smaller speeds (`right = mid - 1`). Whenever it is `False`, we must go faster (`left = mid + 1`).

### Visual Proof & Why It Works
*Koko Eating Bananas: find minimum `k` to finish within `h = 8` hours for `piles = [3, 6, 7, 11]`.*
*Answer search space: `[1, max(piles)] = [1, 11]`.*

| Step | Action | State (`left`, `right`, `mid`, `ans`) | `is_valid(mid)` Check |
|---|---|---|---|
| 1 | Test `mid = 6` | `L = 1, R = 11, mid = 6, ans = 11` | `ceil(3/6)+ceil(6/6)+ceil(7/6)+ceil(11/6) = 1+1+2+2 = 6 <= 8` (`True`) |
| 2 | `True` -> `ans = 6, R = 5` | `L = 1, R = 5, mid = 3, ans = 6` | `6` works; check slower speeds in `[1, 5]`. |
| 3 | Test `mid = 3` | `L = 1, R = 5, mid = 3, ans = 6` | `1+2+3+4 = 10 <= 8` (`False`) |
| 4 | `False` -> `L = 4` | `L = 4, R = 5, mid = 4, ans = 6` | `3` is too slow; speed must be `> 3`. |
| 5 | Test `mid = 4` | `L = 4, R = 5, mid = 4, ans = 6` | `1+2+2+3 = 8 <= 8` (`True`) |
| 6 | `True` -> `ans = 4, R = 3` | `L = 4, R = 3` (Loop Ends) | Best valid speed is `ans = 4`. |

### What to Say Out Loud (Interview Talk Track)
> "Notice we're asked for the *minimum* eating speed that still finishes within `h` hours. If speed `k` works, any faster speed also works, so the feasibility check is monotonic. Instead of brute-forcing `k` from `1` to `max(piles)`, I'll binary search the answer space `[1, max(piles)]`. Each probe runs an `O(N)` greedy check, bringing the total time from `O(N * max(piles))` down to `O(N log(max(piles)))` with `O(1)` extra space."

### Complexity Breakdown
* **Time Complexity:** `O(N log(M))`, where `N = len(piles)` and `M = max(piles)` (more generally, `O(N log(high - low))`). We run `O(log M)` binary search iterations, and each iteration calls `is_valid` in `O(N)` time.
* **Auxiliary Space:** `O(1)` — `is_valid` uses a single running sum without allocating new arrays.
* **Output Space:** `O(1)` — returns a single integer `ans`.

### Idiomatic Code

Problem: Find the minimum eating speed `k` such that all bananas are eaten within `h` hours by binary searching the range of possible speeds.

```python
import math


def minEatingSpeed(piles: list[int], h: int) -> int:
    # Guard against empty input
    if not piles:
        return 0

    # 1. Define the monotonic predicate: can Koko finish all piles at speed k within h hours?
    def is_valid(k: int) -> bool:
        return sum(math.ceil(p / k) for p in piles) <= h

    # 2. Tightest bounds: min speed is 1 (avoid /0), max needed speed is max(piles)
    left, right = 1, max(piles)
    ans = right

    # 3. Binary search over the answer range using the Lower Bound pattern
    while left <= right:
        mid = left + (right - left) // 2

        if is_valid(mid):
            # 4. Current speed works: record it and try to find an even slower speed
            ans = mid
            right = mid - 1
        else:
            # 5. Too slow: must search strictly faster speeds
            left = mid + 1

    return ans
```

```csharp
public int MinEatingSpeed(int[] piles, int h)
{
    // Guard against null or empty input
    if (piles == null || piles.Length == 0) return 0;

    // 1. Monotonic predicate: checks if speed k finishes all piles within h hours
    bool IsValid(int k)
    {
        long hours = 0; // Use long to prevent integer overflow when k is small
        foreach (int p in piles)
        {
            hours += ((long)p + k - 1) / k; // Integer ceiling division without floating-point rounding
        }
        return hours <= h;
    }

    // 2. Define tightest answer bounds: [1, max(piles)]
    int left = 1, right = 0;
    foreach (int p in piles) right = Math.Max(right, p);
    int ans = right;

    // 3. Binary search for the minimum valid eating speed
    while (left <= right)
    {
        int mid = left + (right - left) / 2;

        if (IsValid(mid))
        {
            // 4. Valid speed found: save it and try even slower speeds
            ans = mid;
            right = mid - 1;
        }
        else
        {
            // 5. Invalid speed: must search faster speeds
            left = mid + 1;
        }
    }
    return ans;
}
```

### Edge-Case Dry Run
* **Empty piles (`piles = []`, `h = 5`):** Guard clause returns `0`.
* **Single pile (`piles = [30]`, `h = 6`):** Search space `[1, 30]`, converges on `ans = 5` (`ceil(30 / 5) = 6 <= 6`, while `4` takes `8 > 6`).
* **Exact hours (`h == len(piles)`):** Every pile must be eaten in 1 hour, so the only valid speed is `max(piles)`. `ans` starts at `max(piles)` and returns `max(piles)`.
* **Large piles with `k = 1`:** C# uses `long hours` so summing `10^4` piles of `10^9` does not overflow 32-bit `int`.

### ⚠️ Gotchas & Pitfalls
* **Bad Search Space Bounds:** Setting `left = 0` causes a division-by-zero error in `p / k`. Always verify your minimum bound is valid (`1` for speeds, `max(weights)` for ship capacity).
* **Non-Monotonic Predicates:** Binary Search on Answer ONLY works if `is_valid(x)` transitions once (`False -> True` or `True -> False`). If it oscillates, binary search will miss the answer.
* **Slow Predicate Functions:** Since `is_valid` runs inside the binary search loop, keep it `O(N)`—avoid sorting or nested loops inside `is_valid`.

### Drill Problems
* [LeetCode 875: Koko Eating Bananas] (Medium)
* [LeetCode 410: Split Array Largest Sum] (Hard)
