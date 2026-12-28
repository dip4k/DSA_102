# 22. Matrix Traversal Mastery Guide

Welcome to Matrix Traversal! If 2D grids have ever felt intimidating because of off-by-one errors or tangled loop bounds, you and I are going to fix that for good. At its core, a matrix is just a flat sequence of numbers arranged into rows and columns—or, when cells connect to their neighbors, an implicit graph. Once you learn how to name your boundaries and protect your invariants, every matrix problem reduces to one of three clean patterns: linear index scans, concentric layer peeling, or grid BFS/DFS.

## Summary Table

| Level | Mental Model | Pointer / State | Drill Problems |
|-------|--------------|-----------------|----------------|
| **1: Linear Scans** | Think of reading a book line-by-line or scanning a spreadsheet. Row-major, column-major, and diagonal scans are simply different rules for stepping `(r, c)`. | Single `(r, c)` pair; outer/inner loop order or diagonal index `d` determines scan direction. | [LeetCode 2022: Convert 1D Array Into 2D Array] (Easy), [LeetCode 1572: Matrix Diagonal Sum] (Easy), [LeetCode 498: Diagonal Traverse] (Medium) |
| **2: Spiral & Rotation** | Imagine peeling an onion one outer skin at a time. You walk the four edges of the current rectangular ring, then shrink your walls inward. | Four boundaries: `top`, `bottom`, `left`, `right`. Shrink after each edge walk. | [LeetCode 54: Spiral Matrix] (Medium), [LeetCode 48: Rotate Image] (Medium), [LeetCode 566: Reshape the Matrix] (Easy) |
| **3: Grid BFS/DFS** | Treat the grid like a city map or pond. Each cell `(r, c)` is a location, and its 4 (or 8) neighbors are roads. Drop a pebble for BFS ripples or trace a path for DFS. | Queue (BFS) or call stack (DFS) + `visited` set or in-place marking. | [LeetCode 733: Flood Fill] (Easy), [LeetCode 200: Number of Islands] (Medium), [LeetCode 1091: Shortest Path in Binary Matrix] (Medium) |

### Pattern Selection Decision Tree

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start["🧭 Matrix Traversal Problem"] --> Q1{"📐 Fixed index order<br/>or diagonal scan?"}
    Q1 -->|"Yes"| L1["✅ Level 1: Linear / Diagonal<br/>Index arithmetic (r, c)"]
    Q1 -->|"No"| Q2{"🌀 Concentric layers<br/>or 90° rotation?"}
    Q2 -->|"Yes"| L2["✅ Level 2: Boundary Peeling<br/>top, bottom, left, right"]
    Q2 -->|"No"| Q3{"⚡ Need shortest path<br/>in unweighted grid?"}
    Q3 -->|"Yes"| L3B["⚡ Level 3: Grid BFS<br/>Queue + mark on enqueue"]
    Q3 -->|"No"| L3D["🔍 Level 3: Grid DFS<br/>Flood fill / count islands"]

    style Start fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style L1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style L2 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style L3B fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style L3D fill:#fce4ec,stroke:#c2185b,color:#880e4f
```

---

## Level 1: Linear Scans (Row-Major, Column-Major, Diagonal)

When you read a page in a book, your eyes move left-to-right across a line, then drop down to the start of the next line. That is **row-major traversal**. If you instead read a spreadsheet column by column from top to bottom, that is **column-major traversal**. Even though a matrix looks two-dimensional on paper, computer memory stores it as a flat line, and every linear scan is just a formula that maps where you are to `(row, col)`.

Once you are comfortable with row and column order, diagonal scans feel much less mysterious. Imagine folding a grid along a 45-degree crease: every cell on the same anti-diagonal shares the exact same `r + c` sum. Instead of guessing where to turn next, you can step from diagonal `d = 0` up to `rows + cols - 2` and let simple index clamping keep you inside the grid.

### Clarifying Bounds & Contracts
Before writing a single loop in an interview, pause and check these boundaries with your interviewer:
- **Empty or ragged inputs:** Can `matrix` be `null`, `[]`, or `[[]]`? Always guard against `rows == 0` or `cols == 0`.
- **Rectangular vs. square grids:** Never assume `rows == cols` unless guaranteed. A `3 x 5` matrix has different diagonal lengths and different `r` vs. `c` bounds than a `3 x 3` square.
- **1D to 2D feasibility:** When reshaping or converting dimensions, confirm what to return if `original.Length != m * n` (usually an empty array or the original matrix).

### What to Say Out Loud (Interview Talk Track)
> "Since every cell is visited in a deterministic order based solely on its coordinates, I don't need extra visited tracking. I'll use index arithmetic—keeping `0 <= r < rows` and `0 <= c < cols` as my invariant—to visit each cell exactly once in `O(M * N)` time."

### Naive Baseline -> Bottleneck -> Pattern Pivot (Diagonal Traverse)
- **Naive Baseline:** Collect every cell `(r, c)` into a hash map keyed by its diagonal ID `d = r + c`. For every even diagonal `d`, reverse the bucket, then concatenate all buckets.
- **Computational Bottleneck:** Storing all elements in intermediate buckets costs `O(M * N)` auxiliary space, even though the output only needs a single flat array.
- **Pattern Pivot:** Notice that diagonal `d` always starts at a predictable edge of the rectangle! If going up-right (even `d`), start as low as possible (`r = min(d, rows - 1)`, `c = d - r`) and walk `r--, c++`. If going down-left (odd `d`), start as far right as possible (`c = min(d, cols - 1)`, `r = d - c`) and walk `r++, c--`. That eliminates the hash map completely, dropping auxiliary space to `O(1)`.

**Index Mapping Formulas:**

| Scan Type | Outer Loop | Inner Loop | Access Pattern |
|-----------|-----------|------------|----------------|
| **Row-major** | `r: 0 -> rows - 1` | `c: 0 -> cols - 1` | Left-to-right, top-to-bottom |
| **Column-major** | `c: 0 -> cols - 1` | `r: 0 -> rows - 1` | Top-to-bottom, left-to-right |
| **Primary diagonal** | `d: 0 -> min(rows, cols) - 1` | — | `(d, d)` cells |
| **Anti-diagonal** | `d: 0 -> min(rows, cols) - 1` | — | `(d, cols - 1 - d)` cells |
| **1D <-> 2D** | `idx: 0 -> rows * cols - 1` | — | `r = idx // cols`, `c = idx % cols` |

**Row-Major Traversal Trace (3x3 matrix `[[1,2,3],[4,5,6],[7,8,9]]`):**

| Step | `r` | `c` | Cell Value | Flat Index (`r * cols + c`) |
|------|-----|-----|------------|-----------------------------|
| 0 | 0 | 0 | 1 | 0 |
| 1 | 0 | 1 | 2 | 1 |
| 2 | 0 | 2 | 3 | 2 |
| 3 | 1 | 0 | 4 | 3 |
| 4 | 1 | 1 | 5 | 4 |
| 5 | 1 | 2 | 6 | 5 |
| 6 | 2 | 0 | 7 | 6 |
| 7 | 2 | 1 | 8 | 7 |
| 8 | 2 | 2 | 9 | 8 |

**Diagonal Traverse Trace (3x3 matrix, alternating direction):**

| Step | Diagonal `d` | Direction | Cells Visited |
|------|-------------|-----------|---------------|
| 0 | 0 | Up-right | `(0,0)` -> val 1 |
| 1 | 1 | Down-left | `(0,1) -> (1,0)` -> vals 2, 4 |
| 2 | 2 | Up-right | `(2,0) -> (1,1) -> (0,2)` -> vals 7, 5, 3 |
| 3 | 3 | Down-left | `(1,2) -> (2,1)` -> vals 6, 8 |
| 4 | 4 | Up-right | `(2,2)` -> val 9 |

### Complexity Analysis (Level 1)
- **Convert 1D to 2D / Diagonal Traverse:**
  - **Time Complexity:** `O(M * N)` — each cell is visited and copied exactly once.
  - **Auxiliary Space:** `O(1)` — only loop counters and coordinate variables are used.
  - **Output Space:** `O(M * N)` — for the newly constructed 2D or 1D result array.
- **Matrix Diagonal Sum:**
  - **Time Complexity:** `O(N)` — we only touch the `N` rows once (two elements per row).
  - **Auxiliary Space:** `O(1)` — only a running integer sum is maintained.
  - **Output Space:** `O(1)` — returns a single integer.

### Concrete Edge-Case Dry Runs
- **`1 x 1` matrix `[[5]]` in Matrix Diagonal Sum:** `n = 1` (odd). Loop adds `mat[0][0] + mat[0][0] = 10`. Since `n % 2 == 1`, we subtract `mat[0][0] = 5` once. Result: `5`.
- **`1 x 4` single-row matrix `[[10, 20, 30, 40]]` in Diagonal Traverse:** `rows = 1, cols = 4`, so `d` runs `0..3`.
  - `d = 0` (even): `r = min(0, 0) = 0, c = 0` -> reads `10`.
  - `d = 1` (odd): `c = min(1, 3) = 1, r = 0` -> reads `20`.
  - `d = 2` (even): `r = min(2, 0) = 0, c = 2` -> reads `30`.
  - `d = 3` (odd): `c = min(3, 3) = 3, r = 0` -> reads `40`.
  Notice how `min(d, rows - 1)` and `min(d, cols - 1)` naturally clamp to valid bounds without ever going out of range!

### Gotchas & Pitfalls
- **Row/Column confusion:** Mixing up `matrix[row][col]` vs. `matrix[col][row]`. Row is always the outer index; column is always the inner index.
- **1D <-> 2D off-by-one:** When converting flat index `idx` back to 2D, always divide and mod by `cols` (not `rows`): `r = idx // cols`, `c = idx % cols`.
- **Non-square matrices:** Assuming `rows == cols`. Diagonal traversals on rectangular matrices require clamping the start of each diagonal to valid bounds.

**Code Snippets:**

Problem: Convert a 1D array `original` into a 2D array with `m` rows and `n` columns using index arithmetic.
```python
# Python: Convert 1D Array Into 2D Array [LeetCode 2022]
def construct2DArray(original: list[int], m: int, n: int) -> list[list[int]]:
    # 1. Guard: total elements must exactly fill m x n
    if len(original) != m * n:
        return []
    result = []
    # 2. Slice the flat array into rows of length n
    for r in range(m):
        # 3. Each row starts at index r * n and spans n elements
        result.append(original[r * n : r * n + n])
    return result
```

```csharp
// C#: Convert 1D Array Into 2D Array [LeetCode 2022]
public int[][] Construct2DArray(int[] original, int m, int n) {
    // 1. Guard: null input or mismatched element count cannot form an m x n grid
    if (original == null || original.Length != m * n) return Array.Empty<int[]>();
    int[][] result = new int[m][];
    for (int r = 0; r < m; r++) {
        result[r] = new int[n];
        // 2. Copy slice of length n starting at r * n
        Array.Copy(original, r * n, result[r], 0, n);
    }
    return result;
}
```

Problem: Return the sum of the primary diagonal and the secondary diagonal of a square matrix, excluding the center if the size is odd.
```python
# Python: Matrix Diagonal Sum [LeetCode 1572]
def diagonalSum(mat: list[list[int]]) -> int:
    if not mat or not mat[0]:
        return 0
    n = len(mat)
    total = 0
    for i in range(n):
        # 1. Add primary diagonal (top-left to bottom-right) and anti-diagonal
        total += mat[i][i] + mat[i][n - 1 - i]
    # 2. If n is odd, the center cell was counted twice — subtract it once
    if n % 2 == 1:
        total -= mat[n // 2][n // 2]
    return total
```

```csharp
// C#: Matrix Diagonal Sum [LeetCode 1572]
public int DiagonalSum(int[][] mat) {
    // 1. Guard: empty or null matrix has sum 0
    if (mat == null || mat.Length == 0 || mat[0].Length == 0) return 0;
    int n = mat.Length;
    int sum = 0;
    for (int i = 0; i < n; i++) {
        // 2. Add primary diagonal element (top-left to bottom-right)
        sum += mat[i][i];
        // 3. Add anti-diagonal element (top-right to bottom-left)
        sum += mat[i][n - 1 - i];
    }
    // 4. If n is odd, the center cell was counted twice — subtract it once
    if (n % 2 == 1)
        sum -= mat[n / 2][n / 2];
    return sum;
}
```

Problem: Traverse a matrix in diagonal zigzag order, alternating direction on each diagonal.
```python
# Python: Diagonal Traverse [LeetCode 498]
def findDiagonalOrder(mat: list[list[int]]) -> list[int]:
    if not mat or not mat[0]:
        return []
    rows, cols = len(mat), len(mat[0])
    result = []
    # 1. Total number of diagonals = rows + cols - 1
    for d in range(rows + cols - 1):
        if d % 2 == 0:
            # 2. Even diagonal: traverse upward (up-right). Start row is min(d, rows - 1)
            r = min(d, rows - 1)
            c = d - r
            while r >= 0 and c < cols:
                result.append(mat[r][c])
                r -= 1  # move up
                c += 1  # move right
        else:
            # 3. Odd diagonal: traverse downward (down-left). Start col is min(d, cols - 1)
            c = min(d, cols - 1)
            r = d - c
            while c >= 0 and r < rows:
                result.append(mat[r][c])
                r += 1  # move down
                c -= 1  # move left
    return result
```

```csharp
// C#: Diagonal Traverse [LeetCode 498]
public int[] FindDiagonalOrder(int[][] mat) {
    // 1. Guard: return empty array for null or empty matrix
    if (mat == null || mat.Length == 0 || mat[0].Length == 0) return Array.Empty<int>();
    int rows = mat.Length, cols = mat[0].Length;
    int[] result = new int[rows * cols];
    int idx = 0;
    // 2. Iterate over each diagonal (rows + cols - 1 total)
    for (int d = 0; d < rows + cols - 1; d++) {
        if (d % 2 == 0) {
            // 3. Even diagonal: go up-right
            int r = Math.Min(d, rows - 1);
            int c = d - r;
            while (r >= 0 && c < cols)
                result[idx++] = mat[r--][c++];
        } else {
            // 4. Odd diagonal: go down-left
            int c = Math.Min(d, cols - 1);
            int r = d - c;
            while (c >= 0 && r < rows)
                result[idx++] = mat[r++][c--];
        }
    }
    return result;
}
```

**Drill Problems:**
- **Easy**: [LeetCode 2022: Convert 1D Array Into 2D Array] — Pure index arithmetic: `r = idx // n`, `c = idx % n`.
- **Easy**: [LeetCode 1572: Matrix Diagonal Sum] — Primary `(i, i)` + anti `(i, n - 1 - i)`, subtract center if odd.
- **Medium**: [LeetCode 498: Diagonal Traverse] — Zigzag across `rows + cols - 1` diagonals, flip direction each time.

---

## Level 2: Spiral & Rotation (Boundary Peeling)

Think of a matrix as an onion made of concentric rectangular skins. When you peel an onion, you don't cut straight through the middle—you strip off the outermost layer first, revealing a slightly smaller onion underneath. In **Spiral Matrix**, you walk the four walls of that outermost skin (`top`, `right`, `bottom`, `left`) and shrink each wall inward the moment you finish it.

**Rotate Image** uses that exact same onion-skin mental model! Imagine holding a square picture frame and rotating it 90 degrees clockwise. Instead of copying every pixel onto a brand-new canvas, you can grab four matching corners on the outer frame, shift them in a 4-way circle using a single temporary variable, and repeat as you step inward layer by layer.

### Clarifying Bounds & Contracts
- **In-place vs. new matrix:** For Rotate Image, confirm that you must modify `matrix` in-place (`void` return) without allocating a second 2D array.
- **Rectangular vs. square:** Spiral Matrix and Reshape work on rectangular `M x N` matrices; Rotate Image is strictly `N x N`.
- **Degenerate shapes:** Always check how your loop behaves on `1 x N` (single row), `M x 1` (single column), and `1 x 1` matrices.

### What to Say Out Loud (Interview Talk Track)
> "Rather than tracking a direction array and a `visited` matrix—which costs `O(M * N)` extra space—I'll maintain four shrinking boundaries: `top`, `bottom`, `left`, and `right`. After peeling the top and right edges, I'll explicitly guard `top <= bottom` and `left <= right` so a single remaining row or column isn't double-counted."

### Naive Baseline -> Bottleneck -> Pattern Pivot
- **Spiral Matrix:**
  - **Naive Baseline:** Simulate a robot walking right, turning clockwise whenever it hits a wall or a cell marked in a `visited[M][N]` boolean grid.
  - **Computational Bottleneck:** Maintaining `visited[M][N]` wastes `O(M * N)` auxiliary space just to remember where you've already walked.
  - **Pattern Pivot:** Because the path is strictly concentric rectangles, four integer pointers (`top`, `bottom`, `left`, `right`) completely describe the unvisited region in `O(1)` auxiliary space.
- **Rotate Image (LeetCode 48):**
  - **Naive Baseline:** Allocate a new `N x N` matrix `copy` and place every cell at `copy[c][n - 1 - r] = matrix[r][c]`, then copy it back.
  - **Computational Bottleneck:** Allocating `copy` uses `O(N^2)` auxiliary space, violating the in-place requirement.
  - **Pattern Pivot:** Group cells into concentric layers (`0` to `n // 2 - 1`). Within each layer, every cell belongs to a 4-element cycle. Saving just one element in `tmp` lets us rotate all four in `O(1)` auxiliary space.

**Spiral Order State Trace (3x3 matrix `[[1,2,3],[4,5,6],[7,8,9]]`):**

| Step | Edge | Boundary State (T, B, L, R) | Cells Read | Action |
|------|------|-----------------------------|------------|--------|
| 1 | Top -> | `(0, 2, 0, 2)` | 1, 2, 3 | Walk `col: L -> R` on row `T`. Then `T++` -> `(1, 2, 0, 2)` |
| 2 | Right down | `(1, 2, 0, 2)` | 6, 9 | Walk `row: T -> B` on col `R`. Then `R--` -> `(1, 2, 0, 1)` |
| 3 | Bottom <- | `(1, 2, 0, 1)` | 8, 7 | Walk `col: R -> L` on row `B`. Then `B--` -> `(1, 1, 0, 1)` |
| 4 | Left up | `(1, 1, 0, 1)` | 4 | Walk `row: B -> T` on col `L`. Then `L++` -> `(1, 1, 1, 1)` |
| 5 | Top -> | `(1, 1, 1, 1)` | 5 | Walk `col: L -> R` on row `T`. Then `T++` -> `(2, 1, 1, 1)` |
| 6 | — | `T > B` | — | **Stop**. Boundary violated. |

**Result**: `[1, 2, 3, 6, 9, 8, 7, 4, 5]`

**Rotation (90° Clockwise) Layer Trace (4x4 outer ring):**

| Swap Set | Positions Involved | Rule |
|----------|--------------------|------|
| `i = 0` | `(0,0) -> (0,3) -> (3,3) -> (3,0) -> (0,0)` | Four-way cyclic swap of corners |
| `i = 1` | `(0,1) -> (1,3) -> (3,2) -> (2,0) -> (0,1)` | Four-way cyclic swap, offset by 1 |
| `i = 2` | `(0,2) -> (2,3) -> (3,1) -> (1,0) -> (0,2)` | Four-way cyclic swap, offset by 2 |

**Formula:** For layer offset `l` and position `i` within the layer:
`top-left (l, l + i)` -> `top-right (l + i, n - 1 - l)` -> `bottom-right (n - 1 - l, n - 1 - l - i)` -> `bottom-left (n - 1 - l - i, l)` -> back.

### Complexity Analysis (Level 2)
- **Spiral Matrix:**
  - **Time Complexity:** `O(M * N)` — every cell is appended to the result list once.
  - **Auxiliary Space:** `O(1)` — only four boundary integers (`top`, `bottom`, `left`, `right`).
  - **Output Space:** `O(M * N)` — stores all matrix elements in spiral order.
- **Rotate Image:**
  - **Time Complexity:** `O(N^2)` — each cell in the `N x N` grid is moved once.
  - **Auxiliary Space:** `O(1)` — in-place 4-way swap using a single `tmp` variable.
  - **Output Space:** `O(1)` — mutates the input matrix directly.
- **Reshape the Matrix:**
  - **Time Complexity:** `O(M * N)` — single pass over `m * n` flat indices.
  - **Auxiliary Space:** `O(1)` — only index arithmetic variables.
  - **Output Space:** `O(R * C)` (which equals `O(M * N)`) for the reshaped matrix.

### Concrete Edge-Case Dry Runs
- **Single-row `1 x 4` matrix `[[1, 2, 3, 4]]` in Spiral Matrix:**
  - Start: `top = 0, bottom = 0, left = 0, right = 3`.
  - Top edge (`c: 0..3`): appends `1, 2, 3, 4`. Then `top++` -> `top = 1`.
  - Right edge (`r: 1..0`): loop doesn't run. `right--` -> `right = 2`.
  - Bottom edge guard `if top <= bottom`: `1 <= 0` is **false**! We skip the bottom edge, preventing duplicate reads of `3, 2, 1`.
  - Left edge guard `if left <= right`: `0 <= 2` is true, so `r: 0..1` doesn't run anyway. Loop terminates cleanly with `[1, 2, 3, 4]`.
- **`1 x 1` matrix `[[7]]` in Rotate Image:**
  - `n = 1`, so `n // 2 = 0`. Outer loop runs 0 times. Matrix stays `[[7]]`.

### Gotchas & Pitfalls
- **Single row/column residual:** After peeling the top and right edges, you *must* check `top <= bottom` before walking the bottom edge (and `left <= right` before walking the left edge). Without this guard, single-row or single-column matrices double-count elements.
- **Rotation direction confusion:** 90° clockwise maps `(r, c) -> (c, n - 1 - r)`. 90° counter-clockwise maps `(r, c) -> (n - 1 - c, r)`. Mixing these up silently produces mirrored output.
- **Off-by-one in layer count:** For an `n x n` matrix, there are `n // 2` layers. The center cell of an odd-sized matrix is its own trivial layer and needs no swap.

**Code Snippets:**

Problem: Return all elements of an `m x n` matrix in spiral order by peeling layers from outside in.
```python
# Python: Spiral Matrix [LeetCode 54]
def spiralOrder(matrix: list[list[int]]) -> list[int]:
    if not matrix or not matrix[0]:
        return []
    result = []
    # 1. Initialize boundaries of the unprocessed region
    top, bottom = 0, len(matrix) - 1
    left, right = 0, len(matrix[0]) - 1

    while top <= bottom and left <= right:
        # 2. Walk TOP edge: left -> right
        for c in range(left, right + 1):
            result.append(matrix[top][c])
        top += 1  # shrink top boundary inward

        # 3. Walk RIGHT edge: top -> bottom
        for r in range(top, bottom + 1):
            result.append(matrix[r][right])
        right -= 1  # shrink right boundary inward

        # 4. Walk BOTTOM edge: right -> left (guard against single-row)
        if top <= bottom:
            for c in range(right, left - 1, -1):
                result.append(matrix[bottom][c])
            bottom -= 1

        # 5. Walk LEFT edge: bottom -> top (guard against single-column)
        if left <= right:
            for r in range(bottom, top - 1, -1):
                result.append(matrix[r][left])
            left += 1

    return result
```

```csharp
// C#: Spiral Matrix [LeetCode 54]
public IList<int> SpiralOrder(int[][] matrix) {
    var result = new List<int>();
    // 1. Guard: return empty list for null or empty matrix
    if (matrix == null || matrix.Length == 0 || matrix[0].Length == 0) return result;
    int top = 0, bottom = matrix.Length - 1;
    int left = 0, right = matrix[0].Length - 1;

    while (top <= bottom && left <= right) {
        // 2. Top edge: left -> right
        for (int c = left; c <= right; c++)
            result.Add(matrix[top][c]);
        top++;

        // 3. Right edge: top -> bottom
        for (int r = top; r <= bottom; r++)
            result.Add(matrix[r][right]);
        right--;

        // 4. Bottom edge: right -> left (only if rows remain)
        if (top <= bottom) {
            for (int c = right; c >= left; c--)
                result.Add(matrix[bottom][c]);
            bottom--;
        }

        // 5. Left edge: bottom -> top (only if columns remain)
        if (left <= right) {
            for (int r = bottom; r >= top; r--)
                result.Add(matrix[r][left]);
            left++;
        }
    }
    return result;
}
```

Problem: Rotate an `n x n` matrix 90° clockwise in-place by performing four-way cyclic swaps layer by layer.
```python
# Python: Rotate Image [LeetCode 48]
def rotate(matrix: list[list[int]]) -> None:
    if not matrix or not matrix[0]:
        return
    n = len(matrix)
    # 1. Process each concentric layer from outside inward
    for layer in range(n // 2):
        first, last = layer, n - 1 - layer
        for i in range(first, last):
            offset = i - first
            # 2. Save top-left
            tmp = matrix[first][i]
            # 3. Move bottom-left -> top-left
            matrix[first][i] = matrix[last - offset][first]
            # 4. Move bottom-right -> bottom-left
            matrix[last - offset][first] = matrix[last][last - offset]
            # 5. Move top-right -> bottom-right
            matrix[last][last - offset] = matrix[i][last]
            # 6. Move saved top-left -> top-right
            matrix[i][last] = tmp
```

```csharp
// C#: Rotate Image [LeetCode 48]
public void Rotate(int[][] matrix) {
    if (matrix == null || matrix.Length == 0 || matrix[0].Length == 0) return;
    int n = matrix.Length;
    // 1. Process each concentric layer from outside inward
    for (int layer = 0; layer < n / 2; layer++) {
        int first = layer, last = n - 1 - layer;
        for (int i = first; i < last; i++) {
            int offset = i - first;
            // 2. Save top-left, then perform 4-way cyclic swap
            int tmp = matrix[first][i];
            matrix[first][i] = matrix[last - offset][first];
            matrix[last - offset][first] = matrix[last][last - offset];
            matrix[last][last - offset] = matrix[i][last];
            matrix[i][last] = tmp;
        }
    }
}
```

Problem: Reshape a matrix into a new shape with different dimensions, preserving row-traversal order.
```python
# Python: Reshape the Matrix [LeetCode 566]
def matrixReshape(mat: list[list[int]], r: int, c: int) -> list[list[int]]:
    if not mat or not mat[0]:
        return mat
    m, n = len(mat), len(mat[0])
    # 1. Guard: reshape impossible if total element count differs
    if m * n != r * c:
        return mat
    result = [[0] * c for _ in range(r)]
    # 2. Walk flat index and map to both source and destination 2D coordinates
    for idx in range(m * n):
        result[idx // c][idx % c] = mat[idx // n][idx % n]
    return result
```

```csharp
// C#: Reshape the Matrix [LeetCode 566]
public int[][] MatrixReshape(int[][] mat, int r, int c) {
    // 1. Guard: return original matrix if input is null or empty
    if (mat == null || mat.Length == 0 || mat[0].Length == 0) return mat;
    int m = mat.Length, n = mat[0].Length;
    // 2. Guard: reshape impossible if total element count differs
    if (m * n != r * c) return mat;

    int[][] result = new int[r][];
    for (int i = 0; i < r; i++) result[i] = new int[c];

    // 3. Walk a flat index and map it to both source and destination 2D coords
    for (int idx = 0; idx < m * n; idx++) {
        // 4. Source: flat index -> old (row, col)
        int srcR = idx / n, srcC = idx % n;
        // 5. Destination: flat index -> new (row, col)
        int dstR = idx / c, dstC = idx % c;
        result[dstR][dstC] = mat[srcR][srcC];
    }
    return result;
}
```

**Drill Problems:**
- **Easy**: [LeetCode 566: Reshape the Matrix] — Map `idx -> (idx / n, idx % n)` in old and new shapes.
- **Medium**: [LeetCode 54: Spiral Matrix] — Four-boundary peel with single-row/column guards.
- **Medium**: [LeetCode 48: Rotate Image] — Layer-by-layer four-way swap; `n / 2` layers.

---

## Level 3: Grid BFS/DFS (Flood Fill, Islands, Shortest Path)

Now let's shift our perspective. Instead of treating a matrix as a rigid table of numbers, imagine it as a city map or a pond. Every cell `(r, c)` is a stepping stone, and its 4 (or 8) neighbors are the stones you can hop to next. That makes the grid an **implicit graph**—you don't need an adjacency list because the neighbor offsets `[(0, 1), (0, -1), (1, 0), (-1, 0)]` *are* your edges.

Choosing between DFS and BFS comes down to what you are trying to do:
- **DFS (Depth-First Search)** is like pouring paint onto a connected region or exploring a maze by following one corridor all the way to a dead end before backtracking. Use it when you want to visit or count an entire connected component (like Flood Fill or Number of Islands).
- **BFS (Breadth-First Search)** is like dropping a pebble into a still pond. Ripples expand outward in concentric rings: every stone at distance 1 is touched before any stone at distance 2, and so on. That **level-order guarantee** is why BFS is your go-to whenever a problem asks for the **shortest path** in an unweighted grid.

### Clarifying Bounds & Contracts
- **Can we mutate the grid in-place?** Ask your interviewer: *"May I modify the grid to mark visited cells (e.g., sinking `'1'` to `'0'`), or must the input stay read-only?"*
  - Mutating in-place saves a separate `visited` set (`O(1)` extra visited space, though DFS still uses `O(M * N)` call-stack space in the worst case and BFS uses `O(M * N)` queue space).
  - If the input must remain immutable, allocate a `visited` boolean grid or `HashSet<(int, int)>` at the cost of `O(M * N)` auxiliary space.
- **Movement rules:** Confirm 4-directional (orthogonal) vs. 8-directional (orthogonal + diagonal).
- **Start/End validity:** In pathfinding, check immediately whether the start cell `(0, 0)` or target cell `(n - 1, n - 1)` is blocked.

### What to Say Out Loud (Interview Talk Track)
> "I'm modeling this grid as an unweighted graph where each cell connects to its 4 (or 8) valid neighbors. Because we need the shortest path, I'll use BFS rather than DFS so we explore cells in strictly increasing distance order. Crucially, I'll mark cells as visited the moment I enqueue them—not when I dequeue them—so no cell gets pushed into the queue multiple times."

### Naive Baseline -> Bottleneck -> Pattern Pivot (Shortest Path in Binary Matrix)
- **Naive Baseline:** Run DFS from `(0, 0)` exploring all valid paths to `(n - 1, n - 1)` and taking the minimum length across every path found.
- **Computational Bottleneck:** Because DFS dives down one arbitrary path first, it might reach the target via a long, winding detour. To guarantee optimality, DFS has to backtrack and test an exponential number of alternative paths (`O(8^(N^2))` in the worst case), causing Time Limit Exceeded (TLE).
- **Pattern Pivot:** Switch to **BFS**. Because every step has an equal weight of `1`, expanding a FIFO queue layer by layer guarantees that the *very first time* we pop `(n - 1, n - 1)`, we have found the shortest possible path. Each cell is enqueued at most once, reducing time complexity from exponential down to `O(N^2)`.

**4-Directional Neighbor Pattern:**

```python
directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]   # right, left, down, up
for dr, dc in directions:
    nr, nc = r + dr, c + dc
    if 0 <= nr < rows and 0 <= nc < cols:         # bounds check
        ...                                        # process neighbor
```

**DFS Flood Fill Trace (Start `(1, 1)`, old = `1`, new = `2` on `[[1,1,1],[1,1,0],[1,0,1]]`):**

| Call | Cell | Old Val | Action | Grid Snapshot |
|------|------|---------|--------|---------------|
| 1 | `(1,1)` | 1 | Mark `2`. Recurse neighbors. | `[[1,1,1],[1,2,0],[1,0,1]]` |
| 2 | `(0,1)` | 1 | Mark `2`. Recurse. | `[[1,2,1],[1,2,0],[1,0,1]]` |
| 3 | `(0,0)` | 1 | Mark `2`. Recurse. | `[[2,2,1],[1,2,0],[1,0,1]]` |
| 4 | `(1,0)` | 1 | Mark `2`. Recurse. | `[[2,2,1],[2,2,0],[1,0,1]]` |
| 5 | `(2,0)` | 1 | Mark `2`. No valid unvisited neighbors. | `[[2,2,1],[2,2,0],[2,0,1]]` |
| 6 | `(0,2)` | 1 | Mark `2`. No valid unvisited neighbors. | `[[2,2,2],[2,2,0],[2,0,1]]` |

**BFS Shortest Path Trace (Start `(0, 0)`, Target `(2, 2)` on `[[0,0,0],[1,0,1],[1,0,0]]`):**

| Level (Dist) | Queue Contents | Cells Processed | Grid State |
|-------------|----------------|-----------------|------------|
| 1 | `[(0,0)]` | `(0,0)` | Mark visited |
| 2 | `[(0,1), (1,1)]` | `(0,1)`, `(1,1)` | Expand frontier |
| 3 | `[(0,2), (2,1)]` | `(0,2)`, `(2,1)` | Expand frontier |
| 4 | `[(2,2)]` | `(2,2)` | **Target reached. Distance = 4 cells** |

### Complexity Analysis (Level 3)
- **Flood Fill & Number of Islands (In-place DFS):**
  - **Time Complexity:** `O(M * N)` — each cell is visited at most once (plus constant-time 4-neighbor checks).
  - **Auxiliary Space:** `O(M * N)` in the worst case for the recursion call stack (e.g., a snake-shaped island covering the whole grid). Mutating in-place avoids an extra `O(M * N)` `visited` hash set; if the input must remain immutable, a separate `visited` structure adds `O(M * N)` auxiliary space.
  - **Output Space:** `O(1)` (Flood Fill mutates `image` in-place; Number of Islands returns an `int`).
- **Shortest Path in Binary Matrix (BFS):**
  - **Time Complexity:** `O(N^2)` — each of the `N * N` cells is enqueued and dequeued at most once, checking 8 neighbors in `O(1)` per cell.
  - **Auxiliary Space:** `O(N^2)` — worst-case queue size (plus `O(N^2)` if using a separate `visited` grid instead of mutating `grid[nr][nc] = 1` in-place).
  - **Output Space:** `O(1)` — returns a single integer distance.

### Concrete Edge-Case Dry Runs
- **`oldColor == newColor` in Flood Fill:** Suppose `image = [[0,0],[0,0]]`, `sr = 0, sc = 0`, `color = 0`. Without the early guard `if original == color: return image`, DFS would paint `(0, 0)` as `0`, see neighbor `(0, 1)` is still `0`, jump there, see `(0, 0)` is `0`, and loop infinitely until stack overflow!
- **Blocked start or `1 x 1` grid in Shortest Path in Binary Matrix:**
  - If `grid = [[1]]`: `grid[0][0] != 0` triggers immediately and returns `-1`.
  - If `grid = [[0]]`: `grid[0][0] == 0`, enqueues `(0, 0, 1)`. First pop checks `r == n - 1 and c == n - 1` (`0 == 0`), returning `1`.

### Gotchas & Pitfalls
- **Marking after enqueue vs. before:** In BFS, mark cells as visited **when enqueuing**, not when dequeuing. Marking on dequeue lets multiple neighbors enqueue the same cell, inflating the queue and causing TLE.
- **Flood fill same-color edge case:** If `oldColor == newColor`, DFS/BFS enters infinite recursion. Always check and return early.
- **8-directional vs. 4-directional:** Shortest Path in Binary Matrix uses 8 directions (including diagonals). Number of Islands uses 4. Using the wrong neighbor set gives wrong answers.

**Code Snippets:**

Problem: Perform a flood fill starting from pixel `(sr, sc)`. Change all connected pixels of the same original color to `color`.
```python
# Python: Flood Fill [LeetCode 733]
def floodFill(image: list[list[int]], sr: int, sc: int, color: int) -> list[list[int]]:
    if not image or not image[0]:
        return image
    original = image[sr][sc]
    # 1. Edge case: if the starting pixel is already the target color, no work needed
    if original == color:
        return image
    rows, cols = len(image), len(image[0])

    def dfs(r: int, c: int) -> None:
        # 2. Bounds check + color match check
        if r < 0 or r >= rows or c < 0 or c >= cols or image[r][c] != original:
            return
        # 3. Mark cell with new color (acts as "visited")
        image[r][c] = color
        # 4. Recurse into all 4 neighbors
        dfs(r + 1, c)
        dfs(r - 1, c)
        dfs(r, c + 1)
        dfs(r, c - 1)

    dfs(sr, sc)
    return image
```

```csharp
// C#: Flood Fill [LeetCode 733]
public int[][] FloodFill(int[][] image, int sr, int sc, int color) {
    // 1. Guard: null or empty image
    if (image == null || image.Length == 0 || image[0].Length == 0) return image;
    int original = image[sr][sc];
    // 2. Guard: same color means no work (prevents infinite recursion)
    if (original == color) return image;
    Dfs(image, sr, sc, original, color);
    return image;
}

private void Dfs(int[][] image, int r, int c, int original, int color) {
    // 3. Bounds + color check
    if (r < 0 || r >= image.Length || c < 0 || c >= image[0].Length || image[r][c] != original)
        return;
    // 4. Paint and recurse
    image[r][c] = color;
    Dfs(image, r + 1, c, original, color);
    Dfs(image, r - 1, c, original, color);
    Dfs(image, r, c + 1, original, color);
    Dfs(image, r, c - 1, original, color);
}
```

Problem: Count the number of islands (connected components of `'1'`s) in a 2D grid by sinking each island via DFS.
```python
# Python: Number of Islands [LeetCode 200]
def numIslands(grid: list[list[str]]) -> int:
    if not grid or not grid[0]:
        return 0
    rows, cols = len(grid), len(grid[0])
    count = 0

    def dfs(r: int, c: int) -> None:
        # 1. Out of bounds or water/visited — stop
        if r < 0 or r >= rows or c < 0 or c >= cols or grid[r][c] != '1':
            return
        # 2. Sink the land cell to mark it visited (in-place, no extra visited set)
        grid[r][c] = '0'
        # 3. Explore all 4 directions
        dfs(r + 1, c)
        dfs(r - 1, c)
        dfs(r, c + 1)
        dfs(r, c - 1)

    # 4. Scan every cell; each unvisited '1' starts a new island
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == '1':
                count += 1
                dfs(r, c)  # sink the entire island
    return count
```

```csharp
// C#: Number of Islands [LeetCode 200]
public int NumIslands(char[][] grid) {
    // 1. Guard: return 0 for null or empty grid
    if (grid == null || grid.Length == 0 || grid[0].Length == 0) return 0;
    int rows = grid.Length, cols = grid[0].Length;
    int count = 0;
    for (int r = 0; r < rows; r++) {
        for (int c = 0; c < cols; c++) {
            if (grid[r][c] == '1') {
                count++;
                Sink(grid, r, c, rows, cols); // sink entire island
            }
        }
    }
    return count;
}

private void Sink(char[][] grid, int r, int c, int rows, int cols) {
    // 2. Boundary + water guard
    if (r < 0 || r >= rows || c < 0 || c >= cols || grid[r][c] != '1') return;
    // 3. Sink and recurse
    grid[r][c] = '0';
    Sink(grid, r + 1, c, rows, cols);
    Sink(grid, r - 1, c, rows, cols);
    Sink(grid, r, c + 1, rows, cols);
    Sink(grid, r, c - 1, rows, cols);
}
```

Problem: Find the shortest path from top-left `(0, 0)` to bottom-right `(n - 1, n - 1)` in a binary matrix, moving in 8 directions. Return `-1` if no path exists.
```python
# Python: Shortest Path in Binary Matrix [LeetCode 1091]
from collections import deque

def shortestPathBinaryMatrix(grid: list[list[int]]) -> int:
    if not grid or not grid[0]:
        return -1
    n = len(grid)
    # 1. Start or end blocked — impossible
    if grid[0][0] != 0 or grid[n - 1][n - 1] != 0:
        return -1

    # 2. 8 directions (including diagonals)
    dirs = [(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]

    queue = deque([(0, 0, 1)])  # (row, col, path_length)
    # 3. Mark visited ON ENQUEUE to prevent duplicate entries
    grid[0][0] = 1

    while queue:
        r, c, dist = queue.popleft()
        # 4. Reached destination — BFS guarantees shortest path
        if r == n - 1 and c == n - 1:
            return dist
        for dr, dc in dirs:
            nr, nc = r + dr, c + dc
            # 5. Valid, unblocked, unvisited neighbor
            if 0 <= nr < n and 0 <= nc < n and grid[nr][nc] == 0:
                grid[nr][nc] = 1  # mark visited before enqueue
                queue.append((nr, nc, dist + 1))

    return -1  # no path found
```

```csharp
// C#: Shortest Path in Binary Matrix [LeetCode 1091]
public int ShortestPathBinaryMatrix(int[][] grid) {
    // 1. Guard: return -1 for null or empty grid
    if (grid == null || grid.Length == 0 || grid[0].Length == 0) return -1;
    int n = grid.Length;
    // 2. Impossible if start or end is blocked
    if (grid[0][0] != 0 || grid[n - 1][n - 1] != 0) return -1;

    // 3. 8-directional movement
    int[][] dirs = {
        new[]{-1,-1}, new[]{-1,0}, new[]{-1,1}, new[]{0,-1},
        new[]{0,1}, new[]{1,-1}, new[]{1,0}, new[]{1,1}
    };

    var queue = new Queue<(int r, int c, int dist)>();
    queue.Enqueue((0, 0, 1));
    grid[0][0] = 1; // 4. Mark visited on enqueue

    while (queue.Count > 0) {
        var (r, c, dist) = queue.Dequeue();
        // 5. Target reached — BFS guarantees minimum distance
        if (r == n - 1 && c == n - 1) return dist;

        foreach (var d in dirs) {
            int nr = r + d[0], nc = c + d[1];
            // 6. Bounds + unblocked + unvisited
            if (nr >= 0 && nr < n && nc >= 0 && nc < n && grid[nr][nc] == 0) {
                grid[nr][nc] = 1; // mark before enqueue
                queue.Enqueue((nr, nc, dist + 1));
            }
        }
    }
    return -1;
}
```

**Drill Problems:**
- **Easy**: [LeetCode 733: Flood Fill] — DFS/BFS from source; guard `oldColor == newColor`.
- **Medium**: [LeetCode 200: Number of Islands] — Count connected components via DFS; sink visited land.
- **Medium**: [LeetCode 1091: Shortest Path in Binary Matrix] — BFS with 8 directions; mark visited on enqueue.
