# Phase 05: Strings

> **Focus:** Character Manipulation, Reader-Writer Cursors, Horizontal vs. Vertical Scanning, Expand-Around-Center Boundaries, and Palindromic Invariants.  
> **Source Curriculum:** [`Senior_dsa_question_list.md`](../Senior_dsa_question_list.md) — Phase 5 (Problems #24–#28)

---

## 24. Reverse String (LeetCode #344)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟢 Easy |
| **Priority** | ⚪ Reinforcement |
| **Pattern Tags** | `#two-pointers` `#in-place` `#opposing-pointers` `#string-manipulation` |
| **LeetCode Link** | [Reverse String](https://leetcode.com/problems/reverse-string/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Write a function that reverses a string. The input string is given as an array of characters `s`. You must do this by modifying the input array in-place with O(1) extra memory.
- **Key Constraints:**
  - `1 <= s.Length <= 10^5`
  - `s[i]` is a printable ASCII character.
- **Senior Edge Cases to Defend:**
  - `s.Length == 1`: Loop condition `left < right` terminates immediately; zero operations executed.
  - Even length (e.g. `s = ["a", "b"]`): Pointers cross cleanly when `left` becomes `1` and `right` becomes `0`.
  - Odd length (e.g. `s = ["a", "b", "c"]`): Midpoint element (`'b'`) at index 1 is never touched because `left == right == 1` terminates the loop, avoiding redundant self-swapping.
  - In-place constraint: Any allocation of a temporary array or conversion to string violates the strict O(1) auxiliary space contract.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** In-place symmetric swap converging from outer boundaries to center using an opposing two-pointer pincer.
- **Sample 1:**
  - **Input:** `s = ["h","e","l","l","o"]`
  - **Step-by-Step Swaps:**
    - Swap `s[0]` ('h') and `s[4]` ('o') => `["o","e","l","l","h"]`
    - Swap `s[1]` ('e') and `s[3]` ('l') => `["o","l","l","e","h"]`
    - Pointers meet at index 2 ('l') => Terminate.
  - **Output:** `["o","l","l","e","h"]`

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine a mirror reflection pincer. Two hands grab opposite ends of a row of physical tiles. Simultaneously, the left hand and right hand swap their tiles, then take exactly one step inward toward each other. The process repeats until the hands meet in the middle. Because reflection across a central axis maps index `i` directly to `N - 1 - i`, performing pairwise swaps across the axis completely reverses the sequence without needing any temporary holding area.

> [!TIP]
> **How to Spot This Pattern in Unseen Problems:** Reach for **opposing two pointers** whenever a problem asks you to reverse, mirror, or check symmetry (like palindromes) on an array or string **in-place with `O(1)` extra memory**, and the elements at both ends can be paired up independently of the middle.

#### 3.2 The Naive Bottleneck & Redundant Computation
A naive approach allocates a secondary array `temp` of size `N`, reads `s` backwards into `temp`, and copies `temp` back into `s`. That costs `O(N)` heap memory, and in high-throughput string pipelines (such as protocol deserialization), allocating `10^5` character arrays triggers garbage collection latency spikes. Swapping in-place completely eliminates those auxiliary memory allocations.

#### 3.3 Why This Works (The Core Idea)
For any array of length `N`, the reversed home for element `s[i]` is `s[N - 1 - i]`. If you place `left = 0` at the start and `right = N - 1` at the end, swapping `s[left]` and `s[right]` puts **both** characters into their final reversed positions in a single step.

Once they are swapped, you move `left` one step right (`left + 1`) and `right` one step left (`right - 1`). At every point in the loop, everything to the left of `left` and everything to the right of `right` is already finalized, so you only ever need to worry about the shrinking middle slice `s[left ... right]`. The loop finishes in `floor(N / 2)` swaps.

#### 3.4 How the Pointers Move (Visual & Region Breakdown)

At every step of the loop, the array is cleanly partitioned into three regions:

| Slice Range | Region Name | State |
| :--- | :--- | :--- |
| `[0 ... left - 1]` | Reversed Left | Finalized in place |
| `[left ... right]` | Active Swap Pincer | Remaining characters to reverse |
| `[right + 1 ... N - 1]` | Reversed Right | Finalized in place |

```mermaid
flowchart LR
    Start(["🏁 Start: left = 0, right = N - 1"]) --> Gate{"🔍 left &lt; right?"}
    Gate -->|"✅ Yes"| Swap["🔄 Swap s["left"] & s["right"]<br/>👉 left++, 👈 right--"]
    Swap --> Gate
    Gate -->|"🛑 No (left &gt;= right)"| Done(["🎯 Done: Reversed In-Place"])

    style Start fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Gate fill:#fff8e1,stroke:#f57f17,color:#e65100
    style Swap fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Done fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
```

Here, `left` moves steadily forward from `0` to `floor(N / 2)`, while `right` moves steadily backward from `N - 1` to `ceil(N / 2)`. As soon as `left >= right`, every mirror pair has been swapped and the loop exits.

#### 3.5 Step-by-Step Decision Rules
1. **Check the loop condition:** As long as `left < right`, you still have an unswapped outer pair.
2. **Swap and step inward:** Swap `s[left]` and `s[right]`, then increment `left` and decrement `right`.
3. **Stop when they meet or cross:** When `left >= right`, either you hit the single center character (odd length) or the two pointers just crossed (even length). Either way, the array is reversed in-place.

#### 3.6 Concrete Step-by-Step State Trace
**Happy Path (`s = ["h", "e", "l", "l", "o"]`):**

| Step | `left` | `right` | `s[left]` | `s[right]` | Action | Array State | What Is Settled |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **0** | `0` | `4` | `'h'` | `'o'` | Swap 0 <-> 4 | `["o", "e", "l", "l", "h"]` | `[0]` and `[4]` settled |
| **1** | `1` | `3` | `'e'` | `'l'` | Swap 1 <-> 3 | `["o", "l", "l", "e", "h"]` | `[0..1]` and `[3..4]` settled |
| **2** | `2` | `2` | `'l'` | `'l'` | `left < right` is false -> Exit | `["o", "l", "l", "e", "h"]` | Center unchanged; fully reversed |

Total swaps executed: `2 = floor(5 / 2)`.

**Edge-Case Dry Runs:**
- **Single Element (`s = ["a"]`):** `left = 0`, `right = 0`. Since `left < right` (`0 < 0`) is false immediately, the loop never runs and `["a"]` is returned untouched in 0 swaps.
- **Even Length (`s = ["a", "b"]`):** `left = 0`, `right = 1`. Swap `s[0]` and `s[1]` -> `["b", "a"]`, then `left = 1`, `right = 0`. Now `left >= right`, so the pointers cross cleanly and the loop exits.

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Choosing the Right Approach
You should always reach for the **iterative two-pointer pincer** here. It runs in `O(N)` time with `O(1)` auxiliary space and zero heap allocations. While you could write a recursive version that swaps the outer pair and recurses inward, that uses `O(N)` call-stack frames and risks a `StackOverflowException` when `N = 10^5`.

#### 4.2 Walking Through the Algorithm
First, guard against a `null` array or an array with length `<= 1`, returning immediately since there is nothing to reverse. Next, initialize `left = 0` and `right = s.Length - 1`. Run a `while (left < right)` loop that swaps `s[left]` and `s[right]` and moves both pointers one step toward the center. Once the loop exits, the array is reversed in-place.

#### 4.3 Alternative Approaches Analysis
- **C# Tuple Swap vs. Temp Variable:** `(s[left], s[right]) = (s[right], s[left])` compiles to efficient IL register instructions equivalent to a classic 3-line temp swap, combining expressive clarity with hardware-level efficiency.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Dimension | Approach 1: In-Place Two Pointers (Optimal) | Approach 2: Recursive In-Place |
| :--- | :--- | :--- |
| **Time Complexity** | `O(N)` (`floor(N/2)` swaps) | `O(N)` (`floor(N/2)` swaps) |
| **Auxiliary Space** | `O(1)` strictly scalar | `O(N)` call stack frames (`10^5` frames -> StackOverflow) |
| **Output Space** | `O(1)` (modifies input `s` in-place) | `O(1)` (modifies input `s` in-place) |
| **GC Pressure** | Zero allocations | Zero heap allocations |
| **Cache Locality** | Sequential inward streaming from both ends | Sequential inward streaming |
| **Interview Defensibility** | 100% standard production pattern | Educational demonstration only |

---

### 5. Production Implementations (C# & Python)

#### C# (.NET 8/9)

```csharp
// ============================================================================
// HEADER ANCHOR BLOCK: Reverse String (#344)
// Core Pattern: Opposing Two-Pointer Inward Pincer
// Target Complexity: O(N) Time, O(1) Auxiliary Space
// Key Invariant: Slices [0..left-1] and [right+1..N-1] are fully reversed
// ============================================================================

public class Solution
{
    public void ReverseString(char[] s)
    {
        // --------------------------------------------------------------------
        // Defensive Guard: Handle null and trivial single-element arrays
        // --------------------------------------------------------------------
        if (s == null || s.Length <= 1)
        {
            return;
        }

        // Initialize inward converging pointers at array boundaries
        int left = 0;
        int right = s.Length - 1;

        // --------------------------------------------------------------------
        // Convergence Loop: Execute exactly Floor(N / 2) pairwise swaps
        // --------------------------------------------------------------------
        while (left < right)
        {
            // Invariant: Swap symmetric mirror elements across midpoint
            // C# tuple deconstruction emits optimal IL register swaps without heap churn
            (s[left], s[right]) = (s[right], s[left]);

            // Advance left toward center, decrement right toward center
            left++;
            right--;
        }
    }
}
```

#### Python (3.11+)

```python
class Solution:
    def reverseString(self, s: list[str]) -> None:
        """
        Reverses the character list in-place using opposing two pointers.
        Time: O(N) | Auxiliary Space: O(1)
        """
        # Defensive guard: empty or single-element lists are already reversed
        if not s or len(s) <= 1:
            return

        left, right = 0, len(s) - 1

        # Swap outer mirror pairs until pointers meet or cross at the center
        while left < right:
            # Python tuple unpacking swaps values in-place without extra list allocation
            s[left], s[right] = s[right], s[left]
            left += 1
            right -= 1
```

### 6. What to Say Out Loud (Interview Talk Track)
- **Clarify & Baseline:** *"Just to confirm, we are modifying the character array in-place and must keep extra memory at `O(1)`. The naive approach would allocate a second array and copy backward in `O(N)` space, which violates that constraint."*
- **Pattern & Intuition:** *"Instead, I'll place two opposing pointers at `0` and `N - 1`, swap the outer characters, and step both pointers inward until `left >= right`. That puts both elements in their final reversed spots on every step."*
- **Complexity & Edge Cases:** *"This runs in `O(N)` time with `floor(N / 2)` swaps, `O(1)` auxiliary space, and `O(1)` output space. I'll also check `null` or single-element arrays upfront, and notice that `left < right` naturally skips the middle element on odd-length inputs."*

---

## 25. Longest Common Prefix (LeetCode #14)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟢 Easy |
| **Priority** | ⚪ Reinforcement |
| **Pattern Tags** | `#string` `#vertical-scanning` `#horizontal-scanning` `#early-termination` |
| **LeetCode Link** | [Longest Common Prefix](https://leetcode.com/problems/longest-common-prefix/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Write a function to find the longest common prefix string amongst an array of strings. If there is no common prefix, return an empty string `""`.
- **Key Constraints:**
  - `1 <= strs.Length <= 200`
  - `0 <= strs[i].Length <= 200`
  - `strs[i]` consists of only lowercase English letters.
- **Senior Edge Cases to Defend:**
  - `strs.Length == 1`: The only string is its own common prefix; return `strs[0]`.
  - Empty string present in array (e.g. `strs = ["", "b"]`): Common prefix is immediately `""`.
  - No common prefix (e.g. `strs = ["dog", "racecar", "car"]`): First character mismatch returns `""`.
  - Variable string lengths: Must guard against `IndexOutOfRangeException` when one word is shorter than others.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Inspect characters column by column across all strings simultaneously (Vertical Scanning), terminating at the very first mismatch or string boundary.
- **Sample 1:**
  - **Input:** `strs = ["flower","flow","flight"]` => `"fl"`
- **Sample 2:**
  - **Input:** `strs = ["dog","racecar","car"]` => `""`

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine a filing cabinet filled with punch cards, where each card contains a word. You stack all cards vertically so their first characters align at column 0. You drop an imaginary vertical alignment rod through column 0. If every single card has a matching hole for character `'f'` at column 0, the rod passes through, and you slide the rod to column 1. The very instant any single card either runs out of length or exhibits a mismatched letter, the rod is blocked: the common prefix ends immediately at that column.

> [!TIP]
> **How to Spot This Pattern in Unseen Problems:** Reach for **vertical scanning** when you are comparing a shared prefix across a list of strings and want to **fail fast** on the earliest mismatched column instead of building and trimming intermediate strings.

#### 3.2 The Naive Bottleneck & Redundant Computation
**Horizontal Scanning Bottleneck:**
Horizontal scanning compares word 0 with word 1 to find common prefix `P_1`, then compares `P_1` with word 2 to find `P_2`, and so on.
- **Worst-Case Flaw:** Suppose `strs` contains 1,000 strings of length 1,000 that all match (`"aaaaa...aaaa"`), but the very last string is `"baaaaa..."`.
- Horizontal scanning performs `999 x 1,000` (roughly `10^6`) character comparisons across the first 999 strings before reaching the final string and discovering that the global common prefix is `""`.
- Vertical scanning inspects column 0 across all strings. When it reaches the last string at index 999 on column 0, it discovers the mismatch immediately and terminates after just 1,000 operations—a **1,000x reduction in redundant computation**.

#### 3.3 Why This Works (The Core Idea)
Pick `strs[0]` as your reference word. If you walk through it one column `col` at a time from left to right, every character `c = strs[0][col]` must appear at index `col` in **every** other string `strs[row]`.

The moment you find any string `strs[row]` that either ends (`col == strs[row].Length`) or has a different character (`strs[row][col] != c`), you know for certain that no longer common prefix can exist. Slicing `strs[0]` from `0` up to `col` gives you the exact longest common prefix without any wasted comparisons on later columns. If you make it all the way through `strs[0]`, then `strs[0]` itself is the answer.

#### 3.4 How the Pointers Move (Visual & Region Breakdown)

| String | col 0 | col 1 | col 2 | col 3 | col 4 | col 5 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `strs[0]` | `'f'` | `'l'` | `'o'` | `'w'` | `'e'` | `'r'` |
| `strs[1]` | `'f'` | `'l'` | `'o'` | `'w'` | — | — |
| `strs[2]` | `'f'` | `'l'` | `'i'` | `'g'` | `'h'` | `'t'` |
| **Column Verdict** | ✅ Match | ✅ Match | ❌ Mismatch (`'o' != 'i'`) | *Skipped* | *Skipped* | *Skipped* |

```mermaid
flowchart TD
    Col["🔍 Pick col from strs["0"]"] --> Row["🔄 Check strs["row"][col] for row = 1..N-1"]
    Row --> Gate{"🛑 Out of bounds OR<br/>char != strs["0"][col]?"}
    Gate -->|"❌ Yes (Mismatch)"| Exit(["🎯 Return strs["0"][0..col]"])
    Gate -->|"✅ No (All Match)"| Next["➡️ Advance to col + 1"]
    Next --> Col

    style Col fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Row fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Gate fill:#fff8e1,stroke:#f57f17,color:#e65100
    style Exit fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style Next fill:#e1f5fe,stroke:#0288d1,color:#01579b
```

Think of `col` as sweeping horizontally across the reference word `strs[0]`, while `row` drops vertically down through strings `1 ... N - 1` at that fixed column.

#### 3.5 Step-by-Step Decision Rules
1. **Pick a column character:** For each `col` from `0` to `strs[0].Length - 1`, grab `targetChar = strs[0][col]`.
2. **Check every other string at `col`:** Loop `row` from `1` to `strs.Length - 1`. If `col == strs[row].Length` (the word ended) or `strs[row][col] != targetChar` (characters differ), return `strs[0].Substring(0, col)` immediately.
3. **Handle full match:** If the outer loop finishes with zero mismatches, return `strs[0]`.

#### 3.6 Concrete Step-by-Step State Trace
**Happy Path (`strs = ["flower", "flow", "flight"]`):** Reference is `"flower"`.

| Column `col` | `targetChar` | Word Checked | Word Char | Comparison | Result |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **0** | `'f'` | `strs[1]` (`"flow"`) | `'f'` | `'f' == 'f'` | Match |
| **0** | `'f'` | `strs[2]` (`"flight"`) | `'f'` | `'f' == 'f'` | Match (Column 0 passed) |
| **1** | `'l'` | `strs[1]` (`"flow"`) | `'l'` | `'l' == 'l'` | Match |
| **1** | `'l'` | `strs[2]` (`"flight"`) | `'l'` | `'l' == 'l'` | Match (Column 1 passed) |
| **2** | `'o'` | `strs[1]` (`"flow"`) | `'o'` | `'o' == 'o'` | Match |
| **2** | `'o'` | `strs[2]` (`"flight"`) | `'i'` | `'o' != 'i'` | **MISMATCH!** |

Terminate immediately at `col = 2` and return `strs[0].Substring(0, 2)` -> `"fl"`.

**Edge-Case Dry Runs:**
- **Empty String in Array (`strs = ["", "b"]`):** `strs[0]` has length `0`, so the outer `col` loop (`0 < 0`) exits immediately and returns `""`. Even if `strs = ["a", ""]`, at `col = 0` and `row = 1`, `col == strs[1].Length` (`0 == 0`) triggers immediately and returns `""`.
- **No Common Prefix (`strs = ["dog", "racecar", "car"]`):** At `col = 0`, `targetChar = 'd'`. Checking `row = 1` sees `'r' != 'd'`, so we return `strs[0].Substring(0, 0)` -> `""` on the very first comparison.

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Choosing the Right Approach
**Vertical Scanning** is your best default choice here. It matches Horizontal Scanning's `O(S)` worst-case time (where `S` is the sum of all characters), but shines in the best case (`O(N)` when column 0 mismatches) and avoids allocating intermediate substrings on every word.

#### 4.2 Walking Through the Algorithm
Start by guarding against a `null` or empty array (return `""`) and a single-element array (return `strs[0]`). Then loop `col` across `strs[0]`. Inside, loop `row` from `1` to `strs.Length - 1`; if any string is too short or mismatches at `col`, slice and return `strs[0]` up to `col`. If you finish all columns of `strs[0]`, return `strs[0]`.

#### 4.3 Alternative Approaches Analysis
- **Divide and Conquer:** `LCP(S_1 ... S_N) = LCP(LCP(S_1 ... S_N/2), LCP(S_N/2+1 ... S_N))`. Time `O(S)`, Space `O(M log N)`. Unnecessary recursion overhead.
- **Binary Search on Prefix Length:** Binary search on `L` in `[0, minLen]`. Checks if all strings share a prefix of length `L` in `O(N * L)`. Total time `O(S log M)`. Sub-optimal compared to vertical scanning.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Dimension | Approach 1: Vertical Scanning (Optimal) | Approach 2: Horizontal Scanning |
| :--- | :--- | :--- |
| **Time (Worst Case)** | `O(S)` where `S` is sum of all characters | `O(S)` |
| **Time (Best Case)** | `O(N)` (terminates on first column mismatch) | `O(S)` (if mismatch is at last word) |
| **Auxiliary Space** | `O(1)` strictly scalar | `O(1)` auxiliary |
| **Output Space** | `O(minLen)` (new returned prefix string) | `O(minLen)` (new returned prefix string) |
| **String Slicing Ops** | Exactly 1 substring operation at exit | Up to `N` substring allocations |
| **Cache Locality** | Strided across strings (pointer dereferencing) | Sequential per string pair |

---

### 5. Production Implementations (C# & Python)

#### C# (.NET 8/9)

```csharp
// ============================================================================
// HEADER ANCHOR BLOCK: Longest Common Prefix (#14)
// Core Pattern: Vertical Column Scanning with Instant Early Exit
// Target Complexity: O(S) Worst Case, O(N * minLen) Best Case, O(1) Auxiliary Space
// Key Invariant: All examined columns [0 .. col-1] match across all strings
// ============================================================================

public class Solution
{
    // ------------------------------------------------------------------------
    // Approach 1: Vertical Scanning (Production Optimal)
    // ------------------------------------------------------------------------
    public string LongestCommonPrefix(string[] strs)
    {
        // Guard against null and empty input collections
        if (strs == null || strs.Length == 0)
        {
            return string.Empty;
        }

        // Single-string shortcut: String is identically its own prefix
        if (strs.Length == 1)
        {
            return strs[0];
        }

        // Iterate vertically: Column by column across the reference string strs[0]
        for (int col = 0; col < strs[0].Length; col++)
        {
            char targetChar = strs[0][col];

            // Compare column character across all remaining strings
            for (int row = 1; row < strs.Length; row++)
            {
                // Invariant Gate:
                // 1. Current string is shorter than col (boundary reached)
                // 2. Character at current column mismatches targetChar
                if (col == strs[row].Length || strs[row][col] != targetChar)
                {
                    // Instant early exit: Substring [0 .. col - 1] is the longest common prefix
                    return strs[0].Substring(0, col);
                }
            }
        }

        // If no mismatch was encountered, the entire reference string is the prefix
        return strs[0];
    }
}

// ----------------------------------------------------------------------------
// Approach 2: Horizontal Scanning (Iterative Prefix Shrinking)
// ----------------------------------------------------------------------------
public class SolutionHorizontal
{
    public string LongestCommonPrefix(string[] strs)
    {
        if (strs == null || strs.Length == 0) return string.Empty;

        string prefix = strs[0];

        for (int i = 1; i < strs.Length; i++)
        {
            // Progressively trim prefix until strs[i] starts with prefix
            while (!strs[i].StartsWith(prefix))
            {
                prefix = prefix.Substring(0, prefix.Length - 1);
                if (string.IsNullOrEmpty(prefix))
                {
                    return string.Empty;
                }
            }
        }

        return prefix;
    }
}
```

#### Python (3.11+)

```python
class Solution:
    def longestCommonPrefix(self, strs: list[str]) -> str:
        """
        Finds the longest common prefix using Vertical Column Scanning.
        Time: O(S) worst case, O(N) best case | Auxiliary Space: O(1)
        """
        if not strs:
            return ""
        if len(strs) == 1:
            return strs[0]

        reference = strs[0]

        # Scan column by column across the reference string
        for col, target_char in enumerate(reference):
            for row in range(1, len(strs)):
                # Stop immediately if a string ends or has a mismatched character
                if col == len(strs[row]) or strs[row][col] != target_char:
                    return reference[:col]

        # All characters in the reference string matched across every word
        return reference
```

### 6. What to Say Out Loud (Interview Talk Track)
- **Clarify & Baseline:** *"Let me check edge cases first: can the array be empty, or contain empty strings? A horizontal scan would compare the prefix word by word, which can do redundant work if the mismatch only happens in the very last string."*
- **Pattern & Intuition:** *"Instead, I'll use vertical scanning: I'll treat `strs[0]` as my reference and check column `0`, then column `1`, across all strings at once. As soon as any string ends or disagrees on a character, I can return `strs[0][:col]` immediately."*
- **Complexity & Edge Cases:** *"In the worst case, we inspect `O(S)` total characters across all strings, but if column `0` mismatches right away, we exit in `O(N)`. Auxiliary space is `O(1)`, and output space is `O(minLen)` for the returned prefix string."*

---

## 26. String Compression (LeetCode #443)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | 🔥 High |
| **Pattern Tags** | `#two-pointers` `#in-place-compaction` `#run-length-encoding` `#reader-writer` |
| **LeetCode Link** | [String Compression](https://leetcode.com/problems/string-compression/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given an array of characters `chars`, compress it using the following algorithm: Begin with an empty string `s`. For each group of consecutive repeating characters in `chars`:
  - If the group's length is `1`, append the character to `s`.
  - Otherwise, append the character followed by the group's length.
  The compressed string `s` should not be returned separately, but instead, be stored in the input character array `chars`. Note that group lengths that are 10 or longer will be split into multiple characters in `chars`. You must write an algorithm that uses only O(1) extra space.
- **Key Constraints:**
  - `1 <= chars.Length <= 2000`
  - `chars[i]` is a lowercase English letter, uppercase English letter, digit, or symbol.
- **Senior Edge Cases to Defend:**
  - Groups of length 1 (e.g. `['a', 'b', 'c']`): Count is NOT appended; array remains `['a', 'b', 'c']`.
  - Multi-digit counts (e.g. 12 `'a'`s): Must serialize digits individually: `['a', '1', '2']`.
  - In-place overwrite safety: Scribe pointer `write` must NEVER overwrite an unread element at `read`.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Two-pointer Reader-Writer architecture: `read` scans consecutive runs, while `write` overwrites compressed characters and count digits in-place.
- **Sample 1:**
  - **Input:** `chars = ["a","a","b","b","c","c","c"]`
  - **Output:** Return `6`, with `chars[0..5] = ["a","2","b","2","c","3"]`.
- **Sample 2:**
  - **Input:** `chars = ["a","b","b","b","b","b","b","b","b","b","b","b","b"]` (one 'a', twelve 'b's)
  - **Output:** Return `4`, with `chars[0..3] = ["a","b","1","2"]`.

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine a magnetic tape head mechanism with two independently moving heads on the same tape: a **Reader Head** and a **Writer Head**.
- The Reader Head races forward to measure the length of each contiguous block of identical symbols.
- The Writer Head follows behind, stamping down the symbol and its count digits onto the tape.
- Because a block of `L` identical characters is always compressed into `<= L` slots, the tape behind the Reader Head always has enough slack for the Writer Head. The Writer Head never overtakes the Reader Head, guaranteeing zero data corruption.

> [!TIP]
> **How to Spot This Pattern in Unseen Problems:** Reach for a **reader-writer (fast-slow) pointer pair** whenever you need to **compact, deduplicate, or encode an array in-place** with `O(1)` extra space, and each processed group writes out **at most as many elements as it consumed**.

#### 3.2 The Naive Bottleneck & Redundant Computation
A naive approach allocates a `StringBuilder`, appends characters and counts, and copies them back into `chars`. That uses `O(N)` heap memory and violates the explicit `O(1)` space constraint of the problem specification.

#### 3.3 Why This Works (The Core Idea)
The only thing that could go wrong when writing in-place is overwriting an unread character before `read` gets to it. Fortunately, that can **never** happen here because `write <= read` always holds.

Let's check why for any run of `L >= 1` identical characters:
- If `L = 1`, we only write the character itself: `1` slot used (out of `1` read).
- If `L` is between `2` and `9`, we write the character plus 1 digit: `2` slots used (out of at least `2` read).
- If `L` is between `10` and `99`, we write the character plus 2 digits: `3` slots used (out of at least `10` read).
- In general, for `L >= 2`, we need `1 + digit_count(L)` slots, which is always `<= L`.

Since every group uses at most as many write slots as it had input characters, `write` can never overtake `read`, and your unread input stays completely safe.

#### 3.4 How the Pointers Move (Visual & Region Breakdown)

Because compressed output is always at most as long as the raw run it replaces (`write <= read`), the array stays safely partitioned into three non-overlapping zones:

| Slice Range | Zone | Safety Status |
| :--- | :--- | :--- |
| `[0 ... write - 1]` | Finalized Compressed Output | Written and locked |
| `[write ... read - 1]` | Dead Slack Area | Already read; safe to overwrite |
| `[read ... N - 1]` | Unread Pending Input | Untouched; `write` never reaches here |

```mermaid
flowchart LR
    Read["🔍 Scan Run at read<br/>Count consecutive chars"] --> WriteChar["✍️ Write chars["write++"] = char"]
    WriteChar --> Check{"🔢 count &gt; 1?"}
    Check -->|"✅ Yes"| WriteDigits["🔢 Write count digits<br/>into chars["write++"]"]
    Check -->|"❌ No (count == 1)"| Next["➡️ Next run if read &lt; N"]
    WriteDigits --> Next

    style Read fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style WriteChar fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Check fill:#fff8e1,stroke:#f57f17,color:#e65100
    style WriteDigits fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Next fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
```

You can think of `read` as the explorer finding where each identical run ends, and `write` as the scribe trailing safely behind it to record the compressed result.

#### 3.5 Step-by-Step Decision Rules
1. **Start a new group:** Save `currentChar = chars[read]` and record `groupStart = read`.
2. **Measure the run:** Advance `read` while `read < N && chars[read] == currentChar`, then compute `count = read - groupStart`.
3. **Write the character:** Store `chars[write++] = currentChar`.
4. **Write the count if needed:** Only if `count > 1`, serialize each digit of `count` from most-significant to least-significant into `chars[write++]`.
5. **Return the new length:** Once `read == N`, return `write`.

#### 3.6 Concrete Step-by-Step State Trace
**Happy Path (`chars = ["a","a","b","b","c","c","c"]`, `N = 7`):**

| Run | `currentChar` | `read` Start | `read` End | `count` | Written to `chars[write]` | `write` Position | Slack (`read - write`) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | `'a'` | 0 | 2 | 2 | `'a'`, `'2'` | 0 -> 1 -> 2 | 2 - 2 = 0 |
| **2** | `'b'` | 2 | 4 | 2 | `'b'`, `'2'` | 2 -> 3 -> 4 | 4 - 4 = 0 |
| **3** | `'c'` | 4 | 7 | 3 | `'c'`, `'3'` | 4 -> 5 -> 6 | 7 - 6 = 1 |

Final `write` = `6`. Array prefix `chars[0..5]` = `["a","2","b","2","c","3"]`.

**Edge-Case Dry Runs:**
- **Multi-Digit Count (`chars = ["a", "b", "b", ..., "b"]` with 12 `'b'`s, `N = 13`):**
  - Run 1 (`'a'`): `read` goes `0 -> 1`, `count = 1`. Write `'a'` at `write = 0` -> `write = 1` (no digit written since `count == 1`).
  - Run 2 (`'b'`): `read` goes `1 -> 13`, `count = 12`. Write `'b'` at `1`, `'1'` at `2`, `'2'` at `3` -> `write = 4`.
  - Returns `4`, with `chars[0..3] = ["a", "b", "1", "2"]`.
- **All Single-Character Runs (`chars = ["a", "b", "c"]`):** Each run has `count = 1`, so only the character itself is written (`write` advances in lockstep with `read` at `0 -> 1 -> 2 -> 3`), returning `3` with `chars` unchanged.

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Choosing the Right Approach
The **in-place Reader-Writer compaction** is the only approach that meets the `O(1)` extra space requirement in a single `O(N)` pass. When converting `count` to characters in C#, using a tiny stack-allocated `Span<char>` (`stackalloc char[10]`) avoids even the small heap allocation of `count.ToString()`, giving you true zero-allocation performance.

#### 4.2 Walking Through the Algorithm
Initialize `write = 0` and `read = 0`. While `read < chars.Length`, grab `currentChar = chars[read]` and advance `read` across the whole contiguous run to find `count`. Write `currentChar` at `chars[write++]`, and if `count > 1`, write its digits one by one into `chars[write++]`. When `read` reaches the end, return `write`.

#### 4.3 Alternative Approaches Analysis
- **Stack-Based Digit Formatting:**
  To write multi-digit counts without `ToString()`, extract digits via `% 10` into a small stack buffer (`stackalloc char[10]`), reverse them, and copy to `chars`. This completely avoids string instantiation.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Dimension | Approach 1: In-Place Compaction (Zero-Alloc) | Approach 2: StringBuilder Intermediate |
| :--- | :--- | :--- |
| **Time Complexity** | `O(N)` strictly linear | `O(N)` |
| **Auxiliary Space** | `O(1)` (stack buffer `<= 10` chars) | `O(N)` heap memory |
| **Output Space** | `O(1)` (modifies `chars` in-place, returns `int`) | `O(1)` (copies back to `chars`) |
| **GC Pressure** | Zero garbage generated | High heap allocations |
| **Cache Locality** | Optimal single-pass cache-line reuse | Multiple buffer copies |
| **Streaming Suitability** | Yes (can stream blocks in real-time) | No (must buffer entire output) |

---

### 5. Production Implementations (C# & Python)

#### C# (.NET 8/9)

```csharp
// ============================================================================
// HEADER ANCHOR BLOCK: String Compression (#443)
// Core Pattern: Two-Pointer Reader-Writer In-Place Compaction
// Target Complexity: O(N) Time, O(1) Auxiliary Space
// Key Invariant: write <= read at all times (preventing premature overwrite)
// ============================================================================

public class Solution
{
    public int Compress(char[] chars)
    {
        // --------------------------------------------------------------------
        // Defensive Guard: Validate input existence
        // --------------------------------------------------------------------
        if (chars == null || chars.Length == 0)
        {
            return 0;
        }

        int write = 0; // Scribe pointer: writes compressed output
        int read = 0;  // Explorer pointer: scans consecutive runs

        // --------------------------------------------------------------------
        // Main Exploration Loop: Process contiguous character runs
        // --------------------------------------------------------------------
        while (read < chars.Length)
        {
            char currentChar = chars[read];
            int groupStart = read;

            // Invariant: Scan forward until a different character or end of array is reached
            while (read < chars.Length && chars[read] == currentChar)
            {
                read++;
            }

            int count = read - groupStart;

            // Always write the character header
            chars[write++] = currentChar;

            // ----------------------------------------------------------------
            // Invariant: If count > 1, serialize count digits in-place
            // Use stackalloc buffer to achieve STRICT ZERO HEAP ALLOCATION
            // ----------------------------------------------------------------
            if (count > 1)
            {
                // Temporary buffer for integer serialization (max 10 digits for 32-bit int)
                Span<char> digitsBuffer = stackalloc char[10];
                int digitCount = 0;

                // Extract digits in reverse order (least significant first)
                int temp = count;
                while (temp > 0)
                {
                    digitsBuffer[digitCount++] = (char)('0' + (temp % 10));
                    temp /= 10;
                }

                // Write digits in correct most-significant-first order
                for (int d = digitCount - 1; d >= 0; d--)
                {
                    chars[write++] = digitsBuffer[d];
                }
            }
        }

        // Return the new logical length of the compressed array
        return write;
    }
}
```

#### Python (3.11+)

```python
class Solution:
    def compress(self, chars: list[str]) -> int:
        """
        Compresses consecutive repeating characters in-place using Reader-Writer pointers.
        Time: O(N) | Auxiliary Space: O(1)
        """
        if not chars:
            return 0

        write = 0
        read = 0
        n = len(chars)

        while read < n:
            current_char = chars[read]
            group_start = read

            # Advance read pointer across the entire contiguous run
            while read < n and chars[read] == current_char:
                read += 1

            count = read - group_start

            # Write the character itself; safe because write <= read always holds
            chars[write] = current_char
            write += 1

            # Only write digit characters when the run length is greater than 1
            if count > 1:
                for digit in str(count):
                    chars[write] = digit
                    write += 1

        return write
```

### 6. What to Say Out Loud (Interview Talk Track)
- **Clarify & Baseline:** *"To confirm, we're compressing consecutive runs in-place and must stay within `O(1)` extra space. A naive approach would build a new string with a `StringBuilder` in `O(N)` space and copy it back, which isn't allowed."*
- **Pattern & Intuition:** *"I'll use a reader-writer two-pointer pattern. `read` scans forward to measure each identical run, and `write` stamps the character and its count digits behind it. Because a compressed run is always at most as long as the raw run (`write <= read`), `write` can never overwrite unread characters."*
- **Complexity & Edge Cases:** *"This runs in `O(N)` time, `O(1)` auxiliary space—especially if we format digits into a `stackalloc` buffer in C#—and `O(1)` output space. I'll make sure we skip writing `'1'` for single-character runs and split multi-digit counts like `12` into `'1'`, `'2'`."*

---

## 27. Longest Palindromic Substring (LeetCode #5)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#expand-around-center` `#2d-dp` `#palindrome` `#string` |
| **LeetCode Link** | [Longest Palindromic Substring](https://leetcode.com/problems/longest-palindromic-substring/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given a string `s`, return the longest palindromic substring in `s`.
- **Key Constraints:**
  - `1 <= s.Length <= 1000`
  - `s` consists of only digits and English letters.
- **Senior Edge Cases to Defend:**
  - `s.Length == 1`: Entire string is a palindrome; return `s`.
  - All identical characters (e.g. `"aaaa"`): Expands to full string length.
  - Even length palindromes (e.g. `"cbbd"` => `"bb"`): Must correctly test centers between adjacent characters.
  - Multiple palindromes of same max length: Any one valid maximal palindrome is acceptable per LeetCode specification.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Expand symmetrically outward from all 2N - 1 potential symmetry centers (both single-character and between-character pairs) in O(1) auxiliary space.
- **Sample 1:**
  - **Input:** `s = "babad"` => `"bab"` (or `"aba"`)
- **Sample 2:**
  - **Input:** `s = "cbbd"` => `"bb"`

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine dropping a pebble into a calm pond. Concentric ripples radiate outward from the impact point. A palindromic substring possesses bilateral symmetry radiating from a central axis:
- If the palindrome length is odd (e.g. `"aba"`), the axis is a single character (`'b'`).
- If the palindrome length is even (e.g. `"abba"`), the axis is the empty boundary between two adjacent identical characters (`'b' | 'b'`).
Across a string of length `N`, there are exactly `N` single-character centers and `N - 1` between-character centers, giving **2N - 1 total candidate centers**. By expanding outward from each center like concentric ripples, we identify all maximal palindromes.

> [!TIP]
> **How to Spot This Pattern in Unseen Problems:** Reach for **expand-around-center** whenever a problem asks about **palindromic substrings** (longest, shortest, or total count) and you want `O(1)` extra space instead of an `O(N^2)` DP table. Always test both `(i, i)` for odd lengths and `(i, i + 1)` for even lengths.

#### 3.2 The Naive Bottleneck & Redundant Computation
A brute-force scan tests every substring `s[i..j]` (`0 <= i <= j < N`):
- Substring count: `(N * (N + 1)) / 2 = O(N^2)`.
- Palindrome validation per substring: `O(N)`.
- Total Time: `O(N^3)`.
- For `N = 1000`, `N^3 = 10^9` operations, which causes a Time Limit Exceeded (TLE). Testing `"abacaba"` from scratch repeats the work already done when testing `"bacab"` and `"aca"`.

#### 3.3 Why This Works (The Core Idea)
A substring `s[L ... R]` is a palindrome if and only if its inner slice `s[L + 1 ... R - 1]` is already a palindrome and `s[L] == s[R]`. Instead of checking substrings from the outside in, you flip the direction and grow outward from each center.

As you expand `left--` and `right++`, the very first time `s[left] != s[right]` (or a pointer steps out of bounds), you can stop immediately—no wider substring around that center can ever be a palindrome. When the loop stops, the last valid palindrome sits cleanly inside `[left + 1 ... right - 1]`, so its length is `(right - 1) - (left + 1) + 1 = right - left - 1`.

#### 3.4 How the Pointers Move (Visual & Region Breakdown)

For any symmetry center, `left` and `right` expand outward until they hit a string boundary or a character mismatch. The last valid palindrome sits strictly inside `[left + 1 ... right - 1]`.

```mermaid
flowchart LR
    Center["🎯 Center i"] --> Odd["🔍 Odd: Expand(i, i)"]
    Center --> Even["🔍 Even: Expand(i, i + 1)"]
    Odd --> Loop{"✅ In bounds &<br/>s["left"] == s["right"]?"}
    Even --> Loop
    Loop -->|"Yes"| Step["👈 left--, 👉 right++"]
    Step --> Loop
    Loop -->|"🛑 No"| Update["📏 len = right - left - 1<br/>Update bestStart & maxLen"]

    style Center fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Odd fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Even fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Loop fill:#fff8e1,stroke:#f57f17,color:#e65100
    style Step fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Update fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
```

Here, `left` and `right` walk outward from the chosen center, while `start` and `maxLen` remember the longest valid slice `[left + 1 ... right - 1]` you have seen across all `2N - 1` centers.

#### 3.5 Step-by-Step Decision Rules
1. **Sweep every index `i` from `0` to `N - 1`:** Each index gives you two centers to test.
2. **Test the odd center `Expand(i, i)`:** Grow outward while `left >= 0`, `right < N`, and `s[left] == s[right]`.
3. **Test the even center `Expand(i, i + 1)`:** Grow outward using the same loop for even-length palindromes.
4. **Update your best window:** After either expansion stops, compute `length = right - left - 1`. If `length > maxLen`, update `maxLen = length` and `bestStart = left + 1`.

#### 3.6 Concrete Step-by-Step State Trace
Input: `s = "babad"`.

| Center i | Type | Initial (L, R) | Expansion Steps (s[L] == s[R]) | Loop Termination (L, R) | Length (R - L - 1) | Substring | maxLen |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **0** | Odd | (0, 0) | `'b' == 'b'` | (-1, 1) | 1 - (-1) - 1 = 1 | `"b"` | 1 |
| **0** | Even | (0, 1) | `'b' != 'a'` | (0, 1) | 1 - 0 - 1 = 0 | — | 1 |
| **1** | Odd | (1, 1) | `'a'=='a'`, then `'b'=='b'` | (-1, 3) | 3 - (-1) - 1 = 3 | **`"bab"`** | **3** |
| **1** | Even | (1, 2) | `'a' != 'b'` | (1, 2) | 0 | — | 3 |
| **2** | Odd | (2, 2) | `'b'=='b'`, then `'a'=='a'` | (0, 4) | 4 - 0 - 1 = 3 | `"aba"` | 3 |
| **2** | Even | (2, 3) | `'b' != 'a'` | (2, 3) | 0 | — | 3 |
| **3** | Odd | (3, 3) | `'a' == 'a'` | (2, 4) | 1 | `"a"` | 3 |
| **4** | Odd | (4, 4) | `'d' == 'd'` | (3, 5) | 1 | `"d"` | 3 |

Final Result: `"bab"` (or `"aba"`), length `3`.

**Edge-Case Dry Runs:**
- **Even-Length Palindrome (`s = "cbbd"`):**
  - `i = 0`: Odd `(0, 0)` -> `"c"` (`maxLen = 1`). Even `(0, 1)` -> `'c' != 'b'` (len `0`).
  - `i = 1`: Odd `(1, 1)` -> `"b"` (len `1`). Even `(1, 2)` -> `s[1] == s[2]` (`'b' == 'b'`), expands to `(0, 3)` where `'c' != 'd'`. Length `3 - 0 - 1 = 2`, `bestStart = 1` -> **`"bb"`** (`maxLen = 2`).
  - Remaining centers yield length `<= 1`. Returns `"bb"`.
- **Single Character (`s = "a"`):** Guard clause `s.Length <= 1` returns `"a"` immediately.
- **No Multi-Char Match (`s = "ac"`):** Odd `(0, 0)` sets `maxLen = 1, bestStart = 0` (`"a"`). Even `(0, 1)` fails (`'a' != 'c'`). Odd `(1, 1)` gives length `1` (not `> 1`). Returns `"a"`.

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Choosing the Right Approach
**Expand Around Center** is the production standard in an interview. It runs in `O(N^2)` worst-case time with `O(1)` auxiliary space and stays completely in L1 cache. While 2D DP also runs in `O(N^2)` time, it allocates an `O(N^2)` boolean matrix (about 1 MB for `N = 1000`). Manacher's algorithm reaches `O(N)` time, but its index-mirroring logic is error-prone under 45-minute interview pressure and unnecessary when `N <= 1000`.

#### 4.2 Walking Through the Algorithm
Return `s` immediately if `s` is `null` or has length `<= 1`. Otherwise, initialize `start = 0` and `maxLen = 0`. Loop `i` from `0` to `s.Length - 1`, calling `Expand(s, i, i)` for odd centers and `Expand(s, i, i + 1)` for even centers. Each call expands while characters match and updates `start` and `maxLen` if `right - left - 1 > maxLen`. At the end, slice and return `s.Substring(start, maxLen)` once.

#### 4.3 Alternative Approaches Analysis
- **Dynamic Programming Table Formulation:**
  Base cases: substrings of length 1 are true; substrings of length 2 are true if s[i] == s[i+1]. For lengths 3 ... N: dp[i, j] = dp[i+1, j-1] AND (s[i] == s[j]). Space complexity O(N^2) is significantly worse than O(1).

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Dimension | Approach 1: Expand Around Center (Optimal) | Approach 2: 2D Dynamic Programming | Approach 3: Manacher's Algorithm |
| :--- | :--- | :--- | :--- |
| **Time Complexity** | `O(N^2)` worst-case | `O(N^2)` deterministic | `O(N)` linear |
| **Auxiliary Space** | `O(1)` strictly scalar | `O(N^2)` boolean matrix | `O(N)` radius array |
| **Output Space** | `O(N)` (new returned substring, up to length `N`) | `O(N)` (new returned substring) | `O(N)` (new returned substring) |
| **Implementation Complexity** | Low (20 lines, intuitive) | Medium (table construction) | High (virtual delimiter insertion) |
| **Cache Overhead** | Near-zero (local L1 access) | High (strided matrix indexing) | Low |
| **Interview Defensibility** | Highest | Good theoretical value | Overkill for N <= 1000 |

---

### 5. Production Implementations (C# & Python)

#### C# (.NET 8/9)

```csharp
// ============================================================================
// HEADER ANCHOR BLOCK: Longest Palindromic Substring (#5)
// Core Pattern: Expand Around Center (2N - 1 Symmetry Axes)
// Target Complexity: O(N^2) Worst-Case Time, O(1) Auxiliary Space
// Key Invariant: Expansion stops immediately upon first character mismatch
// ============================================================================

public class Solution
{
    // ------------------------------------------------------------------------
    // Approach 1: Expand Around Center (Production Optimal)
    // ------------------------------------------------------------------------
    public string LongestPalindrome(string s)
    {
        // Guard against null and trivial single-character strings
        if (string.IsNullOrEmpty(s) || s.Length <= 1)
        {
            return s ?? string.Empty;
        }

        int start = 0;
        int maxLen = 0;

        // Traverse all 2N - 1 candidate symmetry axes
        for (int i = 0; i < s.Length; i++)
        {
            // Case 1: Odd length palindrome (centered at single character i)
            Expand(s, i, i, ref start, ref maxLen);

            // Case 2: Even length palindrome (centered between i and i + 1)
            Expand(s, i, i + 1, ref start, ref maxLen);
        }

        // Substring extraction occurs exactly once at method return
        return s.Substring(start, maxLen);
    }

    private static void Expand(string s, int left, int right, ref int bestStart, ref int maxLen)
    {
        // Invariant: Symmetrically expand outward as long as characters match
        while (left >= 0 && right < s.Length && s[left] == s[right])
        {
            left--;
            right++;
        }

        // Mathematical length derivation:
        // Valid palindrome boundaries are [left + 1 .. right - 1]
        // Length = (right - 1) - (left + 1) + 1 = right - left - 1
        int length = right - left - 1;

        if (length > maxLen)
        {
            maxLen = length;
            bestStart = left + 1;
        }
    }
}

// ----------------------------------------------------------------------------
// Approach 2: 2D Dynamic Programming Table (O(N^2) Time, O(N^2) Space)
// ----------------------------------------------------------------------------
public class Solution2DDP
{
    public string LongestPalindrome(string s)
    {
        if (string.IsNullOrEmpty(s) || s.Length <= 1) return s ?? string.Empty;

        int n = s.Length;
        bool[,] dp = new bool[n, n];
        int start = 0;
        int maxLen = 1;

        // Base Case 1: Single characters are palindromes
        for (int i = 0; i < n; i++) dp[i, i] = true;

        // Base Case 2: Substrings of length 2
        for (int i = 0; i < n - 1; i++)
        {
            if (s[i] == s[i + 1])
            {
                dp[i, i + 1] = true;
                start = i;
                maxLen = 2;
            }
        }

        // Inductive Step: Substrings of length 3 to n
        for (int len = 3; len <= n; len++)
        {
            for (int i = 0; i <= n - len; i++)
            {
                int j = i + len - 1;

                // Substring s[i..j] is palindrome if outer chars match AND inner slice is palindrome
                if (s[i] == s[j] && dp[i + 1, j - 1])
                {
                    dp[i, j] = true;
                    start = i;
                    maxLen = len;
                }
            }
        }

        return s.Substring(start, maxLen);
    }
}
```

#### Python (3.11+)

```python
class Solution:
    def longestPalindrome(self, s: str) -> str:
        """
        Finds the longest palindromic substring by expanding around all 2N - 1 centers.
        Time: O(N^2) | Auxiliary Space: O(1)
        """
        if len(s) <= 1:
            return s

        best_start = 0
        max_len = 0

        def expand(left: int, right: int) -> None:
            nonlocal best_start, max_len
            # Expand outward while boundaries are valid and characters mirror each other
            while left >= 0 and right < len(s) and s[left] == s[right]:
                left -= 1
                right += 1

            # After the loop exits, the valid palindrome is s[left + 1 : right]
            length = right - left - 1
            if length > max_len:
                max_len = length
                best_start = left + 1

        for i in range(len(s)):
            expand(i, i)      # Odd-length palindromes
            expand(i, i + 1)  # Even-length palindromes

        return s[best_start : best_start + max_len]
```

### 6. What to Say Out Loud (Interview Talk Track)
- **Clarify & Baseline:** *"Just to confirm, if there are multiple palindromes of the same maximum length, any valid one is fine, right? A brute-force approach checks all `O(N^2)` substrings in `O(N)` each for `O(N^3)` total time, which will time out at `N = 1000`."*
- **Pattern & Intuition:** *"Instead, I'll expand outward from every possible symmetry center. There are `N` single-character centers for odd palindromes and `N - 1` between-character centers for even palindromes—`2N - 1` in total. As soon as `s[left] != s[right]`, we stop expanding that center and record `right - left - 1`."*
- **Complexity & Edge Cases:** *"That drops the time to `O(N^2)` and keeps auxiliary space at `O(1)`, with `O(N)` output space for the final sliced substring. We only slice once at the very end, and handle single-character or even-length strings like `"cbbd"` naturally."*

---

## 28. Palindromic Substrings (LeetCode #647)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | 🔥 High |
| **Pattern Tags** | `#expand-around-center` `#palindrome-counting` `#dp` |
| **LeetCode Link** | [Palindromic Substrings](https://leetcode.com/problems/palindromic-substrings/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given a string `s`, return the number of palindromic substrings in it. A substring is a contiguous sequence of characters within the string. A string is a palindrome when it reads the same backward as forward.
- **Key Constraints:**
  - `1 <= s.Length <= 1000`
  - `s` consists of lowercase English letters.
- **Senior Edge Cases to Defend:**
  - Single character string (e.g. `s = "a"`): Returns `1`.
  - All identical characters (e.g. `s = "aaa"`): Total substrings is (N(N+1)) / (2) = (3 x 4) / (2) = 6. All are palindromes; must count every one.
  - No multi-character palindromes (e.g. `s = "abc"`): Every single character is an odd palindrome of length 1; returns `3`.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Count total palindromic substrings by accumulating the number of valid expansion steps across all 2N - 1 symmetry centers in O(1) auxiliary space.
- **Sample 1:**
  - **Input:** `s = "abc"` => `3` (`"a"`, `"b"`, `"c"`)
- **Sample 2:**
  - **Input:** `s = "aaa"` => `6` (`"a"`, `"a"`, `"a"`, `"aa"`, `"aa"`, `"aaa"`)

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Picture concentric rings radiating from a symmetry pole. Each time you stand at a center and step one character outward to the left and one character to the right, and discover that s[left] == s[right], you have discovered **exactly one brand-new, unique palindromic substring**. 
For example, if you stand at center `'b'` in `"abcba"`:
- Step 0: `"b"` is a valid palindrome (+1).
- Step 1: s[left] == s[right] ('c' == 'c') => `"cbc"` is a valid palindrome (+1).
- Step 2: s[left] == s[right] ('a' == 'a') => `"abcba"` is a valid palindrome (+1).
Because every step outwards from any of the `2N - 1` centers produces a uniquely bounded substring `[left, right]`, no duplicate counting can ever occur.

> [!TIP]
> **How to Spot This Pattern in Unseen Problems:** Whenever you need to **count all palindromic substrings** (rather than just finding the longest one), you can reuse the exact same `2N - 1` expand-around-center loop—just increment a counter on every valid `s[left] == s[right]` step instead of tracking `maxLen`.

#### 3.2 The Naive Bottleneck & Redundant Computation
A brute-force scan enumerates all `(N * (N + 1)) / 2` substrings and checks each for palindrome symmetry:
- Substring generation: `O(N^2)`.
- Verification: `O(N)`.
- Total Time: `O(N^3)`.
- For `N = 1000`, `10^9` operations cause a TLE. Checking `s[i..j]` from scratch ignores that if `s[i+1..j-1]` is not a palindrome, `s[i..j]` cannot possibly be one either.

#### 3.3 Why This Works (The Core Idea)
Every palindromic substring has exactly one symmetry center: an odd-length palindrome is centered on a character `i`, and an even-length palindrome is centered between `i` and `i + 1`. That means the `2N - 1` centers partition **all** palindromic substrings in `s` with zero overlap.

Each time you step outward from a center and find `s[left] == s[right]`, you have confirmed one unique `(left, right)` pair—so you simply add `1` to your count and keep expanding. As soon as `s[left] != s[right]` or you hit a string boundary, you stop expanding that center and move to the next one. No hash set or 2D DP table is needed to avoid duplicates.

#### 3.4 How the Pointers Move (Visual & Region Breakdown)

At each index `i`, we launch two outward expansions—one for odd-length palindromes `(i, i)` and one for even-length palindromes `(i, i + 1)`—tallying `1` for every matching layer before stopping on the first mismatch:

```mermaid
flowchart LR
    Center["🎯 Center i"] --> Odd["🔍 Odd: (i, i)"]
    Center --> Even["🔍 Even: (i, i + 1)"]
    Odd --> Gate{"✅ In bounds &<br/>s["left"] == s["right"]?"}
    Even --> Gate
    Gate -->|"Yes"| Count["➕ count++<br/>👈 left--, 👉 right++"]
    Count --> Gate
    Gate -->|"🛑 No"| Return["🎯 Return count"]

    style Center fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Odd fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Even fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Gate fill:#fff8e1,stroke:#f57f17,color:#e65100
    style Count fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Return fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
```

Here, `i` sweeps every candidate center from `0` to `N - 1`, and `CountAroundCenter(left, right)` counts how many valid concentric layers exist around that specific axis.

#### 3.5 Step-by-Step Decision Rules
1. **Sweep every index `i` from `0` to `N - 1`:** Each index represents one odd center and one even center.
2. **Accumulate both center counts:** Add `CountAroundCenter(s, i, i)` and `CountAroundCenter(s, i, i + 1)` to `totalCount`.
3. **Count valid layers:** Inside `CountAroundCenter`, while `left >= 0`, `right < N`, and `s[left] == s[right]`, increment `count`, then step `left--` and `right++`.
4. **Return the total:** Once all `2N - 1` centers are processed, return `totalCount`.

#### 3.6 Concrete Step-by-Step State Trace
**Happy Path (`s = "aaa"`, `N = 3`):**

| Center `i` | Type | Initial `(L, R)` | Expansion Steps | Palindromes Found | Cumulative Total |
| :---: | :---: | :---: | :--- | :--- | :---: |
| **0** | Odd (0, 0) | (0, 0) | `s[0]=='a'` -> (0,0) valid | `"a"` | 1 |
| **0** | Even (0, 1) | (0, 1) | `s[0]==s[1]=='a'` -> (0,1) valid | `"aa"` (indices 0..1) | 2 |
| **1** | Odd (1, 1) | (1, 1) | `s[1]=='a'` (+1), `s[0]==s[2]=='a'` (+1) | `"a"`, `"aaa"` | 4 |
| **1** | Even (1, 2) | (1, 2) | `s[1]==s[2]=='a'` -> (1,2) valid | `"aa"` (indices 1..2) | 5 |
| **2** | Odd (2, 2) | (2, 2) | `s[2]=='a'` -> (2,2) valid | `"a"` | **6** |
| **2** | Even (2, 3) | (2, 3) | `right = 3 >= N` -> Invalid | — | **6** |

Total Palindromes: `6`.

**Edge-Case Dry Runs:**
- **No Multi-Character Palindromes (`s = "abc"`):**
  - `i = 0`: Odd `(0, 0)` counts `"a"` (`+1`); Even `(0, 1)` stops immediately (`'a' != 'b'`).
  - `i = 1`: Odd `(1, 1)` counts `"b"` (`+1`), then `'a' != 'c'` stops; Even `(1, 2)` stops (`'b' != 'c'`).
  - `i = 2`: Odd `(2, 2)` counts `"c"` (`+1`); Even `(2, 3)` is out of bounds.
  - Returns `3`.
- **Single Character (`s = "a"`):** Odd `(0, 0)` counts `"a"` (`+1`), Even `(0, 1)` is out of bounds (`0`). Returns `1`.

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Choosing the Right Approach
**Expand Around Center** is the cleanest and most memory-efficient choice here: `O(N^2)` time with `O(1)` auxiliary space and zero heap allocations. While 2D DP also achieves `O(N^2)` time by incrementing a counter for every `true` cell in `dp[i, j]`, it wastes `O(N^2)` memory on a boolean matrix that you don't actually need.

#### 4.2 Walking Through the Algorithm
Guard against a `null` or empty string (return `0`). Initialize `totalPalindromes = 0`, then loop `i` from `0` to `s.Length - 1`. At each index, add `CountAroundCenter(s, i, i)` and `CountAroundCenter(s, i, i + 1)` to `totalPalindromes`. Finally, return `totalPalindromes`.

#### 4.3 Alternative Approaches Analysis
- **Manacher's Algorithm Extension:** Palindromic radii array from Manacher's algorithm can count palindromes in `O(N)` time: for each position, the count of palindromes centered there is `ceil(radius / 2)`. While asymptotically optimal (`O(N)`), the Expand Around Center approach (`O(N^2)`) runs in under 3 ms on `N <= 1000` and is significantly less error-prone.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Dimension | Approach 1: Expand Around Center (Optimal) | Approach 2: 2D Dynamic Programming |
| :--- | :--- | :--- |
| **Time Complexity** | `O(N^2)` worst-case | `O(N^2)` |
| **Auxiliary Space** | `O(1)` strictly scalar | `O(N^2)` boolean matrix |
| **Output Space** | `O(1)` (returns a single integer count) | `O(1)` (returns a single integer count) |
| **Allocation Footprint** | Zero heap memory | Allocates `10^6` booleans for `N = 1000` |
| **Early Termination** | Stops expansion on first mismatch | Evaluates full length DP transitions |
| **Cache Locality** | Sequential inward/outward expansion | Strided 2D matrix traversal |

---

### 5. Production Implementations (C# & Python)

#### C# (.NET 8/9)

```csharp
// ============================================================================
// HEADER ANCHOR BLOCK: Palindromic Substrings (#647)
// Core Pattern: Symmetry Center Expansion & Palindrome Layer Counting
// Target Complexity: O(N^2) Time, O(1) Auxiliary Space
// Key Invariant: Each valid expansion step corresponds to exactly one unique palindrome
// ============================================================================

public class Solution
{
    public int CountSubstrings(string s)
    {
        // --------------------------------------------------------------------
        // Defensive Guard: Handle null and empty inputs
        // --------------------------------------------------------------------
        if (string.IsNullOrEmpty(s))
        {
            return 0;
        }

        int totalPalindromes = 0;

        // --------------------------------------------------------------------
        // Sweep all 2N - 1 candidate symmetry axes
        // --------------------------------------------------------------------
        for (int i = 0; i < s.Length; i++)
        {
            // Case 1: Odd-length palindromes (single-character axis at index i)
            totalPalindromes += CountAroundCenter(s, i, i);

            // Case 2: Even-length palindromes (between-character axis at i and i + 1)
            totalPalindromes += CountAroundCenter(s, i, i + 1);
        }

        return totalPalindromes;
    }

    private static int CountAroundCenter(string s, int left, int right)
    {
        int count = 0;

        // Invariant:
        // While left and right boundaries are within string bounds and characters match,
        // we have confirmed exactly ONE new palindromic substring enclosing the center.
        while (left >= 0 && right < s.Length && s[left] == s[right])
        {
            count++;

            // Expand outward to test next concentric symmetry layer
            left--;
            right++;
        }

        return count;
    }
}
```

#### Python (3.11+)

```python
class Solution:
    def countSubstrings(self, s: str) -> int:
        """
        Counts all palindromic substrings by expanding around all 2N - 1 centers.
        Time: O(N^2) | Auxiliary Space: O(1)
        """
        if not s:
            return 0

        def count_around_center(left: int, right: int) -> int:
            count = 0
            # Each valid symmetric expansion confirms one unique palindromic substring
            while left >= 0 and right < len(s) and s[left] == s[right]:
                count += 1
                left -= 1
                right += 1
            return count

        total_palindromes = 0
        for i in range(len(s)):
            total_palindromes += count_around_center(i, i)      # Odd-length centers
            total_palindromes += count_around_center(i, i + 1)  # Even-length centers

        return total_palindromes
```

### 6. What to Say Out Loud (Interview Talk Track)
- **Clarify & Baseline:** *"To confirm, duplicate substrings at different positions like `"a"` and `"a"` in `"aaa"` count separately, right? A brute-force solution checks all `O(N^2)` substrings in `O(N)` each for `O(N^3)` time, which won't scale to `N = 1000`."*
- **Pattern & Intuition:** *"Instead, I'll expand outward from all `2N - 1` centers—`N` single-character centers for odd palindromes and `N - 1` between-character centers for even ones. Every time `s[left] == s[right]`, we've found one unique palindromic substring, so we increment our count and keep expanding."*
- **Complexity & Edge Cases:** *"This runs in `O(N^2)` time, `O(1)` auxiliary space, and `O(1)` output space, with zero risk of double-counting because each `(left, right)` pair belongs to a single center. Single characters return `1`, and strings with no repeats like `"abc"` naturally return `N`."*
