# 📊 Week 06 Visual Concepts Playbook HYBRID: String Patterns at Scale

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
>
> 💡 **Instructor Note:** *This Visual Playbook provides an integrated, first-principles synthesis of Week 06 string patterns. Each day walks from problem clarification and naive brute force through the optimal pattern, visual trace, explicit complexity split, interview talk track, and complete runnable C# and Python code.*

---

**Core Topics (Days 1–5):**
- **Day 1:** Palindrome Patterns (Expand-Around-Center)
- **Day 2:** Substring Sliding Windows (Same-Direction Variable-Size Windows)
- **Day 3:** Parentheses & Bracket Matching (Stack Discipline)
- **Day 4:** String Transformations & Building (StringBuilder & Defensive Parsing)
- **Day 5:** Advanced Pattern Matching (Rolling Polynomial Hash / Rabin-Karp)

### 🧭 String Pattern Selection Guide

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start["🔍 String Problem"] --> Q1{"Symmetric / Palindrome?"}
    Q1 -->|"Yes"| D1["🔄 Day 1: Expand-Around-Center<br/>O(N^2) time, O(1) aux space"]
    Q1 -->|"No"| Q2{"Contiguous Substring<br/>with Constraint?"}
    Q2 -->|"Yes"| D2["🪟 Day 2: Sliding Window<br/>O(N) amortized time"]
    Q2 -->|"No"| Q3{"Nested Scopes / Brackets?"}
    Q3 -->|"Yes"| D3["🏗️ Day 3: Stack Discipline<br/>LIFO validation"]
    Q3 -->|"No"| Q4{"Building / Parsing Strings?"}
    Q4 -->|"Yes"| D4["⚡ Day 4: StringBuilder & Bounds<br/>O(N) construction"]
    Q4 -->|"No"| D5["🔍 Day 5: Rolling Hash<br/>O(N + M) expected"]

    style Start fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style D1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style D2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style D3 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style D4 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style D5 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
```

---

## 📖 Visual Legend

| Symbol | Meaning | Usage |
| :--- | :--- | :--- |
| 🔄 | Expand/Contract | Two-pointer movement, window sliding |
| 🏗️ | Build/Construct | String building, stack operations |
| 🔍 | Search/Match | Pattern finding, hash matching |
| ⚡ | Performance | Complexity analysis, optimization |
| ❌ | Failure/Trap | Common mistakes, pitfalls |
| ✅ | Correct | Proper approach, working solution |
| 💾 | Memory | State tracking, data layout |
| 🎯 | Key Concept | Core insight, critical idea |

---

## 🔤 DAY 1: PALINDROME PATTERNS — Expand-Around-Center

### Pattern Map: Palindrome Detection Family Tree

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Root["🔄 Palindrome Detection"] --> Odd["📍 Odd-Length Center<br/>Single char (e.g., 'aba')"]
    Root --> Even["⏸️ Even-Length Center<br/>Between chars (e.g., 'abba')"]
    Odd --> Expand["👉 👈 Diverge Outward<br/>while s["left"] == s["right"]"]
    Even --> Expand
    Expand --> Track["🎯 Track Best [start, length]<br/>O(N^2) time, O(1) aux space"]

    style Root fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Odd fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Even fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Expand fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Track fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
```

### 📌 Clarify Inputs, Boundaries & Contracts

Before writing any code for a palindrome problem (such as Longest Palindromic Substring, LeetCode 5), lock down the contract with your interviewer:
- **Length bounds:** `1 <= s.Length <= 1000` (or `0` if empty strings are allowed). An empty string `""` or single character `"a"` is trivially handled by returning `""` or `s`.
- **Character set:** Lowercase/uppercase ASCII letters and digits (`'a'-'z'`, `'A'-'Z'`, `'0'-'9'`). Ask whether comparisons are case-sensitive and whether spaces/punctuation matter.
- **Tie-breaking:** If multiple palindromes share the same maximum length (e.g., `"babad"` has `"bab"` and `"aba"`), returning any valid one is acceptable unless the prompt specifies the first occurrence.

### 🔄 First-Principles Evolution: Naive -> Bottleneck -> Pattern Pivot

1. **Naive Baseline (`O(N^3)` Time, `O(1)` Auxiliary Space):** Generate every possible substring `[i..j]` (`O(N^2)` pairs) and scan each substring from both ends inward to verify if it is a palindrome (`O(N)` per substring).
2. **Identify the Bottleneck:** Why is the naive approach doing `O(N^3)` work? Because it treats every substring independently and re-verifies inner characters from scratch. For example, checking `"racecar"` re-checks `"aceca"`, `"cec"`, and `"e"` all over again.
3. **Physical Analogy & Pattern Pivot (Folding Paper from a Crease):** Imagine folding a strip of paper in half. A palindrome is simply a strip where the left half mirrors the right half around a crease. Instead of picking two random endpoints and checking inward, pick the **crease (center)** first and unfold outward one character at a time. As soon as two characters on opposite sides of the crease fail to match, you stop immediately because no longer palindrome can share that same center.
4. **Why `2N - 1` Centers:** A crease can land directly on a character (odd-length palindromes like `"racecar"`, `N` possible centers) or in the gap *between* two adjacent characters (even-length palindromes like `"abba"`, `N - 1` possible gaps). Together, that gives `2N - 1` centers.

### Visual Trace: Odd & Even Expansion

**Odd-Length Trace (`s = "racecar"`, center at index `3 = 'e'`):**

| Step | `left` | `right` | `s[left]` vs `s[right]` | Substring | Action |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `3` | `3` | `'e' == 'e'` | `"e"` (len 1) | Match; expand `left--`, `right++` |
| 2 | `2` | `4` | `'c' == 'c'` | `"cec"` (len 3) | Match; expand `left--`, `right++` |
| 3 | `1` | `5` | `'a' == 'a'` | `"aceca"` (len 5) | Match; expand `left--`, `right++` |
| 4 | `0` | `6` | `'r' == 'r'` | `"racecar"` (len 7) | Match; expand `left--`, `right++` |
| 5 | `-1` | `7` | Out of bounds | — | Stop; best length is `7` at start `0` |

**Even-Length Trace (`s = "abba"`, center between indices `1` and `2`):**

| Step | `left` | `right` | `s[left]` vs `s[right]` | Substring | Action |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `1` | `2` | `'b' == 'b'` | `"bb"` (len 2) | Match; expand `left--`, `right++` |
| 2 | `0` | `3` | `'a' == 'a'` | `"abba"` (len 4) | Match; expand `left--`, `right++` |
| 3 | `-1` | `4` | Out of bounds | — | Stop; best length is `4` at start `0` |

### ⚡ Explicit Complexity Deconstruction

- **Time Complexity:** `O(N^2)` — There are `2N - 1` centers, and each center expands at most `N / 2` steps. In the best case (all distinct characters), every center stops in `O(1)` time, giving `O(N)` best-case runtime.
- **Auxiliary Space:** `O(1)` — We only maintain integer indices (`bestStart`, `bestLen`, `left`, `right`) without allocating a 2D DP table.
- **Output Space:** `O(K)` where `K <= N` is the length of the returned longest palindromic substring.

### 🗣️ What to Say Out Loud (Interview Talk Track)

> *"Checking all substrings takes O(N^3) time because we repeatedly re-verify inner characters. Instead, I can pivot to Expand-Around-Center: every palindrome has a center, either on a single character for odd lengths or between two characters for even lengths. By iterating over all 2N - 1 centers and expanding outward only while characters match, we drop the time complexity to O(N^2) and keep auxiliary space strictly O(1)."*

### 🧪 Concrete Edge-Case Dry Runs

- **Empty string (`""`):** Guard clause returns `""` immediately before entering the loop.
- **Single character (`"a"`):** `2(1) - 1 = 1` center (`left = 0, right = 0`). Expands once to length `1`, returns `"a"`.
- **All duplicates (`"aaaa"`):** Every center expands to the boundaries; the even center `(1, 2)` expands to `[0..3]`, returning `"aaaa"` (length `4`).
- **No palindrome > 1 (`"abcd"`):** Every odd center stops at length `1`; every even center fails immediately. Returns `"a"` (length `1`).

### 💻 Complete Runnable Implementations (C# & Python)

#### C# (.NET 8/9)

```csharp
using System;

public class PalindromeSolver
{
    /// <summary>
    /// Finds the longest palindromic substring using Expand-Around-Center.
    /// Time: O(N^2), Auxiliary Space: O(1), Output Space: O(K).
    /// </summary>
    public static string LongestPalindrome(string s)
    {
        // Guard clause: empty or single-char strings are already their own longest palindrome.
        if (string.IsNullOrEmpty(s) || s.Length == 1)
            return s ?? string.Empty;

        int bestStart = 0;
        int bestLen = 1;

        // Iterate over all 2N - 1 possible centers:
        // Even indices in the loop (0, 2, 4...) map to single-char odd centers.
        // Odd indices in the loop (1, 3, 5...) map to between-char even centers.
        for (int center = 0; center < 2 * s.Length - 1; center++)
        {
            int left = center / 2;
            int right = left + (center % 2);

            int currentLen = ExpandFromCenter(s, left, right);
            if (currentLen > bestLen)
            {
                bestLen = currentLen;
                // Reconstruct start index from center and length.
                bestStart = left - (currentLen - 1) / 2;
                if (center % 2 == 1)
                {
                    // For even-length centers, left is the left-middle element.
                    bestStart = left - (currentLen / 2) + 1;
                }
            }
        }

        return s.Substring(bestStart, bestLen);
    }

    private static int ExpandFromCenter(string s, int left, int right)
    {
        // Invariant: s[left+1 .. right-1] is a valid palindrome.
        while (left >= 0 && right < s.Length && s[left] == s[right])
        {
            left--;
            right++;
        }

        // After the loop exits, left and right are one step past the valid palindrome.
        // Valid length is (right - 1) - (left + 1) + 1 = right - left - 1.
        return right - left - 1;
    }

    public static void Main()
    {
        Console.WriteLine(LongestPalindrome("babad"));   // "bab" or "aba"
        Console.WriteLine(LongestPalindrome("cbbd"));    // "bb"
        Console.WriteLine(LongestPalindrome("racecar")); // "racecar"
        Console.WriteLine(LongestPalindrome("a"));       // "a"
        Console.WriteLine(LongestPalindrome(""));        // ""
    }
}
```

#### Python (3.11+)

```python
def longest_palindrome(s: str) -> str:
    """
    Finds the longest palindromic substring using Expand-Around-Center.
    Time: O(N^2), Auxiliary Space: O(1), Output Space: O(K).
    """
    # Guard clause: empty or single-character strings are trivially palindromic.
    if len(s) <= 1:
        return s

    best_start = 0
    best_len = 1

    def expand_from_center(left: int, right: int) -> int:
        # Invariant: s[left + 1 : right] is a confirmed palindrome.
        while left >= 0 and right < len(s) and s[left] == s[right]:
            left -= 1
            right += 1
        # Subtract 2 extra steps taken when the while condition failed.
        return right - left - 1

    # Check all 2N - 1 centers (N single-char centers + N - 1 between-char centers).
    for center in range(2 * len(s) - 1):
        left = center // 2
        right = left + (center % 2)

        current_len = expand_from_center(left, right)
        if current_len > best_len:
            best_len = current_len
            # Compute start index uniformly for both odd and even centers.
            best_start = left - (current_len - 1 - (center % 2)) // 2

    return s[best_start : best_start + best_len]


if __name__ == "__main__":
    assert longest_palindrome("racecar") == "racecar"
    assert longest_palindrome("cbbd") == "bb"
    assert longest_palindrome("a") == "a"
    assert longest_palindrome("") == ""
    assert longest_palindrome("aaaa") == "aaaa"
    print("Day 1 tests passed!")
```

### ❌ Common Failure Modes: Day 1

- **Forgetting even-length centers:** Looping `for center in range(n)` only checks odd-length palindromes and misses `"abba"` or `"noon"`. Always loop `2 * n - 1` centers.
- **Off-by-one length calculation:** After `while left >= 0 and right < n and s[left] == s[right]` terminates, `left` and `right` have stepped one position *past* the valid palindrome. The true length is `right - left - 1`, not `right - left + 1`.
- **Center range overflow:** Looping `range(2 * n)` includes `center = 2 * n - 1`, which sets `left = n - 1, right = n` (out of bounds on the first check, harmless if guarded, but unnecessary). Use `2 * n - 1`.

### 🎓 Quiz Questions: Day 1

1. **Concept:** How many distinct centers need to be checked for a string of length `N`? Why?
2. **Implementation:** Why does `right - left - 1` give the exact palindrome length after the `while` loop exits?
3. **Real-World Application:** In DNA analysis, palindromic sequences can form hairpin loops. Why is Expand-Around-Center preferred over 2D Dynamic Programming when memory is constrained?

---

## 🔄 DAY 2: SUBSTRING SLIDING WINDOWS — Variable-Size Windows

### Pattern Map: Sliding Window Family Tree

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Root["🪟 Sliding Window"] --> Fixed["📏 Fixed-Size Window<br/>Slide by 1 step"]
    Root --> Var["🔄 Variable-Size Window<br/>Same-direction left & right"]
    Var --> Expand["👉 Expand right<br/>Include s["right"]"]
    Expand --> Check{"Constraint Violated?"}
    Check -->|"Yes"| Shrink["👈 Shrink left<br/>until valid again"]
    Check -->|"No"| Update["🎯 Update Best Length"]
    Shrink --> Update

    style Root fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Fixed fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style Var fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Expand fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Shrink fill:#ffebee,stroke:#c62828,color:#b71c1c
    style Update fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

### 📌 Clarify Inputs, Boundaries & Contracts

Before solving a variable-size sliding window problem (such as Longest Substring Without Repeating Characters, LeetCode 3), clarify the contract:
- **Length bounds:** `0 <= s.Length <= 5 * 10^4`. An `O(N^2)` solution will risk Time Limit Exceeded (TLE) at `50,000` characters, so an `O(N)` solution is required.
- **Character set:** ASCII printable characters (letters, digits, symbols, spaces) or full Unicode. If ASCII (`128` or `256`), a fixed-size array can replace a hash map for zero-allocation lookups.
- **Return value:** Usually the integer length of the longest valid substring (or `0` for an empty string), rather than the substring itself.

### 🔄 First-Principles Evolution: Naive -> Bottleneck -> Pattern Pivot

1. **Naive Baseline (`O(N^3)` or `O(N^2)` Time, `O(K)` Auxiliary Space):** Check every starting index `i` and extend `j` forward while characters are unique using a `HashSet`. Once a duplicate is hit, reset and start over from `i + 1`.
2. **Identify the Bottleneck:** When `s = "abcdeaf..."`, starting at index `0` fails when we hit the second `'a'` at index `5`. Restarting from index `1` (`"bcdea..."`) needlessly re-scans `'b'`, `'c'`, `'d'`, and `'e'` even though we already know they are all distinct!
3. **Physical Analogy & Pattern Pivot (An Elastic Caterpillar):** Picture a caterpillar crawling left-to-right across a branch. Its head (`right`) reaches forward to grab new leaves. Whenever it grabs a leaf that breaks its diet rule (a duplicate character), it doesn't teleport back to the start of the branch—it simply pulls its tail (`left`) forward just past the conflicting leaf, then keeps crawling. Because neither the head nor the tail ever moves backward, each character is touched at most twice.
4. **Why It Works:** If the window `[left..right]` is valid and adding `s[right + 1]` creates a duplicate, any window starting *before* the previous occurrence of `s[right + 1]` will also contain that duplicate. Therefore, jumping `left` past that previous occurrence (or shrinking `left` step-by-step until the duplicate is removed) never skips a valid longer answer.

### Visual Trace: Variable-Size Window (`s = "abcabcbb"`)

| Step | Action | `left` | `right` | Current Window | `freq` / Last Seen | Valid? | Max Length |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Expand `'a'` | `0` | `0` | `"a"` | `{a:1}` | Yes | `1` |
| 2 | Expand `'b'` | `0` | `1` | `"ab"` | `{a:1, b:1}` | Yes | `2` |
| 3 | Expand `'c'` | `0` | `2` | `"abc"` | `{a:1, b:1, c:1}` | Yes | `3` |
| 4 | Expand `'a'` -> Shrink `'a'` | `1` | `3` | `"bca"` | `{b:1, c:1, a:1}` | Yes | `3` |
| 5 | Expand `'b'` -> Shrink `'b'` | `2` | `4` | `"cab"` | `{c:1, a:1, b:1}` | Yes | `3` |
| 6 | Expand `'c'` -> Shrink `'c'` | `3` | `5` | `"abc"` | `{a:1, b:1, c:1}` | Yes | `3` |
| 7 | Expand `'b'` -> Shrink `'a','b'` | `5` | `6` | `"cb"` | `{c:1, b:1}` | Yes | `3` |
| 8 | Expand `'b'` -> Shrink `'c','b'` | `7` | `7` | `"b"` | `{b:1}` | Yes | `3` |

### ⚡ Explicit Complexity Deconstruction

- **Time Complexity:** `O(N)` amortized — The `right` pointer moves from `0` to `N - 1` (`N` steps), and the `left` pointer only moves forward, at most `N` steps total across the entire run. Each character is added and removed at most once.
- **Auxiliary Space:** `O(min(N, K))` — Where `K` is the size of the character set (e.g., `128` for ASCII). The dictionary/array stores at most `K` entries.
- **Output Space:** `O(1)` — Returns a single integer representing the maximum length.

### 🗣️ What to Say Out Loud (Interview Talk Track)

> *"A brute-force scan that restarts from `i + 1` on every duplicate takes O(N^2) time because it re-validates characters we already know are unique. Since the uniqueness constraint is monotonic—shrinking a valid window keeps it valid—I can use a same-direction sliding window with `left` and `right` pointers. As `right` expands, if we hit a duplicate, I advance `left` until the window is valid again. Each character is visited at most twice, giving O(N) time and O(min(N, K)) auxiliary space."*

### 🧪 Concrete Edge-Case Dry Runs

- **Empty string (`""`):** Loop does not execute; returns `0`.
- **Single character (`"a"`):** `right = 0`, no duplicate; `maxLen = 1`.
- **All duplicates (`"bbbb"`):** Every expansion triggers `left` to advance past the previous `'b'`; window size stays `1`, returns `1`.
- **Duplicate outside current window (`"abba"`):** When `right = 3` (`'a'`), `left` is already at `2` (because `'b'` pushed it there). `left` must NEVER move backward to index `1`! Using `Math.Max(left, lastSeen[c] + 1)` or shrinking with a frequency map prevents this bug.

### 💻 Complete Runnable Implementations (C# & Python)

#### C# (.NET 8/9)

```csharp
using System;
using System.Collections.Generic;

public class SlidingWindowSolver
{
    /// <summary>
    /// Finds the length of the longest substring without repeating characters.
    /// Time: O(N), Auxiliary Space: O(min(N, K)), Output Space: O(1).
    /// </summary>
    public static int LengthOfLongestSubstring(string s)
    {
        if (string.IsNullOrEmpty(s))
            return 0;

        // Maps each character to its most recent index in the string.
        var lastSeen = new Dictionary<char, int>();
        int left = 0;
        int maxLen = 0;

        for (int right = 0; right < s.Length; right++)
        {
            char current = s[right];

            // If current was seen inside the active window [left..right-1],
            // jump left directly past the previous occurrence.
            if (lastSeen.TryGetValue(current, out int prevIndex) && prevIndex >= left)
            {
                left = prevIndex + 1;
            }

            // Record/update the latest position of current.
            lastSeen[current] = right;

            // Window [left..right] is guaranteed to have all unique characters.
            maxLen = Math.Max(maxLen, right - left + 1);
        }

        return maxLen;
    }

    public static void Main()
    {
        Console.WriteLine(LengthOfLongestSubstring("abcabcbb")); // 3
        Console.WriteLine(LengthOfLongestSubstring("bbbbb"));    // 1
        Console.WriteLine(LengthOfLongestSubstring("pwwkew"));   // 3
        Console.WriteLine(LengthOfLongestSubstring("abba"));     // 2
        Console.WriteLine(LengthOfLongestSubstring(""));         // 0
    }
}
```

#### Python (3.11+)

```python
def length_of_longest_substring(s: str) -> int:
    """
    Finds the length of the longest substring without repeating characters.
    Time: O(N), Auxiliary Space: O(min(N, K)), Output Space: O(1).
    """
    if not s:
        return 0

    # Stores the most recent index where each character appeared.
    last_seen: dict[str, int] = {}
    left = 0
    max_len = 0

    for right, char in enumerate(s):
        # Only move left forward if the duplicate is inside the current window.
        # Checking last_seen[char] >= left prevents left from ever moving backward (e.g., "abba").
        if char in last_seen and last_seen[char] >= left:
            left = last_seen[char] + 1

        last_seen[char] = right
        # Invariant: s[left : right + 1] contains zero duplicate characters.
        max_len = max(max_len, right - left + 1)

    return max_len


if __name__ == "__main__":
    assert length_of_longest_substring("abcabcbb") == 3
    assert length_of_longest_substring("bbbbb") == 1
    assert length_of_longest_substring("pwwkew") == 3
    assert length_of_longest_substring("abba") == 2
    assert length_of_longest_substring("") == 0
    print("Day 2 tests passed!")
```

### ❌ Common Failure Modes: Day 2

- **Moving `left` backward:** In `"abba"`, when `right = 3` (`'a'`), `'a'` was last seen at `0`, while `left` is already at `2`. Setting `left = last_seen['a'] + 1` without checking `last_seen['a'] >= left` pulls `left` backward to `1` and includes two `'b'`s.
- **Not shrinking when using a frequency map:** If you track character counts instead of indices, you must use a `while` loop (`while freq[char] > 1`) to remove characters from `left` until the window is valid again.
- **Forgetting empty string guard:** Returning `1` by default when `s` is `""` fails the empty-input edge case.

### 🎓 Quiz Questions: Day 2

1. **Complexity Analysis:** Why is the variable-size sliding window `O(N)` amortized and not `O(N^2)`, even when a `while` loop sits inside the `for` loop?
2. **Constraint Adaptation:** How would you modify the frequency-map version to find the "longest substring with at most `K` distinct characters"?
3. **Real-World Application:** An email validator needs to find the longest contiguous token without special characters. What defines the "invalid window" condition?

---

## 🏗️ DAY 3: PARENTHESES & BRACKET MATCHING — Stack Discipline

### Pattern Map: Bracket Matching Family Tree

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Root["🏗️ Bracket Matching"] --> Open["📥 Open Bracket '(', '[', '{'<br/>Push onto Stack"]
    Root --> Close["📤 Close Bracket ')', ']', '}'<br/>Check Stack Top"]
    Close --> Empty{"Stack Empty?"}
    Empty -->|"Yes"| Invalid["❌ Return False"]
    Empty -->|"No"| Match{"Top Matches?"}
    Match -->|"No"| Invalid
    Match -->|"Yes"| Pop["✅ Pop & Continue"]

    style Root fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Open fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Close fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Pop fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Invalid fill:#ffebee,stroke:#c62828,color:#b71c1c
```

### 📌 Clarify Inputs, Boundaries & Contracts

Before solving a bracket-matching problem (such as Valid Parentheses, LeetCode 20), clarify the contract:
- **Allowed characters:** Does the string contain *only* bracket characters (`()[]{}`), or can it also contain letters/operators?
- **Length bounds:** `1 <= s.Length <= 10^4` (or `0` if empty strings are valid—an empty string `""` is balanced by definition).
- **Odd-length fast-fail:** If the string contains only brackets and its length is odd, it can never be balanced, so we can return `false` in `O(1)` time.

### 🔄 First-Principles Evolution: Naive -> Bottleneck -> Pattern Pivot

1. **Naive Baseline (`O(N^2)` Time, `O(N)` Auxiliary Space):** Repeatedly scan the string for adjacent matching pairs `"()"`, `"[]"`, or `"{}"` and delete them until no more pairs can be removed. If the string becomes empty, it is valid.
2. **Identify the Bottleneck:** Each deletion shifts the remaining characters and forces another full pass over the string, costing `O(N)` per pass for up to `N / 2` passes.
3. **Physical Analogy & Pattern Pivot (Nesting Russian Dolls / Stacking Plates):** Imagine opening nested boxes as you walk down a hallway. Every time you open a box (`(`, `[`, `{`), you place its lid on top of a stack you are carrying. Whenever you reach a closing lid (`)`, `]`, `}`), it *must* match the lid on the very top of your stack—the box you opened most recently. If it doesn't match, or if your hands are empty, the nesting is broken.
4. **Why Counting Alone Fails:** Simply keeping an integer counter (`+1` for open, `-1` for close) fails on interleaved brackets like `"([)]"`: the counts cancel to zero, but the Last-In-First-Out (LIFO) nesting order is violated.

### Visual Trace: Stack State During Bracket Matching

**Valid Input (`"(())"`):**

| Step | Char | Action | Stack After Step | Status |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `'('` | Push `'('` | `['(']` | Continue |
| 2 | `'('` | Push `'('` | `['(', '(']` | Continue |
| 3 | `')'` | Top is `'('` -> Match! Pop | `['(']` | Continue |
| 4 | `')'` | Top is `'('` -> Match! Pop | `[]` | End of string: Stack empty -> **Valid (`true`)** |

**Invalid Input (`"([)]"`):**

| Step | Char | Action | Stack After Step | Status |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `'('` | Push `'('` | `['(']` | Continue |
| 2 | `'['` | Push `'['` | `['(', '[']` | Continue |
| 3 | `')'` | Top is `'['` != `'('` | `['(', '[']` | Mismatch -> **Invalid (`false`)** |

### ⚡ Explicit Complexity Deconstruction

- **Time Complexity:** `O(N)` — Every character is pushed onto and popped from the stack at most once, with `O(1)` dictionary/switch lookup per character.
- **Auxiliary Space:** `O(N)` — In the worst case (e.g., `"(((((((("`), all `N` characters are opening brackets and are stored on the stack.
- **Output Space:** `O(1)` — Returns a single boolean.

### 🗣️ What to Say Out Loud (Interview Talk Track)

> *"Repeatedly stripping adjacent pairs takes O(N^2) time, and simple integer counting breaks on interleaved brackets like `'([)]'`. Because brackets must close in Last-In-First-Out order, a Stack is the natural data structure. I'll push opening brackets onto the stack and, for every closing bracket, verify the stack isn't empty and its top matches the expected opener. At the end, the stack must be completely empty. That gives O(N) time and O(N) auxiliary space."*

### 🧪 Concrete Edge-Case Dry Runs

- **Empty string (`""`):** Loop skips; stack is empty at the end -> returns `true`.
- **Odd length (`"(()"`):** Fast-fail length check (`s.Length % 2 != 0`) returns `false` in `O(1)`.
- **Closing bracket first (`")("`):** Stack is empty when `')'` is encountered -> guard clause returns `false` immediately without crashing.
- **Unclosed openers (`"(("`):** Loop finishes with `['(', '(']` remaining on the stack -> `stack.Count == 0` is `false` -> returns `false`.

### 💻 Complete Runnable Implementations (C# & Python)

#### C# (.NET 8/9)

```csharp
using System;
using System.Collections.Generic;

public class BracketValidator
{
    private static readonly Dictionary<char, char> MatchingOpen = new()
    {
        { ')', '(' },
        { ']', '[' },
        { '}', '{' }
    };

    /// <summary>
    /// Validates whether a bracket string is properly nested and balanced.
    /// Time: O(N), Auxiliary Space: O(N), Output Space: O(1).
    /// </summary>
    public static bool IsValid(string s)
    {
        if (string.IsNullOrEmpty(s))
            return true;

        // Odd-length bracket-only strings can never be fully paired.
        if (s.Length % 2 != 0)
            return false;

        var stack = new Stack<char>();

        foreach (char c in s)
        {
            if (MatchingOpen.TryGetValue(c, out char expectedOpen))
            {
                // Guard clause: closing bracket with empty stack or wrong top violates LIFO.
                if (stack.Count == 0 || stack.Pop() != expectedOpen)
                    return false;
            }
            else
            {
                // Opening bracket: push onto stack to await its matching closer.
                stack.Push(c);
            }
        }

        // Valid only if every opened bracket was closed.
        return stack.Count == 0;
    }

    public static void Main()
    {
        Console.WriteLine(IsValid("()[]{}")); // True
        Console.WriteLine(IsValid("(())"));   // True
        Console.WriteLine(IsValid("([)]"));   // False
        Console.WriteLine(IsValid(")("));     // False
        Console.WriteLine(IsValid("(("));     // False
    }
}
```

#### Python (3.11+)

```python
def is_valid_brackets(s: str) -> bool:
    """
    Validates whether a bracket string is properly nested and balanced.
    Time: O(N), Auxiliary Space: O(N), Output Space: O(1).
    """
    if not s:
        return True

    # Odd-length strings of brackets can never form complete pairs.
    if len(s) % 2 != 0:
        return False

    # Map closing -> opening so lookups immediately tell us what top of stack must be.
    matching_open = {")": "(", "]": "[", "}": "{"}
    stack: list[str] = []

    for char in s:
        if char in matching_open:
            # Guard clause: prevent popping from an empty list and verify LIFO match.
            if not stack or stack.pop() != matching_open[char]:
                return False
        else:
            stack.append(char)

    # Any leftover opening brackets mean the string is unbalanced.
    return len(stack) == 0


if __name__ == "__main__":
    assert is_valid_brackets("()[]{}") is True
    assert is_valid_brackets("(())") is True
    assert is_valid_brackets("([)]") is False
    assert is_valid_brackets(")(") is False
    assert is_valid_brackets("((") is False
    print("Day 3 tests passed!")
```

### ❌ Common Failure Modes: Day 3

- **Popping without checking empty stack:** Calling `stack.Pop()` when `')'` appears before any `'('` throws an `InvalidOperationException` (C#) or `IndexError` (Python). Always check emptiness first.
- **Using a counter instead of a stack:** Integer counters accept interleaved invalid strings like `"([)]"`.
- **Returning `true` at the end of the loop without checking `stack.Count == 0`:** Fails on `"((("`, where every character is valid so far, but openers are never closed.

### 🎓 Quiz Questions: Day 3

1. **LIFO Property:** Why is a stack (LIFO) required instead of a queue (FIFO) for nested scopes?
2. **Edge Cases:** Why is checking `s.Length % 2 != 0` safe for bracket-only strings, and when would that optimization be wrong?
3. **Real-World System:** How does a code editor highlight matching brackets in a 10,000-line file without re-scanning from line 1 on every keystroke?

---

## 🔨 DAY 4: STRING TRANSFORMATIONS & BUILDING — Efficiency Patterns

### Pattern Map: String Transformation Family Tree

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Root["⚡ String Transformations"] --> Build["🏗️ String Building<br/>Use StringBuilder / list.join"]
    Root --> Parse["🔢 Defensive Parsing<br/>State Machine + Bounds"]
    Build --> Cap["💾 Amortized Doubling<br/>O(N) total copies"]
    Parse --> PreCheck["🛡️ Pre-Multiply Overflow Guard<br/>Check before result * 10 + digit"]

    style Root fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Build fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Parse fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Cap fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style PreCheck fill:#ffebee,stroke:#c62828,color:#b71c1c
```

### 📌 Clarify Inputs, Boundaries & Contracts

Strings in both C# (`string`) and Python (`str`) are **immutable**. Every transformation or parsing problem (such as String to Integer `atoi`, LeetCode 8, or log/CSV formatting) hinges on two contracts:
- **Immutability & Allocation:** Concatenating inside a loop (`s += ch`) allocates a brand-new string on every iteration.
- **32-bit Signed Integer Bounds (for `atoi`):** Results must clamp to `[INT_MIN, INT_MAX]` (`[-2147483648, 2147483647]`). In C#, signed `int` arithmetic overflows silently in unchecked contexts, so you must detect overflow *before* multiplying by `10`.

### 🔄 First-Principles Evolution: Naive -> Bottleneck -> Pattern Pivot

1. **Naive Baseline (`O(N^2)` Time for Building):** Appending characters one by one with `result = result + ch` copies `1 + 2 + 3 + ... + N = N * (N + 1) / 2` characters. For `N = 100,000`, that is `5 billion` character copies.
2. **Identify the Bottleneck:** Because strings are immutable, `result + ch` cannot append in place—it must allocate a fresh buffer and copy the entire prefix every single time.
3. **Physical Analogy & Pattern Pivot (A Growing Wheelbarrow vs. Rebuilding a Brick Wall):** Naive concatenation is like tearing down an entire brick wall and rebuilding it one brick taller every time a new brick arrives. `StringBuilder` (C#) or `"".join(parts)` (Python) is like tossing bricks into a wheelbarrow that doubles in size only when completely full—most appends cost `O(1)`, and total copies stay `O(N)`. Similarly, for `atoi`, checking overflow *before* `result * 10 + digit` is like checking your fuel/speed limit *before* pressing the gas pedal so you never crash past `INT_MAX`.

### Visual Trace: StringBuilder Doubling vs. Defensive `atoi` State Machine

**StringBuilder Capacity Doubling:**

| Operation | Length | Capacity | Copies Performed | Why |
| :--- | :--- | :--- | :--- | :--- |
| Init | `0` | `16` | `0` | Pre-allocated buffer |
| Append `"Hello"` | `5` | `16` | `5` | Fits in current buffer |
| Append 11 more chars | `16` | `16` | `11` | Buffer now full |
| Append 1 more char | `17` | `32` | `16 + 1` | Capacity doubles once; amortized `O(1)` per char |

**Defensive `atoi` State Machine (`s = "  -2147483649"`):**

1. **Step 1 (Skip Whitespace):** Advance `i` past leading spaces (`"  "` -> `i = 2`).
2. **Step 2 (Read Sign):** Read `'-'`, set `sign = -1`, advance `i = 3`.
3. **Step 3 (Accumulate Digits):** Parse `214748364` safely (`result = 214748364`).
4. **Step 4 (Pre-Multiply Overflow Guard):** Next digit is `9`. Since `result == 214748364` (`INT_MAX / 10`) and `9 > 7`, clamp immediately and return `INT_MIN` (`-2147483648`) without overflowing!

### ⚡ Explicit Complexity Deconstruction

- **String Building (`StringBuilder` / `"".join`):**
  - **Time Complexity:** `O(N)` amortized across `N` appended characters.
  - **Auxiliary Space:** `O(N)` for the mutable character buffer / list of parts.
  - **Output Space:** `O(N)` for the final immutable string.
- **Defensive Integer Parsing (`atoi`):**
  - **Time Complexity:** `O(N)` single pass through the input string.
  - **Auxiliary Space:** `O(1)` — only scalar variables (`index`, `sign`, `result`).
  - **Output Space:** `O(1)` — returns a single 32-bit integer.

### 🗣️ What to Say Out Loud (Interview Talk Track)

> *"Because strings are immutable in C# and Python, concatenating in a loop degrades to O(N^2) time. I'll use `StringBuilder` in C# or a list with `''.join()` in Python to keep construction O(N). For integer parsing, I'll structure it as a clean four-step state machine—whitespace, optional sign, digits, and stop—and check `result > INT_MAX / 10` before multiplying by 10 so we never trigger signed integer overflow."*

### 🧪 Concrete Edge-Case Dry Runs

- **Empty or whitespace-only (`"   "`):** Whitespace loop reaches end of string; returns `0`.
- **Trailing non-digits (`"42abc"`):** Stops immediately at `'a'` and returns `42`.
- **Exact `INT_MAX` (`"2147483647"`):** `result == 214748364`, `digit == 7` (not `> 7`), so it safely computes `2147483647`.
- **Negative `INT_MIN` (`"-2147483648"`):** `result == 214748364`, `digit == 8 > 7`, so the guard triggers and clamps to `INT_MIN` (`-2147483648`).

### 💻 Complete Runnable Implementations (C# & Python)

#### C# (.NET 8/9)

```csharp
using System;
using System.Text;

public class StringTransformations
{
    /// <summary>
    /// Builds a formatted log line in O(N) time using StringBuilder.
    /// Time: O(N), Auxiliary Space: O(N), Output Space: O(N).
    /// </summary>
    public static string BuildLogEntry(string[] parts)
    {
        if (parts == null || parts.Length == 0)
            return string.Empty;

        var builder = new StringBuilder();
        foreach (string part in parts)
        {
            builder.Append('[').Append(part).Append("] ");
        }

        return builder.ToString().TrimEnd();
    }

    /// <summary>
    /// Parses a 32-bit signed integer with pre-multiply overflow protection (atoi).
    /// Time: O(N), Auxiliary Space: O(1), Output Space: O(1).
    /// </summary>
    public static int MyAtoi(string s)
    {
        if (string.IsNullOrEmpty(s))
            return 0;

        int i = 0;
        int n = s.Length;

        // State 1: Skip leading spaces.
        while (i < n && s[i] == ' ')
            i++;

        if (i == n)
            return 0;

        // State 2: Optional sign.
        int sign = 1;
        if (s[i] == '+' || s[i] == '-')
        {
            sign = (s[i] == '-') ? -1 : 1;
            i++;
        }

        // State 3: Accumulate digits with overflow guard BEFORE multiplying.
        int result = 0;
        int limit = int.MaxValue / 10;
        int lastDigitLimit = int.MaxValue % 10; // 7

        while (i < n && char.IsDigit(s[i]))
        {
            int digit = s[i] - '0';

            if (result > limit || (result == limit && digit > lastDigitLimit))
            {
                return (sign == 1) ? int.MaxValue : int.MinValue;
            }

            result = result * 10 + digit;
            i++;
        }

        return result * sign;
    }

    public static void Main()
    {
        Console.WriteLine(BuildLogEntry(new[] { "INFO", "Auth", "UserLogin" }));
        Console.WriteLine(MyAtoi("   -42"));         // -42
        Console.WriteLine(MyAtoi("2147483648"));     // 2147483647 (clamped)
        Console.WriteLine(MyAtoi("-2147483649"));    // -2147483648 (clamped)
        Console.WriteLine(MyAtoi("4193 with words"));// 4193
    }
}
```

#### Python (3.11+)

```python
INT_MAX = 2**31 - 1       # 2147483647
INT_MIN = -(2**31)        # -2147483648


def build_log_entry(parts: list[str]) -> str:
    """
    Builds a formatted log line in O(N) time using list accumulation + str.join.
    Time: O(N), Auxiliary Space: O(N), Output Space: O(N).
    """
    if not parts:
        return ""

    # Accumulate fragments in a list to avoid O(N^2) immutable string copies.
    tokens: list[str] = []
    for part in parts:
        tokens.append(f"[{part}]")
    return " ".join(tokens)


def my_atoi(s: str) -> int:
    """
    Parses a 32-bit signed integer with explicit 32-bit clamping.
    Time: O(N), Auxiliary Space: O(1), Output Space: O(1).
    """
    if not s:
        return 0

    i = 0
    n = len(s)

    # State 1: Skip leading whitespace.
    while i < n and s[i] == " ":
        i += 1

    if i == n:
        return 0

    # State 2: Read optional sign.
    sign = 1
    if s[i] in ("+", "-"):
        sign = -1 if s[i] == "-" else 1
        i += 1

    # State 3: Accumulate digits with pre-multiply 32-bit bounds guard.
    result = 0
    limit = INT_MAX // 10
    last_digit_limit = INT_MAX % 10  # 7

    while i < n and s[i].isdigit():
        digit = ord(s[i]) - ord("0")

        if result > limit or (result == limit and digit > last_digit_limit):
            return INT_MAX if sign == 1 else INT_MIN

        result = result * 10 + digit
        i += 1

    return result * sign


if __name__ == "__main__":
    assert build_log_entry(["INFO", "Auth", "UserLogin"]) == "[INFO] [Auth] [UserLogin]"
    assert my_atoi("   -42") == -42
    assert my_atoi("2147483648") == INT_MAX
    assert my_atoi("-2147483649") == INT_MIN
    assert my_atoi("4193 with words") == 4193
    print("Day 4 tests passed!")
```

### ❌ Common Failure Modes: Day 4

- **Concatenating strings in a loop:** Using `log += part` in C# or Python for large inputs causes `O(N^2)` memory copying and severe GC pressure.
- **Checking overflow after multiplying:** Writing `result = result * 10 + digit` and *then* checking `if result < 0` is undefined/buggy in 32-bit signed arithmetic. Always check *before* the multiplication.
- **Using `char.IsWhiteSpace` when only `' '` is allowed:** Some `atoi` specs strictly define leading whitespace as `' '` only; verify this during clarification.

### 🎓 Quiz Questions: Day 4

1. **Performance Impact:** If you concatenate `1,000` single-character strings naively, roughly how many character copies occur compared to `StringBuilder`?
2. **Overflow Detection:** Why do we check both `result > INT_MAX / 10` and `(result == INT_MAX / 10 && digit > 7)`?
3. **Real-World System:** Why is `"".join(list)` in Python functionally equivalent to `StringBuilder.ToString()` in C#?

---

## 🔍 DAY 5: ADVANCED PATTERN MATCHING — Rolling Hash (Rabin-Karp)

### Pattern Map: Pattern Matching Family Tree

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Root["🔍 Substring Search"] --> Naive["🐢 Naive Scan<br/>O(N * M) worst-case"]
    Root --> RK["⚡ Rabin-Karp Rolling Hash<br/>O(N + M) expected"]
    Root --> KMP["🎯 KMP Failure Function<br/>O(N + M) guaranteed"]
    RK --> Roll["🔄 Remove-Shift-Add<br/>O(1) hash update"]
    Roll --> Verify{"Hash Match?"}
    Verify -->|"Yes"| Exact["✅ Verify Exact Chars<br/>Guard against collisions"]
    Verify -->|"No"| Slide["👉 Slide Window"]

    style Root fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Naive fill:#ffebee,stroke:#c62828,color:#b71c1c
    style RK fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style KMP fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style Roll fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Exact fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

### 📌 Clarify Inputs, Boundaries & Contracts

Before implementing substring pattern matching (such as Find the Index of the First Occurrence, LeetCode 28, or multi-pattern search):
- **Length bounds:** `text.Length = N`, `pattern.Length = M`. If `M == 0`, return `0` (or empty list); if `M > N`, no match is possible.
- **Return contract:** Return the first matching index, or a list of all matching starting indices.
- **Collision safety:** Two different strings can occasionally produce the same hash modulo `MOD`. A hash match is a *candidate*, never a proof—always verify characters on a hash match.

### 🔄 First-Principles Evolution: Naive -> Bottleneck -> Pattern Pivot

1. **Naive Baseline (`O(N * M)` Time, `O(1)` Auxiliary Space):** For every starting index `i` in `text`, compare all `M` characters of `pattern`. On adversarial inputs like `text = "aaaa...a"`, `pattern = "aaab"`, every position compares almost `M` characters before failing at the last character.
2. **Identify the Bottleneck:** When sliding the window one character to the right from `[i..i+M-1]` to `[i+1..i+M]`, `M - 1` characters overlap! Re-comparing or re-hashing all `M` characters throws away that overlap.
3. **Physical Analogy & Pattern Pivot (A Base-31 Odometer):** Treat each `M`-character window like a `M`-digit number in base `31` (for example, `"ABC"` with `A=1, B=2, C=3` is `1 * 31^2 + 2 * 31^1 + 3 * 31^0`). To slide the window from `"ABC"` to `"BCD"`, you don't recompute from scratch: you **Remove** the leftmost digit (`- 1 * 31^2`), **Shift** the remaining digits left (`* 31`), and **Add** the new rightmost digit (`+ 4`). That updates the window's fingerprint in `O(1)` time!

### Visual Trace: Remove-Shift-Add (`text = "ABCDEFG"`, `pattern = "BCD"`, `BASE = 31`, `MOD = 10^9 + 7`)

| Step | Window | Operation | Hash State | Match Pattern Hash? |
| :--- | :--- | :--- | :--- | :--- |
| 0 | `"BCD"` (Pattern) | Compute initial hash | `(2*31^2 + 3*31 + 4) % MOD = 2019` | Target = `2019` |
| 1 | `"ABC"` `[0..2]` | Compute initial window hash | `(1*31^2 + 2*31 + 3) % MOD = 1026` | `1026 != 2019` (No) |
| 2 | `"BCD"` `[1..3]` | `((1026 - 1*961 + MOD) * 31 + 4) % MOD` | `(65 * 31 + 4) % MOD = 2019` | `2019 == 2019` -> Verify `"BCD" == "BCD"` -> **Match at index 1!** |
| 3 | `"CDE"` `[2..4]` | `((2019 - 2*961 + MOD) * 31 + 5) % MOD` | `(97 * 31 + 5) % MOD = 3012` | `3012 != 2019` (No) |

### ⚡ Explicit Complexity Deconstruction

- **Time Complexity:** `O(N + M)` expected — `O(M)` to hash the pattern and first window, plus `O(N - M)` `O(1)` rolling updates. Worst-case is `O(N * M)` only if adversarial inputs cause constant hash collisions.
- **Auxiliary Space:** `O(1)` — Only scalar `long` hash variables and `basePower` are stored.
- **Output Space:** `O(1)` for first-match index, or `O(K)` where `K` is the number of matched indices returned.

### 🗣️ What to Say Out Loud (Interview Talk Track)

> *"Comparing all M characters at every position takes O(N * M) worst-case time. With Rabin-Karp, I can represent each M-character window as a polynomial hash modulo a large prime like 10^9 + 7. Sliding the window one step right is just Remove-Shift-Add in O(1) time. Whenever the window hash matches the pattern hash, I run an exact character-by-character check to rule out hash collisions, giving O(N + M) expected time and O(1) auxiliary space."*

### 🧪 Concrete Edge-Case Dry Runs

- **Pattern longer than text (`text = "ab"`, `pattern = "abc"`):** Guard clause `if (m > n) return result;` exits immediately in `O(1)`.
- **Negative modulo intermediate:** If `textHash - leftChar * basePower` is negative, adding `+ MOD` before `% MOD` guarantees a positive remainder in C# and Python.
- **Hash collision:** Even if two substrings share the same hash, the exact `for (int j = 0; j < m; j++)` verification rejects false positives.

### 💻 Complete Runnable Implementations (C# & Python)

#### C# (.NET 8/9)

```csharp
using System;
using System.Collections.Generic;

public class RabinKarpMatcher
{
    private const long Base = 31;
    private const long Mod = 1_000_000_007;

    /// <summary>
    /// Finds all starting indices of pattern in text using Rabin-Karp rolling hash.
    /// Time: O(N + M) expected, O(N * M) worst-case; Auxiliary Space: O(1); Output Space: O(K).
    /// </summary>
    public static List<int> FindAllMatches(string text, string pattern)
    {
        var matches = new List<int>();
        if (string.IsNullOrEmpty(pattern) || string.IsNullOrEmpty(text) || pattern.Length > text.Length)
            return matches;

        int n = text.Length;
        int m = pattern.Length;

        // Precompute (Base^(M - 1)) % Mod to remove the leftmost character in O(1).
        long highOrderWeight = 1;
        for (int i = 0; i < m - 1; i++)
        {
            highOrderWeight = (highOrderWeight * Base) % Mod;
        }

        long patternHash = 0;
        long windowHash = 0;

        // Compute initial hashes for pattern and the first window [0..m-1].
        for (int i = 0; i < m; i++)
        {
            patternHash = (patternHash * Base + pattern[i]) % Mod;
            windowHash = (windowHash * Base + text[i]) % Mod;
        }

        for (int i = 0; i <= n - m; i++)
        {
            // Candidate match: always verify characters to guard against hash collisions.
            if (windowHash == patternHash && IsExactMatch(text, i, pattern))
            {
                matches.Add(i);
            }

            // Roll the hash to window [i+1 .. i+m] if another window exists.
            if (i < n - m)
            {
                // Remove leftmost char, add Mod to keep positive in C#, shift left, add new char.
                long withoutLeft = (windowHash - (text[i] * highOrderWeight) % Mod + Mod) % Mod;
                windowHash = (withoutLeft * Base + text[i + m]) % Mod;
            }
        }

        return matches;
    }

    private static bool IsExactMatch(string text, int start, string pattern)
    {
        for (int j = 0; j < pattern.Length; j++)
        {
            if (text[start + j] != pattern[j])
                return false;
        }
        return true;
    }

    public static void Main()
    {
        Console.WriteLine(string.Join(", ", FindAllMatches("ABABDABACDABABCABAB", "ABABC"))); // 10
        Console.WriteLine(string.Join(", ", FindAllMatches("aaaaa", "aa")));                  // 0, 1, 2, 3
        Console.WriteLine(string.Join(", ", FindAllMatches("ab", "abc")));                    // (empty)
    }
}
```

#### Python (3.11+)

```python
BASE = 31
MOD = 1_000_000_007


def find_all_matches(text: str, pattern: str) -> list[int]:
    """
    Finds all starting indices of pattern in text using Rabin-Karp rolling hash.
    Time: O(N + M) expected, O(N * M) worst-case; Auxiliary Space: O(1); Output Space: O(K).
    """
    if not pattern or not text or len(pattern) > len(text):
        return []

    n = len(text)
    m = len(pattern)

    # Precompute (BASE^(m - 1)) % MOD safely using built-in modular exponentiation.
    high_order_weight = pow(BASE, m - 1, MOD)

    pattern_hash = 0
    window_hash = 0

    # Hash the pattern and the initial text window [0..m-1].
    for i in range(m):
        pattern_hash = (pattern_hash * BASE + ord(pattern[i])) % MOD
        window_hash = (window_hash * BASE + ord(text[i])) % MOD

    matches: list[int] = []

    for i in range(n - m + 1):
        # Verify exact substring on hash match to eliminate false positives from collisions.
        if window_hash == pattern_hash and text[i : i + m] == pattern:
            matches.append(i)

        # Slide window forward by 1 using Remove-Shift-Add in O(1).
        if i < n - m:
            without_left = (window_hash - ord(text[i]) * high_order_weight) % MOD
            window_hash = (without_left * BASE + ord(text[i + m])) % MOD

    return matches


if __name__ == "__main__":
    assert find_all_matches("ABABDABACDABABCABAB", "ABABC") == [10]
    assert find_all_matches("aaaaa", "aa") == [0, 1, 2, 3]
    assert find_all_matches("ab", "abc") == []
    print("Day 5 tests passed!")
```

### ❌ Common Failure Modes: Day 5

- **Negative remainder after subtraction in C#/Java:** In C#, `-5 % MOD` evaluates to `-5`, not `MOD - 5`. Always add `+ MOD` before taking `% MOD` when subtracting the outgoing character.
- **Unbounded power calculation:** Computing `Math.Pow(Base, m - 1)` overflows 64-bit integers when `m > 12`. Always compute `highOrderWeight` modularly.
- **Skipping exact verification:** Assuming `windowHash == patternHash` guarantees equality fails whenever two distinct substrings collide modulo `MOD`.

### 🎓 Quiz Questions: Day 5

1. **Complexity Comparison:** Why is Rabin-Karp `O(N + M)` expected but `O(N * M)` worst-case?
2. **Collision Handling:** How does increasing `MOD` (or using a double hash with two primes) affect false-positive rate?
3. **Real-World Application:** Why is rolling hash especially useful when searching for *multiple* patterns of the same length simultaneously (e.g., plagiarism detection)?

---

## 📊 Week 06 Visual Summary Table

| Day | Topic | Time Complexity | Auxiliary Space | Output Space | Core Pattern |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Palindrome Patterns | `O(N^2)` | `O(1)` | `O(K)` | Expand-around-center (two-pointer divergence) |
| 2 | Substring Sliding Windows | `O(N)` amortized | `O(min(N, K))` | `O(1)` | Same-direction sliding window |
| 3 | Bracket Matching | `O(N)` | `O(N)` | `O(1)` | Stack discipline (LIFO) |
| 4 | String Transformations | `O(N)` | `O(N)` build / `O(1)` parse | `O(N)` build / `O(1)` parse | `StringBuilder` + defensive state machine |
| 5 | Advanced Pattern Matching | `O(N + M)` expected | `O(1)` | `O(K)` | Rolling polynomial hash (Rabin-Karp) |

---

## ⚡ Complexity Reference Table

| Algorithm | Time Best | Time Avg | Time Worst | Auxiliary Space | Output Space | When to Use |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Palindrome check (single) | `O(1)` | `O(N)` | `O(N)` | `O(1)` | `O(1)` | Verify if a string is a palindrome |
| Longest palindrome (Expand) | `O(N)` | `O(N^2)` | `O(N^2)` | `O(1)` | `O(K)` | Find longest palindromic substring |
| Naive substring match | `O(N)` | `O(N * M)` | `O(N * M)` | `O(1)` | `O(1)` | Tiny strings only |
| Sliding window (variable) | `O(N)` | `O(N)` | `O(N)` | `O(min(N, K))` | `O(1)` | Contiguous substring with constraint |
| Bracket validation (Stack) | `O(1)` | `O(N)` | `O(N)` | `O(N)` | `O(1)` | Nested scopes & balanced delimiters |
| String build (naive `+`) | `O(N)` | `O(N^2)` | `O(N^2)` | `O(N)` | `O(N)` | **AVOID!** |
| String build (`StringBuilder`) | `O(N)` | `O(N)` | `O(N)` | `O(N)` | `O(N)` | **MANDATORY** for loop accumulation |
| Rabin-Karp matching | `O(N + M)` | `O(N + M)` | `O(N * M)`* | `O(1)` | `O(K)` | Multi-pattern or streaming search |

*\*Worst-case occurs only under adversarial hash collisions.*
