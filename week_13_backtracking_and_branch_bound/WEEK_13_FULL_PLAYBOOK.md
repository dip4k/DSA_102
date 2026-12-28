# 🔵 WEEK 13: BACKTRACKING & BRANCH & BOUND
> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
>
> 💡 **Instructor Note:** *This Comprehensive Playbook is your end-to-end guide to search, pruning, optimization bounds, and amortized analysis. Read it sequentially or jump directly to the problem you are practicing—every section walks you from first-principles intuition to production-grade C# and Python code.*

---

## Complete Course Playbook | Concept Mastery & Dual-Language Implementations
**Duration:** 25 hours | **Focus:** Search Paradigm & Optimization

---

## 📚 WEEK OVERVIEW

### What You'll Master
Welcome to Week 13. Up to now, you have solved problems where a formula, a greedy rule, or a dynamic programming table led straight to the answer. This week, you and I are tackling the problems where no simple shortcut exists—where you have to **explore a space of possibilities**, **cut off dead ends early**, and **prove that your data structures stay fast over time**.

By the end of this week, you will master:
- **Backtracking Fundamentals:** How to structure systematic search, model state space trees, and apply five practical pruning strategies.
- **Complex Backtracking Problems:** N-Queens, Sudoku (with the Most Constrained Variable heuristic), Permutations, Combinations, Word Search, and Maze Solving.
- **Branch & Bound Optimization:** Turning feasibility search into optimal search using priority queues (Best-First Search) and upper/lower bounds on TSP and 0-1 Knapsack.
- **Amortized Analysis (3 Methods):** Proving why occasional expensive operations (like dynamic array resizing) still average out to `O(1)` using the Aggregate, Accounting, and Potential methods.
- **Integration & Mixed Paradigms:** Knowing when to reach for Backtracking, Branch & Bound, Dynamic Programming, or Greedy heuristics in a live 45-minute FAANG interview.

### Weekly Learning Path

| Day | Focus Area | Time | Core Goal |
| :--- | :--- | :--- | :--- |
| **Day 1** | Backtracking Fundamentals | 90 min | Understand state space trees, DFS exploration, pruning, and the reusable template |
| **Day 2** | Complex Backtracking Problems | 90 min | Solve N-Queens, Sudoku, Permutations, Combinations, Word Search, and Maze |
| **Day 3** | Branch & Bound Optimization | 90 min | Master Best-First Search and tight bounds for TSP and 0-1 Knapsack |
| **Day 4** | Amortized Analysis | 90 min | Analyze dynamic arrays, binary counters, and self-adjusting structures 3 ways |
| **Day 5** | Integration & Mixed Paradigms | 90 min | Combine paradigms and recognize patterns under interview pressure |

---

# 📅 DAY 1: BACKTRACKING FUNDAMENTALS

## 🎯 Day Objective
Master the backtracking algorithm structure, visualize state space trees, and learn how to prune dead-end branches before they explode your runtime.

### ⏱️ Time Allocation
- Backtracking Concept: 25 minutes
- State Space Trees: 25 minutes
- Pruning Strategies: 20 minutes
- Template & Examples: 20 minutes

---

## 🔍 PART 1: WHAT IS BACKTRACKING?

### The Physical Analogy: Walking a Hedge Maze with Yarn
Imagine you are standing at the entrance of a giant hedge maze with a ball of yarn tied to the gate. At every fork in the path, you unroll the yarn and pick one corridor. If that corridor hits a brick wall, you do not teleport back to the entrance and start over from scratch. Instead, you **wind up your yarn back to the last fork**, cross that corridor off your mental map, and try the next open doorway.

That is **backtracking** in a nutshell. Rather than generating every conceivable combination in the universe and checking them at the end, you build a candidate solution **one decision at a time**. The moment a partial decision violates a rule, you undo just that last decision and pivot to an alternative.

### How a Backtracking Algorithm Thinks
At every step of the recursion, you ask three simple questions:
1. **Where am I right now?** You hold a *partial solution* representing the choices you have made so far and what still remains to be decided.
2. **What are my valid next moves?** You look at all available choices for the current step and filter out any choice that immediately breaks a problem rule.
3. **What happens if I get stuck?** You make one valid choice, recurse deeper to solve the rest of the problem, and—crucially—**undo that choice** when the recursive call returns so the next sibling branch starts with a clean slate.

### Backtracking vs. Brute Force

| Dimension | Brute Force | Backtracking |
| :--- | :--- | :--- |
| **How solutions are built** | Generates every complete candidate first, then checks validity at the end | Builds candidates incrementally, checking rules at every single step |
| **Handling invalid paths** | Wastes time finishing invalid candidates all the way to the leaves | **Prunes** the entire subtree the moment a rule is broken |
| **Worst-case complexity** | Always full exponential or factorial (e.g., `N^N` or `N!`) | Same theoretical worst case, but drastically faster in practice due to early pruning |
| **Best use case** | Tiny inputs where simplicity beats everything | Constraint satisfaction, puzzles, permutations, combinations, and path finding |

### When Should You Reach for Backtracking?
Backtracking shines when you need to find **one valid solution** or **all valid solutions** inside a large search space governed by clear constraints, and you can build candidates piece by piece. Classic examples include **N-Queens**, **Sudoku**, **Word Search**, **Maze Solving**, **Permutations**, **Combinations**, and **Subset Sum**.

On the other hand, backtracking is **not** ideal when a problem has overlapping subproblems with optimal substructure (use **Dynamic Programming** instead, such as standard Coin Change or Edit Distance), or when no partial constraint can eliminate branches early.

---

## 🔍 PART 2: STATE SPACE TREES

### Understanding the State Space Tree
A **state space tree** maps out every partial decision from an empty starting state (the root) down to complete solutions (the leaves). Each edge represents one choice, and each node represents the partial solution built so far.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}}}%%
flowchart TD
    R["🌱 Start: []"] --> A["Branch A: [A]"]
    R --> B["Branch B: [B]"]
    A --> A1["✅ Leaf: [A, 1]"]
    A --> A2["✅ Leaf: [A, 2]"]
    B --> B1["❌ Pruned: [B, 1]"]
    B --> B2["✅ Leaf: [B, 2]"]

    style R fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style A1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style A2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style B1 fill:#ffebee,stroke:#c62828,color:#b71c1c
    style B2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

When you explore a state space tree with backtracking, you walk down one branch as far as possible (**Depth-First Search**). As soon as a partial state violates a constraint—like `[B, 1]` above—you **prune** that entire subtree and step back to try `[B, 2]`.

### Depth-First (Backtracking) vs. Breadth-First Exploration
Why does standard backtracking use **Depth-First Search (DFS)** rather than **Breadth-First Search (BFS)**?
- **Memory efficiency:** DFS only stores the current path on the call stack, using `O(depth)` space. BFS must hold an entire level of partial states in a queue, which can explode to `O(width)` exponential memory.
- **Finding one solution fast:** If you only need *any* valid solution (like solving a single Sudoku board), diving straight down to a leaf finds an answer much faster than expanding every shallow layer first.
- **When BFS wins:** If you need the *shortest* path in an unweighted graph or want to explore the most promising optimization states first (using a priority queue), BFS or Best-First Search is the better tool—which is exactly what we will do in Day 3 with Branch & Bound.

---

## 🔍 PART 3: PRUNING STRATEGIES

### What is Pruning?
Think of **pruning** like walking up to a locked hallway door in an office building. If you already know the master key doesn't fit the hallway door, you don't waste time walking down the hall to test all 50 office doors behind it. You stop at the hallway door and turn around immediately.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}}}%%
flowchart TD
    S["🔍 Partial State"] --> C{"Constraint<br/>Valid?"}
    C -->|"Yes"| D["⬇️ Recurse Deeper"]
    C -->|"No"| P["✂️ Prune Subtree &<br/>Backtrack"]

    style S fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style C fill:#fff8e1,stroke:#f57f17,color:#e65100
    style D fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style P fill:#ffebee,stroke:#c62828,color:#b71c1c
```

### Five High-ROI Pruning Strategies
1. **Constraint Violation Check:** The moment a new choice breaks a hard rule, reject it immediately. For example, in N-Queens, if placing a queen at `(row, col)` shares a column or diagonal with an earlier queen, skip that column without recursing.
2. **Feasibility Check (Lookahead):** Even if the current choice is legal, check whether the remaining choices can *possibly* finish the job. In Subset Sum, if your running sum plus all remaining numbers is still smaller than `target`, you can stop right away.
3. **Bounding (Optimization Pruning):** In minimization or maximization problems, compute an optimistic bound on the best value achievable from the current state. If even that optimistic bound cannot beat the best complete solution you have already found, prune the branch.
4. **Symmetry Breaking:** If two branches are mirror images of each other (for example, sorting input numbers and skipping duplicate values at the same recursion depth in Permutations II or Combination Sum II), explore only the canonical branch.
5. **Early Termination:** When the problem asks for *any* valid solution (like Sudoku or Maze Solving), return `true` the instant you reach a valid leaf so you don't waste time exploring the rest of the tree.

### Why Early Pruning Creates Exponential Savings
Suppose you want to build a 4-digit code using digits `{1, 2, 3}` whose sum is `6`. Without pruning, there are `3^4 = 81` combinations to generate and check. With partial-sum pruning, any prefix whose sum already exceeds `6`—or whose sum plus `3 * remaining_digits` is less than `6`—gets cut off high in the tree. On larger problems like 8-Queens, pruning cuts the explored states from `8^8 = 16,777,216` down to roughly `15,720` nodes (over a **99.9% reduction**). On Sudoku, smart pruning reduces `10^15` raw possibilities down to milliseconds.

---

## 🔍 PART 4: BACKTRACKING TEMPLATE

### The Reusable Mental Template
Almost every backtracking problem follows the exact same four-part rhythm: **Base Case -> Loop Choices -> Prune -> Choose / Recurse / Unchoose**.

```text
function Backtrack(state, choices):
    if IsGoal(state):
        RecordSolution(state)
        return

    for choice in choices:
        if not IsValid(state, choice):
            continue  // Prune invalid branch immediately

        Apply(state, choice)       // 1. Choose
        Backtrack(state, next)     // 2. Explore
        Undo(state, choice)        // 3. Unchoose (Backtrack)
```

### Step-by-Step Trace: Building 3-Digit Codes from `{1, 2}`
Let's trace how the template explores 3-digit codes from `{1, 2}` where no two adjacent digits can be `2` next to `2`:

| Step | Current State | Choice Tried | Valid? | Action Taken |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `[]` | `1` | Yes | Choose `1` -> recurse `[1]` |
| 2 | `[1]` | `1` | Yes | Choose `1` -> recurse `[1, 1]` |
| 3 | `[1, 1]` | `1` | Yes | Choose `1` -> leaf `[1, 1, 1]` recorded, backtrack |
| 4 | `[1, 1]` | `2` | Yes | Choose `2` -> leaf `[1, 1, 2]` recorded, backtrack |
| 5 | `[1]` | `2` | Yes | Choose `2` -> recurse `[1, 2]` |
| 6 | `[1, 2]` | `1` | Yes | Choose `1` -> leaf `[1, 2, 1]` recorded, backtrack |
| 7 | `[1, 2]` | `2` | **No** (adjacent `2`s) | **Pruned!** Backtrack to `[1]`, then `[]` |

Notice how Step 7 skips the entire `[1, 2, 2, ...]` subtree in one `if` check.

---

## 🎯 DAY 1 SUMMARY
Today you learned how backtracking turns an intractable brute-force search into a disciplined depth-first walk with early pruning. Whenever a problem asks you to find all valid configurations, a single valid assignment under constraints, or a path through a grid, your brain should immediately map it to a **state space tree** and apply the **Choose -> Explore -> Unchoose** template.

---

# 📅 DAY 2: COMPLEX BACKTRACKING PROBLEMS

## 🎯 Day Objective
Master the six classic FAANG backtracking problems—N-Queens, Sudoku Solver, Permutations, Combinations, Word Search, and Maze Solving—using the full Senior Algorithmic Protocol (Clarify -> Naive -> Bottleneck -> Pattern -> Trace -> Complexity -> Dual-Language Code -> Edge Cases).

### ⏱️ Time Allocation
- N-Queens Problem: 25 minutes
- Sudoku Solver: 25 minutes
- Permutations & Combinations: 20 minutes
- Word Search & Maze: 20 minutes

---

## 🔍 PART 1: N-QUEENS PROBLEM

### 1. Clarify Inputs, Boundaries & Contracts
Place `n` queens on an `n x n` chessboard so that no two queens attack each other (no shared row, column, or diagonal). Return all distinct board configurations.
- **Constraints:** `1 <= n <= 9` in standard LeetCode (#51), though we should guard `n <= 0` cleanly.
- **What to Say Out Loud:** *"Since there are `n` queens and `n` rows, and no two queens can share a row, every valid board must have **exactly one queen per row**. That lets me simplify the problem from choosing `n` cells out of `n^2` down to choosing one column per row."*

### 2. Naive Baseline & Bottleneck
- **Naive Baseline:** Choose `n` cells out of `n^2` total cells (`C(n^2, n)`), then scan every pair of queens to verify none share a row, column, or diagonal. For `n = 8`, `C(64, 8)` is over **4.4 billion** combinations.
- **Bottleneck:** Placing multiple queens in the same row wastes billions of checks, and scanning the entire board from scratch on every check costs `O(n)` per candidate.

### 3. Intuitive Hook & Pattern Pivot
Think of placing spotlight towers on a grid one row at a time. Before placing a tower in `row`, you check three "no-fly lists":
- `cols`: Is there already a tower in `col`?
- `diag1` (`row - col`): Notice that moving down-right increments both `row` and `col` by 1, so `row - col` stays **constant** along every top-left to bottom-right diagonal!
- `diag2` (`row + col`): Moving down-left increments `row` by 1 and decrements `col` by 1, so `row + col` stays **constant** along every top-right to bottom-left diagonal!

By storing occupied columns and diagonals in three hash sets, every conflict check becomes **`O(1)`**.

### 4. Step-by-Step Trace (4-Queens)
Let's trace `n = 4` from `row = 0`:

| Step | Row | Tried Col | `cols` | `diag1 (r-c)` | `diag2 (r+c)` | Result / Action |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `0` | `0` | `{}` | `{}` | `{}` | Safe! Place `Q` at `(0,0)`. Recurse `row=1` |
| 2 | `1` | `0, 1` | `{0}` | `{0}` | `{0}` | Both conflict (`col 0` and `diag1 0`). Pruned! |
| 3 | `1` | `2` | `{0}` | `{0}` | `{0}` | Safe! Place `Q` at `(1,2)`. Recurse `row=2` |
| 4 | `2` | `0..3` | `{0,2}` | `{0,-1}` | `{0,3}` | All columns conflict! Dead end -> backtrack to `(0,0)` |
| 5 | `1` | `3` | `{0}` | `{0}` | `{0}` | Safe! Place `Q` at `(1,3)`. Recurse `row=2` |
| 6 | `2` | `1` | `{0,3}` | `{0,-2}` | `{0,4}` | Safe! Place `Q` at `(2,1)`. Recurse `row=3` |
| 7 | `3` | `0..3` | `{0,3,1}` | `{0,-2,1}` | `{0,4,3}` | All columns conflict! Backtrack all the way to `row=0` |
| 8 | `0` | `1` | `{}` | `{}` | `{}` | Safe! Place `Q` at `(0,1)` -> leads to valid solution `[1, 3, 0, 2]` |

### 5. Explicit Complexity Deconstruction
- **Time Complexity:** `O(N!)`. In row 0 you have at most `N` choices, row 1 at most `N - 1` (actually `N - 2` or `N - 3` with diagonals), and so on. The `O(1)` hash-set checks keep the constant factor tiny.
- **Auxiliary Space:** `O(N)` for the recursion call stack (`N` frames deep), the `queens` array, and the three hash sets (`cols`, `diag1`, `diag2`), each holding at most `N` integers.
- **Output Space:** `O(S * N^2)` where `S` is the number of valid solutions (for `n = 8`, `S = 92`), since each solution materializes an `N x N` board of strings.

### 6. Complete Dual-Language Implementation: N-Queens

#### C# (.NET 8/9)
```csharp
using System;
using System.Collections.Generic;

public class NQueensSolver
{
    public IList<IList<string>> SolveNQueens(int n)
    {
        var solutions = new List<IList<string>>();
        if (n <= 0) return solutions; // Guard against non-positive board sizes

        // Track occupied columns and both diagonals in O(1) lookup sets
        var cols = new HashSet<int>();
        var diag1 = new HashSet<int>(); // row - col is constant along main diagonals
        var diag2 = new HashSet<int>(); // row + col is constant along anti-diagonals

        int[] queens = new int[n]; // queens[row] = column index of the queen in that row

        void Backtrack(int row)
        {
            // Base case: all n rows have a valid, non-attacking queen
            if (row == n)
            {
                solutions.Add(BuildBoard(queens, n));
                return;
            }

            for (int col = 0; col < n; col++)
            {
                // Prune immediately if column or either diagonal is already attacked
                if (cols.Contains(col) || diag1.Contains(row - col) || diag2.Contains(row + col))
                {
                    continue;
                }

                // Choose
                queens[row] = col;
                cols.Add(col);
                diag1.Add(row - col);
                diag2.Add(row + col);

                // Explore next row
                Backtrack(row + 1);

                // Unchoose (backtrack) so sibling columns see a clean state
                cols.Remove(col);
                diag1.Remove(row - col);
                diag2.Remove(row + col);
            }
        }

        Backtrack(0);
        return solutions;
    }

    private static IList<string> BuildBoard(int[] queens, int n)
    {
        var board = new List<string>(n);
        for (int r = 0; r < n; r++)
        {
            char[] rowChars = new char[n];
            Array.Fill(rowChars, '.');
            rowChars[queens[r]] = 'Q';
            board.Add(new string(rowChars));
        }
        return board;
    }
}
```

#### Python (3.11+)
```python
from typing import List


def solve_n_queens(n: int) -> List[List[str]]:
    """Return all distinct solutions to the N-Queens puzzle."""
    if n <= 0:
        return []  # Guard against non-positive board sizes

    solutions: List[List[str]] = []
    cols: set[int] = set()
    diag1: set[int] = set()  # row - col is constant along main diagonals
    diag2: set[int] = set()  # row + col is constant along anti-diagonals
    queens: List[int] = [-1] * n

    def backtrack(row: int) -> None:
        # Base case: placed one non-attacking queen in every row
        if row == n:
            board = []
            for r in range(n):
                row_chars = ["."] * n
                row_chars[queens[r]] = "Q"
                board.append("".join(row_chars))
            solutions.append(board)
            return

        for col in range(n):
            # Prune any column or diagonal already occupied by an earlier queen
            if col in cols or (row - col) in diag1 or (row + col) in diag2:
                continue

            # Choose
            queens[row] = col
            cols.add(col)
            diag1.add(row - col)
            diag2.add(row + col)

            # Explore the next row
            backtrack(row + 1)

            # Unchoose (backtrack)
            cols.remove(col)
            diag1.remove(row - col)
            diag2.remove(row + col)

    backtrack(0)
    return solutions
```

### 7. Edge-Case Dry Run
- `n = 0` or `n < 0`: Guard clause returns `[]` immediately without allocating board arrays.
- `n = 1`: Places `Q` at `(0, 0)`, hits `row == 1`, returns `[["Q"]]`.
- `n = 2` and `n = 3`: No valid placement exists because any queen in row 0 attacks almost the entire next row; all branches prune cleanly and return `[]`.

---

## 🔍 PART 2: SUDOKU SOLVER

### 1. Clarify Inputs, Boundaries & Contracts
Fill a `9 x 9` grid (`'1'`–`'9'`, `'.'` or `0` for empty) so that every row, every column, and every `3 x 3` sub-box contains the digits `1` through `9` without repetition.
- **Constraints:** Fixed `9 x 9` board (81 cells). In LeetCode #37, the board is guaranteed to have a unique solution, though in production we should return `bool` so unsolvable boards are reported cleanly instead of silently failing.
- **What to Say Out Loud:** *"Instead of scanning the row, column, and 3x3 box every time I test a digit, I'll pre-populate bitmasks or hash sets for all 9 rows, 9 columns, and 9 boxes for `O(1)` validity checks. And to avoid branching wildly on open cells, I'll pick the empty cell with the fewest remaining valid digits first."*

### 2. Puzzle & Solution Example

**Initial Puzzle (`0` = empty):**

| | C0 | C1 | C2 | C3 | C4 | C5 | C6 | C7 | C8 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **R0** | 5 | 3 | . | . | 7 | . | . | . | . |
| **R1** | 6 | . | . | 1 | 9 | 5 | . | . | . |
| **R2** | . | 9 | 8 | . | . | . | . | 6 | . |
| **R3** | 8 | . | . | . | 6 | . | . | . | 3 |
| **R4** | 4 | . | . | 8 | . | 3 | . | . | 1 |
| **R5** | 7 | . | . | . | 2 | . | . | . | 6 |
| **R6** | . | 6 | . | . | . | . | 2 | 8 | . |
| **R7** | . | . | . | 4 | 1 | 9 | . | . | 5 |
| **R8** | . | . | . | . | 8 | . | . | 7 | 9 |

**Solved Board:**

| | C0 | C1 | C2 | C3 | C4 | C5 | C6 | C7 | C8 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **R0** | 5 | 3 | 4 | 6 | 7 | 8 | 9 | 1 | 2 |
| **R1** | 6 | 7 | 2 | 1 | 9 | 5 | 3 | 4 | 8 |
| **R2** | 1 | 9 | 8 | 3 | 4 | 2 | 5 | 6 | 7 |
| **R3** | 8 | 5 | 9 | 7 | 6 | 1 | 4 | 2 | 3 |
| **R4** | 4 | 2 | 6 | 8 | 5 | 3 | 7 | 9 | 1 |
| **R5** | 7 | 1 | 3 | 9 | 2 | 4 | 8 | 5 | 6 |
| **R6** | 9 | 6 | 1 | 5 | 3 | 7 | 2 | 8 | 4 |
| **R7** | 2 | 8 | 7 | 4 | 1 | 9 | 6 | 3 | 5 |
| **R8** | 3 | 4 | 5 | 2 | 8 | 6 | 1 | 7 | 9 |

### 3. Naive Baseline, Bottleneck & MCV Optimization
- **Naive Baseline:** Scan top-left to bottom-right for the first empty cell, try digits `1..9`, and scan the row, column, and box (`27` checks) every time.
- **Bottleneck:** Picking an arbitrary empty cell with 7 valid options multiplies the search tree by 7 right at the root, even if another cell on the board only has 1 valid option (or 0 valid options, meaning the branch is already dead!).
- **Intuitive Hook (Most Constrained Variable / MCV):** Think of seating guests at a wedding. You don't seat the easy-going guest who can sit anywhere first—you seat the pickiest guest who only has **one** valid seat left. If that picky guest has **zero** valid seats, you discover the seating plan is impossible immediately instead of seating 50 other people first.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}}}%%
flowchart TD
    S["🔍 Scan Empty Cells"] --> M["Pick Cell with Fewest<br/>Valid Digits (MCV)"]
    M --> Z{"0 Valid<br/>Digits?"}
    Z -->|"Yes"| P["✂️ Dead End: Backtrack<br/>Immediately"]
    Z -->|"No"| T["Try Each Valid Digit<br/>& Recurse"]

    style S fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style M fill:#fff8e1,stroke:#f57f17,color:#e65100
    style Z fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style P fill:#ffebee,stroke:#c62828,color:#b71c1c
    style T fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

To map any cell `(row, col)` to its `3 x 3` box index (`0..8`), use:
`boxId = (row / 3) * 3 + (col / 3)` (integer division).

### 4. Explicit Complexity Deconstruction
- **Time Complexity:** `O(9^E)` worst case where `E` is the number of empty cells (`E <= 81`), though with `O(1)` bitmask/set checks and the MCV heuristic, standard puzzles solve in microseconds (typically exploring a few dozen to a few hundred states).
- **Auxiliary Space:** `O(E)` for the recursion stack (`<= 81` frames) plus `O(1)` fixed-size arrays (`9` row masks, `9` col masks, `9` box masks, and the list of empty cells).
- **Output Space:** `O(1)` because the `9 x 9` board is modified in-place.

### 5. Complete Dual-Language Implementation: Sudoku Solver

#### C# (.NET 8/9)
```csharp
using System;
using System.Collections.Generic;

public class SudokuSolver
{
    public bool SolveSudoku(char[][] board)
    {
        if (board == null || board.Length != 9) return false;

        // Bitmasks for O(1) constraint checks: bit (d - 1) is 1 if digit d is used
        int[] rows = new int[9];
        int[] cols = new int[9];
        int[] boxes = new int[9];
        var empties = new List<(int r, int c)>();

        for (int r = 0; r < 9; r++)
        {
            if (board[r] == null || board[r].Length != 9) return false;
            for (int c = 0; c < 9; c++)
            {
                char ch = board[r][c];
                if (ch == '.')
                {
                    empties.Add((r, c));
                }
                else
                {
                    int bit = 1 << (ch - '1');
                    int box = (r / 3) * 3 + (c / 3);
                    // Guard against invalid initial boards with duplicate digits
                    if ((rows[r] & bit) != 0 || (cols[c] & bit) != 0 || (boxes[box] & bit) != 0)
                        return false;

                    rows[r] |= bit;
                    cols[c] |= bit;
                    boxes[box] |= bit;
                }
            }
        }

        bool Backtrack(int filledCount)
        {
            if (filledCount == empties.Count) return true;

            // MCV heuristic: swap the most constrained empty cell into position filledCount
            int bestIdx = -1;
            int minCandidates = 10;
            int bestMask = 0;

            for (int i = filledCount; i < empties.Count; i++)
            {
                var (r, c) = empties[i];
                int box = (r / 3) * 3 + (c / 3);
                int used = rows[r] | cols[c] | boxes[box];
                int available = (~used) & 0x1FF; // 9 bits for digits 1..9
                int count = System.Numerics.BitOperations.PopCount((uint)available);

                if (count == 0) return false; // Prune immediately: impossible cell
                if (count < minCandidates)
                {
                    minCandidates = count;
                    bestIdx = i;
                    bestMask = available;
                    if (count == 1) break; // Cannot do better than 1 candidate
                }
            }

            // Swap chosen cell to current position
            (empties[filledCount], empties[bestIdx]) = (empties[bestIdx], empties[filledCount]);
            var (row, col) = empties[filledCount];
            int b = (row / 3) * 3 + (col / 3);

            // Try each available candidate bit
            while (bestMask != 0)
            {
                int lsb = bestMask & -bestMask;
                int digitIdx = System.Numerics.BitOperations.TrailingZeroCount((uint)lsb);
                bestMask ^= lsb;

                // Choose
                board[row][col] = (char)('1' + digitIdx);
                rows[row] |= lsb;
                cols[col] |= lsb;
                boxes[b] |= lsb;

                if (Backtrack(filledCount + 1)) return true;

                // Unchoose (backtrack)
                board[row][col] = '.';
                rows[row] ^= lsb;
                cols[col] ^= lsb;
                boxes[b] ^= lsb;
            }

            // Restore swap order before returning
            (empties[filledCount], empties[bestIdx]) = (empties[bestIdx], empties[filledCount]);
            return false;
        }

        return Backtrack(0);
    }
}
```

#### Python (3.11+)
```python
from typing import List, Tuple


def solve_sudoku(board: List[List[str]]) -> bool:
    """Solve a 9x9 Sudoku board in-place using bitmasks and MCV heuristic."""
    if not board or len(board) != 9 or any(len(row) != 9 for row in board):
        return False

    rows = [0] * 9
    cols = [0] * 9
    boxes = [0] * 9
    empties: List[Tuple[int, int]] = []

    for r in range(9):
        for c in range(9):
            ch = board[r][c]
            if ch == ".":
                empties.append((r, c))
            else:
                bit = 1 << (ord(ch) - ord("1"))
                box = (r // 3) * 3 + (c // 3)
                # Guard against invalid initial boards with duplicate digits
                if (rows[r] & bit) or (cols[c] & bit) or (boxes[box] & bit):
                    return False
                rows[r] |= bit
                cols[c] |= bit
                boxes[box] |= bit

    def backtrack(idx: int) -> bool:
        if idx == len(empties):
            return True

        # MCV heuristic: find empty cell with fewest valid candidates
        best_i = -1
        min_count = 10
        best_avail = 0

        for i in range(idx, len(empties)):
            r, c = empties[i]
            box = (r // 3) * 3 + (c // 3)
            used = rows[r] | cols[c] | boxes[box]
            avail = (~used) & 0x1FF
            count = avail.bit_count()

            if count == 0:
                return False  # Dead end: this cell has no valid digits
            if count < min_count:
                min_count = count
                best_i = i
                best_avail = avail
                if count == 1:
                    break

        empties[idx], empties[best_i] = empties[best_i], empties[idx]
        r, c = empties[idx]
        box = (r // 3) * 3 + (c // 3)

        mask = best_avail
        while mask:
            lsb = mask & -mask
            digit_idx = lsb.bit_length() - 1
            mask ^= lsb

            # Choose
            board[r][c] = chr(ord("1") + digit_idx)
            rows[r] |= lsb
            cols[c] |= lsb
            boxes[box] |= lsb

            if backtrack(idx + 1):
                return True

            # Unchoose (backtrack)
            board[r][c] = "."
            rows[r] ^= lsb
            cols[c] ^= lsb
            boxes[box] ^= lsb

        empties[idx], empties[best_i] = empties[best_i], empties[idx]
        return False

    return backtrack(0)
```

### 6. Edge-Case Dry Run
- **Already-solved board:** `empties` is empty (`len == 0`), `Backtrack(0)` hits `filledCount == 0` and immediately returns `true`.
- **Invalid initial board (two `5`s in Row 0):** Caught during pre-scan (`(rows[r] & bit) != 0`), returning `false` in `O(1)` before any recursion starts.
- **Unsolvable valid board:** MCV hits `count == 0` early, backtracks through all choices, and returns `false` without corrupting the input board.

---

## 🔍 PART 3: PERMUTATIONS & COMBINATIONS

### 1. Clarify Inputs, Boundaries & Contracts
- **Permutations (LeetCode #46):** Given distinct integers `nums`, return all possible orderings.
- **Combinations (LeetCode #77):** Given `n` (or an array of `n` elements) and `k`, return all subsets of size `k` where order does *not* matter (`[1, 2]` is the same as `[2, 1]`).
- **What to Say Out Loud:** *"The key difference between permutations and combinations is whether order matters. For permutations, I track which indices are currently `used` so I can pick any unused element at any position. For combinations, I pass a `startIndex` forward so I only pick elements to the right of my last choice—guaranteeing each subset appears in strictly increasing index order and never repeats."*

### 2. Intuitive Hook & Pattern Pivot
- **Permutations = Arranging trophies on a shelf:** Putting Trophy A on the left and Trophy B on the right is a *different* display from B on the left and A on the right. Every unused trophy is fair game for the next slot.
- **Combinations = Packing a carry-on bag:** Packing a shirt then a book gives the *exact same* bag as packing the book then the shirt. To avoid counting the same bag twice, you agree to always pack items in catalog order (`startIndex` moves forward to `i + 1`).

### 3. Step-by-Step Trace: 2-Combinations of `[1, 2, 3]`

| Step | `startIndex` | `current` | Loop `i` | Action |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `0` | `[]` | `0` (`1`) | Choose `1` -> recurse `(start=1, [1])` |
| 2 | `1` | `[1]` | `1` (`2`) | Choose `2` -> `len == 2`, record `[1, 2]`, backtrack |
| 3 | `1` | `[1]` | `2` (`3`) | Choose `3` -> `len == 2`, record `[1, 3]`, backtrack |
| 4 | `0` | `[]` | `1` (`2`) | Choose `2` -> recurse `(start=2, [2])` |
| 5 | `2` | `[2]` | `2` (`3`) | Choose `3` -> `len == 2`, record `[2, 3]`, backtrack |
| 6 | `0` | `[]` | `2` (`3`) | Remaining elements (`0`) < needed (`2`) -> **Pruned!** |

### 4. Permutations vs. Combinations Comparison

| Dimension | Permutation | Combination |
| :--- | :--- | :--- |
| **Order matters?** | Yes (`[1, 2] != [2, 1]`) | No (`[1, 2] == [2, 1]`) |
| **Total count** | `P(n, n) = n!` | `C(n, k) = n! / (k! * (n - k)!)` |
| **Duplicate avoidance** | `used[i]` boolean array (`O(1)` lookup) | `startIndex` parameter (`i + 1`) |
| **Smart pruning** | Skip `used[i]` (and `nums[i] == nums[i-1]` if duplicates exist) | Stop loop when `n - i < k - current.Count` |

### 5. Explicit Complexity Deconstruction
- **Permutations:**
  - **Time Complexity:** `O(N * N!)` — there are `N!` permutations and copying each takes `O(N)`.
  - **Auxiliary Space:** `O(N)` for the recursion stack, `used` array, and `current` list.
  - **Output Space:** `O(N * N!)` to store all permutations.
- **Combinations:**
  - **Time Complexity:** `O(k * C(N, k))` — each valid combination of size `k` is copied once.
  - **Auxiliary Space:** `O(k)` for the recursion stack and `current` list.
  - **Output Space:** `O(k * C(N, k))`.

### 6. Complete Dual-Language Implementation: Permutations & Combinations

#### C# (.NET 8/9)
```csharp
using System;
using System.Collections.Generic;

public class CombinatoricsSolver
{
    public IList<IList<int>> Permute(int[] nums)
    {
        var result = new List<IList<int>>();
        if (nums == null || nums.Length == 0) return result;

        bool[] used = new bool[nums.Length];
        var current = new List<int>(nums.Length);

        void Backtrack()
        {
            if (current.Count == nums.Length)
            {
                result.Add(new List<int>(current)); // Snapshot current permutation
                return;
            }

            for (int i = 0; i < nums.Length; i++)
            {
                if (used[i]) continue; // O(1) check avoids O(N) list scan

                // Choose
                used[i] = true;
                current.Add(nums[i]);

                // Explore
                Backtrack();

                // Unchoose
                current.RemoveAt(current.Count - 1);
                used[i] = false;
            }
        }

        Backtrack();
        return result;
    }

    public IList<IList<int>> Combine(int n, int k)
    {
        var result = new List<IList<int>>();
        if (k == 0)
        {
            result.Add(new List<int>()); // One way to choose 0 items: the empty set
            return result;
        }
        if (n <= 0 || k < 0 || k > n) return result;

        var current = new List<int>(k);

        void Backtrack(int start)
        {
            if (current.Count == k)
            {
                result.Add(new List<int>(current));
                return;
            }

            // Pruning: we still need (k - current.Count) elements.
            // No need to start past n - needed + 1.
            int needed = k - current.Count;
            int maxStart = n - needed + 1;

            for (int i = start; i <= maxStart; i++)
            {
                current.Add(i);
                Backtrack(i + 1); // Strictly increasing index prevents duplicate subsets
                current.RemoveAt(current.Count - 1);
            }
        }

        Backtrack(1);
        return result;
    }
}
```

#### Python (3.11+)
```python
from typing import List


def permute(nums: List[int]) -> List[List[int]]:
    """Generate all permutations of distinct integers."""
    if not nums:
        return []

    result: List[List[int]] = []
    used = [False] * len(nums)
    current: List[int] = []

    def backtrack() -> None:
        if len(current) == len(nums):
            result.append(current.copy())  # Copy snapshot so backtracking doesn't mutate it
            return

        for i, val in enumerate(nums):
            if used[i]:
                continue

            # Choose
            used[i] = True
            current.append(val)

            # Explore
            backtrack()

            # Unchoose
            current.pop()
            used[i] = False

    backtrack()
    return result


def combine(n: int, k: int) -> List[List[int]]:
    """Generate all k-combinations from 1..n."""
    if k == 0:
        return [[]]  # Exactly one way to choose 0 elements
    if n <= 0 or k < 0 or k > n:
        return []

    result: List[List[int]] = []
    current: List[int] = []

    def backtrack(start: int) -> None:
        if len(current) == k:
            result.append(current.copy())
            return

        # Prune branches that don't have enough remaining numbers to reach size k
        needed = k - len(current)
        max_start = n - needed + 1

        for i in range(start, max_start + 1):
            current.append(i)
            backtrack(i + 1)  # Move forward to avoid duplicate combinations
            current.pop()

    backtrack(1)
    return result
```

### 7. Edge-Case Dry Run
- **Empty `nums` (`[]`):** `Permute` returns `[]` cleanly.
- **`k = 0` in `Combine(3, 0)`:** Returns `[[]]` (there is 1 way to choose 0 items).
- **`k > n` in `Combine(2, 5)`:** Guard returns `[]` immediately.
- **What if the interviewer adds duplicate numbers (e.g., `[1, 1, 2]`)?** Sort `nums` first, and add `if (i > 0 && nums[i] == nums[i - 1] && !used[i - 1]) continue;` in Permutations (or `if (i > start && nums[i] == nums[i - 1]) continue;` in Combinations) so identical values at the same recursion level are skipped.

---

## 🔍 PART 4: WORD SEARCH & MAZE PROBLEMS

### 1. Clarify Inputs, Boundaries & Contracts
- **Word Search (LeetCode #79):** Given an `m x n` grid of characters and a string `word`, return `true` if `word` exists by moving up, down, left, or right without reusing the same cell twice in a single path.
- **Maze Solving:** Given an `m x n` grid where `0` is an open path and `1` is a wall, find a valid path of coordinates from `start` to `end`.
- **What to Say Out Loud:** *"Both problems are 4-directional grid DFS with backtracking. The crucial detail is unmarking `visited` when a path hits a dead end—unlike standard graph flood-fill where you visit a node once forever, here a cell might fail as part of one path but succeed when approached from a different direction."*

### 2. Intuitive Hook & Pattern Pivot
Think of tracing a word on a Boggle board with your finger. As your finger steps onto a tile, you cover it with a coin so you don't step on it twice in the same word. If the next letter isn't nearby, you **pick the coin back up** as you lift your finger—leaving the tile free for another path to use later. (In-place, you can even temporarily overwrite `board[r][c] = '#'` instead of allocating a separate `visited` matrix, then restore the original character on backtrack!)

### 3. Explicit Complexity Deconstruction
Let `R` = rows, `C` = columns, `L` = word length (or path length `<= R * C`).
- **Word Search:**
  - **Time Complexity:** `O(R * C * 3^L)`. Every starting cell can branch into at most 3 new directions per step (you never go back to the cell you just came from).
  - **Auxiliary Space:** `O(L)` for the recursion call stack when marking visited cells in-place.
  - **Output Space:** `O(1)` (boolean return).
- **Maze Solving:**
  - **Time Complexity:** `O(R * C)` if we only need *any* path (or `O(3^(R * C))` if backtracking without global visited pruning, though for finding *one* path in a static maze, keeping `visited` marked permanently is actually safe and `O(R * C)`—here we show standard backtracking with unmarking so it generalizes to constrained-path problems).
  - **Auxiliary Space:** `O(R * C)` for `visited` and recursion stack.
  - **Output Space:** `O(R * C)` for the returned `path` list.

### 4. Complete Dual-Language Implementation: Word Search & Maze Solving

#### C# (.NET 8/9)
```csharp
using System;
using System.Collections.Generic;

public class GridBacktrackingSolver
{
    private static readonly (int dr, int dc)[] Directions = { (0, 1), (1, 0), (0, -1), (-1, 0) };

    public bool Exist(char[][] board, string word)
    {
        if (string.IsNullOrEmpty(word)) return true;
        if (board == null || board.Length == 0 || board[0].Length == 0) return false;

        int rows = board.Length, cols = board[0].Length;

        bool Backtrack(int r, int c, int idx)
        {
            if (idx == word.Length) return true; // Matched every character
            if (r < 0 || c < 0 || r >= rows || c >= cols) return false;
            if (board[r][c] != word[idx]) return false; // Also rejects '#' (already visited)

            // Choose: mark cell in-place to save O(R*C) visited memory
            char temp = board[r][c];
            board[r][c] = '#';

            foreach (var (dr, dc) in Directions)
            {
                if (Backtrack(r + dr, c + dc, idx + 1))
                {
                    board[r][c] = temp; // Restore board before returning
                    return true;
                }
            }

            // Unchoose: restore cell for other starting paths
            board[r][c] = temp;
            return false;
        }

        for (int r = 0; r < rows; r++)
        {
            for (int c = 0; c < cols; c++)
            {
                if (board[r][c] == word[0] && Backtrack(r, c, 0))
                    return true;
            }
        }

        return false;
    }

    public List<(int r, int c)>? FindMazePath(int[][] maze, (int r, int c) start, (int r, int c) end)
    {
        if (maze == null || maze.Length == 0 || maze[0].Length == 0) return null;
        int rows = maze.Length, cols = maze[0].Length;

        bool InBounds(int r, int c) => r >= 0 && c >= 0 && r < rows && c < cols;
        if (!InBounds(start.r, start.c) || !InBounds(end.r, end.c)) return null;
        if (maze[start.r][start.c] == 1 || maze[end.r][end.c] == 1) return null;

        var visited = new bool[rows, cols];
        var path = new List<(int r, int c)>();

        bool Backtrack(int r, int c)
        {
            if (!InBounds(r, c) || maze[r][c] == 1 || visited[r, c])
                return false;

            // Choose
            visited[r, c] = true;
            path.Add((r, c));

            if ((r, c) == end) return true; // Reached destination

            foreach (var (dr, dc) in Directions)
            {
                if (Backtrack(r + dr, c + dc))
                    return true;
            }

            // Unchoose: dead end, remove from path and unmark
            path.RemoveAt(path.Count - 1);
            visited[r, c] = false;
            return false;
        }

        return Backtrack(start.r, start.c) ? path : null;
    }
}
```

#### Python (3.11+)
```python
from typing import List, Optional, Tuple

DIRECTIONS = ((0, 1), (1, 0), (0, -1), (-1, 0))


def word_exist(board: List[List[str]], word: str) -> bool:
    """Return True if word can be formed by adjacent cells without reuse."""
    if not word:
        return True
    if not board or not board[0]:
        return False

    rows, cols = len(board), len(board[0])

    def backtrack(r: int, c: int, idx: int) -> bool:
        if idx == len(word):
            return True
        if r < 0 or c < 0 or r >= rows or c >= cols or board[r][c] != word[idx]:
            return False

        # Choose: mark cell in-place
        temp = board[r][c]
        board[r][c] = "#"

        for dr, dc in DIRECTIONS:
            if backtrack(r + dr, c + dc, idx + 1):
                board[r][c] = temp  # Leave input grid intact
                return True

        # Unchoose: restore cell for future paths
        board[r][c] = temp
        return False

    for r in range(rows):
        for c in range(cols):
            if board[r][c] == word[0] and backtrack(r, c, 0):
                return True
    return False


def find_maze_path(
    maze: List[List[int]],
    start: Tuple[int, int],
    end: Tuple[int, int],
) -> Optional[List[Tuple[int, int]]]:
    """Find a path from start to end in a 0/1 maze (1 = wall)."""
    if not maze or not maze[0]:
        return None
    rows, cols = len(maze), len(maze[0])

    def in_bounds(r: int, c: int) -> bool:
        return 0 <= r < rows and 0 <= c < cols

    if not in_bounds(*start) or not in_bounds(*end):
        return None
    if maze[start[0]][start[1]] == 1 or maze[end[0]][end[1]] == 1:
        return None

    visited = [[False] * cols for _ in range(rows)]
    path: List[Tuple[int, int]] = []

    def backtrack(r: int, c: int) -> bool:
        if not in_bounds(r, c) or maze[r][c] == 1 or visited[r][c]:
            return False

        # Choose
        visited[r][c] = True
        path.append((r, c))

        if (r, c) == end:
            return True

        for dr, dc in DIRECTIONS:
            if backtrack(r + dr, c + dc):
                return True

        # Unchoose
        path.pop()
        visited[r][c] = False
        return False

    return path if backtrack(*start) else None
```

### 5. Edge-Case Dry Run
- **Single-cell grid `[['a']]` with `word = "a"`:** `idx == 0` matches `'a'`, recurses to `idx == 1 == len(word)` and returns `true` (note why checking `idx == len(word)` *before* bounds check matters—if `word` is 1 char and board is `1 x 1`, stepping to `(0, 1)` would otherwise fail the bounds check before checking `idx == len(word)`!).
- **Blocked start or end in Maze:** Caught before recursion by `maze[start] == 1 || maze[end] == 1`, returning `null`/`None`.

---

## 🎯 DAY 2 SUMMARY
Today you moved from theory to six interview-ready backtracking solutions. Notice the recurring theme: **pre-index constraints for `O(1)` checks** (N-Queens sets, Sudoku bitmasks), **prevent duplicate work via ordering** (`startIndex` in Combinations), and **always restore state on backtrack** (unmarking `used`, `visited`, or `'#'`).

---

# 📅 DAY 3: BRANCH & BOUND OPTIMIZATION

## 🎯 Day Objective
Master Branch & Bound for optimization problems—using optimistic bounds and Best-First Search (Priority Queues) to prune away suboptimal branches.

### ⏱️ Time Allocation
- Branch & Bound Concept: 20 minutes
- Bounding Techniques: 20 minutes
- Best-First Search: 15 minutes
- TSP & Knapsack Applications: 20 minutes
- Analysis & Comparison: 15 minutes

---

## 🔍 PART 1: BRANCH & BOUND FRAMEWORK

### The Physical Analogy: Booking the Cheapest Multi-City Trip
Suppose you want to fly to 5 cities and return home for the lowest total ticket price. You already found one complete itinerary that costs **800 dollars**. Now you are looking at a partial itinerary that visits 2 cities and has already cost **650 dollars**, and you know the cheapest flights out of the remaining 3 cities cost at least **200 dollars** combined.

Even without checking the exact routes for those remaining 3 cities, you know that partial itinerary can *never* finish below `650 + 200 = 850` dollars—which is already worse than your `800`-dollar ticket in hand! So you throw that partial itinerary in the trash immediately.

That is **Branch & Bound**:
- **Branch:** Split a partial state into child decisions (just like backtracking).
- **Bound:** Compute an optimistic best-case estimate for completing that partial state.
- **Prune:** If the optimistic bound cannot beat the best complete solution found so far (`bestValue`), discard the entire subtree.

### Backtracking vs. Branch & Bound

| Dimension | Backtracking | Branch & Bound |
| :--- | :--- | :--- |
| **Primary Goal** | Find *any* valid solution or *all* valid solutions | Find the **single optimal** (min or max) solution |
| **Pruning Trigger** | Hard constraint violation only | Hard constraint violation **plus** optimistic bound worse than `bestValue` |
| **Search Order** | Usually Depth-First Search (DFS) | Usually **Best-First Search** (Priority Queue ordered by bound) |
| **Memory Profile** | `O(depth)` on call stack | `O(active states)` in Priority Queue |

### Best-First Branch & Bound Flow

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}}}%%
flowchart TD
    PQ["📥 Pop Best Bound State<br/>from Priority Queue"] --> C1{"Bound Worse Than<br/>Best Known?"}
    C1 -->|"Yes"| PR["✂️ Prune Subtree"]
    C1 -->|"No"| C2{"Complete<br/>Solution?"}
    C2 -->|"Yes"| UP["🏆 Update Best Known"]
    C2 -->|"No"| BR["🌿 Branch Children &<br/>Enqueue Promising Ones"]

    style PQ fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style C1 fill:#fff8e1,stroke:#f57f17,color:#e65100
    style PR fill:#ffebee,stroke:#c62828,color:#b71c1c
    style C2 fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style UP fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style BR fill:#e0f2f1,stroke:#00695c,color:#004d40
```

---

## 🔍 PART 2: BOUNDING STRATEGIES

### Upper vs. Lower Bounds
Depending on whether you are minimizing or maximizing, the meaning of your bound flips:
- **Minimization (e.g., TSP shortest tour):** Your `bestKnown` is an **upper bound** (you can definitely do at least this well). For each partial state, you compute an optimistic **lower bound** (the cheapest possible completion). You prune whenever `lowerBound >= bestKnown`.
- **Maximization (e.g., 0-1 Knapsack):** Your `bestKnown` is a **lower bound** (you can definitely earn at least this much value). For each partial state, you compute an optimistic **upper bound** (the highest possible completion, e.g., via fractional relaxation). You prune whenever `upperBound <= bestKnown`.

The golden rule: **Your bound must be optimistic (admissible).** If your bound ever over-estimates a minimization cost or under-estimates a maximization value, you might accidentally prune the true optimal answer!

---

## 🔍 PART 3: TRAVELING SALESMAN PROBLEM (TSP) WITH BRANCH & BOUND

### 1. Clarify Inputs, Boundaries & Contracts
Given `n` cities and an `n x n` distance matrix `dist[u][v]`, find the minimum-cost tour starting at city `0`, visiting every city exactly once, and returning to city `0`.
- **Constraints:** `1 <= n <= 15` for exact Branch & Bound in interviews; non-negative edge weights (`dist[i][i] = 0`).
- **What to Say Out Loud:** *"Brute force tries all `(n - 1)!` tours. With Branch & Bound, I'll use a min-heap ordered by a lower bound: `costSoFar + sum of cheapest outgoing edges` for the current city and every unvisited city. As soon as a partial tour's lower bound reaches `bestCost`, I prune it."*

### 2. Naive Baseline, Bottleneck & Pattern Pivot
- **Naive Baseline:** Generate all `(n - 1)!` permutations of cities `1..n-1` and sum the tour cost. For `n = 12`, `11! = 39.9 million` tours.
- **Bottleneck:** Exploring hopeless prefixes (like taking a massive 500-mile edge at step 1 when a 100-mile complete tour already exists).
- **Intuitive Hook (Minimum Outgoing Edge Bound):** Every unvisited city *must* be exited once, and our current city *must* be exited once to continue the tour. Therefore, the remaining tour cost is **at least** the sum of the cheapest available outgoing edge from the current city and from each unvisited city. That gives a fast, guaranteed optimistic lower bound.

### 3. Explicit Complexity Deconstruction
- **Time Complexity:** `O(n! * n)` worst case if no pruning occurs, though in practice Best-First Branch & Bound prunes the vast majority of states and runs orders of magnitude faster than brute force.
- **Auxiliary Space:** `O(n * 2^n)` or proportional to the number of live states stored in the priority queue (`bitmask` of visited cities keeps each state compact).
- **Output Space:** `O(n)` to return the optimal tour and its total cost.

### 4. Complete Dual-Language Implementation: TSP (Branch & Bound)

#### C# (.NET 8/9)
```csharp
using System;
using System.Collections.Generic;

public class TspBranchAndBound
{
    private record State(int City, int VisitedMask, int Cost, int LowerBound, List<int> Path);

    public (int MinCost, List<int> Tour) Solve(int[][] dist)
    {
        if (dist == null || dist.Length == 0) return (0, new List<int>());
        int n = dist.Length;
        if (n == 1) return (0, new List<int> { 0, 0 });

        // Precompute cheapest outgoing edge from each city for fast O(n) lower bounds
        int[] minOut = new int[n];
        for (int i = 0; i < n; i++)
        {
            int best = int.MaxValue;
            for (int j = 0; j < n; j++)
            {
                if (i != j && dist[i][j] < best) best = dist[i][j];
            }
            minOut[i] = best == int.MaxValue ? 0 : best;
        }

        int ComputeLowerBound(int currentCity, int visitedMask, int costSoFar)
        {
            int bound = costSoFar + minOut[currentCity];
            for (int city = 0; city < n; city++)
            {
                if ((visitedMask & (1 << city)) == 0)
                {
                    bound += minOut[city];
                }
            }
            return bound;
        }

        int allVisited = (1 << n) - 1;
        int bestCost = int.MaxValue;
        var bestTour = new List<int>();

        var pq = new PriorityQueue<State, int>();
        int rootBound = ComputeLowerBound(0, 1, 0);
        pq.Enqueue(new State(0, 1, 0, rootBound, new List<int> { 0 }), rootBound);

        while (pq.Count > 0)
        {
            var curr = pq.Dequeue();

            // Prune: even the optimistic lower bound cannot beat bestCost
            if (curr.LowerBound >= bestCost) continue;

            if (curr.VisitedMask == allVisited)
            {
                int returnCost = dist[curr.City][0];
                if (returnCost < int.MaxValue && curr.Cost + returnCost < bestCost)
                {
                    bestCost = curr.Cost + returnCost;
                    bestTour = new List<int>(curr.Path) { 0 };
                }
                continue;
            }

            for (int next = 0; next < n; next++)
            {
                if ((curr.VisitedMask & (1 << next)) != 0) continue;

                int nextCost = curr.Cost + dist[curr.City][next];
                if (nextCost >= bestCost) continue; // Immediate prune

                int nextMask = curr.VisitedMask | (1 << next);
                int nextBound = nextMask == allVisited
                    ? nextCost + dist[next][0]
                    : ComputeLowerBound(next, nextMask, nextCost);

                if (nextBound < bestCost)
                {
                    var nextPath = new List<int>(curr.Path) { next };
                    pq.Enqueue(new State(next, nextMask, nextCost, nextBound, nextPath), nextBound);
                }
            }
        }

        return (bestCost == int.MaxValue ? -1 : bestCost, bestTour);
    }
}
```

#### Python (3.11+)
```python
import heapq
from typing import List, Tuple


def tsp_branch_and_bound(dist: List[List[int]]) -> Tuple[int, List[int]]:
    """Solve TSP using Best-First Branch & Bound with outgoing-edge lower bounds."""
    if not dist:
        return 0, []
    n = len(dist)
    if n == 1:
        return 0, [0, 0]

    # Precompute minimum outgoing edge from each city for O(n) lower-bound computation
    min_out = [
        min((dist[i][j] for j in range(n) if i != j), default=0)
        for i in range(n)
    ]

    def lower_bound(city: int, mask: int, cost: int) -> int:
        bound = cost + min_out[city]
        for c in range(n):
            if not (mask & (1 << c)):
                bound += min_out[c]
        return bound

    all_visited = (1 << n) - 1
    best_cost = float("inf")
    best_tour: List[int] = []

    root_bound = lower_bound(0, 1, 0)
    # Priority queue stores (bound, cost, city, visited_mask, path)
    pq: List[Tuple[int, int, int, int, List[int]]] = [(root_bound, 0, 0, 1, [0])]

    while pq:
        bound, cost, city, mask, path = heapq.heappop(pq)

        # Prune branches that cannot beat the best tour found so far
        if bound >= best_cost:
            continue

        if mask == all_visited:
            total = cost + dist[city][0]
            if total < best_cost:
                best_cost = total
                best_tour = path + [0]
            continue

        for nxt in range(n):
            if mask & (1 << nxt):
                continue

            next_cost = cost + dist[city][nxt]
            if next_cost >= best_cost:
                continue

            next_mask = mask | (1 << nxt)
            next_bound = (
                next_cost + dist[nxt][0]
                if next_mask == all_visited
                else lower_bound(nxt, next_mask, next_cost)
            )

            if next_bound < best_cost:
                heapq.heappush(pq, (next_bound, next_cost, nxt, next_mask, path + [nxt]))

    return (int(best_cost), best_tour) if best_cost != float("inf") else (-1, [])
```

### 5. Edge-Case Dry Run
- **Empty matrix (`[]`):** Returns `(0, [])`.
- **`n = 1`:** Returns `(0, [0, 0])` immediately without entering the heap loop.

---

## 🔍 PART 4: 0-1 KNAPSACK WITH BRANCH & BOUND

### 1. Clarify Inputs, Boundaries & Contracts
Given `n` items with `(weight, value)` and a knapsack `capacity`, maximize total value without exceeding `capacity`. Each item can be taken at most once (`0` or `1`).
- **What to Say Out Loud:** *"0-1 Knapsack is normally solved with DP in `O(n * W)`, which is slow if `W` is huge (e.g., `10^9`). Branch & Bound handles large capacities gracefully by sorting items by value-to-weight ratio descending and using **fractional knapsack** as an optimistic upper bound inside a max-heap."*

### 2. Intuitive Hook & Step-by-Step Trace
Suppose `capacity = 10` and items sorted by value/weight ratio are:
`C(w=3, v=8, ratio=2.67)`, `A(w=5, v=10, ratio=2.0)`, `B(w=4, v=5, ratio=1.25)`.

| Step | Node `(idx, weight, value)` | Optimistic Fractional Bound | `bestValue` | Action |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `(0, 0, 0)` | `8 + 10 + (2/4)*5 = 20.5` | `0` | Root: branch Include `C` and Exclude `C` |
| 2 | `(1, 3, 8)` (Inc `C`) | `8 + 10 + (2/4)*5 = 20.5` | `8` | Pop highest bound (`20.5`). Branch `A` |
| 3 | `(2, 8, 18)` (Inc `A`) | `18 + (2/4)*5 = 20.5` | `18` | Pop `(2, 8, 18)`. `B` doesn't fit (`8+4 > 10`), Exclude `B` -> leaf `18` |
| 4 | `(2, 3, 8)` (Exc `A`) | `8 + 5 = 13.0` | `18` | `13.0 <= 18` -> **Pruned!** |
| 5 | `(1, 0, 0)` (Exc `C`) | `10 + 5 = 15.0` | `18` | `15.0 <= 18` -> **Pruned!** Optimal = `18` |

### 3. Explicit Complexity Deconstruction
- **Time Complexity:** `O(2^N)` worst case, though sorting by value/weight ratio plus fractional upper-bound pruning resolves typical instances in a tiny fraction of the `2^N` tree.
- **Auxiliary Space:** `O(2^N)` worst-case heap size (`O(N)` per state).
- **Output Space:** `O(1)` (integer maximum value).

### 4. Complete Dual-Language Implementation: 0-1 Knapsack (Branch & Bound)

#### C# (.NET 8/9)
```csharp
using System;
using System.Collections.Generic;
using System.Linq;

public record KnapsackItem(int Weight, int Value);

public class KnapsackBranchAndBound
{
    private record State(int Index, int Weight, int Value, double UpperBound);

    public int Solve(IReadOnlyList<KnapsackItem> items, int capacity)
    {
        if (items == null || items.Count == 0 || capacity <= 0)
            return 0; // Guard against empty input or zero capacity

        // Sort by value-to-weight ratio descending so fractional bounds are tight
        var sorted = items
            .Where(it => it.Weight > 0)
            .OrderByDescending(it => (double)it.Value / it.Weight)
            .ToList();

        int n = sorted.Count;
        if (n == 0) return 0;

        int bestValue = 0;

        // .NET PriorityQueue is a min-heap; negate UpperBound to behave as a max-heap
        var pq = new PriorityQueue<State, double>();

        double rootBound = ComputeUpperBound(sorted, n, capacity, 0, 0, 0);
        pq.Enqueue(new State(0, 0, 0, rootBound), -rootBound);

        while (pq.Count > 0)
        {
            var current = pq.Dequeue();

            // Prune: even the optimistic fractional bound cannot beat bestValue
            if (current.UpperBound <= bestValue)
                continue;

            if (current.Index == n)
            {
                bestValue = Math.Max(bestValue, current.Value);
                continue;
            }

            var item = sorted[current.Index];

            // Branch 1: Include current item (if it fits)
            if (current.Weight + item.Weight <= capacity)
            {
                int nextWeight = current.Weight + item.Weight;
                int nextValue = current.Value + item.Value;
                bestValue = Math.Max(bestValue, nextValue);

                double incBound = ComputeUpperBound(sorted, n, capacity, current.Index + 1, nextWeight, nextValue);
                if (incBound > bestValue)
                {
                    pq.Enqueue(new State(current.Index + 1, nextWeight, nextValue, incBound), -incBound);
                }
            }

            // Branch 2: Exclude current item
            double excBound = ComputeUpperBound(sorted, n, capacity, current.Index + 1, current.Weight, current.Value);
            if (excBound > bestValue)
            {
                pq.Enqueue(new State(current.Index + 1, current.Weight, current.Value, excBound), -excBound);
            }
        }

        return bestValue;
    }

    private static double ComputeUpperBound(
        List<KnapsackItem> sorted, int n, int capacity, int idx, int weight, int value)
    {
        if (weight >= capacity) return value;

        double bound = value;
        int remaining = capacity - weight;

        for (int i = idx; i < n && remaining > 0; i++)
        {
            if (sorted[i].Weight <= remaining)
            {
                remaining -= sorted[i].Weight;
                bound += sorted[i].Value;
            }
            else
            {
                // Take fractional part of the next item to form an optimistic upper bound
                bound += sorted[i].Value * ((double)remaining / sorted[i].Weight);
                remaining = 0;
            }
        }

        return bound;
    }
}
```

#### Python (3.11+)
```python
import heapq
from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class KnapsackItem:
    weight: int
    value: int


def knapsack_branch_and_bound(items: List[KnapsackItem], capacity: int) -> int:
    """Solve 0-1 Knapsack using Best-First Branch & Bound."""
    if not items or capacity <= 0:
        return 0  # Guard against empty input or non-positive capacity

    # Sort by value/weight ratio descending for tight fractional upper bounds
    sorted_items = sorted(
        (it for it in items if it.weight > 0),
        key=lambda it: it.value / it.weight,
        reverse=True,
    )
    n = len(sorted_items)
    if n == 0:
        return 0

    def upper_bound(idx: int, weight: int, value: int) -> float:
        if weight >= capacity:
            return float(value)
        bound = float(value)
        remaining = capacity - weight
        for i in range(idx, n):
            it = sorted_items[i]
            if it.weight <= remaining:
                remaining -= it.weight
                bound += it.value
            else:
                # Optimistic fractional relaxation for the remaining capacity
                bound += it.value * (remaining / it.weight)
                break
        return bound

    best_value = 0
    # heapq is a min-heap; store negative upper bound for max-heap ordering
    root_bound = upper_bound(0, 0, 0)
    pq: List[tuple[float, int, int, int]] = [(-root_bound, 0, 0, 0)]

    while pq:
        neg_bound, idx, weight, value = heapq.heappop(pq)
        bound = -neg_bound

        # Prune branches that cannot beat the best feasible value found so far
        if bound <= best_value:
            continue

        if idx == n:
            best_value = max(best_value, value)
            continue

        item = sorted_items[idx]

        # Branch 1: Include item if capacity allows
        if weight + item.weight <= capacity:
            next_weight = weight + item.weight
            next_value = value + item.value
            best_value = max(best_value, next_value)
            inc_bound = upper_bound(idx + 1, next_weight, next_value)
            if inc_bound > best_value:
                heapq.heappush(pq, (-inc_bound, idx + 1, next_weight, next_value))

        # Branch 2: Exclude item
        exc_bound = upper_bound(idx + 1, weight, value)
        if exc_bound > best_value:
            heapq.heappush(pq, (-exc_bound, idx + 1, weight, value))

    return best_value
```

### 5. Edge-Case Dry Run
- **Empty `items` or `capacity <= 0`:** Returns `0` immediately.
- **All items heavier than `capacity`:** Branch 1 is never taken, `bestValue` stays `0`, and Branch 2 prunes as soon as `excBound <= 0` (or reaches `idx == n` with `0`).

---

## 🎯 DAY 3 SUMMARY
Branch & Bound upgrades backtracking from "find any valid answer" to "find the guaranteed optimal answer." Remember: pick an optimistic bound (minimum outgoing edges for TSP, fractional relaxation for Knapsack), put states in a Priority Queue so you explore the most promising branches first, and prune the moment `bound` cannot beat `bestValue`.

---

# 📅 DAY 4: AMORTIZED ANALYSIS

## 🎯 Day Objective
Master the three methods of amortized analysis—Aggregate, Accounting, and Potential—so you can prove why dynamic arrays, binary counters, and self-adjusting data structures stay fast over a long sequence of operations.

### ⏱️ Time Allocation
- Amortized Complexity Concept: 15 minutes
- Aggregate Method: 20 minutes
- Accounting Method: 20 minutes
- Potential Method: 20 minutes
- Applications: 15 minutes

---

## 🔍 PART 1: AMORTIZED ANALYSIS INTRODUCTION

### Why Worst-Case Per Operation Can Be Misleading
Think about appending items to a `List<T>` in C# or a `list` in Python. Most of the time, appending takes `O(1)`—you just drop the new item into the next open slot. Occasionally, the underlying array fills up, so the runtime allocates a new array of **double** the size and copies all `n` elements over, taking `O(n)` time.

If you only looked at the worst-case single operation, you would call `Append` an `O(n)` operation—which would falsely imply that appending `n` items takes `O(n^2)`! **Amortized analysis** fixes that pessimistic distortion by measuring the **average cost per operation over a worst-case sequence of `n` operations**. Because those `O(n)` resizes happen exponentially rarely (at sizes `1, 2, 4, 8, 16, ...`), the total cost of `n` appends is still `O(n)`, making each append **`O(1)` amortized**.

| Analysis Type | What It Measures | Example: Dynamic Array `Append` |
| :--- | :--- | :--- |
| **Worst-Case Single Op** | Slowest possible single call | `O(n)` (when resize triggers) |
| **Average-Case (Probabilistic)** | Expected cost assuming random inputs | Depends on input distribution |
| **Amortized** | Guaranteed average cost per op over *any* worst-case sequence | **`O(1)`** (no randomness needed!) |

---

## 🔍 PART 2: AGGREGATE METHOD

### The Physical Analogy: Buying a 10-Ride Subway Pass
With the **Aggregate Method**, you don't worry about which individual ride is expensive or cheap. You simply add up the total cost `T(n)` of `n` consecutive operations in the worst case, and divide by `n`: `Amortized Cost = T(n) / n`.

### Example 1: Dynamic Array with Doubling
Suppose you start with capacity `1` and perform `n` appends:
- Every append pays `1` unit for inserting the new element: `n` units total.
- Copies only happen when the size hits a power of 2 (`1, 2, 4, 8, ..., 2^k <= n`). The sum of all copies is `1 + 2 + 4 + ... + 2^k < 2n`.
- **Total cost:** `T(n) < n + 2n = 3n`.
- **Amortized cost per append:** `3n / n = 3 = O(1)`.

### Example 2: Binary Counter Increment
Imagine a `k`-bit binary counter starting at `0000` where you call `Increment()` `n` times, and each bit flip costs `1` unit:
- Bit 0 flips on **every** increment (`n` times).
- Bit 1 flips every **2nd** increment (`floor(n / 2)` times).
- Bit 2 flips every **4th** increment (`floor(n / 4)` times).
- Bit `i` flips `floor(n / 2^i)` times.
- **Total flips:** `n + n/2 + n/4 + ... < 2n`.
- **Amortized cost per increment:** `2n / n = 2 = O(1)`.

The Aggregate Method is wonderfully direct, though it assigns the same average cost to every operation type. When you have *different* operations (like `Push`, `Pop`, and `Multipop`), the Accounting and Potential methods give you sharper per-operation insight.

---

## 🔍 PART 3: ACCOUNTING METHOD

### The Physical Analogy: The Coffee Jar
With the **Accounting Method**, you act like a careful budgeter. You charge each cheap operation slightly more than its actual cost and drop the leftover credits into a "coffee jar" (your prepaid bank account). Later, when an expensive operation arrives, you pay for it using the credits already saved in the jar. As long as **the jar balance never drops below zero**, your chosen charges are a valid amortized upper bound!

### Dynamic Array Analysis with the Coffee Jar
Let's charge **3 credits** for every `Append`:
1. **Cheap append (array not full):** Actual cost is `1` credit (to write the item). You drop the remaining `3 - 1 = 2` credits into the jar.
2. **After doubling from `m` to `2m`:** The new array has `m` filled slots and `m` empty slots. Before the next resize at `2m`, you will perform `m` cheap appends, each depositing `2` credits—putting **`2m` credits** in the jar.
3. **Expensive append (array full at `2m`):** You need `2m` credits to copy all `2m` elements plus `1` credit to insert the new item (`2m + 1` total). Wait—your jar has `2m` credits, and the current append pays `3` credits, leaving `2m + 3 - (2m + 1) = 2` credits still left in the jar!

Because the jar balance is **always non-negative**, `Append` is proven to be **`3 = O(1)` amortized**.

---

## 🔍 PART 4: POTENTIAL METHOD

### The Physical Analogy: Stored Battery Energy
The **Potential Method** formalizes the coffee jar as a mathematical **potential function `Phi(state)`** that measures how much "stored energy" (or slack/imbalance) sits inside the data structure right now.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}}}%%
flowchart LR
    C["⚡ Cheap Op<br/>(Actual: 1)"] -->|"Stores +2 Energy<br/>Phi Increases"| B["🔋 Stored Potential<br/>Phi = 2*size - cap"]
    B -->|"Drains Energy<br/>Phi Drops"| E["💥 Resize Op<br/>(Actual: n + 1)"]

    style C fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style B fill:#fff8e1,stroke:#f57f17,color:#e65100
    style E fill:#ffebee,stroke:#c62828,color:#b71c1c
```

For operation `i`:
`Amortized Cost = Actual Cost + (Phi_after - Phi_before)`

As long as `Phi(initial) = 0` and `Phi(state) >= 0` for every reachable state, the sum of amortized costs is guaranteed to be an upper bound on the sum of actual costs.

### Dynamic Array Potential Proof
Define `Phi(state) = 2 * size - capacity`.
- **Initial state:** Empty array (`size = 0, capacity = 0`) -> `Phi = 0`. Since `size` is always at least `capacity / 2`, `Phi >= 0` always holds.
- **Case 1 — Cheap Append (`size < capacity`):**
  - `Actual Cost = 1`.
  - `size` increases by `1`, `capacity` stays unchanged, so `Delta Phi = +2`.
  - `Amortized Cost = 1 + 2 = 3`.
- **Case 2 — Expensive Append (`size = capacity = n`):**
  - `Actual Cost = n + 1` (copy `n` items + insert `1`).
  - Before: `Phi_before = 2n - n = n`.
  - After doubling (`size = n + 1, capacity = 2n`): `Phi_after = 2(n + 1) - 2n = 2`.
  - `Delta Phi = 2 - n`.
  - `Amortized Cost = (n + 1) + (2 - n) = 3`!

Notice how `n` cancels out completely! Whether an append triggers a resize or not, its amortized cost is **always `3`**.

---

## 🔍 PART 5: AMORTIZED APPLICATIONS IN REAL SYSTEMS

Many famous data structures rely on this exact principle—an occasional expensive restructuring step makes future operations cheap:

| Data Structure | Key Operations | Worst-Case Single Op | Amortized Cost | Why It Works |
| :--- | :--- | :--- | :--- | :--- |
| **Dynamic Array (`List<T>`)** | `Append` | `O(n)` | `O(1)` | Doubling capacity spaces out copies exponentially |
| **Hash Table** | `Insert` / `Lookup` | `O(n)` (rehash) | `O(1)` | Rehashing at load factor threshold doubles bucket count |
| **Union-Find (DSU)** | `Union` / `Find` | `O(log n)` | `O(alpha(n))` | Path compression flattens trees on every lookup |
| **Splay Tree** | `Search` / `Insert` / `Delete` | `O(n)` | `O(log n)` | Splaying accessed nodes to root balances deep paths |
| **Fibonacci Heap** | `Insert` / `Decrease-Key` / `Extract-Min` | `O(n)` | `O(1)` / `O(1)` / `O(log n)` | Defers tree consolidation until `Extract-Min` |

---

## 🎯 DAY 4 SUMMARY
Amortized analysis proves why data structures with occasional `O(n)` spikes remain `O(1)` or `O(log n)` in practice. Use the **Aggregate Method** for quick total-cost division, the **Accounting Method** when different operations deposit/withdraw credits, and the **Potential Method** when you want a clean state-based proof.

---

# 📅 DAY 5: INTEGRATION & MIXED PARADIGMS

## 🎯 Day Objective
Learn how to classify unseen interview problems in under 2 minutes and combine Backtracking, Branch & Bound, Dynamic Programming, and Greedy heuristics effectively.

### ⏱️ Time Allocation
- Paradigm Selection Guide: 20 minutes
- Combining Techniques: 25 minutes
- Mixed Paradigm Examples: 25 minutes
- Problem-Solving Strategy: 20 minutes

---

## 🔍 PART 1: PARADIGM SELECTION GUIDE

### Decision Framework

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}}}%%
flowchart TD
    Q["🎯 Problem Goal?"] -->|"Any / All Valid Solutions"| BT["🔍 Backtracking + Pruning"]
    Q -->|"Optimal Value"| OPT{"Overlapping<br/>Subproblems?"}
    OPT -->|"Yes"| DP["📊 Dynamic Programming"]
    OPT -->|"No"| BB["🌲 Branch & Bound<br/>(Best-First)"]

    style Q fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style BT fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style OPT fill:#fff8e1,stroke:#f57f17,color:#e65100
    style DP fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style BB fill:#e0f2f1,stroke:#00695c,color:#004d40
```

### Rapid Paradigm Comparison

| Paradigm | Best For | When to Avoid | Typical Complexity |
| :--- | :--- | :--- | :--- |
| **Backtracking** | Feasibility, all solutions, puzzles (N-Queens, Sudoku) | Dense optimization with overlapping subproblems | `O(2^n)` or `O(n!)` with heavy pruning |
| **Branch & Bound** | Optimal value on NP-hard problems with tight bounds | When no tight optimistic bound is easy to compute | Exponential worst case, fast in practice |
| **Dynamic Programming** | Optimal value or counting with overlapping subproblems | When path/history matters and state space explodes | `O(n * W)` or `O(n^2)` |
| **Greedy** | Local best choice provably leads to global optimum | When local choices trap you in suboptimal states | `O(n log n)` or `O(n)` |
| **BFS / DFS** | Reachability, connected components, shortest unweighted path | Weighted optimization with exponential constraints | `O(V + E)` |

---

## 🔍 PART 2: COMBINING TECHNIQUES

In real-world systems and tough Staff/Senior interviews, a single pure paradigm is often not enough. Here are the three most practical hybrid patterns:

1. **Backtracking + Greedy Ordering (Heuristics):** Instead of trying choices in arbitrary order, sort or pick the most promising choice first (like Sudoku's **MCV heuristic** picking the cell with fewest candidates). You still get an exact algorithm, but you hit valid solutions or dead ends exponentially faster.
2. **Branch & Bound + DP Bounds:** Use Branch & Bound for the outer search, and run a fast Dynamic Programming or Linear Relaxation sub-routine at each node to compute a super-tight bound. Tighter bounds mean massive pruning.
3. **Branch & Bound + Local Search:** Run a fast greedy or 2-opt local search *before* starting Branch & Bound to establish a strong initial `bestValue`. Starting with a great `bestValue` lets Branch & Bound prune weak branches right from the root!

---

## 🔍 PART 3: MIXED PARADIGM & REAL-WORLD APPLICATIONS

Industrial optimization engines like **CPLEX**, **Gurobi**, and **SCIP** all rely on hybrid pipelines:
- **Constraint Satisfaction (CSP — Sudoku, Scheduling, Graph Coloring):** Combines Backtracking + Most Constrained Variable (MCV) + Constraint Propagation (eliminating impossible domain values before recursing).
- **Integer Linear Programming (ILP — Logistics, Supply Chain):** Combines Branch & Bound + Linear Programming relaxation bounds + Cutting Planes + Greedy initial incumbents.
- **Traveling Salesman (TSP):** Combines Nearest-Neighbor + 2-opt Local Search for a fast initial upper bound, followed by Branch & Bound to prove global optimality.

---

## 🔍 PART 4: 7-STEP PROBLEM-SOLVING METHODOLOGY

When you see an unfamiliar problem in an interview, walk through this checklist out loud:
1. **Clarify & Bound:** Check input sizes (`n <= 15` screams Backtracking/Bitmask; `n <= 10^5` demands `O(n log n)` or `O(n)`), duplicates, and edge cases.
2. **Classify the Goal:** Are you finding *any* valid state, *all* valid states, *counting* states, or *optimizing* a value?
3. **Check for Overlap:** Do subproblems repeat? If yes, lean toward **DP**; if every path is unique, lean toward **Backtracking** or **Branch & Bound**.
4. **Start with the Baseline:** State the brute-force complexity clearly so your interviewer sees your anchor.
5. **Add Pruning or Bounds:** Identify what rule lets you skip subtrees early (`O(1)` hash sets, `startIndex`, or optimistic fractional/edge bounds).
6. **Order Choices Smartly:** Apply greedy ordering or MCV if the search tree is still wide.
7. **Dry-Run Edge Cases:** Always test empty input, size-1 input, impossible input, and duplicate elements before declaring victory.

---

## 🎯 DAY 5 SUMMARY
No single algorithm wins every problem. By combining **Backtracking** (for structure), **Greedy heuristics** (for choice ordering), **Bounds** (for pruning), and **DP** (for overlapping subproblems), you can tackle both classic FAANG coding rounds and real-world optimization challenges.

---

# 🏆 WEEK 13 COMPLETE SUMMARY

## 📊 What You Accomplished Across 5 Days
- **Day 1 — Backtracking Fundamentals:** Modeled problems as state space trees, applied DFS with **Choose -> Explore -> Unchoose**, and mastered five pruning strategies.
- **Day 2 — Complex Backtracking:** Built complete, `O(1)`-checked C# and Python solvers for **N-Queens**, **Sudoku (with MCV)**, **Permutations**, **Combinations**, **Word Search**, and **Maze Solving**.
- **Day 3 — Branch & Bound:** Upgraded search to optimization using Priority Queues (**Best-First Search**) and admissible bounds for **TSP** and **0-1 Knapsack**.
- **Day 4 — Amortized Analysis:** Proved `O(1)` amortized bounds on dynamic arrays and binary counters using the **Aggregate**, **Accounting**, and **Potential** methods.
- **Day 5 — Mixed Paradigms:** Learned how to select and combine Backtracking, Branch & Bound, DP, and Greedy heuristics under interview time pressure.

---

# 🎓 WEEK 13 LEARNING OUTCOMES

By the end of Week 13, you should be confident doing all of the following in a live interview:
- Explain **why** backtracking beats brute force using state space trees and early pruning, and separate **Time**, **Auxiliary Space**, and **Output Space** cleanly.
- Implement **N-Queens**, **Sudoku**, **Permutations**, **Combinations**, **Word Search**, and **Maze Solving** from scratch in both **C# (.NET 8/9)** and **Python (3.11+)** with proper edge-case guards.
- Design optimistic **lower/upper bounds** and a **Best-First Priority Queue** loop for **TSP** and **0-1 Knapsack**.
- Prove amortized complexity using **Aggregate**, **Accounting**, and **Potential** methods without hand-waving.
- Classify unseen problems rapidly and explain *why* you chose Backtracking, Branch & Bound, DP, or a hybrid approach.

---

**PHASE D (Weeks 12-13) COMPLETE: ALGORITHM PARADIGMS MASTERED**

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
