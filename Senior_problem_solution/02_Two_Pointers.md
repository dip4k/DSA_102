# Phase 02: Two Pointers

> **Focus:** Sorted Arrays, Opposing Pointers, Boundary Shrinking, In-Place Invariants, and K-Sum Deduplication.  
> **Source Curriculum:** [`Senior_dsa_question_list.md`](../Senior_dsa_question_list.md) — Phase 2 (Problems #8–#13)

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start["🔍 Two-Pointer Problem"] --> Q1{"Sorted or<br/>Symmetric Check?"}
    Q1 -->|"Symmetric / Palindrome"| P1["👉👈 Opposing Pointers<br/>(Skip Noise, Compare Ends)"]
    Q1 -->|"Sorted Array Pair / K-Sum"| Q2{"How Many<br/>Elements?"}
    Q1 -->|"Area / Trapped Water"| Q3{"Depends on<br/>All Intermediate Bars?"}
    Q2 -->|"2 Elements"| P2["🎯 Two Sum II<br/>(Shrink Overshoot / Undershoot)"]
    Q2 -->|"3+ Elements"| P3["⚓ Fixed Anchor + Calipers<br/>(Sort + Deduplicate In-Place)"]
    Q3 -->|"Only 2 Endpoints"| P4["📦 Container With Most Water<br/>(Discard Shorter Wall)"]
    Q3 -->|"Every Column"| P5["💧 Trapping Rain Water<br/>(Track leftMax & rightMax)"]

    style Start fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style P1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style P2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style P3 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style P4 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style P5 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
```

---


## 8. Valid Palindrome (LeetCode #125)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟢 Easy |
| **Priority** | ⚪ Reinforcement |
| **Pattern Tags** | `#two-pointers` `#opposing-pointers` `#string` `#in-place` `#zero-allocation` |
| **LeetCode Link** | [Valid Palindrome](https://leetcode.com/problems/valid-palindrome/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** A phrase is a palindrome if, after converting all uppercase letters into lowercase letters and removing all non-alphanumeric characters, it reads the same forward and backward. Given a string `s`, return `true` if it is a palindrome, or `false` otherwise.
- **Assumptions & Contracts:**
  - Alphanumeric characters include lowercase letters, uppercase letters, and ASCII digits (`0-9`).
  - An empty string or a string consisting entirely of non-alphanumeric characters is trivially a palindrome (`true`).
- **Key Constraints:**
  - `1 <= s.Length <= 2 * 10^5`
  - `s` consists only of printable ASCII characters.
- **Senior Edge Cases to Defend:**
  - Punctuation/Space only string: `s = "., "` => `true`. Pointers must converge and cross without out-of-bounds exceptions.
  - Single alphanumeric character: `s = "a."` => `true`.
  - Mismatch at extremities: `s = "ab0ba"` vs `s = "ab0ca"`.
  - Case folding: `'A'` must match `'a'`.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Verify symmetric reflection across the string center while dynamically filtering non-alphanumerics in-place without memory allocation.
- **Sample 1:**
  - **Input:** `s = "A man, a plan, a canal: Panama"`
  - **Output:** `true`
  - **Explanation:** Filtered lowercase string is `"amanaplanacanalpanama"`, which reads identically forward and backward.
- **Sample 2:**
  - **Input:** `s = "race a car"`
  - **Output:** `false`
  - **Explanation:** Filtered string is `"raceacar"`, which is not a palindrome.

### 3. How to Think About It (Mental Model & Why It Works)

#### 3.0 What to Say Out Loud (45-Minute Interview Talk Track)
- **Clarify:** *"Just to confirm, we only care about ASCII letters and digits, and comparisons are case-insensitive, right? Should an empty string or a string with only punctuation like `'., '` return `true`?"*
- **Naive Baseline:** *"The straightforward way is to build a cleaned lowercase string and compare it to its reverse, which takes `O(N)` time and `O(N)` extra space."*
- **Spot the Bottleneck:** *"Allocating a filtered string and a reversed copy wastes memory and scans the whole input multiple times—even if the very first and last characters don't match."*
- **Optimal Pivot:** *"Instead, you and I can place two pointers at opposite ends of the string and walk them inward, skipping non-alphanumeric characters in place. That gives us `O(N)` worst-case time, `O(1)` extra space, and `O(1)` best-case early exit on the first mismatch."*

#### 3.1 The Big Idea (Intuitive Analogy)
Imagine two quality-control inspectors standing at opposite ends of a long conveyor belt. The belt holds manufactured parts mixed with packing peanuts and dust (spaces and punctuation). As the two inspectors walk toward each other, whenever one of them steps on a packing peanut or dust, they simply kick it aside and take another step inward without bothering the other inspector.

Only when *both* inspectors are standing on an actual part (a letter or digit) do they stop, radio each other, and check if their parts match (ignoring uppercase vs. lowercase). If they match, both take one step inward. If they don't match, they stop the line right away (`return false`). If they meet or cross in the middle without a single mismatch, the whole belt is symmetric (`return true`).

#### 3.2 The Brute-Force Baseline & Where It Wastes Work
If we reach for regex or `StringBuilder` first:
```csharp
string filtered = Regex.Replace(s, "[^a-zA-Z0-9]", "").ToLower();
string reversed = new string(filtered.Reverse().ToArray());
return filtered == reversed;
```
Why does this waste CPU cycles and memory?
1. **Extra Heap Memory:** You allocate regex match buffers, a filtered string, a `char[]`, and a reversed string—several megabytes when `N = 2 * 10^5`.
2. **Garbage Collection Churn:** Under high throughput, those temporary allocations trigger frequent Gen-0 / Gen-1 GC pauses.
3. **Wasted Passes:** You process the entire string 3 to 4 times even when the first and last characters mismatch (like `"a... (200k chars) ...z"`), where two pointers finish in `O(1)` time on step 1!

#### 3.3 The Core Insight & Why It Is Safe
By keeping two indices `left = 0` and `right = s.Length - 1` directly on the input string, we avoid all intermediate allocations and hit `O(1)` auxiliary space. At every moment, the alphanumeric characters we already checked on the left (`[0 ... left - 1]`) are guaranteed to be the exact case-insensitive reverse of the ones we checked on the right (`[right + 1 ... N - 1]`). Because a single mismatch breaks symmetry for the entire string, returning `false` on the first mismatch is always safe.

#### 3.4 Pointer Roles & Search-Space Regions
- `left`: Starts at `0` and walks right toward the center, skipping anything that isn't a letter or digit.
- `right`: Starts at `N - 1` and walks left toward the center, skipping anything that isn't a letter or digit.

| Region | Index Range | What It Represents |
| :--- | :--- | :--- |
| **Left Prefix** | `[0 ... left - 1]` | Already verified symmetric alphanumeric characters |
| **Active Window** | `[left ... right]` | Characters we still need to inspect |
| **Right Suffix** | `[right + 1 ... N - 1]` | Already verified symmetric alphanumeric characters |

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Loop{"left &lt; right?"} -->|"No"| True["✅ Return true"]
    Loop -->|"Yes"| SkipL{"s["left"] non-alnum?"}
    SkipL -->|"Yes"| IncL["👉 left++"] --> Loop
    SkipL -->|"No"| SkipR{"s["right"] non-alnum?"}
    SkipR -->|"Yes"| DecR["👈 right--"] --> Loop
    SkipR -->|"No"| Match{"Lowercase Match?"}
    Match -->|"No"| False["❌ Return false"]
    Match -->|"Yes"| Both["👉👈 left++, right--"] --> Loop

    style Loop fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style True fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style False fill:#ffebee,stroke:#c62828,color:#b71c1c
```

#### 3.5 Step-by-Step Decision Rules
While `left < right`:
1. **Skip noise on the left:** While `left < right` and `s[left]` is not alphanumeric, move `left++`. Keeping `left < right` inside the inner loop is crucial so `left` never walks past `right` on punctuation-only strings.
2. **Skip noise on the right:** While `left < right` and `s[right]` is not alphanumeric, move `right--`.
3. **Compare valid characters:** Now both `s[left]` and `s[right]` point to valid characters (or `left == right`). If their lowercase forms differ, return `false` immediately. Otherwise, move both inward (`left++`, `right--`).
4. **Finish:** Once `left >= right`, every valid pair matched—return `true`.

#### 3.6 Concrete Dry Runs (Happy Path & Edge Cases)

**Happy Path:** `s = "A m, a: m a"` (`N = 11`).

| Step | `left` | `s[left]` | `right` | `s[right]` | Action & State Transition | What Changed |
| :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| 1 | 0 | `'A'` | 10 | `'a'` | Both alphanumeric. `'a' == 'a'`. | Match! `left -> 1`, `right -> 9` |
| 2 | 1 | `' '` | 9 | `'m'` | `s[left]` is space, so skip it | `left -> 2` |
| 3 | 2 | `'m'` | 9 | `'m'` | Both alphanumeric. `'m' == 'm'`. | Match! `left -> 3`, `right -> 8` |
| 4 | 3 | `','` | 8 | `' '` | `s[left]` is comma, so skip it | `left -> 4` |
| 5 | 4 | `' '` | 8 | `' '` | `s[left]` is space, so skip it | `left -> 5` |
| 6 | 5 | `'a'` | 8 | `' '` | `s[right]` is space, so skip it | `right -> 7` |
| 7 | 5 | `'a'` | 7 | `':'` | `s[right]` is colon, so skip it | `right -> 6` |
| 8 | 5 | `'a'` | 6 | `'a'` | Both alphanumeric. `'a' == 'a'`. | Match! `left -> 6`, `right -> 5` |
| 9 | 6 | - | 5 | - | Loop ends because `left > right` | **Return `true`** |

**Edge Case Dry Run (Punctuation-Only Input):** `s = "., "` (`N = 3`).

| Step | `left` | `s[left]` | `right` | `s[right]` | Action & Why `left < right` Protects Us |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 1 | 0 | `'.'` | 2 | `' '` | Outer `left < right` is true. Inner left-skip sees `'.'` -> `left -> 1`. |
| 2 | 1 | `','` | 2 | `' '` | Inner left-skip sees `','` -> `left -> 2`. |
| 3 | 2 | `' '` | 2 | `' '` | Now `left < right` is false (`2 < 2` is false), so both inner skip loops stop safely without out-of-bounds access! |
| 4 | 2 | `' '` | 2 | `' '` | `ToLowerInvariant(' ') == ToLowerInvariant(' ')`, so `left -> 3`, `right -> 1`. Outer loop ends -> **Return `true`**. |

#### 3.7 How to Recognize This Pattern in Unseen Problems
Reach for **opposing pointers with in-place skipping** whenever a problem asks you to:
- Check symmetry, reversal, or palindrome properties on a string or array.
- Filter or ignore certain characters (spaces, punctuation, vowels) **without** allocating a cleaned copy.
- Compare elements from both ends where `O(1)` auxiliary space is expected (e.g., *Valid Palindrome II* where you can skip at most one mismatch, or *Reverse Vowels of a String*).

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1: In-Place Opposing Pointers (Optimal & Standard)**
  - *When to Use:* Always. Strictly O(N) runtime, strictly O(1) auxiliary space, zero heap allocation.
  - *Cache Locality:* Sequential memory traversal from boundaries inward guarantees high L1 cache hit rate.
- **Approach 2: Filtered StringBuilder (Pedagogical Alternative)**
  - *When to Use:* When input string needs to be permanently cleaned and stored for downstream processing, or when explaining baseline string manipulation.

#### 4.2 Step-by-Step Natural Progression Flow
1. **Step 1: Setup:** Handle null or empty string guards. Initialize `left = 0`, `right = s.Length - 1`.
2. **Step 2: Main Convergence Loop:** Run `while (left < right)`.
3. **Step 3: Skip Non-Alphanumerics:** Inner while loops advance `left` and decrement `right` while maintaining `left < right`.
4. **Step 4: Character Comparison:** Compare case-folded characters. Return `false` on discrepancy; advance both on equality.
5. **Step 5: Resolution:** Return `true` when pointers cross.

#### 4.3 Alternative Approaches Analysis
- **Regex Cleaning:** Using `Regex.Replace` incurs significant regex compilation and DFA state machine overhead. For 200,000 characters, regex takes up to 50x longer than simple pointer inspection.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Approach | Time (Best) | Time (Avg) | Time (Worst) | Auxiliary Space | Output Space | Cache Locality | In-Place Mutability | Streaming Suitability |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. In-Place Pointers** | O(1) | O(N) | O(N) | O(1) | O(1) | High | Non-mutating | Moderate (bidirectional) |
| **2. StringBuilder** | O(N) | O(N) | O(N) | O(N) | O(1) | Moderate | Allocates new string | Poor |
| **3. Regex Replace** | O(N) | O(N) | O(N) | O(N) | O(1) | Low | High GC pressure | Poor |

---

### 5. Production Implementations (C# & Python)

#### C# (.NET 8/9)

```csharp
/*
 * ============================================================================
 * HEADER ANCHOR BLOCK: Valid Palindrome
 * ============================================================================
 * Core Pattern      : In-Place Opposing Two Pointers (Zero Heap Allocation)
 * Time Complexity   : O(N) single pass across length N, O(1) best case
 * Space Complexity  : O(1) auxiliary space (zero heap memory allocations)
 * Selection Rule    : Default to Approach 1 to eliminate Garbage Collection pressure.
 * Defensive Traps   : Every inner skip loop MUST verify (left < right) boundary condition
 *                     to avoid IndexOutOfRangeException on strings with trailing punctuation.
 * ============================================================================
 */

public class Solution
{
    /// <summary>
    /// Verifies whether the input string is a valid palindrome, considering only
    /// alphanumeric characters and ignoring case sensitivity.
    /// Operates strictly in O(1) auxiliary space with zero heap allocations.
    /// </summary>
    public bool IsPalindrome(string s)
    {
        // Guard Clause: Null or empty strings are considered valid palindromes by contract
        if (string.IsNullOrEmpty(s))
        {
            return true;
        }

        // Initialize opposing caliper pointers at the string extremities
        int left = 0;
        int right = s.Length - 1;

        // Convergence Loop: Walk pointers inward toward the center
        while (left < right)
        {
            // Skip non-alphanumeric characters from the left boundary
            // Invariant Defense: left < right ensures left pointer never overflows boundary
            while (left < right && !char.IsLetterOrDigit(s[left]))
            {
                left++;
            }

            // Skip non-alphanumeric characters from the right boundary
            // Invariant Defense: left < right ensures right pointer never underflows boundary
            while (left < right && !char.IsLetterOrDigit(s[right]))
            {
                right--;
            }

            // Invariant: s[left] and s[right] are guaranteed to be alphanumeric characters
            // Case-Insensitive Comparison: Normalize using Invariant culture
            if (char.ToLowerInvariant(s[left]) != char.ToLowerInvariant(s[right]))
            {
                // Terminal Short-Circuit: Asymmetric character detected; cannot be a palindrome
                return false;
            }

            // Advance both cursors inward past the validated symmetric pair
            left++;
            right--;
        }

        // Invariant: Pointers crossed without any character mismatch detected
        return true;
    }
}

/// <summary>
/// Approach 2: Filtered StringBuilder Approach.
/// Demonstrates the O(N) auxiliary space alternative using managed string buffers.
/// </summary>
public class SolutionStringBuilder
{
    public bool IsPalindrome(string s)
    {
        if (string.IsNullOrEmpty(s)) return true;

        // Allocate buffer to accumulate filtered alphanumeric characters
        var sb = new System.Text.StringBuilder(capacity: s.Length);
        foreach (char c in s)
        {
            if (char.IsLetterOrDigit(c))
            {
                sb.Append(char.ToLowerInvariant(c));
            }
        }

        // Compare filtered string inward
        int l = 0;
        int r = sb.Length - 1;
        while (l < r)
        {
            if (sb[l++] != sb[r--])
            {
                return false;
            }
        }

        return true;
    }
}
```

#### Python (3.11+)

```python
class Solution:
    """
    Verifies whether the input string is a valid palindrome, considering only
    alphanumeric characters and ignoring case sensitivity.
    Operates in O(N) time and O(1) auxiliary space with zero filtered string copies.
    """

    def isPalindrome(self, s: str) -> bool:
        # Guard Clause: Empty strings are valid palindromes by definition
        if not s:
            return True

        left = 0
        right = len(s) - 1

        while left < right:
            # Skip non-alphanumeric characters from the left; guard with left < right
            while left < right and not s[left].isalnum():
                left += 1

            # Skip non-alphanumeric characters from the right; guard with left < right
            while left < right and not s[right].isalnum():
                right -= 1

            # Both characters are alphanumeric: compare case-insensitively
            if s[left].lower() != s[right].lower():
                return False

            # Move both pointers inward past the verified symmetric pair
            left += 1
            right -= 1

        return True
```

---


## 9. Two Sum II — Input Array Is Sorted (LeetCode #167)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#two-pointers` `#opposing-pointers` `#sorted-array` `#sorted-grid-elimination` `#binary-search` |
| **LeetCode Link** | [Two Sum II](https://leetcode.com/problems/two-sum-ii-input-array-is-sorted/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given a 1-indexed array of integers `numbers` that is already sorted in non-decreasing order, find two numbers such that they add up to a specific `target` number. Return the indices of the two numbers incremented by one as `[index1, index2]`.
- **Strict Requirement:** Your solution must use only O(1) extra space.
- **Assumptions & Contracts:**
  - Exactly one valid solution exists.
  - You may not use the same element twice (index1 < index2).
- **Key Constraints:**
  - `2 <= numbers.Length <= 3 * 10^4`
  - `-1000 <= numbers[i] <= 1000`
  - `numbers` is sorted in non-decreasing order.
  - `-1000 <= target <= 1000`
- **Senior Edge Cases to Defend:**
  - Extreme values / Negatives: E.g., `numbers = [-1000, -500, 0, 1000]`, `target = 0`.
  - Duplicate elements forming target: E.g., `numbers = [0, 0, 3, 4]`, `target = 0`.
  - 1-based indexing in return value.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Exploit array sorted monotonicity to eliminate an entire row or column of impossible pairs at every step in O(1) extra space.
- **Sample 1:**
  - **Input:** `numbers = [2, 7, 11, 15]`, `target = 9`
  - **Output:** `[1, 2]`
  - **Explanation:** `numbers[0] + numbers[1] = 2 + 7 = 9`. 1-based indices: `[1, 2]`.
- **Sample 2:**
  - **Input:** `numbers = [2, 3, 4]`, `target = 6`
  - **Output:** `[1, 3]`

### 3. How to Think About It (Mental Model & Why It Works)

#### 3.0 What to Say Out Loud (45-Minute Interview Talk Track)
- **Clarify:** *"Since the array is already sorted in non-decreasing order, can it contain negative numbers or duplicates? And the output needs to be 1-indexed, with exactly one guaranteed solution and `O(1)` extra space, correct?"*
- **Naive Baseline:** *"A brute-force nested loop checks every pair in `O(N^2)` time, and a hash map solves it in `O(N)` time—but a hash map uses `O(N)` extra space and ignores that the array is sorted."*
- **Spot the Bottleneck:** *"Even binary search for each element's complement still does `N` separate `O(log N)` lookups (`O(N log N)` total) instead of using both ends of the sorted order at once."*
- **Optimal Pivot:** *"If you and I place one pointer at the smallest value and one at the largest value, every sum comparison tells us whether we're too high or too low—letting us shrink the window from the right or left in `O(N)` time and `O(1)` space."*

#### 3.1 The Big Idea (Intuitive Analogy)
Imagine a 2D addition grid where the rows are `numbers[i]` and the columns are `numbers[j]`. Because `numbers` is sorted from smallest to largest, this sorted grid has a super helpful property:
- Moving right across a row always makes the sum larger (or equal).
- Moving down a column always makes the sum larger (or equal).

If you start at the top-right corner (`left = 0`, `right = N - 1`), you stand at a strategic crossroads:
- If your current sum is **too big** (`sum > target`), every number below you in column `right` is even bigger! So `numbers[right]` can't possibly pair with anything in our remaining window—you can cross out that entire column (`right--`).
- If your current sum is **too small** (`sum < target`), every number to the left of you in row `left` is even smaller! So `numbers[left]` can't pair with anything in our remaining window—you can cross out that entire row (`left++`).

Think of it like an **opposing vice grip**: if the sum is too small, tighten the left side (`left++`); if it's too big, loosen the right side (`right--`).

#### 3.2 The Brute-Force Baseline & Where It Wastes Work
- **Brute Force (`O(N^2)`):** Tests all `N(N - 1) / 2` pairs, completely ignoring that the array is sorted.
- **Binary Search (`O(N log N)`):** For each element `i`, binary searches for `target - numbers[i]` in `[i + 1 ... N - 1]`. While it uses `O(1)` space, it performs `N` separate logarithmic searches (`30,000 * 15` ~ `4.5 * 10^5` operations), whereas two pointers finish in at most `N` steps.

#### 3.3 The Core Insight & Why It Is Safe
Why is shrinking the search window guaranteed never to skip the real answer?
- Suppose `numbers[left] + numbers[right] > target`. Because the array is sorted, every element `numbers[k]` between `left` and `right` is at least as big as `numbers[left]`. That means `numbers[k] + numbers[right] >= numbers[left] + numbers[right] > target` for *every* `k` in `[left, right]`.
- So `numbers[right]` cannot form `target` with `numbers[left]` or with *anything* inside `[left, right]`. Moving `right--` safely eliminates `right - left` impossible pairs in a single `O(1)` step!
- By the exact same logic, if `numbers[left] + numbers[right] < target`, `numbers[left]` is too small to pair with anything in `[left, right]`, so moving `left++` is 100% safe.

#### 3.4 Pointer Roles & Search-Space Regions
- `left`: Starts at `0` (smallest candidate in the active window).
- `right`: Starts at `N - 1` (largest candidate in the active window).

| Region | Index Range | What It Represents |
| :--- | :--- | :--- |
| **Left Discarded** | `[0 ... left - 1]` | Values too small (permanently eliminated) |
| **Active Window** | `[left ... right]` | Remaining candidates (the unique answer is guaranteed inside) |
| **Right Discarded** | `[right + 1 ... N - 1]` | Values too large (permanently eliminated) |

#### 3.5 Step-by-Step Decision Rules
While `left < right`:
1. Compute `sum = (long)numbers[left] + numbers[right]` (using `long` guards against 32-bit overflow if constraints ever widen).
2. **Exact match (`sum == target`):** Return `new int[] { left + 1, right + 1 }` for 1-based indexing.
3. **Too small (`sum < target`):** `numbers[left]` can't reach `target` with any remaining partner, so advance `left++`.
4. **Too large (`sum > target`):** `numbers[right]` overshoots `target` with any remaining partner, so shrink `right--`.

#### 3.6 Concrete Dry Runs (Happy Path & Edge Cases)

**Happy Path:** `numbers = [2, 7, 11, 15]`, `target = 9`.

| Step | `left` (Val) | `right` (Val) | `sum` | Comparison with Target (9) | Decision & Action | Eliminated Candidate |
| :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| 1 | 0 (`2`) | 3 (`15`) | 17 | `17 > 9` (Too large) | `right--` | `numbers[3] = 15` |
| 2 | 0 (`2`) | 2 (`11`) | 13 | `13 > 9` (Too large) | `right--` | `numbers[2] = 11` |
| 3 | 0 (`2`) | 1 (`7`) | 9 | `9 == 9` (**Match!**) | **Return `[1, 2]`** | - |

**Edge Case Dry Run (Negatives & Extremes):** `numbers = [-1000, -500, 0, 1000]`, `target = 0`.

| Step | `left` (Val) | `right` (Val) | `sum` | Comparison with Target (0) | Decision & Action |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 1 | 0 (`-1000`) | 3 (`1000`) | 0 | `0 == 0` (**Match!**) | **Return `[1, 4]`** in a single step! |

**Edge Case Dry Run (Duplicate Values Forming Target):** `numbers = [0, 0, 3, 4]`, `target = 0`.

| Step | `left` (Val) | `right` (Val) | `sum` | Comparison with Target (0) | Decision & Action |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 1 | 0 (`0`) | 3 (`4`) | 4 | `4 > 0` (Too large) | `right--` -> `2` |
| 2 | 0 (`0`) | 2 (`3`) | 3 | `3 > 0` (Too large) | `right--` -> `1` |
| 3 | 0 (`0`) | 1 (`0`) | 0 | `0 == 0` (**Match!**) | **Return `[1, 2]`** (uses two distinct indices `0` and `1`) |

#### 3.7 How to Recognize This Pattern in Unseen Problems
Reach for **opposing pointers on a sorted array** whenever:
- The input is sorted (or you're allowed to sort it) and you need to find **a pair** matching a target sum, difference, or product.
- The prompt asks for **`O(1)` extra space** (ruling out a Hash Map).
- You see a 2D sorted matrix where rows and columns are both sorted (e.g., *Search a 2D Matrix II*), which uses the exact same top-right corner elimination logic!

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1: Opposing Two Pointers (Optimal)**
  - *When to Use:* Always for sorted arrays when O(1) memory is required. Strictly linear O(N) time, zero heap memory allocations.
- **Approach 2: Binary Search per Element**
  - *When to Use:* When the array is massive and stored across distributed pages on disk (external memory), where jumping via binary search reduces disk page reads if the target complement is very close or very far.

#### 4.2 Step-by-Step Natural Progression Flow
1. **Step 1: Setup:** Validate input length >= 2. Initialize `left = 0`, `right = numbers.Length - 1`.
2. **Step 2: Exploration Loop:** Run `while (left < right)`.
3. **Step 3: Sum & Gate Check:** Calculate sum. If equal, format 1-based return. If less, `left++`. If greater, `right--`.
4. **Step 4: Exception Handling:** Throw `InvalidOperationException` if array is exhausted without a solution.

#### 4.3 Alternative Approaches Analysis
- **Hash Map (O(N) Space):** While LeetCode #1's hash map solution works, it uses O(N) auxiliary memory and completely ignores the sorted nature of the array, violating the problem's strict O(1) extra space constraint.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Approach | Time (Best) | Time (Avg) | Time (Worst) | Auxiliary Space | Output Space | Cache Locality | In-Place Mutability | Streaming Suitability |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Opposing Two Pointers** | O(1) | O(N) | O(N) | O(1) | O(1) | High (sequential convergence) | Non-mutating | Moderate |
| **2. Binary Search** | O(log N) | O(N log N) | O(N log N) | O(1) | O(1) | Moderate (pointer jumps) | Non-mutating | Poor |
| **3. Hash Map** | O(1) | O(N) | O(N) | O(N) | O(1) | Moderate | Non-mutating | Excellent |

---

### 5. Production Implementations (C# & Python)

#### C# (.NET 8/9)

```csharp
/*
 * ============================================================================
 * HEADER ANCHOR BLOCK: Two Sum II — Input Array Is Sorted
 * ============================================================================
 * Core Pattern      : Opposing Two Pointers (Sorted Grid Elimination)
 * Time Complexity   : O(N) strictly linear single pass
 * Space Complexity  : O(1) auxiliary space
 * Selection Rule    : Mandatory over Hash Map when input is pre-sorted to satisfy O(1) space constraint.
 * Defensive Traps   : Return 1-based indices (index + 1).
 *                     Defend against 32-bit signed integer overflow when summing extremes.
 * ============================================================================
 */

public class Solution
{
    /// <summary>
    /// Finds two numbers in a sorted array that sum to target, returning 1-indexed results.
    /// Operates in O(N) time and strictly O(1) auxiliary space.
    /// </summary>
    public int[] TwoSum(int[] numbers, int target)
    {
        // Guard Clause: Contract requires at least two elements
        if (numbers == null || numbers.Length < 2)
        {
            throw new ArgumentException("Array must contain at least two elements.", nameof(numbers));
        }

        // Initialize opposing boundaries
        int left = 0;
        int right = numbers.Length - 1;

        while (left < right)
        {
            // Defensive Integer Promotion: Cast to long prevents overflow if numbers contain Int32 extremes
            long sum = (long)numbers[left] + numbers[right];

            if (sum == target)
            {
                // Terminal Exit: Problem contract strictly specifies 1-indexed output
                return new int[] { left + 1, right + 1 };
            }
            else if (sum < target)
            {
                // Invariant: sum is strictly less than target.
                // Because the array is sorted, numbers[left] + numbers[k] <= sum < target for all k <= right.
                // Thus, numbers[left] cannot pair with ANY element in the current active span.
                // Discard row 'left' safely:
                left++;
            }
            else
            {
                // Invariant: sum is strictly greater than target.
                // For all k >= left, numbers[k] + numbers[right] >= sum > target.
                // Thus, numbers[right] cannot pair with ANY element in the current active span.
                // Discard column 'right' safely:
                right--;
            }
        }

        // Defensive Exception: Guaranteed exactly one solution exists per contract
        throw new InvalidOperationException("No valid two-sum pair found matching target.");
    }
}

/// <summary>
/// Approach 2: Binary Search per Element.
/// Used when memory is constrained and input structure favors binary tree search.
/// </summary>
public class SolutionBinarySearch
{
    public int[] TwoSum(int[] numbers, int target)
    {
        if (numbers == null || numbers.Length < 2)
        {
            throw new ArgumentException("Array must contain at least two elements.", nameof(numbers));
        }

        for (int i = 0; i < numbers.Length; i++)
        {
            int complement = target - numbers[i];
            
            // Search space strictly to the right of index i to prevent self-match
            int low = i + 1;
            int high = numbers.Length - 1;

            while (low <= high)
            {
                // Defensive Midpoint: Prevents integer overflow bugs in binary search
                int mid = low + (high - low) / 2;

                if (numbers[mid] == complement)
                {
                    return new int[] { i + 1, mid + 1 };
                }
                else if (numbers[mid] < complement)
                {
                    low = mid + 1;
                }
                else
                {
                    high = mid - 1;
                }
            }
        }

        throw new InvalidOperationException("No valid two-sum pair found matching target.");
    }
}
```

#### Python (3.11+)

```python
class Solution:
    """
    Finds two numbers in a sorted array that sum to target, returning 1-indexed positions.
    Operates in O(N) time and O(1) auxiliary space.
    """

    def twoSum(self, numbers: list[int], target: int) -> list[int]:
        if len(numbers) < 2:
            raise ValueError("Array must contain at least two elements.")

        left = 0
        right = len(numbers) - 1

        while left < right:
            current_sum = numbers[left] + numbers[right]

            if current_sum == target:
                # Problem contract specifies 1-based indexing
                return [left + 1, right + 1]
            elif current_sum < target:
                # Sum is too small: numbers[left] cannot pair with any remaining element
                left += 1
            else:
                # Sum is too large: numbers[right] cannot pair with any remaining element
                right -= 1

        raise ValueError("No valid two-sum pair found matching target.")
```

---


## 10. Container With Most Water (LeetCode #11)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#two-pointers` `#greedy-elimination` `#boundary-shrink` `#area-maximization` |
| **LeetCode Link** | [Container With Most Water](https://leetcode.com/problems/container-with-most-water/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** You are given an integer array `height` of length n. There are n vertical lines drawn such that the two endpoints of the i-th line are (i, 0) and (i, height[i]). Find two lines that together with the x-axis form a container, such that the container contains the most water. Return the maximum amount of water a container can store.
- **Assumptions & Contracts:**
  - You may not slant the container (water level is horizontal).
  - Width is determined by the horizontal distance between vertical lines: width = right - left.
  - Height is constrained by the shorter of the two boundary lines: h = min(height[left], height[right]).
- **Key Constraints:**
  - `n == height.Length`
  - `2 <= n <= 10^5`
  - `0 <= height[i] <= 10^4`
- **Senior Edge Cases to Defend:**
  - Uniform heights: `height = [5, 5, 5, 5]` => maximum width pair (0 and N - 1) is optimal.
  - Symmetrical pyramid: `height = [1, 2, 4, 3]` vs `height = [1, 8, 6, 2, 5, 4, 8, 3, 7]`.
  - Zero-height lines: `height = [0, 2]`. Area with 0 height is 0.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Maximize Area(L, R) = min(height[L], height[R]) * (R - L) across all 0 <= L < R < N in O(N) time by greedily eliminating the limiting boundary.
- **Sample 1:**
  - **Input:** `height = [1, 8, 6, 2, 5, 4, 8, 3, 7]`
  - **Output:** `49`
  - **Explanation:** Optimal lines are at index 1 (height = 8) and index 8 (height = 7). Distance = 8 - 1 = 7. Water volume = min(8, 7) * 7 = 7 x 7 = 49.
- **Sample 2:**
  - **Input:** `height = [1, 1]`
  - **Output:** `1`

### 3. How to Think About It (Mental Model & Why It Works)

#### 3.0 What to Say Out Loud (45-Minute Interview Talk Track)
- **Clarify:** *"Just to be sure, all heights are non-negative integers, the container can't be slanted, and we're maximizing `min(height[L], height[R]) * (R - L)`, right? Can `height` have zeros or fewer than two bars?"*
- **Naive Baseline:** *"The brute-force approach checks every pair `(i, j)` in `O(N^2)` time and `O(1)` space."*
- **Spot the Bottleneck:** *"With `N` up to `10^5`, `O(N^2)` does ~5 billion comparisons and times out. Notice that whenever one wall is shorter than the other, pairing that shorter wall with any inner wall gives both a smaller width and a height still capped by that shorter wall."*
- **Optimal Pivot:** *"So if you and I start with pointers at the widest possible ends (`0` and `N - 1`) and always move the shorter wall inward, we safely discard every doomed pair in `O(N)` time and `O(1)` space."*

#### 3.1 The Big Idea (Intuitive Analogy)
Imagine building a swimming pool between two retaining walls. The amount of water you can hold depends on two things: the **width** between the walls, and the height of the **shorter** wall (water spills over the shorter side if you fill it any higher).

We start by placing our two walls as far apart as possible: at `L = 0` and `R = N - 1`. Every time we step inward, the width *strictly shrinks* by 1.
Now ask yourself: if the left wall has height `3` and the right wall has height `10`, what happens if you move the taller wall (`10`) inward?
- The width gets smaller.
- The water height is *still* capped by the shorter left wall (`3`)!
- So moving the taller wall can **never** give you more water—it is a guaranteed losing move.

Your **only** chance at a bigger pool is to tear down the shorter wall (`L`) and move inward, hoping to find a taller wall that makes up for the smaller width.

#### 3.2 The Brute-Force Baseline & Where It Wastes Work
```csharp
int maxArea = 0;
for (int i = 0; i < n; i++)
    for (int j = i + 1; j < n; j++)
        maxArea = Math.Max(maxArea, Math.Min(height[i], height[j]) * (j - i));
```
For `N = 10^5`, checking all `N(N - 1) / 2` pairs (~5 billion checks) causes a Time Limit Exceeded error. The brute-force loop wastes billions of cycles testing pairs where the shorter wall is already locked in and the width is only getting smaller.

#### 3.3 The Core Insight & Why It Is Safe
Why can we throw away the shorter wall without ever missing the global maximum?
- Suppose `height[L] < height[R]`. Right now, the area is `height[L] * (R - L)`.
- Pick *any* other wall `R'` strictly inside `(L, R)`. Its area with `L` is `min(height[L], height[R']) * (R' - L)`.
- Even if `height[R']` is huge, `min(height[L], height[R'])` can't exceed `height[L]`, and `(R' - L)` is strictly smaller than `(R - L)`.
- That means `Area(L, R') < Area(L, R)` for **every** `R'` between `L` and `R`. Wall `L` has already achieved its best possible area with `R`, so moving `L++` is 100% safe!

#### 3.4 Pointer Roles & Search-Space Regions
- `left`: Starts at `0`, moving right whenever `height[left] < height[right]`.
- `right`: Starts at `N - 1`, moving left whenever `height[right] <= height[left]`.
- `maxArea`: Tracks the largest water volume seen so far.

| Region | Index Range | What It Represents |
| :--- | :--- | :--- |
| **Left Discarded** | `[0 ... left - 1]` | Shorter walls that already hit their best possible width |
| **Active Frontier** | `[left ... right]` | Remaining wall pairs that could still beat `maxArea` |
| **Right Discarded** | `[right + 1 ... N - 1]` | Shorter walls that already hit their best possible width |

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Loop{"left &lt; right?"} -->|"No"| Done["🎯 Return maxArea"]
    Loop -->|"Yes"| Calc["📐 area = min(h["L"], h["R"]) * (R - L)<br/>maxArea = max(maxArea, area)"]
    Calc --> Gate{"h["left"] &lt; h["right"]?"}
    Gate -->|"Yes"| MoveL["👉 Discard Shorter Left<br/>left++"] --> Loop
    Gate -->|"No"| MoveR["👈 Discard Shorter/Equal Right<br/>right--"] --> Loop

    style Loop fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Done fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style MoveL fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style MoveR fill:#fff3e0,stroke:#ef6c00,color:#e65100
```

#### 3.5 Step-by-Step Decision Rules
While `left < right`:
1. Compute `width = right - left` and `currentArea = Math.Min(height[left], height[right]) * width`.
2. Update `maxArea = Math.Max(maxArea, currentArea)`.
3. **Move the limiting wall:** If `height[left] < height[right]`, advance `left++`; otherwise (including ties), move `right--`. (When heights are equal, neither wall can form a larger area with an inner wall while keeping that same height, so moving either one is safe.)

#### 3.6 Concrete Dry Runs (Happy Path & Edge Cases)

**Happy Path:** `height = [1, 8, 6, 2, 5, 4, 8, 3, 7]` (`N = 9`).

| Step | `left` (`h_L`) | `right` (`h_R`) | Width (`R - L`) | Limiting Height | Current Area | `maxArea` | Action & Why |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| 1 | 0 (`1`) | 8 (`7`) | 8 | `min(1, 7) = 1` | `1 * 8 = 8` | 8 | `h_L < h_R` -> discard `L` (`left++`) |
| 2 | 1 (`8`) | 8 (`7`) | 7 | `min(8, 7) = 7` | `7 * 7 = 49` | **49** | `h_R < h_L` -> discard `R` (`right--`) |
| 3 | 1 (`8`) | 7 (`3`) | 6 | `min(8, 3) = 3` | `3 * 6 = 18` | 49 | `h_R < h_L` -> discard `R` (`right--`) |
| 4 | 1 (`8`) | 6 (`8`) | 5 | `min(8, 8) = 8` | `8 * 5 = 40` | 49 | Equal heights -> `right--` |
| 5 | 1 (`8`) | 5 (`4`) | 4 | `min(8, 4) = 4` | `4 * 4 = 16` | 49 | `h_R < h_L` -> discard `R` (`right--`) |
| 6 | 1 (`8`) | 4 (`5`) | 3 | `min(8, 5) = 5` | `5 * 3 = 15` | 49 | `h_R < h_L` -> discard `R` (`right--`) |
| 7 | 1 (`8`) | 3 (`2`) | 2 | `min(8, 2) = 2` | `2 * 2 = 4` | 49 | `h_R < h_L` -> discard `R` (`right--`) |
| 8 | 1 (`8`) | 2 (`6`) | 1 | `min(8, 6) = 6` | `6 * 1 = 6` | 49 | `h_R < h_L` -> discard `R` (`right--`) |
| 9 | 1 | 1 | 0 | - | - | **49** | Pointers meet; return `49`. |

**Edge Case Dry Run 1 (Uniform Heights):** `height = [5, 5, 5, 5]` (`N = 4`).

| Step | `left` (`h_L`) | `right` (`h_R`) | Width | Area | `maxArea` | Action |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| 1 | 0 (`5`) | 3 (`5`) | 3 | `5 * 3 = 15` | **15** | Equal heights -> `right--` (`2`) |
| 2 | 0 (`5`) | 2 (`5`) | 2 | `5 * 2 = 10` | 15 | Equal heights -> `right--` (`1`) |
| 3 | 0 (`5`) | 1 (`5`) | 1 | `5 * 1 = 5` | 15 | Equal heights -> `right--` (`0`), loop ends -> **Return `15`**. |

**Edge Case Dry Run 2 (Zero-Height Wall):** `height = [0, 2]` (`N = 2`).
- Step 1: `left = 0 (0)`, `right = 1 (2)`, `width = 1`, `area = min(0, 2) * 1 = 0`, `maxArea = 0`. Since `0 < 2`, `left++` -> `1`. Loop ends -> **Return `0`**.

#### 3.7 How to Recognize This Pattern in Unseen Problems
Reach for **boundary-limiting greedy two pointers** whenever:
- The objective depends **only on two endpoints** (like `min(A[L], A[R]) * (R - L)`), not on the bars in between.
- Moving inward **monotonically worsens one term** (here, width shrinks by 1), so you can prove the weaker endpoint can never improve.
- Contrast with *Trapping Rain Water* (#13): if intermediate bars *also* affect the answer at every column, you need running `leftMax`/`rightMax` rather than just `height[L]` and `height[R]`.

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1: Two Pointers Greedy Elimination (Optimal)**
  - *When to Use:* Always. Strictly O(N) single pass, strictly O(1) auxiliary space.
- **Approach 2: Two Pointers with Fast-Forward Skipping**
  - *When to Use:* Highly competitive programming optimization. When moving a pointer inward, if the next pillar is even shorter than the pillar just discarded, its area is guaranteed to be smaller; we can fast-forward past all shorter intermediate pillars with a `while` loop.

#### 4.2 Step-by-Step Natural Progression Flow
1. **Step 1: Setup:** Check `height.Length < 2`. Initialize `left = 0`, `right = n - 1`, `maxArea = 0`.
2. **Step 2: Main Convergence Loop:** While `left < right`.
3. **Step 3: Area Calculation & State Update:** Compute area and update `maxArea`.
4. **Step 4: Boundary Shift:** Increment `left` if `height[left] < height[right]`, else decrement `right`.
5. **Step 5: Return:** Return `maxArea`.

#### 4.3 Alternative Approaches Analysis
- **Monotonic Stack:** Monotonic stacks are appropriate for *Trapping Rain Water* (LeetCode #42) or *Largest Rectangle in Histogram* (LeetCode #84), where interior contours hold water or form bars. For Container With Most Water, water is bounded only by the two endpoint lines, making Two Pointers strictly superior.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Approach | Time (Best) | Time (Avg) | Time (Worst) | Auxiliary Space | Output Space | Cache Locality | In-Place Mutability | Streaming Suitability |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Two Pointers Greedy** | O(N) | O(N) | O(N) | O(1) | O(1) | High | Non-mutating | Poor (needs two ends) |
| **2. Fast-Forward Skipping**| O(N) | O(N) (fewer ops)| O(N) | O(1) | O(1) | High | Non-mutating | Poor |
| **3. Brute Force** | O(N^2) | O(N^2) | O(N^2) | O(1) | O(1) | High | Non-mutating | Poor |

---

### 5. Production Implementations (C# & Python)

#### C# (.NET 8/9)

```csharp
/*
 * ============================================================================
 * HEADER ANCHOR BLOCK: Container With Most Water
 * ============================================================================
 * Core Pattern      : Two Pointers Greedy Boundary Elimination
 * Time Complexity   : O(N) strictly linear single pass
 * Space Complexity  : O(1) auxiliary space
 * Selection Rule    : Default to Two Pointers. Discard the shorter boundary at each step.
 * Defensive Traps   : Do not move the taller boundary—moving the taller boundary reduces width
 *                     while water height remains bottlenecked by the shorter boundary.
 * ============================================================================
 */

public class Solution
{
    /// <summary>
    /// Computes the maximum water volume trapped between two vertical lines.
    /// Operates in O(N) time and O(1) auxiliary space using greedy boundary elimination.
    /// </summary>
    public int MaxArea(int[] height)
    {
        // Guard Clause: Need at least 2 vertical lines to form a container
        if (height == null || height.Length < 2)
        {
            return 0;
        }

        int left = 0;
        int right = height.Length - 1;
        int maxArea = 0;

        while (left < right)
        {
            int hLeft = height[left];
            int hRight = height[right];
            int width = right - left;

            // Compute current container capacity
            int currentArea = Math.Min(hLeft, hRight) * width;
            if (currentArea > maxArea)
            {
                maxArea = currentArea;
            }

            // Invariant & Decision Gate:
            // The water ceiling is strictly bottlenecked by the shorter pillar.
            // Any container using this shorter pillar with an inward boundary will have
            // a strictly smaller width and a height <= shorter pillar.
            // Therefore, the shorter pillar can NEVER achieve a larger area. Discard it!
            if (hLeft < hRight)
            {
                // Discard left pillar and advance inward
                left++;
            }
            else
            {
                // Discard right pillar and advance inward (handles equal heights symmetrically)
                right--;
            }
        }

        return maxArea;
    }
}

/// <summary>
/// Approach 2: Two Pointers with Fast-Forward Skipping.
/// Skips intermediate pillars that are shorter than the boundary just eliminated.
/// </summary>
public class SolutionFastForward
{
    public int MaxArea(int[] height)
    {
        if (height == null || height.Length < 2) return 0;

        int left = 0;
        int right = height.Length - 1;
        int maxArea = 0;

        while (left < right)
        {
            int hLeft = height[left];
            int hRight = height[right];
            int width = right - left;

            int currentArea = Math.Min(hLeft, hRight) * width;
            if (currentArea > maxArea)
            {
                maxArea = currentArea;
            }

            if (hLeft < hRight)
            {
                // Fast-forward past any intermediate pillars that cannot beat hLeft
                while (left < right && height[left] <= hLeft)
                {
                    left++;
                }
            }
            else
            {
                // Fast-forward past any intermediate pillars that cannot beat hRight
                while (left < right && height[right] <= hRight)
                {
                    right--;
                }
            }
        }

        return maxArea;
    }
}
```

#### Python (3.11+)

```python
class Solution:
    """
    Computes the maximum water volume trapped between two vertical lines.
    Operates in O(N) time and O(1) auxiliary space using greedy boundary elimination.
    """

    def maxArea(self, height: list[int]) -> int:
        # Guard Clause: Need at least 2 lines to form a container
        if not height or len(height) < 2:
            return 0

        left = 0
        right = len(height) - 1
        max_area = 0

        while left < right:
            h_left = height[left]
            h_right = height[right]
            width = right - left

            # Water level is bounded by the shorter of the two walls
            current_area = min(h_left, h_right) * width
            if current_area > max_area:
                max_area = current_area

            # Always discard the shorter wall: keeping it while shrinking width
            # can never produce a larger area.
            if h_left < h_right:
                left += 1
            else:
                right -= 1

        return max_area
```

---


## 11. 3Sum (LeetCode #15)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#two-pointers` `#sorting` `#k-sum` `#deduplication` `#pruning` |
| **LeetCode Link** | [3Sum](https://leetcode.com/problems/3sum/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given an integer array `nums`, return all the unique triplets `[nums[i], nums[j], nums[k]]` such that i != j, i != k, j != k, and nums[i] + nums[j] + nums[k] == 0.
- **Strict Contract:** The solution set must **not** contain duplicate triplets.
- **Key Constraints:**
  - `3 <= nums.Length <= 3000`
  - `-10^5 <= nums[i] <= 10^5`
- **Senior Edge Cases to Defend:**
  - All zeros: `nums = [0, 0, 0, 0]` => `[[0, 0, 0]]`. Must produce exactly one triplet without duplicate sets.
  - Heavy duplicate clusters: E.g., `nums = [-2, 0, 0, 2, 2]` => `[[-2, 0, 2]]`.
  - No valid triplets: `nums = [1, 2, 3]` => `[]`.
  - Smallest element positive: `nums[0] > 0` => early termination.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Fix an anchor element i and execute Two Sum II on the sorted remaining subarray [i + 1 ... N - 1], suppressing duplicate triplets in-place without heap HashSet allocations.
- **Sample 1:**
  - **Input:** `nums = [-1, 0, 1, 2, -1, -4]`
  - **Output:** `[[-1, -1, 2], [-1, 0, 1]]`
  - **Explanation:** Sorted array is `[-4, -1, -1, 0, 1, 2]`. Distinct zero-sum triplets are identified without repeats.
- **Sample 2:**
  - **Input:** `nums = [0, 1, 1]`
  - **Output:** `[]`

### 3. How to Think About It (Mental Model & Why It Works)

#### 3.0 What to Say Out Loud (45-Minute Interview Talk Track)
- **Clarify:** *"We need all unique value triplets summing to `0`—so duplicate values in the array are allowed, but duplicate triplets in the output are not, and index order inside each triplet doesn't matter, right? Is it okay to sort the input array in place?"*
- **Naive Baseline:** *"The brute-force solution tries all three-index combinations in `O(N^3)` time and relies on a `HashSet` to deduplicate triplets."*
- **Spot the Bottleneck:** *"Beyond `O(N^3)` timing out at `N = 3000`, using a `HashSet` of sorted tuples adds heavy allocation and hashing overhead."*
- **Optimal Pivot:** *"If you and I sort the array first in `O(N log N)`, we can fix one anchor `nums[i]` and run Two Sum II (`left`, `right`) on the rest of the array—skipping adjacent duplicates in place so we hit `O(N^2)` time and `O(1)` extra space."*

#### 3.1 The Big Idea (Intuitive Analogy)
Imagine trying to balance a three-legged stool so that `a + b + c = 0`. If all three legs are moving around at once, coordinating them is messy (`O(N^3)`).
So let's bolt one leg into the floor: fix `a = nums[i]`. Now the other two legs only need to satisfy `b + c = -nums[i]`, which is just **Two Sum II**!
By sorting the array first, we get two huge advantages for free:
1. We can sweep `left` and `right` inward in linear time for each anchor.
2. Identical numbers sit right next to each other, so we can skip duplicates simply by checking neighbors—no `HashSet` needed.

#### 3.2 The Brute-Force Baseline & Where It Wastes Work
- **Brute Force (`O(N^3)`):** Testing every triplet takes `N(N - 1)(N - 2) / 6` ~ `4.5 * 10^9` operations for `N = 3000`, which times out.
- **HashSet Deduplication Overhead:** Sorting each valid triplet and inserting it into a `HashSet<List<int>>` or `HashSet<(int, int, int)>` creates unnecessary heap allocations and boxing. Handling deduplication directly with pointer skips is much cleaner and faster.

#### 3.3 The Core Insight & Why It Is Safe
Sorting in `O(N log N)` gives us three simple, rock-solid rules that keep the runtime at `O(N^2)` and guarantee zero duplicate triplets:
1. **Early Positive Stop:** Once `nums[i] > 0`, every number to its right is also positive, so `nums[i] + nums[left] + nums[right]` can never be `0`. We can `break` immediately!
2. **Outer Anchor Deduplication:** If `i > 0` and `nums[i] == nums[i - 1]`, we skip `i` (`continue`), because we already found every valid triplet starting with that value on the previous iteration.
3. **Inner Pointer Deduplication:** Whenever `sum == 0`, we record `[nums[i], nums[left], nums[right]]`, move both `left++` and `right--`, and then skip any adjacent identical values on both sides (`while (left < right && nums[left] == nums[left - 1]) left++;` and the mirror for `right`).

#### 3.4 Pointer Roles & Search-Space Regions
- `i`: Outer anchor moving from `0` to `N - 3`.
- `left`: Inner lower pointer starting at `i + 1`.
- `right`: Inner upper pointer starting at `N - 1`.

| Region | Index Range | What It Represents |
| :--- | :--- | :--- |
| **Exhausted Anchors** | `[0 ... i - 1]` | Anchors whose triplets are already collected |
| **Fixed Anchor** | `[i]` | Current first element of the triplet |
| **Left Discarded** | `[i + 1 ... left - 1]` | Values too small for anchor `nums[i]` |
| **Active Pair Window** | `[left ... right]` | Remaining candidates for the pair `(b, c)` |
| **Right Discarded** | `[right + 1 ... N - 1]` | Values too large for anchor `nums[i]` |

#### 3.5 Step-by-Step Decision Rules
For each `i` from `0` to `N - 3`:
1. If `nums[i] > 0`, `break` (no more zero-sum triplets are possible).
2. If `i > 0 && nums[i] == nums[i - 1]`, `continue` (skip duplicate anchor).
3. Set `left = i + 1`, `right = N - 1`. While `left < right`:
   - Compute `sum = nums[i] + nums[left] + nums[right]`.
   - If `sum == 0`: add `[nums[i], nums[left], nums[right]]`, do `left++` and `right--`, then skip adjacent duplicates on `left` and `right`.
   - If `sum < 0`: `left++`.
   - If `sum > 0`: `right--`.

#### 3.6 Concrete Dry Runs (Happy Path & Edge Cases)

**Happy Path:** `nums = [-1, 0, 1, 2, -1, -4]` -> sorted: `[-4, -1, -1, 0, 1, 2]` (`N = 6`).

- **Anchor `i = 0` (`nums[0] = -4`):** Need pair sum `4`.
  - `left = 1 (-1), right = 5 (2)`: `sum = -3 < 0` -> `left++`
  - `left = 2 (-1), right = 5 (2)`: `sum = -3 < 0` -> `left++`
  - `left = 3 (0), right = 5 (2)`: `sum = -2 < 0` -> `left++`
  - `left = 4 (1), right = 5 (2)`: `sum = -1 < 0` -> `left++` (`left == right`, loop ends).
- **Anchor `i = 1` (`nums[1] = -1`):** Need pair sum `1`.
  - `left = 2 (-1), right = 5 (2)`: `sum = -1 + (-1) + 2 = 0` -> **Found `[-1, -1, 2]`!** `left -> 3`, `right -> 4` (no duplicates to skip).
  - `left = 3 (0), right = 4 (1)`: `sum = -1 + 0 + 1 = 0` -> **Found `[-1, 0, 1]`!** `left -> 4`, `right -> 3` (loop ends).
- **Anchor `i = 2` (`nums[2] = -1`):** `nums[2] == nums[1]` -> skipped immediately!
- **Anchor `i = 3` (`nums[3] = 0`):** `left = 4 (1), right = 5 (2)` -> `sum = 3 > 0` -> `right--` (loop ends).
- **Result:** `[[-1, -1, 2], [-1, 0, 1]]`.

**Edge Case Dry Run (All Zeros):** `nums = [0, 0, 0, 0]` (`N = 4`).

| Step | `i` | `left` | `right` | `sum` | Action & Duplicate-Skipping Behavior |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 1 | 0 (`0`) | 1 (`0`) | 3 (`0`) | 0 | **Found `[0, 0, 0]`!** `left -> 2`, `right -> 2`. Inner `left < right` is now false, loop ends. |
| 2 | 1 (`0`) | - | - | - | `nums[1] == nums[0]` -> **Outer duplicate skipped (`continue`)!** |
| 3 | - | - | - | - | Loop reaches `i = 2 == n - 2`, ends -> **Return `[[0, 0, 0]]`**. |

#### 3.7 How to Recognize This Pattern in Unseen Problems
Reach for **fixed anchor + opposing calipers (sort + deduplicate)** whenever:
- You need **all unique triplets** (or `K`-tuples) that hit a target sum, or the closest sum to a target (like *3Sum Closest*).
- Input size is `N <= 3000`, which is the classic signal that `O(N^2)` is the intended optimal complexity.
- Duplicate values exist in the input, and the prompt forbids duplicate combinations in the output.

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1: Sort + Two Pointers (Optimal)**
  - *When to Use:* Always. O(N^2) time, O(1) auxiliary space (sorting takes O(log N) stack space). Handles deduplication natively in-place.
- **Approach 2: Sort + HashSet Lookup for Complement**
  - *When to Use:* Useful when building a generalized K-sum solver with memoized lookup maps, but strictly inferior for 3Sum due to hash allocation and boxing costs.

#### 4.2 Step-by-Step Natural Progression Flow
1. **Step 1: Guard & Sort:** Check `nums.Length < 3`. Sort `nums` in ascending order.
2. **Step 2: Outer Anchor Loop:** Iterate i = 0 ... N - 3. Apply positive break and duplicate skipping.
3. **Step 3: Inner Opposing Pointers:** Set `left = i + 1`, `right = N - 1`.
4. **Step 4: Convergence & In-Place Deduplication:** Probe sum, adjust pointers, skip consecutive identical elements.

#### 4.3 Alternative Approaches Analysis
- **No-Sort HashSet Approach:** Useful only if input cannot be mutated and copying the array is forbidden. Uses outer loop i, inner loop j, and a `HashSet<int>` to find complement -(nums[i] + nums[j]). However, preventing duplicate triplets without sorting requires hashing sorted 3-tuples, which causes high memory and GC pressure.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Approach | Time (Best) | Time (Avg) | Time (Worst) | Auxiliary Space | Output Space | Cache Locality | In-Place Mutability | Streaming Suitability |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Sort + Two Pointers** | O(N log N) | O(N^2) | O(N^2) | O(1) (or O(log N) stack)| O(K) triplets | High | Mutates input array | Poor |
| **2. Sort + HashSet** | O(N log N) | O(N^2) | O(N^2) | O(N) hash table | O(K) triplets | Moderate | Mutates input array | Poor |
| **3. Brute Force** | O(N^3) | O(N^3) | O(N^3) | O(K) hash set | O(K) triplets | High | Non-mutating | Poor |

---

### 5. Production Implementations (C# & Python)

#### C# (.NET 8/9)

```csharp
/*
 * ============================================================================
 * HEADER ANCHOR BLOCK: 3Sum
 * ============================================================================
 * Core Pattern      : Fixed Anchor + Opposing Two Pointers (In-Place Deduplication)
 * Time Complexity   : O(N^2) dominated by N inner two-pointer scans
 * Space Complexity  : O(1) auxiliary space beyond introsort stack frames
 * Selection Rule    : Default to Sort + Two Pointers for optimal time and zero memory overhead.
 * Defensive Traps   : Skip duplicates at BOTH outer anchor (i > 0 && nums[i] == nums[i-1])
 *                     AND inner boundaries after a match to prevent identical triplets.
 *                     Break outer loop early if nums[i] > 0 (positive sum impossible).
 * ============================================================================
 */

public class Solution
{
    /// <summary>
    /// Finds all unique triplets in the array that sum to zero.
    /// Operates in O(N^2) time and O(1) auxiliary space without HashSet allocations.
    /// </summary>
    public IList<IList<int>> ThreeSum(int[] nums)
    {
        var result = new List<IList<int>>();

        // Guard Clause: Need at least 3 elements to form a triplet
        if (nums == null || nums.Length < 3)
        {
            return result;
        }

        // Sort in O(N log N) to enable monotonic two-pointer convergence & deduplication
        Array.Sort(nums);
        int n = nums.Length;

        // Outer Anchor Loop: Fix the first element of the triplet
        for (int i = 0; i < n - 2; i++)
        {
            // Pruning Invariant 1:
            // Since the array is sorted, if the smallest element of the triplet is positive,
            // the sum of any three numbers from this point forward must be strictly > 0.
            if (nums[i] > 0)
            {
                break;
            }

            // Deduplication Invariant 1:
            // Skip duplicate outer anchors to avoid evaluating identical triplet sets
            if (i > 0 && nums[i] == nums[i - 1])
            {
                continue;
            }

            // Inner Two-Pointer Calipers
            int left = i + 1;
            int right = n - 1;

            while (left < right)
            {
                int sum = nums[i] + nums[left] + nums[right];

                if (sum == 0)
                {
                    // Valid triplet identified
                    result.Add(new List<int> { nums[i], nums[left], nums[right] });

                    // Advance pointers past current matched values
                    left++;
                    right--;

                    // Deduplication Invariant 2: Skip identical adjacent values from left
                    while (left < right && nums[left] == nums[left - 1])
                    {
                        left++;
                    }

                    // Deduplication Invariant 3: Skip identical adjacent values from right
                    while (left < right && nums[right] == nums[right + 1])
                    {
                        right--;
                    }
                }
                else if (sum < 0)
                {
                    // Sum too small; advance left pointer to larger value
                    left++;
                }
                else
                {
                    // Sum too large; advance right pointer to smaller value
                    right--;
                }
            }
        }

        return result;
    }
}
```

#### Python (3.11+)

```python
class Solution:
    """
    Finds all unique triplets in the array that sum to zero.
    Operates in O(N^2) time and O(1) auxiliary space (excluding sorting/output).
    """

    def threeSum(self, nums: list[int]) -> list[list[int]]:
        result: list[list[int]] = []
        if not nums or len(nums) < 3:
            return result

        # Sort in-place to enable monotonic two-pointer scan and duplicate skipping
        nums.sort()
        n = len(nums)

        for i in range(n - 2):
            # Early pruning: if the smallest element is positive, no triplet can sum to 0
            if nums[i] > 0:
                break

            # Outer deduplication: skip identical anchor values
            if i > 0 and nums[i] == nums[i - 1]:
                continue

            left = i + 1
            right = n - 1

            while left < right:
                total = nums[i] + nums[left] + nums[right]

                if total == 0:
                    result.append([nums[i], nums[left], nums[right]])
                    left += 1
                    right -= 1

                    # Inner deduplication: skip identical adjacent values on both sides
                    while left < right and nums[left] == nums[left - 1]:
                        left += 1
                    while left < right and nums[right] == nums[right + 1]:
                        right -= 1
                elif total < 0:
                    left += 1
                else:
                    right -= 1

        return result
```

---


## 12. 4Sum (LeetCode #18)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | 🔥 High |
| **Pattern Tags** | `#k-sum` `#two-pointers` `#recursion-pruning` `#deduplication` `#overflow-defense` |
| **LeetCode Link** | [4Sum](https://leetcode.com/problems/4sum/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given an array `nums` of n integers, return an array of all unique quadruplets `[nums[a], nums[b], nums[c], nums[d]]` such that:
  - 0 <= a, b, c, d < n
  - a, b, c, and d are distinct.
  - nums[a] + nums[b] + nums[c] + nums[d] == target
- **Strict Contract:** No duplicate quadruplets in output.
- **Key Constraints:**
  - `1 <= nums.Length <= 200`
  - `-10^9 <= nums[i] <= 10^9`
  - `-10^9 <= target <= 10^9`
- **Senior Edge Cases to Defend:**
  - 32-bit Integer Overflow: Summing four integers up to 10^9 can reach 4 x 10^9, exceeding standard 32-bit signed integer capacity (`int.MaxValue` ~ 2.14 x 10^9). Must use 64-bit integer arithmetic (`long`).
  - Target requiring 4 identical elements: E.g., `nums = [2, 2, 2, 2, 2]`, `target = 8` => exactly one quadruplet `[[2, 2, 2, 2]]`.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Generalize Two Sum II and 3Sum to K = 4 dimensions using nested anchors, two-level boundary pruning, 64-bit overflow prevention, and in-place deduplication.
- **Sample 1:**
  - **Input:** `nums = [1, 0, -1, 0, -2, 2]`, `target = 0`
  - **Output:** `[[-2, -1, 1, 2], [-2, 0, 0, 2], [-1, 0, 0, 1]]`
- **Sample 2:**
  - **Input:** `nums = [2, 2, 2, 2, 2]`, `target = 8`
  - **Output:** `[[2, 2, 2, 2]]`

### 3. How to Think About It (Mental Model & Why It Works)

#### 3.0 What to Say Out Loud (45-Minute Interview Talk Track)
- **Clarify:** *"We need all unique quadruplets with distinct indices summing to `target`, right? Notice `nums[i]` can be up to `10^9`, so summing four numbers can reach `4 * 10^9` and overflow a 32-bit `int`—I'll use `long` in C#."*
- **Naive Baseline:** *"A brute-force 4-nested loop checks all quadruplets in `O(N^4)` time, and deduplicating with a `HashSet` adds extra memory overhead."*
- **Spot the Bottleneck:** *"Even with `N <= 200`, `O(N^4)` does ~66 million iterations and misses obvious early exits when the smallest or largest remaining elements can't possibly reach `target`."*
- **Optimal Pivot:** *"If you and I sort the array first, we can fix two outer anchors `i` and `j`, run Two Sum II (`left`, `right`) on the remainder in `O(N^3)` time and `O(1)` extra space, and add min/max sum pruning at both anchor levels."*

#### 3.1 The Big Idea (Intuitive Analogy)
Imagine a set of nested Russian Matryoshka dolls. Solving 4Sum all at once feels intimidating, so you open the outer doll first: fix `nums[i]`.
Inside is just a **3Sum** problem! Open the second doll: fix `nums[j]`.
Inside is just **Two Sum II**, which we already know how to solve with opposing pointers (`left`, `right`).

To keep from wasting time on hopeless branches, you and I can also install an **early-warning radar** at each anchor level:
- Check the **smallest possible sum** from here (`nums[i] + nums[i+1] + nums[i+2] + nums[i+3]`). If even the smallest possible sum is already bigger than `target`, nothing later in the sorted array can be smaller—`break` right away!
- Check the **largest possible sum** from here (`nums[i] + nums[n-1] + nums[n-2] + nums[n-3]`). If even the largest possible sum is still smaller than `target`, `nums[i]` is too small to ever work—`continue` to the next `i`!

#### 3.2 The Brute-Force Baseline & Where It Wastes Work
- **Quartic Loops (`O(N^4)`):** Four nested loops without pruning execute roughly `N^4 / 24` iterations (~66 million for `N = 200`), wasting time on branches that are guaranteed to be too small or too large.
- **The 32-Bit Integer Overflow Trap:**
  ```csharp
  int sum = nums[i] + nums[j] + nums[left] + nums[right]; // BUG: Overflows to negative!
  ```
  In C#, 32-bit signed overflow wraps silently into negative numbers by default. A quadruplet summing to `+3 * 10^9` wraps negative and breaks your comparison with `target`.

#### 3.3 The Core Insight & Why It Is Safe
1. **64-Bit Arithmetic:** Casting to `long` before adding (`(long)nums[i] + nums[j] + nums[left] + nums[right]`) completely prevents overflow.
2. **Min/Max Bounds Pruning:** Because the array is sorted, the smallest 4-sum starting at `i` uses the 3 elements right after `i`, and the largest uses the last 3 elements of the array. Skipping branches whose `[minSum, maxSum]` range doesn't contain `target` is 100% lossless and cuts real-world runtime dramatically.
3. **In-Place Deduplication:** Just like 3Sum, skipping adjacent equal values at `i`, `j`, `left`, and `right` guarantees zero duplicate quadruplets without any `HashSet`.

#### 3.4 Pointer Roles & Search-Space Regions
- `i`: First anchor (`0 ... N - 4`).
- `j`: Second anchor (`i + 1 ... N - 3`).
- `left`: Lower pointer (`j + 1`).
- `right`: Upper pointer (`N - 1`).

| Region | Index Range | What It Represents |
| :--- | :--- | :--- |
| **Exhausted Anchor 1** | `[0 ... i - 1]` | First-level anchors already processed |
| **Anchor 1** | `[i]` | Current fixed first element |
| **Exhausted Anchor 2** | `[i + 1 ... j - 1]` | Second-level anchors already processed for `i` |
| **Anchor 2** | `[j]` | Current fixed second element |
| **Left Discarded** | `[j + 1 ... left - 1]` | Values too small for `(i, j)` |
| **Active Pair Window** | `[left ... right]` | Remaining candidates for the last two elements |
| **Right Discarded** | `[right + 1 ... N - 1]` | Values too large for `(i, j)` |

#### 3.5 Step-by-Step Decision Rules
1. **Outer loop (`i`):** Skip if `i > 0 && nums[i] == nums[i - 1]`. Break if `minSum1 > target`; continue if `maxSum1 < target`.
2. **Inner anchor (`j = i + 1`):** Skip if `j > i + 1 && nums[j] == nums[j - 1]`. Break if `minSum2 > target`; continue if `maxSum2 < target`.
3. **Two pointers (`left < right`):** Compute 64-bit `sum`:
   - If `sum == target`: record quadruplet, `left++`, `right--`, then skip adjacent duplicates on both `left` and `right`.
   - If `sum < target`: `left++`.
   - If `sum > target`: `right--`.

#### 3.6 Concrete Dry Runs (Happy Path & Edge Cases)

**Happy Path:** `nums = [1, 0, -1, 0, -2, 2]`, `target = 0` -> sorted: `[-2, -1, 0, 0, 1, 2]` (`N = 6`).

- **Anchor `i = 0` (`-2`):** `minSum1 = -3 <= 0`, `maxSum1 = 1 >= 0` (valid).
  - `j = 1 (-1)`: `left = 2 (0), right = 5 (2)` -> `sum = -1 < 0` -> `left -> 3 (0)` -> `sum = -1 < 0` -> `left -> 4 (1)` -> `sum = 0` -> **Found `[-2, -1, 1, 2]`!**
  - `j = 2 (0)`: `left = 3 (0), right = 5 (2)` -> `sum = 0` -> **Found `[-2, 0, 0, 2]`!**
- **Anchor `i = 1` (`-1`):**
  - `j = 2 (0)`: `left = 3 (0), right = 4 (1)` -> `sum = 0` -> **Found `[-1, 0, 0, 1]`!**
- **Result:** `[[-2, -1, 1, 2], [-2, 0, 0, 2], [-1, 0, 0, 1]]`.

**Edge Case Dry Run (All Identical Elements):** `nums = [2, 2, 2, 2, 2]`, `target = 8` (`N = 5`).

| Step | `i` | `j` | `left` | `right` | `sum` | Action & Deduplication Behavior |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| 1 | 0 (`2`) | 1 (`2`) | 2 (`2`) | 4 (`2`) | 8 | **Found `[2, 2, 2, 2]`!** `left -> 3`, `right -> 3`. Inner loop ends. |
| 2 | 0 (`2`) | 2 (`2`) | - | - | - | `j > i + 1` and `nums[2] == nums[1]` -> **Level 2 duplicate skipped!** |
| 3 | 1 (`2`) | - | - | - | - | `i > 0` and `nums[1] == nums[0]` -> **Level 1 duplicate skipped!** |
| 4 | - | - | - | - | - | Loop reaches `i = 2 > n - 4`, ends -> **Return `[[2, 2, 2, 2]]`**. |

#### 3.7 How to Recognize This Pattern in Unseen Problems
Reach for **nested anchors + min/max pruning + opposing pointers** whenever:
- A problem generalizes 2Sum/3Sum to **4 elements or arbitrary `K`-Sum** on small-to-medium `N` (`N <= 200`).
- Element values are large enough (`10^9`) that summing `K` numbers can overflow 32-bit integers.
- You can reduce `K`-Sum recursively down to `K = 2` (Two Sum II) while skipping adjacent duplicates at every level.

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1: Iterative Two Pointers with Pruning (Optimal for K = 4)**
  - *When to Use:* Standard in production for fixed 4Sum. Strictly O(N^3) worst-case, with practical runtime cut by up to 80% via branch pruning. O(1) auxiliary space.
- **Approach 2: Generalized Recursive K-Sum**
  - *When to Use:* When the problem asks for arbitrary K-Sum (K = 3, 4, 5, ...). Uses recursion to reduce K-Sum to (K-1)-Sum until base case K = 2.

#### 4.2 Step-by-Step Natural Progression Flow
1. **Step 1: Guard & Sort:** Check length < 4. Sort array.
2. **Step 2: Loop i with Pruning:** Check min-sum and max-sum, deduplicate.
3. **Step 3: Loop j with Pruning:** Check min-sum and max-sum, deduplicate.
4. **Step 4: Two Pointers:** Converge `left` and `right`, compute 64-bit sum, record quadruplets, skip adjacent duplicates.

#### 4.3 Alternative Approaches Analysis
- **Hash Map of Pair Sums (O(N^2) Time & O(N^2) Space):** Precompute sums of all pairs in `Dictionary<int, List<(int, int)>>`, then find pairs that add to target. Flaw: Handling duplicate indices and duplicate quadruplets becomes a combinatorial nightmare requiring heavy post-processing deduplication.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Approach | Time (Best) | Time (Avg) | Time (Worst) | Auxiliary Space | Output Space | Cache Locality | In-Place Mutability | Streaming Suitability |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Iterative Pruned** | O(N log N) (pruned)| O(N^3) | O(N^3) | O(1) | O(K) | High | Mutates input array | Poor |
| **2. Recursive K-Sum** | O(N^K-1) | O(N^K-1) | O(N^K-1) | O(K) stack frames | O(K) | High | Mutates input array | Poor |
| **3. Pair Hash Map** | O(N^2) | O(N^2) | O(N^2) | O(N^2) pairs | O(K) | Moderate | Non-mutating | Poor |

---

### 5. Production Implementations (C# & Python)

#### C# (.NET 8/9)

```csharp
/*
 * ============================================================================
 * HEADER ANCHOR BLOCK: 4Sum
 * ============================================================================
 * Core Pattern      : Nested Anchors + Two Pointers with Multi-Level Branch Pruning
 * Time Complexity   : O(N^3) with significant real-world acceleration from pruning
 * Space Complexity  : O(1) auxiliary space beyond introsort recursion stack
 * Selection Rule    : Default to Approach 1 for K=4; transition to Approach 2 for general K-Sum.
 * Defensive Traps   : ALWAYS cast intermediate sums to (long) to prevent 32-bit signed integer overflow.
 *                     Prune aggressively using theoretical min-sum and max-sum bounds.
 * ============================================================================
 */

public class Solution
{
    /// <summary>
    /// Finds all unique quadruplets summing to target using two-level pruning and two pointers.
    /// Defends strictly against 32-bit arithmetic overflow using 64-bit integer casts.
    /// </summary>
    public IList<IList<int>> FourSum(int[] nums, int target)
    {
        var result = new List<IList<int>>();

        // Guard Clause: Need at least 4 elements to form a quadruplet
        if (nums == null || nums.Length < 4)
        {
            return result;
        }

        // Sort to establish monotonicity for pruning and two-pointer traversal
        Array.Sort(nums);
        int n = nums.Length;

        // Level 1 Anchor: First Element
        for (int i = 0; i < n - 3; i++)
        {
            // Level 1 Deduplication: Skip identical first anchor values
            if (i > 0 && nums[i] == nums[i - 1])
            {
                continue;
            }

            // Pruning Invariant 1 (Level 1 Minimum Bound):
            // The smallest possible sum with anchor nums[i] uses the 3 immediate next smallest elements.
            // If this minimum sum exceeds target, no valid quadruplet can be formed from this point.
            long minSum1 = (long)nums[i] + nums[i + 1] + nums[i + 2] + nums[i + 3];
            if (minSum1 > target)
            {
                break; // Break outer loop completely
            }

            // Pruning Invariant 2 (Level 1 Maximum Bound):
            // The largest possible sum with anchor nums[i] uses the 3 largest elements at the end of the array.
            // If this maximum sum is less than target, nums[i] is too small; advance to next anchor.
            long maxSum1 = (long)nums[i] + nums[n - 1] + nums[n - 2] + nums[n - 3];
            if (maxSum1 < target)
            {
                continue; // Continue to next candidate for i
            }

            // Level 2 Anchor: Second Element
            for (int j = i + 1; j < n - 2; j++)
            {
                // Level 2 Deduplication: Skip identical second anchor values within current branch
                if (j > i + 1 && nums[j] == nums[j - 1])
                {
                    continue;
                }

                // Pruning Invariant 3 (Level 2 Minimum Bound):
                long minSum2 = (long)nums[i] + nums[j] + nums[j + 1] + nums[j + 2];
                if (minSum2 > target)
                {
                    break; // Break inner loop j
                }

                // Pruning Invariant 4 (Level 2 Maximum Bound):
                long maxSum2 = (long)nums[i] + nums[j] + nums[n - 1] + nums[n - 2];
                if (maxSum2 < target)
                {
                    continue; // Continue to next candidate for j
                }

                // Inner Core: Opposing Calipers for remaining two elements
                int left = j + 1;
                int right = n - 1;

                while (left < right)
                {
                    // Defensive Overflow Cast: Summing 4 32-bit values requires 64-bit long
                    long sum = (long)nums[i] + nums[j] + nums[left] + nums[right];

                    if (sum == target)
                    {
                        result.Add(new List<int> { nums[i], nums[j], nums[left], nums[right] });

                        left++;
                        right--;

                        // Deduplication: Skip duplicate left elements
                        while (left < right && nums[left] == nums[left - 1])
                        {
                            left++;
                        }

                        // Deduplication: Skip duplicate right elements
                        while (left < right && nums[right] == nums[right + 1])
                        {
                            right--;
                        }
                    }
                    else if (sum < target)
                    {
                        left++; // Increase sum monotonically
                    }
                    else
                    {
                        right--; // Decrease sum monotonically
                    }
                }
            }
        }

        return result;
    }
}
```

#### Python (3.11+)

```python
class Solution:
    """
    Finds all unique quadruplets summing to target using two-level pruning and two pointers.
    Python integers have arbitrary precision, so 32-bit overflow does not occur.
    """

    def fourSum(self, nums: list[int], target: int) -> list[list[int]]:
        result: list[list[int]] = []
        if not nums or len(nums) < 4:
            return result

        nums.sort()
        n = len(nums)

        for i in range(n - 3):
            # Level 1 deduplication
            if i > 0 and nums[i] == nums[i - 1]:
                continue

            # Level 1 pruning: minimum possible sum with anchor i exceeds target
            if nums[i] + nums[i + 1] + nums[i + 2] + nums[i + 3] > target:
                break

            # Level 1 pruning: maximum possible sum with anchor i is below target
            if nums[i] + nums[n - 1] + nums[n - 2] + nums[n - 3] < target:
                continue

            for j in range(i + 1, n - 2):
                # Level 2 deduplication
                if j > i + 1 and nums[j] == nums[j - 1]:
                    continue

                # Level 2 pruning: minimum possible sum with anchors (i, j) exceeds target
                if nums[i] + nums[j] + nums[j + 1] + nums[j + 2] > target:
                    break

                # Level 2 pruning: maximum possible sum with anchors (i, j) is below target
                if nums[i] + nums[j] + nums[n - 1] + nums[n - 2] < target:
                    continue

                left = j + 1
                right = n - 1

                while left < right:
                    total = nums[i] + nums[j] + nums[left] + nums[right]

                    if total == target:
                        result.append([nums[i], nums[j], nums[left], nums[right]])
                        left += 1
                        right -= 1

                        # Skip duplicate inner values
                        while left < right and nums[left] == nums[left - 1]:
                            left += 1
                        while left < right and nums[right] == nums[right + 1]:
                            right -= 1
                    elif total < target:
                        left += 1
                    else:
                        right -= 1

        return result
```

---


## 13. Trapping Rain Water (LeetCode #42)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🔴 Hard |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#two-pointers` `#prefix-suffix-max` `#monotonic-stack` `#boundary-invariant` `#water-trapping` |
| **LeetCode Link** | [Trapping Rain Water](https://leetcode.com/problems/trapping-rain-water/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given n non-negative integers representing an elevation map where the width of each bar is 1, compute how much water it can trap after raining.
- **Assumptions & Contracts:**
  - Water cannot leak from the left boundary (< 0) or the right boundary (> n - 1).
  - Water is trapped vertically in columns above each pillar.
- **Key Constraints:**
  - `n == height.Length`
  - `1 <= n <= 2 * 10^4`
  - `0 <= height[i] <= 10^5`
- **Senior Edge Cases to Defend:**
  - Monotonically increasing or decreasing elevation: `height = [1, 2, 3, 4]` or `[4, 3, 2, 1]` => `0` water.
  - Fewer than 3 bars: Cannot form a basin => `0` water.
  - Large flat plateaus: `height = [3, 0, 0, 0, 3]` => 3 x 3 = 9 units of water.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Water trapped over column i is strictly governed by:
  Water[i] = max(0, min(leftMax_i, rightMax_i) - height[i])
  Achieve O(N) runtime and O(1) auxiliary space using the two-pointer boundary invariant.
- **Sample 1:**
  - **Input:** `height = [0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]`
  - **Output:** `6`
- **Sample 2:**
  - **Input:** `height = [4, 2, 0, 3, 2, 5]`
  - **Output:** `9`

### 3. How to Think About It (Mental Model & Why It Works)

#### 3.0 What to Say Out Loud (45-Minute Interview Talk Track)
- **Clarify:** *"All bar heights are non-negative integers, each bar has width 1, and water spills off the edges at index `< 0` and `>= n`, right? If `n < 3`, we can return `0` immediately."*
- **Naive Baseline:** *"At any index `i`, water trapped above it is `min(maxLeft, maxRight) - height[i]`. Scanning left and right for every index takes `O(N^2)` time."*
- **Spot the Bottleneck:** *"We can precompute `leftMax[]` and `rightMax[]` prefix/suffix arrays to drop time to `O(N)`, but that still allocates `O(N)` extra memory."*
- **Optimal Pivot:** *"Because water above a column only depends on the **shorter** of its two enclosing walls, you and I can walk `left` and `right` inward from both ends, tracking `leftMax` and `rightMax` in registers. Whenever `height[left] <= height[right]`, `leftMax` is guaranteed to be the bottleneck for `left`—giving `O(N)` time and `O(1)` space."*

#### 3.1 The Big Idea (Intuitive Analogy)
Imagine a canyon made of stone pillars after a heavy rainstorm. How deep can water pool directly above pillar `i`?
Water always spills over the **lower** of the two enclosing canyon walls:
`Water Level = min(tallest wall to the left, tallest wall to the right)`

Now imagine you and a friend start at opposite ends of the canyon (`left = 0` and `right = N - 1`), each keeping track of the tallest peak you've seen on your side so far (`leftMax` and `rightMax`).
Here's the magic trick: **whichever side has the shorter boundary is already locked in!**
If `height[left] <= height[right]`, we don't care whether there's a giant mountain hidden somewhere in the unexplored middle—any hidden mountain can only make the right wall *even taller*. It can never make the left ceiling lower. So we already know with 100% certainty that `leftMax` is the ceiling for column `left`, compute its water right away, and step `left++`.

#### 3.2 The Brute-Force Baseline & Where It Wastes Work
- **Brute Force (`O(N^2)`):** For every index `i`, scans left (`0 ... i`) and right (`i ... N - 1`) to find the two tallest walls.
- **Prefix/Suffix Arrays (`O(N)` Time, `O(N)` Space):** Precomputes `leftMax[N]` and `rightMax[N]` in two passes, then sums `min(leftMax[i], rightMax[i]) - height[i]`. This works cleanly, but allocates two `O(N)` arrays on the heap. Two pointers removes both arrays completely.

#### 3.3 The Core Insight & Why It Is Safe
Let's double-check why processing the shorter side is always exact:
- Maintain `leftMax = max(height[0 ... left])` and `rightMax = max(height[right ... N - 1])`.
- **When `height[left] <= height[right]`:**
  - Notice `leftMax` is at most `rightMax` (or if `height[left]` was a new peak, `height[left] <= height[right] <= rightMax` still holds!).
  - Could the true global maximum to the right of `left` (`trueRightMax`) be smaller than `leftMax`? **No!** Because `height[right]` is already `>= height[left]`, and `rightMax >= height[right]`, so `min(trueLeftMax, trueRightMax)` is guaranteed to equal `leftMax`!
  - Therefore, water trapped at `left` is `leftMax - height[left]` (or `0` if `height[left]` sets a new `leftMax`), and we safely advance `left++`.
- **When `height[right] < height[left]`:**
  - By exact symmetry, `min(trueLeftMax, trueRightMax)` is guaranteed to equal `rightMax`, so we compute `rightMax - height[right]` and move `right--`.

#### 3.4 Pointer Roles & Search-Space Regions
- `left`: Sweeps inward from index `0`.
- `right`: Sweeps inward from index `N - 1`.
- `leftMax`: Running maximum height seen in prefix `[0 ... left]`.
- `rightMax`: Running maximum height seen in suffix `[right ... N - 1]`.

| Region | Index Range | Status |
| :--- | :--- | :--- |
| **Settled Left** | `[0 ... left - 1]` | Water already calculated |
| **Active Left** | `[left]` | Current left candidate column |
| **Unexplored Canyon** | `[left + 1 ... right - 1]` | Unprocessed interior columns |
| **Active Right** | `[right]` | Current right candidate column |
| **Settled Right** | `[right + 1 ... N - 1]` | Water already calculated |

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Loop{"left &lt; right?"} -->|"No"| Done["💧 Return totalWater"]
    Loop -->|"Yes"| Gate{"h["left"] &lt;= h["right"]?"}
    Gate -->|"Yes"| LMax{"h["left"] &gt;= leftMax?"}
    LMax -->|"Yes"| UpL["📈 leftMax = h["left"]"] --> IncL["👉 left++"] --> Loop
    LMax -->|"No"| AddL["💧 water += leftMax - h["left"]"] --> IncL
    Gate -->|"No"| RMax{"h["right"] &gt;= rightMax?"}
    RMax -->|"Yes"| UpR["📈 rightMax = h["right"]"] --> DecR["👈 right--"] --> Loop
    RMax -->|"No"| AddR["💧 water += rightMax - h["right"]"] --> DecR

    style Loop fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Done fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style AddL fill:#e0f7fa,stroke:#00838f,color:#006064
    style AddR fill:#e0f7fa,stroke:#00838f,color:#006064
```

#### 3.5 Step-by-Step Decision Rules
While `left < right`:
1. **If `height[left] <= height[right]`:**
   - If `height[left] >= leftMax`: update `leftMax = height[left]` (new peak, no water above it).
   - Else: add `leftMax - height[left]` to `totalWater`.
   - Advance `left++`.
2. **Else (`height[right] < height[left]`):**
   - If `height[right] >= rightMax`: update `rightMax = height[right]` (new peak, no water above it).
   - Else: add `rightMax - height[right]` to `totalWater`.
   - Shrink `right--`.

#### 3.6 Concrete Dry Runs (Happy Path & Edge Cases)

**Happy Path:** `height = [0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]` (`N = 12`).

| Step | `L` (h_L) | `R` (h_R) | Invariant Evaluation | `leftMax` | `rightMax` | Water Trapped at Column | `totalWater` | Pointer Move |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | 0 (`0`) | 11 (`1`) | h_L <= h_R => Process L | 0 | 0 | 0 - 0 = 0 | 0 | `L++ (1)` |
| 2 | 1 (`1`) | 11 (`1`) | h_L <= h_R => Process L | 1 | 0 | 1 - 1 = 0 (Peak) | 0 | `L++ (2)` |
| 3 | 2 (`0`) | 11 (`1`) | h_L <= h_R => Process L | 1 | 0 | 1 - 0 = 1 | **1** | `L++ (3)` |
| 4 | 3 (`2`) | 11 (`1`) | h_R < h_L => Process R | 1 | 1 | 1 - 1 = 0 (Peak) | 1 | `R-- (10)` |
| 5 | 3 (`2`) | 10 (`2`) | h_L <= h_R => Process L | 2 | 1 | 2 - 2 = 0 (Peak) | 1 | `L++ (4)` |
| 6 | 4 (`1`) | 10 (`2`) | h_L <= h_R => Process L | 2 | 1 | 2 - 1 = 1 | **2** | `L++ (5)` |
| 7 | 5 (`0`) | 10 (`2`) | h_L <= h_R => Process L | 2 | 1 | 2 - 0 = 2 | **4** | `L++ (6)` |
| 8 | 6 (`1`) | 10 (`2`) | h_L <= h_R => Process L | 2 | 1 | 2 - 1 = 1 | **5** | `L++ (7)` |
| 9 | 7 (`3`) | 10 (`2`) | h_R < h_L => Process R | 2 | 2 | 2 - 2 = 0 (Peak) | 5 | `R-- (9)` |
| 10| 7 (`3`) | 9 (`1`) | h_R < h_L => Process R | 2 | 2 | 2 - 1 = 1 | **6** | `R-- (8)` |
| 11| 7 (`3`) | 8 (`2`) | h_R < h_L => Process R | 2 | 2 | 2 - 2 = 0 | 6 | `R-- (7)` |
| 12| 7 | 7 | Pointers meet | - | - | - | **6** | Terminate |

Total Trapped Water: `6`.

**Edge Case Dry Run (Monotonic Increasing Slope):** `height = [1, 2, 3, 4]` (`N = 4`).

| Step | `L` (`h_L`) | `R` (`h_R`) | Decision | `leftMax` | `rightMax` | Water Added | `totalWater` |
| :---: | :---: | :---: | :--- | :---: | :---: | :---: | :---: |
| 1 | 0 (`1`) | 3 (`4`) | `1 <= 4` -> `h_L >= leftMax (0)` -> `leftMax = 1`, `L -> 1` | 1 | 0 | 0 | 0 |
| 2 | 1 (`2`) | 3 (`4`) | `2 <= 4` -> `h_L >= leftMax (1)` -> `leftMax = 2`, `L -> 2` | 2 | 0 | 0 | 0 |
| 3 | 2 (`3`) | 3 (`4`) | `3 <= 4` -> `h_L >= leftMax (2)` -> `leftMax = 3`, `L -> 3` | 3 | 0 | 0 | 0 |
| 4 | 3 | 3 | Loop ends (`left == right`) | - | - | - | **Return `0`** |

Because every bar on the left sets a new peak (`height[left] >= leftMax`), no basin is ever formed and `0` water is returned cleanly.

#### 3.7 How to Recognize This Pattern in Unseen Problems
Reach for **boundary-limiting two pointers with running `leftMax` / `rightMax`** whenever:
- Each element's contribution depends on the **global prefix max and global suffix max** around it (`min(leftMax, rightMax)` or `max(leftMax, rightMax)`).
- You already have a clean `O(N)` DP solution using prefix/suffix arrays, and the interviewer asks: *"Can you optimize the space from `O(N)` down to `O(1)`?"*
- Contrast with *Container With Most Water* (#10): here **every intermediate bar** traps water, whereas in #10 only the two chosen endpoints matter.

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1: Two Pointers (Optimal Space & Industry Standard)**
  - *When to Use:* Always. Strictly O(N) single pass, O(1) auxiliary space, zero allocations. Accumulates water *vertically* column-by-column.
- **Approach 2: Dynamic Programming Prefix/Suffix Arrays**
  - *When to Use:* Best for explaining the foundational intuition of min(leftMax, rightMax) before introducing the space optimization.
- **Approach 3: Monotonic Stack**
  - *When to Use:* When water must be accumulated *horizontally* slice-by-slice, or when solving related geometric problems like Largest Rectangle in Histogram (LeetCode #84).

#### 4.2 Step-by-Step Natural Progression Flow
1. **Step 1: Setup:** Check `height.Length < 3`. Initialize `left = 0`, `right = n - 1`, `leftMax = 0`, `rightMax = 0`, `totalWater = 0`.
2. **Step 2: Exploration Loop:** While `left < right`.
3. **Step 3: Invariant Execution:** If `height[left] <= height[right]`, update `leftMax` and add delta, increment `left`. Else update `rightMax` and add delta, decrement `right`.
4. **Step 4: Return:** Return `totalWater`.

#### 4.3 Alternative Approaches Analysis
- **Monotonic Decreasing Stack:** Stores indices of decreasing heights. When a taller bar is found, it pops the bottom of the basin, uses the previous stack element as left boundary, and computes trapped water horizontally as:
  sliceWater = (min(height[left], height[i]) - height[bottom]) * (i - left - 1)
  Time is O(N) and Space is O(N) stack memory.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Approach | Time (Best) | Time (Avg) | Time (Worst) | Auxiliary Space | Output Space | Accumulation Mode | Cache Locality | Streaming Suitability |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Two Pointers** | O(N) | O(N) | O(N) | O(1) | O(1) | Vertical columns | High | Moderate |
| **2. Dynamic Programming**| O(N) | O(N) | O(N) | O(N) arrays | O(1) | Vertical columns | High | Poor (3 passes) |
| **3. Monotonic Stack** | O(N) | O(N) | O(N) | O(N) stack | O(1) | Horizontal slices | Moderate | High (online stream) |

---

### 5. Production Implementations (C# & Python)

#### C# (.NET 8/9)

```csharp
/*
 * ============================================================================
 * HEADER ANCHOR BLOCK: Trapping Rain Water
 * ============================================================================
 * Core Pattern      : Two Pointers Boundary Limiting Invariant
 * Time Complexity   : O(N) strictly linear single pass
 * Space Complexity  : O(1) auxiliary space (zero heap memory allocation)
 * Selection Rule    : Default to Two Pointers for optimal O(1) memory.
 *                     Use Monotonic Stack if water must be calculated horizontally as elements stream.
 * Defensive Traps   : Verify height.Length >= 3 (at least 3 bars required to form any basin).
 * ============================================================================
 */

public class Solution
{
    /// <summary>
    /// Computes total trapped water in O(N) time and O(1) space using the Two Pointer Boundary Invariant.
    /// Accumulates water volume column-by-column vertically.
    /// </summary>
    public int Trap(int[] height)
    {
        // Guard Clause: A basin requires at least 3 vertical bars (left wall, floor, right wall)
        if (height == null || height.Length < 3)
        {
            return 0;
        }

        // Initialize opposing caliper pointers
        int left = 0;
        int right = height.Length - 1;

        // Running maximum height registers
        int leftMax = 0;
        int rightMax = 0;
        int totalWater = 0;

        while (left < right)
        {
            // Boundary Invariant Decision Gate:
            // Whichever wall is shorter acts as the definitive limiting ceiling for that side.
            if (height[left] <= height[right])
            {
                // Invariant: leftMax is the absolute global limiting height for column 'left',
                // because height[right] >= height[left], guaranteeing rightMax >= leftMax.
                if (height[left] >= leftMax)
                {
                    // New peak encountered: cannot trap water above a peak
                    leftMax = height[left];
                }
                else
                {
                    // Water trapped is the delta between ceiling (leftMax) and floor (height[left])
                    totalWater += leftMax - height[left];
                }

                // Advance left caliper
                left++;
            }
            else
            {
                // Symmetrical Invariant: rightMax is the definitive limiting height for column 'right'
                if (height[right] >= rightMax)
                {
                    // New peak encountered on the right
                    rightMax = height[right];
                }
                else
                {
                    // Water trapped is the delta between ceiling (rightMax) and floor (height[right])
                    totalWater += rightMax - height[right];
                }

                // Advance right caliper
                right--;
            }
        }

        return totalWater;
    }
}

/// <summary>
/// Approach 2: Dynamic Programming Prefix/Suffix Arrays.
/// Precalculates maximum left and right boundaries using O(N) auxiliary space.
/// </summary>
public class SolutionDP
{
    public int Trap(int[] height)
    {
        if (height == null || height.Length < 3) return 0;

        int n = height.Length;
        int[] leftMax = new int[n];
        int[] rightMax = new int[n];

        // Pass 1: Compute cumulative maximum from left to right
        leftMax[0] = height[0];
        for (int i = 1; i < n; i++)
        {
            leftMax[i] = Math.Max(leftMax[i - 1], height[i]);
        }

        // Pass 2: Compute cumulative maximum from right to left
        rightMax[n - 1] = height[n - 1];
        for (int i = n - 2; i >= 0; i--)
        {
            rightMax[i] = Math.Max(rightMax[i + 1], height[i]);
        }

        // Pass 3: Calculate trapped water column by column
        int totalWater = 0;
        for (int i = 0; i < n; i++)
        {
            totalWater += Math.Min(leftMax[i], rightMax[i]) - height[i];
        }

        return totalWater;
    }
}

/// <summary>
/// Approach 3: Monotonic Decreasing Stack.
/// Accumulates trapped water horizontally slice-by-slice.
/// </summary>
public class SolutionMonotonicStack
{
    public int Trap(int[] height)
    {
        if (height == null || height.Length < 3) return 0;

        // Monotonic stack storing indices of bars with decreasing heights
        var stack = new Stack<int>();
        int totalWater = 0;

        for (int i = 0; i < height.Length; i++)
        {
            // When current bar is taller than the stack top, a valley floor has been enclosed
            while (stack.Count > 0 && height[i] > height[stack.Peek()])
            {
                int bottomIndex = stack.Pop();

                // If stack becomes empty, there is no left boundary to enclose water
                if (stack.Count == 0)
                {
                    break;
                }

                int leftIndex = stack.Peek();

                // Height of horizontal water slice bounded by left wall and current wall
                int boundedHeight = Math.Min(height[leftIndex], height[i]) - height[bottomIndex];

                // Width of horizontal water slice
                int width = i - leftIndex - 1;

                totalWater += boundedHeight * width;
            }

            stack.Push(i);
        }

        return totalWater;
    }
}
```

#### Python (3.11+)

```python
class Solution:
    """
    Computes total trapped rainwater in O(N) time and O(1) auxiliary space
    using the Two-Pointer Boundary Limiting Invariant.
    """

    def trap(self, height: list[int]) -> int:
        # Guard Clause: At least 3 bars are required to form a basin
        if not height or len(height) < 3:
            return 0

        left = 0
        right = len(height) - 1
        left_max = 0
        right_max = 0
        total_water = 0

        while left < right:
            # Whichever wall is shorter defines the guaranteed ceiling for that side
            if height[left] <= height[right]:
                if height[left] >= left_max:
                    # New peak on the left: cannot trap water on top of it
                    left_max = height[left]
                else:
                    # Trapped water is bounded by left_max
                    total_water += left_max - height[left]
                left += 1
            else:
                if height[right] >= right_max:
                    # New peak on the right: cannot trap water on top of it
                    right_max = height[right]
                else:
                    # Trapped water is bounded by right_max
                    total_water += right_max - height[right]
                right -= 1

        return total_water
```
