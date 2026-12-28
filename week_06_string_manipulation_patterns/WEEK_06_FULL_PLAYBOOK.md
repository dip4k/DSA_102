# 📚 WEEK 06: TIER 1 ADVANCED STRING PATTERNS
> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
> 
> 💡 **Instructor Note:** *This Comprehensive Playbook provides an integrated, interview-ready synthesis of core string patterns. Work through each day sequentially to build intuition from first principles, practice explaining your reasoning out loud, and verify every edge case.*

---

## Palindromes, Substring Problems, Parentheses Matching, and Advanced String Techniques

**Phase:** B (Patterns)

---

## 🎯 Learning Objectives

By the end of this week, you will be able to:

1. ✅ **Master palindrome detection** using `O(N)` in-place two pointers and `O(N^2)` expand-around-center techniques.
2. ✅ **Solve substring problems** including longest palindromic substring, longest common substring, and rolling-hash pattern search.
3. ✅ **Parse and validate nested parentheses** using stacks for type matching and balance counters for minimum edits.
4. ✅ **Separate complexity dimensions cleanly** by distinguishing Time, Auxiliary Space, and Output Space in interviews.
5. ✅ **Combine multiple string checks** into a single `O(N)` pass without state interference.
6. ✅ **Dry-run tricky edge cases** such as empty strings, single characters, punctuation-only inputs, and unmatched brackets.

---

## 📖 WEEK 06 OVERVIEW

**Why This Week Matters:**  
Weeks 1 through 5 established your core problem-solving foundations. Week 6 focuses on **string-specific algorithms**, which appear constantly in FAANG interviews because strings test both pattern recognition and careful index management. Palindromes teach you how to exploit symmetry with two pointers and center expansion; substring problems introduce rolling hashes and 2D dynamic programming; parentheses matching shows how a stack models nested structure in a single pass.

**Real-World Impact:**  
- **Palindromes:** Bioinformatics pipelines scan DNA sequences for palindromic restriction sites, and text processors detect symmetric tokens.
- **Substring search:** Text editors, code search tools, and plagiarism detectors rely on rolling hashes to compare millions of substrings quickly.
- **Parentheses matching:** Compilers and IDEs validate nested braces in real time as developers type.
- **Combined validators:** Authentication services enforce multiple password policies in a single linear pass to keep latency low at scale.

**Prerequisites:** Week 2 (Arrays and Two-Pointers), Week 4 (Sliding Window Patterns), and Week 5 (Hash Tables).

**What Comes Next:** Week 7 transitions into binary trees, while the hashing and dynamic programming techniques from this week carry directly into advanced string algorithms in Week 15.

---

# 💫 DAY 1: PALINDROME DETECTION AND PROPERTIES

## 🎓 Context: Recognizing Palindromic Strings

### Engineering Problem: DNA Palindrome Sequence Detection

**Real Scenario:**  
Imagine you are building a bioinformatics pipeline that scans a database of 1 million DNA sequences, each 500 characters long, to locate palindromic regions where restriction enzymes bind. Your service must filter out noise and verify symmetry within strict latency budgets across all 1 million sequences.

**The Core Challenge:** How do we verify whether a string is a palindrome in a single linear pass without wasting `O(N)` extra memory or accidentally introducing `O(N^2)` string concatenation overhead?

**Why This Matters:**
- **Bioinformatics:** Palindromic sequences mark exact cut sites for restriction enzymes in DNA and folding regions in RNA.
- **Coding interviews:** Palindrome validation is a classic warm-up that tests whether you remember case normalization, non-alphanumeric filtering, and in-place pointer movement.
- **Hidden performance traps:** Concatenating characters into a new string inside a loop in C# silently degrades an `O(N)` idea into `O(N^2)` time.

### What Is a Palindrome?

A **palindrome** is a sequence that reads the exact same forward and backward. In standard interview problems (such as LeetCode 125, *Valid Palindrome*), you normalize the input by ignoring spaces and punctuation and treating uppercase and lowercase letters as equal. For example, `"A man, a plan, a canal: Panama"` normalizes to `"amanaplanacanalpanama"`, which is a valid palindrome.

- `"racecar"` is a palindrome of 7 characters, mirrored around the middle `'e'`.
- `"a"` is trivially a palindrome because a single character always matches itself.
- `"ab"` is not a palindrome because `'a'` does not equal `'b'`.
- `"123321"` is an even-length palindrome mirrored between the two `'3'` characters.

---

## 💡 Mental Model: Palindrome as Mirror Image

Think of a palindrome like folding a strip of paper in half or placing two bookmarks at opposite ends of a word. Every character at distance `k` from the left end must match the character at distance `k` from the right end. If the string has an odd length, the single middle character sits on the fold line and matches itself. If the string has an even length, the fold line sits between the two middle characters.

### From Naive Baseline to Optimal Pattern

1. **Naive Baseline:** Allocate a `StringBuilder` (or list) to collect alphanumeric characters in lowercase, create a reversed copy of that cleaned string, and compare the two strings character by character. This takes `O(N)` time and `O(N)` auxiliary space. (Worse, if you use `clean += c` in C#, immutable string reallocation turns this into `O(N^2)` time!)
2. **Where the Bottleneck Is:** Building a cleaned copy and a reversed copy allocates `O(N)` heap memory even though we only need a boolean answer.
3. **Pattern Pivot (Two Pointers In-Place):** Place a `left` pointer at index `0` and a `right` pointer at index `N - 1`. Walk both pointers inward, skipping any non-alphanumeric character on the fly and comparing lowercased characters directly.
4. **Visual Proof & Why It Works:** At every step, `left` and `right` represent the outermost unverified pair. If `ToLower(s[left]) != ToLower(s[right])`, the string cannot possibly be symmetric, so we can immediately return `false`. Whenever they match, both characters are validated and we shrink the unverified range `[left + 1 ... right - 1]`. Because `left` only increases and `right` only decreases, the pointers must meet or cross in at most `N` steps.

---

## 🗣️ What to Say Out Loud (Interview Talk Track)

> *"Before writing code, let me clarify two requirements: should we ignore spaces and punctuation, and should comparisons be case-insensitive? Assuming yes—like standard alphanumeric palindrome validation—my brute-force baseline would filter the string into a buffer, reverse it, and compare, which takes `O(N)` time and `O(N)` auxiliary space. To optimize space to `O(1)` auxiliary, I'll use two pointers starting at both ends of the original string, skip non-alphanumeric characters on the fly, and compare lowercased characters until the pointers meet."*

---

## 🔧 Mechanics: Palindrome Detection Approaches

### C# Palindrome Detection Implementations

```csharp
using System;
using System.Text;

public class PalindromeDetection
{
    // Approach 1: Cleaned StringBuilder + Two Pointers
    // Time: O(N), Auxiliary Space: O(N), Output Space: O(1)
    public bool IsPalindrome(string s)
    {
        if (string.IsNullOrEmpty(s))
            return true;

        // Use StringBuilder so appending characters is O(1) amortized instead of O(N^2)
        StringBuilder clean = new(s.Length);
        foreach (char c in s)
        {
            if (char.IsLetterOrDigit(c))
                clean.Append(char.ToLowerInvariant(c));
        }

        // Two-pointer verification from both ends inward
        int left = 0, right = clean.Length - 1;
        while (left < right)
        {
            if (clean[left] != clean[right])
                return false;

            left++;
            right--;
        }

        return true;
    }

    // Approach 2 (Optimal): In-Place Two Pointers
    // Time: O(N), Auxiliary Space: O(1), Output Space: O(1)
    public bool IsPalindromeInPlace(string s)
    {
        if (string.IsNullOrEmpty(s))
            return true;

        int left = 0, right = s.Length - 1;

        while (left < right)
        {
            // Advance left past spaces and punctuation while staying left of right
            while (left < right && !char.IsLetterOrDigit(s[left]))
                left++;

            // Advance right past spaces and punctuation while staying right of left
            while (left < right && !char.IsLetterOrDigit(s[right]))
                right--;

            // Compare normalized characters
            if (char.ToLowerInvariant(s[left]) != char.ToLowerInvariant(s[right]))
                return false;

            left++;
            right--;
        }

        return true;
    }

    // Approach 3: Recursive Palindrome Check
    // Time: O(N), Auxiliary Space: O(N) due to call stack, Output Space: O(1)
    public bool IsPalindromeRecursive(string s, int left, int right)
    {
        // Base case: pointers met or crossed, so all outer pairs matched
        if (left >= right)
            return true;

        if (!char.IsLetterOrDigit(s[left]))
            return IsPalindromeRecursive(s, left + 1, right);

        if (!char.IsLetterOrDigit(s[right]))
            return IsPalindromeRecursive(s, left, right - 1);

        if (char.ToLowerInvariant(s[left]) != char.ToLowerInvariant(s[right]))
            return false;

        return IsPalindromeRecursive(s, left + 1, right - 1);
    }

    // Approach 4: StringBuilder + Reverse
    // Time: O(N), Auxiliary Space: O(N), Output Space: O(1)
    public bool IsPalindromeReverse(string s)
    {
        if (string.IsNullOrEmpty(s))
            return true;

        StringBuilder clean = new(s.Length);
        foreach (char c in s)
        {
            if (char.IsLetterOrDigit(c))
                clean.Append(char.ToLowerInvariant(c));
        }

        char[] chars = clean.ToString().ToCharArray();
        Array.Reverse(chars);
        return clean.ToString() == new string(chars);
    }
}
```

### Python Palindrome Detection Implementations

```python
class PalindromeDetection:
    # Approach 1: Cleaned string + two pointers
    # Time: O(N), Auxiliary Space: O(N), Output Space: O(1)
    def is_palindrome(self, s: str) -> bool:
        clean = "".join(c.lower() for c in s if c.isalnum())
        left, right = 0, len(clean) - 1

        while left < right:
            if clean[left] != clean[right]:
                return False
            left += 1
            right -= 1

        return True

    # Approach 2 (Optimal): In-place two pointers
    # Time: O(N), Auxiliary Space: O(1), Output Space: O(1)
    def is_palindrome_in_place(self, s: str) -> bool:
        left, right = 0, len(s) - 1

        while left < right:
            # Skip non-alphanumeric characters from the left
            while left < right and not s[left].isalnum():
                left += 1

            # Skip non-alphanumeric characters from the right
            while left < right and not s[right].isalnum():
                right -= 1

            # Case-insensitive comparison
            if s[left].lower() != s[right].lower():
                return False

            left += 1
            right -= 1

        return True

    # Approach 3: Recursive palindrome check
    # Time: O(N), Auxiliary Space: O(N) call stack, Output Space: O(1)
    def is_palindrome_recursive(self, s: str, left: int, right: int) -> bool:
        if left >= right:
            return True

        if not s[left].isalnum():
            return self.is_palindrome_recursive(s, left + 1, right)

        if not s[right].isalnum():
            return self.is_palindrome_recursive(s, left, right - 1)

        if s[left].lower() != s[right].lower():
            return False

        return self.is_palindrome_recursive(s, left + 1, right - 1)

    # Approach 4: String reverse
    # Time: O(N), Auxiliary Space: O(N), Output Space: O(1)
    def is_palindrome_reverse(self, s: str) -> bool:
        clean = "".join(c.lower() for c in s if c.isalnum())
        return clean == clean[::-1]


if __name__ == "__main__":
    detector = PalindromeDetection()
    print(detector.is_palindrome_in_place("A man, a plan, a canal: Panama"))  # True
    print(detector.is_palindrome_in_place("race a car"))                       # False
    print(detector.is_palindrome_in_place(" "))                              # True
    print(detector.is_palindrome_in_place("0P"))                               # False
```

### Trace Table: In-Place Two-Pointer Check on `"A man, a plan, a canal: Panama"`

| Step | Left Index | Right Index | `s[left]` (Lower) | `s[right]` (Lower) | Action |
|------|------------|-------------|-------------------|--------------------|--------|
| 0 | `0` | `29` | `'a'` | `'a'` | Match! Move `left -> 1`, `right -> 28` |
| 1 | `1` -> `2` | `28` | `'m'` (skipped `' '`) | `'m'` | Match! Move `left -> 3`, `right -> 27` |
| 2 | `3` | `27` | `'a'` | `'a'` | Match! Move `left -> 4`, `right -> 26` |
| 3 | `4` | `26` | `'n'` | `'n'` | Match! Move `left -> 5`, `right -> 25` |
| ... | ... | ... | ... | ... | Continue skipping `','`, `':'`, `' '` |
| Final | `15` | `15` | `'p'` | `'p'` | `left < right` is false; return `true` |

### Concrete Edge-Case Dry Runs

1. **Empty string `""`:** `left = 0`, `right = -1`. The outer `while (left < right)` loop never executes, and the function immediately returns `true`.
2. **Single character `"a"`:** `left = 0`, `right = 0`. Since `left < right` is false, the loop does not run and returns `true`.
3. **All non-alphanumeric `".,! "`:** `left` advances until `left == right`, the inner comparison sees `s[left]` and `s[right]` at the same index (or `left < right` exits before comparing), and returns `true`.
4. **Digits mixed with letters `"0P"`:** Neither `'0'` nor `'P'` is skipped because both are alphanumeric. `'0' != 'p'`, so it immediately returns `false`.

---

## ⚠️ Common Failure Modes: Day 1

### Failure 1: Forgetting to Skip Non-Alphanumeric Characters

When you forget to skip spaces and punctuation, valid palindromes like `"A man, a plan, a canal: Panama"` fail immediately when `'a'` is compared against `' '`.

```csharp
// ❌ WRONG: Compares spaces and punctuation directly
if (s[left] != s[right]) return false;

// ✅ CORRECT: Skip non-alphanumeric characters while keeping left < right
while (left < right && !char.IsLetterOrDigit(s[left])) left++;
while (left < right && !char.IsLetterOrDigit(s[right])) right--;
```

### Failure 2: Case Sensitivity

Comparing `'A'` with `'a'` without normalizing case causes `"Aba"` to return `false`. Always normalize both characters using `char.ToLowerInvariant` (C#) or `.lower()` (Python).

### Failure 3: Immutable String Concatenation in a Loop

Building a cleaned string with `clean += char.ToLower(c)` in C# allocates a brand-new string on every iteration, turning an `O(N)` algorithm into `O(N^2)`. Always use `StringBuilder` in C# or `"".join(...)` in Python when constructing strings in a loop.

---

## 📊 Palindrome Detection Approaches (Explicit Complexity)

| Approach | Time Complexity | Auxiliary Space | Output Space | Notes |
|----------|-----------------|-----------------|--------------|-------|
| In-place two-pointer | `O(N)` | `O(1)` | `O(1)` | Optimal for interviews and production |
| `StringBuilder` + two-pointer | `O(N)` | `O(N)` | `O(1)` | Simple, but allocates a cleaned copy |
| Reverse string | `O(N)` | `O(N)` | `O(1)` | Cleanest one-liner in Python |
| Recursive two-pointer | `O(N)` | `O(N)` | `O(1)` | Uses `O(N)` call stack frames |

---

## 💾 Real Systems: RNA Secondary Structure

In bioinformatics, RNA strands fold back on themselves when complementary bases form pairs along palindromic regions. Identifying these regions helps researchers predict secondary structure and design targeted drugs. Running an `O(N)` in-place check across millions of sequences completes in seconds, whereas an accidental `O(N^2)` string-building implementation can turn a fast batch job into hours of wasted compute.

---

## 🎯 Key Takeaways: Day 1

1. ✅ **Use in-place two pointers** whenever you only need a boolean palindrome check (`O(N)` time, `O(1)` auxiliary space).
2. ✅ **Guard inner skip loops** with `left < right` so pointers never cross out of bounds on punctuation-only inputs.
3. ✅ **Normalize case** with `ToLowerInvariant` / `.lower()` before comparing.
4. ✅ **Avoid `+=` string concatenation** in C# loops; use `StringBuilder` whenever you must build a new string.

---

## ✅ Day 1 Quiz

**Q1:** Checking if `"A man, a plan, a canal: Panama"` is a palindrome requires:  
A) Comparing with spaces included  
B) Comparing only alphanumeric characters, case-insensitively ✅  
C) Reversing the entire string including punctuation  
D) Checking only the first half  

**Q2:** What is the auxiliary space complexity of the in-place two-pointer palindrome check?  
A) `O(N)` for a new string  
B) `O(1)` ✅  
C) `O(log N)`  
D) `O(N^2)`  

**Q3:** Why does the outer loop use `while (left < right)`?  
A) To skip the first character  
B) To stop as soon as the pointers meet or cross, avoiding redundant self-comparison ✅  
C) To force `N / 2` iterations even on punctuation  
D) To handle only even-length strings  

---
# 🔤 DAY 2: LONGEST PALINDROMIC SUBSTRING

## 🎓 Context: Finding Maximum Palindrome Regions

### Engineering Problem: Longest Palindrome in DNA Sequence

**Real Scenario:**  
Suppose your DNA analysis pipeline needs to locate the longest contiguous palindromic region inside each 500-character sequence across 1 million sequences. A brute-force approach that checks every substring takes roughly 125 million operations per sequence, whereas expanding around centers brings that down to 250,000 operations—a 500x speedup that makes daily batch processing practical.

**The Core Challenge:** How do we find the longest palindromic substring in `O(N^2)` time and `O(1)` auxiliary space without re-verifying the same inner characters repeatedly?

---

## 💡 Mental Model: Expanding Bubble

Imagine blowing a soap bubble from a fixed center point. As long as the character on the left edge matches the character on the right edge, the bubble grows outward by one character on each side. The moment the outer characters mismatch or hit the string boundary, the bubble pops, and you record its maximum width. Because a palindrome can have either a single middle character (like `"bab"`) or a pair of middle characters (like `"bb"`), every index `i` gives you two centers to test: `(i, i)` for odd lengths and `(i, i + 1)` for even lengths.

### From Naive Baseline to Optimal Pattern

1. **Naive Baseline:** Generate every substring `(i, j)` and run a two-pointer palindrome check on each one. There are `N(N + 1) / 2` substrings and each check takes up to `O(N)` time, giving `O(N^3)` total time.
2. **Where the Bottleneck Is:** When checking `"ababa"`, we check `"bab"` from scratch and then check `"ababa"` from scratch, wasting work on the inner `"bab"` that we already know is symmetric.
3. **Pattern Pivot (Expand Around Center):** Instead of picking endpoints `(i, j)` and walking inward, pick a center and walk outward. There are only `2N - 1` centers, and each expansion takes at most `O(N)` steps, reducing total time to `O(N^2)` with `O(1)` auxiliary space. (Alternatively, 2D DP stores whether `s[i..j]` is a palindrome in `O(N^2)` time and `O(N^2)` auxiliary space.)
4. **Visual Proof & Why It Works:** Every palindrome has a unique center. By testing all `N` single-character centers and `N - 1` between-character centers, we are guaranteed to visit the center of the longest palindrome. During each expansion, the moment `s[left] != s[right]`, no larger palindrome with that same center can exist, so stopping immediately is 100% safe.

---

## 🗣️ What to Say Out Loud (Interview Talk Track)

> *"A brute-force solution would enumerate all `O(N^2)` substrings and verify each in `O(N)` time, leading to `O(N^3)` overall. The bottleneck is that we repeatedly re-check the same inner substrings. Instead, I can flip the direction and expand outward from each of the `2N - 1` possible centers—handling both odd-length centers at `(i, i)` and even-length centers at `(i, i + 1)`. That gives us `O(N^2)` time and `O(1)` auxiliary space (excluding the returned substring)."*

---

## 🔧 Mechanics: Longest Palindromic Substring Implementations

### C# Longest Palindrome Approaches

```csharp
using System;

public class LongestPalindrome
{
    // Approach 1 (Optimal Space): Expand Around Center
    // Time: O(N^2), Auxiliary Space: O(1) (tracks indices), Output Space: O(K) for returned substring
    public string LongestPalindromeExpandCenter(string s)
    {
        if (string.IsNullOrEmpty(s))
            return "";

        int bestStart = 0;
        int bestLen = 1;

        for (int i = 0; i < s.Length; i++)
        {
            // Odd-length palindromes centered at character i
            int lenOdd = ExpandLength(s, i, i);
            // Even-length palindromes centered between i and i + 1
            int lenEven = ExpandLength(s, i, i + 1);

            int currentBest = Math.Max(lenOdd, lenEven);
            if (currentBest > bestLen)
            {
                bestLen = currentBest;
                // Compute start index directly from center i and palindrome length
                bestStart = i - (currentBest - 1) / 2;
            }
        }

        return s.Substring(bestStart, bestLen);
    }

    private int ExpandLength(string s, int left, int right)
    {
        // Expand outward while characters match and indices remain in bounds
        while (left >= 0 && right < s.Length && s[left] == s[right])
        {
            left--;
            right++;
        }

        // Subtract 1 extra step because left and right moved one past the valid bounds
        return right - left - 1;
    }

    // Approach 2: Dynamic Programming
    // Time: O(N^2), Auxiliary Space: O(N^2), Output Space: O(K)
    public string LongestPalindromeDP(string s)
    {
        if (string.IsNullOrEmpty(s))
            return "";

        int n = s.Length;
        bool[,] dp = new bool[n, n];
        int startIdx = 0;
        int maxLength = 1;

        // Every single character is a palindrome of length 1
        for (int i = 0; i < n; i++)
            dp[i, i] = true;

        // Check all 2-character substrings
        for (int i = 0; i < n - 1; i++)
        {
            if (s[i] == s[i + 1])
            {
                dp[i, i + 1] = true;
                startIdx = i;
                maxLength = 2;
            }
        }

        // Build up substrings of length 3 through n using smaller solved subproblems
        for (int len = 3; len <= n; len++)
        {
            for (int i = 0; i <= n - len; i++)
            {
                int j = i + len - 1;
                if (s[i] == s[j] && dp[i + 1, j - 1])
                {
                    dp[i, j] = true;
                    startIdx = i;
                    maxLength = len;
                }
            }
        }

        return s.Substring(startIdx, maxLength);
    }

    // Approach 3: Brute Force Baseline
    // Time: O(N^3), Auxiliary Space: O(1), Output Space: O(K)
    public string LongestPalindromeBruteForce(string s)
    {
        if (string.IsNullOrEmpty(s))
            return "";

        int bestStart = 0;
        int bestLen = 1;

        for (int i = 0; i < s.Length; i++)
        {
            for (int j = i; j < s.Length; j++)
            {
                if (j - i + 1 > bestLen && IsRangePalindrome(s, i, j))
                {
                    bestStart = i;
                    bestLen = j - i + 1;
                }
            }
        }

        return s.Substring(bestStart, bestLen);
    }

    private bool IsRangePalindrome(string s, int left, int right)
    {
        while (left < right)
        {
            if (s[left] != s[right])
                return false;
            left++;
            right--;
        }
        return true;
    }
}
```

### Python Longest Palindrome Approaches

```python
class LongestPalindrome:
    # Approach 1 (Optimal Space): Expand Around Center
    # Time: O(N^2), Auxiliary Space: O(1), Output Space: O(K)
    def longest_palindrome_expand_center(self, s: str) -> str:
        if not s:
            return ""

        best_start = 0
        best_len = 1

        for i in range(len(s)):
            len_odd = self._expand_length(s, i, i)
            len_even = self._expand_length(s, i, i + 1)

            current_best = max(len_odd, len_even)
            if current_best > best_len:
                best_len = current_best
                best_start = i - (current_best - 1) // 2

        return s[best_start : best_start + best_len]

    def _expand_length(self, s: str, left: int, right: int) -> int:
        # Expand outward while characters match and stay in bounds
        while left >= 0 and right < len(s) and s[left] == s[right]:
            left -= 1
            right += 1

        # left and right moved one step past the valid palindrome bounds
        return right - left - 1

    # Approach 2: Dynamic Programming
    # Time: O(N^2), Auxiliary Space: O(N^2), Output Space: O(K)
    def longest_palindrome_dp(self, s: str) -> str:
        if not s:
            return ""

        n = len(s)
        dp = [[False] * n for _ in range(n)]
        start_idx = 0
        max_length = 1

        for i in range(n):
            dp[i][i] = True

        for i in range(n - 1):
            if s[i] == s[i + 1]:
                dp[i][i + 1] = True
                start_idx = i
                max_length = 2

        for length in range(3, n + 1):
            for i in range(n - length + 1):
                j = i + length - 1
                if s[i] == s[j] and dp[i + 1][j - 1]:
                    dp[i][j] = True
                    start_idx = i
                    max_length = length

        return s[start_idx : start_idx + max_length]

    # Approach 3: Brute Force Baseline
    # Time: O(N^3), Auxiliary Space: O(1), Output Space: O(K)
    def longest_palindrome_brute_force(self, s: str) -> str:
        if not s:
            return ""

        longest = s[0]
        for i in range(len(s)):
            for j in range(i, len(s)):
                sub = s[i : j + 1]
                if sub == sub[::-1] and len(sub) > len(longest):
                    longest = sub

        return longest


if __name__ == "__main__":
    solver = LongestPalindrome()
    print(solver.longest_palindrome_expand_center("babad"))  # "bab" or "aba"
    print(solver.longest_palindrome_expand_center("cbbd"))   # "bb"
```

### Trace Table: Expand Around Center on `"babad"`

| Center `i` | Type | Initial `(left, right)` | Expansion Steps | Max Length | Best Substring So Far |
|------------|------|-------------------------|-----------------|------------|------------------------|
| `0` (`'b'`) | Odd | `(0, 0)` | `'b' == 'b'`, then `(-1, 1)` stops | `1` | `"b"` |
| `0` | Even | `(0, 1)` | `'b' != 'a'` stops | `0` | `"b"` |
| `1` (`'a'`) | Odd | `(1, 1)` | `'a'=='a'` -> `(0, 2)`: `'b'=='b'` -> `(-1, 3)` stops | `3` | `"bab"` |
| `1` | Even | `(1, 2)` | `'a' != 'b'` stops | `0` | `"bab"` |
| `2` (`'b'`) | Odd | `(2, 2)` | `'b'=='b'` -> `(1, 3)`: `'a'=='a'` -> `(0, 4)`: `'b'!='d'` stops | `3` | `"bab"` |
| `3` (`'a'`) | Odd / Even | `(3, 3)` / `(3, 4)` | Length `1` / `0` | `1` | `"bab"` |
| `4` (`'d'`) | Odd / Even | `(4, 4)` / `(4, 5)` | Length `1` / `0` | `1` | `"bab"` |

### Concrete Edge-Case Dry Runs

1. **Empty string `""`:** The guard `if (string.IsNullOrEmpty(s))` returns `""` immediately.
2. **Single character `"a"`:** `bestStart = 0`, `bestLen = 1`. The loop runs at `i = 0`, finds `lenOdd = 1` and `lenEven = 0`, and returns `"a"`.
3. **Even-length palindrome `"cbbd"`:** At `i = 1`, odd expansion gives `1`, while even expansion `(1, 2)` matches `'b' == 'b'` and returns length `2`, updating `bestStart = 1 - (2 - 1) / 2 = 1`, returning `"bb"`.
4. **All identical characters `"aaaa"`:** At `i = 1`, even expansion `(1, 2)` expands to `(-1, 4)` with length `4`, returning `"aaaa"`.

---

## ⚠️ Common Failure Modes: Day 2

### Failure 1: Missing Even-Length Palindromes

If you only expand from `(i, i)`, you will miss every even-length palindrome such as `"bb"` or `"abba"`. Always expand from both `(i, i)` and `(i, i + 1)`.

### Failure 2: Off-by-One Substring Extraction After Expansion

When the expansion `while` loop terminates, `left` and `right` have already stepped **one position past** the valid palindrome boundaries. Therefore, the valid palindrome spans `[left + 1 ... right - 1]`, which has length `(right - 1) - (left + 1) + 1 = right - left - 1`.

```csharp
// ❌ WRONG: left and right are outside the palindrome
return s.Substring(left, right - left);

// ✅ CORRECT: Adjust both endpoints inward by 1
return right - left - 1; // Length of s[left + 1 .. right - 1]
```

### Failure 3: Forgetting DP Base Cases

In the 2D DP table, if you forget to initialize `dp[i, i] = true` (length 1) and check `dp[i, i + 1]` (length 2) before running the `len >= 3` loop, every cell remains `false` and single-character inputs return `""`.

---

## 📊 Longest Palindrome Approaches Comparison

| Approach | Time Complexity | Auxiliary Space | Output Space | Best For |
|----------|-----------------|-----------------|--------------|----------|
| Brute force | `O(N^3)` | `O(1)` | `O(K)` | Baseline comparison only |
| Expand around center | `O(N^2)` | `O(1)` | `O(K)` | Interviews and optimal space |
| 2D Dynamic Programming | `O(N^2)` | `O(N^2)` | `O(K)` | Problems that reuse palindrome queries |
| Manacher's Algorithm | `O(N)` | `O(N)` | `O(K)` | Extreme-scale competitive programming |

---

## 💾 Real Systems: Text Editor Palindrome Highlighter

When a linguistic or bioinformatics editor highlights the longest palindromic sequence inside a document, an `O(N^3)` scan on a few thousand characters freezes the UI thread. Switching to `O(N^2)` center expansion keeps interactions instantaneous while consuming `O(1)` extra working memory.

---

## 🎯 Key Takeaways: Day 2

1. ✅ **Expand around center** solves Longest Palindromic Substring in `O(N^2)` time and `O(1)` auxiliary space.
2. ✅ **Test both center parities** (`(i, i)` and `(i, i + 1)`) at every index.
3. ✅ **Remember the `+ 1` / `- 1` adjustment** after the expansion loop overshoots by one step on each side.

---

## ✅ Day 2 Quiz

**Q1:** To find the longest palindromic substring in `"babad"` with `O(1)` auxiliary space, which approach should you choose?  
A) Check all substrings (`O(N^3)`)  
B) Expand around center (`O(N^2)` time, `O(1)` auxiliary space) ✅  
C) 2D Dynamic Programming (`O(N^2)` auxiliary space)  
D) Sort the characters first  

**Q2:** When expanding around center at index `i`, you must test:  
A) Only `(i, i)`  
B) Only `(i, i + 1)`  
C) Both `(i, i)` and `(i, i + 1)` ✅  
D) Only the midpoint of the string  

**Q3:** When the expansion `while` loop exits, where do `left` and `right` point?  
A) Directly on the palindrome's first and last characters  
B) One step outside the valid palindrome on both sides ✅  
C) Both at index `0`  
D) At the midpoint  

---
# 🧩 DAY 3: SUBSTRING OPERATIONS AND PATTERNS

## 🎓 Context: Extracting and Comparing Substrings

### Engineering Problem: Finding Similar Substrings Across Documents

**Real Scenario:**  
Imagine building a plagiarism detection engine that compares a 10,000-character submission against 1 million reference documents. You need to extract candidate substrings, locate pattern matches rapidly, and measure the longest shared contiguous passage without falling into an `O(N^4)` nested-loop bottleneck.

**The Core Challenge:** How do we slide through substrings and compare them efficiently in `O(N + M)` average time instead of re-comparing every character from scratch?

---

## 💡 Mental Model: Substring as a Sliding Window

Think of a substring as a fixed-width magnifying glass sliding one character at a time across a strip of text. As the window shifts right by one position, only one character enters on the right and one character leaves on the left. Instead of re-reading all `M` characters inside the glass at every step, a **rolling hash** updates the window's numeric fingerprint in `O(1)` time by subtracting the outgoing character's contribution and adding the incoming character's contribution.

### From Naive Baseline to Optimal Pattern

1. **Naive Baseline:** Slide a window of length `M` across the `N`-character text and compare all `M` characters at each position. This takes `O(N * M)` time in the worst case.
2. **Where the Bottleneck Is:** When a mismatch happens near the end of a long pattern, we throw away all work and re-compare overlapping characters from scratch at `i + 1`.
3. **Pattern Pivot (Rolling Hash / Rabin-Karp & 2D DP):**
   - For **exact pattern search**, compute a rolling hash of the pattern and the current window so we only run a character-by-character verification when the hashes match (`O(N + M)` average time, `O(1)` auxiliary space).
   - For **longest common substring** between two strings of lengths `N` and `M`, use 2D Dynamic Programming where `dp[i, j]` stores the length of the longest common suffix ending at `s1[i - 1]` and `s2[j - 1]`.
4. **Visual Proof & Why It Works:** Because rolling hash is deterministic, any true match *must* produce the exact same hash (`patternHash == textHash`), so skipping positions where hashes differ can never miss a valid occurrence. Conversely, when hashes do match, verifying the `M` characters eliminates false positives caused by hash collisions.

---

## 🗣️ What to Say Out Loud (Interview Talk Track)

> *"For exact substring search, the naive sliding-window baseline compares up to `M` characters at each of the `N - M + 1` positions, taking `O(N * M)` time and `O(1)` auxiliary space. To avoid re-comparing overlapping characters at every shift, I can maintain a rolling hash (Rabin-Karp) over the current window in `O(1)` per step, and only verify characters when the hashes match. That brings average time down to `O(N + M)` with `O(1)` auxiliary space, while still guaranteeing 100% accuracy."*

---

## 🔧 Mechanics: Substring Operations Implementations

### C# Substring Operations

```csharp
using System;
using System.Collections.Generic;

public class SubstringOperations
{
    // Operation 1: Generate all substrings
    // Time: O(N^3) due to substring allocation, Auxiliary Space: O(1), Output Space: O(N^3) total chars
    public List<string> GetAllSubstrings(string s)
    {
        List<string> substrings = new();
        if (string.IsNullOrEmpty(s))
            return substrings;

        for (int i = 0; i < s.Length; i++)
        {
            for (int j = i + 1; j <= s.Length; j++)
            {
                substrings.Add(s.Substring(i, j - i));
            }
        }

        return substrings;
    }

    // Operation 2: Find all unique substrings
    // Time: O(N^3), Auxiliary Space: O(1), Output Space: O(N^3) worst-case
    public HashSet<string> GetUniqueSubstrings(string s)
    {
        HashSet<string> unique = new();
        if (string.IsNullOrEmpty(s))
            return unique;

        for (int i = 0; i < s.Length; i++)
        {
            for (int j = i + 1; j <= s.Length; j++)
            {
                unique.Add(s.Substring(i, j - i));
            }
        }

        return unique;
    }

    // Operation 3: Longest common substring of two strings
    // Time: O(N * M), Auxiliary Space: O(N * M), Output Space: O(K)
    public string LongestCommonSubstring(string s1, string s2)
    {
        if (string.IsNullOrEmpty(s1) || string.IsNullOrEmpty(s2))
            return "";

        // dp[i, j] = length of common substring ending at s1[i - 1] and s2[j - 1]
        int[,] dp = new int[s1.Length + 1, s2.Length + 1];
        int maxLength = 0;
        int endIdx = 0;

        for (int i = 1; i <= s1.Length; i++)
        {
            for (int j = 1; j <= s2.Length; j++)
            {
                if (s1[i - 1] == s2[j - 1])
                {
                    dp[i, j] = dp[i - 1, j - 1] + 1;
                    if (dp[i, j] > maxLength)
                    {
                        maxLength = dp[i, j];
                        endIdx = i;
                    }
                }
            }
        }

        return s1.Substring(endIdx - maxLength, maxLength);
    }

    // Operation 4: Check if s2 is a rotation of s1
    // Time: O(N), Auxiliary Space: O(N) for combined string, Output Space: O(1)
    public bool IsRotation(string s1, string s2)
    {
        if (s1 == null || s2 == null || s1.Length != s2.Length)
            return false;

        if (s1.Length == 0)
            return true;

        // Every rotation of s1 appears as a contiguous substring inside s1 + s1
        string combined = s1 + s1;
        return combined.Contains(s2, StringComparison.Ordinal);
    }

    // Operation 5: Naive pattern search
    // Time: O(N * M), Auxiliary Space: O(1), Output Space: O(K) for matched indices
    public List<int> FindAllOccurrences(string text, string pattern)
    {
        List<int> positions = new();
        if (string.IsNullOrEmpty(pattern) || pattern.Length > text.Length)
            return positions;

        for (int i = 0; i <= text.Length - pattern.Length; i++)
        {
            bool match = true;
            for (int j = 0; j < pattern.Length; j++)
            {
                if (text[i + j] != pattern[j])
                {
                    match = false;
                    break;
                }
            }

            if (match)
                positions.Add(i);
        }

        return positions;
    }

    // Operation 6: Rolling hash pattern search (Rabin-Karp)
    // Time: O(N + M) average / O(N * M) worst-case, Auxiliary Space: O(1), Output Space: O(K)
    public List<int> FindAllOccurrencesHash(string text, string pattern)
    {
        List<int> positions = new();
        if (string.IsNullOrEmpty(pattern) || pattern.Length > text.Length)
            return positions;

        const int BASE = 256;
        const int MOD = 1_000_000_007;

        long patternHash = 0;
        long textHash = 0;
        long pow = 1;

        for (int i = 0; i < pattern.Length; i++)
        {
            patternHash = (patternHash * BASE + pattern[i]) % MOD;
            textHash = (textHash * BASE + text[i]) % MOD;

            if (i < pattern.Length - 1)
                pow = (pow * BASE) % MOD;
        }

        for (int i = 0; i <= text.Length - pattern.Length; i++)
        {
            if (patternHash == textHash)
            {
                // Always verify actual characters to guard against hash collisions
                bool match = true;
                for (int j = 0; j < pattern.Length; j++)
                {
                    if (text[i + j] != pattern[j])
                    {
                        match = false;
                        break;
                    }
                }

                if (match)
                    positions.Add(i);
            }

            // Roll the hash forward by removing text[i] and adding text[i + pattern.Length]
            if (i < text.Length - pattern.Length)
            {
                textHash = (textHash - text[i] * pow) % MOD;
                if (textHash < 0)
                    textHash += MOD;

                textHash = (textHash * BASE + text[i + pattern.Length]) % MOD;
            }
        }

        return positions;
    }
}
```

### Python Substring Operations

```python
class SubstringOperations:
    # Operation 1: Generate all substrings
    # Time: O(N^3), Auxiliary Space: O(1), Output Space: O(N^3)
    def get_all_substrings(self, s: str) -> list[str]:
        substrings: list[str] = []
        for i in range(len(s)):
            for j in range(i + 1, len(s) + 1):
                substrings.append(s[i:j])
        return substrings

    # Operation 2: Find all unique substrings
    # Time: O(N^3), Auxiliary Space: O(1), Output Space: O(N^3)
    def get_unique_substrings(self, s: str) -> set[str]:
        unique: set[str] = set()
        for i in range(len(s)):
            for j in range(i + 1, len(s) + 1):
                unique.add(s[i:j])
        return unique

    # Operation 3: Longest common substring of two strings
    # Time: O(N * M), Auxiliary Space: O(N * M), Output Space: O(K)
    def longest_common_substring(self, s1: str, s2: str) -> str:
        if not s1 or not s2:
            return ""

        dp = [[0] * (len(s2) + 1) for _ in range(len(s1) + 1)]
        max_length = 0
        end_idx = 0

        for i in range(1, len(s1) + 1):
            for j in range(1, len(s2) + 1):
                if s1[i - 1] == s2[j - 1]:
                    dp[i][j] = dp[i - 1][j - 1] + 1
                    if dp[i][j] > max_length:
                        max_length = dp[i][j]
                        end_idx = i

        return s1[end_idx - max_length : end_idx]

    # Operation 4: Check if s2 is a rotation of s1
    # Time: O(N), Auxiliary Space: O(N), Output Space: O(1)
    def is_rotation(self, s1: str, s2: str) -> bool:
        if len(s1) != len(s2):
            return False
        return s2 in (s1 + s1)

    # Operation 5: Naive pattern search
    # Time: O(N * M), Auxiliary Space: O(1), Output Space: O(K)
    def find_all_occurrences(self, text: str, pattern: str) -> list[int]:
        if not pattern or len(pattern) > len(text):
            return []

        positions: list[int] = []
        for i in range(len(text) - len(pattern) + 1):
            if text[i : i + len(pattern)] == pattern:
                positions.append(i)
        return positions

    # Operation 6: Rolling hash pattern search (Rabin-Karp)
    # Time: O(N + M) average, Auxiliary Space: O(1), Output Space: O(K)
    def find_all_occurrences_hash(self, text: str, pattern: str) -> list[int]:
        if not pattern or len(pattern) > len(text):
            return []

        positions: list[int] = []
        base = 256
        mod = 1_000_000_007
        m = len(pattern)
        n = len(text)

        pattern_hash = 0
        text_hash = 0
        power = 1

        for i in range(m):
            pattern_hash = (pattern_hash * base + ord(pattern[i])) % mod
            text_hash = (text_hash * base + ord(text[i])) % mod
            if i < m - 1:
                power = (power * base) % mod

        for i in range(n - m + 1):
            if pattern_hash == text_hash:
                if text[i : i + m] == pattern:
                    positions.append(i)

            if i < n - m:
                text_hash = (
                    (text_hash - ord(text[i]) * power) * base + ord(text[i + m])
                ) % mod

        return positions


if __name__ == "__main__":
    ops = SubstringOperations()
    print(ops.get_all_substrings("abc"))                      # ['a', 'ab', 'abc', 'b', 'bc', 'c']
    print(ops.longest_common_substring("abcdef", "xyzabc"))   # 'abc'
    print(ops.is_rotation("abcd", "cdab"))                    # True
    print(ops.find_all_occurrences_hash("ababab", "ab"))      # [0, 2, 4]
```

### Trace Table: Generating All Substrings of `"abc"`

| Start `i` | End `j` (Exclusive) | Length (`j - i`) | Substring | Result Index |
|-----------|---------------------|------------------|-----------|--------------|
| `0` | `1` | `1` | `"a"` | `0` |
| `0` | `2` | `2` | `"ab"` | `1` |
| `0` | `3` | `3` | `"abc"` | `2` |
| `1` | `2` | `1` | `"b"` | `3` |
| `1` | `3` | `2` | `"bc"` | `4` |
| `2` | `3` | `1` | `"c"` | `5` |

For any string of length `N`, there are `N(N + 1) / 2` non-empty substrings.

### Concrete Edge-Case Dry Runs

1. **Empty pattern `""` or `pattern.Length > text.Length`:** Guard clauses return `[]` immediately without entering the rolling-hash loop or indexing out of bounds.
2. **All identical characters `"aaaa"` with pattern `"aa"`:** `patternHash == textHash` at indices `0`, `1`, and `2`. Each position passes character verification and returns `[0, 1, 2]`.
3. **No match found (`text = "abcdef"`, `pattern = "xyz"`):** Hash mismatches at every window (or a rare collision fails the character check), returning `[]`.
4. **Rotation check with unequal lengths (`"abc"`, `"ab"`):** `s1.Length != s2.Length` returns `false` before allocating `s1 + s1`.

---

## ⚠️ Common Failure Modes: Day 3

### Failure 1: Off-by-One Substring Bounds

In C#, `s.Substring(startIndex, length)` takes a **length** as its second argument, whereas Python's `s[i:j]` takes an **exclusive end index**. Mixing those two up causes `ArgumentOutOfRangeException` in C#.

```csharp
// ❌ WRONG: Passing end index j as the length argument
substrings.Add(s.Substring(i, j));

// ✅ CORRECT: Length is (j - i) when j is exclusive
substrings.Add(s.Substring(i, j - i));
```

### Failure 2: Trusting a Rolling Hash Without Character Verification

Two different strings can produce the same hash modulo `MOD`. If you skip the character-by-character verification when `patternHash == textHash`, hash collisions will silently produce false positives.

### Failure 3: Negative Modulo in C# Rolling Hash

In C#, the `%` operator can return a negative remainder when `textHash - text[i] * pow` is negative. Always add `MOD` when `textHash < 0` before multiplying by `BASE`.

---

## 📊 Substring Operations Complexity (Explicit Breakdown)

| Operation | Time Complexity | Auxiliary Space | Output Space | Notes |
|-----------|-----------------|-----------------|--------------|-------|
| Generate all substrings | `O(N^3)` | `O(1)` | `O(N^3)` | `N(N+1)/2` strings of average length `N/3` |
| Naive pattern search | `O(N * M)` | `O(1)` | `O(K)` | `K` = number of matches |
| Rolling hash search | `O(N + M)` avg | `O(1)` | `O(K)` | `O(N * M)` worst-case on collisions |
| Longest common substring (DP) | `O(N * M)` | `O(N * M)` | `O(L)` | `L` = length of longest common substring |
| Rotation check (`s1 + s1`) | `O(N)` | `O(N)` | `O(1)` | Allocates `s1 + s1` |

---

## 💾 Real Systems: Plagiarism Detection

Document similarity engines extract fixed-length `k`-word or `k`-character windows ("shingles"), hash each window with a rolling hash, and index those fingerprints in a hash set. Comparing hashes in `O(1)` instead of comparing raw text windows lets systems scan millions of documents per day.

---

## 🎯 Key Takeaways: Day 3

1. ✅ **Use a rolling hash** to turn `O(N * M)` substring search into `O(N + M)` average time.
2. ✅ **Always verify character-by-character** after a hash match to prevent collision false positives.
3. ✅ **Use 2D DP** (`dp[i, j]`) to find the longest common substring between two strings in `O(N * M)` time.
4. ✅ **Check string rotations in `O(N)`** by testing whether `s2` is a substring of `s1 + s1` (after checking equal lengths).

---

## ✅ Day 3 Quiz

**Q1:** How many non-empty substrings does a string of length `N` have?  
A) `N`  
B) `N^2`  
C) `N(N + 1) / 2` ✅  
D) `2^N`  

**Q2:** What is the average time complexity of finding a pattern of length `M` in a text of length `N` using Rabin-Karp rolling hash?  
A) `O(N * M)` always  
B) `O(N + M)` average ✅  
C) `O(log N)`  
D) `O(N^2)`  

**Q3:** When `patternHash == textHash` in Rabin-Karp, what must you do next?  
A) Immediately record a match without checking characters  
B) Verify the characters in the window to rule out a hash collision ✅  
C) Reset the hash to `0`  
D) Return immediately  

---
# 🔵 DAY 4: PARENTHESES MATCHING AND PARSING

## 🎓 Context: Validating Nested Structures

### Engineering Problem: Code Parser Validation

**Real Scenario:**  
Every modern IDE and compiler must validate nested brackets—`(...)`, `[...]`, and `{...}`—in real time as you type. A single misplaced bracket like `"{[}]"` breaks syntax parsing, yet re-scanning the entire file on every keystroke with multi-pass string replacement would feel sluggish on large source files.

**The Core Challenge:** How do we validate arbitrary levels of nested brackets in a single `O(N)` pass?

### Parentheses Matching Rules

A bracket string is valid if every opening bracket is closed by a bracket of the **same type** in the **reverse order** it was opened, and no unclosed brackets remain at the end. For example, `"([{}])"` is valid, whereas `"(]"` (wrong type), `"([)]"` (wrong nesting order), `"(("` (unclosed), and `"())"` (extra closing bracket) are all invalid.

---

## 💡 Mental Model: Stack as a Bracket Container

Think of a **stack** as a spring-loaded plate dispenser. Whenever you see an opening bracket (`'('`, `'['`, or `'{'`), you push it onto the top of the stack. Whenever you see a closing bracket, the **most recently opened** bracket sitting at the top of the stack *must* be its matching partner—otherwise, the nesting is broken. If it matches, you pop it off the stack and keep going. At the end of the string, the stack must be completely empty.

### From Naive Baseline to Optimal Pattern

1. **Naive Baseline:** Repeatedly scan the string and delete adjacent matching pairs (`"()"`, `"[]"`, `"{}"`) until no more pairs can be removed. If the string becomes empty, it was valid. Each pass takes `O(N)` and you may need up to `N / 2` passes, costing `O(N^2)` time.
2. **Where the Bottleneck Is:** Re-scanning the entire string from the beginning after removing each innermost pair wastes linear work.
3. **Pattern Pivot (LIFO Stack / Balance Counter):**
   - For **multiple bracket types** (`()`, `[]`, `{}`), push opening brackets onto a **Stack** so the most recent unclosed opener is always accessible in `O(1)` time.
   - For a **single bracket type** (`(` and `)` only), you do not even need a stack—a single integer `openCount` achieves `O(1)` auxiliary space!
4. **Visual Proof & Why It Works:** At any index, the stack holds all currently open, unmatched brackets in order from outermost (bottom) to innermost (top). Because a valid inner expression must close before any outer expression can close, a closing bracket can only ever pair with the top of the stack. If the stack is empty or the top doesn't match, no valid pairing is possible.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    A["🔍 Next Char c"] --> B{"Open Bracket?"}
    B -->|"Yes: ( [ {"| C["📥 Push c onto Stack"]
    B -->|"No: ) ] }"| D{"Stack Empty or<br/>Top Mismatches c?"}
    D -->|"Yes"| E["❌ Return False"]
    D -->|"No"| F["📤 Pop Top Bracket"]
    C --> G{"More Chars?"}
    F --> G
    G -->|"Yes"| A
    G -->|"No"| H{"Stack Empty?"}
    H -->|"Yes"| I["✅ Valid"]
    H -->|"No"| E
    style A fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style E fill:#ffebee,stroke:#c62828,color:#b71c1c
    style I fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

---

## 🗣️ What to Say Out Loud (Interview Talk Track)

> *"A naive approach would repeatedly strip adjacent `'()'`, `'[]'`, and `'{}'` pairs until none remain, which takes `O(N^2)` time. Instead, because valid brackets follow Last-In, First-Out (LIFO) nesting, I can use a stack in a single `O(N)` pass. I'll push opening brackets onto the stack, and on each closing bracket I'll check that the stack isn't empty and that its top matches. At the end, the string is valid if and only if the stack is empty. That gives `O(N)` time and `O(N)` auxiliary space."*

---

## 🔧 Mechanics: Parentheses Validation Implementations

### C# Parentheses Matching

```csharp
using System;
using System.Collections.Generic;

public class ParenthesesValidator
{
    // Approach 1: Validate nested brackets using a Stack
    // Time: O(N), Auxiliary Space: O(N), Output Space: O(1)
    public bool IsValid(string s)
    {
        if (string.IsNullOrEmpty(s))
            return true;

        Stack<char> stack = new();

        foreach (char c in s)
        {
            if (c == '(' || c == '[' || c == '{')
            {
                stack.Push(c);
            }
            else if (c == ')' || c == ']' || c == '}')
            {
                // A closing bracket with an empty stack has no matching opener
                if (stack.Count == 0)
                    return false;

                char open = stack.Pop();
                if (!IsMatchingPair(open, c))
                    return false;
            }
            // Non-bracket characters are ignored safely
        }

        // Valid only if every opening bracket was closed
        return stack.Count == 0;
    }

    private bool IsMatchingPair(char open, char close)
    {
        return (open == '(' && close == ')') ||
               (open == '[' && close == ']') ||
               (open == '{' && close == '}');
    }

    // Approach 2: Minimum removals to make '(' / ')' valid
    // Time: O(N), Auxiliary Space: O(1), Output Space: O(1)
    public int MinRemovalsToValid(string s)
    {
        int open = 0;
        int removals = 0;

        foreach (char c in s)
        {
            if (c == '(')
            {
                open++;
            }
            else if (c == ')')
            {
                if (open > 0)
                    open--;
                else
                    removals++; // Unmatched ')' must be removed
            }
        }

        return removals + open;
    }

    // Approach 3: Count unmatched '(' and ')'
    // Time: O(N), Auxiliary Space: O(1), Output Space: O(1)
    public (int UnmatchedOpen, int UnmatchedClose) CountUnmatched(string s)
    {
        int unmatchedOpen = 0;
        int unmatchedClose = 0;

        foreach (char c in s)
        {
            if (c == '(')
            {
                unmatchedOpen++;
            }
            else if (c == ')')
            {
                if (unmatchedOpen > 0)
                    unmatchedOpen--;
                else
                    unmatchedClose++;
            }
        }

        return (unmatchedOpen, unmatchedClose);
    }

    // Approach 4: Minimum insertions to make '(' / ')' valid
    // Time: O(N), Auxiliary Space: O(1), Output Space: O(1)
    public int MinInsertionsToValid(string s)
    {
        int open = 0;
        int insertions = 0;

        foreach (char c in s)
        {
            if (c == '(')
            {
                open++;
            }
            else if (c == ')')
            {
                if (open > 0)
                    open--;
                else
                    insertions++; // Need one '(' before this ')'
            }
        }

        return insertions + open;
    }

    // Approach 5: Generate all valid combinations of N pairs
    // Time: O(4^N / sqrt(N)) (Catalan), Auxiliary Space: O(N) recursion depth, Output Space: O(N * C_N)
    public List<string> GenerateValidCombinations(int n)
    {
        List<string> result = new();
        GenerateHelper(result, "", 0, 0, n);
        return result;
    }

    private void GenerateHelper(List<string> result, string current, int open, int close, int max)
    {
        if (close == max)
        {
            result.Add(current);
            return;
        }

        if (open < max)
            GenerateHelper(result, current + "(", open + 1, close, max);

        if (close < open)
            GenerateHelper(result, current + ")", open, close + 1, max);
    }
}
```

### Python Parentheses Matching

```python
class ParenthesesValidator:
    _MATCHING = {")": "(", "]": "[", "}": "{"}
    _OPENS = {"(", "[", "{"}

    # Approach 1: Validate nested brackets using a stack
    # Time: O(N), Auxiliary Space: O(N), Output Space: O(1)
    def is_valid(self, s: str) -> bool:
        stack: list[str] = []

        for c in s:
            if c in self._OPENS:
                stack.append(c)
            elif c in self._MATCHING:
                if not stack or stack.pop() != self._MATCHING[c]:
                    return False

        return len(stack) == 0

    # Approach 2: Minimum removals to make '(' / ')' valid
    # Time: O(N), Auxiliary Space: O(1), Output Space: O(1)
    def min_removals_to_valid(self, s: str) -> int:
        open_count = 0
        removals = 0

        for c in s:
            if c == "(":
                open_count += 1
            elif c == ")":
                if open_count > 0:
                    open_count -= 1
                else:
                    removals += 1

        return removals + open_count

    # Approach 3: Count unmatched '(' and ')'
    # Time: O(N), Auxiliary Space: O(1), Output Space: O(1)
    def count_unmatched(self, s: str) -> tuple[int, int]:
        unmatched_open = 0
        unmatched_close = 0

        for c in s:
            if c == "(":
                unmatched_open += 1
            elif c == ")":
                if unmatched_open > 0:
                    unmatched_open -= 1
                else:
                    unmatched_close += 1

        return unmatched_open, unmatched_close

    # Approach 4: Minimum insertions to make '(' / ')' valid
    # Time: O(N), Auxiliary Space: O(1), Output Space: O(1)
    def min_insertions_to_valid(self, s: str) -> int:
        open_count = 0
        insertions = 0

        for c in s:
            if c == "(":
                open_count += 1
            elif c == ")":
                if open_count > 0:
                    open_count -= 1
                else:
                    insertions += 1

        return insertions + open_count

    # Approach 5: Generate all valid combinations of n pairs
    # Time: O(4^n / sqrt(n)), Auxiliary Space: O(n), Output Space: O(n * C_n)
    def generate_valid_combinations(self, n: int) -> list[str]:
        result: list[str] = []

        def backtrack(current: list[str], open_count: int, close_count: int) -> None:
            if close_count == n:
                result.append("".join(current))
                return

            if open_count < n:
                current.append("(")
                backtrack(current, open_count + 1, close_count)
                current.pop()

            if close_count < open_count:
                current.append(")")
                backtrack(current, open_count, close_count + 1)
                current.pop()

        backtrack([], 0, 0)
        return result


if __name__ == "__main__":
    validator = ParenthesesValidator()
    print(validator.is_valid("()"))                  # True
    print(validator.is_valid("()[]{}"))              # True
    print(validator.is_valid("([)]"))                # False
    print(validator.is_valid("{[]}"))                # True
    print(validator.min_removals_to_valid(")))((()"))  # 4
    print(validator.count_unmatched("((())"))        # (1, 0)
    print(validator.generate_valid_combinations(2))  # ['(())', '()()']
```

### Trace Table: Validating `"([)]"`

| Step | Char | Action | Stack After Step | Valid? |
|------|------|--------|------------------|--------|
| 1 | `'('` | Push `'('` | `['(']` | Continue |
| 2 | `'['` | Push `'['` | `['(', '[']` | Continue |
| 3 | `')'` | Pop `'['`; compare `'['` with `')'` | `['(']` | Mismatch! Return `false` ❌ |

### Concrete Edge-Case Dry Runs

1. **Empty string `""`:** The loop does not execute, `stack.Count == 0` is `true`, and the function returns `true`.
2. **Unmatched closing bracket first `")("`:** On `')'`, `stack.Count == 0` triggers immediately and returns `false` without throwing an empty-stack exception.
3. **Unclosed opening brackets `"(("`:** Both `'('` characters are pushed. After the loop finishes, `stack.Count == 2 != 0`, so it returns `false`.
4. **Mixed non-bracket characters `"a(b[c]d)e"`:** Letters are skipped cleanly, `'['` matches `']'`, `'('` matches `')'`, and the stack ends empty -> `true`.

---

## ⚠️ Common Failure Modes: Day 4

### Failure 1: Popping From an Empty Stack

Calling `stack.Pop()` without checking `stack.Count == 0` first throws `InvalidOperationException` (C#) or `IndexError` (Python) on inputs like `")"`. Always check emptiness before popping.

### Failure 2: Returning `true` Without Checking `stack.Count == 0`

If you finish the loop and blindly `return true;`, unclosed strings like `"((("` will falsely pass. Always return `stack.Count == 0`.

### Failure 3: Miscounting Minimum Removals When Bracket Types Are Mixed

A single `openCount` integer works only for one bracket type (`'('` and `')'`). When multiple bracket types (`()[]{}`) are involved, you must use a `Stack` to track exact bracket types.

---

## 📊 Parentheses Validation Complexity (Explicit Breakdown)

| Operation | Time Complexity | Auxiliary Space | Output Space | Notes |
|-----------|-----------------|-----------------|--------------|-------|
| Validate mixed brackets | `O(N)` | `O(N)` | `O(1)` | Stack holds up to `N` unclosed openers |
| Min removals (`(` / `)`) | `O(N)` | `O(1)` | `O(1)` | Single integer counter suffices |
| Min insertions (`(` / `)`) | `O(N)` | `O(1)` | `O(1)` | Single integer counter suffices |
| Generate valid combinations | `O(4^N / sqrt(N))` | `O(N)` | `O(N * C_N)` | `C_N` = `N`-th Catalan number |

---

## 💾 Real Systems: IDE Bracket Highlighting

Code editors like VS Code run stack-based bracket matchers on visible tokens to highlight matching pairs and flag syntax errors in red as you type. Because the check runs in `O(N)` single-pass time, it stays responsive even in large files.

---

## 🎯 Key Takeaways: Day 4

1. ✅ **Use a stack** whenever multiple bracket types require strict LIFO nesting order.
2. ✅ **Check for an empty stack before popping** so stray closing brackets return `false` instead of crashing.
3. ✅ **Verify `stack.Count == 0` at the end** so unclosed opening brackets are caught.
4. ✅ **Downgrade to a counter (`O(1)` space)** when there is only a single bracket type.

---

## ✅ Day 4 Quiz

**Q1:** Validating `"([)]"` should return:  
A) `true` because it has equal counts of openers and closers  
B) `false` because `')'` cannot close `'['` ✅  
C) An exception  
D) `true` if spaces are ignored  

**Q2:** After processing `"(( "` with a stack, why must the function return `false`?  
A) The stack is empty  
B) The stack still contains two unclosed `'('` characters ✅  
C) Too many closing brackets were seen  
D) Spaces are invalid  

**Q3:** When a closing bracket does not match the top of the stack, you should:  
A) Pop the top anyway and continue  
B) Return `false` immediately ✅  
C) Push the closing bracket onto the stack  
D) Clear the stack  

---
# 🎨 DAY 5: ADVANCED STRING TECHNIQUES AND SYNTHESIS

## 🎓 Context: Combining String Skills

### Engineering Problem: Multi-Requirement String Validator

**Real Scenario:**  
Imagine building an authentication service that validates 100 million passwords per day against multiple policy rules at once: rejecting palindromic passwords, requiring balanced special brackets, and blocking repeated 2-character patterns such as `"abab"` or `"cdcd"`. Running three separate passes over each password wastes CPU cycles and cache locality when everything can be verified in a single linear scan.

**The Core Challenge:** How do we combine independent string checks into one `O(N)` pass without state interference, and how do we build wildcard pattern matching (`'.'` and `'*'`) and run-length compression cleanly without hidden `O(N^2)` string concatenation bugs?

---

## 💡 Mental Model: Multi-State Machine in One Pass

Think of a single-pass validator like an airport conveyor belt with three independent inspectors standing side by side. As each character rolls past index `i`, Inspector 1 checks symmetry against `s[N - 1 - i]`, Inspector 2 updates a bracket stack, and Inspector 3 checks the 2-character window `[i - 1 .. i]` against a hash set of previously seen pairs. Because each inspector maintains its own state (`i`, `bracketStack`, `seenPatterns`), they never interfere with one another and finish in one `O(N)` sweep.

### From Naive Baseline to Optimal Pattern

1. **Naive Baseline:**
   - For multi-rule validation: run three separate helper methods sequentially (`IsPalindrome`, `IsValidBrackets`, `HasRepeats`), scanning the string multiple times.
   - For wildcard pattern matching (`'.'` and `'*'`): use recursive backtracking, branching at every `'*'`, which blows up to exponential time `O(2^(N + M))` on inputs like `"aaaa..."` vs `"a*a*a*b"`.
2. **Where the Bottleneck Is:** Sequential passes repeat loop overhead, while recursive regex backtracking recomputes the exact same `(i, j)` suffix pairs over and over.
3. **Pattern Pivot:**
   - Combine independent string rules into a **single `O(N)` loop** with isolated state variables (`bracketStack`, `seenPatterns`).
   - Memoize `(i, j)` states into a **2D Dynamic Programming table** `dp[i, j]` (`O(N * M)` time) where `'*'` either skips the preceding character (`dp[i, j - 2]`) or consumes one matching character (`dp[i - 1, j]`).
   - Use **`StringBuilder`** (C#) or **`list` + `"".join()`** (Python) for string compression so building the output stays `O(N)` instead of `O(N^2)`.
4. **Visual Proof & Why It Works:** In `MatchPattern`, every prefix pair `(text[0..i), pattern[0..j))` depends only on strictly smaller prefixes `(i, j - 2)`, `(i - 1, j - 1)`, or `(i - 1, j)`. Filling the table bottom-up guarantees every dependency is already solved before it is read.

---

## 🗣️ What to Say Out Loud (Interview Talk Track)

> *"Instead of running three separate passes over the input string, I can fuse palindrome checking, bracket validation, and repeat detection into a single `O(N)` loop by keeping each rule's state isolated—index symmetry for palindromes, a stack for brackets, and a hash set for 2-character windows. For wildcard matching with `'.'` and `'*'`, naive recursion re-evaluates overlapping `(i, j)` states exponentially, so I'll use a 2D DP table in `O(N * M)` time and `O(N * M)` auxiliary space. Finally, for string compression, I'll use a `StringBuilder` so appending runs stays `O(N)` instead of `O(N^2)`."*

---

## 🔧 Mechanics: Advanced String Integration

### C# Advanced String Techniques

```csharp
using System;
using System.Collections.Generic;
using System.Text;

public class AdvancedStringTechniques
{
    // Approach 1: Multi-rule validator in a single pass
    // Time: O(N), Auxiliary Space: O(N) for stack and seenPatterns, Output Space: O(1)
    public ValidationResult ValidateString(string s, ValidationRules rules)
    {
        if (string.IsNullOrEmpty(s))
            return new ValidationResult { IsValid = false, Message = "Empty string" };

        var result = new ValidationResult { IsValid = true };
        Stack<char> bracketStack = new();
        HashSet<string> seenPatterns = new();

        for (int i = 0; i < s.Length; i++)
        {
            char c = s[i];

            // Check 1: Palindrome symmetry (only need to check the first half)
            if (rules.CheckPalindrome && i < s.Length / 2)
            {
                if (s[i] != s[s.Length - 1 - i])
                {
                    result.IsValid = false;
                    result.Message = "Not a palindrome";
                    return result;
                }
            }

            // Check 2: Balanced brackets using an isolated stack
            if (rules.CheckBrackets)
            {
                if (c == '(' || c == '[' || c == '{')
                {
                    bracketStack.Push(c);
                }
                else if (c == ')' || c == ']' || c == '}')
                {
                    if (bracketStack.Count == 0 || !IsMatchingPair(bracketStack.Pop(), c))
                    {
                        result.IsValid = false;
                        result.Message = "Brackets not balanced";
                        return result;
                    }
                }
            }

            // Check 3: Detect any repeated 2-character substring ending at index i (including the final pair)
            if (rules.CheckRepeats && i >= 1)
            {
                string pattern = s.Substring(i - 1, 2);
                if (!seenPatterns.Add(pattern))
                {
                    result.IsValid = false;
                    result.Message = $"Repeated pattern: {pattern}";
                    return result;
                }
            }
        }

        if (rules.CheckBrackets && bracketStack.Count > 0)
        {
            result.IsValid = false;
            result.Message = "Unclosed brackets";
        }

        return result;
    }

    private bool IsMatchingPair(char open, char close)
    {
        return (open == '(' && close == ')') ||
               (open == '[' && close == ']') ||
               (open == '{' && close == '}');
    }

    // Approach 2: Wildcard / regex pattern matching ('.' and '*')
    // Time: O(N * M), Auxiliary Space: O(N * M), Output Space: O(1)
    public bool MatchPattern(string text, string pattern)
    {
        bool[,] dp = new bool[text.Length + 1, pattern.Length + 1];
        dp[0, 0] = true;

        // Handle patterns like "a*" or "a*b*" matching an empty text
        for (int j = 1; j < pattern.Length; j++)
        {
            if (pattern[j] == '*')
                dp[0, j + 1] = dp[0, j - 1];
        }

        for (int i = 1; i <= text.Length; i++)
        {
            for (int j = 1; j <= pattern.Length; j++)
            {
                if (pattern[j - 1] == '*')
                {
                    // '*' matches 0 occurrences (look back 2 columns: dp[i, j - 2])
                    // OR 1+ occurrences if preceding pattern char matches text[i - 1]
                    bool zeroOccurrences = j >= 2 && dp[i, j - 2];
                    bool oneOrMore = j >= 2 && dp[i - 1, j] &&
                                     (text[i - 1] == pattern[j - 2] || pattern[j - 2] == '.');
                    dp[i, j] = zeroOccurrences || oneOrMore;
                }
                else if (pattern[j - 1] == '.' || text[i - 1] == pattern[j - 1])
                {
                    dp[i, j] = dp[i - 1, j - 1];
                }
            }
        }

        return dp[text.Length, pattern.Length];
    }

    // Approach 3: Longest repeating substring
    // Time: O(N^3) due to substring slicing, Auxiliary Space: O(N^2), Output Space: O(K)
    public string LongestRepeatingSubstring(string s)
    {
        if (string.IsNullOrEmpty(s))
            return "";

        Dictionary<string, int> counts = new();
        string longest = "";

        for (int i = 0; i < s.Length; i++)
        {
            for (int j = i + 1; j <= s.Length; j++)
            {
                string substring = s.Substring(i, j - i);
                counts[substring] = counts.TryGetValue(substring, out int count) ? count + 1 : 1;

                if (counts[substring] >= 2 && substring.Length > longest.Length)
                    longest = substring;
            }
        }

        return longest;
    }

    // Approach 4: Run-length string compression ("aabbbcccc" -> "a2b3c4")
    // Time: O(N), Auxiliary Space: O(N) for StringBuilder, Output Space: O(N)
    public string CompressString(string s)
    {
        if (string.IsNullOrEmpty(s))
            return "";

        StringBuilder result = new(s.Length);
        int i = 0;

        while (i < s.Length)
        {
            char currentChar = s[i];
            int count = 1;

            while (i + count < s.Length && s[i + count] == currentChar)
                count++;

            result.Append(currentChar);
            if (count > 1)
                result.Append(count);

            i += count;
        }

        return result.ToString();
    }
}

public class ValidationRules
{
    public bool CheckPalindrome { get; set; }
    public bool CheckBrackets { get; set; }
    public bool CheckRepeats { get; set; }
}

public class ValidationResult
{
    public bool IsValid { get; set; }
    public string Message { get; set; } = "";
}
```

### Python Advanced String Techniques

```python
from dataclasses import dataclass


@dataclass
class ValidationRules:
    check_palindrome: bool = False
    check_brackets: bool = False
    check_repeats: bool = False


@dataclass
class ValidationResult:
    is_valid: bool
    message: str = ""


class AdvancedStringTechniques:
    _MATCHING = {")": "(", "]": "[", "}": "{"}
    _OPENS = {"(", "[", "{"}

    # Approach 1: Multi-rule validator in a single pass
    # Time: O(N), Auxiliary Space: O(N), Output Space: O(1)
    def validate_string(self, s: str, rules: ValidationRules) -> ValidationResult:
        if not s:
            return ValidationResult(is_valid=False, message="Empty string")

        bracket_stack: list[str] = []
        seen_patterns: set[str] = set()
        n = len(s)

        for i, c in enumerate(s):
            # Check 1: Palindrome symmetry
            if rules.check_palindrome and i < n // 2:
                if s[i] != s[n - 1 - i]:
                    return ValidationResult(is_valid=False, message="Not a palindrome")

            # Check 2: Balanced brackets
            if rules.check_brackets:
                if c in self._OPENS:
                    bracket_stack.append(c)
                elif c in self._MATCHING:
                    if not bracket_stack or bracket_stack.pop() != self._MATCHING[c]:
                        return ValidationResult(is_valid=False, message="Brackets not balanced")

            # Check 3: Repeated 2-character patterns ending at index i (including final pair)
            if rules.check_repeats and i >= 1:
                pattern = s[i - 1 : i + 1]
                if pattern in seen_patterns:
                    return ValidationResult(
                        is_valid=False, message=f"Repeated pattern: {pattern}"
                    )
                seen_patterns.add(pattern)

        if rules.check_brackets and bracket_stack:
            return ValidationResult(is_valid=False, message="Unclosed brackets")

        return ValidationResult(is_valid=True)

    # Approach 2: Wildcard / regex pattern matching ('.' and '*')
    # Time: O(N * M), Auxiliary Space: O(N * M), Output Space: O(1)
    def match_pattern(self, text: str, pattern: str) -> bool:
        n, m = len(text), len(pattern)
        dp = [[False] * (m + 1) for _ in range(n + 1)]
        dp[0][0] = True

        for j in range(1, m):
            if pattern[j] == "*":
                dp[0][j + 1] = dp[0][j - 1]

        for i in range(1, n + 1):
            for j in range(1, m + 1):
                if pattern[j - 1] == "*":
                    zero_occurrences = j >= 2 and dp[i][j - 2]
                    one_or_more = (
                        j >= 2
                        and dp[i - 1][j]
                        and (text[i - 1] == pattern[j - 2] or pattern[j - 2] == ".")
                    )
                    dp[i][j] = zero_occurrences or one_or_more
                elif pattern[j - 1] == "." or text[i - 1] == pattern[j - 1]:
                    dp[i][j] = dp[i - 1][j - 1]

        return dp[n][m]

    # Approach 3: Longest repeating substring
    # Time: O(N^3), Auxiliary Space: O(N^2), Output Space: O(K)
    def longest_repeating_substring(self, s: str) -> str:
        counts: dict[str, int] = {}
        longest = ""

        for i in range(len(s)):
            for j in range(i + 1, len(s) + 1):
                sub = s[i:j]
                counts[sub] = counts.get(sub, 0) + 1
                if counts[sub] >= 2 and len(sub) > len(longest):
                    longest = sub

        return longest

    # Approach 4: Run-length string compression ("aabbbcccc" -> "a2b3c4")
    # Time: O(N), Auxiliary Space: O(N), Output Space: O(N)
    def compress_string(self, s: str) -> str:
        parts: list[str] = []
        i = 0

        while i < len(s):
            current_char = s[i]
            count = 1
            while i + count < len(s) and s[i + count] == current_char:
                count += 1

            parts.append(current_char)
            if count > 1:
                parts.append(str(count))

            i += count

        return "".join(parts)


if __name__ == "__main__":
    tech = AdvancedStringTechniques()
    rules = ValidationRules(check_palindrome=True, check_brackets=True, check_repeats=False)
    print(tech.validate_string("aba", rules).is_valid)    # True
    print(tech.validate_string("a(b)a", rules).is_valid)  # False ('(' != ')')
    print(tech.match_pattern("ba", "ba*"))                # True
    print(tech.compress_string("aabbbcccc"))              # "a2b3c4"
```

### Trace Table: Multi-Check Validation on `"a(b)a"` (`CheckBrackets = true`, `CheckPalindrome = false`)

| Index `i` | Char | Palindrome Check | Bracket Action | Stack After Step | Status |
|-----------|------|------------------|----------------|------------------|--------|
| `0` | `'a'` | Skipped | Not a bracket | `[]` | Continue |
| `1` | `'('` | Skipped | Push `'('` | `['(']` | Continue |
| `2` | `'b'` | Skipped | Not a bracket | `['(']` | Continue |
| `3` | `')'` | Skipped | Pop `'('` (matches `')'`) | `[]` | Continue |
| `4` | `'a'` | Skipped | Not a bracket | `[]` | Valid (`stack` is empty) |

*(Note: If `CheckPalindrome` were also `true`, `"a(b)a"` would fail at `i = 1` because `'(' != ')'`.)*

Let's trace `"abccba"` with `CheckPalindrome = true, CheckRepeats = true`:
- `i = 0 ('a')`: `'a' == 'a'`, `i < 1` skips repeat check.
- `i = 1 ('b')`: `'b' == 'b'`, adds `"ab"` to `seenPatterns`.
- `i = 2 ('c')`: `'c' == 'c'`, adds `"bc"` to `seenPatterns`.
- `i = 3 ('c')`: adds `"cc"` to `seenPatterns`.
- `i = 4 ('b')`: adds `"cb"` to `seenPatterns`.
- `i = 5 ('a')`: adds `"ba"` to `seenPatterns`. All checks pass!

### Concrete Edge-Case Dry Runs

1. **Empty string `""`:** `ValidateString` returns `IsValid = false, Message = "Empty string"`; `CompressString` returns `""`; `MatchPattern("", "a*")` returns `true` via the empty-text initialization loop.
2. **Repeated pair at the very end (`"abcdcd"`):** At `i = 3`, `"cd"` is added to `seenPatterns`. At `i = 5` (the final character), `s.Substring(4, 2)` is `"cd"`, which is already in `seenPatterns` and is caught immediately!
3. **Zero occurrences of `'*'` (`MatchPattern("b", "ba*")`):** At `i = 1` (`'b'`) and `j = 1` (`'b'`), `dp[1, 1]` becomes `true` because `"b"` matches `"b"`. At `j = 2` (`'a'`), `dp[1, 2]` stays `false` (`'b' != 'a'`). Finally, at `j = 3` (`'*'`), the zero-occurrence branch checks `dp[1, 3 - 2] = dp[1, 1] = true`, propagating `true` to `dp[1, 3]` and skipping `"a*"`.
4. **Single-character compression (`"a"`):** `count = 1`, so `CompressString` appends `'a'` without `'1'` and returns `"a"`.

---

## ⚠️ Common Failure Modes: Day 5

### Failure 1: Using `dp[i, j - 1]` Instead of `dp[i, j - 2]` for `'*'`

When `pattern[j - 1] == '*'`, matching **zero occurrences** of `pattern[j - 2]` means skipping *both* the `'*'` and the character before it—which is column `j - 2`, not `j - 1`. Using `dp[i, j - 1]` treats `'*'` as if it only erased itself and causes false negatives on inputs like `MatchPattern("b", "ba*")`.

### Failure 2: Missing the Final 2-Character Window in `CheckRepeats`

If you write `i >= 2` with `s.Substring(i - 2, 2)`, the loop stops at `i = s.Length - 1`, which only inspects `[s.Length - 3 .. s.Length - 2]` and completely misses the final pair `[s.Length - 2 .. s.Length - 1]`. Always use `i >= 1` with `s.Substring(i - 1, 2)`.

### Failure 3: Quadratic String Concatenation in `CompressString`

Writing `result += currentChar;` inside a `while` loop in C# creates a new string on every append, turning an `O(N)` compression algorithm into `O(N^2)`. Always use `StringBuilder` in C# or `list` + `"".join()` in Python.

---

## 📊 Week 06 Advanced String Techniques Summary

| Technique | Time Complexity | Auxiliary Space | Output Space | Use Case |
|-----------|-----------------|-----------------|--------------|----------|
| Multi-rule validator | `O(N)` | `O(N)` | `O(1)` | Combined single-pass policy checks |
| Wildcard matching (`'.'`, `'*'`) | `O(N * M)` | `O(N * M)` | `O(1)` | Regex-style pattern matching |
| Longest repeating substring | `O(N^3)` | `O(N^2)` | `O(K)` | Duplicate substring discovery |
| Run-length compression | `O(N)` | `O(N)` | `O(N)` | Compact string encoding |

---

## 💾 Real Systems: Integrated Password Validator

Authentication gateways validate passwords against length bounds, bracket balance, and repeated-substring rules in a single `O(N)` pass before hashing. Fusing those checks into one loop avoids redundant allocations and keeps request latency predictable even under heavy login traffic.

---

## 🎯 Key Takeaways: Day 5

1. ✅ **Fuse independent checks** into one `O(N)` pass using isolated state variables.
2. ✅ **Use `dp[i, j - 2]`** for the zero-occurrence branch of `'*'` in wildcard DP.
3. ✅ **Use `StringBuilder` / `"".join()`** so string-building algorithms stay `O(N)`.

---

## ✅ Day 5 Quiz

**Q1:** Validating multiple independent rules on a string of length `N` takes:  
A) `O(N^2)` minimum  
B) `O(N)` when combined into a single pass with isolated state ✅  
C) `O(5^N)`  
D) Impossible without modifying the string  

**Q2:** In `MatchPattern(text, pattern)`, when `pattern[j - 1] == '*'`, which DP cell represents matching **zero** occurrences of `pattern[j - 2]`?  
A) `dp[i - 1, j - 1]`  
B) `dp[i, j - 1]`  
C) `dp[i, j - 2]` ✅  
D) `dp[i + 1, j]`  

**Q3:** Why should `CompressString` in C# use `StringBuilder` instead of `+=`?  
A) `StringBuilder` avoids `O(N^2)` repeated string allocations ✅  
B) `+=` cannot append integers  
C) `StringBuilder` reduces time complexity to `O(1)`  
D) `+=` fails on empty strings  

---
# 🎓 WEEK 06: INTEGRATION & SYNTHESIS

## 📊 Week 6 Complexity Reference Table

| Concept | Time Complexity | Auxiliary Space | Output Space | When to Use |
|---------|-----------------|-----------------|--------------|-------------|
| **Palindromes** | | | | |
| In-place palindrome check | `O(N)` | `O(1)` | `O(1)` | Boolean symmetry validation |
| Longest palindrome (expand center) | `O(N^2)` | `O(1)` | `O(K)` | Optimal-space substring search |
| Longest palindrome (2D DP) | `O(N^2)` | `O(N^2)` | `O(K)` | Reusable palindrome table |
| **Substrings** | | | | |
| Generate all substrings | `O(N^3)` | `O(1)` | `O(N^3)` | Enumerating all `N(N+1)/2` slices |
| Rolling-hash pattern search | `O(N + M)` avg | `O(1)` | `O(K)` | Fast exact pattern matching |
| Longest common substring (DP) | `O(N * M)` | `O(N * M)` | `O(L)` | Comparing two strings |
| **Brackets** | | | | |
| Validate mixed brackets | `O(N)` | `O(N)` | `O(1)` | LIFO nested bracket parsing |
| Min removals (`(` / `)`) | `O(N)` | `O(1)` | `O(1)` | Single-type balance counting |
| Generate valid combinations | `O(4^N / sqrt(N))` | `O(N)` | `O(N * C_N)` | Backtracking Catalan sequences |
| **Advanced** | | | | |
| Multi-rule validator | `O(N)` | `O(N)` | `O(1)` | Single-pass policy checks |
| Wildcard matching (`'.'`, `'*'`) | `O(N * M)` | `O(N * M)` | `O(1)` | Regex DP |
| Run-length compression | `O(N)` | `O(N)` | `O(N)` | Encoding consecutive runs |

---

## 🔗 Cross-Week Connections

### Week 5 -> Week 6

Week 5 introduced hash tables, two pointers, and sliding windows. Week 6 builds directly on those foundations by turning two pointers inward for palindrome checks, turning sliding windows into rolling hashes for `O(N + M)` pattern search, and pairing stacks with linear scans for nested bracket parsing.

### Week 6 -> Week 7+

The symmetry logic you practiced with palindromes transfers directly to checking symmetric binary trees in Week 7, stack-based bracket parsing prepares you for iterative tree/graph traversals, and rolling hashes return in Week 15 for advanced string matching.

---

## 🎯 Pattern Selection Decision Tree

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Q["🎯 String Problem Type"] --> P{"Symmetry /<br/>Palindrome?"}
    P -->|"Validate"| P1["👉 Two Pointers O(N)"]
    P -->|"Longest"| P2["🔍 Expand Center O(N^2)"]
    Q --> S{"Substrings /<br/>Patterns?"}
    S -->|"Search"| S1["⚡ Rolling Hash O(N+M)"]
    S -->|"Common / Wildcard"| S2["🧮 2D DP O(N*M)"]
    Q --> B{"Nested<br/>Brackets?"}
    B -->|"Validate Types"| B1["📚 Stack O(N)"]
    B -->|"Min Removals"| B2["🔢 Balance Counter O(N)"]
    style Q fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style P1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style P2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style S1 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style S2 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style B1 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style B2 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
```

---

## 📝 Week 6 Practice Path

- **Tier 1 (Foundation):** Valid Palindrome, Generate All Substrings, Valid Parentheses, Longest Common Substring.
- **Tier 2 (Reinforcement):** Longest Palindromic Substring, Minimum Remove to Make Valid Parentheses, Run-Length String Compression.
- **Tier 3 (Mastery):** Multi-Requirement String Validator, Regular Expression Matching (`'.'` and `'*'`), Palindrome Partitioning.

---

## ✅ Week 6 Summary Table

| Day | Concept | Core Insight | Real System | Speedup |
|-----|---------|--------------|-------------|---------|
| 1 | Palindromes | Mirror symmetry from both ends | DNA analysis | `O(N)` vs `O(N^2)` |
| 2 | Longest palindrome | Expand around `2N - 1` centers | Text editor | `O(N^2)` vs `O(N^3)` |
| 3 | Substrings | Rolling hash & 2D DP | Plagiarism detection | `O(N+M)` vs `O(N*M)` |
| 4 | Brackets | LIFO stack matching | IDE parser | `O(N)` vs `O(N^2)` |
| 5 | Advanced techniques | Single-pass state machine | Password validator | Single `O(N)` sweep |

---

## 🚀 Week 6 Mastery Checklist

- [ ] Validate palindromes in-place in `O(N)` time and `O(1)` auxiliary space
- [ ] Find longest palindromic substring in `O(N^2)` time and `O(1)` auxiliary space
- [ ] Generate all substrings and explain the `N(N + 1) / 2` count
- [ ] Search for patterns using Rabin-Karp rolling hash with collision verification
- [ ] Find longest common substring using 2D DP
- [ ] Validate mixed brackets with a stack and handle empty-stack / unclosed edge cases
- [ ] Compute minimum removals/insertions for single-type parentheses in `O(1)` auxiliary space
- [ ] Generate all valid bracket combinations via backtracking
- [ ] Implement wildcard matching (`'.'` and `'*'`) using `dp[i, j - 2]` for zero occurrences
- [ ] Combine multiple string checks in a single `O(N)` pass using `StringBuilder` / `"".join()`

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
