# 🗄️ Week 14 Extended C# Complete Reference

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
>
> 💡 **Instructor Note:** *This C# (.NET 8/9) guide is a practical code blueprint covering matrix transforms, bitmask tricks, prime sieves, string matching, and modular solvers. Each section pairs plain-English intuition and visual trace tables with clean, commented implementations and an edge-case review.*

---

This guide organizes Week 14's core algorithms the way you actually solve them in a 45-minute interview. Start with the simplest working approach, spot what wastes time or memory, and then move to the optimal pattern.

Every code block uses idiomatic C# with guard clauses and inline comments explaining *why* each step works.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    Q["🎯 Problem Cue"] --> M["🔲 2D Grid<br/>Transpose / Spiral"]
    Q --> B["🔌 Bit Subset<br/>Kernighan / Submask"]
    Q --> P["📐 Primes & Mod<br/>Sieve / ModPow / CRT"]
    Q --> S["🧵 String Match<br/>KMP / Trie / Aho"]

    style Q fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style M fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style B fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style P fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style S fill:#fce4ec,stroke:#c2185b,color:#880e4f
```

---

## 🧮 1. Matrix Rotations, Transpositions & Traversal

Two-dimensional grid problems show up constantly in senior interviews because they test whether you can reason about index coordinates cleanly under pressure. Most candidates can get a working answer by allocating a second grid, but interviewers quickly raise the bar by asking for an in-place solution that avoids extra memory.

The secret to solving these problems without bugs is spotting structural symmetry before writing a single loop. Once you break a 90-degree rotation into a diagonal flip plus a row reversal, or view a spiral traversal as four shrinking walls, the index math becomes predictable and easy to verify on a whiteboard.

### Naive -> Bottleneck -> Optimal (90° Clockwise Rotation)

- **Naive:** Allocate a second `N x N` grid and copy `matrix[r][c]` to `result[c][N - 1 - r]`. This runs in `O(N^2)` time, but uses `O(N^2)` extra memory.
- **Bottleneck:** Copying into a brand-new grid wastes memory when the problem asks you to rotate in place.
- **Optimal:** Flip the matrix across its main diagonal (Transpose), then reverse each row. You only swap pairs in place, keeping extra space at `O(1)`.

> **Intuitive Hook:** Imagine drawing a grid on a **transparent sheet**. Flip it diagonally from top-left to bottom-right so rows become columns. Then flip it horizontally left-to-right. That double flip lands every cell exactly 90 degrees clockwise from where it started.

### Visual Trace: `RotateClockwise90` (3x3 Matrix)

| Step | Action | Row 0 | Row 1 | Row 2 |
| :--- | :--- | :--- | :--- | :--- |
| 0 | Start | `[1, 2, 3]` | `[4, 5, 6]` | `[7, 8, 9]` |
| 1 | Transpose (`j = i + 1` swaps `(0,1)`, `(0,2)`, `(1,2)`) | `[1, 4, 7]` | `[2, 5, 8]` | `[3, 6, 9]` |
| 2 | Reverse each row (`left <-> right`) | `[7, 4, 1]` | `[8, 5, 2]` | `[9, 6, 3]` |

```csharp
using System;
using System.Collections.Generic;

public static class MatrixRotator {
    /// <summary>
    /// Swaps elements symmetrically across the main diagonal in-place.
    /// Time Complexity: O(N^2)
    /// Auxiliary Space: O(1)
    /// </summary>
    public static void Transpose(int[][] matrix) {
        int n = matrix.Length;
        for (int i = 0; i < n; i++) {
            // Start at j = i + 1 so each pair is swapped once, not twice.
            for (int j = i + 1; j < n; j++) {
                int temp = matrix[i][j];
                matrix[i][j] = matrix[j][i];
                matrix[j][i] = temp;
            }
        }
    }

    /// <summary>
    /// Rotates an N x N 2D grid clockwise 90 degrees in-place.
    /// Time Complexity: O(N^2)
    /// Auxiliary Space: O(1)
    /// </summary>
    public static void RotateClockwise90(int[][] matrix) {
        if (matrix == null || matrix.Length <= 1) return;

        // Step 1: Reflect across the top-left to bottom-right diagonal.
        Transpose(matrix);

        // Step 2: Reverse each row horizontally to finish the 90-degree turn.
        int n = matrix.Length;
        for (int i = 0; i < n; i++) {
            int left = 0;
            int right = n - 1;
            while (left < right) {
                int temp = matrix[i][left];
                matrix[i][left] = matrix[i][right];
                matrix[i][right] = temp;
                left++;
                right--;
            }
        }
    }
}
```

### Naive -> Bottleneck -> Optimal (Spiral Order Walk)

- **Naive:** Walk forward using a direction array and turn whenever you hit a boundary or a cell marked in a `visited[R][C]` boolean grid. Time is `O(R * C)`, but extra space is `O(R * C)`.
- **Bottleneck:** Tracking every visited cell individually is unnecessary because the unvisited region is always a clean rectangle.
- **Optimal:** Track four shrinking walls (`top`, `bottom`, `left`, `right`). Peel one outer edge at a time and tighten the corresponding wall. Extra space drops to `O(1)`.

> **Intuitive Hook:** Picture **peeling layers off an onion**. Walk along the top skin, down the right side, back across the bottom, and up the left side. After each pass, that wall is gone forever.

```csharp
public static class SpiralWalker {
    /// <summary>
    /// Performs a layered outer-to-inner boundary walk of a rectangular matrix.
    /// Time Complexity: O(R * C)
    /// Auxiliary Space: O(1) (excluding the returned list of size R * C)
    /// </summary>
    public static IList<int> SpiralOrder(int[][] matrix) {
        var result = new List<int>();
        if (matrix == null || matrix.Length == 0 || matrix[0].Length == 0) {
            return result;
        }

        int top = 0;
        int bottom = matrix.Length - 1;
        int left = 0;
        int right = matrix[0].Length - 1;

        while (top <= bottom && left <= right) {
            // 1. Walk Left -> Right along the current top wall.
            for (int col = left; col <= right; col++) {
                result.Add(matrix[top][col]);
            }
            top++;

            // 2. Walk Top -> Bottom along the current right wall.
            for (int row = top; row <= bottom; row++) {
                result.Add(matrix[row][right]);
            }
            right--;

            // 3. Re-check top <= bottom so a single remaining row is not read twice.
            if (top <= bottom) {
                for (int col = right; col >= left; col--) {
                    result.Add(matrix[bottom][col]);
                }
                bottom--;
            }

            // 4. Re-check left <= right so a single remaining column is not read twice.
            if (left <= right) {
                for (int row = bottom; row >= top; row--) {
                    result.Add(matrix[row][left]);
                }
                left++;
            }
        }
        return result;
    }
}
```

---

## 🔌 2. Bitwise Utilities & State Operations

Bitwise techniques are easiest to appreciate when you stop treating an integer as a number and start treating it as a compact row of on/off switches. Whenever a problem asks you to track small subsets, validate powers of two, or compress boolean states into a single key, bit operations replace slow loops and heavy hash sets with single-cycle CPU instructions.

In interviews, the main pitfall is writing bitwise tricks from memory without knowing why they work. Focus on the physical behavior of subtracting `1` from a binary number, because that single insight unlocks power-of-two checks, Kernighan bit counting, and direct submask enumeration all at once.

### Naive -> Bottleneck -> Optimal

- **Counting Set Bits (`PopCount`):**
  - *Naive:* Check every bit position from `0` to `63` with shifts. Always takes 64 steps, even if only 1 bit is set.
  - *Optimal:* Repeat `n &= (n - 1)` to erase only the lowest set `1` bit each step. Runtime is `O(Set Bits)`.
- **Submask Enumeration (`EnumerateSubmasks`):**
  - *Naive:* Loop over every integer from `mask` down to `0` and check `(x & mask) == x`. This wastes time checking up to `2^N` irrelevant integers.
  - *Bottleneck:* Most integers in `[0 ... mask]` turn on bits that were `0` in `mask`.
  - *Optimal:* Use `sub = (sub - 1) & mask`. It jumps directly to the next valid subset in `O(2^K)` time, where `K` is the number of `1` bits in `mask`.

> **Intuitive Hook:** Think of `sub = (sub - 1) & mask` like an **odometer whose broken switches are taped off**. Subtracting `1` flips the rightmost lit switch off and turns on lower switches. Masking with `& mask` instantly snaps any taped-off switches back to `0`.

### Visual Trace: `EnumerateSubmasks(0b1011)`

Here `mask = 0b1011` (decimal `11`, `K = 3` active bits), so there are exactly `2^3 = 8` submasks:

| Step | `sub` (Binary) | `sub` (Decimal) | `sub - 1` (Binary) | `(sub - 1) & 0b1011` |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `1011` | 11 | `1010` | `1010` |
| 2 | `1010` | 10 | `1001` | `1001` |
| 3 | `1001` | 9 | `1000` | `1000` |
| 4 | `1000` | 8 | `0111` | `0011` |
| 5 | `0011` | 3 | `0010` | `0010` |
| 6 | `0010` | 2 | `0001` | `0001` |
| 7 | `0001` | 1 | `0000` | `0000` (loop stops) |
| 8 | `0000` | 0 | — | Appended after loop |

```csharp
public static class BitwiseEngine {
    /// <summary>
    /// Checks in O(1) time whether n is a positive power of 2.
    /// A power of 2 has exactly one set bit, so n & (n - 1) clears it to 0.
    /// </summary>
    public static bool IsPowerOfTwo(long n) {
        return n > 0 && (n & (n - 1)) == 0;
    }

    /// <summary>
    /// Brian Kernighan popcount. Clears the lowest set bit on each iteration.
    /// Time Complexity: O(Set Bits)
    /// Auxiliary Space: O(1)
    /// </summary>
    public static int PopCount(long n) {
        if (n <= 0) return 0; // Guard against zero and negative signed values.
        int count = 0;
        while (n > 0) {
            n &= (n - 1);
            count++;
        }
        return count;
    }

    /// <summary>
    /// Enumerates all submasks of a non-negative bitmask in descending order.
    /// Time Complexity: O(2^K) where K is the number of active bits in mask.
    /// Output Space: O(2^K)
    /// </summary>
    public static List<int> EnumerateSubmasks(int mask) {
        var submasks = new List<int>();
        if (mask < 0) return submasks; // Negative masks have no finite submask sequence.

        int sub = mask;
        while (sub > 0) {
            submasks.Add(sub);
            // Subtract 1 to advance, then mask to drop any bits outside mask.
            sub = (sub - 1) & mask;
        }
        submasks.Add(0); // Include the empty subset boundary.
        return submasks;
    }

    /// <summary>
    /// Converts integer n to its Gray code, where adjacent values differ by 1 bit.
    /// Time Complexity: O(1)
    /// </summary>
    public static long IntegerToGray(long n) {
        return n ^ (n >> 1);
    }
}
```

---

## 📐 3. Sieve of Eratosthenes & Modular Mathematics

Number theory questions often look intimidating at first, yet interviews usually rely on just a handful of reusable building blocks. When constraints push `limit` or exponents up to `10^6` or `10^9`, checking divisors one by one or multiplying in a plain loop runs out of time almost immediately.

Instead of fighting huge numbers directly, lean on two habits: precompute shared answers once with a sieve, and fold large calculations down with binary exponentiation and modular arithmetic. Adding simple overflow guards and normalization checks early keeps your C# code reliable when inputs sit right at 64-bit boundaries.

### Naive -> Bottleneck -> Optimal

- **Generating Primes:**
  - *Naive:* Test every number from `2` to `limit` by trial division up to `sqrt(x)`. That takes `O(N * sqrt(N))` time.
  - *Bottleneck:* You repeatedly check the same small prime divisors against thousands of composite numbers.
  - *Optimal:* Use the Sieve of Eratosthenes. When `p` is prime, mark multiples starting from `p * p` because smaller multiples like `2p` or `3p` were already crossed off by earlier primes. Time drops to `O(N log log N)`.
- **Modular Exponentiation (`ModPow`):**
  - *Naive:* Multiply `b` by itself `e` times. For `e = 10^9`, that times out immediately.
  - *Optimal:* Square the base and halve the exponent each step (binary exponentiation). That runs in `O(log e)` time.

> **Intuitive Hook:** The Sieve works like **crossing off dates on a wall calendar**. Once you mark every 2nd day and every 3rd day, any multiple of `5` smaller than `25` (`10`, `15`, `20`) already has an `X` on it. So `5` can safely start crossing off at `25`.

```csharp
public static class ClassicalPrimes {
    /// <summary>
    /// Standard Sieve of Eratosthenes returning primality flags for [0 ... limit].
    /// Time Complexity: O(N log log N)
    /// Space Complexity: O(N)
    /// </summary>
    public static bool[] GeneratePrimesUpTo(int limit) {
        if (limit < 0) return Array.Empty<bool>();
        bool[] isPrime = new bool[limit + 1];
        Array.Fill(isPrime, true);

        // 0 and 1 are not prime by definition.
        isPrime[0] = false;
        if (limit >= 1) isPrime[1] = false;

        // Use p <= limit / p instead of p * p <= limit to prevent int overflow.
        for (int p = 2; p <= limit / p; p++) {
            if (isPrime[p]) {
                // Multiples smaller than p * p were already marked by smaller primes.
                for (int m = p * p; m <= limit; m += p) {
                    isPrime[m] = false;
                }
            }
        }
        return isPrime;
    }
}

public static class ModularAlgebra {
    /// <summary>
    /// Iterative Euclidean algorithm for Greatest Common Divisor.
    /// Time Complexity: O(log(min(a, b)))
    /// </summary>
    public static long Gcd(long a, long b) {
        a = Math.Abs(a);
        b = Math.Abs(b);
        while (b > 0) {
            long temp = b;
            b = a % b;
            a = temp;
        }
        return a;
    }

    /// <summary>
    /// Fast binary modular exponentiation calculating (b^e) % m.
    /// Note: For m > 3 * 10^9, replace raw multiplication with 128-bit or SafeMultiply.
    /// Time Complexity: O(log e)
    /// </summary>
    public static long ModPow(long b, long e, long m) {
        if (m <= 0) throw new ArgumentOutOfRangeException(nameof(m), "Modulus must be positive.");
        if (m == 1) return 0; // Every integer modulo 1 is 0.

        long res = 1;
        b = ((b % m) + m) % m; // Normalize negative bases into [0, m - 1].
        while (e > 0) {
            if ((e & 1) == 1) {
                res = (res * b) % m;
            }
            b = (b * b) % m;
            e >>= 1;
        }
        return res;
    }

    /// <summary>
    /// Finds the multiplicative inverse of val modulo primeMod using Fermat's Little Theorem.
    /// Time Complexity: O(log primeMod)
    /// </summary>
    public static long ModularInverse(long val, long primeMod) {
        if (primeMod <= 1) {
            throw new ArgumentOutOfRangeException(nameof(primeMod), "Prime modulus must be at least 2.");
        }
        if (val % primeMod == 0) {
            throw new ArgumentException("No inverse exists because val is divisible by primeMod.");
        }
        // Fermat's Little Theorem: val^(P - 2) ≡ val^-1 (mod P) when P is prime.
        return ModPow(val, primeMod - 2, primeMod);
    }
}
```

---

## 🧵 4. KMP String Matcher & Preprocessed String Structures

Brute-force string search feels natural because it mimics how our eyes scan a page, sliding the pattern forward one character at a time. The trouble starts with repetitive inputs, where resetting the cursor after every partial match forces you to re-read the same text over and over again.

Linear-time string algorithms solve this by preprocessing what you already know about the pattern or dictionary before scanning the text. Once you understand how KMP reuses partial matches through its fallback table, the same mental model carries straight into prefix trees, multi-pattern automata, suffix arrays, and non-comparison string sorting.

### Naive -> Bottleneck -> Optimal (KMP)

- **Naive:** Align the pattern at index `0`, compare left to right, and on a mismatch reset the pattern to `0` and slide forward by `1`. Worst case is `O(N * M)` (for example, searching `"AAAAB"` inside `"AAAAAAAAAA"`).
- **Bottleneck:** On a mismatch, the naive loop throws away everything it just matched and re-reads the text backwards.
- **Optimal:** Precompute an **LPS** (Longest Proper Prefix that is also a Suffix) fallback table in `O(M)`. On a mismatch, keep the text pointer moving forward and slide the pattern pointer to `lps[pPtr - 1]`. Total time is `O(N + M)` with `O(M)` extra space.

> **Intuitive Hook:** The LPS table acts like **smart bookmarks** in a pattern. When a character mismatches after a partial match, your bookmark tells you how many leading characters are *already* sitting behind your cursor so you never re-read the text.

### Visual Trace: `BuildLpsTable("ABABCABAB")`

| `i` | `pattern[i]` | Prefix `pattern[0..i]` | Previous `len` | Match? | Updated `lps[i]` | Reason |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 0 | `A` | `A` | 0 | — | 0 | Single character has no proper prefix. |
| 1 | `B` | `AB` | 0 | No | 0 | `B != A`, no fallback. |
| 2 | `A` | `ABA` | 0 | Yes | 1 | `A == A` extends prefix match to 1. |
| 3 | `B` | `ABAB` | 1 | Yes | 2 | `B == B` extends prefix match to 2 (`"AB"`). |
| 4 | `C` | `ABABC` | 2 | No -> fallback 0 | 0 | `C != A`, falls back to `lps[1] = 0`. |
| 5 | `A` | `ABABCA` | 0 | Yes | 1 | `A == A`. |
| 6 | `B` | `ABABCAB` | 1 | Yes | 2 | `B == B`. |
| 7 | `A` | `ABABCABA` | 2 | Yes | 3 | `A == A`. |
| 8 | `B` | `ABABCABAB` | 3 | Yes | 4 | `B == B` matches prefix `"ABAB"`. |

When you need to search beyond a single pattern, each of the remaining preprocessed structures in this section targets a specific interview bottleneck:
- **Use `Trie` when you need fast prefix lookups:** A prefix tree stores words character by character so you can insert, check exact matches, and power autocomplete queries in `O(L)` time over a dynamic dictionary.
- **Use `AhoCorasick` when you scan for many patterns at once:** By adding KMP-style failure links onto a Trie, this automaton locates every matching keyword in a single pass over the input text instead of re-scanning once per pattern.
- **Use `SuffixArrayEngine` when you need arbitrary substring queries:** Sorting suffixes alongside the Longest Common Prefix (LCP) array lets you index substrings and detect repeated segments efficiently. Note that the simple sorting baseline below runs in `O(N^2 log N)` for readability, so you should upgrade to prefix doubling for `O(N log N)` on large inputs.
- **Use `RadixSorter` when comparison sorting is too slow:** Non-comparison string sorting processes characters directly, with `LsdRadixSort` handling fixed-length ASCII keys in linear time and `Sort3Way` handling variable-length strings cleanly without wasting work on shared prefixes.

```csharp
public static class KmpEngine {
    /// <summary>
    /// KMP pattern search returning all 0-based starting indexes.
    /// Time Complexity: O(N + M)
    /// Auxiliary Space: O(M) for the LPS table
    /// </summary>
    public static List<int> Search(string text, string pattern) {
        var matchIndexes = new List<int>();
        if (string.IsNullOrEmpty(text) || string.IsNullOrEmpty(pattern)) {
            return matchIndexes;
        }

        int[] lps = BuildLpsTable(pattern);
        int tPtr = 0; // Text pointer never moves backward.
        int pPtr = 0; // Pattern pointer falls back using lps.

        while (tPtr < text.Length) {
            if (text[tPtr] == pattern[pPtr]) {
                tPtr++;
                pPtr++;

                if (pPtr == pattern.Length) {
                    matchIndexes.Add(tPtr - pPtr);
                    // Overlap-safe reset so matches like "ABA" in "ABABA" are both found.
                    pPtr = lps[pPtr - 1];
                }
            } else {
                if (pPtr > 0) {
                    pPtr = lps[pPtr - 1];
                } else {
                    tPtr++;
                }
            }
        }
        return matchIndexes;
    }

    /// <summary>
    /// Builds the Longest Proper Prefix-Suffix (LPS) fallback table.
    /// Time Complexity: O(M)
    /// Space Complexity: O(M)
    /// </summary>
    private static int[] BuildLpsTable(string pattern) {
        int[] lps = new int[pattern.Length];
        int len = 0; // Length of the previous longest prefix-suffix match.
        int i = 1;
        lps[0] = 0;

        while (i < pattern.Length) {
            if (pattern[i] == pattern[len]) {
                len++;
                lps[i] = len;
                i++;
            } else {
                if (len > 0) {
                    // Shrink candidate prefix length without advancing i.
                    len = lps[len - 1];
                } else {
                    lps[i] = 0;
                    i++;
                }
            }
        }
        return lps;
    }
}

public class TrieNode {
    public Dictionary<char, TrieNode> Children { get; } = new();
    public bool IsEndOfWord { get; set; }
}

public class Trie {
    private readonly TrieNode _root = new();

    /// <summary>
    /// Inserts a word character by character into the prefix tree.
    /// Time Complexity: O(L)
    /// </summary>
    public void Insert(string word) {
        if (word == null) return;
        var current = _root;
        foreach (char ch in word) {
            if (!current.Children.ContainsKey(ch)) {
                current.Children[ch] = new TrieNode();
            }
            current = current.Children[ch];
        }
        current.IsEndOfWord = true;
    }

    /// <summary>
    /// Returns true only if the exact word was inserted.
    /// Time Complexity: O(L)
    /// </summary>
    public bool Search(string word) {
        if (word == null) return false;
        var node = GetNodePath(word);
        return node != null && node.IsEndOfWord;
    }

    /// <summary>
    /// Returns true if any inserted word starts with the given prefix.
    /// Time Complexity: O(L)
    /// </summary>
    public bool StartsWith(string prefix) {
        if (prefix == null) return false;
        return GetNodePath(prefix) != null;
    }

    private TrieNode GetNodePath(string target) {
        var current = _root;
        foreach (char ch in target) {
            if (!current.Children.TryGetValue(ch, out var nextNode)) {
                return null;
            }
            current = nextNode;
        }
        return current;
    }
}

public class AhoCorasickNode {
    public Dictionary<char, AhoCorasickNode> Children { get; } = new();
    public AhoCorasickNode Fail { get; set; }
    public List<string> Output { get; } = new();
}

public class AhoCorasick {
    private readonly AhoCorasickNode _root = new();

    public void Insert(string word) {
        if (string.IsNullOrEmpty(word)) return;
        var current = _root;
        foreach (char ch in word) {
            if (!current.Children.ContainsKey(ch)) {
                current.Children[ch] = new AhoCorasickNode();
            }
            current = current.Children[ch];
        }
        current.Output.Add(word);
    }

    /// <summary>
    /// Uses BFS to wire failure links so mismatches jump to the longest matching suffix.
    /// </summary>
    public void BuildAutomaton() {
        var queue = new Queue<AhoCorasickNode>();
        foreach (var child in _root.Children.Values) {
            child.Fail = _root;
            queue.Enqueue(child);
        }

        while (queue.Count > 0) {
            var current = queue.Dequeue();
            foreach (var kvp in current.Children) {
                char ch = kvp.Key;
                var childNode = kvp.Value;
                var failState = current.Fail;

                while (failState != null && !failState.Children.ContainsKey(ch)) {
                    failState = failState.Fail;
                }

                childNode.Fail = failState != null ? failState.Children[ch] : _root;
                // Inherit outputs so shorter suffix words are also reported.
                childNode.Output.AddRange(childNode.Fail.Output);
                queue.Enqueue(childNode);
            }
        }
    }

    public Dictionary<string, List<int>> SearchText(string text) {
        var results = new Dictionary<string, List<int>>();
        if (string.IsNullOrEmpty(text)) return results;
        var current = _root;

        for (int i = 0; i < text.Length; i++) {
            char ch = text[i];
            while (current != null && !current.Children.ContainsKey(ch)) {
                current = current.Fail;
            }

            current = current != null ? current.Children[ch] : _root;
            foreach (var word in current.Output) {
                int startIndex = i - word.Length + 1;
                if (!results.ContainsKey(word)) {
                    results[word] = new List<int>();
                }
                results[word].Add(startIndex);
            }
        }
        return results;
    }
}

public static class SuffixArrayEngine {
    /// <summary>
    /// Builds a suffix array by sorting suffixes lexicographically (clean baseline).
    /// </summary>
    public static int[] ConstructSuffixArray(string s) {
        int n = s.Length;
        var suffixes = new List<(int index, string value)>(n);
        for (int i = 0; i < n; i++) {
            suffixes.Add((i, s.Substring(i)));
        }
        suffixes.Sort((a, b) => string.Compare(a.value, b.value, StringComparison.Ordinal));

        int[] sa = new int[n];
        for (int i = 0; i < n; i++) {
            sa[i] = suffixes[i].index;
        }
        return sa;
    }

    /// <summary>
    /// Kasai's algorithm computing the Longest Common Prefix (LCP) array in O(N).
    /// </summary>
    public static int[] BuildLcpArray(string s, int[] sa) {
        int n = s.Length;
        int[] lcp = new int[n];
        int[] rank = new int[n];
        for (int i = 0; i < n; i++) {
            rank[sa[i]] = i;
        }

        int h = 0;
        for (int i = 0; i < n; i++) {
            if (rank[i] > 0) {
                int j = sa[rank[i] - 1];
                while (i + h < n && j + h < n && s[i + h] == s[j + h]) {
                    h++;
                }
                lcp[rank[i]] = h;
                // Moving forward by 1 character drops the shared prefix by at most 1.
                if (h > 0) h--;
            }
        }
        return lcp;
    }
}

public static class RadixSorter {
    /// <summary>
    /// LSD radix sort for fixed-length ASCII strings (extended radix R = 256).
    /// Time Complexity: O(N * W) where W is stringLength.
    /// </summary>
    public static void LsdRadixSort(string[] arr, int stringLength) {
        int n = arr.Length;
        int R = 256;
        string[] aux = new string[n];

        for (int d = stringLength - 1; d >= 0; d--) {
            int[] count = new int[R + 1];
            for (int i = 0; i < n; i++) {
                count[arr[i][d] + 1]++;
            }
            for (int r = 0; r < R; r++) {
                count[r + 1] += count[r];
            }
            for (int i = 0; i < n; i++) {
                aux[count[arr[i][d]]++] = arr[i];
            }
            Array.Copy(aux, arr, n);
        }
    }

    /// <summary>
    /// 3-way string quicksort handling variable-length strings efficiently.
    /// </summary>
    public static void Sort3Way(string[] arr) {
        Sort3Way(arr, 0, arr.Length - 1, 0);
    }

    private static void Sort3Way(string[] arr, int lo, int hi, int d) {
        if (hi <= lo) return;

        int lt = lo;
        int gt = hi;
        int v = GetCharAt(arr[lo], d);
        int i = lo + 1;

        while (i <= gt) {
            int t = GetCharAt(arr[i], d);
            if (t < v) Swap(arr, lt++, i++);
            else if (t > v) Swap(arr, i, gt--);
            else i++;
        }

        Sort3Way(arr, lo, lt - 1, d);
        if (v >= 0) Sort3Way(arr, lt, gt, d + 1);
        Sort3Way(arr, gt + 1, hi, d);
    }

    private static int GetCharAt(string s, int d) {
        return d < s.Length ? s[d] : -1;
    }

    private static void Swap(string[] arr, int i, int j) {
        string temp = arr[i];
        arr[i] = arr[j];
        arr[j] = temp;
    }
}
```

---

## 🧮 5. Advanced Totients & Chinese Remainder Solvers

Euler's totient and the Chinese Remainder Theorem show up less often than arrays or strings, but when they do appear they reward candidates who can combine modular constraints cleanly. Both tools turn brute-force counting or search loops into concise formulas grounded in prime factors and greatest common divisors.

Because intermediate products grow quickly in modular reconstruction, overflow safety is the detail that separates a production-ready C# solution from a fragile prototype. Wrapping multiplications in `SafeMultiply` and checking coprimality explicitly ensures your solver fails loudly or stays accurate rather than silently wrapping around 64-bit `long`.

### Naive -> Bottleneck -> Optimal

- **Euler's Totient (`phi(N)`):**
  - *Naive:* Loop `i` from `1` to `N` and count how many satisfy `Gcd(i, N) == 1`. Time is `O(N log N)`.
  - *Optimal:* Factor `N` in `O(sqrt(N))` and subtract `result / p` once per distinct prime factor `p`. If you need values for all `1 ... limit`, sieve them together in `O(N log log N)`.
- **Chinese Remainder Theorem (`CrtSolver`):**
  - *Naive:* Test `x = 0, 1, 2, ...` until `x % m[i] == a[i]` for every equation. That explodes exponentially as moduli grow.
  - *Optimal:* Construct the unique solution modulo `M = product(m[i])` using `ExtendedGcd` to compute modular inverses. Wrap modular products in `SafeMultiply` so large intermediate products do not silently overflow 64-bit `long`.

```csharp
public static class TotientEngine {
    /// <summary>
    /// Calculates Euler's Totient function phi(N) using distinct prime factors.
    /// Time Complexity: O(sqrt(N))
    /// </summary>
    public static long GetTotient(long n) {
        if (n <= 0) return 0; // phi(n) is defined for positive integers.
        long result = n;
        long temp = n;

        for (long p = 2; p <= temp / p; p++) {
            if (temp % p == 0) {
                result -= result / p;
                while (temp % p == 0) {
                    temp /= p;
                }
            }
        }
        // Any remainder > 1 is a single prime factor larger than sqrt(N).
        if (temp > 1) {
            result -= result / temp;
        }
        return result;
    }

    /// <summary>
    /// Pre-calculates Euler's Totients for all values in [0 ... limit].
    /// Time Complexity: O(N log log N)
    /// Space Complexity: O(N)
    /// </summary>
    public static int[] PrecomputeTotients(int limit) {
        if (limit < 0) return Array.Empty<int>();
        int[] phi = new int[limit + 1];
        for (int i = 0; i <= limit; i++) phi[i] = i;

        for (int p = 2; p <= limit; p++) {
            // phi[p] == p means no smaller prime divided p, so p is prime.
            if (phi[p] == p) {
                for (int m = p; m <= limit; m += p) {
                    phi[m] -= phi[m] / p;
                }
            }
        }
        return phi;
    }
}

public static class CrtSolver {
    /// <summary>
    /// Performs overflow-safe modular multiplication calculating (a * b) % mod.
    /// Uses binary addition-doubling (Russian peasant method) in O(log b) time.
    /// Assumes mod > 0 and mod <= long.MaxValue / 2 (use Int128 for larger moduli).
    /// </summary>
    public static long SafeMultiply(long a, long b, long mod) {
        long res = 0;
        a = ((a % mod) + mod) % mod;
        while (b > 0) {
            if ((b & 1) == 1) {
                res = (res + a) % mod;
            }
            a = (a * 2) % mod;
            b >>= 1;
        }
        return res;
    }

    private static long ExtendedGcd(long a, long b, out long x, out long y) {
        if (b == 0) {
            x = 1;
            y = 0;
            return a;
        }
        long g = ExtendedGcd(b, a % b, out long x1, out long y1);
        x = y1;
        y = x1 - (a / b) * y1;
        return g;
    }

    private static long ModInverse(long a, long m) {
        long g = ExtendedGcd(a, m, out long x, out long y);
        if (g != 1) return -1; // Non-coprime base: inverse does not exist.
        return (x % m + m) % m;
    }

    /// <summary>
    /// Solves x ≡ a[i] (mod m[i]) for pairwise coprime positive moduli.
    /// Returns -1 if any pair of moduli is not coprime.
    /// Time Complexity: O(K log M) where K is the number of congruences.
    /// </summary>
    public static long Solve(long[] a, long[] m) {
        if (a == null || m == null || a.Length == 0 || a.Length != m.Length) {
            throw new ArgumentException("Remainder and modulus arrays must be non-empty and equal length.");
        }

        long totalM = 1;
        for (int i = 0; i < m.Length; i++) {
            totalM = checked(totalM * m[i]);
        }

        long result = 0;
        for (int i = 0; i < a.Length; i++) {
            long intermediateM = totalM / m[i];
            long inverse = ModInverse(intermediateM, m[i]);
            if (inverse == -1) return -1; // Non-coprime moduli require Generalized CRT.

            long term = SafeMultiply(a[i], intermediateM, totalM);
            term = SafeMultiply(term, inverse, totalM);
            result = (result + term) % totalM;
        }
        return result;
    }
}
```

---

## 🧪 6. Edge-Case Dry-Run Table & Quick Verification

Even a strong algorithm can fail an interview if you overlook a degenerate input like an empty grid, a zero mask, or a non-coprime modulus. Before declaring your implementation done, walk through the boundary cases in the table below and confirm that each guard behaves intentionally.

| Edge Case | Method | Expected Behavior | Why It Matters |
| :--- | :--- | :--- | :--- |
| `1x1` matrix (`[[7]]`) | `RotateClockwise90` | Returns `[[7]]` immediately | Early guard `Length <= 1` skips unnecessary loops. |
| Rectangular `1xN` or `Nx1` | `SpiralOrder` | Visits each element exactly once | Post-increment guards (`top <= bottom`, `left <= right`) stop duplicate reverse passes. |
| `mask = 0` | `EnumerateSubmasks(0)` | Returns `[0]` | Loop skips cleanly and appends the empty subset `0`. |
| `n <= 0` | `IsPowerOfTwo`, `PopCount`, `GetTotient` | Returns `false`, `0`, `0` | Prevents infinite loops or false positives on signed `long` values. |
| `limit < 2` (`0` or `1`) | `GeneratePrimesUpTo` | `[false]` or `[false, false]` | `0` and `1` are never prime; avoids `IndexOutOfRangeException`. |
| `primeMod = 1` | `ModPow` / `ModularInverse` | `ModPow` returns `0`; `ModularInverse` throws | Modulo `1` collapses all values to `0`, so no inverse exists. |
| Non-coprime moduli (e.g., `m = [4, 6]`) | `CrtSolver.Solve` | Returns `-1` | `ExtendedGcd` returns `g = 2 != 1`, flagging that standard CRT cannot invert `intermediateM`. |

---

## 🎤 7. Interview Talk Track & Curveball Q&A

In a live 45-minute interview, clear narration matters almost as much as clean code because it lets the interviewer follow your reasoning and step in if you drift. Use the concise talk track below to frame your trade-offs, and keep the curveball answers ready for common follow-up probes.

**3-Sentence Verbal Talk Track:**
1. "My brute-force baseline works, but it spends extra memory or re-scans work we already computed."
2. "By leaning on structure—diagonal reflection for matrices, bitmask intersection for subsets, LPS bookmarks for strings, or Euclidean inverses for modular math—we cut wasted passes cleanly."
3. "Before coding, I will guard the tight boundaries (`1x1`, `1xN`, `mask = 0`, `n <= 0`, `m == 1`, and integer overflow) and trace one small example."

**Common Curveball Questions:**
- **Q: How do you rotate 90 degrees *counter-clockwise* in place?**
  - *A:* Transpose first, then reverse each **column** (or reverse each row first, then transpose). Same `O(N^2)` time and `O(1)` space.
- **Q: What if the CRT moduli are *not* pairwise coprime?**
  - *A:* Switch to **Generalized CRT**. Merge two congruences at a time using `ExtendedGcd(m1, m2)`. A solution exists only if `(a2 - a1) % g == 0`, and the merged modulus becomes `lcm(m1, m2)`.
- **Q: How do you prevent 64-bit overflow in `ModPow` and `CrtSolver`?**
  - *A:* In .NET 7+, use `Int128` for intermediate products (`(long)((Int128)a * b % mod)`), or fall back to `SafeMultiply` (for `mod <= long.MaxValue / 2`) or `BigInteger` when moduli exceed 64 bits.

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
