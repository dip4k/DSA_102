# Phase 18: Trie / String Search

> **Focus:** Prefix Trees, O(L) Word Insertion & Lookup, Wildcard Dot Searching via Branching DFS, and Trie-Guided Grid Backtracking with Dynamic Leaf Pruning.  
> **Source Curriculum:** [`Senior_dsa_question_list.md`](../Senior_dsa_question_list.md) — Phase 18 (Problems #99–#101)

---
## 99. Implement Trie (Prefix Tree) (LeetCode #208)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#trie` `#prefix-tree` `#system-design` `#tree-traversal` |
| **LeetCode Link** | [Implement Trie](https://leetcode.com/problems/implement-trie-prefix-tree/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Implement a `Trie` class with `Insert`, `Search`, and `StartsWith` methods:
  - `void Insert(string word)`: Inserts `word` into the trie.
  - `bool Search(string word)`: Returns `true` if `word` exists in the trie (exact full word match).
  - `bool StartsWith(string prefix)`: Returns `true` if any previously inserted word has the given prefix.
- **Key Constraints:**
  - 1 <= word.Length, prefix.Length <= 2000.
  - All inputs consist of lowercase English letters `['a'..'z']`.
  - At most 3 x 10^4 total calls made to `Insert`, `Search`, and `StartsWith`.
- **Senior Edge Cases to Defend:**
  - Distinguishing between prefix existence vs full word termination via `IsEndOfWord`.
  - Inserting a word that is a strict prefix of an already existing word (e.g., `"app"` inserted after `"apple"`).
  - Inserting duplicate words (idempotency: `IsEndOfWord` remains `true`).

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** 26-Way Tree Pointer Traversal: Nodes store an array of 26 child references (`TrieNode[26]`) and an `IsEndOfWord` boolean flag. Character c determines child index via direct pointer arithmetic: c - 'a'.
- **Sample 1:**
  - `Trie trie = new Trie();`
  - `trie.Insert("apple");`
  - `trie.Search("apple");   // returns true`
  - `trie.Search("app");     // returns false (prefix exists, but not a full word)`
  - `trie.StartsWith("app"); // returns true`
  - `trie.Insert("app");`
  - `trie.Search("app");     // returns true`

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine a massive library organized by an interconnected tree of hallways. At the central rotunda (`_root`), there are 26 doorways labeled `'a'` through `'z'`.
- Walking through doorway `'a'` leads to a room containing 26 more doorways for the second letter.
- Traveling down hallway `'a' -> 'p' -> 'p' -> 'l' -> 'e'` traces the exact spelling of `"apple"`.
- At the room corresponding to the final letter of a word, a plaque on the wall is turned to **`IsEndOfWord = true`**.
- Notice the profound spatial synergy: `"app"`, `"apple"`, and `"application"` share the exact same initial 3 chambers! Unlike a Hash Set where strings are stored redundantly, a Prefix Tree collapses common prefixes into a single shared path, enabling prefix queries in O(L) time independent of dictionary size.

#### 3.2 The Naive Bottleneck & Redundant Computation
Comparing strings in a flat list takes O(N x L) time for N dictionary words.
While a `HashSet<string>` allows O(L) exact word searches, it completely fails on prefix queries (`StartsWith("app")`). To support prefix lookups in a hash set, you would need to insert all L prefixes of every word, requiring O(N x L^2) auxiliary storage and lacking alphabetical traversal or wildcard matching. A Trie provides both exact search and prefix search in strict O(L) time.

#### 3.3 The Breakthrough Insight & How It Works
**Direct Index Pointer Traversal:**
Because every input word uses only the 26 lowercase English letters (`'a'` through `'z'`), we do not need a slow search or a hash function to pick the next hallway. Instead, each node can hold a fixed array of 26 child pointers, and we can map any character `c` directly to its slot using `idx = c - 'a'` (which gives a number from `0` to `25`).

Here is how the three operations work together cleanly:
- **Insertion:** You start a cursor `curr` at `_root` and walk through the word letter by letter. Whenever `curr.Children[idx]` is `null`, you build a new `TrieNode` room on the spot and step into it. Once you reach the final letter, you flip `curr.IsEndOfWord = true` so we know a complete word ends right here.
- **Exact Search:** You follow the existing child pointers letter by letter. If you ever hit a `null` pointer before the word finishes, you know the word was never inserted, so you return `false` immediately. If you make it all the way to the end, you still need to check `curr.IsEndOfWord`—because the path might just be a prefix of a longer word like `"apple"` when `"app"` was never added!
- **Prefix Search (`StartsWith`):** You follow the exact same pointer trail as `Search`, returning `false` if any link is missing. The only difference is at the end: as long as all prefix characters exist in the tree, you return `true` immediately without caring whether `curr.IsEndOfWord` is set.

#### 3.4 Visual Architecture & Pointer Roles

```mermaid
flowchart LR
    R["🌳 _root (empty)"] -->|"a"| A["Node 'a'"]
    A -->|"p"| P1["Node 'p'"]
    P1 -->|"p"| P2["Node 'p' ✅ app"]
    P2 -->|"l"| L["Node 'l'"]
    L -->|"e"| E["Node 'e' ✅ apple"]

    style R fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style P2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style E fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

Think of the four moving parts in this structure like this:
- `_root` is our dummy starting rotunda representing the empty prefix `""`. It never holds a character itself; it only points to the first letter of every word.
- `curr` is our walking cursor that steps from parent to child via `curr = curr.Children[c - 'a']`.
- `Children[26]` is the direct pointer table inside each node that gives us `O(1)` transitions to the next character.
- `IsEndOfWord` is the boolean plaque on each node that tells us whether a complete dictionary word ends here or if this node is merely a stepping stone along a longer word.

#### 3.5 State Transition Triggers & Decision Gates
Whenever we process an input string of length `L`, our cursor walks through three simple gates:
1. **Navigation Gate:** For each index `k` from `0` to `L - 1`, we compute `idx = word[k] - 'a'`. If we are inserting and `curr.Children[idx]` is `null`, we allocate a new `TrieNode`. If we are searching or checking a prefix and that slot is `null`, we stop early and return `false`.
2. **Step Advance:** Once we know the child exists, we move our cursor forward with `curr = curr.Children[idx]`.
3. **Terminal Gate:** After the loop finishes at the last character, `Insert` sets `curr.IsEndOfWord = true`, `Search` returns `curr.IsEndOfWord`, and `StartsWith` simply returns `true` because the entire prefix path was found.

#### 3.6 Concrete Step-by-Step State Trace (Happy Path & Edge Cases)
Let us trace `Insert("app")`, `Insert("apple")`, and then test both happy-path lookups and edge cases: `Search("app")` (full word), `Search("appl")` (prefix-only), `StartsWith("appl")` (prefix check), and `Search("apz")` / `StartsWith("banana")` (missing characters).

| Operation | Input | Traversal Path | Terminal / Failure State | Return Value |
| :--- | :--- | :--- | :--- | :---: |
| `Insert` | `"app"` | Root -> `'a'` -> `'p'` -> `'p'` | Mark `IsEndOfWord = true` on second `'p'` | `void` |
| `Insert` | `"apple"` | Reuses `'a'`->`'p'`->`'p'` -> `'l'` -> `'e'` | Mark `IsEndOfWord = true` on `'e'` | `void` |
| `Search` | `"app"` | Root -> `'a'` -> `'p'` -> `'p'` | Reached node with `IsEndOfWord == true` (full word) | **True** |
| `Search` | `"appl"` | Root -> `'a'` -> `'p'` -> `'p'` -> `'l'` | Node exists, but `IsEndOfWord == false` (prefix-only edge case) | **False** |
| `StartsWith`| `"appl"` | Root -> `'a'` -> `'p'` -> `'p'` -> `'l'` | Node exists! Valid prefix even though not a full word | **True** |
| `Search` | `"apz"` | Root -> `'a'` -> `'p'` -> `'z'` (`null`) | Missing character `'z'` under `'p'`; aborts early | **False** |
| `StartsWith`| `"banana"` | Root -> `'b'` (`null`) | Missing root child `'b'`; aborts on step 1 | **False** |

#### 3.7 Pattern Recognition Triggers (How to Spot This in Unseen Problems)
When you are reading an unfamiliar problem in an interview, reach for a **Trie (Prefix Tree)** as soon as you notice these signals:
- **Prefix-based queries:** You need to check `StartsWith`, build autocomplete suggestions, or group words that share common beginnings.
- **Dictionary + character-by-character matching:** You are matching strings against a large word bank one character at a time (especially during grid backtracking or streaming input).
- **Alphabet-bounded keys:** Strings consist of a small fixed alphabet (like 26 lowercase letters) where `O(L)` lookup independent of dictionary size `N` beats sorting or hashing all prefixes.

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
You have two main ways to store child pointers inside each node, and knowing when to pick each one is a great senior-level signal:
- **Approach 1 (Fixed 26-Array `TrieNode`):** This is the industry standard when the problem guarantees lowercase English letters. Because the array has a fixed size of 26, CPU cache locality is high and you avoid all hash-collision overhead.
- **Approach 2 (Hash Map Child Pointers):** Switch to a `Dictionary<char, TrieNode>` (or `dict` in Python) whenever the character set is large or unknown (such as full ASCII, Unicode, or emojis), or when words are very long and sparse so allocating 26 slots per node would waste too much memory.

#### 4.2 Step-by-Step Natural Progression Flow
- **Step 1 — Define the Node:** Start by designing `TrieNode` with `TrieNode[] Children = new TrieNode[26]` and `bool IsEndOfWord`.
- **Step 2 — Extract a Shared Helper:** Write a private `FindNode(string str)` helper that walks the tree for any string and returns the final node (or `null` if the path breaks). This keeps `Search` and `StartsWith` completely DRY.
- **Step 3 — Wire Up the Public API:** `Search` simply checks `node != null && node.IsEndOfWord`, while `StartsWith` checks `node != null`.

#### 4.3 Alternative Approaches Analysis
If you choose **Approach 2 (Dictionary Child Pointers)**, you replace `TrieNode[26]` with `Dictionary<char, TrieNode>`. That saves memory when most nodes only have 1 or 2 children, which is common in real-world dictionaries. The trade-off is a slightly higher constant factor on every character step due to hashing and pointer indirection, though the Big-O time remains `O(L)` amortized.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Metric | Approach 1: Fixed 26-Array TrieNode | Approach 2: Dictionary Child Pointers |
| :--- | :--- | :--- |
| **Time Complexity (Insert / Search / Prefix)** | O(L) / O(L) / O(L) | O(L) amortized / O(L) / O(L) |
| **Auxiliary Space** | O(26 x Sum L) pointers | O(Sum L) dynamic dictionary nodes |
| **Output Space** | O(1) boolean | O(1) boolean |
| **CPU Cache Locality** | High (fixed offset indexing) | Moderate (hash table bucket chasing) |
| **Alphabet Adaptability** | Low (fixed to 26 lowercase English) | High (supports all Unicode characters) |
| **In-Place Mutability** | Non-destructive structural tree | Non-destructive structural tree |
| **Streaming Suitability** | High (processes stream character by character) | High |

#### 4.5 What to Say Out Loud (Interview Talk Track)
> *"A `HashSet` gives me `O(L)` exact word lookups, but it cannot answer `StartsWith` without storing every prefix of every word, which blows up space to `O(N * L^2)`. Instead, I will build a Prefix Tree where each node represents a character along a shared prefix path and holds a boolean `IsEndOfWord` flag. Because the alphabet is strictly 26 lowercase English letters, a fixed-size array of 26 child pointers gives us `O(1)` transitions per character and `O(L)` time for `Insert`, `Search`, and `StartsWith`—completely independent of how many words are in the dictionary. If we needed to support Unicode or save memory on sparse trees, we could swap the 26-slot array for a hash map."*

---

### 5. Production Implementations (C# & Python)

```csharp
// ============================================================================
// HEADER ANCHOR BLOCK: Problem #99 - Implement Trie (Prefix Tree)
// Core Pattern: Multi-Way Prefix Tree / Direct Array Indexing
// Primary Invariant: Node at depth k represents unique prefix s[0 .. k - 1].
// Cache Defense: Fixed 26-element array provides O(1) child lookups via CPU pointer arithmetic.
// Prefix Defense: IsEndOfWord cleanly separates prefix substrings from terminal words.
// ============================================================================
```

#### Implementation 1: Fixed 26-Array TrieNode (Production Standard)
```csharp
public class Trie
{
    private class TrieNode
    {
        // 26 child pointers for lowercase English letters 'a' through 'z'
        public readonly TrieNode[] Children = new TrieNode[26];

        // Indicates whether a complete word terminates at this specific node
        public bool IsEndOfWord { get; set; }
    }

    private readonly TrieNode _root;

    public Trie()
    {
        _root = new TrieNode();
    }

    public void Insert(string word)
    {
        if (string.IsNullOrEmpty(word)) return;

        TrieNode curr = _root;

        for (int i = 0; i < word.Length; i++)
        {
            // Direct index calculation: 'a' -> 0, 'b' -> 1, ..., 'z' -> 25
            int idx = word[i] - 'a';

            // Allocate child node only on first traversal through this character branch
            if (curr.Children[idx] == null)
            {
                curr.Children[idx] = new TrieNode();
            }

            curr = curr.Children[idx];
        }

        // Seal the final node as a valid complete word
        curr.IsEndOfWord = true;
    }

    public bool Search(string word)
    {
        if (string.IsNullOrEmpty(word)) return false;

        TrieNode node = FindNode(word);

        // Word exists iff all prefix nodes exist AND the terminal node is flagged as end of word
        return node != null && node.IsEndOfWord;
    }

    public bool StartsWith(string prefix)
    {
        if (string.IsNullOrEmpty(prefix)) return false;

        // Prefix exists iff the sequence of characters successfully traces a valid path
        return FindNode(prefix) != null;
    }

    private TrieNode FindNode(string str)
    {
        TrieNode curr = _root;

        for (int i = 0; i < str.Length; i++)
        {
            int idx = str[i] - 'a';

            // If path terminates prematurely, string is not present
            if (curr.Children[idx] == null)
            {
                return null;
            }

            curr = curr.Children[idx];
        }

        return curr;
    }
}
```

#### Implementation 2: Hash Map Child Pointers (Unicode / Dynamic Alphabet)
```csharp
public class TrieHashMap
{
    private class TrieNode
    {
        public readonly Dictionary<char, TrieNode> Children = new();
        public bool IsEndOfWord { get; set; }
    }

    private readonly TrieNode _root = new();

    public void Insert(string word)
    {
        if (string.IsNullOrEmpty(word)) return;

        TrieNode curr = _root;
        foreach (char c in word)
        {
            if (!curr.Children.TryGetValue(c, out var next))
            {
                next = new TrieNode();
                curr.Children[c] = next;
            }
            curr = next;
        }

        curr.IsEndOfWord = true;
    }

    public bool Search(string word)
    {
        TrieNode node = FindNode(word);
        return node != null && node.IsEndOfWord;
    }

    public bool StartsWith(string prefix)
    {
        return FindNode(prefix) != null;
    }

    private TrieNode FindNode(string str)
    {
        TrieNode curr = _root;
        foreach (char c in str)
        {
            if (!curr.Children.TryGetValue(c, out var next))
            {
                return null;
            }
            curr = next;
        }
        return curr;
    }
}
```

#### Implementation 3: Python 3.11+ (Dictionary-Based & Fixed-Array)
```python
class TrieNode:
    def __init__(self) -> None:
        # Dictionary keeps memory compact on sparse alphabets while preserving O(1) lookup
        self.children: dict[str, TrieNode] = {}
        # Distinguishes a complete dictionary word from a mere prefix
        self.is_end_of_word: bool = False


class Trie:
    def __init__(self) -> None:
        # Dummy root node representing the empty prefix ""
        self._root = TrieNode()

    def insert(self, word: str) -> None:
        if not word:
            return

        curr = self._root
        for ch in word:
            # Allocate a child node only when this character branch is seen for the first time
            if ch not in curr.children:
                curr.children[ch] = TrieNode()
            curr = curr.children[ch]

        # Mark the terminal node as a valid complete word
        curr.is_end_of_word = True

    def search(self, word: str) -> bool:
        if not word:
            return False

        node = self._find_node(word)
        # Exact match requires both a complete path and the end-of-word flag
        return node is not None and node.is_end_of_word

    def starts_with(self, prefix: str) -> bool:
        if not prefix:
            return False

        # Prefix match only requires the path to exist, regardless of is_end_of_word
        return self._find_node(prefix) is not None

    def _find_node(self, text: str) -> TrieNode | None:
        curr = self._root
        for ch in text:
            curr = curr.children.get(ch)
            if curr is None:
                return None
        return curr
```

---

## 100. Design Add and Search Words Data Structure (LeetCode #211)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | 🔥 High |
| **Pattern Tags** | `#trie` `#wildcard-search` `#dfs-backtracking` |
| **LeetCode Link** | [Design Add and Search Words](https://leetcode.com/problems/design-add-and-search-words-data-structure/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Design a data structure that supports adding new words and finding if a string matches any previously added string, where `word` may contain dots `'.'` that match any character.
- **Key Constraints:**
  - 1 <= word.Length <= 25.
  - At most 2 dots in search queries.
  - At most 10^4 total calls made to `AddWord` and `Search`.
  - All words consist of lowercase English letters and `'.'`.
- **Senior Edge Cases to Defend:**
  - Queries consisting solely of dots (e.g. `Search("...")` matches any 3-letter word).
  - Dot matching at the very end of a word: Must verify `IsEndOfWord` on the matched child.
  - Multiple dots in succession (e.g. `".."`).

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Trie with Wildcard Branching DFS: Standard character transitions follow direct deterministic child pointers in O(1); wildcard `'.'` triggers non-deterministic branching across all 26 child references.
- **Sample 1:**
  - `WordDictionary dict = new WordDictionary();`
  - `dict.AddWord("bad"); dict.AddWord("dad"); dict.AddWord("mad");`
  - `dict.Search("pad"); // returns false`
  - `dict.Search("bad"); // returns true`
  - `dict.Search(".ad"); // returns true (matches 'bad', 'dad', 'mad')`
  - `dict.Search("b.."); // returns true (matches 'bad')`

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine an automated directory assistant at an enterprise phone switchboard.
- When an exact name like `"alice"` is spelled out, the switchboard follows a single direct wire at each letter: `'a' -> 'l' -> 'i' -> 'c' -> 'e'`.
- But when a wildcard symbol `'.'` is encountered (like saying *"any letter here"*), the switchboard splits the inquiry signal into 26 parallel lines, testing every non-empty corridor simultaneously.
- If any one of those 26 exploratory signals reaches a verified employee extension (`IsEndOfWord == true`) at the end of the query, the call connects successfully (`return true`).
In other words, we are running a branching wildcard search directly on top of our Prefix Tree—following single deterministic paths for normal letters and splitting across active children only when we hit a dot.

#### 3.2 The Naive Bottleneck & Redundant Computation
Searching a flat array of words using Regular Expressions evaluates every stored word (`O(N x L)`).
Generating all combinations of words with dots pre-computed into a Hash Set explodes combinatorially: a 25-letter word has `2^25 ~ 3.35 x 10^7` wildcard configurations.
A Trie with branching DFS executes exact searches in strict `O(L)` time, and restricts wildcard branching strictly to active branches that actually exist in the dictionary.

#### 3.3 The Breakthrough Insight & How It Works
**Deterministic vs. Wildcard Branching:**
Imagine standing at character index `k` of `word` while holding a pointer to `node` in our Trie. You only ever have two situations:
1. **Exact Letter (`word[k]` is `'a'..'z'`):** There is no guesswork here. You look up `idx = word[k] - 'a'`. If `node.Children[idx]` is `null`, this path is a dead end so you return `false`. Otherwise, you take a single step down into `DfsSearch(word, k + 1, node.Children[idx])`.
2. **Wildcard Dot (`word[k] == '.'`):** Because a dot can match *any* letter, you loop through all 26 child slots (`0` to `25`). For every child that actually exists (`node.Children[i] != null`), you recursively test `DfsSearch(word, k + 1, node.Children[i])`. The moment *any* branch returns `true`, you short-circuit and return `true` immediately without wasting time checking the remaining letters.

#### 3.4 Visual Architecture & Pointer Roles

```mermaid
flowchart LR
    R["🌳 _root"] -->|"'.' wildcard"| B["Node 'b'"]
    R -->|"'.' wildcard"| D["Node 'd'"]
    R -->|"'.' wildcard"| M["Node 'm'"]
    B -->|"'a'"| BA["Node 'a'"]
    BA -->|"'d'"| BAD["Node 'd' ✅ Short-circuit true"]
    D -->|"'a' -&gt; 'd'"| DAD["⏭️ Skipped after match"]
    M -->|"'a' -&gt; 'd'"| MAD["⏭️ Skipped after match"]

    style R fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style BAD fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style DAD fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style MAD fill:#fff3e0,stroke:#ef6c00,color:#e65100
```

Keep your eye on these three roles during the recursion:
- `index` tracks our current character position in the query string `word` (`0 <= index <= word.Length`).
- `node` tracks the current `TrieNode` we are standing on in the tree.
- **Base Case:** When `index == word.Length`, we have matched every character of the query. All that remains is checking `node.IsEndOfWord` so we don't accidentally report a prefix as a full word.

#### 3.5 State Transition Triggers & Decision Gates
At each recursive call `DfsSearch(word, index, node)`, you walk through four clear gates:
1. **Null Gate:** If `node == null`, we stepped off the tree, so return `false`.
2. **Terminal Gate:** If `index == word.Length`, the entire query has been consumed; return `node.IsEndOfWord`.
3. **Character Gate:** If `c != '.'`, follow the single deterministic child `node.Children[c - 'a']`. If `c == '.'`, loop `i = 0 ... 25` and recurse on each non-null child, returning `true` on the first match.
4. **Failure Gate:** If the loop finishes without any child returning `true`, return `false`.

#### 3.6 Concrete Step-by-Step State Trace (Happy Path & Edge Cases)
Assume we added `"bad"` and `"dad"` to the dictionary. Below we trace both a happy-path wildcard query `Search(".ad")` and three critical edge cases: all-dots `Search("...")`, dot-at-end `Search("ba.")`, and prefix-only `Search("ba")` (which must return `false`).

| Query | Call / Step | `index` | Query Char | Candidate Node | Action Taken | Result |
| :--- | :---: | :---: | :---: | :---: | :--- | :---: |
| `".ad"` | **1** | 0 | `'.'` | `_root` | Branch into non-null children: `'b'`, `'d'` | — |
| `".ad"` | **2** | 1 | `'a'` | Child `'b'` | Direct step to child `'a'` | — |
| `".ad"` | **3** | 2 | `'d'` | Child `'a'` | Direct step to child `'d'` (`IsEndOfWord == true`) | **True** (short-circuits `'d'`) |
| `"..."` | **1–3** | 0–3 | `'.'`, `'.'`, `'.'` | `_root -> 'b' -> 'a' -> 'd'` | All-dots case explores first non-null 3-step path and hits `IsEndOfWord == true` | **True** |
| `"ba."` | **1–3** | 0–3 | `'b'`, `'a'`, `'.'` | `_root -> 'b' -> 'a' -> 'd'` | Dot-at-end checks all non-null children of `'a'`; finds `'d'` with `IsEndOfWord == true` | **True** |
| `"ba"` | **1–2** | 0–2 | `'b'`, `'a'` | `_root -> 'b' -> 'a'` | Consumed all characters (`index == 2`), but `node.IsEndOfWord == false` | **False** |

#### 3.7 Pattern Recognition Triggers (How to Spot This in Unseen Problems)
Reach for **Trie + Branching DFS** whenever you see these clues:
- **Dynamic dictionary with wildcard characters:** You have a stream of `AddWord` and `Search` calls where queries include wildcards like `'.'` or `'?'` that can match any character.
- **Bounded wildcard count:** The problem limits the number of wildcards per query (for example, at most 2 or 3 dots), which keeps worst-case branching (`26^D * L`) tiny in practice.
- **Need to prune dead prefixes early:** Unlike regex scanning over a flat word list, a Trie lets you stop exploring a wildcard branch the instant a child slot is `null`.

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
Let us compare the two main strategies you might consider in an interview:
- **Approach 1 (Trie with Branching DFS):** This is the gold standard. `AddWord` runs in `O(L)` time, exact `Search` runs in `O(L)` time, and wildcard `Search` runs in `O(26^D * L)` where `D` is the number of dots. With `D <= 2`, `26^2 = 676`, so even worst-case wildcard queries finish in under a millisecond.
- **Approach 2 (Length-Grouped Word Lists):** You could group words by length in a `Dictionary<int, List<string>>` and linearly scan every word of the matching length on `Search`. That is quick to code, but it degrades to `O(N * L)` when thousands of words share the same length.

#### 4.2 Step-by-Step Natural Progression Flow
- **Step 1 — Reuse the Trie Foundation:** Start with the same `TrieNode` (`Children[26]` + `IsEndOfWord`) and iterative `AddWord` method from Problem #99.
- **Step 2 — Switch `Search` to Recursive DFS:** Instead of a single `while` or `for` loop cursor, delegate `Search(word)` to `DfsSearch(word, 0, _root)` so wildcard dots can branch.
- **Step 3 — Handle Both Cases Cleanly:** Follow one child for exact characters, loop over all 26 non-null children for `'.'`, and short-circuit as soon as any branch returns `true`.

#### 4.3 Alternative Approaches Analysis
If you take **Approach 2 (Length-Bucket String Scanning)**, you store words in `Dictionary<int, List<string>>` keyed by `word.Length`. `AddWord` is `O(1)`, and `Search` loops over `buckets[word.Length]` comparing characters while skipping `'.'`. While simple, it performs poorly when `N = 10^4` words all have length 5 or 6, whereas the Trie prunes mismatched prefixes immediately.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Metric | Approach 1: Trie + Branching DFS (Optimal) | Approach 2: Length-Bucket Linear Scan |
| :--- | :--- | :--- |
| **Time Complexity (AddWord)** | O(L) | O(1) |
| **Time Complexity (Search)** | O(L) exact / O(26^D * L) with dots | O(K * L) where K = words of length L |
| **Auxiliary Space** | O(26 x Sum L) | O(Sum L) list storage |
| **Output Space** | O(1) boolean | O(1) boolean |
| **Cache Locality** | High | High |
| **In-Place Mutability** | Non-destructive | Non-destructive |
| **Streaming Suitability** | High | Low |

#### 4.5 What to Say Out Loud (Interview Talk Track)
> *"If there were no wildcards, a standard Trie would answer every `Search` in `O(L)` time. With `'.'` wildcards, a single pointer isn't enough because a dot can match any existing letter at that depth. So I'll keep the Trie for `O(L)` `AddWord` and exact `Search`, and switch `Search` to a recursive DFS helper: on a normal letter I follow that single child edge, and on a `'.'` I branch across all non-null children and short-circuit as soon as one branch returns `true`. Since the constraints cap wildcards at 2 dots per query, worst-case branching is at most `26^2 * L`, which is fast and avoids scanning the entire dictionary."*

---

### 5. Production Implementations (C# & Python)

```csharp
// ============================================================================
// HEADER ANCHOR BLOCK: Problem #100 - Design Add and Search Words Data Structure
// Core Pattern: Trie with Non-Deterministic Branching DFS
// Primary Invariant: Exact characters follow O(1) child edges; '.' branches across all 26 children.
// Short-Circuit Defense: First true child return immediately halts further DFS branches.
// Space Defense: Fixed 26-array nodes eliminate dictionary rehashing overhead.
// ============================================================================
```

#### Implementation 1: Trie with Branching DFS (Production Standard)
```csharp
public class WordDictionary
{
    private class TrieNode
    {
        public readonly TrieNode[] Children = new TrieNode[26];
        public bool IsEndOfWord { get; set; }
    }

    private readonly TrieNode _root;

    public WordDictionary()
    {
        _root = new TrieNode();
    }

    public void AddWord(string word)
    {
        if (string.IsNullOrEmpty(word)) return;

        TrieNode curr = _root;
        for (int i = 0; i < word.Length; i++)
        {
            int idx = word[i] - 'a';
            if (curr.Children[idx] == null)
            {
                curr.Children[idx] = new TrieNode();
            }
            curr = curr.Children[idx];
        }

        curr.IsEndOfWord = true;
    }

    public bool Search(string word)
    {
        if (string.IsNullOrEmpty(word)) return false;
        return DfsSearch(word, 0, _root);
    }

    private static bool DfsSearch(string word, int index, TrieNode node)
    {
        // Guard: Reached dead end
        if (node == null)
        {
            return false;
        }

        // Base Case: Entire query string consumed; verify word termination flag
        if (index == word.Length)
        {
            return node.IsEndOfWord;
        }

        char c = word[index];

        // CASE 1: Deterministic single character transition
        if (c != '.')
        {
            int idx = c - 'a';
            return DfsSearch(word, index + 1, node.Children[idx]);
        }

        // CASE 2: Wildcard '.' non-deterministic branch across all 26 children
        for (int i = 0; i < 26; i++)
        {
            TrieNode child = node.Children[i];

            // Invariant Gate: Only explore paths that actually exist in the Trie
            if (child != null && DfsSearch(word, index + 1, child))
            {
                // Short-Circuit Optimization: Return immediately on first valid match
                return true;
            }
        }

        // None of the 26 branches yielded a valid terminal match
        return false;
    }
}
```

#### Implementation 2: Python 3.11+ (Trie with Wildcard Branching DFS)
```python
class WordNode:
    def __init__(self) -> None:
        self.children: dict[str, WordNode] = {}
        self.is_end_of_word: bool = False


class WordDictionary:
    def __init__(self) -> None:
        self._root = WordNode()

    def add_word(self, word: str) -> None:
        if not word:
            return

        curr = self._root
        for ch in word:
            if ch not in curr.children:
                curr.children[ch] = WordNode()
            curr = curr.children[ch]
        curr.is_end_of_word = True

    def search(self, word: str) -> bool:
        if not word:
            return False
        return self._dfs_search(word, 0, self._root)

    def _dfs_search(self, word: str, index: int, node: WordNode) -> bool:
        # Base case: entire query consumed; check whether a stored word ends here
        if index == len(word):
            return node.is_end_of_word

        ch = word[index]

        # Deterministic case: follow the single matching character edge
        if ch != ".":
            child = node.children.get(ch)
            if child is None:
                return False
            return self._dfs_search(word, index + 1, child)

        # Wildcard case: branch across all existing children and short-circuit on first match
        for child in node.children.values():
            if self._dfs_search(word, index + 1, child):
                return True

        return False
```

---

## 101. Word Search II (LeetCode #212)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🔴 Hard |
| **Priority** | 💡 Advanced |
| **Pattern Tags** | `#trie` `#grid-backtracking` `#prefix-pruning` `#leaf-pruning` |
| **LeetCode Link** | [Word Search II](https://leetcode.com/problems/word-search-ii/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given an m x n `board` of characters and a list of strings `words`, return all words on the board. Each word must be constructed from letters of sequentially adjacent cells. No cell may be reused within the same word.
- **Key Constraints:**
  - m == board.Length, n == board[i].Length in [1, 12].
  - 1 <= words.Length <= 3 x 10^4.
  - 1 <= words[i].Length <= 10.
  - `board` and `words[i]` consist of lowercase English letters.
  - All strings in `words` are unique.
- **Senior Edge Cases to Defend:**
  - Duplicate words on board: The same word may be formed along multiple distinct grid paths. Must collect it exactly once.
  - Giant dictionary (30,000 words): Running Word Search I for each word times out severely (30,000 x 144 * 4^10).
  - Subtree exhaustion: Once all words descending from a Trie prefix have been found, that Trie branch must be pruned dynamically so future grid explorers do not waste time re-traversing it.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Trie-Guided Grid Backtracking with Dynamic Subtree Pruning: Insert all target words into a Prefix Tree. Traverse grid cells while stepping down the Trie. Prune grid exploration immediately when a prefix does not exist in the Trie.
- **Sample 1:**
  - **Input:** `board = [["o","a","a","n"],["e","t","a","e"],["i","h","k","r"],["i","f","l","v"]], words = ["oath","pea","eat","rain"]`
  - **Output:** `["eat","oath"]`
- **Sample 2:**
  - **Input:** `board = [["a","b"],["c","d"]], words = ["abcb"]`
  - **Output:** `[]`

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine an expedition through an ancient cavern grid looking for 30,000 known treasure names.
- Instead of carrying 30,000 separate maps and walking the cavern 30,000 times, you compile all treasure names into a single **Master Compass (The Trie)**.
- You step into room (r, c) with letter L. You consult the Master Compass: Does the compass have an arrow for L?
  - **No arrow:** You immediately turn back! No treasure in the universe starts with this sequence of rooms.
  - **Arrow exists:** You follow the arrow, advance your compass needle to the child node, mask the room floor with breadcrumbs (`board[r][c] = '#'`), and explore adjacent rooms.
- If your compass needle lands on a room containing a treasure name, you collect the treasure, **erase it from your compass** (deduplication), and if the compass branch now has no remaining treasures, you **snip off the branch** (dynamic leaf pruning) so future cavern explorations never wander down this path again!

#### 3.2 The Naive Bottleneck & Redundant Computation
Running individual Word Search I queries evaluates:
`T = O(W x M * N x 4^L) = 30,000 x 144 * 4^10 ~ 4.53 x 10^12` operations.
By reversing the perspective—searching the board once guided by the Trie—every step on the grid simultaneously filters all 30,000 words in parallel. The search complexity collapses to `O(M x N * 4 x 3^(L-1))` bounded by the maximum word length `L <= 10`.

#### 3.3 The Breakthrough Insight & How It Works
To make this fast enough for 30,000 words, we combine three clean ideas during our grid traversal:
1. **Store the Full Word at Terminal Nodes:** Instead of building and tearing down a `StringBuilder` on every recursive step, we store `TrieNode.Word` directly on the terminal node. When we land on a match, we simply add `currNode.Word` to `result` in `O(1)`.
2. **In-Place Deduplication:** The same word might be reachable along two different paths on the grid. The moment we collect `currNode.Word`, we immediately set `currNode.Word = null`. If another path reaches that same Trie node later, it sees `null` and skips it—no `HashSet` needed!
3. **Dynamic Leaf Pruning:** We track `ChildCount` on each `TrieNode`. Once a branch finishes unwinding and we see that `currNode.ChildCount == 0 && currNode.Word == null`, we disconnect it from its parent (`parent.Children[idx] = null` and `parent.ChildCount--`). That permanently removes exhausted branches from the Trie so future grid cells never waste time walking down them again.

#### 3.4 Visual Architecture & Pointer Roles

```mermaid
flowchart LR
    G["📍 Grid Cell (r, c)"] -->|"Match char in Trie?"| Gate{"🔍 Child Exists?"}
    Gate -->|"No"| Stop["❌ Prune Immediately"]
    Gate -->|"Yes"| Match["🎯 Collect Word & Nullify"]
    Match --> Mask["🧱 Mask board["r"][c] = '#'"]
    Mask --> Explore["🧭 Explore 4 Neighbors"]
    Explore --> Undo["↩️ Restore Cell & Prune Empty Leaf ✂️"]

    style G fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Stop fill:#ffebee,stroke:#c62828,color:#b71c1c
    style Match fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Undo fill:#fff3e0,stroke:#ef6c00,color:#e65100
```

Here are the three key variables you will track in every DFS call:
- `board[r][c]` is the active grid cell we are currently standing on (temporarily masked with `'#'` while exploring its neighbors).
- `currNode` is the Trie node that matches the prefix spelled from the start of this DFS path up to `(r, c)`.
- `result` is our output list collecting each unique matched word once.

#### 3.5 State Transition Triggers & Decision Gates
At cell `(r, c)` with parent Trie node `parent`, our DFS executes six clean gates in order:
1. **Existence Gate:** Compute `idx = board[r][c] - 'a'` and look up `currNode = parent.Children[idx]`. If `currNode == null`, no dictionary word continues here, so return immediately.
2. **Match Gate:** If `currNode.Word != null`, append `currNode.Word` to `result` and set `currNode.Word = null` so we never collect it twice.
3. **Choose Gate:** Mark the cell visited in-place with `board[r][c] = '#'`.
4. **Explore Gate:** Recurse into the 4 orthogonal neighbors `(nr, nc)` that are inside bounds and not masked with `'#'`.
5. **Undo Gate:** Restore `board[r][c] = letter` on the way back up.
6. **Prune Gate:** If `currNode` now has `ChildCount == 0` and `Word == null`, set `parent.Children[idx] = null` and decrement `parent.ChildCount`.

#### 3.6 Concrete Step-by-Step State Trace (Happy Path & Deduplication Edge Case)
Consider `board = [["o","a"],["a","t"]]` and `words = ["oa", "oat"]`. Notice that `"oa"` can be formed along **two** paths: `(0,0) -> (0,1)` and `(0,0) -> (1,0)`. Let us trace how we find `"oa"` and `"oat"`, deduplicate the second `"oa"` path, and prune exhausted leaves:
Trie built: `Root -> 'o' -> 'a' (Word="oa") -> 't' (Word="oat")`.

| Step | Grid Cell (r, c) | Letter | Trie Node Reached | Action Taken | Words Found |
| :--- | :---: | :---: | :--- | :--- | :--- |
| **1** | (0, 0) | `'o'` | `Node('o')` | Matches! Mask `(0,0)` with `'#'` | — |
| **2** | (0, 1) | `'a'` | `Node('a')` | **Match!** `Word == "oa"` -> Add `"oa"`, set `Word = null` | `["oa"]` |
| **3** | (1, 1) | `'t'` | `Node('t')` | **Match!** `Word == "oat"` -> Add `"oat"`, set `Word = null` | `["oa", "oat"]` |
| **4** | Backtrack | — | `Node('t')` | `ChildCount == 0 && Word == null`; prune `Node('t')` from `Node('a')` | — |
| **5** | (1, 0) | `'a'` | `Node('a')` | **Duplicate path edge case:** `Node('a').Word` is already `null`, so `"oa"` is NOT added again! | `["oa", "oat"]` |
| **6** | Backtrack | — | `Node('a')` | `ChildCount == 0 && Word == null`; prune `Node('a')` from `Node('o')` | — |

Future scans from other cells now see `root.Children['o']` pruned as well, skipping the entire branch in `O(1)`.

#### 3.7 Pattern Recognition Triggers (How to Spot This in Unseen Problems)
Reach for **Trie-Guided Grid Backtracking** whenever you see these signals:
- **2D Grid + Large Word List:** You are asked to find *all* valid words from a dictionary (hundreds or thousands of words) on a character board.
- **Repeated Grid Traversal Bottleneck:** Running a separate DFS per word would repeat the same grid prefixes thousands of times; inverting the search by putting the dictionary into a Trie lets one grid pass test all words at once.
- **Exhausted Prefix Pruning:** When words are unique and the dictionary is large (`10^4+` words), removing matched leaf nodes dynamically prevents the DFS from re-exploring already-found prefixes.

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1 (Trie with Dynamic Leaf Pruning):** This is the elite senior implementation—often 10x faster than standard Trie backtracking on large benchmarks because it shrinks the Trie as words are discovered, eliminating redundant work across remaining grid cells.
- **Approach 2 (Standard Trie without Pruning):** Slightly shorter to write, but it leaves empty branches in the Trie after words are found, causing later grid cells to keep re-traversing dead subtrees.

#### 4.2 Step-by-Step Natural Progression Flow
- **Step 1 — Build the Trie:** Insert every word from `words` into the Trie, storing the full string `w` at the terminal node and incrementing `ChildCount` whenever a new child is allocated.
- **Step 2 — Launch Grid DFS:** Loop over every `(r, c)` cell on the board. Only start DFS if `root.Children[board[r][c] - 'a']` is non-null.
- **Step 3 — Synchronous Traversal & Masking:** Collect and nullify `currNode.Word`, mask `board[r][c] = '#'`, explore all 4 neighbors, and restore `board[r][c]`.
- **Step 4 — Prune on Unwind:** After restoring the cell, if `currNode` has no active children and no remaining word, detach it from `parent` before returning.

#### 4.3 Alternative Approaches Analysis
If you omit leaf pruning (**Approach 2: Standard Trie Traversal**), you still get deduplication from `currNode.Word = null`, and the worst-case Big-O bound looks the same on paper. However, on dense boards with many overlapping prefixes (like `"aaaa..."`), failing to prune dead leaves can be the difference between passing comfortably and hitting Time Limit Exceeded.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Metric | Approach 1: Trie with Leaf Pruning (Optimal) | Approach 2: Standard Trie Traversal |
| :--- | :--- | :--- |
| **Time Complexity (Best / Avg / Worst)** | O(Sum L + M * N * 4 * 3^(L-1)) | O(Sum L + M * N * 4 * 3^(L-1)) (higher constant factor) |
| **Auxiliary Space** | O(Sum L) Trie + O(L) stack depth | O(Sum L) Trie + O(L) stack depth |
| **Output Space** | O(W) matched words | O(W) matched words |
| **Cache Locality** | High | High |
| **In-Place Mutability** | Temporary board masking (restored) | Temporary board masking (restored) |
| **Streaming Suitability** | High | High |

#### 4.5 What to Say Out Loud (Interview Talk Track)
> *"Running Word Search I once for each of the 30,000 words would repeat the same grid prefixes over and over and time out. Instead, I'll invert the problem: I'll insert all target words into a Trie, then run backtracking on the board once while stepping through the Trie in lockstep. Whenever a cell's letter isn't a child of the current Trie node, I prune that path immediately. To avoid `StringBuilder` allocations and duplicate results, I'll store the full word on the terminal node and set it to `null` once collected. Finally, I'll track child counts so I can prune exhausted leaf nodes on the way back up—shrinking the Trie dynamically as words are found."*

---

### 5. Production Implementations (C# & Python)

```csharp
// ============================================================================
// HEADER ANCHOR BLOCK: Problem #101 - Word Search II
// Core Pattern: Trie-Guided Grid Backtracking / Dynamic Subtree Pruning
// Primary Invariant: board DFS and Trie node navigation advance synchronously; prune on null child.
// Deduplication Defense: Nullifying currNode.Word upon match eliminates duplicate collections.
// Pruning Defense: Pruning empty leaf nodes on backtrack unwind accelerates subsequent grid scans.
// ============================================================================
```

#### Implementation 1: Trie with Dynamic Leaf Pruning (Production Optimal)
```csharp
public class Solution
{
    private class TrieNode
    {
        public readonly TrieNode[] Children = new TrieNode[26];
        public string Word { get; set; } // Stores complete word string at terminal node
        public int ChildCount { get; set; } // Tracks active child branches for dynamic pruning
    }

    public IList<string> FindWords(char[][] board, string[] words)
    {
        var result = new List<string>();

        // Guard Clauses
        if (board == null || board.Length == 0 || board[0].Length == 0 || words == null || words.Length == 0)
        {
            return result;
        }

        // STEP 1: Construct Prefix Trie from target word list
        var root = new TrieNode();
        foreach (string w in words)
        {
            TrieNode curr = root;
            foreach (char c in w)
            {
                int idx = c - 'a';
                if (curr.Children[idx] == null)
                {
                    curr.Children[idx] = new TrieNode();
                    curr.ChildCount++;
                }
                curr = curr.Children[idx];
            }
            curr.Word = w;
        }

        int rows = board.Length;
        int cols = board[0].Length;

        // STEP 2: Launch Trie-guided DFS from each grid cell
        for (int r = 0; r < rows; r++)
        {
            for (int c = 0; c < cols; c++)
            {
                int idx = board[r][c] - 'a';
                if (root.Children[idx] != null)
                {
                    Dfs(board, r, c, root, result);
                }
            }
        }

        return result;
    }

    private static void Dfs(char[][] board, int r, int c, TrieNode parent, List<string> result)
    {
        char letter = board[r][c];
        int idx = letter - 'a';
        TrieNode currNode = parent.Children[idx];

        // INVARIANT PRUNING GATE:
        // If current character does not exist as a child in Trie, abort immediately!
        if (currNode == null)
        {
            return;
        }

        // MATCH GATE:
        // Full word found! Add to result and nullify to prevent duplicate collection
        if (currNode.Word != null)
        {
            result.Add(currNode.Word);
            currNode.Word = null; // Deduplicate: word collected, seal terminal flag
        }

        // 1. Choose: Mask grid cell in-place with breadcrumb
        board[r][c] = '#';

        // 2. Explore: 4-directional orthogonal traversal
        int[] dr = { 0, 1, 0, -1 };
        int[] dc = { 1, 0, -1, 0 };

        for (int d = 0; d < 4; d++)
        {
            int nr = r + dr[d];
            int nc = c + dc[d];

            // Verify boundaries and unvisited state
            if (nr >= 0 && nr < board.Length && nc >= 0 && nc < board[0].Length && board[nr][nc] != '#')
            {
                Dfs(board, nr, nc, currNode, result);
            }
        }

        // 3. Undo: Restore cell character
        board[r][c] = letter;

        // DYNAMIC LEAF PRUNING:
        // If currNode has no active children and does not terminate any remaining word,
        // prune it from parent to permanently stop future explorers from entering this dead branch
        if (currNode.ChildCount == 0 && currNode.Word == null)
        {
            parent.Children[idx] = null;
            parent.ChildCount--;
        }
    }
}
```

#### Implementation 2: Python 3.11+ (Trie with Dynamic Leaf Pruning)
```python
class SearchTrieNode:
    def __init__(self) -> None:
        self.children: dict[str, SearchTrieNode] = {}
        # Store the full word directly at terminal nodes to avoid string-builder overhead
        self.word: str | None = None


class Solution:
    def find_words(self, board: list[list[str]], words: list[str]) -> list[str]:
        if not board or not board[0] or not words:
            return []

        # Step 1: Build the Prefix Trie from all target words
        root = SearchTrieNode()
        for w in words:
            curr = root
            for ch in w:
                if ch not in curr.children:
                    curr.children[ch] = SearchTrieNode()
                curr = curr.children[ch]
            curr.word = w

        rows, cols = len(board), len(board[0])
        result: list[str] = []

        def dfs(r: int, c: int, parent: SearchTrieNode) -> None:
            letter = board[r][c]
            curr_node = parent.children.get(letter)

            # Prune immediately if no dictionary word continues with this character
            if curr_node is None:
                return

            # Collect the word once and nullify to prevent duplicate results
            if curr_node.word is not None:
                result.append(curr_node.word)
                curr_node.word = None

            # Choose: mark cell as visited in-place
            board[r][c] = "#"

            # Explore 4 orthogonal neighbors
            for dr, dc in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and board[nr][nc] != "#":
                    if board[nr][nc] in curr_node.children:
                        dfs(nr, nc, curr_node)

            # Undo: restore the original board character
            board[r][c] = letter

            # Dynamic leaf pruning: remove exhausted branches so future scans skip them
            if not curr_node.children and curr_node.word is None:
                del parent.children[letter]

        # Step 2: Launch Trie-guided DFS from every valid starting cell
        for r in range(rows):
            for c in range(cols):
                if board[r][c] in root.children:
                    dfs(r, c, root)

        return result
```
