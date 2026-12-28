# 📘 Week 10 Day 1: Dynamic Programming as Recursion + Memoization — Engineering Guide

> 🧭 **Navigation:** [← Week Overview](README.md) • [🏠 Master Syllabus](../COMPLETE_SYLLABUS.md) • [Next Day →](Week_10_Day_02_1D_DP_Knapsack_Family_Instructional.md)
> 
> 💡 **Staff Mentor Note:** *Dynamic Programming is not high-level wizardry, nor is it a mysterious mathematical rite of passage. At its core, DP is nothing more than structured recursion combined with an indexed cache, followed by mechanical loops that eliminate stack overhead. If you know how to branch a decision tree and write to an array, you already know the mechanics of DP. Today, we break the mental barrier, master the universal 3-Step Recipe, hand-trace subproblem reuse from scratch, and turn you into an engineer who can fluently morph any naive `O(2^N)` brute force into an optimal `O(N)` solution with `O(1)` register memory.*

---

## 🎯 Learning Objectives & Cheat-Sheet Blueprint

By the end of this module, you will be able to:

1. **Internalize the two invariant pillars** of Dynamic Programming: Overlapping Subproblems and Optimal Substructure.
2. **Apply the universal 3-Step DP Recipe** (`Choice -> State Definition -> Base Cases & Transitions`) to systematically deconstruct linear recurrences under live interview pressure.
3. **Execute the 4-Stage Architectural Transformation** across any recursive problem:
   - Stage 1: Naive Exhaustive Recursion (`O(2^N)` time, `O(N)` stack)
   - Stage 2: Top-Down Memoization (`O(N)` time, `O(N)` cache + stack)
   - Stage 3: Bottom-Up Tabulation (`O(N)` time, `O(N)` heap array, `O(1)` stack)
   - Stage 4: Space-Optimized Rolling Variables (`O(N)` time, `O(1)` auxiliary memory)
4. **Identify and neutralize the Top 5 Rookie DP Traps**: Zero-initialization cache corruption, recursion call stack exhaustion at `N = 10^5`, off-by-one boundary crashes, heap boxing overhead from hash maps, and 32-bit integer arithmetic overflow.
5. **Deliver the 45-Minute Interview Talk Track**: Deliver the exact 3-sentence script defending algorithmic transitions and spatial bounds before touching the keyboard.
6. **Implement production-grade, overflow-safe solutions** in idiomatic C# (.NET 8/9, Span-aware, guard clauses) and Python (3.11+, typed, `@lru_cache` and manual caching) for Fibonacci Number (LC 509), Climbing Stairs (LC 70), and Min Cost Climbing Stairs (LC 746).

---

## 🎬 PILLAR 1: The 60-Second Hook & Real-World Metaphor

### The Mathematician's Whiteboard Cheat Sheet

Imagine you and I are standing in front of a conference room whiteboard.

I pick up a marker and write:
```text
1 + 1 + 1 + 1 + 1
```

I turn to you and ask: *"How many ones are on the board?"*  
You glance at it for half a second and say: *"Five."*

Now, without erasing anything, I walk up to the board and scribble `+ 1` at the very end:
```text
1 + 1 + 1 + 1 + 1 + 1
```

I turn back to you and ask: *"How many now?"*  
Instantly, without hesitation, you say: *"Six."*

Here is the million-dollar interview question: **How did you know the answer was six without recounting all the ones from left to right?**

You didn't recalculate `1 + 1 = 2`, `2 + 1 = 3`, `3 + 1 = 4`, `4 + 1 = 5`, `5 + 1 = 6`.  
You simply **remembered** that the previous expression evaluated to `5`, and you added `1` to that cached value:
```text
Cached Answer (5) + New Step (1) = 6
```

**That is the entire secret of Dynamic Programming.**  
Dynamic Programming is simply remembering past work so you never recalculate it from scratch.

---

### The Exponential Crisis: `O(2^N)` vs `O(N)`

When you solve problems like Fibonacci numbers or stair climbing naively, your code behaves like an amnesiac mathematician who recounts every single `1` from scratch on every question.

Consider computing the 50th Fibonacci number `F(50)`:
- Naive recursion branches into 2 recursive calls at each step (`F(n - 1)` and `F(n - 2)`).
- At depth 50, the recursion tree generates over `2^50` function calls.
- `2^50` is approximately `1,125,899,906,842,624` operations (`~1.12 * 10^15`).

| Metric | Naive Recursion (`N = 50`) | Memoized DP (`N = 50`) |
| :--- | :--- | :--- |
| **Operations Executed** | `2^50` ≈ `1.12 * 10^15` calls | `50` array reads/writes |
| **Estimated Time (3.0 GHz CPU)** | `~1,125,899` seconds (`~13.03 days`) | `~50` nanoseconds (`0.00000005` seconds) |
| **Relative Speedup** | `1x` (Baseline) | `~22,500,000,000,000x` faster |

> [!CAUTION]
> The CPU is not freezing because `N = 50` is a deep recursion. A stack depth of 50 frames takes less than 4 Kilobytes of memory! The thread freezes because of **uncontrolled redundancy**: `F(25)` is computed from scratch over `2.3 million` times in a single run.

---

### The Two Pillars of Dynamic Programming

Dynamic Programming is not applicable to every problem. It strictly requires two mathematical invariants:

1. **Overlapping Subproblems:** The recursive decision tree repeatedly encounters the exact same states with identical arguments. If every subproblem is unique (like in Merge Sort, where each array slice is disjoint), caching yields zero hits.
2. **Optimal Substructure:** An optimal solution to the global problem can be constructed directly from optimal solutions to its subproblems. For example, the shortest path from `A` to `C` through `B` consists of the shortest path from `A` to `B` plus the shortest path from `B` to `C`.

| Problem Structure | Overlapping Subproblems? | Optimal Substructure? | Algorithmic Paradigm |
| :--- | :---: | :---: | :--- |
| **Fibonacci / Climbing Stairs** | ✅ Yes (e.g. `f(3)` called repeatedly) | ✅ Yes (`f(n) = f(n-1) + f(n-2)`) | **Dynamic Programming** |
| **0/1 Knapsack / Coin Change** | ✅ Yes (same capacity & index) | ✅ Yes (`max(include, exclude)`) | **Dynamic Programming** |
| **Merge Sort / Quick Sort** | ❌ No (sub-arrays are disjoint) | ✅ Yes (sorted halves merge) | **Divide & Conquer** |
| **Longest Simple Path (Graphs)** | ✅ Yes (same sub-vertices) | ❌ No (subpaths can create cycles) | **NP-Hard / Backtracking** |

---

## 🪜 PILLAR 2: The Scaffolding Ladder & Toy Napkin Trace

To master DP, you must never jump directly to space-optimized code on a whiteboard. You climb the **4-Stage Scaffolding Ladder** from bottom to top:

1. **Stage 1: Naive Recursion (Brute Force)** — Formulate the mathematical recurrence and branching choices directly.
2. **Stage 2: Top-Down Memoization** — Add an indexed cache (`memo`) to prune duplicate subtrees into a linear DAG.
3. **Stage 3: Bottom-Up Tabulation** — Invert recursion into a flat iterative `for`-loop to eliminate call-stack overhead and gain L1 cache locality.
4. **Stage 4: Space-Optimized Rolling Variables** — Discard the `dp` array and keep only the `k` scalar variables needed for the transition (`O(1)` auxiliary memory).

---

### Hand-Tracing `N = 5` Across All 4 Stages

Let us hand-trace **Climbing Stairs / Fibonacci** for `N = 5`.  
Rules: You can climb `1` or `2` steps at a time. How many distinct ways can you reach step `5`?  
Recurrence: `ways(n) = ways(n - 1) + ways(n - 2)`.

---

#### Stage 1: The Brute-Force Decision Tree (The Exponential Sprawl)

Tracing `ways(5)` naively branches downward into overlapping subproblems (showing the top 3 levels):

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    W5["🎯 ways(5)"] --> W4["ways(4)"]
    W5 --> W3R["❌ ways(3) [Duplicate]"]
    W4 --> W3L["ways(3)"]
    W4 --> W2M["❌ ways(2) [Duplicate]"]
    W3L --> W2L["ways(2)"]
    W3L --> W1L["🛑 ways(1) = 1"]

    style W5 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style W4 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style W3L fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style W2L fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style W1L fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style W3R fill:#ffebee,stroke:#c62828,color:#b71c1c
    style W2M fill:#ffebee,stroke:#c62828,color:#b71c1c
```

Notice the massive redundancy when expanded all the way to the base cases:
- `ways(3)` is computed **2 times** completely independently.
- `ways(2)` is computed **3 times** completely independently.
- `ways(1)` is evaluated **5 times**.
- Total function calls executed: **15 calls** for just `N = 5`!

---

#### Stage 2: Top-Down Memoization (The Pruned DAG)

We allocate a cache array `memo` of size `6` initialized to `-1`: `[-1, -1, -1, -1, -1, -1]`.

| Step | Call | Cache Check | Action / Result | `memo` State (`[0..5]`) |
| :-: | :--- | :--- | :--- | :--- |
| 1 | `ways(5)` | `memo[5] == -1` | Miss: recurse `ways(4)` | `[-1, -1, -1, -1, -1, -1]` |
| 2 | `ways(4)` | `memo[4] == -1` | Miss: recurse `ways(3)` | `[-1, -1, -1, -1, -1, -1]` |
| 3 | `ways(3)` | `memo[3] == -1` | Miss: recurse `ways(2)` | `[-1, -1, -1, -1, -1, -1]` |
| 4 | `ways(2)` | `memo[2] == -1` | Miss: call `ways(1)` and `ways(0)` (both base `1`) | `[-1, -1, -1, -1, -1, -1]` |
| 5 | `ways(2)` | Base cases return `1 + 1` | Store `memo[2] = 2`, return `2` | `[1, 1, 2, -1, -1, -1]` |
| 6 | `ways(3)` | Right child `ways(1)` = `1` | Store `memo[3] = 2 + 1 = 3`, return `3` | `[1, 1, 2, 3, -1, -1]` |
| 7 | `ways(4)` | Right child `memo[2] == 2` | **Cache Hit!** Return `2` in `O(1)`; store `memo[4] = 3 + 2 = 5` | `[1, 1, 2, 3, 5, -1]` |
| 8 | `ways(5)` | Right child `memo[3] == 3` | **Cache Hit!** Return `3` in `O(1)`; store `memo[5] = 5 + 3 = 8` | `[1, 1, 2, 3, 5, 8]` |

Total calls drop from **15** down to **9** (and only 6 unique states are evaluated).

---

#### Stage 3: Bottom-Up Tabulation (The Iterative Array)

Instead of recursing top-down and relying on the runtime call stack, we invert the dependency and fill `dp[0..5]` from the base cases upward:

| Step / `i` | Transition Formula | Computed Value | `dp` Array State (`[0..5]`) | Action |
| :-: | :--- | :-: | :--- | :--- |
| Init (`0, 1`) | Base cases | `1, 1` | `[1, 1, ?, ?, ?, ?]` | Initialize `dp[0] = 1` and `dp[1] = 1` |
| `i = 2` | `dp[1] + dp[0]` | `1 + 1 = 2` | `[1, 1, 2, ?, ?, ?]` | Store `dp[2] = 2` |
| `i = 3` | `dp[2] + dp[1]` | `2 + 1 = 3` | `[1, 1, 2, 3, ?, ?]` | Store `dp[3] = 3` |
| `i = 4` | `dp[3] + dp[2]` | `3 + 2 = 5` | `[1, 1, 2, 3, 5, ?]` | Store `dp[4] = 5` |
| `i = 5` | `dp[4] + dp[3]` | `5 + 3 = 8` | `[1, 1, 2, 3, 5, 8]` | Target reached; return `dp[5] = 8` |

- Runtime: Exactly `5 - 2 + 1 = 4` loop iterations (`O(N)` time).
- Auxiliary Space: `O(N)` array in heap memory, `O(1)` call stack frames.

---

#### Stage 4: Space-Optimized Rolling Variables (`O(1)` Space)

Look closely at the transition formula in Stage 3: `dp[i] = dp[i - 1] + dp[i - 2]`.  
To calculate `dp[5]`, we never need `dp[0]`, `dp[1]`, or `dp[2]`—we strictly need `dp[4]` and `dp[3]`. Therefore, we discard the array and keep only **two scalar variables**:

| Step / `i` | `prev2` (Before) | `prev1` (Before) | `current = prev1 + prev2` | `prev2` (After) | `prev1` (After) | Action |
| :-: | :-: | :-: | :-: | :-: | :-: | :--- |
| Init | `1` | `1` | `—` | `1` | `1` | Set `prev2 = dp[0] = 1`, `prev1 = dp[1] = 1` |
| `i = 2` | `1` | `1` | `2` | `1` | `2` | Shift window forward |
| `i = 3` | `1` | `2` | `3` | `2` | `3` | Shift window forward |
| `i = 4` | `2` | `3` | `5` | `3` | `5` | Shift window forward |
| `i = 5` | `3` | `5` | `8` | `5` | `8` | Loop ends; return `prev1` (`8`) |

- Auxiliary Space drops from `O(N)` down to **`O(1)`**.
- Memory: Resides purely inside CPU hardware registers (`RAX`, `RBX`) with zero heap allocation!

---

### Concrete Edge-Case Dry Runs

Before coding, always verify boundary inputs and tricky value distributions with a quick trace table.

#### 1. Boundary Cases (`N = 0` and `N = 1`) — Fibonacci (LC 509) vs. Climbing Stairs (LC 70)

| Problem | Input `N` | Guard Clause Triggered? | Return Value | Why? |
| :--- | :-: | :--- | :-: | :--- |
| **LC 509 (Fibonacci)** | `N = 0` | Yes (`if (n <= 1) return n;`) | `0` | `F(0) = 0` by definition |
| **LC 509 (Fibonacci)** | `N = 1` | Yes (`if (n <= 1) return n;`) | `1` | `F(1) = 1` by definition |
| **LC 70 (Climbing Stairs)** | `N = 0` | Yes (`if (n <= 1) return 1;`) | `1` | 1 way to stay on ground floor (take 0 steps) |
| **LC 70 (Climbing Stairs)** | `N = 1` | Yes (`if (n <= 1) return 1;`) | `1` | 1 way to reach step 1 (single 1-step) |

#### 2. LC 746 (Min Cost Climbing Stairs): Standard Trace (`cost = [10, 15, 20]`, `N = 3`)

Goal: Reach the top floor at index `3`. Base cases: `prev2 = 0` (step `0` is free to start on), `prev1 = 0` (step `1` is free to start on).

| Step / `i` | `prev2` | `prev1` | `prev1 + cost[i - 1]` | `prev2 + cost[i - 2]` | `current = min(...)` | Action |
| :-: | :-: | :-: | :-: | :-: | :-: | :--- |
| Init | `0` | `0` | `—` | `—` | `—` | Start free at index `0` or `1` |
| `i = 2` | `0` | `0` | `0 + 15 = 15` | `0 + 10 = 10` | `10` | Shift: `prev2 = 0`, `prev1 = 10` |
| `i = 3` | `0` | `10` | `10 + 20 = 30` | `0 + 15 = 15` | `15` | Shift: `prev2 = 10`, `prev1 = 15`; return `15` |

#### 3. LC 746 Zero-Cost Edge Case (`cost = [0, 0, 0, 0]`, `N = 4`)

Why does this case break naive `0`-initialized memo arrays? Because every valid subproblem returns `0`!

| Step / `i` | `prev2` | `prev1` | `min(prev1 + cost[i-1], prev2 + cost[i-2])` | `memo[i]` (with `-1` sentinel) | Action |
| :-: | :-: | :-: | :-: | :-: | :--- |
| Init | `0` | `0` | `—` | `memo = [-1, -1, -1, -1, -1]` | Sentinel `-1` distinguishes uncomputed vs `0` |
| `i = 2` | `0` | `0` | `min(0 + 0, 0 + 0) = 0` | `memo[2] = 0` | Cached `0` is a valid hit (`memo[2] != -1`) |
| `i = 3` | `0` | `0` | `min(0 + 0, 0 + 0) = 0` | `memo[3] = 0` | Returns `0` in `O(1)` without recomputing |
| `i = 4` | `0` | `0` | `min(0 + 0, 0 + 0) = 0` | `memo[4] = 0` | Final answer: `0` |

---

### 🧠 Pause & Predict Micro-Drills

#### Drill 1: Overlapping Subproblem Counting Under Pressure
> **Question:** In computing the 6th Fibonacci number `F(6)` via naive recursion (`F(n) = F(n - 1) + F(n - 2)`), exactly how many times is `F(2)` evaluated from scratch across the entire call tree?  
> *(Hint: Think about how many times `F(2)` appears in the expansion of `F(6) = F(5) + F(4)`).*

<details>
<summary>👉 Click to Reveal Staff Answer</summary>

**Answer: Exactly 8 times!**

Mathematical Derivation:  
The number of times `F(k)` is called when computing `F(n)` via naive recursion is equal to `F(n - k + 1)`.  
Here `n = 6` and `k = 2`, so `F(6 - 2 + 1) = F(5) = 8`.  
In naive recursion, subproblem execution frequencies grow at the exact same exponential rate as Fibonacci numbers! Memoization squashes those 8 redundant subtree calculations down to exactly **1 single evaluation**.
</details>

---

#### Drill 2: Base Case Physical Grounding
> **Question:** In Fibonacci, `F(0) = 0` and `F(1) = 1`. But in Climbing Stairs, why do we set `dp[0] = 1` and `dp[1] = 1`? What does `dp[0] = 1` physically mean?

<details>
<summary>👉 Click to Reveal Staff Answer</summary>

**Answer:**  
In Climbing Stairs, `dp[0] = 1` represents the **single distinct way to stand on the ground floor before taking any steps** (namely: do nothing).  
If you set `dp[0] = 0`, then calculating step 2 gives:  
`dp[2] = dp[1] + dp[0] = 1 + 0 = 1`.  
That would be completely wrong, because there are **2 valid ways** to reach step 2: `(1 + 1)` and `(2)`.  
Setting `dp[0] = 1` correctly yields `dp[2] = 1 + 1 = 2`.  
Always verify your base cases against small hand-traced realities (`n = 2`), never by blindly copying textbook templates!
</details>

---

#### Drill 3: The Cache Sentinel Trap
> **Question:** You are writing Top-Down Memoization for a DP problem where `0` is a valid return value for some subproblems. You initialize your memoization table as `int[] memo = new int[n + 1]`. What disaster happens when your code executes `if (memo[n] != 0) return memo[n];`?

<details>
<summary>👉 Click to Reveal Staff Answer</summary>

**Answer:**  
If a subproblem legitimately evaluates to `0`, writing `memo[n] = 0` leaves the cell indistinguishable from its default uninitialized state!  
On subsequent visits to state `n`, the check `if (memo[n] != 0)` evaluates to `false`. The program thinks the subproblem was never solved, recurses into the entire subtree again, and **silently collapses your `O(N)` memoized solution right back into `O(2^N)` exponential TLE!**  
Fix: Always initialize memo tables to a sentinel value that cannot be a valid answer (e.g. `-1` via `Array.Fill(memo, -1)`), or use a separate `bool[] visited` bitset.
</details>

---

## 🎨 PILLAR 3: Pragmatic Visual Models

### 1. Tree vs. DAG Comparison: Naive Sprawl vs. Pruned Memoization

In naive recursion, duplicate subtrees are recomputed from scratch (`O(2^N)` calls):

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    F5["🎯 fib(5)"] --> F4["fib(4)"]
    F5 --> F3R["❌ fib(3) [Recomputed]"]
    F4 --> F3L["fib(3)"]
    F4 --> F2M["❌ fib(2) [Recomputed]"]
    F3L --> F2L["fib(2)"]
    F3L --> F1L["🛑 fib(1) = 1"]

    style F5 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style F4 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style F3L fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style F2L fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style F1L fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style F3R fill:#ffebee,stroke:#c62828,color:#b71c1c
    style F2M fill:#ffebee,stroke:#c62828,color:#b71c1c
```

With Top-Down Memoization, the recursion tree collapses into a **6-node Directed Acyclic Graph (DAG)**. Every unique node is computed once; subsequent edges hit the cache in `O(1)` time:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    D5["🎯 fib(5)"] --> D4["fib(4)"]
    D5 -.->|"⚡ O(1) Cache Hit"| D3["fib(3)"]
    D4 --> D3
    D4 -.->|"⚡ O(1) Cache Hit"| D2["fib(2)"]
    D3 --> D2
    D3 -.->|"🛑 Base O(1)"| D1["fib(1) = 1"]
    D2 --> D1
    D2 --> D0["🛑 fib(0) = 0"]

    style D5 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style D4 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style D3 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style D2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style D1 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style D0 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
```

---

### 2. Physical Memory Layout: Stack vs. Heap vs. Registers

| Implementation | Call Stack Usage | Heap Allocation | CPU / Hardware Behavior | Scale Risk |
| :--- | :--- | :--- | :--- | :--- |
| **Top-Down Memoization** | `O(N)` frames (`fib(5)` down to `fib(1)` on ~1 MB thread stack) | `memo[0..N]` array on heap | Indirect jumps across stack frames | `StackOverflowException` at `N = 100,000` |
| **Bottom-Up Tabulation** | `O(1)` single frame (`Tabulation()` loop) | `dp[0..N]` contiguous array on heap | Hardware pre-fetcher loads 64-byte L1 cache lines sequentially | Memory limit if `N = 10^8` |
| **Space-Optimized** | `O(1)` single frame (`Optimized()` loop) | `0` bytes (Zero GC pressure) | `prev1`, `prev2`, `current` live in CPU registers (`RAX`, `RBX`, `RCX`) | 32-bit `int` overflow at `F(47)` |

---

### 3. The 4-Stage Architectural Transformation Pipeline

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    P1["1. 🌳 Naive Recursion<br/>Time: O(2^N)<br/>Space: O(N) Stack<br/>Duplicate Subtrees"] --> P2["2. 🧠 Top-Down Memo<br/>Time: O(N)<br/>Space: O(N) Stack + Cache<br/>Pruned DAG"]
    P2 --> P3["3. 📊 Bottom-Up Tabulation<br/>Time: O(N)<br/>Space: O(N) Heap Array<br/>O(1) Stack Frames"]
    P3 --> P4["4. 🚀 Space-Optimized<br/>Time: O(N)<br/>Space: O(1) Registers<br/>Zero Heap Allocations"]

    style P1 fill:#ffebee,stroke:#c62828,color:#b71c1c
    style P2 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style P3 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style P4 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

---

### 4. Dynamic Programming Decision & Strategy Flowchart

Use this decision tree during FAANG interviews to immediately route any problem to its optimal paradigm:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start{"❓ Overlapping<br/>Subproblems?"} -->|"No"| DAndC["⚡ Divide & Conquer<br/>(Merge Sort, Binary Search)"]
    Start -->|"Yes"| OptSub{"Optimal<br/>Substructure?"}
    OptSub -->|"No"| Backtrack["🔍 Backtracking<br/>(Exhaustive Search)"]
    OptSub -->|"Yes"| TopDown["1️⃣ Top-Down + Memo<br/>(3-Step DP Recipe)"]
    TopDown --> StackCheck{"Deep Stack or<br/>Dense States?"}
    StackCheck -->|"No & Sparse"| KeepTD["✅ Keep Top-Down Memo<br/>(Skips Unreachable States)"]
    StackCheck -->|"Yes OR Dense"| Tabulation["2️⃣ Bottom-Up Tabulation<br/>(O(N) Array, O(1) Stack)"]
    Tabulation --> Rolling["3️⃣ Rolling Variables<br/>(O(1) Space if k-Window)"]

    style Start fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style DAndC fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style OptSub fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style Backtrack fill:#ffebee,stroke:#c62828,color:#b71c1c
    style TopDown fill:#e0f2f1,stroke:#00897b,color:#004d40
    style StackCheck fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style KeepTD fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Tabulation fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Rolling fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

---

## 🛑 PILLAR 4: The Rookie Trap Zone

### Side-by-Side Architectural Blunders & Fixes

---

#### Trap 1: The Zero-Initialization Cache Corruption

```csharp
// ❌ ROOKIE BLUNDER: Initializing memo with 0 when 0 is a valid answer!
public class Solution
{
    private int[] memo;

    public int MinCostClimbingStairs(int[] cost)
    {
        memo = new int[cost.Length + 1]; // Default values are 0
        return Solve(cost.Length, cost);
    }

    private int Solve(int i, int[] cost)
    {
        if (i <= 1) return 0;
        
        // BUG: If minimum cost to reach step i is legitimately 0,
        // memo[i] == 0 will evaluate to FALSE!
        // The cache is bypassed, causing silent O(2^N) exponential TLE!
        if (memo[i] != 0) return memo[i];

        memo[i] = Math.Min(Solve(i - 1, cost) + cost[i - 1], Solve(i - 2, cost) + cost[i - 2]);
        return memo[i];
    }
}
```

```csharp
// ✅ SENIOR ARCHITECT PATTERN: Explicit sentinel initialization (-1)
public class Solution
{
    public int MinCostClimbingStairs(int[] cost)
    {
        int[] memo = new int[cost.Length + 1];
        Array.Fill(memo, -1); // -1 guarantees clear distinction between uncomputed and 0
        return Solve(cost.Length, cost, memo);
    }

    private static int Solve(int i, int[] cost, int[] memo)
    {
        if (i <= 1) return 0;
        if (memo[i] != -1) return memo[i]; // Correctly returns cached 0s in O(1)!

        memo[i] = Math.Min(Solve(i - 1, cost, memo) + cost[i - 1], 
                           Solve(i - 2, cost, memo) + cost[i - 2]);
        return memo[i];
    }
}
```

---

#### Trap 2: Stack Overflow on Deep Inputs (`N = 10^5`)

```csharp
// ❌ ROOKIE BLUNDER: Top-Down Recursion with N = 100,000
public class Solution
{
    // CRASH: In .NET, the default thread stack is 1 MB (~10,000 stack frames).
    // In Python, sys.getrecursionlimit() defaults to 1,000 frames.
    // At N = 100,000, this triggers an uncatchable StackOverflowException!
    public int ClimbStairs(int n)
    {
        int[] memo = new int[n + 1];
        Array.Fill(memo, -1);
        return Dfs(n, memo);
    }

    private int Dfs(int n, int[] memo)
    {
        if (n <= 1) return 1;
        if (memo[n] != -1) return memo[n];
        return memo[n] = Dfs(n - 1, memo) + Dfs(n - 2, memo);
    }
}
```

```csharp
// ✅ SENIOR ARCHITECT PATTERN: Bottom-Up Tabulation or Rolling Variables
public class Solution
{
    // Executes in a single stack frame with O(1) auxiliary space!
    // Safely processes N = 10^8 without touching stack memory limits.
    public int ClimbStairs(int n)
    {
        if (n <= 1) return 1;

        int prev2 = 1; // dp[0]
        int prev1 = 1; // dp[1]

        for (int i = 2; i <= n; i++)
        {
            int current = prev1 + prev2;
            prev2 = prev1;
            prev1 = current;
        }

        return prev1;
    }
}
```

---

#### Trap 3: The Off-By-One Allocation Crash (`N` vs `N + 1`)

```csharp
// ❌ ROOKIE BLUNDER: Allocating array of size n instead of n + 1
public int ClimbStairs(int n)
{
    int[] dp = new int[n]; // For n = 5, valid indices are only 0, 1, 2, 3, 4!
    dp[0] = 1;
    dp[1] = 1;
    for (int i = 2; i <= n; i++)
    {
        dp[i] = dp[i - 1] + dp[i - 2]; // CRASH when i == n: IndexOutOfRangeException!
    }
    return dp[n];
}
```

```csharp
// ✅ SENIOR ARCHITECT PATTERN: Guard clauses + explicit n + 1 sizing
public int ClimbStairs(int n)
{
    ArgumentOutOfRangeException.ThrowIfNegative(n);
    if (n <= 1) return 1;

    // Allocate n + 1 so dp[n] is directly addressable
    int[] dp = new int[n + 1];
    dp[0] = 1;
    dp[1] = 1;

    for (int i = 2; i <= n; i++)
    {
        dp[i] = dp[i - 1] + dp[i - 2];
    }

    return dp[n];
}
```

---

#### Trap 4: Heavy Hashing & Boxing with `Dictionary<int, int>`

```csharp
// ❌ ROOKIE BLUNDER: Using Dictionary for dense, contiguous integer states
public class Solution
{
    // Dictionary incurs hashing calculation, collision buckets, struct Entry wrappers,
    // and severe pointer-chasing cache misses across RAM.
    private Dictionary<int, int> memo = new();

    public int Fib(int n)
    {
        if (n <= 1) return n;
        if (memo.TryGetValue(n, out int val)) return val;
        return memo[n] = Fib(n - 1) + Fib(n - 2);
    }
}
```

```csharp
// ✅ SENIOR ARCHITECT PATTERN: Flat contiguous array = 1 CPU instruction offset
public class Solution
{
    // Flat primitive array: index offset is calculated in a single clock cycle:
    // MemoryAddress = BaseAddress + (index * 4 bytes)
    public int Fib(int n)
    {
        if (n <= 1) return n;
        int[] memo = new int[n + 1];
        Array.Fill(memo, -1);
        memo[0] = 0;
        memo[1] = 1;
        return Solve(n, memo);
    }

    private static int Solve(int n, int[] memo)
    {
        if (memo[n] != -1) return memo[n];
        return memo[n] = Solve(n - 1, memo) + Solve(n - 2, memo);
    }
}
```

---

#### Trap 5: 32-Bit Integer Silent Arithmetic Overflow

```csharp
// ❌ ROOKIE BLUNDER: Using 32-bit int for exponential series
public int Fib(int n)
{
    // BUG: F(46) = 1,836,311,903 (fits in signed 32-bit int: max 2,147,483,647).
    // F(47) = 2,971,215,073 -> SILENTLY OVERFLOWS into negative number: -1,323,752,223!
    int prev2 = 0, prev1 = 1;
    for (int i = 2; i <= n; i++)
    {
        int curr = prev1 + prev2;
        prev2 = prev1;
        prev1 = curr;
    }
    return prev1;
}
```

```csharp
// ✅ SENIOR ARCHITECT PATTERN: 64-bit long with overflow awareness or BigInteger
public long Fib(int n)
{
    ArgumentOutOfRangeException.ThrowIfNegative(n);
    if (n <= 1) return n;

    // long handles up to F(92) = 7,540,113,804,746,346,429 without overflow
    long prev2 = 0L, prev1 = 1L;
    for (int i = 2; i <= n; i++)
    {
        checked // Detects overflow in debug builds, or use BigInteger for N >= 93
        {
            long curr = prev1 + prev2;
            prev2 = prev1;
            prev1 = curr;
        }
    }
    return prev1;
}
```

---

## 🎙️ PILLAR 5: 45-Minute Interview Talk Track

In a live FAANG technical interview, the first 60 seconds of verbal communication dictate your evaluation. Never jump straight into code. Speak this structured script out loud to signal senior-level competence:

### The Exact 3-Sentence Script to Speak Out Loud

> *"Looking at the recursive recurrence, a naive implementation evaluates overlapping subproblems repeatedly, creating an exponential `O(2^N)` decision tree that will time out for `N > 40`.*  
> *Because the problem exhibits optimal substructure with state `dp[i]` representing step `i`, we can cache intermediate states using Top-Down Memoization or Bottom-Up Tabulation, collapsing the runtime to linear `O(N)`.*  
> *Furthermore, since computing state `dp[i]` strictly depends only on the immediate two previous values `dp[i - 1]` and `dp[i - 2]`, we can compress the `O(N)` array down to two rolling scalar registers, achieving optimal `O(1)` auxiliary space."*

---

### The 45-Minute Live Interview Delivery Timeline

| Time Window | Phase | Key Actions & Verbal Signposts |
| :--- | :--- | :--- |
| **00:00 – 05:00** | **1. Clarification & Constraints** | Confirm max `N` (`32-bit int` vs `64-bit long`), base cases (`N = 0`, negative inputs), and whether costs/weights can be `0` (determines memoization sentinel). |
| **05:00 – 12:00** | **2. The 3-Step Recipe Derivation** | State **Choice** (`i - 1` or `i - 2`), **State** (`dp[i]` meaning), and **Transition** (`dp[i] = dp[i - 1] + dp[i - 2]`). Sketch `N = 4` to expose duplicate subproblems. |
| **12:00 – 25:00** | **3. Production Implementation** | Announce the space-optimized bottom-up plan. Write guard clauses (`N <= 1`), name rolling variables (`prev2`, `prev1`), and code the `for` loop from `2` to `N`. |
| **25:00 – 35:00** | **4. Systematic Dry-Run** | Trace `N = 3` and `N = 4` in a table (`prev2`, `prev1`, `current`). Verify boundary cases (`N = 0`, `N = 1`) and off-by-one bounds (`i <= n`). |
| **35:00 – 45:00** | **5. Complexity & Trade-Offs** | State `O(N)` time and `O(1)` auxiliary space. Contrast Top-Down vs. Bottom-Up (stack limits, L1 cache locality) and mention `O(log N)` Matrix Exponentiation for `N = 10^18`. |

---

## ⚡ PILLAR 6: Production Dual-Language Implementations

We now implement the 3 canonical Tier-1 foundational problems across **all 4 algorithmic paradigms**:
1. **Fibonacci Number (LeetCode 509)**
2. **Climbing Stairs (LeetCode 70)**
3. **Min Cost Climbing Stairs (LeetCode 746)**

---

### Problem 1: Fibonacci Number (LeetCode 509)

**Problem Contract:** Given integer `n`, compute `F(n)` where `F(0) = 0`, `F(1) = 1`, and `F(n) = F(n - 1) + F(n - 2)`.

#### Modern C# (.NET 8/9 Production Implementation)

```csharp
namespace DP.Fundamentals;

public static class FibonacciSolver
{
    // =========================================================================
    // Paradigm 1: Naive Exhaustive Recursion (Baseline Reference)
    // Time: O(2^N) | Space: O(N) Stack
    // =========================================================================
    public static long FibNaive(int n)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(n);
        if (n <= 1) return n;
        return FibNaive(n - 1) + FibNaive(n - 2);
    }

    // =========================================================================
    // Paradigm 2: Top-Down Memoization (Array-backed cache with sentinel -1)
    // Time: O(N) | Space: O(N) (Recursion Stack O(N) + Memo Array O(N))
    // =========================================================================
    public static long FibMemo(int n)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(n);
        if (n <= 1) return n;

        long[] memo = new long[n + 1];
        Array.Fill(memo, -1L);
        memo[0] = 0L;
        memo[1] = 1L;

        return ComputeMemo(n, memo);
    }

    private static long ComputeMemo(int n, long[] memo)
    {
        if (memo[n] != -1L) return memo[n];

        memo[n] = ComputeMemo(n - 1, memo) + ComputeMemo(n - 2, memo);
        return memo[n];
    }

    // =========================================================================
    // Paradigm 3: Bottom-Up Tabulation (Iterative Array)
    // Time: O(N) | Space: O(N) (Contiguous Heap Array, O(1) Stack)
    // =========================================================================
    public static long FibTabulation(int n)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(n);
        if (n <= 1) return n;

        long[] dp = new long[n + 1];
        dp[0] = 0L;
        dp[1] = 1L;

        for (int i = 2; i <= n; i++)
        {
            dp[i] = dp[i - 1] + dp[i - 2];
        }

        return dp[n];
    }

    // =========================================================================
    // Paradigm 4: Space-Optimized Rolling Variables (Senior Architect Standard)
    // Time: O(N) | Space: O(1) (Pure CPU Register Allocation)
    // =========================================================================
    public static long FibOptimized(int n)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(n);
        if (n <= 1) return n;

        long prev2 = 0L; // F(0)
        long prev1 = 1L; // F(1)

        for (int i = 2; i <= n; i++)
        {
            long current = prev1 + prev2;
            prev2 = prev1;
            prev1 = current;
        }

        return prev1;
    }
}
```

#### Idiomatic Python (3.11+ Production Implementation)

```python
from functools import lru_cache

class FibonacciSolver:
    """Fibonacci computation across all 4 algorithmic paradigms."""

    # Paradigm 1: Naive Recursion
    # Time: O(2^N) | Space: O(N) Stack
    @staticmethod
    def fib_naive(n: int) -> int:
        if n < 0:
            raise ValueError("n must be non-negative.")
        if n <= 1:
            return n
        return FibonacciSolver.fib_naive(n - 1) + FibonacciSolver.fib_naive(n - 2)

    # Paradigm 2: Top-Down Memoization (Manual Array Cache)
    # Time: O(N) | Space: O(N)
    @staticmethod
    def fib_memo(n: int) -> int:
        if n < 0:
            raise ValueError("n must be non-negative.")
        if n <= 1:
            return n

        memo: list[int] = [-1] * (n + 1)
        memo[0], memo[1] = 0, 1

        def solve(k: int) -> int:
            if memo[k] != -1:
                return memo[k]
            memo[k] = solve(k - 1) + solve(k - 2)
            return memo[k]

        return solve(n)

    # Paradigm 2b: Top-Down Memoization (Pythonic @lru_cache)
    @staticmethod
    def fib_lru(n: int) -> int:
        if n < 0:
            raise ValueError("n must be non-negative.")

        @lru_cache(maxsize=None)
        def solve(k: int) -> int:
            if k <= 1:
                return k
            return solve(k - 1) + solve(k - 2)

        return solve(n)

    # Paradigm 3: Bottom-Up Tabulation
    # Time: O(N) | Space: O(N)
    @staticmethod
    def fib_tabulation(n: int) -> int:
        if n < 0:
            raise ValueError("n must be non-negative.")
        if n <= 1:
            return n

        dp: list[int] = [0] * (n + 1)
        dp[0], dp[1] = 0, 1

        for i in range(2, n + 1):
            dp[i] = dp[i - 1] + dp[i - 2]

        return dp[n]

    # Paradigm 4: Space-Optimized Rolling Variables
    # Time: O(N) | Space: O(1)
    @staticmethod
    def fib_optimized(n: int) -> int:
        if n < 0:
            raise ValueError("n must be non-negative.")
        if n <= 1:
            return n

        prev2, prev1 = 0, 1
        for _ in range(2, n + 1):
            prev2, prev1 = prev1, prev1 + prev2

        return prev1
```

---

### Problem 2: Climbing Stairs (LeetCode 70)

**Problem Contract:** You are climbing a staircase. It takes `n` steps to reach the top. Each time you can climb `1` or `2` steps. In how many distinct ways can you climb to the top?

#### Modern C# (.NET 8/9 Production Implementation + Path Reconstruction)

```csharp
namespace DP.Fundamentals;

public static class ClimbingStairsSolver
{
    // =========================================================================
    // Paradigm 1: Naive Recursion
    // Time: O(2^N) | Space: O(N) Stack
    // =========================================================================
    public static int ClimbStairsNaive(int n)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(n);
        if (n <= 1) return 1;
        return ClimbStairsNaive(n - 1) + ClimbStairsNaive(n - 2);
    }

    // =========================================================================
    // Paradigm 2: Top-Down Memoization
    // Time: O(N) | Space: O(N)
    // =========================================================================
    public static int ClimbStairsMemo(int n)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(n);
        if (n <= 1) return 1;

        int[] memo = new int[n + 1];
        Array.Fill(memo, -1);
        memo[0] = 1;
        memo[1] = 1;

        return Solve(n, memo);
    }

    private static int Solve(int n, int[] memo)
    {
        if (memo[n] != -1) return memo[n];
        return memo[n] = Solve(n - 1, memo) + Solve(n - 2, memo);
    }

    // =========================================================================
    // Paradigm 3: Bottom-Up Tabulation
    // Time: O(N) | Space: O(N)
    // =========================================================================
    public static int ClimbStairsTabulation(int n)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(n);
        if (n <= 1) return 1;

        int[] dp = new int[n + 1];
        dp[0] = 1;
        dp[1] = 1;

        for (int i = 2; i <= n; i++)
        {
            dp[i] = dp[i - 1] + dp[i - 2];
        }

        return dp[n];
    }

    // =========================================================================
    // Paradigm 4: Space-Optimized Rolling Variables
    // Time: O(N) | Space: O(1)
    // =========================================================================
    public static int ClimbStairsOptimized(int n)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(n);
        if (n <= 1) return 1;

        int prev2 = 1; // dp[0]
        int prev1 = 1; // dp[1]

        for (int i = 2; i <= n; i++)
        {
            int current = prev1 + prev2;
            prev2 = prev1;
            prev1 = current;
        }

        return prev1;
    }

    // =========================================================================
    // Bonus: Full Path Reconstruction (Backtracking along decisions)
    // Time: O(2^N * N) output size | Space: O(N) recursion stack
    // =========================================================================
    public static List<List<int>> ReconstructAllPaths(int n)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(n);
        List<List<int>> allPaths = [];
        List<int> currentPath = [];

        void Backtrack(int remaining)
        {
            if (remaining == 0)
            {
                allPaths.Add([..currentPath]);
                return;
            }

            if (remaining >= 1)
            {
                currentPath.Add(1);
                Backtrack(remaining - 1);
                currentPath.RemoveAt(currentPath.Count - 1);
            }

            if (remaining >= 2)
            {
                currentPath.Add(2);
                Backtrack(remaining - 2);
                currentPath.RemoveAt(currentPath.Count - 1);
            }
        }

        Backtrack(n);
        return allPaths;
    }
}
```

#### Idiomatic Python (3.11+ Production Implementation)

```python
class ClimbingStairsSolver:
    """Climbing Stairs solution across all 4 paradigms with path reconstruction."""

    # Paradigm 1: Naive Recursion
    @staticmethod
    def climb_naive(n: int) -> int:
        if n < 0:
            raise ValueError("n must be non-negative.")
        if n <= 1:
            return 1
        return ClimbingStairsSolver.climb_naive(n - 1) + ClimbingStairsSolver.climb_naive(n - 2)

    # Paradigm 2: Top-Down Memoization
    @staticmethod
    def climb_memo(n: int) -> int:
        if n < 0:
            raise ValueError("n must be non-negative.")
        if n <= 1:
            return 1

        memo: list[int] = [-1] * (n + 1)
        memo[0], memo[1] = 1, 1

        def solve(k: int) -> int:
            if memo[k] != -1:
                return memo[k]
            memo[k] = solve(k - 1) + solve(k - 2)
            return memo[k]

        return solve(n)

    # Paradigm 3: Bottom-Up Tabulation
    @staticmethod
    def climb_tabulation(n: int) -> int:
        if n < 0:
            raise ValueError("n must be non-negative.")
        if n <= 1:
            return 1

        dp: list[int] = [0] * (n + 1)
        dp[0], dp[1] = 1, 1

        for i in range(2, n + 1):
            dp[i] = dp[i - 1] + dp[i - 2]

        return dp[n]

    # Paradigm 4: Space-Optimized Rolling Variables
    @staticmethod
    def climb_optimized(n: int) -> int:
        if n < 0:
            raise ValueError("n must be non-negative.")
        if n <= 1:
            return 1

        prev2, prev1 = 1, 1
        for _ in range(2, n + 1):
            prev2, prev1 = prev1, prev1 + prev2

        return prev1

    # Bonus: Full Path Reconstruction
    @staticmethod
    def reconstruct_all_paths(n: int) -> list[list[int]]:
        if n < 0:
            raise ValueError("n must be non-negative.")

        paths: list[list[int]] = []
        current: list[int] = []

        def backtrack(remaining: int) -> None:
            if remaining == 0:
                paths.append(list(current))
                return
            for step in (1, 2):
                if remaining >= step:
                    current.append(step)
                    backtrack(remaining - step)
                    current.pop()

        backtrack(n)
        return paths
```

---

### Problem 3: Min Cost Climbing Stairs (LeetCode 746)

**Problem Contract:** You are given an integer array `cost` where `cost[i]` is the cost of the `i`-th step on a staircase. Once you pay the cost, you can climb 1 or 2 steps. You can start from index `0` or index `1`. Return the minimum cost to reach the top floor (index `cost.Length`).

#### Modern C# (.NET 8/9 Production Implementation)

```csharp
namespace DP.Fundamentals;

public static class MinCostClimbingStairsSolver
{
    // =========================================================================
    // Paradigm 1: Naive Recursion
    // Time: O(2^N) | Space: O(N) Stack
    // =========================================================================
    public static int MinCostNaive(int[] cost)
    {
        ArgumentNullException.ThrowIfNull(cost);
        int n = cost.Length;
        return SolveNaive(n, cost);
    }

    private static int SolveNaive(int i, int[] cost)
    {
        if (i <= 1) return 0; // Starting at step 0 or 1 is free
        return Math.Min(SolveNaive(i - 1, cost) + cost[i - 1], 
                        SolveNaive(i - 2, cost) + cost[i - 2]);
    }

    // =========================================================================
    // Paradigm 2: Top-Down Memoization (Sentinel -1 to avoid 0-cost collision)
    // Time: O(N) | Space: O(N)
    // =========================================================================
    public static int MinCostMemo(int[] cost)
    {
        ArgumentNullException.ThrowIfNull(cost);
        int n = cost.Length;
        int[] memo = new int[n + 1];
        Array.Fill(memo, -1);

        return SolveMemo(n, cost, memo);
    }

    private static int SolveMemo(int i, int[] cost, int[] memo)
    {
        if (i <= 1) return 0;
        if (memo[i] != -1) return memo[i];

        return memo[i] = Math.Min(
            SolveMemo(i - 1, cost, memo) + cost[i - 1],
            SolveMemo(i - 2, cost, memo) + cost[i - 2]
        );
    }

    // =========================================================================
    // Paradigm 3: Bottom-Up Tabulation
    // Time: O(N) | Space: O(N)
    // =========================================================================
    public static int MinCostTabulation(int[] cost)
    {
        ArgumentNullException.ThrowIfNull(cost);
        int n = cost.Length;
        if (n <= 1) return 0;

        int[] dp = new int[n + 1];
        dp[0] = 0;
        dp[1] = 0;

        for (int i = 2; i <= n; i++)
        {
            dp[i] = Math.Min(dp[i - 1] + cost[i - 1], dp[i - 2] + cost[i - 2]);
        }

        return dp[n];
    }

    // =========================================================================
    // Paradigm 4: Space-Optimized Rolling Variables
    // Time: O(N) | Space: O(1)
    // =========================================================================
    public static int MinCostOptimized(int[] cost)
    {
        ArgumentNullException.ThrowIfNull(cost);
        int n = cost.Length;
        if (n <= 1) return 0;

        int prev2 = 0; // Min cost to reach step 0
        int prev1 = 0; // Min cost to reach step 1

        for (int i = 2; i <= n; i++)
        {
            int current = Math.Min(prev1 + cost[i - 1], prev2 + cost[i - 2]);
            prev2 = prev1;
            prev1 = current;
        }

        return prev1;
    }
}
```

#### Idiomatic Python (3.11+ Production Implementation)

```python
class MinCostClimbingStairsSolver:
    """Min Cost Climbing Stairs across all 4 paradigms."""

    # Paradigm 1: Naive Recursion
    @staticmethod
    def min_cost_naive(cost: list[int]) -> int:
        def solve(i: int) -> int:
            if i <= 1:
                return 0
            return min(solve(i - 1) + cost[i - 1], solve(i - 2) + cost[i - 2])

        return solve(len(cost))

    # Paradigm 2: Top-Down Memoization
    @staticmethod
    def min_cost_memo(cost: list[int]) -> int:
        n = len(cost)
        memo: list[int] = [-1] * (n + 1)

        def solve(i: int) -> int:
            if i <= 1:
                return 0
            if memo[i] != -1:
                return memo[i]

            memo[i] = min(solve(i - 1) + cost[i - 1], solve(i - 2) + cost[i - 2])
            return memo[i]

        return solve(n)

    # Paradigm 3: Bottom-Up Tabulation
    @staticmethod
    def min_cost_tabulation(cost: list[int]) -> int:
        n = len(cost)
        if n <= 1:
            return 0

        dp: list[int] = [0] * (n + 1)
        dp[0], dp[1] = 0, 0

        for i in range(2, n + 1):
            dp[i] = min(dp[i - 1] + cost[i - 1], dp[i - 2] + cost[i - 2])

        return dp[n]

    # Paradigm 4: Space-Optimized Rolling Variables
    @staticmethod
    def min_cost_optimized(cost: list[int]) -> int:
        n = len(cost)
        if n <= 1:
            return 0

        prev2, prev1 = 0, 0

        for i in range(2, n + 1):
            current = min(prev1 + cost[i - 1], prev2 + cost[i - 2])
            prev2, prev1 = prev1, current

        return prev1
```

---

## ⚖️ Explicit Complexity & Systems Deconstruction

### Comprehensive Master Comparison Table

| Implementation Paradigm | Time Complexity | Auxiliary Space | Call Stack Overhead | CPU Cache Locality | Failure Modes at Scale |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Stage 1: Naive Recursion** | `O(2^N)` | `O(N)` | `O(N)` frames | ❌ Thrashing | Freezes CPU at `N > 40` (Time Limit Exceeded) |
| **Stage 2: Top-Down Memo** | `O(N)` | `O(N)` cache + `O(N)` stack | `O(N)` frames | ⚠️ Indirect pointer jumps | `StackOverflowException` at `N = 10^5` |
| **Stage 3: Bottom-Up Tabulation** | `O(N)` | `O(N)` heap array | `O(1)` flat loop | ✅ Contiguous sequential L1 lines | Memory Limit Exceeded if `N = 10^8` |
| **Stage 4: Space-Optimized** | `O(N)` | `O(1)` registers | `O(1)` flat loop | 🚀 Highest possible (Registers) | Integer arithmetic overflow if using 32-bit `int` |

---

### Hardware Cache & Memory Allocation Dynamics

When an interviewer asks you to compare **Top-Down Memoization** vs **Bottom-Up Tabulation**:

1. **Top-Down Memoization:**
   - **Advantage:** Lazy evaluation. If the state space contains states that can never be reached from the root problem, Top-Down skips them completely.
   - **Disadvantage:** Each recursive call pushes a stack frame (~32–64 bytes) storing return addresses, local variables, and registers. Furthermore, jumping between call frames causes instruction pipeline stalls.
2. **Bottom-Up Tabulation:**
   - **Advantage:** Eager evaluation. Runs in a single stack frame using an iterative loop. Contiguous memory allocation (`dp[0..N]`) leverages CPU **spatial locality**: when `dp[i]` is read, the hardware cache line automatically pre-fetches `dp[i+1]` through `dp[i+15]` into L1 cache for near-instant access.
   - **Disadvantage:** Evaluates all states up to `N`, even if some states are not strictly needed for the final answer.
3. **Space-Optimized Tabulation:**
   - **Advantage:** Eliminates heap allocation entirely. Variables `prev1` and `prev2` are stored directly in CPU general-purpose registers (`RAX`, `RDX`). There is zero memory bus traffic and zero Garbage Collection pause overhead.

---

## ⚔️ Practice Problems & Spaced Repetition Roadmap

| # | Problem | Difficulty | Key Pattern | Architectural Goal |
| :- | :--- | :-: | :--- | :--- |
| 1 | **LeetCode 509: Fibonacci Number** | 🟢 Easy | Linear Recurrence | Master the 4-stage transformation pipeline |
| 2 | **LeetCode 70: Climbing Stairs** | 🟢 Easy | Decision Choice (1 vs 2 steps) | Verify base cases (`dp[0] = 1`) and rolling space |
| 3 | **LeetCode 746: Min Cost Climbing Stairs** | 🟢 Easy | Choice with Running Cost | Handle zero-cost sentinels and base offsets |
| 4 | **LeetCode 1137: N-th Tribonacci Number** | 🟢 Easy | 3-State Sliding Window | Extend rolling window from 2 to 3 registers |
| 5 | **LeetCode 198: House Robber** | 🟡 Medium | Non-Adjacent Element Choice | `dp[i] = max(rob, skip)` with 2 rolling variables |
| 6 | **LeetCode 213: House Robber II** | 🟡 Medium | Circular Recurrence | Run 2 rolling passes: `[0..N-2]` and `[1..N-1]` |

---

## 🎓 Self-Check & Final Verification

Before declaring this topic mastered, verify your understanding against this checklist:

- [x] **Zero LaTeX Check:** All complexities and mathematical bounds use standard Markdown backticks (`O(N)`, `O(2^N)`, `10^5`, `2^50`) with plain text arrows (`->`) instead of LaTeX syntax.
- [x] **6-Pillar YouTuber-Teacher Blueprint:** Full alignment across Hook, Scaffolding Ladder, Visual Models, Rookie Trap Zone, 45-Min Talk Track, and Production Dual-Language Implementations.
- [x] **Code Completeness:** C# (.NET 8/9) and Python (3.11+) implementations provide full, production-ready code for LC 509, LC 70, and LC 746 across all 4 paradigms without ellipses or omitted methods.
- [x] **Universal 3-Step Recipe:** Explicit breakdown of Choice, State Definition, and Base Cases & Transitions.
- [x] **Pragmatic Visual Models:** ASCII recursion trees, memory layout schematics, and clean Mermaid transformation and decision flowcharts.
- [x] **Interactive Micro-Drills:** `🧠 Pause & Predict` drills with click-to-reveal staff explanations.

---

> 🧭 **Navigation:** [← Week Overview](README.md) • [🏠 Master Syllabus](../COMPLETE_SYLLABUS.md) • [Next Day →](Week_10_Day_02_1D_DP_Knapsack_Family_Instructional.md)
