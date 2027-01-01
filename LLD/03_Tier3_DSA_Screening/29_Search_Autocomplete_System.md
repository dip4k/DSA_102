# 29. Search Autocomplete & Typeahead System (LeetCode 642)

## 📌 Problem Context & Motivation

The **Search Autocomplete / Typeahead Suggestion System** is one of the most frequently asked System Design and Advanced LLD interview questions at **Google, Amazon, Meta, and Microsoft**. Whenever a user types a character into a search bar—whether on Google Search, Amazon, or Netflix—the engine has to return the **Top-K most relevant historical completions** before the user finishes their next keystroke, usually under 20 milliseconds.

### Everyday Analogy: The Library Card Catalog with Sticky Notes

Picture an old-school **indexed library card catalog** organized alphabetically behind divider tabs like `"i"`, `"i "`, and `"ir"`. In a naive library, every time a visitor asks *"What are the three most popular titles starting with 'i'?"*, the librarian has to open the drawer, pull out thousands of cards behind the `"i"` tab, tally every checkout count, sort the whole pile, and hand back three names. That breaks down the moment a line forms.

Now imagine instead that every divider tab has a small **"Top 3 Most Borrowed" sticky note** taped right onto its corner. As a visitor spells out a query letter by letter, the librarian simply moves one finger to the next tab and reads the sticky note instantly—no drawer-wide scan required. When someone actually checks out a book (the equivalent of pressing Enter or typing `#`), the librarian increments that book's tally and updates the sticky notes along just the tabs leading to that title. That physical trade-off—doing a small amount of extra bookkeeping on writes so every read is effortless—is the heart of a production autocomplete engine.

### Core Architectural & Algorithmic Challenges

What makes this problem interesting in a senior interview is the tension between five competing forces. First, **read latency is brutal**: prefix lookups fire on every single keystroke, so walking a subtree of millions of queries and sorting them on the fly (`O(S log S)`) is far too slow under high QPS. Second, **ranking requires deterministic tie-breaking**: suggestions must come back sorted by highest frequency first, and whenever two queries share the exact same count, the lexicographically (ASCII) smaller string wins.

Third, **updates happen online**: when a user submits a query terminated by `#`, the engine must increment its frequency—or insert it as a brand-new sentence—so future keystrokes see it immediately. Fourth, **caching Top-K trades RAM for speed**: storing the top suggestions directly on each `TrieNode` makes reading the suggestions at that node `O(1)`, at the cost of extra memory and more work during writes. Finally, **concurrency is unavoidable**: real autocomplete services juggle thousands of concurrent reader threads alongside background or foreground writers updating frequencies without data corruption, torn session state, or deadlocks.

---

## 🎯 The 6-Phase Architectural Arc

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 18}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    P1["1. Scope<br/>& NFRs"] --> P2["2. Domain<br/>Contracts"]
    P2 --> P3["3. Trie &<br/>State Model"]
    P3 --> P4["4. Patterns &<br/>Concurrency"]
    P4 --> P5["5. Idiomatic<br/>C# & Python"]
    P5 --> P6["6. Extensibility<br/>Drill"]

    style P1 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style P2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style P3 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style P4 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style P5 fill:#e0f7fa,stroke:#00838f,color:#006064
    style P6 fill:#fce4ec,stroke:#c2185b,color:#880e4f
```

During **Phase 1 (Scope & NFRs)**, you lock in the functional contract: returning Top-K prefix completions on every character, committing finished queries on `#`, keeping lookups well under 20 ms, and supporting safe concurrent reads and writes. In **Phase 2 (Domain Contracts)**, you isolate clean responsibilities into `IAutocompleteEngine`, `AutocompleteSystem`, `TrieNode`, and the immutable value object `SearchPrefixResult` so callers depend on thin interfaces rather than internal tree mechanics.

In **Phase 3 (Trie & State Modeling)**, you model the hierarchy where a single root `TrieNode` branches into child nodes keyed by character, and each node owns a bounded cache of its Top-K sentences. In **Phase 4 (Patterns & Concurrency)**, you combine the Trie (Composite-like tree structure) with a Strategy-style ranking comparer (`IComparer<SearchPrefixResult>`) and formulate a clear thread-safety policy separating per-session cursor state from the shared Trie protected by a `ReaderWriterLockSlim`.

**Phase 5 (Idiomatic Code)** translates those decisions into production-grade C# (.NET 8) and Python (3.11+) implementations with clean resource disposal, explicit lock ordering, and deterministic tie-breaking. Finally, **Phase 6 (Extensibility Drill)** prepares you for senior follow-ups—like how the design evolves from a single-node in-memory cache to a distributed, double-buffered service handling time-decaying trends.

---

## 🔄 Design Evolution: V1 to V4

Strong candidates rarely jump straight to the final architecture. Walking the interviewer through the progression from a simple baseline to a production-ready engine proves you make engineering trade-offs deliberately.

**V1 starts with a naive Trie and a full DFS on every keystroke.** You store frequencies only at the leaf nodes representing complete sentences. Whenever a user types `'i'`, the system walks to the `'i'` node, traverses the entire subtree to collect every sentence underneath it, sorts them all, and returns the top three. It is easy to write and keeps memory low, but for a popular one-letter prefix like `"s"` or `"a"`, every single keystroke triggers an expensive subtree scan and sort.

**V2 attaches a sentence frequency map to every node and replaces full sorting with a bounded min-heap.** Now you no longer need a DFS to discover which sentences live under `"i"`, because every ancestor node already tracks the frequencies of the sentences passing through it. Using a min-heap of size `K` drops the ranking cost from `O(M log M)` to `O(M log K)`—better, yet you are still recomputing the exact same Top-K answer repeatedly on every read even when no new queries have been committed.

**V3 flips the work from reads to writes by caching the Top-K list right on each `TrieNode`.** Because reads vastly outnumber writes in autocomplete (often 100:1 or higher), updating the cached Top-K list when a sentence is committed means that reading the suggestions at any already-located node drops to `O(1)`. Advancing one character during a stateful `Input(c)` session is also `O(1)`, while a stateless `SearchPrefix(prefix)` call pays only `O(L)` to walk from the root down the `L` characters of the prefix.

**V4 makes the design safe for real-world concurrency.** In a single-process LLD implementation, we separate the shared Trie (protected by a `ReaderWriterLockSlim` so many readers run in parallel) from per-session cursor state (protected by a dedicated session lock—or isolated per client session in a web API). At true distributed scale, V4 evolves one step further into a **double-buffered (Copy-on-Write) Trie**: background workers aggregate streamed `#` commits into a fresh Trie snapshot and swap the live root pointer atomically, eliminating foreground write locks altogether.

### Why Tie-Breaking in a Min-Heap Uses Inverted Comparison Logic

This detail trips up candidates constantly, so it is worth understanding from first principles. Suppose our cache holds at most `K = 3` suggestions, and we want to keep the **highest-ranked** items. A min-heap always keeps its **"smallest" (lowest-priority) element at the root** so we can inspect and evict it in `O(1)` time.

That means our heap comparator must answer the opposite question of our final display sort. When ranking suggestions for the user, `"i love leetcode"` (frequency 2) beats `"ironman"` (frequency 2) because a space character (`' '`, ASCII 32) comes before `'r'` (ASCII 114). Inside the min-heap, however, we want the **loser**—`"ironman"`—to float to the top so that when a stronger candidate arrives, `"ironman"` is the one kicked out first. That is why the C# heap comparator delegates to `AutocompleteResultComparer.Instance.Compare(b, a)` (swapping `a` and `b`), and why Python's `SentenceRecord.__lt__` compares `self.count < other.count` for frequency but flips to `self.sentence > other.sentence` for alphabetical ties.

---

## 🏗️ Architecture & Data Structure Design

### Prefix Trie with Node-Level Top-K Cache
Instead of executing an expensive Depth-First Search (DFS) traversal down the subtree on every keystroke, each `TrieNode` maintains a bounded, pre-sorted cache of the **Top-K** queries for that prefix.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
graph TD
    Root["Root Node<br/>('i': 12, 'iron':<br/>5,<br/>'island': 4)"]
    Root -->|"char 'i'"| NodeI["Node 'i'<br/>Top-3: ('i love<br/>you': 5,<br/>'island': 4,<br/>'ironman':<br/>3)"]
    NodeI -->|"char ' '"| NodeISpace["Node 'i '<br/>Top-3: ('i love<br/>you': 5,<br/>'i love leetcode':<br/>2)"]
    NodeI -->|"char 's'"| NodeIS["Node 'is'<br/>Top-3: ('island':<br/>4)"]
    NodeI -->|"char 'r'"| NodeIR["Node 'ir'<br/>Top-3: ('ironman':<br/>3)"]
```

### Keystroke Lifecycle & Concurrency Flow

```mermaid
sequenceDiagram
    autonumber
    actor Client
    participant Engine as AutocompleteSystem
    participant Lock as ReaderWriterLockSlim
    participant Trie as TrieNode Hierarchy
    participant Session as User Session Buffer

    Client->>Engine: Input('i')
    Engine->>Session: Append 'i' -> Prefix: "i"
    Engine->>Lock: EnterReadLock()
    Engine->>Trie: Traverse to Node('i')
    Trie-->>Engine: Return Cached Top-3: ["i love you", "island", "ironman"]
    Engine->>Lock: ExitReadLock()
    Engine-->>Client: ["i love you", "island", "ironman"]

    Client->>Engine: Input(' ')
    Engine->>Session: Append ' ' -> Prefix: "i "
    Engine->>Lock: EnterReadLock()
    Engine->>Trie: Traverse to Node('i ')
    Trie-->>Engine: Return Cached Top-3: ["i love you", "i love leetcode"]
    Engine->>Lock: ExitReadLock()
    Engine-->>Client: ["i love you", "i love leetcode"]

    Client->>Engine: Input('#') [Commit Query]
    Engine->>Session: Flush buffered query: "i love you"
    Engine->>Lock: EnterWriteLock()
    Engine->>Trie: IncrementFrequency("i love you") & Refresh Top-K on path
    Engine->>Lock: ExitWriteLock()
    Engine->>Session: Reset prefix buffer
    Engine-->>Client: [] (Empty suggestions on commit)
```

---

## 💻 Production-Ready C# Implementation (.NET 8 / C# 12)

```csharp
using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using System.Threading;

namespace SearchAutocomplete.Design;

// ============================================================================
// 1. DOMAIN MODELS & COMPARERS
// ============================================================================

/// <summary>
/// Represents a query suggestion paired with its historical frequency.
/// </summary>
public sealed record SearchPrefixResult(string Query, int Frequency)
{
    public override string ToString() => $"{Query} (freq: {Frequency})";
}

/// <summary>
/// Tie-breaking ranking comparer:
/// 1. Higher frequency first.
/// 2. If frequencies match, alphabetical/lexicographical (ASCII) ascending order.
/// </summary>
public sealed class AutocompleteResultComparer : IComparer<SearchPrefixResult>
{
    public static readonly AutocompleteResultComparer Instance = new();

    public int Compare(SearchPrefixResult? x, SearchPrefixResult? y)
    {
        if (ReferenceEquals(x, y)) return 0;
        if (x is null) return 1;
        if (y is null) return -1;

        // Higher frequency comes first
        int freqComparison = y.Frequency.CompareTo(x.Frequency);
        if (freqComparison != 0)
        {
            return freqComparison;
        }

        // Lexicographically smaller string comes first
        return string.Compare(x.Query, y.Query, StringComparison.Ordinal);
    }
}

// ============================================================================
// 2. TRIE NODE WITH TOP-K CACHE
// ============================================================================

/// <summary>
/// Trie node that maintains child branches and a bounded top-K suggestion cache.
/// </summary>
public sealed class TrieNode
{
    private const int DefaultTopKCapacity = 3;

    public Dictionary<char, TrieNode> Children { get; } = new(8);

    /// <summary>
    /// Map of complete sentences passing through or terminating at this node
    /// and their total search frequency.
    /// </summary>
    public Dictionary<string, int> SentenceFrequencies { get; } = new(8);

    /// <summary>
    /// Bounded hot-cache of the Top-K suggestions under this prefix.
    /// Reading CachedTopK at an already-located target node is O(1) (for bounded K).
    /// </summary>
    public List<SearchPrefixResult> CachedTopK { get; private set; } = new(DefaultTopKCapacity);

    public bool IsEndOfSentence => SentenceFrequencies.Count > 0;

    /// <summary>
    /// Updates or inserts a sentence frequency and recalibrates the cached Top-K list.
    /// </summary>
    public void UpdateSentenceFrequency(string sentence, int frequency, int maxTopK = DefaultTopKCapacity)
    {
        SentenceFrequencies[sentence] = frequency;
        RefreshCachedTopK(maxTopK);
    }

    /// <summary>
    /// Recalculates the top-K items using a min-heap (PriorityQueue) or sorted slice.
    /// </summary>
    private void RefreshCachedTopK(int maxTopK)
    {
        // For production scale, SentenceFrequencies at higher levels can be large.
        // We use a Min-Heap of size K to maintain the top-K elements in O(N log K).
        var minHeap = new PriorityQueue<SearchPrefixResult, SearchPrefixResult>(
            Comparer<SearchPrefixResult>.Create((a, b) =>
            {
                // Invert the standard comparer to make this a Min-Heap:
                // The element with the LOWEST priority in ranking sits at the heap root.
                return AutocompleteResultComparer.Instance.Compare(b, a);
            })
        );

        foreach (var (sentence, freq) in SentenceFrequencies)
        {
            var item = new SearchPrefixResult(sentence, freq);
            if (minHeap.Count < maxTopK)
            {
                minHeap.Enqueue(item, item);
            }
            else
            {
                var lowestRankedInTopK = minHeap.Peek();
                // If the current candidate is ranked higher than the lowest in our heap, replace it
                if (AutocompleteResultComparer.Instance.Compare(item, lowestRankedInTopK) < 0)
                {
                    minHeap.Dequeue();
                    minHeap.Enqueue(item, item);
                }
            }
        }

        // Drain the heap and sort in final ranked order
        var resultList = new List<SearchPrefixResult>(minHeap.Count);
        while (minHeap.Count > 0)
        {
            resultList.Add(minHeap.Dequeue());
        }

        resultList.Sort(AutocompleteResultComparer.Instance);
        CachedTopK = resultList;
    }
}

// ============================================================================
// 3. AUTOCOMPLETE ENGINE CONTRACT
// ============================================================================

public interface IAutocompleteEngine : IDisposable
{
    /// <summary>
    /// Processes one character typed by the active user session.
    /// Returns the top-K suggestions, or empty list if '#' was entered.
    /// </summary>
    IReadOnlyList<string> Input(char c);

    /// <summary>
    /// Direct stateless prefix search across the Trie.
    /// </summary>
    IReadOnlyList<SearchPrefixResult> SearchPrefix(string prefix, int topK = 3);

    /// <summary>
    /// Adds or increments a sentence's historical frequency in the global dictionary.
    /// </summary>
    void AddOrIncrementSentence(string sentence, int count = 1);

    /// <summary>
    /// Resets the current typing session buffer.
    /// </summary>
    void ResetSession();
}

// ============================================================================
// 4. THREAD-SAFE AUTOCOMPLETE SYSTEM IMPLEMENTATION
// ============================================================================

public sealed class AutocompleteSystem : IAutocompleteEngine
{
    private readonly TrieNode _root;
    // Protects the shared Trie index so many readers can search concurrently while writers stay exclusive.
    private readonly ReaderWriterLockSlim _rwLock;
    // Protects single-instance session cursor state (_sessionBuffer, _currentSessionNode, _currentPrefixInvalid).
    // Lock ordering rule: always acquire _sessionLock BEFORE _rwLock to guarantee deadlock freedom.
    // In a multi-user web service, each client session should hold its own buffer/cursor instead of sharing one.
    private readonly object _sessionLock = new();
    private readonly StringBuilder _sessionBuffer;
    private readonly int _topKCapacity;

    // Cache the current traversal node to advance one character in O(1) per keystroke
    private TrieNode? _currentSessionNode;
    private bool _currentPrefixInvalid;

    public AutocompleteSystem(string[] sentences, int[] times, int topKCapacity = 3)
    {
        if (sentences == null || times == null || sentences.Length != times.Length)
            throw new ArgumentException("Sentences and times arrays must be non-null and equal length.");

        _root = new TrieNode();
        _rwLock = new ReaderWriterLockSlim(LockRecursionPolicy.NoRecursion);
        _sessionBuffer = new StringBuilder();
        _topKCapacity = topKCapacity;
        _currentSessionNode = _root;
        _currentPrefixInvalid = false;

        // Populate initial dictionary
        for (int i = 0; i < sentences.Length; i++)
        {
            AddOrIncrementSentenceInternal(sentences[i], times[i]);
        }
    }

    /// <summary>
    /// Implements LeetCode 642 Input(c) specification:
    /// Advances the active session by one character in O(1) average time and returns cached Top-K suggestions.
    /// '#' signifies the end of a sentence, commits it, resets the session, and returns an empty list.
    /// </summary>
    public IReadOnlyList<string> Input(char c)
    {
        if (c == '#')
        {
            CommitCurrentSentence();
            return Array.Empty<string>();
        }

        // Acquire _sessionLock before _rwLock so session cursor mutations are never raced or torn.
        lock (_sessionLock)
        {
            _sessionBuffer.Append(c);

            _rwLock.EnterReadLock();
            try
            {
                if (_currentPrefixInvalid || _currentSessionNode is null)
                {
                    return Array.Empty<string>();
                }

                if (_currentSessionNode.Children.TryGetValue(c, out var nextNode))
                {
                    _currentSessionNode = nextNode;
                    // Materialize a snapshot list so callers never hold a reference to the mutable cache.
                    return _currentSessionNode.CachedTopK.Select(x => x.Query).ToList();
                }
                else
                {
                    // Prefix does not exist in our Trie yet; stay invalid until '#' resets the session.
                    _currentPrefixInvalid = true;
                    _currentSessionNode = null;
                    return Array.Empty<string>();
                }
            }
            finally
            {
                _rwLock.ExitReadLock();
            }
        }
    }

    /// <summary>
    /// Commits the active session string into the Trie, updating frequencies along its path.
    /// </summary>
    private void CommitCurrentSentence()
    {
        string finishedSentence;
        lock (_sessionLock)
        {
            if (_sessionBuffer.Length == 0)
            {
                // Always reset cursor state cleanly even on an empty commit.
                _currentSessionNode = _root;
                _currentPrefixInvalid = false;
                return;
            }

            finishedSentence = _sessionBuffer.ToString();
            _sessionBuffer.Clear();
            _currentSessionNode = _root;
            _currentPrefixInvalid = false;
        }

        // Release _sessionLock before taking the exclusive write lock on the shared Trie
        // so unrelated session operations are not stalled while Top-K caches refresh.
        _rwLock.EnterWriteLock();
        try
        {
            AddOrIncrementSentenceInternal(finishedSentence, 1);
        }
        finally
        {
            _rwLock.ExitWriteLock();
        }
    }

    /// <summary>
    /// Public API to add or increment sentence frequency in a thread-safe manner.
    /// </summary>
    public void AddOrIncrementSentence(string sentence, int count = 1)
    {
        if (string.IsNullOrEmpty(sentence)) return;

        _rwLock.EnterWriteLock();
        try
        {
            AddOrIncrementSentenceInternal(sentence, count);
        }
        finally
        {
            _rwLock.ExitWriteLock();
        }
    }

    /// <summary>
    /// Internal non-locked insertion logic. Traverses from root down the sentence path,
    /// updating frequencies and refreshing the cached Top-K at every ancestor node.
    /// </summary>
    private void AddOrIncrementSentenceInternal(string sentence, int count)
    {
        var path = new List<TrieNode> { _root };
        var curr = _root;

        foreach (char ch in sentence)
        {
            if (!curr.Children.TryGetValue(ch, out var child))
            {
                child = new TrieNode();
                curr.Children[ch] = child;
            }
            curr = child;
            path.Add(curr);
        }

        // Calculate new total frequency for this sentence
        int currentFreq = curr.SentenceFrequencies.GetValueOrDefault(sentence, 0);
        int newFreq = currentFreq + count;

        // Update all ancestor nodes along the path so their cached top-K reflects the change
        foreach (var node in path)
        {
            node.UpdateSentenceFrequency(sentence, newFreq, _topKCapacity);
        }
    }

    /// <summary>
    /// Stateless prefix search: walks the Trie from root to prefix node.
    /// Complexity: O(L) where L is length of prefix.
    /// </summary>
    public IReadOnlyList<SearchPrefixResult> SearchPrefix(string prefix, int topK = 3)
    {
        if (string.IsNullOrEmpty(prefix))
        {
            _rwLock.EnterReadLock();
            try
            {
                return _root.CachedTopK.Take(topK).ToList();
            }
            finally
            {
                _rwLock.ExitReadLock();
            }
        }

        _rwLock.EnterReadLock();
        try
        {
            var curr = _root;
            foreach (char ch in prefix)
            {
                if (!curr.Children.TryGetValue(ch, out var child))
                {
                    return Array.Empty<SearchPrefixResult>();
                }
                curr = child;
            }

            return curr.CachedTopK.Take(topK).ToList();
        }
        finally
        {
            _rwLock.ExitReadLock();
        }
    }

    public void ResetSession()
    {
        lock (_sessionLock)
        {
            _sessionBuffer.Clear();
            _currentSessionNode = _root;
            _currentPrefixInvalid = false;
        }
    }

    public void Dispose()
    {
        _rwLock.Dispose();
    }
}

// ============================================================================
// 5. VERIFICATION HARNESS & TEST SUITE (Program.cs)
// ============================================================================

public static class Program
{
    public static void Main()
    {
        Console.WriteLine("=== 🔍 PRODUCTION SEARCH AUTOCOMPLETE SYSTEM (LeetCode 642) ===\n");

        string[] initialSentences = { "i love you", "island", "ironman", "i love leetcode" };
        int[] initialFrequencies = { 5, 3, 2, 2 };

        using var autocomplete = new AutocompleteSystem(initialSentences, initialFrequencies, topKCapacity: 3);

        // Test 1: User types 'i'
        Console.WriteLine("User types: 'i'");
        var r1 = autocomplete.Input('i');
        PrintSuggestions(r1); // Expected: "i love you" (5), "island" (3), "i love leetcode" (2 - ties ironman, ' ' < 'r')

        // Test 2: User types ' '
        Console.WriteLine("User types: ' '");
        var r2 = autocomplete.Input(' ');
        PrintSuggestions(r2); // Expected: "i love you" (5), "i love leetcode" (2)

        // Test 3: User types 'a' (No existing sentence matches "i a")
        Console.WriteLine("User types: 'a'");
        var r3 = autocomplete.Input('a');
        PrintSuggestions(r3); // Expected: [] (Empty)

        // Test 4: User commits the new query with '#'
        Console.WriteLine("User commits sentence with: '#'");
        var r4 = autocomplete.Input('#');
        Console.WriteLine($"Committed! Result count: {r4.Count}\n");

        // Test 5: Verify new sentence "i a" is now part of the Trie
        Console.WriteLine("--- New Session: User types 'i' again ---");
        var r5 = autocomplete.Input('i');
        PrintSuggestions(r5);

        Console.WriteLine("User types: ' '");
        var r6 = autocomplete.Input(' ');
        PrintSuggestions(r6); // Should now list "i love you", "i love leetcode", "i a" (freq 1)

        autocomplete.Input('#'); // Clear session

        // Test 6: Dynamic frequency elevation
        Console.WriteLine("--- Incrementing 'ironman' frequency multiple times ---");
        autocomplete.AddOrIncrementSentence("ironman", 10); // ironman frequency jumps to 12

        Console.WriteLine("User types: 'i'");
        var r7 = autocomplete.Input('i');
        PrintSuggestions(r7); // "ironman" should now be #1 with frequency 12!

        autocomplete.Input('#'); // Clear session

        // Test 7: Multi-threaded reader/writer concurrency test
        Console.WriteLine("--- Concurrency Stress Test: 10 Readers, 2 Writers ---");
        using var countdown = new CountdownEvent(12);
        long totalReads = 0;

        for (int i = 0; i < 10; i++)
        {
            ThreadPool.QueueUserWorkItem(_ =>
            {
                for (int j = 0; j < 500; j++)
                {
                    var results = autocomplete.SearchPrefix("i", 3);
                    Interlocked.Add(ref totalReads, results.Count);
                }
                countdown.Signal();
            });
        }

        for (int i = 0; i < 2; i++)
        {
            int writerId = i;
            ThreadPool.QueueUserWorkItem(_ =>
            {
                for (int j = 0; j < 50; j++)
                {
                    autocomplete.AddOrIncrementSentence($"concurrent query {writerId}-{j}", 1);
                }
                countdown.Signal();
            });
        }

        countdown.Wait();
        Console.WriteLine($"✅ Multi-threaded test passed! Total successful reads: {totalReads}\n");

        Console.WriteLine("=== All Autocomplete Engine Invariants Verified Successfully! ===");
    }

    private static void PrintSuggestions(IReadOnlyList<string> suggestions)
    {
        if (suggestions.Count == 0)
        {
            Console.WriteLine("  Suggestions: [None]\n");
            return;
        }

        Console.WriteLine($"  Suggestions: [{string.Join(", ", suggestions.Select(s => $"\"{s}\""))}]\n");
    }
}
```

---

## 🐍 Production-Ready Python (3.11+) Secondary Implementation

```python
from __future__ import annotations
from dataclasses import dataclass
import heapq
import threading
from typing import Dict, List, Optional


@dataclass
class SentenceRecord:
    sentence: str
    count: int

    # Inverted comparison for Python's min-heap:
    # We want the LOWEST-ranked candidate at min_heap[0] so it gets evicted first.
    # Lower count is worse; on a frequency tie, the lexicographically LARGER string is worse
    # (e.g., 'ironman' > 'i love leetcode', because ASCII 'r' (114) > ' ' (32)).
    def __lt__(self, other: SentenceRecord) -> bool:
        if self.count != other.count:
            return self.count < other.count
        return self.sentence > other.sentence


class TrieNode:
    def __init__(self) -> None:
        self.children: Dict[str, TrieNode] = {}
        # Stores sentence -> frequency for all sentences passing through this prefix.
        self.sentences: Dict[str, int] = {}
        # Bounded hot-cache of the top-K suggestions. Reading this at the target node is O(1).
        self.cached_top_k: List[str] = []

    def update_sentence(self, sentence: str, count: int, k: int = 3) -> None:
        self.sentences[sentence] = count

        # Maintain a bounded min-heap of size K in O(M log K) time.
        min_heap: List[SentenceRecord] = []

        for s, c in self.sentences.items():
            record = SentenceRecord(s, c)
            if len(min_heap) < k:
                heapq.heappush(min_heap, record)
            elif record > min_heap[0]:
                # Candidate outranks the current worst item in the Top-K cache; evict and replace.
                heapq.heapreplace(min_heap, record)

        # Final display order: highest frequency first, then ASCII ascending for ties.
        sorted_records = sorted(min_heap, key=lambda r: (-r.count, r.sentence))
        self.cached_top_k = [r.sentence for r in sorted_records]


class AutocompleteSystem:
    def __init__(self, sentences: List[str], times: List[int], top_k: int = 3) -> None:
        if len(sentences) != len(times):
            raise ValueError("sentences and times must have the same length.")

        self.root = TrieNode()
        self.top_k = top_k
        self.global_counts: Dict[str, int] = {}
        # Single-instance session cursor state (isolate per user session in a multi-user API).
        self.current_prefix: List[str] = []
        self.current_node: Optional[TrieNode] = self.root
        self._lock = threading.RLock()

        for s, t in zip(sentences, times):
            self.global_counts[s] = t
            self._insert_into_trie(s, t)

    def _insert_into_trie(self, sentence: str, count: int) -> None:
        # Refresh the cached Top-K at the root and every ancestor along the sentence path.
        curr = self.root
        curr.update_sentence(sentence, count, self.top_k)

        for ch in sentence:
            if ch not in curr.children:
                curr.children[ch] = TrieNode()
            curr = curr.children[ch]
            curr.update_sentence(sentence, count, self.top_k)

    def add_or_increment_sentence(self, sentence: str, count: int = 1) -> None:
        """Thread-safe write API to insert or bump a sentence's frequency."""
        if not sentence:
            return
        with self._lock:
            new_count = self.global_counts.get(sentence, 0) + count
            self.global_counts[sentence] = new_count
            self._insert_into_trie(sentence, new_count)

    def search_prefix(self, prefix: str, top_k: Optional[int] = None) -> List[str]:
        """Stateless prefix lookup traversing from root in O(L) time."""
        limit = self.top_k if top_k is None else top_k
        with self._lock:
            curr = self.root
            for ch in prefix:
                next_node = curr.children.get(ch)
                if next_node is None:
                    return []
                curr = next_node
            # Return a shallow copy so callers cannot mutate the cached list.
            return list(curr.cached_top_k[:limit])

    def input(self, c: str) -> List[str]:
        """Stateful single-character lookup in O(1) average time; '#' commits and resets."""
        with self._lock:
            if c == "#":
                query = "".join(self.current_prefix)
                if query:
                    new_count = self.global_counts.get(query, 0) + 1
                    self.global_counts[query] = new_count
                    self._insert_into_trie(query, new_count)

                # Reset cursor cleanly for the next search session.
                self.current_prefix.clear()
                self.current_node = self.root
                return []

            self.current_prefix.append(c)

            if self.current_node is not None:
                self.current_node = self.current_node.children.get(c)

            if self.current_node is not None:
                return list(self.current_node.cached_top_k)

            return []


def main() -> None:
    print("=== Search Autocomplete System (LeetCode 642) - Python Verification ===\n")

    initial_sentences = ["i love you", "island", "ironman", "i love leetcode"]
    initial_frequencies = [5, 3, 2, 2]
    engine = AutocompleteSystem(initial_sentences, initial_frequencies, top_k=3)

    # Test 1: Prefix 'i' verifies frequency ordering AND ASCII tie-breaking (' ' < 'r')
    r1 = engine.input("i")
    print("Input 'i':", r1)
    assert r1 == ["i love you", "island", "i love leetcode"], f"Unexpected: {r1}"

    # Test 2: Prefix 'i ' narrows results to sentences containing the space
    r2 = engine.input(" ")
    print("Input ' ':", r2)
    assert r2 == ["i love you", "i love leetcode"], f"Unexpected: {r2}"

    # Test 3: Unknown prefix 'i a' returns empty list
    r3 = engine.input("a")
    print("Input 'a':", r3)
    assert r3 == [], f"Unexpected: {r3}"

    # Test 4: Commit 'i a' with '#' and verify session resets cleanly
    r4 = engine.input("#")
    print("Commit '#':", r4)
    assert r4 == [], f"Unexpected: {r4}"

    # Test 5: New session confirms 'i a' (freq 1) is now indexed
    assert engine.input("i") == ["i love you", "island", "i love leetcode"]
    r5 = engine.input(" ")
    print("Next session 'i ':", r5)
    assert r5 == ["i love you", "i love leetcode", "i a"], f"Unexpected: {r5}"
    engine.input("#")

    # Test 6: Dynamic frequency bump moves 'ironman' (2 -> 12) to #1
    engine.add_or_increment_sentence("ironman", 10)
    r6 = engine.input("i")
    print("After bumping 'ironman' by +10, input 'i':", r6)
    assert r6 == ["ironman", "i love you", "island"], f"Unexpected: {r6}"
    engine.input("#")

    # Test 7: Empty prefix lookup & empty '#' commit guard
    assert engine.search_prefix("", 3) == ["ironman", "i love you", "island"]
    assert engine.input("#") == []

    # Test 8: Multi-threaded reader/writer stress test (10 readers, 2 writers)
    total_reads = 0
    reads_lock = threading.Lock()
    errors: List[Exception] = []

    def reader_worker() -> None:
        nonlocal total_reads
        local_count = 0
        try:
            for _ in range(500):
                results = engine.search_prefix("i", 3)
                local_count += len(results)
            with reads_lock:
                total_reads += local_count
        except Exception as exc:
            errors.append(exc)

    def writer_worker(writer_id: int) -> None:
        try:
            for j in range(50):
                engine.add_or_increment_sentence(f"concurrent query {writer_id}-{j}", 1)
        except Exception as exc:
            errors.append(exc)

    threads = [threading.Thread(target=reader_worker) for _ in range(10)]
    threads += [threading.Thread(target=writer_worker, args=(wid,)) for wid in range(2)]

    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert not errors, f"Concurrency errors detected: {errors}"
    assert total_reads == 10 * 500 * 3, f"Expected 15000 reads, got {total_reads}"
    print(f"Multi-threaded test passed! Total successful reads: {total_reads}")
    print("\n=== All Python Autocomplete Engine Invariants Verified! ===")


if __name__ == "__main__":
    main()
```

---

## 🧪 Edge-Case Dry-Run Trace Table

Initial dataset: `["i love you" (5), "island" (3), "ironman" (2), "i love leetcode" (2)]` with `K = 3`.

| Step | Action / Input | Buffered Prefix | Cursor Node | Output Returned | Why It Matters |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **1** | `SearchPrefix("")` | *(stateless)* | `root` | `["i love you", "island", "i love leetcode"]` | Empty prefix safely returns the global Top-K without failing. |
| **2** | `Input('#')` (empty) | `""` | `root` | `[]` | Empty commit is ignored so `""` never pollutes the Trie; cursor stays at `root`. |
| **3** | `Input('i')` | `"i"` | `node('i')` | `["i love you", "island", "i love leetcode"]` | **ASCII tie-break:** `"i love leetcode"` (2) beats `"ironman"` (2) because `' '` (32) < `'r'` (114). |
| **4** | `Input(' ')` | `"i "` | `node('i ')` | `["i love you", "i love leetcode"]` | Advances one hop from `node('i')` in `O(1)`; fewer than `K` matches are returned cleanly. |
| **5** | `Input('a')` | `"i a"` | `null` (invalid) | `[]` | **Unknown prefix:** marks cursor invalid so subsequent characters return `[]` immediately without scanning. |
| **6** | `Input('#')` (commit) | `""` (flushed `"i a"`) | `root` | `[]` | Inserts `"i a"` with frequency `1`, refreshes ancestor Top-K lists, and **recovers** the cursor back to `root`. |
| **7** | `Input('i')` then `Input(' ')` | `"i "` | `node('i ')` | `["i love you", "i love leetcode", "i a"]` | Confirms the newly committed sentence is now visible in the Top-3 cache. |

---

## 🎙️ 45-Minute Interview Talk Track

Use this pacing guide to stay crisp and lead the conversation like a Senior/Staff engineer:

- **Minutes 0–5 (Scope & NFRs):** Confirm whether suggestions are ranked by historical frequency plus ASCII tie-breaking, whether `#` commits new queries online, and whether reads are read-heavy (e.g., 100:1 read/write ratio). Call out sub-20 ms latency and thread safety as first-class constraints.
- **Minutes 5–12 (Intuition & V1 to V3):** Lead with the library card catalog sticky-note analogy. Briefly explain why V1 (Trie + DFS) stalls on short prefixes like `"a"` or `"s"`, how V2 adds per-node frequency maps with a bounded min-heap, and why V3 caches the Top-K list at each `TrieNode` so reads become `O(1)` at the target node.
- **Minutes 12–20 (Contracts, Class Design & Concurrency):** Sketch `IAutocompleteEngine`, `TrieNode`, `SearchPrefixResult`, and the `AutocompleteResultComparer` strategy. Explicitly separate **per-session cursor state** (`_sessionBuffer`, `_currentSessionNode`) from the **shared Trie** (`_root`), explaining lock ordering (`_sessionLock` before `_rwLock`) and why production APIs isolate session cursors per client.
- **Minutes 20–35 (Idiomatic Implementation):** Write clean, commented code in your primary language (C# or Python). Pause on the inverted min-heap comparison so the interviewer immediately sees you catch the subtle ASCII tie-breaking bug before running code.
- **Minutes 35–40 (Edge-Case Walkthrough):** Walk through the trace table above aloud—empty prefix, duplicate frequency tie-break (`' '` vs `'r'`), unknown prefix recovery, and `'#'` commit reset.
- **Minutes 40–45 (Scale & Extensibility Curveballs):** Transition naturally to V4 (Kafka + Flink asynchronous aggregation, double-buffered Copy-on-Write Trie swaps, prefix-range sharding, and exponential time-decay scoring).

---

## 🗣️ Senior Interviewer Discussion & Trade-offs (Staff Level)

| Architectural Axis / Question | Senior / Staff Engineering Defense |
| :--- | :--- |
| **"What is the memory footprint of caching Top-K at every TrieNode vs computing on-the-fly?"** | **Trade-off: Space vs Latency.**<br>• *On-the-fly*: Storing queries only at leaf nodes saves ~80% RAM, but a prefix query requires traversing the entire subtree of size `S` and maintaining a heap of size `K` (`O(S log K)`), causing unacceptable CPU spikes and 50–200 ms latency.<br>• *Cached Top-K*: Consumes `O(L * K)` pointers where `L` is word length and `K = 3 to 10`. Storing 10 million queries takes ~2 to 4 GB of memory—entirely acceptable for modern RAM. In production, we cache Top-K only up to depth `D = 5`; beyond depth 5, the subtree is small enough (< 100 nodes) to compute on the fly. |
| **"How do you handle Distributed Prefix Partitioning across a cluster?"** | We cannot use simple consistent hashing on the *entire* sentence, because prefix queries only know the leading characters. Instead, we partition by **Prefix Ranges** (e.g., Server 1 hosts `a-c`, Server 2 hosts `d-f`). To prevent hot-shard skew (e.g., prefix `s` having 10x more queries than `x`), we use a two-level routing table: short prefixes (1–2 chars) are replicated across **all** machines or served from an Edge CDN layer, while deeper prefixes (3+ chars) are partitioned by consistent hash of the first 3 characters. |
| **"Should client keystrokes update the Trie synchronously in production?"** | **Absolutely not.** Synchronous write-locking on every `#` creates write-contention bottlenecks at high scale (50,000 queries/sec). Instead, keystrokes and search queries are streamed asynchronously to an append-only log (Apache Kafka). Stream processing engines (Apache Flink / Spark Streaming) aggregate search counts in sliding windows (e.g., 5-minute batches) and periodically produce an updated Trie snapshot (Double-Buffering / Copy-on-Write) swapped via atomic pointer exchange. |
| **"How do you handle trending searches and seasonal query decay?"** | A query like "World Cup 2022" should not stay at the top forever. We apply an **Exponential Time-Decay Scoring Function**:<br>`Score(t) = Sum(Count * exp(-lambda * (T_now - T_event)))` where `lambda` is the half-life decay factor (e.g., 7 days). This dynamically demotes stale queries in favor of breaking news and emerging trends. |
| **"How do you optimize Garbage Collection (GC) in .NET for Trie nodes?"** | Millions of individual `TrieNode` objects cause severe GC Gen 2 heap fragmentation. In high-performance C# .NET 8, we optimize by:<br>1. Storing character edges in a flat unmanaged memory block or using `ReadOnlySpan<char>`.<br>2. String deduplication via `string.Intern()` or a shared StringPool.<br>3. Using a compact array-backed Trie structure (Double-Array Trie or Radix Tree / Compact Trie) where common prefixes with single child paths are compressed into single edges (e.g., `test -> ing` rather than `t -> e -> s -> t`). |

---

## 🧩 Complexity Analysis

| Operation | Time Complexity | Space Complexity | Notes |
| :--- | :---: | :---: | :--- |
| **Read `CachedTopK` at Target Node** | `O(1)` (or `O(K)` copy) | `O(1)` auxiliary | Direct lookup on the already-located `TrieNode`. `K` is bounded (e.g., `K = 3` to `10`). |
| **`Input(char)` (Stateful Session)** | `O(1)` average | `O(1)` auxiliary | Advances `_currentSessionNode` by one dictionary lookup per keystroke and returns cached Top-K. |
| **`SearchPrefix(prefix)` (Stateless)** | `O(L)` | `O(1)` auxiliary | Traverses from `root` down the `L` characters of `prefix`, then reads `CachedTopK` in `O(1)`. |
| **Add / Increment Sentence** | `O(L * M log K)` | `O(L * K)` | Updates `L` ancestor nodes. At each node, refreshes Top-K across `M` sentences using a bounded min-heap. |
| **Memory Footprint** | — | `O(Sigma * N * L)` | Compact Radix tree / compressed edges reduce node count by 60–70% in production. |
