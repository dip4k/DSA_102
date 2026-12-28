# 📘 WEEK 13 DAY 2: CLASSIC BACKTRACKING PROBLEMS — THE SENIOR INTERVIEW PLAYBOOK

> 🧭 **Navigation:** [← Previous Day](Week_13_Day_01_Backtracking_Fundamentals_Instructional.md) • [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [Next Day: Branch and Bound →](Week_13_Day_03_Branch_And_Bound_Instructional.md)
> 
> 💡 **Instructor Note:** *Day 2 moves from basic list permutations into multi-dimensional constraint satisfaction. Master the critical architectural distinction between EXHAUSTIVE ENUMERATION (finding ALL solutions, e.g. N-Queens LC 51) and SHORT-CIRCUIT TARGET SEARCH (stopping immediately on the FIRST valid solution via boolean bubbling, e.g. Sudoku Solver LC 37, Word Search LC 79).*

---

## 🎯 LEARNING OBJECTIVES

*By the end of this module, you will be able to:*

- 👑 **Solve** N-Queens (LC 51) using row-by-row placement and `O(1)` diagonal math (`r - c` and `r + c`).
- 🧩 **Implement** an optimal Sudoku Solver (LC 37) terminating instantaneously on the first valid solution using boolean bubble returns.
- 🗺️ **Master** In-Place Grid Masking in Word Search (LC 79) to eliminate auxiliary heap allocations during 4-directional DFS.
- ⚖️ **Disambiguate** Exhaustive Search (`void` backtrack) versus Target Search (`bool` backtrack).
- 🛑 **Avoid** the 4 classic interview traps: negative array indexing on `r - c`, leaking grid mask characters on failed paths, overwriting solved Sudoku boards, and quadratic string creation.
- 🎙️ **Deliver** the exact 3-sentence verbal talk track before writing code in a FAANG interview.
- ⚡ **Ship** production-grade C# (.NET 8/9) and Python (3.11+) implementations with zero unnecessary memory allocations.

---

## 🎬 PILLAR 1: THE 60-SECOND HOOK & EVERYDAY ANALOGIES

### Analogy 1: The Royal Diplomat Chessboard (N-Queens)

Imagine you are the chief of protocol at a royal summit. You have **8 foreign queens** sitting in a great hall arranged as an `8 x 8` chessboard. Every queen is armed with an invisible laser beam that fires across her entire **row**, her entire **column**, and both of her **diagonals**.

If any queen can see another queen, war breaks out!

How many ways can you place 8 queens on 64 squares? If you try every combination of 8 squares out of 64 (`64 choose 8`), that is **4,426,165,368** possibilities. Even a fast computer evaluating every leaf will stall.

How does an intelligent human place them?
1. You know every row **must** have exactly one queen.
2. Put Queen 0 in Row 0, Column 0.
3. Move to Row 1. Can you put Queen 1 in Column 0? No (Column 0 is blocked). Column 1? No (Diagonal is blocked). Put her in Column 2!
4. The instant a square is threatened, **you don't even consider it**.

Notice how dramatically pruning shrinks the search space for an `8 x 8` board:
- **Naive 64-square placement:** 4.4 billion states.
- **Row-by-row placement (`8!`):** 40,320 states.
- **Row-by-row with `O(1)` column and diagonal pruning:** only 2,057 states explored (over 99.999% of dead-end branches are cut off before they ever start!).

---

### Analogy 2: The Sunday Newspaper Pencil (Sudoku & Word Search)

When you solve a Sudoku puzzle in the Sunday paper, you don't write down a digit in dark permanent ink. You write with a **light pencil**.

You pick an empty cell, lightly pencil in `'5'`. You move to the next cell. If three steps later you realize that no digit from `'1'` to `'9'` is legal, what do you do?

You don't throw the newspaper in the trash! You take your eraser, rub out the `'5'`, and pencil in `'6'`.

And notice the fundamental goal difference:
- In N-Queens, the royal court wants a catalog of **all valid layouts**.
- In Sudoku, the newspaper editor only asks: **"Can you fill the board?"** You find ONE valid configuration, drop your pencil, shout "Done!", and **stop the clock immediately**!

---

## 🪜 PILLAR 2: THE SCAFFOLDING LADDER & TOY NAPKIN TRACES

Let's climb from 4-Queens to Sudoku cell verification and grid word search.

```mermaid
flowchart BT
    L1["🪜 Level 1: N-Queens (LC 51)<br/>Row-by-Row + O(1) Column/Diagonal Hashing"] --> L2["✏️ Level 2: Sudoku Solver (LC 37)<br/>Constraint Checking + Boolean Short-Circuit"]
    L2 --> L3["🔍 Level 3: Word Search (LC 79)<br/>2D Grid DFS with In-Place Character Masking"]

    style L1 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style L2 fill:#fff3e0,stroke:#f57c00,color:#e65100
    style L3 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

---

### Level 1: N-Queens (LeetCode 51) — First-Principles Math & 4x4 Napkin Trace

Let's trace `N = 4` on a `4 x 4` board. Because every row must hold exactly one queen, we place queens row-by-row (`r = 0, 1, 2, 3`), which eliminates row conflicts automatically.

#### Why `r - c` and `r + c` Identify Diagonals in `O(1)`
Instead of scanning the board in `O(N)` time to check if another queen sits on a diagonal, we can use simple arithmetic:
- **Column `c`:** Tracked directly with `cols[c]`.
- **Main Diagonal (`\`):** When you move one step down-right (`r + 1`, `c + 1`), both `r` and `c` increase by `1`. Their difference stays unchanged: `(r + 1) - (c + 1) = r - c`. Every square on the same `\` diagonal shares the exact same `r - c` value! Because `r - c` ranges from `-(N - 1)` to `(N - 1)`, we add `N - 1` (`r - c + N - 1`) to shift it into safe non-negative array indices `[0 ... 2N - 2]`.
- **Anti-Diagonal (`/`):** When you move one step down-left (`r + 1`, `c - 1`), `r` increases by `1` while `c` decreases by `1`. Their sum stays unchanged: `(r + 1) + (c - 1) = r + c`. Every square on the same `/` diagonal shares the exact same `r + c` value, ranging from `0` to `2N - 2`.

#### Step-by-Step 4x4 Trace

| Step | Row | Try Col | Conflict Check (`col`, `r - c`, `r + c`) | Action |
| :--- | :--- | :--- | :--- | :--- |
| **1** | `0` | `0` | `col=0`, `d1=0`, `d2=0` are all free | Place `Q` at `(0, 0)` |
| **2** | `1` | `0, 1` | Col `0` blocked (`col=0`); Col `1` blocked (`d1=1-1=0`) | Skip `0` and `1` |
| **3** | `1` | `2` | `col=2`, `d1=-1`, `d2=3` are all free | Place `Q` at `(1, 2)` |
| **4** | `2` | `0..3` | `0`: `col=0`; `1`: `d2=3`; `2`: `col=2`; `3`: `d1=-1` | Dead end! Backtrack to Row `1` |
| **5** | `1` | `3` | Erase `(1, 2)`. Try `3`: `col=3`, `d1=-2`, `d2=4` free | Place `Q` at `(1, 3)` |
| **6** | `2` | `0, 1` | `0`: `col=0`; `1`: `col=1`, `d1=1`, `d2=3` free | Place `Q` at `(2, 1)` |
| **7** | `3` | `0..3` | `0`: `col=0`; `1`: `col=1`; `2`: `d1=1`; `3`: `col=3` | Dead end! Backtrack to Row `0` |
| **8** | `0` | `1` | Erase `(2, 1)`, `(1, 3)`, `(0, 0)`. Place `Q` at `(0, 1)` | Leads to Solution 1: `(0,1), (1,3), (2,0), (3,2)` |

**Solution 1 Visualized:**

| Row \ Col | 0 | 1 | 2 | 3 |
| :--- | :---: | :---: | :---: | :---: |
| **Row 0** | `.` | `Q` | `.` | `.` |
| **Row 1** | `.` | `.` | `.` | `Q` |
| **Row 2** | `Q` | `.` | `.` | `.` |
| **Row 3** | `.` | `.` | `Q` | `.` |

No two queens share a row, column, or diagonal!

---

### Level 2: Sudoku Solver (LeetCode 37) — Naive to Optimal & Boolean Short-Circuiting

- **Naive Baseline:** Fill every empty cell with every possible combination of `'1'` through `'9'` (`9^E` boards, where `E` is the number of empty cells) and only check whether the board is valid once all 81 cells are filled.
- **Bottleneck:** You waste time building millions of invalid boards when a single duplicate digit in Row 0 already doomed the branch, and you keep searching even after finding a valid solution.
- **Pattern Pivot:** Check row, column, and 3x3 box rules *before* placing each digit (eager pruning), and return a `bool` so the first valid board bubbles `true` straight up the call stack without undoing its own digits.

#### Why the 3x3 Box Formula Works
To check the 3x3 box containing cell `(r, c)` in one loop (`i = 0..8`):
1. **Snapping to the box's top-left corner (`3 * (r / 3)` and `3 * (c / 3)`):** Integer division by `3` drops the remainder, so rows `0, 1, 2` all become `0`, rows `3, 4, 5` become `1`, and rows `6, 7, 8` become `2`. Multiplying by `3` snaps directly to the box's starting row or column in `{0, 3, 6}`.
2. **Walking the 9 cells (`i / 3` and `i % 3`):** As `i` goes from `0` to `8`, `i / 3` steps through row offsets `0, 0, 0, 1, 1, 1, 2, 2, 2`, while `i % 3` cycles through column offsets `0, 1, 2, 0, 1, 2, 0, 1, 2`. Together, they visit every cell in the 3x3 box!

#### Toy Napkin Trace (Two Empty Cells)
Suppose a partially solved board has only two empty cells left, `(0, 0)` and `(0, 1)`, where `'1'` and `'2'` are still missing from Row 0, and `'1'` is already present in Column 0:
1. **Step 1:** Visit `(0, 0)`. Try `'1'` -> blocked by Column 0. Try `'2'` -> valid! Pencil in `board[0][0] = '2'` and recurse.
2. **Step 2:** Visit `(0, 1)`. Try `'1'` -> valid! Pencil in `board[0][1] = '1'` and recurse.
3. **Step 3:** No empty cells remain -> return `true`!
4. **Step 4:** Back in `(0, 1)` and `(0, 0)`, `if (Solve(board)) return true;` triggers immediately. Neither cell erases its digit, so the solved board stays intact.

```csharp
// If deeper recursion finds the full solution, RETURN TRUE IMMEDIATELY!
// Do NOT unchoose! Leave the board solved!
if (Solve(board))
{
    return true; // Bubbles up through the entire call stack!
}
board[r][c] = '.'; // Only unchoose if this digit led to a dead end!
```

---

### Level 3: Word Search (LeetCode 79) — Naive to Optimal & In-Place Grid Masking

- **Naive Baseline:** From each cell matching `word[0]`, launch a 4-directional DFS and pass a `HashSet<(int, int)>` or allocate a `bool[M, N]` visited array to avoid walking back onto cells already used in the current path.
- **Bottleneck:** Allocating or copying visited sets on every search path creates unnecessary heap memory and garbage-collection pressure.
- **Pattern Pivot:** Mutate the board cell **in-place** with a sentinel character (`'#'`) when entering a cell, explore the 4 neighbors, and restore the original character before returning. That keeps auxiliary heap space at `O(1)`.

#### Toy Napkin Trace
Consider a `2 x 3` grid `[['A', 'B', 'C'], ['S', 'F', 'E']]` and target word `"ABCE"`:
1. **Step 1 (`k = 0`):** Start at `(0, 0) = 'A'`. Mask `board[0][0] = '#'`.
2. **Step 2 (`k = 1`):** Move right to `(0, 1) = 'B'`. Mask `board[0][1] = '#'`.
3. **Step 3 (`k = 2`):** Move down to `(1, 1) = 'F'` -> does not match `'C'`, returns `false`. Move right to `(0, 2) = 'C'` -> matches! Mask `board[0][2] = '#'`.
4. **Step 4 (`k = 3`):** Move down to `(1, 2) = 'E'` -> matches! Mask `board[1][2] = '#'`.
5. **Step 5 (`k = 4`):** `k == word.Length`, so return `true`! As the call stack unwinds, each frame restores its `#` back to `'E'`, `'C'`, `'B'`, and `'A'`.

```csharp
char original = board[r][c];
board[r][c] = '#'; // Choose: mask cell so future steps cannot match

// Explore 4 cardinal directions
bool found = Dfs(r + 1, c, k + 1) ||
             Dfs(r - 1, c, k + 1) ||
             Dfs(r, c + 1, k + 1) ||
             Dfs(r, c - 1, k + 1);

board[r][c] = original; // Unchoose: ALWAYS restore original char!
return found;
```

---

### 🧠 Pause & Predict Micro-Drill
**Question:** In Word Search, if the word length `L` is 6, and the board has 100 cells, what is the maximum call stack depth?
*Take 5 seconds to think.*
-
-
-
**Answer:** Exactly **`L = 6`**. The recursion only goes as deep as the length of the target word! Once `k == word.Length`, it returns `true`. Auxiliary space is `O(L)`, NOT `O(M * N)`.

---

## 🎨 PILLAR 3: PRAGMATIC VISUAL MODELS

### Exhaustive Search vs. Short-Circuit Search

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    subgraph Exhaustive ["👑 Exhaustive Search (N-Queens LC 51)"]
        E1["Dfs(row)"] --> E2{"row == N?"}
        E2 -->|"Yes"| E3["📸 Save snapshot & return<br/>to keep searching"]
        E2 -->|"No"| E4["Try next col, unchoose,<br/>and continue"]
    end

    subgraph ShortCircuit ["🧩 Short-Circuit Search (Sudoku LC 37)"]
        S1["bool Solve()"] --> S2{"All 81 cells filled?"}
        S2 -->|"Yes"| S3["🏁 return true!"]
        S2 -->|"No"| S4{"Try '1'..'9':<br/>if Solve()?"}
        S4 -->|"Yes"| S5["⚡ Bubble TRUE up!<br/>DO NOT UNCHOOSE!"]
        S4 -->|"No"| S6["board["r"][c] = '.'<br/>Try next digit"]
    end

    classDef default fill:#f8f9fa,stroke:#37474f,stroke-width:2px,color:#263238
    classDef checkNode fill:#fff3e0,stroke:#e65100,stroke-width:2px,color:#bf360c
    classDef actionNode fill:#e1f5fe,stroke:#0288d1,stroke-width:2px,color:#01579b
    classDef winNode fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20

    class E2,S2,S4 checkNode
    class E3,E4,S6 actionNode
    class S3,S5 winNode
```

---

## 🛑 PILLAR 4: THE ROOKIE TRAP ZONE

> [!WARNING]
> **Trap 1: Negative Index Array Crash on `r - c`**
> For `r = 0, c = 3`, `r - c` is `-3`. Indexing `diag1[r - c]` directly throws `IndexOutOfRangeException` in C# or wraps around to the wrong end of the list in Python. Shift the index by `n - 1` so `[-(n - 1) ... (n - 1)]` maps cleanly to `[0 ... 2n - 2]`, or use a `HashSet<int>`.

```csharp
// ❌ WRONG: Negative index crashes on row 0, col 3
if (diag1[r - c]) continue;

// ✅ CORRECT: Shift by (n - 1) to keep indices >= 0
int d1 = r - c + n - 1;
if (diag1[d1]) continue;
```

> [!WARNING]
> **Trap 2: Leaking the `'#'` Mask on Return `true`**
> In Word Search, returning `true` inside the 4-directional search without restoring `board[r][c] = original` leaves the caller's grid permanently corrupted with `'#'` characters. Always restore the original character before returning on *every* exit path.

```csharp
// ❌ WRONG: Returns early and leaves '#' on the board
if (Dfs(r + 1, c, k + 1)) return true;

// ✅ CORRECT: Compute result, restore cell, then return
bool found = Dfs(r + 1, c, k + 1) || Dfs(r - 1, c, k + 1) ||
             Dfs(r, c + 1, k + 1) || Dfs(r, c - 1, k + 1);
board[r][c] = original;
return found;
```

> [!WARNING]
> **Trap 3: Overwriting a Solved Sudoku Board**
> Ignoring the boolean return value of `Solve(board)` causes the caller to execute `board[r][c] = '.'` on the way back up, erasing the valid solution it just found.

```csharp
// ❌ WRONG: Ignores return value and erases the solved board
Solve(board);
board[r][c] = '.';

// ✅ CORRECT: Bubble true straight up without unchoosing
if (Solve(board)) return true;
board[r][c] = '.';
```

> [!WARNING]
> **Trap 4: Allocating Visited Sets in 2D Grid Traversal**
> Creating a `HashSet<(int, int)>` or `bool[,]` inside Word Search adds unnecessary heap allocations and garbage-collection pressure. Use in-place `'#'` masking instead for `O(1)` auxiliary heap space.

```csharp
// ❌ WRONG: Extra heap allocation per search
var visited = new bool[m, n];

// ✅ CORRECT: Zero-allocation in-place masking
char original = board[r][c];
board[r][c] = '#';
```

---

## 🎙️ PILLAR 5: 45-MINUTE INTERVIEW TALK TRACK

When presented with N-Queens, Sudoku, or Word Search in a FAANG interview, use this structured verbal script:

### `[00:00 - 05:00]` Clarifying Requirements & Search Objective
> "Let's clarify the goal first: are we finding **all** valid configurations (exhaustive search with a `void` helper) or **one** valid solution / existence check (short-circuit search with a `bool` helper)? For N-Queens, we collect all boards. For Sudoku and Word Search, we stop as soon as we find one valid path. Also, the small bounds (`N <= 9` or `12`, `9 x 9` Sudoku, small `M x N` Word Search grid) confirm combinatorial backtracking with eager pruning."

### `[05:00 - 10:00]` Key Rules & Math Intuition
> "For N-Queens, placing one queen per row eliminates row conflicts by construction. To check columns and diagonals in `O(1)` instead of scanning the board, I'll track `cols[c]`, main diagonals `\` via `r - c + N - 1`, and anti-diagonals `/` via `r + c`."

### `[10:00 - 15:00]` Short-Circuit Architecture (Sudoku / Word Search)
> "For Sudoku, my recursive helper returns `bool`. When all 81 cells are filled, it returns `true`. Inside the digit loop, I choose a valid digit, check `if (Solve()) return true;` to bubble success straight up without undoing the solved board, and only reset to `'.'` if that digit hits a dead end."

### `[15:00 - 35:00]` Coding Implementation
Write clean C# or Python using boolean arrays, box-index math, or in-place `'#'` masking.

### `[35:00 - 40:00]` Edge Cases & Bounds Check
> "Let's check edge cases: `N = 1` returns `[[\"Q\"]]`, `N = 2` and `N = 3` return an empty list, an unsolvable Sudoku board returns `false` without corrupting given clues, and Word Search returns `false` immediately if the board is empty, the word is empty, or `word.Length > M * N`."

### `[40:00 - 45:00]` Complexity Deconstruction
> "N-Queens runs in `O(N!)` time with `O(N)` auxiliary space and `O(S * N^2)` output space for `S` solutions. Sudoku is `O(9^E)` worst-case for `E` empty cells, `O(E)` stack space, and `O(1)` output space. Word Search is `O(M * N * 3^L)` time because after the first character we never step back onto the masked previous cell, with `O(L)` stack space and `O(1)` heap space."

---

## ⚡ PILLAR 6: PRODUCTION DUAL-LANGUAGE IMPLEMENTATIONS

### Production C# (.NET 8/9 — Zero-Allocation Arrays & Boolean Bubbling)

```csharp
namespace DsaMastery.Backtracking;

using System;
using System.Collections.Generic;

public static class ClassicBacktrackingProblems
{
    // =========================================================================
    // 1. N-QUEENS (LeetCode 51) — Exhaustive All-Solutions Search
    // Time: O(N!) | Space: O(N) Auxiliary Memory (Boolean Arrays)
    // =========================================================================
    public static IList<IList<string>> SolveNQueens(int n)
    {
        if (n <= 0) return [];

        var solutions = new List<IList<string>>();
        var board = new char[n][];
        for (int i = 0; i < n; i++)
        {
            board[i] = new char[n];
            Array.Fill(board[i], '.');
        }

        // O(1) conflict trackers with zero heap allocation
        var cols = new bool[n];
        var diag1 = new bool[2 * n]; // (r - c + n - 1)
        var diag2 = new bool[2 * n]; // (r + c)

        void Dfs(int r)
        {
            if (r == n)
            {
                var snapshot = new List<string>(n);
                for (int i = 0; i < n; i++)
                {
                    snapshot.Add(new string(board[i]));
                }
                solutions.Add(snapshot);
                return;
            }

            for (int c = 0; c < n; c++)
            {
                int d1 = r - c + n - 1;
                int d2 = r + c;

                if (cols[c] || diag1[d1] || diag2[d2])
                {
                    continue; // Eager pruning: square is threatened!
                }

                // 1. Choose
                board[r][c] = 'Q';
                cols[c] = true;
                diag1[d1] = true;
                diag2[d2] = true;

                // 2. Explore
                Dfs(r + 1);

                // 3. Unchoose
                board[r][c] = '.';
                cols[c] = false;
                diag1[d1] = false;
                diag2[d2] = false;
            }
        }

        Dfs(0);
        return solutions;
    }

    // =========================================================================
    // 2. SUDOKU SOLVER (LeetCode 37) — Short-Circuit Target Search
    // Time: O(9^EmptyCells) | Space: O(EmptyCells) Call Stack
    // =========================================================================
    public static void SolveSudoku(char[][] board)
    {
        ArgumentNullException.ThrowIfNull(board);
        Solve(board);
    }

    private static bool Solve(char[][] board)
    {
        for (int r = 0; r < 9; r++)
        {
            for (int c = 0; c < 9; c++)
            {
                if (board[r][c] != '.') continue;

                for (char d = '1'; d <= '9'; d++)
                {
                    if (IsValidSudokuCell(board, r, c, d))
                    {
                        board[r][c] = d; // 1. Choose

                        if (Solve(board)) // 2. Explore: Short-circuit check!
                        {
                            return true; // Bubble true up without unchoosing!
                        }

                        board[r][c] = '.'; // 3. Unchoose (only on failure)
                    }
                }

                return false; // None of '1'..'9' worked; backtrack to parent
            }
        }

        return true; // All 81 cells successfully filled!
    }

    private static bool IsValidSudokuCell(char[][] board, int r, int c, char digit)
    {
        int boxRowStart = 3 * (r / 3);
        int boxColStart = 3 * (c / 3);

        for (int i = 0; i < 9; i++)
        {
            if (board[r][i] == digit) return false; // Row conflict
            if (board[i][c] == digit) return false; // Column conflict
            if (board[boxRowStart + i / 3][boxColStart + i % 3] == digit) return false; // 3x3 Box conflict
        }

        return true;
    }

    // =========================================================================
    // 3. WORD SEARCH (LeetCode 79) — In-Place Grid Masking
    // Time: O(M * N * 3^L) | Space: O(L) Call Stack, O(1) Heap
    // =========================================================================
    public static bool Exist(char[][] board, string word)
    {
        ArgumentNullException.ThrowIfNull(board);
        ArgumentNullException.ThrowIfNull(word);
        if (board.Length == 0 || board[0].Length == 0 || word.Length == 0)
        {
            return false;
        }

        int m = board.Length, n = board[0].Length;
        if (word.Length > m * n) return false; // Guard: word longer than board capacity

        for (int r = 0; r < m; r++)
        {
            for (int c = 0; c < n; c++)
            {
                if (board[r][c] == word[0] && Dfs(r, c, 0))
                {
                    return true;
                }
            }
        }

        return false;

        bool Dfs(int r, int c, int k)
        {
            if (k == word.Length) return true;
            if (r < 0 || r >= m || c < 0 || c >= n || board[r][c] != word[k])
            {
                return false;
            }

            // In-place masking: eliminates auxiliary visited array
            char original = board[r][c];
            board[r][c] = '#'; // Choose

            bool found = Dfs(r + 1, c, k + 1) ||
                         Dfs(r - 1, c, k + 1) ||
                         Dfs(r, c + 1, k + 1) ||
                         Dfs(r, c - 1, k + 1); // Explore 4 cardinal directions

            board[r][c] = original; // Unchoose: ALWAYS restore state
            return found;
        }
    }
}
```

---

### Production Python (3.11+ — Clean, Idiomatic Implementations)

```python
from __future__ import annotations
from typing import List


class ClassicBacktrackingProblems:
    # =========================================================================
    # 1. N-QUEENS (LeetCode 51) — Exhaustive All-Solutions Search
    # Time: O(N!) | Space: O(N) Auxiliary Memory
    # =========================================================================
    @staticmethod
    def solve_n_queens(n: int) -> List[List[str]]:
        if n <= 0:
            return []

        solutions: List[List[str]] = []
        board = [["." for _ in range(n)] for _ in range(n)]

        cols: set[int] = set()
        diag1: set[int] = set()  # (r - c)
        diag2: set[int] = set()  # (r + c)

        def dfs(r: int) -> None:
            if r == n:
                solutions.append(["".join(row) for row in board])
                return

            for c in range(n):
                if c in cols or (r - c) in diag1 or (r + c) in diag2:
                    continue  # Pruned: threatened cell

                # 1. Choose
                board[r][c] = "Q"
                cols.add(c)
                diag1.add(r - c)
                diag2.add(r + c)

                # 2. Explore
                dfs(r + 1)

                # 3. Unchoose
                board[r][c] = "."
                cols.remove(c)
                diag1.remove(r - c)
                diag2.remove(r + c)

        dfs(0)
        return solutions

    # =========================================================================
    # 2. SUDOKU SOLVER (LeetCode 37) — Short-Circuit Target Search
    # Time: O(9^EmptyCells) | Space: O(EmptyCells) Call Stack
    # =========================================================================
    @staticmethod
    def solve_sudoku(board: List[List[str]]) -> None:
        def is_valid(r: int, c: int, num: str) -> bool:
            box_r, box_c = 3 * (r // 3), 3 * (c // 3)
            for i in range(9):
                if board[r][i] == num:
                    return False
                if board[i][c] == num:
                    return False
                if board[box_r + i // 3][box_c + i % 3] == num:
                    return False
            return True

        def solve() -> bool:
            for r in range(9):
                for c in range(9):
                    if board[r][c] != ".":
                        continue

                    for digit in "123456789":
                        if is_valid(r, c, digit):
                            board[r][c] = digit  # 1. Choose

                            if solve():  # 2. Explore
                                return True  # Bubble true up without unchoosing!

                            board[r][c] = "."  # 3. Unchoose

                    return False  # All digits exhausted; trigger backtrack
            return True  # All cells filled!

        solve()

    # =========================================================================
    # 3. WORD SEARCH (LeetCode 79) — In-Place Grid Masking
    # Time: O(M * N * 3^L) | Space: O(L) Call Stack, O(1) Heap
    # =========================================================================
    @staticmethod
    def exist(board: List[List[str]], word: str) -> bool:
        if not board or not board[0] or not word:
            return False

        m, n = len(board), len(board[0])
        if len(word) > m * n:
            return False

        def dfs(r: int, c: int, k: int) -> bool:
            if k == len(word):
                return True
            if not (0 <= r < m and 0 <= c < n) or board[r][c] != word[k]:
                return False

            original = board[r][c]
            board[r][c] = "#"  # 1. Choose: in-place mask

            found = (
                dfs(r + 1, c, k + 1) or
                dfs(r - 1, c, k + 1) or
                dfs(r, c + 1, k + 1) or
                dfs(r, c - 1, k + 1)
            )  # 2. Explore

            board[r][c] = original  # 3. Unchoose: restore
            return found

        for r in range(m):
            for c in range(n):
                if board[r][c] == word[0] and dfs(r, c, 0):
                    return True

        return False
```

---

## 🔬 PERFORMANCE & COMPLEXITY DECONSTRUCTION

| Problem | Time Complexity | Auxiliary Stack Space | Auxiliary Heap Space | Output Space | Key Idea |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **N-Queens (LC 51)** | `O(N!)` | `O(N)` | `O(N)` (boolean arrays) | `O(S * N^2)` (`S` solutions) | 1 Queen per row; `O(1)` diagonal hashing |
| **Sudoku Solver (LC 37)** | `O(9^E)` (`E <= 81` empty cells) | `O(E)` | `O(1)` | `O(1)` (in-place board) | Immediate boolean bubbling on full board |
| **Word Search (LC 79)** | `O(M * N * 3^L)` (`L` = word length) | `O(L)` | `O(1)` in-place masking | `O(1)` | At most 3 branch choices after step `k = 0` |

**Why Word Search is `O(M * N * 3^L)` instead of `O(M * N * 4^L)`:**
From the starting cell (`k = 0`), we can try up to 4 directions. At every step after that (`k > 0`), one of the 4 adjacent cells is the cell we just came from—which is currently masked as `'#'`—so it immediately fails the character check. That leaves at most **3** active branches per step, giving `3^L` per starting cell.

---

## 🧪 CONCRETE EDGE-CASE DRY RUNS

1. **N-Queens (`N = 2` and `N = 1`):**
   - **`N = 1`:** Row `0` places `'Q'` at `(0, 0)`, recurses to `r = 1 == N`, and snapshots `[["Q"]]`.
   - **`N = 2`:** Row `0` tries `(0, 0)` -> Row `1` finds `(1, 0)` blocked by column `0` and `(1, 1)` blocked by `r - c = 0`. Backtracks to Row `0` and tries `(0, 1)` -> Row `1` finds `(1, 0)` blocked by `r + c = 1` and `(1, 1)` blocked by column `1`. Both branches fail, returning `[]`.
2. **Word Search (Single-Cell Board, Empty Board, & Oversized Word):**
   - **`board = [['A']]`, `word = "A"`:** Matches `'A'` at `(0, 0)`, masks `board[0][0] = '#'`, recurses to `k = 1 == word.Length` and returns `true`, then restores `board[0][0] = 'A'`.
   - **`board = [['A']]`, `word = "AA"`:** `word.Length > m * n` (`2 > 1`) triggers the early guard and returns `false` without starting DFS.
   - **`board = []` or `word = ""`:** Both C# and Python guard clauses return `false` immediately before indexing `board[0]`.
3. **Unsolvable Sudoku Board:**
   - Suppose cell `(0, 2)` is empty (`'.'`), while Row `0` already contains `'1'..'5'` and Column `2` already contains `'6'..'9'`.
   - The inner loop tests `'1'` through `'9'`; every digit fails `IsValidSudokuCell`. The loop finishes and returns `false`, causing earlier frames to erase their tentative digits (`board[r][c] = '.'`) and cleanly exit with the original clues untouched.

---

## ⚔️ PRACTICE DRILLS & MASTERY PROBLEMS

| # | Problem | Source | Difficulty | Core Pattern |
| :--- | :--- | :--- | :--- | :--- |
| 1 | N-Queens | LeetCode 51 | Hard | `r - c` and `r + c` diagonal hashing |
| 2 | N-Queens II | LeetCode 52 | Hard | Solution count without string building |
| 3 | Sudoku Solver | LeetCode 37 | Hard | Boolean bubble short-circuit search |
| 4 | Word Search | LeetCode 79 | Medium | 4-directional DFS with in-place masking |
| 5 | Word Search II | LeetCode 212 | Hard | Trie-backed prefix pruning |
| 6 | Palindrome Partitioning | LeetCode 131 | Medium | Substring palindrome validation before recurse |

---

> 🧭 **Navigation:** [← Previous Day](Week_13_Day_01_Backtracking_Fundamentals_Instructional.md) • [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [Next Day: Branch and Bound →](Week_13_Day_03_Branch_And_Bound_Instructional.md)
