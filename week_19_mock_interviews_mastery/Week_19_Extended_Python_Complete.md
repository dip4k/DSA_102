# Week 19 Extended Python Complete v13

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
>
> 💡 **Instructor Note:** *This Python (3.11+) guide provides reference implementations, standard-library decision patterns, and test verification drills for live mock interviews. Use it alongside daily study as a practical code blueprint.*

---

## Purpose & Interview Mindset

In a 45-minute FAANG mock interview, Python's greatest strength is readability—and its greatest trap is hiding `O(N)` costs behind innocent-looking one-liners (like `list.pop(0)`, string concatenation in a loop, or deep recursion that hits Python's 1,000-frame limit). This guide gives you Python-focused execution templates, standard-library judgment calls, and runnable code patterns so you can narrate clearly, code cleanly, and test under time pressure.

### Focus Tags
- **Must:** Clear narration before typing, invariant-first coding, explicit edge-case communication, and deliberate Python standard-library judgment (`deque`, `heapq`, `dict`, `set`, `bisect`).
- **Should:** Fast template recall, clean type hints, and systematic debugging discipline when a dry run reveals an off-by-one bug.
- **Optional:** Post-mock review rubrics and refactoring a working brute-force solution into an optimal one without losing clarity.

---

## Python Interview Checklist

Before you write your first line of code in a Python mock round, run through these five habits out loud:

1. **State the algorithm before typing:** Walk your interviewer through the high-level plan and complexity first so you never debug a flawed idea mid-implementation.
2. **Name the invariant explicitly:** Explain what stays true at every step of your loop (for example, *"the window `[left, right]` always contains unique characters"*).
3. **Choose built-ins deliberately:** Use `collections.deque` for `O(1)` queue pops, `heapq` for `O(log N)` priority queues, and `dict`/`set` for `O(1)` average lookups—and tell the interviewer *why*.
4. **Guard boundaries early:** Handle empty inputs, single-element collections, and invalid bounds at the top of your function.
5. **Call out Python recursion limits:** Python's default recursion limit is `1000` frames (`sys.getrecursionlimit()`). On large trees, linked lists, or deep grids (`N <= 10^5`), explicitly mention switching to an iterative `deque` or explicit `list` stack to prevent `RecursionError`.

---

## Choosing the Right Python Tool Under Pressure

Use this quick decision flow when selecting your core data structure during Step 2 (Propose Approaches) of a mock round:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start["🎯 Need fast lookups, ordering, or traversal?"] --> Q1{"🔍 Lookup by key or membership?"}
    Q1 -->|"Yes"| D["🗂️ dict / set / Counter<br/>O(1) average lookup"]
    Q1 -->|"No"| Q2{"🚦 FIFO queue or sliding window?"}
    Q2 -->|"Yes"| Deq["🔄 collections.deque<br/>O(1) append & popleft"]
    Q2 -->|"No"| Q3{"🏔️ Dynamic min/max or Top-K?"}
    Q3 -->|"Yes"| Hq["⚡ heapq (min-heap)<br/>Negate values for max-heap"]
    Q3 -->|"No"| Bis["📐 bisect / Iterative Stack<br/>O(log N) search or safe DFS"]

    style Start fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style D fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Deq fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Hq fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Bis fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
```

---

## Mock-Round 6-Step Skeleton

Follow this exact pacing in every 45-minute coding round:

1. **Clarify input, constraints, and output (3–5 min):** Confirm types, nullability, empty inputs, duplicates, and value ranges (e.g., `N <= 10^5`).
2. **Propose 1–2 approaches, choose one (5 min):** Start with the naive baseline, point out the bottleneck, and pick the optimal pattern.
3. **State time and space complexity before coding (2 min):** Separate Time Complexity, Auxiliary Space, and Output Space.
4. **Implement the simplest correct version (15–20 min):** Write clean Python 3.11+ with type hints, guard clauses, and concise comments on invariants.
5. **Dry-run on a small example (5 min):** Trace variable values row by row on a realistic test case.
6. **Call out edge cases and follow-ups (3–5 min):** Test empty, single-element, and extreme inputs, then discuss scaling or streaming follow-ups.

---

## Practice Ladder: Runnable Python 3.11+ Reference Templates

Each round below pairs a classic interview pattern with complete, runnable Python 3.11+ code, inline invariant comments, and explicit complexity bounds.

### 1. Arrays & Strings Round — Sliding Window with Last-Seen Index

**Pattern Trigger:** *"Longest contiguous subarray/substring with a uniqueness or frequency condition."*  
**Why It Works:** Instead of shrinking the left pointer one character at a time, storing each character's last-seen index in a `dict` lets `left` jump directly past the duplicate in `O(1)` time.  
**Complexity:** `O(N)` Time | `O(min(N, M))` Auxiliary Space (where `M` is the unique character set size) | `O(1)` Output Space.

```python
def longest_unique_substring(s: str) -> int:
    """Return the length of the longest substring without repeating characters."""
    # Guard clause: empty or single-character strings need no window scan.
    if len(s) <= 1:
        return len(s)

    last_seen: dict[str, int] = {}
    left = 0
    best = 0

    for right, ch in enumerate(s):
        # Invariant: window [left, right] has no duplicate characters.
        # Only jump `left` forward if the previous occurrence is inside the active window.
        if ch in last_seen and last_seen[ch] >= left:
            left = last_seen[ch] + 1

        last_seen[ch] = right
        best = max(best, right - left + 1)

    return best
```

**Dry-Run Trace (`s = "abba"`):**

| Step | `right` | `ch` | `last_seen` before | `left` after jump | Window `[left, right]` | `best` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `0` | `'a'` | `{}` | `0` | `"a"` | `1` |
| 2 | `1` | `'b'` | `{'a': 0}` | `0` | `"ab"` | `2` |
| 3 | `2` | `'b'` | `{'a': 0, 'b': 1}` | `2` (`1 + 1`) | `"b"` | `2` |
| 4 | `3` | `'a'` | `{'a': 0, 'b': 2}` | `2` (`0 < 2`, no jump!) | `"ba"` | `2` |

> [!WARNING]
> Notice Step 4: `'a'` was seen at index `0`, which is *behind* `left = 2`. Checking `last_seen[ch] >= left` prevents `left` from accidentally moving backward!

---

### 2. Trees & Graphs Round — Iterative Grid BFS with `collections.deque`

**Pattern Trigger:** *"Shortest path in an unweighted grid or minimum steps to reach a target."*  
**Why It Works:** BFS explores nodes in strictly non-decreasing distance order, guaranteeing the first time we reach `(rows - 1, cols - 1)` is the shortest path. Using `collections.deque` gives `O(1)` `popleft()`, and marking cells visited *when enqueuing* prevents duplicate work.  
**Complexity:** `O(R * C)` Time | `O(R * C)` Auxiliary Space (queue + visited set) | `O(1)` Output Space.

```python
from collections import deque


def shortest_clear_path(grid: list[list[int]]) -> int:
    """Return shortest 8-directional path length from (0, 0) to bottom-right, or -1."""
    if not grid or not grid[0]:
        return -1

    rows, cols = len(grid), len(grid[0])
    # Guard clause: blocked start or blocked destination makes any path impossible.
    if grid[0][0] != 0 or grid[rows - 1][cols - 1] != 0:
        return -1

    # Single-cell grid where (0, 0) is open has path length 1.
    if rows == 1 and cols == 1:
        return 1

    directions = (
        (-1, -1), (-1, 0), (-1, 1),
        (0, -1),           (0, 1),
        (1, -1),  (1, 0),  (1, 1),
    )

    # Iterative BFS avoids Python's 1,000-frame recursion limit on large grids.
    queue: deque[tuple[int, int, int]] = deque([(0, 0, 1)])
    visited: set[tuple[int, int]] = {(0, 0)}

    while queue:
        r, c, dist = queue.popleft()

        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 0 and (nr, nc) not in visited:
                if nr == rows - 1 and nc == cols - 1:
                    return dist + 1
                # Mark visited on enqueue so no neighbor pushes the same cell twice.
                visited.add((nr, nc))
                queue.append((nr, nc, dist + 1))

    return -1
```

---

### 3. DP & Optimization Round — Rolling-State 1D DP

**Pattern Trigger:** *"Maximum or minimum cost/sum across a sequence where adjacent choices conflict."*  
**Why It Works:** You can explain the recursive choice first (`rob(i) = max(rob(i - 1), rob(i - 2) + nums[i])`), then immediately optimize the DP table down to two rolling variables because each step only looks back two indices.  
**Complexity:** `O(N)` Time | `O(1)` Auxiliary Space | `O(1)` Output Space.

```python
def max_non_adjacent_sum(nums: list[int]) -> int:
    """Return max sum of non-adjacent elements using O(1) space rolling DP."""
    if not nums:
        return 0
    if len(nums) == 1:
        return nums[0]

    # prev_two = best sum up to i - 2; prev_one = best sum up to i - 1.
    prev_two = 0
    prev_one = 0

    for value in nums:
        # Either skip `value` (keep prev_one) or take `value` (add to prev_two).
        current = max(prev_one, prev_two + value)
        prev_two = prev_one
        prev_one = current

    return prev_one
```

---

### 4. Mixed Design-Style Algorithm Round — Top-K Frequent Elements with `heapq`

**Pattern Trigger:** *"Maintain or extract the top K items without sorting the full dataset."*  
**Why It Works:** Maintaining a fixed-size min-heap of size `K` keeps the `K` largest frequencies in the heap and evicts the smallest one whenever the heap exceeds `K`.  
**Complexity:** `O(N log K)` Time | `O(N)` Auxiliary Space (frequency map + size-`K` heap) | `O(K)` Output Space.

```python
from collections import Counter
import heapq


def top_k_frequent(nums: list[int], k: int) -> list[int]:
    """Return the k most frequent elements using an O(N log K) min-heap."""
    if not nums or k <= 0:
        return []

    counts = Counter(nums)
    if k >= len(counts):
        return list(counts.keys())

    # Min-heap stores (frequency, value) so the smallest frequency is always at index 0.
    min_heap: list[tuple[int, int]] = []

    for value, freq in counts.items():
        heapq.heappush(min_heap, (freq, value))
        # Evict the weakest candidate as soon as the heap exceeds capacity k.
        if len(min_heap) > k:
            heapq.heappop(min_heap)

    return [value for _, value in min_heap]
```

---

## Local Self-Verification Drill (`unittest`)

Drop this test block at the bottom of a scratch file or run it with `py -m unittest` to verify all four interview templates against standard and edge cases:

```python
import unittest


class TestWeek19PythonTemplates(unittest.TestCase):
    def test_longest_unique_substring(self) -> None:
        self.assertEqual(longest_unique_substring(""), 0)
        self.assertEqual(longest_unique_substring("a"), 1)
        self.assertEqual(longest_unique_substring("abba"), 2)
        self.assertEqual(longest_unique_substring("abcabcbb"), 3)

    def test_shortest_clear_path(self) -> None:
        self.assertEqual(shortest_clear_path([[0]]), 1)
        self.assertEqual(shortest_clear_path([[1]]), -1)
        self.assertEqual(shortest_clear_path([[0, 1], [1, 0]]), 2)
        self.assertEqual(shortest_clear_path([[0, 0, 0], [1, 1, 0], [1, 1, 0]]), 4)

    def test_max_non_adjacent_sum(self) -> None:
        self.assertEqual(max_non_adjacent_sum([]), 0)
        self.assertEqual(max_non_adjacent_sum([5]), 5)
        self.assertEqual(max_non_adjacent_sum([2, 7, 9, 3, 1]), 12)

    def test_top_k_frequent(self) -> None:
        self.assertEqual(top_k_frequent([], 2), [])
        self.assertCountEqual(top_k_frequent([1, 1, 1, 2, 2, 3], 2), [1, 2])


if __name__ == "__main__":
    unittest.main()
```

---

## Post-Mock Reflection Prompts

After every timed practice round, spend 3 minutes answering these questions honestly:
- What bug class (off-by-one, mutated loop state, stale pointer, or unguarded empty input) cost me the most time?
- Did I explain the time/space trade-offs and invariant *before* writing code?
- Did I overfit to a memorized pattern instead of matching the problem's actual signal?

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
