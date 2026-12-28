# 15. Tries (Prefix Trees) Mastery Guide

## 0. Summary Table

| Level | Mental Model | Pointer / State | Drill Problems |
| :--- | :--- | :--- | :--- |
| **1. Trie Node Definition** | Nested dictionary tabs where edges carry characters and folders mark word boundaries. | `Node`: Represents a prefix path; holds `children` map and `is_end_of_word` flag. | None (Foundational) |
| **2. Core Operations (Insert / Search / StartsWith)** | Walk down the tree matching characters, creating missing tabs on insert and checking `is_end_of_word` for exact matches. | `curr`: The node representing the prefix matched so far. | [LeetCode 208: Implement Trie (Prefix Tree)] (Medium) |
| **3. Prefix Matching & Autocomplete** | Walk to the end of the typed prefix, then run DFS inside that subtree to collect all valid completions. | `prefix_node`: The node marking the end of the search prefix. | [LeetCode 642: Design Search Autocomplete System] (Hard) |
| **4. Trie + Backtracking (DFS)** | Walk a 2D grid and a Trie in lockstep so dead-end prefixes are pruned immediately. | `(r, c, node)`: Current grid cell paired with its matching Trie node. | [LeetCode 212: Word Search II] (Hard) |

### How to Spot a Trie Problem in an Interview

In an unseen interview problem, you will often need to decide between a `HashSet`, Sorting + Binary Search, and a **Trie**. Look for these three triggers:

1. **Prefix queries (`startsWith`, autocomplete, longest common prefix):** A `HashSet` can check an exact word in `O(L)` time, but it cannot tell you whether *any* word starts with `"ca"` without scanning all `N` words (`O(N * L)`). A Trie answers prefix queries in `O(P)` time (where `P` is the prefix length), completely independent of `N`.
2. **Streaming character-by-character matching:** When a user types one keystroke at a time, or when you step cell-by-cell on a 2D grid (`Word Search II`), a Trie lets you keep a single pointer (`curr = curr.children[ch]`) and advance in `O(1)` per character instead of re-hashing the whole string from scratch.
3. **Many words sharing overlapping prefixes:** Sorting + Binary Search handles static prefix ranges well in `O(N * L log N)` setup time, but it struggles when words are inserted dynamically or when you need to prune a 2D grid search on the fly.

---

## 1. Trie Node Implementation

### Intuition & Physical Analogy

Think of a **nested filing cabinet** (or a dictionary with thumb-tabs). The outer cabinet has 26 drawers labeled `a` through `z`. If you open drawer `c`, inside you find another set of smaller folders labeled `a` through `z`. Open folder `a`, and inside you find folders `t` and `r`.

* On folder `t`, there is a green sticker (`is_end_of_word = True`) telling you that `"cat"` is a complete, valid word.
* On folder `r`, there is also a green sticker for `"car"`—and *inside* folder `r`, there is yet another sub-folder `t` with a green sticker for `"cart"`.

Notice two things that make this structure so fast and compact:
1. **Shared prefixes are stored once:** `"cat"`, `"car"`, and `"cart"` all share the exact same `c` drawer and `a` folder.
2. **Characters live on the labels (edges), not inside the folders (nodes):** A `TrieNode` does not need to store its own letter. The key in its parent's `children` map already tells you which character brought you there.

### Clarifying Bounds & Constraints

Before writing a single line of code in an interview, clarify the character set:
* **Lowercase English letters only (`'a'`–`'z'`):** You can use a fixed-size array of length 26 (`new TrieNode[26]`) for maximum cache locality and speed, or a hash map if the tree is sparse.
* **Mixed case, digits, symbols, or Unicode:** You should use a hash map (`dict` in Python, `Dictionary<char, TrieNode>` in C#) so you only allocate memory for characters that actually appear.

> **What to Say Out Loud:** *"Each node represents a prefix boundary rather than a character itself. I'll store a map of outgoing character edges to child nodes and a boolean flag `is_end_of_word` to distinguish a complete word like `'car'` from a prefix that just happens to pass through on the way to `'cart'`."*

### Visual State Transitions

Notice how `"cat"`, `"car"`, and `"cart"` share the `"ca"` prefix path instead of storing `"c"` and `"a"` three separate times:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Root["🌳 Root (Empty)"] -->|"c"| C["Node 'c'"]
    C -->|"a"| A["Node 'ca'"]
    A -->|"t"| T1["✅ 'cat' (End)"]
    A -->|"r"| R["✅ 'car' (End)"]
    R -->|"t"| T2["✅ 'cart' (End)"]

    style Root fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style C fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style A fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style T1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style R fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style T2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

Walking through how a single-letter word `"a"` gets represented:
1. **Step 1 (Init):** Create an empty `Root` node with an empty `children` map. The path from `Root` to `Root` represents `""`.
2. **Step 2 (Add edge `'a'`):** Create `Root.children['a'] = TrieNode()`. Moving across that edge means we have matched the prefix `"a"`.
3. **Step 3 (Mark word end):** Set `Root.children['a'].is_end_of_word = True` so `"a"` is recognized as a complete word, not just a prefix.

### Complete Commented Code

```python
class TrieNode:
    def __init__(self):
        # Maps each outgoing character edge to its child TrieNode.
        # Using a dict avoids allocating 26 slots at sparse leaf nodes.
        self.children: dict[str, TrieNode] = {}
        # True only if a complete inserted word terminates at this exact node.
        self.is_end_of_word: bool = False
```

```csharp
public class TrieNode {
    // Maps each outgoing character edge to its child TrieNode.
    // A Dictionary handles arbitrary characters cleanly without wasting 26-slot arrays on sparse nodes.
    public Dictionary<char, TrieNode> Children { get; } = new();

    // True only if a complete inserted word terminates at this exact node.
    public bool IsEndOfWord { get; set; } = false;
}
```

### Complexity Analysis

* **Time Complexity:** `O(1)` to allocate a single `TrieNode`.
* **Auxiliary Space:** `O(A)` per node in the worst case, where `A` is the alphabet size (e.g., 26 for lowercase English). Across `N` words of average length `L` with zero shared prefixes, the entire Trie takes `O(N * L)` nodes.
* **Output Space:** `O(1)` (internal building block).

### Edge-Case Dry Run & Gotchas

* **Empty Trie (`Root` only):** A freshly initialized `Root` has `children = {}` and `is_end_of_word = False`. No words exist yet, and `""` is not a valid word unless explicitly inserted.
* **Storing characters inside nodes:** Avoid storing `self.char` inside `TrieNode`—it duplicates the edge key from the parent's `children` map and creates unnecessary state to keep in sync.

### Drill Problems
* *Foundational concept—practiced directly inside Level 2.*

---

## 2. Core Operations (`insert`, `search`, `startsWith`)

### Clarifying Bounds & Contracts

Before implementing a standard Trie ([LeetCode 208: Implement Trie (Prefix Tree)]), confirm:
* **Word and prefix length `L`:** Usually `1 <= L <= 2000`.
* **Total operations:** Up to `3 * 10^4` calls to `insert`, `search`, and `startsWith`.
* **Empty string `""`:** Confirm whether `""` can be inserted or queried. (Our loop-based implementation handles `""` gracefully without crashing.)

### From Naive Baseline to Optimal Pattern

* **Naive Baseline:** Store every inserted word in a `HashSet<string>` (or `List<string>`). `insert(word)` and `search(word)` take `O(L)` time, which looks great—until someone calls `startsWith(prefix)`.
* **The Bottleneck:** A `HashSet` hashes the entire string, so it has no way to look up partial prefixes. To answer `startsWith("ca")`, you have to scan through all `N` words in the set and check each one (`O(N * P)` time). With `10^4` words and `10^4` prefix queries, that blows past time limits.
* **Pattern Pivot (Trie Traversal):** Instead of hashing whole strings, we walk down our nested filing cabinet one character at a time. At step `i`, `curr` represents the prefix `word[0...i]`.
* **Visual Proof (Why It Works):** Every step down an edge narrows the remaining dictionary to only words sharing that prefix, without ever inspecting unrelated words. If `word[i]` is missing from `curr.children`, zero words in the Trie can possibly match, so we return `False` immediately. If we reach the end of `prefix`, at least one inserted word passed through this node, so `startsWith` returns `True`.

> **What to Say Out Loud:** *"A `HashSet` gives `O(L)` exact lookups, but `startsWith` would degrade to `O(N * P)` because we'd have to scan every word. With a Trie, all three operations—`insert`, `search`, and `startsWith`—walk at most `L` edges, giving us `O(L)` time independent of how many words are stored."*

### Visual Trace: Inserting `"cat"`, then `"car"`

| Step | Operation | Current Node | What Happens & Why |
| :--- | :--- | :--- | :--- |
| 1 | `insert("cat")` | `Root -> c -> a -> t` | Creates missing nodes `'c'`, `'a'`, `'t'`, then sets `Node('t').is_end_of_word = True`. |
| 2 | `insert("car")` | `Root -> c -> a -> r` | Reuses existing `'c'` and `'a'` nodes! Only creates `'r'` and sets `Node('r').is_end_of_word = True`. |
| 3 | `startsWith("ca")` | `Root -> c -> a` | Both `'c'` and `'a'` edges exist. Returns `True` immediately without checking `is_end_of_word`. |
| 4 | `search("ca")` | `Root -> c -> a` | Reaches `Node('a')`, checks `is_end_of_word` (`False`), and returns `False` because `"ca"` was never inserted as a full word. |

### Complete Commented Code

```python
class TrieNode:
    def __init__(self):
        self.children: dict[str, TrieNode] = {}
        self.is_end_of_word: bool = False


class Trie:
    def __init__(self):
        # Empty root represents the "" prefix.
        self.root = TrieNode()

    def insert(self, word: str) -> None:
        curr = self.root
        for char in word:
            # Create the next folder only if it does not exist yet,
            # so shared prefixes reuse the exact same nodes.
            if char not in curr.children:
                curr.children[char] = TrieNode()
            curr = curr.children[char]
        # Mark the terminal node so search() knows a full word ends here.
        curr.is_end_of_word = True

    def search(self, word: str) -> bool:
        curr = self.root
        for char in word:
            if char not in curr.children:
                return False
            curr = curr.children[char]
        # Reaching the end of the path is not enough; it could just be a prefix
        # of a longer word (e.g., "app" inside "apple").
        return curr.is_end_of_word

    def startsWith(self, prefix: str) -> bool:
        curr = self.root
        for char in prefix:
            if char not in curr.children:
                return False
            curr = curr.children[char]
        # Every character in prefix matched an edge, so at least one word
        # in the Trie starts with this prefix.
        return True
```

```csharp
public class TrieNode {
    public Dictionary<char, TrieNode> Children { get; } = new();
    public bool IsEndOfWord { get; set; } = false;
}

public class Trie {
    private readonly TrieNode _root;

    public Trie() {
        // Empty root represents the "" prefix.
        _root = new TrieNode();
    }

    public void Insert(string word) {
        TrieNode curr = _root;
        foreach (char c in word) {
            // Allocate a child node only when the edge is missing so shared prefixes stay merged.
            if (!curr.Children.ContainsKey(c)) {
                curr.Children[c] = new TrieNode();
            }
            curr = curr.Children[c];
        }
        // Mark the terminal node so Search() can distinguish full words from prefixes.
        curr.IsEndOfWord = true;
    }

    public bool Search(string word) {
        TrieNode curr = _root;
        foreach (char c in word) {
            if (!curr.Children.ContainsKey(c)) {
                return false;
            }
            curr = curr.Children[c];
        }
        // Must verify IsEndOfWord; otherwise a prefix like "app" would falsely match "apple".
        return curr.IsEndOfWord;
    }

    public bool StartsWith(string prefix) {
        TrieNode curr = _root;
        foreach (char c in prefix) {
            if (!curr.Children.ContainsKey(c)) {
                return false;
            }
            curr = curr.Children[c];
        }
        // Exhausting all characters of prefix guarantees at least one stored word begins with it.
        return true;
    }
}
```

### Complexity Analysis

* **Time Complexity:** `O(L)` for each call to `insert`, `search`, and `startsWith`, where `L` is the length of the input `word` or `prefix`.
* **Auxiliary Space:** `O(1)` working memory per call (only the `curr` pointer). Total Trie storage across `N` words of average length `L` is `O(N * L)` in the worst case.
* **Output Space:** `O(1)`.

### Concrete Edge-Case Dry Runs

1. **Empty string `""`:**
   * If `insert("")` is called, the `for` loop executes 0 times and `_root.IsEndOfWord` becomes `true`. `search("")` then returns `true`.
   * If `insert("")` was *not* called, `search("")` returns `false` while `startsWith("")` returns `true` (every word starts with `""`).
2. **Word-as-prefix (`"apple"` inserted, querying `"app"`):**
   * `search("app")` walks `'a' -> 'p' -> 'p'`. `Node('p').is_end_of_word` is `False`, so it returns `False`.
   * `startsWith("app")` reaches `Node('p')` without missing an edge and returns `True`.

### Drill Problems
* [LeetCode 208: Implement Trie (Prefix Tree)] (Medium)
* [LeetCode 1268: Search Suggestions System] (Medium) — *Prefix matching core logic.*

---

## 3. Prefix Matching & Autocomplete (DFS from Prefix)

### Clarifying Bounds & Contracts

Before designing an autocomplete system ([LeetCode 642: Design Search Autocomplete System]), confirm:
* **Dictionary size `N`:** How many words or sentences are stored?
* **Ranking requirement:** Do we need *all* matching completions, or only the top `K` (e.g., top 3 by frequency, breaking ties lexicographically)?
* **Dynamic updates:** Can new words be inserted at runtime?

### From Naive Baseline to Optimal Pattern

* **Naive Baseline:** Keep all `N` dictionary words in a list. Every time the user types a character, loop through all `N` words and check if each one starts with `prefix`.
* **The Bottleneck:** As the user types `"c"`, `"ca"`, `"cat"`, the naive approach re-scans the *entire* dictionary—including every word starting with `"b"`, `"m"`, or `"z"`—on every single keystroke (`O(N * P)` per query).
* **Pattern Pivot (Walk to Prefix + Subtree DFS):** We split the query into two phases:
  1. **Navigate (`O(P)`):** Walk down the Trie from `root` to `prefix_node` (the node at the end of `prefix`).
  2. **Collect (`O(S)`):** Run Depth-First Search (DFS) *only* inside the subtree rooted at `prefix_node`.
* **Visual Proof (Why It Works):** Every single descendant of `prefix_node` is guaranteed to begin with `prefix`. By starting DFS at `prefix_node`, we physically cannot visit any word that does not match `prefix`.

> **What to Say Out Loud:** *"Instead of scanning all `N` words on every keystroke, I'll walk the Trie in `O(P)` time to reach the prefix node, and then run DFS only inside that subtree to collect completions. If we need top-K ranking later, we can sort the collected results or cache the top-K at each node."*

### Visual Trace: `prefix = "ca"` with `"cat"`, `"car"`, `"cart"`

| Step | Action | DFS State `(Node, Path)` | What Happens & Why |
| :--- | :--- | :--- | :--- |
| 1 | Walk prefix `"ca"` | `(Node('a'), ['c', 'a'])` | Reaches `Node('a')` in `O(2)` time; this becomes the root of our DFS. |
| 2 | Explore `'t'` | `(Node('t'), ['c', 'a', 't'])` | `is_end_of_word` is `True` -> records `"cat"`. No children -> backtracks `'t'`. |
| 3 | Explore `'r'` | `(Node('r'), ['c', 'a', 'r'])` | `is_end_of_word` is `True` -> records `"car"`. **Does not stop** because `'r'` has children! |
| 4 | Explore `'t'` under `'r'` | `(Node('t'), ['c', 'a', 'r', 't'])` | `is_end_of_word` is `True` -> records `"cart"`. Backtracks to finish. |

### Complete Commented Code

Both implementations below include `insert` / `Insert` so you can populate the `AutocompleteSystem` and run `get_completions` / `GetCompletions` standalone. We also use a mutable character buffer (`path: list[str]` in Python, `StringBuilder` in C#) during DFS to avoid creating `O(L)` intermediate string copies at every recursive call.

```python
class TrieNode:
    def __init__(self):
        self.children: dict[str, TrieNode] = {}
        self.is_end_of_word: bool = False


class AutocompleteSystem:
    def __init__(self):
        self.root = TrieNode()

    def insert(self, word: str) -> None:
        curr = self.root
        for char in word:
            if char not in curr.children:
                curr.children[char] = TrieNode()
            curr = curr.children[char]
        curr.is_end_of_word = True

    def get_completions(self, prefix: str) -> list[str]:
        # Phase 1: Walk down to the node representing the end of `prefix`.
        curr = self.root
        for char in prefix:
            if char not in curr.children:
                # Prefix does not exist in the Trie, so zero completions are possible.
                return []
            curr = curr.children[char]

        # Phase 2: Collect all valid words in the subtree rooted at `curr`.
        results: list[str] = []
        path = list(prefix)
        self._dfs(curr, path, results)
        return results

    def _dfs(self, node: TrieNode, path: list[str], results: list[str]) -> None:
        if node.is_end_of_word:
            results.append("".join(path))
            # Do NOT return here: this word may itself be a prefix of a longer word
            # (e.g., "car" -> "cart").

        for char, child_node in node.children.items():
            path.append(char)
            self._dfs(child_node, path, results)
            # Backtrack so sibling branches start from the same prefix state.
            path.pop()
```

```csharp
using System.Collections.Generic;
using System.Text;

public class TrieNode {
    public Dictionary<char, TrieNode> Children { get; } = new();
    public bool IsEndOfWord { get; set; } = false;
}

public class AutocompleteSystem {
    private readonly TrieNode _root = new();

    public void Insert(string word) {
        TrieNode curr = _root;
        foreach (char c in word) {
            if (!curr.Children.ContainsKey(c)) {
                curr.Children[c] = new TrieNode();
            }
            curr = curr.Children[c];
        }
        curr.IsEndOfWord = true;
    }

    public List<string> GetCompletions(string prefix) {
        // Phase 1: Walk down to the node marking the end of `prefix`.
        TrieNode curr = _root;
        foreach (char c in prefix) {
            if (!curr.Children.ContainsKey(c)) {
                // Prefix does not exist, so no completions are possible.
                return new List<string>();
            }
            curr = curr.Children[c];
        }

        // Phase 2: DFS the subtree under `curr` using a mutable StringBuilder to avoid O(L) allocations per step.
        List<string> results = new();
        StringBuilder path = new(prefix);
        Dfs(curr, path, results);
        return results;
    }

    private void Dfs(TrieNode node, StringBuilder path, List<string> results) {
        if (node.IsEndOfWord) {
            results.Add(path.ToString());
            // Do NOT return early: this node may be a prefix for longer words (e.g., "car" -> "cart").
        }

        foreach (var kvp in node.Children) {
            path.Append(kvp.Key);
            Dfs(kvp.Value, path, results);
            // Backtrack the last character so sibling branches see the clean prefix.
            path.Length--;
        }
    }
}
```

### Complexity Analysis

* **Time Complexity:** `O(P + S)` per `get_completions` call, where `P` is the length of `prefix` and `S` is the number of nodes in the subtree under `prefix_node`. In the worst case (such as an empty prefix `""`), `S` covers all `O(N * L)` nodes in the Trie.
* **Auxiliary Space:** `O(L_max)` for the recursion stack and `path` buffer, where `L_max` is the length of the longest completion under `prefix`.
* **Output Space:** `O(K * L_avg)` to store the `K` returned completion strings.

### Concrete Edge-Case Dry Runs

1. **No completions found (`prefix = "cx"`):** Walking `'c'` succeeds, `'x'` is missing in `Node('c').children`, so `get_completions` returns `[]` in `O(P)` time without ever starting DFS.
2. **Word-as-prefix (`"car"` and `"cart"`):** At `Node('r')`, `is_end_of_word` is `True`, so `"car"` is added to `results`. Because we do *not* return early, DFS continues into child `'t'` and also adds `"cart"`.
3. **Empty prefix `""`:** The prefix loop runs 0 times, `curr` stays at `root`, and DFS returns every word stored in the Trie.

### Drill Problems
* [LeetCode 642: Design Search Autocomplete System] (Hard)

---

## 4. Trie + Backtracking (`Word Search II`)

### Clarifying Bounds & Contracts

Before coding [LeetCode 212: Word Search II], confirm the problem bounds:
* **Grid size `M x N`:** Typically up to `12 x 12`.
* **Word list size `W`:** Up to `3 * 10^4` words, each of length `L <= 10`.
* **Path rules:** Each cell may be used **at most once** per word, moving in 4 cardinal directions (up, down, left, right). Words can overlap across different searches.

### From Naive Baseline to Optimal Pattern

* **Naive Baseline:** Run a separate grid DFS for each of the `W` words in `words` (just like Word Search I repeated `W` times).
* **The Bottleneck:** Suppose `words` contains 5,000 words that all start with `"app"`. Running 5,000 separate grid searches forces you to re-explore the exact same `"a" -> "p" -> "p"` paths on the board 5,000 times (`O(W * M * N * 4^L)`).
* **Pattern Pivot (Lockstep Grid DFS + Trie):** Build a Trie of all `W` target words up front. Then run **one** grid DFS from each cell `(r, c)`, passing `(r, c, curr_trie_node)` together.
* **Visual Proof (Why It Works):** Every step on the grid must also be a valid step in the Trie. The instant `board[r][c]` is missing from `curr_trie_node.children`, we prune that entire branch of grid paths immediately—meaning we never waste time exploring board paths that cannot form a prefix of *any* target word.

> **What to Say Out Loud:** *"Running a separate DFS per word would repeat identical prefix walks thousands of times. Instead, I'll insert all target words into a Trie and walk the grid and the Trie in lockstep. Whenever a cell character isn't in the current Trie node's children, I prune immediately. I'll also store the full word at terminal nodes for `O(1)` collection and clear it once found so we never record duplicates."*

### Visual State Transitions

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start["🔍 Visit Cell (r, c)"] --> Bounds{"In bounds &<br/>unvisited?"}
    Bounds -->|"No"| Prune1["❌ Stop & Backtrack"]
    Bounds -->|"Yes"| Match{"board["r"][c] in<br/>node.Children?"}
    Match -->|"No"| Prune2["❌ Prune Dead Prefix"]
    Match -->|"Yes"| Advance["⚡ Advance Trie & Mark Visited"]
    Advance --> WordEnd{"node.Word != null?"}
    WordEnd -->|"Yes"| Collect["✅ Record Word & Clear"]
    WordEnd -->|"No"| Recurse["🧭 Explore 4 Neighbors"]
    Collect --> Recurse

    style Start fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Prune1 fill:#ffebee,stroke:#c62828,color:#b71c1c
    style Prune2 fill:#ffebee,stroke:#c62828,color:#b71c1c
    style Advance fill:#fff8e1,stroke:#f57f17,color:#e65100
    style Collect fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

Walking through a concrete trace starting at `(0, 0) = 'o'` with `"oath"` in the Trie:
1. **Step 1:** Check `(0, 0)` against `Root.children`. `'o'` exists, so advance to `Node('o')` and mark `(0, 0)` as visited (`'#'`).
2. **Step 2:** Explore neighbor `(0, 1) = 'a'`. `'a'` exists in `Node('o').children`, so advance to `Node('a')` and mark `(0, 1)` as visited.
3. **Step 3:** Continue through `'t'` and `'h'`. At `Node('h')`, `node.word` is `"oath"` -> add `"oath"` to results, clear `node.word = None` to prevent duplicates, and **continue** exploring neighbors in case `"oaths"` is also on the board.
4. **Step 4:** Restore `'#'` back to the original character on backtrack so other starting paths can reuse these cells.

### Complete Commented Code

```python
class TrieNode:
    def __init__(self):
        self.children: dict[str, TrieNode] = {}
        # Storing the full word at terminal nodes gives O(1) collection
        # without rebuilding strings along the DFS path.
        self.word: str | None = None


class Solution:
    def findWords(self, board: list[list[str]], words: list[str]) -> list[str]:
        if not board or not board[0] or not words:
            return []

        # 1. Build the Trie from all target words.
        root = TrieNode()
        for word in words:
            curr = root
            for char in word:
                if char not in curr.children:
                    curr.children[char] = TrieNode()
                curr = curr.children[char]
            curr.word = word

        rows, cols = len(board), len(board[0])
        res: list[str] = []

        def dfs(r: int, c: int, node: TrieNode) -> None:
            # Stop if out of bounds, already visited ('#'), or character is not a valid prefix continuation.
            if r < 0 or c < 0 or r >= rows or c >= cols:
                return
            char = board[r][c]
            if char == "#" or char not in node.children:
                return

            next_node = node.children[char]
            if next_node.word is not None:
                res.append(next_node.word)
                # Clear the word so duplicate grid paths do not add it twice.
                # Do NOT return early: this word may be a prefix of a longer word (e.g., "app" -> "apple").
                next_node.word = None

            # Mark cell visited in-place to avoid allocating a separate visited set.
            board[r][c] = "#"

            dfs(r + 1, c, next_node)
            dfs(r - 1, c, next_node)
            dfs(r, c + 1, next_node)
            dfs(r, c - 1, next_node)

            # Backtrack: restore the original character for other starting paths.
            board[r][c] = char

        # 2. Launch lockstep DFS from every cell on the board.
        for r in range(rows):
            for c in range(cols):
                dfs(r, c, root)

        return res
```

```csharp
using System.Collections.Generic;

public class Solution {
    public class TrieNode {
        public Dictionary<char, TrieNode> Children { get; } = new();
        // Storing the full word at the terminal node avoids rebuilding strings during DFS.
        public string? Word { get; set; } = null;
    }

    public IList<string> FindWords(char[][] board, string[] words) {
        if (board.Length == 0 || board[0].Length == 0 || words.Length == 0) {
            return new List<string>();
        }

        // 1. Build the Trie from all target words.
        TrieNode root = new();
        foreach (string w in words) {
            TrieNode curr = root;
            foreach (char c in w) {
                if (!curr.Children.ContainsKey(c)) {
                    curr.Children[c] = new TrieNode();
                }
                curr = curr.Children[c];
            }
            curr.Word = w;
        }

        List<string> res = new();
        int rows = board.Length, cols = board[0].Length;

        // 2. Launch lockstep grid-DFS + Trie traversal from every cell.
        for (int r = 0; r < rows; r++) {
            for (int c = 0; c < cols; c++) {
                Dfs(board, r, c, root, res);
            }
        }
        return res;
    }

    private void Dfs(char[][] board, int r, int c, TrieNode node, List<string> res) {
        if (r < 0 || c < 0 || r >= board.Length || c >= board[0].Length) {
            return;
        }

        char letter = board[r][c];
        // Prune immediately if cell is already in the current path ('#') or no Trie edge matches.
        if (letter == '#' || !node.Children.ContainsKey(letter)) {
            return;
        }

        TrieNode nextNode = node.Children[letter];
        if (nextNode.Word != null) {
            res.Add(nextNode.Word);
            // Clear Word to prevent duplicate entries if the same word appears along multiple paths.
            // Do NOT return early: this word may be a prefix of a longer word (e.g., "app" -> "apple").
            nextNode.Word = null;
        }

        // Mark visited in-place to keep auxiliary space at O(L) stack depth.
        board[r][c] = '#';

        Dfs(board, r + 1, c, nextNode, res);
        Dfs(board, r - 1, c, nextNode, res);
        Dfs(board, r, c + 1, nextNode, res);
        Dfs(board, r, c - 1, nextNode, res);

        // Backtrack: restore the original character so other paths can use this cell.
        board[r][c] = letter;
    }
}
```

### Complexity Analysis

* **Time Complexity:** `O(W * L + M * N * 4 * 3^(L - 1))` (often simplified to `O(M * N * 4^L)`), where `W` is the number of words, `L` is the maximum word length, and `M * N` is the grid size. The first cell has up to 4 neighbors and each subsequent step has at most 3 unvisited neighbors, heavily pruned in practice by the Trie.
* **Auxiliary Space:** `O(W * L)` for the Trie plus `O(L)` for the recursion call stack (in-place `'#'` marking avoids an extra visited set).
* **Output Space:** `O(W * L)` to store all matched words in `res`.

### Concrete Edge-Case Dry Runs

1. **Empty board or empty `words`:** The initial guard clause returns `[]` immediately before building a Trie or indexing `board[0]`.
2. **Duplicate word paths on the board:** If `"aba"` can be traced in two different places, the first trace records `"aba"` and sets `nextNode.Word = null`. The second trace still walks the path (in case `"abacus"` exists), but does not add `"aba"` again.
3. **Word-as-prefix-of-longer-word (`"app"` and `"apple"`):** When `"app"` is matched, we record it and continue recursing into neighbors, allowing `"apple"` to be discovered on the same path.

### Drill Problems
* [LeetCode 212: Word Search II] (Hard)
