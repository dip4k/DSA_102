# 🧶 Backtracking & Branch and Bound: Explained Simply

> *"Backtracking is exploring a maze with a ball of yarn so you can rewind when you hit a wall. Branch & Bound is doing the same thing, but keeping score so you can abandon hallways that can't possibly beat your high score."*

---

## 💥 The War Story: The Route Dispatcher Out-of-Memory Crash

At an autonomous last-mile drone delivery startup, the routing engine had to calculate valid flight paths delivering medical supplies across a city. The city airspace was partitioned into a 3D waypoint grid.

An engineer implemented the path planner using pure recursive depth-first search:
> *"Try every possible sequence of waypoints from the dispatch center to the hospital, avoiding no-fly zones."*

In sunny weather with few flight restrictions, the tests passed because paths were short.

Then came the blizzard of 2025. City authorities declared **18 emergency no-fly zones** due to construction cranes and fallen electrical lines.

When the dispatch system spun up to route emergency insulin:
1. Every time a drone route approached a no-fly zone, the naive DFS didn't prune the route at the boundary. Instead, it recursed 15 levels deeper, exploring thousands of minor trajectory variations *inside dead-end air corridors*.
2. The search tree exploded to `4^18 = 68,719,476,736` recursive function frames!
3. The server's call stack overflowed. Node.js and .NET worker pods crashed with `OutOfMemoryException`.
4. The entire dispatch system went offline during the worst emergency of the year, leaving critical hospitals stranded.

### The Fix: Pruning & Branch and Bound
The lead engineer rewrote the planner using **Constraint Pruning and Branch & Bound**:
1. **Immediate Feasibility Pruning:** The moment a waypoint came within 500 meters of a no-fly zone, the entire branch was pruned immediately.
2. **Branch & Bound Distance Cutoff:** A simple straight-line Euclidean distance to the hospital served as a lower bound. If `currentDistance + straightLineDistance >= bestCompletedRouteFoundSoFar`, the search pruned the path instantly.
3. Total explored paths dropped from **68 billion to fewer than 1,200**.
4. Path calculation time plummeted from **Out of Memory crash to 34 milliseconds**!

**The Golden Takeaway:** Pure recursion will blow up exponentially. Backtracking succeeds **only because of pruning** — slamming the door on dead ends early. Branch & Bound takes this further by using a scoreboard to abandon paths that cannot beat your current best answer.

---

## 🌽 1. The Everyday Hook: The Maze and the Yarn

Imagine stepping into a giant corn maze:
- You walk forward until you reach a fork with three paths: **Left**, **Middle**, and **Right**.
- You choose **Left** and tie a string of yarn to a post.
- You walk down that path for 50 feet and smack straight into a **dead-end wall**.
- What do you do? You don't give up and burn down the maze. You **wind up your yarn, step back to the fork, and try the Middle path**.

That 3-step action is the heartbeat of **Backtracking**:
1. **Choose:** Take a step down a potential path.
2. **Explore:** Recurse deeper into that choice.
3. **Unchoose:** Rewind your state (undo the move) so other paths can be explored cleanly!

```mermaid
flowchart TD
    Fork["🔀 Fork at Intersection"] -->|"Choose Left"| Left["⬅️ Path 1 (Left)"]
    Fork -->|"Choose Middle"| Middle["⬆️ Path 2 (Middle)"]
    Fork -->|"Choose Right"| Right["➡️ Path 3 (Right)"]
    Left -->|"Hit Wall"| Dead1["❌ Dead End! (Rewind Yarn)"]
    Middle -->|"Open Path"| Exit["✅ Valid Exit! (Success)"]
    Right -->|"Hit Wall"| Dead2["❌ Dead End! (Rewind Yarn)"]

    style Fork fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Left fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style Middle fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Right fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style Dead1 fill:#ffebee,stroke:#c62828,color:#b71c1c
    style Exit fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Dead2 fill:#ffebee,stroke:#c62828,color:#b71c1c
```

---

## 🎯 2. Spotting Backtracking & The 5 Essential Interview Variations

### How to Spot Backtracking in Unseen Problems (Pattern Triggers)
Before writing a single line of code, look for these three strong signals in an interview prompt:
1. **Small Input Bounds:** Look at the constraints. If `N <= 15` to `20` (for subsets/combinations) or `N <= 8` to `12` (for permutations/grids/N-Queens), the interviewer is practically handing you permission to use an exponential `O(2^N)` or `O(N!)` search. If `N >= 100`, Backtracking will time out—pivot to Dynamic Programming or Greedy instead.
2. **Exhaustive Search Phrasing:** Words like *"return all possible subsets"*, *"find all valid permutations"*, *"generate every valid board"*, or *"partition into all possible ways"* cannot be solved by DP alone because you must materialize every valid configuration.
3. **Incremental Constraint Checking:** You build a candidate piece by piece, and you can immediately tell when a partial candidate breaks the rules (like two queens sharing a diagonal, or a running sum exceeding `target`).

### Naive-to-Optimal Progression
- **Naive Baseline:** Generate every conceivable combination or board state blindly (e.g., all `2^(N^2)` queen placements), then validate each completed candidate at the end.
- **The Bottleneck:** Exploring dead-end subtrees all the way to the leaf nodes wastes exponential work on configurations that were already invalid at step 2.
- **Pattern Pivot (Backtracking + Pruning):** Validate constraints *as you build*. The moment a partial state violates a rule (or in Branch & Bound, can no longer beat your best score), prune the entire subtree immediately and rewind.

### The 5 Main Interview Variations

| Variation | Core Pattern | Classic FAANG Examples |
| :--- | :--- | :--- |
| **1. Subsets & Combinations** | Pick-or-Skip branching | Subsets I & II, Combination Sum |
| **2. Permutations** | Orderings with `used` tracking | Permutations I & II, Letter Combinations |
| **3. 2D Grid Puzzles** | In-place board stamping DFS | Word Search I & II, Sudoku Solver |
| **4. Constraint Placement** | O(1) conflict-set invariants | N-Queens, Sudoku (MRV heuristic) |
| **5. Branch & Bound** | Scoreboard upper/lower bound cutoffs | 0/1 Knapsack B&B, TSP MST Bound |

Let's master each variation.

---

## 📦 Variation 1: Subsets & Combinations (The Pick-or-Skip Pattern)

### The FAANG Problem
Given an integer array `nums` of unique elements, return **all possible subsets (the power set)**.

### Clarifying Bounds & Constraints
- **Input Size:** Typically `0 <= nums.Length <= 10` (or `<= 15`), so `2^N` subsets fit in memory.
- **Uniqueness:** All elements in `nums` are distinct; the output must not contain duplicate subsets, and subset order does not matter.
- **Edge Cases:** Empty array `[]` returns `[[]]`; single element `[5]` returns `[[], [5]]`.

### Naive-to-Optimal Progression
- **Naive Baseline:** Generate all `2^N` bitmasks from `0` to `2^N - 1`, scanning all `N` bits for each mask (`O(N * 2^N)`), or repeatedly clone existing lists in a loop.
- **Pattern Pivot:** Use a DFS decision tree with a `startIndex` pointer so we only move forward, never revisiting earlier elements or generating duplicate orderings like `[1, 2]` and `[2, 1]`.

### What to Say Out Loud
> *"Since we need every subset and `N` is small, this is an exhaustive search over `2^N` states. I'll use backtracking with a `startIndex` cursor so each element is considered once in forward order, copying the current path into the result at every node."*

### The Intuitive Hook: The Light Switch
For every number in the array, you have a light switch:
- Turn it **ON**: Include the number in your current subset.
- Turn it **OFF**: Skip the number.
- At index `i`, branch into two: one branch including `nums[i]`, one branch skipping `nums[i]`.

```mermaid
flowchart TD
    Root["📦 [] (Index 0: num = 1)"] -->|"Include 1"| Inc1["✅ [1] (Index 1: num = 2)"]
    Root -->|"Skip 1"| Skip1["⏭️ [] (Index 1: num = 2)"]
    Inc1 -->|"Include 2"| S12["🎯 [1, 2]"]
    Inc1 -->|"Skip 2"| S1["🎯 [1]"]
    Skip1 -->|"Include 2"| S2["🎯 [2]"]
    Skip1 -->|"Skip 2"| S0["🎯 []"]

    style Root fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Inc1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Skip1 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style S12 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style S1 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style S2 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style S0 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
```

### C# (.NET 8/9) Code
```csharp
namespace Paradigms.Backtracking;

public static class SubsetsSolver
{
    public static IList<IList<int>> Subsets(int[] nums)
    {
        var result = new List<IList<int>>();
        var current = new List<int>();
        Backtrack(0, nums, current, result);
        return result;
    }

    private static void Backtrack(int startIndex, int[] nums, List<int> current, List<IList<int>> result)
    {
        // Every state in the decision tree is a valid subset
        result.Add(new List<int>(current));

        for (int i = startIndex; i < nums.Length; i++)
        {
            // 1. CHOOSE
            current.Add(nums[i]);

            // 2. EXPLORE
            Backtrack(i + 1, nums, current, result);

            // 3. UNCHOOSE (Rewind yarn)
            current.RemoveAt(current.Count - 1);
        }
    }
}
```

### Python (3.11+) Code
```python
from typing import List

def subsets(nums: List[int]) -> List[List[int]]:
    result = []
    current = []

    def backtrack(start_index: int) -> None:
        result.append(list(current))

        for i in range(start_index, len(nums)):
            # 1. CHOOSE
            current.append(nums[i])
            # 2. EXPLORE
            backtrack(i + 1)
            # 3. UNCHOOSE
            current.pop()

    backtrack(0)
    return result
```

### Complexity Analysis
- **Time Complexity:** `O(N * 2^N)`. There are `2^N` subsets, and copying `current` into `result` takes up to `O(N)` per subset.
- **Auxiliary Space:** `O(N)` for the recursion call stack and the `current` path buffer (excluding the returned output).
- **Output Space:** `O(N * 2^N)` to store all `2^N` subsets of average length `N / 2`.

### Concrete Edge-Case Dry Run (`nums = []` and `nums = [7]`)
| Case | Step | `startIndex` | `current` | Action |
| :--- | :--- | :--- | :--- | :--- |
| `nums = []` | Step 1 | `0` | `[]` | Record `[]`; loop `0 < 0` does not run -> returns `[[]]`. |
| `nums = [7]` | Step 1 | `0` | `[]` | Record `[]`; choose `7` -> recurse with `startIndex = 1`. |
| `nums = [7]` | Step 2 | `1` | `[7]` | Record `[7]`; loop `1 < 1` ends -> pop `7` -> returns `[[], [7]]`. |

---

## 🔀 Variation 2: Permutations (Orderings with Tracking)

### The FAANG Problem
Given an array `nums` of distinct integers, return **all possible permutations** (all unique orderings).

### Clarifying Bounds & Constraints
- **Input Size:** Typically `1 <= nums.Length <= 8` (since `8! = 40,320`, whereas `12! > 4.7 * 10^8` would time out).
- **Uniqueness:** All integers in `nums` are distinct. (If duplicates existed, we would sort first and skip identical adjacent unused items.)
- **Edge Cases:** Empty array `[]` returns `[[]]`; single element `[4]` returns `[[4]]`.

### Naive-to-Optimal Progression
- **Naive Baseline:** Generate all `N^N` sequences of length `N` allowing repeats, then filter out sequences with duplicate indices.
- **Pattern Pivot:** Maintain a `used` boolean array so we only pick unused elements at each depth, shrinking the branching factor from `N` to `N - 1`, `N - 2`, ..., `1`.

### What to Say Out Loud
> *"Permutations care about order, so unlike subsets we iterate from index `0` at every depth and use a `used` boolean array to skip elements already in our current path. Once the path reaches length `N`, we snapshot it and rewind state on return."*

### The Intuitive Hook: The Hat Draw
Imagine drawing names out of a hat:
- Any unused name can be drawn next.
- Keep a boolean array `used[i]` or swap in-place to ensure no number is used twice in the same permutation.

### C# (.NET 8/9) Code
```csharp
namespace Paradigms.Backtracking;

public static class PermutationsSolver
{
    public static IList<IList<int>> Permute(int[] nums)
    {
        var result = new List<IList<int>>();
        var current = new List<int>();
        bool[] used = new bool[nums.Length];
        Backtrack(nums, used, current, result);
        return result;
    }

    private static void Backtrack(int[] nums, bool[] used, List<int> current, List<IList<int>> result)
    {
        if (current.Count == nums.Length)
        {
            result.Add(new List<int>(current));
            return;
        }

        for (int i = 0; i < nums.Length; i++)
        {
            if (used[i]) continue; // Prune: Already selected

            // 1. CHOOSE
            used[i] = true;
            current.Add(nums[i]);

            // 2. EXPLORE
            Backtrack(nums, used, current, result);

            // 3. UNCHOOSE
            current.RemoveAt(current.Count - 1);
            used[i] = false;
        }
    }
}
```

### Python (3.11+) Code
```python
from typing import List

def permute(nums: List[int]) -> List[List[int]]:
    result = []
    current = []
    used = [False] * len(nums)

    def backtrack() -> None:
        # Base case: current permutation has all N elements
        if len(current) == len(nums):
            result.append(list(current))
            return

        for i in range(len(nums)):
            # Prune: skip elements already chosen in the active branch
            if used[i]:
                continue

            # 1. CHOOSE: mark index i as used and append its value
            used[i] = True
            current.append(nums[i])

            # 2. EXPLORE: recurse to fill the next position
            backtrack()

            # 3. UNCHOOSE: restore state so sibling branches can reuse nums[i]
            current.pop()
            used[i] = False

    backtrack()
    return result
```

### Complexity Analysis
- **Time Complexity:** `O(N * N!)`. There are `N!` permutations, and copying `current` at each leaf takes `O(N)` (plus `O(N)` loop work across internal nodes).
- **Auxiliary Space:** `O(N)` for the `used` array, `current` buffer, and recursion stack depth `N`.
- **Output Space:** `O(N * N!)` to store all `N!` permutations of length `N`.

### Concrete Edge-Case Dry Run (`nums = [1]` and `nums = [1, 2]`)
| Case | Step | `current` | `used` | Action |
| :--- | :--- | :--- | :--- | :--- |
| `nums = [1]` | Step 1 | `[]` | `[F]` | Choose `1` -> `[1]`, `used=[T]` -> hit base case, record `[1]`, unchoose -> `[[1]]`. |
| `nums = [1, 2]` | Step 1 | `[1]` | `[T, F]` | `i=0` pruned (`used[0]=True`); choose `2` -> `[1, 2]`, record `[1, 2]`. |
| `nums = [1, 2]` | Step 2 | `[]` | `[F, F]` | Rewind both; next top-level branch chooses `2` then `1` -> record `[2, 1]`. |

---

## 🔤 Variation 3: 2D Grid Exploration (Word Search)

### The FAANG Problem
Given an `m x n` grid of characters and a string `word`, return `true` if `word` exists in the grid (moving horizontally or vertically without reusing the same cell twice in a word).

### Clarifying Bounds & Constraints
- **Grid & Word Size:** Typically `1 <= m, n <= 6` and `1 <= word.Length <= 15`.
- **Character Set & Re-use:** Case-sensitive letters; a cell cannot be visited more than once in the same path, but *can* be reused across different starting attempts.
- **Edge Cases:** Empty `word` returns `true`; empty `board` returns `false`; `1 x 1` grid `[['A']]` with `"A"` returns `true`, `"B"` returns `false`.

### Naive-to-Optimal Progression
- **Naive Baseline:** Allocate a fresh `visited[m][n]` matrix for every starting cell and explore all paths of length `L` without early character mismatch pruning.
- **Pattern Pivot:** Prune immediately when `board[r][c] != word[index]`, and stamp `board[r][c] = '#'` in-place so we eliminate `O(m * n)` auxiliary visited-matrix allocations.

### What to Say Out Loud
> *"I'll scan the grid for cells matching `word[0]` and launch a 4-directional DFS. To avoid allocating a `visited` matrix, I'll temporarily stamp each visited cell with `'#'` and restore its original character when backtracking so other paths aren't corrupted."*

### The Intuitive Hook: In-Place Board Stamping
Instead of allocating a separate `visited[m][n]` boolean matrix, stamp the grid in-place:
1. When you step on a cell, save its character `char temp = board[r][c]`.
2. Stamp it with `#` so subsequent recursive calls know it is occupied.
3. Explore the 4 neighbors (Up, Down, Left, Right).
4. When backtracking, **un-stamp** the cell by restoring `board[r][c] = temp`!

| Step | Board State (`(0,0)` Cell) | Action Taken |
| :--- | :--- | :--- |
| **Step 1: Initial Grid** | `[['A','B','C'], ['S','F','C'], ['A','D','E']]` | Match `'A'` at `(0, 0)`. |
| **Step 2: Choose (Stamp)** | `[['#','B','C'], ['S','F','C'], ['A','D','E']]` | Save `'A'`, stamp `'#'` so DFS cannot revisit `(0, 0)`. |
| **Step 3: Unchoose (Restore)** | `[['A','B','C'], ['S','F','C'], ['A','D','E']]` | Restore `'A'` when returning so other start cells can use it. |

### C# (.NET 8/9) Code
```csharp
namespace Paradigms.Backtracking;

public static class WordSearchSolver
{
    public static bool Exist(char[][] board, string word)
    {
        int rows = board.Length;
        int cols = board[0].Length;

        for (int r = 0; r < rows; r++)
        {
            for (int c = 0; c < cols; c++)
            {
                if (Dfs(board, word, r, c, 0)) return true;
            }
        }

        return false;
    }

    private static bool Dfs(char[][] board, string word, int r, int c, int index)
    {
        if (index == word.Length) return true; // Found entire word!

        // Bounds and character match check (PRUNING)
        if (r < 0 || r >= board.Length || c < 0 || c >= board[0].Length || board[r][c] != word[index])
        {
            return false;
        }

        // 1. CHOOSE: Stamp cell to mark as visited
        char temp = board[r][c];
        board[r][c] = '#';

        // 2. EXPLORE: 4 directions
        bool found = Dfs(board, word, r + 1, c, index + 1) ||
                     Dfs(board, word, r - 1, c, index + 1) ||
                     Dfs(board, word, r, c + 1, index + 1) ||
                     Dfs(board, word, r, c - 1, index + 1);

        // 3. UNCHOOSE: Restore cell for other search paths
        board[r][c] = temp;

        return found;
    }
}
```

### Python (3.11+) Code
```python
from typing import List

def exist(board: List[List[str]], word: str) -> bool:
    rows, cols = len(board), len(board[0])

    def dfs(r: int, c: int, index: int) -> bool:
        if index == len(word):
            return True

        if r < 0 or r >= rows or c < 0 or c >= cols or board[r][c] != word[index]:
            return False

        temp = board[r][c]
        board[r][c] = "#"  # Stamp

        found = (dfs(r + 1, c, index + 1) or
                 dfs(r - 1, c, index + 1) or
                 dfs(r, c + 1, index + 1) or
                 dfs(r, c - 1, index + 1))

        board[r][c] = temp  # Un-stamp
        return found

    for r in range(rows):
        for c in range(cols):
            if dfs(r, c, 0):
                return True

    return False
```

### Complexity Analysis
- **Time Complexity:** `O(M * N * 3^L)`, where `M x N` is the grid size and `L` is `word.Length`. From each starting cell, the first step has 4 directions and every subsequent step has at most 3 unvisited directions (since we cannot step back onto the stamped `#` parent).
- **Auxiliary Space:** `O(L)` for the recursion call stack (in-place `#` stamping avoids a separate `O(M * N)` visited matrix).
- **Output Space:** `O(1)` since we only return a boolean.

### Concrete Edge-Case Dry Run (`1 x 1` Grid & Missing Character)
| Case | Step | Cell `(r, c)` | `index` | Action |
| :--- | :--- | :--- | :--- | :--- |
| `board=[['A']], word="A"` | Step 1 | `(0, 0)` | `0` | Matches `'A'`, stamp `'#'`, recurse `index=1` -> `index == 1` returns `true`, restore `'A'`. |
| `board=[['A']], word="AB"` | Step 1 | `(0, 0)` | `0` | Matches `'A'`, stamp `'#'`, all 4 neighbors out of bounds at `index=1` -> restore `'A'`, return `false`. |

---

## ♟️ Variation 4: Constraint Placement (N-Queens)

### The FAANG Problem
Place `N` chess queens on an `N x N` board such that **no two queens attack each other**.

### Clarifying Bounds & Constraints
- **Input Size:** Typically `1 <= N <= 9` (for `N = 9`, there are 352 solutions; `N > 12` grows super-exponentially).
- **Output Requirement:** Return all distinct board configurations (`'.'` for empty, `'Q'` for queen).
- **Edge Cases:** `N <= 0` returns `[]`; `N = 1` returns `[["Q"]]`; `N = 2` and `N = 3` have **zero** valid solutions and return `[]`.

### Naive-to-Optimal Progression
- **Naive Baseline:** Choose `N` squares out of `N^2` (`C(N^2, N)`), then scan the entire board for row, column, and diagonal attacks at each leaf.
- **Pattern Pivot:** Place exactly one queen per row (eliminating row conflicts by design) and track `cols`, `diag1 (row - col)`, and `diag2 (row + col)` in `HashSet`s for `O(1)` conflict pruning before recursing.

### What to Say Out Loud
> *"Because each row can hold at most one queen, I'll recurse row by row and only try columns not under attack. Using three sets for columns, `row - col` diagonals, and `row + col` anti-diagonals gives `O(1)` conflict checks before we ever step into the next row."*

### The Intuitive Hook: Diagonal Math
- Rows are handled naturally: place exactly 1 queen per row.
- Columns: track with a set `cols`.
- Diagonals:
  - Top-left to bottom-right diagonal: `row - col` is constant!
  - Top-right to bottom-left anti-diagonal: `row + col` is constant!
- Checking whether a square is under attack takes **`O(1)` time**!

| Row | Placement | Tracked Conflict Sets (`cols`, `diag1 = r - c`, `diag2 = r + c`) | Outcome |
| :--- | :--- | :--- | :--- |
| **Row 0** | `[ Q, ., ., . ]` at `(0, 0)` | `cols={0}`, `diag1={0}`, `diag2={0}` | Valid, recurse to Row 1 |
| **Row 1** | `[ ., ., Q, . ]` at `(1, 2)` | `cols={0, 2}`, `diag1={0, -1}`, `diag2={0, 3}` | Valid, recurse to Row 2 |
| **Row 2** | Try cols `0..3` | Col `0` (`cols`), Col `1` (`diag1=-1`, `diag2=3`), Col `2` (`cols`), Col `3` (`diag1=-1`) | All blocked -> Prune & Backtrack! |

### C# (.NET 8/9) Code
```csharp
namespace Paradigms.Backtracking;

public static class NQueensSolver
{
    public static IList<IList<string>> SolveNQueens(int n)
    {
        var results = new List<IList<string>>();
        if (n <= 0) return results;

        char[][] board = new char[n][];
        for (int r = 0; r < n; r++)
        {
            board[r] = new char[n];
            Array.Fill(board[r], '.');
        }

        var cols = new HashSet<int>();
        var diag1 = new HashSet<int>(); // row - col
        var diag2 = new HashSet<int>(); // row + col

        Backtrack(0, n, board, cols, diag1, diag2, results);
        return results;
    }

    private static void Backtrack(
        int row,
        int n,
        char[][] board,
        HashSet<int> cols,
        HashSet<int> diag1,
        HashSet<int> diag2,
        List<IList<string>> results)
    {
        if (row == n)
        {
            var snapshot = new List<string>(n);
            for (int r = 0; r < n; r++) snapshot.Add(new string(board[r]));
            results.Add(snapshot);
            return;
        }

        for (int col = 0; col < n; col++)
        {
            int d1 = row - col;
            int d2 = row + col;

            // O(1) invariant pruning: skip any square under attack
            if (cols.Contains(col) || diag1.Contains(d1) || diag2.Contains(d2))
                continue;

            // 1. CHOOSE
            board[row][col] = 'Q';
            cols.Add(col);
            diag1.Add(d1);
            diag2.Add(d2);

            // 2. EXPLORE
            Backtrack(row + 1, n, board, cols, diag1, diag2, results);

            // 3. UNCHOOSE
            board[row][col] = '.';
            cols.Remove(col);
            diag1.Remove(d1);
            diag2.Remove(d2);
        }
    }
}
```

### Python (3.11+) Code
```python
from typing import List, Set

def solve_n_queens(n: int) -> List[List[str]]:
    if n <= 0:
        return []

    results: List[List[str]] = []
    board = [["."] * n for _ in range(n)]
    cols: Set[int] = set()
    diag1: Set[int] = set()  # row - col
    diag2: Set[int] = set()  # row + col

    def backtrack(row: int) -> None:
        if row == n:
            results.append(["".join(r) for r in board])
            return

        for col in range(n):
            d1, d2 = row - col, row + col
            # O(1) invariant pruning: skip squares under attack
            if col in cols or d1 in diag1 or d2 in diag2:
                continue

            # 1. CHOOSE
            board[row][col] = "Q"
            cols.add(col)
            diag1.add(d1)
            diag2.add(d2)

            # 2. EXPLORE
            backtrack(row + 1)

            # 3. UNCHOOSE
            board[row][col] = "."
            cols.remove(col)
            diag1.remove(d1)
            diag2.remove(d2)

    backtrack(0)
    return results
```

### Complexity Analysis
- **Time Complexity:** `O(N!)` upper bound. Row 0 has `N` choices, row 1 has at most `N - 2`, row 2 has at most `N - 4`, and diagonal pruning cuts the actual tree far smaller than `N!`. Copying each valid board adds `O(N^2)` per solution.
- **Auxiliary Space:** `O(N^2)` for the `N x N` `board` array (plus `O(N)` for the recursion stack and the three conflict sets).
- **Output Space:** `O(S * N^2)`, where `S` is the number of valid `N`-Queens solutions.

### Concrete Edge-Case Dry Run (`N = 2` and `N = 3`)
| Case | Row `0` Choice | Row `1` Options | Row `2` Options | Final Outcome |
| :--- | :--- | :--- | :--- | :--- |
| `N = 2` | `(0, 0)` | Col `0` (`cols`), Col `1` (`diag1=0`) both blocked | — | Backtracks; tries `(0, 1)` -> Row `1` blocked -> returns `[]`. |
| `N = 3` | `(0, 0)` | Only `(1, 2)` is safe | Cols `0, 1, 2` all blocked by `(0,0)` or `(1,2)` | Every Row `0` start hits a dead end by Row `2` -> returns `[]`. |

---

## 🏷️ Variation 5: Branch and Bound (Knapsack with Greedy Ceiling)

### Clarifying Bounds & Constraints
- **Capacity & Item Bounds:** `capacity >= 0`, `weights.Length == values.Length`, and item weights must be non-negative (`weights[i] >= 0`).
- **Zero/Negative Weight Guard:** A naive `value / weight` ratio will throw `ZeroDivisionError` in Python or produce `Infinity`/`NaN` in C# if `weights[i] <= 0`. Always validate negative weights and handle `weight == 0` items up front (any zero-weight item with positive value can be taken for free before starting the search).
- **Edge Cases:** `capacity <= 0` or empty arrays return `0`; items with `weight == 0` and `value > 0` add directly to `baseValue` even when `capacity == 0` (unless `capacity < 0`).

### Naive-to-Optimal Progression
- **Naive Baseline:** Pure 0/1 backtracking explores all `2^N` take-or-skip branches without any score cutoff.
- **Pattern Pivot:** Sort items by `value / weight` descending and compute a **fractional greedy upper bound** for the remaining capacity. If `upperBound <= bestValue`, prune the entire branch immediately.

### What to Say Out Loud
> *"For Branch & Bound, I'll first handle any zero-weight items safely so we never divide by zero, then sort remaining items by value-to-weight ratio. At each node, I'll compute an optimistic fractional knapsack ceiling—if it can't beat `bestValue`, I'll prune the subtree."*

### The Intuitive Hook: The Scoreboard Cut
Suppose you are filling a backpack with items to maximize value:
- Best completed backpack found so far = **\$200**.
- You are evaluating a partial choice currently worth **\$80**.
- Even if you filled all remaining space with the best items fractionally, the maximum possible theoretical bound is only **\$170**.
- **The B&B Cutoff:** Why bother recursing down this branch? It mathematically **cannot beat \$200**. Prune it immediately!

### C# (.NET 8/9) Code
```csharp
namespace Paradigms.Backtracking;

public static class KnapsackBranchAndBound
{
    public static int MaxValue(int capacity, int[] weights, int[] values)
    {
        if (capacity < 0 || weights.Length == 0 || weights.Length != values.Length)
            return 0;

        int baseValue = 0;
        var positiveItems = new List<(int Weight, int Value, double Ratio)>();

        for (int i = 0; i < weights.Length; i++)
        {
            // Guard against negative or zero weights before dividing for ratio
            if (weights[i] < 0)
                throw new ArgumentException("Item weights must be non-negative.", nameof(weights));

            if (weights[i] == 0)
            {
                if (values[i] > 0) baseValue += values[i];
                continue;
            }

            positiveItems.Add((weights[i], values[i], (double)values[i] / weights[i]));
        }

        if (capacity == 0 || positiveItems.Count == 0)
            return baseValue;

        // Sort items by value-to-weight ratio descending for tightest fractional upper bound
        var items = positiveItems
            .OrderByDescending(x => x.Ratio)
            .ToArray();

        int n = items.Length;
        int bestValue = 0;

        void Dfs(int index, int currentWeight, int currentValue)
        {
            if (currentValue > bestValue)
                bestValue = currentValue;

            if (index == n) return;

            // Compute optimistic fractional upper bound for remaining capacity
            double upperBound = ComputeUpperBound(index, currentWeight, currentValue, capacity, items);
            if (upperBound <= bestValue)
                return; // Branch & Bound cutoff: cannot beat bestValue

            // 1. CHOOSE: Take item if it fits
            if (currentWeight + items[index].Weight <= capacity)
            {
                Dfs(index + 1, currentWeight + items[index].Weight, currentValue + items[index].Value);
            }

            // 2. SKIP: Leave item
            Dfs(index + 1, currentWeight, currentValue);
        }

        Dfs(0, 0, 0);
        return baseValue + bestValue;
    }

    private static double ComputeUpperBound(
        int index,
        int currentWeight,
        int currentValue,
        int capacity,
        (int Weight, int Value, double Ratio)[] items)
    {
        double bound = currentValue;
        int remCap = capacity - currentWeight;

        for (int i = index; i < items.Length && remCap > 0; i++)
        {
            if (items[i].Weight <= remCap)
            {
                remCap -= items[i].Weight;
                bound += items[i].Value;
            }
            else
            {
                bound += remCap * items[i].Ratio;
                break;
            }
        }

        return bound;
    }
}
```

### Python (3.11+) Code
```python
from typing import List

def knapsack_branch_and_bound(capacity: int, weights: List[int], values: List[int]) -> int:
    if capacity < 0 or not weights or len(weights) != len(values):
        return 0

    base_value = 0
    positive_items = []

    for w, v in zip(weights, values):
        # Guard against negative or zero weights before computing v / w
        if w < 0:
            raise ValueError("Item weights must be non-negative.")
        if w == 0:
            if v > 0:
                base_value += v
            continue
        positive_items.append((w, v))

    if capacity == 0 or not positive_items:
        return base_value

    # Sort by value/weight ratio descending for the tightest fractional ceiling
    items = sorted(
        positive_items,
        key=lambda item: item[1] / item[0],
        reverse=True,
    )
    n = len(items)
    best_value = 0

    def upper_bound(index: int, curr_weight: int, curr_value: int) -> float:
        bound = float(curr_value)
        rem_cap = capacity - curr_weight
        for i in range(index, n):
            w, v = items[i]
            if w <= rem_cap:
                rem_cap -= w
                bound += v
            else:
                bound += rem_cap * (v / w)
                break
        return bound

    def dfs(index: int, curr_weight: int, curr_value: int) -> None:
        nonlocal best_value
        if curr_value > best_value:
            best_value = curr_value

        if index == n:
            return

        # Branch & Bound cutoff: abandon branch if ceiling cannot beat best_value
        if upper_bound(index, curr_weight, curr_value) <= best_value:
            return

        w, v = items[index]
        if curr_weight + w <= capacity:
            dfs(index + 1, curr_weight + w, curr_value + v)

        dfs(index + 1, curr_weight, curr_value)

    dfs(0, 0, 0)
    return base_value + best_value
```

### Complexity Analysis
- **Time Complexity:** `O(N * 2^N)` worst-case (if no branches are pruned, each of up to `2^N` states runs an `O(N)` upper-bound scan), preceded by `O(N log N)` sorting. In practice, tight fractional bounds prune the vast majority of branches.
- **Auxiliary Space:** `O(N)` for the sorted `items` list and recursion call stack depth `N`.
- **Output Space:** `O(1)` since only the scalar `bestValue` integer is returned.

### Concrete Edge-Case Dry Run (`capacity = 0` & Zero-Weight Item)
| Case | Step | Item `(w, v)` | Action |
| :--- | :--- | :--- | :--- |
| `capacity = 0, weights = [2, 3], values = [10, 20]` | Step 1 | — | `positiveItems` has 2 items, but `capacity == 0` triggers early return -> `0`. |
| `capacity = 5, weights = [0, 5], values = [15, 20]` | Step 1 | `(0, 15)` | Zero-weight guard adds `15` to `baseValue` without dividing by `0`. |
| `capacity = 5, weights = [0, 5], values = [15, 20]` | Step 2 | `(5, 20)` | DFS picks `(5, 20)` -> `bestValue = 20` -> returns `15 + 20 = 35`. |

---

## 📊 Summary Comparison: Backtracking Variations

| Variation | Branching Factor | Depth | Time Complexity | Auxiliary Space | Output Space | Typical Pruning Strategy | Key State Restored |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Subsets** | 2 (Include / Skip) | `N` | `O(N * 2^N)` | `O(N)` | `O(N * 2^N)` | Index boundary | `current.RemoveAt(last)` |
| **Permutations** | `N - current` | `N` | `O(N * N!)` | `O(N)` | `O(N * N!)` | `used[i]` boolean check | `used[i] = false` |
| **Word Search** | 4 (Up/Down/Left/Right) | `L` (Word Length) | `O(M * N * 3^L)` | `O(L)` | `O(1)` | Boundary + Char match | `board[r][c] = temp` |
| **N-Queens** | `N` (Columns) | `N` (Rows) | `O(N!)` | `O(N^2)` | `O(S * N^2)` | HashSets (`col`, `d1`, `d2`) | `sets.Remove(...)` |
| **Branch & Bound** | 2 (Take / Leave) | `N` | `O(N * 2^N)` worst-case | `O(N)` | `O(1)` | Optimistic ceiling `<= best` | Track `bestValue` |
