# 📘 Week 15 Complete Playbook: Advanced Strings, Range Queries & Network Flow

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
>
> 💡 **Instructor Note:** *Use this playbook as your end-to-end interview reference for Week 15. Every topic follows the 8-Step Delivery Arc: clarifying bounds, spotting the bottleneck, building the physical intuition, tracing with real numbers, deconstructing Time/Auxiliary/Output space, writing production-grade C# & Python, and dry-running edge cases.*

---

## 🎯 Executive Summary & Interview Decision Flowchart

**Theme:** Z-Algorithm linear string matching, Segment Trees with Lazy Propagation, and Max Flow / Min Cut theorems.

When you reach this stage of interview preparation, you are no longer just looking for a working loop—you are choosing data structures that turn `O(N^2)` or exponential bottlenecks into `O(N)` or `O(log N)` guarantees. Use the decision flowchart below in the first two minutes of an interview to route directly to the right pattern.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Q["🎯 What Is the Core Bottleneck?"] -->|"🔍 Repeated Prefix / Pattern Checks"| Z["🔍 Z-Algorithm<br/>Reuse [L, R] Z-Box<br/>O(N + M) Time"]
    Q -->|"📊 Bulk Range Updates + Queries"| S["🌳 Lazy Segment Tree<br/>Defer via Sticky Notes<br/>O(log N) per Op"]
    Q -->|"🌊 Capacity Routing / Min Cut"| F["🌊 Dinic's Max Flow<br/>BFS Level + Undo Edges<br/>O(V^2 * E) Worst Case"]
    S -->|"Point Updates Only?"| FT["⚡ Fenwick Tree (BIT)<br/>Lighter Constant Factor"]

    style Q fill:#e1f5fe,stroke:#0288d1,stroke-width:2px,color:#01579b
    style Z fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
    style S fill:#fff3e0,stroke:#ef6c00,stroke-width:2px,color:#e65100
    style F fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px,color:#4a148c
    style FT fill:#fce4ec,stroke:#c2185b,stroke-width:2px,color:#880e4f
```

---

## 🧠 Pattern Decision Matrix (With Full Space Deconstruction)

Always separate **Auxiliary Space** (extra working memory inside the algorithm) from **Output Space** (the returned match list or cut set) when answering complexity questions.

| Problem Indicator | Recommended Approach | Time Complexity | Auxiliary Space | Output Space |
| :--- | :--- | :--- | :--- | :--- |
| Exact pattern search, prefix-suffix periods | Z-Algorithm (`[L, R]` Z-box) | `O(N + M)` | `O(N + M)` | `O(K)` for `K` matches (`O(N)` worst case) |
| Range queries with range updates | Segment Tree + Lazy Propagation | `O(N)` build, `O(log N)` op | `O(N)` (`4 * N` flat array) | `O(1)` per scalar query |
| Bipartite matching, bottlenecks, min cut | Residual Flow Graph (Dinic's) | `O(V^2 * E)` (`O(E * sqrt(V))` unit cap) | `O(V + E)` | `O(1)` for max flow (`O(E)` for min-cut edges) |
| Exponential subset search (`N <= 40`) | Meet-in-the-Middle | `O(2^(N/2) * (N/2))` | `O(2^(N/2))` | `O(1)` or `O(2^(N/2))` |
| Tree path aggregate queries | Heavy-Light Decomposition + SegTree | `O(log^2 N)` per query | `O(N)` | `O(1)` per scalar query |

---

## 📋 Step 1: Clarifying Bounds, Contracts & What to Say Out Loud

Before writing a single line of code, lock down the problem contract with your interviewer:

### Clarifying Questions Checklist
1. **Z-Algorithm (String Matching):**
   - Are `text` (length `N`) and `pattern` (length `M`) ASCII, Unicode, or lowercase English letters? What delimiter character is guaranteed **not** to appear in either string (e.g., `'\0'` or `'$'`)?
   - What should happen when `pattern` is empty (`""`), `text` is empty, or `M > N`? (Standard contract: return an empty list `[]`—or clarify if empty pattern matches at every index).
   - Are overlapping matches allowed (e.g., `"aa"` in `"aaa"` -> `[0, 1]`)?
2. **Lazy Segment Tree (Range Queries):**
   - Are indices `0`-based or `1`-based, and are intervals `[left, right]` inclusive?
   - Can `delta` be negative, and can sums exceed 32-bit signed integers? (Always commit to 64-bit `long` in C# and arbitrary-precision `int` in Python).
   - Is `nums` guaranteed non-empty, and is `left <= right` always enforced?
3. **Max Flow / Min Cut (Network Flow):**
   - Is the graph directed or undirected (undirected edges split into two opposite directed edges of capacity `c`), and can capacities be `0` or exceed `2^31 - 1`?
   - Can `source == sink`, or can the graph be disconnected (`source` cannot reach `sink` -> flow is `0`)?
   - Are there parallel edges or self-loops? (Adjacency list with edge objects handles parallel edges naturally; self-loops can be ignored).

### 🎙️ What to Say Out Loud (Interview Talk Track)
- **Z-Algorithm:** *"Brute force re-compares the pattern at every text index in `O(N * M)` time. Instead, I'll concatenate `pattern + sentinel + text` and maintain a sliding `[L, R]` window—our Z-box—which is the rightmost substring we've already proven matches the prefix. Whenever `i` is inside `[L, R]`, I can reuse the already-computed value at `i - L` instead of re-checking characters."*
- **Lazy Segment Tree:** *"Updating a range element-by-element costs `O(N)` per update. By organizing the array into a `4 * N` binary segment tree and placing a 'sticky note' (`lazy[node]`) on nodes completely covered by an update, I defer pushing changes to children until a future partial-overlap query or update actually needs them—keeping both updates and queries at `O(log N)`."*
- **Max Flow / Min Cut:** *"A greedy path search can trap flow on a suboptimal route. By pairing every forward edge with a backward residual edge, the algorithm gets an 'undo button' to redirect earlier flow onto better paths. Using Dinic's BFS level graph plus DFS blocking flow ensures we only push along shortest augmenting paths."*

---

## 🔍 Topic 1: Z-Algorithm (Linear String Matching)

### Physical Analogy & First-Principles Proof
Imagine you have a strip of tracing paper with the prefix of your string written on it. As you walk from left to right along the string, `[L, R]` marks the **furthest-reaching placement** where your tracing paper still lines up character-for-character with the string underneath:

- Because `S[L .. R]` is an exact photocopy of `S[0 .. R - L]`, any position `i` inside `[L, R]` has an identical twin at `k = i - L` near the start of the string.
- Therefore, whatever prefix length `Z[k]` matched starting at `k`, that exact same match is **already guaranteed** starting at `i`—up until you hit the right edge of your tracing paper (`R - i + 1`), because beyond `R` you haven't looked at the characters yet!
- **Why `O(N + M)` is guaranteed:** Every single character comparison either fails immediately (ending the inner `while` loop) or extends `R` strictly to the right by `1`. Since `R` starts at `0` and never moves backward past `N + M`, the inner `while` loop executes at most `N + M` successful extensions across the entire run.

### Step-by-Step Visual Trace: Z-Box Reuse & Extension
Let's trace `S = "aabxaabxcaabxaabxay"` (or a compact pattern-match example `pattern = "aba"`, `text = "abacaba"` -> `S = "aba$abacaba"`, length `11`). Let's trace `S = "aba$abacaba"` to see both **Z-box reuse** and **exact match detection** (`Z[i] == 3`):

| Step (`i`) | Char `S[i]` | `[L, R]` Before | Case Triggered | `Z[i]` | `[L, R]` After | Notes |
| :---: | :---: | :---: | :--- | :---: | :---: | :--- |
| `1` | `'b'` | `[0, 0]` | Outside `[L, R]` -> compare `S[1]` vs `S[0]` | `0` | `[0, 0]` | `'b' != 'a'`, no match |
| `2` | `'a'` | `[0, 0]` | Outside `[L, R]` -> `S[2] == S[0]`, `S[3] != S[1]` | `1` | `[2, 2]` | New Z-box `[2, 2]` |
| `3` | `'$'` | `[2, 2]` | Outside `[L, R]` -> `'$' != 'a'` | `0` | `[2, 2]` | Sentinel blocks cross-boundary matches |
| `4` | `'a'` | `[2, 2]` | Outside `[L, R]` -> matches `"aba"` (`S[4..6]`) | `3` | `[4, 6]` | **Match at text index `4 - 4 = 0`** |
| `5` | `'b'` | `[4, 6]` | Inside `[4, 6]`, twin `k = 5 - 4 = 1`, `Z[1] = 0 < 2` | `0` | `[4, 6]` | **Z-box reuse:** `0` comparisons needed! |
| `6` | `'a'` | `[4, 6]` | Inside `[4, 6]`, twin `k = 6 - 4 = 2`, `Z[2] = 1 == R - i + 1` | `1` | `[4, 6]` | Hits `R`, checks `S[7] ('c') != S[1] ('b')` |
| `7` | `'c'` | `[4, 6]` | Outside `[4, 6]` -> `'c' != 'a'` | `0` | `[4, 6]` | No match |
| `8` | `'a'` | `[4, 6]` | Outside `[4, 6]` -> matches `"aba"` (`S[8..10]`) | `3` | `[8, 10]` | **Match at text index `8 - 4 = 4`** |
| `9` | `'b'` | `[8, 10]` | Inside `[8, 10]`, twin `k = 1`, `Z[1] = 0` | `0` | `[8, 10]` | **Z-box reuse:** skipped! |
| `10` | `'a'` | `[8, 10]` | Inside `[8, 10]`, twin `k = 2`, `Z[2] = 1` | `1` | `[8, 10]` | Reaches end of string |

### Complete Implementation: Z-Algorithm (Pattern Search)

#### C# (.NET 8/9)

```csharp
using System;
using System.Collections.Generic;

namespace Week15Playbook
{
    public static class ZAlgorithm
    {
        /// <summary>
        /// Computes the Z-array where Z[i] is the length of the longest substring
        /// starting at index i that is also a prefix of s.
        /// </summary>
        public static int[] BuildZArray(string s)
        {
            if (s is null)
            {
                throw new ArgumentNullException(nameof(s));
            }

            int n = s.Length;
            int[] z = new int[n];
            if (n == 0)
            {
                return z;
            }

            int left = 0;
            int right = 0;

            for (int i = 1; i < n; i++)
            {
                // If i lies inside the known [left, right] Z-box, reuse the twin value at (i - left),
                // clamped to the remaining window length so we never assume past 'right'.
                if (i <= right)
                {
                    z[i] = Math.Min(right - i + 1, z[i - left]);
                }

                // Extend character-by-character beyond the reused prefix.
                while (i + z[i] < n && s[z[i]] == s[i + z[i]])
                {
                    z[i]++;
                }

                // If this match stretches past the old right boundary, slide the Z-box here.
                if (i + z[i] - 1 > right)
                {
                    left = i;
                    right = i + z[i] - 1;
                }
            }

            return z;
        }

        /// <summary>
        /// Returns all 0-indexed starting positions where pattern occurs in text.
        /// </summary>
        public static List<int> SearchPattern(string text, string pattern, char sentinel = '\0')
        {
            var matches = new List<int>();
            if (string.IsNullOrEmpty(text) || string.IsNullOrEmpty(pattern) || pattern.Length > text.Length)
            {
                return matches;
            }

            string combined = string.Concat(pattern, sentinel, text);
            int[] z = BuildZArray(combined);
            int offset = pattern.Length + 1;

            for (int i = offset; i < z.Length; i++)
            {
                if (z[i] == pattern.Length)
                {
                    matches.Add(i - offset);
                }
            }

            return matches;
        }
    }
}
```

#### Python (3.11+)

```python
from typing import List


def build_z_array(s: str) -> List[int]:
    """Compute Z-array where z[i] is the LCP length of s and s[i:]."""
    n = len(s)
    z = [0] * n
    if n == 0:
        return z

    left = 0
    right = 0

    for i in range(1, n):
        # Reuse the twin index (i - left) if i sits inside [left, right],
        # capped at the remaining distance to 'right' (uninspected territory).
        if i <= right:
            z[i] = min(right - i + 1, z[i - left])

        # Attempt to extend the match past the reused prefix.
        while i + z[i] < n and s[z[i]] == s[i + z[i]]:
            z[i] += 1

        # Update the rightmost Z-box if we discovered a further right boundary.
        if i + z[i] - 1 > right:
            left = i
            right = i + z[i] - 1

    return z


def search_pattern(text: str, pattern: str, sentinel: str = "\0") -> List[int]:
    """Return all 0-indexed starting positions of pattern in text in O(N + M) time."""
    if not text or not pattern or len(pattern) > len(text):
        return []

    combined = f"{pattern}{sentinel}{text}"
    z = build_z_array(combined)
    offset = len(pattern) + 1

    return [i - offset for i in range(offset, len(z)) if z[i] == len(pattern)]


if __name__ == "__main__":
    print(search_pattern("abacaba", "aba"))  # [0, 4]
    print(search_pattern("aaaaa", "aa"))     # [0, 1, 2, 3]
```

### Edge-Case Dry Run (Z-Algorithm)
- **Empty `pattern` or `text`, or `pattern.Length > text.Length`:** Guard clause returns `[]` in `O(1)` without building the combined string.
- **Single-character `text = "a"`, `pattern = "a"`:** `combined = "a\0a"`, `z = [0, 0, 1]`, `z[2] == 1` -> returns `[0]`.
- **Overlapping matches (`text = "aaaa"`, `pattern = "aa"`):** Sentinel blocks cross-boundary matching; `z` at text indices yields `[2, 2, 2, 1]` -> returns `[0, 1, 2]`.

---

## 🌳 Topic 2: Segment Tree with Lazy Propagation (Range Add & Range Sum)

### Physical Analogy & Why Lazy Propagation Works
Think of the Segment Tree as a company org chart where every manager (`node`) tracks the total salary of their team (`_tree[node]`). When you give a `+5` raise to an entire department (`left <= start && end <= right`), you do **not** walk down to every individual employee. Instead, you update the manager's total immediately (`+5 * team_size`) and stick a `+5` **sticky note** (`_lazy[node]`) on their door. You only peel off that sticky note and hand it to their two direct reports (`PushDown`) if a future query or partial update forces you to look inside that department.

### Step-by-Step Visual Trace: `PushDown` on Partial Overlap
Start with `nums = [2, 4, 6, 8, 10]` (indices `0..4`, initial sum `30`).
- **Node 1** covers `[0..4]` (`sum = 30`), **Node 2** covers `[0..2]` (`sum = 12`), **Node 3** covers `[3..4]` (`sum = 18`).
- Under Node 2: **Node 4** `[0..1]` (`sum = 6`), **Node 5** `[2..2]` (`sum = 6`).

1. **Operation 1: `UpdateRange(1, 3, +5)`**
   - Node 1 `[0..4]` partially overlaps `[1..3]` -> `PushDown` (nothing pending), recurse to Node 2 and Node 3.
   - Node 2 `[0..2]` partially overlaps `[1..3]` -> recurse to Node 4 `[0..1]` (partial -> updates `[1..1]` to `9`) and **Node 5 `[2..2]`** (fully covered -> `tree[5] = 11`, `lazy[5] = 5`).
   - Actually, let's see a multi-element lazy sticky note! Suppose we first run **`UpdateRange(0, 2, +10)`**:
     - **Node 2 `[0..2]`** is *completely covered* by `[0..2]`. We update `tree[2] = 12 + 10 * 3 = 42`, set `lazy[2] = 10`, and **stop** (children Node 4 and Node 5 remain untouched!).
2. **Operation 2: `QueryRange(2, 2)` (Triggers `PushDown` on Partial Overlap)**

| Step | Node & Interval | Overlap with `[2..2]` | `tree[node]` Before | `lazy[node]` Before | Action & State After |
| :---: | :--- | :--- | :---: | :---: | :--- |
| `1` | Node 1 `[0..4]` | Partial | `60` | `0` | `PushDown` is a no-op; recurse to Node 2 `[0..2]` |
| `2` | Node 2 `[0..2]` | **Partial** | `42` | **`10`** | **`PushDown(2, 0, 2)` fires!** `tree[4] = 6 + 10*2 = 26`, `lazy[4] = 10`; `tree[5] = 6 + 10*1 = 16`, `lazy[5] = 10`; `lazy[2] = 0` |
| `3` | Node 4 `[0..1]` | Outside `[2..2]` | `26` | `10` | Returns `0` immediately (sticky note stays on Node 4!) |
| `4` | Node 5 `[2..2]` | **Full Cover** | `16` | `10` | Returns `tree[5] = 16` (`6 + 10`) |

### Complete Implementation: Lazy Segment Tree

#### C# (.NET 8/9)

```csharp
using System;

namespace Week15Playbook
{
    public sealed class LazySegmentTree
    {
        private readonly int _n;
        private readonly long[] _tree;
        private readonly long[] _lazy;

        public LazySegmentTree(int[] nums)
        {
            if (nums == null || nums.Length == 0)
            {
                throw new ArgumentException("Input array must be non-null and non-empty.", nameof(nums));
            }

            _n = nums.Length;
            // A 4 * N flat buffer guarantees enough room for any complete binary tree over N leaves.
            _tree = new long[4 * _n];
            _lazy = new long[4 * _n];

            Build(nums, 1, 0, _n - 1);
        }

        private void Build(int[] nums, int node, int start, int end)
        {
            if (start == end)
            {
                _tree[node] = nums[start];
                return;
            }

            int mid = start + (end - start) / 2;
            Build(nums, 2 * node, start, mid);
            Build(nums, 2 * node + 1, mid + 1, end);
            _tree[node] = _tree[2 * node] + _tree[2 * node + 1];
        }

        // Push pending "sticky note" updates down one level before inspecting children.
        private void PushDown(int node, int start, int end)
        {
            long pending = _lazy[node];
            if (pending == 0 || start == end)
            {
                return;
            }

            int mid = start + (end - start) / 2;
            int leftChild = 2 * node;
            int rightChild = 2 * node + 1;

            _tree[leftChild] += pending * (mid - start + 1);
            _lazy[leftChild] += pending;

            _tree[rightChild] += pending * (end - mid);
            _lazy[rightChild] += pending;

            // Clear parent sticky note so it is never applied twice.
            _lazy[node] = 0;
        }

        public void UpdateRange(int left, int right, long delta)
        {
            if (left < 0 || right >= _n || left > right)
            {
                throw new ArgumentOutOfRangeException(nameof(left), "Invalid update range.");
            }

            UpdateRange(1, 0, _n - 1, left, right, delta);
        }

        private void UpdateRange(int node, int start, int end, int left, int right, long delta)
        {
            // Case 1: Completely outside target range.
            if (right < start || end < left)
            {
                return;
            }

            // Case 2: Completely covered — apply aggregate now and leave a sticky note for children.
            if (left <= start && end <= right)
            {
                _tree[node] += delta * (end - start + 1);
                _lazy[node] += delta;
                return;
            }

            // Case 3: Partial overlap — flush pending lazy value before recursing.
            PushDown(node, start, end);

            int mid = start + (end - start) / 2;
            UpdateRange(2 * node, start, mid, left, right, delta);
            UpdateRange(2 * node + 1, mid + 1, end, left, right, delta);
            _tree[node] = _tree[2 * node] + _tree[2 * node + 1];
        }

        public long QueryRange(int left, int right)
        {
            if (left < 0 || right >= _n || left > right)
            {
                throw new ArgumentOutOfRangeException(nameof(left), "Invalid query range.");
            }

            return QueryRange(1, 0, _n - 1, left, right);
        }

        private long QueryRange(int node, int start, int end, int left, int right)
        {
            if (right < start || end < left)
            {
                return 0;
            }

            if (left <= start && end <= right)
            {
                return _tree[node];
            }

            PushDown(node, start, end);

            int mid = start + (end - start) / 2;
            return QueryRange(2 * node, start, mid, left, right)
                 + QueryRange(2 * node + 1, mid + 1, end, left, right);
        }
    }
}
```

#### Python (3.11+)

```python
from typing import List


class LazySegmentTree:
    """Segment Tree supporting O(log N) range additions and range sum queries."""

    def __init__(self, nums: List[int]) -> None:
        if not nums:
            raise ValueError("Input array must be non-empty.")

        self._n = len(nums)
        # Flat 4 * N arrays avoid pointer overhead and improve cache locality.
        self._tree = [0] * (4 * self._n)
        self._lazy = [0] * (4 * self._n)
        self._build(nums, 1, 0, self._n - 1)

    def _build(self, nums: List[int], node: int, start: int, end: int) -> None:
        if start == end:
            self._tree[node] = nums[start]
            return

        mid = start + (end - start) // 2
        self._build(nums, 2 * node, start, mid)
        self._build(nums, 2 * node + 1, mid + 1, end)
        self._tree[node] = self._tree[2 * node] + self._tree[2 * node + 1]

    def _push_down(self, node: int, start: int, end: int) -> None:
        """Flush pending sticky-note updates to direct children before descending."""
        pending = self._lazy[node]
        if pending == 0 or start == end:
            return

        mid = start + (end - start) // 2
        left_child = 2 * node
        right_child = 2 * node + 1

        self._tree[left_child] += pending * (mid - start + 1)
        self._lazy[left_child] += pending

        self._tree[right_child] += pending * (end - mid)
        self._lazy[right_child] += pending

        # Clear parent sticky note so it is never applied more than once.
        self._lazy[node] = 0

    def update_range(self, left: int, right: int, delta: int) -> None:
        if left < 0 or right >= self._n or left > right:
            raise IndexError("Invalid update range.")
        self._update_range(1, 0, self._n - 1, left, right, delta)

    def _update_range(
        self, node: int, start: int, end: int, left: int, right: int, delta: int
    ) -> None:
        if right < start or end < left:
            return

        if left <= start and end <= right:
            self._tree[node] += delta * (end - start + 1)
            self._lazy[node] += delta
            return

        self._push_down(node, start, end)

        mid = start + (end - start) // 2
        self._update_range(2 * node, start, mid, left, right, delta)
        self._update_range(2 * node + 1, mid + 1, end, left, right, delta)
        self._tree[node] = self._tree[2 * node] + self._tree[2 * node + 1]

    def query_range(self, left: int, right: int) -> int:
        if left < 0 or right >= self._n or left > right:
            raise IndexError("Invalid query range.")
        return self._query_range(1, 0, self._n - 1, left, right)

    def _query_range(
        self, node: int, start: int, end: int, left: int, right: int
    ) -> int:
        if right < start or end < left:
            return 0

        if left <= start and end <= right:
            return self._tree[node]

        self._push_down(node, start, end)

        mid = start + (end - start) // 2
        return self._query_range(2 * node, start, mid, left, right) + self._query_range(
            2 * node + 1, mid + 1, end, left, right
        )
```

### Edge-Case Dry Run (Lazy Segment Tree)
- **Single-element array (`nums = [42]`, `left == right == 0`):** `start == end == 0`, so `PushDown` immediately returns (`start == end` guard), `UpdateRange(0, 0, -10)` updates `_tree[1]` to `32`, and `QueryRange(0, 0)` returns `32`.
- **Negative `delta` (`UpdateRange(1, 3, -100)`):** `pending = -100` adds `-100 * count` cleanly to `_tree` and `_lazy`; `pending == 0` check still works because negative deltas are non-zero.
- **Invalid bounds (`left > right` or `right >= _n`):** Caught immediately at the public entry point with `ArgumentOutOfRangeException` / `IndexError`.

---

## 🌊 Topic 3: Max Flow / Min Cut (Dinic's Algorithm & Residual Undo Edges)

### Why Residual Backward Edges Act as an "Undo Button"
Consider a 4-node diamond network where `S` sends water to `T` with pipe capacities:
`S -> A (10)`, `S -> B (10)`, `A -> B (10)`, `A -> T (10)`, `B -> T (10)`.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    S["🌊 Source S"] -->|"cap 10 (used 10)"| A["📍 Node A"]
    S -->|"cap 10"| B["📍 Node B"]
    A -->|"forward cap 10 (used 10)"| B
    B -.->|"residual undo cap 10"| A
    A -->|"cap 10"| T["🎯 Sink T"]
    B -->|"cap 10 (used 10)"| T

    style S fill:#e1f5fe,stroke:#0288d1,stroke-width:2px,color:#01579b
    style A fill:#fff3e0,stroke:#ef6c00,stroke-width:2px,color:#e65100
    style B fill:#fff3e0,stroke:#ef6c00,stroke-width:2px,color:#e65100
    style T fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
```

| Step | Augmenting Path Found | Bottleneck Flow | Residual Graph State After Step | Total Flow |
| :---: | :--- | :---: | :--- | :---: |
| `1` | Greedy path `S -> A -> B -> T` | `10` | `S->A`, `A->B`, `B->T` drop to `0`; **backward undo edge `B -> A` gains `+10`** | `10` |
| `2` | Next path `S -> B -> A -> T` (uses **undo edge `B -> A`**) | `10` | Cancels `A -> B` flow! `S->B` and `A->T` drop to `0` | `20` |
| `3` | BFS from `S` cannot reach `T` | `0` | No more augmenting paths; **Min Cut** = `{S}` vs `{A, B, T}` (capacity `10 + 10 = 20`) | **`20`** |

Without the backward residual edge `B -> A`, Step 2 would be impossible and the algorithm would get stuck at `10` instead of the true max flow `20`.

### Complete Implementation: Dinic's Max Flow & Min Cut

#### C# (.NET 8/9)

```csharp
using System;
using System.Collections.Generic;

namespace Week15Playbook
{
    public sealed class DinicMaxFlow
    {
        private sealed class Edge
        {
            public int To { get; }
            public int Rev { get; }
            public long Cap { get; set; }

            public Edge(int to, int rev, long cap)
            {
                To = to;
                Rev = rev;
                Cap = cap;
            }
        }

        private readonly int _n;
        private readonly List<Edge>[] _graph;
        private readonly int[] _level;
        private readonly int[] _ptr;

        public DinicMaxFlow(int vertices)
        {
            if (vertices <= 0)
            {
                throw new ArgumentOutOfRangeException(nameof(vertices), "Graph must have at least one vertex.");
            }

            _n = vertices;
            _graph = new List<Edge>[_n];
            for (int i = 0; i < _n; i++)
            {
                _graph[i] = new List<Edge>();
            }
            _level = new int[_n];
            _ptr = new int[_n];
        }

        public void AddEdge(int from, int to, long capacity)
        {
            if (capacity < 0)
            {
                throw new ArgumentOutOfRangeException(nameof(capacity), "Capacity must be non-negative.");
            }
            if (from == to || capacity == 0)
            {
                return;
            }

            var forward = new Edge(to, _graph[to].Count, capacity);
            // Residual backward edge starts at 0 capacity; grows as forward flow is pushed.
            var backward = new Edge(from, _graph[from].Count, 0);

            _graph[from].Add(forward);
            _graph[to].Add(backward);
        }

        private bool BuildLevelGraph(int source, int sink)
        {
            Array.Fill(_level, -1);
            _level[source] = 0;

            var queue = new Queue<int>();
            queue.Enqueue(source);

            while (queue.Count > 0)
            {
                int u = queue.Dequeue();
                foreach (Edge edge in _graph[u])
                {
                    if (edge.Cap > 0 && _level[edge.To] == -1)
                    {
                        _level[edge.To] = _level[u] + 1;
                        queue.Enqueue(edge.To);
                    }
                }
            }

            return _level[sink] != -1;
        }

        private long PushBlockingFlow(int u, int sink, long pushed)
        {
            if (pushed == 0 || u == sink)
            {
                return pushed;
            }

            // Current-arc optimization (_ptr[u]) skips dead-end edges already exhausted in this phase.
            for (; _ptr[u] < _graph[u].Count; _ptr[u]++)
            {
                Edge edge = _graph[u][_ptr[u]];
                if (_level[edge.To] != _level[u] + 1 || edge.Cap == 0)
                {
                    continue;
                }

                long flow = PushBlockingFlow(edge.To, sink, Math.Min(pushed, edge.Cap));
                if (flow == 0)
                {
                    continue;
                }

                edge.Cap -= flow;
                _graph[edge.To][edge.Rev].Cap += flow;
                return flow;
            }

            return 0;
        }

        public long ComputeMaxFlow(int source, int sink)
        {
            if (source == sink)
            {
                return 0;
            }

            long totalFlow = 0;
            while (BuildLevelGraph(source, sink))
            {
                Array.Fill(_ptr, 0);
                while (true)
                {
                    long pushed = PushBlockingFlow(source, sink, long.MaxValue);
                    if (pushed == 0)
                    {
                        break;
                    }
                    totalFlow += pushed;
                }
            }

            return totalFlow;
        }

        /// <summary>
        /// After ComputeMaxFlow finishes, returns which vertices remain reachable from source
        /// in the residual graph (defining the S-side of the Min Cut).
        /// </summary>
        public bool[] GetMinCutReachable(int source)
        {
            var visited = new bool[_n];
            var queue = new Queue<int>();
            visited[source] = true;
            queue.Enqueue(source);

            while (queue.Count > 0)
            {
                int u = queue.Dequeue();
                foreach (Edge edge in _graph[u])
                {
                    if (edge.Cap > 0 && !visited[edge.To])
                    {
                        visited[edge.To] = true;
                        queue.Enqueue(edge.To);
                    }
                }
            }

            return visited;
        }
    }
}
```

#### Python (3.11+)

```python
from collections import deque
from typing import List


class _Edge:
    __slots__ = ("to", "rev", "cap")

    def __init__(self, to: int, rev: int, cap: int) -> None:
        self.to = to
        self.rev = rev
        self.cap = cap


class DinicMaxFlow:
    """Dinic's Max Flow solver with BFS level graphs and current-arc DFS optimization."""

    def __init__(self, vertices: int) -> None:
        if vertices <= 0:
            raise ValueError("Graph must have at least one vertex.")
        self._n = vertices
        self._graph: List[List[_Edge]] = [[] for _ in range(vertices)]
        self._level = [-1] * vertices
        self._ptr = [0] * vertices

    def add_edge(self, u: int, v: int, capacity: int) -> None:
        if capacity < 0:
            raise ValueError("Capacity must be non-negative.")
        if u == v or capacity == 0:
            return

        forward = _Edge(v, len(self._graph[v]), capacity)
        # Residual undo edge starts at 0 capacity and grows when flow is pushed forward.
        backward = _Edge(u, len(self._graph[u]), 0)
        self._graph[u].append(forward)
        self._graph[v].append(backward)

    def _build_level_graph(self, source: int, sink: int) -> bool:
        self._level = [-1] * self._n
        self._level[source] = 0
        queue = deque([source])

        while queue:
            u = queue.popleft()
            for edge in self._graph[u]:
                if edge.cap > 0 and self._level[edge.to] == -1:
                    self._level[edge.to] = self._level[u] + 1
                    queue.append(edge.to)

        return self._level[sink] != -1

    def _push_blocking_flow(self, u: int, sink: int, pushed: int) -> int:
        if pushed == 0 or u == sink:
            return pushed

        # Current-arc pointer (_ptr[u]) avoids re-scanning saturated or dead-end edges.
        while self._ptr[u] < len(self._graph[u]):
            edge = self._graph[u][self._ptr[u]]
            if self._level[edge.to] == self._level[u] + 1 and edge.cap > 0:
                flow = self._push_blocking_flow(edge.to, sink, min(pushed, edge.cap))
                if flow > 0:
                    edge.cap -= flow
                    self._graph[edge.to][edge.rev].cap += flow
                    return flow
            self._ptr[u] += 1

        return 0

    def compute_max_flow(self, source: int, sink: int) -> int:
        if source == sink:
            return 0

        total_flow = 0
        inf = 10**18
        while self._build_level_graph(source, sink):
            self._ptr = [0] * self._n
            while True:
                pushed = self._push_blocking_flow(source, sink, inf)
                if pushed == 0:
                    break
                total_flow += pushed

        return total_flow

    def get_min_cut_reachable(self, source: int) -> List[bool]:
        """Return vertices still reachable from source in the final residual graph."""
        visited = [False] * self._n
        visited[source] = True
        queue = deque([source])

        while queue:
            u = queue.popleft()
            for edge in self._graph[u]:
                if edge.cap > 0 and not visited[edge.to]:
                    visited[edge.to] = True
                    queue.append(edge.to)

        return visited


if __name__ == "__main__":
    dinic = DinicMaxFlow(4)
    # Diamond graph: S=0, A=1, B=2, T=3
    dinic.add_edge(0, 1, 10)
    dinic.add_edge(0, 2, 10)
    dinic.add_edge(1, 2, 10)
    dinic.add_edge(1, 3, 10)
    dinic.add_edge(2, 3, 10)
    print(f"Max Flow: {dinic.compute_max_flow(0, 3)}")       # 20
    print(f"Min Cut S-side: {dinic.get_min_cut_reachable(0)}")  # [True, False, False, False]
```

### Edge-Case Dry Run (Max Flow / Min Cut)
- **Disconnected graph (`source` cannot reach `sink`):** `_build_level_graph(source, sink)` returns `False` on the very first iteration -> returns `0` immediately.
- **`source == sink`:** Guard clause returns `0` immediately without entering the BFS loop.
- **Zero-capacity edges or self-loops:** `AddEdge` skips them cleanly so they never pollute the adjacency list or cause infinite loops.

---

## 🛠️ Senior Trade-offs & Production Guards

1. **Memory Locality:** Cache misses often dominate asymptotic bounds on small-to-medium inputs. Flatten dynamic tree pointers into `4 * N` array buffers for Segment Trees and use `__slots__` or value/indexed arrays for flow graphs.
2. **Recursion Limits:** Guard deep recursion against stack overflow (in Python, default recursion limit is `1000` frames). Segment Trees are safely bounded at `O(log N)` depth, whereas Dinic's DFS on deep path graphs (`V > 1000`) should either raise `sys.setrecursionlimit` or use an explicit iterative stack.
3. **Overflow & Concurrency:** Always use 64-bit accumulators (`long` in C#) for range sums and flow capacities. When multiple threads read and write concurrently, use snapshot isolation or `ReaderWriterLockSlim` synchronization rather than unsynchronized shared mutations.

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
