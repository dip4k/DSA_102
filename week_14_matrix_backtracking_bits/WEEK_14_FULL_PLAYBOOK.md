# 📘 Week 14 Full Playbook: Matrices, Bitmasks & Number Theory Mastery

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
>
> 💡 **Instructor Note:** *Welcome to your Week 14 study workbook. Think of this playbook as a live coaching session between you and a senior engineer—we'll start with everyday intuition, trace every trick by hand, walk through what to say out loud in an interview, and write clean, guarded C# and Python code for every single algorithm.*

---

## 🗂️ Table of Contents
1.  [Day 1: Matrix Operations, Transformations & Higher-Dimensional Searches](#-day-1-matrix-operations-transformations--higher-dimensional-searches)
2.  [Day 2: Bitwise Registers, Tricks, Submask Loops & Gray Codes](#-day-2-bitwise-registers-tricks-submask-loops--gray-codes)
3.  [Day 3: Number Theory Basics, GCD, LCM, Primes & Modular Exponentiation](#-day-3-number-theory-basics-gcd-lcm-primes--modular-exponentiation)
4.  [Day 4: Advanced Preprocessed Strings, KMP Matching, Tries & Radix Sorting](#-day-4-advanced-preprocessed-strings-kmp-matching-tries--radix-sorting)
5.  [Day 5: Advanced Number Theory, Euler's Totient & Chinese Remainder Theorem](#-day-5-advanced-number-theory-eulers-totient--chinese-remainder-theorem)
6.  [🔁 Week 14 Multi-Domain Integration & Complex Synthesis](#-week-14-multi-domain-integration--complex-synthesis)

---

## 🧭 Week 14 Pattern Selection Guide

When you face a dense interview problem involving grids, compact states, large numbers, or string matching, use this decision flow to pick the right technique quickly:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}}}%%
flowchart TD
    Start["🎯 Identify Problem Constraint"] --> Q1{"📦 2D Grid or<br/>Matrix?"}
    Q1 -->|"Yes"| A1["🔄 Boundary Pointers<br/>or Transpose + Reverse"]
    Q1 -->|"No"| Q2{"🔌 Compact State<br/>N &lt;= 25?"}
    Q2 -->|"Yes"| A2["⚡ Bitmask Register<br/>& Submask Loop"]
    Q2 -->|"No"| Q3{"📐 Huge Numbers<br/>or Modulo Math?"}
    Q3 -->|"Yes"| A3["🔢 ModPow, Sieve,<br/>GCD or CRT"]
    Q3 -->|"No"| A4["🧵 KMP Fallback Table<br/>or Prefix Trie"]

    style Start fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Q1 fill:#fff3e0,stroke:#f57c00,color:#e65100
    style Q2 fill:#fff3e0,stroke:#f57c00,color:#e65100
    style Q3 fill:#fff3e0,stroke:#f57c00,color:#e65100
    style A1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style A2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style A3 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style A4 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

---

## 🧮 Day 1: Matrix Operations, Transformations & Higher-Dimensional Searches

### 1. Clarify Inputs, Boundaries & Contracts
Before you touch a single index in a matrix problem, lock down the core grid contracts with your interviewer so you never write code against an unstated assumption:
*   **Shape:** Is the grid guaranteed to be square (`N x N`), or can it be rectangular (`M x N`)? In-place rotation only works on square grids; spiral traversal works on any `M x N` rectangle.
*   **Empty / Degenerate Grids:** Can the matrix be `null`, have `0` rows, or have `0` columns? What about a `1 x 1` matrix?
*   **Mutation Allowed?** Does the prompt require an in-place modification (`O(1)` auxiliary space), or are we returning a new list/array?

### 2. Intuition, Physical Analogy & Pattern Pivot
**Physical Analogy (Rotating a Photo on Your Desk):** Imagine you have a square photograph lying flat on your desk and you want to turn it 90 degrees clockwise without lifting it off the surface or tracing coordinates on scratch paper. If you fold it diagonally from top-left to bottom-right (**transpose**), and then flip it left-to-right like turning a book page (**reverse each row**), the photo lands in the exact 90-degree clockwise position. For **spiral traversal**, imagine peeling the outer skin off an onion layer by layer—top edge, right edge, bottom edge, left edge—shrinking the four walls inward after each pass.

**From Naive Baseline to Optimal Pattern:** A naive solution allocates a brand-new `N x N` grid and copies every cell `(r, c)` to `(c, N - 1 - r)`, which costs `O(N^2)` extra memory and fails the in-place requirement. Trying to rotate four corners at once inside a single loop solves the memory problem, but it becomes a major bottleneck under interview pressure because one off-by-one index corrupts an entire ring. The cleaner pattern pivot decomposes rotation into two cache-friendly passes (Transpose + Reverse Rows), and uses four shrinking boundary pointers (`top`, `bottom`, `left`, `right`) for spiral walks so you never need a `visited` matrix.

> 🗣️ **What to Say Out Loud:** *"Instead of juggling four-way corner swaps or allocating a visited grid, I'll decompose 90-degree clockwise rotation into a diagonal transpose followed by a row-wise horizontal reverse—giving us `O(1)` auxiliary space. For spiral traversal, I'll maintain four shrinking wall pointers and guard the bottom and left passes so a single remaining row or column isn't visited twice."*

### 3. State Mechanics & Dry-Runs

#### 🚶 Spiral Tracking Trace
Track four shrinking boundaries: `top` (`T`), `bottom` (`B`), `left` (`L`), and `right` (`R`) on a 3x3 grid `[[1, 2, 3], [4, 5, 6], [7, 8, 9]]`:

1. **Top Row (`L -> R`):** Traverse `1, 2, 3`, then increment `top` (`T` moves from `0` to `1`).
2. **Right Column (`T -> B`):** Traverse `6, 9`, then decrement `right` (`R` moves from `2` to `1`).
3. **Bottom Row (`R -> L`):** Verify `top <= bottom`, traverse `8, 7`, then decrement `bottom` (`B` moves from `2` to `1`).
4. **Left Column (`B -> T`):** Verify `left <= right`, traverse `4`, then increment `left` (`L` moves from `0` to `1`).
5. **Center Cell:** Repeat for the inner 1x1 layer (`5`), then exit when `top > bottom` or `left > right`.

#### 🧪 Concrete Edge-Case Dry Run
*   **Empty Grid (`[]` or `[[]]`):** Guards return immediately without indexing `matrix[0][0]`.
*   **`1 x 1` Grid (`[[42]]`):**
    *   *Rotate:* Inner loop `j = i + 1` doesn't run; `Reverse` on 1 element is a no-op. Result stays `[[42]]`.
    *   *Spiral:* Top row reads `42`, `top` becomes `1 > bottom (0)`, right column doesn't run, bottom/left guards (`top <= bottom`) skip, returns `[42]`.
*   **`1 x 3` Single Row (`[[1, 2, 3]]`):** Top row reads `1, 2, 3`, `top` becomes `1`. Without `if (top <= bottom)` before the bottom-row loop, we would re-read `2, 1` backwards! The guard catches it and exits cleanly.

### 4. Complexity Deconstruction
*   **Rotate Clockwise 90° (`RotateClockwise90` / `rotate_clockwise_90`):**
    *   **Time Complexity:** `O(N^2)` — each cell above the diagonal is swapped once during transpose, and each row of length `N` is reversed once.
    *   **Auxiliary Space:** `O(1)` — all swaps happen in place using only loop variables.
    *   **Output Space:** `O(1)` — the input matrix is mutated in place.
*   **Spiral Order (`SpiralOrder` / `spiral_order`):**
    *   **Time Complexity:** `O(M * N)` — every cell in the `M x N` grid is visited and appended exactly once.
    *   **Auxiliary Space:** `O(1)` — only four integer boundary pointers are maintained.
    *   **Output Space:** `O(M * N)` — the returned flat list stores all `M * N` elements.

### 5. Implementations (C# & Python)

```csharp
// C# - Matrix Rotation 90° Clockwise & Spiral Order Traversal
using System;
using System.Collections.Generic;

public static class MatrixOperations
{
    public static void RotateClockwise90(int[][] matrix)
    {
        // Guard against null or empty matrices so we never dereference missing rows.
        if (matrix == null || matrix.Length == 0) return;

        int n = matrix.Length;
        for (int i = 0; i < n; i++)
        {
            // In-place 90-degree rotation is only mathematically defined for square N x N matrices.
            if (matrix[i] == null || matrix[i].Length != n)
            {
                throw new ArgumentException("Matrix must be non-null and square (N x N).");
            }
        }

        // Step 1: Transpose across the main diagonal.
        // Start j at i + 1 so we only visit the upper triangle; visiting both halves would swap twice and undo the work.
        for (int i = 0; i < n; i++)
        {
            for (int j = i + 1; j < n; j++)
            {
                (matrix[i][j], matrix[j][i]) = (matrix[j][i], matrix[i][j]);
            }
        }

        // Step 2: Reverse each row horizontally.
        // Mapping (r, c) -> (c, r) -> (c, n - 1 - r) produces an exact 90-degree clockwise turn.
        for (int i = 0; i < n; i++)
        {
            Array.Reverse(matrix[i]);
        }
    }

    public static List<int> SpiralOrder(int[][] matrix)
    {
        var result = new List<int>();
        // Guard against null, zero-row, or zero-column matrices.
        if (matrix == null || matrix.Length == 0 || matrix[0] == null || matrix[0].Length == 0)
        {
            return result;
        }

        int top = 0, bottom = matrix.Length - 1;
        int left = 0, right = matrix[0].Length - 1;

        while (top <= bottom && left <= right)
        {
            // Traverse the top wall from left to right, then shrink the top boundary down.
            for (int col = left; col <= right; col++)
            {
                result.Add(matrix[top][col]);
            }
            top++;

            // Traverse the right wall from top to bottom, then shrink the right boundary left.
            for (int row = top; row <= bottom; row++)
            {
                result.Add(matrix[row][right]);
            }
            right--;

            // Guard: only traverse the bottom wall if an unvisited row still exists.
            if (top <= bottom)
            {
                for (int col = right; col >= left; col--)
                {
                    result.Add(matrix[bottom][col]);
                }
                bottom--;
            }

            // Guard: only traverse the left wall if an unvisited column still exists.
            if (left <= right)
            {
                for (int row = bottom; row >= top; row--)
                {
                    result.Add(matrix[row][left]);
                }
                left++;
            }
        }

        return result;
    }
}
```

```python
# Python - Matrix Rotation 90° Clockwise & Spiral Order Traversal
def rotate_clockwise_90(matrix: list[list[int]]) -> None:
    # Guard against empty matrices so we don't index invalid rows.
    if not matrix:
        return

    n = len(matrix)
    # In-place 90-degree rotation requires a square N x N grid.
    if any(len(row) != n for row in matrix):
        raise ValueError("Matrix must be square (N x N) for in-place rotation.")

    # Step 1: Transpose across the main diagonal.
    # Starting j at i + 1 ensures we only swap each upper-triangle pair once.
    for i in range(n):
        for j in range(i + 1, n):
            matrix[i][j], matrix[j][i] = matrix[j][i], matrix[i][j]

    # Step 2: Reverse every row horizontally.
    # Transpose (r, c) -> (c, r) followed by row reverse -> (c, n - 1 - r) equals 90° clockwise.
    for row in matrix:
        row.reverse()


def spiral_order(matrix: list[list[int]]) -> list[int]:
    # Guard against empty matrices or matrices with empty rows.
    if not matrix or not matrix[0]:
        return []

    top, bottom = 0, len(matrix) - 1
    left, right = 0, len(matrix[0]) - 1
    result: list[int] = []

    while top <= bottom and left <= right:
        # Walk left -> right along the top wall, then peel that row away.
        for col in range(left, right + 1):
            result.append(matrix[top][col])
        top += 1

        # Walk top -> bottom along the right wall, then peel that column away.
        for row in range(top, bottom + 1):
            result.append(matrix[row][right])
        right -= 1

        # Guard: prevent double-reading a single remaining row after top incremented.
        if top <= bottom:
            for col in range(right, left - 1, -1):
                result.append(matrix[bottom][col])
            bottom -= 1

        # Guard: prevent double-reading a single remaining column after right decremented.
        if left <= right:
            for row in range(bottom, top - 1, -1):
                result.append(matrix[row][left])
            left += 1

    return result
```

---

## 🔌 Day 2: Bitwise Registers, Tricks, Submask Loops & Gray Codes

### 1. Clarify Inputs, Boundaries & Contracts
Before writing bit manipulation code, clarify how integers are bounded and represented in the prompt:
*   **Bit Width & Sign:** Are we working with non-negative integers (`0 <= mask < 2^30`), or can numbers be negative (where two's complement sign bits matter)?
*   **Subset Size:** How many items are in the universe (`N <= 20` or `N <= 30`)? Bitmasks fit cleanly in a 32-bit `int` up to 31 bits, or 64-bit `long` up to 63 bits.
*   **Zero Inclusion:** For submask enumeration, should the empty subset (`0`) be included in the output? Usually yes, and we must make sure `0` is emitted **once**, not twice.

### 2. Intuition, Physical Analogy & Pattern Pivot
**Physical Analogy (Light-Switch Panel):** Think of a 32-bit integer as a wall panel with 32 tiny light switches—each switch is either ON (`1`) or OFF (`0`). Instead of carrying around a bulky `HashSet<string>` of which lights are on, you carry a single number. With that mental model, `&` (AND) asks which switches are ON in both panels, `|` (OR) turns ON any switch that is ON in either panel, and `^` (XOR) flips every switch where the two panels disagree.

**From Naive Baseline to Optimal Pattern:** A naive baseline counts set bits (`popcount`) by checking all 32 bit positions with `(n >> i) & 1`, and enumerates submasks of `mask` by looping `s` from `0` to `mask` while filtering on `(s & mask) == s`. That creates a huge bottleneck whenever `mask` is sparse: for example, `mask = 2^20` has only `2` valid submasks, yet a linear loop inspects over a million numbers. The optimal pivot uses **Brian Kernighan's trick** (`n &= n - 1`) to jump straight from one set bit to the next in `O(set_bits)` steps, and uses `(sub - 1) & mask` to hop directly between valid submasks without ever touching an invalid integer.

> 🗣️ **What to Say Out Loud:** *"Since `N <= 20`, I'll pack each subset state into a single integer bitmask to avoid heap allocations inside the search. To iterate over submasks of `mask`, I'll use `sub = (sub - 1) & mask`, which visits only valid subsets in `O(2^k)` time where `k` is the number of active bits—and I'll guard `mask == 0` so the empty subset isn't emitted twice."*

### 3. State Mechanics & Dry-Runs

#### Bit Trick Arithmetic Trace
Isolating the lowest set bit with `X & -X` (using `X = 12`):

| Step | Representation | Decimal | Binary (8-bit) | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `X` | `12` | `0000 1100` | Original value |
| 2 | `-X` | `-12` | `1111 0100` | Two's complement (invert bits and add `1`) |
| 3 | `X & -X` | `4` | `0000 0100` | Isolates the lowest set bit |

#### 🧪 Concrete Edge-Case Dry Run
*   **`mask = 0` in `EnumerateSubmasks`:**
    *   `sub = 0` skips the `while (sub > 0)` loop entirely, then appends `0` once. Output: `[0]`. (Without a guard or loop condition starting at `sub > 0`, a `do-while` or duplicate append would emit `[0, 0]`.)
*   **`mask = 5` (binary `101`) in `EnumerateSubmasks`:**
    *   `sub = 5 (101)` -> add `5` -> `(5 - 1) & 5 = 4 (100) & 5 (101) = 4 (100)`.
    *   `sub = 4 (100)` -> add `4` -> `(4 - 1) & 5 = 3 (011) & 5 (101) = 1 (001)`.
    *   `sub = 1 (001)` -> add `1` -> `(1 - 1) & 5 = 0`. Loop ends, add `0`. Output: `[5, 4, 1, 0]`.
*   **`n = 0` in `Popcount`:** `while (n > 0)` doesn't execute; returns `0`.

### 4. Complexity Deconstruction
*   **Enumerate Submasks (`EnumerateSubmasks` / `enumerate_submasks`):**
    *   **Time Complexity:** `O(2^k)` where `k` is the number of set bits in `mask` (at most `O(2^B)` for a `B`-bit mask).
    *   **Auxiliary Space:** `O(1)` — only a single integer `sub` is tracked.
    *   **Output Space:** `O(2^k)` — stores all `2^k` submasks.
*   **Brian Kernighan Popcount (`Popcount` / `popcount`):**
    *   **Time Complexity:** `O(k)` where `k` is the number of set bits in `n` (worst-case `O(32)` for 32-bit `int`).
    *   **Auxiliary Space:** `O(1)` — only a counter variable.
    *   **Output Space:** `O(1)` — returns a single integer.

### 5. Implementations (C# & Python)

```csharp
// C# - Submask Decrement Enumerator & Brian Kernighan Popcount
using System;
using System.Collections.Generic;

public static class BitwiseToolbox
{
    public static List<int> EnumerateSubmasks(int mask)
    {
        // Guard against negative masks where two's complement sign bits would loop unpredictably.
        if (mask < 0)
        {
            throw new ArgumentOutOfRangeException(nameof(mask), "Mask must be non-negative.");
        }

        var submasks = new List<int>();
        // Explicitly handle mask == 0 so the empty subset is added once and never duplicated.
        if (mask == 0)
        {
            submasks.Add(0);
            return submasks;
        }

        int sub = mask;
        while (sub > 0)
        {
            submasks.Add(sub);
            // Subtracting 1 flips the lowest set bit to 0 and turns all trailing 0s into 1s.
            // Masking with (& mask) strips out any bits that weren't in the original mask,
            // jumping directly to the next largest valid submask.
            sub = (sub - 1) & mask;
        }

        // Append the empty subset (0) once after all non-zero submasks are collected.
        submasks.Add(0);
        return submasks;
    }

    public static int Popcount(int n)
    {
        // Guard against negative integers so the sign bit doesn't cause confusion; cast to uint if counting raw 32 bits.
        if (n < 0)
        {
            throw new ArgumentOutOfRangeException(nameof(n), "Input must be non-negative.");
        }

        int count = 0;
        while (n > 0)
        {
            // n & (n - 1) zeroes out the rightmost set bit without touching any higher bits.
            n &= n - 1;
            count++;
        }
        return count;
    }
}
```

```python
# Python - Submask Decrement Enumerator & Brian Kernighan Popcount
def enumerate_submasks(mask: int) -> list[int]:
    # Guard against negative integers where Python's arbitrary-precision bits extend infinitely.
    if mask < 0:
        raise ValueError("Mask must be non-negative.")

    # Explicitly handle mask == 0 so we return [0] once without duplicating it.
    if mask == 0:
        return [0]

    submasks: list[int] = []
    sub = mask
    while sub > 0:
        submasks.append(sub)
        # Subtracting 1 flips the lowest 1-bit to 0 and trailing 0s to 1s;
        # '& mask' discards bits outside mask, yielding the next smaller submask.
        sub = (sub - 1) & mask

    # Add the empty submask (0) once at the end.
    submasks.append(0)
    return submasks


def popcount(n: int) -> int:
    # Python ints have arbitrary precision, so negative numbers have infinite leading 1-bits.
    if n < 0:
        raise ValueError("Input must be non-negative.")

    count = 0
    while n > 0:
        # Clears the lowest set bit in a single operation, jumping straight to the next 1-bit.
        n &= n - 1
        count += 1
    return count
```

---

## 📐 Day 3: Number Theory Basics, GCD, LCM, Primes & Modular Exponentiation

### 1. Clarify Inputs, Boundaries & Contracts
When a problem asks for answers modulo `10^9 + 7` or deals with prime generation, confirm these constraints early:
*   **Modulus Bounds:** Is `m > 0`? What if `m == 1` (where every integer modulo `1` is `0`)?
*   **Zero & Negative Bases:** Can `exp == 0` (recall `0^0` is `1 % m` in modular exponentiation)? Can base `b` be negative?
*   **Prime Guarantee for Inverse:** Does `GetModInverse` assume `prime` is prime and `val` is not divisible by `prime`? If `val % prime == 0`, no modular inverse exists!
*   **Sieve Limit:** Can `limit` be `0`, `1`, or negative?

### 2. Intuition, Physical Analogy & Pattern Pivot
**Physical Analogy (Clock Arithmetic & Doubling Strides):** Think of modulo math like a 12-hour clock—no matter how many hours pass, the hand wraps back around into `0..11`. Now suppose you need to compute `3^13 mod 7`. Doing `3 * 3 * 3...` thirteen times is like walking around the clock one tiny step at a time. **Binary Exponentiation (`ModPow`)** instead doubles your stride length (`b = b * b mod m`) at every step, only adding a stride to your answer when that bit of the exponent is `1`. Meanwhile, the **Sieve of Eratosthenes** works like a classroom number chart: whenever you find an unmarked prime `p`, you walk across the chart crossing out its multiples starting at `p * p`, because smaller multiples like `2 * p` or `3 * p` were already crossed out by earlier primes.

**From Naive Baseline to Optimal Pattern:** A naive solution multiplies `b` by itself `e` times (`O(e)` time), or tests every number up to `limit` for primality by trial division (`O(N * sqrt(N))` time). When `e = 10^9`, that linear loop becomes an immediate timeout—and computing `b^e` before taking `% m` overflows 64-bit integers almost instantly. The optimal pivot squares the base and halves the exponent on each iteration (`O(log e)` time) while applying `% m` after every multiplication, and uses a boolean Sieve array (`O(N log log N)` time) to precompute all primes up to `limit` in a single sweep.

> 🗣️ **What to Say Out Loud:** *"Since the exponent can be huge, a linear loop will time out and un-modulo'd powers will overflow 64-bit integers. I'll use binary exponentiation to compute `(b^e) % m` in `O(log e)` time, taking the modulo on every intermediate product—and for prime generation up to `limit`, I'll use the Sieve of Eratosthenes starting each inner sweep at `p * p`."*

### 3. State Mechanics & Dry-Runs

#### ModPow Binary Exponentiation Trace
Calculate `3^13 mod 7` (`13` in binary is `1101`):

| Step | `Exp` | Parity | Action on `Res` | `Base` Update (`(Base * Base) % 7`) | Next `Exp` (`Exp >> 1`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `13` | Odd | `Res = (1 * 3) % 7 = 3` | `(3 * 3) % 7 = 2` | `6` |
| 2 | `6` | Even | `Res = 3` (unchanged) | `(2 * 2) % 7 = 4` | `3` |
| 3 | `3` | Odd | `Res = (3 * 4) % 7 = 5` | `(4 * 4) % 7 = 2` | `1` |
| 4 | `1` | Odd | `Res = (5 * 2) % 7 = 3` | `(2 * 2) % 7 = 4` | `0` (Done) |

Result: `3`

#### 🧪 Concrete Edge-Case Dry Run
*   **`exp = 0` (`ModPow(5, 0, 7)`):** Loop doesn't run; returns `1 % 7 = 1`.
*   **`m = 1` (`ModPow(5, 10, 1)`):** Guard immediately returns `0` (since every integer `% 1 == 0`).
*   **`limit = 0` or `limit = 1` in `Sieve`:** Guards check `limit >= 0` and `limit >= 1` before setting `isPrime[0] = false` and `isPrime[1] = false`, preventing `IndexOutOfRangeException` / `IndexError`.

### 4. Complexity Deconstruction
*   **Modular Exponentiation (`ModPow` / `mod_pow`) & Modular Inverse (`GetModInverse` / `get_mod_inverse`):**
    *   **Time Complexity:** `O(log e)` for `ModPow` (`O(log prime)` for `GetModInverse`).
    *   **Auxiliary Space:** `O(1)` — iterative bit-shifting uses constant memory.
    *   **Output Space:** `O(1)` — returns a single `long` / `int`.
*   **Sieve of Eratosthenes (`Sieve` / `sieve`):**
    *   **Time Complexity:** `O(N log log N)` where `N = limit`.
    *   **Auxiliary Space:** `O(1)` beyond the output array.
    *   **Output Space:** `O(N)` — boolean array/list of length `limit + 1`.

### 5. Implementations (C# & Python)

```csharp
// C# - Logarithmic Exponentiation, Modular Inverse & Sieve of Eratosthenes
using System;

public static class NumberTheoryBasics
{
    public static long ModPow(long b, long e, long m)
    {
        if (m <= 0) throw new ArgumentOutOfRangeException(nameof(m), "Modulus must be positive.");
        if (e < 0) throw new ArgumentOutOfRangeException(nameof(e), "Exponent must be non-negative.");
        // Anything modulo 1 is always 0, including when e == 0.
        if (m == 1) return 0;

        long res = 1;
        // Normalize negative bases into [0, m - 1] since C# '%' preserves the dividend's sign.
        b = ((b % m) + m) % m;

        while (e > 0)
        {
            // If the lowest bit of e is 1, multiply the current power of b into res.
            if ((e & 1) == 1)
            {
                res = (res * b) % m;
            }
            // Square the base and shift e right to process the next binary bit.
            b = (b * b) % m;
            e >>= 1;
        }
        return res;
    }

    public static long GetModInverse(long val, long prime)
    {
        if (prime < 2) throw new ArgumentOutOfRangeException(nameof(prime), "Modulus must be a prime >= 2.");
        long normalized = ((val % prime) + prime) % prime;
        if (normalized == 0)
        {
            throw new ArgumentException("Modular inverse does not exist when value is divisible by prime.");
        }

        // Fermat's Little Theorem: for prime p and gcd(val, p) == 1, val^(p - 2) === val^(-1) (mod p).
        return ModPow(normalized, prime - 2, prime);
    }

    public static bool[] Sieve(int limit)
    {
        // Guard against negative limits so we never allocate a negative-sized array.
        if (limit < 0) return Array.Empty<bool>();

        bool[] isPrime = new bool[limit + 1];
        Array.Fill(isPrime, true);

        // Guard indices 0 and 1 separately so limit == 0 never throws IndexOutOfRangeException.
        isPrime[0] = false;
        if (limit >= 1) isPrime[1] = false;

        for (int p = 2; (long)p * p <= limit; p++)
        {
            if (isPrime[p])
            {
                // Start at p * p because every smaller multiple (2p, 3p, ..., (p-1)p)
                // was already crossed out by a smaller prime factor.
                for (int m = p * p; m <= limit; m += p)
                {
                    isPrime[m] = false;
                }
            }
        }
        return isPrime;
    }
}
```

```python
# Python - Logarithmic Exponentiation, Modular Inverse & Sieve of Eratosthenes
def mod_pow(b: int, e: int, m: int) -> int:
    if m <= 0:
        raise ValueError("Modulus must be positive.")
    if e < 0:
        raise ValueError("Exponent must be non-negative.")
    # Any value modulo 1 is 0.
    if m == 1:
        return 0

    res = 1
    b %= m  # Reduces base into [0, m - 1] before squaring.

    while e > 0:
        # When the current exponent bit is odd, fold the current base power into res.
        if e & 1:
            res = (res * b) % m
        # Square the base for the next bit position and halve the exponent.
        b = (b * b) % m
        e >>= 1

    return res


def get_mod_inverse(val: int, prime: int) -> int:
    if prime < 2:
        raise ValueError("Modulus must be a prime >= 2.")
    if val % prime == 0:
        raise ValueError("Modular inverse does not exist when value is divisible by prime.")

    # Fermat's Little Theorem: val^(prime - 2) === val^(-1) (mod prime).
    return mod_pow(val, prime - 2, prime)


def sieve(limit: int) -> list[bool]:
    # Guard against negative limits so we return a clean empty list.
    if limit < 0:
        return []

    is_prime = [True] * (limit + 1)
    # Guard indices 0 and 1 so limit == 0 never raises IndexError.
    is_prime[0] = False
    if limit >= 1:
        is_prime[1] = False

    for p in range(2, int(limit ** 0.5) + 1):
        if is_prime[p]:
            # Start marking at p * p because smaller multiples (k * p with k < p)
            # were already eliminated by earlier primes.
            for m in range(p * p, limit + 1, p):
                is_prime[m] = False

    return is_prime
```

---

## 🧵 Day 4: Advanced Preprocessed Strings, KMP Matching, Tries & Radix Sorting

### 1. Clarify Inputs, Boundaries & Contracts
Before building string matchers or prefix trees, verify these three behavioral contracts:
*   **Empty Pattern / Empty Text:** What should `KMP Match` return when `pat` is empty (`""`) or longer than `txt`? Returning an empty list (or handling it explicitly before indexing `pat[0]`) prevents `IndexOutOfRangeException`.
*   **Overlapping Matches:** Should `"AA"` in `"AAA"` return `[0, 1]` (overlapping) or `[0]` (non-overlapping)? Standard KMP with `p = lps[p - 1]` returns all overlapping start indices `[0, 1]`.
*   **Alphabet Size:** Is the Trie storing lowercase English letters `'a'..'z'`, or arbitrary Unicode characters? Using a `Dictionary<char, TrieNode>` / `dict` supports any alphabet cleanly.

### 2. Intuition, Physical Analogy & Pattern Pivot
**Physical Analogy (Smart Bookmark & Dictionary Thumb Tabs):** Imagine scanning a long book (`txt`) for a secret phrase (`pat`). When you get 4 letters into `"ABABC"` and hit a mismatch on the 5th letter, a naive reader flips back to where they started and re-reads from scratch. **KMP** acts like a smart bookmark: because you already know the last 2 letters you read were `"AB"`, you slide your bookmark straight to index `2` of `"ABABC"` without ever moving your eyes backward in the book. Meanwhile, a **Trie** works like the thumb-index tabs on a physical dictionary, where words that start with `"ca"` (`"cat"`, `"car"`) share the exact same hallway from the root before branching at `'t'` and `'r'`.

**From Naive Baseline to Optimal Pattern:** A naive substring matcher slides `pat` across `txt` one character at a time and compares up to `M` characters at each of the `N` positions (`O(N * M)`), while naive prefix queries scan all `W` dictionary words (`O(W * L)` per query). The core bottleneck is repeatedly re-comparing characters in `txt` that we already matched on a failed attempt, such as `"AAAA...B"` against `"AAAA...C"`. The pattern pivot precompiles `pat` into an **LPS (Longest Proper Prefix-Suffix) fallback table** so `txt` is scanned strictly forward in `O(N + M)` total time, and stores word dictionaries in a **Prefix Trie** so `StartsWith` runs in `O(L)` time independent of dictionary size.

> 🗣️ **What to Say Out Loud:** *"A brute-force substring search degrades to `O(N * M)` on repetitive text because it backtracks on every mismatch. I'll precompute an `lps` fallback table in `O(M)` time so the text pointer never moves backward, guaranteeing `O(N + M)` total matching time—and for multi-word prefix queries, I'll use a Trie so lookup time depends only on prefix length `L`."*

### 3. State Mechanics & Dry-Runs

#### Prefix Trie Topology
Storing `"cat"`, `"car"`, and `"dog"` merges shared prefixes (`"ca"`) into a single root-to-branch path:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 14}}}%%
flowchart TD
    Root["🌳 Root"] --> C["c"]
    Root --> D["d"]
    C --> CA["a"]
    CA --> CAT["✅ t (cat)"]
    CA --> CAR["✅ r (car)"]
    D --> DO["o"]
    DO --> DOG["✅ g (dog)"]

    style Root fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style C fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style CA fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style D fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style DO fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style CAT fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style CAR fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style DOG fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

#### LPS Table Trace
Constructing the Longest Proper Prefix-Suffix (`lps`) table for pattern `"A B A B C"`:

| Step | `i` | `len` | Comparison | Action | `lps[i]` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `0` | `0` | Base case | Single character has no proper prefix | `0` |
| 2 | `1` | `0` | `'B' != 'A'` | Mismatch at `len == 0`; advance `i` | `0` |
| 3 | `2` | `0` | `'A' == 'A'` | Match; increment `len` to `1` | `1` |
| 4 | `3` | `1` | `'B' == 'B'` | Match; increment `len` to `2` | `2` |
| 5 | `4` | `2` | `'C' != 'B'` | Fallback `len = lps[1] = 0`, then `'C' != 'A'` | `0` |

Result Table: `[0, 0, 1, 2, 0]`

#### 🧪 Concrete Edge-Case Dry Run
*   **Empty Pattern (`pat = ""`) in `KMP`:** Guard returns `[]` immediately instead of crashing on `pat[0]`.
*   **No Match (`txt = "ABCDEF"`, `pat = "XYZ"`):** `p` stays `0`, `t` walks `0 -> 6`, returns `[]`.
*   **Overlapping Match (`txt = "AAAA"`, `pat = "AA"`):** `lps = [0, 1]`. First match at `t = 2` records `0`, sets `p = lps[1] = 1`. Next `t = 2` matches `pat[1]`, records `1`, sets `p = 1`. Next `t = 3` matches `pat[1]`, records `2`. Returns `[0, 1, 2]`.

### 4. Complexity Deconstruction
*   **KMP Pattern Matcher (`KmpScanner.Match` / `kmp_match`):**
    *   **Time Complexity:** `O(N + M)` where `N = txt.Length` and `M = pat.Length` (`O(M)` to build `lps`, `O(N)` to scan `txt`).
    *   **Auxiliary Space:** `O(M)` — stores the `lps` table of size `M`.
    *   **Output Space:** `O(K)` — stores the `K` matching start indices (at most `N`).
*   **Prefix Trie (`Trie.Insert` / `Search` / `StartsWith`):**
    *   **Time Complexity:** `O(L)` per operation, where `L` is the length of the word or prefix.
    *   **Auxiliary Space:** `O(1)` per query; `O(TotalCharacters)` across all inserted words for the Trie structure itself.
    *   **Output Space:** `O(1)` — returns a boolean.

### 5. Implementations (C# & Python)

```csharp
// C# - KMP Substring Matcher & Prefix Trie
using System;
using System.Collections.Generic;

public static class KmpScanner
{
    public static List<int> Match(string txt, string pat)
    {
        var matchIndexes = new List<int>();
        // Guard against null or empty inputs so pat[p] never throws IndexOutOfRangeException.
        if (string.IsNullOrEmpty(txt) || string.IsNullOrEmpty(pat) || pat.Length > txt.Length)
        {
            return matchIndexes;
        }

        int[] lps = BuildLps(pat);
        int t = 0, p = 0;

        while (t < txt.Length)
        {
            if (txt[t] == pat[p])
            {
                t++;
                p++;
                if (p == pat.Length)
                {
                    matchIndexes.Add(t - p);
                    // Slide pattern using lps[p - 1] so overlapping matches are caught without rewinding t.
                    p = lps[p - 1];
                }
            }
            else
            {
                // Instead of rewinding txt pointer t, jump p back to the longest prefix
                // that still matches the suffix of txt we just read.
                if (p > 0) p = lps[p - 1];
                else t++;
            }
        }
        return matchIndexes;
    }

    private static int[] BuildLps(string pat)
    {
        int[] lps = new int[pat.Length];
        int len = 0, i = 1;

        while (i < pat.Length)
        {
            if (pat[i] == pat[len])
            {
                len++;
                lps[i] = len;
                i++;
            }
            else
            {
                // Fall back to the previous longest prefix-suffix before giving up on a match at i.
                if (len > 0) len = lps[len - 1];
                else
                {
                    lps[i] = 0;
                    i++;
                }
            }
        }
        return lps;
    }
}

public class TrieNode
{
    public Dictionary<char, TrieNode> Children { get; } = new();
    public bool IsWord { get; set; }
}

public class Trie
{
    private readonly TrieNode _root = new();

    public void Insert(string word)
    {
        if (word == null) throw new ArgumentNullException(nameof(word));
        TrieNode current = _root;
        foreach (char ch in word)
        {
            // Reuse existing prefix branch if present, or open a new child node.
            if (!current.Children.TryGetValue(ch, out TrieNode? next))
            {
                next = new TrieNode();
                current.Children[ch] = next;
            }
            current = next;
        }
        // Mark the terminal node so "car" is distinguishable from prefix "ca".
        current.IsWord = true;
    }

    public bool Search(string word)
    {
        TrieNode? node = Traverse(word);
        return node != null && node.IsWord;
    }

    public bool StartsWith(string prefix)
    {
        return Traverse(prefix) != null;
    }

    private TrieNode? Traverse(string text)
    {
        if (text == null) return null;
        TrieNode current = _root;
        foreach (char ch in text)
        {
            if (!current.Children.TryGetValue(ch, out TrieNode? next))
            {
                return null;
            }
            current = next;
        }
        return current;
    }
}
```

```python
# Python - KMP Substring Matcher & Prefix Trie
def build_lps(pat: str) -> list[int]:
    lps = [0] * len(pat)
    length = 0
    i = 1

    while i < len(pat):
        if pat[i] == pat[length]:
            length += 1
            lps[i] = length
            i += 1
        else:
            # Shrink candidate prefix length via the already-computed lps table.
            if length > 0:
                length = lps[length - 1]
            else:
                lps[i] = 0
                i += 1
    return lps


def kmp_match(txt: str, pat: str) -> list[int]:
    # Guard against empty pattern or pattern longer than text to avoid IndexError on pat[0].
    if not txt or not pat or len(pat) > len(txt):
        return []

    lps = build_lps(pat)
    match_indexes: list[int] = []
    t = p = 0

    while t < len(txt):
        if txt[t] == pat[p]:
            t += 1
            p += 1
            if p == len(pat):
                match_indexes.append(t - p)
                # Fall back using lps[p - 1] so we catch overlapping occurrences without rewinding t.
                p = lps[p - 1]
        else:
            # Avoid re-scanning txt: reuse the longest matching prefix of pat via lps[p - 1].
            if p > 0:
                p = lps[p - 1]
            else:
                t += 1

    return match_indexes


class TrieNode:
    def __init__(self) -> None:
        self.children: dict[str, TrieNode] = {}
        self.is_word: bool = False


class Trie:
    def __init__(self) -> None:
        self.root = TrieNode()

    def insert(self, word: str) -> None:
        current = self.root
        for ch in word:
            # Share the existing path for common prefixes; allocate only when branching.
            if ch not in current.children:
                current.children[ch] = TrieNode()
            current = current.children[ch]
        # Flag end-of-word so prefix-only paths aren't mistaken for full words.
        current.is_word = True

    def search(self, word: str) -> bool:
        node = self._traverse(word)
        return node is not None and node.is_word

    def starts_with(self, prefix: str) -> bool:
        return self._traverse(prefix) is not None

    def _traverse(self, text: str) -> TrieNode | None:
        current = self.root
        for ch in text:
            if ch not in current.children:
                return None
            current = current.children[ch]
        return current
```

---

## 🪐 Day 5: Advanced Number Theory, Euler's Totient & Chinese Remainder Theorem

### 1. Clarify Inputs, Boundaries & Contracts
When working with Totient or Chinese Remainder Theorem (CRT) problems, confirm these mathematical preconditions upfront:
*   **Positive Input for Totient:** Is `n >= 1`? By definition, `phi(1) = 1`, and `n <= 0` is invalid.
*   **Coprime Moduli for CRT:** Are the moduli `m[i]` guaranteed to be pairwise coprime (`gcd(m[i], m[j]) == 1`)? Standard CRT requires coprime bases so the modular inverse of `totalM / m[i]` modulo `m[i]` exists!
*   **Overflow Risk:** In C#, `totalM` and `val * m_i * inv` can exceed 64-bit `long` if `totalM` is near `10^18`. Clarify the maximum product of moduli.

### 2. Intuition, Physical Analogy & Pattern Pivot
**Physical Analogy (Circular Tracks & Synchronized Traffic Lights):** For **Euler's Totient `phi(N)`**, imagine a circular running track with `N` posts. If you take strides of size `k`, you will visit every single post only when `gcd(k, N) == 1`. Totient simply counts how many stride sizes `k` in `1..N` are coprime to `N`; instead of testing every `k` one by one, you start with `N` and peel off the fraction `1 / p` for each distinct prime factor `p`. For the **Chinese Remainder Theorem (CRT)**, imagine two traffic lights on different timers—one resets every 3 minutes, the other every 5 minutes—and you want to know the exact minute when light A is at minute 2 and light B is at minute 3. CRT builds a "channel selector" for each light that equals `1` on its own timer and `0` on every other timer, then adds them up modulo `3 * 5 = 15`.

**From Naive Baseline to Optimal Pattern:** A naive baseline computes `phi(N)` by looping `k` from `1` to `N` and calling `gcd(k, N)` (`O(N log N)`), and solves CRT by starting at `x = a[0]` and repeatedly adding `m[0]` until all congruences match (`O(totalM)`). When `N = 10^9` or `totalM = 10^12`, linear scanning takes billions of iterations and times out. The optimal pivot factors `N` in `O(sqrt(N))` using Euler's product formula (`result -= result / p` in pure integer arithmetic), and solves CRT directly in `O(K log M)` using the **Extended Euclidean Algorithm** to compute each channel's modular inverse.

> 🗣️ **What to Say Out Loud:** *"Checking `gcd(k, N)` for every `k` up to `N` is `O(N log N)`, which times out for `N = 10^9`. Instead, I'll factor `N` up to `sqrt(N)` and apply Euler's product formula `result -= result / p` in integer math. For CRT, I'll use Extended GCD to invert each partial product `M_i = totalM / m_i` modulo `m_i`, normalizing any negative Bézout coefficient into `[0, m_i - 1]`."*

### 3. State Mechanics & Dry-Runs

#### CRT Equation Reconstruction
Solve the system `x === 2 (mod 3)` and `x === 3 (mod 5)` with coprime moduli `{3, 5}`:

1. **Compute Total Modulus:** `totalM = 3 * 5 = 15`.
2. **Compute Partial Products:** `M1 = 15 / 3 = 5` and `M2 = 15 / 5 = 3`.
3. **Find Modular Inverses:**
   - `5 * y1 === 1 (mod 3)` -> `2 * y1 === 1 (mod 3)` -> `y1 = 2`.
   - `3 * y2 === 1 (mod 5)` -> `y2 = 2`.
4. **Recombine Terms:** `x = (2 * 5 * 2 + 3 * 3 * 2) % 15 = (20 + 18) % 15 = 38 % 15 = 8`.

#### 🧪 Concrete Edge-Case Dry Run
*   **`n = 1` in `GetTotient`:** Loop `p * p <= 1` doesn't run, `temp > 1` is false, returns `1`.
*   **`n = 12` in `GetTotient`:** Prime factors are `2` and `3`. Start `result = 12`. For `p = 2`: `result = 12 - 6 = 6`, `temp` becomes `3`. Loop ends, `temp = 3 > 1`: `result = 6 - 2 = 4`. Coprimes `{1, 5, 7, 11}` -> count `4`.
*   **Non-Coprime Moduli (`m = [4, 6]`) in `SolveCrt`:** `totalM = 24`, `M1 = 6`, `gcd(6, 4) = 2 != 1`. Guard detects `g != 1` and throws an explicit exception instead of returning a silently corrupted remainder.

### 4. Complexity Deconstruction
*   **Euler's Totient (`GetTotient` / `get_totient`):**
    *   **Time Complexity:** `O(sqrt(N))` — trial division only checks factors up to `sqrt(N)`.
    *   **Auxiliary Space:** `O(1)` — only integer variables.
    *   **Output Space:** `O(1)` — returns a single integer.
*   **Extended GCD & CRT (`ExtendedGcd` + `SolveCrt` / `ext_gcd` + `solve_crt`):**
    *   **Time Complexity:** `O(K * log(max(m)))` where `K` is the number of congruences.
    *   **Auxiliary Space:** `O(log(max(m)))` — recursion stack depth of `ext_gcd`.
    *   **Output Space:** `O(1)` — returns a single integer solution modulo `totalM`.

### 5. Implementations (C# & Python)

```csharp
// C# - Euler's Totient, Extended GCD & Chinese Remainder Theorem
using System;

public static class AdvancedNumberTheory
{
    public static long GetTotient(long n)
    {
        if (n <= 0) throw new ArgumentOutOfRangeException(nameof(n), "Input n must be positive.");

        long result = n;
        long temp = n;

        for (long p = 2; p * p <= temp; p++)
        {
            if (temp % p == 0)
            {
                // Euler's product formula: result *= (1 - 1/p), written as result -= result / p
                // to stay in exact integer arithmetic with zero floating-point rounding.
                result -= result / p;
                // Strip all powers of p so this prime factor is counted only once.
                while (temp % p == 0)
                {
                    temp /= p;
                }
            }
        }

        // If temp > 1 remains after trial division, temp itself is a prime factor > sqrt(n).
        if (temp > 1)
        {
            result -= result / temp;
        }

        return result;
    }

    public static (long Gcd, long X, long Y) ExtendedGcd(long a, long b)
    {
        if (b == 0) return (a, 1, 0);
        var (g, x1, y1) = ExtendedGcd(b, a % b);
        // Back-substitute Bezout coefficients: a*x + b*y = gcd(a, b).
        return (g, y1, x1 - (a / b) * y1);
    }

    public static long SolveCrt(long[] remainders, long[] moduli)
    {
        if (remainders == null || moduli == null || remainders.Length != moduli.Length || moduli.Length == 0)
        {
            throw new ArgumentException("Remainders and moduli must be non-empty arrays of equal length.");
        }

        long totalM = 1;
        foreach (long mBase in moduli)
        {
            if (mBase <= 0) throw new ArgumentOutOfRangeException(nameof(moduli), "All moduli must be positive.");
            totalM *= mBase;
        }

        long result = 0;
        for (int i = 0; i < moduli.Length; i++)
        {
            long mBase = moduli[i];
            long mI = totalM / mBase;
            var (g, x, _) = ExtendedGcd(mI, mBase);

            // Standard CRT requires pairwise coprime moduli so mI has a unique inverse mod mBase.
            if (g != 1)
            {
                throw new ArgumentException("Moduli must be pairwise coprime for standard CRT.");
            }

            // Bezout coefficient x can be negative; ((x % mBase) + mBase) % mBase normalizes it into [0, mBase - 1].
            long inv = ((x % mBase) + mBase) % mBase;
            long normalizedRem = ((remainders[i] % mBase) + mBase) % mBase;

            result = (result + normalizedRem * mI % totalM * inv % totalM) % totalM;
        }

        return result;
    }
}
```

```python
# Python - Euler's Totient, Extended GCD & Chinese Remainder Theorem
def get_totient(n: int) -> int:
    if n <= 0:
        raise ValueError("Input n must be positive.")

    result = n
    temp = n
    p = 2

    while p * p <= temp:
        if temp % p == 0:
            # Apply Euler's product term (1 - 1/p) in exact integer math.
            result -= result // p
            # Divide out all powers of p so each distinct prime factor is applied once.
            while temp % p == 0:
                temp //= p
        p += 1

    # Any remaining temp > 1 is a single prime factor larger than sqrt(n).
    if temp > 1:
        result -= result // temp

    return result


def ext_gcd(a: int, b: int) -> tuple[int, int, int]:
    if b == 0:
        return a, 1, 0
    g, x1, y1 = ext_gcd(b, a % b)
    # Reconstruct Bezout coefficients (x, y) such that a*x + b*y == g.
    return g, y1, x1 - (a // b) * y1


def solve_crt(a: list[int], m: list[int]) -> int:
    if not a or not m or len(a) != len(m):
        raise ValueError("Remainders and moduli must be non-empty lists of equal length.")

    total_m = 1
    for base in m:
        if base <= 0:
            raise ValueError("All moduli must be positive.")
        total_m *= base

    result = 0
    for val, base in zip(a, m):
        m_i = total_m // base
        g, x, _ = ext_gcd(m_i, base)

        # Standard CRT requires pairwise coprime bases so gcd(m_i, base) == 1.
        if g != 1:
            raise ValueError("Moduli must be pairwise coprime for standard CRT.")

        # Normalize negative Bezout coefficient x into [0, base - 1].
        inv = (x % base + base) % base
        result = (result + (val % base) * m_i * inv) % total_m

    return result
```

---

## 🔁 Week 14 Multi-Domain Integration & Complex Synthesis

In real FAANG interviews, hard problems rarely test a single Week 14 technique in isolation. Instead, they expect you to combine compact state representations, upfront precomputation, and space-saving data structures to hit strict latency and memory budgets:
1.  **Bitmask Matrix States:** For small grids (`N <= 25`), store visited state information as single integer bitmasks. This avoids large heap allocations inside recursive search loops.
2.  **Sieve Precomputation:** Precompute primes once at startup using a sieve to speed up subsequent primality checks to `O(1)` time.
3.  **Compressed Path Tries:** Reduce the memory footprint of large-scale character dictionaries by merging adjacent nodes with single children into compressed paths.

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
