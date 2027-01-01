# 🐍 Week 18 Extended Python Complete Reference (v8 — Python 3.11+)

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
>
> 💡 **Instructor Note:** *This Python 3.11+ reference provides typed, commented implementations, complexity breakdowns, worked trace tables, and runnable `assert` verification snippets for all five Week 18 modules. Use it alongside the daily instructional guides to bridge competitive algorithmic patterns with production systems design.*

---

## 🎯 Purpose & How to Use This Guide

Week 18 answers one core Staff-level engineering question: **what do you do when naive algorithms hit an exponential wall or exact in-memory structures run out of RAM?** Each section in this guide pairs a plain-English mental model with a **Naive -> Bottleneck -> Optimal** progression, clean Python 3.11+ code, explicit **Time / Auxiliary Space / Output Space** analysis, edge-case drills, and interview talk-tracks.

### Focus Roadmap

- **Must Master:** Meet-in-the-Middle half-splitting (with `bisect` or two-pointer matching), Square Root Decomposition with partial boundary handling, Mo's serpentine offline ordering, and why Heavy-Light Decomposition guarantees at most `O(log N)` chain jumps.
- **Should Master:** Probabilistic memory reduction using Bloom Filters, Count-Min Sketch, and HyperLogLog—especially knowing how to tune error rates versus memory budgets.
- **Systems Bridge:** Consistent Hashing with virtual nodes using `bisect`, and Sliding Window Counter rate limiting to smooth out fixed-window boundary bursts.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    Q{"🎯 What is the bottleneck?"} -->|"N around 30..46,<br/>2^N too slow"| M1["✂️ Meet-in-the-Middle<br/>O(2^(N/2))"]
    Q -->|"Offline non-invertible<br/>range queries"| M2["📦 Sqrt Decomp / Mo<br/>O((N+Q) * sqrt(N))"]
    Q -->|"Path queries on<br/>arbitrary trees"| M3["🌲 HLD + SegTree<br/>O(log^2 N)"]
    Q -->|"Billions of keys,<br/>tiny RAM budget"| M4["🎲 Bloom / CMS / HLL<br/>O(1) per op"]
    Q -->|"Distributed sharding<br/>or API throttling"| M5["⚙️ Hash Ring /<br/>Rate Limiter"]

    style Q fill:#fff8e1,stroke:#f9a825,color:#5d4037
    style M1 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style M2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style M3 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style M4 fill:#f3e5f5,stroke:#8e24aa,color:#4a148c
    style M5 fill:#ffebee,stroke:#c62828,color:#b71c1c
```

---

## 1. Meet-in-the-Middle (Day 01)

> 📘 Companion Guide: [Week 18 Day 01 — Meet in the Middle](Week_18_Day_01_Meet_In_The_Middle_Instructional.md)

### Everyday Analogy: Meeting Friends Halfway Across a City
Imagine two friends starting on opposite sides of a massive grid of streets trying to meet at a restaurant with a specific walking-distance budget. If one friend explores every possible route across the whole city alone, the number of paths explodes exponentially. If both friends only walk halfway from their respective starting points and compare their reachable neighborhoods on a map, each side does dramatically less work, and finding a matching pair takes a fast sorted lookup.

### Naive -> Bottleneck -> Optimal Progression
- **Naive Baseline:** Generate all `2^N` subset sums of the entire array in a single list and scan for the sum closest to `target`. For `N = 40`, that means `2^40` (over 1 trillion) subsets—far beyond any CPU or memory budget.
- **Computational Bottleneck:** Every extra element doubles the total number of subsets. Doing one single exponential search causes the search space to grow as `2^N`, even though we only need to *combine* sums from independent elements.
- **Optimal Strategy (Meet-in-the-Middle):** Split `nums` at `mid = len(nums) // 2` into `left` and `right` halves. Generate subset sums independently for each half (at most `2^20`, roughly 1 million items each for `N = 40`). Sort the right-half sums, then for every sum `s` in the left half, use binary search (`bisect_left`) to find the right-half sum closest to `target - s`.

### Worked Trace Table: Splitting `nums = [5, -7, 3, 5]`, `target = 6`
We split `nums` at index `2` into `left = [5, -7]` and `right = [3, 5]`.

| Step | Left Sum (`s`) | Needed (`target - s`) | Insertion Index in `sorted_right = [0, 3, 5, 8]` | Neighbor(s) Checked | Best Combined Sum | Distance to `6` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `0` | `6` | `3` (before `8`) | `5` (idx 2), `8` (idx 3) | `0 + 5 = 5` | `1` |
| 2 | `5` | `1` | `1` (before `3`) | `0` (idx 0), `3` (idx 1) | `5 + 0 = 5` | `1` |
| 3 | `-7` | `13` | `4` (past end) | `8` (idx 3) | `-7 + 8 = 1` | `5` |
| 4 | `-2` | `8` | `3` (exact `8`) | `8` (idx 3) | `-2 + 8 = 6` | `0` (exact match!) |

Because we found a distance of `0`, we can immediately return `0`.

### Python 3.11+ Implementation

```python
from bisect import bisect_left


def build_subset_sums(values: list[int]) -> list[int]:
    """Generate every subset sum for one half of the input array.

    Starting from [0] (the empty subset), each value doubles the list
    by adding itself to every sum discovered so far.
    """
    sums: list[int] = [0]
    for value in values:
        # Build a separate list so we do not iterate over elements we are appending.
        sums.extend([existing + value for existing in sums])
    return sums


def closest_subsequence_sum(nums: list[int], target: int) -> int:
    """Return min(abs(sum(subsequence) - target)) using Meet-in-the-Middle.

    Splits nums into two halves so that work scales with 2^(N/2) instead of 2^N.
    Matches classic LeetCode 1755 (Closest Subsequence Sum).
    """
    if not nums:
        # Only the empty subsequence (sum = 0) exists.
        return abs(target)

    mid = len(nums) // 2
    left_sums = build_subset_sums(nums[:mid])
    right_sums = sorted(build_subset_sums(nums[mid:]))

    best_diff = abs(target)  # Empty subset gives sum 0.
    right_len = len(right_sums)

    for left_val in left_sums:
        needed = target - left_val
        idx = bisect_left(right_sums, needed)

        # Check the first element >= needed (right neighbor of the split point).
        if idx < right_len:
            diff = abs(left_val + right_sums[idx] - target)
            if diff < best_diff:
                best_diff = diff

        # Check the largest element < needed (left neighbor of the split point).
        if idx > 0:
            diff = abs(left_val + right_sums[idx - 1] - target)
            if diff < best_diff:
                best_diff = diff

        # Early exit: distance cannot be smaller than zero.
        if best_diff == 0:
            return 0

    return best_diff


def has_exact_subset_sum(nums: list[int], target: int) -> bool:
    """Return True if any subsequence sums exactly to target (handles negatives)."""
    return closest_subsequence_sum(nums, target) == 0


def closest_subsequence_sum_two_pointer(nums: list[int], target: int) -> int:
    """Two-pointer reconciliation variant (avoids bisect overhead after sorting)."""
    if not nums:
        return abs(target)

    mid = len(nums) // 2
    left_sums = sorted(build_subset_sums(nums[:mid]))
    right_sums = sorted(build_subset_sums(nums[mid:]))

    best_diff = abs(target)
    i = 0
    j = len(right_sums) - 1

    # Walk left upward and right downward in a single linear sweep.
    while i < len(left_sums) and j >= 0:
        current = left_sums[i] + right_sums[j]
        diff = abs(current - target)
        if diff < best_diff:
            best_diff = diff
        if current == target:
            return 0
        if current < target:
            i += 1
        else:
            j -= 1

    return best_diff
```

### Complexity Breakdown
- **Time Complexity:** `O(N * 2^(N/2))` (specifically `O(2^(N/2))` to generate each half, `O(2^(N/2) * (N/2))` to sort `right_sums`, and `O(2^(N/2) * log(2^(N/2)))` = `O(N * 2^(N/2))` to binary-search). With deduplication via `set()`, real-world inputs with repeated numbers run even faster.
- **Auxiliary Space:** `O(2^(N/2))` to hold `left_sums` and `right_sums`.
- **Output Space:** `O(1)` (returns a single integer or boolean).

### Edge-Case Drills & Interview Talk-Track
- **Edge Cases:** Empty list (`[]`), single element (`[10]`, `target = 5`), all negative numbers (`[-5, -3, -8]`), very large values where naive dynamic programming indexed by sum fails (`target = 10^14`), and duplicate values that explode duplicate sums if not optionally pruned with `set()`.
- **Talk-Track (60 seconds):** *"Standard knapsack DP breaks down here because the values can be negative and huge, up to `10^9`. Brute-force backtracking takes `O(2^N)`, which explodes past `N = 25`. Notice the constraint `N <= 40`—that is the textbook trigger for Meet-in-the-Middle. By cutting the input in half, I reduce the exponent by two, turning `10^12` operations into two manageable lists of `10^6` sums, and then reconcile them with binary search or a linear two-pointer scan."*
- **Curveball Follow-Up:** *"What if `N = 50` and memory runs out?"* Explain that you can sort each half and use an **online merge/two-pointer sweep** without storing duplicate sums, deduplicate sums early, or apply branch-and-bound pruning using suffix min/max bounds.

---

## 2. Square Root Decomposition & Mo's Algorithm (Day 02)

> 📘 Companion Guide: [Week 18 Day 02 — Square Root Decomposition & Mo](Week_18_Day_02_Square_Root_Decomposition_Instructional.md)

### Everyday Analogy: Counting Books Across Shelves
Suppose a library has 10,000 books lined up on one giant wall, and visitors constantly ask how many pages sit between book `L` and book `R`. If you group the books onto shelves of about 100 books each (`sqrt(10,000)`) and write the total page count on the side of every shelf, you never have to count all 10,000 books individually. For any range query, you read the shelf totals for every full shelf in the middle, and only open the books on the left and right partial end shelves.

### Why Block Size `int(sqrt(N))` Balances Update vs. Query Work
Suppose we divide an array of length `N` into blocks of size `B`. There are roughly `N / B` full blocks in total.
- Answering a range query requires scanning at most `2 * (B - 1)` leftover elements on the two partial end blocks, plus summing at most `N / B` full block totals. That makes query cost proportional to `B + N / B`.
- If `B` is too small (say `B = 1`), queries degrade to scanning `N` blocks. If `B` is too large (say `B = N`), queries degrade to scanning `N` elements inside one giant block.
- The sum `B + N / B` reaches its minimum precisely when `B = N / B`, which solves to `B = sqrt(N)`. At that sweet spot, both the partial boundary scans and the full-block hops are bounded by `sqrt(N)`, giving `O(sqrt(N))` per query and `O(1)` per point update.

### How Offline Mo's Sorting Prevents Pointer Thrashing
When a range query cannot easily be merged from two sub-blocks (for example, counting *distinct elements* inside `[L, R]`), we can sort all `Q` offline queries before answering them. If we sort naively by `L`, the right pointer `R` can jump wildly from index `0` to `N - 1` and back again on every query—costing `O(N * Q)` total pointer moves.

Mo's algorithm groups queries by the block containing their left endpoint: `L // block_size`.
- Inside each group, `L` stays trapped inside a single block of width `sqrt(N)`, so moving `L` from one query to the next costs at most `O(sqrt(N))` steps—totalling `O(Q * sqrt(N))` across all queries.
- Meanwhile, `R` is sorted monotonically across the array within each block, so `R` sweeps across `[0, N - 1]` only once per block—totalling `O(N * sqrt(N))` across all `sqrt(N)` blocks.
- Adding **serpentine (snake) ordering** reverses the sort direction of `R` on odd-numbered blocks (`-R` instead of `+R`). Instead of snapping `R` all the way back from the right end of the array to the left end between blocks, `R` smoothly reverses direction like a lawnmower, cutting practical pointer movements roughly in half.

### Naive -> Bottleneck -> Optimal Progression
- **Naive Baseline:** Loop from `L` to `R` for every query, costing `O(N)` per query and `O(N * Q)` overall.
- **Computational Bottleneck:** Re-scanning the exact same interior elements over and over again across overlapping queries, or jumping pointers back and forth across the entire array.
- **Optimal Strategy:** Precompute block sums of size `max(1, math.isqrt(N))` for online point-update/range-sum queries in `O(sqrt(N))`, or sort offline queries with Mo's serpentine comparator so total window adjustments stay `O((N + Q) * sqrt(N))`.

### Worked Trace Table: Partial Boundary Blocks (`N = 10`, Not a Perfect Square)
With `arr = [2, 1, 3, 4, 5, 2, 6, 1, 3, 7]` and `block_size = math.isqrt(10) = 3`, notice that block `3` is a **partial trailing block** containing only index `9`.

| Block ID | Index Range | Elements | Block Sum |
| :--- | :--- | :--- | :--- |
| Block `0` | `[0, 1, 2]` | `[2, 1, 3]` | `6` |
| Block `1` | `[3, 4, 5]` | `[4, 5, 2]` | `11` |
| Block `2` | `[6, 7, 8]` | `[6, 1, 3]` | `10` |
| Block `3` (partial) | `[9]` | `[7]` | `7` |

Trace for `range_sum(left=1, right=9)`:
1. `left_block = 1 // 3 = 0`, `right_block = 9 // 3 = 3`.
2. Partial left tail (Block `0`, indices `1..2`): `1 + 3 = 4`.
3. Full interior blocks (`Block 1` and `Block 2`): `11 + 10 = 21`.
4. Partial right head (Block `3`, index `9` only): `7`.
5. Total returned: `4 + 21 + 7 = 32`. Notice we never read past index `9` even though Block `3` has fewer than `3` elements.

### Python 3.11+ Implementation

```python
import math


class SqrtDecomposition:
    """Block-decomposed array supporting O(1) point updates and O(sqrt(N)) range sums."""

    def __init__(self, nums: list[int]) -> None:
        self._nums: list[int] = list(nums)
        self._n: int = len(nums)
        # Guard against N == 0 so block_size is never zero (prevents ZeroDivisionError).
        self._block_size: int = max(1, math.isqrt(self._n))
        num_blocks = (self._n + self._block_size - 1) // self._block_size
        self._blocks: list[int] = [0] * num_blocks

        # Precompute per-block totals in a single linear pass.
        for i, val in enumerate(self._nums):
            self._blocks[i // self._block_size] += val

    def update(self, index: int, new_value: int) -> None:
        """Replace element at index with new_value and adjust its block delta."""
        if not (0 <= index < self._n):
            raise IndexError(f"Index {index} out of bounds for length {self._n}")
        delta = new_value - self._nums[index]
        self._nums[index] = new_value
        self._blocks[index // self._block_size] += delta

    def range_sum(self, left: int, right: int) -> int:
        """Return the inclusive sum over nums[left..right]."""
        if not (0 <= left <= right < self._n):
            raise ValueError(f"Invalid inclusive range [{left}, {right}] for length {self._n}")

        bs = self._block_size
        left_block = left // bs
        right_block = right // bs

        # Case 1: Query stays entirely inside one block (no full blocks to jump).
        if left_block == right_block:
            return sum(self._nums[left : right + 1])

        total = 0

        # Case 2a: Partial left boundary block from `left` up to the end of left_block.
        left_block_end = (left_block + 1) * bs
        total += sum(self._nums[left:left_block_end])

        # Case 2b: Whole interior blocks completely covered by [left, right].
        for b in range(left_block + 1, right_block):
            total += self._blocks[b]

        # Case 2c: Partial right boundary block from start of right_block through `right`.
        right_block_start = right_block * bs
        total += sum(self._nums[right_block_start : right + 1])

        return total


def mo_sort_key(query: tuple[int, int, int], block_size: int) -> tuple[int, int]:
    """Return Mo's serpentine sort key for (left, right, original_index).

    Odd-numbered blocks sort `right` descending so the right pointer sweeps
    smoothly back and forth instead of snapping back to index 0.
    """
    left, right, _ = query
    block = left // block_size
    return (block, -right if block % 2 == 1 else right)


def mo_distinct_counts(nums: list[int], queries: list[tuple[int, int]]) -> list[int]:
    """Answer offline distinct-element count queries on inclusive [left, right] ranges."""
    if not queries:
        return []
    if not nums:
        raise ValueError("Cannot answer range queries on an empty array")

    n = len(nums)
    block_size = max(1, math.isqrt(n))
    indexed_queries = [(l, r, idx) for idx, (l, r) in enumerate(queries)]
    indexed_queries.sort(key=lambda q: mo_sort_key(q, block_size))

    freq: dict[int, int] = {}
    distinct = 0
    answers: list[int] = [0] * len(queries)

    def add(pos: int) -> None:
        nonlocal distinct
        val = nums[pos]
        count = freq.get(val, 0)
        if count == 0:
            distinct += 1
        freq[val] = count + 1

    def remove(pos: int) -> None:
        nonlocal distinct
        val = nums[pos]
        count = freq[val] - 1
        freq[val] = count
        if count == 0:
            distinct -= 1

    # Start with an empty window [0, -1] so the first add expands smoothly.
    cur_l, cur_r = 0, -1

    for target_l, target_r, orig_idx in indexed_queries:
        if not (0 <= target_l <= target_r < n):
            raise ValueError(f"Invalid query range [{target_l}, {target_r}]")

        # Always expand before shrinking so cur_l never leaves a stale negative count.
        while cur_l > target_l:
            cur_l -= 1
            add(cur_l)
        while cur_r < target_r:
            cur_r += 1
            add(cur_r)
        while cur_l < target_l:
            remove(cur_l)
            cur_l += 1
        while cur_r > target_r:
            remove(cur_r)
            cur_r -= 1

        answers[orig_idx] = distinct

    return answers
```

### Complexity Breakdown
- **`SqrtDecomposition`:**
  - **Time Complexity:** `O(N)` build, `O(1)` point update, `O(sqrt(N))` range query.
  - **Auxiliary Space:** `O(N)` to store the copy of `nums` plus `O(sqrt(N))` for block totals.
  - **Output Space:** `O(1)` per query.
- **Mo's Algorithm (`mo_distinct_counts`):**
  - **Time Complexity:** `O(Q log Q + (N + Q) * sqrt(N))` (assuming `O(1)` average hash-map updates).
  - **Auxiliary Space:** `O(N + Q)` for the frequency map, sorted query list, and answer array.
  - **Output Space:** `O(Q)` for the returned list of answers.

### Edge-Case Drills & Interview Talk-Track
- **Edge Cases:** `N` not a perfect square (partial final block), `N = 0` or `N = 1`, `left == right` (single-element query inside one block), `left` and `right` falling in the *same* block (`left_block == right_block`), and calling `remove` before `add` in Mo's loop (which causes negative frequencies if the window temporarily inverts!).
- **Talk-Track (60 seconds):** *"For simple sums with updates, a Segment Tree or Fenwick Tree beats Sqrt Decomposition with `O(log N)` operations. The real interview superpower of Sqrt Decomposition and Mo's Algorithm is non-invertible, offline queries—like counting distinct elements or finding the mode in a subarray—where merging two Segment Tree children is expensive or impossible."*
- **Curveball Follow-Up:** *"What if the array values are huge integers and Python `dict` hashing hurts constant factors?"* Answer: **Coordinate-compress** the array into `[0, U - 1]` beforehand and replace `freq: dict[int, int]` with a flat `list[int]`, eliminating hashing overhead entirely.

---

## 3. Heavy-Light Decomposition (Day 03)

> 📘 Companion Guide: [Week 18 Day 03 — Heavy Light Decomposition](Week_18_Day_03_Heavy_Light_Decomposition_Instructional.md)

### Everyday Analogy: Express Highways and Local Connectors
Think of a country's road network shaped like a tree. Whenever a city junction splits into multiple roads heading outward, engineers designate the road leading to the **largest populated region** as the *express highway* (heavy edge), while all smaller branches are *local connectors* (light edges). Because taking a local connector always drops you into a region less than half as big as the one you just left, any trip from any town up to the capital can hop onto at most `log2(N)` different express highways. Inside each straight express highway, you can query distances or traffic totals instantly using a 1D Segment Tree.

### Why Heavy Edges Guarantee at Most `O(log N)` Chain Jumps
Every time you climb from a node `u` across a **light edge** to its parent `p`, why couldn't `u` be `p`'s heavy child? Because `p` had some *other* child whose subtree size was at least as large as `subtree_size[u]`. Therefore:
- `subtree_size[p] >= subtree_size[u] + subtree_size[heavy_child] + 1 >= 2 * subtree_size[u]`.
- Every single light edge you cross **at least doubles** the size of the subtree you are standing in.
- Starting from a subtree of size at least `1`, you can double it at most `floor(log2(N))` times before exceeding the total number of nodes `N`.
- Because each contiguous chain of heavy edges maps to one contiguous slice `[pos[head[u]], pos[u]]` inside a flat 1D Segment Tree, every tree path query `(u, v)` breaks into at most `O(log N)` Segment Tree queries—giving `O(log^2 N)` total time per path query!

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    R["0 (Root, size=7)<br/>head=0"] ==>|"heavy"| A["1 (size=4)<br/>head=0"]
    R -.->|"light"| B["2 (size=2)<br/>head=2"]
    A ==>|"heavy"| C["3 (size=2)<br/>head=0"]
    A -.->|"light"| D["4 (size=1)<br/>head=4"]
    C ==>|"heavy"| E["5 (size=1)<br/>head=0"]
    B ==>|"heavy"| F["6 (size=1)<br/>head=2"]

    style R fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style A fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style C fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style E fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style B fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style F fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style D fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

*Notice how the heavy chain `0 -> 1 -> 3 -> 5` shares `head=0` and gets consecutive flat positions in the Segment Tree.*

### Naive -> Bottleneck -> Optimal Progression
- **Naive Baseline:** Walk upward from both `u` and `v` one edge at a time to their Lowest Common Ancestor (LCA), summing node values along the way. On a skewed line tree, every query costs `O(N)`.
- **Computational Bottleneck:** Linearly traversing long chains of nodes that never branch. A Segment Tree can summarize flat arrays in `O(log N)`, but trees are non-linear.
- **Optimal Strategy (HLD + Iterative Segment Tree):** Run two DFS passes to linearize the tree into flat array indices (`pos[node]`) where every heavy chain forms a contiguous block. Querying any path `(u, v)` jumps across entire heavy chains at once via the Segment Tree in `O(log^2 N)`, and updating any node value takes `O(log N)`.

### Python 3.11+ Implementation

```python
class IterativeSegmentTree:
    """Compact bottom-up Segment Tree supporting point update and inclusive range sum."""

    def __init__(self, values: list[int]) -> None:
        self._n: int = len(values)
        self._tree: list[int] = [0] * (2 * self._n)
        # Place leaves in the second half [n .. 2n - 1].
        for i, val in enumerate(values):
            self._tree[self._n + i] = val
        # Build internal parent nodes bottom-up.
        for i in range(self._n - 1, 0, -1):
            self._tree[i] = self._tree[i << 1] + self._tree[i << 1 | 1]

    def update(self, index: int, new_value: int) -> None:
        """Set leaf at index to new_value in O(log N)."""
        pos = index + self._n
        self._tree[pos] = new_value
        while pos > 1:
            pos >>= 1
            self._tree[pos] = self._tree[pos << 1] + self._tree[pos << 1 | 1]

    def range_sum(self, left: int, right: int) -> int:
        """Return sum over inclusive range [left, right] in O(log N)."""
        total = 0
        l = left + self._n
        r = right + self._n
        while l <= r:
            if l & 1:
                total += self._tree[l]
                l += 1
            if not (r & 1):
                total += self._tree[r]
                r -= 1
            l >>= 1
            r >>= 1
        return total


class HeavyLightDecomposition:
    """2-DFS Heavy-Light Decomposition for path sum queries and node value updates.

    Uses iterative DFS passes so deep skewed trees never hit Python's recursion limit.
    """

    def __init__(self, n: int, edges: list[tuple[int, int]], values: list[int], root: int = 0) -> None:
        if n == 0 or len(values) != n:
            raise ValueError("Tree must be non-empty and values length must equal n")

        self._n = n
        self._adj: list[list[int]] = [[] for _ in range(n)]
        for u, v in edges:
            self._adj[u].append(v)
            self._adj[v].append(u)

        self._parent: list[int] = [-1] * n
        self._depth: list[int] = [0] * n
        self._size: list[int] = [1] * n
        self._heavy: list[int] = [-1] * n
        self._head: list[int] = [0] * n
        self._pos: list[int] = [0] * n

        # Pass 1 (iterative): compute parent, depth, subtree size, and heavy child.
        order: list[int] = []
        stack: list[int] = [root]
        while stack:
            u = stack.pop()
            order.append(u)
            for v in self._adj[u]:
                if v == self._parent[u]:
                    continue
                self._parent[v] = u
                self._depth[v] = self._depth[u] + 1
                stack.append(v)

        for u in reversed(order):
            max_child_size = 0
            for v in self._adj[u]:
                if v == self._parent[u]:
                    continue
                self._size[u] += self._size[v]
                if self._size[v] > max_child_size:
                    max_child_size = self._size[v]
                    self._heavy[u] = v

        # Pass 2 (iterative): assign chain heads and flat positions in Segment Tree.
        cur_pos = 0
        decomp_stack: list[tuple[int, int]] = [(root, root)]
        while decomp_stack:
            u, chain_head = decomp_stack.pop()
            self._head[u] = chain_head
            self._pos[u] = cur_pos
            cur_pos += 1

            # Push light children first so the heavy child is popped next and gets
            # contiguous indices directly following u.
            for v in self._adj[u]:
                if v != self._parent[u] and v != self._heavy[u]:
                    decomp_stack.append((v, v))
            if self._heavy[u] != -1:
                decomp_stack.append((self._heavy[u], chain_head))

        # Populate base array aligned with flattened HLD positions.
        flat_values = [0] * n
        for node in range(n):
            flat_values[self._pos[node]] = values[node]

        self._seg = IterativeSegmentTree(flat_values)

    def update_node(self, node: int, new_value: int) -> None:
        """Update the value stored at a tree node in O(log N)."""
        self._seg.update(self._pos[node], new_value)

    def query_path_sum(self, u: int, v: int) -> int:
        """Return the sum of node values along the unique path between u and v."""
        total = 0
        while self._head[u] != self._head[v]:
            # Always jump the node whose chain head sits deeper in the tree.
            if self._depth[self._head[u]] < self._depth[self._head[v]]:
                u, v = v, u
            head_u = self._head[u]
            total += self._seg.range_sum(self._pos[head_u], self._pos[u])
            u = self._parent[head_u]

        # Both nodes now sit on the same heavy chain.
        if self._depth[u] > self._depth[v]:
            u, v = v, u
        total += self._seg.range_sum(self._pos[u], self._pos[v])
        return total
```

### Complexity Breakdown
- **Time Complexity:** `O(N)` preprocessing (two iterative DFS passes + bottom-up Segment Tree build), `O(log N)` node update, `O(log^2 N)` path query.
- **Auxiliary Space:** `O(N)` for adjacency lists, HLD metadata arrays, and the `2 * N` iterative Segment Tree array.
- **Output Space:** `O(1)` per query.

### Edge-Case Drills & Interview Talk-Track
- **Edge Cases:** Deep skewed tree (`N = 10^5` chain) overflowing Python's default recursion limit of `1000` (solved here with iterative DFS!), single-node tree (`u == v == 0`), path where one node is already an ancestor of the other, and **edge-weighted** trees (store each edge's weight on its deeper child node, and exclude the LCA node at the final same-chain step: `self._pos[u] + 1`).
- **Talk-Track (60 seconds):** *"Whenever a problem asks for both point updates and path aggregate queries—like sum, max, or GCD—on a static tree, HLD is my clean go-to. It decomposes the tree so any path touches at most `log2(N)` heavy chains, turning a hard 2D tree problem into a handful of standard 1D Segment Tree queries."*
- **Curveball Follow-Up:** *"What if you only need subtree sums, not arbitrary path sums?"* You do not need HLD at all—a single DFS Euler tour maps every subtree to one contiguous range `[tin[u], tout[u]]`, dropping query time from `O(log^2 N)` to `O(log N)`.

---

## 4. Probabilistic Data Structures (Day 04)

> 📘 Companion Guide: [Week 18 Day 04 — Probabilistic Data Structures](Week_18_Day_04_Probabilistic_Data_Structures_Instructional.md)

### Everyday Analogy: Three Shortcuts for Massive Crowds
- **Bloom Filter (Coat-Check Stamp):** Before searching a giant warehouse for a key, check a tiny row of ink stamps. If even one stamp is missing, the key is **definitely not** in the warehouse (zero false negatives). If all stamps are present, it is *probably* there (small, tunable false-positive rate).
- **Count-Min Sketch (Multiple Tallies):** Imagine `d` independent observers counting how often each hashtag walks by, each using a smaller notebook with `w` buckets so some hashtags share a bucket. Because collisions only *add* extra counts, every observer's count is an overestimate—so taking the **minimum** across all observers gives the tightest possible estimate.
- **HyperLogLog (Longest Coin-Flip Streak):** If someone tells you the longest streak of consecutive heads they saw while flipping a coin was `10` in a row, you know roughly `2^10 = 1024` trials probably happened—without keeping a list of every single flip! By hashing user IDs, splitting them into `2^p` buckets, and tracking only the maximum leading-zero run per bucket, HyperLogLog counts billions of unique visitors in just a few kilobytes.

### Naive -> Bottleneck -> Optimal Progression
- **Naive Baseline:** Keep a Python `set` of all seen keys (membership), a `dict` of all key frequencies (counts), or a `set` of all user IDs (distinct count).
- **Computational Bottleneck:** Exact structures store every key explicitly. For 1 billion 64-byte keys, that requires **tens to hundreds of gigabytes of RAM**.
- **Optimal Strategy:** Trade exactness for massive memory savings using fixed-size probabilistic summaries—`BloomFilter` for membership checks (RocksDB/LevelDB SSTables), `CountMinSketch` for heavy-hitter frequency tracking (trending topics), and `HyperLogLog` for distinct cardinality estimation (Redis `PFADD` / `PFCOUNT`).

### Python 3.11+ Implementation

```python
import hashlib
import math


def _stable_hash(item: str, seed: int) -> int:
    """Deterministic cross-process hash using BLAKE2b (avoids PYTHONHASHSEED drift)."""
    digest = hashlib.blake2b(f"{seed}:{item}".encode("utf-8"), digest_size=8).digest()
    return int.from_bytes(digest, "big")


class BloomFilter:
    """Space-efficient probabilistic set with zero false negatives."""

    def __init__(self, expected_items: int, false_positive_rate: float = 0.01) -> None:
        if expected_items <= 0:
            raise ValueError("expected_items must be positive")
        if not (0.0 < false_positive_rate < 1.0):
            raise ValueError("false_positive_rate must be strictly between 0 and 1")

        # Standard optimal sizing formulas:
        #   m = -(n * ln(p)) / (ln(2))^2   (number of bits)
        #   k = (m / n) * ln(2)            (number of hash functions)
        ln2 = math.log(2)
        self.num_bits: int = max(8, math.ceil(-(expected_items * math.log(false_positive_rate)) / (ln2 ** 2)))
        self.num_hashes: int = max(1, round((self.num_bits / expected_items) * ln2))
        self._bits: bytearray = bytearray((self.num_bits + 7) // 8)

    def _indices(self, item: str) -> list[int]:
        # Double hashing reduces cost to two hash computations per item.
        h1 = _stable_hash(item, 17)
        h2 = _stable_hash(item, 31) | 1  # Keep odd for good distribution across num_bits.
        return [(h1 + i * h2) % self.num_bits for i in range(self.num_hashes)]

    def add(self, item: str) -> None:
        """Insert item by setting all k corresponding bit positions to 1."""
        for idx in self._indices(item):
            self._bits[idx // 8] |= 1 << (idx % 8)

    def might_contain(self, item: str) -> bool:
        """Return False if item is definitely absent; True if probably present."""
        return all(
            bool(self._bits[idx // 8] & (1 << (idx % 8)))
            for idx in self._indices(item)
        )


class CountMinSketch:
    """Sub-linear frequency estimator (may overestimate, never underestimates)."""

    def __init__(self, width: int = 1024, depth: int = 4) -> None:
        if width <= 0 or depth <= 0:
            raise ValueError("width and depth must be positive")
        self.width: int = width
        self.depth: int = depth
        self._table: list[list[int]] = [[0] * width for _ in range(depth)]

    def add(self, item: str, count: int = 1) -> None:
        """Increment one bucket in each independent row."""
        if count < 0:
            raise ValueError("CountMinSketch only supports non-negative increments")
        for row in range(self.depth):
            col = _stable_hash(item, row + 101) % self.width
            self._table[row][col] += count

    def estimate(self, item: str) -> int:
        """Return the minimum counter across rows (tightest upper bound)."""
        return min(
            self._table[row][_stable_hash(item, row + 101) % self.width]
            for row in range(self.depth)
        )


class HyperLogLog:
    """Compact distinct-element counter using 2^precision 1-byte registers."""

    def __init__(self, precision: int = 10) -> None:
        if not (4 <= precision <= 16):
            raise ValueError("precision must be between 4 and 16")
        self.precision: int = precision
        self.num_registers: int = 1 << precision
        self._registers: bytearray = bytearray(self.num_registers)

        # Bias-correction constant alpha_m from Flajolet et al.
        if self.num_registers == 16:
            self._alpha = 0.673
        elif self.num_registers == 32:
            self._alpha = 0.697
        elif self.num_registers == 64:
            self._alpha = 0.709
        else:
            self._alpha = 0.7213 / (1.0 + 1.079 / self.num_registers)

    def add(self, item: str) -> None:
        """Hash item, route to a bucket, and record the max leading-zero rank."""
        hashed = _stable_hash(item, 997)
        # Top `precision` bits choose the bucket register.
        bucket = hashed >> (64 - self.precision)
        # Remaining lower bits determine the rank (position of first 1-bit, 1-indexed).
        remaining_bits = 64 - self.precision
        w = hashed & ((1 << remaining_bits) - 1)
        leading_zeros = remaining_bits if w == 0 else remaining_bits - w.bit_length()
        rank = leading_zeros + 1
        if rank > self._registers[bucket]:
            self._registers[bucket] = rank

    def count(self) -> int:
        """Estimate distinct items via harmonic mean with small-range linear counting."""
        m = self.num_registers
        harmonic_sum = sum(2.0 ** (-r) for r in self._registers)
        estimate = self._alpha * (m ** 2) / harmonic_sum

        # Small-range correction when many registers are still zero.
        if estimate <= 2.5 * m:
            zeros = self._registers.count(0)
            if zeros > 0:
                estimate = m * math.log(m / zeros)

        return round(estimate)
```

### Complexity Breakdown
- **`BloomFilter`:** `O(k)` time per `add` / `might_contain` where `k = O(log(1 / p))`. Auxiliary space: `O(m)` bits (`~10 bits/item` for `p = 1%`, `~14.4 bits/item` for `p = 0.1%`). Output space: `O(1)`.
- **`CountMinSketch`:** `O(depth)` time per `add` / `estimate`. Auxiliary space: `O(depth * width)`. Output space: `O(1)`.
- **`HyperLogLog`:** `O(1)` time per `add`, `O(2^precision)` time per `count` (constant for fixed `precision`). Auxiliary space: `O(2^precision)` bytes (`1 KB` at `p=10`, `16 KB` at `p=14`). Output space: `O(1)`.

### Edge-Case Drills & Interview Talk-Track
- **Edge Cases:** Overfilling a Bloom Filter beyond `expected_items` causes the false-positive rate to spike rapidly; tuning `p = 0.01` vs. `p = 0.001` adds only ~4.8 extra bits per item (`~50%` more RAM for 10x fewer false positives). Standard Bloom Filters **do not support deletion** (clearing a bit can erase another key). In HyperLogLog, skipping small-range linear counting makes empty or tiny sets wildly overestimate.
- **Talk-Track (60 seconds):** *"In distributed storage and analytics, exactness is often wildly overpriced. In RocksDB, checking a 10-bit-per-key Bloom Filter avoids expensive disk seeks for keys that do not exist. For unique visitors across billions of events, HyperLogLog cuts gigabytes of sets down to 12 KB per key with roughly 0.8% standard error—and two HyperLogLogs can be merged across data centers with a simple element-wise `max`."*
- **Curveball Follow-Up:** *"How do you support deletes in a Bloom Filter?"* Replace each single bit with a small 4-bit counter (**Counting Bloom Filter**), or use a **Cuckoo Filter** which supports deletion and high space efficiency at low false-positive rates.

---

## 5. Algorithmic Systems Design (Day 05)

> 📘 Companion Guide: [Week 18 Day 05 — Algorithmic Systems Design](Week_18_Day_05_Algorithmic_Systems_Design_Instructional.md)

### Everyday Analogy: Circular Seating & Rolling Toll Booths
- **Consistent Hash Ring (Circular Seating):** With naive modulo hashing (`hash(key) % N`), adding just one new server changes `N` and forces almost every key in the cluster to move to a different machine—triggering a cache stampede. Consistent hashing places both servers and keys around a circular clock face. Each key walks clockwise to the first server it meets. When a server joins or leaves, **only its immediate clockwise neighbor's slice of keys moves**. Adding **virtual nodes** (giving each physical machine 100+ seats scattered around the clock) smooths out unlucky gaps so no single server gets overloaded.
- **Sliding Window Counter (Rolling Toll Booth):** A fixed-window rate limiter resets abruptly at `:00` seconds, allowing a client to send a full quota at `0:59` and another full quota at `1:00`—double the intended limit! A Sliding Window Counter blends the previous window's count with the current window's count using the exact overlap fraction, blocking boundary bursts while storing only two integers per client instead of every individual request timestamp.

### Naive -> Bottleneck -> Optimal Progression
- **Sharding:** Naive `hash(key) % len(nodes)` remaps roughly `N / (N + 1)` of all keys whenever a node is added or removed. `ConsistentHashRing` with `virtual_nodes` moves only `~1 / N` of keys and finds the owning shard in `O(log(N * V))` using `bisect`.
- **Rate Limiting:** Naive `SlidingWindowLog` stores every request timestamp (`O(max_requests)` RAM per user). `SlidingWindowRateLimiter` stores just two counters per user (`O(1)` memory) and approximates the true rolling window count with high accuracy.

### Python 3.11+ Implementation

```python
import bisect
import hashlib


def _ring_hash(key: str) -> int:
    """Stable 64-bit hash so node placement matches across Python processes."""
    return int.from_bytes(hashlib.blake2b(key.encode("utf-8"), digest_size=8).digest(), "big")


class ConsistentHashRing:
    """Consistent hash ring with virtual nodes using bisect for O(log(N * V)) routing."""

    def __init__(self, virtual_nodes: int = 100) -> None:
        if virtual_nodes <= 0:
            raise ValueError("virtual_nodes must be positive")
        self.virtual_nodes: int = virtual_nodes
        self._sorted_keys: list[int] = []
        self._ring: dict[int, str] = {}
        self._nodes: set[str] = set()

    def add_node(self, node: str) -> None:
        """Register a physical node by scattering virtual_nodes replicas around the ring."""
        if node in self._nodes:
            return
        self._nodes.add(node)
        for v_idx in range(self.virtual_nodes):
            key = _ring_hash(f"{node}#v{v_idx}")
            # Skip rare hash collisions to keep _sorted_keys strictly aligned with _ring.
            if key in self._ring:
                continue
            self._ring[key] = node
            bisect.insort(self._sorted_keys, key)

    def remove_node(self, node: str) -> None:
        """Remove a physical node and all of its virtual positions."""
        if node not in self._nodes:
            return
        self._nodes.remove(node)
        self._sorted_keys = [k for k in self._sorted_keys if self._ring[k] != node]
        self._ring = {k: v for k, v in self._ring.items() if v != node}

    def get_node(self, item_key: str) -> str:
        """Route item_key clockwise to the first node on or after its hash."""
        if not self._sorted_keys:
            raise ValueError("Hash ring has no registered nodes")
        hashed = _ring_hash(item_key)
        idx = bisect.bisect_left(self._sorted_keys, hashed)
        # Wrap around to index 0 when the key lands past the largest node hash.
        if idx == len(self._sorted_keys):
            idx = 0
        return self._ring[self._sorted_keys[idx]]


class SlidingWindowRateLimiter:
    """Sliding Window Counter rate limiter using O(1) state per client."""

    def __init__(self, max_requests: int, window_seconds: float) -> None:
        if max_requests <= 0 or window_seconds <= 0:
            raise ValueError("max_requests and window_seconds must be positive")
        self.max_requests: int = max_requests
        self.window_seconds: float = window_seconds
        # Map client_id -> (current_window_id, current_count, prev_count)
        self._state: dict[str, tuple[int, int, int]] = {}

    def allow_request(self, client_id: str, timestamp: float) -> bool:
        """Return True if request at `timestamp` stays within the rolling quota."""
        window_id = int(timestamp // self.window_seconds)
        elapsed_in_window = timestamp - (window_id * self.window_seconds)
        prev_weight = 1.0 - (elapsed_in_window / self.window_seconds)

        last_window, cur_count, prev_count = self._state.get(client_id, (window_id, 0, 0))

        if window_id == last_window:
            pass  # Still inside the active window.
        elif window_id == last_window + 1:
            # Rolled forward by exactly one window: current becomes previous.
            prev_count = cur_count
            cur_count = 0
        else:
            # Skipped at least one full quiet window: old history is irrelevant.
            prev_count = 0
            cur_count = 0

        estimated_count = prev_count * prev_weight + cur_count
        if estimated_count >= self.max_requests:
            # Save rolled window state even on rejection so counters stay accurate.
            self._state[client_id] = (window_id, cur_count, prev_count)
            return False

        self._state[client_id] = (window_id, cur_count + 1, prev_count)
        return True
```

### Complexity Breakdown
- **`ConsistentHashRing`:** `O(V * N * V)` worst-case if calling `insort` repeatedly on a huge ring (in practice `add_node` is rare; batch sorting is `O(N * V log(N * V))`), `O(log(N * V))` per `get_node` lookup, `O(N * V)` auxiliary space, `O(1)` output space.
- **`SlidingWindowRateLimiter`:** `O(1)` time per `allow_request`, `O(C)` auxiliary space where `C` is the number of active clients, `O(1)` output space.

### Edge-Case Drills & Interview Talk-Track
- **Edge Cases:** Empty hash ring (`ValueError`), hash wrap-around past the maximum virtual node position (`idx == len(self._sorted_keys)` resets to `0`), duplicate `add_node` calls, requests skipping multiple quiet windows (`window_id > last_window + 1`), and boundary bursts right at `window_seconds`.
- **Talk-Track (60 seconds):** *"On a single node, this Sliding Window Counter is fast and tiny—two integers per client. In production across multiple API gateways, I would move the counter into **Redis** and execute the check-and-increment inside an atomic **Lua script** so concurrent requests never suffer read-modify-write race conditions."*
- **Curveball Follow-Up 1 (Distributed Rate Limiting):** *"What if Redis becomes a latency bottleneck on every API call?"* Use a **local in-memory token bucket** on each gateway that syncs deltas asynchronously to Redis in small batches, trading strict instantaneous accuracy for sub-millisecond tail latency and graceful degradation.
- **Curveball Follow-Up 2 (Hot-Shard Mitigation):** *"What if a single celebrity key hits one shard on your Consistent Hash Ring?"* Combine virtual nodes with **key salting** (append a random shard suffix `0..K-1` for read-heavy hot keys) or **Consistent Hashing with Bounded Loads**, which walks clockwise to the next node once a shard hits `1.25x` average cluster load.

---

## 6. Exact vs. Probabilistic & Block-Based Comparison Matrix

Use this table during interviews to justify *why* you picked a specialized structure over a standard library collection.

| Problem Domain | Exact Baseline | Alternative (Week 18) | Time / Op | Memory Trade-Off | Key Limitation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Subset Sum (`N = 40`)** | Brute force `O(2^N)` | Meet-in-the-Middle | `O(N * 2^(N/2))` | `O(2^(N/2))` RAM | Breaks down past `N ~ 46` |
| **Range Sum + Updates** | Prefix Sum (`O(N)` update) / Segment Tree (`O(log N)`) | Sqrt Decomposition | `O(1)` update, `O(sqrt(N))` query | `O(N)` RAM | Slower than Segment Tree for simple merges |
| **Offline Distinct in `[L, R]`** | Scan per query `O(N * Q)` | Mo's Algorithm | `O((N+Q) * sqrt(N))` | `O(N + Q)` RAM | Must know all queries upfront (offline) |
| **Tree Path Queries + Updates** | Naive LCA walk `O(N)` | HLD + Segment Tree | `O(log^2 N)` query, `O(log N)` update | `O(N)` RAM | Higher implementation complexity than Euler tour |
| **Set Membership (1B keys)** | `set` (tens of GB) | Bloom Filter | `O(k)` | `~10 bits/key` (`p=1%`) | False positives possible; no deletes |
| **Key Frequency (Stream)** | `dict` (unbounded) | Count-Min Sketch | `O(depth)` | `O(depth * width)` fixed | Overestimates on hash collisions |
| **Unique Cardinality (1B)** | `set` (tens of GB) | HyperLogLog | `O(1)` | `1–16 KB` fixed | ~0.8%–3.2% estimation error |
| **Distributed Key Routing** | `hash(k) % N` | Consistent Hash Ring | `O(log(N * V))` | `O(N * V)` metadata | Hot keys still need salting / bounded loads |
| **API Rate Limiting** | Sliding Window Log | Sliding Window Counter | `O(1)` | `O(clients)` (2 ints/user) | Slight approximation across window boundary |

---

## 7. Runnable Verification Suite (`assert` Checks)

Run this script directly with `python3` (or `py`) to verify all five Week 18 implementations end to end.

```python
def run_week_18_verifications() -> None:
    # 1. Meet-in-the-Middle
    assert closest_subsequence_sum([5, -7, 3, 5], 6) == 0
    assert closest_subsequence_sum([7, -9, 15, -2], -5) == 1
    assert closest_subsequence_sum([], 10) == 10
    assert closest_subsequence_sum_two_pointer([5, -7, 3, 5], 6) == 0
    assert closest_subsequence_sum_two_pointer([1, 2, 3], -7) == 7
    assert has_exact_subset_sum([10, -3, 4, 8], 5) is True
    assert has_exact_subset_sum([10, 20, 30], 5) is False

    # 2. Sqrt Decomposition & Mo's Algorithm (N=10, non-perfect square)
    sample = [2, 1, 3, 4, 5, 2, 6, 1, 3, 7]
    sd = SqrtDecomposition(sample)
    assert sd.range_sum(1, 9) == sum(sample[1:10])
    assert sd.range_sum(0, 0) == 2
    assert sd.range_sum(3, 4) == 9  # Same block
    sd.update(9, 10)  # Partial trailing block update
    assert sd.range_sum(1, 9) == sum(sample[1:9]) + 10

    mo_arr = [1, 2, 1, 3, 4, 2, 1, 5]
    mo_queries = [(0, 2), (1, 4), (0, 7), (3, 3)]
    assert mo_distinct_counts(mo_arr, mo_queries) == [2, 4, 5, 1]

    # 3. Heavy-Light Decomposition
    # Tree: 0-1, 0-2, 1-3, 1-4, 3-5, 2-6
    edges = [(0, 1), (0, 2), (1, 3), (1, 4), (3, 5), (2, 6)]
    node_vals = [10, 20, 30, 40, 50, 60, 70]
    hld = HeavyLightDecomposition(7, edges, node_vals, root=0)
    assert hld.query_path_sum(5, 6) == 60 + 40 + 20 + 10 + 30 + 70
    assert hld.query_path_sum(4, 5) == 50 + 20 + 40 + 60
    hld.update_node(1, 100)
    assert hld.query_path_sum(4, 5) == 50 + 100 + 40 + 60

    # 4. Probabilistic Data Structures
    bf = BloomFilter(expected_items=100, false_positive_rate=0.01)
    for word in ["alpha", "beta", "gamma", "delta"]:
        bf.add(word)
    assert all(bf.might_contain(w) for w in ["alpha", "beta", "gamma", "delta"])
    false_positives = sum(bf.might_contain(f"missing-{i}") for i in range(500))
    assert false_positives < 25  # Well within expected ~1% rate

    cms = CountMinSketch(width=256, depth=4)
    cms.add("hot-key", 15)
    cms.add("cold-key", 2)
    assert cms.estimate("hot-key") >= 15
    assert cms.estimate("cold-key") >= 2

    hll = HyperLogLog(precision=10)
    for i in range(2000):
        hll.add(f"user-{i}")
    est = hll.count()
    assert 1500 <= est <= 2500  # Generous band for probabilistic check

    # 5. Consistent Hash Ring & Sliding Window Rate Limiter
    ring = ConsistentHashRing(virtual_nodes=50)
    for node in ["shard-a", "shard-b", "shard-c"]:
        ring.add_node(node)
    before = {f"k-{i}": ring.get_node(f"k-{i}") for i in range(300)}
    ring.add_node("shard-d")
    after = {f"k-{i}": ring.get_node(f"k-{i}") for i in range(300)}
    moved = sum(before[k] != after[k] for k in before)
    assert 0 < moved < 150  # Only a fraction of keys migrate on scaling out

    limiter = SlidingWindowRateLimiter(max_requests=2, window_seconds=10.0)
    assert limiter.allow_request("u1", 0.0) is True
    assert limiter.allow_request("u1", 1.0) is True
    assert limiter.allow_request("u1", 2.0) is False  # Quota exhausted
    # At t=11.0 (1s into window 1): weighted prev = 2 * 0.9 = 1.8 < 2 -> 1 allowed, next blocked
    assert limiter.allow_request("u1", 11.0) is True
    assert limiter.allow_request("u1", 11.5) is False  # weighted prev (1.7) + cur (1) = 2.7 >= 2
    assert limiter.allow_request("u1", 22.0) is True  # weighted prev (0.8) + cur (0) < 2

    print("All Week 18 Python verifications passed!")


if __name__ == "__main__":
    run_week_18_verifications()
```

---

## 8. Practice Ladder

- **Must:** Implement Meet-in-the-Middle half-splitting from scratch without peaking; derive why `block_size = isqrt(N)` minimizes `B + N / B`; trace Mo's serpentine ordering on 4 overlapping queries; explain why crossing a light edge at least doubles subtree size in HLD.
- **Should:** Tune Bloom Filter false-positive rates (`p = 0.05` vs `0.001`) and observe memory scaling; swap `ConsistentHashRing` to use batch sorting on startup; add a **Counting Bloom Filter** supporting deletion.
- **Optional:** Extend `HeavyLightDecomposition` to support edge-weighted queries and subtree range updates via lazy propagation; benchmark `SlidingWindowRateLimiter` against a fixed-window limiter under a bursty workload.

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
