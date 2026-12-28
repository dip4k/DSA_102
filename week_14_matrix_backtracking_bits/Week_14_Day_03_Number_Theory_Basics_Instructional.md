# 📘 WEEK 14 DAY 3: NUMBER THEORY BASICS, GCD, PRIMES & MODULAR EXPONENTIATION — THE SENIOR PLAYBOOK

> 🧭 **Navigation:** [← Previous Day](Week_14_Day_02_Bitwise_Operations_Instructional.md) • [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [Next Day: Advanced Strings →](Week_14_Day_04_Advanced_Strings_Instructional.md)
> 
> 💡 **Instructor Note:** *Number theory problems in FAANG loops test whether you understand core arithmetic properties and physical integer overflow limits. In this module, we master the Euclidean GCD algorithm, prime generation via the Sieve of Eratosthenes, logarithmic modular exponentiation, and Fermat's modular multiplicative inverse.*

---

## 🎯 LEARNING OBJECTIVES

*By the end of this module, you will be able to:*

- 🎬 **Deconstruct** the 12-Hour Clock face metaphor to explain modular arithmetic and why standard division fails under a modulus.
- 📐 **Implement** the Euclidean GCD and LCM algorithms with integer overflow prevention (`(a / gcd) * b`).
- ⚡ **Explain** why trial division only needs to inspect numbers up to `sqrt(N)` and why the Sieve of Eratosthenes starts crossing out multiples at `p^2`.
- 🚀 **Compute** modular powers `b^e mod M` in `O(log e)` time using binary exponentiation (LeetCode 50: `Pow(x, n)`).
- 🧮 **Solve** modular division using Fermat's Little Theorem (`A^-1 ≡ A^(P-2) (mod P)`) for prime moduli like `10^9 + 7`.
- 🛑 **Avoid** the 4 classic rookie blunders: LCM product overflow, negative modulo results in C#/Java, using Fermat on composite moduli, and redundant composite sifting.
- 🎙️ **Deliver** a clear, structured verbal talk track before writing number theory code in a FAANG interview.
- ⚡ **Ship** production-grade C# (.NET 8/9) and Python (3.11+) implementations with zero overflow risk.

---

## 🎬 PILLAR 1: THE 60-SECOND HOOK & EVERYDAY ANALOGIES

### Analogy 1: The 12-Hour Clock Face & Modular Space

Look at the clock on your wall. It reads **9:00 AM**.

What time will it be in **5 hours**?
- Elementary math: `9 + 5 = 14:00`.
- Clock reality: `14 mod 12 = 2:00 PM`!

In modular arithmetic, the number line does not stretch into infinity; it wraps around a circular ring of circumference `M`.

In standard computer systems:
- Addition wraps safely: `(A + B) mod M = ((A mod M) + (B mod M)) mod M`
- Multiplication wraps safely: `(A * B) mod M = ((A mod M) * (B mod M)) mod M`

**BUT WATCH OUT FOR DIVISION:**

`(A / B) mod M != ((A mod M) / (B mod M)) mod M`

Look at this counterexample:
- `(12 / 4) mod 5 = 3 mod 5 = 3`
- `(12 mod 5) / (4 mod 5) = 2 / 4 = 0.5` (A fraction, which makes no sense in integer modular arithmetic!)

To divide in modular space, you cannot use standard integer division. Instead, you must multiply by the **Modular Multiplicative Inverse** (`B^-1`).

---

### Analogy 2: Finding Prime Factors (The Rectangle Folding Insight)

Suppose you are given the number **36** and want to check if it is prime. Do you need to test all divisors from 2 up to 35?

Think of 36 as the area of a rectangular carpet: `Area = Width * Height = 36`.

| Factor Pair | Width × Height | Relationship to `sqrt(36) = 6` |
| :--- | :--- | :--- |
| Pair 1 | `1 x 36` | `1 < 6` (Partner `36 > 6`) |
| Pair 2 | `2 x 18` | `2 < 6` (Partner `18 > 6`) |
| Pair 3 | `3 x 12` | `3 < 6` (Partner `12 > 6`) |
| Pair 4 | `4 x 9` | `4 < 6` (Partner `9 > 6`) |
| **Saddle Point** | **`6 x 6`** | **`6 == sqrt(36)` (Exact square root)** |
| Pair 6 | `9 x 4` | Duplicate mirror of Pair 4 |
| Pair 7 | `12 x 3` | Duplicate mirror of Pair 3 |
| Pair 8 | `18 x 2` | Duplicate mirror of Pair 2 |

Every factor below `sqrt(N)` is paired with a matching factor above `sqrt(N)`. If a number has no divisor `<= sqrt(N)`, it is impossible for it to have a divisor `> sqrt(N)`. Testing up to `sqrt(N)` shrinks a 1,000,000-step loop down to just **1,000 steps**.

---

## 🪜 PILLAR 2: THE SCAFFOLDING LADDER & TOY NAPKIN TRACES

Here are the 4 core number theory building blocks we use in interviews:

| Pillar | Core Rule / Formula | Time Complexity | Common Interview Use |
| :--- | :--- | :--- | :--- |
| **1. Euclidean GCD** | `gcd(a, b) = gcd(b, a % b)` | `O(log(min(a, b)))` | Fraction reduction, string GCD, LCM |
| **2. Sieve of Eratosthenes** | Cross out multiples starting at `p^2` | `O(N log log N)` | Counting primes up to `N` |
| **3. Fast ModPow** | Square base, halve exponent (`exp >>= 1`) | `O(log e)` | Large powers, `Pow(x, n)` (LC 50) |
| **4. Fermat Inverse** | `A^-1 ≡ A^(P-2) (mod P)` (prime `P`) | `O(log P)` | Modular division, `nCr mod (10^9 + 7)` |

---

### Scaffold Level 1: Euclidean GCD & Safe LCM

**Core Rule:** `gcd(a, b) = gcd(b, a % b)` with base case `gcd(a, 0) = a`.
Because the remainder shrinks by at least half every two steps (`a % b < a / 2` when `b <= a`), the algorithm is guaranteed to finish in `O(log(min(a, b)))` steps.

#### Hand Trace: `gcd(48, 18)`
- **Step 1:** `gcd(48, 18)` becomes `gcd(18, 48 % 18)` = `gcd(18, 12)`
- **Step 2:** `gcd(18, 12)` becomes `gcd(12, 18 % 12)` = `gcd(12, 6)`
- **Step 3:** `gcd(12, 6)` becomes `gcd(6, 12 % 6)` = `gcd(6, 0)`
- **Step 4:** Base case `b == 0` reached -> Return `6`!

#### Safe Least Common Multiple (LCM)
The standard formula is `lcm(a, b) = (a * b) / gcd(a, b)`.

> [!WARNING]
> **Overflow Hazard:** If `a = 10^9` and `b = 10^9`, multiplying `a * b = 10^18` overflows 32-bit signed integers immediately (and larger inputs overflow 64-bit `long`).
> **Senior Safe Formula:** Divide first! `lcm(a, b) = (a / gcd(a, b)) * b`.

---

### Scaffold Level 2: Sieve of Eratosthenes — Why Start at `p^2`?

To generate all prime numbers up to `N`:
1. Initialize a boolean array `isPrime` of size `N + 1` with `true`. Mark `0` and `1` as `false`.
2. For `p = 2, 3, 4, ...` while `p * p <= N`:
   - If `isPrime[p]` is `true`:
     - Mark all multiples of `p` as `false`, **starting from `m = p * p`**.

#### Why start at `p * p`?
Consider `p = 5`:
- `5 * 2 = 10` was already crossed off by `2`.
- `5 * 3 = 15` was already crossed off by `3`.
- `5 * 4 = 20` was already crossed off by `2`.
- The first multiple of `5` that has **not** yet been eliminated by a smaller prime factor is `5 * 5 = 25`!

Starting at `p^2` eliminates redundant work and achieves the classic `O(N log log N)` runtime.

---

### Scaffold Level 3: Fast Modular Exponentiation (`O(log e)`)

**Problem:** Compute `b^e mod M` where `e = 10^9`. Naive repeated multiplication takes `10^9` iterations and times out.

#### The Binary Exponentiation Intuition
Represent the exponent `e` in binary:
- `13 = 8 + 4 + 1 = 0b1101`
- `b^13 = b^8 * b^4 * b^1`

At each step:
- If the lowest bit of `e` is `1` (`(e & 1) == 1`): multiply `base` into our running result: `result = (result * base) % M`.
- Square the base: `base = (base * base) % M`.
- Shift `e` right by 1: `e >>= 1`.

#### Hand Trace: `3^13 mod 10` (`e = 13 = 0b1101`)

Start with `result = 1`, `base = 3`, `exp = 13 (0b1101)`.

| Step | `exp` (Binary) | Lowest Bit (`exp & 1`) | Action on `result` | New `base` (`base^2 % 10`) | Next `exp` (`exp >> 1`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | `13` (`0b1101`) | `1` (Multiply) | `(1 * 3) % 10 = 3` | `(3 * 3) % 10 = 9` | `6` (`0b0110`) |
| **2** | `6` (`0b0110`) | `0` (Skip) | `3` (Unchanged) | `(9 * 9) % 10 = 1` | `3` (`0b0011`) |
| **3** | `3` (`0b0011`) | `1` (Multiply) | `(3 * 1) % 10 = 3` | `(1 * 1) % 10 = 1` | `1` (`0b0001`) |
| **4** | `1` (`0b0001`) | `1` (Multiply) | `(3 * 1) % 10 = 3` | `(1 * 1) % 10 = 1` | `0` (Done!) |

**Final Answer:** `3`, computed in **4 steps** instead of 13!

---

### Scaffold Level 4: Modular Multiplicative Inverse (Fermat's Little Theorem)

**Theorem:** If `P` is prime and `gcd(A, P) = 1`, then:
`A^(P - 1) ≡ 1 (mod P)`

Multiply both sides by `A^-1`:
`A^-1 ≡ A^(P - 2) (mod P)`

To divide `X` by `A` modulo prime `P`:
`(X / A) mod P ≡ (X * A^(P - 2)) mod P`

This solves modular division for combinations like `nCr mod (10^9 + 7)` in `O(log P)` time.

---

### 🧠 Pause & Predict Micro-Drill
**Question:** In C#, what is the output of `-7 % 3`?
*Take 5 seconds to think.*

**Answer:** **`-1`**! In C#, Java, and C++, `%` is the **remainder operator**, which preserves the sign of the numerator. In Python, `%` is the **floored modulo operator**, returning `2`. To guarantee non-negative modular values in C#, always normalize: `((val % mod) + mod) % mod`.

---

## 🎨 PILLAR 3: PRAGMATIC VISUAL MODELS

### Fast Binary Exponentiation State Machine

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start["🚀 Enter ModPow(base, exp, mod)"] --> LoopCheck{"exp &gt; 0?"}
    
    LoopCheck -->|"Yes"| BitCheck{"exp &amp; 1 == 1?<br/>(Lowest bit set?)"}
    BitCheck -->|"Yes"| Accumulate["⚡ Multiply into result:<br/>result = (result * base) % mod"]
    BitCheck -->|"No"| SquareBase["🔄 Square Base:<br/>base = (base * base) % mod"]
    Accumulate --> SquareBase
    
    SquareBase --> HalveExp["✂️ Halve Exponent:<br/>exp &gt;&gt;= 1"]
    HalveExp --> LoopCheck
    
    LoopCheck -->|"No: exp == 0"| ReturnRes["🏁 Return result<br/>Completed in O(log exp) time!"]

    classDef default fill:#f8f9fa,stroke:#37474f,stroke-width:2px,color:#263238
    classDef checkNode fill:#fff3e0,stroke:#e65100,stroke-width:2px,color:#bf360c
    classDef actionNode fill:#e1f5fe,stroke:#0288d1,stroke-width:2px,color:#01579b
    classDef winNode fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20

    class LoopCheck,BitCheck checkNode
    class Accumulate,SquareBase,HalveExp actionNode
    class ReturnRes winNode
```

---

## 🛑 PILLAR 4: THE ROOKIE TRAP ZONE

> [!WARNING]
> **Rookie Trap 1: Intermediate 64-Bit Multiplication Overflow**
> - **Problem:** Computing `(a * b) % mod` in C# where `mod = 3 * 10^9`.
> - **Why it Fails:** `a * b` can reach `9 * 10^18`, which is dangerously close to `long.MaxValue` (`9.22 * 10^18`) and overflows if `mod` is any larger. The product silently wraps into negative numbers and corrupts the remainder.
> - **Senior Fix:** When `mod > 2 * 10^9`, cast to `Int128` in .NET 7/8/9 before multiplying: `(long)(((Int128)a * b) % mod)`.

> [!WARNING]
> **Rookie Trap 2: Applying Fermat's Little Theorem to Composite Moduli**
> - **Problem:** Finding the modular inverse of `A` modulo `15` using `ModPow(A, 15 - 2, 15)`.
> - **Why it Fails:** `15` is **not** prime (`15 = 3 * 5`). Fermat's Little Theorem only holds when the modulus is prime. Using it on composite moduli returns wrong answers.
> - **Senior Fix:** For composite moduli, use the Extended Euclidean Algorithm to solve `a * x + m * y = gcd(a, m)`. If `gcd(a, m) != 1`, no modular inverse exists.

> [!WARNING]
> **Rookie Trap 3: Negative Remainder Bugs on Subtraction**
> - **Problem:** Computing `(a - b) % mod` in C# where `a = 3, b = 7, mod = 10`.
> - **Why it Fails:** `(3 - 7) % 10` evaluates to `-4`. Using `-4` as an array index throws an `IndexOutOfRangeException`.
> - **Senior Fix:** Always normalize negative remainders: `((a - b) % mod + mod) % mod`.

> [!WARNING]
> **Rookie Trap 4: Multiplying Before Dividing in LCM**
> - **Problem:** Writing `long lcm = (a * b) / Gcd(a, b);`.
> - **Why it Fails:** `a * b` can overflow 64-bit integer limits before the division happens.
> - **Senior Fix:** Always divide first: `(a / Gcd(a, b)) * b`.

---

## 🎙️ PILLAR 5: 45-MINUTE INTERVIEW TALK TRACK

When solving number theory problems in a FAANG interview, walk through these 6 checkpoints out loud:

1. **[00:00 - 05:00] Clarifying Constraints & Modulus Characteristics:**
   *"Let's clarify the numerical bounds: What is the value of the modulus `M` (for example, `10^9 + 7`)? Is `M` guaranteed to be prime? If prime, we can use Fermat's Little Theorem for `O(log M)` modular division; if composite, we need the Extended Euclidean Algorithm. Also, can intermediate products exceed 64-bit signed integers? If `mod <= 10^9`, `long` fits the square (`10^18 < 9 * 10^18`). If `mod > 3 * 10^9`, we must use `Int128` or safe multiplication."*
2. **[05:00 - 10:00] Deriving the Binary Exponentiation Approach:**
   *"To compute `b^e % M` in `O(log e)` rather than `O(e)` linear time, we break the exponent `e` into binary bits. At each step, if the lowest bit is `1` (`exp & 1 == 1`), we multiply the current `base` into `result`. Then we square `base` and shift `exp` right by `1`. The product `(result * base^exp) % M` stays constant throughout and finishes in `floor(log2(e)) + 1` steps."*
3. **[10:00 - 15:00] Justifying the Sieve Optimization:**
   *"When generating primes up to `N`, our outer loop only needs to run up to `sqrt(N)`. For any prime `p`, every smaller multiple `k * p` (where `k < p`) has already been crossed out by a prime factor smaller than `p`. Starting composite elimination at `p * p` avoids duplicate work and gives `O(N log log N)` runtime."*
4. **[15:00 - 35:00] Coding Implementation:**
   Write production C# or Python with overflow guards (`Int128`, divide-before-multiply in LCM) and non-negative modulo normalization.
5. **[35:00 - 40:00] Dry Run & Bounds Check:**
   Trace `Gcd(48, 18)`, `ModPow(3, 13, 10)`, and negative input normalization (`-7 % 3`).
6. **[40:00 - 45:00] Complexity Deconstruction:**
   *"`Gcd` runs in `O(log(min(a, b)))` time and `O(1)` space. The Sieve runs in `O(N log log N)` time and `O(N)` space. `ModPow` runs in `O(log exp)` time and `O(1)` auxiliary space. Fermat Inverse runs in `O(log mod)` time and `O(1)` space."*

---

## ⚡ PILLAR 6: PRODUCTION DUAL-LANGUAGE IMPLEMENTATIONS

### Production C# (.NET 8/9 — Safe Modular Math & Sieve)

```csharp
namespace DsaMastery.NumberTheory;

using System;

public static class NumberTheorySolvers
{
    // =========================================================================
    // 1. EUCLIDEAN GCD & SAFE LCM
    // Time: O(log(min(a, b))) | Space: O(1)
    // =========================================================================
    public static long Gcd(long a, long b)
    {
        while (b != 0)
        {
            long temp = b;
            b = a % b;
            a = temp;
        }
        return Math.Abs(a);
    }

    public static long Lcm(long a, long b)
    {
        if (a == 0 || b == 0) return 0;
        // Divide first to prevent (a * b) from overflowing 64-bit integers
        return Math.Abs((a / Gcd(a, b)) * b);
    }

    // =========================================================================
    // 2. TRIAL DIVISION PRIMALITY TEST
    // Time: O(sqrt(N)) | Space: O(1)
    // =========================================================================
    public static bool IsPrime(long n)
    {
        if (n < 2) return false;
        if (n % 2 == 0) return n == 2;
        if (n % 3 == 0) return n == 3;

        // Every prime > 3 has the form 6k - 1 or 6k + 1, so we step by 6
        for (long d = 5; d * d <= n; d += 6)
        {
            if (n % d == 0 || n % (d + 2) == 0)
            {
                return false;
            }
        }

        return true;
    }

    // =========================================================================
    // 3. SIEVE OF ERATOSTHENES (Prime Generation)
    // Time: O(N log log N) | Space: O(N)
    // =========================================================================
    public static bool[] Sieve(int limit)
    {
        if (limit < 0) return [];
        var isPrime = new bool[limit + 1];
        Array.Fill(isPrime, true);

        if (limit >= 0) isPrime[0] = false;
        if (limit >= 1) isPrime[1] = false;

        // Cast to long so p * p cannot overflow 32-bit int when limit is near int.MaxValue
        for (int p = 2; (long)p * p <= limit; p++)
        {
            if (isPrime[p])
            {
                // Start at p * p because smaller multiples (k * p, k < p) were already marked
                for (int m = p * p; m <= limit; m += p)
                {
                    isPrime[m] = false;
                }
            }
        }

        return isPrime;
    }

    // =========================================================================
    // 4. FAST MODULAR EXPONENTIATION (LeetCode 50 Pow(x, n) Concept)
    // Time: O(log exp) | Space: O(1)
    // =========================================================================
    public static long ModPow(long baseVal, long exp, long mod)
    {
        if (mod <= 0) throw new ArgumentOutOfRangeException(nameof(mod), "Modulus must be positive.");
        if (mod == 1) return 0;

        long result = 1;
        // Normalize negative baseVal into [0, mod - 1]
        baseVal = ((baseVal % mod) + mod) % mod;

        while (exp > 0)
        {
            if ((exp & 1) == 1)
            {
                // Use Int128 so intermediate products never overflow 64-bit long
                result = (long)(((Int128)result * baseVal) % mod);
            }

            baseVal = (long)(((Int128)baseVal * baseVal) % mod);
            exp >>= 1;
        }

        return result;
    }

    // =========================================================================
    // 5. MODULAR INVERSE VIA FERMAT'S LITTLE THEOREM
    // Requires: primeMod is strictly prime, gcd(val, primeMod) == 1.
    // Time: O(log primeMod) | Space: O(1)
    // =========================================================================
    public static long ModularInverse(long val, long primeMod)
    {
        long normalized = ((val % primeMod) + primeMod) % primeMod;
        if (normalized == 0)
        {
            throw new InvalidOperationException("Zero has no modular inverse.");
        }

        // By Fermat's Little Theorem: A^(P-2) mod P is the inverse of A mod P
        return ModPow(normalized, primeMod - 2, primeMod);
    }
}
```

---

### Production Python (3.11+ — Number Theory Toolkit)

```python
from __future__ import annotations
from typing import List


class NumberTheorySolvers:
    # =========================================================================
    # 1. EUCLIDEAN GCD & SAFE LCM
    # Time: O(log(min(a, b))) | Space: O(1)
    # =========================================================================
    @staticmethod
    def gcd(a: int, b: int) -> int:
        while b != 0:
            a, b = b, a % b
        return abs(a)

    @staticmethod
    def lcm(a: int, b: int) -> int:
        if a == 0 or b == 0:
            return 0
        # Divide first to keep intermediate values as small as possible
        return abs((a // NumberTheorySolvers.gcd(a, b)) * b)

    # =========================================================================
    # 2. TRIAL DIVISION PRIMALITY TEST
    # Time: O(sqrt(N)) | Space: O(1)
    # =========================================================================
    @staticmethod
    def is_prime(n: int) -> bool:
        if n < 2:
            return False
        if n % 2 == 0:
            return n == 2
        if n % 3 == 0:
            return n == 3

        # Every prime > 3 is of the form 6k +/- 1
        d = 5
        while d * d <= n:
            if n % d == 0 or n % (d + 2) == 0:
                return False
            d += 6

        return True

    # =========================================================================
    # 3. SIEVE OF ERATOSTHENES
    # Time: O(N log log N) | Space: O(N)
    # =========================================================================
    @staticmethod
    def sieve(limit: int) -> List[bool]:
        if limit < 0:
            return []
        is_prime = [True] * (limit + 1)
        if limit >= 0:
            is_prime[0] = False
        if limit >= 1:
            is_prime[1] = False

        p = 2
        while p * p <= limit:
            if is_prime[p]:
                # Start marking at p * p because smaller multiples were already marked
                for m in range(p * p, limit + 1, p):
                    is_prime[m] = False
            p += 1

        return is_prime

    # =========================================================================
    # 4. FAST MODULAR EXPONENTIATION
    # Time: O(log exp) | Space: O(1)
    # =========================================================================
    @staticmethod
    def mod_pow(base_val: int, exp: int, mod: int) -> int:
        if mod <= 0:
            raise ValueError("Modulus must be positive.")
        if mod == 1:
            return 0

        result = 1
        # Python's % operator always returns a non-negative remainder for positive mod
        base_val = base_val % mod

        while exp > 0:
            if exp & 1:
                result = (result * base_val) % mod
            base_val = (base_val * base_val) % mod
            exp >>= 1

        return result

    # =========================================================================
    # 5. MODULAR INVERSE (Fermat's Little Theorem)
    # Time: O(log prime_mod) | Space: O(1)
    # =========================================================================
    @staticmethod
    def modular_inverse(val: int, prime_mod: int) -> int:
        normalized = val % prime_mod
        if normalized == 0:
            raise ValueError("Zero has no modular inverse.")
        return NumberTheorySolvers.mod_pow(normalized, prime_mod - 2, prime_mod)
```

---

## 🔬 PERFORMANCE & COMPLEXITY DECONSTRUCTION

| Algorithm | Time Complexity | Auxiliary Space | Key Governing Property |
| :--- | :--- | :--- | :--- |
| **Euclidean GCD** | `O(log(min(a, b)))` | `O(1)` | Lamé's Theorem (worst case: consecutive Fibonacci pairs) |
| **Safe LCM** | `O(log(min(a, b)))` | `O(1)` | Divide before multiply eliminates integer overflow |
| **Trial Primality** | `O(sqrt(N))` | `O(1)` | Paired divisor symmetry across `sqrt(N)` |
| **Sieve of Eratosthenes** | `O(N log log N)` | `O(N)` | Harmonic sum of prime reciprocals up to `N` |
| **Fast ModPow** | `O(log exp)` | `O(1)` | Binary exponentiation bit-by-bit squaring |
| **Fermat Modular Inverse** | `O(log primeMod)` | `O(1)` | Fermat's Little Theorem: `A^(P-1) ≡ 1 (mod P)` |

---

## ⚔️ PRACTICE DRILLS & MASTERY PROBLEMS

| # | Problem | Source | Difficulty | Target Number Theory Concept |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Count Primes | LeetCode 204 | Medium | Sieve of Eratosthenes |
| 2 | Pow(x, n) | LeetCode 50 | Medium | Fast binary exponentiation with negative powers |
| 3 | Greatest Common Divisor of Strings | LeetCode 1071 | Easy | Euclidean GCD applied to string lengths |
| 4 | Super Pow | LeetCode 372 | Medium | Modular exponentiation with array exponent |
| 5 | Combinations nCr Modulo Prime | Classic | Medium | Precomputed factorials and Fermat modular inverse |

---

> 🧭 **Navigation:** [← Previous Day](Week_14_Day_02_Bitwise_Operations_Instructional.md) • [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [Next Day: Advanced Strings →](Week_14_Day_04_Advanced_Strings_Instructional.md)
