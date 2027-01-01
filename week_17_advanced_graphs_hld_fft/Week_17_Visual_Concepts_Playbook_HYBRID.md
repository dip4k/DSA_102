# 📊 Week 17 Visual Concepts Playbook (HYBRID)

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
> 
> 💡 **Instructor Note:** *This playbook covers dynamic programming optimizations (Convex Hull Trick), turn-based game theory (Nim numbers), and structural counting (Catalan numbers). These core patterns shrink brute-force search spaces from exponential `O(2^N)` or quadratic `O(N^2)` down to linear `O(N)` or logarithmic `O(log N)` algorithms.*

> [!TIP]
> **Interview ROI — Where to Spend Your Study Time:**
> - **High-ROI Interview Patterns (Learn Cold):** **Day 3 (Stars and Bars)** for quick counting problems and **Day 4 (Catalan Numbers)**—especially Valid Parentheses (`LC 22`) and Unique Binary Search Trees (`LC 96`)—show up regularly in Senior/Staff FAANG interviews.
> - **Rare Staff / Competitive-Programming Bonuses (Recognize the Idea):** **Day 1 (Convex Hull Trick, Li Chao Tree, Divide & Conquer DP, Knuth Optimization)** and **Day 2 (Sprague-Grundy / Nim-Sum)** are rarely asked from scratch in a 45-minute interview. Focus on spotting *when* they apply and explaining the intuition at a high level rather than memorizing every line of implementation.

---

## 📋 Quick Navigation

- **Day 1:** Convex Hull Trick & Li Chao Tree (Linear Function Envelope for Quadratic DP)
- **Day 2:** Game Theory & Sprague-Grundy (Nim-Sum XOR Rule)
- **Day 3:** Combinatorics & Stars and Bars (Distribution Counting)
- **Day 4:** Catalan Numbers & Equivalent Counting Structures (Balanced Parentheses, Trees & Dyck Paths)

---

# DAY 1: Convex Hull Trick (CHT) & Li Chao Tree

## Pattern Map: DP Acceleration Techniques

| DP Form | Naive Complexity | Optimization Technique | Accelerated Complexity | Key Constraint |
| :--- | :---: | :--- | :---: | :--- |
| `dp[i] = min_{j < i} { b[j] * a[i] + dp[j] }` | `O(N^2)` | **Convex Hull Trick (Monotonic Deque)** | `O(N)` | Slopes `b[j]` and queries `a[i]` monotonic |
| `dp[i] = min_{j < i} { m[j] * x[i] + c[j] }` | `O(N^2)` | **Li Chao Segment Tree** | `O(N log C)` | Arbitrary slopes or query order |
| `dp[i] = min_{j < i} { dp[j] + cost(j, i) }` | `O(N^2)` | **Divide & Conquer Optimization** | `O(N log N)` | Quadrangle inequality: `opt[i] <= opt[i+1]` |
| `dp[i] = min_{j < i} { dp[j] + cost(j, i) }` | `O(N^2)` | **Knuth Optimization** | `O(N^2)` from `O(N^3)` | `opt[i][j-1] <= opt[i][j] <= opt[i+1][j]` |

> **Plain-English Glossary — Quadrangle Inequality:** A cost rule for pairs of intervals where *crossing* intervals cost at least as much as *nested* intervals: `cost(a, c) + cost(b, d) <= cost(a, d) + cost(b, c)` for `a <= b <= c <= d`. In practice, it means the best split point never moves backward as your ending index moves forward (`opt[i] <= opt[i+1]`), so you can cut your search window using Divide & Conquer.

---

## Pattern 1.1: Geometric Lower Envelope of Lines

### Concept

Many dynamic programming transitions can be framed geometrically as queries against a family of linear functions:
`y_j(x) = m_j * x + c_j`, where `m_j = b[j]` and `c_j = dp[j]`.

At step `i`, we need `min_{j} { y_j(x_i) }`. Geometrically, this is finding the line that forms the **lower envelope** at point `x = a[i]`.

### Visual 1: Lower Convex Envelope & Pruning Suboptimal Lines

```text
Lines:
L1: y = -1x + 10
L2: y = -2x + 14
L3: y = -4x + 22

Intersection Point of L_a and L_b:
x_intersect(L_a, L_b) = (c_a - c_b) / (m_b - m_a)

Intersection Analysis:
- L1 and L2 intersect at x = (10 - 14) / (-2 - (-1)) = 4
- L2 and L3 intersect at x = (14 - 22) / (-4 - (-2)) = 4
- L1 and L3 intersect at x = (10 - 22) / (-4 - (-1)) = 4

Geometric Lower Envelope:
At x in [0, 4]:  L1 gives minimum value.
At x = 4:       All three lines intersect.
At x in [4, +inf): L3 gives minimum value.

Pruning Rule (Checking if middle line L2 is redundant before adding L3):
If x_intersect(L1, L3) <= x_intersect(L1, L2):
   Line L2 is completely covered and can NEVER be optimal!
   Pop L2 from the deque!
```

---

## Pattern 1.2: Li Chao Tree (Segment Tree for Lines)

### Concept

When slopes `m` or query points `x` are **NOT monotonic**, the monotonic deque fails. A **Li Chao Tree** is a Segment Tree defined over the coordinate domain of `x` `[X_min, X_max]`. Each node stores the single line that is dominant at the midpoint `x_mid = (L + R) / 2`.

```text
Inserting Line L_new into node covering [L, R]:
Let L_cur = line currently stored at this node.
Let mid   = (L + R) / 2.

1. Compare L_new(mid) vs L_cur(mid):
   - If L_new(mid) is better than L_cur(mid):
     Swap L_new and L_cur! (Now L_cur is the better line at midpoint).

2. The displaced line is now L_new. We check which half it might still be better on:
   - If L_new(L) < L_cur(L): Displaced line might beat L_cur in left subtree -> Recurse left child!
   - If L_new(R) < L_cur(R): Displaced line might beat L_cur in right subtree -> Recurse right child!
   - Otherwise: Displaced line is worse everywhere -> Discard.

Querying Minimum at point X:
Traverse down from root to leaf containing X.
Return min( L_node(X) ) for all visited nodes along the path!
Time Complexity: O(log(X_max - X_min)) per insert and query.
```

---

# DAY 2: Game Theory & Sprague-Grundy Theorem

## Pattern Map: Impartial Games

| Concept | Definition | Invariant |
| :--- | :--- | :--- |
| **P-Position (Previous)** | State where the player who just moved has winning strategy | Current player is **losing** |
| **N-Position (Next)** | State where the next player to move has winning strategy | Current player is **winning** |
| **Normal Play Convention** | The player who makes the last legal move wins | Game ends when no legal moves remain |
| **Nim-Sum** | Bitwise XOR sum of all pile sizes: `S = x1 ^ x2 ^ ... ^ xk` | Winning if `S != 0`, Losing if `S == 0` |

---

## Pattern 2.1: The Sprague-Grundy Rule (MEX Rule)

### Concept

**Sprague-Grundy** is a recipe for solving any fair, turn-based game with no luck (both players see the full board and have the same moves available from any position). Under the normal play convention—where the player who makes the last move wins—every game position follows the exact same winning rules as a game of Nim with a single pile of size `G(state)`.

The **Grundy Value** `G(u)` of a game state `u` is computed recursively from the positions you can reach in one move:
`G(u) = mex( { G(v) : v is a legal state reachable from u in one move } )`

Where **`mex` (Minimum Excluded Value)** simply means the **smallest missing non-negative integer** (starting from `0`):
- `mex({1, 2, 3}) = 0`
- `mex({0, 1, 3}) = 2`
- `mex({0, 1, 2}) = 3`

### Visual 1: Game Graph with Grundy Values

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef loss fill:#ffebee,stroke:#c62828,stroke-width:2px,color:#b71c1c
    classDef win fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20

    S0["State 0: 0 stones<br/>G = 0 (Terminal)"]:::loss
    S1["State 1: 1 stone<br/>G = mex({0}) = 1"]:::win
    S2["State 2: 2 stones<br/>G = mex({0, 1}) =<br/>2"]:::win
    S3["State 3: 3 stones<br/>G = mex({1, 2}) =<br/>0"]:::loss
    S4["State 4: 4 stones<br/>G = mex({0, 2}) =<br/>1"]:::win

    S1 --> S0
    S2 --> S0
    S2 --> S1
    S3 --> S1
    S3 --> S2
    S4 --> S2
    S4 --> S3
```

- If a game decomposes into independent subgames `G1, G2, ..., Gk`:
  `Total_Grundy = G(G1) ^ G(G2) ^ ... ^ G(Gk)`
- The first player has a winning strategy if and only if `Total_Grundy != 0`!

---

# DAY 3: Combinatorics & Stars and Bars

## Pattern 3.1: The Stars and Bars Invariant

### Concept

How many ways can `N` identical items be distributed into `K` distinct bins? Think of placing the items in a single row as **stars** (`*`) and dropping **bars** (`|`) between them to separate the bins.

**Worked Example:** Distribute `N = 7` identical coins to `K = 3` distinct children.

1. **Step 1 — Draw items and dividers:** One valid split is `* * | * * * | * *`, which gives Child 1 two coins, Child 2 three coins, and Child 3 two coins.
2. **Step 2 — Count total slots:** You always need `N` stars plus `K - 1` bars. Here, that is `7 + (3 - 1) = 9` slots in total.
3. **Step 3 — Choose bar positions:** Once you pick which `K - 1` slots hold bars, every remaining slot automatically holds a star, so each unique placement corresponds to one valid distribution.
4. **Step 4 — Handle "at least 1" constraints:** If every child must receive at least 1 coin, hand out `K` coins up front (`1` per child) and apply the exact same formula to the `N - K` coins that remain.

| Distribution Rule | Constraint | Formula | Example (`N = 7, K = 3`) | Result |
| :--- | :--- | :--- | :--- | :---: |
| **Non-negative** (empty bins allowed) | `x_i >= 0` | `C(N + K - 1, K - 1)` | `C(7 + 3 - 1, 3 - 1) = C(9, 2)` | **36 ways** |
| **Positive** (every bin gets >= 1) | `x_i >= 1` | `C(N - 1, K - 1)` | `C(7 - 1, 3 - 1) = C(6, 2)` | **15 ways** |

---

# DAY 4: Catalan Numbers & Equivalent Counting Structures

## Pattern 4.1: The Catalan Count

The `n`-th Catalan number is given by:
`C_n = (1 / (n + 1)) * C(2n, n) = C(2n, n) - C(2n, n - 1)`

Values: `C_0 = 1, C_1 = 1, C_2 = 2, C_3 = 5, C_4 = 14, C_5 = 42, C_6 = 132...`

### Visual 1: Four Equivalent Problems That Share the Same Count (`C_3 = 5`)

Even though these four problems look very different on the surface, every valid answer in one maps one-to-one to a valid answer in the others—so they always produce the exact same Catalan count:

| # | Problem Family | Description for `n = 3` (`C_3 = 5`) | All 5 Valid Configurations |
| :---: | :--- | :--- | :--- |
| **1** | **Valid Parentheses** | Length-6 strings (3 pairs) that never close more than they open | `((()))`, `(()())`, `(())()`, `()(())`, `()()()` |
| **2** | **Unique Binary Trees** | Distinct tree shapes built with 3 nodes (see diagram below) | 5 distinct shapes (left chain, left-right zigzag, right-left zigzag, right chain, balanced) |
| **3** | **Stack Permutations** | Output orders of `[1, 2, 3]` achievable using push/pop on a single LIFO stack | `[1,2,3]`, `[1,3,2]`, `[2,1,3]`, `[2,3,1]`, `[3,2,1]` (only `[3,1,2]` is impossible) |
| **4** | **Dyck Paths** | Balanced up (`+`) / down (`-`) walks from `(0, 0)` to `(2n, 0)` that **never dip below ground** (`running sum >= 0`) | `+++---`, `++-+--`, `++--+-`, `+-++--`, `+-+-+-` |

> **Plain-English Glossary — Dyck Paths:** Imagine climbing up a staircase (`+1`) and walking down (`-1`) so you start and finish at ground level (`0`) without ever stepping underground (height `< 0`). That balanced walk is a **Dyck Path**—it is the exact same rule as matching `(` with `)`.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef nodeStyle fill:#e1f5fe,stroke:#0288d1,stroke-width:2px,color:#01579b

    subgraph T1["1. Left Chain"]
        direction TB
        A1["1"]:::nodeStyle --> A2["2 (L)"]:::nodeStyle
        A2 --> A3["3 (L)"]:::nodeStyle
    end

    subgraph T2["2. Left-Right"]
        direction TB
        B1["1"]:::nodeStyle --> B2["2 (L)"]:::nodeStyle
        B2 --> B3["3 (R)"]:::nodeStyle
    end

    subgraph T3["3. Right-Left"]
        direction TB
        C1["1"]:::nodeStyle --> C2["2 (R)"]:::nodeStyle
        C2 --> C3["3 (L)"]:::nodeStyle
    end

    subgraph T4["4. Right Chain"]
        direction TB
        D1["1"]:::nodeStyle --> D2["2 (R)"]:::nodeStyle
        D2 --> D3["3 (R)"]:::nodeStyle
    end

    subgraph T5["5. Balanced"]
        direction TB
        E1["1"]:::nodeStyle --> E2["2 (L)"]:::nodeStyle
        E1 --> E3["3 (R)"]:::nodeStyle
    end
```

---

## 📝 Final Note: When to Spot These Mathematical Invariants

1. **Convex Hull Trick:** Triggered whenever DP recurrences contain a term that multiplies a state index `j` by the current index `i` (e.g. `cost = ... + A[i] * B[j]`). Instead of scanning all prior `j` in `O(N)`, maintain an envelope of linear functions.
2. **Sprague-Grundy:** Triggered in turn-based, 2-player, perfect information games with no random elements. Immediately look for state transitions, compute Grundy values via `mex`, and combine subgames using bitwise XOR.
3. **Catalan Numbers:** Triggered whenever counting valid pairing, parsing, or non-crossing partition arrangements of size `2N`.

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
