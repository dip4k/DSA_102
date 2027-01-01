# 💻 Week 18 Extended C# Complete Reference (.NET 8/9)

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [🐍 Python Reference](Week_18_Extended_Python_Complete.md)
>
> 💡 **Instructor Note:** *This reference pairs Staff-level algorithmic systems design with modern, memory-aware C# (.NET 8/9). Focus on how `ReadOnlySpan<T>`, flat arrays, `BitArray`, and `BitOperations` eliminate heap churn across range queries, tree decompositions, probabilistic sketches, and distributed routing primitives.*

---

## 🎯 How to Use This Reference

When you move from Senior to Staff-level engineering interviews, the hardest questions rarely ask you to sort an array or reverse a linked list. Instead, they hand you an uncomfortable constraint: an array of 40 numbers where checking every subset takes a trillion operations, a tree of 100,000 nodes with constant path-sum updates, or a stream of a billion user IDs that must fit inside a few kilobytes of RAM.

This guide gives you **complete, runnable, commented C# (.NET 8/9) implementations** for all five days of Week 18. Every section follows the same long-term thinking loop: start with a plain-English analogy, examine why the naive approach hits a wall, walk through the optimal implementation, and finish with edge-case drills and a Staff-level interview talk-track.

---

## 📊 Master Complexity & Trade-Off Matrix

Before diving into code, anchor the memory and latency trade-offs across all five modules. Notice the recurring Staff-level theme: **exactness vs. memory**, and **online updates vs. offline batching**.

| Day | Data Structure / Algorithm | Time Complexity (Build / Update / Query) | Auxiliary Space | Output Space | Exact vs. Approximate / Online vs. Offline |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Day 01** | **Meet-in-the-Middle** (LC 1755) | Build: `O(2^(N/2))` per half; Sort + Scan: `O(N * 2^(N/2))` | `O(2^(N/2))` for the two subset-sum arrays | `O(1)` (single minimum gap) | Exact; offline on a fixed array of `N <= 40` |
| **Day 02** | **Sqrt Decomposition** | Build: `O(N)`; Update: `O(1)`; Range Query: `O(sqrt(N))` | `O(sqrt(N))` block summaries + `O(N)` backing copy | `O(1)` per query | Exact; online (handles interleaved updates and queries) |
| **Day 02** | **Mo's Algorithm** | Sort: `O(Q log Q)`; Sweep: `O((N + Q) * sqrt(N))` | `O(N + Q)` for compressed frequencies and query order | `O(Q)` answer array | Exact; offline (all queries must be known upfront) |
| **Day 03** | **Heavy-Light Decomposition (HLD)** | Build: `O(N)`; Node Update: `O(log N)`; Path Query: `O(log^2 N)` | `O(N)` tree metadata + `2N` iterative segment tree | `O(1)` per path query | Exact; online tree path queries and mutations |
| **Day 04** | **Bloom Filter** | Insert: `O(k)`; Lookup: `O(k)` (typically `k = 5..10`) | `O(m)` bits (`~10` bits/item for `1%` FP rate) | `O(1)` boolean | Probabilistic (zero false negatives, tunable false positives) |
| **Day 04** | **Count-Min Sketch** | Increment: `O(d)`; Estimate: `O(d)` | `O(d * w)` integers (`d` rows, `w` columns) | `O(1)` integer | Probabilistic (may overestimate due to collisions, never underestimates) |
| **Day 04** | **HyperLogLog (HLL)** | Add: `O(1)`; Estimate Cardinality: `O(m)` | `O(m)` bytes (e.g., `16 KB` for `p = 14`, `~0.81%` std error) | `O(1)` long | Probabilistic (estimates unique count in tiny constant memory) |
| **Day 05** | **Consistent Hash Ring** (Virtual Nodes) | Add/Remove Node: `O((N * V) log(N * V))`; Lookup: `O(log(N * V))` | `O(N * V)` ring entries (`N` nodes, `V` virtual replicas) | `O(1)` node reference | Deterministic routing; minimizes key movement on churn |
| **Day 05** | **Sliding Window Counter** | Check & Increment: `O(1)` amortized | `O(K)` active client keys (`16-32` bytes per key) | `O(1)` allow/deny boolean | Approximate at window boundaries; online, constant memory per client |

---

## Day 01: Meet-in-the-Middle (LC 1755 — Closest Subsequence Sum)

### 💡 Intuitive Hook & Analogy
Imagine you are trying to crack a **40-dial combination lock** by testing every possible combination from scratch. There are `2^40` (over one trillion) possibilities—your computer would stall for hours. Now imagine splitting the lock into **two 20-dial halves**. Each half only has `2^20` (about one million) combinations, which a modern CPU can generate in a few milliseconds. Once you sort both lists of half-sums, matching a left sum with the best right sum becomes a fast two-pointer walk.

### 📈 Naive -> Bottleneck -> Optimal Progression
- **Naive Baseline:** Recursively include or exclude every element in `nums`. That explores `O(2^N)` subsets; for `N = 40`, that is `1.1 * 10^12` operations and guaranteed TLE.
- **Bottleneck:** We are multiplying the search space by two with every single element, even though the two halves of the array never interact until the final addition.
- **Optimal Approach:** Split `nums` at `mid = N / 2`. Enumerate all `2^(N/2)` subset sums for the left half and right half separately using `ReadOnlySpan<int>` slices and iterative doubling (zero recursion stack). Sort both arrays and run a converging two-pointer scan (`i` forward from `0`, `j` backward from the end) to minimize `|leftSums[i] + rightSums[j] - goal|`.

### 💻 Complete C# Implementation (.NET 8/9)

```csharp
using System;
using System.Collections;
using System.Collections.Generic;
using System.Collections.Concurrent;
using System.Numerics;

namespace Week_18.Reference;

/// <summary>
/// Day 1: Meet-in-the-Middle solver for subset-sum closest-to-goal problems (e.g., LeetCode 1755).
/// Reduces O(2^N) exponential search into O(N * 2^(N/2)) by splitting the input in half.
/// </summary>
public static class MeetInTheMiddleSolver
{
    /// <summary>
    /// Returns the minimum absolute difference between any subsequence sum of <paramref name="nums"/>
    /// and <paramref name="goal"/>. Returns long to prevent overflow when N reaches 40 and values are large.
    /// </summary>
    public static long MinAbsDifference(int[] nums, long goal)
    {
        if (nums is null || nums.Length == 0)
        {
            // The only subsequence of an empty array is the empty subsequence, whose sum is 0.
            return Math.Abs(goal);
        }

        int mid = nums.Length / 2;
        ReadOnlySpan<int> leftHalf = nums.AsSpan(0, mid);
        ReadOnlySpan<int> rightHalf = nums.AsSpan(mid);

        // Generating each half iteratively avoids recursion depth and allocates one exact array per half.
        long[] leftSums = BuildSubsetSums(leftHalf);
        long[] rightSums = BuildSubsetSums(rightHalf);

        // Sorting enables a monotonic two-pointer scan instead of binary searching inside a loop.
        Array.Sort(leftSums);
        Array.Sort(rightSums);

        long bestGap = long.MaxValue;
        int leftIdx = 0;
        int rightIdx = rightSums.Length - 1;

        while (leftIdx < leftSums.Length && rightIdx >= 0)
        {
            long candidateSum = leftSums[leftIdx] + rightSums[rightIdx];
            long gap = Math.Abs(candidateSum - goal);

            if (gap < bestGap)
            {
                bestGap = gap;
                // A gap of 0 is mathematically unbeatable, so exit immediately.
                if (bestGap == 0) return 0;
            }

            if (candidateSum < goal)
            {
                // Sum is too small: advance leftIdx to try a larger sum from the left half.
                leftIdx++;
            }
            else
            {
                // Sum is too large: decrement rightIdx to try a smaller sum from the right half.
                rightIdx--;
            }
        }

        return bestGap;
    }

    /// <summary>
    /// Builds all 2^len subset sums using iterative doubling.
    /// Using long prevents silent 32-bit overflow when summing up to 20 large integers.
    /// </summary>
    private static long[] BuildSubsetSums(ReadOnlySpan<int> slice)
    {
        int totalSubsets = 1 << slice.Length;
        long[] sums = new long[totalSubsets];
        sums[0] = 0; // Base case: the empty subsequence sums to zero.

        int currentCount = 1;
        foreach (int value in slice)
        {
            // For every existing sum, adding the current value creates one new valid subset sum.
            for (int i = 0; i < currentCount; i++)
            {
                sums[currentCount + i] = sums[i] + value;
            }
            currentCount <<= 1;
        }

        return sums;
    }
}
```

### ⚠️ Edge-Case Drills & Interview Talk-Track
- **`N = 40` Overflow Trap:** If elements are `10^7` (or `10^9` in custom follow-ups), summing 20 of them overflows a 32-bit `int`. Always use `long` for subset sums and intermediate `gap` calculations.
- **Empty & Single-Element Inputs:** An empty subsequence always sums to `0`, so the answer for `nums = []` is `|goal|`. For `nums = [5], goal = 2`, the left half is `[]` (sum `[0]`) and the right half is `[5]` (sums `[0, 5]`), yielding `min(|0-2|, |5-2|) = 2`.
- **What to Say in the Interview:** *"Because `N <= 40` sits right in the dead zone between DP on sums (too large) and brute-force DFS (too slow at `2^40`), I will split the array in half so each side stays around `10^6` sums, then reconcile them in linear time after sorting."*

---

## Day 02: Square Root Decomposition & Mo's Algorithm

### 💡 Intuitive Hook & Analogy
Think of a **long grocery receipt** with 10,000 items. If a friend asks for the total between line 150 and line 9,850, reading every single line is exhausting. Instead, suppose you **bundle the receipt into pages of 100 items** and write the page subtotal at the top of each page. Now you only read the partial lines on the first and last pages, and simply add the 96 full-page subtotals in between. That is Square Root Decomposition.

**Mo's Algorithm** takes that same page metaphor offline: if someone hands you 10,000 questions about ranges `[L, R]` all at once, you sort the questions by the starting page and then **zig-zag (serpentine sort)** the ending line—left-to-right on even pages, right-to-left on odd pages—so your pencil rarely has to jump all the way back across the receipt.

### 📈 Naive -> Bottleneck -> Optimal Progression
- **Naive Baseline:** Loop from `L` to `R` for every query. That takes `O(Q * N)`, which blows up when `N = Q = 10^5`.
- **Bottleneck:** Overlapping queries re-scan the exact same middle elements over and over, and non-invertible operations like "count distinct elements" cannot be solved with a simple prefix-sum subtraction.
- **Optimal Approach:**
  - Use **Sqrt Decomposition** when updates and queries arrive **online** and you want a dead-simple structure that is far quicker to code than a Segment Tree (`O(1)` update, `O(sqrt(N))` query).
  - Use **Mo's Algorithm** when all queries are **offline** (no updates) and you can add/remove a single boundary element in `O(1)`. Serpentine sorting cuts right-pointer movement nearly in half.

### 💻 Complete C# Implementation (.NET 8/9)

```csharp
namespace Week_18.Reference;

/// <summary>
/// Day 2A: Online Square Root Decomposition for point updates and range-sum queries.
/// Update: O(1), Range Query: O(sqrt(N)), Auxiliary Space: O(N + sqrt(N)).
/// </summary>
public sealed class SqrtDecomposition
{
    private readonly long[] _values;
    private readonly long[] _blockSums;
    private readonly int _blockSize;

    public SqrtDecomposition(ReadOnlySpan<int> initialValues)
    {
        int n = initialValues.Length;
        _values = new long[n];
        _blockSize = Math.Max(1, (int)Math.Ceiling(Math.Sqrt(Math.Max(1, n))));
        _blockSums = new long[(n + _blockSize - 1) / _blockSize];

        for (int i = 0; i < n; i++)
        {
            _values[i] = initialValues[i];
            _blockSums[i / _blockSize] += initialValues[i];
        }
    }

    /// <summary>
    /// Replaces the element at <paramref name="index"/> with <paramref name="newValue"/> in O(1) time.
    /// </summary>
    public void Update(int index, long newValue)
    {
        if ((uint)index >= (uint)_values.Length)
            throw new ArgumentOutOfRangeException(nameof(index));

        long delta = newValue - _values[index];
        _values[index] = newValue;
        _blockSums[index / _blockSize] += delta;
    }

    /// <summary>
    /// Computes the inclusive range sum [left, right] in O(sqrt(N)) time.
    /// </summary>
    public long QuerySum(int left, int right)
    {
        if (_values.Length == 0 || left > right) return 0;
        left = Math.Max(0, left);
        right = Math.Min(_values.Length - 1, right);

        long total = 0;
        int startBlock = left / _blockSize;
        int endBlock = right / _blockSize;

        if (startBlock == endBlock)
        {
            // Range lies entirely inside one block: scan directly.
            for (int i = left; i <= right; i++) total += _values[i];
            return total;
        }

        // 1. Partial left tail up to the end of startBlock.
        int leftTailEnd = (startBlock + 1) * _blockSize - 1;
        for (int i = left; i <= leftTailEnd; i++) total += _values[i];

        // 2. All completely covered middle blocks in O(1) each.
        for (int b = startBlock + 1; b < endBlock; b++) total += _blockSums[b];

        // 3. Partial right tail starting at the beginning of endBlock.
        int rightTailStart = endBlock * _blockSize;
        for (int i = rightTailStart; i <= right; i++) total += _values[i];

        return total;
    }
}

/// <summary>
/// Day 2B: Offline Mo's Algorithm with serpentine block sorting to count distinct elements in [L, R].
/// Time: O((N + Q) * sqrt(N)), Auxiliary Space: O(N + Q), Output Space: O(Q).
/// </summary>
public static class MoDistinctSolver
{
    public readonly record struct RangeQuery(int Left, int Right);

    public static int[] CountDistinctInRanges(int[] nums, RangeQuery[] queries)
    {
        if (queries is null || queries.Length == 0) return Array.Empty<int>();
        if (nums is null || nums.Length == 0) return new int[queries.Length];

        int n = nums.Length;
        int q = queries.Length;
        int blockSize = Math.Max(1, (int)Math.Sqrt(n));

        // Coordinate compression turns arbitrary ints (including negatives) into dense [0..K-1] IDs
        // so the frequency table is a flat array with O(1) indexing and zero hashing overhead.
        int[] compressed = CoordinateCompress(nums, out int uniqueValues);

        int[] order = new int[q];
        for (int i = 0; i < q; i++) order[i] = i;

        Array.Sort(order, (idxA, idxB) =>
        {
            RangeQuery a = queries[idxA];
            RangeQuery b = queries[idxB];
            int blockA = a.Left / blockSize;
            int blockB = b.Left / blockSize;

            if (blockA != blockB) return blockA.CompareTo(blockB);

            // Serpentine (zig-zag) ordering: even blocks ascend by Right, odd blocks descend by Right.
            // This keeps the right pointer sweeping smoothly instead of snapping back to 0 every block.
            return (blockA & 1) == 0 ? a.Right.CompareTo(b.Right) : b.Right.CompareTo(a.Right);
        });

        int[] answers = new int[q];
        int[] freq = new int[uniqueValues];
        int distinctCount = 0;

        int curLeft = 0;
        int curRight = -1; // Empty active window initially: [0, -1].

        void Add(int pos)
        {
            int id = compressed[pos];
            if (freq[id]++ == 0) distinctCount++;
        }

        void Remove(int pos)
        {
            int id = compressed[pos];
            if (--freq[id] == 0) distinctCount--;
        }

        foreach (int qIdx in order)
        {
            RangeQuery query = queries[qIdx];
            if (query.Left > query.Right || query.Right < 0 || query.Left >= n)
            {
                answers[qIdx] = 0;
                continue;
            }

            int targetLeft = Math.Max(0, query.Left);
            int targetRight = Math.Min(n - 1, query.Right);

            // Always expand before shrinking so curLeft never overtakes curRight + 1
            // and leaves negative counts in the frequency table.
            while (curLeft > targetLeft) Add(--curLeft);
            while (curRight < targetRight) Add(++curRight);
            while (curLeft < targetLeft) Remove(curLeft++);
            while (curRight > targetRight) Remove(curRight--);

            answers[qIdx] = distinctCount;
        }

        return answers;
    }

    private static int[] CoordinateCompress(int[] nums, out int uniqueCount)
    {
        int[] sorted = (int[])nums.Clone();
        Array.Sort(sorted);

        int count = 0;
        for (int i = 0; i < sorted.Length; i++)
        {
            if (i == 0 || sorted[i] != sorted[i - 1]) sorted[count++] = sorted[i];
        }

        int[] compressed = new int[nums.Length];
        for (int i = 0; i < nums.Length; i++)
        {
            compressed[i] = Array.BinarySearch(sorted, 0, count, nums[i]);
        }

        uniqueCount = count;
        return compressed;
    }
}
```

### ⚠️ Edge-Case Drills & Interview Talk-Track
- **Window Pointer Ordering:** In Mo's Algorithm, if you shrink before expanding, `curLeft` can cross past `curRight` and cause `Remove()` to decrement elements that were never added. Always expand (`--curLeft`, `++curRight`) first.
- **Zero-Width or Inverted Queries:** Guard `query.Left > query.Right` early so invalid ranges return `0` without corrupting window state.
- **What to Say in the Interview:** *"Because all queries are known upfront and distinct-count is non-invertible, Mo's Algorithm gives me `O((N + Q) * sqrt(N))` with tiny constant factors. If queries also needed interleaved point updates, I would either add a time dimension (3D Mo) or switch to a Fenwick/Segment Tree."*

---

## Day 03: Heavy-Light Decomposition (HLD)

### 💡 Intuitive Hook & Analogy
Imagine a sprawling **city road network shaped like a tree**. Most streets are small side roads, while a few are busy **highway express lanes** carrying the majority of the city's traffic. Heavy-Light Decomposition marks the edge to each node's largest subtree as a **heavy edge** (express lane) and every other edge as a **light edge** (side street). Because every light edge cuts the remaining subtree size at least in half, **any route between two houses changes highways at most `log2(N)` times**. Flatten each highway into a contiguous slice of an array, drop a 1D Segment Tree on top, and every path query becomes at most `log2(N)` fast segment-tree jumps!

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 18}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    R["🌳 Node 0 (Chain Head: 0)<br/>Pos: 0 | Size: 7"] ==>|"Heavy Edge (Express)"| A["🛣️ Node 1<br/>Pos: 1 | Size: 4"]
    R -.->|"Light Edge (Side Street)"| B["🔀 Node 2 (Chain Head: 2)<br/>Pos: 4 | Size: 2"]
    A ==>|"Heavy Edge"| C["🛣️ Node 3<br/>Pos: 2 | Size: 2"]
    A -.->|"Light Edge"| D["🔀 Node 4 (Chain Head: 4)<br/>Pos: 6 | Size: 1"]
    C ==>|"Heavy Edge"| E["🏁 Node 5<br/>Pos: 3 | Size: 1"]
    B ==>|"Heavy Edge"| F["🏁 Node 6<br/>Pos: 5 | Size: 1"]

    style R fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style A fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style C fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style E fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style B fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style F fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style D fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

*Notice how the blue highway (`0 -> 1 -> 3 -> 5`) occupies contiguous Segment Tree indices `[0..3]`, while the orange branch (`2 -> 6`) occupies `[4..5]`.*

### 📈 Naive -> Bottleneck -> Optimal Progression
- **Naive Baseline:** Walk upward from both `u` and `v` toward their Lowest Common Ancestor (LCA), summing values step by step. On a skewed chain-like tree, every query takes `O(N)`.
- **Bottleneck:** Walking one node at a time ignores the fact that long paths along the same branch could be pre-aggregated in a 1D range structure.
- **Optimal Approach:** Run two DFS passes (`DfsSize` to pick heavy children, `DfsDecompose` to flatten heavy chains contiguously), then answer path queries with an iterative 1D Segment Tree in `O(log^2 N)` time and `O(log N)` updates.

### 💻 Complete C# Implementation (.NET 8/9)

```csharp
namespace Week_18.Reference;

/// <summary>
/// Day 3: Heavy-Light Decomposition (2-DFS linearization + iterative 1D Segment Tree).
/// Supports dynamic node-value updates in O(log N) and tree path-sum queries in O(log^2 N).
/// </summary>
public sealed class HeavyLightDecomposition
{
    private readonly int _n;
    private readonly List<int>[] _adj;
    private readonly long[] _initialValues;

    private readonly int[] _parent;
    private readonly int[] _depth;
    private readonly int[] _subtreeSize;
    private readonly int[] _heavyChild;
    private readonly int[] _chainHead;
    private readonly int[] _pos;
    private readonly long[] _segTree; // Iterative bottom-up Segment Tree of size 2 * N.
    private int _nextPos;

    public HeavyLightDecomposition(int nodeCount, long[] nodeValues, IEnumerable<(int U, int V)> edges)
    {
        if (nodeCount < 0) throw new ArgumentOutOfRangeException(nameof(nodeCount));
        _n = nodeCount;
        _adj = new List<int>[_n];
        _initialValues = new long[_n];

        for (int i = 0; i < _n; i++)
        {
            _adj[i] = new List<int>();
            _initialValues[i] = nodeValues is not null && i < nodeValues.Length ? nodeValues[i] : 0;
        }

        if (edges is not null)
        {
            foreach (var (u, v) in edges)
            {
                if ((uint)u >= (uint)_n || (uint)v >= (uint)_n) continue;
                _adj[u].Add(v);
                _adj[v].Add(u);
            }
        }

        _parent = new int[_n];
        _depth = new int[_n];
        _subtreeSize = new int[_n];
        _heavyChild = new int[_n];
        _chainHead = new int[_n];
        _pos = new int[_n];
        _segTree = new long[Math.Max(2, 2 * _n)];

        Array.Fill(_heavyChild, -1);
        Array.Fill(_parent, -1);

        if (_n > 0)
        {
            // Pass 1: Compute subtree sizes and identify each node's heaviest child.
            DfsSize(0, -1);
            // Pass 2: Flatten heavy chains into contiguous Segment Tree indices.
            DfsDecompose(0, 0);
            BuildSegmentTree();
        }
    }

    /// <summary>
    /// Updates the value at node <paramref name="node"/> in O(log N) time.
    /// </summary>
    public void UpdateNode(int node, long newValue)
    {
        if (_n == 0 || (uint)node >= (uint)_n)
            throw new ArgumentOutOfRangeException(nameof(node));

        int idx = _pos[node] + _n;
        _segTree[idx] = newValue;

        // Walk upward recomputing parent sums with bit shifts (zero recursion).
        for (idx >>= 1; idx >= 1; idx >>= 1)
        {
            _segTree[idx] = _segTree[idx << 1] + _segTree[(idx << 1) | 1];
        }
    }

    /// <summary>
    /// Returns the sum of node values along the unique tree path between <paramref name="u"/> and <paramref name="v"/>.
    /// Time: O(log^2 N) worst case.
    /// </summary>
    public long QueryPathSum(int u, int v)
    {
        if (_n == 0) return 0;
        if ((uint)u >= (uint)_n || (uint)v >= (uint)_n)
            throw new ArgumentOutOfRangeException("Node index out of bounds.");

        long total = 0;

        // Climb light edges from whichever chain head sits deeper until both nodes share one chain.
        while (_chainHead[u] != _chainHead[v])
        {
            if (_depth[_chainHead[u]] < _depth[_chainHead[v]])
            {
                (u, v) = (v, u);
            }

            int head = _chainHead[u];
            total += QuerySegment(_pos[head], _pos[u]);
            u = _parent[head];
        }

        // Now u and v lie on the same contiguous heavy chain.
        if (_depth[u] > _depth[v])
        {
            (u, v) = (v, u);
        }

        total += QuerySegment(_pos[u], _pos[v]);
        return total;
    }

    private void DfsSize(int u, int parent)
    {
        _parent[u] = parent;
        _subtreeSize[u] = 1;
        int maxChildSize = 0;

        foreach (int v in _adj[u])
        {
            if (v == parent) continue;
            _depth[v] = _depth[u] + 1;
            DfsSize(v, u);
            _subtreeSize[u] += _subtreeSize[v];

            if (_subtreeSize[v] > maxChildSize)
            {
                maxChildSize = _subtreeSize[v];
                _heavyChild[u] = v;
            }
        }
    }

    private void DfsDecompose(int u, int head)
    {
        _chainHead[u] = head;
        _pos[u] = _nextPos++;

        // Always visit the heavy child first so the entire heavy chain sits contiguously in _pos.
        if (_heavyChild[u] != -1)
        {
            DfsDecompose(_heavyChild[u], head);
        }

        foreach (int v in _adj[u])
        {
            if (v == _parent[u] || v == _heavyChild[u]) continue;
            // Every light child starts a brand new chain headed by itself.
            DfsDecompose(v, v);
        }
    }

    private void BuildSegmentTree()
    {
        for (int node = 0; node < _n; node++)
        {
            _segTree[_pos[node] + _n] = _initialValues[node];
        }
        for (int i = _n - 1; i >= 1; i--)
        {
            _segTree[i] = _segTree[i << 1] + _segTree[(i << 1) | 1];
        }
    }

    private long QuerySegment(int left, int right)
    {
        long sum = 0;
        for (left += _n, right += _n + 1; left < right; left >>= 1, right >>= 1)
        {
            if ((left & 1) == 1) sum += _segTree[left++];
            if ((right & 1) == 1) sum += _segTree[--right];
        }
        return sum;
    }
}
```

### ⚠️ Edge-Case Drills & Interview Talk-Track
- **Empty Tree or Single-Node Path:** When `_n == 0`, `QueryPathSum` safely returns `0`. When `u == v`, the `while` loop never executes and `QuerySegment(_pos[u], _pos[u])` returns the exact value of node `u`.
- **Deep Skewed Tree Stack Overflow:** On a bamboo tree of `N = 2 * 10^5` nodes, recursive DFS can hit the default C# thread stack limit (~1 MB on Windows). Mention to your interviewer that in production .NET services you convert `DfsSize` and `DfsDecompose` to explicit `Stack<int>` traversals.
- **What to Say in the Interview:** *"Whenever a problem asks for online path queries plus node mutations on a tree, HLD converts the tree into at most `log2(N)` contiguous array segments. Using an iterative bottom-up segment tree keeps constant factors tiny and cache locality high."*

---

## Day 04: Probabilistic Data Structures Suite

### 💡 Intuitive Hook & Analogy
Imagine a **bouncer at a nightclub holding a checklist** of banned guests. If a guest's name is **not** marked on the checklist, the bouncer knows with **100% certainty** they are not banned (**zero false negatives**). If a mark is present, two names might have smudged onto the same checkbox, so the bouncer asks a manager to double-check the database (**small, tunable false positive rate**). That is a **Bloom Filter**—the exact trick RocksDB and Cassandra use to skip useless disk reads.

- **Count-Min Sketch:** Imagine running a few **independent tally sheets** with different hash rules. Hash collisions can only inflate counts, never shrink them—so taking the **minimum** tally across all sheets gives you the tightest upper-bound frequency estimate.
- **HyperLogLog (HLL):** Imagine flipping a fair coin until you see heads. If you hear someone got **15 tails in a row**, you can bet they played thousands of times. HLL tracks the longest run of leading zeros in each hash bucket and averages them with a harmonic mean—counting billions of unique visitors in roughly **12–16 KB of RAM**.

### 📈 Naive -> Bottleneck -> Optimal Progression
- **Naive Baseline:** Store every seen user ID, URL, or search term in a `HashSet<string>` or `Dictionary<string, long>`.
- **Bottleneck:** At 100 million keys (~40 bytes each including object headers and buckets), a `HashSet<string>` eats **4–8 GB of RAM** and pressures the .NET garbage collector.
- **Optimal Approach:** Trade exactness for massive memory compression. Use a **Bloom Filter** (`~10 bits/item` for `1%` false positive rate), a **Count-Min Sketch** for heavy-hitter frequency tracking, and **HyperLogLog** (`16 KB` fixed) for unique visitor counts.

### 💻 Complete C# Implementation (.NET 8/9)

```csharp
namespace Week_18.Reference;

/// <summary>
/// Shared fast 64-bit FNV-1a and SplitMix64 hash helpers for probabilistic data structures.
/// </summary>
internal static class ProbabilisticHash
{
    public static ulong Fnv1a64(string value, ulong seed = 14695981039346656037UL)
    {
        const ulong prime = 1099511628211UL;
        ulong hash = seed;
        foreach (char c in value)
        {
            hash ^= c;
            hash *= prime;
        }
        return SplitMix64(hash);
    }

    /// <summary>
    /// Strong finalizer ensuring high avalanche so every bit behaves independently.
    /// </summary>
    public static ulong SplitMix64(ulong x)
    {
        x += 0x9E3779B97F4A7C15UL;
        x = (x ^ (x >> 30)) * 0xBF58476D1CE4E5B9UL;
        x = (x ^ (x >> 27)) * 0x94D049BB133111EBUL;
        return x ^ (x >> 31);
    }
}

/// <summary>
/// Day 4A: Bloom Filter backed by System.Collections.BitArray.
/// Guarantees ZERO false negatives with a tunable false-positive probability.
/// </summary>
public sealed class BloomFilter
{
    private readonly BitArray _bits;
    private readonly int _bitCount;
    private readonly int _hashCount;

    public BloomFilter(int expectedItems, double falsePositiveRate = 0.01)
    {
        if (expectedItems <= 0) throw new ArgumentOutOfRangeException(nameof(expectedItems));
        if (falsePositiveRate <= 0.0 || falsePositiveRate >= 1.0)
            throw new ArgumentOutOfRangeException(nameof(falsePositiveRate));

        // Optimal bit array size: m = -(n * ln(p)) / (ln(2)^2)
        double ln2 = Math.Log(2.0);
        _bitCount = Math.Max(8, (int)Math.Ceiling(-expectedItems * Math.Log(falsePositiveRate) / (ln2 * ln2)));

        // Optimal hash count: k = (m / n) * ln(2)
        _hashCount = Math.Max(1, (int)Math.Round((_bitCount / (double)expectedItems) * ln2));
        _bits = new BitArray(_bitCount);
    }

    public int BitCount => _bitCount;
    public int HashCount => _hashCount;

    public void Add(string item)
    {
        if (item is null) throw new ArgumentNullException(nameof(item));

        // Double hashing (Kirsch-Mitzenmacher) derives k independent indices from just two hashes.
        ulong h1 = ProbabilisticHash.Fnv1a64(item);
        ulong h2 = ProbabilisticHash.Fnv1a64(item, 0xA0761D6478BD642FUL) | 1UL;

        for (int i = 0; i < _hashCount; i++)
        {
            int idx = (int)((h1 + (ulong)i * h2) % (ulong)_bitCount);
            _bits.Set(idx, true);
        }
    }

    public bool MightContain(string item)
    {
        if (item is null) return false;

        ulong h1 = ProbabilisticHash.Fnv1a64(item);
        ulong h2 = ProbabilisticHash.Fnv1a64(item, 0xA0761D6478BD642FUL) | 1UL;

        for (int i = 0; i < _hashCount; i++)
        {
            int idx = (int)((h1 + (ulong)i * h2) % (ulong)_bitCount);
            // If even a single bit is 0, the item was definitely never inserted.
            if (!_bits.Get(idx)) return false;
        }

        return true;
    }
}

/// <summary>
/// Day 4B: Count-Min Sketch for sub-linear frequency estimation and heavy-hitter detection.
/// Never underestimates counts; collisions can only add bounded upward noise.
/// </summary>
public sealed class CountMinSketch
{
    private readonly int _depth;
    private readonly int _width;
    private readonly int[] _table; // Flat row-major array for superior CPU cache locality.
    private readonly ulong[] _rowSeeds;

    public CountMinSketch(int width = 2048, int depth = 5)
    {
        if (width <= 0) throw new ArgumentOutOfRangeException(nameof(width));
        if (depth <= 0) throw new ArgumentOutOfRangeException(nameof(depth));

        _width = width;
        _depth = depth;
        _table = new int[width * depth];
        _rowSeeds = new ulong[depth];

        for (int r = 0; r < depth; r++)
        {
            _rowSeeds[r] = ProbabilisticHash.SplitMix64((ulong)(r + 1) * 0x517CC1B727220A95UL);
        }
    }

    public void Increment(string item, int count = 1)
    {
        if (item is null) throw new ArgumentNullException(nameof(item));
        if (count < 0) throw new ArgumentOutOfRangeException(nameof(count));

        for (int r = 0; r < _depth; r++)
        {
            int col = (int)(ProbabilisticHash.Fnv1a64(item, _rowSeeds[r]) % (ulong)_width);
            _table[r * _width + col] += count;
        }
    }

    public int EstimateFrequency(string item)
    {
        if (item is null) return 0;

        int minEstimate = int.MaxValue;
        for (int r = 0; r < _depth; r++)
        {
            int col = (int)(ProbabilisticHash.Fnv1a64(item, _rowSeeds[r]) % (ulong)_width);
            int bucket = _table[r * _width + col];
            if (bucket < minEstimate) minEstimate = bucket;
        }

        return minEstimate == int.MaxValue ? 0 : minEstimate;
    }
}

/// <summary>
/// Day 4C: Lightweight HyperLogLog sketch estimating unique cardinalities in constant memory.
/// Default precision p = 14 uses 16,384 bytes (16 KB) for ~0.81% standard error.
/// </summary>
public sealed class HyperLogLog
{
    private readonly int _precision;
    private readonly int _registerCount;
    private readonly byte[] _registers;
    private readonly double _alphaM;

    public HyperLogLog(int precision = 14)
    {
        if (precision < 4 || precision > 18)
            throw new ArgumentOutOfRangeException(nameof(precision), "Precision must be between 4 and 18.");

        _precision = precision;
        _registerCount = 1 << precision;
        _registers = new byte[_registerCount];

        // Standard HLL bias-correction constants.
        _alphaM = _registerCount switch
        {
            16 => 0.673,
            32 => 0.697,
            64 => 0.709,
            _ => 0.7213 / (1.0 + 1.079 / _registerCount)
        };
    }

    public void Add(string item)
    {
        if (item is null) throw new ArgumentNullException(nameof(item));

        ulong hash = ProbabilisticHash.Fnv1a64(item);
        // Top p bits choose the register bucket; remaining (64 - p) bits measure leading zeros.
        int bucket = (int)(hash >> (64 - _precision));
        ulong remaining = hash << _precision;

        int leadingZeros = remaining == 0
            ? (64 - _precision)
            : BitOperations.LeadingZeroCount(remaining);

        byte rank = (byte)(leadingZeros + 1);
        if (rank > _registers[bucket])
        {
            _registers[bucket] = rank;
        }
    }

    public long EstimateCardinality()
    {
        double harmonicSum = 0.0;
        int zeroRegisters = 0;

        for (int i = 0; i < _registerCount; i++)
        {
            byte rank = _registers[i];
            if (rank == 0) zeroRegisters++;
            harmonicSum += Math.Pow(2.0, -rank);
        }

        double estimate = _alphaM * _registerCount * _registerCount / harmonicSum;

        // Small-range correction (linear counting) dramatically improves accuracy when few items exist.
        if (estimate <= 2.5 * _registerCount && zeroRegisters > 0)
        {
            estimate = _registerCount * Math.Log(_registerCount / (double)zeroRegisters);
        }

        return (long)Math.Round(estimate);
    }
}
```

### ⚠️ Edge-Case Drills & Interview Talk-Track
- **Why Standard Bloom Filters Cannot Delete:** Clearing a bit back to `0` could silently erase another key that collided onto that bit, breaking the zero-false-negative guarantee. If you need deletions, use a Counting Bloom Filter (4-bit counters instead of 1-bit flags).
- **Small Cardinality Distortion in HLL:** Without the linear-counting correction (`zeroRegisters > 0`), raw HLL drastically overestimates tiny datasets (like 10 unique keys). Always include that branch!
- **Hash Collision Discipline:** Notice the `| 1UL` on `h2` in `BloomFilter`—making `h2` odd prevents degenerate step cycles when `_bitCount` happens to share factors with `h2`.
- **What to Say in the Interview:** *"In our write-heavy storage engine, keeping a Bloom Filter per SSTable in RAM lets us reject 99% of missing-key disk lookups using only ~10 bits per key. For fleet-wide unique visitor dashboards, Redis HyperLogLog uses 12 KB per metric instead of gigabytes of exact sets."*

---

## Day 05: Algorithmic Systems Design (Consistent Hashing & Rate Limiting)

### 💡 Intuitive Hook & Analogy
Imagine a **circular map with 3 warehouses** pinned around the perimeter. When a new warehouse opens, **consistent hashing** ensures only the packages sitting right between the new pin and its neighbor move—instead of reshuffling every package in the country. Adding **virtual nodes** is like giving each warehouse 100 smaller pins scattered randomly around the circle so no single warehouse gets stuck with an unfairly huge wedge of traffic.

For the **Sliding Window Counter** rate limiter, imagine looking at a **rolling 60-second window** across the border between two fixed minutes. Rather than storing every single timestamp from the last minute, you keep just two counters—last minute and this minute—and blend them proportionally based on how far you are into the current minute.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 18}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    V1["📍 Shard-A #1<br/>Angle: 20°"] --> K1["📦 Key: user_42<br/>(Routes to Shard-A)"]
    K1 --> V2["📍 Shard-B #1<br/>Angle: 110°"]
    V2 --> V3["📍 Shard-A #2<br/>Angle: 200°"]
    V3 --> K2["📦 Key: order_9<br/>(Routes to Shard-C)"]
    K2 --> V4["📍 Shard-C #1<br/>Angle: 290°"]
    V4 -->|"Wrap Around"| V1

    style V1 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style V3 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style V2 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style V4 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style K1 fill:#f3e5f5,stroke:#8e24aa,color:#4a148c
    style K2 fill:#f3e5f5,stroke:#8e24aa,color:#4a148c
```

### 📈 Naive -> Bottleneck -> Optimal Progression
- **Naive Baseline (Sharding):** Use `hash(key) % nodeCount`. Adding or removing 1 server invalidates nearly **100%** of keys and triggers a catastrophic cache stampede.
- **Naive Baseline (Rate Limiting):** Fixed Window Counter allows a `2x` burst right at the minute boundary (`00:59` + `01:00`). Sliding Window Log fixes bursts but stores `O(maxRequests)` timestamps per user.
- **Optimal Approach:** Use a **Consistent Hash Ring with Virtual Nodes** (rebuilt into a flat sorted snapshot for fast binary-search lookups) so adding 1 node only moves `~1/N` of keys. Pair it with a **Sliding Window Counter** rate limiter using `O(1)` memory per client and per-key locking for thread safety.

### 💻 Complete C# Implementation (.NET 8/9)

```csharp
namespace Week_18.Reference;

/// <summary>
/// Day 5A: Thread-safe Consistent Hash Ring with virtual nodes and snapshot binary search.
/// Minimizes key redistribution to ~1/N when shards are added or removed.
/// </summary>
public sealed class ConsistentHashRing<TNode> where TNode : notnull
{
    private readonly int _virtualNodes;
    private readonly object _writeLock = new();
    private readonly SortedDictionary<ulong, TNode> _ring = new();
    private readonly HashSet<TNode> _nodes = new();

    // Immutable snapshot swapped on topology changes so lookups run lock-free in O(log(N * V)).
    private volatile RingSnapshot _snapshot = RingSnapshot.Empty;

    private sealed record RingSnapshot(ulong[] Hashes, TNode[] Nodes, int PhysicalCount)
    {
        public static readonly RingSnapshot Empty = new(Array.Empty<ulong>(), Array.Empty<TNode>(), 0);
    }

    public ConsistentHashRing(int virtualNodesPerShard = 100)
    {
        if (virtualNodesPerShard <= 0)
            throw new ArgumentOutOfRangeException(nameof(virtualNodesPerShard));
        _virtualNodes = virtualNodesPerShard;
    }

    public int PhysicalNodeCount => _snapshot.PhysicalCount;

    public void AddNode(TNode node)
    {
        if (node is null) throw new ArgumentNullException(nameof(node));

        lock (_writeLock)
        {
            if (!_nodes.Add(node)) return;

            for (int v = 0; v < _virtualNodes; v++)
            {
                ulong hash = ProbabilisticHash.Fnv1a64($"{node}#vnode:{v}");
                // Collision guard: nudge hash forward linearly until an unused slot on the ring is found.
                while (_ring.ContainsKey(hash))
                {
                    hash++;
                }
                _ring[hash] = node;
            }

            RebuildSnapshot();
        }
    }

    public void RemoveNode(TNode node)
    {
        if (node is null) throw new ArgumentNullException(nameof(node));

        lock (_writeLock)
        {
            if (!_nodes.Remove(node)) return;

            List<ulong> keysToRemove = new();
            foreach (var kvp in _ring)
            {
                if (EqualityComparer<TNode>.Default.Equals(kvp.Value, node))
                {
                    keysToRemove.Add(kvp.Key);
                }
            }

            foreach (ulong k in keysToRemove) _ring.Remove(k);
            RebuildSnapshot();
        }
    }

    /// <summary>
    /// Resolves the target shard for <paramref name="key"/> in lock-free O(log(N * V)) time.
    /// </summary>
    public TNode GetNode(string key)
    {
        if (key is null) throw new ArgumentNullException(nameof(key));

        RingSnapshot snap = _snapshot;
        if (snap.Hashes.Length == 0)
            throw new InvalidOperationException("Cannot route key: consistent hash ring has no nodes.");

        ulong targetHash = ProbabilisticHash.Fnv1a64(key);
        int idx = Array.BinarySearch(snap.Hashes, targetHash);

        if (idx < 0)
        {
            // Bitwise complement gives the first ring position strictly clockwise of targetHash.
            idx = ~idx;
            // Wrap around past the end of the ring back to slot 0.
            if (idx == snap.Hashes.Length) idx = 0;
        }

        return snap.Nodes[idx];
    }

    private void RebuildSnapshot()
    {
        int count = _ring.Count;
        ulong[] hashes = new ulong[count];
        TNode[] nodes = new TNode[count];

        int i = 0;
        foreach (var kvp in _ring)
        {
            hashes[i] = kvp.Key;
            nodes[i] = kvp.Value;
            i++;
        }

        _snapshot = new RingSnapshot(hashes, nodes, _nodes.Count);
    }
}

/// <summary>
/// Day 5B: Thread-safe Sliding Window Counter rate limiter.
/// Uses O(1) memory per client key and blends the previous window proportionally to suppress boundary bursts.
/// </summary>
public sealed class SlidingWindowCounterRateLimiter
{
    private readonly int _maxRequests;
    private readonly TimeSpan _windowSize;
    private readonly Func<DateTimeOffset> _clock;
    private readonly ConcurrentDictionary<string, ClientWindow> _clients = new();

    private sealed class ClientWindow
    {
        public object SyncLock { get; } = new();
        public long CurrentWindowId { get; set; }
        public long CurrentCount { get; set; }
        public long PreviousCount { get; set; }
    }

    public SlidingWindowCounterRateLimiter(
        int maxRequests,
        TimeSpan windowSize,
        Func<DateTimeOffset>? clock = null)
    {
        if (maxRequests <= 0) throw new ArgumentOutOfRangeException(nameof(maxRequests));
        if (windowSize <= TimeSpan.Zero) throw new ArgumentOutOfRangeException(nameof(windowSize));

        _maxRequests = maxRequests;
        _windowSize = windowSize;
        _clock = clock ?? (() => DateTimeOffset.UtcNow);
    }

    /// <summary>
    /// Returns true if the request is allowed within the rate limit, false if throttled (HTTP 429).
    /// </summary>
    public bool AllowRequest(string clientKey)
    {
        if (string.IsNullOrEmpty(clientKey)) throw new ArgumentException("Client key cannot be empty.", nameof(clientKey));

        long nowTicks = _clock().UtcTicks;
        long windowTicks = _windowSize.Ticks;
        long windowId = nowTicks / windowTicks;
        long elapsedTicks = nowTicks % windowTicks;

        ClientWindow state = _clients.GetOrAdd(clientKey, _ => new ClientWindow
        {
            CurrentWindowId = windowId
        });

        lock (state.SyncLock)
        {
            if (windowId > state.CurrentWindowId)
            {
                long windowsPassed = windowId - state.CurrentWindowId;
                // If exactly one window elapsed, roll current count into previous; otherwise previous is expired.
                state.PreviousCount = windowsPassed == 1 ? state.CurrentCount : 0;
                state.CurrentCount = 0;
                state.CurrentWindowId = windowId;
            }

            // Weight the previous window linearly by the portion that still overlaps the rolling window.
            double previousWeight = 1.0 - (elapsedTicks / (double)windowTicks);
            double estimatedCount = (state.PreviousCount * previousWeight) + state.CurrentCount;

            if (estimatedCount >= _maxRequests)
            {
                return false;
            }

            state.CurrentCount++;
            return true;
        }
    }
}
```

### ⚠️ Edge-Case Drills & Interview Talk-Track
- **Empty Hash Ring & Collisions:** Always guard `snap.Hashes.Length == 0` with an explicit exception instead of crashing on modulo-by-zero or array indexing. The linear probe `while (_ring.ContainsKey(hash)) hash++;` handles rare 64-bit hash collisions cleanly.
- **Rate Limiter Idle Reset:** If a user makes 100 requests at `t = 0` and returns 5 minutes later, `windowsPassed > 1` ensures `PreviousCount` drops to `0` rather than erroneously throttling them.
- **Multi-Node Distributed Caveat:** An in-memory `ConcurrentDictionary` works for a single API gateway node. To share limits across a fleet, explain that you would move the two counters into **Redis** and execute the check-and-increment atomically inside a **Lua script** to eliminate cross-node race conditions.
- **What to Say in the Interview:** *"Consistent hashing with 100+ virtual nodes keeps shard variance tight while ensuring adding a node only moves `~1/N` of traffic. Pair it with a Sliding Window Counter for API throttling because it eliminates the 2x fixed-window burst using only two integers per client."*

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [🐍 Python Reference](Week_18_Extended_Python_Complete.md)
