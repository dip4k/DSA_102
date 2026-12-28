# 02. Strings Traversal Mastery Guide

> **Goal:** Build deep, interview-ready mastery of string traversal—from simple single-pointer scans and index math to sliding windows, state machines, Unicode-safe iteration, zero-waste string building, and KMP pattern matching.

Strings look simple on the surface because they are just sequences of characters. Yet in FAANG interviews, string problems trip up even experienced engineers for three reasons: off-by-one boundary bugs, hidden `O(N^2)` immutability costs when concatenating in a loop, and subtle encoding or state-transition edge cases.

Think of this guide as a progressive toolkit. Instead of memorizing 50 isolated tricks, you and I will walk through **10 levels of string traversal**, starting from a single finger tracing a line of text and building all the way up to Knuth-Morris-Pratt (KMP) pattern matching.

---

## 🗺️ Mastery Summary Table

| Level | Topic | Physical Analogy | Pointer State | Drill Problems |
| :--- | :--- | :--- | :--- | :--- |
| **1. Walk** | Linear Scans | Tracing a line of text with your finger, one letter at a time. | `[0, i - 1]` processed, `i` current | [LeetCode 344], [LeetCode 709] |
| **2. Math** | Index Arithmetic | Reading from the last page backward, or stepping around a clock face. | `i = formula(step)` | [LeetCode 58], [LeetCode 189] |
| **3. Pointers** | Multi-Cursor | Two bookmarks closing in, or a highlighter marking the start and end of a word. | `[L, R]` or `[anchor, i - 1]` | [LeetCode 125], [LeetCode 151], [LeetCode 443] |
| **4. Windows** | Sliding Window | An accordion or camera viewfinder expanding right and shrinking left. | `[L, R]` valid window | [LeetCode 3], [LeetCode 76], [LeetCode 340] |
| **5. States** | State Machines | A traffic light or parser whose next action depends on what just happened. | `state` + `i` | [LeetCode 8], [LeetCode 65] |
| **6. Enum** | Enumeration Walk | Checking items on a grocery receipt against a coupon list without caring about order. | `ch` active, no `i` | [LeetCode 771] |
| **7. Lexing** | Token Parsing | Grouping individual digits into whole numbers while reading an equation. | `[token_start, i - 1]` token | [LeetCode 150], [LeetCode 224] |
| **8. Unicode** | Text Encoding | Recognizing that one visible flag emoji can be built from multiple underlying units. | Logical code points / graphemes | [LeetCode 387] |
| **9. Perf** | Performance | Writing on a scratchpad buffer instead of retyping the whole poster every letter. | Mutable buffer (`StringBuilder` / `list`) | [LeetCode 14], [LeetCode 415] |
| **Adv.** | Pattern Match | Using a cheat-sheet bookmark so a mismatch doesn't force you to restart from scratch. | Table-driven `i`, `j` | [LeetCode 28], [LeetCode 5], [LeetCode 187], [LeetCode 208] |

### 🧭 Pattern Selection Decision Tree

```mermaid
flowchart TD
    Q1{"🔍 Need substring<br/>or contiguous range?"}
    Q1 -->|"Yes"| Q2{"📏 Fixed bounds<br/>or dynamic constraint?"}
    Q1 -->|"No"| Q3{"🧭 Context changes<br/>character meaning?"}
    Q2 -->|"Two ends / chunks"| P1["👀 Level 3: Multi-Cursor<br/>(L & R or Anchor)"]
    Q2 -->|"Valid window condition"| P2["🪟 Level 4: Sliding Window<br/>(Expand R, Shrink L)"]
    Q3 -->|"Yes (quotes, signs, tokens)"| P3["🧭 Level 5 & 7: State Machine<br/>or Lexer"]
    Q3 -->|"No (single pass / math)"| P4["🚶 Level 1 & 2: Linear Scan<br/>or Index Arithmetic"]

    style Q1 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Q2 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Q3 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style P1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style P2 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style P3 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style P4 fill:#eceff1,stroke:#455a64,color:#263238
```

---

## 🚶 Level 1 — Physical Movement (Linear Scans)

Imagine reading a sentence on a page with your index finger. Everything to the left of your finger (`[0, i - 1]`) has already been read and checked. Your finger rests on `i`, the next character to inspect. Before you ever look at the letter under your finger, you check that your finger hasn't slipped off the right edge of the page (`0 <= i < len(s)`).

### Clarifying Bounds & Constraints
- **Empty or null input:** What should we return if `s` is `""` (or `null` in C#)? Usually `-1` for index searches.
- **Character set:** Are we checking ASCII digits `'0'..'9'` or Unicode digits? (`char.IsDigit` in C# and `.isdigit()` in Python handle Unicode digits too; clarify if ASCII-only `'0' <= ch && ch <= '9'` is expected).
- **Length `N`:** Up to `10^5` or `10^6`, which means a single `O(N)` pass is ideal.

### From Naive to Optimal (Why It Works)
- **Naive Baseline:** There is no slower algorithmic complexity than `O(N)` to inspect an unsorted string, because in the worst case the target character is at the very end (or missing). However, a common *naive implementation mistake* is calling `s.Substring(i)` or regex matching inside a loop, which turns a simple scan into `O(N^2)` memory/time work.
- **Bottleneck & Pivot:** We only need to look at each character once in order. By advancing a single index `i` while `i < len(s)` and the condition is not yet met, we guarantee every character is touched at most once.
- **Visual Proof:** As `i` moves from `0` to `len(s) - 1`, the prefix `[0, i - 1]` is guaranteed to contain *no* matching characters. The moment `s[i]` matches, `i` must be the *first* match.

**Trace Example (`s = "  A1"` — finding first non-space):**

| Step | `i` Position | `s[i]` | Prefix `[0, i - 1]` | Action |
| :--- | :--- | :--- | :--- | :--- |
| Init | `0` | `' '` | `""` | `i < 4` and `' '` is space -> advance `i` to `1` |
| 1 | `1` | `' '` | `" "` | `i < 4` and `' '` is space -> advance `i` to `2` |
| 2 | `2` | `'A'` | `"  "` | `i < 4` and `'A'` is not space -> stop, return `2` |

### What to Say Out Loud
> "Since the string isn't sorted, we have to inspect characters from left to right in the worst case. I'll maintain a single index `i` where `[0, i - 1]` is the already-checked prefix, always checking `i < len(s)` before reading `s[i]` so we never go out of bounds. That gives us `O(N)` time and `O(1)` auxiliary space."

### Explicit Complexity
- **Time Complexity:** `O(N)` — Each character is visited at most once.
- **Auxiliary Space:** `O(1)` — Only a single integer index `i` is allocated.
- **Output Space:** `O(1)` — Returns a single integer index.

### Idiomatic Code (C# & Python)
**Problem:** Find the index of the first digit in a string, or return `-1` if none exists.

```csharp
static int FirstDigit(string s) {
    // Guard against null or empty input so we never dereference null.
    if (string.IsNullOrEmpty(s)) return -1;

    int i = 0;
    // Always check bounds (i < s.Length) BEFORE accessing s[i].
    // Prefix [0, i - 1] is guaranteed to contain zero digits.
    while (i < s.Length && !char.IsDigit(s[i])) {
        i++;
    }

    // If i stopped inside the string, s[i] is the first digit; otherwise none exists.
    return i < s.Length ? i : -1;
}
```

```python
def first_digit(s: str) -> int:
    # Guard against empty string early.
    if not s:
        return -1

    i = 0
    # Bounds check must come first; [0, i - 1] has no digits so far.
    while i < len(s) and not s[i].isdigit():
        i += 1

    # Valid index means we found a digit; reaching len(s) means none existed.
    return i if i < len(s) else -1
```

### Edge-Case Dry Runs
- **Empty string `""`:** Guard returns `-1` immediately.
- **Single character `"7"`:** `i = 0`, `char.IsDigit('7')` is true, loop doesn't run, returns `0`.
- **No digits `"abc"`:** `i` advances to `3 == len(s)`, loop exits, returns `-1`.

### ⚠️ Gotchas & Pitfalls
- **Out-of-bounds access:** Writing `!char.IsDigit(s[i]) && i < s.Length` crashes on strings with no digits because `s[i]` evaluates before the bounds check.
- **Infinite loops:** Forgetting `i++` inside a conditional branch when you write a manual `while (i < n)` loop.

**Drill Problems:**
- 🟢 Easy: [LeetCode 709: To Lower Case][LeetCode 709]
- 🟢 Easy: [LeetCode 344: Reverse String][LeetCode 344]

---

## 🧮 Level 2 — Index Arithmetic

Sometimes your finger doesn't walk left-to-right. Maybe you are reading from the back of the book to find the last word, skipping every second character, or wrapping around a circular dial like a clock face. Instead of moving step-by-step from `0`, you compute the physical address `i` using arithmetic.

### Clarifying Bounds & Constraints
- **Empty or all-whitespace strings:** What if `s` is `""` or `"   "`? Return `-1` (or `0` for word length).
- **Modulo direction / negative numbers:** If rotating left/right by `k`, can `k` be larger than `N` or negative? Always normalize with `k % n` (and `(x % n + n) % n` in C# if `x` can be negative).

### From Naive to Optimal (Why It Works)
- **Naive Baseline:** To find the last non-space character, a naive approach might scan forward from `0` to `N - 1` updating `last = i` every time, or call `s.TrimEnd().Length - 1`. Calling `TrimEnd()` allocates a brand-new string (`O(N)` space), and scanning forward still inspects leading characters you don't care about when the answer is near the end.
- **Bottleneck & Pivot:** If we only care about the *tail* of the string, walking from `0` wastes work on the prefix. Starting at `i = len(s) - 1` and decrementing `i--` lets us stop the instant we hit the first non-space character from the right.
- **Visual Proof:** Every index in `[i + 1, len(s) - 1]` has already been verified as whitespace. The first index `i >= 0` that isn't whitespace must be the rightmost one.

**Trace Example (`s = "hi  "` — finding last non-space):**

| Step | `i` (Physical) | `s[i]` | Suffix `[i + 1, len - 1]` | Action |
| :--- | :--- | :--- | :--- | :--- |
| Init | `3` | `' '` | `""` | `i >= 0` and `' '` is space -> `i--` to `2` |
| 1 | `2` | `' '` | `" "` | `i >= 0` and `' '` is space -> `i--` to `1` |
| 2 | `1` | `'i'` | `"  "` | Not space -> halt and return `1` |

### What to Say Out Loud
> "Instead of scanning from the left and tracking the last seen position—or allocating a trimmed copy of the string—I'll walk backward from `len(s) - 1` down to `0`. The first non-whitespace character we hit is guaranteed to be the last one, keeping this `O(N)` worst-case time and `O(1)` space."

### Explicit Complexity
- **Time Complexity:** `O(N)` worst-case (e.g., all spaces), and often `O(1)`–`O(K)` in practice when trailing spaces are short.
- **Auxiliary Space:** `O(1)` — No extra string copies or buffers.
- **Output Space:** `O(1)` — Single integer return value.

### Idiomatic Code (C# & Python)
**Problem:** Find the index of the last non-space character in a string, or return `-1` if it is empty or entirely spaces.

```csharp
static int LastNonSpace(string s) {
    if (string.IsNullOrEmpty(s)) return -1;

    // Start at the last valid physical index (Length - 1) and step down to 0 inclusive.
    for (int i = s.Length - 1; i >= 0; i--) {
        if (!char.IsWhiteSpace(s[i])) {
            return i;
        }
    }

    // Reached -1 without finding any non-whitespace character.
    return -1;
}
```

```python
def last_non_space(s: str) -> int:
    if not s:
        return -1

    # Stop value is -1 (exclusive) so index 0 is included in the reverse walk.
    for i in range(len(s) - 1, -1, -1):
        if not s[i].isspace():
            return i

    return -1
```

### Edge-Case Dry Runs
- **All spaces `"   "`:** `i` walks `2 -> 1 -> 0 -> -1`, loop finishes, returns `-1`.
- **Single char at index `0` (`"x"`):** `i = 0`, `!isspace` is true, returns `0`. (Watch out for `range(len(s) - 1, 0, -1)` in Python—that bug would skip index `0`!)
- **Circular wrap note:** If computing a shifted index in C# like `(i - step) % n`, negative values stay negative in C# (`-1 % 5 == -1`). Always wrap safely using `((i - step) % n + n) % n`.

### ⚠️ Gotchas & Pitfalls
- **Off-by-one stop bounds:** Writing `range(len(s) - 1, 0, -1)` in Python skips index `0`.
- **Negative modulo in C#:** `%` is remainder, not mathematical modulo, so negative dividends yield negative indices.

**Drill Problems:**
- 🟢 Easy: [LeetCode 58: Length of Last Word][LeetCode 58]
- 🟡 Medium: [LeetCode 189: Rotate Array][LeetCode 189]

---

## 👀 Level 3 — Multi-Cursor Traversal

One finger isn't always enough. Sometimes you need **two bookmarks** moving toward each other from opposite ends of a string (like checking a palindrome), or an **anchor and a scout**: one finger (`anchor`) holds your place at the start of a word or run of spaces while the other finger (`i`) scouts ahead to find where that run ends.

### Clarifying Bounds & Constraints
- **Leading/trailing spaces:** Should leading or trailing runs of spaces be kept as a single space, or stripped? (In the example below, we collapse every run of spaces into one `' '`; clarify if trimming is also needed).
- **Character types:** Are we only collapsing `' '` or all whitespace (`\t`, `\n`)?
- **Mutability:** In C# and Python, strings are immutable, so returning a modified string requires `O(N)` output space.

### From Naive to Optimal (Why It Works)
- **Naive Baseline:** Repeatedly calling `s.Replace("  ", " ")` in a `while` loop until no double spaces remain. If there are `N` spaces in a row, each `Replace` scans the whole string and allocates a new one, taking `O(N^2)` time and `O(N^2)` total garbage allocations.
- **Bottleneck & Pivot:** Re-scanning the string from the start after every replacement is wasted work. With an **anchor-cursor** pattern, when `i` hits a space, an inner loop advances `i` past *all* consecutive spaces in that run, and we emit a single `' '` once.
- **Visual Proof:** Because `i` only ever moves forward (both in the outer loop and the inner space-skipping loop), every index `0..N-1` is inspected a constant number of times.

**Trace Example (`s = "a  b"` — collapsing consecutive spaces):**

| Step | `anchor` | `i` | Chunk `[anchor, i - 1]` | Buffer | Action |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `0` | `0` | `""` | `""` | `s[0] == 'a'` -> append `'a'`, `i` becomes `1` |
| 2 | `1` | `1 -> 3` | `"  "` | `"a"` | `s[1] == ' '`, inner loop skips `1, 2` -> append `' '` |
| 3 | `3` | `3` | `""` | `"a "` | `s[3] == 'b'` -> append `'b'`, `i` becomes `4` (halt) |

### What to Say Out Loud
> "Repeatedly replacing two spaces with one takes `O(N^2)` time because each pass re-scans and reallocates the string. Instead, I'll use a single forward pass with an anchor-cursor pattern: when `i` encounters a space, I'll advance `i` through the entire contiguous run of spaces and append just one space to a buffer. Every character is visited once, so it's `O(N)` time."

### Explicit Complexity
- **Time Complexity:** `O(N)` — Even with the nested `while` loop, `i` only increments and never resets, so the inner loop runs at most `N` times total across the whole execution.
- **Auxiliary Space:** `O(1)` extra pointer state (aside from the output builder).
- **Output Space:** `O(N)` — To construct the new string in C# (`StringBuilder`) or Python (`list` joined at the end).

### Idiomatic Code (C# & Python)
**Problem:** Collapse all consecutive spaces in a string into a single space.

```csharp
static string CollapseSpaces(string s) {
    if (string.IsNullOrEmpty(s)) return s ?? string.Empty;

    var sb = new System.Text.StringBuilder(s.Length);
    int i = 0, n = s.Length;

    while (i < n) {
        if (s[i] != ' ') {
            // Normal character: copy directly and advance cursor.
            sb.Append(s[i]);
            i++;
        } else {
            // Anchor-cursor run: consume the entire contiguous block of spaces.
            // Inner loop must re-check i < n so trailing spaces don't go out of bounds.
            while (i < n && s[i] == ' ') {
                i++;
            }
            // Emit exactly one space for the entire collapsed run.
            sb.Append(' ');
        }
    }

    return sb.ToString();
}
```

```python
def collapse_spaces(s: str) -> str:
    if not s:
        return ""

    res = []
    i, n = 0, len(s)

    while i < n:
        if s[i] != ' ':
            res.append(s[i])
            i += 1
        else:
            # Consume the entire contiguous run of spaces in one go.
            while i < n and s[i] == ' ':
                i += 1
            res.append(' ')

    return "".join(res)
```

### Edge-Case Dry Runs
- **Empty string `""`:** Returns `""`.
- **All spaces `"    "`:** Outer loop enters `else`, inner loop advances `i` to `4`, appends `' '`, returns `" "`.
- **Single non-space `"a"`:** Appends `'a'`, `i` becomes `1`, returns `"a"`.

### ⚠️ Gotchas & Pitfalls
- **Pointer crossover (in Two-Pointer `L`/`R` problems):** Allowing `L > R` before exiting can double-swap elements back to their original positions.
- **Missing inner bounds check:** Forgetting `i < n` in the inner `while` loop causes an out-of-bounds crash when the string ends with spaces.

**Drill Problems:**
- 🟢 Easy: [LeetCode 125: Valid Palindrome][LeetCode 125]
- 🟡 Medium: [LeetCode 151: Reverse Words in a String][LeetCode 151]
- 🟡 Medium: [LeetCode 443: String Compression][LeetCode 443]

---

## 🪟 Level 4 — Range & Window Traversal (Sliding Window)

Picture looking at a row of letters through an adjustable camera viewfinder `[L, R]`. You widen the right edge `R` one step at a time to bring new letters into view. Whenever the letters inside your viewfinder break a rule—for example, too many distinct characters—you slide the left edge `L` forward until the rule is satisfied again.

### Clarifying Bounds & Constraints
- **What if `k == 0`?** If `k <= 0`, no non-empty substring can have at most `k` distinct characters, so we should return `0`.
- **Character set:** ASCII-only (where a fixed `int[128]` array works) or full Unicode (where a `Dictionary<char, int>` / `dict` is safer)?
- **Empty string:** Returns `0`.

### From Naive to Optimal (Why It Works)
- **Naive Baseline:** Generate every possible substring `(L, R)` for `0 <= L <= R < N` and count its distinct characters using a set. That takes `O(N^3)` (or `O(N^2)` if you maintain the set incrementally for each `L`).
- **Bottleneck & Pivot:** For a fixed `L`, once `[L, R]` becomes invalid (more than `k` distinct characters), extending `R` further can never make it valid again. Worse, when we move `L` to `L + 1`, resetting `R` back to `L + 1` re-counts all the characters we already saw! Because the validity condition is monotonic as we shrink, `R` never needs to move backward. We expand `R` by 1, then shrink `L` just enough to restore validity.
- **Visual Proof:** Every character enters the window once (`R++`) and leaves at most once (`L++`). At the end of each iteration of `R`, the window `[L, R]` is the *longest valid window ending at `R`*.

**Trace Example (`s = "abcc"`, `k = 2` — longest substring with at most `2` distinct chars):**

| Step | `L` | `R` | Window `[L, R]` | `freq` Map | Action |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `0` | `0` | `"a"` | `{a:1}` | Valid (`1 <= 2`), `best = 1` |
| 2 | `0` | `1` | `"ab"` | `{a:1, b:1}` | Valid (`2 <= 2`), `best = 2` |
| 3 | `0` | `2` | `"abc"` | `{a:1, b:1, c:1}` | Invalid (`3 > 2`) -> shrink `L` to `1`, remove `a` -> `{b:1, c:1}` (`"bc"`), `best = 2` |
| 4 | `1` | `3` | `"bcc"` | `{b:1, c:2}` | Valid (`2 <= 2`), `best = max(2, 3) = 3` |

### What to Say Out Loud
> "A brute-force check over all `(L, R)` pairs is `O(N^2)`. Notice that if a window has more than `k` distinct characters, adding more characters on the right only keeps it invalid, so we don't need to reset `R` when advancing `L`. I'll slide `R` forward to expand the window and shrink `L` whenever `freq.Count > k`, removing keys whose count hits zero. Both pointers move at most `N` times, giving `O(N)` time and `O(K)` space."

### Explicit Complexity
- **Time Complexity:** `O(N)` — `R` steps `N` times and `L` steps at most `N` times (`2N` total operations).
- **Auxiliary Space:** `O(min(N, K))` — The frequency map holds at most `k + 1` distinct characters at any moment.
- **Output Space:** `O(1)` — Returns a single integer length.

### Idiomatic Code (C# & Python)
**Problem:** Find the length of the longest substring containing at most `k` distinct characters.

```csharp
static int LongestKDistinct(string s, int k) {
    if (string.IsNullOrEmpty(s) || k <= 0) return 0;

    var freq = new Dictionary<char, int>();
    int left = 0, best = 0;

    for (int right = 0; right < s.Length; right++) {
        char rightChar = s[right];
        freq[rightChar] = freq.GetValueOrDefault(rightChar, 0) + 1;

        // Restore the window invariant: at most k distinct characters inside [left, right].
        while (freq.Count > k) {
            char leftChar = s[left];
            freq[leftChar]--;
            // Must delete the key when count reaches 0, otherwise freq.Count stays inflated.
            if (freq[leftChar] == 0) {
                freq.Remove(leftChar);
            }
            left++;
        }

        // Capture best ONLY after the window is guaranteed valid.
        best = Math.Max(best, right - left + 1);
    }

    return best;
}
```

```python
def longest_k_distinct(s: str, k: int) -> int:
    if not s or k <= 0:
        return 0

    freq: dict[str, int] = {}
    left, best = 0, 0

    for right, ch in enumerate(s):
        freq[ch] = freq.get(ch, 0) + 1

        # Shrink from the left until the window has at most k distinct characters.
        while len(freq) > k:
            left_ch = s[left]
            freq[left_ch] -= 1
            # Remove zero-count keys so len(freq) accurately reflects distinct chars.
            if freq[left_ch] == 0:
                del freq[left_ch]
            left += 1

        # Window [left, right] is now valid; record its length.
        best = max(best, right - left + 1)

    return best
```

### Edge-Case Dry Runs
- **Empty string `""`, `k = 2`:** Guard returns `0`.
- **`k = 0`, `s = "abc"`:** Guard returns `0`.
- **`k` larger than distinct count (`s = "ab"`, `k = 5`):** `while` loop never triggers; returns `2`.

### ⚠️ Gotchas & Pitfalls
- **Premature state capture:** Updating `best` *before* the `while` loop shrinks the window back to validity.
- **Stale zero counts:** Decrementing `freq[left_ch]` to `0` without deleting the key makes `len(freq)` / `freq.Count` wrong.

**Drill Problems:**
- 🟡 Medium: [LeetCode 3: Longest Substring Without Repeating Characters][LeetCode 3]
- 🟡 Medium: [LeetCode 340: Longest Substring with At Most K Distinct Characters][LeetCode 340]
- 🔴 Hard: [LeetCode 76: Minimum Window Substring][LeetCode 76]

---

## 🧭 Level 5 — Abstract Traversal (State Machines)

In earlier levels, a character always meant the same thing. In a **state machine**, the meaning of a character depends on *what happened right before it*. Think of a vending machine or a traffic light: pressing a button or seeing a `-` sign does one thing at the start of a number, and something completely different after you have already started reading digits.

```mermaid
stateDiagram-v2
    [*] --> START
    START --> START : "' ' (skip space)"
    START --> SIGN : "'+' or '-'"
    START --> DIGIT : "'0'..'9'"
    START --> END : "other / EOF"
    SIGN --> DIGIT : "'0'..'9'"
    SIGN --> END : "non-digit / EOF"
    DIGIT --> DIGIT : "'0'..'9' (accumulate)"
    DIGIT --> END : "non-digit / EOF"
    END --> [*]
```

### Clarifying Bounds & Constraints
- **Whitespace:** Only leading spaces `' '` are skipped, not spaces between sign and digits (`"- 42"` stops at `' '` and returns `0`).
- **Overflow:** Result must be clamped to 32-bit signed integer bounds `[-2^31, 2^31 - 1]` (`[-2147483648, 2147483647]`).
- **Empty or non-numeric string:** `""` or `"words 123"` returns `0`.

### From Naive to Optimal (Why It Works)
- **Naive Baseline:** Using `s.TrimStart()`, regular expressions, or `BigInteger` / 64-bit parsing and clamping at the end. In an interview, `TrimStart()` allocates an extra string, regex is overkill and hides edge cases, and 64-bit `long` can still overflow on a 30-digit input string like `"99999999999999999999"`.
- **Bottleneck & Pivot:** If we walk the string once using explicit sequential phases (`START -> SIGN -> DIGIT -> END`) and check for 32-bit overflow *before* multiplying `total * 10 + digit`, we never allocate extra strings and never overflow even on arbitrarily long digit sequences.
- **Visual Proof:** Each state only accepts a strict set of characters and moves `i` forward or transitions to `END`, guaranteeing termination in `O(N)` steps.

**Trace Example (`s = "  -9a"` — parsing `atoi`):**

| Step | State | `s[i]` | Next State | Action |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `START` | `' '` | `START` | Skip leading space (`i = 1`, then `i = 2`) |
| 2 | `START` | `'-'` | `SIGN` | Record `sign = -1`, advance `i = 3` |
| 3 | `SIGN` | `'9'` | `DIGIT` | Accumulate `total = 9`, advance `i = 4` |
| 4 | `DIGIT` | `'a'` | `END` | Non-digit stops loop, return `-9` |

### What to Say Out Loud
> "Rather than trimming or using regex—which allocates memory and can still overflow a 64-bit integer on long inputs—I'll model this as a linear state machine: skip leading spaces, read an optional sign, then accumulate digits while checking `total > (INT_MAX - digit) / 10` before each step so we clamp safely in 32-bit arithmetic. That runs in `O(N)` time and `O(1)` space."

### Explicit Complexity
- **Time Complexity:** `O(N)` — Each character is inspected at most once across the three sequential phases.
- **Auxiliary Space:** `O(1)` — Only integer variables (`i`, `sign`, `total`).
- **Output Space:** `O(1)` — Single 32-bit integer.

### Idiomatic Code (C# & Python)
**Problem:** Implement `myAtoi`, converting a string to a 32-bit signed integer with overflow clamping.

```csharp
public static int MyAtoi(string s) {
    if (string.IsNullOrEmpty(s)) return 0;

    int i = 0, n = s.Length;
    int sign = 1;
    int total = 0;

    // Phase 1 (START): discard leading spaces only.
    while (i < n && s[i] == ' ') {
        i++;
    }

    // Phase 2 (SIGN): accept at most one '+' or '-'.
    if (i < n && (s[i] == '+' || s[i] == '-')) {
        sign = s[i] == '-' ? -1 : 1;
        i++;
    }

    // Phase 3 (DIGIT): accumulate ASCII digits and clamp before overflow occurs.
    while (i < n && char.IsDigit(s[i])) {
        int digit = s[i] - '0';

        // Pre-multiply overflow guard:
        // If total * 10 + digit > int.MaxValue, return clamped bound immediately.
        // Note: For INT_MIN (-2147483648), total == 214748364 and digit == 8 triggers this
        // and returns int.MinValue, which is exact.
        if (total > (int.MaxValue - digit) / 10) {
            return sign == 1 ? int.MaxValue : int.MinValue;
        }

        total = total * 10 + digit;
        i++;
    }

    return sign * total;
}
```

```python
def my_atoi(s: str) -> int:
    if not s:
        return 0

    i, n = 0, len(s)
    sign = 1
    total = 0
    INT_MAX = 2**31 - 1
    INT_MIN = -2**31

    # Phase 1 (START): skip leading spaces.
    while i < n and s[i] == ' ':
        i += 1

    # Phase 2 (SIGN): optional single '+' or '-'.
    if i < n and (s[i] == '+' or s[i] == '-'):
        sign = -1 if s[i] == '-' else 1
        i += 1

    # Phase 3 (DIGIT): accumulate digits with 32-bit overflow clamping.
    while i < n and '0' <= s[i] <= '9':
        digit = ord(s[i]) - ord('0')
        if total > (INT_MAX - digit) // 10:
            return INT_MAX if sign == 1 else INT_MIN
        total = total * 10 + digit
        i += 1

    return sign * total
```

### Edge-Case Dry Runs
- **Empty string `""` or all spaces `"   "`:** Phase 1 reaches `n`, Phase 2 and 3 are skipped, returns `0`.
- **Double sign `"+-12"`:** Phase 2 consumes `'+'`, Phase 3 sees `'-'` (not a digit), exits immediately and returns `0`.
- **Integer overflow `"-91283472332"`:** Guard triggers before `total * 10` exceeds `2147483647`, returns `-2147483648` (`INT_MIN`).

### ⚠️ Gotchas & Pitfalls
- **Checking overflow *after* multiplying:** In C#, `total * 10 + digit` silently wraps around if `total` overflows `int.MaxValue` before the check.
- **Using `.isdigit()` in Python carelessly:** `'²'.isdigit()` is `True` in Python! Checking `'0' <= s[i] <= '9'` ensures only ASCII digits are parsed.

**Drill Problems:**
- 🟡 Medium: [LeetCode 8: String to Integer (atoi)][LeetCode 8]
- 🔴 Hard: [LeetCode 65: Valid Number][LeetCode 65]

---

## 🔄 Level 6 — Enumeration Walk

Sometimes position doesn't matter at all. Imagine checking items on a grocery receipt against a list of coupon items: you don't care whether apples were scanned first or fifth—you only care about *what* each item is. Enumeration (`foreach` in C#, `for ch in s` in Python) removes index arithmetic completely so you can focus on element identity.

### Clarifying Bounds & Constraints
- **Case sensitivity:** `'a'` and `'A'` are distinct jewels.
- **Duplicates in `jewels`:** Usually `jewels` has unique characters, but putting it into a `HashSet` handles duplicates gracefully anyway.
- **Lengths:** `J = len(jewels)`, `S = len(stones)`. Both can be up to `50` in LeetCode 771, or `10^5` in larger interview variants.

### From Naive to Optimal (Why It Works)
- **Naive Baseline:** Loop over every `stone` in `stones` and call `jewels.Contains(stone)` (or scan `jewels` linearly). Checking `jewels.Contains(stone)` on a `string` scans up to `J` characters for *each* of the `S` stones, costing `O(J * S)` time.
- **Bottleneck & Pivot:** Repeatedly scanning `jewels` linearly is wasted work. If we pre-load `jewels` into a `HashSet<char>` (in C#) or `set` (in Python) once up front, every membership check drops from `O(J)` to `O(1)` average time.
- **Visual Proof:** Building the set touches each jewel once (`O(J)`). Enumerating `stones` touches each stone once (`O(S)`), doing `O(1)` work per stone.

**Trace Example (`jewels = "aA"`, `stones = "aAAb"`):**

| Step | Current `stone` | `stone` in `{'a', 'A'}`? | Running `count` |
| :--- | :--- | :--- | :--- |
| 1 | `'a'` | Yes | `1` |
| 2 | `'A'` | Yes | `2` |
| 3 | `'A'` | Yes | `3` |
| 4 | `'b'` | No | `3` (return `3`) |

### What to Say Out Loud
> "If I check `jewels.Contains(stone)` directly on the string, that's a linear scan per stone—`O(J * S)` time. Instead, I'll put `jewels` into a `HashSet<char>` first for `O(1)` average lookup, then enumerate `stones` once. That brings total time down to `O(J + S)` with `O(J)` auxiliary space."

### Explicit Complexity
- **Time Complexity:** `O(J + S)` — `O(J)` to build the set, plus `O(S)` to enumerate `stones` with `O(1)` lookups.
- **Auxiliary Space:** `O(J)` — Stores the unique characters of `jewels` in a hash set (or `O(1)` if bounded by a fixed 52-letter alphabet).
- **Output Space:** `O(1)` — Returns a single integer count.

### Idiomatic Code (C# & Python)
**Problem:** Count how many characters in `stones` also appear in `jewels`.

```csharp
static int CountJewels(string jewels, string stones) {
    if (string.IsNullOrEmpty(jewels) || string.IsNullOrEmpty(stones)) return 0;

    // Pre-index jewels into a HashSet for O(1) average lookup instead of O(J) string.Contains.
    var jewelSet = new HashSet<char>(jewels);
    int count = 0;

    // Index-free enumeration: we only care about character identity, not position.
    foreach (char stone in stones) {
        if (jewelSet.Contains(stone)) {
            count++;
        }
    }

    return count;
}
```

```python
def count_jewels(jewels: str, stones: str) -> int:
    if not jewels or not stones:
        return 0

    # Convert jewels to a set for O(1) average membership checks.
    jewel_set = set(jewels)
    return sum(1 for stone in stones if stone in jewel_set)
```

### Edge-Case Dry Runs
- **Empty `jewels` or `stones`:** Guard returns `0`.
- **Single matching stone (`jewels = "z"`, `stones = "z"`):** `jewelSet = {'z'}`, `count = 1`.
- **No matches (`jewels = "z"`, `stones = "ZZ"`):** Case-sensitive mismatch returns `0`.

### ⚠️ Gotchas & Pitfalls
- **Hidden `O(J * S)` lookup:** Calling `string.Contains(char)` inside a loop instead of using a `HashSet<char>`.
- **Index erasure:** Choosing `foreach` when you later realize you need `i` (the position) inside the loop body.

**Drill Problems:**
- 🟢 Easy: [LeetCode 771: Jewels and Stones][LeetCode 771]

---

## 🧩 Level 7 — Lexing & Token Traversal

When you read `"12 + 340"`, your brain does not treat `'3'`, `'4'`, `'0'` as three separate numbers—it groups them into one atomic token: `340`. **Lexing** (tokenizing) means your cursor skips over whitespace, anchors at the start of a meaningful unit, scans to the end of that unit, and emits the whole slice `[token_start, i - 1]` as one token.

### Clarifying Bounds & Constraints
- **Supported tokens:** Unsigned integers and single-character operators (`+`, `-`, `*`, `/`, `(`, `)`).
- **Whitespace:** Spaces can appear anywhere between tokens, or not at all (`"12+34"`).
- **Empty or all-space input:** Should return an empty list `[]`.

### From Naive to Optimal (Why It Works)
- **Naive Baseline:** Calling `s.Split(' ')` fails immediately when operators aren't separated by spaces (like `"12+34"`), and using regex splitting allocates intermediate match objects and struggles to scale to custom rules.
- **Bottleneck & Pivot:** Instead of splitting on a delimiter, we scan with a single cursor `i`. Whitespace advances `i` by 1; a digit triggers an inner scan to consume the full multi-digit number `[start, i - 1]`; any operator is emitted as a 1-character token.
- **Visual Proof:** Every character in `s` is consumed by exactly one branch, and `i` strictly increases on every step, guaranteeing `O(N)` time.

**Trace Example (`s = "12 + 3"`):**

| Step | `i` | `s[i]` | Token Slice `[start, i - 1]` | `tokens` |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `0 -> 2` | `'1'`, `'2'` | `s[0..2]` = `"12"` | `["12"]` |
| 2 | `2 -> 3` | `' '` | skipped | `["12"]` |
| 3 | `3 -> 4` | `'+'` | `"+"` | `["12", "+"]` |
| 4 | `4 -> 5` | `' '` | skipped | `["12", "+"]` |
| 5 | `5 -> 6` | `'3'` | `s[5..6]` = `"3"` | `["12", "+", "3"]` |

### What to Say Out Loud
> "`Split(' ')` breaks on expressions without spaces like `12+3`, so I'll write a single-pass lexer. I'll skip spaces, group contiguous digits into one multi-digit token using a `start` anchor, and emit single-character operators directly. Every character is visited once, so it's `O(N)` time."

### Explicit Complexity
- **Time Complexity:** `O(N)` — Each character is scanned once; slicing each token takes time proportional to that token's length, summing to `O(N)` total.
- **Auxiliary Space:** `O(1)` — Only index variables `i`, `n`, and `start`.
- **Output Space:** `O(N)` — The returned list of token strings holds up to `N` characters total.

### Idiomatic Code (C# & Python)
**Problem:** Tokenize an arithmetic expression containing multi-digit numbers, spaces, and single-character operators into a list of tokens.

```csharp
public static List<string> Tokenize(string s) {
    var tokens = new List<string>();
    if (string.IsNullOrEmpty(s)) return tokens;

    int i = 0, n = s.Length;

    while (i < n) {
        if (s[i] == ' ') {
            // Skip whitespace separators.
            i++;
        } else if (char.IsDigit(s[i])) {
            // Anchor at the first digit and scan to the end of the number.
            int start = i;
            while (i < n && char.IsDigit(s[i])) {
                i++;
            }
            tokens.Add(s.Substring(start, i - start));
        } else {
            // Single-character operator or parenthesis.
            tokens.Add(s[i].ToString());
            i++;
        }
    }

    return tokens;
}
```

```python
def tokenize(s: str) -> list[str]:
    if not s:
        return []

    tokens: list[str] = []
    i, n = 0, len(s)

    while i < n:
        if s[i] == ' ':
            i += 1
        elif '0' <= s[i] <= '9':
            # Anchor at start of digits and consume the full number token.
            start = i
            while i < n and '0' <= s[i] <= '9':
                i += 1
            tokens.append(s[start:i])
        else:
            tokens.append(s[i])
            i += 1

    return tokens
```

### Edge-Case Dry Runs
- **Empty string `""` or `"   "`:** Returns `[]`.
- **No spaces `"12+34"`:** Emits `["12", "+", "34"]` cleanly.
- **Single digit `"7"`:** Emits `["7"]`.

### ⚠️ Gotchas & Pitfalls
- **Multi-digit truncation:** Emitting `'1'` and `'2'` separately instead of scanning the full contiguous run of digits.
- **Unary minus vs subtraction:** In full calculators (like LeetCode 224), `"-5"` at the start or after `'('` is a unary sign, not binary subtraction—track the previous token if you need to distinguish them.

**Drill Problems:**
- 🟡 Medium: [LeetCode 150: Evaluate Reverse Polish Notation][LeetCode 150]
- 🔴 Hard: [LeetCode 224: Basic Calculator][LeetCode 224]

---

## 🌍 Level 8 — Unicode-Aware Traversal

Here is a surprise that catches many senior engineers in production: a single visible character on your screen (a **grapheme** or even a single emoji like `👋`) might be stored as **two** `char` elements in C# UTF-16 strings (a high surrogate + low surrogate pair). If you reverse or slice a C# `string` using `s[i]` or `char[]`, you split that surrogate pair in half and produce corrupted `` garbage!

Think of it like LEGO bricks: ASCII letters are 1-brick characters, while emojis are 2-brick characters (or even multi-brick clusters). You must step brick-by-character-unit (`Rune` in C#, or code points in Python) rather than blindly chopping at raw UTF-16 indices.

### Clarifying Bounds & Constraints
- **Encoding model:** Python 3 `str` is already a sequence of Unicode **code points** (`ord(ch)` up to `0x10FFFF`), so `s[::-1]` doesn't split surrogate pairs. C# `string` is UTF-16, where characters above `U+FFFF` (like emojis) occupy **two** `char`s (`s.Length == 2` for `"👋"`).
- **Combining marks / grapheme clusters:** If the input also has combining accents (like `'e'` + `'\u0301'` for `'é'`) or ZWJ family emojis, C#'s `StringInfo.GetTextElementEnumerator(s)` handles full grapheme clusters, whereas `s.EnumerateRunes()` handles all Unicode scalar values (code points) without splitting surrogate pairs.

### From Naive to Optimal (Why It Works)
- **Naive Baseline:** In C#, converting to `char[]` and calling `Array.Reverse(chars)`. For `"a👋b"`, `chars` is `['a', high_surrogate, low_surrogate, 'b']`. Reversing `chars` produces `['b', low_surrogate, high_surrogate, 'a']`—an invalid, corrupted string!
- **Bottleneck & Pivot:** Treating UTF-16 code units (`char`) as logical characters breaks anything outside the Basic Multilingual Plane. Using `s.EnumerateRunes()` in C# (.NET Core 3.0+ / .NET 8+) walks logical Unicode scalar values (`Rune`) safely, and rebuilding in reverse order preserves every surrogate pair intact.
- **Visual Proof:** Each `Rune` decodes either 1 `char` (BMP) or 2 `char`s (surrogate pair) as one atomic unit, so reversing the list of `Rune`s keeps every pair together in its original order.

**Trace Example (`s = "a👋b"` — reversing safely):**

| Step | Physical UTF-16 `char`s | Logical `Rune` | Reversed Output Buffer |
| :--- | :--- | :--- | :--- |
| 1 | `s[0]` (`'a'`) | `Rune('a')` | Collect `['a']` |
| 2 | `s[1..2]` (`\uD83D\uDC4B`) | `Rune('👋')` | Collect `['a', '👋']` |
| 3 | `s[3]` (`'b'`) | `Rune('b')` | Reverse runes -> `"b👋a"` |

### What to Say Out Loud
> "In C#, `string` is UTF-16, so emojis and characters above `U+FFFF` take two `char`s (a surrogate pair). Calling `Array.Reverse` on `char[]` would flip the surrogate pair and corrupt the text. I'll use `s.EnumerateRunes()` in C# to iterate by Unicode scalar value (and `str` code points directly in Python), then reverse those units in `O(N)` time and `O(N)` space."

### Explicit Complexity
- **Time Complexity:** `O(N)` — `N` is the number of code units; decoding each `Rune` and appending to `StringBuilder` is `O(1)` per character.
- **Auxiliary Space:** `O(N)` — Storing the list of `Rune`s (in C#) before building the reversed string.
- **Output Space:** `O(N)` — The newly allocated reversed string.

### Idiomatic Code (C# & Python)
**Problem:** Reverse a string safely so that multi-unit Unicode characters (such as emojis / UTF-16 surrogate pairs) are never split or corrupted.

```csharp
using System.Text;

static string ReverseUnicodeSafe(string s) {
    if (string.IsNullOrEmpty(s)) return s ?? string.Empty;

    // EnumerateRunes() decodes UTF-16 surrogate pairs into atomic Rune values
    // instead of splitting them into broken char halves.
    var runes = new List<Rune>();
    foreach (Rune rune in s.EnumerateRunes()) {
        runes.Add(rune);
    }

    var sb = new StringBuilder(s.Length);
    // Append runes in reverse order; each Rune writes its intact UTF-16 sequence.
    for (int i = runes.Count - 1; i >= 0; i--) {
        sb.Append(runes[i].ToString());
    }

    return sb.ToString();
}
```

```python
def reverse_unicode_safe(s: str) -> str:
    if not s:
        return ""

    # Python 3 strings are already sequences of Unicode code points,
    # so iterating or slicing by index never splits UTF-16 surrogate pairs.
    # For explicit code-point traversal, collect and join in reverse:
    code_points = [ch for ch in s]
    code_points.reverse()
    return "".join(code_points)
```

### Edge-Case Dry Runs
- **Empty string `""`:** Both return `""`.
- **Surrogate pair emoji `"👋"`:** In C#, `s.Length` is `2`, `runes.Count` is `1`, returns `"👋"` intact (not corrupted).
- **Mixed ASCII and emoji `"a👋b"`:** Returns `"b👋a"` in both C# and Python.

### ⚠️ Gotchas & Pitfalls
- **Blind `char[]` reversal in C#:** `Array.Reverse(s.ToCharArray())` corrupts any emoji or supplementary Unicode character.
- **Assuming `s.Length` equals visible characters:** `"👋".Length` is `2` in C# and `1` in Python; for grapheme clusters with combining marks (like `"e\u0301"`), use `System.Globalization.StringInfo` in C#.

**Drill Problems:**
- 🟢 Easy: [LeetCode 387: First Unique Character in a String][LeetCode 387]

---

## ⚙️ Level 9 — High-Performance Traversal

Because strings are **immutable** in both C# and Python, concatenating inside a loop (`result += part`) is a silent performance trap. Imagine writing a 1,000-word essay where, every time you add one word, you throw away the entire sheet of paper and copy all previous words onto a brand-new sheet. That turns a linear `O(N)` task into `O(N^2)` time and memory churn.

The fix is simple: write onto a **mutable scratchpad** (`StringBuilder` in C#, `list` in Python) and finalize the string **exactly once** at the end.

### Clarifying Bounds & Constraints
- **Total output length `M`:** If we replace every space `' '` with `"%20"` (3 chars), the output can be up to `3 * N` characters. Pre-sizing buffers avoids repeated internal array resizes.
- **Empty or no-space input:** Should return `""` or the original string unchanged.

### From Naive to Optimal (Why It Works)
- **Naive Baseline:** `string res = ""; foreach (char c in s) res += (c == ' ' ? "%20" : c);`. Every `+=` allocates a new string of size `1, 2, 3, ..., N`, summing to `1 + 2 + ... + N = N * (N + 1) / 2` character copies (`O(N^2)` time).
- **Bottleneck & Pivot:** Re-copying the growing prefix on every iteration is pure waste. Appending to a `StringBuilder` (C#) or `list` (Python) writes into an amortized `O(1)` buffer, and `.ToString()` / `"".join()` allocates the final immutable string once.
- **Visual Proof:** Each character of `s` is appended once (`O(1)` amortized), and the final materialization copies `O(N)` characters once, yielding `O(N)` total time.

**Trace Example (`s = "a b"` — URLify spaces to `"%20"`):**

| Step | `s[i]` | Action | Buffer State |
| :--- | :--- | :--- | :--- |
| 1 | `'a'` | Append `'a'` | `['a']` |
| 2 | `' '` | Append `"%20"` | `['a', "%20"]` |
| 3 | `'b'` | Append `'b'` | `['a', "%20", 'b']` -> finalize `"a%20b"` |

### What to Say Out Loud
> "Strings are immutable in C# and Python, so `res += ...` inside a loop copies the entire accumulated prefix each time, degrading to `O(N^2)`. I'll buffer characters into a `StringBuilder` in C# (pre-sized to `s.Length` to minimize resizing) and a `list` in Python, then materialize the final string once at the end in `O(N)` time and `O(N)` space."

### Explicit Complexity
- **Time Complexity:** `O(N)` — Each character is processed once with `O(1)` amortized append and one final `O(N)` copy.
- **Auxiliary Space:** `O(N)` — The mutable buffer (`StringBuilder` or `list`) before finalization.
- **Output Space:** `O(N)` — The returned string (up to `3 * N` characters if all spaces).

### Idiomatic Code (C# & Python)
**Problem:** Replace every space `' '` in a string with `"%20"` without quadratic `O(N^2)` string allocations.

```csharp
using System.Text;

static string UrlifySpaces(string s) {
    if (string.IsNullOrEmpty(s)) return s ?? string.Empty;

    // Pre-size StringBuilder to at least s.Length to reduce internal buffer resizing.
    var sb = new StringBuilder(s.Length);

    foreach (char ch in s) {
        if (ch == ' ') {
            sb.Append("%20");
        } else {
            sb.Append(ch);
        }
    }

    // Single final immutable string allocation.
    return sb.ToString();
}
```

```python
def urlify_spaces(s: str) -> str:
    if not s:
        return ""

    # Buffer pieces in a list (O(1) amortized append) instead of += concatenation.
    parts: list[str] = []

    for ch in s:
        if ch == ' ':
            parts.append("%20")
        else:
            parts.append(ch)

    # Materialize the final string in a single O(N) pass.
    return "".join(parts)
```

### Edge-Case Dry Runs
- **Empty string `""`:** Returns `""`.
- **All spaces `"  "`:** Appends `"%20"` twice, returns `"%20%20"`.
- **No spaces `"abc"`:** Appends `'a'`, `'b'`, `'c'`, returns `"abc"`.

### ⚠️ Gotchas & Pitfalls
- **Loop `+=` concatenation:** Even `"a" + "b"` in a loop creates `O(N^2)` garbage in C# (note: CPython sometimes optimizes isolated `s += x` in simple cases, but relying on that fails across other runtimes and interviews—always use `"".join(parts)`).
- **Forgetting initial capacity on large buffers:** In C#, `new StringBuilder(s.Length)` avoids multiple early doublings from the default capacity of `16`.

**Drill Problems:**
- 🟢 Easy: [LeetCode 14: Longest Common Prefix][LeetCode 14]
- 🟢 Easy: [LeetCode 415: Add Strings][LeetCode 415]

---

## 🔍 Advanced — Pattern Matching (KMP)

Imagine searching for `"ababc"` inside a long text. You match `"abab"`, and then the next letter mismatches! A naive search throws away all 4 matched letters, backs up to `i - 3`, and starts over from `j = 0`. **KMP (Knuth-Morris-Pratt)** is smarter: it precomputes a "cheat-sheet" table (`lps`, Longest Prefix Suffix) for the pattern so that on a mismatch, `i` *never moves backward*—only `j` rewinds to the longest prefix that we already know matched!

### Clarifying Bounds & Constraints
- **Empty `needle`:** If `needle` is `""`, return `0` (standard `strStr` convention).
- **`needle` longer than `haystack`:** Immediately return `-1` without building the `lps` table.
- **Lengths:** `N = len(haystack)`, `M = len(needle)`, up to `10^4` or `10^5`.

### From Naive to Optimal (Why It Works)
- **Naive Baseline:** At every index `i` in `haystack` (`0..N - M`), compare `haystack[i + j]` with `needle[j]` for `j = 0..M - 1`. On a mismatch, reset `j = 0` and try `i + 1`. On repetitive strings like `haystack = "aaaa...ab"` and `needle = "aaab"`, this takes `O(N * M)` time.
- **Bottleneck & Pivot:** Re-comparing characters we *just* matched inside `haystack` is wasted work. Because `needle` is fixed, we know its own internal repetitions ahead of time. `lps[k]` stores the length of the longest proper prefix of `needle[0..k]` that is also a suffix of `needle[0..k]`. When `haystack[i] != needle[j]`, jumping `j = lps[j - 1]` aligns the pattern's prefix with the suffix we already matched in `haystack`—so `i` never retreats!
- **Visual Proof:** In the search loop, `i` increments `N` times total, and `j` can only decrease as many times as it previously increased (at most `N` times). Thus the search phase is strictly `O(N)`!

**Trace Example (`haystack = "ababa"`, `needle = "aba"` -> `lps = [0, 0, 1]`):**

| Step | `i` | `j` | `haystack[i]` vs `needle[j]` | Action |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `0` | `0` | `'a' == 'a'` | Match -> `i = 1, j = 1` |
| 2 | `1` | `1` | `'b' == 'b'` | Match -> `i = 2, j = 2` |
| 3 | `2` | `2` | `'a' == 'a'` | Match -> `i = 3, j = 3 == M`, return `i - j = 0` |

*(And if `haystack` had `'x'` at `i = 2`: `j` would rewind to `lps[1] = 0` without moving `i` backward!)*

### What to Say Out Loud
> "The brute-force `strStr` slides the pattern one position at a time and resets on every mismatch, which degrades to `O(N * M)` on repetitive inputs like `'aaaaab'`. With KMP, I precompute the `lps` table of `needle` in `O(M)` time so that on any mismatch, `i` never moves backward—`j` simply falls back to `lps[j - 1]`. That guarantees `O(N + M)` worst-case time and `O(M)` auxiliary space."

### Explicit Complexity
- **Time Complexity:** `O(N + M)` — `O(M)` to build `lps` plus `O(N)` to scan `haystack` without backtracking `i`.
- **Auxiliary Space:** `O(M)` — The `lps` integer array of size `M`.
- **Output Space:** `O(1)` — Returns a single integer index.

### Idiomatic Code (C# & Python)
**Problem:** Find the index of the first occurrence of `needle` in `haystack`, or `-1` if `needle` is not part of `haystack` (KMP algorithm).

```csharp
public static int StrStr(string haystack, string needle) {
    if (string.IsNullOrEmpty(needle)) return 0;
    if (string.IsNullOrEmpty(haystack) || needle.Length > haystack.Length) return -1;

    int n = haystack.Length, m = needle.Length;

    // 1. Build LPS (Longest Prefix Suffix) fallback table for needle in O(M) time.
    int[] lps = new int[m];
    int prevLen = 0; // Length of the previous longest prefix suffix.
    int k = 1;

    while (k < m) {
        if (needle[k] == needle[prevLen]) {
            prevLen++;
            lps[k] = prevLen;
            k++;
        } else if (prevLen > 0) {
            // Fall back to a shorter prefix without advancing k.
            prevLen = lps[prevLen - 1];
        } else {
            lps[k] = 0;
            k++;
        }
    }

    // 2. Search haystack in O(N) time; i never moves backward.
    int i = 0, j = 0;
    while (i < n) {
        if (haystack[i] == needle[j]) {
            i++;
            j++;
            if (j == m) {
                return i - m; // Full match found.
            }
        } else if (j > 0) {
            // Mismatch after partial match: rewind j using LPS table.
            j = lps[j - 1];
        } else {
            // Mismatch at j == 0: advance i to the next character in haystack.
            i++;
        }
    }

    return -1;
}
```

```python
def str_str(haystack: str, needle: str) -> int:
    if not needle:
        return 0
    if not haystack or len(needle) > len(haystack):
        return -1

    n, m = len(haystack), len(needle)

    # 1. Build LPS (Longest Prefix Suffix) table for needle in O(M) time.
    lps = [0] * m
    prev_len = 0
    k = 1

    while k < m:
        if needle[k] == needle[prev_len]:
            prev_len += 1
            lps[k] = prev_len
            k += 1
        elif prev_len > 0:
            # Fall back to shorter known prefix; do not increment k yet.
            prev_len = lps[prev_len - 1]
        else:
            lps[k] = 0
            k += 1

    # 2. Search haystack in O(N) time without ever moving i backward.
    i, j = 0, 0
    while i < n:
        if haystack[i] == needle[j]:
            i += 1
            j += 1
            if j == m:
                return i - m
        elif j > 0:
            j = lps[j - 1]
        else:
            i += 1

    return -1
```

### Edge-Case Dry Runs
- **Empty `needle` (`""`):** Guard returns `0`.
- **`needle` longer than `haystack` (`"a"`, `"ab"`):** Guard returns `-1`.
- **Repetitive pattern (`haystack = "aaab"`, `needle = "aab"`):** `lps = [0, 1, 0]`; at `i = 2, j = 2` (`'a' != 'b'`), `j` rewinds to `lps[1] = 1` without resetting `i`, then matches `'a'` and `'b'` to return `1`.

### ⚠️ Gotchas & Pitfalls
- **Incrementing `k` or `i` on fallback:** When `prev_len > 0` (or `j > 0`) on a mismatch, you must *not* increment `k` (or `i`)—you need to re-test the current character against the shorter prefix first.
- **Rabin-Karp hash collisions (if using rolling hashes):** Always verify character-by-character when two hashes match; otherwise hash collisions cause false positives.

**Drill Problems:**
- 🟢 Easy: [LeetCode 28: Find the Index of the First Occurrence in a String][LeetCode 28] (KMP)
- 🟡 Medium: [LeetCode 5: Longest Palindromic Substring][LeetCode 5] (Expand Around Center / Manacher's)
- 🟡 Medium: [LeetCode 187: Repeated DNA Sequences][LeetCode 187] (Rabin-Karp)
- 🟡 Medium: [LeetCode 208: Implement Trie (Prefix Tree)][LeetCode 208] (Trie)

---

[LeetCode 3]: https://leetcode.com/problems/longest-substring-without-repeating-characters/
[LeetCode 5]: https://leetcode.com/problems/longest-palindromic-substring/
[LeetCode 8]: https://leetcode.com/problems/string-to-integer-atoi/
[LeetCode 14]: https://leetcode.com/problems/longest-common-prefix/
[LeetCode 28]: https://leetcode.com/problems/find-the-index-of-the-first-occurrence-in-a-string/
[LeetCode 58]: https://leetcode.com/problems/length-of-last-word/
[LeetCode 65]: https://leetcode.com/problems/valid-number/
[LeetCode 76]: https://leetcode.com/problems/minimum-window-substring/
[LeetCode 125]: https://leetcode.com/problems/valid-palindrome/
[LeetCode 150]: https://leetcode.com/problems/evaluate-reverse-polish-notation/
[LeetCode 151]: https://leetcode.com/problems/reverse-words-in-a-string/
[LeetCode 187]: https://leetcode.com/problems/repeated-dna-sequences/
[LeetCode 189]: https://leetcode.com/problems/rotate-array/
[LeetCode 208]: https://leetcode.com/problems/implement-trie-prefix-tree/
[LeetCode 224]: https://leetcode.com/problems/basic-calculator/
[LeetCode 340]: https://leetcode.com/problems/longest-substring-with-at-most-k-distinct-characters/
[LeetCode 344]: https://leetcode.com/problems/reverse-string/
[LeetCode 387]: https://leetcode.com/problems/first-unique-character-in-a-string/
[LeetCode 415]: https://leetcode.com/problems/add-strings/
[LeetCode 443]: https://leetcode.com/problems/string-compression/
[LeetCode 709]: https://leetcode.com/problems/to-lower-case/
[LeetCode 771]: https://leetcode.com/problems/jewels-and-stones/
