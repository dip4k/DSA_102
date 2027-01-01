# Week 05 Extended Python Complete (Tier 1 Critical Patterns)

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [🔷 C# Companion](Week_05_Extended_CSharp_Complete.md)
>
> 💡 **Instructor Note:** *This Python (3.11+) guide is your practical code blueprint for the six highest-frequency Week 05 interview patterns. Rather than claiming true "zero-allocation" memory (Python allocates small objects and list buffers under the hood), it focuses on realistic memory trade-offs: true `O(1)` auxiliary space via in-place swaps in `sort_colors`, running scalars in `max_subarray`, and pointer chasing in `has_cycle`. Every pattern includes runnable `assert` verification drills so you can test edge cases immediately in Python. For the .NET 8/9 counterparts, see [Week_05_Extended_CSharp_Complete.md](Week_05_Extended_CSharp_Complete.md).*

---

## Why These Six Patterns Matter

In a 45-minute technical interview, most array, interval, and linked-list questions collapse into one of six core mechanics: hash-map complement lookup, monotonic stacks, interval merging, three-way partitioning, Kadane's running subarray scan, and fast/slow pointers. The goal of this guide is not to memorize six snippets, because interviewers routinely change the story around the pattern. Instead, you want to recognize the **underlying bottleneck** in a new problem, explain *why* the optimal invariant holds in plain English, and write bug-free Python 3.11+ code on the first pass.

Before jumping into individual patterns, use this quick decision guide to map an interview prompt to the right tool:

```mermaid
flowchart TD
    Start["🔍 New Interview Prompt"] --> Q1{"Need instant pair<br/>or duplicate lookup?"}
    Q1 -->|Yes| P1["🗂️ Pattern 1:<br/>Hash Map Lookup"]
    Q1 -->|No| Q2{"Need next greater /<br/>smaller boundary?"}
    Q2 -->|Yes| P2["📚 Pattern 2:<br/>Monotonic Stack"]
    Q2 -->|No| Q3{"Overlapping ranges<br/>or meetings?"}
    Q3 -->|Yes| P3["📅 Pattern 3:<br/>Merge Intervals"]
    Q3 -->|No| Q4{"Sort 3 buckets<br/>in-place?"}
    Q4 -->|Yes| P4["🎯 Pattern 4:<br/>Dutch National Flag"]
    Q4 -->|No| Q5{"Best contiguous<br/>subarray sum?"}
    Q5 -->|Yes| P5["📈 Pattern 5:<br/>Kadane's Algorithm"]
    Q5 -->|No| P6["🐢⚡ Pattern 6:<br/>Fast & Slow Pointers"]

    style Start fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style P1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style P2 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style P3 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style P4 fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style P5 fill:#e0f2f1,stroke:#00695c,color:#004d40
    style P6 fill:#ede7f6,stroke:#512da8,color:#311b92
```

### Focus Tags
- **Must-have foundations:** Hash counting and complement lookup (`two_sum`), monotonic stack (`next_greater`), sorting and merging intervals (`merge_intervals`), Kadane's algorithm (`max_subarray`), and Floyd's cycle detection (`has_cycle`).
- **Should-practice extensions:** In-place three-way partitioning (`sort_colors`), interval insertion, stock span, and largest rectangle in a histogram.
- **Optional stretch drills:** Heap-based `k`-way merging and multi-pattern composition problems.

---

## Pattern 1: Hash-Map Complement Lookup (`two_sum`)

### Everyday Analogy
Think of a coat check at a theater where every guest holds a numbered ticket. When a guest arrives asking for a specific matching partner ticket, you do not walk down the entire auditorium asking every seated person for their number. You simply glance at the coat-check ledger in constant time to see whether the complement ticket has already been dropped off.

### Progression: Naive -> Bottleneck -> Optimal
- **Naive approach:** Check every pair `(i, j)` with `i < j` using nested loops. This takes `O(N^2)` time and `O(1)` auxiliary space.
- **Bottleneck:** For every element `nums[i]`, the inner loop redundantly re-scans the prefix `[0 ... i - 1]` to ask a single yes-or-no question: "Have we already seen `target - nums[i]`?"
- **Optimal approach:** Maintain a dictionary `seen` that maps each previously visited value to its index. As you scan left to right, compute `need = target - value`. Checking `need in seen` turns the inner linear scan into an average `O(1)` hash lookup.

### Why It Works
Checking `need in seen` *before* inserting `seen[value] = i` guarantees that you never pair an element with itself. For example, if `target = 6` and `nums = [3, 2, 3]`, the first `3` is not in `seen` yet, so it gets stored at index `0`. When the second `3` arrives at index `2`, its complement `3` is already in `seen` at index `0`, so the function correctly returns `[0, 2]`.

### Complexity Breakdown
| Metric | Complexity | Explanation |
| :--- | :--- | :--- |
| **Time Complexity** | `O(N)` average | Single pass through `nums` with average `O(1)` dictionary lookups and inserts. |
| **Auxiliary Space** | `O(N)` | Worst case stores up to `N` entries in `seen` when no pair is found until the end. |
| **Output Space** | `O(1)` | Returns a fixed-size list of two indices (or an empty list). |

### Commented Python 3.11+ Implementation
```python
def two_sum(nums: list[int], target: int) -> list[int]:
    """Return indices of two distinct elements that sum to target, or []."""
    seen: dict[int, int] = {}
    for i, value in enumerate(nums):
        need = target - value
        # Check BEFORE inserting so an element cannot match with itself.
        if need in seen:
            return [seen[need], i]
        # Store the index because the contract asks for positions, not values.
        seen[value] = i
    return []
```

---

## Pattern 2: Monotonic Stack (`next_greater`)

### Everyday Analogy
Imagine a café counter holding a stack of waiting plates, where each plate has a number written on it representing a customer's waiting order. We keep the stack ordered from largest at the bottom to smallest on top. Whenever a new plate arrives with a *larger* number than the top plate, the smaller plates on top have finally found the first bigger number to their right. They pop off the counter, record their answer, and only then does the new plate rest on top.

### Progression: Naive -> Bottleneck -> Optimal
- **Naive approach:** From every index `i`, scan forward through `[i + 1 ... N - 1]` until you hit a larger value. That runs in `O(N^2)` time on strictly decreasing arrays.
- **Bottleneck:** You keep re-scanning the same future elements for every earlier index, even though a large incoming value resolves *multiple* smaller waiting elements simultaneously.
- **Optimal approach:** Keep a decreasing stack of **unresolved indices**. When a new value is strictly greater than the value at the stack's top index, pop and finalize that index immediately.

### Why the Invariant Holds (and What Breaks If Violated)
Two rules keep this algorithm correct. First, **the values referenced by indices inside the stack stay non-increasing from bottom to top**, because any smaller top element gets popped before a larger element is pushed. Second, **the moment an index pops, its next greater element is permanently finalized**, because we scan strictly from left to right; no unseen future element can possibly appear earlier than the current `value`. If you accidentally push *values* instead of *indices*, you lose the ability to write back into `ans[prev_index]` (and you lose duplicate position information in problems like Daily Temperatures or Largest Rectangle in a Histogram).

### Visual Trace (`nums = [2, 1, 2, 4, 3]`)
| Step | Index `i` | `value` | Action | Stack (indices -> values) | `ans` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `0` | `2` | Push `0` | `[0 (2)]` | `[-1, -1, -1, -1, -1]` |
| 2 | `1` | `1` | `1 <= 2`, push `1` | `[0 (2), 1 (1)]` | `[-1, -1, -1, -1, -1]` |
| 3 | `2` | `2` | Pop `1` (`ans[1] = 2`), `2` not `< 2`, push `2` | `[0 (2), 2 (2)]` | `[-1, 2, -1, -1, -1]` |
| 4 | `3` | `4` | Pop `2` (`ans[2] = 4`), pop `0` (`ans[0] = 4`), push `3` | `[3 (4)]` | `[4, 2, 4, -1, -1]` |
| 5 | `4` | `3` | `3 <= 4`, push `4` | `[3 (4), 4 (3)]` | `[4, 2, 4, -1, -1]` |

### Complexity Breakdown
| Metric | Complexity | Explanation |
| :--- | :--- | :--- |
| **Time Complexity** | `O(N)` amortized | Even though there is a `while` loop inside the `for` loop, each index is **pushed once and popped at most once**, giving at most `2N` stack operations total. |
| **Auxiliary Space** | `O(N)` | Worst case (strictly decreasing array) holds all `N` indices in the stack at once. |
| **Output Space** | `O(N)` | The returned `ans` list has length `N`. |

### Commented Python 3.11+ Implementation
```python
def next_greater(nums: list[int]) -> list[int]:
    """For each index, find the first strictly greater value to its right, or -1."""
    ans = [-1] * len(nums)
    # Store indices (not values) so we can assign directly into ans[prev_index].
    stack: list[int] = []
    for i, value in enumerate(nums):
        # Strictly '<' ensures equal values do not falsely resolve each other.
        while stack and nums[stack[-1]] < value:
            prev_index = stack.pop()
            ans[prev_index] = value
        stack.append(i)
    return ans
```

---

## Pattern 3: Merge Intervals (`merge_intervals`)

### Everyday Analogy
Think of cleaning up a crowded work calendar. Before merging overlapping meetings, you lay every meeting card out in chronological order by start time. Once the cards are sorted, you only ever need to compare the next meeting against the **last merged block** on your desk. If the next meeting starts before (or right when) the current block ends, you stretch the current block's end time to cover both; otherwise, you place a brand-new block beside it.

### Progression: Naive -> Bottleneck -> Optimal
- **Naive approach:** Repeatedly compare every pair of intervals, merge any overlapping pair, and restart until a full pass produces no changes. That takes `O(N^2)` or worse.
- **Bottleneck:** Without sorting, an overlapping partner for the first interval could be hiding at the very end of the list, forcing repeated global scans.
- **Optimal approach:** Sort the intervals by `(start, end)`. Once sorted, overlapping intervals are guaranteed to appear consecutively, allowing a single linear sweep to merge them.

### Why It Works (and Sorting Dominance)
Sorting guarantees that for every new interval `[start, end]`, its `start` is greater than or equal to the `start` of `merged[-1]`. That eliminates half of the overlap condition automatically: you only need to check `start <= merged[-1][1]`. Always use `max(merged[-1][1], end)` when extending, because a **nested interval** like `[1, 10]` followed by `[2, 5]` has a smaller `end` than the outer interval. Overwriting blindly with `end` would shrink `[1, 10]` into `[1, 5]` and silently corrupt the answer.

Notice also that **sorting dominates the runtime**: Timsort takes `O(N log N)` time, while the merging pass itself is only `O(N)`. Copying each interval (`[start, end]`) avoids mutating the caller's nested input lists.

### Complexity Breakdown
| Metric | Complexity | Explanation |
| :--- | :--- | :--- |
| **Time Complexity** | `O(N log N)` | Dominated by `sorted(intervals)` (`O(N log N)`); the linear merge sweep takes `O(N)`. |
| **Auxiliary Space** | `O(N)` | Timsort allocates up to `O(N)` temporary storage and we create a sorted list copy. |
| **Output Space** | `O(N)` | In the worst case (no overlaps), `merged` contains all `N` intervals. |

### Commented Python 3.11+ Implementation
```python
def merge_intervals(intervals: list[list[int]]) -> list[list[int]]:
    """Sort and merge all overlapping or touching closed intervals [start, end]."""
    if not intervals:
        return []

    # Sorting by start time ensures any overlapping intervals become adjacent.
    # This O(N log N) sort dominates the overall runtime.
    ordered = sorted(intervals, key=lambda pair: (pair[0], pair[1]))
    # Copy the first interval so we never mutate the caller's input list.
    merged: list[list[int]] = [[ordered[0][0], ordered[0][1]]]

    for start, end in ordered[1:]:
        # Touching endpoints (e.g. [1, 4] and [4, 5]) merge because intervals are closed.
        if start <= merged[-1][1]:
            # Use max() so nested intervals like [2, 5] inside [1, 10] never shrink the end.
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])

    return merged
```

---

## Pattern 4: Partition / Dutch National Flag (`sort_colors`)

### Everyday Analogy
Picture sorting laundry into three bins arranged in a row: a `0` bin on the far left, a `1` bin in the middle, and a `2` bin on the far right. You pick up each item at your `mid` hand. If it belongs in the left bin (`0`), you swap it behind the left divider (`low`) and step forward. If it belongs in the right bin (`2`), you toss it behind the right divider (`high`)—but you **keep your `mid` hand right where it is**, because the item you just pulled back from the right end has never been inspected yet.

### Progression: Naive -> Bottleneck -> Optimal
- **Naive approach:** Call `nums.sort()` for `O(N log N)` time, or count occurrences of `0`, `1`, and `2` in one pass and overwrite in a second pass (`O(N)` time, two passes).
- **Bottleneck:** General-purpose sorting wastes comparisons because there are only three distinct keys, and two-pass counting touches every element twice.
- **Optimal approach:** Use three pointers (`low`, `mid`, `high`) to partition the array into four regions in a **single pass** and true `O(1)` auxiliary space.

### Why the Pointers Move the Way They Do
At every loop iteration, four regions hold cleanly:
- `[0 ... low - 1]` contains only `0`s.
- `[low ... mid - 1]` contains only `1`s.
- `[mid ... high]` is the unknown region still waiting to be inspected.
- `[high + 1 ... N - 1]` contains only `2`s.

When `nums[mid] == 0`, swapping with `nums[low]` brings back a value that is already known to be a `1` (or `mid == low` itself), so it is safe to advance *both* `low` and `mid`. When `nums[mid] == 2`, swapping with `nums[high]` pulls an **unseen** value from the unknown region, so you decrement `high` and do **not** increment `mid`.

### Complexity Breakdown
| Metric | Complexity | Explanation |
| :--- | :--- | :--- |
| **Time Complexity** | `O(N)` | Each iteration either increments `mid` or decrements `high`, shrinking the unknown region by 1. |
| **Auxiliary Space** | `O(1)` | Only three integer pointers (`low`, `mid`, `high`) are used; sorting happens strictly in place. |
| **Output Space** | `O(1)` | Modifies `nums` in place and returns `None`. |

### Commented Python 3.11+ Implementation
```python
def sort_colors(nums: list[int]) -> None:
    """Sort an array containing only 0, 1, and 2 in-place in a single pass."""
    low = 0
    mid = 0
    high = len(nums) - 1

    # Loop while the unknown region [mid ... high] is non-empty.
    while mid <= high:
        if nums[mid] == 0:
            nums[low], nums[mid] = nums[mid], nums[low]
            low += 1
            # Safe to advance mid because nums[low] before swap was already inspected.
            mid += 1
        elif nums[mid] == 2:
            nums[mid], nums[high] = nums[high], nums[mid]
            high -= 1
            # Do NOT increment mid: the element swapped from high has not been inspected yet.
        else:
            mid += 1
```

---

## Pattern 5: Kadane's Algorithm (`max_subarray`)

### Everyday Analogy
Think of tracking your daily running momentum on a hike with uphill gains and downhill losses. At each new trail marker, you face one simple choice: "Does carrying yesterday's cumulative elevation change help me climb higher today, or is it weighing me down so much that I am better off restarting fresh right here?" If the running sum before today is negative, carrying it only drags today's value down, so you drop it immediately.

### Progression: Naive -> Bottleneck -> Optimal
- **Naive approach:** Check every contiguous subarray `(start, end)` and compute its sum. Computing each sum from scratch takes `O(N^3)` time; reusing a running sum inside the inner loop improves it to `O(N^2)`.
- **Bottleneck:** Re-starting from every earlier index recomputes sums whose negative prefixes can never improve a later subarray.
- **Optimal approach:** Track `current` (the best subarray sum ending *at* the current index) and `best` (the global maximum seen across all ending positions) in one pass.

### Why It Works (Including All-Negative Arrays and Empty Guard)
Initializing `best = current = nums[0]` is crucial for **all-negative arrays** such as `[-5, -2, -9]`. If you mistakenly initialize `best = 0`, the function incorrectly returns `0` (representing an empty subarray) instead of `-2`. At the same time, indexing `nums[0]` directly raises an unhelpful `IndexError` on an empty list, so adding an explicit `if not nums: raise ValueError(...)` guard makes the contract crystal clear during an interview.

### Complexity Breakdown
| Metric | Complexity | Explanation |
| :--- | :--- | :--- |
| **Time Complexity** | `O(N)` | Single linear scan through `nums[1:]` doing two constant-time comparisons per element. |
| **Auxiliary Space** | `O(1)` | Only two scalar variables (`current` and `best`) are maintained. |
| **Output Space** | `O(1)` | Returns a single integer sum. |

### Commented Python 3.11+ Implementation
```python
def max_subarray(nums: list[int]) -> int:
    """Return the maximum sum of any non-empty contiguous subarray."""
    if not nums:
        # Guard explicitly instead of letting nums[0] raise a raw IndexError.
        raise ValueError("nums must contain at least one element.")

    # Initialize from nums[0] so all-negative inputs return the least negative value.
    best = nums[0]
    current = nums[0]

    for value in nums[1:]:
        # Either extend the previous subarray or restart at the current value.
        current = max(value, current + value)
        best = max(best, current)

    return best
```

---

## Pattern 6: Fast and Slow Pointers (`has_cycle`)

### Everyday Analogy
Imagine a tortoise and a hare running around a track. If the track is a straight road ending at a finish line, the faster hare simply reaches the end first and the race terminates. If the track loops back onto itself like a circular stadium lane, the hare eventually laps the tortoise from behind—shrinking the gap between them by **one step per round** until they stand on the exact same spot.

### Progression: Naive -> Bottleneck -> Optimal
- **Naive approach:** Walk the linked list while storing every visited node object in a `set()`. If you see a node twice, there is a cycle. This runs in `O(N)` time but requires `O(N)` extra memory.
- **Bottleneck:** Recording every node uses memory proportional to the length of the list, which violates the classic `O(1)` space constraint.
- **Optimal approach:** Move `slow` by 1 node and `fast` by 2 nodes per iteration (Floyd's Cycle Detection). If a cycle exists, `fast` closes the gap to `slow` by 1 step every iteration and must eventually land on the exact same node object (`slow is fast`).

### Why Node Identity (`is`) Matters
In Python, comparing `slow == fast` checks value equality if a custom `__eq__` method is defined on `ListNode`. Two *distinct* nodes in an acyclic list that happen to share the same `val` (like `1 -> 1 -> None`) could trigger a false positive if you confuse value equality with memory identity. Always use `slow is fast` so you compare whether both pointers reference the **exact same node object**.

### Complexity Breakdown
| Metric | Complexity | Explanation |
| :--- | :--- | :--- |
| **Time Complexity** | `O(N)` | In an acyclic list `fast` hits `None` in `N/2` steps; in a cyclic list `fast` catches `slow` in at most `N` loop iterations. |
| **Auxiliary Space** | `O(1)` | Only two pointer references (`slow` and `fast`) are allocated. |
| **Output Space** | `O(1)` | Returns a single boolean. |

### Commented Python 3.11+ Implementation
```python
from dataclasses import dataclass


@dataclass
class ListNode:
    """Minimal singly linked list node for cycle-detection drills."""
    val: int
    next: "ListNode | None" = None


def has_cycle(head: ListNode | None) -> bool:
    """Return True if the linked list contains a cycle using O(1) extra space."""
    slow = head
    fast = head

    # Check both fast and fast.next so fast.next.next never raises AttributeError.
    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next
        # Use 'is' (object identity), never '==', so duplicate values cannot fool us.
        if slow is fast:
            return True

    return False
```

---

## Runnable Verification Drills

Run these assertions directly in Python (`py -c ...` or copy into a scratch script) to verify every pattern against duplicates, empty inputs, single-element arrays, all-negative arrays, unsorted/nested intervals, and cyclic vs. acyclic lists:

```python
def run_verification_drills() -> None:
    # Pattern 1: two_sum (duplicates, no match, negative numbers)
    assert two_sum([2, 7, 11, 15], 9) == [0, 1]
    assert two_sum([3, 2, 3], 6) == [0, 2]
    assert two_sum([-4, 1, 5, 10], 6) == [1, 2]
    assert two_sum([1, 2, 3], 100) == []

    # Pattern 2: next_greater (duplicates, decreasing, single element, empty)
    assert next_greater([2, 1, 2, 4, 3]) == [4, 2, 4, -1, -1]
    assert next_greater([5, 4, 3, 2]) == [-1, -1, -1, -1]
    assert next_greater([7]) == [-1]
    assert next_greater([]) == []

    # Pattern 3: merge_intervals (unsorted, touching, nested, empty, single)
    raw = [[8, 10], [1, 3], [2, 6], [15, 18]]
    assert merge_intervals(raw) == [[1, 6], [8, 10], [15, 18]]
    assert merge_intervals([[1, 10], [2, 5], [6, 8]]) == [[1, 10]]
    assert merge_intervals([[1, 4], [4, 5]]) == [[1, 5]]
    assert merge_intervals([]) == []
    assert merge_intervals([[3, 3]]) == [[3, 3]]
    assert raw == [[8, 10], [1, 3], [2, 6], [15, 18]]  # caller input not mutated

    # Pattern 4: sort_colors (mixed, single element, empty, already sorted)
    colors = [2, 0, 2, 1, 1, 0]
    sort_colors(colors)
    assert colors == [0, 0, 1, 1, 2, 2]
    single_color = [2]
    sort_colors(single_color)
    assert single_color == [2]
    empty_colors: list[int] = []
    sort_colors(empty_colors)
    assert empty_colors == []

    # Pattern 5: max_subarray (mixed, all-negative, single element, empty guard)
    assert max_subarray([-2, 1, -3, 4, -1, 2, 1, -5, 4]) == 6
    assert max_subarray([-5, -2, -9]) == -2
    assert max_subarray([42]) == 42
    try:
        max_subarray([])
        raise AssertionError("Expected ValueError for empty nums")
    except ValueError:
        pass

    # Pattern 6: has_cycle (empty, single acyclic, self-loop, multi-node cycle)
    assert has_cycle(None) is False
    n1 = ListNode(1)
    assert has_cycle(n1) is False
    n1.next = n1
    assert has_cycle(n1) is True

    a, b, c = ListNode(1), ListNode(1), ListNode(1)
    a.next = b
    b.next = c
    assert has_cycle(a) is False  # duplicate values must not look like a cycle
    c.next = b
    assert has_cycle(a) is True

    print("All Week 05 Python verification drills passed.")


if __name__ == "__main__":
    run_verification_drills()
```

---

## Interview Talk-Track & Common Pitfalls

### What to Say Out Loud in a 45-Minute Interview
- **"Store indices, not values."** Whenever a problem asks for distances (Daily Temperatures), subarray widths (Largest Rectangle in a Histogram), or original positions (`two_sum`), tell the interviewer immediately that you are storing indices in the stack or hash map. You can always look up the value from `nums[idx]`, but you can never recover the index from a bare value.
- **"State the sorting trade-off up front."** In `merge_intervals`, call out that sorting takes `O(N log N)` time and dominates the `O(N)` merge sweep, and ask whether the input is already sorted or whether you are allowed to mutate it.
- **"Explicitly state space vs. pass constraints."** For `sort_colors`, mention that it is a single-pass, in-place `O(1)` auxiliary space partition. For `has_cycle`, contrast the `O(N)` hash-set baseline against Floyd's `O(1)` space two-pointer approach.

### Common Python Pitfalls (and What Breaks)
- **Storing stack values instead of indices in boundary problems:** If you push `value` instead of `i` onto a monotonic stack, you cannot write the answer back to `ans[prev_index]` or calculate spans like `i - prev_index`.
- **Forgetting to sort intervals before merging:** Scanning unsorted intervals leaves distant overlapping ranges separated, so the single-pass `start <= merged[-1][1]` check silently misses overlaps and produces duplicate intervals.
- **Hidden quadratic list operations:** Calling `list.insert(0, x)`, `list.pop(0)`, or repeated `x in list` checks inside a loop shifts or scans the underlying array every time, silently turning an intended `O(N)` solution into `O(N^2)`. Prefer `collections.deque`, `set`, or `dict`.
- **Confusing value equality with node identity:** Using `slow == fast` in a linked-list cycle check compares values if `__eq__` is implemented, whereas `slow is fast` checks whether both pointers actually reference the same node in memory.
- **Advancing `mid` after swapping with `high` in `sort_colors`:** Incrementing `mid` on the `nums[mid] == 2` branch skips inspecting the newly swapped element, leaving stray `0`s or `2`s unsorted in the middle of the array.

---

## Follow-Up Curveball Prompts

Interviewers frequently layer a twist onto these six patterns once your baseline passes. Practice talking through each one:
1. **Finding the cycle entry node (`has_cycle` follow-up):** Once `slow` and `fast` meet inside the cycle, reset one pointer to `head` and advance *both* pointers one step at a time. Because the distance from `head` to the entry node equals the remaining distance around the loop from the meeting point, they meet at the exact cycle start in `O(N)` time and `O(1)` space.
2. **Circular `max_subarray`:** When the array wraps around, the maximum subarray is either a standard non-wrapping Kadane subarray (`max_sum`) or the total array sum minus the *minimum* subarray sum (`total - min_sum`). Watch out for the all-negative edge case: if `max_sum < 0`, return `max_sum` directly instead of `total - min_sum` (which would represent an empty wrap-around subarray of sum `0`).
3. **Streaming `merge_intervals`:** If intervals arrive continuously one by one instead of all up front, sorting every arrival is too slow. Store disjoint merged intervals in a balanced BST (or sorted structure keyed by `start`) so each incoming interval can find, merge, and replace only the overlapping slice in `O(log N + k)` time, where `k` is the number of merged intervals removed.

## Quick Practice Ladder
- **Must:** Two Sum, Valid Anagram, Daily Temperatures, Merge Intervals, Maximum Subarray, Linked List Cycle.
- **Should:** Top-K Frequent Elements, Largest Rectangle in Histogram, Insert Interval, Sort Colors, Find the Duplicate Number.
- **Optional:** Merge K Sorted Lists, Online Stock Span, Linked List Cycle II (cycle entry proof trace).

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [🔷 C# Companion](Week_05_Extended_CSharp_Complete.md)
