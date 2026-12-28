# 📘 WEEK 14 DAY 2: BITWISE OPERATIONS & REGISTER TRICKS — THE SENIOR PLAYBOOK

> 🧭 **Navigation:** [← Previous Day](Week_14_Day_01_Matrix_Operations_Instructional.md) • [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [Next Day: Number Theory Basics →](Week_14_Day_03_Number_Theory_Basics_Instructional.md)
> 
> 💡 **Instructor Note:** *Bit manipulation is the ultimate test of low-level mechanical sympathy. In senior systems interviews, interviewers use bitwise problems to verify if you understand ALU single-cycle execution, two's complement arithmetic, branchless programming, and zero-allocation state compression.*

---

## 🎯 LEARNING OBJECTIVES

*By the end of this module, you will be able to:*

- 🎬 **Deconstruct** the Skyscraper Light Switch panel metaphor to explain bitmasking versus heap-allocated sets.
- ⚡ **Master** the 5 canonical bitwise primitives: `n & (n - 1)`, `n & -n`, `(n >> i) & 1`, `n | (1 << i)`, and `n ^ (1 << i)`.
- 🧮 **Solve** the entire Single Number trilogy: Single Number I (LC 136 - XOR accumulator), Single Number II (LC 137 - Modulo-3 counter), and Single Number III (LC 260 - LSB partition).
- 🔄 **Enumerate** all `2^K` submasks of a bitmask in strictly decreasing order in a single loop using `sub = (sub - 1) & mask`.
- 🛑 **Avoid** the 4 fatal rookie traps: signed arithmetic shift `>>` sign-extension bugs, Python infinite-width integer sign-bit flips, operator precedence traps (`1 << n - 1`), and zero-check omissions in power-of-two tests.
- 🎙️ **Deliver** the exact 3-sentence verbal script before writing bitwise code in a FAANG interview.
- ⚡ **Ship** production-grade C# (.NET 8/9 using `>>>` unsigned shifts) and Python (3.11+ with 32-bit register masking) implementations.

---

## 🎬 PILLAR 1: THE 60-SECOND HOOK & EVERYDAY ANALOGIES

### Analogy 1: The Skyscraper Light Switch Panel vs. The Excel Spreadsheet

Imagine you are the chief facilities engineer for an 80-story skyscraper in Manhattan. Every night, security needs to check which floors have lights turned on.

- **The Junior Approach (The Excel Spreadsheet / `HashSet<int>`):**
  - Security creates a `HashSet<int>` on the heap.
  - Every time a light turns on, security allocates a hash table node (24 bytes of heap memory, pointer dereferences, collision buckets).
  - To check if Floor 42 is lit, security hashes 42, traverses a linked bucket chain, and risks a CPU cache miss (~50 nanoseconds).
- **The Senior Architect (The Physical Switchboard / 64-bit Register):**
  - All 64 floors are mapped to the 64 individual bits of a single unsigned 64-bit integer (`ulong flags`):
    - Floor 0 = Bit 0 (`1 << 0`)
    - Floor 42 = Bit 42 (`1UL << 42`)
  - To check if Floor 42 is on: `(flags >> 42) & 1`.
  - To toggle Floor 42: `flags ^= (1UL << 42)`.
  - Execution time: **1 CPU clock cycle (~0.3 nanoseconds)!**
  - Memory allocated: **ZERO BYTES ON THE HEAP!**

> [!TIP]
> **The Bitwise Advantage:** Hardware ALUs execute bitwise operations (`AND`, `OR`, `XOR`, `SHIFT`) in a **single clock cycle**. They operate directly inside CPU registers with sub-nanosecond latency, completely bypassing memory buses, cache lines, and garbage collection pauses.

---

### Analogy 2: Two's Complement & The LSB Magic (`n & -n`)

In two's complement arithmetic (the standard for all modern CPUs), how does hardware represent negative numbers?

`-n = ~n + 1`

Watch what happens to the binary bits of `n = 12` (`0b00001100`):
1. Invert all bits (`~n`): `0b11110011`
2. Add 1 (`~n + 1`): `0b11110100`
3. Notice that adding 1 carries all the way up to the **lowest set bit**, flipping trailing zeros back to zero and keeping the lowest set bit as `1`.
4. Perform bitwise AND between `n` and `-n`:

| Value | Bit 7 | Bit 6 | Bit 5 | Bit 4 | Bit 3 | Bit 2 | Bit 1 | Bit 0 | Decimal |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `n` | 0 | 0 | 0 | 0 | 1 | 1 | 0 | 0 | `12` |
| `-n` (`~n + 1`) | 1 | 1 | 1 | 1 | 0 | 1 | 0 | 0 | `-12` |
| **`n & -n`** | **0** | **0** | **0** | **0** | **0** | **1** | **0** | **0** | **`4` (Lowest Set Bit)** |

In a single ALU cycle, `n & -n` isolates the rightmost `1` bit and clears everything else!

---

## 🪜 PILLAR 2: THE SCAFFOLDING LADDER & TOY NAPKIN TRACES

Let's master the 5 core bitwise operations and the Single Number trilogy:

| Primitive | Expression | Effect | Example (`n = 12`, `0b1100`) |
| :--- | :--- | :--- | :--- |
| **Clear Lowest Set Bit** | `n & (n - 1)` | Turns off the rightmost `1` bit | `12 & 11 = 8` (`0b1000`) |
| **Isolate Lowest Set Bit** | `n & -n` | Keeps only the rightmost `1` bit | `12 & -12 = 4` (`0b0100`) |
| **Test i-th Bit** | `(n >> i) & 1` | Returns `1` if bit `i` is set, else `0` | `(12 >> 2) & 1 = 1` |
| **Set i-th Bit** | `n \| (1 << i)` | Forces bit `i` to `1` | `12 \| (1 << 0) = 13` (`0b1101`) |
| **Toggle i-th Bit** | `n ^ (1 << i)` | Flips bit `i` (`0 -> 1` or `1 -> 0`) | `12 ^ (1 << 2) = 8` (`0b1000`) |

---

### Naive Baseline -> Bottleneck -> Pattern Pivot (Long-Term Thinking)

Before jumping into bit tricks in an interview, always anchor the discussion with the naive baseline and explain why we pivot:

1. **Naive Baseline (Hash Table / Frequency Map):** For Single Number I, II, and III, the most straightforward solution is to count occurrences in a `Dictionary<int, int>` (or Python `collections.Counter`), then return the key(s) with count `1`. This takes `O(N)` time and `O(N)` auxiliary space. (Alternatively, sorting takes `O(N log N)` time and `O(1)`–`O(N)` space.)
2. **Computational Bottleneck:** Allocating `O(N)` entries on the heap triggers hash collisions, pointer dereferences, CPU cache misses, and garbage-collection pressure—even though we do not actually care about the exact frequencies of the duplicates, only that they cancel out.
3. **Pattern Pivot (Bitwise State Compression):** Because every bit position (`0..31`) is independent under bitwise `AND`, `OR`, and `XOR`, we can compress the frequency state of all `N` numbers into `O(1)` CPU registers. Pairs cancel out with `XOR` (`x ^ x = 0`), triplets cancel out with a 2-bit modulo-3 counter, and two unique numbers are separated by isolating any bit where they differ (`xorSum & -xorSum`).

#### How to Spot Bitwise Triggers in Unseen Problems

- **"Every element appears `K` times except one (or two)" + `O(1)` space:** Use `XOR` cancellation (`K = 2`), a modulo-`K` bit counter (`K = 3`), or `LSB` partitioning (two unique elements).
- **"Power of two", "lowest set bit", or "Fenwick / Binary Indexed Tree index":** Reach for `n & (n - 1)` (clear lowest `1`) or `n & -n` (isolate lowest `1`).
- **"Enumerate all subsets of a small set (`N <= 20`)" or "DP over subsets":** Represent subsets as integer bitmasks and iterate submasks with `sub = (sub - 1) & mask`.
- **"Find missing/duplicate number in `[0..N]` in `O(1)` space":** Pair array indices with values using `XOR` so matching numbers annihilate each other.

---

### Scaffold Level 1: The Essential Primitives

```text
1. Clear the lowest set bit:
   n & (n - 1)
   Example: n = 12 (0b1100) -> n - 1 = 11 (0b1011) -> 12 & 11 = 8 (0b1000). Cleared!

2. Check if power of two:
   n > 0 && (n & (n - 1)) == 0
   A power of two has EXACTLY one set bit (e.g. 16 = 0b10000). Clearing it yields 0!

3. Brian Kernighan's Popcount (Count Set Bits):
   while (n > 0) { n &= (n - 1); count++; }
   Loop runs exactly K times (where K is the number of 1-bits), not 32 times!

4. Isolate the lowest set bit:
   n & -n
   Example: 12 & -12 = 4 (0b0100).
```

---

### Scaffold Level 2: Single Number I (LeetCode 136) — XOR Cancellation

**Problem:** Every element appears twice except for one unique element. Find that single element in `O(N)` time and `O(1)` memory.

#### Core Mathematical Properties of XOR (`^`):
1. **Self-Inversion:** `x ^ x = 0` (Any number XORed with itself cancels to `0`).
2. **Identity:** `x ^ 0 = x`.
3. **Commutative & Associative:** Order does not matter!

#### Toy Napkin Trace: `nums = [4, 1, 2, 1, 2]`

Step-by-step cumulative XOR trace:

| Step | Element (`num`) | Accumulator (`acc`) | Binary / Cancellation |
| :--- | :--- | :--- | :--- |
| Start | — | `0` | Identity element |
| 1 | `4` | `0 ^ 4 = 4` | `0b100` |
| 2 | `1` | `4 ^ 1` | `4` and `1` |
| 3 | `2` | `4 ^ 1 ^ 2` | `4`, `1`, and `2` |
| 4 | `1` | `4 ^ (1 ^ 1) ^ 2 = 4 ^ 2` | `1 ^ 1` cancels to `0` |
| 5 | `2` | `4 ^ (2 ^ 2) = 4` | `2 ^ 2` cancels to `0` |

**Result:** `4`. All duplicates annihilate each other; only the unique survivor remains!

---

### Scaffold Level 3: Single Number II (LeetCode 137) — Modulo-3 Bit State Machine

**Problem:** Every element appears **three** times except for one unique element. Find that single element in `O(N)` time and `O(1)` auxiliary space.

#### Why Simple XOR Fails Here
Under `XOR` (modulo-2 addition), `x ^ x ^ x = x`. Three identical numbers do not cancel out—they leave `x` behind. What we need instead is **modulo-3 addition at each bit position independently**. If every bit position counts how many `1`s it has seen modulo `3`, any number appearing 3 times contributes `3 % 3 = 0`, while the unique number contributes `1 % 3 = 1`.

#### Building the 2-Bit State Machine (`ones`, `twos`)
To count `{0, 1, 2}` at each of the 32 bit positions without allocating a 32-element counter array, we use **two 32-bit integers**: `ones` and `twos`. At any bit position `i`, the pair `(twos_i, ones_i)` encodes one of three valid states:

- `00` (`twos = 0, ones = 0`): Bit `i` has been seen `0 (mod 3)` times.
- `01` (`twos = 0, ones = 1`): Bit `i` has been seen `1 (mod 3)` time.
- `10` (`twos = 1, ones = 0`): Bit `i` has been seen `2 (mod 3)` times.
- *(State `11` is forbidden and never entered.)*

```mermaid
%%{init: {"stateDiagram": {"htmlLabels": true}}}%%
stateDiagram-v2
    [*] --> S00
    S00: "00 (0 mod 3)"
    S01: "01 (1 mod 3)"
    S10: "10 (2 mod 3)"
    S00 --> S01: "bit = 1"
    S01 --> S10: "bit = 1"
    S10 --> S00: "bit = 1 (wrap)"
```

When a new bit `b` arrives, each state transitions as follows:

| Current `(twos, ones)` | Incoming Bit `b` | Next `(twos', ones')` | Why? |
| :--- | :---: | :---: | :--- |
| `00` (`0`) | `0` | `00` | No `1` arrived; stay at `0`. |
| `00` (`0`) | `1` | `01` | `0 -> 1` (now `ones` holds the bit). |
| `01` (`1`) | `0` | `01` | No `1` arrived; stay at `1`. |
| `01` (`1`) | `1` | `10` | `1 -> 2` (`ones` clears, `twos` sets). |
| `10` (`2`) | `0` | `10` | No `1` arrived; stay at `2`. |
| `10` (`2`) | `1` | `00` | `2 -> 3 = 0 (mod 3)` (both clear!). |

Those two update equations capture the entire table in 4 ALU cycles per number:
1. `ones = (ones ^ num) & ~twos;` — Toggle `ones` with `num`, then mask out any bit that is already in `twos` (so `10 + 1` becomes `00` instead of `11`).
2. `twos = (twos ^ num) & ~ones;` — Using the *updated* `ones`, toggle `twos` with `num`, then mask out any bit now in `ones` (so `00 + 1` becomes `01` instead of `11`, and `01 + 1` becomes `10`).

At the end of the array, every bit seen `3k` times is in state `00`, and every bit of the unique element is in state `01`, so `ones` equals the unique number!

#### Toy Napkin Trace: `nums = [2, 2, 3, 2]` (`2 = 0b10`, `3 = 0b11`)

| Step | `num` (Binary) | `ones` Update | `twos` Update | State `(twos, ones)` |
| :--- | :--- | :--- | :--- | :--- |
| Start | — | `0b00` (`0`) | `0b00` (`0`) | Bit 1: `00`, Bit 0: `00` |
| 1 | `2` (`0b10`) | `(00 ^ 10) & ~00 = 10` | `(00 ^ 10) & ~10 = 00` | Bit 1: `01`, Bit 0: `00` |
| 2 | `2` (`0b10`) | `(10 ^ 10) & ~00 = 00` | `(00 ^ 10) & ~00 = 10` | Bit 1: `10`, Bit 0: `00` |
| 3 | `3` (`0b11`) | `(00 ^ 11) & ~10 = 01` | `(10 ^ 11) & ~01 = 00` | Bit 1: `00`, Bit 0: `01` |
| 4 | `2` (`0b10`) | `(01 ^ 10) & ~00 = 11` | `(00 ^ 10) & ~11 = 00` | Bit 1: `01`, Bit 0: `01` |

**Result:** `ones = 0b11` (`3`), `twos = 0`. All three `2`s wrapped Bit 1 cleanly back to `00`!

---

### Scaffold Level 4: Single Number III (LeetCode 260) — Two Unique Elements

**Problem:** Every element appears twice except for **two** unique elements (`x` and `y`). Find both in `O(N)` time and `O(1)` space.

#### The Intuition:
1. XOR all numbers together. The result is:
   `xorSum = x ^ y`
2. Since `x != y`, `xorSum != 0`. There must be at least one bit where `x` and `y` differ!
3. Isolate the lowest differing bit:
   `diffBit = xorSum & (-xorSum)`
4. Partition the entire array into two groups:
   - Group A: Numbers where `(num & diffBit) == 0`
   - Group B: Numbers where `(num & diffBit) != 0`
5. `x` and `y` will fall into **different groups**! All other duplicates will fall into the same group and cancel out. XORing each group independently yields `x` and `y`!

**Napkin Trace (`nums = [1, 2, 1, 3, 2, 5]`, Unique: `3` and `5`):**
- **Step 1 (Total XOR):** `1 ^ 2 ^ 1 ^ 3 ^ 2 ^ 5 = 3 ^ 5 = 0b011 ^ 0b101 = 0b110` (`6`).
- **Step 2 (Isolate Differing Bit):** `diffBit = 6 & -6 = 2` (`0b010`, so Bit 1 differs).
- **Step 3 (Partition & Reduce):**
  - Bit 1 is `0`: `[1, 1, 5]` -> `1 ^ 1 ^ 5 = 5`
  - Bit 1 is `1`: `[2, 2, 3]` -> `2 ^ 2 ^ 3 = 3`
- **Output:** `[3, 5]`

---

### Scaffold Level 5: Submask Enumeration (`sub = (sub - 1) & mask`)

How do you iterate through all subsets of a given bitmask without testing all numbers up to `2^N`?

```csharp
// Enumerates all submasks of 'mask' in strictly decreasing order
int sub = mask;
while (sub > 0)
{
    // Process submask
    sub = (sub - 1) & mask;
}
// Process sub = 0 (empty set)
```

Why it works: Subtracting `1` flips the lowest set bit to `0` and all lower bits to `1`. Bitwise ANDing with `mask` immediately eliminates all bits that weren't in `mask`, hopping directly to the next smaller valid submask in `O(1)`!

---

### 🧠 Pause & Predict Micro-Drill
**Question:** In C#, what is the difference between `int x = -16; x >> 2;` versus `(int)((uint)x >>> 2);`?
*Take 5 seconds to think.*
-
-
-
**Answer:** `>>` on signed `int` is an **Arithmetic Right Shift**: it preserves and replicates the negative sign bit (`1`), keeping the number negative! `>>>` (or cast to `uint`) is a **Logical Right Shift**: it fills vacated top bits with zeros (`0`), turning it into a positive number.

---

## 🎨 PILLAR 3: PRAGMATIC VISUAL MODELS

### Single Number III Partitioning Pipeline

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start["📦 Input Array: (1, 2, 1, 3, 2, 5)<br/>Two elements appear once: x and y"] --> XORAll["⚡ Pass 1: Compute cumulative XOR<br/>xorSum = 3 ^ 5 = 0b110 (6)"]
    
    XORAll --> IsolateLSB["🔍 Isolate lowest differing bit:<br/>diffBit = xorSum &amp; (-xorSum) = 0b010 (2)"]
    
    IsolateLSB --> PartitionPass["🔄 Pass 2: Partition array elements<br/>based on (num &amp; diffBit)"]
    
    PartitionPass --> GroupA["Group A: (num &amp; diffBit) == 0<br/>Elements: (1, 1, 5)<br/>XOR Reduction: 1 ^ 1 ^ 5 = 5"]
    PartitionPass --> GroupB["Group B: (num &amp; diffBit) != 0<br/>Elements: (2, 2, 3)<br/>XOR Reduction: 2 ^ 2 ^ 3 = 3"]
    
    GroupA --> Result["🎯 Solution: (3, 5)<br/>Zero allocations, strict O(N) time!"]
    GroupB --> Result

    classDef default fill:#f8f9fa,stroke:#37474f,stroke-width:2px,color:#263238
    classDef actionNode fill:#e1f5fe,stroke:#0288d1,stroke-width:2px,color:#01579b
    classDef isolateNode fill:#fff3e0,stroke:#e65100,stroke-width:2px,color:#bf360c
    classDef winNode fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20

    class Start,XORAll,PartitionPass,GroupA,GroupB actionNode
    class IsolateLSB isolateNode
    class Result winNode
```

---

## 🛑 PILLAR 4: THE ROOKIE TRAP ZONE

> [!WARNING]
> **Rookie Trap 1: The Operator Precedence Trap (`1 << n - 1`)**
> In C# and Python, subtraction `-` has **higher** operator precedence than bit shift `<<`. Writing `int mask = 1 << n - 1;` evaluates as `1 << (n - 1)`, which creates a single bit at position `n - 1` instead of a mask of `n` consecutive ones.
> - ❌ **WRONG:** `int mask = 1 << n - 1;`
> - ✅ **CORRECT:** `int mask = (1 << n) - 1;`

> [!WARNING]
> **Rookie Trap 2: Omitting the Zero Guard in Power-of-Two Checks**
> Checking `(n & (n - 1)) == 0` alone returns `true` when `n = 0` (`0 & -1 == 0`), even though `0` is not a power of two.
> - ❌ **WRONG:** `bool isPow2 = (n & (n - 1)) == 0;`
> - ✅ **CORRECT:** `bool isPow2 = n > 0 && (n & (n - 1)) == 0;`

> [!WARNING]
> **Rookie Trap 3: Python Infinite-Precision Integer Inversion (`~x`)**
> Python integers have arbitrary precision (virtual infinite width), so `~0` evaluates to `-1`, not `0xFFFFFFFF`. Negative numbers carry infinite virtual leading `1`s.
> - ❌ **WRONG:** `inverted = ~x`
> - ✅ **CORRECT:** `inverted = (~x) & 0xFFFFFFFF`

> [!WARNING]
> **Rookie Trap 4: Arithmetic Shift Sign-Bit Replication Bug**
> Signed right shift `>>` replicates the sign bit (`1`), keeping negative numbers negative forever and causing infinite loops in bit-counting `while` loops.
> - ❌ **WRONG:** `x >>= 1;` (on signed `int` when `x < 0`)
> - ✅ **CORRECT:** `x >>>= 1;` (C# `.NET 7+` unsigned logical right shift, or cast to `uint` before shifting)

---

## 🎙️ PILLAR 5: 45-MINUTE INTERVIEW TALK TRACK

When solving bitwise problems in a FAANG interview, deliver this structured narrative:

```
[00:00 - 05:00] Clarifying Bit-Width & Signedness
"Let's clarify the integer contracts:
 1. What is the bit width of our inputs (32-bit or 64-bit)?
 2. Can inputs be negative? If negative numbers exist, we must guard against signed right
    shift sign-extension bugs.
 3. Are we optimizing for execution speed or memory? Bitwise manipulation runs in a single
    CPU clock cycle and eliminates heap allocations entirely."

[05:00 - 10:00] Deriving the Bit Invariant (Single Number III)
"To find the two unique elements x and y in O(N) time and O(1) memory:
 If we XOR all elements together, identical duplicates cancel out (a ^ a = 0).
 We are left with xorSum = x ^ y.
 Because x != y, at least one bit in xorSum must be 1.
 We isolate this lowest differing bit using diffBit = xorSum & (-xorSum).
 This bit serves as a binary discriminator: in the entire array, x and y will fall into
 different partitions, while all duplicate pairs fall into the same partition.
 A second linear pass reduces each partition independently, yielding x and y."

[10:00 - 15:00] Explaining Overflow & Precedence Defenses
"Notice that in C#, -int.MinValue overflows. To handle edge cases safely, we cast to uint
 or long before computing diffBit. We wrap all shift operations in parentheses to prevent
 subtraction precedence bugs."

[15:00 - 35:00] Coding Implementation
(Write clean, production C# / Python using bitwise operators.)

[35:00 - 40:00] Dry Run & Edge-Case Verification
Walk through nums = [1, 2, 1, 3, 2, 5]:
  - xorSum = 3 ^ 5 = 6 (0b110), diffBit = 6 & -6 = 2 (0b010)
  - Group A ((num & 2) == 0): [1, 1, 5] -> 5
  - Group B ((num & 2) != 0): [2, 2, 3] -> 3
Then verify boundary conditions: int.MinValue, n = 0, negative numbers, and single-element arrays.

[40:00 - 45:00] Complexity Deconstruction
"Time Complexity: Exactly two linear passes -> O(N).
 Auxiliary Space: O(1) purely in CPU registers, zero garbage collection pressure.
 Output Space: O(1) for the fixed 2-element result array.
 This is mathematically optimal for both time and space."
```

#### Concrete Edge-Case Dry Run

Before declaring your solution complete, trace these four edge cases explicitly:

1. **`int.MinValue` (`-2147483648`, `0x80000000`) in `SingleNumberIII`:**
   - **Input:** `nums = [int.MinValue, 5, 5, 0]`, unique elements are `int.MinValue` and `0`.
   - **Trace:** `xorSum = int.MinValue ^ 0 = -2147483648`. In 32-bit signed `int`, `-int.MinValue` overflows back to `int.MinValue`! Casting `xorSum` to `long` (`64-bit`) makes `-xorSum = +2147483648L`, so `diffBit = xorSum & -xorSum = 0x80000000L` cleanly isolates bit 31 without overflow. `int.MinValue` goes to the `!= 0` group and `0` goes to the `== 0` group.
2. **Zero Input (`n = 0`):**
   - `CountBits(0)` allocates `new int[1]` and returns `[0]` without entering the `1..n` loop.
   - `IsPowerOfTwo(0)` returns `false` because of the `n > 0` guard (without it, `0 & -1 == 0` would falsely return `true`).
   - `EnumerateSubmasks(0)` skips `while (sub > 0)` and returns `[0]` (the empty set).
3. **Negative Numbers (`SingleNumberII` & `CountBits`):**
   - **Input:** `nums = [-2, -2, 1, -2]` in `SingleNumberII`.
   - **Trace:** The three `-2`s cycle every bit of `-2` (including the sign bit `31` in C# and the virtual infinite sign bits in Python) through `00 -> 01 -> 10 -> 00`, leaving `ones = 1`. If `-2` were the unique number (`[1, 1, 1, -2]`), `ones` finishes at `-2` in both C# and Python.
   - `CountBits(-1)` hits the `if (n < 0) return [];` guard immediately instead of throwing an `OverflowException` or `IndexOutOfRangeException`.
4. **Empty & Single-Element Inputs:**
   - `SingleNumber([42])` -> `42`; `SingleNumber([])` -> `0` (XOR identity).
   - `SingleNumberII([7])` -> `7` (`ones = 7, twos = 0`).

---

## ⚡ PILLAR 6: PRODUCTION DUAL-LANGUAGE IMPLEMENTATIONS

### Production C# (.NET 8/9 — Zero Allocation & Unsigned Shift Operators)

```csharp
namespace DsaMastery.BitwiseOperations;

using System;
using System.Collections.Generic;

public static class BitwiseSolvers
{
    // =========================================================================
    // 1. SINGLE NUMBER I (LeetCode 136) — XOR Accumulator
    // Time: O(N) | Space: O(1)
    // =========================================================================
    public static int SingleNumber(int[] nums)
    {
        ArgumentNullException.ThrowIfNull(nums);
        int result = 0;
        foreach (int num in nums)
        {
            result ^= num; // Duplicate pairs cancel out: x ^ x = 0
        }
        return result;
    }

    // =========================================================================
    // 2. SINGLE NUMBER II (LeetCode 137) — Modulo-3 Counter
    // Every element appears 3 times except one.
    // Time: O(N) | Space: O(1)
    // =========================================================================
    public static int SingleNumberII(int[] nums)
    {
        ArgumentNullException.ThrowIfNull(nums);
        int ones = 0, twos = 0;

        foreach (int num in nums)
        {
            // ones tracks bits appearing 1 % 3 times
            // twos tracks bits appearing 2 % 3 times
            ones = (ones ^ num) & ~twos;
            twos = (twos ^ num) & ~ones;
        }

        return ones;
    }

    // =========================================================================
    // 3. SINGLE NUMBER III (LeetCode 260) — Two Unique Elements
    // Time: O(N) | Space: O(1)
    // =========================================================================
    public static int[] SingleNumberIII(int[] nums)
    {
        ArgumentNullException.ThrowIfNull(nums);

        // Step 1: XOR all numbers together -> yields (x ^ y)
        long xorSum = 0;
        foreach (int num in nums)
        {
            xorSum ^= num;
        }

        // Step 2: Isolate the lowest set bit (use long to guard against int.MinValue overflow)
        long diffBit = xorSum & -xorSum;

        // Step 3: Partition and reduce each group
        int x = 0, y = 0;
        foreach (int num in nums)
        {
            if ((num & diffBit) == 0)
            {
                x ^= num;
            }
            else
            {
                y ^= num;
            }
        }

        return [x, y];
    }

    // =========================================================================
    // 4. COUNTING BITS (LeetCode 338) — DP + Brian Kernighan Invariant
    // Time: O(N) | Space: O(N) Output Array
    // =========================================================================
    public static int[] CountBits(int n)
    {
        if (n < 0) return [];
        var ans = new int[n + 1];

        for (int i = 1; i <= n; i++)
        {
            // Invariant: i and (i & (i - 1)) differ by exactly one set bit!
            ans[i] = ans[i & (i - 1)] + 1;
        }

        return ans;
    }

    // =========================================================================
    // 5. REVERSE BITS (LeetCode 190) — 32-Bit Unsigned Logical Shifts
    // Time: O(1) [32 iterations] | Auxiliary Space: O(1) | Output Space: O(1)
    // =========================================================================
    public static uint ReverseBits(uint n)
    {
        uint result = 0;
        for (int i = 0; i < 32; i++)
        {
            // Make room in result on the left, then pull the lowest bit of n
            result = (result << 1) | (n & 1u);
            n >>>= 1; // Unsigned logical right shift (.NET 7+) avoids sign extension
        }
        return result;
    }

    // =========================================================================
    // 6. SUBMASK ENUMERATION (Decreasing Order)
    // Time: O(2^K) where K is popcount(mask) | Auxiliary Space: O(1) | Output Space: O(2^K)
    // =========================================================================
    public static List<int> EnumerateSubmasks(int mask)
    {
        var submasks = new List<int>();
        int sub = mask;
        while (sub > 0)
        {
            submasks.Add(sub);
            // Subtracting 1 flips the lowest set bit to 0 and lower bits to 1;
            // ANDing with mask drops any bits not present in the original mask.
            sub = (sub - 1) & mask;
        }
        submasks.Add(0); // Include the empty-set submask (0)
        return submasks;
    }
}
```

---

### Production Python (3.11+ — Clean, Idiomatic Bitwise Operations)

```python
from __future__ import annotations
from typing import List


class BitwiseSolvers:
    # =========================================================================
    # 1. SINGLE NUMBER I (LeetCode 136)
    # Time: O(N) | Auxiliary Space: O(1) | Output Space: O(1)
    # =========================================================================
    @staticmethod
    def single_number(nums: List[int]) -> int:
        result = 0
        for num in nums:
            # Self-inversion: x ^ x = 0, so all duplicate pairs cancel out
            result ^= num
        return result

    # =========================================================================
    # 2. SINGLE NUMBER II (LeetCode 137) — Modulo-3 State Machine
    # Time: O(N) | Auxiliary Space: O(1) | Output Space: O(1)
    # =========================================================================
    @staticmethod
    def single_number_ii(nums: List[int]) -> int:
        ones, twos = 0, 0
        for num in nums:
            # Masking with ~twos prevents a bit in state '10' from entering '11'
            ones = (ones ^ num) & ~twos
            # Using the updated ones, masking with ~ones moves '01 + 1' -> '10' and '10 + 1' -> '00'
            twos = (twos ^ num) & ~ones

        # Python's infinite-precision two's complement already preserves negative signs
        return ones

    # =========================================================================
    # 3. SINGLE NUMBER III (LeetCode 260)
    # Time: O(N) | Auxiliary Space: O(1) | Output Space: O(1)
    # =========================================================================
    @staticmethod
    def single_number_iii(nums: List[int]) -> List[int]:
        xor_sum = 0
        for num in nums:
            xor_sum ^= num

        # Isolate lowest set bit where the two unique numbers differ (no overflow in Python)
        diff_bit = xor_sum & -xor_sum

        x, y = 0, 0
        for num in nums:
            # Partition into two groups so x and y land in separate accumulators
            if num & diff_bit:
                x ^= num
            else:
                y ^= num

        return [x, y]

    # =========================================================================
    # 4. COUNTING BITS (LeetCode 338)
    # Time: O(N) | Auxiliary Space: O(1) | Output Space: O(N)
    # =========================================================================
    @staticmethod
    def count_bits(n: int) -> List[int]:
        if n < 0:
            return []  # Guard against negative input bounds
        ans = [0] * (n + 1)
        for i in range(1, n + 1):
            # i & (i - 1) drops the lowest set bit, which is already solved in ans
            ans[i] = ans[i & (i - 1)] + 1
        return ans

    # =========================================================================
    # 5. REVERSE BITS (LeetCode 190) — 32-Bit Unsigned Logical Shifts
    # Time: O(1) [32 iterations] | Auxiliary Space: O(1) | Output Space: O(1)
    # =========================================================================
    @staticmethod
    def reverse_bits(n: int) -> int:
        # Mask to 32 bits so negative inputs are treated as unsigned 32-bit registers
        n &= 0xFFFFFFFF
        result = 0
        for _ in range(32):
            # Shift result left to make room, then append the current lowest bit of n
            result = (result << 1) | (n & 1)
            # Logical right shift on the 32-bit masked unsigned value
            n >>= 1
        return result

    # =========================================================================
    # 6. SUBMASK ENUMERATION (Single Mask Decreasing Loop)
    # Time: O(2^K) where K is popcount(mask) | Auxiliary Space: O(1) | Output Space: O(2^K)
    # =========================================================================
    @staticmethod
    def enumerate_submasks(mask: int) -> List[int]:
        submasks: List[int] = []
        sub = mask
        while sub > 0:
            submasks.append(sub)
            # Subtracting 1 clears the lowest set bit and sets all lower bits;
            # ANDing with mask strips bits not in the original mask.
            sub = (sub - 1) & mask
        submasks.append(0)  # Include the empty-set submask (0)
        return submasks
```

---

## 🔬 PERFORMANCE & COMPLEXITY DECONSTRUCTION

| Problem / Primitive | Time Complexity | Auxiliary Space | Output Space | Clock Cycles (x86/ARM) | Computational Principle |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Clear Lowest Bit (`n & (n - 1)`)** | `O(1)` | `O(1)` | `O(1)` | 1 cycle | Two's complement borrow subtraction |
| **Isolate Lowest Bit (`n & -n`)** | `O(1)` | `O(1)` | `O(1)` | 1 cycle | Inversion carry propagation |
| **Single Number I (LC 136)** | `O(N)` | `O(1)` | `O(1)` | `N` ALU cycles | XOR self-cancellation (`x ^ x = 0`) |
| **Single Number II (LC 137)** | `O(N)` | `O(1)` | `O(1)` | `4N` cycles | 2-bit finite state machine modulo 3 |
| **Single Number III (LC 260)** | `O(N)` | `O(1)` | `O(1)` | `2N` cycles | LSB partition boundary split |
| **Counting Bits (LC 338)** | `O(N)` | `O(1)` | `O(N)` | `2N` cycles | DP recurrence `ans[i & (i - 1)] + 1` |
| **Reverse Bits (LC 190)** | `O(1)` | `O(1)` | `O(1)` | 64 cycles (32 steps) | Bit-by-bit unsigned logical shift |
| **Submask Enumeration** | `O(2^K)` | `O(1)` | `O(2^K)` | `2^K` cycles | Algebraic submask step `(s - 1) & M` |

---

## ⚔️ PRACTICE DRILLS & MASTERY PROBLEMS

| # | Problem | Source | Difficulty | Target Bit Invariant |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Single Number | LeetCode 136 | Easy | XOR cancellation accumulator |
| 2 | Number of 1 Bits | LeetCode 191 | Easy | Brian Kernighan `n & (n - 1)` |
| 3 | Counting Bits | LeetCode 338 | Easy | DP recurrence `ans[i] = ans[i & (i-1)] + 1` |
| 4 | Single Number II | LeetCode 137 | Medium | Modulo-3 two-variable bit counters |
| 5 | Single Number III | LeetCode 260 | Medium | LSB isolation partition split |
| 6 | Subsets via Bitmask | LeetCode 78 | Medium | Iterating `mask = 0 .. (1 << N) - 1` |

---

> 🧭 **Navigation:** [← Previous Day](Week_14_Day_01_Matrix_Operations_Instructional.md) • [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [Next Day: Number Theory Basics →](Week_14_Day_03_Number_Theory_Basics_Instructional.md)
