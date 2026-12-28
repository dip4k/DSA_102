# 📘 WEEK 14 DAY 1: MATRIX OPERATIONS & COORDINATE TRANSFORMATIONS — THE SENIOR PLAYBOOK

> 🧭 **Navigation:** [← Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [Next Day: Bitwise Operations →](Week_14_Day_02_Bitwise_Operations_Instructional.md)
> 
> 💡 **Instructor Note:** *Matrix problems are beloved by FAANG interviewers because they test whether you understand how multi-dimensional abstractions map to physical 1D cache lines. In this module, we master zero-allocation in-place rotations, boundary-guarded spiral walks, and staircase directional pruning.*

---

## 🎯 LEARNING OBJECTIVES

*By the end of this module, you will be able to:*

- 🎬 **Deconstruct** 2D row-major memory mapping (`Address = Base + (r * W + c) * sizeof(T)`) to explain why column traversals thrash CPU L1 cache lines.
- 🔄 **Rotate** an `N x N` matrix 90 degrees clockwise in-place with zero auxiliary memory using the **Transpose + Reverse Rows** decomposition.
- 🌀 **Implement** the **Concentric Boundary Spiral Scan** (LC 54) with ironclad boundary guards preventing duplicate row/column double-counting.
- 🪜 **Execute** the **Staircase Search** (LC 240) in row-and-column-sorted matrices in `O(M + N)` time starting from the top-right two-way decision corner.
- 💾 **Optimize** Set Matrix Zeroes (LC 73) from `O(M + N)` auxiliary memory to strict `O(1)` by repurposing row 0 and column 0 as in-place bit-flags.
- 🛑 **Eliminate** the 4 classic rookie blunders: double-swapping transpose cells, non-square spiral boundary overruns, premature zero-marker corruption, and cache-unfriendly column iterations.
- 🎙️ **Deliver** the exact 3-sentence verbal talk track to explain in-place coordinate reflections in a FAANG interview.
- ⚡ **Ship** production-grade C# (.NET 8/9 with zero allocation) and Python (3.11+) implementations.

---

## 🎬 PILLAR 1: THE 60-SECOND HOOK & EVERYDAY ANALOGIES

### Analogy 1: The Smartphone Photo Rotation & The 1D Memory Tape

Imagine holding your smartphone in portrait orientation. You snap a photo and click "Rotate 90° Clockwise".

In human eyes, the 2D image smoothly turns on its axis:

| Perspective | Memory Layout | Hardware Behavior |
| :--- | :--- | :--- |
| **Human 2D Grid** | `[A, B, C]`, `[D, E, F]`, `[G, H, I]` | Visualized as 3 rows and 3 columns. |
| **1D Memory Bus** | `[A, B, C \| D, E, F \| G, H, I]` | Stored as one contiguous 64-byte CPU cache line (`Row 0`, then `Row 1`, then `Row 2`). |

In physical RAM, there is no such thing as a "2D grid"! Hardware memory is a single, flat, continuous strip of byte addresses. To find cell `(r, c)` in a matrix of width `W`:

`Address(r, c) = Base + (r * W + c) * ElementSize`

When you iterate **across a row** (`col = 0 .. W - 1`), the CPU prefetcher pulls 64 consecutive bytes into L1 cache in a single memory clock cycle. Every lookup is an instant **Cache Hit** (~1 nanosecond)!

When you iterate **down a column** (`row = 0 .. H - 1`), every step jumps `W * ElementSize` bytes across memory, causing repetitive **Cache Misses** and pipeline stalls!

---

### Analogy 2: Rotating a Rubik's Cube Face Without an Extra Table

Suppose you want to rotate a 3x3 Rubik's cube face 90 degrees clockwise:
- **The Junior Approach (Auxiliary Buffer):** Buy a second Rubik's cube, copy the stickers into their new rotated slots (`dest[c][N - 1 - r] = src[r][c]`), and throw the first cube in the trash.
  - Memory: `O(N^2)` auxiliary allocation! For a 4K image, this allocates 33 Megabytes and triggers garbage collector pauses.
- **The Senior Architect (Geometric Decomposition):** You don't need a second cube! You decompose the 90° clockwise rotation into two simple in-place reflections:
  1. **Diagonal Reflection (Transpose):** Swap elements across the main diagonal (`M[i][j] <-> M[j][i]`, for `j > i`).
  2. **Horizontal Reflection (Reverse Each Row):** Reverse the elements of each row horizontally!

| Step | Grid State | Operation Applied |
| :--- | :--- | :--- |
| **Input Grid** | `[A, B, C]` / `[D, E, F]` / `[G, H, I]` | Original `3 x 3` matrix |
| **1. Diagonal Transpose** | `[A, D, G]` / `[B, E, H]` / `[C, F, I]` | Swap `M[i][j]` and `M[j][i]` for `j > i` |
| **2. Reverse Each Row** | `[G, D, A]` / `[H, E, B]` / `[I, F, C]` | Reverse each row horizontally -> **90° Clockwise!** |

Zero extra memory allocated! Strict `O(1)` auxiliary space!

---

## 🪜 PILLAR 2: THE SCAFFOLDING LADDER & TOY NAPKIN TRACES

When you encounter a 2D matrix problem in an interview, use this decision flowchart to pick the right pattern from the problem's constraints:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start["📦 Matrix Problem Signals"] --> Q1{"🔄 Rotate 90°<br/>in-place?"}
    Q1 -->|"Yes"| P1["✅ Transpose + Reverse Rows<br/>LC 48 · O(N^2) / O(1)"]
    Q1 -->|"No"| Q2{"🌀 Visit all cells<br/>in layer order?"}
    Q2 -->|"Yes"| P2["✅ 4 Shrinking Bounds<br/>LC 54 · O(M*N) / O(1) Aux"]
    Q2 -->|"No"| Q3{"🔍 Search sorted<br/>2D grid?"}
    Q3 -->|"Global row order"| P3a["✅ Flattened Binary Search<br/>LC 74 · O(log(M*N))"]
    Q3 -->|"Rows & cols independent"| P3b["✅ Top-Right Staircase<br/>LC 240 · O(M + N) / O(1)"]
    Q3 -->|"No"| P4["💾 Row 0 / Col 0 Markers<br/>LC 73 · O(M*N) / O(1)"]

    style Start fill:#f3e5f5,stroke:#6a1b9a,stroke-width:2px,color:#4a148c
    style Q1 fill:#fff3e0,stroke:#e65100,stroke-width:2px,color:#bf360c
    style Q2 fill:#fff3e0,stroke:#e65100,stroke-width:2px,color:#bf360c
    style Q3 fill:#fff3e0,stroke:#e65100,stroke-width:2px,color:#bf360c
    style P1 fill:#e1f5fe,stroke:#0288d1,stroke-width:2px,color:#01579b
    style P2 fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
    style P3a fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
    style P3b fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
    style P4 fill:#fce4ec,stroke:#c2185b,stroke-width:2px,color:#880e4f
```

---

### Scaffold Level 1: Rotate Image (LeetCode 48)

**Problem:** Given an `N x N` 2D matrix representing an image, rotate the image by 90 degrees (clockwise) **in-place**.

#### Naive -> Bottleneck -> Pattern Pivot:
- **Naive Baseline (`O(N^2)` time, `O(N^2)` auxiliary space):** Allocate a second `N x N` matrix `dest` and copy each element to its rotated coordinates: `dest[c][N - 1 - r] = matrix[r][c]`.
- **The Bottleneck:** Allocating an `O(N^2)` buffer violates the strict in-place `O(1)` auxiliary space constraint.
- **Pattern Pivot & First-Principles Proof:** Why does **Transpose + Reverse Each Row** equal a 90-degree clockwise rotation?
  - A 90-degree clockwise rotation must move every cell `(r, c)` to `(c, N - 1 - r)`.
  - **Step 1 (Transpose):** Swapping across the main diagonal maps `(r, c) -> (c, r)`.
  - **Step 2 (Reverse Each Row):** Reversing a row of length `N` replaces column index `col` with `N - 1 - col`. Applying that to `(c, r)` maps `(c, r) -> (c, N - 1 - r)`.
  - Composing those two simple reflections produces the exact `(c, N - 1 - r)` destination with **zero extra memory**.
- **Counter-Clockwise Variant:** To rotate 90° Counter-Clockwise, **Reverse each row** first, then **Transpose** (which maps `(r, c) -> (r, N - 1 - c) -> (N - 1 - c, r)`).

#### Toy Napkin Trace: `N = 3`

Starting matrix: `[1, 2, 3]` / `[4, 5, 6]` / `[7, 8, 9]`

1. **Step 1 — Transpose across main diagonal (swap `M[i][j]` with `M[j][i]` ONLY when `j > i`):**
   - `i = 0`: swap `(0, 1)` and `(1, 0)` -> swap `2` and `4`; swap `(0, 2)` and `(2, 0)` -> swap `3` and `7`.
   - `i = 1`: swap `(1, 2)` and `(2, 1)` -> swap `6` and `8`.
   - Matrix after Transpose: `[1, 4, 7]` / `[2, 5, 8]` / `[3, 6, 9]`.
2. **Step 2 — Reverse each row horizontally:**
   - Row 0: `[1, 4, 7]` -> `[7, 4, 1]`
   - Row 1: `[2, 5, 8]` -> `[8, 5, 2]`
   - Row 2: `[3, 6, 9]` -> `[9, 6, 3]`
3. **Final Rotated Matrix:** `[7, 4, 1]` / `[8, 5, 2]` / `[9, 6, 3]` — identical to a 90° clockwise rotation in `O(N^2)` time and `O(1)` auxiliary memory.

---

### Scaffold Level 2: Spiral Matrix (LeetCode 54)

**Problem:** Given an `M x N` matrix, return all elements of the matrix in spiral order.

#### Naive -> Bottleneck -> Pattern Pivot:
- **Naive Baseline (`O(M * N)` time, `O(M * N)` auxiliary space):** Walk forward cell by cell using a direction array `(dr, dc)` and a `visited[M][N]` boolean grid; whenever the next step hits a wall or a visited cell, turn 90 degrees clockwise.
- **The Bottleneck:** The `visited` matrix consumes `O(M * N)` auxiliary memory just to remember which outer rings have already been peeled off.
- **Pattern Pivot (The 4 Shrinking Castle Walls):** Because each completed edge is a straight line across an entire row or column, we only need **4 boundary pointers** (`top = 0`, `bottom = M - 1`, `left = 0`, `right = N - 1`) to shrink the unvisited rectangle in `O(1)` auxiliary space.

At each iteration:
1. Walk **Left -> Right** across row `top`, then increment `top++`.
2. Walk **Top -> Bottom** down column `right`, then decrement `right--`.
3. Walk **Right -> Left** across row `bottom` (GUARD: `if (top <= bottom)`), then decrement `bottom--`.
4. Walk **Bottom -> Top** up column `left` (GUARD: `if (left <= right)`), then increment `left++`.

**Napkin Trace (`3 x 3` Matrix):** `[1, 2, 3]` / `[4, 5, 6]` / `[7, 8, 9]` with initial boundaries `top=0, bottom=2, left=0, right=2`:

| Round | Step | Guard Check | Action & Emitted Elements | Updated Boundaries |
| :--- | :--- | :--- | :--- | :--- |
| **1** | Left -> Right | `top <= bottom && left <= right` | Row `0`, cols `0..2`: emit `1, 2, 3` | `top = 1` |
| **1** | Top -> Bottom | — | Col `2`, rows `1..2`: emit `6, 9` | `right = 1` |
| **1** | Right -> Left | `top <= bottom` (`1 <= 2`: Yes) | Row `2`, cols `1..0`: emit `8, 7` | `bottom = 1` |
| **1** | Bottom -> Top | `left <= right` (`0 <= 1`: Yes) | Col `0`, rows `1..1`: emit `4` | `left = 1` |
| **2** | Left -> Right | `top <= bottom && left <= right` | Row `1`, cols `1..1`: emit `5` | `top = 2` (`top > bottom` -> Stop!) |

**Output:** `[1, 2, 3, 6, 9, 8, 7, 4, 5]`

---

### Scaffold Level 3: Search a 2D Matrix II (LeetCode 240) — Staircase Pruning

**Problem:** Integers in each row are sorted in ascending order from left to right. Integers in each column are sorted in ascending order from top to bottom. Search for `target` in `O(M + N)` time.

#### Naive -> Better -> Bottleneck -> Pattern Pivot:
- **Naive Baseline (`O(M * N)` time, `O(1)` space):** Scan every cell in the matrix linearly.
- **Better Baseline (`O(M log N)` time, `O(1)` space):** Run binary search on each of the `M` rows independently.
- **The Bottleneck:** Binary-searching each row uses the row sorting, but completely ignores that **columns are also sorted**.
- **Pattern Pivot (Top-Right Two-Way Decision Corner):** If you start at `(0, 0)`, moving right increases the value and moving down *also* increases the value—you cannot tell which way to go! Instead, start at the **Top-Right Corner `(0, N - 1)`** (or Bottom-Left `(M - 1, 0)`):
  - Moving **Left** strictly **decreases** values.
  - Moving **Down** strictly **increases** values.

At cell `(r, c)`:
- If `matrix[r][c] == target` -> **Found!** Return `true`.
- If `matrix[r][c] > target` -> `target` cannot be in column `c` (everything below is even larger), so eliminate the column and move **Left** (`col--`).
- If `matrix[r][c] < target` -> `target` cannot be in row `r` (everything to the left is even smaller), so eliminate the row and move **Down** (`row++`).

At every step, you eliminate an **entire row** or an **entire column**, so total steps are at most `M + N`. Time: `O(M + N)`, Auxiliary Space: `O(1)`.

---

### Scaffold Level 4: Set Matrix Zeroes (LeetCode 73) — In-Place Boundary Markers

**Problem:** Given an `M x N` integer matrix, if an element is `0`, set its entire row and column to `0` **in-place**.

#### Naive -> Better -> Optimal Progression:
- **Naive Baseline (`O(M * N)` time, `O(M * N)` auxiliary space):** Copy the entire matrix into a snapshot grid, then read zeros from the snapshot while writing zeros into the original matrix. This prevents newly written zeros from triggering chain-reaction zeroes across the whole grid.
- **Better Baseline (`O(M * N)` time, `O(M + N)` auxiliary space):** Allocate two boolean arrays—`zeroRows[M]` and `zeroCols[N]`. Pass 1 marks which rows and columns contain a `0`; Pass 2 zeroes any cell `(r, c)` where `zeroRows[r]` or `zeroCols[c]` is `true`.
- **Optimal Pivot (`O(M * N)` time, `O(1)` auxiliary space):** Instead of allocating separate `zeroRows` and `zeroCols` arrays, **repurpose column `0` and row `0` of the matrix itself** as the marker arrays!
  - Because `matrix[0][0]` sits at the intersection of row `0` and column `0`, using it for both would create ambiguity.
  - **Fix:** Scan row `0` and column `0` **first** into two booleans (`firstRowHasZero`, `firstColHasZero`), then use `matrix[r][0]` and `matrix[0][c]` strictly for interior cells `(1..M-1, 1..N-1)`, zero the interior cells, and finally zero row `0` and column `0` at the very end if their saved flags are `true`.

#### Toy Napkin Trace (`3 x 4` Matrix with a Zero at `(0, 0)`):

Starting matrix: `[0, 1, 2, 0]` / `[3, 4, 5, 2]` / `[1, 3, 1, 5]`

| Phase | Action | Matrix State |
| :--- | :--- | :--- |
| **1. Scan Edges** | Row `0` has `0` -> `firstRowHasZero = true`. Col `0` has `0` -> `firstColHasZero = true`. | `[0, 1, 2, 0]` / `[3, 4, 5, 2]` / `[1, 3, 1, 5]` |
| **2. Mark Interior** | Scan `r = 1..2, c = 1..3`. No interior zeros found. | Markers unchanged. |
| **3. Zero Interior** | For `r = 1..2, c = 1..3`, check `matrix[r][0] == 0 \|\| matrix[0][c] == 0`. Column `3` has `matrix[0][3] == 0`, so `(1, 3)` and `(2, 3)` become `0`. | `[0, 1, 2, 0]` / `[3, 4, 5, 0]` / `[1, 3, 1, 0]` |
| **4. Zero Edges** | `firstRowHasZero` zeroes row `0`; `firstColHasZero` zeroes col `0`. | `[0, 0, 0, 0]` / `[0, 4, 5, 0]` / `[0, 3, 1, 0]` |

---

### 🔍 Pattern Recognition Triggers for Unseen Interview Problems

Use these signals to distinguish closely related matrix problems under interview pressure:

| Problem Signal in Prompt | Pattern to Choose | Why It Fits |
| :--- | :--- | :--- |
| "Rotate `N x N` grid 90° / 180° / 270° in-place" | **Transpose + Row/Col Reverse** (LC 48) | Decomposes 2D rotation into two cache-friendly `O(1)`-space reflections. |
| "Return elements in spiral / layer-by-layer order" | **4 Shrinking Boundary Pointers** (LC 54, LC 59) | Peels outer rings in `O(1)` auxiliary space using mid-loop guards. |
| "Rows sorted AND first element of row `r+1` > last element of row `r`" | **Flattened 1D Binary Search** (LC 74) | The entire `M x N` grid is one sorted 1D array (`O(log(M * N))` time). |
| "Each row sorted AND each column sorted independently" | **Top-Right Staircase Search** (LC 240) | Row `r+1` can be smaller than row `r` ends; top-right corner prunes 1 row/col per step (`O(M + N)`). |
| "Propagate state across whole row/col in-place" | **Row 0 / Col 0 In-Place Markers** (LC 73) | Saves `O(M + N)` space by storing flags in the matrix's own first row/col. |

---

### 🧠 Pause & Predict Micro-Drill
**Question:** In Spiral Matrix on a non-square matrix of size `1 x 5`: `[[1, 2, 3, 4, 5]]`, what happens if you omit the `if (top <= bottom)` guard before the Right -> Left walk?
*Take 5 seconds to think.*
-
-
-
**Answer:** Without the guard, after step 1 emits `1, 2, 3, 4, 5` and increments `top = 1` (so `top > bottom`), step 3 would walk backward across row 0 and emit `4, 3, 2, 1` again! The output would contain duplicate elements. The boundary guard is strictly required.

---

## 🎨 PILLAR 3: PRAGMATIC VISUAL MODELS

### Spiral Matrix 4-Boundary Shrinkage Pipeline

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start["🚀 Enter Spiral Loop<br/>while (top &le; bottom &amp;&amp; left &le; right)"] --> Step1["➡️ 1. Walk Left -&gt; Right<br/>for c = left .. right: emit matrix(top)(c)<br/>top++"]
    
    Step1 --> Step2["⬇️ 2. Walk Top -&gt; Bottom<br/>for r = top .. bottom: emit matrix(r)(right)<br/>right--"]
    
    Step2 --> CheckRow{"🛑 Guard:<br/>top &le; bottom?"}
    CheckRow -->|"Yes"| Step3["⬅️ 3. Walk Right -&gt; Left<br/>for c = right .. left: emit matrix(bottom)(c)<br/>bottom--"]
    CheckRow -->|"No"| Terminate["🏁 Return Spiral Sequence"]
    
    Step3 --> CheckCol{"🛑 Guard:<br/>left &le; right?"}
    CheckCol -->|"Yes"| Step4["⬆️ 4. Walk Bottom -&gt; Top<br/>for r = bottom .. top: emit matrix(r)(left)<br/>left++"]
    CheckCol -->|"No"| Terminate
    
    Step4 --> Start

    classDef default fill:#f8f9fa,stroke:#37474f,stroke-width:2px,color:#263238
    classDef checkNode fill:#fff3e0,stroke:#e65100,stroke-width:2px,color:#bf360c
    classDef actionNode fill:#e1f5fe,stroke:#0288d1,stroke-width:2px,color:#01579b
    classDef winNode fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20

    class CheckRow,CheckCol checkNode
    class Step1,Step2,Step3,Step4 actionNode
    class Terminate winNode
```

---

## 🛑 PILLAR 4: THE ROOKIE TRAP ZONE

> [!WARNING]
> **Rookie Trap 1 — The Transpose Double-Swap Reversion:**
> Iterating `for (int j = 0; j < n; j++)` swaps `(0, 1)` with `(1, 0)` and then swaps them *back* at `(1, 0)`, leaving the matrix unchanged.
> **Fix:** Only iterate strictly above the main diagonal: `for (int j = i + 1; j < n; j++)`.

> [!WARNING]
> **Rookie Trap 2 — Omitting Boundary Guards in Spiral Matrix:**
> Assuming `top <= bottom && left <= right` at the top of the `while` loop protects all 4 walks. In single-row or single-column matrices (`1 x 4` or `4 x 1`), Steps 1 and 2 push `top > bottom` or `left > right` mid-loop, causing Steps 3 and 4 to re-emit elements in reverse.
> **Fix:** Always guard Step 3 with `if (top <= bottom)` and Step 4 with `if (left <= right)`.

> [!WARNING]
> **Rookie Trap 3 — Overwriting First Row/Col in Set Matrix Zeroes:**
> Writing zeros into `matrix[0][j]` and `matrix[i][0]` immediately without recording whether row 0 or column 0 originally had zeros corrupts the edge flags and wipes the entire matrix to zeros.
> **Fix:** Scan row 0 and column 0 first into two booleans (`firstRowHasZero`, `firstColHasZero`), use row 0 and col 0 for interior markers, and update the edges last.

> [!WARNING]
> **Rookie Trap 4 — Allocating an Auxiliary Matrix in In-Place Constraints:**
> Allocating `int[][] copy = new int[n][n]` in Rotate Image (LC 48) violates the strict in-place `O(1)` auxiliary space requirement.
> **Fix:** Transpose + Reverse achieves true in-place rotation with zero extra memory.

---

## 🎙️ PILLAR 5: 45-MINUTE INTERVIEW TALK TRACK

When solving matrix problems in a FAANG technical interview:

```
[00:00 - 05:00] Clarifying Matrix Dimensions & In-Place Constraints
"Let's clarify the problem constraints:
 1. Is the matrix guaranteed to be square (N x N) or rectangular (M x N)?
 2. Are we required to mutate the matrix in-place with O(1) auxiliary space, or can we return
    a new collection?
 3. For Rotate Image, N is square and in-place is mandatory.
 4. For Search in 2D Matrix II, both rows and columns are sorted independently."

[05:00 - 10:00] Explaining Geometric Reflection (Rotate Image)
"Instead of attempting a four-way corner index rotation which is error-prone, I will decompose
 the 90° clockwise rotation into two simple in-place transformations:
 1. Transpose: Reflect elements across the main diagonal (swap matrix[i][j] with matrix[j][i]
    for j > i).
 2. Horizontal Flip: Reverse each row horizontally using two pointers.
 This is provably equivalent to a 90° clockwise rotation and guarantees zero heap allocations."

[10:00 - 15:00] Explaining Staircase Elimination (Search 2D Matrix II)
"To search in O(M + N) rather than O(M * N) or O(M log N):
 We start at the top-right corner (0, N - 1), which gives us a clean two-way decision:
 Moving left strictly decreases values; moving down strictly increases values.
 At each step, if the value is greater than target, the entire column can be eliminated (col--).
 If less than target, the entire row can be eliminated (row++).
 We prune one row or column per step, completing in at most M + N steps."

[15:00 - 35:00] Writing Clean, Modular Code
(Write production C# / Python using guard clauses for null/empty matrices and clean boundary checks.)

[35:00 - 40:00] Concrete Edge-Case Dry Runs
1. Empty Matrix (`[]` or `[[]]`):
   - Guard clauses (`matrix.Length == 0 || matrix[0].Length == 0`) return immediately (`[]` for Spiral, `false` for Search, no-op for Rotate/SetZeroes) before indexing `matrix[0]`.
2. Single Cell (`1 x 1`, e.g., `[[42]]`):
   - Rotate: `n <= 1` returns immediately.
   - Spiral: Step 1 emits `42`, `top` becomes `1 > bottom`, guards skip Steps 3 & 4, returns `[42]`.
   - Search: Checks `(0, 0) == target` and returns `true` or `false` in 1 step.
   - SetZeroes: `firstRowHasZero` / `firstColHasZero` handles `(0, 0)` cleanly without interior loops running.
3. Single-Row Rectangular (`1 x 4`, e.g., `[[1, 2, 3, 4]]`) in Spiral Matrix:
   - Step 1 emits `1, 2, 3, 4` and sets `top = 1` (`top > bottom`).
   - Step 2 loop (`r = 1..0`) does not run; `right` becomes `2`.
   - Step 3 guard `if (top <= bottom)` (`1 <= 0` is false!) skips the backward sweep, preventing duplicate output.
4. Target Absent in Search 2D Matrix II (`[[1, 4], [2, 5]]`, `target = 3`):
   - Start `(0, 1) = 4 > 3` -> move Left (`col = 0`).
   - At `(0, 0) = 1 < 3` -> move Down (`row = 1`).
   - At `(1, 0) = 2 < 3` -> move Down (`row = 2 == matrix.Length`) -> loop ends, returns `false`.
5. Zero at `(0, 0)` in Set Matrix Zeroes (`[[0, 1, 2], [3, 4, 5], [6, 7, 8]]`):
   - Edge scan sets `firstRowHasZero = true` and `firstColHasZero = true`.
   - Interior scan (`r = 1..2, c = 1..2`) finds no zeros, so `4, 5, 7, 8` stay untouched.
   - Final edge pass zeroes row `0` and col `0`, producing `[[0, 0, 0], [0, 4, 5], [0, 7, 8]]`.

[40:00 - 45:00] Complexity Deconstruction
"Rotate Image: O(N^2) time, O(1) auxiliary space, O(1) output space (in-place).
 Spiral Matrix: O(M * N) time, O(1) auxiliary space, O(M * N) output space for the returned list.
 Search 2D Matrix II: O(M + N) time, O(1) auxiliary space, O(1) output space.
 Set Matrix Zeroes: O(M * N) time, O(1) auxiliary space, O(1) output space (in-place)."
```

---

## ⚡ PILLAR 6: PRODUCTION DUAL-LANGUAGE IMPLEMENTATIONS

### Production C# (.NET 8/9 — Zero Allocation & In-Place Transformations)

```csharp
namespace DsaMastery.MatrixOperations;

using System;
using System.Collections.Generic;

public static class MatrixSolvers
{
    // =========================================================================
    // 1. ROTATE IMAGE 90° CLOCKWISE (LeetCode 48)
    // Time: O(N^2) | Space: O(1) In-Place
    // =========================================================================
    public static void Rotate(int[][] matrix)
    {
        ArgumentNullException.ThrowIfNull(matrix);
        int n = matrix.Length;
        if (n <= 1) return;

        // Step 1: Transpose across main diagonal (only swap where j > i)
        for (int i = 0; i < n; i++)
        {
            for (int j = i + 1; j < n; j++)
            {
                (matrix[i][j], matrix[j][i]) = (matrix[j][i], matrix[i][j]);
            }
        }

        // Step 2: Reverse each row horizontally
        for (int i = 0; i < n; i++)
        {
            int left = 0, right = n - 1;
            while (left < right)
            {
                (matrix[i][left], matrix[i][right]) = (matrix[i][right], matrix[i][left]);
                left++;
                right--;
            }
        }
    }

    // =========================================================================
    // 2. SPIRAL MATRIX (LeetCode 54)
    // Time: O(M * N) | Space: O(1) Auxiliary Memory
    // =========================================================================
    public static IList<int> SpiralOrder(int[][] matrix)
    {
        ArgumentNullException.ThrowIfNull(matrix);
        if (matrix.Length == 0 || matrix[0].Length == 0) return [];

        int m = matrix.Length, n = matrix[0].Length;
        var result = new List<int>(m * n);

        int top = 0, bottom = m - 1;
        int left = 0, right = n - 1;

        while (top <= bottom && left <= right)
        {
            // 1. Walk Left to Right along top boundary
            for (int c = left; c <= right; c++)
            {
                result.Add(matrix[top][c]);
            }
            top++;

            // 2. Walk Top to Bottom along right boundary
            for (int r = top; r <= bottom; r++)
            {
                result.Add(matrix[r][right]);
            }
            right--;

            // 3. Walk Right to Left along bottom boundary (guarded)
            if (top <= bottom)
            {
                for (int c = right; c >= left; c--)
                {
                    result.Add(matrix[bottom][c]);
                }
                bottom--;
            }

            // 4. Walk Bottom to Top along left boundary (guarded)
            if (left <= right)
            {
                for (int r = bottom; r >= top; r--)
                {
                    result.Add(matrix[r][left]);
                }
                left++;
            }
        }

        return result;
    }

    // =========================================================================
    // 3. SEARCH A 2D MATRIX II (LeetCode 240) — Staircase Pruning
    // Time: O(M + N) | Space: O(1)
    // =========================================================================
    public static bool SearchMatrix(int[][] matrix, int target)
    {
        ArgumentNullException.ThrowIfNull(matrix);
        if (matrix.Length == 0 || matrix[0].Length == 0) return false;

        int row = 0;
        int col = matrix[0].Length - 1; // Start at top-right two-way decision corner

        while (row < matrix.Length && col >= 0)
        {
            int current = matrix[row][col];
            if (current == target)
            {
                return true; // Target found
            }

            if (current > target)
            {
                col--; // Target cannot be in this column; move Left
            }
            else
            {
                row++; // Target cannot be in this row; move Down
            }
        }

        return false;
    }

    // =========================================================================
    // 4. SET MATRIX ZEROES (LeetCode 73) — In-Place Markers
    // Time: O(M * N) | Space: O(1) In-Place
    // =========================================================================
    public static void SetZeroes(int[][] matrix)
    {
        ArgumentNullException.ThrowIfNull(matrix);
        // Guard before accessing matrix[0].Length to prevent IndexOutOfRangeException on empty arrays
        if (matrix.Length == 0 || matrix[0].Length == 0) return;

        int m = matrix.Length, n = matrix[0].Length;

        bool firstRowHasZero = false;
        bool firstColHasZero = false;

        // Check if first row contains zero
        for (int c = 0; c < n; c++)
        {
            if (matrix[0][c] == 0) { firstRowHasZero = true; break; }
        }

        // Check if first column contains zero
        for (int r = 0; r < m; r++)
        {
            if (matrix[r][0] == 0) { firstColHasZero = true; break; }
        }

        // Use row 0 and col 0 to store interior zero markers
        for (int r = 1; r < m; r++)
        {
            for (int c = 1; c < n; c++)
            {
                if (matrix[r][c] == 0)
                {
                    matrix[r][0] = 0;
                    matrix[0][c] = 0;
                }
            }
        }

        // Zero out interior cells based on markers
        for (int r = 1; r < m; r++)
        {
            for (int c = 1; c < n; c++)
            {
                if (matrix[r][0] == 0 || matrix[0][c] == 0)
                {
                    matrix[r][c] = 0;
                }
            }
        }

        // Zero first row if needed
        if (firstRowHasZero)
        {
            for (int c = 0; c < n; c++) matrix[0][c] = 0;
        }

        // Zero first col if needed
        if (firstColHasZero)
        {
            for (int r = 0; r < m; r++) matrix[r][0] = 0;
        }
    }
}
```

---

### Production Python (3.11+ — Clean, Idiomatic Matrix Operations)

```python
from __future__ import annotations
from typing import List


class MatrixSolvers:
    # =========================================================================
    # 1. ROTATE IMAGE 90° CLOCKWISE (LeetCode 48)
    # Time: O(N^2) | Space: O(1) In-Place
    # =========================================================================
    @staticmethod
    def rotate(matrix: List[List[int]]) -> None:
        if not matrix or len(matrix) <= 1:
            return

        n = len(matrix)

        # Step 1: Transpose across main diagonal
        for i in range(n):
            for j in range(i + 1, n):
                matrix[i][j], matrix[j][i] = matrix[j][i], matrix[i][j]

        # Step 2: Reverse each row horizontally
        for i in range(n):
            matrix[i].reverse()

    # =========================================================================
    # 2. SPIRAL MATRIX (LeetCode 54)
    # Time: O(M * N) | Space: O(1) Auxiliary
    # =========================================================================
    @staticmethod
    def spiral_order(matrix: List[List[int]]) -> List[int]:
        if not matrix or not matrix[0]:
            return []

        result: List[int] = []
        top, bottom = 0, len(matrix) - 1
        left, right = 0, len(matrix[0]) - 1

        while top <= bottom and left <= right:
            # 1. Left to Right
            for c in range(left, right + 1):
                result.append(matrix[top][c])
            top += 1

            # 2. Top to Bottom
            for r in range(top, bottom + 1):
                result.append(matrix[r][right])
            right -= 1

            # 3. Right to Left (guarded)
            if top <= bottom:
                for c in range(right, left - 1, -1):
                    result.append(matrix[bottom][c])
                bottom -= 1

            # 4. Bottom to Top (guarded)
            if left <= right:
                for r in range(bottom, top - 1, -1):
                    result.append(matrix[r][left])
                left += 1

        return result

    # =========================================================================
    # 3. SEARCH A 2D MATRIX II (LeetCode 240) — Staircase Pruning
    # Time: O(M + N) | Space: O(1)
    # =========================================================================
    @staticmethod
    def search_matrix(matrix: List[List[int]], target: int) -> bool:
        if not matrix or not matrix[0]:
            return False

        row = 0
        col = len(matrix[0]) - 1  # Top-right corner

        while row < len(matrix) and col >= 0:
            current = matrix[row][col]
            if current == target:
                return True
            if current > target:
                col -= 1  # Move Left
            else:
                row += 1  # Move Down

        return False

    # =========================================================================
    # 4. SET MATRIX ZEROES (LeetCode 73) — In-Place Markers
    # Time: O(M * N) | Space: O(1) In-Place
    # =========================================================================
    @staticmethod
    def set_zeroes(matrix: List[List[int]]) -> None:
        if not matrix or not matrix[0]:
            return

        m, n = len(matrix), len(matrix[0])
        first_row_has_zero = any(matrix[0][c] == 0 for c in range(n))
        first_col_has_zero = any(matrix[r][0] == 0 for r in range(m))

        # Use row 0 and col 0 to store interior zero markers
        for r in range(1, m):
            for c in range(1, n):
                if matrix[r][c] == 0:
                    matrix[r][0] = 0
                    matrix[0][c] = 0

        # Zero out interior cells based on markers
        for r in range(1, m):
            for c in range(1, n):
                if matrix[r][0] == 0 or matrix[0][c] == 0:
                    matrix[r][c] = 0

        # Zero first row if needed
        if first_row_has_zero:
            for c in range(n):
                matrix[0][c] = 0

        # Zero first col if needed
        if first_col_has_zero:
            for r in range(m):
                matrix[r][0] = 0
```

---

## 🔬 PERFORMANCE & COMPLEXITY DECONSTRUCTION

| Problem | Time Complexity | Auxiliary Space | Output Space | Memory Access Pattern | Key Architectural Invariant |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Rotate Image (LC 48)** | `O(N^2)` | `O(1)` In-Place | `O(1)` (Mutates input) | Sequential row writes after transpose | Transpose + Horizontal Flip = 90° Clockwise |
| **Spiral Matrix (LC 54)** | `O(M * N)` | `O(1)` | `O(M * N)` (Result list) | Boundary sweeps | 4 shrinking walls with mid-loop guards |
| **Search 2D Matrix II (LC 240)** | `O(M + N)` | `O(1)` | `O(1)` (Boolean) | Top-right staircase walk | Two-way corner decision (Left vs Down) |
| **Set Matrix Zeroes (LC 73)** | `O(M * N)` | `O(1)` In-Place | `O(1)` (Mutates input) | Two-pass boundary markers | Reuse row 0 and col 0 as scratch storage |

---

## ⚔️ PRACTICE DRILLS & MASTERY PROBLEMS

| # | Problem | Source | Difficulty | Target Invariant |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Rotate Image | LeetCode 48 | Medium | Transpose + Reverse row |
| 2 | Spiral Matrix | LeetCode 54 | Medium | 4 boundary shrinking pointers |
| 3 | Spiral Matrix II | LeetCode 59 | Medium | Generate grid using boundary spiral |
| 4 | Search a 2D Matrix II | LeetCode 240 | Medium | Top-right staircase elimination |
| 5 | Set Matrix Zeroes | LeetCode 73 | Medium | First row & col in-place markers |
| 6 | Valid Sudoku | LeetCode 36 | Medium | 3 subgrid index math verification |

---

> 🧭 **Navigation:** [← Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [Next Day: Bitwise Operations →](Week_14_Day_02_Bitwise_Operations_Instructional.md)
