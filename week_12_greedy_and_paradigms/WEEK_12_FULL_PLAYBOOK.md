# 🟧 WEEK 12: GREEDY ALGORITHMS & PROOFS
> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
> 
> 💡 **Instructor Note:** *This Comprehensive Playbook provides a high-density, integrated synthesis of greedy algorithms, proof techniques, and production-ready C# and Python implementations. Use it as a modular reference to solidify invariants and master pattern transitions.*

---

## Complete Course Playbook | Concept Mastery & Production Implementations
**Duration:** 25 hours | **Focus:** Invariant Reasoning, Visual Proofs, and Idiomatic C# & Python Code

---

## 📚 WEEK OVERVIEW

### What You'll Master
This week, you and I will build a rock-solid intuition for **greedy algorithms**—not just memorizing solutions, but knowing *why* they work and *when* they break:

- **Greedy Algorithm Design & Structure:** How to pick the right sorting criterion, selection rule, and feasibility check.
- **Correctness Proofs (Exchange Argument & Greedy Stays Ahead):** How to prove a greedy choice is safe in an interview without hand-waving.
- **Optimal Substructure Recognition:** How to verify that a local choice leaves an independent, smaller version of the same problem.
- **Activity Selection & Interval Problems:** Mastering finish-time sorting, sweep-line room allocation, and deadline scheduling.
- **Huffman Coding & Tree Optimization:** Building optimal prefix-free trees with a min-heap.
- **Fractional Knapsack & Scheduling:** Knowing when splitting items makes greedy optimal—and when binary choices force Dynamic Programming.
- **When Greedy Works vs. When It Fails:** Recognizing greedy traps (like 0-1 Knapsack and non-canonical Coin Change) before you write a single line of code.

### Weekly Learning Path

| Day | Focus Area | Time | Core Outcome |
| :--- | :--- | :--- | :--- |
| **Day 1** | Greedy Fundamentals & Proofs | 90 min | Understand Optimal Substructure, Greedy Choice Property, and Exchange Arguments |
| **Day 2** | Activity Selection & Intervals | 90 min | Master finish-time sorting, "Greedy Stays Ahead", and sweep-line partitioning |
| **Day 3** | Huffman Coding & Prefix Trees | 90 min | Build optimal prefix-free codes using min-heaps and prove optimality |
| **Day 4** | Fractional Knapsack & Scheduling | 90 min | Contrast Fractional vs. 0-1 Knapsack and master deadline job sequencing |
| **Day 5** | Greedy in Systems & Failures | 90 min | Apply Kruskal/Prim MST, LRU caching, Set Cover approximation, and failure detection |

---

# 📅 DAY 1: GREEDY FUNDAMENTALS & PROOFS

## 🎯 Day Objective
Understand the greedy algorithm paradigm, when it guarantees optimality, and how to prove correctness clearly in a 45-minute interview.

### ⏱️ Time Allocation
- **Concept Mastery:** 50 minutes
- **Visual Learning:** 20 minutes
- **Problem Understanding:** 20 minutes

---

## 🔍 PART 1: WHAT IS A GREEDY ALGORITHM?

### The Core Idea
A **greedy algorithm** builds a solution piece by piece, always picking the option that looks best **right now** without looking ahead or reconsidering past choices.

Think of it like making change at a cash register: if you need to hand someone 37 cents using US coins, you don't search every possible combination of pennies and nickels. You immediately grab a quarter (25¢), then a dime (10¢), then two pennies (2¢). Each step is irreversible, shrinks the remaining amount, and respects the constraint that you cannot exceed the target.

### How a Greedy Algorithm Operates
1. **Pick the best immediate option:** At each step, select the candidate that maximizes or minimizes your local objective.
2. **Commit without looking back:** Make an irreversible decision—unlike backtracking or Dynamic Programming, you never undo a greedy choice.
3. **Check feasibility:** Ensure the chosen candidate does not violate any problem constraints (such as overlapping intervals or exceeding capacity).
4. **Reduce and repeat:** Shrink the problem to a smaller remaining instance and continue until the solution is complete.

### Greedy vs. Dynamic Programming

| Dimension | Greedy | Dynamic Programming |
| :--- | :--- | :--- |
| **Decision-making** | Local (best choice right now) | Global (considers all future subproblems) |
| **Subproblems** | Solves only one branch forward | Evaluates and combines all relevant subproblems |
| **Memoization** | Not needed | Essential to avoid recomputation |
| **Proof of optimality** | Must prove via Exchange Argument or Greedy Stays Ahead | Follows from optimal substructure + recurrence |
| **Typical Time Complexity** | Usually `O(N log N)` (dominated by sorting) | Usually `O(N^2)` or `O(N * W)` |
| **Typical Auxiliary Space** | `O(1)` to `O(N)` | `O(N)` to `O(N^2)` for DP table |
| **When to use** | Problems with Greedy Choice Property | Overlapping subproblems where greedy fails |

### Greedy Algorithm Decision Flow

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef start fill:#e1f5fe,stroke:#0288d1,color:#01579b,stroke-width:2px
    classDef check fill:#fff8e1,stroke:#f57f17,color:#e65100,stroke-width:2px
    classDef action fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20,stroke-width:2px
    classDef fail fill:#ffebee,stroke:#d32f2f,color:#b71c1c,stroke-width:2px

    Start["🚀 Start: Sort Candidates"]:::start --> Check{"🔍 Next Candidate<br/>Feasible?"}:::check
    Check -->|"✅ Yes"| Pick["➕ Commit Greedy Choice<br/>& Update State"]:::action
    Check -->|"❌ No"| Skip["⏭️ Skip Candidate"]:::fail
    Pick --> Done{"🎯 End of Input?"}:::check
    Skip --> Done
    Done -->|"🔄 No"| Check
    Done -->|"🏁 Yes"| Return["🏆 Return Solution"]:::start
```

---

## 🔍 PART 2: WHEN DOES GREEDY WORK? (THE THEORY)

### The Two Necessary Conditions
For a greedy algorithm to guarantee the global optimum (rather than just a decent heuristic), the problem **must** satisfy two properties:

#### ✅ Condition 1: Optimal Substructure
A problem has **optimal substructure** if, after you make your first greedy choice, the remaining subproblem is a smaller, independent instance of the exact same problem—and an optimal solution to the whole problem must contain an optimal solution to that remaining subproblem.

In **Activity Selection**, once you pick the activity that finishes earliest (say, at time `4`), the remaining problem is simply: *"Select the maximum number of non-overlapping activities from those that start at or after time `4`."* Notice how the structure is identical, just on a smaller set of candidates.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    classDef root fill:#e1f5fe,stroke:#0288d1,color:#01579b,stroke-width:2px
    classDef pick fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20,stroke-width:2px
    classDef sub fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c,stroke-width:2px

    All["📦 All Activities<br/>[0 ... N - 1]"]:::root --> Pick["✅ Pick Earliest Finish<br/>Activity A (finishes at f1)"]:::pick
    Pick --> Sub["🔍 Independent Subproblem<br/>Activities with start &gt;= f1"]:::sub
    Sub --> Opt["🏆 Optimal(All) =<br/>{A} + Optimal(Sub)"]:::pick
```

#### ✅ Condition 2: Greedy Choice Property
A problem has the **greedy choice property** if there exists *at least one* globally optimal solution that contains your greedy first choice. Notice the wording: the optimal solution doesn't have to be unique! You only need to guarantee that picking the greedy option never locks you out of achieving the best possible score.

In **Activity Selection**, suppose `A` is the activity with the earliest finish time overall. Consider *any* optimal schedule `OPT`:
1. If `A` is already in `OPT`, we are done.
2. If `A` is not in `OPT`, let `B` be the first activity in `OPT`. Because `A` has the earliest finish time overall, we know `finish(A) <= finish(B)`.
3. If we **swap** `B` out and put `A` in its place, `A` still finishes before the second activity in `OPT` starts. So the modified schedule is 100% valid and has the exact same number of activities! That proves `A` belongs to an optimal solution.

---

## 🔍 PART 3: EXCHANGE ARGUMENT (PROOF TECHNIQUE)

### What is an Exchange Argument?
The **Exchange Argument** is the standard interview proof technique for greedy algorithms. Instead of trying to prove your greedy algorithm is better from scratch, you start with *any* hypothetical optimal solution `OPT` and show that you can transform `OPT` step by step into your greedy solution `G` without ever making the score worse.

### Step-by-Step Exchange Argument Template
1. **Assume an arbitrary optimal solution `OPT`:** Write `OPT = (c_1, c_2, ..., c_k)`.
2. **Identify your greedy choice `g_1`:** State what your algorithm picks first.
3. **Compare and Exchange:** Find the first point where `OPT` differs from `G`. Swap `OPT`'s choice `c_1` for `g_1` to form a new solution `OPT'`.
4. **Verify feasibility and optimality:** Show that `OPT'` still obeys all constraints and that `score(OPT')` is at least as good as `score(OPT)` (for maximization) or `cost(OPT') <= cost(OPT)` (for minimization).
5. **Repeat by induction:** Apply the same swap to the remaining subproblem until `OPT` is completely transformed into `G`. Since no swap ever hurt the score, `G` must be optimal.

### Visualising the Swap

| Schedule | Position 1 | Position 2 | Position 3 | Position 4 | Validity & Score |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Arbitrary `OPT`** | `c_1` (0–6) | `c_2` (7–9) | `c_3` (10–15) | `c_4` (16–18) | Valid, 4 activities |
| **Exchange `c_1 -> g_1`** | `g_1` (1–4) | `c_2` (7–9) | `c_3` (10–15) | `c_4` (16–18) | Still valid (`4 <= 7`), still 4 activities! |

Because `g_1` finishes no later than `c_1`, swapping it in can never collide with `c_2`, and it preserves the exact same total count. Then, after choosing `g_1`, the remaining problem (*"select the maximum activities starting at or after `finish(g_1)`"*) has the exact same structure, so by induction the greedy strategy remains optimal for every subsequent step.

---

## 🔍 PART 4: GREEDY ALGORITHM TEMPLATE & INTERVIEW READINESS

### The Generic Structure
Almost every greedy algorithm you write in an interview follows a clean three-part template:
1. **Sort (or Heapify):** Order candidates by the critical greedy criterion (finish time, value-to-weight ratio, profit, or edge weight). This is the most important design decision—if you pick the wrong sort key, the algorithm fails.
2. **Initialize State:** Set up your tracking variables (e.g., `last_finish`, `remaining_capacity`, or a Disjoint Set Union structure) and an empty result container.
3. **Single-Pass Greedy Scan:** Iterate through the sorted candidates, check feasibility against your current state, commit valid choices, and return the accumulated result.

### Clarifying Bounds & Constraints (What to Ask First)
Before coding a greedy solution in an interview, always clarify:
- **Input Size (`N`):** Can `N` be `0` or `1`? If `N <= 10^5`, an `O(N log N)` sort is well within time limits.
- **Value Ranges & Overflow:** Are weights, profits, or timestamps integers or floating-point? Could sums overflow a 32-bit integer (`int` vs `long`)?
- **Boundary Inclusivity:** For intervals, is `[1, 4]` followed by `[4, 7]` considered overlapping or non-overlapping (`start >= last_finish` vs `start > last_finish`)?
- **Tie-Breaking:** If two items have the same finish time or ratio, does tie-breaking affect correctness?

### 🗣️ What to Say Out Loud (Day 1 Talk Track)
> *"I want to check if a greedy approach works here before jumping to Dynamic Programming. If we sort by [criterion], my local choice leaves the remaining subproblem completely independent, and by an exchange argument, swapping any optimal first choice with my greedy choice won't hurt the score. Let me double-check with a quick counterexample first to make sure there are no discrete packing traps."*

---

## 🎯 DAY 1 SUMMARY

### Key Concepts & Complexity
- **Greedy works only when** a problem has both **Optimal Substructure** and the **Greedy Choice Property**.
- **Exchange Argument** is your go-to proof: swap `OPT`'s choice with your greedy choice and show feasibility + score are preserved.
- **Sorting is the heart of greedy:** Choosing the right sort criterion determines everything.
- **Complexity Breakdown:**
  - **Time Complexity:** `O(N log N)` when sorting is required (or `O(N)` if input is already sorted).
  - **Auxiliary Space:** `O(1)` if sorting in-place, or `O(N)` if copying input to avoid mutating caller data.
  - **Output Space:** `O(K)` where `K <= N` is the number of selected items (or `O(1)` if returning a scalar count/value).

---

# 📅 DAY 2: ACTIVITY SELECTION & INTERVAL PROBLEMS

## 🎯 Day Objective
Master interval scheduling problems, understand the **"Greedy Stays Ahead"** proof technique, and handle common interview variations cleanly.

### ⏱️ Time Allocation
- **Core Problem:** 35 minutes
- **Greedy Stays Ahead:** 20 minutes
- **Variations:** 25 minutes
- **Problem Analysis:** 10 minutes

---

## 🔍 PART 1: ACTIVITY SELECTION DEEP DIVE

### Problem Definition
You are given `N` activities, where each activity `i` has a `(start, finish)` time. Your goal is to select the **maximum number of mutually non-overlapping activities**, where two activities do not overlap if `finish(i) <= start(j)`. Notice that we are maximizing the **count** of activities, not their total weight or duration.

For example, given `[(1,4), (3,5), (0,6), (5,7), (3,8), (5,9), (6,10), (8,11), (8,12), (2,14), (12,16)]`, one optimal selection of size 4 is `[(1,4), (5,7), (8,11), (12,16)]`.

### Why Not Dynamic Programming?
You *could* solve this with Dynamic Programming by defining `dp[i]` as the maximum activities among the first `i` items, which takes `O(N^2)` time (or `O(N log N)` with binary search) and `O(N)` auxiliary space. However, greedy is strictly better here: sorting by finish time and scanning once takes `O(N log N)` time, uses minimal memory, and is far simpler to code and explain.

### Why Sort by Finish Time?
Let's compare two competing choices on the same timeline `[1 ... 16]`:

| Candidate | Interval | Remaining Timeline | Verdict |
| :--- | :--- | :--- | :--- |
| **Activity A (Earliest Finish)** | `[1, 4]` | `[4 ... 16]` (12 units open) | ✅ **Best Choice:** Leaves maximum room for future activities |
| **Activity B (Later Finish)** | `[3, 7]` | `[7 ... 16]` (9 units open) | ❌ **Suboptimal:** Blocks `[4 ... 7]` unnecessarily |

> [!NOTE]
> **The Core Greedy Principle:** When we pick the activity that finishes earliest (Activity A at time `4`), we leave the largest possible contiguous time window remaining (`[4 ... 16]`). Choosing an activity that finishes later can never allow more future activities than Activity A.

### Activity Selection Algorithm Flow

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef sort fill:#e1f5fe,stroke:#0288d1,color:#01579b,stroke-width:2px
    classDef check fill:#fff8e1,stroke:#f57f17,color:#e65100,stroke-width:2px
    classDef pick fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20,stroke-width:2px
    classDef skip fill:#ffebee,stroke:#d32f2f,color:#b71c1c,stroke-width:2px

    Start["🚀 Sort Activities by<br/>Finish Time (Tie-break: Start)"]:::sort --> Init["📌 Pick First Activity<br/>Set lastFinish = first.Finish"]:::pick
    Init --> Loop{"🔍 Next Activity:<br/>start &gt;= lastFinish?"}:::check
    Loop -->|"✅ Yes (Compatible)"| Add["➕ Add to Selected<br/>Update lastFinish = finish"]:::pick
    Loop -->|"❌ No (Overlaps)"| Drop["⏭️ Skip Activity"]:::skip
    Add --> More{"More Activities?"}:::check
    Drop --> More
    More -->|"🔄 Yes"| Loop
    More -->|"🏁 No"| Done["🏆 Return Selected List"]:::sort
```

### Step-by-Step Trace
After sorting `[(1,4), (3,5), (0,6), (5,7), (3,8), (5,9), (6,10), (8,11), (8,12), (2,14), (12,16)]` by finish time:

| Step | Candidate `(start, finish)` | `last_finish` | Condition `start >= last_finish` | Action | Selected Set |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `(1, 4)` | `—` | First activity | **Pick** (`last_finish = 4`) | `[(1,4)]` |
| 2 | `(3, 5)` | `4` | `3 >= 4` -> False | Skip (overlaps) | `[(1,4)]` |
| 3 | `(0, 6)` | `4` | `0 >= 4` -> False | Skip (overlaps) | `[(1,4)]` |
| 4 | `(5, 7)` | `4` | `5 >= 4` -> True | **Pick** (`last_finish = 7`) | `[(1,4), (5,7)]` |
| 5 | `(3, 8)` | `7` | `3 >= 7` -> False | Skip (overlaps) | `[(1,4), (5,7)]` |
| 6 | `(5, 9)` | `7` | `5 >= 7` -> False | Skip (overlaps) | `[(1,4), (5,7)]` |
| 7 | `(6, 10)` | `7` | `6 >= 7` -> False | Skip (overlaps) | `[(1,4), (5,7)]` |
| 8 | `(8, 11)` | `7` | `8 >= 7` -> True | **Pick** (`last_finish = 11`) | `[(1,4), (5,7), (8,11)]` |
| 9 | `(8, 12)` | `11` | `8 >= 11` -> False | Skip (overlaps) | `[(1,4), (5,7), (8,11)]` |
| 10 | `(2, 14)` | `11` | `2 >= 11` -> False | Skip (overlaps) | `[(1,4), (5,7), (8,11)]` |
| 11 | `(12, 16)` | `11` | `12 >= 11` -> True | **Pick** (`last_finish = 16`) | `[(1,4), (5,7), (8,11), (12,16)]` |

**Result:** 4 activities selected.

---

## 🔍 PART 2: GREEDY STAYS AHEAD TECHNIQUE

### What Does "Greedy Stays Ahead" Mean?
Instead of swapping elements in an exchange argument, **"Greedy Stays Ahead"** proves optimality by showing that at every step `i`, your greedy solution `G = (g_1, g_2, ..., g_k)` has a strictly better or equal resource position than *any* other valid solution `O = (o_1, o_2, ..., o_m)`.

For Activity Selection, "staying ahead" means:
- **Claim:** For every index `i`, `finish(g_i) <= finish(o_i)`.

### Proof by Induction
1. **Base Case (`i = 1`):** `g_1` is the activity with the earliest finish time overall, so `finish(g_1) <= finish(o_1)` is guaranteed.
2. **Inductive Step:** Assume `finish(g_i) <= finish(o_i)`. Because greedy finished step `i` no later than `O` did, every activity that is compatible with `o_i` is *also* compatible with `g_i`. Since greedy picks `g_{i+1}` as the earliest-finishing available activity, we must have `finish(g_{i+1}) <= finish(o_{i+1})`.
3. **Why this implies optimality:** `O` can never "overtake" `G` to fit an extra activity at the end. If `O` could fit an `(k+1)`-th activity after `o_k`, that same activity would also be available after `g_k`, so greedy would have picked it too!

### Visual Comparison: Greedy vs. Any Other Solution `O`

| Step | Greedy Choice `g_i` | Other Solution `o_i` | Who Stays Ahead? |
| :--- | :--- | :--- | :--- |
| **Step 1** | `[0, 4]` (finishes at 4) | `[0, 6]` (finishes at 6) | Greedy (`4 <= 6`) |
| **Step 2** | `[5, 7]` (finishes at 7) | `[7, 9]` (finishes at 9) | Greedy (`7 <= 9`) |
| **Step 3** | `[8, 11]` (finishes at 11) | `[10, 15]` (finishes at 15) | Greedy (`11 <= 15`) |
| **Step 4** | `[12, 16]` (finishes at 16) | *(no room left)* | Greedy wins (4 vs. 3) |

---

## 🔍 PART 3: INTERVAL SCHEDULING VARIATIONS

### Variation 1: Weighted Activity Selection (Greedy Fails -> Use DP)
If each activity also has a **value/weight** and your goal is to maximize total weight rather than count, **greedy by finish time fails**.

**Counterexample:**
- Activity `A`: `[0, 10]`, weight `100`
- Activity `B`: `[0, 5]`, weight `10`
- Activity `C`: `[5, 10]`, weight `10`

Greedy by finish time picks `B` and `C` for a total weight of `20`, whereas picking `A` alone yields `100`. Because greedy cannot weigh a long, high-value interval against multiple short ones, you must use **Dynamic Programming** (`dp[i] = max(dp[i-1], weight[i] + dp[latest_non_overlapping(i)])`) in `O(N log N)` time and `O(N)` auxiliary space.

### Variation 2: Interval Partitioning (Minimum Meeting Rooms)
Here, every activity must be scheduled—none can be dropped—and overlapping intervals require separate rooms. Our goal is to minimize the peak number of concurrent rooms.

**Example Intervals:** `(1,3), (2,4), (3,5), (1,2), (4,6)`

#### Sweep-Line Timeline & Room Allocation Trace

| Event Time | Event Trigger | Delta | Active Rooms | Peak Rooms (`max`) | Room Assignment Note |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Time 1** | `START(1,3)`, `START(1,2)` | `+2` | 2 | 2 | Room 1 takes `(1,3)`, Room 2 takes `(1,2)` |
| **Time 2** | `END(1,2)`, `START(2,4)` | `0` | 2 | 2 | `(1,2)` ends, so Room 2 is reused for `(2,4)` |
| **Time 3** | `END(1,3)`, `START(3,5)` | `0` | 2 | 2 | `(1,3)` ends, so Room 1 is reused for `(3,5)` |
| **Time 4** | `END(2,4)`, `START(4,6)` | `0` | 2 | 2 | `(2,4)` ends, so Room 2 is reused for `(4,6)` |
| **Time 5** | `END(3,5)` | `-1` | 1 | 2 | Room 1 becomes free |
| **Time 6** | `END(4,6)` | `-1` | 0 | 2 | Room 2 becomes free |

- **Time Complexity:** `O(N log N)` (sorting start and end timestamps).
- **Auxiliary Space:** `O(N)` (storing the sorted start and end arrays).
- **Output Space:** `O(1)` (returning a single integer count).

### Variation 3: Job Sequencing with Deadlines

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef sort fill:#e1f5fe,stroke:#0288d1,color:#01579b,stroke-width:2px
    classDef slot fill:#e8f5e9,stroke:#388e3c,color:#1b5e20,stroke-width:2px
    classDef prune fill:#ffebee,stroke:#d32f2f,color:#b71c1c,stroke-width:1.5px

    R["💼 Job Sequencing with<br/>Deadlines & Profits"]:::sort --> S1["1️⃣ Sort all jobs in<br/>descending order of profit"]:::sort
    S1 --> S2["2️⃣ For each job j: Find<br/>latest free slot t &lt;= deadline(j)"]:::slot
    S2 -->|"Slot available"| Sched["✅ Schedule job j at slot t<br/>Add profit(j)"]:::slot
    S2 -->|"No slot &lt;= deadline(j)"| Drop["❌ All prior slots taken:<br/>Drop job j"]:::prune
```

### Edge-Case Dry Runs & Interview Talk Track (Day 2)
- **Empty input (`[]`):** Returns `[]` (0 activities) or `0` rooms immediately via guard clause.
- **Single activity `[(2, 5)]`:** Returns `[(2, 5)]` (1 activity) or `1` room.
- **Touching boundaries `[(1, 4), (4, 6)]`:** When `start >= last_finish` is allowed, both are selected (`2` activities, `1` room). Always confirm with the interviewer whether endpoints are half-open `[start, end)` or closed `[start, end]`.
- **Ties in finish time `[(1, 5), (3, 5)]`:** Either can be picked first without affecting the maximum count, though tie-breaking by `start` keeps output deterministic.

### 🗣️ What to Say Out Loud (Day 2 Talk Track)
> *"Since all activities have equal weight and we want to maximize count, sorting by finish time ensures we always leave the largest possible remaining timeline. By 'greedy stays ahead', our finish time at step `i` is always less than or equal to any other valid schedule's `i`-th finish time, so no schedule can fit more activities."*

---

## 🎯 DAY 2 SUMMARY

### Comparison Table: Interval Problems

| Problem | Goal | Approach | Time Complexity | Auxiliary Space | Output Space |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Activity Selection** | Max count | Greedy (sort by finish) | `O(N log N)` | `O(N)` (or `O(1)` in-place) | `O(K)` |
| **Weighted Interval Scheduling** | Max total value | Dynamic Programming | `O(N log N)` (with binary search) | `O(N)` | `O(N)` (or `O(1)` for max value) |
| **Minimum Meeting Rooms** | Min rooms | Two-pointer sweep line | `O(N log N)` | `O(N)` | `O(1)` |
| **Job Sequencing** | Max total profit | Greedy (sort by profit) | `O(N log N + N * D)` | `O(N + D)` | `O(D)` |

---

# 📅 DAY 3: HUFFMAN CODING & OPTIMAL PREFIX TREES

## 🎯 Day Objective
Understand optimal prefix codes, the Huffman coding algorithm, and how to prove its optimality using an exchange argument.

### ⏱️ Time Allocation
- **Prefix Codes Concept:** 25 minutes
- **Huffman Algorithm:** 30 minutes
- **Correctness Proof:** 20 minutes
- **Applications:** 15 minutes

---

## 🔍 PART 1: PREFIX CODES AND ENCODING

### What is a Prefix Code?
A **prefix code** (more accurately, a *prefix-free code*) is a set of binary codewords where **no codeword is a prefix of any other codeword**.

Why does that matter? Because it enables **unambiguous decoding without delimiters**!
- **Bad (Not Prefix-Free):** Suppose `a = 0` and `b = 01`. When you read `"01"`, you cannot tell if it means `"a"` followed by `"1..."` or `"b"`.
- **Good (Prefix-Free):** Suppose `a = 00`, `b = 01`, `c = 10`, `d = 11`. Reading `"000110"` from left to right uniquely decodes as `[00][01][10] = a, b, c`.

### The Prefix Code Tree
Every prefix-free code corresponds to a binary tree where **characters live only at the leaves**. Moving left appends `0` and moving right appends `1`. Because no character is an ancestor of another character, no codeword can ever be a prefix of another.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
graph TD
    classDef internalNode fill:#e1f5fe,stroke:#0288d1,stroke-width:2px,color:#01579b
    classDef charLeaf fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20

    Root["👑 Root"]:::internalNode
    LeafA["🅰️ 'A'<br/>(Code: 0)"]:::charLeaf
    InternalB["Internal Node"]:::internalNode
    LeafC["🅲 'C'<br/>(Code: 10)"]:::charLeaf
    LeafD["🅳 'D'<br/>(Code: 11)"]:::charLeaf

    Root -->|"0 (Left)"| LeafA
    Root -->|"1 (Right)"| InternalB
    InternalB -->|"0 (Left)"| LeafC
    InternalB -->|"1 (Right)"| LeafD
```

#### Prefix Decoding Example: Bitstream `"01011"`
1. `0` -> Traverses Left -> Reaches Leaf **A** (Codeword `"0"`, outputs `'A'`). Returns to Root.
2. `1` -> Traverses Right -> Enters Internal Node.
3. `0` -> Traverses Left -> Reaches Leaf **C** (Codeword `"10"`, outputs `'C'`). Returns to Root.
4. `1` -> Traverses Right -> Enters Internal Node.
5. `1` -> Traverses Right -> Reaches Leaf **D** (Codeword `"11"`, outputs `'D'`). Returns to Root.

**Decoded Message:** `'A', 'C', 'D'` (unique, instantaneous decoding).

### Fixed-Length vs. Variable-Length Codes
With 4 characters `{A, B, C, D}`, a fixed-length code uses 2 bits per character (`00, 01, 10, 11`), so a 10-character message always takes `20` bits. However, if `A` appears 50% of the time, `B` 25%, `C` 15%, and `D` 10%, assigning short codes to frequent symbols (`A=0`, `B=10`, `C=110`, `D=111`) drops the average length to `1.75` bits per character.

| Character | Frequency | Ideal Code Length |
| :--- | :--- | :--- |
| `A` | `0.45` | 1 bit (shortest) |
| `D` | `0.16` | 3 bits |
| `B` | `0.13` | 3–4 bits |
| `C` | `0.12` | 3–4 bits |
| `E` | `0.09` | 4 bits |
| `F` | `0.05` | 4 bits (longest) |

---

## 🔍 PART 2: HUFFMAN CODING ALGORITHM

### How the Algorithm Works
Given `K` unique characters with positive frequencies:
1. Create a leaf node for each character and insert all `K` nodes into a **Min-Heap** keyed by frequency.
2. Repeat `K - 1` times:
   - Extract the two nodes with the **minimum frequencies**.
   - Create a new internal parent node whose frequency is the sum of the two children.
   - Insert the new parent node back into the Min-Heap.
3. The single remaining node in the heap is the **root** of the optimal Huffman tree. Traverse from root to leaves (`0` for left, `1` for right) to read off each codeword.

### Step-by-Step Merge Trace
Let's trace the classic 6-character example: `A:5, B:9, C:12, D:13, E:16, F:45` (total frequency = `100`).

| Step | Min-Heap Before Merge | Two Smallest Extracted | Merged Node Created | Min-Heap After Merge |
| :--- | :--- | :--- | :--- | :--- |
| **Init** | `A:5, B:9, C:12, D:13, E:16, F:45` | `—` | `—` | `A:5, B:9, C:12, D:13, E:16, F:45` |
| **1** | `A:5, B:9, C:12, D:13, E:16, F:45` | `A:5`, `B:9` | `AB:14` | `C:12, D:13, AB:14, E:16, F:45` |
| **2** | `C:12, D:13, AB:14, E:16, F:45` | `C:12`, `D:13` | `CD:25` | `AB:14, E:16, CD:25, F:45` |
| **3** | `AB:14, E:16, CD:25, F:45` | `AB:14`, `E:16` | `ABE:30` | `CD:25, ABE:30, F:45` |
| **4** | `CD:25, ABE:30, F:45` | `CD:25`, `ABE:30` | `CDABE:55` | `F:45, CDABE:55` |
| **5** | `F:45, CDABE:55` | `F:45`, `CDABE:55` | `ROOT:100` | `ROOT:100` (Done!) |

### Resulting Codewords & Total Bit Cost

| Char | Freq | Codeword | Length | `Freq * Length` |
| :--- | :--- | :--- | :--- | :--- |
| `F` | `45` | `0` | 1 | `45` |
| `C` | `12` | `100` | 3 | `36` |
| `D` | `13` | `101` | 3 | `39` |
| `A` | `5` | `1100` | 4 | `20` |
| `B` | `9` | `1101` | 4 | `36` |
| `E` | `16` | `111` | 3 | `48` |
| **Total** | **100** | `—` | `—` | **224 bits** |

Notice how a fixed-length 3-bit code for 6 characters would require `100 * 3 = 300` bits—Huffman saves `76` bits (`25.3%`).

---

## 🔍 PART 3: CORRECTNESS PROOF

### Why Huffman is Optimal
We want to minimize the total weighted path length: `Sum(freq[c] * depth[c])`.

1. **Greedy Choice Property (Exchange Argument):** Suppose `x` and `y` are the two characters with the lowest frequencies. In any optimal tree `T`, there must be two sibling leaves at the maximum depth—call them `a` and `b`. If we swap `x` with `a` and `y` with `b`, we move *smaller* frequencies deeper and *larger* (or equal) frequencies shallower. That can only decrease or preserve the total weighted cost! Thus, there is always an optimal tree where `x` and `y` are siblings at the deepest level.
2. **Optimal Substructure:** Once `x` and `y` are merged into a single node `p` with `freq(p) = freq(x) + freq(y)`, the remaining problem of building the optimal tree for the `K - 1` nodes is identical in structure. By induction on `K`, Huffman builds the optimal tree for any `K >= 1`.

### Edge-Case Dry Runs & Interview Talk Track (Day 3)
- **Empty input (`{}`):** Returns an empty map `{}`.
- **Single unique symbol (`{'a': 10}`):** Without a guard, a tree with 1 node has depth `0` (empty codeword `""`). Always handle `K == 1` explicitly by assigning `"0"`.
- **All equal frequencies (`{'a': 5, 'b': 5, 'c': 5, 'd': 5}`):** Huffman naturally produces a balanced tree with 2-bit codes for every symbol.

### 🗣️ What to Say Out Loud (Day 3 Talk Track)
> *"To minimize `Sum(freq * depth)`, the two least-frequent symbols should sit at the deepest leaves as siblings. By putting them into a min-heap and merging the two smallest nodes at each step, we guarantee optimal substructure in `O(K log K)` time."*

---

## 🔍 PART 4: HUFFMAN CODING APPLICATIONS

### Real-World Uses
- **Text & Archive Compression:** Used inside `DEFLATE` (ZIP, GZIP) to compress symbol streams after LZ77 matching.
- **Image, Video & Audio:** JPEG, MPEG/H.264, and MP3 all use Huffman coding as a lossless entropy-coding stage after quantization.
- **Huffman vs. Arithmetic Coding:** Huffman assigns an integer number of bits per symbol (`O(K log K)` to build, very fast to decode), whereas Arithmetic Coding encodes an entire message as a single fraction in `[0, 1)` for slightly tighter compression (1–5% better) at the cost of higher complexity.

---

## 🎯 DAY 3 SUMMARY

### Complexity Breakdown
- **Time Complexity:** `O(K log K)` where `K` is the number of distinct symbols (`K - 1` heap merges, each `O(log K)`).
- **Auxiliary Space:** `O(K)` for the Min-Heap and the `2K - 1` nodes of the binary tree.
- **Output Space:** `O(K)` for the resulting character-to-codeword dictionary (up to `O(K^2)` worst-case total string length if frequencies grow like Fibonacci numbers).

---

# 📅 DAY 4: FRACTIONAL KNAPSACK & JOB SCHEDULING

## 🎯 Day Objective
Master knapsack variants, deadline-based job scheduling, and understand precisely when greedy works versus when Dynamic Programming is mandatory.

### ⏱️ Time Allocation
- **Knapsack Problem Family:** 25 minutes
- **Fractional Knapsack:** 20 minutes
- **Job Scheduling:** 25 minutes
- **Analysis & Comparison:** 20 minutes

---

## 🔍 PART 1: KNAPSACK PROBLEM FAMILY

### The Three Variants

| Variant | Item Rule | Greedy Works? | Optimal Approach | Time Complexity | Auxiliary Space |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Fractional Knapsack** | Can take any fraction (`0.0` to `1.0`) of an item | ✅ **Yes** | Greedy (sort by `value / weight`) | `O(N log N)` | `O(N)` (or `O(1)` in-place) |
| **0-1 Knapsack** | Must take all (`1`) or nothing (`0`) | ❌ **No** | Dynamic Programming | `O(N * W)` | `O(W)` (1D rolling array) |
| **Unbounded Knapsack** | Unlimited copies of each item, whole units | ❌ **No** | Dynamic Programming | `O(N * W)` | `O(W)` (1D rolling array) |

### Genuine Counterexample: Where Greedy Fails on 0-1 Knapsack
Suppose capacity `W = 10`, and we have three items:
- **Item A:** `weight = 6`, `value = 30` (`ratio = 5.0`)
- **Item B:** `weight = 5`, `value = 20` (`ratio = 4.0`)
- **Item C:** `weight = 5`, `value = 19` (`ratio = 3.8`)

Look at what happens in **Fractional** vs. **0-1** Knapsack:
- **Fractional Knapsack (Greedy works):** Pick all of `A` (`weight = 6, value = 30`), leaving `4` capacity. Take `4/5` of `B` (`weight = 4, value = 16`). Total value = `46`, which is optimal.
- **0-1 Knapsack (Greedy fails!):** Greedy by `value / weight` picks `A` (`weight = 6, value = 30`). Now only `4` capacity remains, so neither `B` (`weight = 5`) nor `C` (`weight = 5`) fits! Greedy finishes with `value = 30`. Meanwhile, the **optimal 0-1 solution** skips `A` and takes `B + C` (`weight = 10, value = 39`). Because items cannot be split, greedy leaves wasted capacity and misses the optimum.

---

## 🔍 PART 2: FRACTIONAL KNAPSACK — GREEDY WORKS!

### The Algorithm
1. Compute `ratio[i] = value[i] / weight[i]` for each item (handling `weight == 0` items first by taking any with positive value for free).
2. Sort items in **descending** order of `ratio` (in code, you can cross-multiply `b.Value * a.Weight` vs `a.Value * b.Weight` to avoid floating-point precision drift).
3. Scan through the sorted items:
   - If `item.Weight <= remainingCapacity`, take the entire item and subtract its weight.
   - Otherwise, take the exact remaining fraction `remainingCapacity / item.Weight`, add `item.Value * fraction`, set `remainingCapacity = 0`, and stop.

### Step-by-Step Trace
Given `W = 10` and items `A(w=2, v=10, r=5.0)`, `B(w=3, v=6, r=2.0)`, `C(w=5, v=12, r=2.4)`, `D(w=7, v=8, r=1.14)`, `E(w=1, v=4, r=4.0)`:

Sorted order by ratio: `A (5.0) -> E (4.0) -> C (2.4) -> B (2.0) -> D (1.14)`.

| Step | Item | Weight / Value | Ratio | Remaining Capacity | Decision | Running Value |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `A` | `w=2, v=10` | `5.0` | `10` | Take 100% (`rem = 8`) | `10.0` |
| 2 | `E` | `w=1, v=4` | `4.0` | `8` | Take 100% (`rem = 7`) | `14.0` |
| 3 | `C` | `w=5, v=12` | `2.4` | `7` | Take 100% (`rem = 2`) | `26.0` |
| 4 | `B` | `w=3, v=6` | `2.0` | `2` | Take `2/3` (`rem = 0`) | `30.0` |
| 5 | `D` | `w=7, v=8` | `1.14` | `0` | Stop (knapsack full) | `30.0` |

### Why Greedy is Optimal (Exchange Argument)
Because items can be split arbitrarily, any optimal solution `O` fills the knapsack to capacity `W` (assuming total available weight `>= W`). If `O` contains any weight from a lower-ratio item while leaving out some weight of a higher-ratio item that greedy took, we can swap `1` unit of the lower-ratio item in `O` for `1` unit of the higher-ratio item. That swap keeps total weight unchanged and strictly increases `O`'s value—contradicting that `O` was optimal.

### Edge-Case Dry Runs (Fractional Knapsack)
- **Empty items or `capacity == 0`:** Immediately return `0.0`.
- **Zero-weight items (`weight == 0, value > 0`):** Cannot divide by zero! Take them unconditionally before sorting since they consume zero capacity.
- **Total weight `< capacity`:** Take 100% of all items and return their sum.

---

## 🔍 PART 3: JOB SCHEDULING WITH DEADLINES

### The Problem
You are given `N` jobs, where each job takes **1 unit of time**, has a `deadline >= 1`, and earns a `profit` if completed at or before its deadline. Only one job can run per time slot, and our goal is to **maximize total profit**.

### Greedy Strategy: Sort by Profit, Schedule as Late as Possible
1. Sort all jobs in **descending** order of `profit`.
2. Track occupied time slots `1 ... maxDeadline`.
3. For each job, scan backward from `min(maxDeadline, job.deadline)` down to `1`:
   - Place the job in the **latest available slot** `<= deadline`. Why as late as possible? Because saving earlier slots keeps maximum flexibility for future jobs with tighter deadlines!
   - If no slot is free, skip the job.

### Step-by-Step Trace
Given jobs: `J1(d=2, p=100)`, `J2(d=1, p=19)`, `J3(d=2, p=27)`, `J4(d=1, p=25)`, `J5(d=3, p=15)`, `J6(d=3, p=20)`.

Sorted by profit descending: `J1 (100), J3 (27), J4 (25), J6 (20), J2 (19), J5 (15)`.

| Step | Job | Deadline / Profit | Target Search | Slot Assigned | Slots `[1, 2, 3]` | Running Profit |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `J1` | `d=2, p=100` | `2 -> 1` | Slot `2` | `[_, J1, _]` | `100` |
| 2 | `J3` | `d=2, p=27` | `2 (taken) -> 1` | Slot `1` | `[J3, J1, _]` | `127` |
| 3 | `J4` | `d=1, p=25` | `1 (taken)` | Skipped | `[J3, J1, _]` | `127` |
| 4 | `J6` | `d=3, p=20` | `3` | Slot `3` | `[J3, J1, J6]` | `147` |
| 5 | `J2` | `d=1, p=19` | `1 (taken)` | Skipped | `[J3, J1, J6]` | `147` |
| 6 | `J5` | `d=3, p=15` | `3, 2, 1 (all taken)` | Skipped | `[J3, J1, J6]` | `147` |

**Final Schedule:** `Time 1: J3`, `Time 2: J1`, `Time 3: J6` -> **Total Profit = 147**.

### 🗣️ What to Say Out Loud (Day 4 Talk Track)
> *"For Fractional Knapsack, splitting is allowed, so sorting by value-to-weight ratio is guaranteed optimal—and I'll guard against zero-weight items before dividing. For Job Sequencing, sorting by profit descending and placing each job in the latest free slot before its deadline preserves earlier slots for tighter-deadline jobs."*

---

## 🎯 DAY 4 SUMMARY

### Complexity Breakdown
- **Fractional Knapsack:**
  - **Time Complexity:** `O(N log N)` for sorting by ratio (`O(N)` scan afterward).
  - **Auxiliary Space:** `O(N)` for the sorted copy (or `O(1)` if sorting in-place).
  - **Output Space:** `O(1)` for the maximum total value.
- **Job Sequencing with Deadlines:**
  - **Time Complexity:** `O(N log N + N * D)` where `D` is `maxDeadline` (optimizable to `O(N log N)` using Disjoint Set Union with path compression to jump directly to the latest free slot).
  - **Auxiliary Space:** `O(N + D)` for the sorted jobs and slot array.
  - **Output Space:** `O(D)` for the scheduled job IDs.

---

# 📅 DAY 5: GREEDY IN SYSTEMS & ADVANCED TOPICS

## 🎯 Day Objective
See how greedy algorithms power graph networks (MST), caching (LRU), and NP-hard approximations (Set Cover), and build a reliable checklist for spotting greedy failures.

### ⏱️ Time Allocation
- **Greedy in Networks:** 20 minutes
- **Caching and LRU:** 20 minutes
- **Approximation Algorithms:** 20 minutes
- **When Greedy Fails:** 20 minutes
- **Integration & Reflection:** 10 minutes

---

## 🔍 PART 1: GREEDY IN NETWORKS — MINIMUM SPANNING TREE (MST)

### What is an MST?
Given a connected, undirected, weighted graph with `V` vertices and `E` edges, a **Minimum Spanning Tree (MST)** connects all `V` vertices using exactly `V - 1` edges with the smallest possible total edge weight and zero cycles.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
graph LR
    classDef node fill:#e1f5fe,stroke:#0288d1,color:#01579b,stroke-width:2px
    V1(("1")):::node ---|"weight: 7 (MST ✅)"| V2(("2")):::node
    V2 ---|"weight: 2 (MST ✅)"| V3(("3")):::node
    V1 ---|"weight: 9 (Skip ❌)"| V3
```

In this triangle, the MST picks edges `(2, 3)` (weight `2`) and `(1, 2)` (weight `7`) for a total weight of `9`, skipping `(1, 3)` (weight `9`).

### Kruskal's Algorithm (Edge-Centric Greedy)
1. Sort all `E` edges in **ascending** order of weight.
2. Initialize a **Union-Find (Disjoint Set Union)** structure where each vertex starts in its own component.
3. For each edge `(u, v)` in sorted order:
   - If `find(u) != find(v)` (different components), add the edge to the MST and `union(u, v)`.
   - Otherwise, skip it (adding it would create a cycle).
4. Stop once `V - 1` edges are added.

#### Step-by-Step Kruskal Trace (4-Vertex Graph)
Suppose we have vertices `{1, 2, 3, 4}` and edges `(2,3):2`, `(1,4):4`, `(3,4):5`, `(1,2):7`, `(1,3):9`:

| Step | Edge Considered | Weight | Components Before | Cycle Check | Action | MST Weight |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `(2, 3)` | `2` | `{1}, {2}, {3}, {4}` | Different | **Add** -> `{1}, {2,3}, {4}` | `2` |
| 2 | `(1, 4)` | `4` | `{1}, {2,3}, {4}` | Different | **Add** -> `{1,4}, {2,3}` | `6` |
| 3 | `(3, 4)` | `5` | `{1,4}, {2,3}` | Different | **Add** -> `{1,2,3,4}` | `11` |
| 4 | `(1, 2)` | `7` | `{1,2,3,4}` | Same component! | Skip (cycle) | `11` |
| 5 | `(1, 3)` | `9` | `{1,2,3,4}` | Same component! | Skip (already `V-1 = 3` edges) | `11` |

### Why Kruskal is Optimal (Cut Property / Exchange)
Suppose `e` is the cheapest edge that does not create a cycle. If `e` were not in some MST `T`, adding `e` to `T` would create a unique cycle containing another edge `e'` that crosses the same component cut. Since `e` was the cheapest available crossing edge, `weight(e) <= weight(e')`. Swapping `e'` out for `e` produces a valid spanning tree with weight `<= weight(T)`.

### Prim's Algorithm (Vertex-Centric Greedy)
Prim's algorithm grows a single tree starting from an arbitrary vertex using a Min-Heap to always pull the cheapest edge connecting an `in_tree` vertex to an `out_of_tree` vertex:
- **Kruskal** (`O(E log E)` time, `O(V + E)` auxiliary space) is great for **sparse graphs** and works naturally on disconnected graphs (producing a minimum spanning forest).
- **Prim** (`O(E log V)` time with binary heap, `O(V + E)` auxiliary space) is often faster on **dense graphs**.

---

## 🔍 PART 2: CACHING AND LRU

### LRU (Least Recently Used) Policy
In a cache of capacity `k`, when a page miss occurs and the cache is full, **LRU** greedily evicts the page that was **least recently used**. It relies on *temporal locality*: if you haven't touched a page in a long time, you are less likely to need it next.

Using a Hash Map + Doubly Linked List gives `O(1)` time per `get`/`put` and `O(k)` auxiliary space. While an **oracle** (`OPT`, evicting the page needed furthest in the future) achieves fewer misses, LRU is a practical online greedy heuristic because we cannot see future requests.

---

## 🔍 PART 3: APPROXIMATION ALGORITHMS (SET COVER)

For **NP-hard** problems like **Set Cover** (covering a universe of `N` elements using minimum-cost subsets), finding the exact optimum in polynomial time is intractable. Instead, **Greedy Set Cover** repeatedly picks the subset with the best **cost-effectiveness** (`number of newly covered elements / cost`).

While it does not guarantee the exact minimum cost, it guarantees an `O(log N)` **approximation ratio**—meaning `Greedy Cost <= (ln N + 1) * Optimal Cost`—in `O(M * N)` time and `O(N + M)` auxiliary space.

---

## 🔍 PART 4: WHEN GREEDY FAILS (AND HOW TO SPOT IT)

### Classic Greedy Failures

| Problem | Greedy Heuristic | Why It Fails | Concrete Counterexample | Correct Paradigm |
| :--- | :--- | :--- | :--- | :--- |
| **0-1 Knapsack** | Highest `value / weight` | Cannot split items; leaves dead space | `W=10`: `A(6,30)`, `B(5,20)`, `C(5,19)` -> Greedy `30` vs. Opt `39` | Dynamic Programming |
| **Coin Change (Arbitrary)** | Largest coin that fits | Large coin blocks better combination | Coins `{1, 3, 4}`, `amount=6` -> Greedy `4+1+1` (3) vs. Opt `3+3` (2) | Dynamic Programming / BFS |
| **Weighted Intervals** | Earliest finish time | Ignores weight/value | `[0,5]:10`, `[5,10]:10`, `[0,10]:100` -> Greedy `20` vs. Opt `100` | Dynamic Programming |
| **Travelling Salesman (TSP)** | Nearest neighbor | Local shortest hop forces huge final jump | 4-city asymmetric layout -> Nearest `100` vs. Opt `80` | DP (Bitmask) / Heuristics |

### Pre-Code Checklist: Will Greedy Work?
Before committing to greedy in an interview, run these four checks:
1. **Can I construct a 3-item counterexample?** Try breaking your sorting rule with a small skewed input (like `{1, 3, 4}` for coins or `W=10` for knapsack).
2. **Are choices divisible or independent?** Fractional choices and unweighted counts often admit greedy; discrete packing with weights usually requires DP.
3. **Can I state the Exchange Argument in one sentence?** If you cannot explain why swapping `OPT`'s choice with yours never hurts, you likely need DP.

---

## 🎯 DAY 5 SUMMARY

### Week 12 Complete Mastery Map

| Day | Core Paradigm | Key Algorithm / Technique | Time Complexity | Auxiliary Space | Output Space |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Day 1** | Foundations | Exchange Argument & Greedy Template | `O(N log N)` | `O(1)`–`O(N)` | `O(K)` / `O(1)` |
| **Day 2** | Intervals | Activity Selection & Sweep Line | `O(N log N)` | `O(N)` | `O(K)` / `O(1)` |
| **Day 3** | Prefix Trees | Huffman Coding (Min-Heap) | `O(K log K)` | `O(K)` | `O(K)` |
| **Day 4** | Packing & Deadlines | Fractional Knapsack & Job Sequencing | `O(N log N)` / `O(N log N + N*D)` | `O(N)` / `O(N + D)` | `O(1)` / `O(D)` |
| **Day 5** | Graphs & Systems | Kruskal/Prim MST, LRU, Set Cover | `O(E log E)` / `O(1)` / `O(M * N)` | `O(V + E)` / `O(k)` / `O(N + M)` | `O(V)` / `O(1)` / `O(M)` |

---

# 💻 PRODUCTION-READY IMPLEMENTATIONS (C# & PYTHON)

Below are complete, runnable, interview-ready implementations of the core Week 12 greedy algorithms in both **C# (.NET 8/9)** and **Python (3.11+)**. Each implementation includes guard clauses, inline comments explaining *why* the greedy invariant holds, and explicit complexity bounds.

---

## 1. Activity Selection (Maximum Non-Overlapping Intervals)

- **Time Complexity:** `O(N log N)` dominated by sorting by finish time (`O(N)` greedy scan afterward).
- **Auxiliary Space:** `O(N)` for the sorted copy (`O(1)` extra working memory if sorted in-place).
- **Output Space:** `O(K)` where `K <= N` is the number of selected activities.

### C# (.NET 8/9)
```csharp
using System;
using System.Collections.Generic;

public static class ActivitySelector
{
    public readonly record struct Activity(int Start, int Finish);

    /// <summary>
    /// Selects the maximum number of mutually non-overlapping activities.
    /// Non-overlapping condition: next.Start >= current.Finish.
    /// </summary>
    public static List<Activity> SelectMaxActivities(IReadOnlyList<Activity> activities)
    {
        ArgumentNullException.ThrowIfNull(activities);

        var selected = new List<Activity>();
        if (activities.Count == 0)
        {
            return selected;
        }

        // Copy before sorting so we do not mutate the caller's collection unexpectedly.
        var sorted = new List<Activity>(activities);

        // Greedy Choice: sort by earliest Finish time to maximize remaining timeline capacity.
        // Tie-break by Start time for deterministic ordering.
        sorted.Sort((a, b) =>
        {
            int finishCompare = a.Finish.CompareTo(b.Finish);
            return finishCompare != 0 ? finishCompare : a.Start.CompareTo(b.Start);
        });

        // Always pick the first activity (earliest finish overall).
        selected.Add(sorted[0]);
        int lastFinish = sorted[0].Finish;

        for (int i = 1; i < sorted.Count; i++)
        {
            Activity candidate = sorted[i];
            // Only pick if it starts at or after the last selected activity finishes.
            if (candidate.Start >= lastFinish)
            {
                selected.Add(candidate);
                lastFinish = candidate.Finish;
            }
        }

        return selected;
    }

    public static void Main()
    {
        var input = new Activity[]
        {
            new(1, 4), new(3, 5), new(0, 6), new(5, 7),
            new(3, 8), new(5, 9), new(6, 10), new(8, 11),
            new(8, 12), new(2, 14), new(12, 16)
        };

        List<Activity> result = SelectMaxActivities(input);
        Console.WriteLine($"Selected count: {result.Count}"); // Expected: 4
        foreach (Activity act in result)
        {
            Console.WriteLine($"({act.Start}, {act.Finish})");
        }
    }
}
```

### Python (3.11+)
```python
from __future__ import annotations


def select_max_activities(activities: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """
    Select the maximum number of non-overlapping (start, finish) activities.
    Two activities do not overlap when next_start >= prev_finish.
    """
    if not activities:
        return []

    # Greedy Choice: sort by finish time ascending (tie-break by start time).
    # Leaving the earliest possible finish time preserves maximum room for future picks.
    sorted_activities = sorted(activities, key=lambda act: (act[1], act[0]))

    selected: list[tuple[int, int]] = [sorted_activities[0]]
    last_finish = sorted_activities[0][1]

    for start, finish in sorted_activities[1:]:
        if start >= last_finish:
            selected.append((start, finish))
            last_finish = finish

    return selected


if __name__ == "__main__":
    sample = [
        (1, 4), (3, 5), (0, 6), (5, 7),
        (3, 8), (5, 9), (6, 10), (8, 11),
        (8, 12), (2, 14), (12, 16),
    ]
    chosen = select_max_activities(sample)
    print(f"Selected count: {len(chosen)} -> {chosen}")
```

---

## 2. Interval Partitioning (Minimum Meeting Rooms)

- **Time Complexity:** `O(N log N)` to sort start and end timestamps.
- **Auxiliary Space:** `O(N)` for the separate start and end arrays.
- **Output Space:** `O(1)` (returns a single integer count).

### C# (.NET 8/9)
```csharp
using System;
using System.Collections.Generic;

public static class MeetingRoomAllocator
{
    public readonly record struct Interval(int Start, int End);

    /// <summary>
    /// Computes the minimum number of rooms required so all intervals can run without overlap.
    /// Uses a two-pointer sweep over sorted start and end times.
    /// </summary>
    public static int MinMeetingRooms(IReadOnlyList<Interval> intervals)
    {
        ArgumentNullException.ThrowIfNull(intervals);
        if (intervals.Count == 0)
        {
            return 0;
        }

        int n = intervals.Count;
        int[] starts = new int[n];
        int[] ends = new int[n];

        for (int i = 0; i < n; i++)
        {
            starts[i] = intervals[i].Start;
            ends[i] = intervals[i].End;
        }

        Array.Sort(starts);
        Array.Sort(ends);

        int activeRooms = 0;
        int maxRooms = 0;
        int endPtr = 0;

        for (int startPtr = 0; startPtr < n; startPtr++)
        {
            // If the earliest-ending meeting finishes at or before this meeting starts,
            // we reuse that room instead of allocating a new one.
            if (starts[startPtr] >= ends[endPtr])
            {
                endPtr++;
            }
            else
            {
                activeRooms++;
                if (activeRooms > maxRooms)
                {
                    maxRooms = activeRooms;
                }
            }
        }

        return maxRooms;
    }

    public static void Main()
    {
        var meetings = new Interval[]
        {
            new(1, 3), new(2, 4), new(3, 5), new(1, 2), new(4, 6)
        };
        Console.WriteLine($"Minimum rooms: {MinMeetingRooms(meetings)}"); // Expected: 2
    }
}
```

### Python (3.11+)
```python
from __future__ import annotations


def min_meeting_rooms(intervals: list[tuple[int, int]]) -> int:
    """
    Return the minimum number of meeting rooms needed for all [start, end) intervals.
    """
    if not intervals:
        return 0

    starts = sorted(start for start, _ in intervals)
    ends = sorted(end for _, end in intervals)

    active_rooms = 0
    max_rooms = 0
    end_ptr = 0

    for start in starts:
        # Reuse a room if the earliest finishing meeting has already ended.
        if start >= ends[end_ptr]:
            end_ptr += 1
        else:
            active_rooms += 1
            max_rooms = max(max_rooms, active_rooms)

    return max_rooms


if __name__ == "__main__":
    sample = [(1, 3), (2, 4), (3, 5), (1, 2), (4, 6)]
    print(f"Minimum rooms: {min_meeting_rooms(sample)}")  # Expected: 2
```

---

## 3. Fractional Knapsack (Greedy by Value-to-Weight Ratio)

- **Time Complexity:** `O(N log N)` for sorting items by value-to-weight density.
- **Auxiliary Space:** `O(N)` for the sorted item copy (`O(1)` if input list can be sorted in-place).
- **Output Space:** `O(1)` (returns a single floating-point total value).

### C# (.NET 8/9)
```csharp
using System;
using System.Collections.Generic;

public static class FractionalKnapsackSolver
{
    public readonly record struct Item(double Value, double Weight);

    /// <summary>
    /// Maximizes total value in a knapsack of given capacity when items can be split fractionally.
    /// </summary>
    public static double MaximizeValue(IReadOnlyList<Item> items, double capacity)
    {
        ArgumentNullException.ThrowIfNull(items);
        ArgumentOutOfRangeException.ThrowIfNegative(capacity);

        if (items.Count == 0 || capacity == 0)
        {
            return 0.0;
        }

        // Filter out zero-weight items safely (or handle zero-weight positive-value edge cases).
        var sorted = new List<Item>(items.Count);
        double totalValue = 0.0;

        foreach (Item item in items)
        {
            if (item.Weight < 0 || item.Value < 0)
            {
                throw new ArgumentOutOfRangeException(nameof(items), "Item values and weights must be non-negative.");
            }

            if (item.Weight == 0)
            {
                totalValue += item.Value; // Free value consumes zero capacity.
            }
            else
            {
                sorted.Add(item);
            }
        }

        // Greedy Choice: sort descending by value/weight ratio (use cross-multiplication to avoid precision drift).
        sorted.Sort((a, b) => (b.Value * a.Weight).CompareTo(a.Value * b.Weight));

        double remainingCapacity = capacity;
        foreach (Item item in sorted)
        {
            if (remainingCapacity <= 0)
            {
                break;
            }

            if (item.Weight <= remainingCapacity)
            {
                // Take the whole item.
                totalValue += item.Value;
                remainingCapacity -= item.Weight;
            }
            else
            {
                // Take the exact remaining fraction that fits and fill the knapsack.
                double fraction = remainingCapacity / item.Weight;
                totalValue += item.Value * fraction;
                remainingCapacity = 0;
            }
        }

        return totalValue;
    }

    public static void Main()
    {
        var items = new Item[] { new(60, 10), new(100, 20), new(120, 30) };
        double maxVal = MaximizeValue(items, 50);
        Console.WriteLine($"Max fractional value: {maxVal:F2}"); // Expected: 240.00
    }
}
```

### Python (3.11+)
```python
from __future__ import annotations


def fractional_knapsack(items: list[tuple[float, float]], capacity: float) -> float:
    """
    Maximize total value for (value, weight) items with fractional splitting allowed.
    """
    if capacity < 0:
        raise ValueError("Capacity must be non-negative.")
    if not items or capacity == 0:
        return 0.0

    total_value = 0.0
    positive_weight_items: list[tuple[float, float]] = []

    for value, weight in items:
        if value < 0 or weight < 0:
            raise ValueError("Item value and weight must be non-negative.")
        if weight == 0:
            total_value += value
        else:
            positive_weight_items.append((value, weight))

    # Greedy Choice: highest value-per-unit-weight first.
    positive_weight_items.sort(key=lambda item: item[0] / item[1], reverse=True)

    remaining = capacity
    for value, weight in positive_weight_items:
        if remaining <= 0:
            break
        if weight <= remaining:
            total_value += value
            remaining -= weight
        else:
            total_value += value * (remaining / weight)
            remaining = 0.0

    return total_value


if __name__ == "__main__":
    sample_items = [(60.0, 10.0), (100.0, 20.0), (120.0, 30.0)]
    print(f"Max fractional value: {fractional_knapsack(sample_items, 50.0):.2f}")  # Expected: 240.00
```

---

## 4. Job Sequencing with Deadlines

- **Time Complexity:** `O(N log N + N * D)` where `D` is the maximum deadline (or `O(N log N)` using Disjoint Set Union for slot finding).
- **Auxiliary Space:** `O(N + D)` for the sorted job list and slot occupancy array.
- **Output Space:** `O(D)` for the list of scheduled job IDs.

### C# (.NET 8/9)
```csharp
using System;
using System.Collections.Generic;

public static class JobSequencer
{
    public readonly record struct Job(string Id, int Deadline, int Profit);

    /// <summary>
    /// Schedules unit-time jobs before their deadlines to maximize total profit.
    /// </summary>
    public static (int TotalProfit, List<string> ScheduledJobIds) ScheduleJobs(IReadOnlyList<Job> jobs)
    {
        ArgumentNullException.ThrowIfNull(jobs);
        if (jobs.Count == 0)
        {
            return (0, new List<string>());
        }

        var sorted = new List<Job>(jobs);
        // Greedy Choice: process highest-profit jobs first.
        sorted.Sort((a, b) => b.Profit.CompareTo(a.Profit));

        int maxDeadline = 0;
        foreach (Job job in sorted)
        {
            if (job.Deadline > maxDeadline)
            {
                maxDeadline = job.Deadline;
            }
        }

        if (maxDeadline <= 0)
        {
            return (0, new List<string>());
        }

        // Slots are 1-indexed [1..maxDeadline].
        string?[] slots = new string?[maxDeadline + 1];
        int totalProfit = 0;

        foreach (Job job in sorted)
        {
            if (job.Profit <= 0 || job.Deadline <= 0)
            {
                continue;
            }

            // Place the job as late as possible (at or before its deadline)
            // so earlier slots remain free for tighter-deadline jobs.
            int latestSlot = Math.Min(maxDeadline, job.Deadline);
            for (int t = latestSlot; t >= 1; t--)
            {
                if (slots[t] is null)
                {
                    slots[t] = job.Id;
                    totalProfit += job.Profit;
                    break;
                }
            }
        }

        var scheduled = new List<string>();
        for (int t = 1; t <= maxDeadline; t++)
        {
            if (slots[t] is not null)
            {
                scheduled.Add(slots[t]!);
            }
        }

        return (totalProfit, scheduled);
    }

    public static void Main()
    {
        var jobs = new Job[]
        {
            new("J1", 2, 100), new("J2", 1, 19), new("J3", 2, 27),
            new("J4", 1, 25), new("J5", 3, 15)
        };

        var (profit, order) = ScheduleJobs(jobs);
        Console.WriteLine($"Max Profit: {profit}, Order: {string.Join(" -> ", order)}"); // Expected: 142
    }
}
```

### Python (3.11+)
```python
from __future__ import annotations


def schedule_jobs(jobs: list[tuple[str, int, int]]) -> tuple[int, list[str]]:
    """
    Schedule unit-duration (job_id, deadline, profit) jobs to maximize profit.
    Returns (total_profit, scheduled_job_ids_in_time_order).
    """
    if not jobs:
        return 0, []

    # Greedy Choice: sort by profit descending.
    sorted_jobs = sorted(jobs, key=lambda job: job[2], reverse=True)
    max_deadline = max(deadline for _, deadline, _ in sorted_jobs)

    if max_deadline <= 0:
        return 0, []

    slots: list[str | None] = [None] * (max_deadline + 1)
    total_profit = 0

    for job_id, deadline, profit in sorted_jobs:
        if profit <= 0 or deadline <= 0:
            continue

        # Assign to the latest available slot <= deadline to preserve earlier slots.
        for t in range(min(max_deadline, deadline), 0, -1):
            if slots[t] is None:
                slots[t] = job_id
                total_profit += profit
                break

    scheduled = [job_id for job_id in slots[1:] if job_id is not None]
    return total_profit, scheduled


if __name__ == "__main__":
    sample_jobs = [("J1", 2, 100), ("J2", 1, 19), ("J3", 2, 27), ("J4", 1, 25), ("J5", 3, 15)]
    profit, order = schedule_jobs(sample_jobs)
    print(f"Max Profit: {profit}, Order: {order}")  # Expected: 142
```

---

## 5. Huffman Coding (Optimal Prefix Tree)

- **Time Complexity:** `O(K log K)` where `K` is the number of distinct symbols.
- **Auxiliary Space:** `O(K)` for the min-heap and binary tree nodes.
- **Output Space:** `O(K)` for the symbol-to-codeword map.

### C# (.NET 8/9)
```csharp
using System;
using System.Collections.Generic;

public static class HuffmanEncoder
{
    public sealed class Node
    {
        public char? Symbol { get; init; }
        public int Frequency { get; init; }
        public Node? Left { get; init; }
        public Node? Right { get; init; }
        public bool IsLeaf => Left is null && Right is null;
    }

    /// <summary>
    /// Builds an optimal prefix-free Huffman code table from character frequencies.
    /// </summary>
    public static Dictionary<char, string> BuildCodes(IReadOnlyDictionary<char, int> frequencies)
    {
        ArgumentNullException.ThrowIfNull(frequencies);
        var codes = new Dictionary<char, string>();
        if (frequencies.Count == 0)
        {
            return codes;
        }

        // Min-heap ordered by frequency.
        var minHeap = new PriorityQueue<Node, int>();
        foreach (var (symbol, freq) in frequencies)
        {
            if (freq <= 0)
            {
                throw new ArgumentOutOfRangeException(nameof(frequencies), "Frequencies must be positive.");
            }
            minHeap.Enqueue(new Node { Symbol = symbol, Frequency = freq }, freq);
        }

        // Edge case: single unique symbol gets code "0".
        if (minHeap.Count == 1)
        {
            Node single = minHeap.Dequeue();
            codes[single.Symbol!.Value] = "0";
            return codes;
        }

        // Greedy Choice: repeatedly merge the two lowest-frequency nodes.
        while (minHeap.Count > 1)
        {
            Node left = minHeap.Dequeue();
            Node right = minHeap.Dequeue();
            var merged = new Node
            {
                Frequency = left.Frequency + right.Frequency,
                Left = left,
                Right = right
            };
            minHeap.Enqueue(merged, merged.Frequency);
        }

        Node root = minHeap.Dequeue();
        AssignCodes(root, string.Empty, codes);
        return codes;
    }

    private static void AssignCodes(Node? node, string prefix, Dictionary<char, string> codes)
    {
        if (node is null)
        {
            return;
        }

        if (node.IsLeaf && node.Symbol.HasValue)
        {
            codes[node.Symbol.Value] = prefix;
            return;
        }

        AssignCodes(node.Left, prefix + "0", codes);
        AssignCodes(node.Right, prefix + "1", codes);
    }

    public static void Main()
    {
        var freq = new Dictionary<char, int>
        {
            ['a'] = 5, ['b'] = 9, ['c'] = 12, ['d'] = 13, ['e'] = 16, ['f'] = 45
        };

        Dictionary<char, string> table = BuildCodes(freq);
        foreach (var (ch, code) in table)
        {
            Console.WriteLine($"'{ch}': {code}");
        }
    }
}
```

### Python (3.11+)
```python
from __future__ import annotations

import heapq
from dataclasses import dataclass, field


@dataclass(order=True)
class HuffmanNode:
    freq: int
    # Tie-breaker counter prevents Python from comparing HuffmanNode objects directly.
    order: int
    symbol: str | None = field(default=None, compare=False)
    left: HuffmanNode | None = field(default=None, compare=False)
    right: HuffmanNode | None = field(default=None, compare=False)


def build_huffman_codes(frequencies: dict[str, int]) -> dict[str, str]:
    """
    Build an optimal prefix-free Huffman encoding table from {symbol: frequency}.
    """
    if not frequencies:
        return {}

    heap: list[HuffmanNode] = []
    counter = 0

    for symbol, freq in frequencies.items():
        if freq <= 0:
            raise ValueError("All frequencies must be positive.")
        heapq.heappush(heap, HuffmanNode(freq=freq, order=counter, symbol=symbol))
        counter += 1

    # Edge case: single distinct symbol receives "0".
    if len(heap) == 1:
        only = heapq.heappop(heap)
        return {only.symbol: "0"} if only.symbol is not None else {}

    # Greedy Choice: merge the two lowest-frequency trees at each step.
    while len(heap) > 1:
        left = heapq.heappop(heap)
        right = heapq.heappop(heap)
        merged = HuffmanNode(
            freq=left.freq + right.freq,
            order=counter,
            left=left,
            right=right,
        )
        counter += 1
        heapq.heappush(heap, merged)

    root = heapq.heappop(heap)
    codes: dict[str, str] = {}

    def dfs(node: HuffmanNode | None, prefix: str) -> None:
        if node is None:
            return
        if node.symbol is not None:
            codes[node.symbol] = prefix
            return
        dfs(node.left, prefix + "0")
        dfs(node.right, prefix + "1")

    dfs(root, "")
    return codes


if __name__ == "__main__":
    sample_freq = {"a": 5, "b": 9, "c": 12, "d": 13, "e": 16, "f": 45}
    print(build_huffman_codes(sample_freq))
```

---

# 🏆 WEEK 12 COMPLETE SUMMARY

## 🎯 Key Takeaways for Interviews
1. **Greedy is not universal:** Only use it when you can verify both **Optimal Substructure** and the **Greedy Choice Property**.
2. **Sorting is the critical decision:** Activity selection sorts by finish time, Huffman by minimum frequency, Fractional Knapsack by `value / weight`, and Job Sequencing by profit.
3. **Always try a 3-item counterexample first:** Testing a small skewed case (like `W=10` for 0-1 Knapsack or `{1, 3, 4}` for Coin Change) catches greedy traps in 30 seconds.
4. **Separate your space bounds:** Distinguish auxiliary working memory from output space when discussing complexity with your interviewer.

---

# 🎓 WEEK 12 LEARNING OUTCOMES

By the end of Week 12, you should be able to:
- **Prove correctness** using the Exchange Argument and Greedy Stays Ahead techniques.
- **Implement** Activity Selection, Minimum Meeting Rooms, Fractional Knapsack, Job Sequencing, and Huffman Coding cleanly in C# and Python.
- **Recognize greedy failures** immediately and pivot to Dynamic Programming when discrete or multi-constraint choices break the greedy invariant.

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
