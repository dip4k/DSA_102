# 💻 Week 15 Extended C# Complete Reference (.NET 8/9)

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [🐍 Python Complete Reference](Week_15_Extended_Python_Complete.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
>
> 💡 **Instructor Note:** *In a live FAANG interview, clean algorithmic thinking matters just as much as writing fast code. This guide walks through all six core Week 15 patterns using modern, memory-conscious C# (`ReadOnlySpan<char>`, explicit bounds guards, and zero unnecessary allocations) while giving you the everyday intuition, invariants, and trade-offs you need to explain every line out loud.*

---

## 🧱 Production-Grade C# Implementation Blueprint

Week 15 brings together two high-leverage problem families that regularly appear in Senior and Staff interviews: **linear-time string matching / logarithmic range queries** and **network flow / bipartite matching**. Rather than jumping straight into terse templates, each section below follows the same interview-ready rhythm: an everyday physical analogy, the **Naive -> Bottleneck -> Optimal** progression, fully commented C# code, and a quick look at parity with our [Python Complete Reference](Week_15_Extended_Python_Complete.md).

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Q["🎯 What is the core task?"] --> S{"String / Subarray?"}
    S -->|"Exact substring match"| Z["🔍 Z-Algorithm<br/>O(N + M) time"]
    S -->|"Prefix / range sum + point update"| BIT["📒 Fenwick or Segment Tree<br/>O(log N) per op"]
    Q --> G{"Graph / Assignment?"}
    G -->|"Max flow or Min-Cut"| F{"Dense / unit / bipartite?"}
    F -->|"Simple graph or interview draft"| EK["🚿 Edmonds-Karp (BFS)<br/>O(V * E^2)"]
    F -->|"Large or unit-capacity graph"| DN["🚦 Dinic's Algorithm<br/>O(E * sqrt(V)) unit"]
    G -->|"Pair left items to right items"| BM["🤝 Bipartite Matching<br/>Dinic reduction"]

    style Q fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style S fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style G fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style F fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Z fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style BIT fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style EK fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style DN fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style BM fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

> [!NOTE]
> **Quick Dual-Language Parity Check:** Both the C# and Python references implement the exact same six algorithms, with two deliberate API differences to keep in mind when switching languages:
>
> | Feature | C# Reference (this file) | Python Reference (`Week_15_Extended_Python_Complete.md`) |
> | :--- | :--- | :--- |
> | **Fenwick Tree indexing** | **1-based API** (`Add(1, delta)`, `PrefixSum(index)`, `QueryRange(left, right)`) | **0-based API** (`add(0, delta)`, `prefix_sum(index)`, `range_query(left, right)`) |
> | **Z-Algorithm separator** | `'\x01'` control-character sentinel | `"\x01"` control-character sentinel |
> | **Min-Cut extraction** | Focuses on max flow (`ComputeMaxFlow`) | Includes full `compute_max_flow_and_min_cut` returning `source_partition`, `sink_partition`, and `cut_edges` |

---

### Pattern 1: Z-Algorithm (Linear Exact String Matching)

**Everyday Analogy — A Sliding Stencil:** Imagine holding a transparent stencil of the string's opening characters (`prefix`) and sliding it across the text to see how far it lines up at each starting spot. Whenever you discover a long match window—a **Z-box** `[left, right]`—you do not need to squint at every character inside that window from scratch. Because the inside of the box is an exact copy of the opening prefix, you can peek back at the matching offset inside the prefix and copy that pre-measured answer immediately.

**Naive -> Bottleneck -> Optimal:**
- **Naive baseline:** Check every possible starting index in `text` and compare characters against `pattern` one by one. In the worst case (like searching `"aaaab"` inside `"aaaaaaaaaa..."`), that takes `O(N * M)` time.
- **Bottleneck:** When a comparison fails late in the pattern, the naive loop throws away everything it just learned about the overlapping characters and re-reads them from zero.
- **Optimal shift:** Concatenate `pattern + sentinel + text` and compute the Z-array in a single left-to-right pass. By maintaining the rightmost known prefix match `[left, right]`, every character is extended past `right` at most once, collapsing total work to `O(N + M)` time and `O(N + M)` auxiliary space.

```csharp
using System;
using System.Collections.Generic;

namespace Week_15.Reference;

public static class ZAlgorithm
{
    // Non-printable ASCII sentinel matching Python's "\x01" separator.
    // Precondition: neither pattern nor text contains '\x01'.
    private const char Sentinel = '\x01';

    /// <summary>
    /// Computes the Z-array for span s in O(N) time and O(N) auxiliary space.
    /// z[i] is the length of the longest substring starting at s[i] that matches prefix s[0...].
    /// </summary>
    public static int[] BuildZArray(ReadOnlySpan<char> s)
    {
        int n = s.Length;
        int[] z = new int[n];
        if (n == 0) return z;

        // [left, right] tracks the rightmost substring known to match the prefix s[0...].
        int left = 0;
        int right = 0;

        for (int i = 1; i < n; i++)
        {
            if (i <= right)
            {
                // Why reuse z[i - left]? Because s[left..right] equals s[0..(right - left)],
                // so s[i..] shares the same opening characters as its mirror position (i - left).
                // We clamp to (right - i + 1) because we have not verified anything past `right` yet.
                z[i] = Math.Min(right - i + 1, z[i - left]);
            }

            // Expand only beyond the previously verified region (or from 0 if i > right).
            while (i + z[i] < n && s[z[i]] == s[i + z[i]])
            {
                z[i]++;
            }

            // If this match stretches past our old boundary, slide the Z-box forward.
            if (i + z[i] - 1 > right)
            {
                left = i;
                right = i + z[i] - 1;
            }
        }

        return z;
    }

    /// <summary>
    /// Finds all 0-indexed starting positions of pattern in text using Z-Algorithm.
    /// Time Complexity: O(N + M) | Auxiliary Space: O(N + M)
    /// Precondition: input strings should not contain '\x01'. If arbitrary Unicode/control
    /// characters are possible, replace Sentinel with a guaranteed-absent separator or verify
    /// matches without relying on a literal character sentinel.
    /// </summary>
    public static List<int> Search(string text, string pattern)
    {
        var matches = new List<int>();
        if (string.IsNullOrEmpty(pattern) || string.IsNullOrEmpty(text)) return matches;
        if (pattern.Length > text.Length) return matches;

        // Using '\x01' avoids colliding with ordinary text characters such as '$' in prices or regexes.
        string combined = string.Concat(pattern, Sentinel, text);
        int[] z = BuildZArray(combined.AsSpan());
        int m = pattern.Length;
        int offset = m + 1;

        for (int i = offset; i < combined.Length; i++)
        {
            // Because Sentinel cannot match any character in pattern or text,
            // z[i] reaches m if and only if text starting at (i - offset) equals pattern.
            if (z[i] == m)
            {
                matches.Add(i - offset);
            }
        }

        return matches;
    }
}
```

---

### Pattern 2: Fenwick Tree (Binary Indexed Tree)

**Everyday Analogy — Overlapping Ledger Tabs:** Picture an accountant's ledger where, instead of storing only individual daily sales or re-adding the entire book every Friday, each row has a sticky tab covering a power-of-two chunk of days ending on that row. Odd rows cover just 1 day, even rows like 2 and 6 cover 2 days, row 4 covers 4 days, and row 8 covers 8 days. To get a running total from day 1 to day `k`, you only peel off and add the handful of tabs that tile the range without overlap—never more than `log2(N)` additions.

**Naive -> Bottleneck -> Optimal:**
- **Naive baseline:** Store a plain array (`O(1)` updates, `O(N)` range sum) or a plain prefix-sum array (`O(N)` updates to rebuild suffixes, `O(1)` range sum).
- **Bottleneck:** When updates and range-sum queries are interleaved heavily, whichever operation is linear becomes the performance wall.
- **Optimal shift:** A Fenwick Tree splits the responsibility cleanly in the middle. Using two's-complement bit math, every update and every prefix query walks across at most `log2(N)` buckets, giving `O(log N)` for both point updates and prefix/range sums in just `O(N)` memory.

> [!IMPORTANT]
> **Indexing Parity Note (C# vs Python):** The C# `FenwickTree` below exposes a **1-based public API** (`index` in `[1 ... Size]`) so the bit formula `i & -i` maps directly to array slots without extra `+1` / `-1` conversions. By contrast, our [Python `FenwickTree`](Week_15_Extended_Python_Complete.md) exposes a **0-based public API** (`index` in `[0 ... n - 1]`) and shifts internally via `i = index + 1`. Always state your indexing convention out loud before coding in an interview.

```csharp
using System;

namespace Week_15.Reference;

public class FenwickTree
{
    private readonly long[] _tree;
    public int Size { get; }

    /// <summary>
    /// Initializes a 1-indexed Binary Indexed Tree for n elements.
    /// Auxiliary Space: O(N)
    /// </summary>
    public FenwickTree(int n)
    {
        if (n < 0)
        {
            throw new ArgumentOutOfRangeException(nameof(n), "Tree size cannot be negative.");
        }

        Size = n;
        // Slot 0 is unused sentinel space so 1-based indices map directly to bit positions.
        _tree = new long[n + 1];
    }

    /// <summary>
    /// Adds delta to the element at 1-based index in O(log N) time.
    /// </summary>
    public void Add(int index, long delta)
    {
        if (index < 1 || index > Size)
        {
            throw new ArgumentOutOfRangeException(nameof(index), "Index must be in [1, Size].");
        }

        for (int i = index; i <= Size; i += i & -i)
        {
            // Why `i & -i`? In two's complement arithmetic, negating `i` flips all bits and adds 1,
            // which isolates the lowest set bit of `i`—the exact block length that bucket `i` covers.
            // Adding that bit jumps straight to the next larger bucket containing `index`.
            _tree[i] += delta;
        }
    }

    /// <summary>
    /// Computes the prefix sum over [1, index] (1-based inclusive) in O(log N) time.
    /// </summary>
    public long PrefixSum(int index)
    {
        if (index <= 0) return 0;
        if (index > Size) index = Size;

        long sum = 0;
        for (int i = index; i > 0; i -= i & -i)
        {
            // Subtracting the lowest set bit strips off the current chunk of size (i & -i)
            // and moves to the adjacent uncovered prefix chunk immediately to its left.
            sum += _tree[i];
        }

        return sum;
    }

    /// <summary>
    /// Computes the range sum [left, right] (1-based inclusive) in O(log N) time.
    /// </summary>
    public long QueryRange(int left, int right)
    {
        if (left > right || right < 1 || left > Size) return 0;
        int clampedLeft = Math.Max(1, left);
        int clampedRight = Math.Min(Size, right);
        return PrefixSum(clampedRight) - PrefixSum(clampedLeft - 1);
    }
}
```

---

### Pattern 3: Segment Tree (Range Sum Queries & Point Updates)

**Everyday Analogy — Hierarchical Summary Cards:** Think of an org chart made of summary index cards. Each leaf card holds a single raw number from the array. Every manager card directly above two cards writes down the combined total of its two reports. When you want the total for a slice of the company, you do not talk to every individual worker—you simply collect the highest-level manager cards whose teams fall completely inside your requested slice.

**Naive -> Bottleneck -> Optimal:**
- **Naive baseline:** Loop through `[left, right]` on every query (`O(N)` per query), or store a 2D table of every possible pair sum (`O(N^2)` memory and updates).
- **Bottleneck:** Unlike Fenwick Trees, simple prefix subtraction only works for *invertible* operations like sum and XOR. If the interviewer changes the question to Range Minimum Query (RMQ), Range GCD, or Range Maximum, prefix subtraction breaks immediately.
- **Optimal shift:** A Segment Tree stores binary-split intervals explicitly so it can combine *any* associative operation (sum, min, max, GCD) in `O(log N)` query and `O(log N)` update time using `O(N)` space (specifically `4 * _n` slots for safe heap-style indexing).

```csharp
using System;

namespace Week_15.Reference;

public class SegmentTree
{
    private readonly long[] _tree;
    private readonly int _n;

    public SegmentTree(int[] array)
    {
        ArgumentNullException.ThrowIfNull(array);

        _n = array.Length;
        // Why allocate 4 * _n? When _n is not an exact power of 2, a 1-indexed binary tree
        // array needs padding for the incomplete bottom level. The worst-case leaf index is
        // strictly less than 4 * _n (specifically <= 2 * nextPow2(_n) - 1 < 4 * _n).
        _tree = _n == 0 ? Array.Empty<long>() : new long[4 * _n];

        if (_n > 0)
        {
            Build(array, 1, 0, _n - 1);
        }
    }

    private void Build(int[] array, int node, int start, int end)
    {
        if (start == end)
        {
            _tree[node] = array[start];
            return;
        }

        int mid = start + (end - start) / 2;
        Build(array, 2 * node, start, mid);
        Build(array, 2 * node + 1, mid + 1, end);
        _tree[node] = _tree[2 * node] + _tree[2 * node + 1];
    }

    /// <summary>
    /// Replaces the element at 0-based index with newValue in O(log N) time.
    /// </summary>
    public void Update(int index, int newValue)
    {
        if (index < 0 || index >= _n)
        {
            throw new ArgumentOutOfRangeException(nameof(index), "Index must be in [0, _n - 1].");
        }

        Update(1, 0, _n - 1, index, newValue);
    }

    private void Update(int node, int start, int end, int index, int newValue)
    {
        if (start == end)
        {
            _tree[node] = newValue;
            return;
        }

        int mid = start + (end - start) / 2;
        if (index <= mid)
        {
            Update(2 * node, start, mid, index, newValue);
        }
        else
        {
            Update(2 * node + 1, mid + 1, end, index, newValue);
        }

        // Recompute parent summary card as recursion unwinds from the updated leaf.
        _tree[node] = _tree[2 * node] + _tree[2 * node + 1];
    }

    /// <summary>
    /// Returns the inclusive range sum [left, right] (0-based) in O(log N) time.
    /// </summary>
    public long Query(int left, int right)
    {
        if (_n == 0 || left > right || right < 0 || left >= _n) return 0;
        return Query(1, 0, _n - 1, Math.Max(0, left), Math.Min(_n - 1, right));
    }

    private long Query(int node, int start, int end, int left, int right)
    {
        // Case 1: Disjoint interval — return identity element (0 for sum).
        if (right < start || end < left) return 0;

        // Case 2: Total overlap — reuse the precomputed summary card directly.
        if (left <= start && end <= right) return _tree[node];

        // Case 3: Partial overlap — split across both children and merge.
        int mid = start + (end - start) / 2;
        long leftSum = Query(2 * node, start, mid, left, right);
        long rightSum = Query(2 * node + 1, mid + 1, end, left, right);
        return leftSum + rightSum;
    }
}
```

---

### Pattern 4: Edmonds-Karp Max Flow Algorithm

**Everyday Analogy — Shortest-Hop Water Pipes:** Imagine a city water grid pumping water from a reservoir (`source`) to a treatment plant (`sink`). You keep asking a scout to find the pipe route with the *fewest junctions* that still has spare capacity. Once found, you push as much water as the narrowest pipe on that route allows—and crucially, you install an imaginary "undo valve" running backward along the same route so a later scout can reroute earlier water if a better global plan appears.

**Naive -> Bottleneck -> Optimal:**
- **Naive baseline (arbitrary DFS augmenting paths / Ford-Fulkerson):** Pick any path with remaining capacity using DFS. On graphs with huge capacities and a tiny bottleneck bridge, DFS can bounce back and forth increasing flow by 1 at a time, taking `O(E * MaxFlow)` time.
- **Bottleneck:** Choosing long, zig-zagging paths gives no upper bound on how many augmentations are needed when edge capacities are large integers.
- **Optimal shift (Edmonds-Karp):** Replace DFS with BFS so every augmenting path uses the fewest edges possible. Shortest-path distances from `source` never decrease, guaranteeing at most `O(V * E)` augmentations and a capacity-independent runtime of `O(V * E^2)`.

> [!TIP]
> **Min-Cut Extraction Parity:** Once `ComputeMaxFlow` finishes, every vertex still reachable from `source` along edges with remaining capacity `> 0` forms the `S` side of a Minimum Cut, and the edges leaving `S` into `T = V \ S` are the exact bottleneck cut edges. See `EdmondsKarp.compute_max_flow_and_min_cut` in the [Python Complete Reference](Week_15_Extended_Python_Complete.md) for the complete `FlowResult` Min-Cut extractor.

```csharp
using System;
using System.Collections.Generic;

namespace Week_15.Reference;

public class EdmondsKarp
{
    private readonly int[,] _capacity;
    private readonly int _nodes;

    public EdmondsKarp(int nodes)
    {
        if (nodes <= 0)
        {
            throw new ArgumentOutOfRangeException(nameof(nodes), "Node count must be positive.");
        }

        _nodes = nodes;
        _capacity = new int[nodes, nodes];
    }

    public void AddEdge(int u, int v, int cap)
    {
        if (u < 0 || u >= _nodes)
        {
            throw new ArgumentOutOfRangeException(nameof(u), "Source vertex out of range.");
        }
        if (v < 0 || v >= _nodes)
        {
            throw new ArgumentOutOfRangeException(nameof(v), "Destination vertex out of range.");
        }
        if (cap < 0)
        {
            throw new ArgumentOutOfRangeException(nameof(cap), "Edge capacity must be non-negative.");
        }

        // Adding (+=) supports parallel directed edges between the same vertex pair.
        _capacity[u, v] += cap;
    }

    /// <summary>
    /// Computes the Maximum Flow from source to sink in O(V * E^2) time and O(V^2) space.
    /// </summary>
    public int ComputeMaxFlow(int source, int sink)
    {
        if (source < 0 || source >= _nodes || sink < 0 || sink >= _nodes || source == sink)
        {
            throw new ArgumentException("Source and sink must be distinct valid vertex indices.");
        }

        int maxFlow = 0;
        int[] parent = new int[_nodes];

        while (BfsPath(source, sink, parent))
        {
            int pathFlow = int.MaxValue;
            for (int v = sink; v != source; v = parent[v])
            {
                int u = parent[v];
                pathFlow = Math.Min(pathFlow, _capacity[u, v]);
            }

            for (int v = sink; v != source; v = parent[v])
            {
                int u = parent[v];
                // Consume forward residual capacity...
                _capacity[u, v] -= pathFlow;
                // ...and credit the reverse residual edge so future BFS calls can "undo" or
                // cancel this flow allocation if rerouting unlocks a larger global total.
                _capacity[v, u] += pathFlow;
            }

            maxFlow += pathFlow;
        }

        return maxFlow;
    }

    private bool BfsPath(int source, int sink, int[] parent)
    {
        Array.Fill(parent, -1);
        parent[source] = source;

        var queue = new Queue<int>();
        queue.Enqueue(source);

        while (queue.Count > 0)
        {
            int u = queue.Dequeue();

            for (int v = 0; v < _nodes; v++)
            {
                if (parent[v] == -1 && _capacity[u, v] > 0)
                {
                    parent[v] = u;
                    if (v == sink) return true;
                    queue.Enqueue(v);
                }
            }
        }

        return false;
    }
}
```

---

### Pattern 5: Dinic's Maximum Flow Algorithm

**Everyday Analogy — Layered Traffic Lanes:** Edmonds-Karp dispatches one fresh BFS scout for every single augmenting path—like clearing an entire city map just to send one delivery truck. Dinic's algorithm is smarter: one BFS builds a one-way **layered highway** (level graph) where every lane strictly moves one hop closer to the sink. Then DFS dispatches wave after wave of trucks through those lanes simultaneously, putting up "Road Closed" cones (`_ptr[u]++`) the instant a lane is full or hits a dead end so no truck wastes time checking it again.

**Naive -> Bottleneck -> Optimal:**
- **Naive baseline (Edmonds-Karp):** Run a brand-new `O(E)` BFS for every single augmenting path (`O(V * E)` paths -> `O(V * E^2)` total).
- **Bottleneck:** Re-running BFS from scratch after pushing flow along just one path wastes huge effort rediscovering identical shortest-path distances.
- **Optimal shift (Dinic):** Build the level graph once per phase via BFS, then saturate *all* shortest paths in that phase via DFS with current-arc pointer advancement (`_ptr[u]`). General graphs drop to `O(V^2 * E)`, and unit-capacity / bipartite networks plummet to `O(E * sqrt(V))`.

```csharp
using System;
using System.Collections.Generic;

namespace Week_15.Reference;

public class Dinic
{
    public class Edge
    {
        public int To { get; init; }
        public int Capacity { get; set; }
        public int Flow { get; set; }
        public int RevIndex { get; init; }

        public Edge(int to, int capacity, int revIndex)
        {
            To = to;
            Capacity = capacity;
            RevIndex = revIndex;
            Flow = 0;
        }
    }

    private readonly int _nodes;
    private readonly List<Edge>[] _adj;
    private readonly int[] _level;
    private readonly int[] _ptr;

    public Dinic(int nodes)
    {
        if (nodes <= 0)
        {
            throw new ArgumentOutOfRangeException(nameof(nodes), "Node count must be positive.");
        }

        _nodes = nodes;
        _adj = new List<Edge>[nodes];
        for (int i = 0; i < nodes; i++) _adj[i] = new List<Edge>();
        _level = new int[nodes];
        _ptr = new int[nodes];
    }

    public void AddEdge(int from, int to, int capacity)
    {
        if (from < 0 || from >= _nodes)
        {
            throw new ArgumentOutOfRangeException(nameof(from), "Source vertex out of range.");
        }
        if (to < 0 || to >= _nodes)
        {
            throw new ArgumentOutOfRangeException(nameof(to), "Destination vertex out of range.");
        }
        if (capacity < 0)
        {
            throw new ArgumentOutOfRangeException(nameof(capacity), "Edge capacity must be non-negative.");
        }

        // Pair each forward edge with a 0-capacity reverse edge linked by exact list index.
        var forward = new Edge(to, capacity, _adj[to].Count);
        var backward = new Edge(from, 0, _adj[from].Count);
        _adj[from].Add(forward);
        _adj[to].Add(backward);
    }

    /// <summary>
    /// Computes Maximum Flow in O(V^2 * E) general time, or O(E * sqrt(V)) on unit/bipartite networks.
    /// </summary>
    public int ComputeMaxFlow(int source, int sink)
    {
        if (source < 0 || source >= _nodes || sink < 0 || sink >= _nodes || source == sink)
        {
            throw new ArgumentException("Source and sink must be distinct valid vertex indices.");
        }

        int totalFlow = 0;

        while (BfsLevelGraph(source, sink))
        {
            // Reset current-arc work pointers once per new shortest-path level graph.
            Array.Fill(_ptr, 0);

            while (true)
            {
                int pushed = DfsBlockingFlow(source, sink, int.MaxValue);
                if (pushed == 0) break;
                totalFlow += pushed;
            }
        }

        return totalFlow;
    }

    public List<(int From, int To)> GetMatchedEdges(HashSet<int> leftSet)
    {
        var matches = new List<(int From, int To)>();
        foreach (int u in leftSet)
        {
            foreach (var edge in _adj[u])
            {
                if (edge.Capacity > 0 && edge.Flow == 1)
                {
                    matches.Add((u, edge.To));
                }
            }
        }
        return matches;
    }

    private bool BfsLevelGraph(int source, int sink)
    {
        Array.Fill(_level, -1);
        _level[source] = 0;

        var queue = new Queue<int>();
        queue.Enqueue(source);

        while (queue.Count > 0)
        {
            int u = queue.Dequeue();

            foreach (var edge in _adj[u])
            {
                if (edge.Capacity - edge.Flow > 0 && _level[edge.To] == -1)
                {
                    _level[edge.To] = _level[u] + 1;
                    queue.Enqueue(edge.To);
                }
            }
        }

        return _level[sink] != -1;
    }

    private int DfsBlockingFlow(int u, int sink, int flowIn)
    {
        if (u == sink || flowIn == 0) return flowIn;

        // Current-arc optimization: advance _ptr[u] directly in the loop header.
        // Why is this safe? If an edge is saturated or cannot reach the sink in the current
        // level graph, it will stay a dead end for the entire remainder of this BFS phase,
        // so advancing _ptr[u] guarantees we never re-scan dead edges in this phase.
        for (; _ptr[u] < _adj[u].Count; _ptr[u]++)
        {
            var edge = _adj[u][_ptr[u]];

            if (_level[edge.To] == _level[u] + 1 && edge.Capacity - edge.Flow > 0)
            {
                int bottleNeck = Math.Min(flowIn, edge.Capacity - edge.Flow);
                int pushed = DfsBlockingFlow(edge.To, sink, bottleNeck);

                if (pushed > 0)
                {
                    edge.Flow += pushed;
                    // Subtract from the reverse edge so residual flow can be canceled if needed later.
                    _adj[edge.To][edge.RevIndex].Flow -= pushed;
                    return pushed;
                }
            }
        }

        return 0;
    }
}
```

---

### Pattern 6: Maximum Bipartite Matching

**Everyday Analogy — A One-Ticket-Per-Person Job Fair:** Picture a room with job applicants on the left and open desks on the right. Every applicant holds exactly 1 ticket to accept a desk, and every desk can accept exactly 1 ticket. If we place an organizer (`source`) behind the applicants handing out 1 ticket each, and an exit checker (`sink`) behind the desks collecting 1 ticket each, then finding the maximum number of hired pairs is literally the same problem as pushing the maximum flow of tickets from `source` to `sink`.

**Naive -> Bottleneck -> Optimal:**
- **Naive baseline:** Backtrack over all candidate matchings (`O(2^E)` worst case), or match greedily (which fails on simple graphs where taking a convenient pair blocks two better pairs).
- **Bottleneck:** Greedy choices cannot "re-assign" a previously matched node to free it up for a new neighbor.
- **Optimal shift:** Reduce the problem to a unit-capacity flow network and run Dinic's algorithm. Residual back-edges automatically perform the re-assignments (augmenting paths), solving the entire matching in `O(E * sqrt(V))` time.

> [!IMPORTANT]
> **Explicit Node-Index Mapping (0-based Input -> 1-based Internal Flow Graph):** Off-by-one bugs here are the #1 interview failure mode on bipartite matching. Always verify the exact, non-overlapping node slots:
>
> | Logical Role | Public Input Index | Internal Dinic Vertex ID | Count |
> | :--- | :--- | :--- | :--- |
> | **Super-Source** | — | `0` | `1` |
> | **Left partition** | `l` in `[0 ... _leftCount - 1]` | `l + 1` (occupies `[1 ... _leftCount]`) | `_leftCount` |
> | **Right partition** | `r` in `[0 ... _rightCount - 1]` | `_leftCount + r + 1` (occupies `[_leftCount + 1 ... _leftCount + _rightCount]`) | `_rightCount` |
> | **Super-Sink** | — | `_leftCount + _rightCount + 1` | `1` |
>
> When extracting matched pairs back to caller space, invert the exact shift: `(u - 1, v - _leftCount - 1)`.

```csharp
using System;
using System.Collections.Generic;

namespace Week_15.Reference;

public class MaximumBipartiteMatching
{
    private readonly int _leftCount;
    private readonly int _rightCount;
    private readonly List<(int Left, int Right)> _edges = new();

    public MaximumBipartiteMatching(int leftCount, int rightCount)
    {
        if (leftCount < 0)
        {
            throw new ArgumentOutOfRangeException(nameof(leftCount), "Left partition count cannot be negative.");
        }
        if (rightCount < 0)
        {
            throw new ArgumentOutOfRangeException(nameof(rightCount), "Right partition count cannot be negative.");
        }

        _leftCount = leftCount;
        _rightCount = rightCount;
    }

    /// <summary>
    /// Registers a candidate matching edge between 0-based leftNode and 0-based rightNode.
    /// </summary>
    public void AddEdge(int leftNode, int rightNode)
    {
        if (leftNode < 0 || leftNode >= _leftCount)
        {
            throw new ArgumentOutOfRangeException(nameof(leftNode), "leftNode must be in [0, _leftCount - 1].");
        }
        if (rightNode < 0 || rightNode >= _rightCount)
        {
            throw new ArgumentOutOfRangeException(nameof(rightNode), "rightNode must be in [0, _rightCount - 1].");
        }

        _edges.Add((leftNode, rightNode));
    }

    /// <summary>
    /// Solves Maximum Bipartite Matching via Dinic reduction in O(E * sqrt(V)) time.
    /// </summary>
    public (int MaxMatching, List<(int Left, int Right)> Matches) Solve()
    {
        if (_leftCount == 0 || _rightCount == 0 || _edges.Count == 0)
        {
            return (0, new List<(int Left, int Right)>());
        }

        int source = 0;
        int sink = _leftCount + _rightCount + 1;
        var dinic = new Dinic(sink + 1);
        var leftSet = new HashSet<int>();

        // 1. Source (0) -> Left nodes [1 ... _leftCount]
        for (int l = 1; l <= _leftCount; l++)
        {
            dinic.AddEdge(source, l, 1);
            leftSet.Add(l);
        }

        // 2. Left nodes -> Right nodes using explicit 0-based -> 1-based offset mapping:
        //    left l  -> l + 1                   (avoids colliding with source = 0)
        //    right r -> _leftCount + r + 1      (avoids colliding with last left node = _leftCount)
        foreach (var (l, r) in _edges)
        {
            dinic.AddEdge(l + 1, _leftCount + r + 1, 1);
        }

        // 3. Right nodes [_leftCount + 1 ... _leftCount + _rightCount] -> Sink
        for (int r = 1; r <= _rightCount; r++)
        {
            dinic.AddEdge(_leftCount + r, sink, 1);
        }

        int maxMatching = dinic.ComputeMaxFlow(source, sink);
        var rawMatches = dinic.GetMatchedEdges(leftSet);
        var formattedMatches = new List<(int Left, int Right)>(rawMatches.Count);

        foreach (var (u, v) in rawMatches)
        {
            if (u != source && v != sink)
            {
                // Invert the forward offset mapping back to 0-based caller indices.
                formattedMatches.Add((u - 1, v - _leftCount - 1));
            }
        }

        return (maxMatching, formattedMatches);
    }
}
```

#### Unit-Test Example: Verifying First-Node & Last-Node Index Boundaries

This quick xUnit-style verification confirms that left node `0` never collides with `source` (`0`), that the last left node (`_leftCount - 1`) never collides with right node `0`, and that the last right node (`_rightCount - 1`) stays properly wired to `sink`.

```csharp
using System;
using System.Collections.Generic;
using Xunit;

namespace Week_15.Reference.Tests;

public class MaximumBipartiteMatchingTests
{
    [Fact]
    public void Solve_FirstAndLastNodes_MapWithoutCollisionOrDisconnection()
    {
        // Left:  0, 1, 2  -> internal IDs: 1, 2, 3
        // Right: 0, 1, 2  -> internal IDs: 4, 5, 6 (source = 0, sink = 7)
        var matcher = new MaximumBipartiteMatching(leftCount: 3, rightCount: 3);
        matcher.AddEdge(0, 0); // first left -> first right (internal 1 -> 4)
        matcher.AddEdge(2, 0); // last left  -> first right (internal 3 -> 4; would collide without +1)
        matcher.AddEdge(1, 2); // middle     -> last right  (internal 2 -> 6)
        matcher.AddEdge(2, 2); // last left  -> last right  (internal 3 -> 6)
        matcher.AddEdge(0, 1); // first left -> middle      (internal 1 -> 5)

        var (maxMatching, matches) = matcher.Solve();

        Assert.Equal(3, maxMatching);
        Assert.Equal(3, matches.Count);
        Assert.Contains((0, 1), matches);
        Assert.Contains((1, 2), matches);
        Assert.Contains((2, 0), matches);
    }

    [Fact]
    public void AddEdge_OutOfBounds_ThrowsArgumentOutOfRangeException()
    {
        var matcher = new MaximumBipartiteMatching(leftCount: 2, rightCount: 2);
        Assert.Throws<ArgumentOutOfRangeException>(() => matcher.AddEdge(-1, 0));
        Assert.Throws<ArgumentOutOfRangeException>(() => matcher.AddEdge(2, 0));
        Assert.Throws<ArgumentOutOfRangeException>(() => matcher.AddEdge(0, 2));
    }
}
```

---

## 🧪 Edge-Case Dry-Run Table

Before wrapping up any Week 15 coding round, walk your interviewer through these five boundary conditions out loud:

| Edge Case | Pattern(s) Affected | Expected Behavior & Why |
| :--- | :--- | :--- |
| **Empty input** (`""`, `[]`, or 0 edges) | Z-Algorithm, Segment Tree, Bipartite Matching | `ZAlgorithm.Search` returns empty list; `SegmentTree` allocates empty array and returns `0` on queries; `MaximumBipartiteMatching.Solve` returns `(0, [])` without building an empty flow graph. |
| **Single element** (`"a"`, `[42]`, 1x1 graph) | All 6 patterns | `BuildZArray("a")` returns `[0]`; `FenwickTree(1).PrefixSum(1)` updates and reads slot `1`; `SegmentTree([42])` hits `start == end` immediately at root node `1`; `MaximumBipartiteMatching(1, 1)` maps `0 -> 1`, `0 -> 2` with `source = 0`, `sink = 3`. |
| **Sentinel collision** (text contains `'$'`) | Z-Algorithm | Replacing `'$'` with `'\x01'` prevents false prefix resets on strings like `"$100 + $50"`. Always clarify whether the alphabet can contain control characters (`'\x01'`) during Step 1. |
| **Disconnected graph** (no path from `source` to `sink`) | Edmonds-Karp, Dinic, Bipartite Matching | `BfsPath` / `BfsLevelGraph` returns `false` on the first iteration; max flow returns `0` immediately without infinite looping. |
| **Parallel edges** (two edges `u -> v` with caps `3` and `5`) | Edmonds-Karp, Dinic | `EdmondsKarp.AddEdge` accumulates `_capacity[u, v] += cap` (`3 + 5 = 8`); `Dinic.AddEdge` appends both edges to `_adj[u]` so DFS can saturate both independently. |

---

## 🎙️ Interview Talk Track & Curveball Q&A

**1. "Why would you choose a Fenwick Tree over a Segment Tree—or vice versa?"**
- Pick a **Fenwick Tree** when you only need point updates and *invertible* prefix/range queries (sum, XOR). It takes 15 lines of code, uses exact `O(N)` memory instead of `4 * N`, and has lower constant factors due to flat iterative bit loops.
- Pick a **Segment Tree** the moment you need *non-invertible* queries (Range Min/Max, GCD, frequency mode) or *range updates* with lazy propagation.

**2. "When does Dinic noticeably beat Edmonds-Karp?"**
- On small, dense graphs in a 45-minute interview, Edmonds-Karp is quick and safe to write. But as soon as `V` climbs into the thousands—especially on **unit-capacity** or **bipartite matching** graphs—Edmonds-Karp degrades toward `O(V * E^2)`, whereas Dinic's level-graph phase + `_ptr[u]` dead-end elimination runs in `O(E * sqrt(V))`, which easily handles tens of thousands of nodes inside a 1-second limit.

**3. "How do you extract the Minimum Cut after finding the Maximum Flow?"**
- By the **Max-Flow Min-Cut Theorem**, after the final BFS fails to reach `sink`, do one more reachability BFS from `source` following only edges with residual capacity `> 0`. Every visited vertex belongs to `S`, every unvisited vertex belongs to `T`, and every *original* positive-capacity edge going from `S` to `T` is a saturated bottleneck edge in the minimum cut. For the complete runnable implementation, see `compute_max_flow_and_min_cut` in the [Python Complete Reference](Week_15_Extended_Python_Complete.md).

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [🐍 Python Complete Reference](Week_15_Extended_Python_Complete.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
