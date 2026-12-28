# 23. Bit Manipulation Traversal Mastery Guide

---

## Summary Table

| Level | Mental Model | State / Pointer | Drill Problems |
|-------|-------------|-----------------|----------------|
| **L1** Single-Bit Ops | XOR pair cancellation, borrowing to clear the lowest set bit | Single integer accumulator or bit-test | LC 136, LC 231, LC 191 |
| **L2** Bit Masking & Counting | Mask as subset switchboard, Brian Kernighan counting | Bitmask `mask` in `[0, 2^n - 1]`, popcount DP state | LC 338, LC 461, LC 78 |
| **L3** Bitwise DP & Advanced | Bit-by-bit greedy construction, common binary prefix | Common-prefix shift, prefix hash set, bit-contribution math | LC 201, LC 421, LC 1863 |

---

## Pattern Selection Decision Tree

When you see a bit manipulation problem in an interview, use this quick decision tree to pick the right mental model before writing a single line of code:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start["🔍 Bit Manipulation Problem"] --> Q1{"Pairs cancel or<br/>single-bit check?"}
    Q1 -->|"Yes"| L1["⚡ L1: XOR / n & (n - 1)<br/>LC 136, 231, 191"]
    Q1 -->|"No"| Q2{"Enumerate subsets or<br/>count bits 0..n?"}
    Q2 -->|"Yes"| L2["🎭 L2: Bitmask / DP<br/>LC 78, 338, 461"]
    Q2 -->|"No"| L3["🎯 L3: Bit-by-Bit Greedy<br/>or Common Prefix<br/>LC 201, 421, 1863"]

    style Start fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Q1 fill:#fff8e1,stroke:#f57f17,color:#e65100
    style Q2 fill:#fff8e1,stroke:#f57f17,color:#e65100
    style L1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style L2 fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style L3 fill:#fce4ec,stroke:#c2185b,color:#880e4f
```

---

## Prerequisite Bit Facts (Quick Reference)

Think of an integer in binary as a row of light switches numbered from right (`0`) to left (`31`). Each operation below flips, reads, or clears those switches in `O(1)` CPU cycles.

| Operation | Expression | What It Does |
|-----------|-----------|--------------|
| Check bit `k` | `(n >> k) & 1` | Slides bit `k` to the rightmost spot and reads `0` or `1` |
| Set bit `k` | `n \| (1 << k)` | Forces switch `k` ON (`1`), leaving other switches untouched |
| Clear bit `k` | `n & ~(1 << k)` | Forces switch `k` OFF (`0`), leaving other switches untouched |
| Toggle bit `k` | `n ^ (1 << k)` | Flips switch `k` (`0 -> 1` or `1 -> 0`) |
| Lowest set bit | `n & (-n)` | Isolates only the rightmost `1`-bit |
| Clear lowest set bit | `n & (n - 1)` | Turns OFF the rightmost `1`-bit |
| All 1s mask (`k` bits) | `(1 << k) - 1` | Creates `k` consecutive ones: `0...0111...1` |
| Two's complement | `-n == ~n + 1` | How signed integers represent negative numbers |

---

# Level 1 — Single-Bit Operations

## Mental Model & Physical Analogies

Before looking at any formulas, let us ground the two core ideas of Level 1 in everyday objects:

1. **XOR Cancellation (Pairing Socks / Light Switches):**
   Imagine pulling socks out of the dryer and tossing them onto a pile. Whenever you pull a sock that matches one already on the pile, the pair cancels out and disappears. XOR (`^`) behaves the exact same way on numbers: `a ^ a = 0` (a matching pair vanishes) and `a ^ 0 = a` (an unpaired value survives unchanged). Better yet, order does not matter because XOR is both commutative and associative (`a ^ b ^ a = b`).

2. **Clearing the Lowest Set Bit (`n & (n - 1)` — Borrowing in Subtraction):**
   Why does `n & (n - 1)` always turn off the rightmost `1`-bit? Think about how subtraction works by hand when you subtract `1` from a binary number that ends in zeros.
   - Suppose `n = 12`, which is `1100` in binary.
   - To subtract `1` (`1100 - 1`), the rightmost `0` has nothing to give, so you **borrow** from the left until you hit the rightmost `1`-bit (at position 2).
   - That rightmost `1` drops to `0`, and every trailing `0` to its right flips to `1` — giving `1011` (`11`).
   - Crucially, every bit to the *left* of that borrowed `1` stays completely untouched!
   - Now compare `n` (`1100`) and `n - 1` (`1011`) with bitwise AND (`&`):
     - Left of the rightmost `1`: identical bits (`1 & 1 = 1`).
     - At and right of the rightmost `1`: `100` and `011` are exact opposites, so `100 & 011 = 000`.
   - Result: `1100 & 1011 = 1000` (`8`). The rightmost `1`-bit is cleanly erased!
   - And if `n > 0` is a **power of two**, it has *only one* `1`-bit in its entire binary representation. Erasing that single `1`-bit leaves `0` — which is why `n > 0 and (n & (n - 1)) == 0` is true *only* when `n` is a power of two.

### State Definition

| Symbol | Meaning |
|--------|---------|
| `acc` | Running XOR accumulator — after processing `nums[0..i]`, `acc` holds the XOR of all elements seen so far |
| `n` | The integer under test for bit-property queries |

---

## Problem 1.1 — Single Number (LC 136)

> **Problem:** Given a non-empty integer array `nums` where every element appears twice except for one, find that single unpaired element in linear time and constant extra space.

### 1. Clarify Inputs, Boundaries & Contracts
- **Bounds:** `1 <= nums.length <= 3 * 10^4`, values can be negative (`-3 * 10^4 <= nums[i] <= 3 * 10^4`).
- **Contract:** Every value appears *exactly* twice except one value that appears *once*.
- **Edge Cases:** Single-element array (`[42]`), negative numbers (`[-1, -1, -2]`), zero included (`[0, 5, 5]`).

### 2. Naive Baseline -> Bottleneck -> Pattern Pivot
- **Naive Baseline:** Sort the array and scan adjacent pairs (`O(N log N)` time, `O(1)` or `O(N)` space depending on sort), or count frequencies in a hash map (`O(N)` time, `O(N)` auxiliary space).
- **Computational Bottleneck:** A hash map spends `O(N)` extra memory just to remember which numbers we have seen an even vs. odd number of times.
- **Pattern Pivot:** Use our XOR sock-pairing rule (`a ^ a = 0`). XOR-ing every element into a single integer `acc` cancels all pairs on the fly in `O(1)` auxiliary space.

> [!TIP]
> **What to Say Out Loud:** "A hash set gives `O(N)` time but costs `O(N)` space. Since every duplicate appears an even number of times and XOR is self-canceling (`a ^ a = 0`), I can XOR all elements into one accumulator in `O(N)` time and `O(1)` space."

### 3. Visual Trace
`nums = [4, 1, 2, 1, 2]`

| Step | Element | `acc` (binary) | `acc` (decimal) | Why |
|------|---------|---------------|-----------------|-----|
| Init | — | `000` | `0` | Start at XOR identity `0` |
| 0 | `4` | `100` | `4` | `0 ^ 4 = 4` |
| 1 | `1` | `101` | `5` | `4 ^ 1 = 5` |
| 2 | `2` | `111` | `7` | `5 ^ 2 = 7` |
| 3 | `1` | `110` | `6` | `7 ^ 1 = 6` — the `1`-pair cancels |
| 4 | `2` | `100` | `4` | `6 ^ 2 = 4` — the `2`-pair cancels |

### 4. Complexity
- **Time Complexity:** `O(N)` — single pass over `nums`.
- **Auxiliary Space:** `O(1)` — only one integer `acc`.
- **Output Space:** `O(1)` — returns a single integer.

### 5. Idiomatic Code (Python & C#)

```python
def singleNumber(nums: list[int]) -> int:
    # 1. Initialize accumulator to XOR identity (0)
    acc = 0
    # 2. XOR every element: pairs cancel (a ^ a = 0), unique element survives (a ^ 0 = a)
    for x in nums:
        acc ^= x
    # 3. Only the unpaired element remains
    return acc
```

```csharp
public int SingleNumber(int[] nums)
{
    // 1. Initialize accumulator to XOR identity (0)
    int acc = 0;
    // 2. XOR every element — paired values cancel out (a ^ a = 0)
    foreach (int x in nums)
    {
        acc ^= x;
    }
    // 3. Return the sole survivor
    return acc;
}
```

### 6. Edge-Case Dry Run
- **Single element `[-7]`:** `acc` starts at `0`, `0 ^ -7 = -7`. Returns `-7`.
- **Negative pairs `[-1, -1, 0]`:** `0 ^ -1 = -1`, `-1 ^ -1 = 0`, `0 ^ 0 = 0`. Works identically on two's-complement negatives because XOR operates bit-by-bit.

---

## Problem 1.2 — Power of Two (LC 231)

> **Problem:** Given a 32-bit signed integer `n`, return `true` if it is a power of two (`n == 2^x`), and `false` otherwise.

### 1. Clarify Inputs, Boundaries & Contracts
- **Bounds:** `-2^31 <= n <= 2^31 - 1`.
- **Edge Cases:** `n = 0` (must return `false`), `n = 1` (`2^0 = 1`, must return `true`), negative numbers like `n = -16` or `n = -2^31` (must return `false`).

### 2. Naive Baseline -> Bottleneck -> Pattern Pivot
- **Naive Baseline:** Repeatedly divide `n` by `2` while `n % 2 == 0` and check if you end at `1` (`O(log N)` time, `O(1)` space).
- **Computational Bottleneck:** Looping bit-by-bit or dividing takes up to 31 steps when a single bitwise property can test all bits at once.
- **Pattern Pivot:** A positive power of two has *exactly one* `1`-bit. Using our borrowing rule, `n & (n - 1)` clears the rightmost `1`-bit, so if `n > 0` and `n & (n - 1) == 0`, there was only one `1`-bit to begin with.

> [!TIP]
> **What to Say Out Loud:** "Instead of dividing by 2 in a loop, I'll check `n > 0` first to rule out zero and negatives, then test `(n & (n - 1)) == 0`. Subtracting 1 flips the lowest set bit and all trailing zeros, so AND-ing clears that bit in `O(1)` time."

### 3. Visual Trace
- `n = 8` (`1000`): `n - 1 = 7` (`0111`). `1000 & 0111 = 0000` -> `0`, and `8 > 0` -> **`true`**.
- `n = 6` (`0110`): `n - 1 = 5` (`0101`). `0110 & 0101 = 0100` -> `4 != 0` -> **`false`**.

### 4. Complexity
- **Time Complexity:** `O(1)` — constant number of bitwise and comparison operations.
- **Auxiliary Space:** `O(1)`.
- **Output Space:** `O(1)`.

### 5. Idiomatic Code (Python & C#)

```python
def isPowerOfTwo(n: int) -> bool:
    # 1. Guard: 0 and negative numbers are never powers of two
    #    (Note: 0 & -1 == 0 would falsely pass without n > 0)
    # 2. Clear the only set bit; if nothing remains, n had exactly one 1-bit
    return n > 0 and (n & (n - 1)) == 0
```

```csharp
public bool IsPowerOfTwo(int n)
{
    // 1. Guard: n must be strictly positive (rules out 0 and negatives)
    // 2. Bit trick: exactly one set bit means clearing the lowest set bit yields 0
    return n > 0 && (n & (n - 1)) == 0;
}
```

### 6. Edge-Case Dry Run
- **`n = 0`:** `n > 0` short-circuits to `false` (crucial because `0 & -1 == 0` would otherwise fool the bit check!).
- **`n = 1`:** `1 > 0` is `true`, `1 & 0 == 0` is `true`. Returns `true`.
- **`n = -2147483648` (`int.MinValue`):** `n > 0` short-circuits to `false`, avoiding signed overflow on `n - 1`.

---

## Problem 1.3 — Number of 1 Bits / Hamming Weight (LC 191)

> **Problem:** Given a positive 32-bit integer `n`, return the number of `1`-bits in its binary representation.

### 1. Clarify Inputs, Boundaries & Contracts
- **Bounds:** `1 <= n <= 2^31 - 1` (or full 32-bit unsigned `uint` in C#).
- **Edge Cases:** `n = 0` (0 set bits), `n = 1` (1 set bit), `n = 2^31 - 1` (31 set bits), `n = 2^31` (1 set bit, MSB).

### 2. Naive Baseline -> Bottleneck -> Pattern Pivot
- **Naive Baseline:** Loop through all 32 bit positions (`0` to `31`), shifting right and checking `(n >> i) & 1` (`O(32)` iterations even when `n` only has one `1`-bit).
- **Computational Bottleneck:** Checking every zero bit wastes iterations when `n` is sparse (e.g., `n = 2^30` has thirty `0`s and only one `1`).
- **Pattern Pivot:** Use **Brian Kernighan's trick**: repeatedly execute `n &= n - 1` and increment `count`. Each iteration jumps directly over all trailing zeros and erases the next rightmost `1`-bit.

> [!TIP]
> **What to Say Out Loud:** "Checking all 32 bits works, but with Brian Kernighan's `n &= n - 1`, each loop step deletes the lowest set bit directly. So the loop only runs `k` times, where `k` is the exact number of `1`-bits."

### 3. Visual Trace
`n = 13` (`1101` in binary)

| Step | `n` (binary) | `n - 1` (binary) | `n & (n - 1)` | `count` |
|------|-------------|-----------------|---------------|---------|
| 1 | `1101` | `1100` | `1100` | `1` |
| 2 | `1100` | `1011` | `1000` | `2` |
| 3 | `1000` | `0111` | `0000` | `3` |

Loop stops because `n == 0`. **Result:** `3`.

### 4. Complexity
- **Time Complexity:** `O(K)` where `K` is the number of set bits (`K <= 32`, so `O(1)` for fixed 32-bit integers).
- **Auxiliary Space:** `O(1)`.
- **Output Space:** `O(1)`.

### 5. Idiomatic Code (Python & C#)

```python
def hammingWeight(n: int) -> int:
    # 1. Initialize counter for set bits
    count = 0
    # 2. Repeat until all 1-bits have been cleared
    while n:
        # 3. Clear the rightmost 1-bit using borrowing (Brian Kernighan's trick)
        n &= n - 1
        # 4. Each clear corresponds to one 1-bit found
        count += 1
    return count
```

```csharp
public int HammingWeight(uint n)
{
    // 1. Initialize counter for set bits
    int count = 0;
    // 2. Repeat until all 1-bits have been cleared
    while (n != 0)
    {
        // 3. Clear the rightmost 1-bit (Brian Kernighan's trick)
        n &= n - 1;
        // 4. Increment count for the bit we just cleared
        count++;
    }
    return count;
}
```

### 6. Edge-Case Dry Run
- **`n = 0`:** `while` loop never runs; returns `0`.
- **`n = 1`:** One iteration: `1 & 0 = 0`, `count = 1`; returns `1`.
- **`n = 2147483648` (`0x80000000` in C# `uint`):** Using `uint` ensures `n != 0` and `n - 1` behave cleanly as unsigned 32-bit values; one iteration clears the MSB and returns `1`.

---

### ⚠️ Gotchas & Pitfalls — Level 1

| # | Pitfall | Detail |
|---|---------|--------|
| 1 | **`n = 0` in power of two** | `0 & (0 - 1) = 0` passes the bit test — always guard with `n > 0`. |
| 2 | **Signed vs. unsigned shift** | In C#, `>>` on `int` is arithmetic (sign-extends the sign bit). Use `uint` or `>>>` (C# 11+) when shifting high bits of negative values. Python ints have infinite precision, so mask with `& 0xFFFFFFFF` if simulating 32-bit unsigned behavior. |
| 3 | **Negative numbers in power of two** | `-16` in two's complement has many leading `1`-bits; the `n > 0` guard catches this immediately. |

---

### 🏋️ Drill Problems — Level 1

| # | Problem | Difficulty | Key Trick |
|---|---------|-----------|-----------|
| 1 | [LeetCode 136: Single Number](https://leetcode.com/problems/single-number/) | Easy | XOR accumulator |
| 2 | [LeetCode 231: Power of Two](https://leetcode.com/problems/power-of-two/) | Easy | `n & (n - 1) == 0` |
| 3 | [LeetCode 191: Number of 1 Bits](https://leetcode.com/problems/number-of-1-bits/) | Easy | Brian Kernighan |
| 4 | [LeetCode 190: Reverse Bits](https://leetcode.com/problems/reverse-bits/) | Easy | Bit-by-bit rebuild |
| 5 | [LeetCode 268: Missing Number](https://leetcode.com/problems/missing-number/) | Easy | XOR `[0..n]` with array |
| 6 | [LeetCode 389: Find the Difference](https://leetcode.com/problems/find-the-difference/) | Easy | XOR all chars |

---

# Level 2 — Bit Masking & Counting

## Mental Model & Physical Analogies

In Level 2, we stop looking at one number in isolation and start using bits as **state switches** and **DP subproblems**:

1. **Bitmask as a Subset Switchboard:**
   Imagine packing a backpack with `n` items. Instead of writing a recursive function to decide "take or skip" for each item, line up `n` light switches in a row. Every configuration of those `n` switches is just an integer `mask` from `0` (all switches OFF = empty backpack) to `2^n - 1` (all switches ON = full backpack). If switch `i` is ON (`mask & (1 << i) != 0`), item `i` goes into the subset.

2. **DP on Popcount (`dp[i] = dp[i >> 1] + (i & 1)`):**
   Think of counting the `1`-bits in `i` like reading a binary receipt from right to left. If you tear off the very last digit on the right (`i >> 1`), you are left with a smaller number `i // 2` whose `1`-bit count we already computed earlier in `dp[i >> 1]`. All you have to do is add back `1` if the digit you tore off was a `1` (`i & 1`), or `0` if it was a `0`.

### State Definition

| Symbol | Meaning |
|--------|---------|
| `mask` | Integer in `[0, 2^n - 1]` — bit `i` is `1` when element `i` is included in the subset |
| `dp[i]` | Number of `1`-bits in the binary representation of `i` |

> [!NOTE]
> For recursive DFS generation of subsets and backtracking pruning strategies, see the [Backtracking Mastery Curriculum](../21_backtracking/backtracking_mastery_guide.md#level-1-subsets).

---

## Problem 2.1 — Counting Bits (LC 338)

> **Problem:** Given an integer `n`, return an array `ans` of length `n + 1` such that for each `i` (`0 <= i <= n`), `ans[i]` is the number of `1`-bits in the binary representation of `i`.

### 1. Clarify Inputs, Boundaries & Contracts
- **Bounds:** `0 <= n <= 10^5`.
- **Follow-up Constraint:** Solve in `O(N)` single-pass time without calling built-in popcount functions.
- **Edge Cases:** `n = 0` (returns `[0]`), `n = 1` (returns `[0, 1]`).

### 2. Naive Baseline -> Bottleneck -> Pattern Pivot
- **Naive Baseline:** Run Brian Kernighan's `hammingWeight(i)` for every `i` from `0` to `n` (`O(N log N)` time).
- **Computational Bottleneck:** Counting bits from scratch for each `i` repeats work we already did for `i >> 1` (half of `i`).
- **Pattern Pivot:** Use dynamic programming. Since `i >> 1` is always strictly smaller than `i` (for `i >= 1`), `dp[i >> 1]` is already solved! Just add the dropped rightmost bit `(i & 1)`.

> [!TIP]
> **What to Say Out Loud:** "Instead of counting bits from scratch for every number up to `n`, notice that shifting `i` right by 1 gives `i // 2`, which we already solved. So `dp[i] = dp[i >> 1] + (i & 1)` computes the entire array in one `O(N)` pass."

### 3. Visual Trace

| `i` | `i` (bin) | `i >> 1` | `dp[i >> 1]` | `i & 1` | `dp[i]` |
|-----|----------|----------|--------------|---------|---------|
| `0` | `0000` | — | — | — | **`0`** (base case) |
| `1` | `0001` | `0` | `0` | `1` | **`1`** |
| `2` | `0010` | `1` | `1` | `0` | **`1`** |
| `3` | `0011` | `1` | `1` | `1` | **`2`** |
| `4` | `0100` | `2` | `1` | `0` | **`1`** |
| `5` | `0101` | `2` | `1` | `1` | **`2`** |

### 4. Complexity
- **Time Complexity:** `O(N)` — one `O(1)` transition per index `1..n`.
- **Auxiliary Space:** `O(1)` — no extra data structures beyond the output array.
- **Output Space:** `O(N)` — the returned `dp` array of size `n + 1`.

### 5. Idiomatic Code (Python & C#)

```python
def countBits(n: int) -> list[int]:
    # 1. Base case: dp[0] = 0 (zero has no set bits)
    dp = [0] * (n + 1)
    # 2. Build dp[1..n] using previously solved smaller subproblems
    for i in range(1, n + 1):
        # 3. i >> 1 drops the last bit (already solved); (i & 1) adds it back if it was 1
        dp[i] = dp[i >> 1] + (i & 1)
    return dp
```

```csharp
public int[] CountBits(int n)
{
    // 1. Base case: dp[0] = 0 (zero has no set bits)
    int[] dp = new int[n + 1];
    // 2. Build dp[1..n] using previously solved smaller subproblems
    for (int i = 1; i <= n; i++)
    {
        // 3. i >> 1 drops the last bit; (i & 1) adds back its parity
        dp[i] = dp[i >> 1] + (i & 1);
    }
    return dp;
}
```

### 6. Edge-Case Dry Run
- **`n = 0`:** Allocates `[0]`, loop `1..0` does not run, returns `[0]`.
- **`n = 1`:** Allocates `[0, 0]`, `i = 1` sets `dp[1] = dp[0] + 1 = 1`, returns `[0, 1]`.

---

## Problem 2.2 — Hamming Distance (LC 461)

> **Problem:** Given two non-negative integers `x` and `y`, return the Hamming distance — the number of bit positions where their binary representations differ.

### 1. Clarify Inputs, Boundaries & Contracts
- **Bounds:** `0 <= x, y <= 2^31 - 1`.
- **Edge Cases:** `x == y` (distance `0`), `x = 0, y = 2^31 - 1` (distance `31`).

### 2. Naive Baseline -> Bottleneck -> Pattern Pivot
- **Naive Baseline:** Loop over all 31 bit positions and compare `((x >> i) & 1) != ((y >> i) & 1)` (`O(32)` checks regardless of how close `x` and `y` are).
- **Computational Bottleneck:** Comparing bit-by-bit checks positions where `x` and `y` are already identical.
- **Pattern Pivot:** XOR `x` and `y` first (`xor = x ^ y`). Anywhere `x` and `y` differ, `xor` has a `1`; anywhere they match, `xor` has a `0`. Then count the `1`-bits in `xor` using Brian Kernighan's trick.

> [!TIP]
> **What to Say Out Loud:** "XOR highlights every differing bit position as a `1` and every matching position as a `0`. Once I compute `x ^ y`, the problem reduces to counting the `1`-bits using `xor &= xor - 1`."

### 3. Visual Trace
`x = 1` (`0001`), `y = 4` (`0100`)
- Step 1: `xor = 1 ^ 4 = 0101` (`5`).
- Step 2: `xor &= xor - 1` -> `0101 & 0100 = 0100`, `count = 1`.
- Step 3: `xor &= xor - 1` -> `0100 & 0011 = 0000`, `count = 2`.
- **Result:** `2`.

### 4. Complexity
- **Time Complexity:** `O(K)` where `K` is the number of differing bits (`K <= 32`, so `O(1)` for 32-bit integers).
- **Auxiliary Space:** `O(1)`.
- **Output Space:** `O(1)`.

### 5. Idiomatic Code (Python & C#)

```python
def hammingDistance(x: int, y: int) -> int:
    # 1. XOR marks every differing bit position with a 1
    xor = x ^ y
    count = 0
    # 2. Clear one differing bit per iteration via Brian Kernighan's trick
    while xor:
        xor &= xor - 1
        count += 1
    return count
```

```csharp
public int HammingDistance(int x, int y)
{
    // 1. XOR marks every differing bit position with a 1
    int xor = x ^ y;
    int count = 0;
    // 2. Clear one differing bit per iteration via Brian Kernighan's trick
    while (xor != 0)
    {
        xor &= xor - 1;
        count++;
    }
    return count;
}
```

### 6. Edge-Case Dry Run
- **`x = 7, y = 7`:** `xor = 0`, `while` loop never executes, returns `0`.
- **`x = 0, y = 15` (`1111`):** `xor = 15`, clears 4 bits, returns `4`.

---

## Problem 2.3 — Subsets via Bitmask (LC 78)

> **Problem:** Given an integer array `nums` of unique elements, return all possible subsets (the power set).

### 1. Clarify Inputs, Boundaries & Contracts
- **Bounds:** `0 <= nums.length <= 10` (note: LeetCode constrains `1 <= nums.length <= 10`, and our code handles empty arrays cleanly too), `-10 <= nums[i] <= 10`, all elements unique.
- **Contract:** Return subsets in any order; do not include duplicate subsets.
- **Edge Cases:** Empty array `[]` (returns `[[]]`), single element `[5]` (returns `[[], [5]]`).

### 2. Naive Baseline -> Bottleneck -> Pattern Pivot
- **Naive Baseline:** Backtracking recursion that branches "include vs. skip" at each index (`O(N * 2^N)` time, `O(N)` recursion call stack).
- **Computational Bottleneck:** Recursion introduces call-stack overhead when `n` is small (`n <= 20`).
- **Pattern Pivot:** Map every subset 1-to-1 to an integer `mask` from `0` to `(1 << n) - 1`. Each bit `i` of `mask` acts as a switch telling us whether `nums[i]` belongs in that subset.

> [!TIP]
> **What to Say Out Loud:** "Since `n <= 10`, there are `2^n` subsets, and each subset corresponds uniquely to an `n`-bit integer `mask` in `[0, 2^n - 1]`. I can iterate `mask` from `0` to `(1 << n) - 1` and include `nums[i]` whenever bit `i` is set."

### 3. Visual Trace
`nums = [a, b, c]` -> `n = 3`, masks `000` to `111`.

| `mask` (bin) | `mask` (dec) | Bit 2 (`c`) | Bit 1 (`b`) | Bit 0 (`a`) | Subset |
|-------------|-------------|-------------|-------------|-------------|--------|
| `000` | `0` | ✗ | ✗ | ✗ | `[]` |
| `001` | `1` | ✗ | ✗ | ✓ | `[a]` |
| `010` | `2` | ✗ | ✓ | ✗ | `[b]` |
| `011` | `3` | ✗ | ✓ | ✓ | `[a, b]` |
| `100` | `4` | ✓ | ✗ | ✗ | `[c]` |
| `101` | `5` | ✓ | ✗ | ✓ | `[a, c]` |
| `110` | `6` | ✓ | ✓ | ✗ | `[b, c]` |
| `111` | `7` | ✓ | ✓ | ✓ | `[a, b, c]` |

**Total subsets:** `2^3 = 8`.

### 4. Complexity
- **Time Complexity:** `O(N * 2^N)` — `2^N` masks, checking `N` bits per mask.
- **Auxiliary Space:** `O(1)` (or `O(N)` for the temporary `subset` list before appending, no recursion stack).
- **Output Space:** `O(N * 2^N)` — storing all `2^N` subsets with average length `N / 2`.

### 5. Idiomatic Code (Python & C#)

```python
def subsets(nums: list[int]) -> list[list[int]]:
    n = len(nums)
    result = []
    # 1. Enumerate every bitmask from 0 (empty subset) to 2^n - 1 (full set)
    for mask in range(1 << n):
        subset = []
        # 2. Check each switch i: if bit i is ON, include nums[i]
        for i in range(n):
            if mask & (1 << i):
                subset.append(nums[i])
        result.append(subset)
    return result
```

```csharp
public IList<IList<int>> Subsets(int[] nums)
{
    int n = nums.Length;
    var result = new List<IList<int>>();
    // 1. Enumerate every bitmask from 0 (empty subset) to 2^n - 1 (full set)
    for (int mask = 0; mask < (1 << n); mask++)
    {
        var subset = new List<int>();
        // 2. Check each switch i: if bit i is ON, include nums[i]
        for (int i = 0; i < n; i++)
        {
            if ((mask & (1 << i)) != 0)
            {
                subset.Add(nums[i]);
            }
        }
        result.Add(subset);
    }
    return result;
}
```

### 6. Edge-Case Dry Run
- **Empty array `nums = []`:** `n = 0`, `1 << 0 = 1`. Outer loop runs once for `mask = 0`, inner loop `0..0` does not run, appends `[]`. Returns `[[]]`.
- **Single element `nums = [5]`:** `n = 1`, `mask = 0` adds `[]`, `mask = 1` adds `[5]`. Returns `[[], [5]]`.

---

### ⚠️ Gotchas & Pitfalls — Level 2

| # | Pitfall | Detail |
|---|---------|--------|
| 1 | **`1 << n` overflow in C#** | In C#, `1 << 31` overflows a 32-bit `int`. Use `1L << n` if `n >= 31` (though for subset enumeration `n <= 20` is the practical limit). |
| 2 | **Off-by-one in mask range** | The range is `[0, 2^n - 1]`, i.e., `range(1 << n)`. Writing `range(1, 1 << n)` accidentally skips the empty subset `[]`. |
| 3 | **Counting bits DP base case** | `dp[0] = 0` must be initialized before the loop so `dp[1] = dp[0] + 1` works correctly. |

---

### 🏋️ Drill Problems — Level 2

| # | Problem | Difficulty | Key Trick |
|---|---------|-----------|-----------|
| 1 | [LeetCode 338: Counting Bits](https://leetcode.com/problems/counting-bits/) | Easy | DP: `dp[i] = dp[i >> 1] + (i & 1)` |
| 2 | [LeetCode 461: Hamming Distance](https://leetcode.com/problems/hamming-distance/) | Easy | XOR + Brian Kernighan count |
| 3 | [LeetCode 78: Subsets](https://leetcode.com/problems/subsets/) | Medium | Bitmask enumeration `[0, 2^n - 1]` |
| 4 | [LeetCode 476: Number Complement](https://leetcode.com/problems/number-complement/) | Easy | XOR with all-1s mask of same width |
| 5 | [LeetCode 1009: Complement of Base 10 Integer](https://leetcode.com/problems/complement-of-base-10-integer/) | Easy | Same as LC 476 |
| 6 | [LeetCode 90: Subsets II](https://leetcode.com/problems/subsets-ii/) | Medium | Bitmask + duplicate skip |

---

# Level 3 — Bitwise DP & Advanced

## Mental Model & Physical Analogies

Level 3 tackles problems where you build the answer **one bit at a time** or reason about **how a single bit behaves across many numbers**:

1. **Common Prefix in a Range (Odometer Ticking):**
   Imagine an odometer ticking from `left` to `right`. Any digit (or bit) that changes even once during that journey will pass through both `0` and `1`. When you bitwise-AND every number in `[left, right]`, any position that ever sees a `0` becomes `0` forever. Only the **shared binary prefix** on the far left — the bits that never change between `left` and `right` — survives!

2. **Greedy Bit-by-Bit Construction (Combination Lock):**
   To maximize the XOR of two numbers, build the answer from the highest-value dial (MSB, bit 31) down to the lowest-value dial (LSB, bit 0). At each bit position `k`, greedily *try* to set that bit to `1` (`candidate = (max_xor << 1) | 1`). Using a hash set of all `(num >> k)` prefixes, check if any two prefixes `p` and `q` satisfy `p ^ q == candidate` (equivalently, `p ^ candidate` is in the prefix set). If yes, we lock that `1` in; if no, that bit must be `0`.

3. **Bit-by-Bit Contribution (Pairing Subsets):**
   For problems asking for a sum over all `2^n` subsets, flip your perspective: instead of summing subset by subset, ask *"how many subsets turn on bit `k`?"* Pair every subset that excludes a bit-bearing element with the same subset including it — we derive this exact `2^(n - 1)` proof below.

---

## Problem 3.1 — Bitwise AND of Numbers Range (LC 201)

> **Problem:** Given two integers `left` and `right` (`0 <= left <= right <= 2^31 - 1`), return the bitwise AND of all numbers in the inclusive range `[left, right]`.

### 1. Clarify Inputs, Boundaries & Contracts
- **Bounds:** `0 <= left <= right <= 2^31 - 1`.
- **Edge Cases:** `left == right` (AND of one number is itself), `left = 0` (result is `0`), `left` and `right` with different bit lengths (e.g., `left = 3`, `right = 4` -> no common prefix, result `0`).

### 2. Naive Baseline -> Bottleneck -> Pattern Pivot
- **Naive Baseline:** Loop `i` from `left` to `right` and compute `ans &= i` (`O(right - left)` time).
- **Computational Bottleneck:** When `left = 1` and `right = 2^31 - 1`, the loop runs two billion times and times out (TLE).
- **Pattern Pivot:** Only the common binary prefix of `left` and `right` survives. Shift both `left` and `right` right together until `left == right`, counting the shifts, then shift the common prefix back left.

> [!TIP]
> **What to Say Out Loud:** "Iterating the range takes `O(right - left)`, which TLEs for `2^31`. Because every bit position that flips between `left` and `right` sees a `0` and gets zeroed by AND, the answer is simply their common binary prefix. I'll right-shift both until they match, then left-shift back."

### 3. Visual Trace
`left = 5` (`101`), `right = 7` (`111`)

| Step | `left` (bin) | `right` (bin) | Equal? | Action |
|------|-------------|--------------|--------|--------|
| 0 | `101` | `111` | No | Shift both right, `shifts = 1` |
| 1 | `10` | `11` | No | Shift both right, `shifts = 2` |
| 2 | `1` | `1` | Yes | Stop — common prefix found |

Restore position: `1 << 2 = 4` (`100`).
Verify: `5 & 6 & 7 = 101 & 110 & 111 = 100 = 4`.

### 4. Complexity
- **Time Complexity:** `O(log(right))` — at most 32 shifts for 32-bit integers (`O(1)`).
- **Auxiliary Space:** `O(1)`.
- **Output Space:** `O(1)`.

### 5. Idiomatic Code (Python & C#)

```python
def rangeBitwiseAnd(left: int, right: int) -> int:
    # 1. Track how many differing lower bits we strip from the right
    shifts = 0
    # 2. Shift both endpoints right until only their common prefix remains
    while left != right:
        left >>= 1
        right >>= 1
        shifts += 1
    # 3. Shift the common prefix back to its original bit position
    return left << shifts
```

```csharp
public int RangeBitwiseAnd(int left, int right)
{
    // 1. Track how many differing lower bits we strip from the right
    int shifts = 0;
    // 2. Shift both endpoints right until only their common prefix remains
    while (left != right)
    {
        left >>= 1;
        right >>= 1;
        shifts++;
    }
    // 3. Shift the common prefix back to its original bit position
    return left << shifts;
}
```

### 6. Edge-Case Dry Run
- **`left == right` (e.g., `left = 5, right = 5`):** `while` loop never executes (`shifts = 0`), returns `5 << 0 = 5`.
- **`left = 0, right = 1`:** Shifts once: `left = 0, right = 0, shifts = 1`, returns `0 << 1 = 0`.
- **Different bit widths (`left = 3` (`011`), `right = 4` (`100`)):** Shifts 3 times until both become `0`, returns `0 << 3 = 0`.

---

## Problem 3.2 — Maximum XOR of Two Numbers in an Array (LC 421)

> **Problem:** Given an integer array `nums`, return the maximum result of `nums[i] XOR nums[j]`, where `0 <= i <= j < nums.length`.

### 1. Clarify Inputs, Boundaries & Contracts
- **Bounds:** `1 <= nums.length <= 2 * 10^5`, `0 <= nums[i] <= 2^31 - 1`.
- **Contract:** `i` and `j` can be equal (so for a 1-element array `[x]`, `x ^ x = 0`).
- **Edge Cases:** Single element `[7]` (returns `0`), all identical elements `[5, 5, 5]` (returns `0`), `nums` containing `0`.

### 2. Naive Baseline -> Bottleneck -> Pattern Pivot
- **Naive Baseline:** Check every pair `(i, j)` and take `max(nums[i] ^ nums[j])` (`O(N^2)` time, `O(1)` space).
- **Computational Bottleneck:** `N <= 2 * 10^5` means `N^2` is `4 * 10^10` pairs — guaranteed TLE.
- **Pattern Pivot:** Build `max_xor` greedily from bit `31` down to bit `0`. At bit `k`, we test if `candidate = (max_xor << 1) | 1` is achievable by checking whether any two `num >> k` prefixes XOR to `candidate` (using a hash set in `O(N)` per bit).

> [!TIP]
> **What to Say Out Loud:** "Checking all pairs is `O(N^2)`. Instead, I can build the maximum XOR bit-by-bit from bit 31 down to 0. At each bit, I greedily assume the next bit can be `1`, collect all `(num >> k)` prefixes in a hash set, and test in `O(N)` whether `p ^ candidate` is in the set."

### 3. Visual Trace (Complete 5-Bit Trace)
`nums = [3, 10, 5, 25, 2, 8]`
In 5-bit binary: `3 = 00011`, `10 = 01010`, `5 = 00101`, `25 = 11001`, `2 = 00010`, `8 = 01000`.

Let us trace from MSB (`k = 4`) down to LSB (`k = 0`):

| Bit `k` | `max_xor << 1` | `candidate` (try) | `prefixes = {num >> k}` | Pair check (`p ^ candidate in prefixes?`) | Achievable? | Updated `max_xor` |
|---------|----------------|-------------------|-------------------------|-------------------------------------------|-------------|-------------------|
| `4` | `0` | `1` (`1xxxx`) | `{0, 1}` | `0 ^ 1 = 1` (in set! e.g. `5` and `25`) | **Yes** | `1` (`1xxxx` = `16`) |
| `3` | `10` (`2`) | `11` (`11xxx`) | `{00, 01, 11}` | `00 ^ 11 = 11` (in set! e.g. `5` and `25`) | **Yes** | `11` (`11xxx` = `24`) |
| `2` | `110` (`6`) | `111` (`111xx`) | `{000, 001, 010, 110}` | `001 ^ 111 = 110` (in set! `5` and `25`) | **Yes** | `111` (`111xx` = `28`) |
| `1` | `1110` (`14`) | `1111` (`1111x`) | `{0001, 0010, 0100, 0101, 1100}` | None of `{1110, 1101, 1011, 1010, 0011}` in set | **No** | `1110` (`1110x` = `28`) |
| `0` | `11100` (`28`) | `11101` (`11101`) | `{00011, 01010, 00101, 11001, 00010, 01000}` | None of `{11110, 10111, 11000, 00100, 11111, 10101}` in set | **No** | `11100` (**`28`**) |

**Result:** `28` (achieved by `5 ^ 25 = 00101 ^ 11001 = 11100`).

### 4. Complexity
- **Time Complexity:** `O(32 * N) = O(N)` — 32 bit levels, each scanning `N` elements with `O(1)` hash-set lookups.
- **Auxiliary Space:** `O(N)` — the `prefixes` hash set holds at most `N` elements at a time.
- **Output Space:** `O(1)`.

### 5. Idiomatic Code (Python & C#)

```python
def findMaximumXOR(nums: list[int]) -> int:
    max_xor = 0
    # 1. Build the answer bit-by-bit from MSB (bit 31) down to LSB (bit 0)
    for k in range(31, -1, -1):
        # 2. Shift left first to make room for bit k
        max_xor <<= 1
        # 3. Greedily test whether bit k can be 1
        candidate = max_xor | 1
        # 4. Keep only the top (32 - k) bits of each number
        prefixes = {num >> k for num in nums}
        # 5. By XOR symmetry: a ^ b == candidate  <=>  a ^ candidate == b
        for p in prefixes:
            if (p ^ candidate) in prefixes:
                max_xor = candidate
                break
    return max_xor
```

```csharp
public int FindMaximumXOR(int[] nums)
{
    int maxXor = 0;
    // 1. Build the answer bit-by-bit from MSB (bit 31) down to LSB (bit 0)
    for (int k = 31; k >= 0; k--)
    {
        // 2. Shift left first to make room for bit k
        maxXor <<= 1;
        // 3. Greedily test whether bit k can be 1
        int candidate = maxXor | 1;

        // 4. Collect all top-bit prefixes down to position k
        var prefixes = new HashSet<int>();
        foreach (int num in nums)
        {
            prefixes.Add(num >> k);
        }

        // 5. Check if any two prefixes XOR to candidate
        foreach (int p in prefixes)
        {
            if (prefixes.Contains(p ^ candidate))
            {
                maxXor = candidate;
                break;
            }
        }
    }
    return maxXor;
}
```

### 6. Edge-Case Dry Run
- **Single element `[42]`:** `prefixes` has only one element at every bit `k`. `p ^ candidate != p` (since `candidate` always has bit `0` set, so `candidate != 0`), so `p ^ candidate` is never in `prefixes`. Returns `0`.
- **All duplicates `[5, 5, 5]`:** `prefixes` has size 1 at every level; returns `0`.

---

## Problem 3.3 — Sum of All Subset XOR Totals (LC 1863)

> **Problem:** The XOR total of an array is the bitwise XOR of all its elements (or `0` if empty). Given an array `nums`, return the sum of all XOR totals for every subset of `nums`.

### 1. Clarify Inputs, Boundaries & Contracts
- **Bounds:** `1 <= nums.length <= 12` (our code also guards `nums.length == 0`), `1 <= nums[i] <= 20`.
- **Edge Cases:** Empty array `[]` (must return `0` without negative bit-shift errors!), single element `[6]` (subsets `[]` and `[6]`, sum `0 + 6 = 6`).

### 2. Naive Baseline -> Bottleneck -> Pattern Pivot
- **Naive Baseline:** Generate all `2^N` subsets via backtracking or bitmask and sum their XOR totals (`O(N * 2^N)` time, `O(N)` recursion space).
- **Computational Bottleneck:** Even though `N <= 12` passes brute force, enumerating `2^N` subsets grows exponentially if `N` increases to `30`.
- **Pattern Pivot (First-Principles Pairing Proof):**
  Why does every bit that appears in at least one element contribute to **exactly `2^(n - 1)` subsets**?
  Suppose bit `k` is `1` in at least one element `x` of `nums`. Take the remaining `n - 1` elements and list all `2^(n - 1)` subsets they can form. For each such subset `S`, pair it up with `S U {x}` (the exact same subset, plus `x`):
  - Since `x` has bit `k` set to `1`, the XOR total of `S` and the XOR total of `S U {x}` **must differ at bit `k`**.
  - That means in *every single pair*, one subset has bit `k` equal to `0` and the other has bit `k` equal to `1`!
  - Across all `2^(n - 1)` pairs, bit `k` is turned ON in **exactly `2^(n - 1)`** subsets — half of all `2^n` subsets!
  - Meanwhile, any bit `k` that is `0` in *all* elements can never be turned ON in any subset.
  - Therefore, `all_or = nums[0] | nums[1] | ... | nums[n - 1]` collects every bit that ever appears, and multiplying `all_or * (1 << (n - 1))` adds up every bit's contribution in one `O(N)` pass!

> [!TIP]
> **What to Say Out Loud:** "Brute force enumerates `2^n` subsets in `O(n * 2^n)`. Instead, I can look at each bit position independently: if bit `k` is set in at least one number `x`, we can pair every subset without `x` with the same subset including `x`. Exactly one in each pair has bit `k` set in its XOR total, so bit `k` contributes `2^k` to `2^(n-1)` subsets. That reduces the problem to `(OR of all nums) * 2^(n-1)` in `O(n)` time."

### 3. Visual Trace
`nums = [5, 1, 6]` (`n = 3`, `5 = 101`, `1 = 001`, `6 = 110`)
- `all_or = 5 | 1 | 6 = 101 | 001 | 110 = 111` (`7`).
- Each set bit (`4`, `2`, `1`) appears in `2^(3 - 1) = 4` subsets.
- Total = `7 * (1 << 2) = 7 * 4 = 28`.
- Verify by hand: `[] (0) + [5] (5) + [1] (1) + [6] (6) + [5,1] (4) + [5,6] (3) + [1,6] (7) + [5,1,6] (2) = 28`.

### 4. Complexity
- **Time Complexity:** `O(N)` — single pass to OR all elements.
- **Auxiliary Space:** `O(1)`.
- **Output Space:** `O(1)`.

### 5. Idiomatic Code (Python & C#)

```python
def subsetXORSum(nums: list[int]) -> int:
    # 1. Guard: an empty array has only the empty subset (XOR total = 0),
    #    and avoids negative shift count (len(nums) - 1 == -1)
    if not nums:
        return 0
    # 2. OR all elements: collects every bit position that is 1 in at least one element
    all_or = 0
    for num in nums:
        all_or |= num
    # 3. Every active bit contributes to exactly 2^(n - 1) subsets
    return all_or * (1 << (len(nums) - 1))
```

```csharp
public int SubsetXORSum(int[] nums)
{
    // 1. Guard: an empty array has XOR sum 0, and avoids shifting by -1 (31 in C#)
    if (nums.Length == 0)
    {
        return 0;
    }
    // 2. OR all elements: collects every bit position that is 1 in at least one element
    int allOr = 0;
    foreach (int num in nums)
    {
        allOr |= num;
    }
    // 3. Every active bit contributes to exactly 2^(n - 1) subsets
    return allOr * (1 << (nums.Length - 1));
}
```

### 6. Edge-Case Dry Run
- **Empty array `[]`:** Guard triggers immediately and returns `0` (no `ValueError` in Python, no invalid `-1` shift in C#).
- **Single element `[6]`:** `all_or = 6`, `1 << (1 - 1) = 1`, returns `6 * 1 = 6`.

---

### ⚠️ Gotchas & Pitfalls — Level 3

| # | Pitfall | Detail |
|---|---------|--------|
| 1 | **Range AND — brute force TLE** | Iterating from `left` to `right` is `O(right - left)`, which can be ~`2^31`. The shift-based prefix approach is `O(32)`. |
| 2 | **Max XOR — forgetting the shift order** | `max_xor <<= 1` must happen *before* forming `candidate = max_xor | 1`, not after. |
| 3 | **Empty array in LC 1863** | Always check `len(nums) == 0` before computing `1 << (len(nums) - 1)` to prevent negative bit-shift errors. |
| 4 | **Negative numbers in XOR problems** | In Python, `>>` on negative numbers sign-extends infinitely. Most LC problems use non-negative inputs, but if negatives appear, mask with `& 0xFFFFFFFF` to simulate 32-bit unsigned. In C#, cast to `uint` or use `>>>`. |

---

### 🏋️ Drill Problems — Level 3

| # | Problem | Difficulty | Key Trick |
|---|---------|-----------|-----------|
| 1 | [LeetCode 201: Bitwise AND of Numbers Range](https://leetcode.com/problems/bitwise-and-of-numbers-range/) | Medium | Common prefix via right-shift |
| 2 | [LeetCode 421: Maximum XOR of Two Numbers](https://leetcode.com/problems/maximum-xor-of-two-numbers-in-an-array/) | Medium | Greedy bit-build + prefix set |
| 3 | [LeetCode 1863: Sum of All Subset XOR Totals](https://leetcode.com/problems/sum-of-all-subset-xor-totals/) | Easy | OR-all * `2^(n - 1)` |
| 4 | [LeetCode 1829: Maximum XOR for Each Query](https://leetcode.com/problems/maximum-xor-for-each-query/) | Medium | Prefix XOR + complement mask |
| 5 | [LeetCode 2275: Largest Combination With Bitwise AND > 0](https://leetcode.com/problems/largest-combination-with-bitwise-and-greater-than-zero/) | Medium | Count set bits per position |
| 6 | [LeetCode 137: Single Number II](https://leetcode.com/problems/single-number-ii/) | Medium | Bit counting mod 3 / state machine |

---

## Quick-Reference: Complexity Cheat Sheet

| Technique | Time | Auxiliary Space | Output Space | When to Use |
|-----------|------|-----------------|--------------|-------------|
| XOR accumulator | `O(N)` | `O(1)` | `O(1)` | Find unique / cancel pairs |
| Brian Kernighan count | `O(K)` (`K` = set bits) | `O(1)` | `O(1)` | Count `1`-bits |
| Bitmask subset enum | `O(N * 2^N)` | `O(1)` | `O(N * 2^N)` | Enumerate all subsets, `N <= 20` |
| Counting bits DP | `O(N)` | `O(1)` | `O(N)` | Precompute popcount array |
| Prefix-shift AND | `O(32)` / `O(1)` | `O(1)` | `O(1)` | AND over contiguous range |
| Greedy bit-build XOR | `O(32 * N)` = `O(N)` | `O(N)` | `O(1)` | Max XOR pair |
| OR-all subset XOR sum | `O(N)` | `O(1)` | `O(1)` | Sum of all subset XOR totals |
