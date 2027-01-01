# 🐍 Week 14 Extended Python Complete Reference v13

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
>
> 💡 **Instructor Note:** *This Python (3.11+) guide focuses on idiomatic reference code, list-slicing and copy awareness, arbitrary-precision integer behavior versus fixed-width overflow, and modern type hints. Use it alongside your daily practice as a clean, runnable blueprint.*

---

This guide covers clean, idiomatic Python implementations for Week 14's core algorithms. Each section moves from the naive approach to the optimal pattern, uses a physical analogy to build intuition, and highlights the edge cases interviewers care about most.

---

## 🧮 1. Matrix Rotations, Transpositions & Traversal

### Transpose & Clockwise 90° Rotation

**Naive -> Bottleneck -> Optimal:**
- **Naive:** Allocate a second `N x N` grid and copy every cell from `(r, c)` to `(c, N - 1 - r)`. This is easy to read, but it uses `O(N^2)` extra memory.
- **Bottleneck:** Copying into a brand-new grid violates the classic in-place constraint. Trying to swap four cells in a ring directly is error-prone when indices wrap around.
- **Optimal:** Break the rotation into two simple in-place flips. First transpose across the main diagonal, then reverse each horizontal row.

**Intuitive Hook (Transparent Sheet Flip):** Imagine drawing a grid on a clear plastic sheet. Flipping the sheet diagonally across the top-left to bottom-right line swaps rows with columns. Flipping each horizontal row left-to-right then lands every cell in its exact clockwise 90° position.

```python
def transpose_in_place(matrix: list[list[int]]) -> None:
    """Swaps matrix elements symmetrically across the primary diagonal in-place.

    Time Complexity: O(N^2)
    Space Complexity: O(1)
    """
    n = len(matrix)
    for i in range(n):
        # Start at i + 1 so each pair is swapped once (swapping twice cancels out)
        for j in range(i + 1, n):
            matrix[i][j], matrix[j][i] = matrix[j][i], matrix[i][j]


def rotate_clockwise_90(matrix: list[list[int]]) -> None:
    """Rotates an N x N 2D grid clockwise 90 degrees in-place.

    Time Complexity: O(N^2)
    Space Complexity: O(1)
    """
    if not matrix or not matrix[0]:
        return

    # Step 1: Flip across the main diagonal (rows become columns)
    transpose_in_place(matrix)

    # Step 2: Reverse each horizontal row in-place
    for row in matrix:
        row.reverse()
```

### Spiral Order Walk

**Naive -> Bottleneck -> Optimal:**
- **Naive:** Track a `visited` boolean grid and a direction vector, turning right whenever you hit a wall or a visited cell. That works, but it costs `O(R * C)` auxiliary space for the visited table.
- **Bottleneck:** Remembering every single visited cell is unnecessary because we always peel one full outer rectangle at a time.
- **Optimal:** Maintain four shrinking boundary pointers (`top`, `bottom`, `left`, `right`). After walking each edge, tighten that boundary inward by one.

**Intuitive Hook (Onion-Layer Peeling):** Think of peeling an onion from the outside in. You shave off the top layer, then the right side, then the bottom, and finally the left. After finishing a full lap, the remaining rectangle is strictly smaller, so you never revisit a cell.

```python
def spiral_order(matrix: list[list[int]]) -> list[int]:
    """Returns elements of an R x C matrix walked in spiral order.

    Time Complexity: O(R * C)
    Space Complexity: O(1) auxiliary space (excluding result list)
    """
    if not matrix or not matrix[0]:
        return []

    top, bottom = 0, len(matrix) - 1
    left, right = 0, len(matrix[0]) - 1
    result: list[int] = []

    while top <= bottom and left <= right:
        # 1. Traverse Right (Left to Right along top boundary)
        for col in range(left, right + 1):
            result.append(matrix[top][col])
        top += 1

        # 2. Traverse Down (Top to Bottom along right boundary)
        for row in range(top, bottom + 1):
            result.append(matrix[row][right])
        right -= 1

        # 3. Traverse Left (guard prevents double-reading a single remaining row)
        if top <= bottom:
            for col in range(right, left - 1, -1):
                result.append(matrix[bottom][col])
            bottom -= 1

        # 4. Traverse Up (guard prevents double-reading a single remaining column)
        if left <= right:
            for row in range(bottom, top - 1, -1):
                result.append(matrix[row][left])
            left += 1

    return result
```

---

## 🔌 2. Bitwise Utilities & State Operations

### Enumerating Submasks Efficiently

**Naive -> Bottleneck -> Optimal:**
- **Naive:** Loop `sub` from `mask` down to `0` and check `(sub & mask) == sub` on every integer. That takes `O(2^B)` work where `B` is the highest bit position, even if only a few bits are set.
- **Bottleneck:** Almost every integer between `mask` and `0` contains forbidden `1`-bits that are not in `mask`, so you waste time checking invalid candidates.
- **Optimal:** Jump straight to the next valid submask using `sub = (sub - 1) & mask`. This visits only the `2^K` true submasks, where `K` is the number of active bits in `mask`.

**Intuitive Hook (Lit-Switch Odometer):** Imagine a control panel where only the lit switches inside `mask` are allowed to toggle. Subtracting `1` flips the rightmost lit switch off and turns on lower switches. Masking with `& mask` instantly snaps back off any switch that was never allowed in the first place.

```python
def is_power_of_two(n: int) -> bool:
    """Constant-time check verifying whether n is a positive power of two.

    Time Complexity: O(1)
    """
    return n > 0 and (n & (n - 1)) == 0


def brian_kernighan_popcount(n: int) -> int:
    """Counts active bits by clearing the lowest set bit in each step.

    Time Complexity: O(Set Bits)
    """
    count = 0
    while n > 0:
        n &= n - 1  # Clears the lowest set bit
        count += 1
    return count


def submasks_enumeration(mask: int) -> list[int]:
    """Retrieves all nested active submasks of a given bitmask in decreasing order.

    Time Complexity: O(2^K) where K is the number of active bits
    """
    submasks: list[int] = []
    sub = mask
    while sub > 0:
        submasks.append(sub)
        sub = (sub - 1) & mask  # Jump directly to the next valid submask
    submasks.append(0)  # Include the empty subset boundary
    return submasks


def integer_to_gray(n: int) -> int:
    """Calculates the Gray code representation of non-negative value n.

    Time Complexity: O(1)
    """
    return n ^ (n >> 1)
```

### Trace Table: `submasks_enumeration(0b1011)`

Here `mask = 0b1011` (`11` in decimal), which has `K = 3` active bits. The loop yields exactly `2^3 = 8` submasks in strictly decreasing order.

| Step | Current `sub` (bin / dec) | Action | `sub - 1` (bin) | Next `(sub - 1) & 0b1011` |
| --- | --- | --- | --- | --- |
| 1 | `1011` (11) | Append `11` | `1010` | `1010` (10) |
| 2 | `1010` (10) | Append `10` | `1001` | `1001` (9) |
| 3 | `1001` (9) | Append `9` | `1000` | `1000` (8) |
| 4 | `1000` (8) | Append `8` | `0111` | `0011` (3) |
| 5 | `0011` (3) | Append `3` | `0010` | `0010` (2) |
| 6 | `0010` (2) | Append `2` | `0001` | `0001` (1) |
| 7 | `0001` (1) | Append `1` | `0000` | `0000` (0) |
| 8 | `0000` (0) | Exit loop, append `0` | — | Done (`[11, 10, 9, 8, 3, 2, 1, 0]`) |

---

## 📐 3. Sieve of Eratosthenes & Modular Mathematics

### Finding All Primes Up to `limit`

**Naive -> Bottleneck -> Optimal:**
- **Naive:** Test every integer from `2` to `N` with trial division up to `sqrt(N)`. That runs in `O(N sqrt(N))` time.
- **Bottleneck:** Checking each number independently repeats the same divisibility tests thousands of times.
- **Optimal:** Use the Sieve of Eratosthenes to cross out multiples of each prime `p`, starting at `p * p`. This drops runtime to `O(N log log N)`.

**Why Start at `p * p`?** Any smaller multiple like `2 * p`, `3 * p`, or `(p - 1) * p` has a prime factor smaller than `p`, so an earlier pass already crossed it out. Starting at `p * p` skips that redundant work cleanly.

```python
def generate_primes_up_to(limit: int) -> list[bool]:
    """Generates a boolean primality lookup array up to limit (inclusive).

    Time Complexity: O(N log log N)
    Space Complexity: O(N)
    """
    if limit < 0:
        return []
    is_prime = [True] * (limit + 1)
    if limit >= 0:
        is_prime[0] = False
    if limit >= 1:
        is_prime[1] = False

    for p in range(2, int(limit**0.5) + 1):
        if is_prime[p]:
            # Eliminate multiples starting from p * p (smaller multiples are already marked)
            for m in range(p * p, limit + 1, p):
                is_prime[m] = False
    return is_prime


def compute_gcd(a: int, b: int) -> int:
    """Computes the Greatest Common Divisor using the iterative Euclidean algorithm.

    Time Complexity: O(log(min(a, b)))
    """
    while b > 0:
        a, b = b, a % b
    return abs(a)


def modulus_power(base: int, exp: int, mod: int) -> int:
    """Fast modular exponentiation calculating (base^exp) % mod.

    Time Complexity: O(log exp)
    """
    if mod == 1:
        return 0
    res = 1
    base %= mod
    while exp > 0:
        if exp & 1 == 1:
            res = (res * base) % mod
        base = (base * base) % mod
        exp >>= 1
    return res


def modular_inverse(val: int, prime_mod: int) -> int:
    """Finds the modular multiplicative inverse of val modulo a prime.

    Time Complexity: O(log prime_mod)
    """
    if val % prime_mod == 0:
        raise ValueError("No inverse exists since val is a multiple of modular base.")
    # Fermat's Little Theorem: val^(P - 2) === val^-1 (mod P) when P is prime
    return modulus_power(val, prime_mod - 2, prime_mod)
```

---

## 🧵 4. KMP String Matcher & Preprocessed Trie

### Linear-Time Substring Search with KMP

**Naive -> Bottleneck -> Optimal:**
- **Naive:** Align the pattern at every index in `text` and compare character by character. On repetitive strings like `"AAAA...AB"`, this degrades to `O(N * M)`.
- **Bottleneck:** After a mismatch, the naive scan throws away all matched characters and slides the pattern forward by only one slot.
- **Optimal:** Precompute the LPS (Longest Prefix that is also a Suffix) array for `pattern`. On a mismatch, jump the pattern pointer straight to `lps[p_ptr - 1]` so the text pointer never moves backward. This guarantees `O(N + M)` time.

**Intuitive Hook (Smart Bookmark):** Imagine sliding a bookmark across a line of text. If you just read `"ABAB"` and the next letter fails, you already know the last `"AB"` matches the start of your pattern. Instead of rewinding to the beginning, you slide the pattern forward so those known characters stay aligned.

```python
def kmp_pattern_positions(text: str, pattern: str) -> list[int]:
    """Standard KMP pattern search returning 0-based starting indexes.

    Time Complexity: O(N + M)
    Space Complexity: O(M)
    """
    if not text or not pattern:
        return []

    # Step 1: Build the LPS (Longest Proper Prefix == Suffix) fallback table
    lps = [0] * len(pattern)
    length, i = 0, 1
    while i < len(pattern):
        if pattern[i] == pattern[length]:
            length += 1
            lps[i] = length
            i += 1
        elif length > 0:
            length = lps[length - 1]
        else:
            lps[i] = 0
            i += 1

    # Step 2: Scan text once without moving t_ptr backward
    matched_indices: list[int] = []
    t_ptr = p_ptr = 0
    while t_ptr < len(text):
        if text[t_ptr] == pattern[p_ptr]:
            t_ptr += 1
            p_ptr += 1
            if p_ptr == len(pattern):
                matched_indices.append(t_ptr - p_ptr)
                # Fall back via LPS so overlapping matches are also found
                p_ptr = lps[p_ptr - 1]
        elif p_ptr > 0:
            p_ptr = lps[p_ptr - 1]
        else:
            t_ptr += 1

    return matched_indices


class TrieNode:
    def __init__(self) -> None:
        self.children: dict[str, TrieNode] = {}
        self.is_end_of_word: bool = False


class Trie:
    def __init__(self) -> None:
        self.root = TrieNode()

    def insert(self, word: str) -> None:
        """Inserts a string path into the Trie.

        Time Complexity: O(L)
        """
        if not word:
            return
        current = self.root
        for ch in word:
            if ch not in current.children:
                current.children[ch] = TrieNode()
            current = current.children[ch]
        current.is_end_of_word = True

    def search(self, word: str) -> bool:
        """Searches for an exact word match in the prefix tree.

        Time Complexity: O(L)
        """
        if not word:
            return False
        node = self._get_node_path(word)
        return node is not None and node.is_end_of_word

    def starts_with(self, prefix: str) -> bool:
        """Verifies whether a prefix exists in the Trie.

        Time Complexity: O(L)
        """
        if not prefix:
            return False
        return self._get_node_path(prefix) is not None

    def _get_node_path(self, target: str) -> TrieNode | None:
        current = self.root
        for ch in target:
            if ch not in current.children:
                return None
            current = current.children[ch]
        return current


class AhoCorasickNode:
    def __init__(self) -> None:
        self.children: dict[str, AhoCorasickNode] = {}
        self.fail: AhoCorasickNode | None = None
        self.output: list[str] = []


class AhoCorasick:
    def __init__(self) -> None:
        self.root = AhoCorasickNode()

    def insert(self, word: str) -> None:
        """Inserts a pattern into the Trie."""
        if not word:
            return
        current = self.root
        for ch in word:
            if ch not in current.children:
                current.children[ch] = AhoCorasickNode()
            current = current.children[ch]
        current.output.append(word)

    def build_automaton(self) -> None:
        """Constructs failure links using Breadth-First Search (BFS)."""
        from collections import deque

        queue: deque[AhoCorasickNode] = deque()
        for child in self.root.children.values():
            child.fail = self.root
            queue.append(child)

        while queue:
            current = queue.popleft()
            for ch, child_node in current.children.items():
                fail_state = current.fail
                while fail_state is not None and ch not in fail_state.children:
                    fail_state = fail_state.fail

                child_node.fail = fail_state.children[ch] if fail_state else self.root
                child_node.output.extend(child_node.fail.output)
                queue.append(child_node)

    def search_text(self, text: str) -> dict[str, list[int]]:
        """Scans streaming text once and returns start indices per matched pattern."""
        results: dict[str, list[int]] = {}
        current = self.root

        for idx, ch in enumerate(text):
            while current is not None and ch not in current.children:
                current = current.fail

            current = current.children[ch] if current else self.root
            for pattern in current.output:
                start_index = idx - len(pattern) + 1
                if pattern not in results:
                    results[pattern] = []
                results[pattern].append(start_index)

        return results


def construct_suffix_array(s: str) -> list[int]:
    """Generates the suffix array for a given string.

    Time Complexity: O(N^2 log N) due to slicing comparison in Python
    """
    n = len(s)
    suffixes = sorted([(i, s[i:]) for i in range(n)], key=lambda x: x[1])
    return [suffix[0] for suffix in suffixes]


def build_lcp_array(s: str, sa: list[int]) -> list[int]:
    """Builds the Longest Common Prefix (LCP) array using Kasai's algorithm.

    Time Complexity: O(N)
    """
    n = len(s)
    lcp = [0] * n
    rank = [0] * n
    for i in range(n):
        rank[sa[i]] = i

    h = 0
    for i in range(n):
        if rank[i] > 0:
            j = sa[rank[i] - 1]
            while i + h < n and j + h < n and s[i + h] == s[j + h]:
                h += 1
            lcp[rank[i]] = h
            if h > 0:
                h -= 1
    return lcp


def lsd_radix_sort(arr: list[str], string_length: int) -> None:
    """Performs stable Least Significant Digit (LSD) Radix Sort on equal-length ASCII strings.

    Time Complexity: O(N * L)
    """
    n = len(arr)
    R = 256
    aux = [""] * n

    for d in range(string_length - 1, -1, -1):
        count = [0] * (R + 1)
        for i in range(n):
            count[ord(arr[i][d]) + 1] += 1
        for r in range(R):
            count[r + 1] += count[r]
        for i in range(n):
            aux[count[ord(arr[i][d])]] = arr[i]
            count[ord(arr[i][d])] += 1
        for i in range(n):
            arr[i] = aux[i]


def sort_3way(arr: list[str]) -> None:
    """Sorts strings using 3-way String Quicksort."""

    def _get_char_at(s: str, d: int) -> int:
        return ord(s[d]) if d < len(s) else -1

    def _sort(lo: int, hi: int, d: int) -> None:
        if hi <= lo:
            return

        lt, gt = lo, hi
        v = _get_char_at(arr[lo], d)
        i = lo + 1

        while i <= gt:
            t = _get_char_at(arr[i], d)
            if t < v:
                arr[lt], arr[i] = arr[i], arr[lt]
                lt += 1
                i += 1
            elif t > v:
                arr[i], arr[gt] = arr[gt], arr[i]
                gt -= 1
            else:
                i += 1

        _sort(lo, lt - 1, d)
        if v >= 0:
            _sort(lt, gt, d + 1)
        _sort(gt + 1, hi, d)

    _sort(0, len(arr) - 1, 0)
```

### Trace Table: `kmp_pattern_positions("ABABABA", "ABABA")`

First, preprocessing `"ABABA"` produces `lps = [0, 0, 1, 2, 3]`. Notice how index 4 stores `3` because `"ABA"` is both the longest proper prefix and suffix of `"ABABA"`.

| Step | `t_ptr` (`text[t_ptr]`) | `p_ptr` (`pattern[p_ptr]`) | Comparison | Action |
| --- | --- | --- | --- | --- |
| 1 | `0` (`'A'`) | `0` (`'A'`) | Match | Advance both -> `t=1, p=1` |
| 2 | `1` (`'B'`) | `1` (`'B'`) | Match | Advance both -> `t=2, p=2` |
| 3 | `2` (`'A'`) | `2` (`'A'`) | Match | Advance both -> `t=3, p=3` |
| 4 | `3` (`'B'`) | `3` (`'B'`) | Match | Advance both -> `t=4, p=4` |
| 5 | `4` (`'A'`) | `4` (`'A'`) | Match & Full Hit | Record `0`; fallback `p = lps[4] = 3` (`"ABA"`); `t=5` |
| 6 | `5` (`'B'`) | `3` (`'B'`) | Match | Advance both -> `t=6, p=4` |
| 7 | `6` (`'A'`) | `4` (`'A'`) | Match & Full Hit | Record `2`; fallback `p = lps[4] = 3`; `t=7` (end) |

Final result: `[0, 2]`, catching both overlapping matches in one forward pass.

---

## 🧮 5. Advanced Totients & Chinese Remainder Solvers

> [!NOTE]
> **Python Arbitrary-Precision Integers:** Python's `int` grows dynamically, so multiplying two large numbers will never silently overflow like a 64-bit integer in C#, C++, or Java. The `safe_multiply` helper below is unnecessary in pure Python, but it is included here so you can port the exact same overflow-safe logic directly into fixed-width interview languages. Keeping `% mod` reductions at each step still keeps intermediate integers small and fast in Python.

```python
def get_totient(n: int) -> int:
    """Calculates Euler's Totient function phi(N) using prime factors.

    Time Complexity: O(sqrt(N))
    """
    result = n
    temp = n
    p = 2
    while p * p <= temp:
        if temp % p == 0:
            # Remove all occurrences of prime factor p
            result -= result // p
            while temp % p == 0:
                temp //= p
        p += 1
    if temp > 1:
        result -= result // temp
    return result


def precompute_totients(limit: int) -> list[int]:
    """Pre-calculates Euler's Totients for all values up to limit.

    Time Complexity: O(N log log N)
    """
    phi = list(range(limit + 1))
    for p in range(2, limit + 1):
        if phi[p] == p:
            for m in range(p, limit + 1, p):
                phi[m] -= phi[m] // p
    return phi


def safe_multiply(a: int, b: int, mod: int) -> int:
    """Performs modular multiplication (a * b) % mod preventing fixed-width overflow.

    Time Complexity: O(log b) | Space Complexity: O(1)
    """
    res = 0
    a %= mod
    while b > 0:
        if b & 1 == 1:
            res = (res + a) % mod
        a = (a * 2) % mod
        b >>= 1
    return res


def extended_gcd(a: int, b: int) -> tuple[int, int, int]:
    """Extended Euclidean algorithm returning (gcd, x, y) where a*x + b*y == gcd."""
    if b == 0:
        return a, 1, 0
    g, x1, y1 = extended_gcd(b, a % b)
    x = y1
    y = x1 - (a // b) * y1
    return g, x, y


def mod_inverse_generic(a: int, m: int) -> int:
    """Calculates the modular inverse of a modulo m using Extended Euclidean."""
    g, x, _ = extended_gcd(a, m)
    if g != 1:
        return -1  # Inverse does not exist when gcd(a, m) != 1
    return (x % m + m) % m


def solve_crt(a: list[int], m: list[int]) -> int:
    """Solves a system of congruences modulo pairwise coprime moduli.

    Time Complexity: O(K log M) where K is the number of congruence bases
    """
    total_m = 1
    for base in m:
        total_m *= base

    result = 0
    for val, base in zip(a, m):
        intermediate_m = total_m // base
        inverse = mod_inverse_generic(intermediate_m, base)
        if inverse == -1:
            return -1  # No solution exists when moduli are not coprime

        term = safe_multiply(val, intermediate_m, total_m)
        term = safe_multiply(term, inverse, total_m)
        result = (result + term) % total_m

    return result
```

---

## 🧪 6. Edge-Case Dry Runs

Before wrapping up a live interview, walk through these boundary inputs out loud:

| Function | Edge Case Input | Expected Result | Why It Holds |
| --- | --- | --- | --- |
| `rotate_clockwise_90` | `[]` or `[[]]` | Returns immediately (no-op) | Guard clause checks both outer and inner emptiness |
| `rotate_clockwise_90` | `[[42]]` (`1 x 1`) | `[[42]]` | Transpose inner loop `range(1, 1)` does nothing; reverse is a no-op |
| `spiral_order` | `[]` or `[[]]` | `[]` | Guard clause exits before initializing pointers |
| `spiral_order` | `[[7]]` (`1 x 1`) | `[7]` | Top walk reads `7`, increments `top` to `1`; bottom/left guards skip repeats |
| `submasks_enumeration` | `mask = 0` | `[0]` | `while sub > 0` is skipped, then `0` is appended once |
| `is_power_of_two` | `n = 0` | `False` | `n > 0` blocks `0`, which would otherwise pass `0 & -1 == 0` |
| `brian_kernighan_popcount` | `n = 0` | `0` | Loop condition `n > 0` never executes |
| `integer_to_gray` | `n = 0` | `0` | `0 ^ (0 >> 1) == 0` |
| `generate_primes_up_to` | `limit = -1` / `0` / `1` | `[]` / `[False]` / `[False, False]` | Negative returns empty; indices `0` and `1` are guarded individually |
| `modular_inverse` | `val % prime_mod == 0` | Raises `ValueError` | Multiples of the modulus have no inverse modulo `prime_mod` |

---

## 🎤 7. Interview Talk Track & Common Curveballs

- **30-Second Talk Track:**
  - *Matrix:* "For in-place 90° clockwise rotation, I avoid allocating a second grid by splitting the turn into a diagonal transpose followed by reversing each horizontal row. Both steps are `O(N^2)` time and `O(1)` extra space."
  - *Spiral:* "Rather than maintaining a visited matrix, I keep four shrinking walls—`top`, `bottom`, `left`, `right`—and guard the bottom and left sweeps so a thin final row or column is never read twice."
  - *Bitwise & Number Theory:* "Enumerating submasks with `(sub - 1) & mask` visits only the `2^K` valid subsets instead of scanning every integer. Similarly, starting the Sieve at `p * p` skips multiples already cleared by smaller primes."
  - *Strings:* "KMP keeps the text pointer moving forward by using the LPS table as a smart bookmark on mismatches, guaranteeing `O(N + M)` worst-case time even on repetitive text."
- **Curveball 1 — Counter-Clockwise 90° Rotation:** Swap the order of the two steps! Reverse each horizontal row *first*, then transpose across the main diagonal. (Equivalently, transpose first and reverse each vertical column.)
- **Curveball 2 — Non-Coprime CRT Moduli:** Standard `solve_crt` returns `-1` when two moduli share a factor greater than `1`. To handle general (non-coprime) congruences, merge pairs iteratively using `extended_gcd`: two congruences `x === a1 (mod m1)` and `x === a2 (mod m2)` have a solution if and only if `(a2 - a1) % gcd(m1, m2) == 0`, and the combined modulus becomes `lcm(m1, m2)`.

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
