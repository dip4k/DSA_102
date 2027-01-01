# Week 04 Extended Python Complete v13

> **Navigation:** [Week Overview](README.md) • [C# Companion](Week_04_Extended_CSharp_Complete.md) • [Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
>
> **Instructor Note:** *This Python 3.11+ guide gives you production-clean reference implementations, plain-English invariant explanations, and runnable `assert` verification drills for the six core Week 04 sequence patterns. Pay close attention to memory trade-offs: `remove_duplicates_sorted` mutates its input list in place for `O(1)` auxiliary space, while `merge_count` allocates a new merged list to keep the combine step predictable and bug-free. Pair this file with [Week_04_Extended_CSharp_Complete.md](Week_04_Extended_CSharp_Complete.md) when you want to compare Python ergonomics against .NET `Span<T>` and zero-allocation patterns.*

---

Week 04 is where you stop memorizing isolated tricks and start recognizing the handful of sequence patterns that unlock most array, string, and search questions in technical interviews. This guide walks through six high-value Python patterns—two flavors of two pointers, fixed and variable sliding windows, divide-and-conquer merging with inversion counting, and binary search on the answer space—using clear analogies, step-by-step progressions from brute force to optimal, and runnable verification code.

## Study Priorities

If you are working through this week on a tight schedule, start with the fundamentals before layering on harder search techniques. Your **must-master** core covers opposite-direction and same-direction two pointers, fixed and variable sliding windows, and writing binary search loops around explicit interval meanings. Once those feel natural, you should **stretch into** divide-and-conquer merge traces (especially inversion counting) and binary search on an answer space. Finally, as an **optional senior polish**, practice stating the exact monotonic condition that lets you discard half of a search space out loud before you write a single line of code.

## Pattern Selector: Choosing the Right Tool in 15 Seconds

When you read an unseen interview prompt, use this quick decision flow to pick the right Week 04 pattern before diving into code.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    S["📦 Unseen Sequence Problem"] --> Q1{"Sorted or Monotonic<br/>Pair / Rewrite?"}
    Q1 -->|Yes| P1["👉👈 Two Pointers<br/>(Opposite or Read/Write)"]
    Q1 -->|No| Q2{"Contiguous Subarray<br/>or Substring?"}
    Q2 -->|Fixed Length k| P2["🖼️ Fixed Sliding Window"]
    Q2 -->|Dynamic Length| P3["🔍 Variable Sliding Window"]
    Q2 -->|No| Q3{"Cross-Half Ordering<br/>or Min Feasible Value?"}
    Q3 -->|Cross-Half Pairs| P4["⚡ Divide & Conquer<br/>(merge_count)"]
    Q3 -->|Min/Max Answer| P5["🎯 Binary Search<br/>on Answer Space"]

    style S fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Q1 fill:#fff8e1,stroke:#f9a825,color:#e65100
    style Q2 fill:#fff8e1,stroke:#f9a825,color:#e65100
    style Q3 fill:#fff8e1,stroke:#f9a825,color:#e65100
    style P1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style P2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style P3 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style P4 fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style P5 fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
```

## The Python Mindset for Week 04

Python makes pointer-style array work look effortless because negative indexing, slicing, and tuple unpacking keep the syntax short. That conciseness is a double-edged sword during interviews: short code is not the same as clear logic, and slicing inside a loop (such as `sum(nums[i:i+k])`) quietly turns an `O(N)` algorithm into `O(N * k)` by copying sublists every step.

Whenever you write a sliding window or two-pointer function, say out loud what the current region represents and which event forces a pointer to move. Similarly, resist the urge to memorize binary search branch templates. Decide up front whether your search interval is **closed** (`[left, right]`, where both endpoints are valid candidates) or **half-open** (`[left, right)`, where `right` is an exclusive boundary). In a closed search that returns a minimum feasible value, `while left < right` stops at the exact convergence point `left == right`, and setting `right = mid` keeps `mid` inside the candidate set while `left = mid + 1` discards a proven-infeasible half. In a half-open search, `right` starts one past the last candidate, so you keep `right = mid` and initialize `right = len(nums)` instead of `len(nums) - 1`. Knowing which contract you chose eliminates off-by-one bugs before they happen.

## Explicit Complexity Breakdown

Always separate **Auxiliary Space** (extra working memory your algorithm allocates internally) from **Output Space** (data structures returned to the caller). For `min_capacity`, let `N = len(weights)` and `R = sum(weights) - max(weights)`.

| Pattern Function | Time Complexity | Auxiliary Space | Output Space | Mutation Behavior |
| --- | --- | --- | --- | --- |
| `two_sum_sorted` | `O(N)` | `O(1)` | `O(1)` (2 indices or empty list) | Read-only |
| `remove_duplicates_sorted` | `O(N)` | `O(1)` | `O(1)` (single integer length) | Mutates `nums` in place |
| `max_sum_k` | `O(N)` | `O(1)` | `O(1)` (single integer sum) | Read-only |
| `longest_no_repeat` | `O(N)` | `O(min(N, U))` where `U` is unique characters | `O(1)` (single integer length) | Read-only |
| `merge_count` | `O(L + R)` for halves of length `L`, `R` | `O(1)` excluding output | `O(L + R)` (new merged list + int) | Read-only |
| `min_capacity` | `O(N log(sum(weights) - max(weights)))` | `O(1)` | `O(1)` (single integer capacity) | Read-only |

Note that a full recursive `count_inversions` built on top of `merge_count` runs in `O(N log N)` time, uses `O(N)` auxiliary space for the temporary merged slices, and uses `O(log N)` call-stack frames.

---

## Pattern 1: Opposite-Direction Two Pointers

**Intuition & Physical Analogy:** Picture **converging calipers** resting on the two ends of a sorted ruler. Because the numbers increase from left to right, the current pair sum responds predictably whenever you squeeze one jaw inward: moving `left` right can only make the sum larger (or stay equal with duplicates), and moving `right` left can only make it smaller.

**Naive -> Bottleneck -> Optimal:**
- **Naive:** Check every pair `(i, j)` with nested loops in `O(N^2)` time and `O(1)` space.
- **Bottleneck:** Checking pairs one by one ignores the sorted order, so after seeing that `nums[left] + nums[right]` is too small, it still wastes time testing smaller `right` partners with that same `left`.
- **Optimal:** Start at both ends and discard an entire row or column of pairs on every step, reducing runtime to `O(N)` with `O(1)` auxiliary space.

**Why Pointer Moves Stay Safe:** Suppose `nums[left] + nums[right] < target`. Because `right` is already the largest remaining value in `[left, right]`, pairing `nums[left]` with any earlier index `k < right` would produce a sum that is smaller still. Therefore `left` can never be part of a valid solution, and advancing `left += 1` safely discards zero real answers. By symmetry, when the sum exceeds `target`, decreasing `right -= 1` safely discards zero real answers.

```python
def two_sum_sorted(nums: list[int], target: int) -> list[int]:
    """Return 0-based indices of two numbers summing to target in a sorted list."""
    # Guard clause: fewer than two elements cannot form a pair.
    if len(nums) < 2:
        return []

    left = 0
    right = len(nums) - 1

    # Invariant: if a valid pair exists, both indices lie inside [left, right].
    # Everything strictly left of `left` or strictly right of `right` is ruled out.
    while left < right:
        total = nums[left] + nums[right]
        if total == target:
            return [left, right]
        if total < target:
            # nums[left] paired with the largest remaining value is still too small.
            left += 1
        else:
            # nums[right] paired with the smallest remaining value is still too large.
            right -= 1

    return []
```

---

## Pattern 2: Same-Direction Read/Write Pointers

**Intuition & Physical Analogy:** Think of a **scout and a scribe** walking through a sorted list from left to right. The `read` pointer (scout) inspects every item, while the `write` pointer (scribe) marks the next open slot at the front of the list where a fresh, unique value should be stamped.

**Naive -> Bottleneck -> Optimal:**
- **Naive:** Build a separate list (or `dict.fromkeys`) of unique items in `O(N)` time and `O(N)` extra space.
- **Bottleneck:** Extra memory is unnecessary when the input is already sorted and the caller allows in-place compaction.
- **Optimal:** Compact unique values directly into the prefix `nums[:write]` in `O(N)` time and `O(1)` auxiliary space.

**In-Place Trade-Off Note:** `remove_duplicates_sorted` **mutates `nums` in place**. Any values at index `write` and beyond are leftover garbage that callers must ignore. If the caller needs to preserve the original list untouched (for instance, in a shared cache or audit trail), prefer allocating a new list (`O(N)` output space) instead of mutating.

```python
def remove_duplicates_sorted(nums: list[int]) -> int:
    """Compact unique values in place and return the new logical length."""
    if not nums:
        return 0

    # Invariant: nums[0:write] holds strictly increasing unique elements seen so far.
    write = 1
    for read in range(1, len(nums)):
        # Because nums is sorted, comparing against the last written value catches duplicates.
        if nums[read] != nums[write - 1]:
            nums[write] = nums[read]
            write += 1

    return write
```

---

## Pattern 3: Fixed-Size Sliding Window

**Intuition & Physical Analogy:** Imagine sliding a **fixed picture frame** of width `k` across a long panoramic strip. Instead of re-measuring every pixel inside the frame after each nudge, you simply subtract the single value slipping off the left edge and add the single new value entering on the right edge.

**Naive -> Bottleneck -> Optimal:**
- **Naive:** Recompute `sum(nums[i:i+k])` at every starting index in `O(N * k)` time.
- **Bottleneck:** Adjacent windows share `k - 1` identical elements, so summing from scratch repeats almost all of the previous work.
- **Optimal:** Maintain a running window sum and update it in `O(1)` per shift, yielding `O(N)` total time and `O(1)` auxiliary space.

**Negative Numbers Check:** Fixed-size windows handle negative numbers effortlessly! Because the frame width `k` never changes, you do not rely on a sum growing or shrinking monotonically when you slide. Adding the incoming element and subtracting the outgoing element remains exact whether values are positive, zero, or negative.

```python
def max_sum_k(nums: list[int], k: int) -> int:
    """Return the maximum sum among all contiguous subarrays of exact length k."""
    if k <= 0 or k > len(nums):
        return 0

    # Initialize the frame with the first k elements (works with negatives too).
    window_sum = sum(nums[:k])
    best = window_sum

    # Invariant: at each step, window_sum equals sum(nums[i - k + 1 : i + 1]).
    for i in range(k, len(nums)):
        window_sum += nums[i] - nums[i - k]
        if window_sum > best:
            best = window_sum

    return best
```

---

## Pattern 4: Variable-Size Sliding Window

**Intuition & Physical Analogy:** Imagine an **elastic rubber band** stretched across a string. The right end stretches forward greedily to cover as many characters as possible. The moment a duplicate character sneaks inside the band, the left end snaps past the earlier copy of that character so the band is valid again.

**Naive -> Bottleneck -> Optimal:**
- **Naive:** Test every substring `s[i:j]` and verify uniqueness with a fresh `set` in `O(N^3)` time (or `O(N^2)` by expanding from each start index).
- **Bottleneck:** Whenever a duplicate appears, the naive approach throws away the entire window and restarts from `i + 1`, re-scanning characters whose positions we already know.
- **Optimal:** Track the most recent index of each character in a hash map so `left` only ever moves forward. Each character enters the window once, giving `O(N)` time and `O(min(N, U))` auxiliary space.

**Why `seen[ch] >= left` Matters:** Jumping `left` backward to an old duplicate outside the current window would break the uniqueness invariant and re-introduce previously evicted duplicates. Checking `seen[ch] >= left` guarantees `left` moves monotonically to the right.

**Curveball — Negative Numbers & Variable Windows:** Uniqueness windows like `longest_no_repeat` depend on character counts, not sums, so negative values do not apply here. However, if you adapt this pattern to **sum-target variable windows** (such as "shortest subarray with sum >= target"), **negative numbers break the shrinking rule**, because removing a negative element actually makes the sum larger instead of smaller. For sum targets with negative numbers, switch to **prefix sums + hash map** or a **monotonic deque**.

```python
def longest_no_repeat(s: str) -> int:
    """Return the length of the longest substring with all unique characters."""
    last_seen: dict[str, int] = {}
    left = 0
    best = 0

    # Invariant: s[left : right + 1] contains no duplicate characters.
    for right, ch in enumerate(s):
        # Only jump `left` forward if the previous occurrence sits inside the active window.
        if ch in last_seen and last_seen[ch] >= left:
            left = last_seen[ch] + 1
        last_seen[ch] = right
        window_len = right - left + 1
        if window_len > best:
            best = window_len

    return best
```

---

## Pattern 5: Divide and Conquer (`merge_count` + Inversion Counting)

**Intuition & Physical Analogy:** Picture **merging two already-sorted stacks of numbered playing cards** face up into one neat pile, while keeping score of every time a card from the right stack jumps ahead of cards still waiting in the left stack. Whenever `right[j] < left[i]`, the right card is not just smaller than `left[i]`—because `left` is sorted, it is smaller than **every single card** still remaining in `left[i:]`.

**Naive -> Bottleneck -> Optimal:**
- **Naive:** Count inversions `(p, q)` with `p < q` and `nums[p] > nums[q]` using nested loops in `O(N^2)` time.
- **Bottleneck:** Comparing every pair individually ignores the transitivity of sorted order.
- **Optimal:** Recursively split the array, count inversions inside each half, and count **cross-half inversions** during `merge_count` in linear time per level, reaching `O(N log N)` total time.

**Why Returning `(merged, inversions)` Fixes the Ambiguity:** A function named `merge_count` should actually count! Returning `(merged, inversions)` makes the contract explicit and lets callers plug it straight into a recursive `count_inversions` solver.

```python
def merge_count(left: list[int], right: list[int]) -> tuple[list[int], int]:
    """Merge two sorted lists and return (merged_list, crossing_inversion_count)."""
    merged: list[int] = []
    inversions = 0
    i = 0
    j = 0

    # Invariant: merged holds the smallest (i + j) elements from left and right in sorted order.
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            # Using <= preserves stability and prevents counting equal values as inversions.
            merged.append(left[i])
            i += 1
        else:
            # right[j] is strictly smaller than left[i] and every element after it in `left`.
            merged.append(right[j])
            inversions += len(left) - i
            j += 1

    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged, inversions


def count_inversions(nums: list[int]) -> int:
    """Count pairs (p, q) with p < q and nums[p] > nums[q] via divide and conquer."""
    def sort_and_count(arr: list[int]) -> tuple[list[int], int]:
        if len(arr) <= 1:
            return arr, 0
        mid = len(arr) // 2
        left_sorted, left_inv = sort_and_count(arr[:mid])
        right_sorted, right_inv = sort_and_count(arr[mid:])
        merged, cross_inv = merge_count(left_sorted, right_sorted)
        return merged, left_inv + right_inv + cross_inv

    _, total_inversions = sort_and_count(nums)
    return total_inversions
```

---

## Pattern 6: Binary Search on Answer

**Intuition & Physical Analogy:** Think of **guessing a book page by "too high / too low."** You do not know the exact minimum ship capacity up front, so you guess the middle capacity in a safe range and ask a simple yes/no question: "Can we ship every package in at most `days` days at this capacity?" If the answer is yes, that capacity works—but maybe an even smaller one works too, so you keep `mid` and tighten `right = mid`. If the answer is no, `mid` and everything smaller are impossible, so you jump to `left = mid + 1`.

**Naive -> Bottleneck -> Optimal:**
- **Naive:** Try every integer capacity from `max(weights)` up to `sum(weights)` one at a time, taking `O(N * (sum(weights) - max(weights)))` time.
- **Bottleneck:** Linear guessing ignores the monotonic rule: if capacity `C` succeeds, then every capacity larger than `C` also succeeds.
- **Optimal:** Binary search the closed candidate interval `[max(weights), sum(weights)]`, cutting the remaining range in half on every feasibility check for `O(N log(sum(weights) - max(weights)))` time and `O(1)` auxiliary space.

**Boundary Precision (`weights == []`, `days <= 0`, and `days < len(weights)`):** Calling `max(weights)` on an empty list raises a raw `ValueError`, and `days <= 0` can never carry positive weights. Adding explicit guard clauses turns silent assumptions into clear contracts. Also watch out for a common misconception: **`days < len(weights)` is still feasible** when `days >= 1`, because multiple packages can share the same day as long as capacity can grow up to `sum(weights)`. By contrast, if `days >= len(weights)`, you can ship one package per day and the answer is immediately `max(weights)`.

```python
def min_capacity(weights: list[int], days: int) -> int:
    """Return the minimum ship capacity needed to deliver all weights in order within `days`."""
    if not weights:
        raise ValueError("weights must not be empty.")
    if days <= 0:
        raise ValueError("days must be a positive integer.")
    if any(w < 0 for w in weights):
        raise ValueError("weights must be non-negative.")

    def can_ship(cap: int) -> bool:
        """Greedy check: pack each day as full as possible without exceeding `cap`."""
        used_days = 1
        current_load = 0
        for weight in weights:
            if current_load + weight > cap:
                used_days += 1
                current_load = 0
            current_load += weight
        return used_days <= days

    # Closed search interval [left, right]: minimum feasible capacity always lies inside.
    left = max(weights)
    right = sum(weights)

    # Loop ends cleanly when left == right, pointing to the smallest feasible capacity.
    while left < right:
        mid = left + (right - left) // 2
        if can_ship(mid):
            # mid works, so keep it as a candidate while looking for something smaller.
            right = mid
        else:
            # mid is too small, so discard mid and everything below it.
            left = mid + 1

    return left
```

---

## Interview Talk-Track: State the Invariant Before Coding

Strong candidates earn trust in the first 60 seconds by naming their loop invariant in plain English before writing code. Here is the compact phrasing you can reuse verbatim in a live interview:

- **Opposite-direction two pointers:** *"My invariant is that if a valid pair exists, both indices are still inside `[left, right]`. Whenever the sum is too small, `left` cannot pair with anything remaining, so moving `left` forward cannot lose the answer."*
- **Read/write pointers:** *"Everything strictly before `write` is already unique and in final order. `read` scans ahead once and only copies a value when it differs from `nums[write - 1]`."*
- **Sliding windows:** *"For a fixed window, `window_sum` always equals the exact sum of the `k` elements ending at `i`. For a variable window, `s[left : right + 1]` always satisfies our validity rule after the shrink step finishes."*
- **Binary search on answer:** *"I am searching a closed interval `[left, right]` where `left` is the smallest capacity that could possibly fit the heaviest item and `right` is the total weight. Every check keeps the invariant that the true minimum remains inside `[left, right]`."*

---

## Edge-Case & Curveball Drills

Before you finish practicing, trace each of these traps by hand:

1. **Duplicates everywhere:** What does `two_sum_sorted([2, 2, 2, 2], 4)` return? What about `remove_duplicates_sorted([5, 5, 5])`? Verify that `merge_count([2, 2], [2, 2])` returns `0` inversions because equal elements use `<=`, not `<`.
2. **Negative numbers breaking variable sum windows:** Confirm that `max_sum_k([-5, -2, -8, -1], 2)` returns `-7` (the window `[-5, -2]`, not `0`!), because `best` starts at the first window sum rather than `0`. Then explain aloud why a variable-size "shortest subarray with sum >= K" sliding window breaks on negative inputs.
3. **Infeasible & extreme `min_capacity` inputs:** Trace `weights = []` (raises `ValueError`), `days = 0` (raises `ValueError`), `days = 1` (returns `sum(weights)`), `days = 3` with 6 packages (`days < len(weights)` is still valid!), and `days = 100` with 6 packages (returns `max(weights)`).
4. **Closed vs. half-open binary search drift:** Double-check that mixing `while left < right` with `right = mid - 1` can skip the true minimum answer, while mixing `while left <= right` with `right = mid` causes an infinite loop when `left == right == mid`.

---

## Runnable Verification Drill

Copy this block into a local Python file (or run it directly) to verify every function and edge case above:

```python
if __name__ == "__main__":
    # Pattern 1: opposite-direction two pointers
    assert two_sum_sorted([2, 7, 11, 15], 9) == [0, 1]
    assert two_sum_sorted([-5, -1, 0, 3, 6], 2) == [1, 3]
    assert two_sum_sorted([2, 2, 2, 2], 4) == [0, 3]
    assert two_sum_sorted([1], 1) == []

    # Pattern 2: same-direction read/write pointers (in-place mutation)
    arr = [1, 1, 2, 2, 2, 3, 4, 4]
    new_len = remove_duplicates_sorted(arr)
    assert new_len == 4 and arr[:new_len] == [1, 2, 3, 4]
    assert remove_duplicates_sorted([]) == 0
    same = [5, 5, 5]
    assert remove_duplicates_sorted(same) == 1 and same[:1] == [5]

    # Pattern 3: fixed-size sliding window (including all-negative inputs)
    assert max_sum_k([2, 1, 5, 1, 3, 2], 3) == 9
    assert max_sum_k([-5, -2, -8, -1], 2) == -7
    assert max_sum_k([1, 2], 5) == 0

    # Pattern 4: variable-size sliding window
    assert longest_no_repeat("abcabcbb") == 3
    assert longest_no_repeat("abba") == 2  # guards against moving left backward
    assert longest_no_repeat("") == 0

    # Pattern 5: divide and conquer (merge_count + full inversion count)
    assert merge_count([1, 3, 5], [2, 4, 6]) == ([1, 2, 3, 4, 5, 6], 3)
    assert merge_count([2, 2], [2, 2]) == ([2, 2, 2, 2], 0)
    assert count_inversions([2, 4, 1, 3, 5]) == 3
    assert count_inversions([5, 4, 3, 2, 1]) == 10

    # Pattern 6: binary search on answer
    assert min_capacity([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 5) == 15
    assert min_capacity([3, 2, 2, 4, 1, 4], 1) == 16
    assert min_capacity([3, 2, 2, 4, 1, 4], 100) == 4
    for bad_args in (([], 3), ([1, 2, 3], 0)):
        try:
            min_capacity(*bad_args)
            raise AssertionError(f"Expected ValueError for {bad_args}")
        except ValueError:
            pass

    print("All Week 04 Python verification drills passed.")
```

## Quick Practice Ladder

Once the verification drills feel effortless, climb through these interview problems in order:

- **Must:** Two Sum II (sorted input), Remove Duplicates from Sorted Array, Maximum Average Subarray I, Longest Substring Without Repeating Characters, and Minimum Size Subarray Sum (positive numbers only).
- **Should:** Find All Anagrams in a String, Minimum Window Substring, Count Inversions (Global vs. Local), and Capacity To Ship Packages Within D Days.
- **Optional:** Magnetic Force Between Two Balls / Aggressive Cows (maximize the minimum distance) and Split Array Largest Sum.

## Common Python Pitfalls to Avoid

A few subtle Python habits trip up even experienced engineers under interview pressure. First, avoid treating short code as self-documenting: variable-size windows always need explicit expand and shrink state updates so your invariant stays true after every iteration. Second, never write a binary search loop without stating aloud whether `[left, right]` is closed or half-open—otherwise `left < right` versus `left <= right` becomes guesswork. Finally, resist jumping straight to two pointers on an unsorted list without either sorting first (and noting the `O(N log N)` cost) or proving why the input already guarantees monotonic ordering.

---

> **Navigation:** [Week Overview](README.md) • [C# Companion](Week_04_Extended_CSharp_Complete.md) • [Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
