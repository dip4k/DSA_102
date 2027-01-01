# Week 13 Extended: C# (.NET 8/9) Implementation Guide

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [🐍 Python Counterpart](Week_13_Extended_Python_Complete.md)
>
> 💡 **Instructor Note:** *This C# (.NET 8/9) companion turns Week 13 theory into runnable, interview-ready code. It walks through a reusable backtracking engine with pruning and rollback hooks, duplicate-safe permutations, a complete best-first 0/1 Knapsack Branch & Bound solver built on `PriorityQueue<TElement, TPriority>`, a worked `List<T>` amortized-cost trace, and xUnit verification tests.*

---

This guide serves as the primary C# implementation blueprint for Week 13. Rather than memorizing isolated solutions, you will build reusable mental models for exploring decision trees safely, cutting dead branches early, estimating upper bounds on optimization problems, and explaining amortized costs clearly during a 45-minute interview.

If you are pairing this guide with another language or practicing rapid whiteboard syntax, compare these implementations side by side with [Week 13 Extended Python Complete](Week_13_Extended_Python_Complete.md).

## 1. Core Focus Areas

By the end of this guide, you should be comfortable explaining and coding the following patterns without notes:

- **Essential foundations:** You should be able to write a clean backtracking template with explicit state restoration, implement permutations and subsets with a visited tracker, build a bound-guided Branch & Bound search loop, and defend amortized runtime claims using concrete operation counts.
- **Senior differentiators:** You should know how to switch from depth-first exploration to best-first search using .NET's `PriorityQueue<TElement, TPriority>`, and how to eliminate duplicate branches cleanly when input arrays contain repeated values.
- **Stretch goals:** Once the core patterns feel automatic, extend these templates to constraint-heavy puzzles like N-Queens and Sudoku, or experiment with tighter lower bounds for Traveling Salesperson (TSP) variations.

---

## 2. Everyday Analogies & Intuitive Hooks

Before writing a single line of C#, anchor each concept in a physical picture that you can recall instantly under interview pressure:

- **Backtracking (Exploring a Maze with Chalk):** Imagine walking through a maze while dropping chalk marks along the corridor you are currently testing. Whenever you reach a dead end or violate a rule, you walk one step backward, erase the chalk mark you just drew, and try the next doorway. That "mark, recurse, erase" rhythm is the entire backtracking contract.
- **Branch & Bound (Auction Price Ceiling):** Imagine bidding at an antique auction where you already hold a winning ticket worth 100 dollars in profit. Before inspecting another crate of items, an appraiser gives you a generous ceiling: even in the best fantasy scenario, the crate cannot beat 95 dollars. Because the ceiling is already below what you own, you skip opening the crate entirely without wasting any time.
- **Amortized Cost (Doubling Storage Units):** Imagine renting a storage unit for boxes that arrive one by one. Moving everything to a double-sized unit feels exhausting on moving day, yet because you doubled your space, the next long stretch of boxes slides right in effortlessly. Averaged across every box you stored, each box only paid for a small fraction of those rare moves.

---

## 3. Naive -> Bottleneck -> Optimal Progression

In live interviews, jump through three clear stages so the interviewer can follow your engineering judgment:

1. **Naive Baseline (Brute-Force DFS):** Generate every possible combination or permutation in the decision tree and check constraints only after reaching a leaf node. This guarantees correctness, but it wastes huge amounts of time exploring partial paths that are already invalid or uncompetitive.
2. **Spot the Bottleneck (Late Failure & Blind Order):** Two separate costs blow up the naive search. First, constraint violations are discovered far too late at the leaves instead of at the exact step where a rule breaks. Second, in optimization problems like 0/1 Knapsack, blind depth-first order can spend millions of steps inside weak subtrees while ignoring promising high-value branches sitting right next to them.
3. **Optimal Search Strategy (Pruning & Bound-Guided Best-First Search):** For feasibility and "find all valid answers" problems, prune branches the moment a partial state breaks a rule. For optimization problems, compute a fast optimistic upper bound for every partial state and expand the highest-bound state first using a priority queue, discarding any state whose ceiling cannot beat the best complete answer found so far.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start["🧩 Decision-Tree Problem"] --> Q1{"Need ALL valid<br/>configurations?"}
    Q1 -->|Yes| BT["🔙 Pruned Backtracking<br/>(Chalk Undo + Rule Checks)"]
    Q1 -->|No| Q2{"Overlapping subproblems<br/>with small state table?"}
    Q2 -->|Yes| DP["📊 Dynamic Programming<br/>(Memo / Bottom-Up Table)"]
    Q2 -->|No| BB["🎯 Best-First Branch & Bound<br/>(PriorityQueue + Upper Bound)"]

    style Start fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Q1 fill:#fff8e1,stroke:#f9a825,color:#e65100
    style Q2 fill:#fff8e1,stroke:#f9a825,color:#e65100
    style BT fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style DP fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style BB fill:#ffebee,stroke:#c62828,color:#b71c1c
```

---

## 4. Pattern 1: Generic Backtracking Template (with Pruning & Rollback)

A practical backtracking engine needs two optional safety hooks beyond basic recursion: a **pruning predicate** (`shouldPrune`) that cancels dead branches immediately, and a **rollback action** (`rollback`) that restores mutable state cleanly after returning from a child call.

The implementation below validates all required delegates upfront with `ArgumentNullException.ThrowIfNull`, uses an explicit helper to run the recursive traversal, and safely handles both immutable states (where `rollback` can stay `null`) and in-place mutable buffers (where `rollback` undoes the last mutation).

```csharp
using System;
using System.Collections.Generic;

namespace Week13.Extended;

public static class BacktrackingTemplates
{
    /// <summary>
    /// Explores a decision tree using depth-first backtracking with optional
    /// early pruning and state rollback hooks.
    /// </summary>
    /// <typeparam name="TState">The current partial solution state.</typeparam>
    /// <param name="initialState">The starting root state of the search.</param>
    /// <param name="isComplete">Returns true when the state represents a full candidate answer.</param>
    /// <param name="nextStates">Yields child states reachable from the current state.</param>
    /// <param name="record">Captures a valid complete state (copy if mutable).</param>
    /// <param name="shouldPrune">
    /// Optional predicate returning true when a partial state cannot possibly lead to a valid solution.
    /// </param>
    /// <param name="rollback">
    /// Optional cleanup hook executed immediately after exploring each child state
    /// to restore shared mutable structures.
    /// </param>
    public static void Backtrack<TState>(
        TState initialState,
        Func<TState, bool> isComplete,
        Func<TState, IEnumerable<TState>> nextStates,
        Action<TState> record,
        Func<TState, bool>? shouldPrune = null,
        Action<TState>? rollback = null)
    {
        ArgumentNullException.ThrowIfNull(isComplete);
        ArgumentNullException.ThrowIfNull(nextStates);
        ArgumentNullException.ThrowIfNull(record);

        void Dfs(TState state)
        {
            // Prune before checking completion or expanding children so invalid subtrees exit in O(1) depth.
            if (shouldPrune is not null && shouldPrune(state))
            {
                return;
            }

            if (isComplete(state))
            {
                record(state);
                return;
            }

            foreach (TState next in nextStates(state))
            {
                Dfs(next);

                // Always undo mutations made while generating or visiting `next`
                // so sibling branches see a clean parent state.
                rollback?.Invoke(next);
            }
        }

        Dfs(initialState);
    }
}
```

> [!TIP]
> In interviews, prefer passing a lightweight mutable state (such as a `List<int>` plus an index) with a `rollback` hook instead of cloning arrays at every node. Cloning at every step can silently inflate auxiliary memory and garbage-collection pressure.

---

## 5. Pattern 2: Permutations with Used Array (and Duplicate Handling)

Generating all permutations of an array is the cleanest way to practice the "choose, explore, undo" rhythm. Two subtle bugs trip up candidates repeatedly during live coding:

1. **Aliasing bug:** Calling `result.Add(path)` saves a reference to the single working buffer `path`. By the time recursion finishes, every rollback has emptied `path`, so `result` becomes a list of empty lists. Calling `path.ToList()` creates an independent snapshot copy at each leaf.
2. **Duplicate inputs:** If `nums` contains repeated values (for example `[1, 1, 2]`), standard `Permute` emits duplicate sequences. Sorting first and skipping `nums[i]` when it equals `nums[i - 1]` and the previous identical element is not currently used guarantees each distinct permutation appears exactly once.

```csharp
using System;
using System.Collections.Generic;
using System.Linq;

namespace Week13.Extended;

public static class PermutationSolvers
{
    /// <summary>
    /// Generates all permutations of an array assuming all elements are distinct.
    /// </summary>
    /// <param name="nums">Input array of integers.</param>
    /// <returns>All N! permutations as independent lists.</returns>
    public static IList<IList<int>> Permute(int[] nums)
    {
        ArgumentNullException.ThrowIfNull(nums);

        var result = new List<IList<int>>();
        var path = new List<int>(nums.Length);
        var used = new bool[nums.Length];

        void Dfs()
        {
            if (path.Count == nums.Length)
            {
                // Snapshot copy is mandatory: `path` is mutated again as soon as we unwind.
                result.Add(path.ToList());
                return;
            }

            for (int i = 0; i < nums.Length; i++)
            {
                if (used[i])
                {
                    continue;
                }

                // Choose: mark element as active and append it to the current prefix.
                used[i] = true;
                path.Add(nums[i]);

                Dfs();

                // Undo: restore both buffers in reverse order before trying the next index.
                path.RemoveAt(path.Count - 1);
                used[i] = false;
            }
        }

        Dfs();
        return result;
    }

    /// <summary>
    /// Generates all unique permutations even when the input contains duplicate values.
    /// </summary>
    /// <param name="nums">Input array that may include duplicate integers.</param>
    /// <returns>All distinct permutations without duplicates.</returns>
    public static IList<IList<int>> PermuteUnique(int[] nums)
    {
        ArgumentNullException.ThrowIfNull(nums);

        // Sort a copy so identical values sit adjacent and the caller's array is never mutated.
        var sorted = (int[])nums.Clone();
        Array.Sort(sorted);

        var result = new List<IList<int>>();
        var path = new List<int>(sorted.Length);
        var used = new bool[sorted.Length];

        void Dfs()
        {
            if (path.Count == sorted.Length)
            {
                result.Add(path.ToList());
                return;
            }

            for (int i = 0; i < sorted.Length; i++)
            {
                if (used[i])
                {
                    continue;
                }

                // Duplicate-pruning rule: only pick the second copy if the first copy
                // is already active on the current branch. This enforces a single canonical order.
                if (i > 0 && sorted[i] == sorted[i - 1] && !used[i - 1])
                {
                    continue;
                }

                used[i] = true;
                path.Add(sorted[i]);
                Dfs();
                path.RemoveAt(path.Count - 1);
                used[i] = false;
            }
        }

        Dfs();
        return result;
    }
}
```

---

## 6. Pattern 3: Best-First 0/1 Knapsack Branch & Bound Solver

In optimization problems, plain backtracking wastes effort because it does not prioritize strong candidates. Best-first Branch & Bound fixes that by combining two pieces:

- **Fractional upper bound:** After sorting items by value-to-weight ratio descending, we pack remaining whole items greedily until the next item overflows capacity, then add a *fraction* of that next item. Because 0/1 Knapsack forbids splitting items, this relaxed fractional score is guaranteed to be greater than or equal to the best real 0/1 answer achievable from that node.
- **Max-priority queue using negated bounds:** .NET's `PriorityQueue<TElement, TPriority>` is a min-heap that dequeues the smallest priority value first. By enqueueing each node with priority `-node.Bound`, the queue always pops the node with the highest optimistic upper bound first.

Notice that we check `node.Bound <= bestValue` **twice**: once before enqueueing a child (to avoid wasting heap memory) and once immediately after dequeuing a node (because `bestValue` may have improved while the node was waiting in the queue).

```csharp
using System;
using System.Collections.Generic;
using System.Linq;

namespace Week13.Extended;

/// <summary>
/// Represents a single indivisible item for the 0/1 Knapsack problem.
/// </summary>
/// <param name="Weight">Non-negative weight of the item.</param>
/// <param name="Value">Non-negative profit/value of the item.</param>
/// <param name="OriginalIndex">Original index before sorting by ratio, used for result reconstruction.</param>
public sealed record KnapsackItem(int Weight, int Value, int OriginalIndex = 0);

/// <summary>
/// Result returned by the Branch & Bound knapsack solver.
/// </summary>
/// <param name="MaxValue">Exact optimal total value achievable within capacity.</param>
/// <param name="SelectedOriginalIndices">Original indices of the items chosen in the optimal solution.</param>
/// <param name="NodesExpanded">Number of search nodes popped and expanded (useful for verifying pruning impact).</param>
public sealed record KnapsackResult(int MaxValue, IReadOnlyList<int> SelectedOriginalIndices, int NodesExpanded);

/// <summary>
/// Solves 0/1 Knapsack optimally using Best-First Branch & Bound with a fractional upper bound.
/// </summary>
public static class KnapsackBranchAndBound
{
    private sealed record BbNode(
        int Level,
        int Value,
        int Weight,
        double Bound,
        IReadOnlyList<int> TakenIndices);

    /// <summary>
    /// Computes the exact maximum value and selected item indices for 0/1 Knapsack.
    /// </summary>
    /// <param name="items">Candidate items with non-negative weights and values.</param>
    /// <param name="capacity">Maximum total weight allowed.</param>
    /// <returns>A <see cref="KnapsackResult"/> containing the optimal value, chosen indices, and expanded count.</returns>
    public static KnapsackResult Solve(IReadOnlyList<KnapsackItem> items, int capacity)
    {
        ArgumentNullException.ThrowIfNull(items);
        ArgumentOutOfRangeException.ThrowIfNegative(capacity);

        if (items.Count == 0 || capacity == 0)
        {
            return new KnapsackResult(0, Array.Empty<int>(), 0);
        }

        // Preserve original indices and sort by value-to-weight density descending.
        // Zero-weight items with positive value always get picked first because they are "free profit".
        var sorted = items
            .Select((item, idx) =>
            {
                if (item.Weight < 0 || item.Value < 0)
                {
                    throw new ArgumentOutOfRangeException(nameof(items), "Weights and values must be non-negative.");
                }

                return new KnapsackItem(item.Weight, item.Value, idx);
            })
            .OrderByDescending(item => item.Weight == 0
                ? (item.Value > 0 ? double.PositiveInfinity : 0.0)
                : (double)item.Value / item.Weight)
            .ToArray();

        // .NET PriorityQueue is a min-heap, so we negate the upper bound to pop the highest bound first.
        var pq = new PriorityQueue<BbNode, double>();
        double rootBound = ComputeUpperBound(sorted, capacity, level: -1, currentValue: 0, currentWeight: 0);
        pq.Enqueue(new BbNode(Level: -1, Value: 0, Weight: 0, Bound: rootBound, TakenIndices: Array.Empty<int>()), -rootBound);

        int bestValue = 0;
        IReadOnlyList<int> bestIndices = Array.Empty<int>();
        int nodesExpanded = 0;

        while (pq.Count > 0)
        {
            BbNode current = pq.Dequeue();

            // Re-check bound on dequeue: a better feasible solution may have been discovered
            // while this node sat in the priority queue.
            if (current.Bound <= bestValue)
            {
                continue;
            }

            nodesExpanded++;
            int nextLevel = current.Level + 1;
            if (nextLevel >= sorted.Length)
            {
                continue;
            }

            KnapsackItem candidate = sorted[nextLevel];

            // Branch 1: Include the next item if it fits within the knapsack capacity.
            int includeWeight = current.Weight + candidate.Weight;
            if (includeWeight <= capacity)
            {
                int includeValue = current.Value + candidate.Value;
                var includeIndices = new int[current.TakenIndices.Count + 1];
                for (int i = 0; i < current.TakenIndices.Count; i++)
                {
                    includeIndices[i] = current.TakenIndices[i];
                }
                includeIndices[^1] = candidate.OriginalIndex;

                if (includeValue > bestValue)
                {
                    bestValue = includeValue;
                    bestIndices = includeIndices;
                }

                double includeBound = ComputeUpperBound(sorted, capacity, nextLevel, includeValue, includeWeight);
                if (includeBound > bestValue)
                {
                    pq.Enqueue(new BbNode(nextLevel, includeValue, includeWeight, includeBound, includeIndices), -includeBound);
                }
            }

            // Branch 2: Exclude the next item and evaluate the best remaining optimistic value.
            double excludeBound = ComputeUpperBound(sorted, capacity, nextLevel, current.Value, current.Weight);
            if (excludeBound > bestValue)
            {
                pq.Enqueue(new BbNode(nextLevel, current.Value, current.Weight, excludeBound, current.TakenIndices), -excludeBound);
            }
        }

        var orderedResult = bestIndices.OrderBy(i => i).ToArray();
        return new KnapsackResult(bestValue, orderedResult, nodesExpanded);
    }

    /// <summary>
    /// Computes an optimistic fractional relaxation upper bound starting after <paramref name="level"/>.
    /// Because items are sorted by value density descending, this bound is never lower than any
    /// feasible 0/1 completion of the current node.
    /// </summary>
    private static double ComputeUpperBound(
        KnapsackItem[] sorted,
        int capacity,
        int level,
        int currentValue,
        int currentWeight)
    {
        if (currentWeight > capacity)
        {
            return 0.0;
        }

        double bound = currentValue;
        int totalWeight = currentWeight;
        int index = level + 1;

        while (index < sorted.Length && totalWeight + sorted[index].Weight <= capacity)
        {
            totalWeight += sorted[index].Weight;
            bound += sorted[index].Value;
            index++;
        }

        // Take a fractional slice of the first item that does not fit completely.
        if (index < sorted.Length && sorted[index].Weight > 0)
        {
            int remainingCapacity = capacity - totalWeight;
            bound += remainingCapacity * ((double)sorted[index].Value / sorted[index].Weight);
        }

        return bound;
    }
}
```

> [!WARNING]
> **Watch out for queue memory explosion:** Best-first Branch & Bound finds optimal solutions quickly, yet on weak upper bounds the priority queue can hold many open nodes simultaneously. If an interviewer introduces a strict memory budget, explain how you would switch to **depth-first Branch & Bound** with an initial greedy lower bound so memory stays `O(N)`.

---

## 7. Pattern 4: Amortized Analysis with a Worked `List<T>` Trace

Candidates often say "dynamic array append is `O(1)` amortized" without being able to prove *why*. Walking through a concrete doubling trace makes the claim effortless and convincing.

Suppose a C# `List<int>` starts with capacity `1` and doubles its backing array whenever it fills up. Every insert pays `1` unit of work to write the new item, plus `copyCost` units whenever a resize copies existing items into the new array.

| Insert # | Size Before | Capacity Before | Resize? | Copy Cost | Write Cost | Step Cost | Cumulative Cost | Running Average (`Total / N`) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 0 | 1 | No | 0 | 1 | 1 | 1 | 1.00 |
| 2 | 1 | 1 -> 2 | Yes | 1 | 1 | 2 | 3 | 1.50 |
| 3 | 2 | 2 -> 4 | Yes | 2 | 1 | 3 | 6 | 2.00 |
| 4 | 3 | 4 | No | 0 | 1 | 1 | 7 | 1.75 |
| 5 | 4 | 4 -> 8 | Yes | 4 | 1 | 5 | 12 | 2.40 |
| 6 | 5 | 8 | No | 0 | 1 | 1 | 13 | 2.17 |
| 7 | 6 | 8 | No | 0 | 1 | 1 | 14 | 2.00 |
| 8 | 7 | 8 | No | 0 | 1 | 1 | 15 | 1.88 |
| 9 | 8 | 8 -> 16 | Yes | 8 | 1 | 9 | 24 | 2.67 |
| 10..16 | 9..15 | 16 | No | 0 | 1 each | 7 total | 31 | 1.94 |

Look at the **copy cost** column: `1 + 2 + 4 + 8 = 15` total copies across `16` insertions. Because doubling forms a geometric series whose sum is always strictly less than `2 * N`, the total cost of `N` appends is bounded by `3 * N`, which simplifies to **`O(1)` amortized per append**.

### Plain-English Intuition for Union-Find & Self-Adjusting Structures

- **Union-Find (Disjoint Set Union):** A single `Find` call can occasionally walk down a tall chain of parent pointers. However, **path compression** flattens every visited node so it points directly to the root, while **union by rank** avoids building tall chains in the first place. Over any sequence of `M` operations on `N` elements, each future call benefits from the cleanup performed by earlier calls, bringing average cost per operation down to nearly constant (`O(alpha(N))`, which is effectively `<= 4` for any real-world dataset).
- **Splay Trees & Dynamic Queues:** Similarly, a single rebalancing step or stack-to-stack transfer (like implementing a queue with two stacks) looks expensive in isolation, yet every element only gets moved a small constant number of times across its entire lifetime.

---

## 8. Explicit Complexity Deconstruction

Always separate **Time**, **Auxiliary Space** (working memory such as recursion stack, `used` array, or priority queue), and **Output Space** (memory required solely to store returned answers).

| Algorithm | Time Complexity | Auxiliary Space | Output Space | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `Backtrack<TState>` | `O(b^d)` worst case (reduced by pruning) | `O(d)` call stack (plus any mutable buffer) | Depends on number of recorded solutions | `b` is branching factor; `d` is maximum search depth. |
| `Permute` | `O(N * N!)` | `O(N)` (`path`, `used`, recursion stack) | `O(N * N!)` | Multiplying by `N` accounts for copying each leaf via `path.ToList()`. |
| `PermuteUnique` | `O(N * N!)` worst case (often much lower with duplicates) | `O(N)` (`sorted` copy, `path`, `used`, stack) | `O(N * K)` where `K` is unique permutation count | Sorting upfront costs `O(N log N)`, which is dominated by generation. |
| `KnapsackBranchAndBound.Solve` | `O(2^N)` worst case (typically far smaller with tight bounds) | `O(2^N)` worst case in priority queue | `O(N)` for selected item indices | Sort takes `O(N log N)`; each item stores a copied index list when included. |

---

## 9. FAANG Interview Talk Track: Backtracking vs. Branch & Bound vs. DP

Use this comparison to justify your paradigm choice in under 30 seconds before you start coding:

| Dimension | Backtracking | Branch & Bound | Dynamic Programming (DP) |
| :--- | :--- | :--- | :--- |
| **Primary Goal** | Enumerate all valid answers or find one feasible configuration | Find the single globally optimal answer | Find an optimal value, count, or reachability over overlapping subproblems |
| **Pruning Signal** | Rule violations (constraints) | Optimistic upper or lower bounds compared against `bestValue` | Memoization / deduplicating identical subproblem states |
| **Traversal Order** | Usually DFS | Best-first (`PriorityQueue`) or DFS with bound check | Topological bottom-up loop or memoized top-down DFS |
| **Memory Profile** | Low: `O(depth)` | Higher for best-first; `O(depth)` for DFS-B&B | Proportional to state-table size (e.g., `O(N * Capacity)`) |

**Short speaking script for interviews:**
> *"Because this asks for an exact optimal value rather than listing every combination, I first check whether the state space fits comfortably in a DP table. When capacity or state dimensions are too huge for a table, I pivot to Branch & Bound with a fractional upper bound so I can prune subtrees safely without losing optimality."*

### Common Curveballs & Edge Cases

- **Duplicate elements in input:** Ask upfront whether elements are unique. If duplicates exist, sort first and apply the canonical sibling-skip rule (`nums[i] == nums[i - 1] && !used[i - 1]`).
- **Deep recursion stack limits:** .NET thread stacks are finite (typically around 1 MB on Windows). When depth can exceed a few thousand frames, replace recursion with an explicit `Stack<T>` holding frame snapshots.
- **Zero-weight items or zero capacity in Knapsack:** Handled cleanly in `Solve` above—zero capacity returns `0` immediately, and zero-weight positive-value items are prioritized with `double.PositiveInfinity` ratio so they are never divided by zero.
- **Floating-point rounding in bounds:** For integer weights and values, if a fractional bound is very close to `bestValue + 1`, strict comparison (`bound > bestValue`) prevents premature pruning of a valid tie or better integer solution. When values are huge, consider checking `bound > bestValue + 1e-9` or using `decimal` arithmetic.

---

## 10. Runnable xUnit Verification Tests

Drop these xUnit tests into your .NET test project alongside the classes above to verify backtracking pruning, permutation edge cases, duplicate suppression, and Branch & Bound optimality.

```csharp
using System.Collections.Generic;
using System.Linq;
using Xunit;

namespace Week13.Extended.Tests;

public class Week13ExtendedTests
{
    [Fact]
    public void Permute_DistinctElements_ReturnsAllSixPermutations()
    {
        var results = PermutationSolvers.Permute(new[] { 1, 2, 3 });

        Assert.Equal(6, results.Count);
        var serialized = results.Select(r => string.Join(",", r)).ToHashSet();
        Assert.Contains("1,2,3", serialized);
        Assert.Contains("3,2,1", serialized);
    }

    [Fact]
    public void PermuteUnique_WithDuplicates_EliminatesDuplicateOutputs()
    {
        var results = PermutationSolvers.PermuteUnique(new[] { 1, 1, 2 });

        Assert.Equal(3, results.Count);
        var serialized = results.Select(r => string.Join(",", r)).ToHashSet();
        Assert.Contains("1,1,2", serialized);
        Assert.Contains("1,2,1", serialized);
        Assert.Contains("2,1,1", serialized);
    }

    [Fact]
    public void Backtrack_WithPruningAndRollback_SkipsInvalidSubtreesAndRestoresState()
    {
        // Generate binary strings of length 3 containing no consecutive '1's.
        var buffer = new List<char>();
        var validResults = new List<string>();
        int prunedBranches = 0;

        BacktrackingTemplates.Backtrack(
            initialState: buffer,
            isComplete: state => state.Count == 3,
            nextStates: state => new[] { '0', '1' }.Select(ch =>
            {
                state.Add(ch);
                return state;
            }),
            record: state => validResults.Add(new string(state.ToArray())),
            shouldPrune: state =>
            {
                if (state.Count >= 2 && state[^1] == '1' && state[^2] == '1')
                {
                    prunedBranches++;
                    return true;
                }
                return false;
            },
            rollback: state => state.RemoveAt(state.Count - 1));

        // Expected valid 3-bit strings without "11": 000, 001, 010, 100, 101.
        Assert.Equal(new[] { "000", "001", "010", "100", "101" }, validResults);
        Assert.True(prunedBranches > 0);
        Assert.Empty(buffer); // Confirms rollback left shared state completely clean.
    }

    [Fact]
    public void KnapsackBranchAndBound_BeatsGreedyAndFindsExactOptimum()
    {
        // Classic greedy counterexample for capacity 50:
        // Item 0: w=10, v=60 (ratio 6.0)
        // Item 1: w=20, v=100 (ratio 5.0)
        // Item 2: w=30, v=120 (ratio 4.0)
        // Optimal is Items 1 + 2 = 220 (weight 50).
        var items = new[]
        {
            new KnapsackItem(Weight: 10, Value: 60),
            new KnapsackItem(Weight: 20, Value: 100),
            new KnapsackItem(Weight: 30, Value: 120)
        };

        KnapsackResult result = KnapsackBranchAndBound.Solve(items, capacity: 50);

        Assert.Equal(220, result.MaxValue);
        Assert.Equal(new[] { 1, 2 }, result.SelectedOriginalIndices);
        Assert.True(result.NodesExpanded > 0);
    }

    [Fact]
    public void KnapsackBranchAndBound_ZeroCapacity_ReturnsZeroValue()
    {
        var items = new[] { new KnapsackItem(Weight: 5, Value: 10) };

        KnapsackResult result = KnapsackBranchAndBound.Solve(items, capacity: 0);

        Assert.Equal(0, result.MaxValue);
        Assert.Empty(result.SelectedOriginalIndices);
    }
}
```

---

## 11. Practice Ladder

Work through these problems sequentially so each drill builds naturally on the previous template:

- **Must-do fundamentals:** Build subsets, combinations, and permutations using `Backtrack<TState>`, extend the template to N-Queens and grid word search, and trace the 0/1 Knapsack Branch & Bound priority queue step by step on paper.
- **Should-do depth:** Trace a full best-first Branch & Bound tree where pruning fires mid-search, and adapt your backtracking template to solve a Sudoku board with row/column/box bitmasks.
- **Optional stretch:** Explore lower-bound design for the Traveling Salesperson Problem (TSP) and practice deciding out loud when to switch from Branch & Bound to Dynamic Programming.

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [🐍 Python Counterpart](Week_13_Extended_Python_Complete.md)
