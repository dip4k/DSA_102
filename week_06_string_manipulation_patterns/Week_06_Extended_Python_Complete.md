# Week 06 Extended Python Complete v13

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [🟣 C# Companion Guide](Week_06_Extended_CSharp_Complete.md)
>
> 💡 **Instructor Note:** *This Python 3.11+ guide pairs runnable reference implementations with runnable `assert` verification drills and clear memory reasoning. Because Python strings are immutable, every edit creates a brand-new string object rather than modifying characters in place. That is why this guide emphasizes the list-plus-`join` pattern to keep string construction linear (`O(N)`) instead of accidentally sliding into quadratic (`O(N^2)`) copying. When you need true zero-allocation slicing in hot paths, compare these idioms with the sibling C# guide using `StringBuilder` and `Span<char>`.*

---

## Why This Guide Matters

String problems show up constantly in senior technical interviews because they test two skills at the same time: choosing the right algorithmic pattern and understanding how your language actually manages memory under the hood. In Python, a string looks like a simple list of letters, yet it behaves very differently from a mutable list. Every time you concatenate onto a string inside a loop with `+=`, Python allocates a fresh buffer, copies all existing characters over, and appends the new piece. Over `N` iterations, that hidden copying does `1 + 2 + ... + N = N * (N + 1) / 2` units of work, turning a harmless-looking loop into an `O(N^2)` bottleneck.

To build lasting intuition, this guide walks through five high-ROI string patterns—two-pointer palindromes, sliding windows, bracket stacks, linear string building, and Rabin-Karp rolling hashes. Each pattern follows the same interview-ready rhythm: an everyday physical analogy, a `Naive -> Bottleneck -> Optimal` progression, well-commented Python 3.11+ code with explicit guard clauses, and a clear breakdown of **Time**, **Auxiliary Space**, and **Output Space**.

## Interview Pattern Selector

When you encounter an unfamiliar string prompt during a 45-minute interview, resist jumping straight into code. Pause for thirty seconds and trace the prompt's core question through this decision tree.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start["🧩 String Prompt"] --> Q1{"Symmetry from<br/>both ends?"}
    Q1 -->|Yes| P1["👉👈 Two Pointers<br/>(is_palindrome)"]
    Q1 -->|No| Q2{"Contiguous window<br/>with constraint?"}
    Q2 -->|Yes| P2["🔍 Sliding Window<br/>(longest_no_repeat)"]
    Q2 -->|No| Q3{"Nested pairs or<br/>LIFO matching?"}
    Q3 -->|Yes| P3["🪆 Stack Matching<br/>(valid_parentheses)"]
    Q3 -->|No| Q4{"Find exact pattern<br/>inside long text?"}
    Q4 -->|Yes| P5["📊 Rolling Hash<br/>(rabin_karp)"]
    Q4 -->|No| P4["🧱 List + join<br/>(compress_runs)"]

    style Start fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style P1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style P2 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style P3 fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style P4 fill:#e0f2f1,stroke:#00695c,color:#004d40
    style P5 fill:#fce4ec,stroke:#ad1457,color:#880e4f
```

## Focus Areas & Priority Tiers

- **Must Master (Core Interview ROI):** Two-pointer palindrome checks with filtering, variable-size sliding windows with hash maps, stack-based bracket matching, and linear-time parsing or building using `list` plus `"".join()`.
- **Should Know (Senior Signal):** Rabin-Karp rolling hashes with collision verification, contrasting Rabin-Karp against KMP for worst-case guarantees, and articulating Python's string immutability trade-offs clearly.
- **Optional Depth (Staff Follow-Ups):** Double hashing to suppress adversarial collisions, Unicode normalization (`NFC` / `NFKC`), and cross-language performance comparisons against C# `Span<char>`.

---

## Progression Summary: Naive -> Bottleneck -> Optimal

Before diving into individual implementations, notice how every optimal string algorithm eliminates one specific kind of wasted work.

| Pattern | Naive Baseline | Core Bottleneck | Optimal Approach |
| :--- | :--- | :--- | :--- |
| **Palindrome Check** | Filter string into a new list, reverse it, and compare (`O(N)` space) | Extra allocation just to mirror characters you can already compare in place | Two inward pointers skipping non-alphanumeric noise (`O(N)` time, `O(1)` auxiliary space) |
| **Longest Unique Substring** | Check every `(start, end)` pair for duplicate characters (`O(N^3)` or `O(N^2)`) | Re-scanning characters that were already proven unique | Sliding window with a last-seen index map (`O(N)` time, `O(min(N, K))` space) |
| **Valid Parentheses** | Repeatedly strip `"()"`, `"[]"`, and `"{}"` until the string stops shrinking (`O(N^2)`) | Scanning the whole string over and over after every cancellation | Single-pass stack tracking the most recent unclosed opener (`O(N)` time, `O(N)` space) |
| **Run-Length Compression** | Concatenate `result += char + str(count)` inside a loop (`O(N^2)`) | Python strings are immutable, so every `+=` copies all previous characters | Append tokens to a `list` and call `"".join(out)` once (`O(N)` time, `O(N)` output space) |
| **Substring Search** | Compare all `M` pattern characters at every text offset (`O(N * M)`) | Throwing away all comparison work whenever a single character mismatches | Rabin-Karp rolling hash fingerprint with exact slice verification (`O(N + M)` average) |

---

## Pattern 1: Palindrome Check with Two Pointers

**Everyday Analogy:** Picture holding a pair of mechanical calipers against both ends of a folded ribbon. You pinch inward one step at a time, ignoring decorative knots (punctuation and spaces), and check whether the left mark matches the right mark at each stop. The moment two visible marks disagree, you can stop immediately—there is no need to finish checking the middle.

**Naive -> Bottleneck -> Optimal:** A quick brute-force approach builds a cleaned copy of the string (`cleaned = [ch.lower() for ch in s if ch.isalnum()]`) and compares `cleaned == cleaned[::-1]`. While clean and readable, it allocates extra memory proportional to the entire input even if the very first and last characters mismatch. By walking `left` and `right` pointers inward on the original string, we keep memory constant and fail fast on the first discrepancy.

```python
def is_palindrome(s: str) -> bool:
    """Return True if alphanumeric characters in s read the same forward and backward."""
    # Empty strings and single-character strings are trivially palindromic.
    if len(s) <= 1:
        return True

    left, right = 0, len(s) - 1

    while left < right:
        # Advance past spaces, punctuation, and symbols on the left side.
        while left < right and not s[left].isalnum():
            left += 1
        # Retreat past non-alphanumeric characters on the right side.
        while left < right and not s[right].isalnum():
            right -= 1

        # Use casefold() rather than lower() for safer Unicode comparisons
        # (for example, German 'ß'.casefold() == 'ss', whereas 'ß'.lower() == 'ß').
        # Note: if a multi-character casefold expansion matters (like 'ß' vs 'ss'),
        # normalize/casefold the entire string up front after clarifying with the interviewer.
        if s[left].casefold() != s[right].casefold():
            return False

        left += 1
        right -= 1

    return True
```

> [!NOTE]
> **Unicode & Case-Folding Caveat:** Per-character `casefold()` handles accented Latin letters and standard uppercase cleanly, but certain Unicode characters expand when case-folded (for example, `"ß".casefold()` produces `"ss"`). If your interviewer says inputs can contain arbitrary Unicode, ask whether to normalize with `unicodedata.normalize("NFC", s).casefold()` first or stick to ASCII alphanumeric rules.

**Complexity Breakdown:**
- **Time Complexity:** `O(N)`, where `N = len(s)`. Each pointer visits each index at most once, so the inner `while` loops collectively do at most `N` increments/decrements across the entire run.
- **Auxiliary Space:** `O(1)`. We store only two integer indices (`left` and `right`), avoiding any filtered or reversed copy of the string.
- **Output Space:** `O(1)`. The function returns a single boolean.

---

## Pattern 2: Longest Substring Without Repeating Characters

**Everyday Analogy:** Imagine shining a **sliding spotlight** (or magnifying glass) across a ticker tape of letters. The right edge of the beam expands steadily to reveal new letters. Whenever the spotlight illuminates a letter that is *already inside the current beam*, you slide the left edge just past that letter's earlier position so the lit region holds only unique characters again.

**Naive -> Bottleneck -> Optimal:** Checking every substring and validating uniqueness takes `O(N^2)` to `O(N^3)` time because you repeatedly re-inspect the same slice of text. The bottleneck disappears once you keep a dictionary `seen` mapping each character to the most recent index where it appeared.

**Why `seen[ch] >= left` Is Critical:** Notice that we do not delete old entries from `seen` whenever `left` jumps forward—that would add unnecessary cleanup work. As a result, `seen` can contain *stale indices* from characters that appeared before the current window began. If you checked only `if ch in seen:` without the `seen[ch] >= left` guard, encountering a character from long ago would yank `left` **backward** into territory you already discarded, silently re-introducing duplicates inside the window and inflating your answer.

**Trace Table on `"abba"` (The Classic Stale-Index Trap):**

| Step | `right` | `ch` | `seen` (before) | Guard `ch in seen and seen[ch] >= left` | `left` (after) | Active Window | `best` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `0` | `'a'` | `{}` | False | `0` | `"a"` | `1` |
| 2 | `1` | `'b'` | `{'a': 0}` | False | `0` | `"ab"` | `2` |
| 3 | `2` | `'b'` | `{'a': 0, 'b': 1}` | True (`1 >= 0`) -> jump `left = 2` | `2` | `"b"` | `2` |
| 4 | `3` | `'a'` | `{'a': 0, 'b': 2}` | **False** (`0 >= 2` is False, stale!) | `2` | `"ba"` | `2` |

Without `seen[ch] >= left` at Step 4, `left` would snap backward from `2` to `1`, producing the invalid window `"bba"` with length `3`.

```python
def longest_no_repeat(s: str) -> int:
    """Return the length of the longest substring with all unique characters."""
    if not s:
        return 0

    # Maps each character to the most recent index where we observed it.
    seen: dict[str, int] = {}
    left = 0
    best = 0

    for right, ch in enumerate(s):
        # Guard against stale entries: only move left forward when the previous
        # occurrence of ch lies inside the current active window [left, right].
        if ch in seen and seen[ch] >= left:
            left = seen[ch] + 1

        # Record the newest position after updating left.
        seen[ch] = right
        window_len = right - left + 1
        if window_len > best:
            best = window_len

    return best
```

**Complexity Breakdown:**
- **Time Complexity:** `O(N)`, where `N = len(s)`. Each character is visited once by `right`, dictionary lookup and insertion run in `O(1)` average time, and `left` only moves monotonically forward.
- **Auxiliary Space:** `O(min(N, K))`, where `K` is the size of the character alphabet (for example, `K <= 128` for ASCII, or up to `N` for unrestricted Unicode).
- **Output Space:** `O(1)`. The function returns a single integer length.

---

## Pattern 3: Valid Parentheses with a Stack

**Everyday Analogy:** Think of **nested Russian dolls** or **receipt folders** stacked on your desk. Every time you open a new folder, you place it right on top of the pile. When you are ready to close a folder, you can only close the one currently sitting on top—you are never allowed to reach into the middle and pull out an older folder while a newer one is still open. That Last-In, First-Out (LIFO) discipline is exactly what a stack enforces.

**Naive -> Bottleneck -> Optimal:** A naive solution loops repeatedly and deletes `"()"`, `"[]"`, and `"{}"` substrings until nothing changes. Each pass shrinks the string by as little as two characters, causing `O(N^2)` total work in strings like `"(((())))"`. A stack solves the entire expression in a single left-to-right pass by storing unclosed opening brackets and verifying each closing bracket against the top of the stack.

```python
def valid_parentheses(s: str, strict: bool = True) -> bool:
    """Validate balanced (), [], and {} brackets.

    When strict=True (default), any non-bracket character returns False.
    Set strict=False to ignore letters, digits, or operators inside expressions.
    """
    # Empty string has zero unmatched brackets, so it is valid by definition.
    if not s:
        return True

    # Maps each closing bracket to the exact opening bracket it must pair with.
    close_to_open: dict[str, str] = {")": "(", "]": "[", "}": "{"}
    openers: frozenset[str] = frozenset(close_to_open.values())
    stack: list[str] = []

    for ch in s:
        if ch in openers:
            stack.append(ch)
        elif ch in close_to_open:
            # Fail immediately on an unmatched closing bracket (empty stack)
            # or a mismatched type such as '(]'.
            if not stack or stack.pop() != close_to_open[ch]:
                return False
        elif strict:
            # Explicit guard for non-bracket characters when strict validation is requested.
            return False

    # Valid only if every opened bracket was closed before the string ended.
    return not stack
```

**Complexity Breakdown:**
- **Time Complexity:** `O(N)`, where `N = len(s)`. Every character is pushed onto the stack at most once and popped at most once.
- **Auxiliary Space:** `O(N)` in the worst case (when every character is an opening bracket such as `"(((("`). The lookup table and opener set occupy `O(1)` fixed space.
- **Output Space:** `O(1)`. The function returns a single boolean.

---

## Pattern 4: Linear-Time String Building (Run-Length Compression)

**Everyday Analogy:** Imagine a warehouse worker writing a packing list for a conveyor belt of boxes. Instead of erasing and rewriting the entire shipping label from scratch every time a new batch finishes, the worker jots each `(item, count)` note onto a scratch pad (`list`) and prints the final label once at the very end (`"".join(out)`).

**Why Loop Concatenation Is `O(N^2)` in Python:** Python strings are **immutable**. When you write `result += piece` inside a loop, Python cannot append `piece` directly onto the end of `result`'s existing memory block safely once references or reallocations occur. In general, each concatenation allocates a new string object of length `len(result) + len(piece)` and copies every character over. Across `N` appends of size `1`, the total characters copied equals `1 + 2 + 3 + ... + N = N * (N + 1) / 2`, which is `O(N^2)`. Collecting pieces in a `list` appends pointers in `O(1)` amortized time, and `"".join(out)` computes the exact final byte length first, allocates the target string **once**, and copies each fragment exactly once.

```python
def compress_runs(s: str) -> str:
    """Perform basic run-length encoding, e.g. 'aaabbc' -> 'a3b2c1'."""
    if not s:
        return ""

    # Accumulate output tokens in a mutable list to avoid O(N^2) immutable
    # string copying inside the loop.
    out: list[str] = []
    count = 1

    # Iterate one step past the last index (len(s)) as a sentinel flush so we
    # emit the final run cleanly inside the loop without duplicating code after it.
    for i in range(1, len(s) + 1):
        if i < len(s) and s[i] == s[i - 1]:
            count += 1
        else:
            out.append(s[i - 1])
            out.append(str(count))
            count = 1

    # Single allocation sized to the sum of all piece lengths.
    return "".join(out)
```

> [!TIP]
> **Interview Follow-Up:** Notice that `"abc"` compresses to `"a1b1c1"`, which is actually *longer* than the original string. Ask your interviewer whether to return `min(compressed, s, key=len)` (like LeetCode 443's variant) or always return the raw run-length encoding.

**Complexity Breakdown:**
- **Time Complexity:** `O(N)`, where `N = len(s)`. The loop runs `N` iterations, each `list.append` is `O(1)` amortized, and `"".join(out)` performs a single linear pass over the buffered tokens.
- **Auxiliary Space:** `O(N)` for the intermediate `out` list of string fragments.
- **Output Space:** `O(N)` for the returned compressed string (up to `2 * N` characters in the worst case when no two adjacent characters match, e.g., `"abcd" -> "a1b1c1d1"`).

---

## Pattern 5: Rabin-Karp Rolling Hash Pattern Matching

**Everyday Analogy:** Picture scanning shelves in a warehouse for one specific box using a **barcode fingerprint check**. Checking every single digit of every box label is slow. Instead, you compute a numeric fingerprint for the target pattern and a rolling fingerprint for the current shelf window. As the window slides one box to the right, you mathematically subtract the box leaving the left side and add the box entering the right side in constant time. Only when the fingerprint matches do you walk up and read the full label to confirm it is not a false alarm.

**Naive -> Bottleneck -> Optimal:** Brute-force substring search slides `pattern` (length `M`) across `text` (length `N`) and compares up to `M` characters at each of the `N - M + 1` offsets, costing `O(N * M)` time. The bottleneck is throwing away all comparison knowledge on every shift. Rabin-Karp turns each window into a polynomial hash in base `base` modulo a large prime `mod`:
- **Leaving character subtraction:** Remove the outgoing leftmost character's contribution `ord(text[i]) * (base^(M - 1) mod mod)`.
- **Shift left:** Multiply the remaining hash by `base`.
- **Entering character addition:** Add `ord(text[i + M])` and take `% mod`.

Because Python's `%` operator always returns a non-negative remainder when `mod > 0`, subtracting `ord(text[i]) * high` and immediately taking `% mod` wraps cleanly into `[0, mod - 1]`—unlike C# or C++, where `%` can return a negative value and requires adding `mod` first.

**Why Verification (`text[i:i + m] == pattern`) Is Mandatory:** Modular hashing compresses an enormous universe of possible length-`M` substrings into just `mod` integer buckets (`[0, 1_000_000_006]`). By the pigeonhole principle, two completely different strings can collide on the exact same hash value. If you trust `ph == th` blindly without verifying the actual characters, you will report false-positive match indices. Verifying guarantees 100% correctness at the cost of an `O(M)` slice-and-compare on each hash hit.

**Rolling-Hash Step Table (`text = "ababa"`, `pattern = "aba"`, `m = 3`):**

| Window Index `i` | Window Slice | Action | Rolling Update |
| :--- | :--- | :--- | :--- |
| `0` | `"aba"` | `ph == th` -> verify `"aba" == "aba"` -> **match `[0]`** | Drop `'a'`, shift `* base`, add `'b'` |
| `1` | `"bab"` | `ph != th` -> skip character comparison | Drop `'b'`, shift `* base`, add `'a'` |
| `2` | `"aba"` | `ph == th` -> verify `"aba" == "aba"` -> **match `[0, 2]`** | End of text |

```python
def rabin_karp(text: str, pattern: str) -> list[int]:
    """Return all starting indices where pattern occurs in text (including overlaps)."""
    # Guard empty patterns and patterns longer than the search text.
    if not pattern or len(pattern) > len(text):
        return []

    # Use a prime base larger than extended ASCII (256) and a large prime modulus
    # to keep hash collisions rare for standard ASCII/byte inputs.
    base = 257
    mod = 1_000_000_007
    m = len(pattern)

    # Precompute base^(m - 1) % mod so removing the outgoing leftmost character
    # takes O(1) time instead of recomputing a power inside the loop.
    high = pow(base, m - 1, mod)

    pattern_hash = 0
    window_hash = 0
    for i in range(m):
        pattern_hash = (pattern_hash * base + ord(pattern[i])) % mod
        window_hash = (window_hash * base + ord(text[i])) % mod

    matches: list[int] = []
    for i in range(len(text) - m + 1):
        # Always verify characters on a hash hit to guard against false positives
        # caused by modular hash collisions.
        if pattern_hash == window_hash and text[i : i + m] == pattern:
            matches.append(i)

        # Slide the rolling window forward by one character when more text remains.
        if i + m < len(text):
            # Subtract the outgoing character's highest-place contribution.
            # Python's % with a positive modulus always yields a result in [0, mod - 1],
            # so modular wrap-around stays non-negative without an explicit '+ mod'.
            window_hash = (window_hash - ord(text[i]) * high) % mod
            # Shift remaining digits left by one place and fold in the new trailing char.
            window_hash = (window_hash * base + ord(text[i + m])) % mod

    return matches
```

> [!WARNING]
> **Slice Cost & Worst-Case Collisions:** Each verification `text[i : i + m] == pattern` allocates a temporary slice of length `M` in Python and compares up to `M` characters. For normal inputs with a large prime modulus, hash hits are almost exclusively genuine matches, so total work stays `O(N + M)` on average. However, on an adversarial input engineered to trigger frequent hash collisions (or when a pattern matches at every offset, such as `"a" * N` with `"a" * M`), verification runs repeatedly and pushes time complexity to `O(N * M)`. Also note that for unrestricted Unicode where `ord(ch)` can exceed `257`, you can still run cleanly modulo `mod` (or choose a larger prime base) as long as exact verification stays enabled.

**Complexity Breakdown:**
- **Time Complexity:** `O(N + M)` average case (where `N = len(text)` and `M = len(pattern)`). `O(N * M)` worst case due to repeated `O(M)` slice-and-compare verification on hash collisions or densely overlapping matches.
- **Auxiliary Space:** `O(1)` for the integer hash variables, plus `O(M)` temporary slice allocation during each verification step (`text[i : i + m]`).
- **Output Space:** `O(K)`, where `K` is the number of match indices returned (up to `N - M + 1` for overlapping matches like `"aaaa"` with `"aa"`).

---

## Runnable Verification Drills

Copy this entire script (or append it below the five functions above) and run it with `py` to verify every happy path and edge case—empty strings, all-same characters, overlapping matches, punctuation-only palindromes, stale window indices, unmatched brackets, and non-bracket characters.

```python
def run_verification_drills() -> None:
    # 1. is_palindrome: empty, single char, punctuation-only, mixed case, failure
    assert is_palindrome("") is True
    assert is_palindrome("a") is True
    assert is_palindrome(".,!?:;---") is True
    assert is_palindrome("A man, a plan, a canal: Panama") is True
    assert is_palindrome("race a car") is False
    assert is_palindrome("aaaa") is True

    # 2. longest_no_repeat: empty, all-same, stale-index 'abba', full unique
    assert longest_no_repeat("") == 0
    assert longest_no_repeat("aaaa") == 1
    assert longest_no_repeat("abba") == 2
    assert longest_no_repeat("abcabcbb") == 3
    assert longest_no_repeat("pwwkew") == 3
    assert longest_no_repeat("abcdef") == 6

    # 3. valid_parentheses: empty, nested, unmatched closer, non-bracket modes
    assert valid_parentheses("") is True
    assert valid_parentheses("({[]})") is True
    assert valid_parentheses(")") is False
    assert valid_parentheses("([)]") is False
    assert valid_parentheses("(((") is False
    assert valid_parentheses("(a + b)", strict=True) is False
    assert valid_parentheses("(a + b)", strict=False) is True

    # 4. compress_runs: empty, single char, all-same, mixed runs, no repeats
    assert compress_runs("") == ""
    assert compress_runs("a") == "a1"
    assert compress_runs("aaaa") == "a4"
    assert compress_runs("aaabbc") == "a3b2c1"
    assert compress_runs("abcd") == "a1b1c1d1"

    # 5. rabin_karp: empty guards, all-same overlapping matches, no match
    assert rabin_karp("", "a") == []
    assert rabin_karp("abc", "") == []
    assert rabin_karp("ab", "abc") == []
    assert rabin_karp("aaaa", "aa") == [0, 1, 2]
    assert rabin_karp("ababa", "aba") == [0, 2]
    assert rabin_karp("hello world", "xyz") == []
    assert rabin_karp("!!!", "!!") == [0, 1]

    print("All Week 06 Python string pattern drills passed.")


if __name__ == "__main__":
    run_verification_drills()
```

---

## Interview Talk-Track: Communicating Senior Judgment

When you solve a string problem out loud in an interview, weave these three points into your clarification and wrap-up:

1. **Clarify Character Set & Normalization Early:** Ask, *"Are inputs guaranteed to be printable ASCII, or can they include arbitrary Unicode, combining accents, or characters that expand during case-folding?"* Asking this up front shows production awareness and prevents hidden bugs in `lower()` vs. `casefold()` or rolling-hash base selection.
2. **Contrast Python Immutability with C# Memory Control:** Explain why you collect chunks in a `list` and call `"".join()` in Python (`str` is immutable, so repeated `+=` copies quadratically). If the interviewer welcomes cross-language context, note that in C# you would similarly avoid repeated `+` concatenation by using `StringBuilder`, and for read-only substring checks or parsing you can go a step further with `ReadOnlySpan<char>` to slice without allocating heap strings at all.
3. **State Worst-Case vs. Average-Case Honestly:** Never claim Rabin-Karp is "always `O(N + M)`." State explicitly that it is `O(N + M)` *on average*, with an `O(N * M)` worst case under adversarial collisions or dense overlaps, and explain why KMP is preferred when you need a strict `O(N + M)` worst-case guarantee.

## Senior Curveball Prompts to Practice

Once the five core functions feel automatic, test yourself on these follow-up questions:

- **Unicode Normalization Curveball:** How would `is_palindrome` handle `"café"` vs. `"cafe\u0301"` (precomposed `é` vs. `e` plus combining acute accent)? Explain how calling `unicodedata.normalize("NFC", s)` before scanning aligns visually identical graphemes into the same code-point sequence.
- **Double Hashing Curveball:** An interviewer says, *"An attacker knows your modulus `1_000_000_007` and crafted inputs that collide constantly. How do you make collisions astronomically unlikely without abandoning Rabin-Karp?"* Answer by computing two independent rolling hashes in parallel using two different `(base, mod)` pairs (for example, `(257, 1_000_000_007)` and `(263, 1_000_000_009)`), and verifying characters only when *both* hashes match simultaneously.
- **Decoding Curveball:** Given the output of `compress_runs`—or a nested bracketed expression like `"3[a2[c]]"`—write a decoder that reconstructs the original string in linear output time using a `list` buffer plus `"".join()` (and a stack when brackets nest).

## Quick Practice Ladder

- **Must Do:** Valid Palindrome (LeetCode 125), Longest Substring Without Repeating Characters (LeetCode 3), Minimum Window Substring (LeetCode 76), Valid Parentheses (LeetCode 20), Decode String (LeetCode 394).
- **Should Do:** Find All Anagrams in a String (LeetCode 438), Permutation in String (LeetCode 567), String to Integer `atoi` (LeetCode 8), String Compression (LeetCode 443), Rabin-Karp Rolling Hash.
- **Optional Stretch:** KMP prefix-function (`lps` array) comparison, Boyer-Moore bad-character intuition, and Unicode-safe grapheme-cluster iteration.

## Common Python Pitfalls to Watch For

> [!WARNING]
> **Avoid these three high-frequency interview bugs:**
> 1. **Quadratic concatenation in loops:** Writing `res += ch` inside a loop forces repeated copying of immutable strings (`O(N^2)`). Collect fragments in a `list` and call `"".join(out)` once.
> 2. **Moving `left` backward on stale map entries:** In `longest_no_repeat`, forgetting `seen[ch] >= left` lets old indices pull the window boundary backward and re-introduce duplicate characters.
> 3. **Skipping collision verification in Rabin-Karp:** Checking only `pattern_hash == window_hash` without confirming `text[i : i + m] == pattern` produces silent false-positive matches whenever two distinct substrings share a modular remainder.

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [🟣 C# Companion Guide](Week_06_Extended_CSharp_Complete.md)
