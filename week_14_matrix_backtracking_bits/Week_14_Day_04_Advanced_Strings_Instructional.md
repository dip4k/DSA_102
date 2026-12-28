# 📘 WEEK 14 DAY 4: ADVANCED STRINGS & PATTERN MATCHING — THE SENIOR PLAYBOOK

> 🧭 **Navigation:** [← Previous Day](Week_14_Day_03_Number_Theory_Basics_Instructional.md) • [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [Next Day: Advanced Number Theory →](Week_14_Day_05_Advanced_Number_Theory_Instructional.md)
> 
> 💡 **Instructor Note:** *String searching underpins grep, compiler lexers, DNA sequencing, and search engine query autocomplete. In senior FAANG loops, interviewers use Knuth-Morris-Pratt (KMP) and Tries to evaluate whether you understand finite state automata, linear non-backtracking scans, and prefix tree memory layouts.*

---

## 🎯 LEARNING OBJECTIVES

*By the end of this module, you will be able to:*

- 🎬 **Deconstruct** the Broken Rewind Button metaphor to explain why KMP guarantees an `O(N)` linear text scan without ever rewinding the text pointer.
- 📐 **Construct** the Longest Prefix Suffix (LPS) failure table for any pattern using inductive self-matching.
- ⚡ **Implement** KMP String Search (LC 28) in modern C# (.NET 8/9 `ReadOnlySpan<char>`) and Python (3.11+).
- 🌲 **Build** a production Prefix Trie (LC 208) supporting `Insert`, `Search`, and `StartsWith` in `O(L)` time with clean bounds validation.
- 🧭 **Recognize** pattern triggers to choose cleanly between KMP, Prefix Tries, Rolling Hash (Rabin-Karp), and Sliding Window on unseen interview problems, and know when production systems scale to Aho-Corasick or Suffix Arrays with Kasai's LCP array.
- 🛑 **Avoid** the 4 fatal rookie traps: rewinding the text pointer on mismatch, resetting the LPS `len` pointer to `0` instead of `lps[len - 1]`, confusing `StartsWith` with exact word matches in Tries, and quadratic string slicing.
- 🎙️ **Deliver** a crisp, structured 45-minute verbal talk track and trace concrete edge cases before and after coding KMP or Trie in a FAANG interview.

---

## 🎬 PILLAR 1: THE 60-SECOND HOOK & EVERYDAY ANALOGIES

### Analogy 1: The Tape Recorder with a Broken Rewind Button (KMP)

Imagine you are listening to an audio cassette tape with a speech that lasts 2 hours. You are searching for the key phrase `"PRESIDENT"`.

- **The Naive Searcher (`O(N * M)` Catastrophe):**
  - You play the tape until you hear `"PRESIDEN"`.
  - The next letter is `'X'` — a mismatch!
  - What does the naive searcher do? **They rewind the tape all the way back to the letter after `'P'`**, re-listening to letters they already heard.
  - If the text is `"AAAAAAAB"` and the pattern is `"AAAAB"`, the naive searcher rewinds the tape repeatedly, wasting time on redundant comparisons.
- **Knuth, Morris, and Pratt (The Broken Rewind Button):**
  - The rewind button on the tape deck is physically broken! The tape **can only play forward**.
  - When you hit the mismatch on `'X'`, you do not rewind the tape. Instead, you inspect your knowledge of the pattern `"PRESIDENT"`:
    *"Does the end of the text I just matched look like the beginning of the pattern?"*
  - The pattern pointer jumps directly to the longest matching prefix, while the tape pointer **never backs up a single millimeter**.
  - The text stream is scanned in a strict, single-pass linear time: `O(N)`.

> [!IMPORTANT]
> **The KMP Invariant:** The text pointer `t` is strictly monotonic: it only increments forward and never decrements. When a mismatch occurs between `text[t]` and `pattern[p]`, the pattern pointer `p` falls back to `lps[p - 1]`, preserving all overlapping prefix information already verified in the text.

---

### Analogy 2: The Phonebook Autocomplete (Trie)

When you open your smartphone contacts and type the letters `"DA"`, does your phone scan all 5,000 contacts sequentially in an `O(N)` loop?

No! It uses a **Trie (Prefix Tree)**:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Root["🌳 Root"] --> D["D"]
    Root --> M["M"]
    D --> A["A"]
    A --> N["N (Daniel ✅)"]
    A --> V["V (David ✅)"]
    M --> O["O"]
    O --> M2["M (Mom ✅)"]

    classDef rootNode fill:#e1f5fe,stroke:#0288d1,stroke-width:2px,color:#01579b
    classDef wordNode fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
    classDef midNode fill:#f8f9fa,stroke:#37474f,stroke-width:2px,color:#263238

    class Root rootNode
    class N,V,M2 wordNode
    class D,M,A,O midNode
```

- Traversing `'D' -> 'A'` takes just **2 pointer dereferences**.
- In 2 steps, the phone eliminates thousands of non-matching contacts and focuses exclusively on the subtree rooted at `"DA"`.
- Time to search is bounded strictly by the **length of the word `L`**, completely independent of how many millions of words exist in the dictionary.

---

## 🧭 HOW TO RECOGNIZE THE PATTERN TRIGGER

In an unseen FAANG interview problem, use these triggers to pick the right string algorithm in under 30 seconds:

| Problem Signal / Trigger | Optimal Pattern | Why It Fits |
| :--- | :--- | :--- |
| Find exact single pattern `P` in text `T`, or detect periodic / prefix-suffix structure (`LC 28`, `LC 459`, `LC 214`) | **KMP (LPS Failure Table)** | Guarantees `O(N + M)` worst-case time without hash collisions or text backtracking. |
| Store a dictionary of words and query `StartsWith(prefix)`, autocomplete, or word-grid pruning (`LC 208`, `LC 211`, `LC 212`) | **Prefix Trie** | Shared prefixes collapse into a single path; lookup depends only on word length `L`, not dictionary size. |
| Compare many substrings of fixed length `K`, or find longest duplicate substring (`LC 1044`) | **Rolling Hash (Rabin-Karp)** | Computes window fingerprints in `O(1)` amortized slide; pair with Binary Search on length `K`. |
| Find longest substring with at most `K` distinct chars or anagram permutation (`LC 3`, `LC 76`, `LC 438`) | **Sliding Window + Freq Array** | Character order inside the window does not matter (or only frequency counts matter), so `O(N)` two pointers suffice. |
| Search a text stream against **thousands of patterns simultaneously** (e.g., malware/profanity filter) | **Aho-Corasick Automaton** | Combines a Prefix Trie with KMP-style failure links to match all dictionary patterns in one `O(N + Occurrences)` pass. |
| Rank all suffixes lexicographically or find Longest Common Prefix between arbitrary suffixes | **Suffix Array + Kasai's LCP** | Sorts all `N` suffixes into `O(N log N)` space/time and computes adjacent LCP lengths in `O(N)` via Kasai's algorithm. |

---

## 🪜 PILLAR 2: THE SCAFFOLDING LADDER & TOY NAPKIN TRACES

We build mastery in three sequential stages:

1. **Stage 1 — KMP LPS Failure Table:** Precompute how far the pattern pointer can jump back on any mismatch without losing verified characters.
2. **Stage 2 — KMP Non-Backtracking Scan (LeetCode 28):** Pair the LPS table with a forward-only text pointer to achieve `O(N + M)` search.
3. **Stage 3 — Prefix Trie (LeetCode 208):** Organize dynamic word dictionaries into shared character trees for `O(L)` insert, exact search, and prefix queries.

---

### Scaffold Level 1: Constructing the KMP LPS Failure Table

The **LPS array** stores the length of the **Longest Proper Prefix that is also a Suffix** for every prefix of the pattern. ("Proper" means strictly shorter than the substring itself, so `"ABA"` has proper prefix `"A"` == proper suffix `"A"`, giving `lps[2] = 1`.)

Let's trace `pattern = "ABABC"` (`M = 5`):

1. **Step 1 (Base Case):** Set `lps[0] = 0`, `len = 0`, `i = 1`. A 1-character string has no proper prefix or suffix.
2. **Step 2 (`i = 1`, `'B'`):** Compare `pattern[1]` (`'B'`) with `pattern[len=0]` (`'A'`). Mismatch while `len == 0`, so set `lps[1] = 0` and advance `i` to `2`.
3. **Step 3 (`i = 2`, `'A'`):** Compare `pattern[2]` (`'A'`) with `pattern[len=0]` (`'A'`). Match! Increment `len` to `1`, record `lps[2] = 1`, and advance `i` to `3`.
4. **Step 4 (`i = 3`, `'B'`):** Compare `pattern[3]` (`'B'`) with `pattern[len=1]` (`'B'`). Match! Increment `len` to `2`, record `lps[3] = 2`, and advance `i` to `4` (prefix `"AB"` matches suffix `"AB"` in `"ABAB"`).
5. **Step 5 (`i = 4`, `'C'`):** Compare `pattern[4]` (`'C'`) with `pattern[len=2]` (`'A'`). Mismatch while `len > 0`! Fall back `len = lps[len - 1] = lps[1] = 0` without advancing `i`.
6. **Step 6 (`i = 4`, `'C'` retry):** Compare `pattern[4]` (`'C'`) with `pattern[len=0]` (`'A'`). Mismatch while `len == 0`, so set `lps[4] = 0` and advance `i` to `5`. Loop terminates.

| Step | `i` | `len` | `pattern[i]` | `pattern[len]` | Action | `lps` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `0` | `0` | `'A'` | — | Base case: `lps[0] = 0`, start `i = 1` | `[0, 0, 0, 0, 0]` |
| 2 | `1` | `0` | `'B'` | `'A'` | Mismatch (`len == 0`): `lps[1] = 0`, `i++` | `[0, 0, 0, 0, 0]` |
| 3 | `2` | `0 -> 1` | `'A'` | `'A'` | Match: `len++`, `lps[2] = 1`, `i++` | `[0, 0, 1, 0, 0]` |
| 4 | `3` | `1 -> 2` | `'B'` | `'B'` | Match: `len++`, `lps[3] = 2`, `i++` | `[0, 0, 1, 2, 0]` |
| 5 | `4` | `2 -> 0` | `'C'` | `'A'` | Mismatch (`len > 0`): fallback `len = lps[1] = 0` | `[0, 0, 1, 2, 0]` |
| 6 | `4` | `0` | `'C'` | `'A'` | Mismatch (`len == 0`): `lps[4] = 0`, `i++` | `[0, 0, 1, 2, 0]` |

**Final LPS Table:** `[0, 0, 1, 2, 0]`

---

### Scaffold Level 2: KMP Text Search Execution

Now let's trace searching for `pattern = "ABABC"` (`LPS = [0, 0, 1, 2, 0]`) inside `text = "ABABABCA"`:

1. **Steps 1–4 (`t = 0..3`, `p = 0..3`):** Characters `'A'`, `'B'`, `'A'`, `'B'` all match! Both pointers advance to `t = 4, p = 4`.
2. **Step 5 (`t = 4`, `p = 4`):** `text[4]` is `'A'`, but `pattern[4]` is `'C'` — mismatch! Because `p > 0`, we **do not** rewind `t`. Instead, we jump `p = lps[p - 1] = lps[3] = 2`, aligning `pattern[0..1]` (`"AB"`) with `text[2..3]` (`"AB"`).
3. **Step 6 (`t = 4`, `p = 2`):** Compare `text[4]` (`'A'`) with `pattern[2]` (`'A'`) — match! Advance to `t = 5, p = 3`.
4. **Steps 7–8 (`t = 5..6`, `p = 3..4`):** `'B'` matches `'B'`, then `'C'` matches `'C'`. Now `p == 5 == pattern.Length`, so we return the match start index `t - p = 7 - 5 = 2`!

| Step | `t` | `p` | `text[t]` | `pattern[p]` | Comparison & Action |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `0` | `0` | `'A'` | `'A'` | Match -> `t = 1, p = 1` |
| 2 | `1` | `1` | `'B'` | `'B'` | Match -> `t = 2, p = 2` |
| 3 | `2` | `2` | `'A'` | `'A'` | Match -> `t = 3, p = 3` |
| 4 | `3` | `3` | `'B'` | `'B'` | Match -> `t = 4, p = 4` |
| 5 | `4` | `4` | `'A'` | `'C'` | Mismatch (`p > 0`) -> `t` stays `4`, `p = lps[3] = 2` |
| 6 | `4` | `2` | `'A'` | `'A'` | Match -> `t = 5, p = 3` |
| 7 | `5` | `3` | `'B'` | `'B'` | Match -> `t = 6, p = 4` |
| 8 | `6` | `4` | `'C'` | `'C'` | Match -> `t = 7, p = 5` (`p == 5`, return `7 - 5 = 2`) |

Notice that `t` never moved backward once! Total runtime is strictly `O(N + M)`.

---

### Scaffold Level 3: Prefix Trie (LeetCode 208)

A Trie is a tree where:
- Each node has up to 26 children (for lowercase English letters `a-z`).
- Each node has a boolean flag `IsEndOfWord`.
- Root represents the empty string `""`.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Root["🌳 Root"] -->|"'c'"| C["c"]
    C -->|"'a'"| A["a"]
    A -->|"'t'"| T["t (IsEndOfWord = true ✅)"]
    A -->|"'r'"| R["r (IsEndOfWord = true ✅)"]
    A -->|"'p'"| P["p (IsEndOfWord = true ✅)"]

    classDef rootNode fill:#e1f5fe,stroke:#0288d1,stroke-width:2px,color:#01579b
    classDef midNode fill:#f8f9fa,stroke:#37474f,stroke-width:2px,color:#263238
    classDef wordNode fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20

    class Root rootNode
    class C,A midNode
    class T,R,P wordNode
```

- **Insert(word):** Walk down the tree, creating missing nodes. Mark final node `IsEndOfWord = true`.
- **Search(word):** Walk down the tree. Return `true` if final node exists and `IsEndOfWord == true`.
- **StartsWith(prefix):** Walk down the tree. Return `true` if all prefix nodes exist (regardless of `IsEndOfWord`).

---

### 🧠 Pause & Predict Micro-Drill
**Question:** In KMP, why is the fallback state `p = lps[p - 1]` instead of `p = 0`?
*Take 5 seconds to think.*
-
-
-
**Answer:** Because `lps[p - 1]` tells us the length of the longest prefix of the pattern that matches the suffix of the text we *already verified*! Resetting to `0` would discard that verified prefix and force redundant comparisons.

---

### 🌐 Scaling Beyond KMP & Single Tries (System-Level Awareness)

In senior interviews, you may be asked how these two primitives scale to larger problems:
- **Aho-Corasick Automaton (Multi-Pattern Search):** Imagine KMP + Trie combined. You insert all dictionary patterns into a single Prefix Trie, then run a BFS to attach KMP-style failure links to every node. A single `O(N + Occurrences)` pass over a text stream finds every match across thousands of patterns at once.
- **Suffix Arrays + Kasai's LCP Array:** When you need to query *any* substring of a static text (e.g., longest repeated substring or lexicographic substring ranking), sorting all `N` suffix start indices into a Suffix Array (`O(N log N)`) and computing adjacent Longest Common Prefixes in `O(N)` with Kasai's algorithm avoids the heavy pointer overhead of a Suffix Tree.

---

## 🎨 PILLAR 3: PRAGMATIC VISUAL MODELS

### KMP Pattern Matching State Machine

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start["🚀 Enter KMP Search<br/>t = 0 (text), p = 0 (pattern)"] --> TextCheck{"t &lt; text.Length?"}
    
    TextCheck -->|"Yes"| CharCheck{"text(t) == pattern(p)?"}
    
    CharCheck -->|"Match"| AdvanceBoth["➡️ Advance Both Pointers<br/>t++, p++"]
    AdvanceBoth --> FullMatchCheck{"p == pattern.Length?<br/>(Complete match?)"}
    
    FullMatchCheck -->|"Yes"| RecordMatch["🎯 Record Occurrence at (t - p)<br/>p = lps(p - 1)"]
    RecordMatch --> TextCheck
    
    FullMatchCheck -->|"No"| TextCheck
    
    CharCheck -->|"Mismatch"| FallbackCheck{"p &gt; 0?"}
    FallbackCheck -->|"Yes: Verified prefix exists"| JumpLPS["⚡ Fallback Pattern Pointer:<br/>p = lps(p - 1)<br/>(Text pointer t NEVER rewinds!)"]
    JumpLPS --> TextCheck
    
    FallbackCheck -->|"No: At pattern root"| AdvanceText["➡️ Advance Text Pointer Only:<br/>t++"]
    AdvanceText --> TextCheck
    
    TextCheck -->|"No: Stream Exhausted"| Terminate["🏁 Return All Match Indices<br/>Strict O(N + M) Linear Time"]

    classDef default fill:#f8f9fa,stroke:#37474f,stroke-width:2px,color:#263238
    classDef checkNode fill:#fff3e0,stroke:#e65100,stroke-width:2px,color:#bf360c
    classDef actionNode fill:#e1f5fe,stroke:#0288d1,stroke-width:2px,color:#01579b
    classDef winNode fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20

    class TextCheck,CharCheck,FullMatchCheck,FallbackCheck checkNode
    class AdvanceBoth,JumpLPS,AdvanceText actionNode
    class RecordMatch,Terminate winNode
```

---

## 🛑 PILLAR 4: THE ROOKIE TRAP ZONE

> [!WARNING]
> **Rookie Trap 1: Rewinding the Text Pointer in KMP**
> Resetting `t` backward on a mismatch turns KMP back into naive brute-force search and collapses runtime to `O(N * M)` on repetitive inputs like `"AAAAAAAB"`. In KMP, `t` only ever increments (`t++`).

```csharp
// ❌ WRONG: Rewinds text pointer, collapsing to O(N * M)
t = t - p + 1;
p = 0;

// ✅ CORRECT: Text pointer stays put; pattern falls back via LPS
if (p > 0) p = lps[p - 1];
else t++;
```

> [!WARNING]
> **Rookie Trap 2: Resetting `len = 0` on LPS Mismatch**
> On `"AAACAAAA"`, at the final `'A'`, `len` is `3` (`"AAA"`). If a mismatch happens, the fallback is not `0` — it is `lps[len - 1] = lps[2] = 2` (`"AA"`). Jumping straight to `0` misses valid shorter prefix-suffix overlaps.

```csharp
// ❌ WRONG: Discards shorter valid prefix-suffix overlaps
len = 0;
i++;

// ✅ CORRECT: Inductive fallback preserves the longest shorter overlap
if (len > 0) len = lps[len - 1];
else { lps[i] = 0; i++; }
```

> [!WARNING]
> **Rookie Trap 3: Conflating `Search` and `StartsWith` in Tries**
> Returning `true` for `Search("app")` when only `"apple"` was inserted is a classic bug. `"app"` is a valid prefix, not a registered word.

```csharp
// ❌ WRONG: Treats any reachable node as a complete word
public bool Search(string word) => FindPrefixNode(word) is not null;

// ✅ CORRECT: Exact search must verify IsEndOfWord
public bool Search(string word)
{
    var node = FindPrefixNode(word);
    return node is not null && node.IsEndOfWord;
}
```

> [!WARNING]
> **Rookie Trap 4: Allocating Substring Slices Inside Search Loops**
> Calling `text.Substring(i, pattern.Length)` inside a loop allocates a new heap `string` on every index, creating heavy garbage-collection pressure on large inputs. Use `ReadOnlySpan<char>` in C# for zero-allocation slicing, or use KMP directly.

```csharp
// ❌ WRONG: Allocates a new heap string on every iteration
if (text.Substring(i, pattern.Length) == pattern) return i;

// ✅ CORRECT: Zero-allocation span slice (or KMP O(N + M) scan)
if (text.AsSpan(i, pattern.Length).SequenceEqual(pattern.AsSpan())) return i;
```

---

## 🎙️ PILLAR 5: 45-MINUTE INTERVIEW TALK TRACK

Use this structured verbal script to pace a 45-minute FAANG interview:

### [00:00 - 05:00] Clarifying Text Stream & Alphabet Bounds
> "Let's clarify the problem scope before jumping into code:
> 1. Are we searching for a single static pattern across a text stream (KMP), or querying multiple dynamic dictionary words (Trie / Aho-Corasick)?
> 2. What is the character alphabet — lowercase English `a-z`, ASCII-256, or arbitrary Unicode?
> 3. What should we return on edge cases such as an empty pattern, a pattern longer than the text, or no match found?"

### [05:00 - 10:00] Explaining the Core Invariant
> "To avoid rewinding the text pointer, we preprocess the pattern into a Longest Prefix Suffix (`lps`) table in `O(M)` time. Each `lps[i]` stores the length of the longest proper prefix of `pattern[0..i]` that is also a suffix. When a mismatch occurs at pattern index `p`, we know the previous `p` characters matched, so we jump `p` directly to `lps[p - 1]` and keep the text pointer moving forward."

### [10:00 - 15:00] Data Structure & Memory Architecture
> "For KMP, we only allocate an `int[] lps` of size `M`, keeping auxiliary space strictly `O(M)` while accepting `ReadOnlySpan<char>` in C# for zero-allocation text access. For a Trie, each node holds a fixed `TrieNode?[26]` array for `O(1)` character indexing (or a dictionary for open alphabets) plus an `IsEndOfWord` boolean."

### [15:00 - 35:00] Clean Production Implementation
Write clean, modular C# or Python with explicit guard clauses (`needle.IsEmpty`, `haystack.Length < needle.Length`) and well-commented pointer transitions.

### [35:00 - 40:00] Edge-Case Dry Run
Walk through a tricky overlap (`pattern = "ABABC"` in `text = "ABABABCA"`) and verify boundary inputs (empty needle, needle longer than haystack, repetitive mismatches).

### [40:00 - 45:00] Complexity Deconstruction
> "For KMP, preprocessing takes `O(M)` time and scanning takes `O(N)` time, giving `O(N + M)` total time. Auxiliary space is `O(M)` for the `lps` array, and output space is `O(1)` for first-index search (or `O(K)` if returning `K` match indices). For Trie operations, time is `O(L)` per insert or lookup where `L` is the word length, auxiliary space is `O(Total Characters)` across stored nodes, and output space is `O(1)` for boolean queries."

---

## ⚡ PILLAR 6: PRODUCTION DUAL-LANGUAGE IMPLEMENTATIONS

### Production C# (.NET 8/9 — Zero-Allocation `ReadOnlySpan<char>` KMP & High-Speed Trie)

```csharp
namespace DsaMastery.AdvancedStrings;

using System;

// =============================================================================
// 1. KNUTH-MORRIS-PRATT (KMP) PATTERN MATCHER (LeetCode 28)
// Time: O(N + M) | Auxiliary Space: O(M) | Output Space: O(1)
// =============================================================================
public static class KmpMatcher
{
    // Convenience overload for string callers; delegates to zero-allocation Span path.
    public static int StrStr(string haystack, string needle)
    {
        ArgumentNullException.ThrowIfNull(haystack);
        ArgumentNullException.ThrowIfNull(needle);
        return StrStr(haystack.AsSpan(), needle.AsSpan());
    }

    public static int StrStr(ReadOnlySpan<char> haystack, ReadOnlySpan<char> needle)
    {
        // Guard clauses: empty needle matches at index 0 by convention;
        // if haystack is shorter than needle, no match is possible.
        if (needle.IsEmpty) return 0;
        if (haystack.Length < needle.Length) return -1;

        int[] lps = BuildLps(needle);
        int t = 0; // Text pointer: strictly monotonic, NEVER rewinds.
        int p = 0; // Pattern pointer: tracks how many prefix chars are currently matched.

        while (t < haystack.Length)
        {
            if (haystack[t] == needle[p])
            {
                t++;
                p++;
                if (p == needle.Length)
                {
                    return t - p; // Full match ends at t - 1, so start index is t - p.
                }
            }
            else
            {
                if (p > 0)
                {
                    // Reuse the longest verified prefix-suffix overlap instead of rewinding t.
                    p = lps[p - 1];
                }
                else
                {
                    // No verified prefix to fall back to; advance text pointer forward.
                    t++;
                }
            }
        }

        return -1;
    }

    public static int[] BuildLps(ReadOnlySpan<char> pattern)
    {
        int m = pattern.Length;
        var lps = new int[m];
        int len = 0; // Length of the previous longest proper prefix that is also a suffix.
        int i = 1;   // lps[0] is always 0 because a 1-char string has no proper prefix.

        while (i < m)
        {
            if (pattern[i] == pattern[len])
            {
                len++;
                lps[i] = len;
                i++;
            }
            else
            {
                if (len > 0)
                {
                    // Inductive fallback: try the next shorter valid prefix-suffix
                    // without advancing i, because pattern[i] might still extend it.
                    len = lps[len - 1];
                }
                else
                {
                    lps[i] = 0;
                    i++;
                }
            }
        }

        return lps;
    }
}

// =============================================================================
// 2. PREFIX TRIE (LeetCode 208)
// Time: O(L) per op | Auxiliary Space: O(Sum of L) | Output Space: O(1)
// =============================================================================
public sealed class Trie
{
    private sealed class TrieNode
    {
        public readonly TrieNode?[] Children = new TrieNode?[26];
        public bool IsEndOfWord { get; set; }
    }

    private readonly TrieNode _root = new();

    public void Insert(string word)
    {
        ArgumentNullException.ThrowIfNull(word);
        var curr = _root;

        foreach (char c in word)
        {
            int idx = c - 'a';
            // Casting to uint catches both negative (< 'a') and >= 26 (> 'z') in one check.
            if ((uint)idx >= 26)
            {
                throw new ArgumentOutOfRangeException(nameof(word), "Only lowercase a-z allowed.");
            }

            curr.Children[idx] ??= new TrieNode();
            curr = curr.Children[idx]!;
        }

        curr.IsEndOfWord = true;
    }

    public bool Search(string word)
    {
        var node = FindPrefixNode(word);
        // Must confirm IsEndOfWord so a prefix like "app" doesn't falsely match "apple".
        return node is not null && node.IsEndOfWord;
    }

    public bool StartsWith(string prefix)
    {
        return FindPrefixNode(prefix) is not null;
    }

    private TrieNode? FindPrefixNode(string str)
    {
        ArgumentNullException.ThrowIfNull(str);
        var curr = _root;

        foreach (char c in str)
        {
            int idx = c - 'a';
            // Unsigned bounds check safely rejects non-'a'..'z' characters without throwing.
            if ((uint)idx >= 26 || curr.Children[idx] is null)
            {
                return null;
            }
            curr = curr.Children[idx]!;
        }

        return curr;
    }
}
```

---

### Production Python (3.11+ — KMP & Clean Idiomatic Trie)

```python
from __future__ import annotations
from typing import List, Optional


# =============================================================================
# 1. KNUTH-MORRIS-PRATT (KMP) PATTERN MATCHER (LeetCode 28)
# Time: O(N + M) | Auxiliary Space: O(M) | Output Space: O(1)
# =============================================================================
class KmpMatcher:
    @staticmethod
    def str_str(haystack: str, needle: str) -> int:
        # Guard clauses: empty needle matches at 0; longer needle can never fit.
        if not needle:
            return 0
        if len(haystack) < len(needle):
            return -1

        lps = KmpMatcher.build_lps(needle)
        t = 0  # Text pointer: strictly monotonic, NEVER rewinds.
        p = 0  # Pattern pointer: count of currently matched prefix characters.

        while t < len(haystack):
            if haystack[t] == needle[p]:
                t += 1
                p += 1
                if p == len(needle):
                    return t - p  # Match start index.
            else:
                if p > 0:
                    # Jump pattern pointer to longest verified prefix; keep t stationary.
                    p = lps[p - 1]
                else:
                    # At pattern start with no overlap to reuse; advance text pointer.
                    t += 1

        return -1

    @staticmethod
    def build_lps(pattern: str) -> List[int]:
        m = len(pattern)
        lps = [0] * m
        length = 0  # Length of previous longest proper prefix-suffix.
        i = 1       # lps[0] remains 0 (no proper prefix for length 1).

        while i < m:
            if pattern[i] == pattern[length]:
                length += 1
                lps[i] = length
                i += 1
            else:
                if length > 0:
                    # Inductive fallback: shrink to the next best prefix-suffix
                    # and re-check pattern[i] without incrementing i.
                    length = lps[length - 1]
                else:
                    lps[i] = 0
                    i += 1

        return lps


# =============================================================================
# 2. PREFIX TRIE (LeetCode 208)
# Time: O(L) per op | Auxiliary Space: O(Sum of L) | Output Space: O(1)
# =============================================================================
class TrieNode:
    def __init__(self) -> None:
        self.children: dict[str, TrieNode] = {}
        self.is_end_of_word: bool = False


class Trie:
    def __init__(self) -> None:
        self.root = TrieNode()

    def insert(self, word: str) -> None:
        curr = self.root
        for char in word:
            if char not in curr.children:
                curr.children[char] = TrieNode()
            curr = curr.children[char]
        curr.is_end_of_word = True

    def search(self, word: str) -> bool:
        node = self._find(word)
        # Verify is_end_of_word so partial prefixes don't return True.
        return node is not None and node.is_end_of_word

    def starts_with(self, prefix: str) -> bool:
        return self._find(prefix) is not None

    def _find(self, prefix: str) -> Optional[TrieNode]:
        curr = self.root
        for char in prefix:
            if char not in curr.children:
                return None
            curr = curr.children[char]
        return curr
```

---

## 🧪 CONCRETE EDGE-CASE DRY RUNS

Before declaring your code complete in an interview, walk through these 5 boundary cases:

1. **Empty Needle (`haystack = "hello"`, `needle = ""`):**
   - Guard clause `if (needle.IsEmpty) return 0;` triggers immediately before allocating `lps`, returning `0` in `O(1)` time.
2. **Needle Longer Than Haystack (`haystack = "abc"`, `needle = "abcd"`):**
   - Guard clause `if (haystack.Length < needle.Length) return -1;` short-circuits immediately in `O(1)` time without building `lps`.
3. **Repetitive Mismatches (`haystack = "AAAAAAAB"`, `needle = "AAAAB"`):**
   - `lps` for `"AAAAB"` is `[0, 1, 2, 3, 0]`.
   - At `t = 4, p = 4`, `'A' != 'B'`. Instead of rewinding `t` to `1`, KMP falls back `p = lps[3] = 3` (`"AAA"` stays aligned with `haystack[1..3]`).
   - Next comparison is `haystack[4]` (`'A'`) vs `needle[3]` (`'A'`) -> match! `t` advances to `5`, `p = 4`.
   - At `t = 7, p = 4`, `haystack[7]` (`'B'`) matches `needle[4]` (`'B'`), returning `8 - 5 = 3` in a single forward pass.
4. **No Match Found (`haystack = "ABCDEF"`, `needle = "XYZ"`):**
   - Every character mismatches with `p == 0`, so `t` increments from `0` to `6`. Loop exits and returns `-1`.
5. **Trie Prefix vs. Exact Word Lookup (`Insert("apple")`, then query `"app"`):**
   - `StartsWith("app")`: `FindPrefixNode("app")` reaches the second `'p'` node (non-null) -> returns `true`.
   - `Search("app")`: `FindPrefixNode("app")` reaches the same node, but `IsEndOfWord` is `false` -> returns `false`.

---

## 🔬 PERFORMANCE & COMPLEXITY DECONSTRUCTION

| Algorithm / Structure | Time Complexity | Auxiliary Space | Output Space | Key Advantage |
| :--- | :--- | :--- | :--- | :--- |
| **KMP Pattern Matcher** | `O(M)` preprocess + `O(N)` scan = `O(N + M)` | `O(M)` (`lps` array) | `O(1)` (first index) or `O(K)` (`K` matches) | Zero text pointer rewinding |
| **Trie (Prefix Tree)** | `O(L)` per op (`L` = word length) | `O(Sum of L)` (stored trie nodes) | `O(1)` (bool) or `O(S)` (autocomplete list) | Autocomplete & shared prefix grouping |
| **Aho-Corasick Automaton** | `O(Sum of M_i)` build + `O(N + Occurrences)` scan | `O(Sum of M_i)` (trie + failure links) | `O(Occurrences)` | Matches multi-pattern dictionaries in 1 pass |
| **Suffix Array + Kasai's LCP** | `O(N log N)` build + `O(N)` LCP | `O(N)` (`SA` + `LCP` arrays) | `O(1)` to `O(N)` | Fast substring ranking & repeated-substring queries |

---

## ⚔️ PRACTICE DRILLS & MASTERY PROBLEMS

| # | Problem | Source | Difficulty | Target Invariant |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Find the Index of the First Occurrence in a String | LeetCode 28 | Easy-Medium | KMP non-backtracking scan |
| 2 | Repeated Substring Pattern | LeetCode 459 | Easy-Medium | KMP LPS periodic invariant `N % (N - lps[N-1]) == 0` |
| 3 | Shortest Palindrome | LeetCode 214 | Hard | KMP LPS on `s + '#' + rev(s)` |
| 4 | Implement Trie (Prefix Tree) | LeetCode 208 | Medium | `Insert`, `Search`, `StartsWith` |
| 5 | Design Add and Search Words Data Structure | LeetCode 211 | Medium | Trie DFS wildcard matching (`'.'`) |
| 6 | Word Search II | LeetCode 212 | Hard | Backtracking guided by Trie prefix pruning |

---

> 🧭 **Navigation:** [← Previous Day](Week_14_Day_03_Number_Theory_Basics_Instructional.md) • [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [Next Day: Advanced Number Theory →](Week_14_Day_05_Advanced_Number_Theory_Instructional.md)
