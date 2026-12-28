# 📘 WEEK 13 DAY 1: BACKTRACKING FUNDAMENTALS — THE SENIOR INTERVIEW PLAYBOOK

> 🧭 **Navigation:** [← Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [Next Day: Classic Backtracking Problems →](Week_13_Day_02_Backtracking_Problems_Instructional.md)
> 
> 💡 **Instructor Note:** *Backtracking is essentially Depth-First Search over an implicit combinatorial decision tree. In senior FAANG loops, interviewers are not just checking if you can write recursion; they are testing your state symmetry invariant (Choose / Explore / Unchoose), your zero-allocation memory awareness (mutating a single buffer vs allocating path copies), and your ability to prune exponential branches before they explode.*

---

## 🎯 LEARNING OBJECTIVES

*By the end of this module, you will be able to:*

- 🎬 **Internalize** the core backtracking intuition: why depth-first search on an implicit decision tree with chalk-mark rollback beats brute-force combinatorial generation.
- 🪜 **Master** the 3 foundational archetypes: Subsets (Power Set - LC 78), Permutations (LC 46), and Combination Sum (LC 39).
- ⚙️ **Enforce** the sacred **State Symmetry Invariant**: ensuring every mutation made during the Choose phase is 100% reversed during the Unchoose phase.
- 🎨 **Visualize** state space explosions and eager pruning using trace tables and structured Mermaid decision flows.
- 🛑 **Identify and Eliminate** the 4 classic rookie blunders: the Reference Ghost (storing mutable references), path-concatenation GC memory churn, lazy base-case pruning, and asymmetric early returns.
- 🎙️ **Deliver** the exact 3-sentence verbal talk track before typing code in a 45-minute FAANG technical interview.
- ⚡ **Ship** production-grade C# (.NET 8/9) and Python (3.11+) implementations with optimal `O(N)` auxiliary memory.

---

## 🎬 PILLAR 1: THE 60-SECOND HOOK & EVERYDAY ANALOGY

### The Maze of Theseus & The Chalk Invariant

Imagine you are trapped inside an ancient, pitch-black underground labyrinth with hundreds of branching corridors. You have two tools: a lantern and a single piece of chalk.

How do you find the exit without getting lost forever?

**The Maze Exploration Protocol:**

1. **Choose (Mark the Path):** You stand at a 3-way intersection and pick Corridor A. Before taking a step, you draw a chalk arrow pointing forward and advance into Corridor A.
2. **Explore (Go Deeper):** You walk deeper down Corridor A, recursively confronting any new sub-corridors.
3. **Hit a Dead End (Constraint Violation):** Suddenly, you hit a solid stone wall and cannot proceed forward.
4. **Unchoose (The Backtrack):** You walk backward to the intersection, erase your chalk arrow, and try Corridor B.

> [!IMPORTANT]
> **The State Symmetry Invariant:** When you step back to the intersection, the world looks *exact* as it did before you ever explored Corridor A.

That is **Backtracking**: an exhaustive Depth-First Search on an **implicit decision tree**. We systematically test candidate choices, dive deep, and the instant a candidate violates our rules or reaches a dead end, we **revert our state back to the parent** and test the next alternative.

---

### The Combinatorial Explosion: Why Brute Force Dies

Why not just generate every possible outcome and filter for the valid ones?

Look at what happens to naive combinatorial generation as `N` grows:

| Problem Type | Mathematical Growth | Size for `N = 10` | Size for `N = 20` |
| :--- | :--- | :--- | :--- |
| **Subsets** | `2^N` | 1,024 states | 1,048,576 states (at `N = 30`, > 1 Billion) |
| **Permutations** | `N!` (Factorial) | 3,628,800 states | `2.43 * 10^18` states |

A naive brute-force generator creates every leaf at depth `N` before checking if it's valid.

**Backtracking with Eager Pruning**, by contrast, evaluates constraints at every interior node. The moment a partial state violates a constraint (e.g. current sum > target, or character already used), it **chops off the entire multi-million node subtree immediately**.

| Approach | When Constraints Are Checked | Impact on Search Space |
| :--- | :--- | :--- |
| **Brute Force** | Generates full leaf at depth `N`, then tests validity and keeps or discards | Explores all `2^N` or `N!` leaves regardless of early violations |
| **Backtracking with Eager Pruning** | Checks constraints at depth `k < N`; if invalid, prunes the subtree immediately | Skips exploring entire impossible subtrees before reaching depth `N` |

---

## 🪜 PILLAR 2: THE SCAFFOLDING LADDER & TOY NAPKIN TRACES

Combinatorial backtracking problems in FAANG loops boil down to **Three Archetypes**:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Root["🌳 The 3 Combinatorial Archetypes"] --> Subsets["📦 1. Subsets<br/>Order does NOT matter<br/>Size varies (LC 78, LC 90)"]
    Root --> Perms["🔀 2. Permutations<br/>Order DOES matter<br/>Elements used once (LC 46, LC 47)"]
    Root --> Combos["🎯 3. Combinations / Sum<br/>Target sum constraint<br/>Reuse allowed or single-use (LC 39, LC 40, LC 77)"]

    style Root fill:#e1f5fe,stroke:#0288d1,stroke-width:2px,color:#01579b
    style Subsets fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
    style Perms fill:#fff3e0,stroke:#e65100,stroke-width:2px,color:#bf360c
    style Combos fill:#f3e5f5,stroke:#6a1b9a,stroke-width:2px,color:#4a148c
```

---

### Scaffold Level 1: Subsets / Power Set (LeetCode 78)

**Problem:** Given an integer array `nums` of unique elements, return all possible subsets (the power set). The solution set must not contain duplicate subsets.

#### Core Decision Invariant:
At each step, we iterate from `startIndex` to the end of the array. Every single prefix path we reach is a mathematically valid subset! We snapshot `path`, then recursively explore `i + 1`.

#### Toy Napkin Trace: `nums = [1, 2, 3]`

Initial State: `path = []`, `result = [[]]`

| Step | `startIndex` | Action | `path` | `result` Snapshot |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `0` | Snapshot root | `[]` | `[[]]` |
| 2 | `0` | Choose `1` -> Snapshot | `[1]` | `[[], [1]]` |
| 3 | `1` | Choose `2` -> Snapshot | `[1, 2]` | `[[], [1], [1, 2]]` |
| 4 | `2` | Choose `3` -> Snapshot | `[1, 2, 3]` | `[[], [1], [1, 2], [1, 2, 3]]` |
| 5 | `3` | Loop finishes -> Unchoose `3`, then Unchoose `2` | `[1]` | — |
| 6 | `1` | Choose `3` -> Snapshot | `[1, 3]` | `[[], [1], [1, 2], [1, 2, 3], [1, 3]]` |
| 7 | `3` | Loop finishes -> Unchoose `3`, then Unchoose `1` | `[]` | — |
| 8 | `0` | Choose `2` -> Snapshot | `[2]` | `..., [2]` |
| 9 | `2` | Choose `3` -> Snapshot | `[2, 3]` | `..., [2, 3]` |
| 10 | `3` | Loop finishes -> Unchoose `3`, then Unchoose `2` | `[]` | — |
| 11 | `0` | Choose `3` -> Snapshot -> Unchoose `3` | `[3]` -> `[]` | `..., [3]` |

Total Subsets Generated: `2^3 = 8`  
Result: `[[], [1], [1, 2], [1, 2, 3], [1, 3], [2], [2, 3], [3]]`

---

### Scaffold Level 2: Permutations (LeetCode 46)

**Problem:** Given an array `nums` of distinct integers, return all possible permutations in any order.

#### Core Decision Invariant:
Order **matters**! `[1, 2]` is distinct from `[2, 1]`. Therefore, we do not advance `startIndex`. Instead, we loop over all indices `0` through `N - 1`, tracking used elements with a boolean lookup array `used[i]`. When `path.Count == nums.Length`, we have built a complete permutation!

#### Toy Napkin Trace: `nums = [1, 2, 3]`

| Step | `path` | `used` | Action | `result` Snapshot |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `[]` | `[F, F, F]` | Choose `1` (`i = 0`) | — |
| 2 | `[1]` | `[T, F, F]` | Skip `1` (used), Choose `2` (`i = 1`) | — |
| 3 | `[1, 2]` | `[T, T, F]` | Skip `1, 2`, Choose `3` (`i = 2`) -> Base case | `[[1, 2, 3]]` |
| 4 | `[1]` | `[T, F, F]` | Unchoose `3` & `2` -> Choose `3` (`i = 2`) | — |
| 5 | `[1, 3]` | `[T, F, T]` | Choose `2` (`i = 1`) -> Base case | `..., [1, 3, 2]` |
| 6 | `[]` | `[F, F, F]` | Unchoose back to root -> Choose `2` (`i = 1`) | — |
| 7 | `[2]` | `[F, T, F]` | Explore `[2, 1, 3]` and `[2, 3, 1]` | `..., [2, 1, 3], [2, 3, 1]` |
| 8 | `[]` | `[F, F, F]` | Unchoose back to root -> Choose `3` (`i = 2`) | — |
| 9 | `[3]` | `[F, F, T]` | Explore `[3, 1, 2]` and `[3, 2, 1]` | `..., [3, 1, 2], [3, 2, 1]` |

> [!NOTE]
> At depth 2 when `path = [1, 2]`, elements `1` and `2` are marked `used = true`. The loop scans index `0` (used -> skip), index `1` (used -> skip), and index `2` (unused -> take `3`). Total leaves: `3! = 6` permutations.

---

### Scaffold Level 3: Combination Sum (LeetCode 39) — Eager Pruning

**Problem:** Given an array of distinct integers `candidates` and a target integer `target`, return a list of all unique combinations where the chosen numbers sum to `target`. You may use the same element an **unlimited number of times**.

#### Core Decision Invariant:
Because elements can be reused, when we choose `candidates[i]`, we recurse with the **same** index `i` (not `i + 1`).
To prevent infinite loops and eliminate wasteful exploration, we **eagerly prune**:
- If `currentSum + candidates[i] > target`, do not even make the recursive call!
- Sorting `candidates` upfront allows us to `break` the loop early as soon as one candidate exceeds the remaining target!

`candidates = [2, 3, 6, 7]`, `target = 7` (already sorted)

| Step | `path` | `remaining` | Candidate Tried | Outcome |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `[]` | `7` | Pick `2` | Recurse with `remaining = 5` |
| 2 | `[2]` | `5` | Pick `2` | Recurse with `remaining = 3` |
| 3 | `[2, 2]` | `3` | Pick `2` | Recurse with `remaining = 1` |
| 4 | `[2, 2, 2]` | `1` | Try `2` (`2 > 1`) | **BREAK! Eagerly pruned** (`3, 6, 7` skipped) -> Unchoose `2` |
| 5 | `[2, 2]` | `3` | Pick `3` (`remaining = 0`) | **TARGET REACHED!** Record `[2, 2, 3]` -> Unchoose `3` |
| 6 | `[2, 2]` | `3` | Try `6` (`6 > 3`) | **BREAK! Eagerly pruned** -> Unchoose `2` |
| 7 | `[2]` | `5` | Pick `3`, `6`, `7` | Branches either exceed `remaining` or prune -> Unchoose `2` |
| 8 | `[]` | `7` | Pick `3` -> Pick `3` | `remaining = 1`, next `3 > 1` -> **BREAK! Pruned** -> Unchoose `3` |
| 9 | `[]` | `7` | Pick `6` | `remaining = 1`, next `6 > 1` -> **BREAK! Pruned** -> Unchoose `6` |
| 10 | `[]` | `7` | Pick `7` (`remaining = 0`) | **TARGET REACHED!** Record `[7]` -> Unchoose `7` |

Solutions: `[[2, 2, 3], [7]]`

---

### 🧠 Pause & Predict Micro-Drill
**Question:** In Permutations of `[1, 2, 3]`, what happens if you forget `used[i] = false;` in the Unchoose step?
*Take 10 seconds to trace mentally.*
-
-
-
**Answer:** The `used` array will remain `true` permanently for elements chosen in earlier branches. When backtracking returns to the root and tries to start a new branch with `[2]`, element `1` is still marked as used, causing the algorithm to miss all permutations that contain `1` after `2` (like `[2, 1, 3]`). The entire search tree is corrupted!

---

## 🎨 PILLAR 3: PRAGMATIC VISUAL MODELS

### The Universal Backtracking State Machine

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start["🚀 Enter Backtrack(state, depth)"] --> GoalCheck{"🎯 Is Goal Reached?<br/>(Base Case Match)"}

    GoalCheck -->|"Yes"| RecordSnapshot["📸 Snapshot Solution & Return<br/>result.Add(new List(path))"]

    GoalCheck -->|"No"| IterateChoices["🔄 For each candidate choice"]
    IterateChoices --> ValidCheck{"🛑 Eager Pruning:<br/>IsValid(choice)?"}

    ValidCheck -->|"Invalid"| PruneBranch["✂️ PRUNE Subtree<br/>(Skip recursive call)"]
    PruneBranch --> IterateChoices

    ValidCheck -->|"Valid"| Choose["✍️ 1. CHOOSE<br/>Mutate path / used"]
    Choose --> Explore["🔁 2. EXPLORE<br/>Backtrack(nextState)"]
    Explore --> Unchoose["🧹 3. UNCHOOSE<br/>Revert path / used"]
    Unchoose --> IterateChoices

    classDef default fill:#f8f9fa,stroke:#37474f,stroke-width:2px,color:#263238
    classDef checkNode fill:#fff3e0,stroke:#e65100,stroke-width:2px,color:#bf360c
    classDef actionNode fill:#e1f5fe,stroke:#0288d1,stroke-width:2px,color:#01579b
    classDef recordNode fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
    classDef pruneNode fill:#ffebee,stroke:#c62828,stroke-width:2px,color:#b71c1c

    class GoalCheck,ValidCheck checkNode
    class Choose,Explore,Unchoose,IterateChoices actionNode
    class RecordSnapshot recordNode
    class PruneBranch pruneNode
```

---

## 🛑 PILLAR 4: THE ROOKIE TRAP ZONE

> [!WARNING]
> **Rookie Trap 1 — The Reference Ghost (Recording Mutable Paths):**
> Writing `result.Add(path);` in C# or `result.append(path)` in Python stores a reference to a single heap object. As recursion unwinds, the unchoose step empties `path`, leaving your final `result` full of empty lists (`[[], [], ...]`).
> - ❌ **WRONG:** `result.Add(path);` / `result.append(path)`
> - ✅ **CORRECT:** `result.Add(new List<int>(path));` / `result.append(path.copy())`

> [!WARNING]
> **Rookie Trap 2 — Memory Churn via Immutable Path Concatenation:**
> Passing `Dfs(path.Concat(new[] { nums[i] }).ToList())` in C# or `dfs(path + [val])` in Python allocates a brand-new list at every recursive node, producing `O(N * 2^N)` heap allocations and choking the garbage collector.
> - ❌ **WRONG:** `dfs(path + [nums[i]])`
> - ✅ **CORRECT:** Mutate a single shared `path` in `O(1)` time (`Add`/`append`), then revert (`RemoveAt`/`pop`) to keep auxiliary space at `O(N)`.

> [!WARNING]
> **Rookie Trap 3 — Lazy Base-Case Pruning vs. Eager Branch Pruning:**
> Allowing the recursive call to execute and only checking `if (sum > target) return;` inside the base case allocates millions of unnecessary stack frames on doomed branches.
> - ❌ **WRONG:** Recursing first, then checking `if (remaining < 0) return;`
> - ✅ **CORRECT:** Prune before recursing: `if (val > remaining) break;` (when candidates are sorted).

> [!WARNING]
> **Rookie Trap 4 — Asymmetric State Mutations on Guard Clauses:**
> Mutating state and then hitting an early conditional `return` before reaching the Unchoose step leaves `path` or `used` permanently dirty for parent frames.
> - ❌ **WRONG:** Mutating `used[i] = true` before a conditional `return` inside the loop body.
> - ✅ **CORRECT:** Keep Choose / Explore / Unchoose tightly coupled inside the loop body so no early return can bypass cleanup.

---

## 🎙️ PILLAR 5: 45-MINUTE INTERVIEW TALK TRACK

When solving a combinatorial backtracking problem in a FAANG interview, deliver this verbal roadmap:

```
[00:00 - 05:00] Clarifying Requirements & Contracts
"Let's clarify the problem contracts:
 1. Are the input elements guaranteed to be distinct, or can duplicates exist?
 2. Does the order of elements matter in our output (Permutations vs Combinations)?
 3. Can an element be reused multiple times, or is each number single-use?
 4. What are the constraints on N? If N <= 15, an O(2^N) or O(N!) combinatorial search
    is expected. If N >= 100, we would need Dynamic Programming or Greedy instead."

[05:00 - 10:00] Formulating the Decision Tree & Invariants
"Because we need to enumerate all valid configurations, I will model this as Depth-First
 Search over an implicit decision tree.
 At each level of the tree:
 - We maintain a mutable working buffer 'path' to achieve strict O(N) auxiliary memory.
 - We maintain the State Symmetry Invariant: Choose (push), Explore (recurse), Unchoose (pop).
 - To prevent duplicate subsets, we advance a 'startIndex' pointer.
 - When we reach our goal, we clone a snapshot of 'path' into our results."

[10:00 - 15:00] Eager Pruning Justification
"To optimize the exponential search space, we will sort the array upfront. Sorting costs
 O(N log N), which is negligible compared to the combinatorial tree. Once sorted, if
 pathSum + candidates[i] exceeds our target, we can break out of the loop immediately,
 pruning thousands of doomed child branches."

[15:00 - 35:00] Writing Clean, Idiomatic Code
(Write clean C# / Python using guard clauses, zero allocations, and proper snapshotting.)

[35:00 - 40:00] Manual Trace & Edge-Case Verification
Walk through concrete edge cases step by step:
1. Empty input (`nums = []` in Subsets):
   - `Dfs(0)` enters with `path = []`, immediately snapshots `[]` into `result` (`[[]]`).
   - The loop `i = 0 .. -1` does not execute.
   - Returns `[[]]` (`2^0 = 1` subset).
2. Single element (`nums = [1]` in Permutations):
   - `Dfs()` enters with `path = []`, `used = [false]`.
   - `i = 0`: marks `used[0] = true`, appends `1` (`path = [1]`), recurses `Dfs()`.
   - Base case `path.Count == 1` triggers: snapshots `[1]` (`result = [[1]]`) and returns.
   - Unchoose pops `1` (`path = []`) and resets `used[0] = false`. Returns `[[1]]`.
3. No-solution target (`candidates = [3, 5], target = 2` in Combination Sum):
   - `Dfs(0, remaining = 2)` enters.
   - `i = 0`: `val = 3 > 2`, so eager pruning `break`s immediately with zero recursive calls.
   - Returns `[]`.

[40:00 - 45:00] Complexity Deconstruction
"For Subsets: Time is O(N * 2^N) because there are 2^N subsets, each taking O(N) to copy.
 Auxiliary Space is O(N) stack frames and O(N) path buffer space.
 Output Space is O(N * 2^N) to return the results."
```

---

## ⚡ PILLAR 6: PRODUCTION DUAL-LANGUAGE IMPLEMENTATIONS

### Production C# (.NET 8/9 — Zero-Allocation State Mutation)

```csharp
namespace DsaMastery.Backtracking;

using System;
using System.Collections.Generic;

public static class BacktrackingFundamentals
{
    // =========================================================================
    // 1. SUBSETS / POWER SET (LeetCode 78)
    // Time: O(N * 2^N) | Space: O(N) Auxiliary Memory
    // =========================================================================
    public static IList<IList<int>> Subsets(int[] nums)
    {
        ArgumentNullException.ThrowIfNull(nums);

        // Guard capacity hint against 32-bit int shift overflow when nums.Length >= 31
        int initialCapacity = nums.Length < 31 ? 1 << nums.Length : 0;
        var result = new List<IList<int>>(initialCapacity);
        var path = new List<int>(nums.Length);

        void Dfs(int startIndex)
        {
            // Invariant: Every interior and leaf node represents a valid subset
            result.Add(new List<int>(path)); // Snapshot clone

            for (int i = startIndex; i < nums.Length; i++)
            {
                path.Add(nums[i]);       // 1. Choose
                Dfs(i + 1);              // 2. Explore
                path.RemoveAt(path.Count - 1); // 3. Unchoose
            }
        }

        Dfs(0);
        return result;
    }

    // =========================================================================
    // 2. PERMUTATIONS (LeetCode 46)
    // Time: O(N * N!) | Space: O(N) Auxiliary Memory
    // =========================================================================
    public static IList<IList<int>> Permute(int[] nums)
    {
        ArgumentNullException.ThrowIfNull(nums);

        var result = new List<IList<int>>();
        var path = new List<int>(nums.Length);
        var used = new bool[nums.Length];

        void Dfs()
        {
            // Base Case: Full permutation built
            if (path.Count == nums.Length)
            {
                result.Add(new List<int>(path)); // Snapshot clone
                return;
            }

            for (int i = 0; i < nums.Length; i++)
            {
                if (used[i]) continue; // Eager pruning: already in path

                used[i] = true;          // 1. Choose
                path.Add(nums[i]);

                Dfs();                   // 2. Explore

                path.RemoveAt(path.Count - 1); // 3. Unchoose
                used[i] = false;
            }
        }

        Dfs();
        return result;
    }

    // =========================================================================
    // 3. COMBINATION SUM (LeetCode 39)
    // Time: O(N^(Target/MinVal)) | Space: O(Target/MinVal) Auxiliary Memory
    // =========================================================================
    public static IList<IList<int>> CombinationSum(int[] candidates, int target)
    {
        ArgumentNullException.ThrowIfNull(candidates);
        if (target <= 0) return [];

        // Sorting allows instant break pruning when element exceeds remaining target
        Array.Sort(candidates);

        var result = new List<IList<int>>();
        var path = new List<int>();

        void Dfs(int startIndex, int remaining)
        {
            if (remaining == 0)
            {
                result.Add(new List<int>(path)); // Snapshot clone
                return;
            }

            for (int i = startIndex; i < candidates.Length; i++)
            {
                int val = candidates[i];
                if (val > remaining)
                {
                    // Eager pruning: all subsequent sorted candidates are also too large!
                    break;
                }

                path.Add(val);           // 1. Choose
                Dfs(i, remaining - val); // 2. Explore (index i allows reuse!)
                path.RemoveAt(path.Count - 1); // 3. Unchoose
            }
        }

        Dfs(0, target);
        return result;
    }
}
```

---

### Production Python (3.11+ with Explicit Typing & Scoped Recursion)

```python
from __future__ import annotations
from typing import List


class BacktrackingFundamentals:
    # =========================================================================
    # 1. SUBSETS / POWER SET (LeetCode 78)
    # Time: O(N * 2^N) | Space: O(N) Auxiliary Memory
    # =========================================================================
    @staticmethod
    def subsets(nums: List[int]) -> List[List[int]]:
        """
        Generates all subsets (power set) using start-index forward recursion.
        """
        if nums is None:
            raise ValueError("Input array cannot be None.")

        result: List[List[int]] = []
        path: List[int] = []

        def dfs(start_index: int) -> None:
            # Invariant: Every visited state is a valid subset
            result.append(path.copy())  # Snapshot clone

            for i in range(start_index, len(nums)):
                path.append(nums[i])    # 1. Choose
                dfs(i + 1)              # 2. Explore
                path.pop()              # 3. Unchoose

        dfs(0)
        return result

    # =========================================================================
    # 2. PERMUTATIONS (LeetCode 46)
    # Time: O(N * N!) | Space: O(N) Auxiliary Memory
    # =========================================================================
    @staticmethod
    def permute(nums: List[int]) -> List[List[int]]:
        """
        Generates all permutations using a boolean used array for O(1) presence checks.
        """
        if nums is None:
            raise ValueError("Input array cannot be None.")

        result: List[List[int]] = []
        path: List[int] = []
        used: List[bool] = [False] * len(nums)

        def dfs() -> None:
            if len(path) == len(nums):
                result.append(path.copy())  # Snapshot clone
                return

            for i in range(len(nums)):
                if used[i]:
                    continue  # Eager pruning: skip already used elements

                used[i] = True          # 1. Choose
                path.append(nums[i])

                dfs()                   # 2. Explore

                path.pop()              # 3. Unchoose
                used[i] = False

        dfs()
        return result

    # =========================================================================
    # 3. COMBINATION SUM (LeetCode 39)
    # Time: O(N^(Target/MinVal)) | Space: O(Target/MinVal) Auxiliary Memory
    # =========================================================================
    @staticmethod
    def combination_sum(candidates: List[int], target: int) -> List[List[int]]:
        """
        Finds all unique combinations summing to target with element reuse and eager pruning.
        """
        if not candidates or target <= 0:
            return []

        # Sorting a copy enables eager break-pruning without mutating the caller's list
        sorted_candidates = sorted(candidates)

        result: List[List[int]] = []
        path: List[int] = []

        def dfs(start_index: int, remaining: int) -> None:
            if remaining == 0:
                result.append(path.copy())  # Snapshot clone
                return

            for i in range(start_index, len(sorted_candidates)):
                val = sorted_candidates[i]
                if val > remaining:
                    # Eager pruning: all subsequent elements are also too large
                    break

                path.append(val)                # 1. Choose
                dfs(i, remaining - val)         # 2. Explore (i allows reuse)
                path.pop()                      # 3. Unchoose

        dfs(0, target)
        return result
```

---

## 🔬 PERFORMANCE & COMPLEXITY DECONSTRUCTION

| Archetype | Problem | Time Complexity | Auxiliary Space (Stack + Path) | Output Space (Returned Results) | Space Bottleneck |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Subsets** | LeetCode 78 | `O(N * 2^N)` | `O(N)` | `O(N * 2^N)` | Call stack depth = `N`; output dominates total memory |
| **Permutations** | LeetCode 46 | `O(N * N!)` | `O(N)` | `O(N * N!)` | Call stack depth = `N` + `used` array; output dominates total memory |
| **Combination Sum** | LeetCode 39 | `O(N^(T / min_val))` | `O(T / min_val)` | `O(K * L)` (`K` valid combos, avg length `L <= T / min_val`) | Call stack depth bounded by `T / min_val` |

---

## ⚔️ PRACTICE DRILLS & MASTERY PROBLEMS

| # | Problem | Source | Difficulty | Target Invariant |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Subsets | LeetCode 78 | Medium | Forward startIndex iteration |
| 2 | Subsets II (With Duplicates) | LeetCode 90 | Medium | Skip `nums[i] == nums[i-1]` when `i > startIndex` |
| 3 | Permutations | LeetCode 46 | Medium | `used[i]` boolean array tracking |
| 4 | Permutations II (With Duplicates) | LeetCode 47 | Medium | Prune `!used[i-1]` on duplicate values |
| 5 | Combination Sum | LeetCode 39 | Medium | Element reuse with sorted break pruning |
| 6 | Combination Sum II | LeetCode 40 | Medium | Single-use elements with duplicate pruning |

---

> 🧭 **Navigation:** [← Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [Next Day: Classic Backtracking Problems →](Week_13_Day_02_Backtracking_Problems_Instructional.md)
