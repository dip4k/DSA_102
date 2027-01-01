# 💻 Week 19 Extended C# Complete Reference (.NET 8/9)

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [Day 01](Week_19_Day_01_Mock_Arrays_Strings_Instructional.md) • [Day 02](Week_19_Day_02_Mock_Trees_Graphs_Instructional.md) • [Day 03](Week_19_Day_03_Mock_Dynamic_Programming_Instructional.md) • [Day 04](Week_19_Day_04_Mock_Mixed_Complex_Rounds_Instructional.md) • [Day 05](Week_19_Day_05_Weakness_Diagnosis_And_Strategy_Instructional.md) • [Day 06](Week_19_Day_06_Interview_Tips_And_Final_Drills_Instructional.md)
>
> 💡 **Instructor Note:** *In a live 45-minute FAANG interview, clever tricks rarely win the offer—calm structure, clean production C#, and disciplined edge-case verification do. Every reference implementation below pairs modern .NET 8/9 idioms (`ReadOnlySpan<T>`, `stackalloc`, sentinel nodes, guard clauses) with the exact plain-English reasoning and spoken talk-tracks you should deliver at the whiteboard.*

---

## ⏱️ The 45-Minute Clockwork Delivery Script

When the interviewer pastes the prompt, resist the urge to touch the keyboard for the first ten minutes. Strong senior candidates run every mock round on a predictable five-phase rhythm so they never burn twenty-five minutes perfecting a brute force or finish with zero time to test their own code.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    P1["🔍 00-05m<br/>Clarify & Bounds"] --> P2["💡 05-12m<br/>Idea & Talk Track"]
    P2 --> P3["💻 12-30m<br/>Clean C# Code"]
    P3 --> P4["🧪 30-38m<br/>Edge-Case Dry Run"]
    P4 --> P5["⚖️ 38-45m<br/>Big-O & Curveball"]

    style P1 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style P2 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style P3 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style P4 fill:#f3e5f5,stroke:#8e24aa,color:#4a148c
    style P5 fill:#ffebee,stroke:#c62828,color:#b71c1c
```

| Time Window | Phase | What You Actually Do Out Loud |
| :--- | :--- | :--- |
| **00:00 – 05:00** | Clarify & Bounds | Confirm `N`, value ranges, empty/null inputs, duplicates, Unicode vs ASCII, and overflow risk. State the naive baseline right away to anchor the conversation. |
| **05:00 – 12:00** | Idea & Talk Track | Name the single bottleneck in the naive approach, introduce a physical analogy for the optimal pattern, and agree on Time and Space complexity before typing. |
| **12:00 – 30:00** | Clean C# Code | Write readable, modular C# (.NET 8/9) with guard clauses at the top, descriptive variable names, and concise narration as you code. |
| **30:00 – 38:00** | Edge-Case Dry Run | Never say "I'm done." Pick a tricky input (empty, single element, all negatives, capacity 1, odd vs even parity) and trace every variable line by line. |
| **38:00 – 45:00** | Big-O & Curveball | Separate Time, Auxiliary Space, and Output Space. Discuss cache locality, GC allocation churn, and answer the follow-up scaling curveball calmly. |

---

## 📊 Master Complexity Overview (All 4 Mock Rounds)

Use this summary table to double-check every trade-off before your mock loop begins. Note that every problem explicitly separates **Auxiliary Space** (working memory your algorithm allocates internally) from **Output Space** (the returned value itself).

| Round | Problem | Optimal Pattern | Time Complexity | Auxiliary Space | Output Space |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Round 1** | LC 42: Trapping Rain Water | Opposing Two Pointers | `O(N)` | `O(1)` | `O(1)` |
| **Round 1** | LC 3: Longest Substring Without Repeating Characters | Direct-Address Sliding Window | `O(N)` | `O(1)` (ASCII) / `O(min(N, Sigma))` (Unicode) | `O(1)` |
| **Round 2** | LC 124: Binary Tree Maximum Path Sum | Post-Order Arch vs. Branch DFS | `O(N)` | `O(H)` call stack (`O(log N)` balanced, `O(N)` skewed) | `O(1)` |
| **Round 2** | LC 127: Word Ladder | Bidirectional BFS | `O(N * L^2)` (or `O(N * L * 26)` bucketed) | `O(N * L)` frontiers & visited sets | `O(1)` |
| **Round 3** | LC 312: Burst Balloons | Interval DP ("Think in Reverse") | `O(N^3)` | `O(N^2)` | `O(1)` |
| **Round 3** | LC 10: Regular Expression Matching | 2D Dynamic Programming | `O(M * N)` | `O(M * N)` (reducible to `O(N)`) | `O(1)` |
| **Round 4** | LC 146: LRU Cache | Sentinel Doubly-Linked List + `Dictionary` | `O(1)` per `Get`/`Put` | `O(capacity)` | `O(1)` |
| **Round 4** | LC 4: Median of Two Sorted Arrays | Binary Search Partition | `O(log(min(M, N)))` | `O(1)` | `O(1)` |

---

## 🥊 Mock Round 1: Arrays & Strings (LC 42 & LC 3)

Arrays and strings are the classic opening round because interviewers use them to test whether you can reason about pointers cleanly without wasting memory on unnecessary arrays or hash maps. Both problems in this round hinge on one shared habit: **only track the tightest piece of information you actually need to make the next irreversible decision.**

In **Trapping Rain Water (LC 42)**, picture holding two vertical walls moving inward from opposite ends of a valley. A common wrong turn is trying to track only the *neighboring* bar height, which completely misses deep bowls framed by tall walls far away. Another common detour is keeping two full `prefixMax` and `suffixMax` arrays—it works in `O(N)` time, but wastes `O(N)` heap memory. When you realize the water level above the shorter side is *already* locked in by the smaller of the two running walls (because a wall at least as tall exists somewhere on the opposite side), you can settle that bar immediately and march its pointer inward in `O(1)` space.

In **Longest Substring Without Repeating Characters (LC 3)**, imagine sliding a transparent bookmark ruler across a line of text. A frequent bug is shrinking the left edge backward or resetting the entire window when a duplicate appears, which either wastes `O(N^2)` time or misses overlapping valid substrings. By storing the *last seen index* of each character directly in a fixed 128-slot `stackalloc` table for ASCII (with a clean `Dictionary<char, int>` fallback if Unicode appears), you can jump the left boundary directly past the previous occurrence—never moving it backward—with zero heap allocations on standard ASCII strings.

### Evolution Summary (Round 1)

| Problem | Naive Baseline | Core Bottleneck | Optimal Shift |
| :--- | :--- | :--- | :--- |
| **LC 42: Trapping Rain Water** | For every bar, scan left and right for max walls: `O(N^2)` time, `O(1)` space. | Re-scanning the entire left and right halves for every single index. | Two opposing pointers carrying `leftMax` and `rightMax` settle the shorter side in `O(N)` time and `O(1)` space. |
| **LC 3: Longest Substring** | Check every `(start, end)` pair for duplicate characters: `O(N^3)` time (or `O(N^2)` with a set). | Repeatedly re-checking characters that already had no duplicates inside the window. | Sliding window storing each character's last index jumps `left` forward monotonically in `O(N)` time and `O(1)` stack space for ASCII. |

### 🎙️ What to Say Out Loud (Round 1 Talk-Tracks)

- **LC 42 (Trapping Rain Water):** *"The brute force scans left and right from every bar in `O(N^2)` time, and prefix/suffix max arrays drop that to `O(N)` time at the cost of `O(N)` memory. My key observation is that water at any index is capped by the shorter of its two side walls. By maintaining `leftMax` and `rightMax` from opposite ends and always advancing the pointer with the smaller current height, the shorter side's limiting wall is already known for sure, so we can accumulate trapped water on the fly in `O(N)` time and strictly `O(1)` auxiliary space."*
- **LC 3 (Longest Substring):** *"Checking all substrings takes `O(N^2)` time because we re-scan overlapping characters. Instead, I will keep a sliding window `[left, right]` that never contains duplicates. Whenever `s[right]` was already seen inside the active window (at an index greater than or equal to `left`), I jump `left` directly to `lastSeen + 1`. For ASCII input, I can store `lastSeen` in a `stackalloc int[128]` span to avoid heap allocations altogether, and fall back to a `Dictionary<char, int>` if any character is outside ASCII."*

### ✅ Edge-Case Dry-Run Checklist (Round 1)

- **LC 42:** Empty span (`[]` -> `0`); fewer than 3 bars (`[4, 2]` -> `0`); strictly ascending or descending stairs (`[1, 2, 3, 4]` -> `0`); flat plateau (`[3, 3, 3]` -> `0`); deep single bowl (`[4, 0, 0, 4]` -> `8`); large heights that could overflow 32-bit `int` (note `long` accumulator check).
- **LC 3:** Empty string (`""` -> `0`); single character (`"a"` -> `1`); all identical (`"bbbb"` -> `1`); classic overlap (`"abba"` -> verify `left` does *not* jump backward when the second `'a'` sees the first `'a'` at index `0` while `left` is already at `2`); non-ASCII Unicode character (`"a🙂b"` -> triggers dictionary path cleanly).

### ⚡ 30-Second Curveball Prompt (Round 1)

> *"Suppose the elevation map in LC 42 is too huge to fit in memory and arrives as a 2D height grid (Trapping Rain Water II), or heights are `uint` values up to `10^9` across `10^6` bars. What breaks in your current solution, and how do you adapt?"*
>
> **Strong Answer Anchor:** For a 2D grid, two pointers can no longer isolate a single valley wall because water can leak out in four directions; you replace the two walls with a **Min-Heap (`PriorityQueue`)** seeded with the entire outer border, always expanding the lowest boundary cell inward (multi-source inward BFS). For huge heights and counts, you widen the accumulator to `long` or `Int128` to prevent silent 32-bit integer overflow.

```csharp
using System;
using System.Collections.Generic;

namespace Week_19.Reference;

/// <summary>
/// Mock Round 1 reference implementations (Arrays & Strings).
/// Focus: zero-allocation ReadOnlySpan traversal, monotonic pointer invariants, and overflow safety.
/// </summary>
public static class Round1ArraysAndStrings
{
    /// <summary>
    /// LC 42: Trapping Rain Water using opposing two pointers.
    /// Returns trapped water as long to avoid silent 32-bit overflow on large inputs.
    /// Time: O(N) | Auxiliary Space: O(1) | Output Space: O(1).
    /// </summary>
    public static long TrapRainWater(ReadOnlySpan<int> height)
    {
        // Fewer than 3 bars cannot form a basin with a left wall, floor, and right wall.
        if (height.Length < 3)
        {
            return 0;
        }

        int left = 0;
        int right = height.Length - 1;
        int leftMax = 0;
        int rightMax = 0;
        long totalWater = 0;

        // Loop terminates strictly because every branch moves left forward or right backward by 1.
        while (left < right)
        {
            // Compare the two current boundary heights to know which side is safely bounded.
            if (height[left] <= height[right])
            {
                // Because height[right] >= height[left], the true right ceiling is at least height[left].
                // Therefore, leftMax alone determines how much water can sit above index 'left'.
                if (height[left] >= leftMax)
                {
                    leftMax = height[left];
                }
                else
                {
                    totalWater += leftMax - height[left];
                }

                left++;
            }
            else
            {
                // Symmetric guarantee: height[left] > height[right] guarantees the left ceiling is
                // tall enough, so rightMax alone determines the water sitting above index 'right'.
                if (height[right] >= rightMax)
                {
                    rightMax = height[right];
                }
                else
                {
                    totalWater += rightMax - height[right];
                }

                right--;
            }
        }

        return totalWater;
    }

    /// <summary>
    /// LC 3: Longest Substring Without Repeating Characters.
    /// Uses a zero-allocation stackalloc lookup table for ASCII strings, with a safe Dictionary
    /// fallback if a non-ASCII UTF-16 code unit is encountered.
    /// Time: O(N) | Auxiliary Space: O(1) for ASCII, O(min(N, Sigma)) for Unicode | Output Space: O(1).
    /// </summary>
    public static int LengthOfLongestSubstring(ReadOnlySpan<char> text)
    {
        if (text.IsEmpty)
        {
            return 0;
        }

        // Fixed 128-slot table on the stack keeps the hot path completely GC-allocation-free.
        Span<int> lastSeenAscii = stackalloc int[128];
        lastSeenAscii.Fill(-1);

        int left = 0;
        int maxLength = 0;

        for (int right = 0; right < text.Length; right++)
        {
            char ch = text[right];

            // If we ever encounter a non-ASCII character, switch cleanly to the general dictionary path.
            if (ch >= 128)
            {
                return LengthOfLongestSubstringUnicode(text);
            }

            int previousIndex = lastSeenAscii[ch];

            // Only advance 'left' if the duplicate lies INSIDE the current window [left, right].
            // Checking 'previousIndex >= left' prevents the classic "abba" bug where left jumps backward.
            if (previousIndex >= left)
            {
                left = previousIndex + 1;
            }

            lastSeenAscii[ch] = right;

            int windowLength = right - left + 1;
            if (windowLength > maxLength)
            {
                maxLength = windowLength;
            }
        }

        return maxLength;
    }

    private static int LengthOfLongestSubstringUnicode(ReadOnlySpan<char> text)
    {
        var lastSeen = new Dictionary<char, int>();
        int left = 0;
        int maxLength = 0;

        for (int right = 0; right < text.Length; right++)
        {
            char ch = text[right];

            if (lastSeen.TryGetValue(ch, out int previousIndex) && previousIndex >= left)
            {
                left = previousIndex + 1;
            }

            lastSeen[ch] = right;

            int windowLength = right - left + 1;
            if (windowLength > maxLength)
            {
                maxLength = windowLength;
            }
        }

        return maxLength;
    }
}
```

---

## 🌳 Mock Round 2: Trees & Graphs (LC 124 & LC 127)

Trees and graphs test whether you can separate *local decisions* from *global answers* and prune huge search spaces before they blow up in memory.

In **Binary Tree Maximum Path Sum (LC 124)**, imagine designing a mountain hiking route that is allowed to go up one valley, cross a single peak, and come down the other valley—it can *never* split into a Y-shape fork. The #1 rookie mistake is returning the "arch" (left + node + right) back up to the parent node, which illegally creates a forked path. Instead, decouple the two jobs at every node: update the **global best answer** using the full arch (`node.Val + leftGain + rightGain`), and **return** only the single best upward branch (`node.Val + max(leftGain, rightGain)`) to the parent. Also, initialize your global max to `int.MinValue` (never `0`) so an all-negative tree returns the least-negative node instead of `0`.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    P["👆 Parent Receives<br/>Single Branch Only"] --> N["⛰️ Current Node<br/>val"]
    N --> L["⬅️ Left Gain<br/>max(0, dfs(left))"]
    N --> R["➡️ Right Gain<br/>max(0, dfs(right))"]
    G["🏆 Global Best Arch<br/>left + val + right"] -.->|"updates answer"| N

    style P fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style N fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style L fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style R fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style G fill:#f3e5f5,stroke:#8e24aa,color:#4a148c
```

In **Word Ladder (LC 127)**, picture two friends starting in opposite cities and walking toward each other instead of one friend searching the entire country alone. Standard one-way BFS grows exponentially like a circle of radius `d` (`b^d` nodes explored). Bidirectional BFS grows two tiny circles of radius `d / 2` (`2 * b^(d/2)` nodes explored) and **always expands the smaller frontier** at each step. The moment a neighbor from the active frontier touches the opposite frontier, the shortest transformation length is found.

### Evolution Summary (Round 2)

| Problem | Naive Baseline | Core Bottleneck | Optimal Shift |
| :--- | :--- | :--- | :--- |
| **LC 124: Max Path Sum** | Enumerate every pair of nodes and sum the path between them: `O(N^2)` time. | Re-traversing shared ancestor paths repeatedly for different node pairs. | Single post-order DFS separating the arch (global candidate) from the branch (parent return value) in `O(N)` time. |
| **LC 127: Word Ladder** | One-way BFS comparing every word against the whole dictionary at each step: `O(N^2 * L)` time. | Huge branching factor exploding the frontier exponentially from a single origin. | Bidirectional BFS using a `HashSet` lookup and always expanding the smaller frontier slashes visited states drastically. |

### 🎙️ What to Say Out Loud (Round 2 Talk-Tracks)

- **LC 124 (Binary Tree Max Path Sum):** *"A valid path can turn at most once at its highest node, like an arch over a peak. So at each node in a post-order DFS, I clamp negative child gains to `0` because dropping a negative branch always makes the sum larger. I consider the full arch `leftGain + node.Val + rightGain` against a global maximum initialized to `int.MinValue`, and I return strictly one branch `node.Val + Math.Max(leftGain, rightGain)` upward so the parent never forms a fork."*
- **LC 127 (Word Ladder):** *"Since every one-letter edit has unit cost, BFS guarantees the shortest ladder. To avoid exploring the entire dictionary from one side, I will check that `endWord` exists in the word list first, then run **Bidirectional BFS** from both `beginWord` and `endWord`. On every iteration, I expand whichever frontier is smaller by mutating one character position across `'a'..'z'`; the first match inside the opposite frontier immediately gives the minimum length."*

### ✅ Edge-Case Dry-Run Checklist (Round 2)

- **LC 124:** Single node with positive value (`[5]` -> `5`); single node with negative value (`[-3]` -> `-3`); **all-negative tree** (`[-10, -2, -3]` -> `-2`, verifying `globalMax` was *not* initialized to `0`); skewed linked-list tree (verify DFS recursion depth equals `O(N)`).
- **LC 127:** `endWord` missing from `wordList` (return `0` immediately before starting BFS); `beginWord == endWord` (return `1` if valid start); unreachable target (disconnected dictionary -> return `0`); single-letter words (`"a"` -> `"c"` -> length `2`); duplicate entries in `wordList` (deduplicated naturally by `HashSet<string>`).

### ⚡ 30-Second Curveball Prompt (Round 2)

> *"What if LC 127 asks for ALL shortest transformation sequences (Word Ladder II), or the tree in LC 124 has 10 million skewed nodes that would trigger a `StackOverflowException` in .NET?"*
>
> **Strong Answer Anchor:** For LC 127 II, build a **DAG of shortest-path parents** level by level during BFS (only adding a neighbor to the next level before deleting the entire level from the unvisited set), then backtrack from `endWord` to `beginWord`. For a 10-million-node skewed tree in LC 124, convert the recursive post-order DFS into an **explicit iterative stack** with a `Dictionary<TreeNode, int>` (or two-pass reverse-BFS topological order) so traversal uses heap memory instead of blowing the thread stack.

```csharp
using System;
using System.Collections.Generic;

namespace Week_19.Reference;

/// <summary>
/// Standard binary tree node definition used in Round 2 (LC 124).
/// </summary>
public sealed class TreeNode
{
    public int Val { get; set; }
    public TreeNode? Left { get; set; }
    public TreeNode? Right { get; set; }

    public TreeNode(int val = 0, TreeNode? left = null, TreeNode? right = null)
    {
        Val = val;
        Left = left;
        Right = right;
    }
}

/// <summary>
/// Mock Round 2 reference implementations (Trees & Graphs).
/// Focus: separating global candidates from upward return contracts, and frontier-balanced BFS.
/// </summary>
public static class Round2TreesAndGraphs
{
    /// <summary>
    /// LC 124: Binary Tree Maximum Path Sum.
    /// Time: O(N) | Auxiliary Space: O(H) recursion stack | Output Space: O(1).
    /// </summary>
    public static int MaxPathSum(TreeNode? root)
    {
        if (root is null)
        {
            return 0;
        }

        // Initialize to int.MinValue (never 0) so all-negative trees return the least-negative node.
        int bestArchSum = int.MinValue;
        ComputeMaxBranchGain(root, ref bestArchSum);
        return bestArchSum;
    }

    private static int ComputeMaxBranchGain(TreeNode? node, ref int bestArchSum)
    {
        if (node is null)
        {
            return 0;
        }

        // Clamp negative subtree contributions to 0: discarding a losing tail always improves the path.
        int leftGain = Math.Max(0, ComputeMaxBranchGain(node.Left, ref bestArchSum));
        int rightGain = Math.Max(0, ComputeMaxBranchGain(node.Right, ref bestArchSum));

        // Update global answer using the complete arch peaking at 'node'.
        int archThroughNode = node.Val + leftGain + rightGain;
        if (archThroughNode > bestArchSum)
        {
            bestArchSum = archThroughNode;
        }

        // Return ONLY one upward branch to the parent so the path never forks into a Y-shape.
        return node.Val + Math.Max(leftGain, rightGain);
    }

    /// <summary>
    /// LC 127: Word Ladder via Bidirectional BFS.
    /// Always expands the smaller frontier to minimize the branching explosion.
    /// Time: O(N * L^2) where L is word length | Auxiliary Space: O(N * L) | Output Space: O(1).
    /// </summary>
    public static int LadderLength(string beginWord, string endWord, IList<string> wordList)
    {
        if (string.IsNullOrEmpty(beginWord) || string.IsNullOrEmpty(endWord) || wordList.Count == 0)
        {
            return 0;
        }

        if (beginWord == endWord)
        {
            return 1;
        }

        var unvisited = new HashSet<string>(wordList, StringComparer.Ordinal);

        // If the destination word is not in the dictionary, no valid transformation sequence exists.
        if (!unvisited.Contains(endWord))
        {
            return 0;
        }

        var startFrontier = new HashSet<string>(StringComparer.Ordinal) { beginWord };
        var endFrontier = new HashSet<string>(StringComparer.Ordinal) { endWord };

        // Remove both endpoints so we never cycle back into them.
        unvisited.Remove(beginWord);
        unvisited.Remove(endWord);

        int steps = 1;

        while (startFrontier.Count > 0 && endFrontier.Count > 0)
        {
            // Keep expansion symmetric and small by always stepping from the smaller set.
            if (startFrontier.Count > endFrontier.Count)
            {
                (startFrontier, endFrontier) = (endFrontier, startFrontier);
            }

            var nextFrontier = new HashSet<string>(StringComparer.Ordinal);

            foreach (string word in startFrontier)
            {
                char[] buffer = word.ToCharArray();

                for (int i = 0; i < buffer.Length; i++)
                {
                    char originalChar = buffer[i];

                    for (char candidate = 'a'; candidate <= 'z'; candidate++)
                    {
                        if (candidate == originalChar)
                        {
                            continue;
                        }

                        buffer[i] = candidate;
                        string mutated = new string(buffer);

                        // Meeting the opposite frontier confirms the shortest possible path length.
                        if (endFrontier.Contains(mutated))
                        {
                            return steps + 1;
                        }

                        if (unvisited.Remove(mutated))
                        {
                            nextFrontier.Add(mutated);
                        }
                    }

                    // Restore the original character before moving to the next index.
                    buffer[i] = originalChar;
                }
            }

            startFrontier = nextFrontier;
            steps++;
        }

        return 0;
    }
}
```

---

## 🧩 Mock Round 3: Advanced Dynamic Programming (LC 312 & LC 10)

Dynamic programming rounds are designed to expose whether you can pick a **subproblem definition whose halves stay completely independent**. Whenever a forward choice makes two neighboring elements touch each other, reverse your point of view.

In **Burst Balloons (LC 312)**, popping a balloon *first* causes its left and right neighbors to slam together, tangled up forever so neither half can be solved independently. The breakthrough is to **think in reverse**: ask *"Which balloon `k` is popped LAST inside the open interval `(left, right)`?"* When `k` is the very last balloon standing inside that interval, every other balloon between `left` and `right` is already gone! So `k`'s neighbors at the exact moment it pops are guaranteed to be the unpopped walls `padded[left]` and `padded[right]`, and the left sub-interval `(left, k)` and right sub-interval `(k, right)` are 100% independent.

In **Regular Expression Matching (LC 10)**, think of a tiny branching decision machine walking across the text `s` and pattern `p`. Every ordinary letter or `.` simply consumes one character from both strings. The tricky character is `*`, which acts like a dimmer switch attached to the preceding token `p[j - 2]`: you can turn it **off** (skip both the token and `*` for zero matches, jumping two columns left to `dp[i, j - 2]`) or keep it **on** (if `p[j - 2]` matches `s[i - 1]`, consume one character of `s` while staying on the same pattern column `dp[i - 1, j]`). Getting the empty-string base row right (`"a*b*c*"` matching `""`) is where most candidates lose points during dry runs.

### Evolution Summary (Round 3)

| Problem | Naive Baseline | Core Bottleneck | Optimal Shift |
| :--- | :--- | :--- | :--- |
| **LC 312: Burst Balloons** | Try all `N!` popping orders recursively. | Bursting first merges neighbors, destroying subproblem independence. | Pad array with `1`s and pick the *last* balloon `k` inside `(left, right)` via bottom-up Interval DP in `O(N^3)` time. |
| **LC 10: Regex Matching** | Backtracking recursion branching on every `*` (exponential worst case on `a*a*a*`). | Re-evaluating identical `(textIndex, patternIndex)` suffixes exponentially many times. | Bottom-up 2D table `dp[i, j]` caches every prefix match in `O(M * N)` time and space. |

### 🎙️ What to Say Out Loud (Round 3 Talk-Tracks)

- **LC 312 (Burst Balloons):** *"Trying all bursting orders explodes to `N!`. If I choose which balloon to burst *first*, the left and right halves become dependent because new neighbors touch. Instead, I flip the problem and choose which balloon `k` to burst **last** inside an open interval `(left, right)`. With virtual `1`s padded at both ends, `k`'s neighbors are fixed as `padded[left]` and `padded[right]`, so I solve intervals from shortest length to full length in `O(N^3)` time and `O(N^2)` space."*
- **LC 10 (Regex Matching):** *"Plain recursion can backtrack exponentially when multiple `*` tokens stack together. I will define `dp[i, j]` as whether the first `i` characters of `s` match the first `j` characters of `p`. I pre-seed row `0` so patterns like `a*b*` match the empty string. For normal tokens or `.`, I inherit `dp[i - 1, j - 1]`. For `*`, I either take zero occurrences (`dp[i, j - 2]`) or, when the preceding token matches `s[i - 1]`, consume one character (`dp[i - 1, j]`)."*

### ✅ Edge-Case Dry-Run Checklist (Round 3)

- **LC 312:** Empty array (`[]` -> `0`); single balloon (`[7]` -> `1 * 7 * 1 = 7`); balloon with value `0` (`[0, 5, 0]` -> popping `0`s first avoids zeroing out neighbors); all identical values (`[3, 3, 3]` -> check padding boundaries stay inside `[0 .. N + 1]`).
- **LC 10:** Both empty (`""`, `""` -> `true`); empty text vs star pattern (`""`, `"a*b*"` -> `true`); empty text vs single char (`""`, `"a"` -> `false`); wildcard star (`"ab"`, `".*"` -> `true`); mismatched length (`"aa"`, `"a"` -> `false`); multiple consecutive matches (`"aab"`, `"c*a*b"` -> `true`, confirming `c*` takes zero occurrences).

### ⚡ 30-Second Curveball Prompt (Round 3)

> *"In LC 10, suppose the interviewer asks you to cut memory from `O(M * N)` down to `O(N)`—or adds support for `+` (one or more) and `?` (zero or one). How clean is that change?"*
>
> **Strong Answer Anchor:** Because row `i` only reads from row `i - 1` (`dp[i - 1, j - 1]` and `dp[i - 1, j]`) and the current row (`dp[i, j - 2]`), you can replace the full matrix with two 1D arrays `prev` and `curr` of length `N + 1` in `O(N)` space. Adding `?` just checks `dp[i, j - 2] || (matches && dp[i - 1, j - 2])`, and `+` removes the zero-occurrence branch (`matches && (dp[i - 1, j] || dp[i - 1, j - 2])`).

```csharp
using System;

namespace Week_19.Reference;

/// <summary>
/// Mock Round 3 reference implementations (Advanced Dynamic Programming).
/// Focus: subproblem independence via reverse thinking (Interval DP) and clean 2D transition guards.
/// </summary>
public static class Round3DynamicProgramming
{
    /// <summary>
    /// LC 312: Burst Balloons via bottom-up Interval DP ("Think in Reverse").
    /// dp[left, right] = maximum coins obtainable by bursting every balloon strictly between left and right.
    /// Time: O(N^3) | Auxiliary Space: O(N^2) | Output Space: O(1).
    /// </summary>
    public static int MaxCoins(ReadOnlySpan<int> nums)
    {
        if (nums.IsEmpty)
        {
            return 0;
        }

        int n = nums.Length;
        int paddedLength = n + 2;

        // Pad both ends with virtual boundary balloons of value 1 so edge intervals need zero special cases.
        int[] padded = new int[paddedLength];
        padded[0] = 1;
        padded[paddedLength - 1] = 1;

        for (int i = 0; i < n; i++)
        {
            padded[i + 1] = nums[i];
        }

        int[,] dp = new int[paddedLength, paddedLength];

        // 'span' is the distance between the two unpopped boundary walls (right - left).
        // Start at span = 2 because span = 1 contains zero balloons strictly inside (left, right).
        for (int span = 2; span < paddedLength; span++)
        {
            for (int left = 0; left + span < paddedLength; left++)
            {
                int right = left + span;
                int boundaryProduct = padded[left] * padded[right];
                int best = 0;

                // Treat 'last' as the final balloon popped strictly inside (left, right).
                // At that moment, its neighbors are guaranteed to be padded[left] and padded[right].
                for (int last = left + 1; last < right; last++)
                {
                    int coins = dp[left, last] + (boundaryProduct * padded[last]) + dp[last, right];
                    if (coins > best)
                    {
                        best = coins;
                    }
                }

                dp[left, right] = best;
            }
        }

        return dp[0, paddedLength - 1];
    }

    /// <summary>
    /// LC 10: Regular Expression Matching supporting '.' (any single char) and '*' (zero or more of preceding).
    /// dp[i, j] = whether text[0..i] matches pattern[0..j].
    /// Time: O(M * N) | Auxiliary Space: O(M * N) | Output Space: O(1).
    /// </summary>
    public static bool IsRegexMatch(ReadOnlySpan<char> text, ReadOnlySpan<char> pattern)
    {
        int m = text.Length;
        int n = pattern.Length;

        bool[,] dp = new bool[m + 1, n + 1];
        dp[0, 0] = true;

        // Base row: an empty text can match patterns like "a*", "a*b*", or ".*".
        for (int j = 2; j <= n; j++)
        {
            if (pattern[j - 1] == '*')
            {
                dp[0, j] = dp[0, j - 2];
            }
        }

        for (int i = 1; i <= m; i++)
        {
            char textChar = text[i - 1];

            for (int j = 1; j <= n; j++)
            {
                char patternChar = pattern[j - 1];

                if (patternChar == '.' || patternChar == textChar)
                {
                    dp[i, j] = dp[i - 1, j - 1];
                }
                else if (patternChar == '*' && j >= 2)
                {
                    // Option 1: use zero copies of the preceding token (skip token + '*').
                    bool matchZero = dp[i, j - 2];

                    // Option 2: if the preceding token matches textChar, consume one text char
                    // while staying on pattern column j so '*' can keep matching more characters.
                    char preceding = pattern[j - 2];
                    bool precedingMatches = preceding == '.' || preceding == textChar;
                    bool matchOneOrMore = precedingMatches && dp[i - 1, j];

                    dp[i, j] = matchZero || matchOneOrMore;
                }
            }
        }

        return dp[m, n];
    }
}
```

---

## 🏗️ Mock Round 4: Mixed Complex Systems (LC 146 & LC 4)

The final round separates strong coders from Staff-level engineers. Interviewers pair a clean **stateful data structure design** problem (LC 146) with a razor-sharp **index-math binary search** problem (LC 4) to test composure under late-loop fatigue.

In **LRU Cache (LC 146)**, think of a desk holding a neat row of folders ordered from "just used" on the left to "dustiest" on the right, paired with a sticky-note index that jumps directly to any folder in one step. The #1 bug in live interviews is scattering fragile `if (head == null)` and `if (tail == node)` checks across every insert and delete method. Placing two permanent **sentinel dummy nodes** (`_head` and `_tail`) permanently eliminates every single null-pointer branch: removing a node and inserting it right after `_head` become two-line pointer swaps that work identically whether the cache holds 1 item or 100,000 items.

In **Median of Two Sorted Arrays (LC 4)**, picture placing one vertical knife cut through the shorter array `nums1` and automatically computing the matching cut in `nums2` so that the combined left half holds exactly `(m + n + 1) / 2` elements. A classic failure is searching the *longer* array (risking out-of-bounds indices in the shorter array) or forgetting how empty left/right partitions behave at the edges. Always swap so `nums1` is shorter, use `int.MinValue` and `int.MaxValue` sentinels for empty slice borders, and check `maxLeft1 <= minRight2 && maxLeft2 <= minRight1`.

### Evolution Summary (Round 4)

| Problem | Naive Baseline | Core Bottleneck | Optimal Shift |
| :--- | :--- | :--- | :--- |
| **LC 146: LRU Cache** | `Dictionary` + `List<int>` tracking recency order: `O(N)` per move-to-front. | Shifting elements or scanning the list to remove an accessed key. | `Dictionary<int, Node>` + sentinel doubly-linked list achieves strict `O(1)` `Get` and `Put`. |
| **LC 4: Median of Two Sorted Arrays** | Merge both arrays completely and read the middle: `O(M + N)` time and space. | Touching every single element even though we only need the single boundary separating the two halves. | Binary search the partition cut on the shorter array in `O(log(min(M, N)))` time and `O(1)` auxiliary space. |

### 🎙️ What to Say Out Loud (Round 4 Talk-Tracks)

- **LC 146 (LRU Cache):** *"To support both `Get` and `Put` in strict `O(1)` time, I need a `Dictionary<int, Node>` for instant key lookup and a doubly-linked list to track recency order with `O(1)` promotion and eviction. By anchoring the list with permanent dummy `_head` and `_tail` sentinel nodes, I eliminate every empty-list and single-element null-check edge case—even when `capacity == 1`."*
- **LC 4 (Median of Two Sorted Arrays):** *"Merging takes `O(M + N)` time. Instead, the median is just a single valid cut dividing the combined elements into a left half and right half of equal size (with the extra element on the left when the total length is odd). I always binary search the cut on the **shorter** array so the paired cut in the longer array is always in bounds. Using `int.MinValue` and `int.MaxValue` sentinels at the cut edges keeps the condition simply `left1 <= right2 && left2 <= right1` in `O(log(min(M, N)))` time and `O(1)` space."*

### ✅ Edge-Case Dry-Run Checklist (Round 4)

- **LC 146:** **`capacity == 1`** (insert key 1, update key 1, insert key 2 -> key 1 must be evicted cleanly without corrupting `_head`/`_tail` links); **`capacity <= 0`** (reject via `ArgumentOutOfRangeException` or no-op guard); updating an existing key when cache is at full capacity (must *not* evict another key); accessing a key via `Get` refreshes its recency before the next `Put` evicts.
- **LC 4:** One array empty (`[]`, `[2]` -> `2.0`; `[]`, `[2, 3]` -> `2.5`); **mismatched parity** (odd total `m + n` returns `Math.Max(left1, left2)`; even total returns `(Math.Max(left1, left2) + Math.Min(right1, right2)) / 2.0`); all elements of `nums1` strictly smaller than `nums2` (cut lands at edge using `int.MinValue` / `int.MaxValue`); negative numbers and duplicate values; huge `int.MaxValue` values requiring `long` sum before dividing by `2.0` to avoid overflow.

### ⚡ 30-Second Curveball Prompt (Round 4)

> *"In production .NET, how would you make this LRU Cache safe for 100 concurrent reader/writer threads without bottlenecking every `Get` call on a global lock?"*
>
> **Strong Answer Anchor:** For strict LRU under heavy contention, wrap mutations in a lock or shard the cache into `P` independent stripes by key hash (striping reduces lock contention by `P`). Better yet, note that `Get` also mutates the doubly-linked list to promote the node—so a `ReaderWriterLockSlim` does *not* help unless you relax strict recency with a buffered promotion ring (like Caffeine/TinyLFU) or clock-sweep eviction (`O(1)` read path with an atomic reference bit).

```csharp
using System;
using System.Collections.Generic;

namespace Week_19.Reference;

/// <summary>
/// LC 146: Production-style LRU Cache backed by a Dictionary and a sentinel doubly-linked list.
/// Most recently used nodes live right after _head; least recently used nodes sit right before _tail.
/// Time: O(1) for Get and Put | Auxiliary Space: O(capacity).
/// </summary>
public sealed class LruCache
{
    private sealed class Node
    {
        public int Key { get; }
        public int Value { get; set; }
        public Node? Prev { get; set; }
        public Node? Next { get; set; }

        public Node(int key, int value)
        {
            Key = key;
            Value = value;
        }
    }

    private readonly int _capacity;
    private readonly Dictionary<int, Node> _map;
    private readonly Node _head;
    private readonly Node _tail;

    public LruCache(int capacity)
    {
        if (capacity < 0)
        {
            throw new ArgumentOutOfRangeException(nameof(capacity), "Capacity cannot be negative.");
        }

        _capacity = capacity;
        _map = new Dictionary<int, Node>(capacity);

        // Permanent sentinel nodes remove every null check during insert and delete operations,
        // including the tricky capacity == 1 boundary case.
        _head = new Node(key: 0, value: 0);
        _tail = new Node(key: 0, value: 0);
        _head.Next = _tail;
        _tail.Prev = _head;
    }

    public int Get(int key)
    {
        if (!_map.TryGetValue(key, out Node? node))
        {
            return -1;
        }

        // Accessing a key promotes it to the most-recently-used position.
        MoveToFront(node);
        return node.Value;
    }

    public void Put(int key, int value)
    {
        if (_capacity == 0)
        {
            return;
        }

        if (_map.TryGetValue(key, out Node? existing))
        {
            // Updating an existing key never increases size and never triggers eviction.
            existing.Value = value;
            MoveToFront(existing);
            return;
        }

        if (_map.Count >= _capacity)
        {
            Node lru = _tail.Prev!;
            RemoveNode(lru);
            _map.Remove(lru.Key);
        }

        var fresh = new Node(key, value);
        InsertAfterHead(fresh);
        _map[key] = fresh;
    }

    private void MoveToFront(Node node)
    {
        RemoveNode(node);
        InsertAfterHead(node);
    }

    private void InsertAfterHead(Node node)
    {
        Node firstReal = _head.Next!;
        node.Prev = _head;
        node.Next = firstReal;
        _head.Next = node;
        firstReal.Prev = node;
    }

    private static void RemoveNode(Node node)
    {
        Node prev = node.Prev!;
        Node next = node.Next!;
        prev.Next = next;
        next.Prev = prev;
        node.Prev = null;
        node.Next = null;
    }
}

/// <summary>
/// Mock Round 4 algorithmic reference implementations.
/// </summary>
public static class Round4MixedComplexSystems
{
    /// <summary>
    /// LC 4: Median of Two Sorted Arrays via binary search partitioning on the shorter array.
    /// Time: O(log(min(M, N))) | Auxiliary Space: O(1) | Output Space: O(1).
    /// </summary>
    public static double FindMedianSortedArrays(ReadOnlySpan<int> nums1, ReadOnlySpan<int> nums2)
    {
        // Always binary search the shorter array so the paired cut in the longer array stays in bounds.
        if (nums1.Length > nums2.Length)
        {
            return FindMedianSortedArrays(nums2, nums1);
        }

        int m = nums1.Length;
        int n = nums2.Length;

        if (m == 0 && n == 0)
        {
            throw new ArgumentException("At least one input array must be non-empty.");
        }

        int totalLeftSize = (m + n + 1) / 2;
        bool isTotalOdd = ((m + n) & 1) == 1;

        int low = 0;
        int high = m;

        while (low <= high)
        {
            int cut1 = low + ((high - low) / 2);
            int cut2 = totalLeftSize - cut1;

            // Sentinels cleanly represent empty left or right halves without extra branching.
            int left1 = cut1 == 0 ? int.MinValue : nums1[cut1 - 1];
            int right1 = cut1 == m ? int.MaxValue : nums1[cut1];

            int left2 = cut2 == 0 ? int.MinValue : nums2[cut2 - 1];
            int right2 = cut2 == n ? int.MaxValue : nums2[cut2];

            // Valid partition: every element on the combined left is <= every element on the right.
            if (left1 <= right2 && left2 <= right1)
            {
                if (isTotalOdd)
                {
                    return Math.Max(left1, left2);
                }

                // Widen to long before adding so two values near int.MaxValue never overflow.
                long maxLeft = Math.Max(left1, left2);
                long minRight = Math.Min(right1, right2);
                return (maxLeft + minRight) / 2.0;
            }

            // If left1 is too large, move cut1 to the left; otherwise move cut1 to the right.
            if (left1 > right2)
            {
                high = cut1 - 1;
            }
            else
            {
                low = cut1 + 1;
            }
        }

        throw new ArgumentException("Input arrays must be sorted in non-decreasing order.");
    }
}
```

---

## 🎯 4-Pillar Bar Raiser Self-Scoring Rubric (Aligned to Day 05)

After finishing each mock round, open your post-mortem log and score yourself honestly from **1 to 4** on the exact four pillars taught in [Week 19 Day 05](Week_19_Day_05_Weakness_Diagnosis_And_Strategy_Instructional.md). Compute your weighted score (`sum(score * weight)`)—a **3.0+** meets the Hire Bar, and **3.5+** signals Strong Hire / Staff calibration.

| Dimension | Weight | Level 1 / 2 (Reject) | Level 3 (Hire Bar) | Level 4 (Strong Hire / Staff Bar) |
| :--- | :--- | :--- | :--- | :--- |
| **1. Problem Formulation & Bounds** | **20%** | Starts typing immediately without clarifying; ignores null, empty, or overflow bounds. | Clarifies constraints (`N`, value ranges, duplicates); states naive baseline upfront. | Drives the discussion: defines API contracts, flags overflow/Unicode limits, explores extreme bounds. |
| **2. Invariant Derivation & Talk Track** | **25%** | Guesses random data structures; goes silent for more than 90 seconds at a time. | Derives the core idea cleanly; talks through the high-level approach before coding. | Proves why candidates can be skipped using plain physical intuition; delivers crisp spoken talk-tracks. |
| **3. Code Quality & Memory Hygiene** | **35%** | Messy code, pointer off-by-one bugs, or unnecessary heap allocation churn. | Clean, structured, idiomatic C#; handles edge cases; working solution within minute 30. | Production-grade .NET 8/9 (`ReadOnlySpan<T>`, `stackalloc`, sentinel nodes, guard clauses, zero warnings). |
| **4. Complexity & Trade-Off Defense** | **20%** | Hand-waves Big-O; confuses time with auxiliary space. | States exact time and auxiliary space bounds accurately. | Separates Time, Auxiliary, and Output Space; discusses cache locality, overflow, and concurrency curveballs. |

### Quick Post-Round Diagnostic Checklist

- Did I recognize the pattern within **5 minutes**? If not, revisit that round's **Evolution Summary** and schedule a 48-hour spaced repetition drill.
- Did I have working, clean C# on screen by **minute 28–30**? If not, practice typing `Round1`–`Round4` templates from scratch until sentinel nodes and binary-search bounds feel automatic.
- Did I go silent for longer than **90 seconds**? Practice narrating your exact trade-off test (*"I'm checking what happens if the cache has capacity 1 and we insert a second key."*).
- Did I run an actual **edge-case dry run** before claiming completion? Never trust mental intuition on `abba`, all-negative trees, `capacity == 1`, or odd-vs-even partition cuts.

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [🐍 Python Reference](Week_19_Extended_Python_Complete.md) • [📋 Full Week Playbook](WEEK_19_FULL_PLAYBOOK.md)
