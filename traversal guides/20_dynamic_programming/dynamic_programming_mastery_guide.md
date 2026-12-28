# 20. Dynamic Programming Traversal Mastery Guide

Welcome! If Dynamic Programming (DP) has ever felt like a magic trick where someone pulls a recurrence relation out of thin air, you are in the right place. Let's demystify it together from first principles so that when you sit down in a FAANG interview, you can derive the solution calmly step by step rather than trying to memorize 50 separate formulas.

At its core, DP is just **smart recursion with a notebook**. Imagine you are driving across a country and you have a sticky-note pad on your dashboard. Every time you figure out the fastest route from a town to your destination, you write it down on a sticky note. The next time another highway merges into that same town, you do not re-drive the rest of the trip—you just glance at your sticky note. That is **overlapping subproblems** (seeing the same smaller question again and again) paired with **optimal substructure** (the best overall trip is built from the best sub-trips).

Whenever you see a problem asking for the **maximum, minimum, total count of ways, or boolean feasibility** over a sequence of choices, you can follow one reliable playbook:
1. Start with the **naive recursive choice** (brute force) so you and your interviewer agree on what is being decided at each step.
2. Spot the **bottleneck**—where the recursion re-solves the exact same subproblem exponentially many times.
3. Pivot to **DP** by storing each subproblem's answer in a table (or rolling variables) so every state is computed once.

---

## 📊 Curriculum Summary

| Level | Mental Model | Pointer / State | Drill Problems |
| :--- | :--- | :--- | :--- |
| **L1: 1D DP** | A sequence of choices where your current decision depends on recent past decisions. | `i`: the current step or index in a 1D sequence. | **LeetCode 70: Climbing Stairs** (Easy)<br>**LeetCode 198: House Robber** (Medium)<br>**LeetCode 300: Longest Increasing Subsequence** (Medium)<br>**LeetCode 139: Word Break** (Medium) |
| **L2: 2D Grid DP** | Moving through a spatial grid where paths converge from the top or left. | `(r, c)`: current row and column in the grid. | **LeetCode 62: Unique Paths** (Medium)<br>**LeetCode 64: Minimum Path Sum** (Medium) |
| **L3: 2D String DP** | Matching or transforming one string into another by comparing prefixes. | `(i, j)`: lengths of prefixes for `word1` and `word2`. | **LeetCode 1143: Longest Common Subsequence** (Medium)<br>**LeetCode 72: Edit Distance** (Medium) |
| **L4: State Machine DP** | Managing multiple parallel realities at each step (for example, holding vs. not holding stock). | `(i, state)`: step `i` and categorical `state`. | **LeetCode 122: Best Time to Buy and Sell Stock II** (Medium)<br>**LeetCode 309: Best Time to Buy and Sell Stock with Cooldown** (Medium) |
| **L5: Knapsack DP** | Selecting items under a capacity or target constraint to optimize value or count. | `(i, w)`: considering items up to `i` with capacity `w`. | **LeetCode 416: Partition Equal Subset Sum** (Medium)<br>**LeetCode 322: Coin Change** (Medium) |
| **L6: Tree DP** | Aggregating optimal choices bottom-up from children to parent in a tree. | `node`: the current subtree root. | **LeetCode 337: House Robber III** (Medium)<br>**LeetCode 124: Binary Tree Maximum Path Sum** (Hard) |

### 🧭 Pattern Selection Decision Tree

Use this quick decision tree in an interview to map problem constraints to the right DP state shape:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Q1{"🌳 Tree / Graph<br/>structure?"} -->|"Yes"| L6["🌳 L6: Tree DP<br/>(Bottom-Up DFS)"]
    Q1 -->|"No"| Q2{"🗺️ 2D Grid or<br/>2 Strings?"}
    Q2 -->|"Grid"| L2["🗺️ L2: 2D Grid DP<br/>dp["r"][c]"]
    Q2 -->|"2 Strings"| L3["🔤 L3: 2D String DP<br/>dp["i"][j]"]
    Q2 -->|"No"| Q3{"🎒 Target Sum /<br/>Capacity Limit?"}
    Q3 -->|"Yes"| L5["🎒 L5: Knapsack DP<br/>dp["w"]"]
    Q3 -->|"No"| Q4{"🔄 Parallel States<br/>(Hold/Cooldown)?"}
    Q4 -->|"Yes"| L4["🔄 L4: State Machine DP<br/>hold / empty"]
    Q4 -->|"No"| L1["📈 L1: 1D Sequence DP<br/>dp["i"]"]

    style Q1 fill:#fff3e0,stroke:#f57c00,color:#e65100
    style Q2 fill:#fff3e0,stroke:#f57c00,color:#e65100
    style Q3 fill:#fff3e0,stroke:#f57c00,color:#e65100
    style Q4 fill:#fff3e0,stroke:#f57c00,color:#e65100
    style L1 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style L2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style L3 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style L4 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style L5 fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style L6 fill:#e0f2f1,stroke:#00796b,color:#004d40
```

---

## Level 1: 1D Dynamic Programming

Think of 1D DP like walking down a single hallway of locked doors or stepping stones. At step `i`, you only need to look backward at one, two, or a handful of previous steps to make your best decision. Because you never need to revisit earlier decisions once you have recorded the best result up to `i`, your entire history collapses into a single 1D array—or even just two rolling variables.

### Interview Clarification & Bounds
Before writing code for any 1D sequence DP problem, clarify these contracts with your interviewer:
- **Input size (`N`):** Is `N` up to `10^5` (requiring `O(N)` or `O(N log N)`), or small like `10^3` (where `O(N^2)` is acceptable)?
- **Value range:** Can elements be zero or negative? (For House Robber, `nums[i] >= 0`; if negative numbers were allowed, you might skip even non-adjacent houses.)
- **Empty or single-element input:** What should we return when `N == 0` or `N == 1`?
- **Overflow:** Could the sum of values exceed a 32-bit signed integer (`int` in C#)?

---

### 1. House Robber (LeetCode 198 - Medium)

#### Progression: Naive -> Bottleneck -> Pattern Pivot -> Visual Proof
- **Naive Baseline:** At each house `i`, you can either rob it (and jump to `i + 2`) or skip it (and move to `i + 1`). A plain recursive function tries both branches at every house, taking `O(2^N)` time and `O(N)` call-stack space.
- **Computational Bottleneck:** Branching at every house recalculates the exact same suffix `solve(i)` exponentially many times (for example, robbing house 0 and skipping 1 lands on house 2, just like skipping 0 and skipping 1).
- **Pattern Pivot:** Define `dp[i]` as the maximum money we can rob from the prefix `nums[0..i]`. At house `i`, we only compare two numbers: keeping yesterday's best (`dp[i - 1]`) or robbing today's house plus the best from two doors ago (`dp[i - 2] + nums[i]`). Because `dp[i]` only ever reads `dp[i - 1]` and `dp[i - 2]`, we can throw away the array and keep just two rolling variables (`prev2` and `prev1`), cutting auxiliary space from `O(N)` down to `O(1)`.
- **Visual Proof (`nums = [2, 7, 9, 3, 1]`):**

| Step `i` | House Value | Choice (`max(prev1, prev2 + val)`) | `prev2` (`dp[i-2]`) | `prev1` (`dp[i-1]`) | Meaning |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 0 | `2` | `max(0, 0 + 2) = 2` | `0` | `2` | Best up to house 0 is `2` |
| 1 | `7` | `max(2, 0 + 7) = 7` | `2` | `7` | Skip `2`, rob `7` |
| 2 | `9` | `max(7, 2 + 9) = 11` | `7` | `11` | Rob `9` + best from house 0 (`2`) |
| 3 | `3` | `max(11, 7 + 3) = 11` | `11` | `11` | Skip `3`, keep `11` |
| 4 | `1` | `max(11, 11 + 1) = 12` | `11` | `12` | Rob `1` + best from house 2 (`11`) |

#### What to Say Out Loud
> "At each house `i`, my decision only depends on the best total from `i - 1` (if I skip) and `i - 2` (if I rob). Instead of branching recursively in `O(2^N)` time, I can walk left to right in `O(N)` time and track just the last two states in `O(1)` auxiliary space."

#### Explicit Complexity (House Robber)
- **Time Complexity:** `O(N)` — we visit each house once and do `O(1)` work.
- **Auxiliary Space:** `O(1)` — only `prev2`, `prev1`, and `curr` are stored.
- **Output Space:** `O(1)` — returns a single integer.

#### Idiomatic Code (House Robber)

```python
def rob(nums: list[int]) -> int:
    # Guard against empty or single-element inputs before entering the loop
    if not nums:
        return 0
    if len(nums) == 1:
        return nums[0]

    # prev2 represents dp[i - 2], prev1 represents dp[i - 1]
    prev2, prev1 = 0, 0
    for num in nums:
        # Either skip this house (prev1) or rob it and add best from two houses back (prev2 + num)
        curr = max(prev1, prev2 + num)
        # Slide the two-variable window forward in order so prev2 is not overwritten early
        prev2 = prev1
        prev1 = curr

    return prev1
```

```csharp
public int Rob(int[] nums) {
    // Guard against null or empty input
    if (nums == null || nums.Length == 0) return 0;

    // prev2 represents dp[i - 2], prev1 represents dp[i - 1]
    int prev2 = 0, prev1 = 0;
    foreach (int num in nums) {
        // Either skip this house (prev1) or rob it and add best from two houses back (prev2 + num)
        int curr = Math.Max(prev1, prev2 + num);
        // Advance rolling pointers in order so prev1's old value becomes prev2
        prev2 = prev1;
        prev1 = curr;
    }

    return prev1;
}
```

---

### 2. Longest Increasing Subsequence (LeetCode 300 - Medium)

#### Progression: Naive -> Bottleneck -> Pattern Pivot -> Visual Proof
- **Naive Baseline:** Generate all `2^N` subsequences, filter for strictly increasing ones, and return the longest length. That takes `O(N * 2^N)` time.
- **Computational Bottleneck & Standard DP (`O(N^2)`):** We can define `dp[i]` as the length of the longest increasing subsequence ending at index `i`, checking every `j < i` where `nums[j] < nums[i]`. That drops time to `O(N^2)`, but for `N = 10^5`, scanning all previous indices for every element is still too slow.
- **Pattern Pivot (Patience Sorting + Binary Search):** Imagine dealing cards into piles from left to right. You always place a new card on the leftmost pile whose top card is `>=` the new card; if no such pile exists, you start a new pile on the right. Here, `tails[k]` stores the **smallest possible ending value** of any increasing subsequence of length `k + 1`.
  - **Why overwriting `tails[idx]` is safe:** Suppose you already have an increasing subsequence of length 2 ending in `5` (`tails[1] = 5`), and you see `3` (with `tails[0] = 2`). Replacing `5` with `3` does not erase the fact that a length-2 subsequence exists, and it *strictly lowers the bar* for future numbers (like `4`) to extend that length-2 subsequence into length 3. Because `tails` is always sorted, binary search finds the insertion point in `O(log N)` time.
- **Visual Proof (`nums = [10, 9, 2, 5, 3, 7, 101, 18]`):**

| Step | `num` | Action on `tails` | `tails` State | Longest Length |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `10` | Append (no tail `>= 10`) | `[10]` | `1` |
| 2 | `9` | Overwrite index 0 (`10 -> 9`) | `[9]` | `1` |
| 3 | `2` | Overwrite index 0 (`9 -> 2`) | `[2]` | `1` |
| 4 | `5` | Append (`5 > 2`) | `[2, 5]` | `2` |
| 5 | `3` | Overwrite index 1 (`5 -> 3`) | `[2, 3]` | `2` |
| 6 | `7` | Append (`7 > 3`) | `[2, 3, 7]` | `3` |
| 7 | `101` | Append (`101 > 7`) | `[2, 3, 7, 101]` | `4` |
| 8 | `18` | Overwrite index 3 (`101 -> 18`) | `[2, 3, 7, 18]` | `4` |

#### Explicit Complexity (LIS)
- **Time Complexity:** `O(N log N)` — for each of the `N` numbers, we run one binary search on `tails` (size at most `N`).
- **Auxiliary Space:** `O(N)` — `tails` can grow up to length `N` if the input is strictly increasing.
- **Output Space:** `O(1)` — returns a single integer.

#### Idiomatic Code (LIS)

```python
import bisect

def lengthOfLIS(nums: list[int]) -> int:
    # tails[k] holds the smallest ending value of any increasing subsequence of length k + 1
    tails: list[int] = []

    for num in nums:
        # bisect_left finds the first index where tails[idx] >= num (strictly increasing requirement)
        idx = bisect.bisect_left(tails, num)

        if idx == len(tails):
            # num is larger than every existing tail, so it extends the longest subsequence
            tails.append(num)
        else:
            # Lowering tails[idx] keeps the same length while making future extensions easier
            tails[idx] = num

    return len(tails)
```

```csharp
public int LengthOfLIS(int[] nums) {
    if (nums == null || nums.Length == 0) return 0;

    // tails[k] holds the smallest ending value of any increasing subsequence of length k + 1
    var tails = new List<int>();

    foreach (int num in nums) {
        // BinarySearch returns >= 0 if found, or bitwise complement of insertion index if not found
        int idx = tails.BinarySearch(num);
        if (idx < 0) {
            idx = ~idx;
        }

        if (idx == tails.Count) {
            // num is strictly greater than all existing tails, extending the LIS
            tails.Add(num);
        } else {
            // Overwrite to lower the threshold for future elements
            tails[idx] = num;
        }
    }

    return tails.Count;
}
```

---

### 3. Word Break (LeetCode 139 - Medium)

#### Progression: Naive -> Bottleneck -> Pattern Pivot
- **Naive Baseline:** Try every dictionary prefix that matches the start of `s`, and recursively check the remaining suffix. In the worst case (e.g., `s = "aaaa...b"` with `["a", "aa", "aaa"]`), recursion explores `O(2^N)` split combinations.
- **Computational Bottleneck:** Different split paths reach the exact same starting index `i` repeatedly.
- **Pattern Pivot:** Define `dp[i]` as `true` if the prefix `s[0..i-1]` can be segmented using `wordDict`. Set `dp[0] = true` (an empty prefix is trivially valid). For each `i` from `1` to `N`, we only look back at split points `j` within `max_len` (the longest word in `wordDict`). If `dp[j]` is `true` and `s[j..i-1]` is in the dictionary set, then `dp[i] = true` and we can break early.

#### Explicit Complexity (Word Break)
- **Time Complexity:** `O(N * L^2 + W)` where `N` is `len(s)`, `L` is the max word length in `wordDict` (creating substrings of length up to `L` takes `O(L)` inside a loop of up to `L` lookbacks), and `W` is the total characters in `wordDict` to build the hash set.
- **Auxiliary Space:** `O(N + W)` — `O(N)` for the `dp` array and `O(W)` for `word_set`.
- **Output Space:** `O(1)` — returns a single boolean.

#### Idiomatic Code (Word Break)

```python
def wordBreak(s: str, wordDict: list[str]) -> bool:
    word_set = set(wordDict)
    # Pruning by max_len avoids checking substrings longer than any dictionary word
    max_len = max((len(w) for w in wordDict), default=0)

    # dp[i] is True if prefix s[0:i] can be segmented into dictionary words
    dp = [False] * (len(s) + 1)
    dp[0] = True  # Base case: empty prefix is always valid

    for i in range(1, len(s) + 1):
        # Only check split points j within [i - max_len, i)
        for j in range(max(0, i - max_len), i):
            if dp[j] and s[j:i] in word_set:
                dp[i] = True
                break

    return dp[len(s)]
```

```csharp
public bool WordBreak(string s, IList<string> wordDict) {
    var wordSet = new HashSet<string>(wordDict);
    // Pruning by maxLen prevents slicing substrings longer than any word in the dictionary
    int maxLen = 0;
    foreach (var w in wordDict) {
        maxLen = Math.Max(maxLen, w.Length);
    }

    // dp[i] is true if prefix s[0..i-1] can be segmented into dictionary words
    bool[] dp = new bool[s.Length + 1];
    dp[0] = true; // Base case: empty prefix is always valid

    for (int i = 1; i <= s.Length; i++) {
        int startJ = Math.Max(0, i - maxLen);
        for (int j = i - 1; j >= startJ; j--) {
            if (dp[j] && wordSet.Contains(s.Substring(j, i - j))) {
                dp[i] = true;
                break;
            }
        }
    }

    return dp[s.Length];
}
```

### Concrete Edge-Case Dry Runs (Level 1)
- **House Robber — Empty & Single Element:** `nums = []` hits the guard and returns `0`. `nums = [5]` returns `5` directly (or via loop: `curr = max(0, 0 + 5) = 5`).
- **House Robber — Non-greedy Skip (`nums = [2, 1, 1, 2]`):** Step 0 -> `2`, Step 1 -> `2`, Step 2 -> `max(2, 2 + 1) = 3`, Step 3 -> `max(3, 2 + 2) = 4`. Correctly picks both `2`s at the ends.
- **LIS — All Duplicates (`nums = [2, 2, 2]`):** `bisect_left` returns `0` every time, overwriting `tails[0] = 2`. Final `len(tails) = 1`, honoring *strictly* increasing.
- **Word Break — Empty `wordDict` (`s = "a", wordDict = []`):** `max_len = 0`, inner loop `range(1, 1)` does not run, returns `dp[1] = False`.

### ⚠️ Gotchas & Pitfalls
- **Base Case Initialization:** Forgetting to handle `N == 0` or `N == 1` explicitly often causes out-of-bounds errors.
- **State Overwrite:** When optimizing space to `O(1)`, overwriting `prev1` before assigning `prev2` breaks the recurrence.
- **Patience Sorting `tails` vs. Actual LIS:** The `tails` array gives you the exact *length* of the LIS, not the actual subsequence elements (a smaller later number can overwrite an earlier tail).

### Drill Problems
- **LeetCode 70: Climbing Stairs** (Easy)
- **LeetCode 198: House Robber** (Medium)
- **LeetCode 300: Longest Increasing Subsequence** (Medium)
- **LeetCode 139: Word Break** (Medium)

---

## Level 2: 2D Grid DP

Picture yourself standing at the top-left corner `(0, 0)` of a tiled floor, and you are only allowed to step **right** or **down**. Because you can never walk backward (up or left), any cell `(r, c)` can only be entered from the tile directly above it `(r - 1, c)` or the tile directly to its left `(r, c - 1)`. That one-way flow guarantees there are no cycles, so we can fill the grid row by row from top to bottom.

### Interview Clarification & Bounds
- **Grid dimensions (`m`, `n`):** Can `m` or `n` be `1`? What if the grid is empty?
- **Allowed moves:** Strictly down and right, or are diagonals/four-directional moves allowed?
- **Obstacles or negative weights:** Are there blocked cells (like Unique Paths II) or negative cell costs?
- **Integer overflow:** For large grids (e.g., `m, n <= 100`), path counts grow combinatorially—check whether the answer fits in a 32-bit `int` or requires `long`.

### Progression: Naive -> Bottleneck -> Pattern Pivot -> Visual Proof
- **Naive Baseline:** From `(0, 0)`, recursively branch into `(r + 1, c)` and `(r, c + 1)` until reaching `(m - 1, n - 1)`. That explores every possible path, taking `O(2^(m + n))` time.
- **Computational Bottleneck:** Stepping right-then-down lands on `(1, 1)`—the exact same cell as stepping down-then-right. Naive recursion re-computes the entire remaining grid from `(1, 1)` over and over.
- **Pattern Pivot & Why 1D Compression Works:** Define `dp[r][c]` as the number of unique paths to reach `(r, c)`. Every cell along the top row (`r = 0`) and left column (`c = 0`) has exactly `1` way to be reached. For any interior cell, `dp[r][c] = dp[r - 1][c] + dp[r][c - 1]`.
  - **Why 1D compression works from first principles:** Notice that when computing row `r`, you only ever read from the row directly above (`r - 1`) and the cell to your left (`c - 1`). If we keep a single 1D array `dp` of length `n` and update it left-to-right: before updating `dp[c]`, `dp[c]` still holds the **old value from the row above** (`dp[r - 1][c]`), while `dp[c - 1]` has *already* been updated to hold the **new value from the left** (`dp[r][c - 1]`). So `dp[c] += dp[c - 1]` gives us the exact 2D recurrence in `O(n)` space!
- **Visual Proof (Unique Paths on a `3 x 3` grid):**

| Step `(r, c)` | Source Cells | `dp[c]` Before | Update (`dp[c] + dp[c-1]`) | `dp` Row Snapshot |
| :--- | :--- | :--- | :--- | :--- |
| Init (`r = 0`) | Top border | `[1, 1, 1]` | All `1`s | `[1, 1, 1]` |
| `(1, 1)` | Top (`1`) + Left (`1`) | `1` | `1 + 1 = 2` | `[1, 2, 1]` |
| `(1, 2)` | Top (`1`) + Left (`2`) | `1` | `1 + 2 = 3` | `[1, 2, 3]` |
| `(2, 1)` | Top (`2`) + Left (`1`) | `2` | `2 + 1 = 3` | `[1, 3, 3]` |
| `(2, 2)` | Top (`3`) + Left (`3`) | `3` | `3 + 3 = 6` | `[1, 3, 6]` |

### What to Say Out Loud
> "Because we can only move down or right, the number of paths to `(r, c)` is the sum of paths to `(r - 1, c)` and `(r, c - 1)`. Computing row by row lets me compress the `m x n` table into a single 1D array of size `n`, reducing auxiliary space from `O(m * n)` to `O(n)`."

### Explicit Complexity
- **Time Complexity:** `O(m * n)` — we visit each cell once after the first row.
- **Auxiliary Space:** `O(n)` — a single 1D array representing the current row (you can even swap `m` and `n` to use `O(min(m, n))`).
- **Output Space:** `O(1)` — returns a single integer.

### Idiomatic Code (Unique Paths)

```python
def uniquePaths(m: int, n: int) -> int:
    # Guard against invalid grid dimensions
    if m <= 0 or n <= 0:
        return 0

    # dp[c] starts as row 0, where every cell has exactly 1 path (all rights)
    dp = [1] * n

    for r in range(1, m):
        # Column 0 always stays 1 (all downs), so we start at column 1
        for c in range(1, n):
            # dp[c] holds top cell (row r-1); dp[c-1] holds left cell (row r)
            dp[c] += dp[c - 1]

    return dp[-1]
```

```csharp
public int UniquePaths(int m, int n) {
    // Guard against invalid grid dimensions
    if (m <= 0 || n <= 0) return 0;

    // dp[c] starts as row 0, where every cell has exactly 1 path (all rights)
    int[] dp = new int[n];
    Array.Fill(dp, 1);

    for (int r = 1; r < m; r++) {
        // Column 0 always stays 1 (all downs), so we start at column 1
        for (int c = 1; c < n; c++) {
            // dp[c] holds top cell (row r-1); dp[c-1] holds left cell (row r)
            dp[c] += dp[c - 1];
        }
    }

    return dp[n - 1];
}
```

### Concrete Edge-Case Dry Runs (Level 2)
- **`1 x 1` Grid (`m = 1, n = 1`):** `dp = [1]`, outer loop `range(1, 1)` does not run, returns `1` (already at the destination).
- **`1 x N` or `M x 1` Grid (`m = 1, n = 4` or `m = 4, n = 1`):** Only one straight-line path exists; `dp` stays `[1, ...]` and returns `1`.
- **Zero Dimension (`m = 0` or `n = 0`):** Guard clause returns `0` immediately instead of indexing `dp[-1]`.

### ⚠️ Gotchas & Pitfalls
- **Space Optimization Trap:** In-place 1D updating works when a cell only depends on top and left. If a problem also allows diagonal moves (`dp[r - 1][c - 1]`), `dp[c - 1]` has already been overwritten, so you must save the old diagonal value in a `prev_diag` variable before updating.
- **Obstacle Handling:** In grid problems with obstacles (like Unique Paths II), you must set `dp[c] = 0` at blocked cells—including column `0`!

### Drill Problems
- **LeetCode 62: Unique Paths** (Medium)
- **LeetCode 64: Minimum Path Sum** (Medium)

---

## Level 3: 2D String DP

When a problem gives you **two strings** (`text1` and `text2`) and asks you to match, align, or transform one into the other, imagine laying `text1` down the rows and `text2` across the columns of a comparison table. Each cell `(i, j)` answers the exact same question for the prefixes `text1[0..i-1]` and `text2[0..j-1]`. By padding the table with an extra row and column of zeros at index `0` (representing an empty string), every boundary condition handles itself cleanly.

### Interview Clarification & Bounds
- **String lengths (`m`, `n`):** Up to `10^3` typically fits `O(m * n)` time cleanly.
- **Character set & case sensitivity:** Are characters lowercase ASCII, Unicode, and is `'A'` different from `'a'`?
- **Empty strings:** What if `text1` or `text2` is `""`? (LCS should return `0`; Edit Distance should return the length of the non-empty string.)
- **Return value:** Do we only need the length/cost, or do we need to reconstruct the actual subsequence?

### Progression: Naive -> Bottleneck -> Pattern Pivot -> Visual Proof
- **Naive Baseline:** Compare `text1[i]` and `text2[j]`. If they match, advance both pointers; if they differ, recursively branch into skipping `text1[i]` OR skipping `text2[j]`. Without memoization, mismatches double the work at each step, taking `O(2^(m + n))` time.
- **Computational Bottleneck:** Skipping a character in `text1` then `text2` reaches the exact same `(i + 1, j + 1)` pair as skipping `text2` then `text1`.
- **Pattern Pivot:** Define `dp[i][j]` as the LCS length of prefixes `text1[0..i-1]` and `text2[0..j-1]`.
  - If `text1[i - 1] == text2[j - 1]`, both characters are part of the common subsequence, so we take the best from both prefixes *without* these characters and add `1`: `dp[i][j] = dp[i - 1][j - 1] + 1`.
  - If they do not match, they cannot both be in the LCS at the same time, so we take the better of dropping `text1[i - 1]` or dropping `text2[j - 1]`: `dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])`.
- **Visual Proof (LCS: `text1 = "abc"`, `text2 = "ahc"`):**

| Step `(i, j)` | Characters | Match? | Transition | `dp[i][j]` | Meaning |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `(1, 1)` | `'a'`, `'a'` | Yes | `dp[0][0] + 1` | `1` | LCS of `"a"` and `"a"` is `"a"` (1) |
| `(1, 2)` | `'a'`, `'h'` | No | `max(dp[0][2], dp[1][1])` | `1` | LCS of `"a"` and `"ah"` is `1` |
| `(2, 2)` | `'b'`, `'h'` | No | `max(dp[1][2], dp[2][1])` | `1` | LCS of `"ab"` and `"ah"` is `1` |
| `(3, 3)` | `'c'`, `'c'` | Yes | `dp[2][2] + 1` | `2` | LCS of `"abc"` and `"ahc"` is `"ac"` (2) |

### What to Say Out Loud
> "I'll define `dp[i][j]` as the LCS of the first `i` characters of `text1` and first `j` characters of `text2`, using a `(m + 1) x (n + 1)` table so empty-string base cases are cleanly `0`. When characters match, I extend the diagonal `dp[i - 1][j - 1] + 1`; otherwise I take `max(dp[i - 1][j], dp[i][j - 1])`."

### Explicit Complexity
- **Time Complexity:** `O(m * n)` — we fill every cell in the `m x n` grid once.
- **Auxiliary Space:** `O(m * n)` for the 2D table (can be space-optimized to `O(min(m, n))` using two 1D rows if we do not need to reconstruct the string).
- **Output Space:** `O(1)` — returns a single integer.

### Idiomatic Code (Longest Common Subsequence)

```python
def longestCommonSubsequence(text1: str, text2: str) -> int:
    m, n = len(text1), len(text2)
    # Pad with an extra row and column of 0s so empty-prefix base cases need no special checks
    dp = [[0] * (n + 1) for _ in range(m + 1)]

    for i in range(1, m + 1):
        for j in range(1, n + 1):
            # 1-based dp[i][j] corresponds to characters text1[i - 1] and text2[j - 1]
            if text1[i - 1] == text2[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                # Characters differ: drop one character from either string and keep the best
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])

    return dp[m][n]
```

```csharp
public int LongestCommonSubsequence(string text1, string text2) {
    int m = text1.Length, n = text2.Length;
    // Pad with an extra row and column of 0s so empty-prefix base cases need no special checks
    int[,] dp = new int[m + 1, n + 1];

    for (int i = 1; i <= m; i++) {
        for (int j = 1; j <= n; j++) {
            // 1-based dp[i, j] maps to characters text1[i - 1] and text2[j - 1]
            if (text1[i - 1] == text2[j - 1]) {
                dp[i, j] = dp[i - 1, j - 1] + 1;
            } else {
                // Characters differ: take the best result from skipping either character
                dp[i, j] = Math.Max(dp[i - 1, j], dp[i, j - 1]);
            }
        }
    }

    return dp[m, n];
}
```

### Concrete Edge-Case Dry Runs (Level 3)
- **Empty String (`text1 = ""`, `text2 = "abc"`):** `m = 0`, outer loop `range(1, 1)` does not run, returns `dp[0][3] = 0`.
- **Identical Strings (`text1 = "ab"`, `text2 = "ab"`):** Every diagonal matches: `dp[1][1] = 1`, `dp[2][2] = 2`.
- **Disjoint Strings (`text1 = "abc"`, `text2 = "xyz"`):** No matches occur; every cell takes `max(0, 0) = 0`, returning `0`.

### ⚠️ Gotchas & Pitfalls
- **1-Based Matrix vs. 0-Based Strings:** Forgetting that `dp[i][j]` inspects `text1[i - 1]` and `text2[j - 1]` causes off-by-one crashes.
- **Misreading the Diagonal:** `dp[i - 1][j - 1]` processes *both* characters at once. In Edit Distance, that represents a match or replacement, whereas `dp[i - 1][j]` and `dp[i][j - 1]` represent deletion and insertion.

### Drill Problems
- **LeetCode 1143: Longest Common Subsequence** (Medium)
- **LeetCode 72: Edit Distance** (Medium)

---

## Level 4: State Machine DP

Sometimes a single number at step `i` is not enough because **your available actions depend on what mode you are currently in**. Imagine a simple turnstile or a stock trader's desk: you cannot sell a share if your hands are empty, and you cannot buy a second share if you are already holding one. Instead of trying to cram everything into one `dp[i]` array, we model **parallel timelines** at each day `i`—one variable for the best cash balance if we end the day `empty`, and another for the best cash balance if we end the day `hold`ing a share.

### Interview Clarification & Bounds
- **Array length (`N`):** Typically `1 <= N <= 10^5`. What if `prices` is empty or has only `1` day? (No transaction possible, return `0`.)
- **Price range:** Are prices non-negative integers?
- **Transaction rules:** Can we buy and sell on the same day? Is there a cooldown day (LeetCode 309) or a transaction fee?
- **Max holdings:** Can we hold at most one share at a time?

### Progression: Naive -> Bottleneck -> Pattern Pivot -> Visual Proof
- **Naive Baseline:** On each day `i`, branch on all legal actions (buy, sell, or rest) depending on whether you hold a share. That creates an `O(2^N)` decision tree.
- **Computational Bottleneck:** Many sequences of buys and sells reach day `i` with the exact same holding status (`empty` or `hold`), so we only care about the **maximum cash** in each status, not the exact history of trades that got us there.
- **Pattern Pivot:** Track two states per day:
  - `empty`: max profit at the end of day `i` while holding 0 shares (`max(empty, hold + price)`).
  - `hold`: max profit at the end of day `i` while holding 1 share (`max(hold, empty - price)`).
  - **Why `hold` starts at `-infinity`:** Before day 0, it is impossible to hold a share without having bought one. Initializing `hold` to `-infinity` guarantees you can never "sell" a phantom share on day 0.
- **Visual Proof (`prices = [7, 1, 5]`):**

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    E["💵 Empty (No Stock)"] -->|"Buy (-price)"| H["📈 Hold (1 Share)"]
    H -->|"Sell (+price)"| E
    E -->|"Rest (0)"| E
    H -->|"Hold (0)"| H

    style E fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style H fill:#e1f5fe,stroke:#0288d1,color:#01579b
```

| Day `i` | Price | `next_empty = max(empty, hold + p)` | `next_hold = max(hold, empty - p)` | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| Init | — | `0` | `-inf` | Start with 0 cash, cannot hold |
| 0 | `7` | `max(0, -inf + 7) = 0` | `max(-inf, 0 - 7) = -7` | Rest (`0`) or buy at `7` (`-7`) |
| 1 | `1` | `max(0, -7 + 1) = 0` | `max(-7, 0 - 1) = -1` | Better to buy at `1` (`-1`) than `7` |
| 2 | `5` | `max(0, -1 + 5) = 4` | `max(-1, 0 - 5) = -1` | Sell share bought at `1` for `+4` profit |

### What to Say Out Loud
> "At any day `i`, my future options only depend on whether I currently hold a share or not. I'll track two rolling states—`empty` and `hold`—and update them simultaneously each day in `O(N)` time and `O(1)` auxiliary space."

### Explicit Complexity
- **Time Complexity:** `O(N)` — one pass through `prices`.
- **Auxiliary Space:** `O(1)` — only `empty`, `hold`, `next_empty`, and `next_hold`.
- **Output Space:** `O(1)` — returns a single integer.

### Idiomatic Code (Best Time to Buy and Sell Stock II)

```python
def maxProfit(prices: list[int]) -> int:
    # Start with 0 cash; hold is -inf because holding a stock before day 0 is impossible
    empty, hold = 0, float("-inf")

    for p in prices:
        # Either stay empty, or sell the share we were holding
        next_empty = max(empty, hold + p)
        # Either keep holding, or buy today's share using our empty-state cash
        next_hold = max(hold, empty - p)
        # Commit both transitions simultaneously so today's empty does not leak into today's hold
        empty, hold = next_empty, next_hold

    # Ending empty is always >= ending while holding a share
    return int(empty)
```

```csharp
public int MaxProfit(int[] prices) {
    if (prices == null || prices.Length == 0) return 0;

    // Start with 0 cash; hold is MinValue because holding a stock before day 0 is impossible
    int empty = 0, hold = int.MinValue;

    foreach (int p in prices) {
        // Guard against int.MinValue + p underflow on the first iteration
        int nextEmpty = Math.Max(empty, hold == int.MinValue ? empty : hold + p);
        // Either keep holding, or buy today's share using our empty-state cash
        int nextHold = Math.Max(hold, empty - p);
        // Commit both states simultaneously
        empty = nextEmpty;
        hold = nextHold;
    }

    return empty;
}
```

### Concrete Edge-Case Dry Runs (Level 4)
- **Single Day (`prices = [5]`):** Day 0 sets `empty = 0`, `hold = -5`. Returns `0` (cannot buy and sell for profit).
- **Strictly Decreasing (`prices = [7, 6, 4, 3, 1]`):** `empty` stays `0` every day while `hold` improves from `-7` to `-1`. Returns `0` (smartly makes no trades).

### ⚠️ Gotchas & Pitfalls
- **Simultaneous Updates:** If you overwrite `empty` first and then compute `hold = max(hold, empty - p)`, you accidentally allow buying on the same day using the profit you just realized—which breaks cooldown rules (LeetCode 309). Always compute `next_empty` and `next_hold` before assigning.
- **Invalid State Initialization:** Initializing `hold = 0` instead of `-infinity` lets the algorithm "sell" a free phantom share on day 0.

### Drill Problems
- **LeetCode 122: Best Time to Buy and Sell Stock II** (Medium)
- **LeetCode 309: Best Time to Buy and Sell Stock with Cooldown** (Medium)

---

## Level 5: Knapsack DP

Imagine packing a backpack with a strict weight limit `W` (or making exact change for a target `amount`). Whenever a problem gives you a **pool of items/coins** and a **numeric target or capacity**, the DP state shifts from "index in an array" to **remaining or accumulated capacity `w`**.

The single most important distinction in Knapsack DP is **whether each item can be used once (0/1 Knapsack) or unlimited times (Unbounded Knapsack)**:
- **Unbounded Knapsack (Coin Change):** Loop capacity `w` **left-to-right** (`coin` up to `amount`). Why? Because when computing `dp[w]`, `dp[w - coin]` has *already* been updated during the current coin's pass—meaning you are allowed to pick the same coin again!
- **0/1 Knapsack (Partition Equal Subset Sum):** Loop capacity `w` **right-to-left** (`target` down to `num`). Why? Because `dp[w - num]` still holds the value from the *previous* item, guaranteeing each item is used at most once!

### Interview Clarification & Bounds
- **Target / Amount (`W`):** What if `amount == 0`? (Should return `0` coins.)
- **Impossible target:** What should we return if `amount` cannot be formed? (`-1` for Coin Change.)
- **Coin / item values:** Are all coin values strictly positive integers? Can `coins` be empty?
- **Unbounded vs. 0/1:** Can each coin/item be reused infinitely, or used at most once?

### Progression: Naive -> Bottleneck -> Pattern Pivot -> Visual Proof
- **Naive Baseline:** At each step, try subtracting every coin `c` from `amount` and recursively solve `minCoins(amount - c)`. With `K` coins, the recursion tree branches `K` ways per step, exploding to `O(K^amount)` time.
- **Computational Bottleneck:** Subtracting coin `1` then coin `2` reaches the exact same remaining amount (`amount - 3`) as subtracting `2` then `1`.
- **Pattern Pivot:** Define `dp[w]` as the minimum number of coins needed to make amount `w`. Initialize `dp[0] = 0` and all other `dp[w]` to `amount + 1` (acting as infinity, since even all `1`-cent coins can take at most `amount` coins). For each `coin`, sweep `w` from `coin` to `amount` left-to-right (unbounded reuse) and take `dp[w] = min(dp[w], dp[w - coin] + 1)`.
- **Visual Proof (Coin Change: `coins = [1, 2]`, `amount = 3`):**

| Pass | `w` | `dp[w]` Before | `dp[w - coin] + 1` | `dp[w]` After | Meaning |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Init | `0..3` | `[0, 4, 4, 4]` | — | `[0, 4, 4, 4]` | `4` acts as infinity (`amount + 1`) |
| `coin = 1` | `1` | `4` | `dp[0] + 1 = 1` | `1` | `1` takes 1 coin |
| `coin = 1` | `2` | `4` | `dp[1] + 1 = 2` | `2` | `2` takes two `1`s (reusing `1`) |
| `coin = 1` | `3` | `4` | `dp[2] + 1 = 3` | `3` | `3` takes three `1`s |
| `coin = 2` | `2` | `2` | `dp[0] + 1 = 1` | `1` | Better: one `2`-coin beats two `1`s |
| `coin = 2` | `3` | `3` | `dp[1] + 1 = 2` | `2` | Better: `1 + 2` takes 2 coins |

### What to Say Out Loud
> "This is an Unbounded Knapsack minimization problem. I'll define `dp[w]` as the minimum coins to form `w`, initialize `dp[0] = 0` and everything else to `amount + 1`, and iterate `w` left-to-right for each coin so coins can be reused."

### Explicit Complexity
- **Time Complexity:** `O(K * amount)` where `K` is `len(coins)`.
- **Auxiliary Space:** `O(amount)` — for the 1D `dp` array of size `amount + 1`.
- **Output Space:** `O(1)` — returns a single integer.

### Idiomatic Code (Coin Change)

```python
def coinChange(coins: list[int], amount: int) -> int:
    # Use amount + 1 as a safe sentinel for infinity (max possible coins is amount)
    dp = [amount + 1] * (amount + 1)
    dp[0] = 0  # Base case: 0 coins needed to make amount 0

    for coin in coins:
        # Left-to-right loop allows reusing the same coin multiple times (Unbounded Knapsack)
        for w in range(coin, amount + 1):
            dp[w] = min(dp[w], dp[w - coin] + 1)

    return dp[amount] if dp[amount] <= amount else -1
```

```csharp
public int CoinChange(int[] coins, int amount) {
    // Use amount + 1 as a safe sentinel for infinity to avoid int.MaxValue + 1 overflow
    int[] dp = new int[amount + 1];
    Array.Fill(dp, amount + 1);
    dp[0] = 0; // Base case: 0 coins needed to make amount 0

    foreach (int coin in coins) {
        // Left-to-right loop allows reusing the same coin multiple times (Unbounded Knapsack)
        for (int w = coin; w <= amount; w++) {
            dp[w] = Math.Min(dp[w], dp[w - coin] + 1);
        }
    }

    return dp[amount] > amount ? -1 : dp[amount];
}
```

### Concrete Edge-Case Dry Runs (Level 5)
- **`amount = 0` (`coins = [1, 2]`):** `dp[0] = 0`, loops skip (`coin > 0`), returns `0`.
- **Impossible Amount (`coins = [2]`, `amount = 3`):** `dp[2] = 1`, `dp[3]` stays `4` (`> amount`), returns `-1`.
- **Coin Larger Than Amount (`coins = [5]`, `amount = 3`):** Inner loop `range(5, 4)` does not run, `dp[3]` stays `4`, returns `-1`.

### ⚠️ Gotchas & Pitfalls
- **0/1 vs. Unbounded Loop Direction:** Sweeping `w` left-to-right allows item reuse; sweeping right-to-left enforces at-most-once usage.
- **Zero Initialization on Minimization:** Initializing `dp` to `0` instead of `amount + 1` (or infinity) causes `min(0, ...)` to stay `0` forever.
- **Combinations vs. Permutations:** Putting `coins` on the outer loop counts **combinations** (order does not matter); putting `w` on the outer loop counts **permutations** (order matters).

### Drill Problems
- **LeetCode 416: Partition Equal Subset Sum** (Medium)
- **LeetCode 322: Coin Change** (Medium)

---

## Level 6: Tree DP

In an array, "before" means `i - 1`. In a binary tree, there is no single linear index—your dependencies live **below** you in the left and right subtrees. Think of Tree DP like a company org chart where every manager asks their direct reports for a summary before reporting up to the VP. Using a **post-order traversal** (left child, right child, then current node), each subtree returns a compact tuple of optimal choices so the parent can combine them in `O(1)` time.

### Interview Clarification & Bounds
- **Tree size (`N`):** Typically up to `10^4` nodes. Could the tree be a skewed linked list of depth `N` (affecting recursion stack space)?
- **Empty tree:** What should we return if `root` is `None` / `null`? (`0`.)
- **Node values:** Can node values be negative? (In House Robber III, values are `>= 0`; in Binary Tree Maximum Path Sum, values can be negative, which changes whether you clamp negative child contributions to `0`.)

### Progression: Naive -> Bottleneck -> Pattern Pivot -> Visual Proof
- **Naive Baseline:** At each node, if you rob `node`, call `rob(node.left.left) + rob(node.left.right) + ...` (skipping children to rob grandchildren); if you skip `node`, call `rob(node.left) + rob(node.right)`. Without memoization, every node gets re-evaluated across grandchildren calls, taking `O(2^N)` time.
- **Computational Bottleneck:** Calling `rob` on children and grandchildren separately re-traverses the exact same subtrees repeatedly.
- **Pattern Pivot:** Have `dfs(node)` visit each node **exactly once** and return a pair `(rob_this, skip_this)`:
  - `rob_this = node.val + left.skip + right.skip` (if we rob `node`, we *must* skip both direct children).
  - `skip_this = max(left) + max(right)` (if we skip `node`, each child is free to be either robbed or skipped, whichever yields more!).
- **Visual Proof (House Robber III):**

| Step `Node` | Child States `(Rob, Skip)` | Node Calculation | Returned `(Rob, Skip)` |
| :--- | :--- | :--- | :--- |
| Leaf `L` (`val=3`) | `(0, 0)`, `(0, 0)` | `Rob = 3 + 0 + 0`, `Skip = 0` | `(3, 0)` |
| Leaf `R` (`val=1`) | `(0, 0)`, `(0, 0)` | `Rob = 1 + 0 + 0`, `Skip = 0` | `(1, 0)` |
| Root `P` (`val=4`) | `L=(3, 0)`, `R=(1, 0)` | `Rob = 4 + 0 + 0 = 4`<br>`Skip = max(3,0) + max(1,0) = 4` | `(4, 4)` -> Answer `4` |

### What to Say Out Loud
> "Because a parent's choice depends on whether its children were robbed, I'll run a post-order DFS where each subtree returns two numbers: the max profit if we rob that node, and the max profit if we skip it. That visits every node once in `O(N)` time and `O(H)` recursion stack space."

### Explicit Complexity
- **Time Complexity:** `O(N)` — every node in the tree is visited once.
- **Auxiliary Space:** `O(H)` — recursion call stack, where `H` is the height of the tree (`O(log N)` if balanced, `O(N)` in the worst case of a skewed tree).
- **Output Space:** `O(1)` — returns a single integer.

### Idiomatic Code (House Robber III)

```python
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right

def rob(root: "TreeNode | None") -> int:
    def dfs(node: "TreeNode | None") -> tuple[int, int]:
        # Base case: a null subtree contributes 0 whether robbed or skipped
        if not node:
            return (0, 0)

        # Post-order: gather optimal (rob, skip) pairs from both subtrees first
        left_rob, left_skip = dfs(node.left)
        right_rob, right_skip = dfs(node.right)

        # Robbing this node forces us to skip both direct children
        rob_this = node.val + left_skip + right_skip
        # Skipping this node lets each child independently pick its best option
        skip_this = max(left_rob, left_skip) + max(right_rob, right_skip)

        return (rob_this, skip_this)

    return max(dfs(root))
```

```csharp
public int Rob(TreeNode root) {
    int[] res = Dfs(root);
    return Math.Max(res[0], res[1]);
}

// Returns {rob_this, skip_this} for the subtree rooted at node
private int[] Dfs(TreeNode node) {
    // Base case: a null subtree contributes 0 whether robbed or skipped
    if (node == null) return new int[] { 0, 0 };

    // Post-order: gather optimal {rob, skip} pairs from both subtrees first
    int[] left = Dfs(node.left);
    int[] right = Dfs(node.right);

    // Robbing this node forces us to skip both direct children
    int robThis = node.val + left[1] + right[1];
    // Skipping this node lets each child independently pick its best option
    int skipThis = Math.Max(left[0], left[1]) + Math.Max(right[0], right[1]);

    return new int[] { robThis, skipThis };
}
```

### Concrete Edge-Case Dry Runs (Level 6)
- **Empty Tree (`root = None`):** `dfs(None)` returns `(0, 0)`, `max((0, 0))` returns `0`.
- **Single Node (`root = TreeNode(5)`):** `left = (0, 0)`, `right = (0, 0)` -> returns `max((5, 0)) = 5`.
- **Negative Node Values (e.g., `root = TreeNode(-5)`):** `rob_this = -5`, `skip_this = 0` -> `max(-5, 0) = 0` (correctly skips the negative node).

### ⚠️ Gotchas & Pitfalls
- **Skipping Means *Optional* Children, Not Forced Robbing:** A common bug is writing `skip_this = left_rob + right_rob`. Skipping a parent does *not* force you to rob its children—sometimes skipping both parent and child to rob a rich grandchild is better! Always use `max(left) + max(right)`.
- **Null Node Base Cases:** Returning `-infinity` for null nodes breaks sum-based recurrences; `0` is the neutral identity for House Robber III.

### Drill Problems
- **LeetCode 337: House Robber III** (Medium)
- **LeetCode 124: Binary Tree Maximum Path Sum** (Hard)
