# 🐍 Week 17 Extended Python Complete (v8)

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
>
> 💡 **Instructor Note:** *This Python 3.11+ reference guide provides clean, typed, well-commented implementations for Week 17's five advanced paradigms: Convex Hull Trick, Slope Trick, Combinatorial Game Theory (Sprague-Grundy / MEX), Combinatorics (Stars & Bars, PIE, Modular `nCr`, Lucas' Theorem), and Catalan Numbers. Every section pairs plain-English intuition with quick `assert`-based self-tests designed for rapid whiteboard prototyping and interview dry-runs.*
>
> [!NOTE]
> **Folder Naming Note:** The directory is still named `week_17_advanced_graphs_hld_fft/` for repository link stability, even though the active Week 17 syllabus in [README.md](README.md) covers **DP Optimization, Game Theory, and Combinatorics** (Days 1–5).

---

## 🎯 How to Use This Guide

Week 17 marks the shift from standard dynamic programming (`O(N^2)` nested loops) to breaking the quadratic barrier (`O(N log N)` or amortized `O(N)`), while rounding out high-frequency counting and game-theory tools.

- **Must-have interview skills:** Recognize when a quadratic DP transition has a linear form `dp[i] = min(dp[j] + m_j * x_i + b_j)`, compute `MEX` and Grundy numbers by hand on a small DAG, apply the XOR Nim-sum rule, and map counting problems to Stars & Bars or Catalan numbers.
- **Should-have senior depth:** Explain *why* a convex hull lower envelope safely drops dominated lines, avoid floating-point division with integer cross-multiplication, solve continuous L1 minimization with Slope Trick, and compute `nCr mod p` for large `N <= 10^18` using Lucas' Theorem.
- **Stretch / quant mastery:** Extend monotone CHT to arbitrary query or slope order using a Li Chao Tree, or handle non-convex cost functions with Divide-and-Conquer DP.

| Day | Module Link | Core Python Pattern |
| :--- | :--- | :--- |
| **Day 01** | [Convex Hull Trick DP Optimization](Week_17_Day_01_Convex_Hull_Trick_DP_Optimization_Instructional.md) | `collections.deque` lower envelope with integer cross-multiplication |
| **Day 02** | [Slope Trick](Week_17_Day_02_Slope_Trick_Instructional.md) | `heapq` dual priority queues tracking piecewise-linear inflection points |
| **Day 03** | [Game Theory & Nimbers](Week_17_Day_03_Game_Theory_Nimbers_Instructional.md) | Memoized Sprague-Grundy `MEX` + bitwise XOR Nim-sum driver |
| **Day 04** | [Combinatorics & Counting](Week_17_Day_04_Combinatorics_And_Counting_Instructional.md) | Stars & Bars, Inclusion-Exclusion (PIE), Modular `nCr`, Lucas' Theorem |
| **Day 05** | [Catalan Numbers & Advanced Counting](Week_17_Day_05_Catalan_Numbers_And_Advanced_Counting_Instructional.md) | DP & closed-form Catalan builders mapped to LC 96 and LC 22 |

---

## 1. Convex Hull Trick (CHT) — Lower Envelope DP Optimization

### Naive -> Bottleneck -> Optimal

1. **Naive Baseline (`O(N^2)`):** Suppose your DP recurrence has the shape `dp[i] = min_{j < i}(dp[j] + m_j * x_i + b_j)`, where each earlier state `j` defines a straight line `y = m_j * x + b_j`. Checking every previous state `j` for every `i` takes `O(N^2)` time, which times out as soon as `N` reaches `10^5`.
2. **Spotting the Bottleneck:** We are repeatedly evaluating *every* old line at the new query `x_i`, even though most old lines sit permanently above some combination of two other lines and can never be the cheapest choice for any future `x`.
3. **Optimal Idea (`O(N)` amortized with monotone slopes & queries):** Maintain a **line container**—simply a data structure that stores active straight lines `y = m * x + b` and answers "which line gives the smallest `y` at coordinate `x`?" Picture plotting each pricing plan (base fee `b` plus per-mile rate `m`) on graph paper and looking up from underneath. The jagged floor made of whichever line is lowest at each distance is the **convex hull lower envelope**. When slopes arrive in strictly decreasing order (`m1 > m2 > m3`) and queries arrive in non-decreasing order (`x_1 <= x_2 <= ...`), a `collections.deque` keeps only the lines on that floor and drops dominated lines forever.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Q["🔍 DP transition:<br/>dp[i] = min(dp[j] + m_j * x_i + b_j)"] --> M1{"Are slopes monotone<br/>(strictly decreasing)?"}
    M1 -->|Yes| M2{"Are queries x_i<br/>monotone (increasing)?"}
    M1 -->|No| LC["🌳 Li Chao Tree<br/>O(N log X)"]
    M2 -->|Yes| DQ["⚡ CHT Deque<br/>Amortized O(1) / step"]
    M2 -->|No| BS["🔎 CHT + Binary Search<br/>O(N log N)"]

    style Q fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style M1 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style M2 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style DQ fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style BS fill:#f3e5f5,stroke:#8e24aa,color:#4a148c
    style LC fill:#ffebee,stroke:#c62828,color:#b71c1c
```

### Why Integer Cross-Multiplication Matters

Line `L2 = (m2, b2)` between `L1 = (m1, b1)` and `L3 = (m3, b3)` (with `m1 > m2 > m3`) becomes useless whenever `L1` and `L3` cross *at or before* `L1` and `L2` cross. Equivalently:

`(b3 - b2) / (m2 - m3) <= (b2 - b1) / (m1 - m2)`

Because `m1 > m2 > m3`, both denominators are strictly positive. Multiplying both sides across removes floating-point division completely and gives exact arbitrary-precision integer math in Python:

`(b3 - b2) * (m1 - m2) <= (b2 - b1) * (m2 - m3)`

### Trace Table: Pruning a Dominated Line

Suppose we insert lines in decreasing slope order: `L1 = (3, 0)`, `L2 = (2, 5)`, `L3 = (1, 2)`, then query at `x = 1` and `x = 4`.

| Step | Action | Cross-Product Check | Action Taken | Active Deque |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Add `L1 = (3, 0)` | Fewer than 2 lines | Append `L1` | `[(3, 0)]` |
| 2 | Add `L2 = (2, 5)` | Fewer than 2 lines | Append `L2` | `[(3, 0), (2, 5)]` |
| 3 | Add `L3 = (1, 2)` | `(2 - 5)*(3 - 2) = -3 <= (5 - 0)*(2 - 1) = 5` | Pop `L2`, append `L3` | `[(3, 0), (1, 2)]` |
| 4 | Query `x = 1` | `L1(1) = 3`, `L3(1) = 3` (tie) | Pop `L1`, return `3` | `[(1, 2)]` |
| 5 | Query `x = 4` | Only `L3` remains | Return `L3(4) = 6` | `[(1, 2)]` |

### Python 3.11+ Implementation

```python
from collections import deque
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Line:
    """Represents a linear candidate y = slope * x + intercept."""
    slope: int
    intercept: int

    def evaluate(self, x: int) -> int:
        return self.slope * x + self.intercept


class MonotoneCHT:
    """
    Lower-envelope Convex Hull Trick for minimum queries.
    Requirements:
      - Lines are added in non-increasing slope order (m1 >= m2 >= m3).
      - Queries x are made in non-decreasing order (x1 <= x2 <= x3).
    """

    def __init__(self) -> None:
        self._hull: deque[Line] = deque()

    @staticmethod
    def _is_redundant(l1: Line, l2: Line, l3: Line) -> bool:
        """
        Return True if l2 is never strictly below both l1 and l3.
        Uses exact integer cross-multiplication because m1 > m2 > m3 guarantees
        positive denominators (m1 - m2) and (m2 - m3).
        """
        lhs = (l3.intercept - l2.intercept) * (l1.slope - l2.slope)
        rhs = (l2.intercept - l1.intercept) * (l2.slope - l3.slope)
        return lhs <= rhs

    def add_line(self, slope: int, intercept: int) -> None:
        new_line = Line(slope, intercept)

        # Edge case: equal (parallel) slopes. Keep only the lower line.
        if self._hull and self._hull[-1].slope == new_line.slope:
            if new_line.intercept >= self._hull[-1].intercept:
                return
            self._hull.pop()

        # Guard against caller violating the monotone slope precondition.
        if self._hull and self._hull[-1].slope < new_line.slope:
            raise ValueError("Slopes must be added in non-increasing order.")

        # Pop middle lines trapped above the intersection of their neighbors.
        while len(self._hull) >= 2 and self._is_redundant(
            self._hull[-2], self._hull[-1], new_line
        ):
            self._hull.pop()

        self._hull.append(new_line)

    def query_min(self, x: int) -> int:
        if not self._hull:
            raise ValueError("Cannot query an empty Convex Hull container.")

        # Since x only increases and slopes decrease, once hull[1] beats or
        # ties hull[0], hull[0] can never win again for any future x.
        while len(self._hull) >= 2 and (
            self._hull[0].evaluate(x) >= self._hull[1].evaluate(x)
        ):
            self._hull.popleft()

        return self._hull[0].evaluate(x)


# Quick self-test covering pruning, negative x, equal slopes, and ties
cht = MonotoneCHT()
cht.add_line(3, 10)  # Parallel slope test: immediately dominated by (3, 0)
cht.add_line(3, 0)
cht.add_line(2, 5)   # Dominated by (3, 0) and (1, 2)
cht.add_line(1, 2)

assert cht.query_min(-2) == -6  # Negative x: 3*(-2) + 0 = -6
assert cht.query_min(1) == 3    # Tie between (3, 0) and (1, 2)
assert cht.query_min(4) == 6    # (1, 2) wins: 1*4 + 2 = 6
```

### Complexity Breakdown (CHT Deque)

- **Time Complexity:** `O(1)` amortized per `add_line` and `query_min` (`O(N)` total across `N` transitions), because every line is pushed onto and popped from the deque at most once.
- **Auxiliary Space:** `O(N)` to store up to `N` active lines on the deque.
- **Output Space:** `O(1)` per query (returns a single integer minimum).

### Trade-Off Comparison: Picking the Right DP Optimization

| Technique | Transition Requirement | Slope / Query Order | Total Time | Extra Space |
| :--- | :--- | :--- | :--- | :--- |
| **CHT (`collections.deque`)** | Linear: `m_j * x_i + b_j` | Both monotone | `O(N)` | `O(N)` |
| **Li Chao Tree** | Linear: `m_j * x_i + b_j` | Arbitrary order | `O(N log X)` | `O(N log X)` (sparse) |
| **Divide-and-Conquer DP** | Monotone optimal split point (quadrangle inequality) | `k` layers, `N` states | `O(K * N log N)` | `O(N)` |

---

## 2. Slope Trick — Continuous Piecewise-Linear DP with Dual Heaps

### Intuition & Everyday Analogy

Suppose you want to modify an array of integers so it becomes non-decreasing (`B[0] <= B[1] <= ... <= B[N-1]`) while minimizing the total change `sum(|A[i] - B[i]|)`.

Instead of discretizing every possible value `B[i]` into a giant DP table (which fails when values reach `10^9`), track the *shape* of the minimum cost function `f_i(x)`. Imagine bending a flexible wire shaped like a bowl `|x - a|`. Whenever you add a new `|x - a|` term, the slope changes by `-1` to the left of `a` and `+1` to the right of `a`. Instead of storing the whole curve, you only store its **slope inflection points** (the corners where the slope jumps by 1) inside two priority queues:
- A **max-heap `left`** (simulated in Python by negating values pushed into `heapq`) holding corners on the falling left wall (slope `<= 0`).
- A **min-heap `right`** holding corners on the rising right wall (slope `>= 0`).

The flat bottom of the bowl always sits between `-left[0]` and `right[0]`, and `min_val` tracks the exact height of that flat bottom.

### Python 3.11+ Implementation

```python
import heapq


class SlopeTrick:
    """
    Maintains a convex piecewise-linear function f(x) using dual heaps
    for its slope inflection points.
    """

    def __init__(self) -> None:
        self._left_max: list[int] = []   # Negated values so top is largest left corner
        self._right_min: list[int] = []  # Normal min-heap for right corners
        self._min_value: int = 0

    def add_abs(self, a: int) -> None:
        """Add |x - a| = max(0, a - x) + max(0, x - a) to f(x) in O(log N) time."""
        # Step 1: Add the left-slope ramp max(0, a - x) (slope -1 for x < a).
        if self._right_min:
            self._min_value += max(0, a - self._right_min[0])
        heapq.heappush(self._right_min, a)
        moved_to_left = heapq.heappop(self._right_min)
        heapq.heappush(self._left_max, -moved_to_left)

        # Step 2: Add the right-slope ramp max(0, x - a) (slope +1 for x > a).
        if self._left_max:
            self._min_value += max(0, -self._left_max[0] - a)
        heapq.heappush(self._left_max, -a)
        moved_to_right = -heapq.heappop(self._left_max)
        heapq.heappush(self._right_min, moved_to_right)

    def prefix_min(self) -> None:
        """Replace f(x) with min_{t <= x} f(t) by discarding the rising right wall."""
        self._right_min.clear()

    def get_min(self) -> int:
        return self._min_value


def min_cost_non_decreasing(nums: list[int]) -> int:
    """
    Minimum sum(|nums[i] - target[i]|) such that target is non-decreasing.
    Classic single-heap specialization of Slope Trick (prefix_min clears right wall).
    """
    left_max: list[int] = []  # Negated inflection points
    total_cost = 0

    for x in nums:
        heapq.heappush(left_max, -x)
        largest = -left_max[0]
        if largest > x:
            # Pulling the minimum down to stay non-decreasing costs (largest - x).
            total_cost += largest - x
            heapq.heapreplace(left_max, -x)

    return total_cost


def min_cost_strictly_increasing(nums: list[int]) -> int:
    """
    Convert target[i] < target[i+1] into (target[i] - i) <= (target[i+1] - (i+1))
    and reuse the non-decreasing solver.
    """
    shifted = [val - idx for idx, val in enumerate(nums)]
    return min_cost_non_decreasing(shifted)


# Quick self-tests
assert min_cost_non_decreasing([3, 2, 1]) == 2          # -> [2, 2, 2]
assert min_cost_non_decreasing([3, 1, 2, 1]) == 3       # -> [1, 1, 1, 1]
assert min_cost_non_decreasing([1, 2, 3]) == 0          # Already sorted
assert min_cost_strictly_increasing([5, 5, 5]) == 2     # -> [4, 5, 6]

st = SlopeTrick()
for point in [1, 5, 2, 8]:
    st.add_abs(point)
assert st.get_min() == 10  # Optimal x in [2, 5]: |1-3|+|5-3|+|2-3|+|8-3| = 10
```

### Complexity Breakdown (Slope Trick)

- **Time Complexity:** `O(N log N)` total, because each element triggers a constant number of `heapq` push/pop operations of size at most `N`.
- **Auxiliary Space:** `O(N)` to hold the slope inflection points across the heaps.
- **Output Space:** `O(1)` (returns the single integer minimum cost).

---

## 3. Combinatorial Game Theory — Sprague-Grundy, MEX & XOR Nim-Sum

### Decoding the Jargon

- **Impartial Game:** A two-player turn-based game where both players have the *exact same legal moves* from any state, and the first player who cannot move loses.
- **MEX Operator (Minimum Excluded Value):** Given a set of non-negative integers, `MEX` is simply the *smallest non-negative integer missing from the set*. For example, `MEX({0, 1, 3}) = 2`, and `MEX({}) = 0`.
- **Grundy Number (Nimber):** Imagine labeling every room on a board game DAG with a single number equal to the smallest score tag missing among the rooms you can walk into next (`G(u) = MEX({G(v) : u -> v})`). A dead-end room with no outgoing moves has `G(u) = 0` (losing state). Any room with `G(u) > 0` behaves identically to a single pile of `G(u)` stones in the classic game of **Nim**.
- **Sprague-Grundy Theorem & XOR Nim-Sum:** If you play several independent games simultaneously (say, three tokens on a DAG or three piles of stones), the combined position is winning for the first player if and only if the bitwise XOR of all their Grundy numbers is non-zero (`G1 ^ G2 ^ G3 != 0`).

### Visual Example: Token DAG Game

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    N0["🛑 Node 0<br/>G = 0"]
    N1["Node 1<br/>G = 1"] --> N0
    N2["Node 2<br/>G = 2"] --> N1
    N2 --> N0
    N3["Node 3<br/>G = 0"] --> N2
    N3 --> N1
    N4["Node 4<br/>G = 1"] --> N3

    style N0 fill:#ffebee,stroke:#c62828,color:#b71c1c
    style N1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style N2 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style N3 fill:#ffebee,stroke:#c62828,color:#b71c1c
    style N4 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

### Trace Table: Computing MEX & Multi-Token XOR Nim-Sum

| Node | Outgoing Neighbors | Neighbor Grundy Set | `MEX` (`G(node)`) | Single-Token Verdict |
| :--- | :--- | :--- | :--- | :--- |
| `0` | none | `{}` | `0` | Losing (no moves) |
| `1` | `0` | `{0}` | `1` | Winning |
| `2` | `0, 1` | `{0, 1}` | `2` | Winning |
| `3` | `1, 2` | `{1, 2}` | `0` | Losing |
| `4` | `3` | `{0}` | `1` | Winning |

Now suppose two tokens sit at nodes `[2, 4]`: their combined Nim-sum is `G(2) ^ G(4) = 2 ^ 1 = 3 != 0`, so the **first player wins**. If they sit at `[1, 4]`: `G(1) ^ G(4) = 1 ^ 1 = 0`, so the **second player wins**.

### Python 3.11+ Implementation

```python
from functools import cache


def mex(values: set[int] | list[int]) -> int:
    """Return the smallest non-negative integer not present in values."""
    present = set(values)
    candidate = 0
    while candidate in present:
        candidate += 1
    return candidate


def compute_dag_grundy(graph: dict[int, list[int]], start_nodes: list[int]) -> tuple[bool, int]:
    """
    Determine whether the first player wins a multi-token impartial DAG game.
    Returns (first_player_wins, nim_sum).
    """
    @cache
    def grundy(node: int) -> int:
        # Memoization guarantees each DAG node and edge is processed only once.
        neighbor_values = {grundy(nxt) for nxt in graph.get(node, [])}
        return mex(neighbor_values)

    nim_sum = 0
    for token_node in start_nodes:
        nim_sum ^= grundy(token_node)

    return (nim_sum != 0, nim_sum)


def nim_first_player_wins(piles: list[int]) -> bool:
    """Classic multi-pile Nim: ignore empty (0) piles naturally via XOR identity."""
    xor_sum = 0
    for stones in piles:
        xor_sum ^= stones
    return xor_sum != 0


# Quick self-tests
dag = {
    0: [],
    1: [0],
    2: [0, 1],
    3: [1, 2],
    4: [3],
}
assert mex({0, 1, 3}) == 2
assert mex([]) == 0
assert compute_dag_grundy(dag, [2, 4]) == (True, 3)   # 2 ^ 1 = 3 -> First wins
assert compute_dag_grundy(dag, [1, 4]) == (False, 0)  # 1 ^ 1 = 0 -> Second wins
assert compute_dag_grundy(dag, [0, 0]) == (False, 0)  # All terminal states
assert nim_first_player_wins([0, 0, 0]) is False      # Zero piles edge case
assert nim_first_player_wins([3, 4, 5]) is True       # 3 ^ 4 ^ 5 = 2 != 0
```

### Complexity Breakdown (Sprague-Grundy / MEX)

- **Time Complexity:** `O(V + E + K)` where `V` is reachable nodes, `E` is edges, and `K` is the number of tokens. Because finding `MEX` iterates at most `out_degree(u) + 1` times using a hash set, total `MEX` work across the whole DAG is `O(V + E)`. Classic Nim is `O(P)` for `P` piles.
- **Auxiliary Space:** `O(V)` for the memoization cache and recursion stack (`O(1)` for classic Nim).
- **Output Space:** `O(1)` (boolean verdict and integer Nim-sum).

---

## 4. Combinatorics & Counting — Stars & Bars, PIE, Modular `nCr`, and Lucas' Theorem

### Everyday Analogies

- **Stars & Bars:** Imagine splitting `n` identical candies (`*`) among `k` friends by placing `k - 1` vertical dividers (`|`). Every arrangement of `n` stars and `k - 1` bars uniquely determines how many candies each friend gets: `C(n + k - 1, k - 1)`. If every friend must get at least one candy, hand out 1 candy to each friend first and split the remaining `n - k` candies (`C(n - 1, k - 1)`).
- **Principle of Inclusion-Exclusion (PIE):** When counting integers divisible by 2 or 3, adding `count(2) + count(3)` double-counts multiples of 6, so you subtract `count(6)`. More generally, add counts for odd-sized intersections and subtract counts for even-sized intersections.
- **Modular `nCr` (Fermat's Little Theorem):** Division does not work directly under modulo. When the modulus `p` is prime (commonly `10^9 + 7`), dividing by `x` is equivalent to multiplying by its modular inverse `pow(x, p - 2, p)`.
- **Lucas' Theorem (Huge `N <= 10^18`, small prime `p`):** When `N` is `10^18`, you cannot allocate a factorial table of size `N`. Lucas' Theorem breaks `N` and `R` down into their base-`p` digits and multiplies `C(n_i, r_i) mod p` digit by digit.

### Python 3.11+ Implementation

```python
import math

MOD = 10**9 + 7


def stars_and_bars(items: int, bins: int, *, positive_only: bool = False) -> int:
    """
    Count ways to distribute `items` identical objects into `bins` distinct bins.
    - positive_only=False: each bin gets >= 0 items.
    - positive_only=True:  each bin gets >= 1 item.
    """
    if bins <= 0:
        return 1 if items == 0 else 0
    if positive_only:
        if items < bins:
            return 0
        return math.comb(items - 1, bins - 1)
    if items < 0:
        return 0
    return math.comb(items + bins - 1, bins - 1)


def count_divisible_pie(limit: int, divisors: list[int]) -> int:
    """
    Count integers in [1, limit] divisible by at least one divisor in `divisors`
    using the Principle of Inclusion-Exclusion (PIE).
    """
    if limit <= 0 or not divisors:
        return 0

    unique_divs = sorted(set(d for d in divisors if d > 0))
    m = len(unique_divs)
    total = 0

    # Enumerate all non-empty subsets of divisors via bitmask.
    for mask in range(1, 1 << m):
        lcm_val = 1
        bits = 0
        exceeded = False
        for i in range(m):
            if mask & (1 << i):
                bits += 1
                lcm_val = math.lcm(lcm_val, unique_divs[i])
                if lcm_val > limit:
                    exceeded = True
                    break
        if exceeded:
            continue
        term = limit // lcm_val
        total += term if (bits % 2 == 1) else -term

    return total


class ModCombinatorics:
    """O(1) modular nCr queries after O(max_n) factorial precomputation (prime mod)."""

    def __init__(self, max_n: int, mod: int = MOD) -> None:
        self.mod = mod
        self.fact = [1] * (max_n + 1)
        for i in range(1, max_n + 1):
            self.fact[i] = (self.fact[i - 1] * i) % mod

        self.inv_fact = [1] * (max_n + 1)
        # Only one pow() call needed; fill backwards in O(max_n).
        self.inv_fact[max_n] = pow(self.fact[max_n], mod - 2, mod)
        for i in range(max_n - 1, -1, -1):
            self.inv_fact[i] = (self.inv_fact[i + 1] * (i + 1)) % mod

    def ncr(self, n: int, r: int) -> int:
        if r < 0 or r > n:
            return 0
        return (self.fact[n] * self.inv_fact[r] % self.mod) * self.inv_fact[n - r] % self.mod


def lucas_ncr(n: int, r: int, prime_mod: int) -> int:
    """
    Compute C(n, r) % prime_mod for massive n (up to 10^18+) and small prime_mod.
    Requires prime_mod to be prime.
    """
    if r < 0 or r > n:
        return 0
    if r == 0 or r == n:
        return 1

    # Base-p digit multiplication.
    result = 1
    while n > 0 or r > 0:
        n_digit = n % prime_mod
        r_digit = r % prime_mod
        if r_digit > n_digit:
            return 0
        result = (result * math.comb(n_digit, r_digit)) % prime_mod
        n //= prime_mod
        r //= prime_mod

    return result


# Quick self-tests
assert stars_and_bars(5, 3) == 21                      # C(7, 2) = 21
assert stars_and_bars(5, 3, positive_only=True) == 6   # C(4, 2) = 6
assert count_divisible_pie(20, [2, 3, 5]) == 14
mc = ModCombinatorics(100)
assert mc.ncr(10, 3) == 120
assert mc.ncr(5, 7) == 0
# Large N <= 10^18 modulo small prime p = 13
assert lucas_ncr(10**18, 5, 13) == (lucas_ncr(10**18 % 13, 5, 13) * lucas_ncr(10**18 // 13, 0, 13)) % 13
assert lucas_ncr(10, 3, 5) == math.comb(10, 3) % 5     # 120 % 5 = 0
```

### Complexity Breakdown (Combinatorics Helpers)

| Helper | Time Complexity | Auxiliary Space | Output Space |
| :--- | :--- | :--- | :--- |
| `stars_and_bars` | `O(min(k, n))` via `math.comb` | `O(1)` | `O(1)` |
| `count_divisible_pie` | `O(2^M * M)` for `M` divisors | `O(M)` | `O(1)` |
| `ModCombinatorics` | `O(N)` init, `O(1)` per query | `O(N)` | `O(1)` |
| `lucas_ncr` | `O(log_p(N) * p)` (or `O(log_p(N))` with precomputed factorials `< p`) | `O(1)` | `O(1)` |

---

## 5. Catalan Numbers — Reflection Principle, BSTs (LC 96) & Parentheses (LC 22)

### Intuition & Physical Analogy

Picture walking from `(0, 0)` to `(2n, 0)` taking only up-steps (`+1`, like an opening bracket `(`) and down-steps (`-1`, like a closing bracket `)`), without ever dipping below sea level (`y < 0`). Every valid path is counted by the `n`-th **Catalan number** `C_n = C(2n, n) / (n + 1)`:

`1, 1, 2, 5, 14, 42, 132, ...` (for `n = 0, 1, 2, 3, 4, 5, 6, ...`).

- **Why LC 96 (Unique BSTs) gives Catalan numbers:** If you pick node `k` as the root of a BST containing values `1..n`, the left subtree has `k - 1` nodes and the right subtree has `n - k` nodes. Summing `C(k - 1) * C(n - k)` over all choices of root `k` is the exact Catalan recurrence.
- **Why LC 22 (Generate Parentheses) gives Catalan numbers:** Every valid parenthesis string of `n` pairs corresponds 1-to-1 with a mountain-range path that never dips below zero.

### Python 3.11+ Implementation

```python
import math


def catalan_dp(n: int) -> list[int]:
    """
    Build all Catalan numbers C_0 .. C_n using the classic root-split recurrence.
    Matches the exact DP used in LC 96 (Unique Binary Search Trees).
    """
    if n < 0:
        raise ValueError("n must be non-negative.")

    dp = [0] * (n + 1)
    dp[0] = 1
    for nodes in range(1, n + 1):
        # Pick each split point: left subtree has `left` nodes, right has `nodes - 1 - left`.
        dp[nodes] = sum(dp[left] * dp[nodes - 1 - left] for left in range(nodes))
    return dp


def catalan_closed_form(n: int) -> int:
    """Exact nth Catalan number via André's Reflection Principle: C(2n, n) // (n + 1)."""
    if n < 0:
        raise ValueError("n must be non-negative.")
    return math.comb(2 * n, n) // (n + 1)


def catalan_mod(n: int, mod: int = 10**9 + 7) -> int:
    """Modular nth Catalan number using precomputed factorials (prime mod)."""
    if n < 0:
        raise ValueError("n must be non-negative.")
    if n == 0:
        return 1

    mc = ModCombinatorics(2 * n, mod)
    central = mc.ncr(2 * n, n)
    inv_n_plus_1 = pow(n + 1, mod - 2, mod)
    return (central * inv_n_plus_1) % mod


# Quick self-tests
assert catalan_dp(6) == [1, 1, 2, 5, 14, 42, 132]
assert catalan_closed_form(0) == 1   # Empty tree / empty string
assert catalan_closed_form(1) == 1   # Single BST node / "()"
assert catalan_closed_form(3) == 5   # LC 96 (n=3) and LC 22 (n=3) both equal 5
assert catalan_mod(5) == 42
```

### Complexity Breakdown (Catalan Builders)

- **`catalan_dp(n)`:** Time `O(N^2)`, Auxiliary Space `O(1)` extra beyond the table, Output Space `O(N)` for the returned list `C_0..C_n`.
- **`catalan_closed_form(n)`:** Time `O(N)` via `math.comb`, Auxiliary Space `O(1)`, Output Space `O(1)`.
- **`catalan_mod(n, mod)`:** Time `O(N)`, Auxiliary Space `O(N)` for factorial arrays, Output Space `O(1)`.

---

## 6. Edge-Case Drills & Senior Interview Talk-Tracks

### High-ROI Edge-Case Checklist

- **Equal slopes in CHT:** Two parallel lines with the same slope never cross. Always drop the one with the larger intercept (for minimization) before running the cross-product test, otherwise `(m1 - m2)` becomes zero.
- **Negative `x_i`, slopes, or intercepts in CHT:** The integer cross-product formula still works without modification as long as slopes are strictly decreasing (`m1 > m2 > m3`), because both denominators remain strictly positive regardless of the signs of `b` and `x`.
- **Zero piles or dead-end DAG states:** Empty Nim piles contribute `0` to the XOR Nim-sum, and terminal DAG nodes have `MEX({}) = 0`. Never special-case them to return `True`.
- **Huge `N <= 10^18` modulo prime:** Do not allocate `fact[N]`. Use `lucas_ncr` when the prime `p` is small (`p <= 10^6`). When `p` is large (`10^9 + 7`), `r` in interview constraints is typically small enough to compute `n * (n - 1) * ... * (n - r + 1) / r! mod p` directly in `O(r)` time.
- **Catalan base cases:** Always confirm `C_0 = 1` (one empty BST / one empty parenthesis string) and `C_1 = 1`.

### Interview Talk-Tracks & Curveball Prompts

- **CHT Talk-Track:** *"I notice the inner DP loop has the form `min(dp[j] + m_j * x_i + b_j)`, which is a collection of straight lines evaluated at `x_i`. Because my slopes decrease and my queries increase, I can maintain only the lower convex envelope in a deque using exact integer cross-multiplication, dropping the runtime from `O(N^2)` to amortized `O(N)`."*
  - **Curveball:** *"What if `x_i` queries arrive in random order?"* -> Keep the deque and binary search for the optimal line in `O(log N)` per query. If *slopes* are also unsorted, switch to a **Li Chao Tree** (`O(N log X)`).
- **Slope Trick Talk-Track:** *"The value domain is up to `10^9`, so a discrete DP table won't fit in memory. Since every transition adds a convex `|x - a|` term, I only need to store the slope inflection points in dual heaps and track the height of the flat minimum in `O(N log N)`."*
  - **Curveball:** *"How do you enforce strictly increasing instead of non-decreasing?"* -> Transform `nums[i] -> nums[i] - i` before running the exact same non-decreasing solver.
- **Game Theory Talk-Track:** *"Because both players share the same legal moves and the graph is a DAG, each node reduces to a single Grundy number via `MEX` of its neighbors. For multiple independent tokens, the Sprague-Grundy theorem lets me XOR their Grundy numbers to decide the winner in linear time."*
  - **Curveball:** *"What if the graph contains cycles?"* -> Standard Sprague-Grundy requires a finite DAG; with cycles, draws become possible, so you switch to retrograde BFS analysis.
- **Combinatorics Talk-Track:** *"If `p` is prime and `N <= 10^6`, I precompute factorials and inverse factorials in `O(N)` for `O(1)` queries. If `N` jumps to `10^18` under a small prime, I switch to Lucas' Theorem digit by digit."*
  - **Curveball:** *"What if the modulus is composite, like `m = 10^9`?"* -> Factor `m` into prime powers, compute each via generalized Lucas / CRT (Chinese Remainder Theorem), and recombine.

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
