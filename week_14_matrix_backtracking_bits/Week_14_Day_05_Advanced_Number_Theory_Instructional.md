# 📘 WEEK 14 DAY 5: ADVANCED NUMBER THEORY, EULER'S TOTIENT & CRT — THE SENIOR PLAYBOOK

> 🧭 **Navigation:** [← Previous Day](Week_14_Day_04_Advanced_Strings_Instructional.md) • [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [Week Playbook →](WEEK_14_FULL_PLAYBOOK.md)
>
> 💡 **Instructor Note:** *Advanced Number Theory forms the mathematical backbone of modern cryptography (RSA, Elliptic Curves), distributed hash rings, and high-precision concurrent computing. In this module, we master Euler's Totient function, the Extended Euclidean Algorithm for composite modular inverses, and the Chinese Remainder Theorem (CRT).*

---

## 🎯 LEARNING OBJECTIVES

*By the end of this module, you will be able to:*

- 🎬 **Deconstruct** the 3-Clock Synchronizer metaphor to explain the Chinese Remainder Theorem (CRT) without academic jargon.
- 🧮 **Calculate** Euler's Totient function `phi(N)` in `O(sqrt(N))` for single queries and `O(N log log N)` using sieve precomputation.
- 📐 **Implement** the Extended Euclidean Algorithm to solve `A * x + B * y = gcd(A, B)` and derive modular inverses for composite moduli.
- ⚡ **Solve** systems of simultaneous modular equations using the Chinese Remainder Theorem in `O(K log M)` time.
- 🛡️ **Prevent** 64-bit integer overflow using Russian Peasant Safe Modular Multiplication (`O(log B)` additions).
- 🛑 **Avoid** the 4 classic rookie pitfalls: applying CRT on non-coprime moduli, negative modular inverse coefficients, brute-force totient GCD scans, and intermediate `M_i * y_i` product overflows.
- 🎙️ **Deliver** the exact verbal talk track to justify CRT and Extended GCD in a senior engineering interview.

---

## 🎬 PILLAR 1: THE 60-SECOND HOOK & EVERYDAY ANALOGIES

### Analogy 1: The 3-Clock Synchronizer (Chinese Remainder Theorem)

Imagine you are a detective investigating an automated bank vault. The vault has three independent rotary security clocks of different sizes:
- **Clock 1 (3-hour cycle):** Reads **2** (`x ≡ 2 (mod 3)`)
- **Clock 2 (5-hour cycle):** Reads **3** (`x ≡ 3 (mod 5)`)
- **Clock 3 (7-hour cycle):** Reads **2** (`x ≡ 2 (mod 7)`)

You need to know: **At which exact hour `x` was the vault breached?**

- **The Brute Force Approach:** You could test every hour from `0, 1, 2, 3, ...` until all three clocks match. However, if the combined cycle length is large (for example, `M ≈ 10^18`), a linear scan would take centuries of CPU time.
- **The Chinese Remainder Theorem (CRT):** Because the cycle lengths (`3, 5, 7`) are **pairwise coprime** (they share no common factors other than `1`), CRT guarantees that there is a **unique, exact hour `x`** modulo `3 * 5 * 7 = 105`. Using the Extended Euclidean Algorithm, CRT calculates `x = 23 (mod 105)` in under a microsecond.

> [!IMPORTANT]
> **Chinese Remainder Theorem (CRT):** A system of simultaneous modular congruences:
> `x ≡ a_1 (mod m_1)`, `x ≡ a_2 (mod m_2)`, ..., `x ≡ a_k (mod m_k)`
> has a **unique solution** modulo `M = m_1 * m_2 * ... * m_k`, provided that all moduli `m_i` are pairwise coprime (`gcd(m_i, m_j) = 1` for all `i != j`).

---

### Analogy 2: RSA Cryptography & The Coprime Gatekeeper (`phi(N)`)

In the RSA cryptosystem that secures your browser's HTTPS connections, public-key encryption and private-key decryption rely on **Euler's Totient function `phi(N)`**.

`phi(N)` counts how many integers in the range `[1 ... N]` are **coprime to `N`** (meaning they share no common factor with `N` other than `1`).

- If `P` is prime, every positive integer smaller than `P` is coprime to `P`, so **`phi(P) = P - 1`**.
- If `N = P * Q` (the product of two large primes), then **`phi(N) = (P - 1) * (Q - 1)`**.

**Euler's Totient Theorem** states that for any integer `A` coprime to `M`:

```text
A^(phi(M)) ≡ 1 (mod M)
```

This identity allows RSA to encrypt messages with a public key while guaranteeing that only the party holding the private prime factors `P` and `Q` can compute `phi(N)` and decrypt the ciphertext.

---

## 🪜 PILLAR 2: THE SCAFFOLDING LADDER & TOY NAPKIN TRACES

Let's break the Advanced Number Theory toolkit into three core engines and one overflow-safety helper:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Root["⚙️ Advanced Number Theory Toolkit"] --> Totient["🧮 1. Euler's Totient<br/>phi(N) prime product<br/>Time: O(sqrt(N))"]
    Root --> ExtGcd["📐 2. Extended Euclid<br/>a*x + b*y = gcd(a, b)<br/>Time: O(log(min(a, b)))"]
    Root --> CRT["⚡ 3. CRT Solver<br/>x = sum(a_i * M_i * y_i) mod M<br/>Time: O(K log M)"]

    classDef rootNode fill:#fff3e0,stroke:#e65100,stroke-width:2px,color:#bf360c
    classDef engineNode fill:#e1f5fe,stroke:#0288d1,stroke-width:2px,color:#01579b

    class Root rootNode
    class Totient,ExtGcd,CRT engineNode
```

---

### Scaffold Level 1: Euler's Totient Function `phi(N)`

To compute `phi(N)` without checking every number from `1` to `N`, we multiply `N` by `(1 - 1/p)` for each distinct prime factor `p` of `N`:

```text
phi(N) = N * product over distinct primes p | N of (1 - 1/p)
```

In integer arithmetic, multiplying a running `result` by `(1 - 1/p)` is simply `result -= result / p`, which avoids floating-point rounding errors entirely.

#### Toy Napkin Trace: `N = 36`
1. **Factorize `36`:** `36 = 2^2 * 3^2`, so the distinct prime factors are `p = 2` and `p = 3`.
2. **Apply the product formula:**
   - Start with `result = 36`.
   - Process `p = 2`: `result = 36 - 36 / 2 = 18`.
   - Process `p = 3`: `result = 18 - 18 / 3 = 12`.
3. **Verify:** There are exactly `12` integers in `[1 ... 36]` coprime to `36`:
   `{1, 5, 7, 11, 13, 17, 19, 23, 25, 29, 31, 35}`. All other `24` numbers share a factor of `2` or `3`.

---

### Scaffold Level 2: Extended Euclidean Algorithm

**Bézout's Identity** states that for any integers `a` and `b`, there exist integers `x` and `y` such that:

```text
a * x + b * y = gcd(a, b)
```

When `gcd(a, m) = 1`, this becomes `a * x + m * y = 1`, which means:

```text
a * x ≡ 1 (mod m)
```

Therefore, **`x` is the modular multiplicative inverse of `a` modulo `m`**—and unlike Fermat's Little Theorem, this works for **any modulus `m`**, even composite ones!

#### Hand Trace: `a = 35, b = 15`
1. **Forward Euclidean steps:**
   - `35 = 2 * 15 + 5`
   - `15 = 3 * 5 + 0` -> `gcd = 5`
2. **Backward substitution:**
   - `5 = 35 - 2 * 15`
   - `5 = 35 * (1) + 15 * (-2)` -> `x = 1`, `y = -2`
3. **Check:** `35 * (1) + 15 * (-2) = 35 - 30 = 5`.

---

### Scaffold Level 3: Chinese Remainder Theorem Step-by-Step

Let's solve the 3-Clock Synchronizer system:
1. `x ≡ 2 (mod 3)` (`a_1 = 2, m_1 = 3`)
2. `x ≡ 3 (mod 5)` (`a_2 = 3, m_2 = 5`)
3. `x ≡ 2 (mod 7)` (`a_3 = 2, m_3 = 7`)

#### Execution Steps:
1. **Total Modulus:** `M = 3 * 5 * 7 = 105`.
2. **Partial Moduli (`M_i = M / m_i`):**
   - `M_1 = 105 / 3 = 35`
   - `M_2 = 105 / 5 = 21`
   - `M_3 = 105 / 7 = 15`
3. **Modular Inverses (`y_i = M_i^(-1) mod m_i`):**
   - `35 * y_1 ≡ 1 (mod 3)` -> `2 * y_1 ≡ 1 (mod 3)` -> `y_1 = 2`
   - `21 * y_2 ≡ 1 (mod 5)` -> `1 * y_2 ≡ 1 (mod 5)` -> `y_2 = 1`
   - `15 * y_3 ≡ 1 (mod 7)` -> `1 * y_3 ≡ 1 (mod 7)` -> `y_3 = 1`
4. **Reconstruct `x = sum(a_i * M_i * y_i) (mod M)`:**
   - Term 1: `2 * 35 * 2 = 140`
   - Term 2: `3 * 21 * 1 = 63`
   - Term 3: `2 * 15 * 1 = 30`
   - Sum: `140 + 63 + 30 = 233`
   - `x = 233 mod 105 = 23`
5. **Verification:**
   - `23 mod 3 = 2` (Matches Clock 1)
   - `23 mod 5 = 3` (Matches Clock 2)
   - `23 mod 7 = 2` (Matches Clock 3)

---

### Scaffold Level 4: Russian Peasant Safe Modular Multiplication

When `M ≈ 10^18`, computing `(a * b) % M` directly in 64-bit signed integers (`long`) overflows before the modulo operator can run. We can compute `(a * b) % M` safely via binary addition in `O(log b)` time:

```csharp
long res = 0;
a %= mod;
while (b > 0)
{
    if ((b & 1) == 1) res = (res + a) % mod;
    a = (a * 2) % mod; // Shift and double modulo M
    b >>= 1;
}
return res;
```

---

### 🧠 Pause & Predict Micro-Drill
**Question:** What happens to the Chinese Remainder Theorem if the input moduli are NOT pairwise coprime (for example, `m_1 = 6, m_2 = 4`)?
*Take 5 seconds to think before reading the answer.*

**Answer:** Standard CRT **fails**! A solution might not even exist (for example, `x ≡ 1 (mod 6)` and `x ≡ 0 (mod 4)` has no integer solution because `x` cannot be both odd and even). Whenever `gcd(m_i, m_j) > 1`, you must use Generalized CRT with LCM merging and check consistency at each step.

---

## 🎨 PILLAR 3: PRAGMATIC VISUAL MODELS

### Chinese Remainder Theorem Reconstruction Pipeline

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start["📦 Input Congruences:<br/>x ≡ a_i (mod m_i)<br/>for i = 1 .. K"] --> CheckCoprime{"Are all m_i<br/>pairwise coprime?"}
    
    CheckCoprime -->|"No"| Reject["❌ Standard CRT Invalid<br/>(Requires Generalized CRT)"]
    CheckCoprime -->|"Yes"| CalcTotalM["⚡ 1. Calculate Total Modulus:<br/>M = m_1 * m_2 * ... * m_k"]
    
    CalcTotalM --> LoopEquations["🔄 2. For each equation i:<br/>M_i = M / m_i"]
    LoopEquations --> CalcInverse["🔍 3. Compute Modular Inverse:<br/>y_i = ModInverse(M_i, m_i)<br/>via Extended Euclidean Algorithm"]
    
    CalcInverse --> Reconstruct["🧮 4. Accumulate Weighted Terms:<br/>term_i = a_i * M_i * y_i (mod M)<br/>result = (result + term_i) (mod M)"]
    
    Reconstruct --> ReturnX["🏁 Unique Solution x in (0 .. M - 1)<br/>Satisfies all K congruences!"]

    classDef default fill:#f8f9fa,stroke:#37474f,stroke-width:2px,color:#263238
    classDef checkNode fill:#fff3e0,stroke:#e65100,stroke-width:2px,color:#bf360c
    classDef actionNode fill:#e1f5fe,stroke:#0288d1,stroke-width:2px,color:#01579b
    classDef rejectNode fill:#ffebee,stroke:#c62828,stroke-width:2px,color:#b71c1c
    classDef winNode fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20

    class CheckCoprime checkNode
    class CalcTotalM,LoopEquations,CalcInverse,Reconstruct actionNode
    class Reject rejectNode
    class ReturnX winNode
```

---

## 🛑 PILLAR 4: THE ROOKIE TRAP ZONE

> [!WARNING]
> **Rookie Trap 1: Forgetting to Normalize Negative Coefficients in Extended GCD**
> - **The Mistake:** Extended Euclidean Algorithm can return a negative coefficient such as `x = -2`, and the candidate returns `-2` directly as the modular inverse.
> - **Why It Fails:** In C#, `-2 % 5` evaluates to `-2`, not `3`. Negative inverses corrupt array indexing, hashing, and subsequent modular products.
> - **Senior Architect Fix:** Always normalize the result into `[0 ... m - 1]` using `((x % m) + m) % m`. For `x = -2, m = 5`, `((-2 % 5) + 5) % 5 = 3`.

> [!WARNING]
> **Rookie Trap 2: Applying Standard CRT on Non-Coprime Moduli**
> - **The Mistake:** Running standard CRT on `m_1 = 4, m_2 = 6`.
> - **Why It Fails:** Since `gcd(4, 6) = 2 != 1`, `M_1 = 24 / 4 = 6`, and computing the modular inverse of `6` modulo `4` fails because `gcd(6, 4) = 2`. No modular inverse exists!
> - **Senior Architect Fix:** Verify `gcd(M_i, m_i) == 1` (which confirms pairwise coprimality) before computing the inverse, or switch to Generalized CRT if moduli can share factors.

> [!WARNING]
> **Rookie Trap 3: Brute-Force Totient GCD Scanning**
> - **The Mistake:** Computing `phi(N)` by looping `for (int i = 1; i <= n; i++) if (Gcd(i, n) == 1) count++;`.
> - **Why It Fails:** Running `N` GCD calculations costs `O(N log N)`. For `N = 10^12`, this times out immediately.
> - **Senior Architect Fix:** Use prime factorization in `O(sqrt(N))` and apply `result -= result / p` for each distinct prime factor `p`.

> [!WARNING]
> **Rookie Trap 4: Intermediate Product Overflow in CRT Reconstruction**
> - **The Mistake:** Writing `long term = a[i] * M_i * y_i;` in 64-bit integer arithmetic.
> - **Why It Fails:** If `M_i ≈ 10^9`, `y_i ≈ 10^9`, and `a_i ≈ 10^9`, multiplying all three reaches `10^27`, completely overflowing the 64-bit signed integer limit (`~9 * 10^18`).
> - **Senior Architect Fix:** Use `Int128` in .NET 7/8/9 or `SafeMultiply(SafeMultiply(a[i], M_i, M), y_i, M)`.

---

## 🎙️ PILLAR 5: 45-MINUTE INTERVIEW TALK TRACK

When explaining Advanced Number Theory in a FAANG interview, structure your delivery cleanly across the 45-minute arc:

1. **[00:00 - 05:00] Identifying Problem Type & Invariants:**
   "Let's identify the core mathematical structure: we have a system of simultaneous modular congruence equations. First, let me verify whether the moduli are guaranteed to be pairwise coprime. If they are, the Chinese Remainder Theorem guarantees a unique solution modulo the product `M = m_1 * m_2 * ... * m_k` in `O(K log M)` time. If any pair shares a common divisor, standard CRT does not apply and we would need generalized congruence merging."
2. **[05:00 - 10:00] Explaining the Extended Euclidean Algorithm:**
   "To compute the modular inverse of each partial modulus `M_i` modulo `m_i` where `m_i` may be composite, Fermat's Little Theorem is invalid because it requires a prime modulus. Instead, I will use the Extended Euclidean Algorithm to compute Bézout coefficients satisfying `M_i * x + m_i * y = gcd(M_i, m_i) = 1`. The coefficient `x` gives our exact modular inverse, which I'll normalize into `[0 ... m_i - 1]`."
3. **[10:00 - 15:00] Overflow Prevention Architecture:**
   "Because the total modulus `M` can reach `10^18`, multiplying `a_i * M_i * y_i` directly would overflow a 64-bit signed integer. In C#, I'll cast intermediate products to `Int128` (or use Russian Peasant Safe Multiplication in `O(log B)` bitwise shifts) to prevent numerical corruption."
4. **[15:00 - 35:00] Coding Implementation:**
   Implement `ExtendedGcd`, `ModInverseComposite`, and `SolveCrt` in production C# or Python with clear guard clauses.
5. **[35:00 - 40:00] Dry Run on the 3-Clock Puzzle:**
   Trace `x ≡ 2 (mod 3)`, `x ≡ 3 (mod 5)`, `x ≡ 2 (mod 7)` to verify the reconstructed solution `x = 23 (mod 105)`.
6. **[40:00 - 45:00] Complexity Deconstruction:**
   "Extended GCD runs in `O(log(min(a, b)))` time and `O(1)` auxiliary space (or `O(log(min(a, b)))` recursion stack). Euler's Totient runs in `O(sqrt(N))` time for a single query and `O(N log log N)` with a sieve. CRT runs in `O(K log M)` time and `O(1)` auxiliary space."

---

## ⚡ PILLAR 6: PRODUCTION DUAL-LANGUAGE IMPLEMENTATIONS

### Production C# (.NET 8/9 — `Int128`, Extended GCD & Safe CRT)

```csharp
namespace DsaMastery.AdvancedNumberTheory;

using System;

public static class AdvancedNumberTheorySolvers
{
    // =========================================================================
    // 1. EULER'S TOTIENT FUNCTION PHI(N)
    // Time: O(sqrt(N)) | Space: O(1)
    // =========================================================================
    public static long GetTotient(long n)
    {
        if (n <= 0) return 0;

        long result = n;
        long temp = n;

        // Trial division up to sqrt(temp) extracts all prime factors <= sqrt(n)
        for (long p = 2; p * p <= temp; p++)
        {
            if (temp % p == 0)
            {
                // Apply (1 - 1/p) without floating-point arithmetic
                result -= result / p;
                while (temp % p == 0)
                {
                    temp /= p;
                }
            }
        }

        // If temp > 1, the remaining value is a single prime factor > sqrt(n)
        if (temp > 1)
        {
            result -= result / temp;
        }

        return result;
    }

    // =========================================================================
    // 2. EXTENDED EUCLIDEAN ALGORITHM & COMPOSITE MODULAR INVERSE
    // Solves: a * x + b * y = gcd(a, b)
    // Time: O(log(min(a, b))) | Space: O(log(min(a, b))) recursion stack
    // =========================================================================
    public static long ExtendedGcd(long a, long b, out long x, out long y)
    {
        if (b == 0)
        {
            x = 1;
            y = 0;
            return a;
        }

        long g = ExtendedGcd(b, a % b, out long x1, out long y1);
        x = y1;
        y = x1 - (a / b) * y1;
        return g;
    }

    public static long ModInverseComposite(long a, long mod)
    {
        if (mod <= 1) throw new ArgumentOutOfRangeException(nameof(mod), "Modulus must be > 1.");

        long g = ExtendedGcd(a, mod, out long x, out _);
        if (g != 1)
        {
            return -1; // Inverse does not exist because a and mod are not coprime
        }

        // Normalize potentially negative Bezout coefficient x into [0 .. mod - 1]
        return ((x % mod) + mod) % mod;
    }

    // =========================================================================
    // 3. CHINESE REMAINDER THEOREM (CRT) SOLVER
    // Time: O(K log M) | Space: O(1)
    // =========================================================================
    public static long SolveCrt(long[] remainders, long[] moduli)
    {
        ArgumentNullException.ThrowIfNull(remainders);
        ArgumentNullException.ThrowIfNull(moduli);
        if (remainders.Length != moduli.Length || moduli.Length == 0)
        {
            throw new ArgumentException("Arrays must have identical non-zero lengths.");
        }

        int k = moduli.Length;
        long totalM = 1;

        for (int i = 0; i < k; i++)
        {
            if (moduli[i] <= 1) throw new ArgumentOutOfRangeException(nameof(moduli), "All moduli must be > 1.");
            totalM *= moduli[i];
        }

        long result = 0;

        for (int i = 0; i < k; i++)
        {
            long partialM = totalM / moduli[i];
            long inverse = ModInverseComposite(partialM, moduli[i]);

            if (inverse == -1)
            {
                throw new InvalidOperationException("Moduli are not pairwise coprime; standard CRT fails.");
            }

            // Use Int128 (.NET 7+) to prevent 64-bit integer multiplication overflow
            Int128 term = (Int128)remainders[i] * partialM % totalM;
            term = term * inverse % totalM;

            result = (long)((result + term) % totalM);
        }

        return (result + totalM) % totalM;
    }

    // =========================================================================
    // 4. RUSSIAN PEASANT SAFE MODULAR MULTIPLICATION
    // Computes (a * b) % mod in O(log b) additions with zero overflow risk.
    // =========================================================================
    public static long SafeMultiply(long a, long b, long mod)
    {
        long res = 0;
        a = ((a % mod) + mod) % mod;

        while (b > 0)
        {
            if ((b & 1) == 1)
            {
                res = (res + a) % mod;
            }

            a = (a * 2) % mod;
            b >>= 1;
        }

        return res;
    }
}
```

---

### Production Python (3.11+ — Extended GCD & CRT)

```python
from __future__ import annotations
from typing import List, Tuple


class AdvancedNumberTheorySolvers:
    # =========================================================================
    # 1. EULER'S TOTIENT FUNCTION PHI(N)
    # Time: O(sqrt(N)) | Space: O(1)
    # =========================================================================
    @staticmethod
    def get_totient(n: int) -> int:
        if n <= 0:
            return 0

        result = n
        temp = n
        p = 2

        while p * p <= temp:
            if temp % p == 0:
                # Apply (1 - 1/p) using integer division to stay exact
                result -= result // p
                while temp % p == 0:
                    temp //= p
            p += 1

        # Any remaining factor > 1 is prime and > sqrt(n)
        if temp > 1:
            result -= result // temp

        return result

    # =========================================================================
    # 2. EXTENDED EUCLIDEAN ALGORITHM & MODULAR INVERSE
    # =========================================================================
    @staticmethod
    def extended_gcd(a: int, b: int) -> Tuple[int, int, int]:
        """Returns (gcd, x, y) such that a * x + b * y = gcd(a, b)."""
        if b == 0:
            return a, 1, 0
        g, x1, y1 = AdvancedNumberTheorySolvers.extended_gcd(b, a % b)
        return g, y1, x1 - (a // b) * y1

    @staticmethod
    def mod_inverse(a: int, mod: int) -> int:
        if mod <= 1:
            raise ValueError("Modulus must be > 1.")
        g, x, _ = AdvancedNumberTheorySolvers.extended_gcd(a, mod)
        if g != 1:
            return -1  # No inverse exists when a and mod share a factor
        return (x % mod + mod) % mod

    # =========================================================================
    # 3. CHINESE REMAINDER THEOREM SOLVER
    # Time: O(K log M) | Space: O(1)
    # =========================================================================
    @staticmethod
    def solve_crt(remainders: List[int], moduli: List[int]) -> int:
        if len(remainders) != len(moduli) or not moduli:
            raise ValueError("Arrays must have identical non-zero lengths.")

        total_m = 1
        for m in moduli:
            if m <= 1:
                raise ValueError("All moduli must be > 1.")
            total_m *= m

        result = 0
        for rem, mod in zip(remainders, moduli):
            partial_m = total_m // mod
            inv = AdvancedNumberTheorySolvers.mod_inverse(partial_m, mod)
            if inv == -1:
                raise ValueError("Moduli are not pairwise coprime; CRT fails.")

            # Python ints have arbitrary precision, so intermediate products do not overflow
            term = (rem * partial_m * inv) % total_m
            result = (result + term) % total_m

        return result
```

---

## 🔬 PERFORMANCE & COMPLEXITY DECONSTRUCTION

| Algorithm | Time Complexity | Auxiliary Space | Key Mathematical Guarantee |
| :--- | :--- | :--- | :--- |
| **Euler's Totient `phi(N)`** | `O(sqrt(N))` | `O(1)` | Distinct prime factorization |
| **Totient Sieve** | `O(N log log N)` | `O(N)` | Precomputes totients up to limit |
| **Extended Euclidean** | `O(log(min(a, b)))` | `O(log(min(a, b)))` | Bézout identity `a * x + b * y = gcd(a, b)` |
| **Chinese Remainder Theorem** | `O(K log M)` | `O(1)` | Unique solution modulo `M = m_1 * ... * m_k` |
| **Safe Modular Multiply** | `O(log b)` | `O(1)` | Bitwise add-and-double eliminates overflow |

---

## ⚔️ PRACTICE DRILLS & MASTERY PROBLEMS

| # | Problem | Source | Difficulty | Target Concept |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Super Pow | LeetCode 372 | Medium | Euler's Totient Theorem: `A^(phi(M)) ≡ 1 (mod M)` |
| 2 | Smallest String Starting From Leaf | LeetCode 988 | Medium | Modular string hash collisions |
| 3 | Extended GCD Solver | Classic | Medium | Bézout identity and negative coefficient normalization |
| 4 | Chinese Remainder Theorem | Classic | Hard | Simultaneous congruence reconstruction |

---

> 🧭 **Navigation:** [← Previous Day](Week_14_Day_04_Advanced_Strings_Instructional.md) • [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [Week Playbook →](WEEK_14_FULL_PLAYBOOK.md)
