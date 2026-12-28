# 📘 WEEK 13: BACKTRACKING, BRANCH AND BOUND & AMORTIZED ANALYSIS

> 🧭 **Navigation:** [← Previous: Week 12](../week_12_greedy_and_paradigms/README.md) • [🏠 Curriculum Overview](../README.md) • [📘 Complete Syllabus](../COMPLETE_SYLLABUS.md) • [Next: Week 14 →](../week_14_matrix_backtracking_bits/README.md)
> 
> 💡 **Instructor Note:** *Week 13 is where you learn how to tame exponential problems without panicking. In senior and Staff interviews, these questions separate engineers who blindly brute-force every possibility from those who can read the constraints, trim dead-end paths early, and explain clearly why their approach stays fast enough.*

---

## 🎯 Weekly Mission & Conceptual Focus

This week, you and I will tackle problems where you have to explore many possible combinations—like finding your way through a maze, dropping a breadcrumb at each turn, and picking it back up when you hit a wall so the next path stays clean (Backtracking). When a maze gets too big, you will learn how to peek ahead and estimate the best possible score down a hallway before walking it, skipping any path that cannot beat what you already found (Branch and Bound). You will also see how to average out occasional expensive work over many cheap steps—like saving a little coffee money every day so a big purchase doesn't hurt (Amortized Analysis)—and how to split a 40-item search in half so two smaller searches can meet in the middle.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    D1["Day 1: Backtracking<br/>Fundamentals<br/>(Subsets, Permutations)"] --> D2["Day 2: Constraint<br/>Puzzles<br/>(N-Queens, Sudoku)"]
    D2 --> D3["Day 3: Branch & Bound<br/>Optimization<br/>(0/1 Knapsack W=10^9)"]
    D3 --> D4["Day 4: Amortized<br/>Analysis<br/>(Banker's, DSU)"]
    D4 --> D5["Day 5: Mixed<br/>Paradigms<br/>(Meet-in-the-Middle)"]

    classDef default fill:#f8f9fa,stroke:#37474f,stroke-width:2px,color:#263238
    classDef dayNode fill:#e1f5fe,stroke:#0288d1,stroke-width:2px,color:#01579b
    class D1,D2,D3,D4,D5 dayNode
```

---

## 🧠 When to Reach for Each Tool (Pattern Triggers)

Before writing a single line of code, look at the input constraints. They tell a story about where the naive solution breaks and which pivot gets you unstuck:

1. **Small Input (`N <= 15` to `20`) -> Backtracking (`O(2^N)` or `O(N!)`):**
   * *Naive Baseline & Bottleneck:* Generating every possible subset or ordering works, but copying partial lists at every step wastes memory and time.
   * *Pattern Pivot:* Use one shared scratchpad list with **Choose -> Explore -> Unchoose**, and prune invalid branches as soon as a constraint breaks (for example, when a running sum already exceeds the target).
2. **Medium Input (`N = 30` to `40`) -> Meet-in-the-Middle (`O(2^(N/2))`):**
   * *Naive Baseline & Bottleneck:* `2^40` is over a trillion operations, which will time out in any language.
   * *Pattern Pivot:* Split the input into two halves of size `N / 2` (`2^20` is roughly 1 million each), generate subset results for both halves, and combine them with a hash map or binary search.
3. **Optimization with Huge Weights (`W = 10^9`) -> Branch and Bound:**
   * *Naive Baseline & Bottleneck:* Standard 0/1 Knapsack DP needs an array of size `N * W`, which blows up memory when `W` is huge.
   * *Pattern Pivot:* Explore the most promising choices first using a Priority Queue, and compute an optimistic upper bound (like allowing fractional items). If a branch's best possible score is already worse than your best answer so far, skip it entirely.
4. **Occasional Expensive Operations -> Amortized Analysis (`O(1)` average):**
   * *Naive Baseline & Bottleneck:* Resizing a dynamic array or compressing paths in Disjoint Set Union looks like `O(N)` in the worst single step.
   * *Pattern Pivot:* Show that the expensive step only happens rarely (for example, doubling array capacity), so the average cost per operation stays `O(1)`.

---

## 🎙️ How to Frame Week 13 in an Interview

When an interviewer hands you a combinatorics or constraint-puzzle problem, use this quick talk track out loud:

> *"Since `N` is small (`N <= 20`) and we need all valid combinations, a brute-force tree search is `O(2^N)`, which fits well within time limits. Rather than building new lists at every recursive step, I'll mutate a single path list in-place using Choose, Explore, and Unchoose, and only copy it when we reach a valid base case. Let's also check if sorting the input first lets us prune branches early and skip duplicates."*

**Quick Edge-Case Checklist to Call Out:**
* **Empty or single-element input:** Does your base case still record `[[]]` for Subsets, or return early for empty grids?
* **Mutable reference bug:** If you append `path` directly to `results` without cloning (`new List<int>(path)` in C#, `path[:]` in Python), every entry in `results` will end up empty when backtracking finishes!
* **Duplicates in the input:** Sort the array first and skip `nums[i] == nums[i - 1]` at the same recursion depth (`i > start`).

---

## 💻 Canonical Backtracking Template (C# & Python)

Here is the clean **Choose -> Explore -> Unchoose** skeleton (demonstrated on Subsets, LC 78) that powers almost every Day 1 and Day 2 problem.

### C# (.NET 8/9)

```csharp
using System;
using System.Collections.Generic;

public class BacktrackingTemplate
{
    public static IList<IList<int>> GenerateSubsets(int[] nums)
    {
        var results = new List<IList<int>>();
        if (nums is null) return results;

        var currentPath = new List<int>();
        Explore(0, nums, currentPath, results);
        return results;
    }

    private static void Explore(
        int startIndex,
        int[] nums,
        List<int> currentPath,
        IList<IList<int>> results)
    {
        // Always copy currentPath into a new list; otherwise future Unchoose steps mutate it.
        results.Add(new List<int>(currentPath));

        for (int i = startIndex; i < nums.Length; i++)
        {
            // 1. Choose: drop a breadcrumb onto our active path.
            currentPath.Add(nums[i]);

            // 2. Explore: move forward to the remaining choices (i + 1 avoids reusing the same element).
            Explore(i + 1, nums, currentPath, results);

            // 3. Unchoose: pick the breadcrumb back up so the next loop iteration starts clean.
            currentPath.RemoveAt(currentPath.Count - 1);
        }
    }

    public static void Main()
    {
        var subsets = GenerateSubsets(new[] { 1, 2, 3 });
        Console.WriteLine($"Generated {subsets.Count} subsets.");
    }
}
```

### Python (3.11+)

```python
from typing import List


def generate_subsets(nums: List[int]) -> List[List[int]]:
    results: List[List[int]] = []
    current_path: List[int] = []

    def explore(start_index: int) -> None:
        # Copy current_path with slicing [:] so later pop() calls do not erase saved answers.
        results.append(current_path[:])

        for i in range(start_index, len(nums)):
            # 1. Choose: add the current element to our active path.
            current_path.append(nums[i])

            # 2. Explore: recurse with i + 1 so each element is used at most once.
            explore(i + 1)

            # 3. Unchoose: undo our choice before trying the next branch.
            current_path.pop()

    explore(0)
    return results


if __name__ == "__main__":
    subsets = generate_subsets([1, 2, 3])
    print(f"Generated {len(subsets)} subsets: {subsets}")
```

---

## 📅 Day-by-Day Learning Path

| Day | Instructional Module | Focus & Core Objective |
| :--- | :--- | :--- |
| **Day 01** | [Backtracking Fundamentals](Week_13_Day_01_Backtracking_Fundamentals_Instructional.md) | The Choose / Explore / Unchoose rhythm (drop a breadcrumb, explore, pick it back up), Subsets (LC 78), Permutations (LC 46), Combination Sum (LC 39), and avoiding mutable reference bugs. |
| **Day 02** | [Classic Backtracking Problems](Week_13_Day_02_Backtracking_Problems_Instructional.md) | Finding all answers vs stopping on the first match, N-Queens (LC 51) with `O(1)` diagonal lookups, Sudoku Solver (LC 37), and Word Search (LC 79) using in-place grid marking. |
| **Day 03** | [Branch and Bound](Week_13_Day_03_Branch_And_Bound_Instructional.md) | Exploring the best path first with a Priority Queue, computing optimistic upper bounds (like fractional items for 0/1 Knapsack), and cutting off branches that cannot beat your best known score. |
| **Day 04** | [Amortized Analysis](Week_13_Day_04_Amortized_Analysis_Instructional.md) | Aggregate, Banker's, and Potential (`Phi(D)`) methods—understanding why doubling an array averages `O(1)` per append while growing by 1 takes `O(N)`, plus Disjoint Set Union `O(alpha(N))`. |
| **Day 05** | [Mixed Paradigm Problems](Week_13_Day_05_Mixed_Paradigm_Problems_Instructional.md) | Meet-in-the-Middle for `N = 40`, Backtracking with Memoization (Word Break II - LC 140), and the 60-Second Constraint-to-Complexity Rosetta Stone. |

---

## 📚 Consolidated Playbooks & Reference Guides

*   📖 **Comprehensive Week Playbook:** [WEEK_13_FULL_PLAYBOOK.md](WEEK_13_FULL_PLAYBOOK.md) — High-density synthesis of all core rules, mental models, and pattern triggers for this week.
*   📊 **Visual Concepts Playbook (Hybrid):** [Week_13_Visual_Concepts_Playbook_HYBRID.md](Week_13_Visual_Concepts_Playbook_HYBRID.md) — Compact Mermaid diagrams, state transitions, and complexity reference tables.
*   💻 **Production C# Reference (.NET 8/9):** [Week_13_Extended_CSharp_Complete.md](Week_13_Extended_CSharp_Complete.md) — Idiomatic, zero-allocation memory-aware implementations and problem ladders.
*   🐍 **Production Python Reference (Python 3.11+):** [Week_13_Extended_Python_Complete.md](Week_13_Extended_Python_Complete.md) — Clean, pythonic reference implementations for rapid whiteboard prototyping.

---

## 🛠️ The 5 Core Support Files (`support files/`)

Every week is accompanied by five dedicated support files located in the `support files/` subdirectory:

1.  📋 [Daily Progress Checklist](support%20files/Week_13_Daily_Progress_Checklist.md) — Step-by-step accountability tracker for theory, coding, and variants.
2.  🧭 [Weekly Guidelines & Mental Models](support%20files/Week_13_Guidelines.md) — Strategic roadmap, common pitfalls, and conceptual anchors.
3.  🎙️ [Interview Q&A Comprehensive Reference](support%20files/Week_13_Interview_QA_Reference.md) — High-frequency senior technical questions with verbal response frameworks.
4.  🗺️ [Problem-Solving Roadmap](support%20files/Week_13_Problem_Solving_Roadmap.md) — Tier-1 problem progression ladder from warm-up to advanced.
5.  📑 [Summary & Key Concepts Synthesis](support%20files/Week_13_Summary_Key_Concepts.md) — Fast-revision cheat sheet covering all key rules of thumb and system trade-offs.

---

> 🧭 **Navigation:** [← Previous: Week 12](../week_12_greedy_and_paradigms/README.md) • [🏠 Curriculum Overview](../README.md) • [📘 Complete Syllabus](../COMPLETE_SYLLABUS.md) • [Next: Week 14 →](../week_14_matrix_backtracking_bits/README.md)
