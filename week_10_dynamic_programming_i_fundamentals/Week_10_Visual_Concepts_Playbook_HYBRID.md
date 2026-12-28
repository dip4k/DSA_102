# 📊 WEEK 10: DYNAMIC PROGRAMMING I - VISUAL CONCEPTS PLAYBOOK (HYBRID)

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
> 
> 💡 **Instructor Note:** *Think of this playbook as your visual field guide to Dynamic Programming. We will start with everyday physical analogies, trace how brute-force recursion turns into fast tables, and back every core archetype with runnable, interview-ready C# and Python code.*

---

**Document Type:** Visual Learning Resource & Reference Guide
**Scope:** Week 10 (Days 01-05) — Dynamic Programming Fundamentals
**Target:** Visual learners, interview preparation, concept reinforcement

---

## 📑 TABLE OF CONTENTS

1. **Visual Concept Maps** — The big picture and everyday analogies
2. **Algorithm Flow Diagrams** — From Naive recursion to fast DP + code
3. **DP Table Visualizations** — State evolution, walkthroughs, and dual-language code
4. **Comparison Charts** — Top-Down vs. Bottom-Up trade-offs
5. **Decision Trees** — How to spot the right DP pattern in seconds
6. **Complexity Cheat Sheets** — Time, Auxiliary Space, and Output Space reference
7. **Pattern Recognition & Talk Track** — What to say out loud in an interview
8. **Real-World Application Maps** — How DP powers production software
9. **Quick Reference Summary Tables** — State definitions and problem mappings
10. **Study Guide, Edge-Case Dry Runs & Debugging Checklist** — Practice roadmap and verification

---

## 🗺️ PART 1: VISUAL CONCEPT MAPS

### 1.1 The DP Landscape — Week 10 Overview

Dynamic Programming (DP) often sounds intimidating in textbooks, but at its heart it is just **remembering past answers so you never solve the same subproblem twice**. Across Week 10, you and I build that skill one layer at a time:

- 📅 **Day 1 — Recursion & Memoization (Top-Down vs. Bottom-Up):** You learn how to spot repeated work in a recursive tree and cache results like writing answers on sticky notes.
- 📅 **Day 2 — 1D Dynamic Programming (House Robber, Coin Change):** You move from a call stack to a simple 1D row where each step looks back at one or more earlier answers.
- 📅 **Day 3 — 2D Grid DP (Unique Paths, Minimum Path Sum):** You expand the 1D row into a 2D map, tracking how many ways or how much cost it takes to reach cell `(r, c)`.
- 📅 **Day 4 — Subsequence & Knapsack (LIS, 0/1 Knapsack):** You tackle selection and ordering problems where you decide whether to include or skip each item under a constraint.
- 📅 **Day 5 — Action-State DP (Stock Trading with Cooldown):** You track not just *where* you are in the array, but *what mode* you are currently in (for example, holding a stock, resting, or cooling down).

### 1.2 The Four Pillars of DP (Everyday Physical Analogies)

Before we write a single line of code, let's anchor the four pillars of DP in everyday intuition:

1. **Optimal Substructure (Building with Lego Bricks):** If you want the cheapest flight from Seattle to Miami with a layover in Chicago, you need the cheapest leg from Seattle to Chicago plus the cheapest leg from Chicago to Miami. A big optimal answer is built directly from optimal smaller answers.
2. **Overlapping Subproblems (Sticky-Note Bookmarking):** Imagine someone asks you for `1 + 1 + 1 + 1 + 1`. You count to `5`. If they immediately add `+ 1` to the end, you do not recount from `1`—you remember `5` and say `6`. DP works the same way: when two branches ask the exact same question, you look up the sticky note instead of redoing the work.
3. **Precise State Definition (Your GPS Coordinates):** A DP state is the smallest set of numbers that tells you everything you need to make the next choice. On a road trip, your GPS coordinates `(row, col)` tell you where you are without needing the entire history of turns you took to get there.
4. **Transition Rule & Base Cases (The Step-by-Step Rule and Starting Line):** Every DP needs two things to run: a **starting line** (trivial base cases like `0` steps or an empty bag) and a **transition rule** that explains how to compute the current answer from earlier answers.

### 1.3 DP Approach Selection Tree

When you read an interview problem, you do not want to guess blindly. Walk through this quick three-question filter to confirm whether DP is the right tool:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef start fill:#e1f5fe,stroke:#0288d1,color:#01579b,stroke-width:2px
    classDef test fill:#fff3e0,stroke:#f57c00,color:#e65100,stroke-width:1.5px
    classDef result fill:#e8f5e9,stroke:#388e3c,color:#1b5e20,stroke-width:2px
    classDef no fill:#ffebee,stroke:#d32f2f,color:#b71c1c,stroke-width:1.5px

    R["📦 Problem Given"]:::start
    R --> T1{"Overlapping<br/>Subproblems?"}:::test
    T1 -->|"No"| N1["❌ Not DP<br/>Try Greedy or<br/>Divide & Conquer"]:::no
    T1 -->|"Yes"| T2{"Optimal<br/>Substructure?"}:::test
    T2 -->|"No"| N2["❌ Try<br/>Backtracking /<br/>Brute Force"]:::no
    T2 -->|"Yes"| T3{"Does Greedy Choice<br/>Hold?"}:::test
    T3 -->|"Yes"| N3["⚡ Use Greedy<br/>O(N) or O(N log N)"]:::result
    T3 -->|"No"| DP["✅ Dynamic<br/>Programming<br/>(Memo or Table)"]:::result
```

---

## 🔄 PART 2: ALGORITHM FLOW DIAGRAMS

### 2.1 Fibonacci — From Exponential Tree to Linear Chain

- **Clarifying Bounds:** Given `n` where `0 <= n <= 45` (so the result fits in a 32-bit signed integer; for larger `n`, clarify whether `long` / `BigInteger` or modulo `10^9 + 7` is required).
- **Naive Baseline:** Recursively compute `fib(n - 1) + fib(n - 2)` in `O(2^N)` time and `O(N)` call-stack space.
- **Bottleneck:** Notice how `fib(3)` and `fib(2)` are recomputed from scratch across multiple branches.
- **Pattern Pivot & Visual Proof:** By caching each `fib(k)` the first time we compute it—or filling values iteratively from `0` up to `n`—every number is computed **exactly once**, collapsing the branching tree into a straight `O(N)` line.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef naive fill:#ffebee,stroke:#d32f2f,color:#b71c1c,stroke-width:1.5px
    classDef memo fill:#e8f5e9,stroke:#388e3c,color:#1b5e20,stroke-width:2px

    subgraph Naive["❌ Naive Recursion: O(2^N) Exponential Redundancy"]
        F5["fib(5)"]:::naive
        F4A["fib(4)"]:::naive
        F3A["fib(3) Redundant"]:::naive
        F3B["fib(3) Redundant"]:::naive
        F2A["fib(2) Redundant x3"]:::naive
        F5 --> F4A & F3A
        F4A --> F3B & F2A
    end

    subgraph DP["✅ With Memoization / Tabulation: O(N) Linear Time"]
        D0["Compute fib(0..1)<br/>Base cases"]:::memo
        D0 --> D2["Compute fib(2) = 1"]:::memo
        D2 --> D3["Compute fib(3) = 2"]:::memo
        D3 --> D4["Compute fib(4) = 3"]:::memo
        D4 --> D5["Compute fib(5) = 5<br/>Each state solved ONCE"]:::memo
    end
```

### 2.2 Climbing Stairs — Step-by-Step Progression

- **Clarifying Bounds:** Given `n` stairs (`1 <= n <= 45`), you can climb `1` or `2` steps at a time.
- **Naive Baseline:** Explore every combination of 1-step and 2-step jumps (`O(2^N)` time, `O(N)` stack space).
- **Bottleneck:** Reaching stair `i` from stair `i - 1` or `i - 2` repeats the exact same downstream counts for every prior path.
- **Intuitive Hook:** Stand on stair `i` and look behind you. You could only have landed here from `i - 1` (by taking 1 step) or from `i - 2` (by taking 2 steps). So the total ways to reach stair `i` is simply `ways(i - 1) + ways(i - 2)`.

Let's trace `n = 4` stairs step by step:

- **Step 0 (Initialize):** Create `dp` of size `5`, where `dp[i]` means the number of distinct ways to reach stair `i`. Start with `[0, 0, 0, 0, 0]`.
- **Step 1 (Base cases):** Set `dp[0] = 1` (1 way to stand at the bottom: do nothing) and `dp[1] = 1` (1 way to reach stair 1: take one 1-step). State: `[1, 1, 0, 0, 0]`.
- **Step 2 (Fill `i = 2`):** Arrive from stair `0` (+2 steps) or stair `1` (+1 step): `dp[2] = dp[1] + dp[0] = 1 + 1 = 2` (`1+1`, `2`). State: `[1, 1, 2, 0, 0]`.
- **Step 3 (Fill `i = 3`):** Arrive from stair `1` (+2 steps) or stair `2` (+1 step): `dp[3] = dp[2] + dp[1] = 2 + 1 = 3` (`1+1+1`, `1+2`, `2+1`). State: `[1, 1, 2, 3, 0]`.
- **Step 4 (Fill `i = 4`):** Arrive from stair `2` (+2 steps) or stair `3` (+1 step): `dp[4] = dp[3] + dp[2] = 3 + 2 = 5`. State: `[1, 1, 2, 3, 5]`.

| Step | Stair `i` | Calculation (`dp[i-1] + dp[i-2]`) | Paths Reaching `i` | `dp` Snapshot |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `0, 1` | Base cases | `{}`, `{1}` | `[1, 1, 0, 0, 0]` |
| 2 | `2` | `1 + 1 = 2` | `{1+1, 2}` | `[1, 1, 2, 0, 0]` |
| 3 | `3` | `2 + 1 = 3` | `{1+1+1, 1+2, 2+1}` | `[1, 1, 2, 3, 0]` |
| 4 | `4` | `3 + 2 = 5` | `{1+1+1+1, 1+1+2, 1+2+1, 2+1+1, 2+2}` | `[1, 1, 2, 3, 5]` |

Because each step only looks at the previous two values, we can drop the array completely and keep just two variables (`prev1`, `prev2`) for `O(1)` auxiliary space.

#### 💻 Climbing Stairs — Dual-Language Code (C# & Python)

```csharp
using System;

public class ClimbingStairsSolver
{
    // Time: O(N) | Auxiliary Space: O(1) | Output Space: O(1)
    public static int ClimbStairs(int n)
    {
        // Guard clause: 0 or negative stairs has 0 steps to climb;
        // 1 stair has exactly 1 way, 2 stairs has 2 ways.
        if (n <= 0) return 0;
        if (n == 1) return 1;

        // prev2 = ways(i - 2), prev1 = ways(i - 1)
        int prev2 = 1; // ways(0)
        int prev1 = 1; // ways(1)

        for (int i = 2; i <= n; i++)
        {
            // Every path to stair i arrives either from i-1 (1 step) or i-2 (2 steps)
            int current = prev1 + prev2;
            prev2 = prev1;
            prev1 = current;
        }

        return prev1;
    }

    public static void Main()
    {
        Console.WriteLine($"ClimbStairs(4) = {ClimbStairs(4)}"); // Expected: 5
        Console.WriteLine($"ClimbStairs(1) = {ClimbStairs(1)}"); // Expected: 1
        Console.WriteLine($"ClimbStairs(0) = {ClimbStairs(0)}"); // Expected: 0
    }
}
```

```python
def climb_stairs(n: int) -> int:
    """
    Time: O(N) | Auxiliary Space: O(1) | Output Space: O(1)
    """
    # Guard clause for non-positive or base inputs
    if n <= 0:
        return 0
    if n == 1:
        return 1

    # Rolling state variables replace the full O(N) dp array
    prev2 = 1  # ways to stand at stair 0
    prev1 = 1  # ways to reach stair 1

    for _ in range(2, n + 1):
        # Current stair combines ways from 1 step below and 2 steps below
        current = prev1 + prev2
        prev2, prev1 = prev1, current

    return prev1


if __name__ == "__main__":
    print(f"climb_stairs(4) = {climb_stairs(4)}")  # Expected: 5
    print(f"climb_stairs(1) = {climb_stairs(1)}")  # Expected: 1
    print(f"climb_stairs(0) = {climb_stairs(0)}")  # Expected: 0
```

### 2.3 0/1 Knapsack — Decision Tree & DP Table

- **Clarifying Bounds:** Given `N` items (`1 <= N <= 10^3`), each with non-negative `weight[i]` and `value[i]`, and a knapsack capacity `W` (`0 <= W <= 10^4`). Each item can be taken **at most once** (0 or 1 times).
- **Naive Baseline:** Try all `2^N` subsets (take or skip each item) in `O(2^N)` time.
- **Bottleneck:** Different combinations of earlier items often leave the exact same remaining capacity `cap`, forcing brute force to re-solve the same remaining items for the same `cap`.
- **Intuitive Hook:** Imagine packing a carry-on suitcase with a 5 kg limit. At each item, you only need to know one thing about your past choices: *how much weight budget is left*. If taking Item 1 (weight 3, value 4) leaves 2 kg, you just look up the best value you could pack into 2 kg using earlier items!

Let's visualize `Items = [(w:2, v:3), (w:3, v:4)]`, `Capacity = 5`:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef root fill:#e1f5fe,stroke:#0288d1,color:#01579b,stroke-width:2px
    classDef branch fill:#fff3e0,stroke:#f57c00,color:#e65100,stroke-width:1.5px
    classDef best fill:#e8f5e9,stroke:#388e3c,color:#1b5e20,stroke-width:2px
    classDef pruned fill:#ffebee,stroke:#d32f2f,color:#b71c1c,stroke-width:1.5px

    R["🎒 Start: cap = 5, val = 0"]:::root
    R -->|"Take Item 0 (w=2, v=3)"| T0["cap = 3, val = 3"]:::branch
    R -->|"Skip Item 0"| S0["cap = 5, val = 0"]:::branch
    T0 -->|"Take Item 1 (w=3, v=4)"| T01["✅ cap = 0, val = 7"]:::best
    T0 -->|"Skip Item 1"| T0S["cap = 3, val = 3"]:::branch
    S0 -->|"Take Item 1 (w=3, v=4)"| S01["cap = 2, val = 4"]:::branch
    S0 -->|"Skip Item 1"| S0S["cap = 5, val = 0"]:::pruned
```

Now let's watch the Bottom-Up DP table fill for capacities `0` through `5`, where `dp[i][w]` is the maximum value using items `0..i` within capacity `w`:

| Item Considered | `w = 0` | `w = 1` | `w = 2` | `w = 3` | `w = 4` | `w = 5` | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Item 0 (`w=2, v=3`)** | `0` | `0` | `3` | `3` | `3` | `3` | Fits starting at `w = 2` |
| **Item 1 (`w=3, v=4`)** | `0` | `0` | `3` | `4` | `4` | **`7`** | At `w=5`: `max(3, 4 + dp[0][2]) = 7` |

- **Why Reverse Iteration Works in 1D:** If we collapse the 2D table into a single 1D array `dp[0..W]`, we iterate `w` **downwards** from `W` to `weight[i]`. That guarantees `dp[w - weight[i]]` still holds the value from the *previous* item row, preventing us from accidentally using the same item twice.

#### 💻 0/1 Knapsack — Dual-Language Code (C# & Python)

```csharp
using System;

public class KnapsackSolver
{
    // Time: O(N * W) | Auxiliary Space: O(W) | Output Space: O(1)
    public static int Knapsack01(int[] weights, int[] values, int capacity)
    {
        // Guard clauses for empty items or zero capacity
        if (weights == null || values == null || weights.Length == 0 || capacity <= 0)
        {
            return 0;
        }

        int n = weights.Length;
        int[] dp = new int[capacity + 1];

        for (int i = 0; i < n; i++)
        {
            int w = weights[i];
            int v = values[i];

            // Skip items heavier than the entire knapsack
            if (w > capacity) continue;

            // Iterate BACKWARDS so each item is used at most once (0/1 constraint).
            // Reading dp[cap - w] reads the previous item's state before overwriting.
            for (int cap = capacity; cap >= w; cap--)
            {
                dp[cap] = Math.Max(dp[cap], dp[cap - w] + v);
            }
        }

        return dp[capacity];
    }

    public static void Main()
    {
        int[] weights = { 2, 3 };
        int[] values = { 3, 4 };
        Console.WriteLine($"Knapsack01(cap=5) = {Knapsack01(weights, values, 5)}"); // Expected: 7
        Console.WriteLine($"Knapsack01(cap=1) = {Knapsack01(weights, values, 1)}"); // Expected: 0
    }
}
```

```python
from typing import List


def knapsack_01(weights: List[int], values: List[int], capacity: int) -> int:
    """
    Time: O(N * W) | Auxiliary Space: O(W) | Output Space: O(1)
    """
    # Guard clauses for empty inputs or non-positive capacity
    if not weights or not values or capacity <= 0:
        return 0

    dp = [0] * (capacity + 1)

    for w, v in zip(weights, values):
        if w > capacity:
            continue

        # Traverse capacity backwards so dp[cap - w] still reflects
        # the state BEFORE considering the current item (prevents reuse).
        for cap in range(capacity, w - 1, -1):
            dp[cap] = max(dp[cap], dp[cap - w] + v)

    return dp[capacity]


if __name__ == "__main__":
    print(f"knapsack_01(cap=5) = {knapsack_01([2, 3], [3, 4], 5)}")  # Expected: 7
    print(f"knapsack_01(cap=1) = {knapsack_01([2, 3], [3, 4], 1)}")  # Expected: 0
```

---

## 📊 PART 3: DP TABLE VISUALIZATIONS

### 3.1 Edit Distance (Levenshtein) — Complete State Evolution

- **Clarifying Bounds:** Given two strings `word1` (length `M`) and `word2` (length `N`), where `0 <= M, N <= 500`. Allowed operations: **Insert**, **Delete**, or **Replace** one character (each costs `1`).
- **Naive Baseline:** Branch into 3 recursive choices whenever characters differ: `O(3^(M + N))` exponential time.
- **Bottleneck:** Aligning suffixes `(i, j)` gets recomputed across different edit sequences.
- **Intuitive Hook:** Imagine editing `word1[0..i-1]` into `word2[0..j-1]` on a grid. Moving **down** deletes a char from `word1`, moving **right** inserts a char from `word2`, and moving **diagonally** either matches for free (when `word1[i-1] == word2[j-1]`) or replaces for `+1`.

Let's trace transforming `"CAT"` into `"DOG"`:

- **Step 0 (Base Cases):** Row `0` (`""` to `"DOG"`) requires `0, 1, 2, 3` insertions. Column `0` (`"CAT"` to `""`) requires `0, 1, 2, 3` deletions.
- **Step 1 (Row 1 — `'C'`):** Compare `'C'` against `'D'`, `'O'`, `'G'`. None match, so each cell takes `1 + min(up, left, diagonal)`: `(1,1)=1`, `(1,2)=2`, `(1,3)=3`.
- **Step 2 (Row 2 — `'A'`):** Compare `'A'` against `'D'`, `'O'`, `'G'`: `(2,1)=2`, `(2,2)=2`, `(2,3)=3`.
- **Step 3 (Row 3 — `'T'`):** Compare `'T'` against `'D'`, `'O'`, `'G'`: `(3,1)=3`, `(3,2)=3`, `(3,3)=3`.

| `word1 \ word2` | `""` | `D` | `O` | `G` |
| :--- | :--- | :--- | :--- | :--- |
| **`""`** | `0` | `1` | `2` | `3` |
| **`C`** | `1` | `1` (Replace `C->D`) | `2` | `3` |
| **`A`** | `2` | `2` | `2` (Replace `A->O`) | `3` |
| **`T`** | `3` | `3` | `3` | **`3`** (Replace `T->G`) |

**Answer:** `dp[3][3] = 3` edits (`C->D`, `A->O`, `T->G`).

#### 💻 Edit Distance — Dual-Language Code (C# & Python)

```csharp
using System;

public class EditDistanceSolver
{
    // Time: O(M * N) | Auxiliary Space: O(N) | Output Space: O(1)
    public static int MinDistance(string word1, string word2)
    {
        if (string.IsNullOrEmpty(word1)) return word2?.Length ?? 0;
        if (string.IsNullOrEmpty(word2)) return word1.Length;

        int m = word1.Length;
        int n = word2.Length;

        // Rolling 1D row: prev[j] represents dp[i-1][j]
        int[] prev = new int[n + 1];
        for (int j = 0; j <= n; j++) prev[j] = j;

        for (int i = 1; i <= m; i++)
        {
            int[] curr = new int[n + 1];
            curr[0] = i; // Deleting i characters to match empty prefix

            for (int j = 1; j <= n; j++)
            {
                if (word1[i - 1] == word2[j - 1])
                {
                    // Characters match: no edit cost, inherit diagonal state
                    curr[j] = prev[j - 1];
                }
                else
                {
                    // Take cheapest of: Delete (prev[j]), Insert (curr[j-1]), Replace (prev[j-1])
                    curr[j] = 1 + Math.Min(prev[j], Math.Min(curr[j - 1], prev[j - 1]));
                }
            }
            prev = curr;
        }

        return prev[n];
    }

    public static void Main()
    {
        Console.WriteLine($"EditDistance(\"CAT\", \"DOG\") = {MinDistance("CAT", "DOG")}"); // Expected: 3
        Console.WriteLine($"EditDistance(\"\", \"ABC\") = {MinDistance("", "ABC")}");       // Expected: 3
    }
}
```

```python
def min_distance(word1: str, word2: str) -> int:
    """
    Time: O(M * N) | Auxiliary Space: O(N) | Output Space: O(1)
    """
    if not word1:
        return len(word2)
    if not word2:
        return len(word1)

    m, n = len(word1), len(word2)
    # prev[j] tracks the previous row's edit distance for word2[:j]
    prev = list(range(n + 1))

    for i in range(1, m + 1):
        curr = [i] + [0] * n  # curr[0] = i deletions to reach empty string
        for j in range(1, n + 1):
            if word1[i - 1] == word2[j - 1]:
                # Free diagonal transition when characters match
                curr[j] = prev[j - 1]
            else:
                # 1 + min(Delete, Insert, Replace)
                curr[j] = 1 + min(prev[j], curr[j - 1], prev[j - 1])
        prev = curr

    return prev[n]


if __name__ == "__main__":
    print(f"min_distance('CAT', 'DOG') = {min_distance('CAT', 'DOG')}")  # Expected: 3
    print(f"min_distance('', 'ABC') = {min_distance('', 'ABC')}")        # Expected: 3
```

### 3.2 Longest Common Subsequence (LCS) — Diagonal Propagation

- **Clarifying Bounds:** Given strings `text1` (length `M`) and `text2` (length `N`), `1 <= M, N <= 1000`. A subsequence keeps relative order without needing to be contiguous.
- **Naive Baseline:** Generate all `2^M` subsequences of `text1` and check each against `text2` (`O(N * 2^M)`).
- **Intuitive Hook:** Walk through both strings with two fingers `i` and `j`. If the characters match, both fingers advance together and you score `+1`. If they do not match, you test advancing finger `i` or finger `j` and keep whichever gives the longer match.

Let's trace `text1 = "AGGTAB"` and `text2 = "GXTXAYB"`:

| `text1 \ text2` | `""` | `G` | `X` | `T` | `X` | `A` | `Y` | `B` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`""`** | `0` | `0` | `0` | `0` | `0` | `0` | `0` | `0` |
| **`A`** | `0` | `0` | `0` | `0` | `0` | **`1` (↘)** | `1` | `1` |
| **`G`** | `0` | **`1` (↘)** | `1` | `1` | `1` | `1` | `1` | `1` |
| **`G`** | `0` | `1` | `1` | `1` | `1` | `1` | `1` | `1` |
| **`T`** | `0` | `1` | `1` | **`2` (↘)** | `2` | `2` | `2` | `2` |
| **`A`** | `0` | `1` | `1` | `2` | `2` | **`3` (↘)** | `3` | `3` |
| **`B`** | `0` | `1` | `1` | `2` | `2` | `3` | `3` | **`4` (↘)** |

- **Backtracking the Actual String:** Start at `dp[6][7] = 4`. Whenever `text1[i-1] == text2[j-1]`, record that character and step diagonally `(i-1, j-1)`. Otherwise, step toward the larger neighbor (`up` or `left`). Tracing back gives `'B'`, `'A'`, `'T'`, `'G'` -> **`"GTAB"`** (length `4`).

#### 💻 Longest Common Subsequence — Dual-Language Code (C# & Python)

```csharp
using System;

public class LcsSolver
{
    // Time: O(M * N) | Auxiliary Space: O(min(M, N)) | Output Space: O(1)
    public static int LongestCommonSubsequence(string text1, string text2)
    {
        if (string.IsNullOrEmpty(text1) || string.IsNullOrEmpty(text2))
        {
            return 0;
        }

        // Ensure text2 is the shorter string so rolling row uses O(min(M, N)) space
        if (text1.Length < text2.Length)
        {
            (text1, text2) = (text2, text1);
        }

        int m = text1.Length;
        int n = text2.Length;
        int[] prev = new int[n + 1];

        for (int i = 1; i <= m; i++)
        {
            int[] curr = new int[n + 1];
            for (int j = 1; j <= n; j++)
            {
                if (text1[i - 1] == text2[j - 1])
                {
                    // Characters match: extend best subsequence ending before both chars
                    curr[j] = 1 + prev[j - 1];
                }
                else
                {
                    // Skip one character from either text1 (prev[j]) or text2 (curr[j-1])
                    curr[j] = Math.Max(prev[j], curr[j - 1]);
                }
            }
            prev = curr;
        }

        return prev[n];
    }

    public static void Main()
    {
        Console.WriteLine($"LCS(\"AGGTAB\", \"GXTXAYB\") = {LongestCommonSubsequence("AGGTAB", "GXTXAYB")}"); // Expected: 4
    }
}
```

```python
def longest_common_subsequence(text1: str, text2: str) -> int:
    """
    Time: O(M * N) | Auxiliary Space: O(min(M, N)) | Output Space: O(1)
    """
    if not text1 or not text2:
        return 0

    # Keep text2 shorter to minimize rolling row memory
    if len(text1) < len(text2):
        text1, text2 = text2, text1

    n = len(text2)
    prev = [0] * (n + 1)

    for ch1 in text1:
        curr = [0] * (n + 1)
        for j, ch2 in enumerate(text2, start=1):
            if ch1 == ch2:
                # Match found: add 1 to diagonal subproblem
                curr[j] = 1 + prev[j - 1]
            else:
                # No match: carry forward best of skipping ch1 or ch2
                curr[j] = max(prev[j], curr[j - 1])
        prev = curr

    return prev[n]


if __name__ == "__main__":
    print(f"LCS('AGGTAB', 'GXTXAYB') = {longest_common_subsequence('AGGTAB', 'GXTXAYB')}")  # Expected: 4
```

### 3.3 Longest Increasing Subsequence (LIS) — Two Approaches

- **Clarifying Bounds:** Given `nums` (`1 <= N <= 2500`, values `-10^4 <= nums[i] <= 10^4`). Strictly increasing (`nums[j] < nums[i]`).
- **Naive Baseline:** Generate all `2^N` subsequences and check if each is strictly increasing (`O(N * 2^N)`).
- **Pattern Pivot 1 (`O(N^2)` DP):** Define `dp[i]` as the length of the longest increasing subsequence **ending at index `i`**. For each `i`, scan all earlier `j < i` where `nums[j] < nums[i]` and take `max(dp[j] + 1)`.
- **Pattern Pivot 2 (`O(N log N)` Patience / `tails` Array):** Maintain a sorted `tails` array where `tails[k]` stores the **smallest possible ending value** of any increasing subsequence of length `k + 1`. Keeping the tail as small as possible leaves maximum room for future numbers to extend it!

Let's trace `nums = [3, 10, 2, 1, 20]` under both approaches:

#### Approach 1: `O(N^2)` Position-Based DP

| Index `i` | Value `nums[i]` | Valid Predecessors (`j < i`, `nums[j] < nums[i]`) | `dp[i]` | Best Subsequence Ending Here |
| :--- | :--- | :--- | :--- | :--- |
| `0` | `3` | None | `1` | `[3]` |
| `1` | `10` | `3 < 10` (`dp[0] + 1 = 2`) | `2` | `[3, 10]` |
| `2` | `2` | None (`2 < 3`, `2 < 10`) | `1` | `[2]` |
| `3` | `1` | None | `1` | `[1]` |
| `4` | `20` | `3, 10, 2, 1` -> best is `dp[1] + 1 = 3` | **`3`** | `[3, 10, 20]` |

#### Approach 2: `O(N log N)` Binary Search (`tails` Array)

| Step | Element `x` | Binary Search Action on `tails` | `tails` After Step |
| :--- | :--- | :--- | :--- |
| 1 | `3` | `tails` is empty; append `3` | `[3]` |
| 2 | `10` | `10 > 3`; append `10` | `[3, 10]` |
| 3 | `2` | `2` replaces `3` (index `0`) for a smaller length-1 tail | `[2, 10]` |
| 4 | `1` | `1` replaces `2` (index `0`) | `[1, 10]` |
| 5 | `20` | `20 > 10`; append `20` | **`[1, 10, 20]`** (Length = `3`) |

> [!NOTE]
> `tails` is **not** always a valid subsequence itself (for example, `[1, 10, 20]` happened to be valid here, but in other inputs a later replacement changes an earlier index). Its **length** is always guaranteed to equal the true LIS length.

#### 💻 Longest Increasing Subsequence — Dual-Language Code (C# & Python)

```csharp
using System;
using System.Collections.Generic;

public class LisSolver
{
    // Approach 2 (Optimal): Time: O(N log N) | Auxiliary Space: O(N) | Output Space: O(1)
    public static int LengthOfLIS(int[] nums)
    {
        if (nums == null || nums.Length == 0) return 0;

        // tails[k] = smallest ending value of an increasing subsequence of length k + 1
        var tails = new List<int>();

        foreach (int x in nums)
        {
            // Find the first index in tails with value >= x (lower bound)
            int left = 0, right = tails.Count;
            while (left < right)
            {
                int mid = left + (right - left) / 2;
                if (tails[mid] < x)
                    left = mid + 1;
                else
                    right = mid;
            }

            if (left == tails.Count)
                tails.Add(x);      // x extends the longest subsequence found so far
            else
                tails[left] = x;   // Replace with smaller tail to help future elements extend
        }

        return tails.Count;
    }

    public static void Main()
    {
        Console.WriteLine($"LIS([3,10,2,1,20]) = {LengthOfLIS(new[] { 3, 10, 2, 1, 20 })}"); // Expected: 3
        Console.WriteLine($"LIS([5]) = {LengthOfLIS(new[] { 5 })}");                         // Expected: 1
    }
}
```

```python
from bisect import bisect_left
from typing import List


def length_of_lis(nums: List[int]) -> int:
    """
    Time: O(N log N) | Auxiliary Space: O(N) | Output Space: O(1)
    """
    if not nums:
        return 0

    # tails[k] holds the smallest possible tail of an increasing subsequence of length k + 1
    tails: List[int] = []

    for x in nums:
        # bisect_left finds the first element >= x (strictly increasing requires >=)
        idx = bisect_left(tails, x)
        if idx == len(tails):
            tails.append(x)  # Extend longest subsequence
        else:
            tails[idx] = x   # Lower the tail to maximize room for future numbers

    return len(tails)


if __name__ == "__main__":
    print(f"LIS([3,10,2,1,20]) = {length_of_lis([3, 10, 2, 1, 20])}")  # Expected: 3
    print(f"LIS([5]) = {length_of_lis([5])}")                          # Expected: 1
```

### 3.4 House Robber — Rolling State Variables (Bonus 1D Archetype)

- **Clarifying Bounds:** Given `nums` (`0 <= N <= 100`, `0 <= nums[i] <= 400`). You cannot rob two adjacent houses.
- **Intuitive Hook:** At each house `i`, you have two choices: **rob it** (which means you must add `nums[i]` to the best total from `i - 2`) or **skip it** (keep the best total from `i - 1`).

```csharp
using System;

public class HouseRobberSolver
{
    // Time: O(N) | Auxiliary Space: O(1) | Output Space: O(1)
    public static int Rob(int[] nums)
    {
        if (nums == null || nums.Length == 0) return 0;
        if (nums.Length == 1) return nums[0];

        int prev2 = 0; // Best loot up to house i - 2
        int prev1 = 0; // Best loot up to house i - 1

        foreach (int cash in nums)
        {
            int robCurrent = prev2 + cash;
            int skipCurrent = prev1;
            int best = Math.Max(robCurrent, skipCurrent);

            prev2 = prev1;
            prev1 = best;
        }

        return prev1;
    }
}
```

```python
from typing import List


def rob(nums: List[int]) -> int:
    """
    Time: O(N) | Auxiliary Space: O(1) | Output Space: O(1)
    """
    if not nums:
        return 0
    if len(nums) == 1:
        return nums[0]

    prev2, prev1 = 0, 0
    for cash in nums:
        # Either rob this house (+ prev2) or skip it (keep prev1)
        prev2, prev1 = prev1, max(prev1, prev2 + cash)

    return prev1
```

---

## ⚖️ PART 4: COMPARISON & TRADE-OFF CHARTS

### 4.1 DP Approaches: Top-Down vs. Bottom-Up

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef top fill:#e1f5fe,stroke:#0288d1,color:#01579b,stroke-width:2px
    classDef bot fill:#e8f5e9,stroke:#388e3c,color:#1b5e20,stroke-width:2px

    subgraph TopDown["🧠 Top-Down (Memoization)"]
        T1["Direction: Target State<br/>to Base Cases (Recursion)"]:::top
        T2["Evaluation: Solves only<br/>states visited on call path"]:::top
        T3["Trade-off: Call-stack<br/>overhead & recursion limits"]:::top
    end

    subgraph BottomUp["📊 Bottom-Up (Tabulation)"]
        B1["Direction: Base Cases<br/>to Target State (Loops)"]:::bot
        B2["Evaluation: Fills states<br/>in dependency order"]:::bot
        B3["Trade-off: Rolling<br/>variables drop space to O(1)"]:::bot
    end
```

### 4.2 DP Patterns at a Glance (Time/Space Comparison)

| Pattern | Time | Auxiliary Space | When to Use |
| :--- | :--- | :--- | :--- |
| Fibonacci | `O(N)` | `O(N)` / `O(1)` | Teaching recursion -> DP |
| Climbing Stairs | `O(N)` | `O(N)` / `O(1)` | Counting step-by-step routes |
| House Robber | `O(N)` | `O(1)` | Non-adjacent selections |
| Coin Change | `O(N * C)` | `O(Amount)` | Minimum coins / unbounded choices |
| 0/1 Knapsack | `O(N * W)` | `O(W)` | Capacity constraints (use at most once) |
| Unbounded Knapsack | `O(N * W)` | `O(W)` | Capacity constraints (unlimited reuse) |
| Grid Paths | `O(M * N)` | `O(N)` | 2D grid navigation |
| Min Path Sum | `O(M * N)` | `O(N)` | Weighted 2D grid path |
| Edit Distance | `O(M * N)` | `O(N)` | String similarity / diffing |
| LCS | `O(M * N)` | `O(N)` | Two-string alignment |
| LIS `O(N^2)` | `O(N^2)` | `O(N)` | Small `N`, or when reconstructing paths |
| LIS `O(N log N)` | `O(N log N)` | `O(N)` | Large `N` (`N <= 10^5`) |
| Kadane | `O(N)` | `O(1)` | Contiguous maximum subarray |
| Weighted Intervals | `O(N log N)` | `O(N)` | Non-overlapping interval scheduling |

---

## 🎯 PART 5: DECISION TREES & PROBLEM-SOLVING PATHWAYS

### 5.1 "Which DP Pattern Applies?" Decision Tree

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef start fill:#e1f5fe,stroke:#0288d1,color:#01579b,stroke-width:2px
    classDef test fill:#fff3e0,stroke:#f57c00,color:#e65100,stroke-width:1.5px
    classDef pat fill:#e8f5e9,stroke:#388e3c,color:#1b5e20,stroke-width:2px

    Start["📦 Problem Input"]:::start --> Q1{"Is order of<br/>elements fixed?"}:::test
    Q1 -->|"No / Subsets"| Q2{"Choice per item:<br/>Include or Exclude?"}:::test
    Q2 -->|"Weight / Capacity"| Knapsack["🎒 Knapsack DP<br/>(0/1 or Unbounded)"]:::pat
    Q2 -->|"Partition Target"| SubsetSum["⚖️ Subset Sum /<br/>Target Sum DP"]:::pat
    Q1 -->|"Yes / Sequential"| Q3{"Input shape?"}:::test
    Q3 -->|"2D Grid"| Grid["🗺️ Grid DP<br/>(Paths, Min Sum)"]:::pat
    Q3 -->|"Two Strings"| LCS["🔤 Two-Sequence DP<br/>(LCS, Edit Distance)"]:::pat
    Q3 -->|"Single Array"| Q4{"What drives<br/>the transition?"}:::test
    Q4 -->|"Action modes"| StateMachine["🔄 Action-State DP<br/>(Stock Cooldown)"]:::pat
    Q4 -->|"Contiguous sum"| Kadane["📈 Kadane / Prefix DP"]:::pat
    Q4 -->|"Subsequence"| LIS["📊 LIS / Patience DP"]:::pat
```

### 5.2 Problem Type to Pattern Mapping

| Problem Type | Pattern | Core State | Classic Example |
| :--- | :--- | :--- | :--- |
| **"How many ways?"** | Counting / Summing DP | `dp[i]` = count of ways | Coin Change II, Unique Paths |
| **"Minimum / Maximum?"** | Optimization DP | `dp[i]` = best cost or value | Coin Change, House Robber |
| **"Subarray / Substring"** | Kadane / Prefix DP | `dp[i]` = best ending at `i` | Maximum Subarray |
| **"Subsequence"** | LIS / String Alignment | `dp[i]` or `dp[i][j]` | LIS, LCS, Edit Distance |
| **"Grid navigation"** | 2D Grid DP | `dp[r][c]` = ways/cost to `(r, c)` | Unique Paths, Min Path Sum |
| **"Selection with budget"** | Knapsack DP | `dp[w]` = best value at weight `w` | 0/1 Knapsack, Partition Equal Subset |
| **"Sequence matching"** | Two-String 2D DP | `dp[i][j]` = prefixes `s[0..i], t[0..j]` | LCS, Edit Distance |
| **"Ordering / Scheduling"** | Interval + Binary Search DP | `dp[i]` = best up to interval `i` | Weighted Job Scheduling |

---

## 📈 PART 6: COMPLEXITY CHEAT SHEETS

### 6.1 Time, Auxiliary Space & Output Space Reference (Week 10)

| Algorithm / Problem | Naive Time | Optimized DP Time | Auxiliary Space | Output Space | Space Optimization Technique |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Fibonacci Numbers** | `O(2^N)` | `O(N)` | `O(1)` | `O(1)` | Keep only two state variables (`prev1`, `prev2`) |
| **Climbing Stairs** | `O(2^N)` | `O(N)` | `O(1)` | `O(1)` | Two running state variables |
| **House Robber** | `O(2^N)` | `O(N)` | `O(1)` | `O(1)` | Rolling `rob` vs `skip` state variables |
| **Coin Change (Min Coins)** | `O(coins^Amount)` | `O(Amount * coins)` | `O(Amount)` | `O(1)` | 1D DP array from `1` to `Amount` |
| **0/1 Knapsack** | `O(2^N)` | `O(N * W)` | `O(W)` | `O(1)` | 1D array traversed backwards (`W` down to `w_i`) |
| **Unbounded Knapsack** | `O(2^W)` | `O(N * W)` | `O(W)` | `O(1)` | 1D array traversed forwards (`w_i` up to `W`) |
| **Unique Grid Paths** | `O(2^(M+N))` | `O(M * N)` | `O(N)` | `O(1)` | Keep single row buffer |
| **Minimum Path Sum** | `O(2^(M+N))` | `O(M * N)` | `O(N)` | `O(1)` | Single rolling row (or `O(1)` if in-place allowed) |
| **Edit Distance (Levenshtein)** | `O(3^(M+N))` | `O(M * N)` | `O(min(M, N))` | `O(1)` | Two rolling rows (`prev`, `curr`) |
| **Longest Common Subsequence** | `O(2^(M+N))` | `O(M * N)` | `O(min(M, N))` | `O(1)` (or `O(min(M, N))` if string returned) | Two rolling rows |
| **Longest Increasing Subsequence** | `O(2^N)` | `O(N log N)` | `O(N)` | `O(1)` (or `O(N)` if sequence returned) | Binary search on `tails` array |
| **Maximum Subarray (Kadane)** | `O(N^2)` | `O(N)` | `O(1)` | `O(1)` | Single running prefix accumulation variable |
| **Weighted Interval Scheduling** | `O(2^N)` | `O(N log N)` | `O(N)` | `O(1)` | Sort by end times + binary search |

> [!TIP]
> **Space Optimization Rules of Thumb:**
> - **1D recurrence (`dp[i] = f(dp[i-1], dp[i-2])`):** Always compress from `O(N)` to `O(1)` using 2 scalar variables.
> - **2D grid/string recurrence (`dp[i][j] = f(dp[i-1][j], dp[i][j-1], dp[i-1][j-1])`):** Compress from `O(M * N)` to `O(min(M, N))` by allocating only one or two rows.
> - **0/1 Knapsack (`dp[i][w]` depends only on `dp[i-1][w]` and `dp[i-1][w - weight]`):** Iterate capacity backwards to update in-place within a single 1D array of size `W + 1`.

### 6.2 When Each Algorithm Is Optimal

| Algorithm | Best-Fit Scenario | Watch-Out Scenario | When to Use |
| :--- | :--- | :--- | :--- |
| **Fibonacci `O(N)`** | Any `N >= 2` | `N > 92` overflows 64-bit `long` | Always use iterative `O(1)` space |
| **LIS `O(N^2)`** | `N <= 2,500` or path reconstruction | `N > 10,000` (TLE risk) | Small inputs or when you need actual elements |
| **LIS `O(N log N)`** | `N` up to `10^5` | Need full path without parent pointers | Large inputs where only length is required |
| **Kadane `O(N)`** | All array sizes | All-negative arrays (watch init!) | Always for contiguous max subarray |
| **Coin Change** | Small `Amount` (`<= 10^5`) | Huge `Amount` (`10^9`) | Bounded target amounts |
| **0/1 Knapsack** | Small capacity `W` (`<= 10^4`) | Huge `W` (`10^9`) | Bounded integer capacity |
| **Grid / Edit Distance** | `M, N <= 1,000` | `M, N > 10^4` | Dense 2D string or matrix problems |

---

## 🎨 PART 7: PATTERN RECOGNITION & INTERVIEW TALK TRACK

### 7.1 Problem Statement Keywords -> DP Pattern

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef key fill:#e1f5fe,stroke:#0288d1,color:#01579b,stroke-width:2px
    classDef pat fill:#e8f5e9,stroke:#388e3c,color:#1b5e20,stroke-width:1.5px

    K["🔍 Interview Problem<br/>Clues & Keywords"]:::key
    K --> P1["🎯 Min/Max Cost or Value<br/>1D/2D Optimization DP<br/>(Coin Change, Knapsack)"]:::pat
    K --> P2["🔢 Count the ways<br/>Additive Counting DP<br/>(Climbing Stairs, Paths)"]:::pat
    K --> P3["❓ Can partition / Reach<br/>Boolean Feasibility DP<br/>(Subset Sum)"]:::pat
    K --> P4["🔤 Longest subsequence<br/>String / Array DP<br/>(LCS, LIS, Edit Distance)"]:::pat
    K --> P5["🔄 Cooldown / Hold / Sell<br/>Action-State DP<br/>(Stock Trading)"]:::pat
```

### 7.2 "What to Say Out Loud" (Interview Talk Track)

In a 45-minute FAANG interview, narrating *why* you choose a state matters as much as the code itself. Use this 4-sentence script:

1. **Clarify & Baseline:** *"Before optimizing, let's confirm the constraints (`N`, value bounds, empty/negative cases). A brute-force recursive approach tries all choices at each step in `O(2^N)` time, which will time out because it re-solves identical subproblems."*
2. **Define the State:** *"To eliminate that repeated work, I will define `dp[i]` (or `dp[i][w]`) as [exact English meaning]. Notice this captures everything needed for the next decision."*
3. **State the Transition & Base Case:** *"At each step, I only have [2 or 3] choices: [state them]. My base case is [trivial input] because [reason]."*
4. **Optimize Space Last:** *"Once the `O(N * W)` or `O(M * N)` table works cleanly, we can notice each row only reads the previous row—so we can compress space to `O(W)` or `O(min(M, N))`."*

### 7.3 DP Pattern Transition Quick-Check

| Problem Shape | Primary Decision | Core Transition Sketch |
| :--- | :--- | :--- |
| **Sequence / 1D** | Include or Skip element `i` | `dp[i] = max(dp[i-1], dp[i-2] + val[i])` |
| **Grid / 2D Matrix** | Move Right or Move Down | `dp[r][c] = grid[r][c] + min(dp[r-1][c], dp[r][c-1])` |
| **Two Strings** | Match, Insert, Delete, Replace | `dp[i][j] = (s[i]==t[j]) ? dp[i-1][j-1] : 1 + min(...)` |
| **Knapsack / Capacity** | Take item with weight `w` or skip | `dp[w] = max(dp[w], dp[w - weight] + val)` |

---

## 🌍 PART 8: REAL-WORLD APPLICATION MAPS

### 8.1 DP Applications Across Industries

Dynamic Programming is not just an interview puzzle—it quietly powers core infrastructure you use every day:

- **🧬 Bioinformatics (DNA / RNA Sequence Alignment):** Algorithms like Smith-Waterman use LCS and Edit Distance grids to align genomic sequences and score mutations.
- **💻 Developer Tooling (`git diff`, Autocorrect, Spell Check):** When `git diff` shows the minimal lines added or deleted between two commits, it is solving a Longest Common Subsequence problem under the hood.
- **☁️ Cloud Infrastructure (VM & Container Bin Packing):** Schedulers pack workloads with CPU/memory weights onto physical hosts using variants of 0/1 and Multi-Dimensional Knapsack.
- **📈 Quantitative Finance (Multi-Period Trading):** Portfolio optimizers model Hold, Buy, Sell, and Cooldown modes as Action-State DP across time horizons.

### 8.2 Real-World Problem Translation Example

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef real fill:#fff3e0,stroke:#f57c00,color:#e65100,stroke-width:2px
    classDef arrow fill:#e1f5fe,stroke:#0288d1,color:#01579b,stroke-width:1.5px
    classDef dppat fill:#e8f5e9,stroke:#388e3c,color:#1b5e20,stroke-width:2px

    R1["💼 Min server cost<br/>to serve R requests"]:::real --> M1["🎯 State: dp["r"] =<br/>min cost for r capacity"]:::arrow --> P1["✅ Pattern: Coin Change /<br/>Unbounded Knapsack"]:::dppat
    R2["💼 Minimal file<br/>changes in Git merge"]:::real --> M2["🎯 State: dp["i"][j] =<br/>common line count"]:::arrow --> P2["✅ Pattern: Longest<br/>Common Subsequence"]:::dppat
```

---

## 📋 PART 9: QUICK REFERENCE SUMMARY TABLES

### 9.1 State Definition at a Glance

| Problem Type | State Definition | Transition Sketch |
| :--- | :--- | :--- |
| **Climbing Stairs** | `dp[i]` = ways to reach stair `i` | `dp[i] = dp[i-1] + dp[i-2]` |
| **House Robber** | `dp[i]` = max loot up to house `i` | `dp[i] = max(dp[i-1], dp[i-2] + nums[i])` |
| **Coin Change** | `dp[a]` = min coins for amount `a` | `dp[a] = min(dp[a], dp[a - coin] + 1)` |
| **0/1 Knapsack** | `dp[w]` = max value within weight `w` | `dp[w] = max(dp[w], dp[w - wt] + val)` (reverse `w`) |
| **Grid Paths** | `dp[r][c]` = ways to reach `(r, c)` | `dp[r][c] = dp[r-1][c] + dp[r][c-1]` |
| **Min Path Sum** | `dp[r][c]` = min cost to `(r, c)` | `dp[r][c] = cost[r][c] + min(up, left)` |
| **Edit Distance** | `dp[i][j]` = min edits for `s1[0..i], s2[0..j]` | Match: `dp[i-1][j-1]`; Else: `1 + min(3 neighbors)` |
| **LCS** | `dp[i][j]` = LCS length of `s1[0..i], s2[0..j]` | Match: `1 + dp[i-1][j-1]`; Else: `max(up, left)` |
| **LIS (`O(N^2)`)** | `dp[i]` = longest LIS ending at `i` | `dp[i] = max(dp[j] + 1)` for `j < i, arr[j] < arr[i]` |
| **Kadane** | `dp[i]` = max subarray sum ending at `i` | `dp[i] = max(arr[i], dp[i-1] + arr[i])` |

### 9.2 Problem -> Solution Mapping

| Problem Clue | Solution Outline | Typical Time |
| :--- | :--- | :--- |
| **Find "maximum subarray"** | Kadane's algorithm (single pass) | `O(N)` |
| **Count "distinct ways"** | Additive counting DP | `O(N * Choices)` |
| **Minimize "editing cost"** | Two-string 2D DP (Edit Distance) | `O(M * N)` |
| **Maximize "profit under budget"** | 0/1 or Unbounded Knapsack | `O(N * W)` |
| **Find "longest increasing sequence"** | `O(N^2)` DP or `O(N log N)` `tails` binary search | `O(N log N)` |
| **Navigate "2D grid"** | Row-by-row Grid DP | `O(M * N)` |
| **Schedule "non-overlapping intervals"** | Sort by end time + Binary Search DP | `O(N log N)` |

---

## 🎓 PART 10: STUDY GUIDE, EDGE-CASE DRY RUNS & DEBUGGING CHECKLIST

### 10.1 Concrete Edge-Case Dry Runs

Before you declare any DP solution finished, dry-run these four edge cases out loud:

| Edge Case | Problem | Expected Trace & Result | Why It Matters |
| :--- | :--- | :--- | :--- |
| **Empty Input** | Edit Distance (`""`, `"ABC"`) | Guard returns `3` immediately | Prevents out-of-bounds on `word1[0]` |
| **Single Element** | House Robber (`[42]`) | Guard returns `42` | Ensures `prev2` / `prev1` loop handles length 1 |
| **Impossible Capacity** | 0/1 Knapsack (`weights=[5], cap=3`) | Loop `cap = 3 down to 5` does not run; returns `0` | Verifies `w > capacity` never causes negative index |
| **Identical Strings** | LCS (`"ABC"`, `"ABC"`) | Every diagonal matches: `1 -> 2 -> 3`; returns `3` | Confirms diagonal `1 + prev[j-1]` does not double-count |

### 10.2 Recommended Visual Learning Progression

Work through these four stages in order so each concept builds naturally on the last:

1. **Stage 1 — Spot Repeated Work:** Draw the `fib(5)` call tree (Part 2.1) and hand-trace Climbing Stairs for `n = 5` (Part 2.2) until you can *see* why caching turns exponential trees into straight lines.
2. **Stage 2 — Master 1D Transitions:** Trace House Robber and Coin Change with small arrays on paper, paying close attention to what `dp[i]` means in plain English.
3. **Stage 3 — Fill 2D Tables by Hand:** Draw the Edit Distance (Part 3.1) and LCS (Part 3.2) grids for two 4-letter words, then practice backtracking from the bottom-right corner.
4. **Stage 4 — Optimize Space & Narrate:** Practice converting a 2D table into two rolling rows, and rehearse the 4-sentence Interview Talk Track (Part 7.2) out loud.

### 10.3 Visual Debugging Checklist

When your DP solution produces the wrong answer, check these steps in order:

- **Problem Understanding:**
  - [ ] Am I maximizing, minimizing, or counting ways?
  - [ ] What are the exact constraints (`N`, `W`, negative values, empty inputs)?
- **State Definition:**
  - [ ] Can I state what `dp[i]` or `dp[i][j]` means in one clear sentence?
  - [ ] Are states computed in dependency order (smaller subproblems finished before larger ones read them)?
- **Base Cases:**
  - [ ] Are row `0` and column `0` initialized accurately (e.g., `0` for sums, `1` for counting ways, `infinity` for min-cost)?
- **Transition & Bounds:**
  - [ ] Are all valid choices included in the transition?
  - [ ] For 0/1 Knapsack in 1D, am I iterating capacity **backwards** (`W` down to `w`)?
- **Answer Extraction:**
  - [ ] Is the final answer at `dp[n]` / `dp[m][n]`, or is it `max(dp)` across all indices (like `O(N^2)` LIS)?

---

## 🔗 CROSS-REFERENCES & INTEGRATION MAP

### 10.4 How Week 10 Connects to Rest of Curriculum

| Next Module | Core Prerequisite from Week 10 | Evolution in Advanced Topics |
| :--- | :--- | :--- |
| **Week 11 (Advanced DP)** | State definitions & dependency-ordered transitions | Tree DP, DAG DP, Bitmask DP, Digit DP |
| **Week 12 (Greedy & Paradigms)** | Overlapping subproblems vs. greedy choice | Exchange arguments & greedy proofs |
| **Week 13 (Backtracking & B&B)** | State space tree formulation | Pruning, bounding functions, branch-and-bound |

---

## 📌 CONCLUSION: Visual DP Mastery Roadmap

| Level | Focus | Core Deliverable |
| :--- | :--- | :--- |
| **Level 1** | Recognize Subproblems | Plain-English State + Base Cases |
| **Level 2** | Memoized Recursion | Top-Down Call Tree + Cache Lookup |
| **Level 3** | Tabulation Table | Bottom-Up State Evolution Order |
| **Level 4** | Space Optimization | Rolling Arrays / Scalar State Variables |

---

**End of Week 10 Visual Concepts Playbook**

**This playbook complements the 5 detailed instructional files (Days 01-05) and provides visual-first learning with runnable C# and Python reference implementations.**

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
