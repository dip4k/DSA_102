# 21. Backtracking Traversal Mastery Guide

## Summary Table

| Level | Mental Model | Pointer/State | Drill Problems |
| --- | --- | --- | --- |
| 1. Subsets | Include/Exclude choice at each index. | `index` (current element), `path` (current subset) | [LeetCode 78: Subsets] (Medium) |
| 2. Permutations | Order matters. Select any unused element. | `used` (visited array/bitmask), `path` (current permutation) | [LeetCode 46: Permutations] (Medium) |
| 3. Combinations | Choose `k` elements from `n`. Order doesn't matter. | `start_index` (to avoid permutations), `path` | [LeetCode 77: Combinations] (Medium) |
| 4. Grid/Matrix | 4-directional DFS with backtracking on visited cells. | `(r, c)` (current cell), `visited` (set/mutated grid) | [LeetCode 79: Word Search] (Medium) |
| 5. State-Pruning & Deduplication | Prune branches with sort + early break, and skip sibling duplicate elements (`i > start`). | `start`, `current_sum`, `path` | [LeetCode 39: Combination Sum] (Medium)<br>[LeetCode 40: Combination Sum II] (Medium) |
| 6. Board Placement & Constraint Tracking | Row-by-row placement with `O(1)` column and diagonal conflict tracking sets/bitmasks. | `row`, `cols`, `diag1 (r+c)`, `diag2 (r-c)` | [LeetCode 51: N-Queens] (Hard) |

### Backtracking Pattern Decision Tree

Use this decision tree to pick the right backtracking state and loop structure in the first two minutes of an interview:

```mermaid
flowchart TD
    Q1{"🔍 What are we building?"}
    Q1 -->|"Subsets or size k"| Q2{"📏 Fixed size or target?"}
    Q1 -->|"Ordered arrangements"| P["🔀 Permutations<br/>(track used[])"]
    Q1 -->|"2D grid or board"| G{"♟️ Cell path or placement?"}

    Q2 -->|"No (all 2^N)"| S["📦 Subsets<br/>(Include / Exclude)"]
    Q2 -->|"Yes (size k / sum)"| C["🎯 Combinations & Pruning<br/>(start_index + sort)"]

    G -->|"4-way neighbor DFS"| W["🗺️ Grid Backtracking<br/>(mark & restore cell)"]
    G -->|"Row-by-row constraints"| NQ["👑 N-Queens<br/>(cols + diag sets)"]

    style Q1 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Q2 fill:#fff3e0,stroke:#f57c00,color:#e65100
    style G fill:#fff3e0,stroke:#f57c00,color:#e65100
    style S fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style C fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style P fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style W fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style NQ fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

> [!TIP]
> **How to Spot Backtracking in 10 Seconds:** Whenever a problem asks you to *"return all possible..."*, *"find every valid..."*, or *"determine if a path/configuration exists"* and the input size is tiny (`N <= 20` for subsets, `N <= 10` for permutations/boards), your interviewer is signaling an exponential search space where backtracking is the intended optimal approach.

---

## Level 1: Subsets

### Clarifying Bounds & Interview Talk Track
*   **Typical Bounds:** `1 <= nums.length <= 10` (or up to `N <= 20`), with unique integers. Because `2^20` is roughly `10^6`, generating all subsets is feasible, whereas `N = 100` would immediately tell you to look for DP or math instead.
*   **What to Say Out Loud:** *"Since we need to return all possible subsets and N is small, there is no way to beat the `O(2^N)` output size. I'll walk through the array element by element, making a binary choice at each step—include the element or skip it—and undo my choice as the recursion unwinds so we can reuse a single `path` list."*

### Mental Model & Physical Analogy
Imagine you and I are packing a weekend bag from a row of items laid out on a bed. We walk down the line from left to right (`index = 0` to `N - 1`). For every single item we look at, we have exactly two choices: **toss it into the bag** (`path.append`) or **leave it on the bed**.

Once we reach the end of the row (`index == len(nums)`), we snap a photo of whatever is currently inside the bag (`path[:]`) and save it to our album (`res`). Then—and this is the heart of backtracking—if we had just tossed an item in, we pull it back out (`path.pop()`) before trying the "leave it behind" branch. Leaving a breadcrumb and picking it back up ensures our bag is clean for every other timeline.

> [!NOTE]
> Subsets can also be generated iteratively in `O(N * 2^N)` without recursion using bitmask integers from `0` to `2^N - 1`. See the [Bit Manipulation Mastery Guide](../23_bit_manipulation/bit_manipulation_mastery_guide.md#visual-trace--subsets-via-bitmask-lc-78).

### Naive -> Bottleneck -> Pattern Pivot
*   **Naive Baseline:** Start with `[[]]` and, for each new number, clone every existing subset in `res` and append the new number to the clones. While this works iteratively, you cannot easily prune invalid branches if a problem later adds a constraint (like a sum limit or duplicate skipping).
*   **Bottleneck:** Generating subsets blindly without a structured decision tree makes it hard to enforce early exits or deduplication, and cloning lists eagerly at every intermediate step wastes memory when only leaf states matter.
*   **Pattern Pivot:** By framing the problem as a binary decision tree (`Include` vs. `Exclude`) over `index` with a single mutable `path`, we only allocate a copy when we hit a leaf (`index == len(nums)`). Every node in the suffix `[index ... N - 1]` is processed in order, guaranteeing no duplicate subsets.

### Visual Proof & State Transitions
Example: `nums = [1, 2]`

```mermaid
flowchart TD
    R["📦 index=0, path=[]"]
    R -->|"✅ Include 1"| L1["index=1, path=[1]"]
    R -->|"❌ Exclude 1"| R1["index=1, path=[]"]
    L1 -->|"✅ Include 2"| L2["🎯 [1, 2]"]
    L1 -->|"❌ Exclude 2"| L3["🎯 [1]"]
    R1 -->|"✅ Include 2"| R2["🎯 [2]"]
    R1 -->|"❌ Exclude 2"| R3["🎯 []"]

    style R fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style L1 fill:#fff3e0,stroke:#f57c00,color:#e65100
    style R1 fill:#fff3e0,stroke:#f57c00,color:#e65100
    style L2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style L3 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style R2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style R3 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

| Step | Choice/Action | State (`index`, `path`) | Invariant/Result |
| --- | --- | --- | --- |
| 1 | Start | `0, []` | Initial state |
| 2 | Include 1 | `1, [1]` | Path length 1 |
| 3 | Include 2 | `2, [1, 2]` | Base case: Add `[1, 2]` |
| 4 | Backtrack (pop 2) | `1, [1]` | Restore path |
| 5 | Exclude 2 | `2, [1]` | Base case: Add `[1]` |
| 6 | Backtrack (pop 1) | `0, []` | Restore path |
| 7 | Exclude 1 | `1, []` | Path length 0 |
| 8 | Include 2 | `2, [2]` | Base case: Add `[2]` |
| 9 | Backtrack (pop 2) | `1, []` | Restore path |
| 10 | Exclude 2 | `2, []` | Base case: Add `[]` |

### Complexity Deconstruction
*   **Time Complexity:** `O(N * 2^N)`. There are `2^N` subsets in total, and at each leaf we copy `path` (which has up to `N` elements) into `res`.
*   **Auxiliary Space:** `O(N)`. The recursion call stack goes `N` levels deep, and our single mutable `path` list holds at most `N` elements at any moment.
*   **Output Space:** `O(N * 2^N)`. Storing all `2^N` subsets (with an average length of `N / 2`) requires `O(N * 2^N)` space.

### Code Snippets

Problem: Find all possible subsets of an array of unique integers. The solution involves deciding whether to include or exclude each element.

```python
def subsets(nums: list[int]) -> list[list[int]]:
    if not nums:
        return [[]]

    res: list[list[int]] = []

    def backtrack(index: int, path: list[int]) -> None:
        # 1. Base Case: If index reaches array length, record a copy of the path
        if index == len(nums):
            res.append(path[:])
            return

        # 2. Branch 1: Include current element
        path.append(nums[index])
        # 3. Recurse with element included
        backtrack(index + 1, path)
        # 4. Backtrack: remove included element to restore state
        path.pop()

        # 5. Branch 2: Exclude current element and recurse
        backtrack(index + 1, path)

    backtrack(0, [])
    return res
```

```csharp
public IList<IList<int>> Subsets(int[] nums) {
    if (nums == null || nums.Length == 0) {
        return new List<IList<int>> { new List<int>() };
    }

    var res = new List<IList<int>>();

    void Backtrack(int index, List<int> path) {
        // 1. Base Case: If index reaches array length, record a copy of the path
        if (index == nums.Length) {
            res.Add(new List<int>(path));
            return;
        }

        // 2. Branch 1: Include current element
        path.Add(nums[index]);
        // 3. Recurse with element included
        Backtrack(index + 1, path);
        // 4. Backtrack: remove included element to restore state
        path.RemoveAt(path.Count - 1);

        // 5. Branch 2: Exclude current element and recurse
        Backtrack(index + 1, path);
    }

    Backtrack(0, new List<int>());
    return res;
}
```

### Edge-Case Dry Runs
*   **Empty Input (`nums = []`):** Guard clause immediately returns `[[]]`, because the empty set is the sole subset of an empty collection.
*   **Single Element (`nums = [5]`):** `index = 0` branches into Include `5` (`index = 1` -> records `[5]`), pops `5`, then Exclude `5` (`index = 1` -> records `[]`). Returns `[[5], []]`.

### ⚠️ Gotchas & Pitfalls
*   **Reference Copying Bug:** Appending the `path` reference instead of a deep copy (`path[:]` or `new List<int>(path)`). The final result will contain empty or identical lists.
*   **Missing Pop:** Forgetting to pop the element (`path.pop()`) after the recursive call, which ruins the backtracking state for the next branches.

### Drill Problems
*   [LeetCode 78: Subsets] (Medium)
*   [LeetCode 90: Subsets II] (Medium)

---

## Level 2: Permutations

### Clarifying Bounds & Interview Talk Track
*   **Typical Bounds:** `1 <= nums.length <= 6` (or up to `N <= 10`). Factorials explode much faster than powers of two (`10! = 3,628,800`, while `11! > 39,000,000`), so a tiny `N <= 10` bound is your clearest clue that permutations are expected.
*   **What to Say Out Loud:** *"Because order matters here, `[1, 2]` and `[2, 1]` are distinct answers. Instead of moving forward with an index, I'll loop over all `N` elements at every depth and use a boolean `used` array to skip anything already in our current arrangement, giving `O(N * N!)` time and `O(N)` auxiliary space."*

### Mental Model & Physical Analogy
Think of arranging `N` distinct books on an empty shelf, slot by slot, from left to right. At slot 1, you can pick any of the `N` books from your desk. Once you place a book on the shelf, you put a sticky note on its spot on the desk (`used[i] = True`) so you don't accidentally try to place the same physical book twice.

When all `N` slots on the shelf are filled (`len(path) == len(nums)`), you write down the shelf order. Then you take the last book off the shelf (`path.pop()`), peel off its sticky note (`used[i] = False`), and try the next available book in that slot.

### Naive -> Bottleneck -> Pattern Pivot
*   **Naive Baseline:** Generate every possible `N`-length tuple with replacement (`N^N` combinations, like `[1, 1, 1]`, `[1, 1, 2]`, ...) and filter out any tuple that contains duplicate elements.
*   **Bottleneck:** `N^N` grows catastrophically faster than `N!` (for `N = 8`, `8^8 = 16.7 million` vs. `8! = 40,320`), and checking for duplicates inside each tuple wastes even more time.
*   **Pattern Pivot:** Maintain a `used[]` boolean array (or bitmask) alongside `path`. By checking `if used[i]: continue` *before* recursing, we prune every invalid branch at the root of the mistake and explore strictly the `N!` valid paths.

### Visual Proof & State Transitions
Example: `nums = [1, 2]`

| Step | Choice/Action | State (`used`, `path`) | Invariant/Result |
| --- | --- | --- | --- |
| 1 | Start | `{False, False}, []` | Initial state |
| 2 | Pick 1 | `{True, False}, [1]` | Path length 1 |
| 3 | Pick 2 | `{True, True}, [1, 2]` | Base case: Add `[1, 2]` |
| 4 | Backtrack 2 | `{True, False}, [1]` | Restore `used[1]` |
| 5 | Backtrack 1 | `{False, False}, []` | Restore `used[0]` |
| 6 | Pick 2 | `{False, True}, [2]` | Path length 1 |
| 7 | Pick 1 | `{True, True}, [2, 1]` | Base case: Add `[2, 1]` |

### Complexity Deconstruction
*   **Time Complexity:** `O(N * N!)`. There are `N!` leaf permutations, and copying each `path` of length `N` into `res` takes `O(N)` work.
*   **Auxiliary Space:** `O(N)`. We maintain the `used` boolean array of size `N`, the `path` list of size `N`, and a recursion stack of depth `N`.
*   **Output Space:** `O(N * N!)`. Storing all `N!` permutations of length `N`.

### Code Snippets

Problem: Find all possible permutations of an array of distinct integers. The solution builds permutations by picking any unused element at each step.

```python
def permute(nums: list[int]) -> list[list[int]]:
    if not nums:
        return [[]]

    res: list[list[int]] = []
    used: list[bool] = [False] * len(nums)

    def backtrack(path: list[int]) -> None:
        # 1. Base case: if path length equals array length, record a copy of the path
        if len(path) == len(nums):
            res.append(path[:])
            return

        # 2. Iterate through all elements for choices
        for i in range(len(nums)):
            # 3. Skip if element is already used in the current path
            if used[i]:
                continue

            # 4. Mark element as used and add to path
            used[i] = True
            path.append(nums[i])

            # 5. Recurse to build the rest of the permutation
            backtrack(path)

            # 6. Backtrack: remove from path and unmark as used
            path.pop()
            used[i] = False

    backtrack([])
    return res
```

```csharp
public IList<IList<int>> Permute(int[] nums) {
    if (nums == null || nums.Length == 0) {
        return new List<IList<int>> { new List<int>() };
    }

    var res = new List<IList<int>>();
    var used = new bool[nums.Length];

    void Backtrack(List<int> path) {
        // 1. Base case: if path length equals array length, record a copy of the path
        if (path.Count == nums.Length) {
            res.Add(new List<int>(path));
            return;
        }

        // 2. Iterate through all elements for choices
        for (int i = 0; i < nums.Length; i++) {
            // 3. Skip if element is already used in the current path
            if (used[i]) continue;

            // 4. Mark element as used and add to path
            used[i] = true;
            path.Add(nums[i]);

            // 5. Recurse to build the rest of the permutation
            Backtrack(path);

            // 6. Backtrack: remove from path and unmark as used
            path.RemoveAt(path.Count - 1);
            used[i] = false;
        }
    }

    Backtrack(new List<int>());
    return res;
}
```

### Edge-Case Dry Runs
*   **Empty Input (`nums = []`):** Guard clause returns `[[]]`, representing the single empty permutation.
*   **Single Element (`nums = [7]`):** Loop picks `i = 0` (`7`), `len(path) == 1` matches `len(nums)`, records `[7]`, backtracks `used[0] = False`, loop ends. Returns `[[7]]`.

### ⚠️ Gotchas & Pitfalls
*   **Loop Starting Point:** Starting the `for` loop at `index` instead of `0`. Permutations need to consider all unused elements every time.
*   **State Un-marking:** Forgetting to toggle `used[i] = False` after the recursive call.

### Drill Problems
*   [LeetCode 46: Permutations] (Medium)
*   [LeetCode 47: Permutations II] (Medium)

---

## Level 3: Combinations

### Clarifying Bounds & Interview Talk Track
*   **Typical Bounds:** `1 <= n <= 20`, `1 <= k <= n`. Because `C(20, 10) = 184,756`, enumerating all combinations fits comfortably within a 1-second interview time limit.
*   **What to Say Out Loud:** *"Since order doesn't matter—meaning `[1, 2]` and `[2, 1]` are the same team—I'll pass a `start` index into the recursion and only pick numbers greater than the last one chosen. I can also prune the loop early whenever there aren't enough remaining numbers to reach size `k`."*

### Mental Model & Physical Analogy
Imagine you are picking a `k`-person committee from `n` candidates numbered `1` through `n`. If you pick Candidate 1 and then Candidate 2, you have the exact same committee as picking Candidate 2 and then Candidate 1.

To make sure you never count the same committee twice, you adopt a simple rule: **only ever pick candidates with a higher number than the last person you added**. That's what `start` does. Every time you pick `i`, the next recursive call can only look at `[i + 1 ... n]`. And if you still need `need = k - len(path)` people, you don't even bother starting with a number so large that fewer than `need` candidates remain after it!

### Naive -> Bottleneck -> Pattern Pivot
*   **Naive Baseline:** Generate all `2^N` subsets (Level 1) or all `P(N, k)` permutations (Level 2), and then filter for size `k` or deduplicate using a hash set of sorted tuples.
*   **Bottleneck:** Generating `2^N` subsets when `k = 2` and `N = 20` builds over a million subsets just to keep `190` of them. Using a hash set to deduplicate permutations wastes both `O(P(N, k))` time and memory.
*   **Pattern Pivot:** Passing `start` forces strictly increasing selections (`path[0] < path[1] < ...`), eliminating all permutations by construction. Adding the upper-bound pruning `n - (k - len(path)) + 1` ensures we never even enter a dead-end branch that lacks enough numbers to reach length `k`.

### Visual Proof & State Transitions
Example: `n = 3, k = 2`

| Step | Choice/Action | State (`start`, `path`) | Invariant/Result |
| --- | --- | --- | --- |
| 1 | Start | `1, []` | Initial state |
| 2 | Pick 1 | `2, [1]` | Path length 1 |
| 3 | Pick 2 | `3, [1, 2]` | Base case: Add `[1, 2]` |
| 4 | Backtrack 2 | `3, [1]` | Restore |
| 5 | Pick 3 | `4, [1, 3]` | Base case: Add `[1, 3]` |
| 6 | Backtrack 3 | `4, [1]` | Restore |
| 7 | Backtrack 1 | `2, []` | Restore |
| 8 | Pick 2 | `3, [2]` | Path length 1 |
| 9 | Pick 3 | `4, [2, 3]` | Base case: Add `[2, 3]` |

### Complexity Deconstruction
*   **Time Complexity:** `O(k * C(N, k))`. There are `C(N, k)` valid combinations of size `k`, and copying each `path` into `res` takes `O(k)` time. With upper-bound pruning, dead-end branches are eliminated.
*   **Auxiliary Space:** `O(k)`. The recursion depth never exceeds `k`, and `path` holds at most `k` integers.
*   **Output Space:** `O(k * C(N, k))` to store all `C(N, k)` combinations of length `k`.

### Code Snippets

Problem: Return all possible combinations of k numbers chosen from the range `[1, n]`. The solution enforces order by maintaining a start index to prevent duplicate combinations.

```python
def combine(n: int, k: int) -> list[list[int]]:
    if k == 0:
        return [[]]
    if n <= 0 or k < 0 or k > n:
        return []

    res: list[list[int]] = []

    def backtrack(start: int, path: list[int]) -> None:
        # 1. Base case: combination of required size k is formed
        if len(path) == k:
            res.append(path[:])
            return

        # 2. Prune upper bound: we need (k - len(path)) more elements,
        #    so we must stop at n - (k - len(path)) + 1
        need = k - len(path)
        limit = n - need + 1

        # 3. Iterate from start index to limit to avoid duplicates and dead ends
        for i in range(start, limit + 1):
            # 4. Include current number
            path.append(i)
            # 5. Recurse with next index
            backtrack(i + 1, path)
            # 6. Backtrack: remove current number
            path.pop()

    backtrack(1, [])
    return res
```

```csharp
public IList<IList<int>> Combine(int n, int k) {
    if (k == 0) {
        return new List<IList<int>> { new List<int>() };
    }
    if (n <= 0 || k < 0 || k > n) {
        return new List<IList<int>>();
    }

    var res = new List<IList<int>>();

    void Backtrack(int start, List<int> path) {
        // 1. Base case: combination of required size k is formed
        if (path.Count == k) {
            res.Add(new List<int>(path));
            return;
        }

        // 2. Prune upper bound: ensure enough elements remain to reach size k
        int need = k - path.Count;
        int limit = n - need + 1;

        // 3. Iterate from start index to limit to avoid duplicates and dead ends
        for (int i = start; i <= limit; i++) {
            // 4. Include current number
            path.Add(i);
            // 5. Recurse with next index
            Backtrack(i + 1, path);
            // 6. Backtrack: remove current number
            path.RemoveAt(path.Count - 1);
        }
    }

    Backtrack(1, new List<int>());
    return res;
}
```

### Edge-Case Dry Runs
*   **`k == 0`:** Guard returns `[[]]`, as there is one way to choose 0 items.
*   **`k > n` or `n <= 0` (e.g., `n = 2, k = 3`):** Guard returns `[]` immediately because you cannot pick 3 distinct numbers from 2 candidates.
*   **`k == n` (e.g., `n = 3, k = 3`):** At `start = 1`, `need = 3`, `limit = 3 - 3 + 1 = 1`. Only `i = 1` is tried; at `start = 2`, `limit = 2`; at `start = 3`, `limit = 3`. Returns `[[1, 2, 3]]` in a single straight path with zero wasted branches.

### ⚠️ Gotchas & Pitfalls
*   **Permutation Overlap:** Starting the loop at `1` instead of `start`. This generates permutations instead of combinations.
*   **Missed Pruning:** Without `limit = n - (k - len(path)) + 1`, the loop explores `i = n` even when 2 more elements are needed, wasting recursive calls on guaranteed dead ends.

### Drill Problems
*   [LeetCode 77: Combinations] (Medium)
*   [LeetCode 216: Combination Sum III] (Medium)

---

## Level 4: Grid/Matrix Backtracking

### Clarifying Bounds & Interview Talk Track
*   **Typical Bounds:** `1 <= m, n <= 6`, `1 <= word.length <= 15`. Small grid dimensions (`6 x 6`) and short word lengths (`L <= 15`) are classic giveaways for 4-directional DFS with backtracking rather than polynomial-time DP.
*   **What to Say Out Loud:** *"I'll scan the grid for the first letter of `word` and launch a 4-directional DFS from each match. To avoid revisiting the same cell within a single word path without allocating a separate `visited` matrix, I'll temporarily overwrite `board[r][c]` with `'#'` and restore its original character when backtracking."*

### Mental Model & Physical Analogy
Picture yourself walking across a tiled floor where every tile has a letter painted on it, trying to spell out a secret password. As you step onto each matching tile, you drop a piece of chalk on it (`board[r][c] = '#'`) so you don't step in a circle and reuse the same tile twice in the same word.

From that tile, you peek at your 4 neighbors (up, down, left, right). If none of those paths finishes the password, you pick your chalk back up (`board[r][c] = temp`) as you step backward—leaving the tile clean in case a different route needs to use it later!

### Naive -> Bottleneck -> Pattern Pivot
*   **Naive Baseline:** Allocate a fresh `visited` hash set (or clone an `M x N` boolean grid) on every recursive step so branches don't interfere with each other.
*   **Bottleneck:** Copying a `visited` set or `M x N` matrix at every step turns `O(1)` cell marking into `O(L)` or `O(M * N)` overhead per call, blowing up memory and triggering GC pauses.
*   **Pattern Pivot:** Mutating the input grid in-place with a sentinel (`'#'`) and restoring it on the way back out gives `O(1)` cycle detection with zero extra heap allocations.

### Visual Proof & State Transitions
Example: Word Search for `"AB"` on a `2x2` grid `[['A', 'B'], ['C', 'D']]`

| Step | Choice/Action | State (`(r, c)`, `board[r][c]`) | Invariant/Result |
| --- | --- | --- | --- |
| 1 | Visit `'A'` at `(0, 0)` | `(0, 0)`, marked `'#'` | Matches `word[0]` (`'A'`) |
| 2 | Move Down to `(1, 0)` | `(1, 0)`, `'C'` | `'C' != 'B'`, return `False` |
| 3 | Move Right to `(0, 1)` | `(0, 1)`, `'B'` | Matches `word[1]` (`'B'`), `i == 2` -> Return `True` |
| 4 | Backtrack `(0, 0)` | `(0, 0)`, restored `'A'` | Grid remains clean |

### Complexity Deconstruction
*   **Time Complexity:** `O(M * N * 3^L)`, where `M` and `N` are grid dimensions and `L` is `len(word)`. We can start a search at each of the `M * N` cells. After the first step (up to 4 directions), we can never go back to the cell we just came from, leaving at most 3 unvisited directions at each of the remaining `L - 1` steps.
*   **Auxiliary Space:** `O(L)`. Because we mark cells in-place on `board`, the only extra space is the recursion call stack, which goes at most `L` frames deep.
*   **Output Space:** `O(1)` (returns a single boolean).

### Code Snippets

Problem: Determine if a given word exists in an `m x n` grid of characters, where words are formed by adjacent letters horizontally or vertically.

```python
def exist(board: list[list[str]], word: str) -> bool:
    if not word:
        return True
    if not board or not board[0]:
        return False

    ROWS, COLS = len(board), len(board[0])

    def backtrack(r: int, c: int, i: int) -> bool:
        # 1. Base case: successfully found all characters of the word
        if i == len(word):
            return True

        # 2. Base cases for boundary violations or character mismatch
        if r < 0 or c < 0 or r >= ROWS or c >= COLS or board[r][c] != word[i]:
            return False

        # 3. Temporarily mark cell as visited to prevent reusing it
        temp = board[r][c]
        board[r][c] = '#'

        # 4. Explore all 4 adjacent directions (DFS)
        res = (
            backtrack(r + 1, c, i + 1)
            or backtrack(r - 1, c, i + 1)
            or backtrack(r, c + 1, i + 1)
            or backtrack(r, c - 1, i + 1)
        )

        # 5. Backtrack: restore the cell's original value
        board[r][c] = temp
        return res

    for r in range(ROWS):
        for c in range(COLS):
            if backtrack(r, c, 0):
                return True
    return False
```

```csharp
public bool Exist(char[][] board, string word) {
    if (string.IsNullOrEmpty(word)) return true;
    if (board == null || board.Length == 0 || board[0].Length == 0) return false;

    int rows = board.Length, cols = board[0].Length;

    bool Backtrack(int r, int c, int i) {
        // 1. Base case: successfully found all characters of the word
        if (i == word.Length) return true;

        // 2. Base cases for boundary violations or character mismatch
        if (r < 0 || c < 0 || r >= rows || c >= cols || board[r][c] != word[i])
            return false;

        // 3. Temporarily mark cell as visited to prevent reusing it
        char temp = board[r][c];
        board[r][c] = '#';

        // 4. Explore all 4 adjacent directions (DFS)
        bool res = Backtrack(r + 1, c, i + 1) || Backtrack(r - 1, c, i + 1) ||
                   Backtrack(r, c + 1, i + 1) || Backtrack(r, c - 1, i + 1);

        // 5. Backtrack: restore the cell's original value
        board[r][c] = temp;
        return res;
    }

    for (int r = 0; r < rows; r++)
        for (int c = 0; c < cols; c++)
            if (Backtrack(r, c, 0)) return true;

    return false;
}
```

### Edge-Case Dry Runs
*   **Empty or Null Board (`board = []` or `[[]]`):** Guard clause returns `False` safely without indexing `board[0]` out of bounds.
*   **Empty Word (`word = ""`):** Guard clause returns `True` immediately.
*   **`1x1` Grid (`board = [['A']]`):**
    *   For `word = "A"`: `(0, 0)` matches `'A'`, marks `'#'`, recurses to `i = 1 == len(word)` which returns `True`, restores `'A'`, and returns `True`.
    *   For `word = "AA"`: `(0, 0)` matches first `'A'`, marks `'#'`, all 4 neighbors are out of bounds (`False`), restores `'A'`, and returns `False` (preventing cell reuse).

### ⚠️ Gotchas & Pitfalls
*   **In-Place Modification Overwrite:** Failing to restore `board[r][c] = temp` accurately after backtracking, corrupting the grid for future searches.
*   **Early Exit Failure:** Not immediately returning `True` when a valid path is found, causing unnecessary TLE on large grids.

### Drill Problems
*   [LeetCode 79: Word Search] (Medium)
*   [LeetCode 212: Word Search II] (Hard)

---

## Level 5: State-Pruning & Deduplication

### Clarifying Bounds & Interview Talk Track
*   **Typical Bounds:** `1 <= candidates.length <= 30`, `1 <= target <= 40` (or `target <= 30` in Combination Sum II). Because `target` and `N` are small, backtracking with sorting and pruning runs in milliseconds.
*   **What to Say Out Loud:** *"I'll sort `candidates` first. Sorting gives us two superpowers: first, as soon as `current_sum + candidates[i] > target`, I can `break` out of the loop completely because every number after it is even larger; second, if duplicates exist (Combination Sum II), I can skip horizontal sibling duplicates with `i > start and candidates[i] == candidates[i - 1]`."*

### Mental Model & Physical Analogy
Imagine you are at a vending machine trying to make exact change for `target` dollars using coins laid out in front of you from smallest to largest.
1.  **Unlimited Reuse (Combination Sum I):** You have an endless pile of each coin value. To avoid counting `[2, 3]` and `[3, 2]` as different answers, you never reach backward for a smaller coin than the one you just picked (pass `i`, not `0`). And the moment a coin is too big for your remaining balance, you stop checking the rest of the row because all remaining coins are even bigger (`break`).
2.  **Single Use with Duplicates (Combination Sum II):** Now you only have the exact coins in your hand, and you might hold two identical `1-dollar` coins. You are allowed to use *both* `1-dollar` coins together in one combination (vertical choice: `i + 1`), but you should never start two separate combinations with the first `1-dollar` coin and then the second `1-dollar` coin at the exact same step (horizontal duplicate: `i > start and candidates[i] == candidates[i - 1]`).

### Naive -> Bottleneck -> Pattern Pivot
*   **Naive Baseline:** Explore every combination without sorting, only checking `if current_sum > target: return` inside the next recursive frame, and using a `set` of sorted tuples to remove duplicate combinations.
*   **Bottleneck:** Without sorting, you still enter recursive calls for every oversized candidate, and storing/hashing tuples in a `set` adds extra memory and sorting cost per valid result.
*   **Pattern Pivot:** Sort `candidates` upfront (`O(N log N)`). In the loop, `if current_sum + candidates[i] > target: break` prunes the entire remaining suffix in `O(1)`. For arrays with duplicate numbers, `if i > start and candidates[i] == candidates[i - 1]: continue` prevents duplicate subtrees at the source with zero hash-set overhead.

### Visual Proof & State Transitions
Example: `candidates = [2, 3, 6]`, `target = 7` (Combination Sum I)

| Step | Choice/Action | State (`start`, `sum`, `path`) | Invariant/Result |
| --- | --- | --- | --- |
| 1 | Start | `0, 0, []` | Initial state |
| 2 | Pick 2 | `0, 2, [2]` | Valid (`2 <= 7`) |
| 3 | Pick 2 | `0, 4, [2, 2]` | Valid (`4 <= 7`) |
| 4 | Pick 2 | `0, 6, [2, 2, 2]` | Valid (`6 <= 7`) |
| 5 | Try 2 (`6 + 2 = 8 > 7`) | `0, 6, [2, 2, 2]` | **Break!** `3` and `6` are larger, so skip entire loop |
| 6 | Backtrack to `[2, 2]` | `0, 4, [2, 2]` | Restore |
| 7 | Pick 3 (`4 + 3 = 7`) | `1, 7, [2, 2, 3]` | Base case: Add `[2, 2, 3]` |

### Complexity Deconstruction
*   **Combination Sum I (LeetCode 39):**
    *   **Time Complexity:** `O(N^(T/M + 1))`, where `N` is `len(candidates)`, `T` is `target`, and `M` is the smallest candidate value. The max tree depth is `T / M`, and each node branches up to `N` times.
    *   **Auxiliary Space:** `O(T / M)` for the recursion stack and `path` list (plus `O(N)` / `O(log N)` for sorting).
    *   **Output Space:** `O(K * (T / M))`, where `K` is the number of valid combinations.
*   **Combination Sum II (LeetCode 40):**
    *   **Time Complexity:** `O(N * 2^N)` in the worst case (when all elements are unique and small enough not to prune), since each element is either included or excluded and copying a valid `path` takes up to `O(N)`.
    *   **Auxiliary Space:** `O(N)` for the recursion stack and `path` list.
    *   **Output Space:** `O(K * N)`, where `K` is the number of valid combinations.

### Code Snippets

#### Combination Sum I: Unlimited Reuse + Early Break (LeetCode 39 - Medium)

Problem: Find all unique combinations of candidates that sum up to a specific target, where candidates can be chosen an unlimited number of times. The solution aggressively prunes invalid branches by sorting inputs and stopping early.

```python
def combinationSum(candidates: list[int], target: int) -> list[list[int]]:
    if target == 0:
        return [[]]
    if not candidates or target < 0:
        return []

    res: list[list[int]] = []
    # Sorting helps prune earlier
    candidates.sort()

    def backtrack(start: int, current_sum: int, path: list[int]) -> None:
        # 1. Base case: target sum is exactly reached
        if current_sum == target:
            res.append(path[:])
            return

        # 2. Iterate starting from current index to allow reuse but prevent permutations
        for i in range(start, len(candidates)):
            # 3. State Pruning: stop early if adding candidate exceeds target
            if current_sum + candidates[i] > target:
                break

            # 4. Include current candidate
            path.append(candidates[i])
            # 5. Recurse, passing 'i' (not 'i+1') to allow reusing the current element
            backtrack(i, current_sum + candidates[i], path)
            # 6. Backtrack: remove current candidate
            path.pop()

    backtrack(0, 0, [])
    return res
```

```csharp
public IList<IList<int>> CombinationSum(int[] candidates, int target) {
    if (target == 0) {
        return new List<IList<int>> { new List<int>() };
    }
    if (candidates == null || candidates.Length == 0 || target < 0) {
        return new List<IList<int>>();
    }

    var res = new List<IList<int>>();
    Array.Sort(candidates); // Helps pruning

    void Backtrack(int start, int currentSum, List<int> path) {
        // 1. Base case: target sum is exactly reached
        if (currentSum == target) {
            res.Add(new List<int>(path));
            return;
        }

        // 2. Iterate starting from current index to allow reuse but prevent permutations
        for (int i = start; i < candidates.Length; i++) {
            // 3. State Pruning: stop early if adding candidate exceeds target
            if (currentSum + candidates[i] > target) break;

            // 4. Include current candidate
            path.Add(candidates[i]);
            // 5. Recurse, passing 'i' (not 'i+1') to allow reusing the current element
            Backtrack(i, currentSum + candidates[i], path);
            // 6. Backtrack: remove current candidate
            path.RemoveAt(path.Count - 1);
        }
    }

    Backtrack(0, 0, new List<int>());
    return res;
}
```

#### Combination Sum II: Deduplication Pattern (LeetCode 40 - Medium)

```python
def combinationSum2(candidates: list[int], target: int) -> list[list[int]]:
    if target == 0:
        return [[]]
    if not candidates or target < 0:
        return []

    res: list[list[int]] = []
    # 1. Sort to cluster identical values and enable early break pruning
    candidates.sort()

    def backtrack(start: int, current_sum: int, path: list[int]) -> None:
        # 2. Base case: target sum achieved
        if current_sum == target:
            res.append(path[:])
            return

        for i in range(start, len(candidates)):
            # 3. State Pruning: remaining elements will also exceed target since array is sorted
            if current_sum + candidates[i] > target:
                break

            # 4. Deduplication invariant: skip sibling duplicates at the same tree depth
            #    i > start ensures we only skip horizontal duplicates, NOT vertical choices
            if i > start and candidates[i] == candidates[i - 1]:
                continue

            path.append(candidates[i])
            # 5. Move to i + 1 because each candidate element may only be used once
            backtrack(i + 1, current_sum + candidates[i], path)
            # 6. Backtrack: restore path
            path.pop()

    backtrack(0, 0, [])
    return res
```

```csharp
public IList<IList<int>> CombinationSum2(int[] candidates, int target) {
    if (target == 0) {
        return new List<IList<int>> { new List<int>() };
    }
    if (candidates == null || candidates.Length == 0 || target < 0) {
        return new List<IList<int>>();
    }

    var res = new List<IList<int>>();
    // 1. Sort to cluster duplicate numbers and enable early break pruning
    Array.Sort(candidates);

    void Backtrack(int start, int currentSum, List<int> path) {
        // 2. Base case: exact target matched
        if (currentSum == target) {
            res.Add(new List<int>(path));
            return;
        }

        for (int i = start; i < candidates.Length; i++) {
            // 3. State Pruning: terminate loop early once candidate exceeds remainder
            if (currentSum + candidates[i] > target) break;

            // 4. Deduplication: skip duplicate values at identical recursive decision depth
            if (i > start && candidates[i] == candidates[i - 1]) continue;

            path.Add(candidates[i]);
            // 5. Each element can only be used once: advance start pointer to i + 1
            Backtrack(i + 1, currentSum + candidates[i], path);
            // 6. Backtrack: remove element to restore path state
            path.RemoveAt(path.Count - 1);
        }
    }

    Backtrack(0, 0, new List<int>());
    return res;
}
```

### Edge-Case Dry Runs
*   **`target == 0`:** Guard returns `[[]]` (the empty combination sums to `0`).
*   **All Candidates Larger Than `target` (e.g., `candidates = [5, 10]`, `target = 3`):** On the very first iteration `i = 0`, `0 + 5 > 3` triggers `break` immediately, returning `[]`.
*   **Duplicate Input in Combination Sum II (`candidates = [1, 1, 2]`, `target = 2`):**
    *   At `start = 0, i = 0`: picks first `1`. Recurses to `start = 1, i = 1`: since `i == start`, it *does not* skip the second `1`, forming `[1, 1]`!
    *   Backtracks to `start = 0, i = 1`: now `i > start` (`1 > 0`) and `candidates[1] == candidates[0]`, so it skips the second `1`, avoiding a duplicate `[1, ...]`.
    *   Moves to `i = 2`: picks `2`, forming `[2]`. Result: `[[1, 1], [2]]`.

### ⚠️ Gotchas & Pitfalls
*   **Duplicate Trees:** Passing `0` instead of `i` in the recursive call when reusing elements, leading to redundant permutations (e.g. `[2, 3]` and `[3, 2]`).
*   **Sorting Omission:** Pruning via `break` instead of `continue` requires a sorted array. If the array isn't sorted, `break` will prematurely terminate valid paths.
*   **`i > start` vs `i > 0`:** In deduplication (`Combination Sum II`, `Subsets II`), `i > start` targets horizontal siblings at the same recursion depth. Using `i > 0` breaks vertical branches and incorrectly removes valid duplicate elements across parent-child calls.

### Drill Problems
*   [LeetCode 39: Combination Sum] (Medium)
*   [LeetCode 40: Combination Sum II] (Medium)
*   [LeetCode 90: Subsets II] (Medium)

---

## Level 6: Board Placement & Constraint Tracking (N-Queens)

### Clarifying Bounds & Interview Talk Track
*   **Typical Bounds:** `1 <= n <= 9`. Even for `n = 9`, `9! = 362,880` (and far fewer with diagonal pruning), which easily clears interview time limits.
*   **What to Say Out Loud:** *"Since no two queens can share a row, I'll place exactly one queen per row from `row = 0` to `n - 1`. Instead of scanning the whole board in `O(N)` to check if a square is safe, I'll track occupied columns, positive diagonals (`r + c`), and negative diagonals (`r - c`) in `O(1)` sets or boolean arrays, reducing the search to `O(N!)`."*

### Mental Model & Physical Analogy
Imagine placing `N` queens on an `N x N` chessboard where every queen shoots four laser beams: horizontally, vertically, and along both diagonals. Because each row can hold at most one queen, placing one queen per row (`row = 0, 1, ..., n - 1`) automatically turns off horizontal collisions.

Now you only have to watch three laser lines:
1.  **Vertical laser (`col`):** Every cell in the same column shares the same `c`.
2.  **Up-right diagonal laser (`/`):** Walk along any `/` diagonal—whenever `r` goes down by `1`, `c` goes up by `1`, so `r + c` stays completely constant!
3.  **Down-right diagonal laser (`\`):** Walk along any `\` diagonal—whenever `r` goes down by `1`, `c` also goes up by `1`, so `r - c` stays completely constant!

By keeping three tiny checklists (`cols`, `diag_pos`, `diag_neg`), you know in `O(1)` time whether a square is hit by a laser before you even place the queen.

### Naive -> Bottleneck -> Pattern Pivot
*   **Naive Baseline:** Try placing `N` queens anywhere on `N^2` squares (`C(N^2, N)`), or place one queen per row and scan upward along columns and both diagonals (`O(N)` per cell check) to verify safety.
*   **Bottleneck:** Scanning upward on every placement adds an `O(N)` factor inside the inner loop, and trying all `N^2` squares explodes to `C(81, 9) > 2.6 * 10^11` for `N = 9`.
*   **Pattern Pivot:** Combine row-by-row placement with `O(1)` conflict lookups (`cols`, `r + c`, `r - c`). Every invalid column or diagonal is pruned instantaneously before recursing.

### Visual Proof (4x4 Board)

| Row \ Col | Col 0 | Col 1 | Col 2 | Col 3 |
| --- | --- | --- | --- | --- |
| **Row 0** | `.` | `Q` | `.` | `.` |
| **Row 1** | `.` | `.` | `.` | `Q` |
| **Row 2** | `Q` | `.` | `.` | `.` |
| **Row 3** | `.` | `.` | `Q` | `.` |

Diagonal math check on this valid board:
*   **Anti-diagonal (`/` via `r + c`):** `(0, 1) -> 0 + 1 = 1`, `(1, 3) -> 1 + 3 = 4`, `(2, 0) -> 2 + 0 = 2`, `(3, 2) -> 3 + 2 = 5`. All distinct!
*   **Main diagonal (`\` via `r - c`):** `(0, 1) -> 0 - 1 = -1`, `(1, 3) -> 1 - 3 = -2`, `(2, 0) -> 2 - 0 = 2`, `(3, 2) -> 3 - 2 = 1`. All distinct!

### Complexity Deconstruction
*   **Time Complexity:** `O(N!)`. In row `0`, we have `N` column choices; in row `1`, at most `N - 1` (due to `cols`); in row `2`, at most `N - 2`, and so on, giving an upper bound of `N!`. Formatting each valid solution into an `N x N` string board takes `O(N^2)` per solution.
*   **Auxiliary Space:** `O(N)`. The recursion stack goes `N` levels deep, and `queens` plus the three `O(1)` lookup structures each take `O(N)` space.
*   **Output Space:** `O(S * N^2)`, where `S` is the number of valid N-Queens solutions (each solution stores `N` strings of length `N`).

### Code Snippets (LeetCode 51 - Hard)

```python
def solveNQueens(n: int) -> list[list[str]]:
    if n <= 0:
        return []

    solutions: list[list[str]] = []
    # 1. State sets for O(1) conflict validation
    cols: set[int] = set()
    diag_pos: set[int] = set()  # r + c
    diag_neg: set[int] = set()  # r - c

    # 2. Board representation: store column index for each row
    board: list[int] = [-1] * n

    def backtrack(r: int) -> None:
        # 3. Base case: all n queens safely placed across all rows
        if r == n:
            # Format row strings with '.' and 'Q'
            formatted = []
            for row_idx in range(n):
                c = board[row_idx]
                formatted.append("." * c + "Q" + "." * (n - c - 1))
            solutions.append(formatted)
            return

        # 4. Try placing queen at each column in current row
        for c in range(n):
            if c in cols or (r + c) in diag_pos or (r - c) in diag_neg:
                continue  # Under attack! Prune branch.

            # 5. Place queen and mark attacked paths
            cols.add(c)
            diag_pos.add(r + c)
            diag_neg.add(r - c)
            board[r] = c

            # 6. Recurse to next row
            backtrack(r + 1)

            # 7. Backtrack: remove queen and unmark paths
            cols.remove(c)
            diag_pos.remove(r + c)
            diag_neg.remove(r - c)
            board[r] = -1

    backtrack(0)
    return solutions
```

```csharp
public IList<IList<string>> SolveNQueens(int n) {
    var solutions = new List<IList<string>>();
    if (n <= 0) return solutions;

    // 1. Arrays for O(1) conflict detection
    bool[] cols = new bool[n];
    bool[] diagPos = new bool[2 * n]; // r + c
    bool[] diagNeg = new bool[2 * n]; // r - c + n (shifted to avoid negative indices)
    int[] queens = new int[n];        // queens[r] = column index of queen in row r

    void Backtrack(int r) {
        // 2. Base case: all rows successfully assigned a non-conflicting queen
        if (r == n) {
            var board = new List<string>(n);
            for (int row = 0; row < n; row++) {
                char[] rowChars = new char[n];
                Array.Fill(rowChars, '.');
                rowChars[queens[row]] = 'Q';
                board.Add(new string(rowChars));
            }
            solutions.Add(board);
            return;
        }

        // 3. Explore placing queen in column c of row r
        for (int c = 0; c < n; c++) {
            int pos = r + c;
            int neg = r - c + n; // shift by n to prevent negative array indexing

            if (cols[c] || diagPos[pos] || diagNeg[neg]) {
                continue; // Conflict detected: prune
            }

            // 4. Place queen and set lock flags
            cols[c] = true;
            diagPos[pos] = true;
            diagNeg[neg] = true;
            queens[r] = c;

            // 5. Recurse to next row
            Backtrack(r + 1);

            // 6. Backtrack: release lock flags
            cols[c] = false;
            diagPos[pos] = false;
            diagNeg[neg] = false;
        }
    }

    Backtrack(0);
    return solutions;
}
```

### Edge-Case Dry Runs
*   **`n <= 0`:** Guard clause returns `[]` immediately.
*   **`n == 1`:** Places `Q` at `(0, 0)`, hits `r == 1 == n`, formats `["Q"]`, returns `[["Q"]]`.
*   **`n == 2` or `n == 3`:** Placing a queen in row `0` blocks at least 2 columns in row `1` (the column directly below plus 1 or 2 diagonals). Every branch hits a conflict before `r == n`, so `solutions` stays empty and returns `[]`.

### ⚠️ Gotchas & Pitfalls
*   **Shift Negative Diagonal Indices in C#:** `r - c` ranges from `-(n - 1)` to `+(n - 1)`. When using boolean arrays instead of hash sets, shift the index by adding `n`: `r - c + n` to guarantee non-negative indices.
*   **Copying State on Base Case:** As in all backtracking, never store mutable path objects directly into result lists. In C#, copy with `new List<T>(path)` or format into immutable strings before storing.

### Drill Problems
*   [LeetCode 51: N-Queens] (Hard)
*   [LeetCode 37: Sudoku Solver] (Hard)
