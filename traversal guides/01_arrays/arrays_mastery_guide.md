# 01. Arrays Traversal Mastery Guide

Arrays are the foundation of almost every coding interview, yet most candidates struggle not because they forget syntax, but because they lose track of what their indices actually represent. When you shift from memorizing loops to managing state—knowing what region you have already processed, what region remains unknown, and what guarantee holds at every step—seemingly tricky array problems become predictable.

In this guide, we will walk through six progressive levels of array traversal. For each level, you will learn the physical intuition behind the pattern, how to evolve from a naive brute-force approach to the optimal solution, what to say out loud to your interviewer, and how to write clean, guarded code in both C# and Python.

## Summary Table

| Level | Mental Model | Pointer State | Drill Problems |
|-------|--------------|---------------|----------------|
| **0-3: Boundaries & Index Arithmetic** | The index is a mathematical construct representing position, distance, and boundaries. | Single pointer, bounded by `0` and `N - 1`. | [LeetCode 189: Rotate Array], [LeetCode 344: Reverse String], [LeetCode 566: Reshape the Matrix] |
| **4: Multi-Pointer** | Pointers represent a specific relationship (converging, same direction) spanning an active region. | `L` and `R` pointers, independent or moving towards each other. | [LeetCode 167: Two Sum II - Input Array Is Sorted], [LeetCode 11: Container With Most Water], [LeetCode 88: Merge Sorted Array] |
| **5: Read/Write Pointers** | Separate reading (discovery) from writing (compaction). Blind scan vs conditional commit. | `Read` pointer scans unconditionally, `Write` points to the next available valid slot. | [LeetCode 27: Remove Element], [LeetCode 283: Move Zeroes], [LeetCode 26: Remove Duplicates from Sorted Array] |
| **6: Range & Sliding Window** | Treat `[L, R]` as a unified state (the window). Maintain window validity by shrinking/expanding. | Expand `R` unconditionally, shrink `L` conditionally to restore invariant. | [LeetCode 643: Maximum Average Subarray I], [LeetCode 3: Longest Substring Without Repeating Characters], [LeetCode 76: Minimum Window Substring] |
| **7: Prefix & Suffix State** | Precompute historical state traveling left-to-right or right-to-left to reduce `O(N)` lookup to `O(1)`. | Implicit pointers building state arrays `Prefix[i]` and `Suffix[i]`. | [LeetCode 1480: Running Sum of 1d Array], [LeetCode 238: Product of Array Except Self], [LeetCode 42: Trapping Rain Water] |
| **8: Monotonic Deferral** | Do not immediately resolve an element. Defer its resolution using a stack/deque until future data arrives. | Implicit pointer iterating; Stack/Deque stores unresolved indices. | [LeetCode 739: Daily Temperatures], [LeetCode 239: Sliding Window Maximum], [LeetCode 84: Largest Rectangle in Histogram] |

### Pattern Selection Decision Tree

When you encounter an unseen array problem in an interview, use this decision flow to identify the right traversal pattern before writing code.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Q0["📦 Array Problem"] --> Q1{"Contiguous subarray<br/>or substring?"}
    Q1 -->|"Yes"| P6["🔍 Sliding Window (Level 6)"]
    Q1 -->|"No"| Q2{"In-place filter<br/>or partition?"}
    Q2 -->|"Yes"| P5["✍️ Read/Write Pointers (Level 5)"]
    Q2 -->|"No"| Q3{"Need pair/triplet,<br/>history, or next greater?"}
    Q3 -->|"Pair / Triplet"| P4["👉👈 Converging Pointers (Level 4)"]
    Q3 -->|"Prefix / Suffix"| P7["📊 Prefix & Suffix (Level 7)"]
    Q3 -->|"Next Greater"| P8["📚 Monotonic Stack (Level 8)"]

    style Q0 fill:#f3e5f5,stroke:#8e24aa,color:#4a148c
    style Q1 fill:#fff8e1,stroke:#f57f17,color:#e65100
    style Q2 fill:#fff8e1,stroke:#f57f17,color:#e65100
    style Q3 fill:#fff8e1,stroke:#f57f17,color:#e65100
    style P6 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style P5 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style P4 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style P7 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style P8 fill:#e1f5fe,stroke:#0288d1,color:#01579b
```

---

## Phase 1: Foundation & Index Fluency

### Level 0-3: Boundaries & Index Arithmetic

Before you juggle multiple pointers or stacks, you need complete fluency with how a single index behaves relative to an array's boundaries.

**Physical Analogy: Book Page Numbers & A Clock Dial**
Think of an array like a book with `N` pages numbered `0` through `N - 1`. If you open the book to page `i` from the front, the matching mirrored page from the back is always `N - 1 - i`. Now imagine wrapping those pages around a 12-hour clock dial: if you step forward `k` hours past the end of the dial, the modulo operator `(i + k) % N` seamlessly brings you back around to the beginning without ever falling off the edge.

**Naive Baseline -> Bottleneck -> Pattern Pivot:**
- **Naive Baseline:** To rotate an array by `k` steps, you could shift every element one position to the right, repeating that `N`-element shift `k` times (`O(N * k)` time). Similarly, to reverse an array, you might allocate a second array and copy elements backward (`O(N)` extra space).
- **Bottleneck:** Repeated single-step shifts redo the same work over and over, especially when `k` is large or exceeds `N`.
- **Pattern Pivot & Why It Works:** By normalizing `k %= N` and computing each element's final destination directly with `(i + k) % N`, every element moves straight to its target slot in a single pass. For reversal, iterating only to `N / 2` and swapping `i` with `N - 1 - i` touches each pair exactly once—if you kept going past the midpoint, you would swap every pair a second time and undo your own work.

**Index Mathematical Relationships:**

| Concept | Formula / Pattern | Mental Model |
|---------|-------------------|--------------|
| **Distance (Inclusive)** | `R - L + 1` | Number of elements including both bounds. |
| **Middle Element** | `L + (R - L) / 2` | Prevents integer overflow in large arrays. |
| **Circular Next** | `(i + k) % n` | Wrap around to the beginning seamlessly. |
| **Mirrored Index** | `n - 1 - i` | Symmetric opposite (e.g., for reversing). |
| **2D to 1D Mapping** | `row * cols + col` | Flatten a matrix into a single array. |

**Trace / Dry-Run: Circular Rotation (`nums = [1, 2, 3, 4, 5]`, `k = 2`, `n = 5`)**

1. **Step 1:** Guard `n == 0` (false, `n = 5`) and normalize `k = 2 % 5 = 2`.
2. **Step 2:** Map each index `i` to `(i + 2) % 5` in the temporary buffer `res`.
3. **Step 3:** Copy `res` back into `nums`.

| `i` | `nums[i]` | Target `(i + 2) % 5` | `res` Snapshot |
|-----|-----------|----------------------|----------------|
| `0` | `1` | `2` | `[_, _, 1, _, _]` |
| `1` | `2` | `3` | `[_, _, 1, 2, _]` |
| `2` | `3` | `4` | `[_, _, 1, 2, 3]` |
| `3` | `4` | `0` | `[4, _, 1, 2, 3]` |
| `4` | `5` | `1` | `[4, 5, 1, 2, 3]` |

**Explicit Complexity:**
- **Reverse String:** Time `O(N)` (swaps `N / 2` pairs), Auxiliary Space `O(1)` (in-place swaps), Output Space `O(1)` (mutates input).
- **Rotate Array (Buffered):** Time `O(N)` (two linear passes), Auxiliary Space `O(N)` (temporary `res` array; we will optimize this to `O(1)` in Level 5), Output Space `O(1)` (mutates input).

> [!TIP]
> **What to Say Out Loud:** "Before writing the loop, I will guard against an empty array so `k % n` never divides by zero, and I will normalize `k` modulo `n` so rotations larger than the array length collapse into a single pass."

### ⚠️ Gotchas & Pitfalls
- **Empty input crashes:** Calling `k %= n` when `n == 0` throws `DivideByZeroException` (C#) or `ZeroDivisionError` (Python). Always guard `n == 0` first.
- **Integer overflow:** Computing `(L + R) / 2` can overflow in fixed-width integer languages when `L` and `R` are large. Use `L + (R - L) / 2`.
- **Off-by-one errors:** Forgetting that the last valid index is `N - 1`, or looping past `N / 2` during an in-place mirror swap.

**Edge-Case Dry Runs:**
- **Empty `[]`:** Guard returns immediately; no division by zero and no out-of-bounds access.
- **Single element `[42]`:** `n = 1`, `n // 2 = 0` (no swaps in `reverse_string`), and `k % 1 = 0` (no-op in `Rotate`).
- **Duplicates / `k >= n`:** `[1, 1, 2]` with `k = 5` normalizes to `k = 5 % 3 = 2`, producing `[1, 2, 1]` cleanly.

**Code Snippets:**

Problem 1: Reverse an array of characters in-place using mirrored index mapping ([LeetCode 344: Reverse String]).

```csharp
// C#: Reversing a character array using mirrored indices
public void ReverseString(char[] s) {
    // 1. Guard against null or trivial inputs (0 or 1 char needs no swaps)
    if (s == null || s.Length <= 1) return;

    int n = s.Length;
    // 2. Iterate only up to the midpoint so we never swap the same pair twice
    for (int i = 0; i < n / 2; i++) {
        // 3. Calculate the symmetric mirror index from the right boundary
        int mirror = n - 1 - i;
        // 4. Swap in-place using tuple deconstruction
        (s[i], s[mirror]) = (s[mirror], s[i]);
    }
}
```

```python
# Python: Reversing an array using mirrored index
def reverse_string(s: list[str]) -> None:
    n = len(s)
    # 1. Trivial inputs (0 or 1 element) are already reversed
    if n <= 1:
        return

    # 2. Iterate up to the middle element to avoid double-swapping
    for i in range(n // 2):
        # 3. Calculate the mirrored index from the right boundary
        mirror = n - 1 - i
        # 4. Swap the current element with its mirror counterpart
        s[i], s[mirror] = s[mirror], s[i]
```

Problem 2: Rotate an array to the right by `k` steps using circular index arithmetic ([LeetCode 189: Rotate Array]).

```csharp
// C#: Circular index rotation with empty-array guard
public void Rotate(int[] nums, int k) {
    // 1. Guard against empty input before modulo to prevent DivideByZeroException
    if (nums == null || nums.Length == 0) return;

    int n = nums.Length;
    // 2. Normalize k (handles k >= n and avoids negative remainder)
    k = ((k % n) + n) % n;
    if (k == 0) return;

    // 3. Place each element directly at its wrapped target index
    int[] res = new int[n];
    for (int i = 0; i < n; i++) {
        res[(i + k) % n] = nums[i];
    }

    // 4. Copy the rotated buffer back into the original array
    for (int i = 0; i < n; i++) {
        nums[i] = res[i];
    }
}
```

```python
# Python: Circular index rotation with empty-array guard
def rotate(nums: list[int], k: int) -> None:
    n = len(nums)
    # 1. Guard against empty input before modulo to prevent ZeroDivisionError
    if n == 0:
        return

    # 2. Normalize k so rotations larger than n collapse into [0, n - 1]
    k %= n
    if k == 0:
        return

    # 3. Compute each element's wrapped destination in a temporary buffer
    res = [0] * n
    for i in range(n):
        res[(i + k) % n] = nums[i]

    # 4. Copy back in-place so the caller's list reference reflects the rotation
    nums[:] = res
```

**Drill Problems:**
- **Easy**: [LeetCode 344: Reverse String] - Use mirrored indices (`i` and `n - 1 - i`).
- **Easy**: [LeetCode 566: Reshape the Matrix] - Map 2D coordinates to 1D, then back to new 2D.
- **Medium**: [LeetCode 189: Rotate Array] - Use circular index math to place items.

---

## Phase 2: Pointer Relationships & State

### Level 4: Multi-Pointer

When a problem asks you to compare pairs or triplets, two pointers let you coordinate two positions at once—most often converging from opposite ends of an array toward the middle.

**Physical Analogy: Calipers Closing Inward**
Imagine holding a pair of sliding calipers at the far left and far right ends of a sorted row of numbered blocks. Every time you measure the outer pair and find the sum is too large, you know the rightmost block is too big to pair with *anything* in the remaining range, so you slide the right caliper inward by one notch. You never have to look back at discarded blocks.

**Naive Baseline -> Bottleneck -> Pattern Pivot:**
- **Naive Baseline:** Check every pair `(i, j)` with nested loops (`O(N^2)` time, `O(1)` auxiliary space). For 3Sum, three nested loops take `O(N^3)` time.
- **Bottleneck:** Nested loops test combinations that we already know cannot work (for example, pairing a large number with even larger numbers when the sum is already over target).
- **Pattern Pivot & Why It Works:**
  - **In Two Sum II (Sorted):** Because the array is sorted, if `numbers[L] + numbers[R] > target`, then `numbers[R]` paired with *any* element to the right of `L` will also exceed `target`. Therefore, `R` can be safely discarded forever (`R--`). Symmetrically, if the sum is too small, `L` can never reach `target` with any element to the left of `R`, so `L++`.
  - **In Container With Most Water:** The water height is capped by `min(height[L], height[R])` and the width is `R - L`. Any inward move shrinks the width by `1`. If you move the *taller* line inward, the height can never exceed the shorter line you left behind, so the area is guaranteed to shrink or stay worse. Moving the *shorter* line is the only way you might discover a taller boundary that compensates for the lost width—meaning it is mathematically safe to discard the shorter line.

**Converging Pointers Trace (Two Sum Sorted, Target = `9` on `[2, 7, 11, 15]`)**

| Step | `L` / `R` Positions | Sum vs Target | Action / Invariant |
|------|---------------------|---------------|--------------------|
| **Initial** | `L=0` (`2`), `R=3` (`15`) | `2 + 15 = 17` (`> 9`) | Sum too large. Discard `R=3`, decrement `R`. |
| **Step 1** | `L=0` (`2`), `R=2` (`11`) | `2 + 11 = 13` (`> 9`) | Sum too large. Discard `R=2`, decrement `R`. |
| **Step 2** | `L=0` (`2`), `R=1` (`7`) | `2 + 7 = 9` (`== 9`) | Target found. Return 1-based `[1, 2]`. |

**Explicit Complexity:**
- **Two Sum II & Container With Most Water:** Time `O(N)` (each step moves `L` or `R` inward, at most `N` steps total), Auxiliary Space `O(1)`, Output Space `O(1)`.
- **3Sum:** Time `O(N^2)` (`O(N log N)` sort + `O(N)` outer loop times `O(N)` two-pointer inner scan), Auxiliary Space `O(1)` to `O(N)` depending on the language's sorting implementation, Output Space `O(K)` for `K` unique triplets.

> [!TIP]
> **What to Say Out Loud:** "Instead of checking all `O(N^2)` pairs, I can place pointers at both ends and shrink the window from the side that is guaranteed not to lose the optimal answer—either because the array is sorted, or because the shorter wall limits the container height."

### ⚠️ Gotchas & Pitfalls
- **Stagnant pointers:** Forgetting to move `L` or `R` inside a branch causes an infinite loop.
- **Pointer crossover:** Using `while L <= R` when pairs must be distinct (`L < R`) lets a single element pair with itself.
- **Missing deduplication in 3Sum:** Skipping duplicates only on `i` is not enough—you must also skip duplicate `L` and `R` values after finding a valid triplet.

**Edge-Case Dry Runs:**
- **Empty `[]` or single element `[5]`:** `L = 0, R = n - 1` means `L < R` is immediately false; returns `[]` or `0` safely.
- **Duplicates `[3, 3]` with target `6`:** `L = 0, R = 1`, `3 + 3 == 6`, returns `[1, 2]` without crossing.
- **All equal `[0, 0, 0, 0]` in 3Sum:** First triplet `[0, 0, 0]` is recorded, duplicate-skipping loops advance `L` and `R` past all remaining `0`s, and outer `i` skips `nums[1] == nums[0]`, returning `[[0, 0, 0]]`.

**Code Snippets:**

Problem 1: Find two numbers in a sorted array that add up to a target ([LeetCode 167: Two Sum II - Input Array Is Sorted]).

```csharp
// C#: Two Sum II (Converging Pointers)
public int[] TwoSum(int[] numbers, int target) {
    // 1. Guard against inputs with fewer than 2 elements
    if (numbers == null || numbers.Length < 2) return Array.Empty<int>();

    int l = 0, r = numbers.Length - 1;
    // 2. Keep pointers strictly separate so we never pair an element with itself
    while (l < r) {
        int curr = numbers[l] + numbers[r];
        if (curr == target) {
            // 3. Problem specifies 1-based indices
            return new int[] { l + 1, r + 1 };
        }
        // 4. Sorted property lets us safely discard one boundary per step
        if (curr > target) r--;
        else l++;
    }
    return Array.Empty<int>();
}
```

```python
# Python: Two Sum II (Converging Pointers)
def twoSum(numbers: list[int], target: int) -> list[int]:
    # 1. Guard against inputs with fewer than 2 elements
    if len(numbers) < 2:
        return []

    l, r = 0, len(numbers) - 1
    # 2. Loop while pointers form a valid pair (l < r)
    while l < r:
        curr = numbers[l] + numbers[r]
        if curr == target:
            # 3. Target found; return 1-based indices
            return [l + 1, r + 1]
        elif curr > target:
            # 4. Sum too large; discard the right boundary
            r -= 1
        else:
            # 5. Sum too small; discard the left boundary
            l += 1
    return []
```

Problem 2: Find two vertical lines that together with the x-axis hold the maximum amount of water ([LeetCode 11: Container With Most Water]).

```csharp
// C#: Container With Most Water
public int MaxArea(int[] height) {
    // 1. Need at least two walls to form a container
    if (height == null || height.Length < 2) return 0;

    int l = 0, r = height.Length - 1;
    int maxArea = 0;

    while (l < r) {
        // 2. Water level is capped by the shorter of the two walls
        int h = Math.Min(height[l], height[r]);
        maxArea = Math.Max(maxArea, h * (r - l));

        // 3. Move the shorter wall inward; moving the taller wall can only shrink area
        if (height[l] < height[r]) l++;
        else r--;
    }
    return maxArea;
}
```

```python
# Python: Container With Most Water
def max_area(height: list[int]) -> int:
    # 1. Need at least two walls to form a container
    if len(height) < 2:
        return 0

    l, r = 0, len(height) - 1
    best = 0

    while l < r:
        # 2. Water level is capped by the shorter of the two walls
        h = min(height[l], height[r])
        best = max(best, h * (r - l))

        # 3. Discard the shorter wall because width is shrinking and height cannot improve otherwise
        if height[l] < height[r]:
            l += 1
        else:
            r -= 1
    return best
```

Problem 3: Find all unique triplets in the array whose sum is zero ([LeetCode 15: 3Sum]).

```csharp
// C#: 3Sum with Deduplication [LeetCode 15]
public IList<IList<int>> ThreeSum(int[] nums) {
    var res = new List<IList<int>>();
    if (nums == null || nums.Length < 3) return res;

    Array.Sort(nums);
    int n = nums.Length;

    // 1. Fix the first element of the triplet
    for (int i = 0; i < n - 2; i++) {
        // 2. Skip duplicate fixed elements so we don't emit identical triplets
        if (i > 0 && nums[i] == nums[i - 1]) continue;

        // 3. Converge two pointers on the remaining sorted subarray
        int l = i + 1, r = n - 1;
        while (l < r) {
            int total = nums[i] + nums[l] + nums[r];
            if (total == 0) {
                res.Add(new List<int> { nums[i], nums[l], nums[r] });
                // 4. Advance past duplicate left and right values
                while (l < r && nums[l] == nums[l + 1]) l++;
                while (l < r && nums[r] == nums[r - 1]) r--;
                l++;
                r--;
            } else if (total < 0) {
                l++;
            } else {
                r--;
            }
        }
    }
    return res;
}
```

```python
# Python: 3Sum with Deduplication [LeetCode 15]
def threeSum(nums: list[int]) -> list[list[int]]:
    if len(nums) < 3:
        return []

    nums.sort()
    res = []
    n = len(nums)

    # 1. Fix the first element of the triplet
    for i in range(n - 2):
        # 2. Skip duplicate fixed elements
        if i > 0 and nums[i] == nums[i - 1]:
            continue

        # 3. Converge two pointers on the remaining sorted subarray
        l, r = i + 1, n - 1
        while l < r:
            total = nums[i] + nums[l] + nums[r]
            if total == 0:
                res.append([nums[i], nums[l], nums[r]])
                # 4. Skip duplicate left and right values
                while l < r and nums[l] == nums[l + 1]:
                    l += 1
                while l < r and nums[r] == nums[r - 1]:
                    r -= 1
                l += 1
                r -= 1
            elif total < 0:
                l += 1
            else:
                r -= 1

    return res
```

**Drill Problems:**
- **Easy**: [LeetCode 88: Merge Sorted Array] - Independent: Compare ends, write from right to left.
- **Medium**: [LeetCode 15: 3Sum] - Converging: Fix outer element and converge with inner deduplication.
- **Medium**: [LeetCode 167: Two Sum II - Input Array Is Sorted] - Converging: Narrow search space based on sum.
- **Medium**: [LeetCode 11: Container With Most Water] - Converging: Move pointer pointing to shorter line.

---

### Level 5: Read/Write Pointers

When you need to filter, compact, or partition an array in-place without allocating extra memory, separate *discovery* from *commitment* by giving each job its own pointer.

**Physical Analogy: Conveyor Belt Inspector & Packer**
Imagine an assembly line with two workers. The **Inspector (`read`)** walks down the belt looking at every single item, one by one. Whenever the Inspector spots a good item, they hand it to the **Packer (`write`)**, who places it in the next clean box at the front of the belt and takes one step forward. Because the Packer never moves faster than the Inspector, they never overwrite an item the Inspector hasn't checked yet.

**Naive Baseline -> Bottleneck -> Pattern Pivot:**
- **Naive Baseline:** Allocate a new array, append every valid element, and copy it back (`O(N)` extra space)—or delete unwanted elements in-place by shifting the tail left each time (`O(N^2)` time).
- **Bottleneck:** Shifting elements on every removal repeats work, while allocating a new array violates `O(1)` space constraints.
- **Pattern Pivot & Why It Works:** Because `write <= read` is always true, `nums[write]` is guaranteed to hold either an already-processed element or the exact element `read` is currently inspecting. In 3-way partitioning (`SortColors`), we extend this with a third boundary `gt` from the right; note that when we swap `nums[i]` with `nums[gt]`, we do *not* advance `i` because the value arriving from `gt` has never been inspected yet.

**Read/Write State Flow (Move Zeroes on `[0, 1, 0, 3]`)**

| Step | `read` Ptr (Val) | `write` Ptr | Array State | Rule Applied |
|------|------------------|-------------|-------------|--------------|
| **Initial** | `0` (`0`) | `0` | `[0, 1, 0, 3]` | Value is `0`. `read` advances, `write` waits. |
| **Step 1** | `1` (`1`) | `0` | `[1, 0, 0, 3]` | Non-zero! Swap `nums[0]` & `nums[1]`, `write` -> `1`. |
| **Step 2** | `2` (`0`) | `1` | `[1, 0, 0, 3]` | Value is `0`. `read` advances, `write` waits. |
| **Step 3** | `3` (`3`) | `1` | `[1, 3, 0, 0]` | Non-zero! Swap `nums[1]` & `nums[3]`, `write` -> `2`. |

**Explicit Complexity:**
- **Move Zeroes / Remove Element / Sort Colors / Triple-Reversal Rotate:** Time `O(N)` (single linear pass, or two linear touches per element in triple-reversal), Auxiliary Space `O(1)` (in-place swaps only), Output Space `O(1)` (mutates input).

> [!TIP]
> **What to Say Out Loud:** "To filter or compact in-place in `O(1)` space, I'll separate scanning from writing: my `read` pointer checks every element once, and my `write` pointer marks the end of the clean prefix so `write <= read` always holds."

### ⚠️ Gotchas & Pitfalls
- **Overwriting unread data:** Always ensure `write` only advances when a valid element is committed, keeping `write <= read`.
- **Advancing `i` after swapping with `gt` in `SortColors`:** The element swapped from `gt` is unexplored—if you increment `i`, you skip checking it.
- **Empty array in `Rotate`:** Just like in Level 0-3, guard `n == 0` before computing `k %= n`.

**Edge-Case Dry Runs:**
- **Empty `[]`:** Loops `0..n-1` do not execute; `MoveZeroes` / `SortColors` / `Rotate` return safely and `RemoveElement` returns `0`.
- **Single element `[0]`:** `MoveZeroes` leaves `[0]` untouched; `RemoveElement([0], 0)` returns `0`; `RemoveElement([5], 0)` writes `5` at `0` and returns `1`.
- **All matching / all zeros `[0, 0, 0]`:** `write` stays at `0`, `read` finishes at `3`, array remains `[0, 0, 0]`.

**Code Snippets:**

Problem 1: Move all zeroes to the end while keeping the relative order of non-zero elements ([LeetCode 283: Move Zeroes]).

```csharp
// C#: Move Zeroes (Read/Write Pointers)
public void MoveZeroes(int[] nums) {
    if (nums == null || nums.Length <= 1) return;

    // 1. Write pointer marks the end of the compacted non-zero prefix
    int write = 0;
    // 2. Read pointer scans every element unconditionally
    for (int read = 0; read < nums.Length; read++) {
        if (nums[read] != 0) {
            // 3. Avoid unnecessary self-swaps when write == read
            if (write != read) {
                (nums[write], nums[read]) = (nums[read], nums[write]);
            }
            write++;
        }
    }
}
```

```python
# Python: Move Zeroes (Read/Write Pointers)
def moveZeroes(nums: list[int]) -> None:
    if len(nums) <= 1:
        return

    # 1. Initialize write pointer to track the boundary of valid elements
    write = 0
    # 2. Use read pointer to blindly scan the entire array
    for read in range(len(nums)):
        if nums[read] != 0:
            # 3. Swap to compact the valid element and advance write pointer
            if write != read:
                nums[write], nums[read] = nums[read], nums[write]
            write += 1
```

Problem 2: Remove all occurrences of `val` in-place and return the new length ([LeetCode 27: Remove Element]).

```csharp
// C#: Remove Element (Read/Write Pointers)
public int RemoveElement(int[] nums, int val) {
    if (nums == null || nums.Length == 0) return 0;

    // 1. Write pointer indicates the next available safe slot
    int write = 0;
    // 2. Read pointer evaluates every element unconditionally
    for (int read = 0; read < nums.Length; read++) {
        if (nums[read] != val) {
            // 3. Commit the valid value to the write slot and advance write
            nums[write++] = nums[read];
        }
    }
    // 4. Write pointer equals the length of the compacted valid prefix
    return write;
}
```

```python
# Python: Remove Element (Read/Write Pointers)
def remove_element(nums: list[int], val: int) -> int:
    if not nums:
        return 0

    # 1. Write pointer indicates the next available safe slot
    write = 0
    # 2. Read pointer evaluates every element unconditionally
    for read in range(len(nums)):
        if nums[read] != val:
            # 3. Commit the valid value and advance write
            nums[write] = nums[read]
            write += 1
    # 4. Write pointer equals the new compacted length
    return write
```

Problem 3: Sort an array with `0`s, `1`s, and `2`s in-place in one pass ([LeetCode 75: Sort Colors]).

```csharp
// C#: Sort Colors (Dutch National Flag) [LeetCode 75]
public void SortColors(int[] nums) {
    if (nums == null || nums.Length <= 1) return;

    int lt = 0, i = 0, gt = nums.Length - 1;
    while (i <= gt) {
        if (nums[i] == 0) {
            (nums[lt], nums[i]) = (nums[i], nums[lt]);
            lt++;
            i++;
        } else if (nums[i] == 2) {
            (nums[i], nums[gt]) = (nums[gt], nums[i]);
            gt--; // Do not advance i; re-evaluate the swapped element from gt
        } else {
            i++;
        }
    }
}
```

```python
# Python: Sort Colors (Dutch National Flag) [LeetCode 75]
def sortColors(nums: list[int]) -> None:
    if len(nums) <= 1:
        return

    # Regions: [0..lt-1] are 0s, [lt..i-1] are 1s, [i..gt] unexplored, [gt+1..n-1] are 2s
    lt, i, gt = 0, 0, len(nums) - 1
    while i <= gt:
        if nums[i] == 0:
            nums[lt], nums[i] = nums[i], nums[lt]
            lt += 1
            i += 1
        elif nums[i] == 2:
            nums[i], nums[gt] = nums[gt], nums[i]
            gt -= 1  # Do not advance i; re-evaluate the swapped element from gt
        else:
            i += 1
```

Problem 4: Rotate an array to the right by `k` steps in-place with `O(1)` extra space ([LeetCode 189: Rotate Array]).

```csharp
// C#: Rotate Array (Triple Reversal) [LeetCode 189]
public void RotateInPlace(int[] nums, int k) {
    // 1. Guard against empty input before modulo to prevent DivideByZeroException
    if (nums == null || nums.Length == 0) return;

    int n = nums.Length;
    k = ((k % n) + n) % n;
    if (k == 0) return;

    void Reverse(int l, int r) {
        while (l < r) {
            (nums[l], nums[r]) = (nums[r], nums[l]);
            l++;
            r--;
        }
    }

    // 2. Reverse entire array, then first k elements, then remaining n - k elements
    Reverse(0, n - 1);
    Reverse(0, k - 1);
    Reverse(k, n - 1);
}
```

```python
# Python: Rotate Array (Triple Reversal) [LeetCode 189]
def rotate_in_place(nums: list[int], k: int) -> None:
    n = len(nums)
    # 1. Guard against empty input before modulo to prevent ZeroDivisionError
    if n == 0:
        return

    k %= n
    if k == 0:
        return

    def reverse(l: int, r: int) -> None:
        while l < r:
            nums[l], nums[r] = nums[r], nums[l]
            l += 1
            r -= 1

    # 2. Reverse the entire array, then first k elements, then remaining n - k elements
    reverse(0, n - 1)
    reverse(0, k - 1)
    reverse(k, n - 1)
```

**Drill Problems:**
- **Easy**: [LeetCode 27: Remove Element] - `W` tracks length of valid prefix.
- **Easy**: [LeetCode 283: Move Zeroes] - `W` tracks non-zero compact prefix.
- **Easy**: [LeetCode 26: Remove Duplicates from Sorted Array] - Compare `R` with `R - 1`; write only unique.
- **Medium**: [LeetCode 75: Sort Colors] - Dutch National Flag 3-way partition.
- **Medium**: [LeetCode 189: Rotate Array] - In-place 3-reversal algorithm.

---

### Level 6: Range & Sliding Window

When a problem asks for the longest, shortest, or maximum-sum *contiguous* subarray or substring, you don't need to recompute every window from scratch. Treat `[L, R]` as a single live state.

**Physical Analogy: An Adjustable Picture Frame (or a Caterpillar)**
Imagine sliding an adjustable picture frame across a mural. To see what is next, you stretch the right edge `R` forward by one step. Whenever the frame captures something forbidden (like a duplicate letter or a sum that is too high), you pull the left edge `L` forward until the picture inside the frame is valid again. Neither edge ever moves backward.

**Naive Baseline -> Bottleneck -> Pattern Pivot:**
- **Naive Baseline:** Generate every contiguous subarray `[i, j]` and scan it to check validity or compute its sum (`O(N^2)` or `O(N^3)` time).
- **Bottleneck:** Adjacent windows share `N - 1` overlapping elements; recomputing the entire window from scratch wastes `O(N)` work per step.
- **Pattern Pivot & Why It Works:** Updating the window incrementally—adding `nums[R]` as `R` expands and removing `nums[L]` as `L` shrinks—turns each transition into `O(1)` work. Even though there is a `while` loop inside the `for` loop in a variable window, `L` can only move forward and never exceeds `R`. Each element enters the window once (at `R`) and leaves at most once (at `L`), guaranteeing `O(N)` total time.

**Variable Window Trace (Longest Subarray Sum `<= 5` on `[2, 1, 3, 2]`)**

| Step | Window `[L, R]` | Values | Current Sum | Action / Invariant Check |
|------|-----------------|--------|-------------|--------------------------|
| **Initial** | `[0, 0]` | `2` | `2` (`<= 5`) | Valid. Record length `1`. Expand `R`. |
| **Step 1** | `[0, 1]` | `2, 1` | `3` (`<= 5`) | Valid. Record length `2`. Expand `R`. |
| **Step 2** | `[0, 2]` | `2, 1, 3` | `6` (`> 5`) | Invalid! Shrink `L++` (remove `2`, sum becomes `4`). |
| **Step 3** | `[1, 2]` | `1, 3` | `4` (`<= 5`) | Valid again. Record length `2`. Expand `R`. |

**Explicit Complexity:**
- **Longest Substring Without Repeating Characters:** Time `O(N)` (each character added once and removed at most once), Auxiliary Space `O(min(N, AlphabetSize))` (for the `HashSet`/`set`), Output Space `O(1)`.
- **Maximum Average Subarray I (Fixed Window):** Time `O(N)` (single pass), Auxiliary Space `O(1)`, Output Space `O(1)`.

> [!TIP]
> **What to Say Out Loud:** "Because we need a contiguous subarray and the window condition is monotonic as we expand, I can maintain a sliding window `[L, R]`. Each element enters at `R` and leaves at `L` at most once, keeping the total runtime `O(N)`."

### ⚠️ Gotchas & Pitfalls
- **Shrinking past `R`:** Always update the state and increment `L` inside `while (invalid)` carefully so `L` stays `<= R + 1`.
- **State mismatch:** Forgetting to remove `s[L]` or `nums[L]` from your window set/sum *before* incrementing `L`.
- **Fixed window boundary guard:** In `FindMaxAverage`, guard against `nums.Length == 0`, `k <= 0`, or `k > nums.Length` before indexing `nums[0..k-1]`.

**Edge-Case Dry Runs:**
- **Empty `""` / `[]`:** `lengthOfLongestSubstring("")` returns `0`; `FindMaxAverage([], k)` returns `0.0` via guard.
- **Single element `"a"` / `[5], k = 1`:** `lengthOfLongestSubstring("a")` adds `'a'`, `r - l + 1 = 1`, returns `1`; `FindMaxAverage([5], 1)` returns `5.0`.
- **All duplicates `"bbbb"`:** Every new `'b'` triggers `while` to remove the previous `'b'` and advance `l`, keeping window size `1`.

**Code Snippets:**

Problem 1: Find the length of the longest contiguous substring without repeating characters ([LeetCode 3: Longest Substring Without Repeating Characters]).

```csharp
// C#: Longest Substring Without Repeating Characters
public int LengthOfLongestSubstring(string s) {
    if (string.IsNullOrEmpty(s)) return 0;

    // 1. Track characters currently inside the active window [l, r]
    var charSet = new HashSet<char>();
    int l = 0, maxLen = 0;

    // 2. Expand the window unconditionally by moving r
    for (int r = 0; r < s.Length; r++) {
        // 3. Invariant violated: duplicate found. Shrink l until valid again
        while (charSet.Contains(s[r])) {
            charSet.Remove(s[l]);
            l++;
        }
        // 4. Add the new character and record the valid window length
        charSet.Add(s[r]);
        maxLen = Math.Max(maxLen, r - l + 1);
    }
    return maxLen;
}
```

```python
# Python: Longest Substring Without Repeating Characters
def lengthOfLongestSubstring(s: str) -> int:
    if not s:
        return 0

    # 1. Maintain a set to track characters in the current window
    char_set = set()
    l = 0
    max_len = 0

    # 2. Expand the window unconditionally by moving the right boundary
    for r in range(len(s)):
        # 3. Invariant violated: duplicate character found. Shrink left boundary until valid
        while s[r] in char_set:
            char_set.remove(s[l])
            l += 1
        # 4. Invariant restored: safely add new character to the window
        char_set.add(s[r])
        max_len = max(max_len, r - l + 1)
    return max_len
```

Problem 2: Find a contiguous subarray of fixed length `k` that has the maximum average value ([LeetCode 643: Maximum Average Subarray I]).

```csharp
// C#: Maximum Average Subarray I (Fixed Window)
public double FindMaxAverage(int[] nums, int k) {
    // 1. Guard against empty arrays or invalid window sizes
    if (nums == null || nums.Length == 0 || k <= 0 || k > nums.Length) return 0.0;

    // 2. Build the initial window sum for the first k elements
    int sum = 0;
    for (int i = 0; i < k; i++) sum += nums[i];

    int maxSum = sum;
    // 3. Slide the fixed-size window across the rest of the array
    for (int i = k; i < nums.Length; i++) {
        // Add incoming right element, subtract outgoing left element
        sum += nums[i] - nums[i - k];
        maxSum = Math.Max(maxSum, sum);
    }
    // 4. Convert to double only at the end to preserve precision
    return (double)maxSum / k;
}
```

```python
# Python: Maximum Average Subarray I (Fixed Window)
def find_max_average(nums: list[int], k: int) -> float:
    # 1. Guard against empty arrays or invalid window sizes
    if not nums or k <= 0 or k > len(nums):
        return 0.0

    # 2. Build the initial window sum for the first k elements
    window_sum = sum(nums[:k])
    max_sum = window_sum

    # 3. Slide the fixed-size window across the rest of the array
    for i in range(k, len(nums)):
        # Add incoming right element, subtract outgoing left element
        window_sum += nums[i] - nums[i - k]
        max_sum = max(max_sum, window_sum)

    return max_sum / k
```

**Drill Problems:**
- **Easy**: [LeetCode 643: Maximum Average Subarray I] - Fixed window size `K`.
- **Medium**: [LeetCode 3: Longest Substring Without Repeating Characters] - Variable window. Shrink `L` until char is unique.
- **Hard**: [LeetCode 76: Minimum Window Substring] - Variable window. Maintain frequency map validity.

---

## Phase 3: Precomputation & Optimization

### Level 7: Prefix & Suffix State

When every index `i` needs an aggregate over everything to its left (`[0, i - 1]`) and everything to its right (`[i + 1, N - 1]`), scanning left and right for each element wastes time. Instead, precompute those cumulative states in two clean sweeps.

**Physical Analogy: Running Odometer & Mile Markers**
Imagine driving along a highway with mile markers recording your total distance from the start (`Prefix`). If you want to know the distance between milepost 3 and milepost 7, you don't re-drive the road—you subtract two odometer readings in `O(1)` time. Similarly, doing one pass from the start and one pass from the destination gives every milepost instant knowledge of both directions.

**Naive Baseline -> Bottleneck -> Pattern Pivot:**
- **Naive Baseline:** For each index `i`, loop over `0..i-1` and `i+1..N-1` to multiply all other elements (`O(N^2)` time).
- **Bottleneck:** Adjacent indices share almost the exact same prefix and suffix elements, so recalculating them from scratch repeats `O(N)` work per index.
- **Pattern Pivot & Why It Works:** Splitting the problem into independent **Prefix** (left-to-right) and **Suffix** (right-to-left) passes lets each element build on the previous one in `O(1)` time. In `ProductExceptSelf`, this also completely avoids dividing by `nums[i]`, which would crash whenever the array contains a `0`.

**Prefix/Suffix Product Flow (Array: `[1, 2, 3, 4]`)**

| Index | Value | `Prefix[i]` (Left) | `Suffix[i]` (Right) | Result (`Prefix * Suffix`) |
|-------|-------|--------------------|---------------------|----------------------------|
| **0** | `1` | `1` (identity) | `24` (`2 * 3 * 4`) | `24` |
| **1** | `2` | `1` (`1`) | `12` (`3 * 4`) | `12` |
| **2** | `3` | `2` (`1 * 2`) | `4` (`4`) | `8` |
| **3** | `4` | `6` (`1 * 2 * 3`) | `1` (identity) | `6` |

**Explicit Complexity:**
- **Product of Array Except Self:** Time `O(N)` (two linear passes), Auxiliary Space `O(1)` (rolling `prefix` and `suffix` scalars; output array `res` does not count as auxiliary), Output Space `O(N)`.
- **Running Sum of 1d Array:** Time `O(N)`, Auxiliary Space `O(1)`, Output Space `O(N)`.

> [!TIP]
> **What to Say Out Loud:** "Instead of rescanning the array for every index or risking division by zero, I can do a left-to-right pass to store prefix products directly in the result array, then a right-to-left pass with a single running `suffix` variable—achieving `O(N)` time and `O(1)` auxiliary space."

### ⚠️ Gotchas & Pitfalls
- **Missing empty-array guard in `RunningSum`:** Accessing `nums[0]` without checking `nums.Length == 0` throws `IndexOutOfRangeException` (C#) or `IndexError` (Python).
- **Identity initialization errors:** Use `1` as the identity for multiplication and `0` for addition.
- **Overwriting needed inputs:** If you mutate `nums` in-place during the prefix pass, you lose the original values needed for the suffix pass.

**Edge-Case Dry Runs:**
- **Empty `[]`:** `RunningSum([])` and `ProductExceptSelf([])` hit the empty guard and return `[]`.
- **Single element `[7]`:** `RunningSum([7])` returns `[7]`; `ProductExceptSelf([7])` sets `res[0] = 1` and multiplies by `suffix = 1`, returning `[1]`.
- **Contains zeros `[1, 0, 3, 0]`:** Prefix and suffix passes never divide, cleanly producing `[0, 0, 0, 0]`.

**Code Snippets:**

Problem 1: Return an array where each element is the product of all other elements, without using division ([LeetCode 238: Product of Array Except Self]).

```csharp
// C#: Product of Array Except Self
public int[] ProductExceptSelf(int[] nums) {
    if (nums == null || nums.Length == 0) return Array.Empty<int>();

    int n = nums.Length;
    int[] res = new int[n];

    // 1. Left-to-right pass: res[i] stores product of all elements to the left of i
    int prefix = 1;
    for (int i = 0; i < n; i++) {
        res[i] = prefix;
        prefix *= nums[i];
    }

    // 2. Right-to-left pass: multiply each slot by the running suffix product
    int suffix = 1;
    for (int i = n - 1; i >= 0; i--) {
        res[i] *= suffix;
        suffix *= nums[i];
    }

    return res;
}
```

```python
# Python: Product of Array Except Self
def productExceptSelf(nums: list[int]) -> list[int]:
    n = len(nums)
    if n == 0:
        return []

    res = [1] * n

    # 1. Traverse left-to-right building up prefix products
    prefix = 1
    for i in range(n):
        res[i] = prefix
        prefix *= nums[i]

    # 2. Traverse right-to-left, multiplying suffix with the precomputed prefix
    suffix = 1
    for i in range(n - 1, -1, -1):
        res[i] *= suffix
        suffix *= nums[i]

    return res
```

Problem 2: Compute a running sum of an array where each element is the sum of all elements up to that index ([LeetCode 1480: Running Sum of 1d Array]).

```csharp
// C#: Running Sum of 1D Array
public int[] RunningSum(int[] nums) {
    // 1. Guard against empty input before accessing nums[0]
    if (nums == null || nums.Length == 0) return Array.Empty<int>();

    int[] prefix = new int[nums.Length];
    // 2. Base case: first element has no prior history
    prefix[0] = nums[0];
    // 3. Build each state from the immediately preceding prefix sum
    for (int i = 1; i < nums.Length; i++) {
        prefix[i] = prefix[i - 1] + nums[i];
    }
    return prefix;
}
```

```python
# Python: Running Sum of 1D Array
def running_sum(nums: list[int]) -> list[int]:
    # 1. Guard against empty input before accessing nums[0]
    if not nums:
        return []

    prefix = [0] * len(nums)
    # 2. Base case: first element has no prior history
    prefix[0] = nums[0]
    # 3. Build each state from the immediately preceding prefix sum
    for i in range(1, len(nums)):
        prefix[i] = prefix[i - 1] + nums[i]
    return prefix
```

**Drill Problems:**
- **Easy**: [LeetCode 1480: Running Sum of 1d Array] - Basic prefix sum.
- **Medium**: [LeetCode 238: Product of Array Except Self] - Multiply `Prefix[i - 1] * Suffix[i + 1]`.
- **Hard**: [LeetCode 42: Trapping Rain Water] - `Min(MaxLeft[i], MaxRight[i]) - Height[i]`.

---

### Level 8: Monotonic Deferral

Sometimes you cannot answer a question about element `i` until you see what comes *after* `i`. Instead of scanning forward every time, defer the unresolved index by placing it on a stack whose elements stay in strictly monotonic order.

**Physical Analogy: An Inbox Tray of Unanswered Sticky Notes**
Imagine you record each day's temperature on a sticky note and place it on a stack in your inbox. Whenever a warmer day arrives, you look at the top sticky note: if today is warmer, today is the *first* warmer day that sticky note was waiting for! You jot down the number of days waited, toss that note in the "answered" bin, and keep checking the next note underneath until you hit a day that is still warmer than today.

**Naive Baseline -> Bottleneck -> Pattern Pivot:**
- **Naive Baseline:** For each day `i`, scan forward `j = i + 1 .. N - 1` until `temperatures[j] > temperatures[i]` (`O(N^2)` time, `O(1)` auxiliary space).
- **Bottleneck:** On a long cooling streak (e.g., `[80, 79, 78, ..., 50, 90]`), every single day re-scans the same trailing elements.
- **Pattern Pivot & Why It Works (Amortized `O(N)`):** Maintain a monotonically decreasing stack of *indices* representing days still waiting for a warmer temperature. Even though there is a `while` loop inside the `for` loop, **every index is pushed onto the stack once and popped at most once** across the entire execution. Total stack operations are bounded by `2N`, so the runtime is amortized `O(N)`.

**Trace / Dry-Run: Daily Temperatures on `[73, 74, 75, 71, 69, 72, 76, 73]`**

1. **Days 0–2 (`73, 74, 75`):** Each day is warmer than the previous, so it immediately resolves and pops the previous day before being pushed.
2. **Days 3–4 (`71, 69`):** Both are cooler than `75`, so they stack up unresolved (`[2(75), 3(71), 4(69)]`).
3. **Day 5 (`72`):** Warmer than `69` and `71`! Pops `4` (`5 - 4 = 1`) and `3` (`5 - 3 = 2`), then stops at `75`.
4. **Day 6 (`76`):** Warmer than `72` and `75`! Pops `5` (`6 - 5 = 1`) and `2` (`6 - 2 = 4`).
5. **Day 7 (`73`):** Cooler than `76`, pushed and left unresolved (`0` in `res`).

| Step (`i`) | Temp | Stack Before (`idx:temp`) | Popped & Resolved | Stack After | `res` Snapshot |
|------------|------|---------------------------|-------------------|-------------|----------------|
| **0** | `73` | `[]` | None | `[0:73]` | `[0, 0, 0, 0, 0, 0, 0, 0]` |
| **1** | `74` | `[0:73]` | `0` -> `1 - 0 = 1` | `[1:74]` | `[1, 0, 0, 0, 0, 0, 0, 0]` |
| **2** | `75` | `[1:74]` | `1` -> `2 - 1 = 1` | `[2:75]` | `[1, 1, 0, 0, 0, 0, 0, 0]` |
| **3** | `71` | `[2:75]` | None | `[2:75, 3:71]` | `[1, 1, 0, 0, 0, 0, 0, 0]` |
| **4** | `69` | `[2:75, 3:71]` | None | `[2:75, 3:71, 4:69]` | `[1, 1, 0, 0, 0, 0, 0, 0]` |
| **5** | `72` | `[2:75, 3:71, 4:69]` | `4` -> `1`, `3` -> `2` | `[2:75, 5:72]` | `[1, 1, 0, 2, 1, 0, 0, 0]` |
| **6** | `76` | `[2:75, 5:72]` | `5` -> `1`, `2` -> `4` | `[6:76]` | `[1, 1, 4, 2, 1, 1, 0, 0]` |
| **7** | `73` | `[6:76]` | None | `[6:76, 7:73]` | `[1, 1, 4, 2, 1, 1, 0, 0]` |

**Explicit Complexity:**
- **Daily Temperatures:** Time `O(N)` (each index is pushed once and popped at most once), Auxiliary Space `O(N)` (worst-case strictly decreasing temperatures keep all `N` indices on the stack), Output Space `O(N)`.

> [!TIP]
> **What to Say Out Loud:** "Whenever I need the *next greater* or *next smaller* element, I store unresolved indices on a monotonic stack. Even with a nested `while` loop, each index enters and leaves the stack at most once, so the solution runs in `O(N)` time."

### ⚠️ Gotchas & Pitfalls
- **Storing values instead of indices:** If you push temperatures onto the stack instead of indices, you cannot compute `i - prev_i`. Always store indices.
- **Unresolved elements remaining:** Indices left in the stack at the end of the loop never saw a warmer day; because `res` is initialized to `0`, they naturally stay `0`.
- **Monotonicity direction flip:** Use a *decreasing* stack (pop when `current > top`) for Next Greater, and an *increasing* stack (pop when `current < top`) for Next Smaller.

**Edge-Case Dry Runs:**
- **Empty `[]`:** Returns `[]` immediately.
- **Single element `[70]`:** Pushes `0`, loop ends, returns `[0]`.
- **Duplicates `[70, 70, 70]`:** Strict `<` comparison does not pop equal temperatures, returning `[0, 0, 0]`.

**Code Snippets:**

Problem: For each day, find how many days you must wait until a warmer temperature ([LeetCode 739: Daily Temperatures]).

```csharp
// C#: Daily Temperatures (Monotonic Decreasing Stack)
public int[] DailyTemperatures(int[] temperatures) {
    if (temperatures == null || temperatures.Length == 0) return Array.Empty<int>();

    int[] res = new int[temperatures.Length];
    // 1. Store indices of unresolved days in decreasing temperature order
    Stack<int> stack = new Stack<int>();

    for (int i = 0; i < temperatures.Length; i++) {
        // 2. While today is warmer than the top unresolved day, pop and record distance
        while (stack.Count > 0 && temperatures[stack.Peek()] < temperatures[i]) {
            int prevIndex = stack.Pop();
            res[prevIndex] = i - prevIndex;
        }
        // 3. Defer today's index onto the stack
        stack.Push(i);
    }
    return res;
}
```

```python
# Python: Daily Temperatures (Monotonic Decreasing Stack)
def dailyTemperatures(temperatures: list[int]) -> list[int]:
    if not temperatures:
        return []

    res = [0] * len(temperatures)
    # 1. Stack holds indices of unresolved days in decreasing temperature order
    stack = []

    for i, t in enumerate(temperatures):
        # 2. Current temperature resolves any cooler days waiting on top of the stack
        while stack and temperatures[stack[-1]] < t:
            prev_i = stack.pop()
            res[prev_i] = i - prev_i
        # 3. Defer the current day's index onto the stack
        stack.append(i)
    return res
```

**Drill Problems:**
- **Medium**: [LeetCode 739: Daily Temperatures] - Stack maintains unresolved colder days.
- **Hard**: [LeetCode 239: Sliding Window Maximum] - Deque maintains strictly decreasing useful elements.
- **Hard**: [LeetCode 84: Largest Rectangle in Histogram] - Stack resolves when a shorter bar is found.
