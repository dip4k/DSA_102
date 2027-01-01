# Week 15 Extended Python Complete Reference (Python 3.11+)

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
>
> 💡 **Instructor Note:** *This Python (3.11+) guide provides complete, runnable reference implementations with type annotations, memory-conscious data structures, inline invariant comments, and clear comparisons to the [C# Extended Reference](Week_15_Extended_CSharp_Complete.md).*

---

## 🐍 Production-Grade Python Implementation Blueprint

This reference covers six high-ROI Week 15 patterns that show up repeatedly in Senior and Staff FAANG interviews when `N` climbs past `10^5` or when matching/routing constraints turn into graph problems:

1. **Z-Algorithm:** Linear-time exact string pattern matching (`O(N + M)`).
2. **Fenwick Tree (BIT):** Compact logarithmic prefix sums and point updates (`O(log N)`).
3. **Segment Tree:** Flexible logarithmic range queries and point updates (`O(log N)`).
4. **Edmonds-Karp Max Flow:** Shortest-augmenting-path BFS on residual graphs with built-in Min-Cut extraction.
5. **Dinic's Algorithm:** Level-graph BFS and blocking-flow DFS with dead-end pointer pruning.
6. **Maximum Bipartite Matching:** Unit-capacity network flow reduction with matched-pair extraction.

Before diving into code, keep this cross-language cheat sheet handy if you are switching between Python and C# during interview prep.

### Dual-Language API Parity: Python vs. C# Reference

| Component | Python Reference (`Week_15_Extended_Python_Complete.md`) | C# Reference (`Week_15_Extended_CSharp_Complete.md`) | Watch Out For |
| :--- | :--- | :--- | :--- |
| **Z-Algorithm Sentinel** | Uses `"\x01"` (ASCII 0x01 control char) | Uses `'\x01'` (ASCII 0x01 control char) | Both guides match! Using an unprintable control char avoids collisions with printable text such as `'$'`. |
| **Fenwick Tree Indexing** | **0-based** public API (`add(0, delta)`, `prefix_sum(index)`, `range_query(left, right)`) | **1-based** public API (`Add(1, delta)`, `PrefixSum(index)`, `QueryRange(left, right)`) | Calling `add(0, delta)` works in Python but corrupts/no-ops a 1-based C# tree (`i += i & -i` loops infinitely at `0`). |
| **Fenwick Construction** | Supports both `int` size and `List[int]` via `O(N)` linear build | Constructor takes `int n` only (populate via `Add` in `O(N log N)`) | Remember Python's linear `parent = i + (i & -i)` push trick saves a log factor at initialization. |
| **Segment Tree Root Index** | **0-based** root (`node = 0`, children `2 * node + 1` and `2 * node + 2`) | **1-based** root (`node = 1`, children `2 * node` and `2 * node + 1`) | Both allocate `4 * N` slots, but mixing `0`-based and `1`-based child formulas causes off-by-one bugs. |
| **Edmonds-Karp Return** | Adjacency list + residual matrix; returns `FlowResult` (max flow + Min-Cut partition & cut edges) | Adjacency matrix only; returns `int` max flow | Python preserves original `capacity` separately from `residual` so Min-Cut cut edges can be extracted accurately. |
| **Dinic Flow Bottleneck** | Uses `float("inf")` seed cast to `int` on return; `FlowEdge` uses `__slots__` | Uses `int.MaxValue` (`long` if capacities exceed `2^31 - 1`) | In Python, `int` is arbitrary-precision, so avoid leaving a raw `float("inf")` in arithmetic if a graph could overflow standard 64-bit bounds. |
| **Bipartite Matching** | `add_edge(u, v)` validates 0-based bounds `[0, left_count - 1]` and `[0, right_count - 1]` (raises `ValueError`) | `AddEdge(leftNode, rightNode)` validates 0-based bounds (throws `ArgumentOutOfRangeException`) | Both shift left nodes by `+1` and right nodes by `left_count + 1` to reserve vertex `0` for `source`. |

---

### Pattern 1: Z-Algorithm (Linear Exact String Matching)

**Mental Model (Sliding Stencil):** Imagine holding a transparent stencil of the string's opening characters (`prefix`) and sliding it across the text to see how far it lines up at each starting spot. Whenever you discover a long match window—called the **Z-box** `[left, right]`—you do not need to squint at every character inside that window from scratch. Because the inside of the box is an exact copy of the opening prefix, you can peek back at the mirrored offset `i - left` near the start of the string and copy its pre-measured match length instantly, only checking brand-new characters once you reach the window's right edge.

**From Naive to Optimal:**
- **Naive:** Align the pattern of length `M` at every starting index of a text of length `N` and compare character by character. That takes `O(N * M)` time.
- **Bottleneck:** On repetitive inputs like `"aaaa...ab"` vs `"aaaab"`, the naive loop throws away everything it just verified and re-compares the exact same characters from scratch on every shift.
- **Optimal:** Concatenate `pattern + sentinel + text` and compute the Z-array in `O(N + M)` time and `O(N + M)` space. Because `right` only ever moves forward across the combined string, every character comparison either extends `right` or ends a `while` loop mismatch—guaranteeing linear total work.

> **Dual-Language Note:** Both this Python guide and the C# guide use `"\x01"` / `'\x01'` as the separator sentinel. Using an unprintable control character prevents false matches when searching real text that contains dollar signs or punctuation. If your input can contain arbitrary binary bytes, either pass a custom sentinel not in either string or fall back to KMP (`O(1)` alphabet-agnostic).

```python
def build_z_array(s: str) -> list[int]:
    """
    Computes the Z-array for string s in O(N) time and O(N) space.
    Z[i] is the length of the longest substring starting at s[i]
    that matches a prefix of s starting at s[0].
    """
    n = len(s)
    z = [0] * n
    if n == 0:
        return z

    # [left, right] tracks the rightmost substring known to match prefix s[0..right-left].
    left, right = 0, 0
    for i in range(1, n):
        # If i lies inside the current Z-box, s[i..right] is identical to s[i-left..right-left].
        # We safely reuse the precomputed prefix match z[i - left], capped so we do not trust
        # characters beyond the verified right boundary of the Z-box.
        if i <= right:
            z[i] = min(right - i + 1, z[i - left])

        # Try to extend the match character by character beyond what the Z-box guaranteed.
        # Each successful increment pushes (i + z[i]) past right, keeping total work O(N).
        while i + z[i] < n and s[z[i]] == s[i + z[i]]:
            z[i] += 1

        # Whenever this match reaches further right than the previous Z-box, slide the box
        # forward so subsequent indices can reuse this newly verified prefix match.
        if i + z[i] - 1 > right:
            left, right = i, i + z[i] - 1

    return z


def find_all_occurrences(text: str, pattern: str) -> list[int]:
    """
    Finds all 0-based starting indices where pattern occurs in text using the Z-algorithm.
    Time Complexity: O(N + M) | Space Complexity: O(N + M)
    """
    if not pattern or not text or len(pattern) > len(text):
        return []

    # Sentinel guarantees no match can bleed across the boundary from pattern into text.
    # (Matches the C# reference's '\x01' sentinel to avoid printable-text collisions such as '$'.)
    separator = "\x01"
    combined = pattern + separator + text
    z = build_z_array(combined)

    m = len(pattern)
    offset = m + 1  # Skip pattern characters plus the single sentinel character.
    results: list[int] = []

    for i in range(offset, len(combined)):
        # Because the sentinel cannot match any character in pattern, z[i] can never exceed m.
        if z[i] == m:
            results.append(i - offset)

    return results
```

---

### Pattern 2: Fenwick Tree (Binary Indexed Tree)

**Mental Model (Overlapping Ledger Tabs):** Picture an accountant's ledger where, instead of storing only individual daily sales or re-adding the entire book every Friday, each row has a sticky tab covering a power-of-two chunk of days ending on that row. When you want the running total up to day `13` (`1101` in binary), you only peel off and add the tabs for `13` (`1101`), `12` (`1100`), and `8` (`1000`)—stripping off the lowest set bit (`i & -i`) at each jump—instead of adding all 13 receipts individually.

**From Naive to Optimal:**
- **Naive:** Maintain a plain array. Point updates take `O(1)`, but every range sum query scans `[left, right]` in `O(N)` time. Alternatively, maintain a static prefix-sum array: queries take `O(1)`, but every point update shifts up to `N` entries in `O(N)` time.
- **Bottleneck:** With `Q = 10^5` interleaved updates and prefix queries, either naive option degrades to `O(Q * N) = 10^10` operations and times out.
- **Optimal:** A Fenwick Tree balances both operations at `O(log N)` time with just `N + 1` integers of space and a remarkably small constant factor.

> **Dual-Language Note:** This Python `FenwickTree` exposes a **0-based** public API (`index` in `[0, n - 1]`) and shifts internally by `+1` to keep the bit math clean. By contrast, the C# reference uses a **1-based** public API (`index` in `[1, Size]`). Always confirm your indexing convention with your interviewer before writing the loop condition `i > 0` vs `i <= n`.

```python
from typing import List


class FenwickTree:
    """
    Binary Indexed Tree (Fenwick Tree) providing O(log N) point updates
    and O(log N) prefix/range queries with O(N) space.
    Public API uses 0-based indexing; internal storage is 1-based for bit manipulation.
    """

    def __init__(self, size_or_values: int | List[int]):
        if isinstance(size_or_values, int):
            if size_or_values < 0:
                raise ValueError("Tree size must be non-negative.")
            self.n = size_or_values
            self.tree = [0] * (self.n + 1)
        else:
            values = size_or_values
            self.n = len(values)
            self.tree = [0] * (self.n + 1)

            # O(N) linear construction: instead of calling add() N times in O(N log N),
            # each 1-based node i already holds its own value plus all earlier children that
            # pushed into it. We propagate node i's total once to its immediate parent.
            for i in range(1, self.n + 1):
                self.tree[i] += values[i - 1]
                # Lowest set bit (i & -i) equals the block length covered by node i;
                # adding it jumps directly to the next larger covering bucket.
                parent = i + (i & -i)
                if parent <= self.n:
                    self.tree[parent] += self.tree[i]

    def add(self, index: int, delta: int) -> None:
        """Adds delta to element at 0-based index in O(log N) time."""
        if not (0 <= index < self.n):
            raise IndexError(f"Index {index} out of bounds for size {self.n}.")
        i = index + 1  # Shift from 0-based caller index to 1-based BIT index.
        while i <= self.n:
            self.tree[i] += delta
            i += i & -i  # Move upward to every ancestor bucket covering this index.

    def prefix_sum(self, index: int) -> int:
        """Computes sum of elements in A[0...index] inclusive in O(log N) time."""
        if index < 0:
            return 0
        if index >= self.n:
            index = self.n - 1
        total = 0
        i = index + 1  # Shift to 1-based BIT index.
        while i > 0:
            total += self.tree[i]
            i -= i & -i  # Strip lowest set bit to jump to the preceding disjoint chunk.
        return total

    def range_query(self, left: int, right: int) -> int:
        """Computes sum of elements in A[left...right] inclusive in O(log N) time."""
        if left < 0 or right >= self.n or left > right:
            raise ValueError(f"Invalid range boundaries [{left}, {right}] for size {self.n}.")
        return self.prefix_sum(right) - self.prefix_sum(left - 1)
```

---

### Pattern 3: Segment Tree (Range Sum Queries & Point Updates)

**Mental Model (Hierarchical Summary Cards):** Think of an org chart made of summary index cards built above an array of `N` leaf entries. Each leaf card holds one raw number, and every manager card directly above two cards writes down the combined total of its left and right reports. When one leaf value changes, you only walk up the single chain of manager cards directly above it (`O(log N)`). When you ask for a range total `[ql, qr]`, you simply collect the highest-level manager cards whose teams fall completely inside your slice instead of interviewing every individual leaf.

**From Naive to Optimal:**
- **Naive:** Scan `[ql, qr]` for every sum query (`O(N)` per query).
- **Bottleneck:** Unlike a Fenwick Tree, which relies on invertible prefix subtraction (`prefix(r) - prefix(l - 1)`), many interview problems ask for **non-invertible** operations such as range minimum, range maximum, or GCD—where prefix subtraction simply does not work.
- **Optimal:** A Segment Tree stores every dyadic sub-interval directly in a binary tree backed by a flat array, giving `O(log N)` point updates and `O(log N)` range queries for *any* associative operation (sum, min, max, XOR, GCD).

> **Dual-Language Note:** Python places the root at index `0` with children `2 * node + 1` and `2 * node + 2`, whereas the C# reference places the root at index `1` with children `2 * node` and `2 * node + 1`. Both allocate `4 * N` slots because a complete binary tree over `N` leaves rounded up to the next power of two `P < 2N` uses at most `2 * P - 1 < 4 * N` nodes.

```python
class SegmentTree:
    """
    Segment Tree maintaining range sums and supporting point updates in O(log N) time.
    Uses 0-based root indexing (children at 2 * node + 1 and 2 * node + 2).
    """

    def __init__(self, arr: List[int]):
        self.n = len(arr)
        # Worst-case sizing: when n is just above a power of two (e.g., n = 2^k + 1),
        # the next full binary tree needs up to 4 * n slots in a flat array layout.
        # max(1, self.n) guards against allocating an empty backing list when arr is empty.
        self.tree = [0] * (4 * max(1, self.n))
        if self.n > 0:
            self._build(arr, 0, 0, self.n - 1)

    def _build(self, arr: List[int], node: int, start: int, end: int) -> None:
        # Base case: leaf node covers a single element [start, start].
        if start == end:
            self.tree[node] = arr[start]
            return

        # Split [start, end] cleanly in half; overflow-safe mid formula matches C# idiom.
        mid = start + (end - start) // 2
        left_child = 2 * node + 1
        right_child = 2 * node + 2

        self._build(arr, left_child, start, mid)
        self._build(arr, right_child, mid + 1, end)
        # Merge children bottom-up so parent always reflects the aggregate of [start, end].
        self.tree[node] = self.tree[left_child] + self.tree[right_child]

    def update(self, index: int, value: int) -> None:
        """Updates element at 0-based index to value in O(log N) time."""
        if not (0 <= index < self.n):
            raise IndexError(f"Index {index} out of bounds for size {self.n}.")

        def _update(node: int, start: int, end: int) -> None:
            if start == end:
                self.tree[node] = value
                return
            mid = start + (end - start) // 2
            left_child = 2 * node + 1
            right_child = 2 * node + 2
            # Recurse into only the half that contains index, keeping work O(log N).
            if index <= mid:
                _update(left_child, start, mid)
            else:
                _update(right_child, mid + 1, end)
            # Recompute aggregate along the ancestor path on the way back up.
            self.tree[node] = self.tree[left_child] + self.tree[right_child]

        _update(0, 0, self.n - 1)

    def query_range(self, ql: int, qr: int) -> int:
        """Returns range sum for A[ql...qr] inclusive in O(log N) time."""
        if ql < 0 or qr >= self.n or ql > qr:
            raise ValueError(f"Invalid query boundaries [{ql}, {qr}] for size {self.n}.")

        def _query(node: int, start: int, end: int) -> int:
            # Case 1: Completely disjoint from [ql, qr] -> return additive identity (0).
            if qr < start or ql > end:
                return 0
            # Case 2: Completely covered by [ql, qr] -> reuse precomputed node sum.
            if ql <= start and end <= qr:
                return self.tree[node]
            # Case 3: Partial overlap -> split and combine both halves (at most 4 nodes/level).
            mid = start + (end - start) // 2
            left_sum = _query(2 * node + 1, start, mid)
            right_sum = _query(2 * node + 2, mid + 1, end)
            return left_sum + right_sum

        return _query(0, 0, self.n - 1)
```

---

### Pattern 4: Edmonds-Karp Max Flow Algorithm & Min-Cut

**Mental Model (City Water Pipes with One-Way Valves & Reversible Debt):** Picture a network of water pipes running from a reservoir (`source`) to a treatment plant (`sink`). Every time you send `path_flow` gallons through a pipe `u -> v`, you simultaneously open a reverse "undo" pipe `v -> u` with `path_flow` capacity. Pushing water backward along that reverse edge later does not send water backwards in reality—it simply reroutes an earlier greedy choice so a better overall flow can pass through.

**From Naive to Optimal:**
- **Naive (Basic Ford-Fulkerson with DFS):** Pick any augmenting path with spare capacity and push flow along it.
- **Bottleneck:** With large capacities `C`, naive DFS can ping-pong back and forth across a tiny bottleneck edge of capacity `1`, taking `O(E * C)` time (e.g., `2 * 10^9` steps).
- **Optimal (Edmonds-Karp):** Always use **BFS** to pick the augmenting path with the **fewest edges**. This guarantees that shortest-path distances from `source` never decrease and bounds the total number of augmentations to `O(V * E)`, giving capacity-independent `O(V * E^2)` runtime.

> **Dual-Language Note:** Unlike the C# reference (which mutates a single `_capacity` matrix and returns only `int maxFlow`), this Python implementation stores `self.capacity` and `self.residual` separately alongside an adjacency list and returns a structured **`FlowResult`**. That lets you immediately inspect both `max_flow` and the exact **Min-Cut** partition (`source_partition`, `sink_partition`, `cut_edges`) with zero extra boilerplate.

```python
from collections import deque
from dataclasses import dataclass, field
from typing import List, Set, Tuple


@dataclass
class FlowResult:
    max_flow: int
    source_partition: Set[int] = field(default_factory=set)
    sink_partition: Set[int] = field(default_factory=set)
    cut_edges: List[Tuple[int, int, int]] = field(default_factory=list)


class EdmondsKarp:
    """
    Edmonds-Karp Max Flow and Min-Cut solver on residual networks.
    Time Complexity: O(V * E^2) | Space Complexity: O(V^2 + E)
    """

    def __init__(self, nodes: int):
        if nodes <= 0:
            raise ValueError("Node count must be positive.")
        self.n = nodes
        # Keep original capacity immutable for Min-Cut edge reporting; mutate residual only.
        self.capacity = [[0] * nodes for _ in range(nodes)]
        self.residual = [[0] * nodes for _ in range(nodes)]
        self.adj: List[List[int]] = [[] for _ in range(nodes)]

    def add_edge(self, u: int, v: int, cap: int) -> None:
        """Adds a directed edge from 0-based vertex u to v with non-negative capacity."""
        if not (0 <= u < self.n and 0 <= v < self.n):
            raise ValueError(f"Edge ({u}, {v}) out of bounds for {self.n} nodes.")
        if cap < 0:
            raise ValueError("Capacity must be non-negative.")
        self.capacity[u][v] += cap
        self.residual[u][v] += cap
        # Register both directions in the adjacency list so BFS can traverse reverse edges
        # when canceling/rerouting flow that was pushed earlier.
        self.adj[u].append(v)
        self.adj[v].append(u)

    def compute_max_flow_and_min_cut(self, source: int, sink: int) -> FlowResult:
        """Computes Maximum Flow and extracts the bottleneck Minimum Cut."""
        if not (0 <= source < self.n and 0 <= sink < self.n) or source == sink:
            raise ValueError("Invalid source or sink vertex.")

        max_flow = 0
        parent = [-1] * self.n

        def bfs() -> bool:
            # BFS always finds the augmenting path with the fewest edges, preventing
            # capacity-dependent ping-ponging and bounding total augmentations to O(V * E).
            parent[:] = [-1] * self.n
            parent[source] = source
            q = deque([source])
            while q:
                u = q.popleft()
                for v in self.adj[u]:
                    if parent[v] == -1 and self.residual[u][v] > 0:
                        parent[v] = u
                        if v == sink:
                            return True
                        q.append(v)
            return False

        # Step 1: Augment flow along shortest residual paths until no s -> t path remains.
        while bfs():
            path_flow = float("inf")
            curr = sink
            while curr != source:
                p = parent[curr]
                path_flow = min(path_flow, self.residual[p][curr])
                curr = p

            bottleneck = int(path_flow)
            curr = sink
            while curr != source:
                p = parent[curr]
                # Consume forward residual capacity and add symmetric reverse undo capacity.
                self.residual[p][curr] -= bottleneck
                self.residual[curr][p] += bottleneck
                curr = p

            max_flow += bottleneck

        # Step 2: Min-Cut partition extraction (Max-Flow Min-Cut Theorem).
        # Every vertex still reachable from source via positive residual edges belongs to
        # the source side (S). Any original edge crossing from S to T = V \ S is saturated
        # and forms a minimum-capacity cut separating source from sink.
        source_set: Set[int] = {source}
        q = deque([source])
        while q:
            u = q.popleft()
            for v in self.adj[u]:
                if v not in source_set and self.residual[u][v] > 0:
                    source_set.add(v)
                    q.append(v)

        sink_set = {i for i in range(self.n) if i not in source_set}
        cut_edges: List[Tuple[int, int, int]] = []
        seen_edges: Set[Tuple[int, int]] = set()
        for u in source_set:
            for v in self.adj[u]:
                if v in sink_set and self.capacity[u][v] > 0 and (u, v) not in seen_edges:
                    seen_edges.add((u, v))
                    cut_edges.append((u, v, self.capacity[u][v]))

        return FlowResult(
            max_flow=max_flow,
            source_partition=source_set,
            sink_partition=sink_set,
            cut_edges=cut_edges,
        )
```

---

### Pattern 5: Dinic's Maximum Flow Algorithm

**Mental Model (Layered Traffic Lanes):** Instead of dispatching a fresh city-wide BFS scout for every single augmenting path like Edmonds-Karp, Dinic builds a one-way **layered highway** (level graph with distances `0`, `1`, `2`, ...) once per phase where every lane strictly moves one hop closer to the sink. Then DFS dispatches wave after wave of trucks through those lanes simultaneously, putting up "Road Closed" cones (`ptr[u]`) the instant a lane is full or hits a dead end so no later DFS wastes time re-exploring it.

**From Naive to Optimal:**
- **Naive (Edmonds-Karp):** Runs `O(V * E)` separate BFS traversals, sending flow down just one path per BFS (`O(V * E^2)` total).
- **Bottleneck:** On dense graphs or large bipartite matching instances (`V = 10^4`, `E = 10^5`), re-running BFS for every single augmenting path is far too slow.
- **Optimal (Dinic):** Groups all equal-length shortest paths into a single BFS **level graph** and pushes a complete **blocking flow** with current-arc pruning (`ptr[u]`). Runtime improves to `O(V^2 * E)` in general and `O(E * sqrt(V))` on unit-capacity and bipartite networks.

> **Memory & Symmetry Notes:**
> - **`FlowEdge.__slots__`:** Declaring `__slots__ = ("to", "capacity", "flow", "rev_index")` removes the per-instance Python `__dict__`, cutting memory footprint sharply and speeding up attribute lookups when storing hundreds of thousands of directed edges.
> - **Residual Symmetry:** Every `add_edge(u, v, capacity)` appends a paired `forward` edge at `adj[u]` and a `0`-capacity `backward` edge at `adj[v]`, storing each other's list indices in `rev_index`. That guarantees `adj[u][k]` and `adj[edge.to][edge.rev_index]` stay exact inverses when updating `edge.flow += pushed` and `rev.flow -= pushed`.

```python
class FlowEdge:
    # __slots__ omits the per-object __dict__, shrinking RAM usage and speeding up
    # high-volume edge traversals inside Dinic's inner DFS loop.
    __slots__ = ("to", "capacity", "flow", "rev_index")

    def __init__(self, to: int, capacity: int, rev_index: int):
        self.to = to
        self.capacity = capacity
        self.flow = 0
        self.rev_index = rev_index


class Dinic:
    """
    Dinic's Algorithm for Maximum Network Flow using 0-based vertex indexing.
    Time Complexity: O(V^2 * E) general, O(E * sqrt(V)) unit/bipartite networks.
    """

    def __init__(self, nodes: int):
        if nodes <= 0:
            raise ValueError("Node count must be positive.")
        self.n = nodes
        self.adj: List[List[FlowEdge]] = [[] for _ in range(nodes)]
        self.level = [-1] * nodes
        self.ptr = [0] * nodes

    def add_edge(self, u: int, v: int, capacity: int) -> None:
        """Adds a directed edge (u -> v) and its symmetric 0-capacity residual partner."""
        if not (0 <= u < self.n and 0 <= v < self.n):
            raise ValueError(f"Edge ({u}, {v}) out of bounds for {self.n} nodes.")
        if capacity < 0:
            raise ValueError("Capacity must be non-negative.")

        # Record each edge's index in the opposite adjacency list BEFORE appending so
        # forward and backward edges maintain O(1) symmetric residual lookups.
        forward = FlowEdge(v, capacity, len(self.adj[v]))
        backward = FlowEdge(u, 0, len(self.adj[u]))
        self.adj[u].append(forward)
        self.adj[v].append(backward)

    def compute_max_flow(self, source: int, sink: int) -> int:
        """Computes Maximum Flow from source to sink."""
        if not (0 <= source < self.n and 0 <= sink < self.n) or source == sink:
            raise ValueError("Invalid source or sink vertex.")

        total_flow = 0

        # Each BFS phase strictly increases the shortest distance from source to sink.
        while self._bfs(source, sink):
            self.ptr[:] = [0] * self.n  # Reset dead-end pointers for the new level graph.
            while True:
                pushed = self._dfs(source, sink, float("inf"))
                if pushed == 0:
                    break
                total_flow += pushed

        return total_flow

    def _bfs(self, source: int, sink: int) -> bool:
        self.level[:] = [-1] * self.n
        self.level[source] = 0
        q = deque([source])

        while q:
            u = q.popleft()
            for edge in self.adj[u]:
                if edge.capacity - edge.flow > 0 and self.level[edge.to] == -1:
                    self.level[edge.to] = self.level[u] + 1
                    q.append(edge.to)

        return self.level[sink] != -1

    def _dfs(self, u: int, sink: int, flow_in: float) -> int:
        if u == sink or flow_in == 0:
            return int(flow_in)

        # Current-arc optimization (dead-end pruning): self.ptr[u] remembers the first
        # outgoing edge that has NOT yet been proven saturated or dead-ended in this phase.
        # Advancing ptr[u] guarantees we never rescan exhausted edges until the next BFS.
        for i in range(self.ptr[u], len(self.adj[u])):
            self.ptr[u] = i
            edge = self.adj[u][i]

            if self.level[edge.to] == self.level[u] + 1 and edge.capacity - edge.flow > 0:
                bottleneck = min(flow_in, edge.capacity - edge.flow)
                pushed = self._dfs(edge.to, sink, bottleneck)

                if pushed > 0:
                    edge.flow += pushed
                    # Symmetric residual update: decrement reverse edge flow so future
                    # phases can undo/reroute this unit of flow if needed.
                    self.adj[edge.to][edge.rev_index].flow -= pushed
                    return pushed

        return 0
```

---

### Pattern 6: Maximum Bipartite Matching

**Mental Model (One-Ticket-Per-Person Job Fair):** Picture a room with job applicants on the left and open desks on the right, where each applicant holds exactly 1 ticket to accept a desk and each desk accepts exactly 1 ticket. By placing an organizer (`source`) behind the applicants handing out 1 ticket each and an exit checker (`sink`) behind the desks collecting 1 ticket each—connecting every edge with capacity `1`—finding the maximum number of hired pairs becomes identical to pushing the maximum flow of tickets from `source` to `sink`.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    S["🚰 Source<br/>(node 0)"] -->|"cap 1"| L0["👤 Left 0<br/>(node 1)"]
    S -->|"cap 1"| L1["👤 Left 1<br/>(node 2)"]
    L0 -->|"cap 1"| R0["💼 Right 0<br/>(node left_count + 1)"]
    L0 -->|"cap 1"| R1["💼 Right 1<br/>(node left_count + 2)"]
    L1 -->|"cap 1"| R1
    R0 -->|"cap 1"| T["🎯 Sink<br/>(node left + right + 1)"]
    R1 -->|"cap 1"| T
    style S fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style T fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style L0 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style L1 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style R0 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style R1 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
```

**From Naive to Optimal:**
- **Naive:** Try every subset of edges or backtrack across assignments to maximize valid pairs—exponential `O(2^E)` worst case.
- **Bottleneck:** Greedy matching ("assign the first available role") fails whenever an early applicant steals the only role a later applicant could take.
- **Optimal:** Reduce the bipartite graph to a unit-capacity flow network and solve it with Dinic's Algorithm in `O(E * sqrt(V))` time. Reverse residual edges automatically handle reassigning earlier greedy matches whenever a longer augmenting path opens up a larger total matching.

> **0-Based Indexing Contract:** Callers pass 0-based indices `u in [0, left_count - 1]` and `v in [0, right_count - 1]` to `add_edge(u, v)`. Internally, node `0` is reserved for `source`, left nodes occupy `[1, left_count]`, right nodes occupy `[left_count + 1, left_count + right_count]`, and `sink` sits at `left_count + right_count + 1`.

```python
class MaximumBipartiteMatching:
    """
    Solves Maximum Bipartite Matching via Dinic's Algorithm in O(E * sqrt(V)) time.
    Uses 0-based indexing: left nodes in [0, left_count - 1], right nodes in [0, right_count - 1].
    """

    def __init__(self, left_count: int, right_count: int):
        if left_count < 0 or right_count < 0:
            raise ValueError("Partition sizes must be non-negative.")
        self.left_count = left_count
        self.right_count = right_count
        self.edges: List[Tuple[int, int]] = []

    def add_edge(self, u: int, v: int) -> None:
        """
        Adds a candidate matching edge between 0-based left node u and right node v.
        Raises ValueError if either endpoint falls outside its partition bounds.
        """
        if not (0 <= u < self.left_count):
            raise ValueError(f"Left node {u} out of bounds for left_count={self.left_count}.")
        if not (0 <= v < self.right_count):
            raise ValueError(f"Right node {v} out of bounds for right_count={self.right_count}.")
        self.edges.append((u, v))

    def solve(self) -> Tuple[int, List[Tuple[int, int]]]:
        """Returns (max_matching_size, list_of_matched_0_based_pairs)."""
        if self.left_count == 0 or self.right_count == 0 or not self.edges:
            return 0, []

        source = 0
        sink = self.left_count + self.right_count + 1
        total_nodes = sink + 1

        dinic = Dinic(total_nodes)

        # 1. Source (0) -> Left partition [1 .. left_count], each with unit capacity.
        for left_node in range(1, self.left_count + 1):
            dinic.add_edge(source, left_node, 1)

        # 2. Left -> Right candidate edges, shifted past source (0) and left partition.
        for u, v in self.edges:
            dinic.add_edge(u + 1, self.left_count + v + 1, 1)

        # 3. Right partition [left_count + 1 .. left_count + right_count] -> Sink.
        for right_node in range(1, self.right_count + 1):
            dinic.add_edge(self.left_count + right_node, sink, 1)

        max_matching = dinic.compute_max_flow(source, sink)

        # Extract matched pairs by translating internal flow-graph IDs back to 0-based inputs:
        # - left_idx  = internal_left_id - 1
        # - right_idx = internal_right_id - left_count - 1
        matches: List[Tuple[int, int]] = []
        for left_node in range(1, self.left_count + 1):
            for edge in dinic.adj[left_node]:
                # Only inspect forward candidate edges (capacity > 0) carrying flow == 1.
                # Skipping edge.to == source avoids ever reporting a reverse source edge.
                if edge.capacity > 0 and edge.flow == 1 and edge.to != source:
                    right_idx = edge.to - self.left_count - 1
                    matches.append((left_node - 1, right_idx))

        return max_matching, matches
```

---

## 🧪 Edge-Case Dry-Run Table

Walk through these boundary inputs in an interview before declaring your code complete:

| Pattern | Edge Case Input | Expected Behavior & Why It Works |
| :--- | :--- | :--- |
| **Z-Algorithm** | `text = ""` or `pattern = ""` or `len(pattern) > len(text)` | `find_all_occurrences` returns `[]` immediately; `build_z_array("")` returns `[]` without touching `z[0]`. |
| **Z-Algorithm** | `text = "a$b"`, `pattern = "$"` | The shared `"\x01"` sentinel does not collide with `'$'`, returning `[1]` accurately. |
| **Fenwick Tree** | Single element `values = [42]` | `self.n = 1`, `tree = [0, 42]`. `prefix_sum(0) == 42`, `range_query(0, 0) == 42`, `prefix_sum(-1) == 0`. `add(1, 5)` raises `IndexError`. |
| **Segment Tree** | Single element `arr = [7]` | `tree` allocates `4 * 1 = 4` slots; `_build` sets `tree[0] = 7`. `query_range(0, 0) == 7`; `update(0, 12)` updates root directly. |
| **Segment Tree** | Empty array `arr = []` | `max(1, self.n)` keeps `tree` valid (`[0, 0, 0, 0]`) and skips `_build`; queries/updates fail cleanly via bounds checks. |
| **Edmonds-Karp / Dinic** | Directed edge with `capacity = 0` | Accepted as non-negative; BFS checks `residual > 0` / `capacity - flow > 0`, so zero-capacity edges are safely ignored during augmentation and excluded from Min-Cut `cut_edges`. |
| **Edmonds-Karp** | Parallel edges `(u, v, 3)` and `(u, v, 5)` | `self.capacity[u][v]` and `self.residual[u][v]` both accumulate to `8`; `seen_edges` ensures `(u, v, 8)` is reported only once in `cut_edges`. |
| **Maximum Bipartite Matching** | Disconnected bipartite graph (valid nodes, `edges = []` or isolated components) | Returns `(0, [])` immediately when `edges` is empty; when only a subset of nodes have edges, unreachable nodes contribute `0` flow and only matched pairs are extracted. |
| **Maximum Bipartite Matching** | Out-of-bounds call `add_edge(left_count, 0)` | Raises `ValueError` immediately at insertion time instead of silently creating corrupt cross-partition edges inside Dinic. |

---

## 🎙️ Interview Talk-Track & Follow-Up Curveballs

- **Recursive vs. Iterative Segment Tree:** In Python, recursive Segment Trees are fast to write and read on a whiteboard, and their call stack depth is only `ceil(log2(N))` (about `17` frames for `N = 10^5`), so they will not hit Python's default recursion limit of `1000`. If an interviewer asks for **maximum throughput** or **zero recursion overhead**, pivot to an iterative bottom-up array tree of size `2 * N` (leaves at `N .. 2N - 1`, parents at `i >> 1`).
- **`float("inf")` Bottleneck vs. `int`:** In Python, `int` grows to arbitrary precision, so `float("inf")` works as a convenient sentinel inside `EdmondsKarp` and `Dinic` without needing a magic constant like `10**18`. Always cast the final bottleneck back to `int` before updating `max_flow` so return values stay exact integers (important if capacities exceed `2^53`, where IEEE 754 floats lose precision). In C#, use `long.MaxValue` instead of `int.MaxValue` whenever capacities can sum past `2 * 10^9`.
- **Deep Dinic Graphs & Recursion Limit:** On very long unit-capacity chains (`V > 1000`), Dinic's recursive `_dfs` can approach Python's default recursion limit (`1000`). Mention `sys.setrecursionlimit(...)` or converting `_dfs` to an explicit stack if constraints allow long chains.
- **When to Choose Fenwick vs. Segment Tree:** Reach for a **Fenwick Tree** first when you only need prefix/range sums (or frequency counts) with point updates—it is half the code, uses `N + 1` space, and beats Segment Trees on constant factor. Reach for a **Segment Tree** when the query is **non-invertible** (min, max, GCD) or when range updates (lazy propagation) are required.
- **When to Choose Edmonds-Karp vs. Dinic:** On small graphs (`V <= 500`), Edmonds-Karp is shorter to type and lets you cleanly extract the Min-Cut partition. On large graphs or bipartite matching (`E` up to `10^5`), Dinic is strongly preferred because its blocking-flow phases drop bipartite runtime to `O(E * sqrt(V))`.

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
