# 🥊 Dynamic Programming vs. Greedy: The Head-to-Head Guide

> *"Greedy takes the first shiny object without looking ahead. Dynamic Programming writes down past calculations in a notebook so it can explore all possibilities safely."*

---

## 💥 The War Story: The Cloud VM Packing Catastrophe

At a Fortune 500 logistics company, the infrastructure team managed a Kubernetes cluster running **15,000 containerized microservices** on top of AWS EC2 bare-metal instances.

To minimize server costs, an engineer wrote a custom pod-scheduling daemon using a **Greedy Best-Fit strategy**:
> *"Whenever a new service pod requests CPU and Memory, greedily pack it into the server with the least remaining free RAM that can still fit the pod."*

The algorithm was fast (`O(N log M)`). It deployed to production on a Friday.

Within 48 hours, the infrastructure bills went through the roof:
1. The greedy scheduler packed pods aggressively, but it left thousands of **tiny memory fragments** behind (e.g., 1.2 GB of leftover RAM on 800 different machines).
2. Because 1.2 GB is too small to fit any standard microservice pod (which needed 2 GB to 4 GB), that leftover memory was **dead, stranded space**. Over **1.1 Terabytes of expensive server memory sat completely useless**!
3. When new core services launched on Monday morning, the cluster couldn't find a single server with 4 GB of contiguous RAM, forcing AWS to spin up **65 additional bare-metal instances at \$4.80/hour each**.
4. The cloud bill spiked by **\$228,000 in a single quarter** from stranded capacity alone!

### The Fix: Multi-Dimensional Knapsack DP
The lead architect replaced the greedy daemon with a **Multi-Dimensional Knapsack Dynamic Programming scheduler**:
- Instead of making irreversible local decisions, the DP scheduler evaluated combinations of pods to find exact-fit packings that minimized dead memory gaps.
- Memory utilization jumped from **68% to 94%**.
- The cluster was able to terminate 48 instances immediately, saving **\$1.4 million annually**.

**The Golden Takeaway:** Greedy works when resources can be taken fractionally without leaving dead gaps. But whenever items are **discrete and indivisible (0/1 all-or-nothing)**, Greedy leaves fragmented dead space. You must use **Dynamic Programming** to find the true global optimum.

---

## 📝 1. The Everyday Hook: Why Do We Need DP?

Try this simple experiment:
1. Write on a piece of paper: `1 + 1 + 1 + 1 + 1`
2. Ask a colleague: *"What does that equal?"*
3. They count and answer: **"5"**.
4. Now write `+ 1` at the very end of the line.
5. Ask your colleague: *"What does it equal now?"*
6. They immediately answer: **"6"**!

Did they recount all five 1s from the very beginning? **No!**  
They remembered that the earlier part was `5`, and simply added `1`.

That is the essence of **Dynamic Programming (DP)**:
> **Dynamic Programming is smart recursion with a notepad.**  
> Whenever you calculate the answer to a subproblem, you write it down. The next time the algorithm encounters that exact same subproblem, it looks up the answer in `O(1)` time instead of recomputing it.

---

## ⚡ 2. The Fundamental Conflict: Greedy vs. DP

Every optimization problem asks you to minimize or maximize a result. The core question in an interview is whether you can commit to the **best-looking choice right now** (Greedy), or whether you must **keep your options open and remember subproblem results** (Dynamic Programming).

```mermaid
flowchart TD
    Start["🎯 Optimization Problem (Min / Max)"] --> Split{"✂️ Can items be split<br/>into fractions?"}
    Split -->|"Yes"| GreedyFast["⚡ Pick Greedy<br/>O(N log N), No Backtracking"]
    Split -->|"No (0/1 Discrete)"| Trap{"🔍 Does an early choice<br/>block better future combos?"}
    Trap -->|"No"| GreedySafe["✅ Greedy Still Works<br/>(e.g., Standard US Coins)"]
    Trap -->|"Yes"| DpSafe["📝 Use Dynamic Programming<br/>Explore & Memoize Subproblems"]
    DpSafe --> Optimal["🏆 Guaranteed Global Optimum<br/>O(N * Target)"]

    style Start fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Split fill:#fff8e1,stroke:#f57f17,color:#e65100
    style Trap fill:#fff8e1,stroke:#f57f17,color:#e65100
    style GreedyFast fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style GreedySafe fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style DpSafe fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style Optimal fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

- **Greedy** is blindingly fast (`O(N)` or `O(N log N)`), because it makes an irreversible local choice and never looks back. However, it fails whenever an early move traps you into suboptimal leftovers.
- **Dynamic Programming** is 100% safe and guarantees the global optimum (`O(N * Target)`), because it tests all valid choices and stores subproblem answers so nothing is recomputed.

### 🎙️ What to Say Out Loud in an Interview

When you first see an optimization problem, never jump straight into writing a DP table. Use this 20-second talk track to signal senior-level judgment:

> *"My first instinct for a min/max problem is to check if a Greedy choice works—say, sorting or always picking the largest available option. Let me test that with a quick counterexample. If picking the locally best option now can lock us out of a better combination later, then Greedy fails because we don't have the greedy-choice property. In that case, we need to explore all choices via recursion, and since those recursive calls will hit the exact same subproblems repeatedly, we can memoize or tabulate them with Dynamic Programming."*

---

## 🎯 3. The 4 Essential Interview Variations of DP vs. Greedy

In FAANG interviews, the boundary between DP and Greedy is tested across **4 primary problem archetypes**:

| Archetype | When Greedy Works | When DP Is Required | Classic Examples |
| :--- | :--- | :--- | :--- |
| **1. Coin & Change** | Standard denominations (e.g., US coins `[25, 10, 5, 1]`) | Arbitrary denominations (e.g., `[1, 3, 4]`) | Coin Change, Coin Change II |
| **2. Knapsack & Capacity** | Fractional items (sort by value/weight ratio) | `0/1` all-or-nothing items (capacity state table) | Fractional vs. `0/1` Knapsack, Partition Equal Subset Sum |
| **3. Sequences & Substrings** | Simple monotonic greedy passes (e.g., Jump Game) | Overlapping subproblems across two indices | Longest Common Subsequence (LCS), Edit Distance |
| **4. Skipping & Robbing** | Unconstrained single-pass profit (e.g., Best Time to Buy/Sell Stock II) | Adjacent exclusion constraints | House Robber, Climbing Stairs, Stock with Cooldown |

Let's dissect all four archetypes using the full interview arc: **Clarifying Bounds -> Naive Baseline -> Bottleneck -> Pattern Pivot -> Trace -> Complexity -> Idiomatic Code -> Edge-Case Dry Runs**.

---

## 🪙 Archetype 1: The Coin Change Showdown (LeetCode 322)

### 1. Clarifying Bounds & Contracts
- **Inputs:** An integer array `coins` of positive denominations (`1 <= coins.Length <= 12`, `coins[i] >= 1`) and a non-negative integer `amount` (`0 <= amount <= 10^4`).
- **Contract:** Return the minimum number of coins needed to make `amount`. You have an infinite supply of each coin. If `amount == 0`, return `0`. If `amount` cannot be formed, return `-1`.

### 2. Naive Baseline & Computational Bottleneck
- **Naive Baseline (Brute-Force Recursion):** At every step, try subtracting each of the `K` coin denominations from `curr_amount` and recursively solve `minCoins(curr_amount - coin)`.
  - **Naive Complexity:** `O(K^amount)` time in the worst case (e.g., coin `1` branches `K` ways up to depth `amount`), and `O(amount)` call-stack space.
- **Computational Bottleneck:** The recursion tree recomputes the exact same remaining amounts over and over. For example, with coins `[1, 3, 4]` and target `6`, reaching `curr_amount = 2` happens via `6 -> 4 -> 2` and `6 -> 3 -> 2` and `6 -> 1 -> 2`. Every branch recalculates `minCoins(2)` from scratch.

### 3. Pattern Pivot: Why Greedy Fails & How DP Solves It
- **When Greedy Works (Standard US Coins `[25, 10, 5, 1]`):** Target `41` cents -> Greedy takes `25` (rem 16), `10` (rem 6), `5` (rem 1), `1` (rem 0) = `4` coins. This works because US denominations are structured so a larger coin is always better than any combination of smaller coins.
- **When Greedy Fails (Arbitrary Coins `[1, 3, 4]`, Target `6`):** Greedy takes the largest coin `<= 6`, which is `4` (remaining `2`), then `1 + 1` -> `[4, 1, 1]` (**3 coins**). However, exploring all branches shows `[3, 3]` (**2 coins**) is optimal!
- **DP Pivot:** Define `dp[curr]` as the minimum coins needed to build `curr`. Build `dp[0 ... amount]` bottom-up so each subproblem is solved once and reused in `O(1)` time.

### 4. Visual Napkin Trace of DP Table

Let `dp[curr]` represent the minimum coins needed to make `curr` using `coins = [1, 3, 4]` for `amount = 6`.

| Phase / Coin Considered | `0` | `1` | `2` | `3` | `4` | `5` | `6` | Key Update at Amount `6` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Base Case** | `0` | `inf` | `inf` | `inf` | `inf` | `inf` | `inf` | `dp[0] = 0`; all other amounts start unreachable |
| **After Coin `1`** | `0` | `1` | `2` | `3` | `4` | `5` | `6` | `dp[6] = dp[5] + 1 = 6` |
| **After Coin `3`** | `0` | `1` | `2` | `1` | `2` | `3` | **`2`** | `min(dp[6], dp[6 - 3] + 1) = dp[3] + 1 = 2` |
| **After Coin `4`** | `0` | `1` | `2` | `1` | `1` | `2` | **`2`** | `min(2, dp[6 - 4] + 1) = min(2, dp[2] + 1) = 2` |

### 5. Explicit Complexity Deconstruction
- **Time Complexity:** `O(amount * K)`, where `K = coins.Length`. For each amount from `1` to `amount`, we iterate over all `K` coins.
- **Auxiliary Space:** `O(amount)` for the 1D `dp` array of size `amount + 1`.
- **Output Space:** `O(1)` (returns a single integer).

### 6. Idiomatic Code

#### C# (.NET 8/9)
```csharp
namespace Paradigms.DynamicProgramming;

public static class CoinChangeSolver
{
    public static int MinCoins(int[] coins, int amount)
    {
        if (amount <= 0) return 0;
        if (coins is null || coins.Length == 0) return -1;

        // Use amount + 1 as a safe infinity sentinel to avoid integer overflow on + 1
        int sentinel = amount + 1;
        int[] dp = new int[amount + 1];
        Array.Fill(dp, sentinel);
        dp[0] = 0;

        for (int curr = 1; curr <= amount; curr++)
        {
            foreach (int coin in coins)
            {
                if (coin > 0 && curr - coin >= 0)
                {
                    dp[curr] = Math.Min(dp[curr], dp[curr - coin] + 1);
                }
            }
        }

        // If dp[amount] was never improved below sentinel, the amount is unreachable
        return dp[amount] > amount ? -1 : dp[amount];
    }
}
```

#### Python (3.11+)
```python
from typing import List

def min_coins(coins: List[int], amount: int) -> int:
    if amount <= 0:
        return 0
    if not coins:
        return -1

    # amount + 1 acts as an unreachable sentinel (max coins possible is amount)
    sentinel = amount + 1
    dp = [sentinel] * (amount + 1)
    dp[0] = 0

    for curr in range(1, amount + 1):
        for coin in coins:
            if coin > 0 and curr - coin >= 0:
                dp[curr] = min(dp[curr], dp[curr - coin] + 1)

    return dp[amount] if dp[amount] <= amount else -1
```

### 7. Concrete Edge-Case Dry Runs
- **Zero Target (`coins = [1, 2, 5]`, `amount = 0`):** Guard `if (amount <= 0) return 0;` triggers immediately and returns `0`.
- **Unreachable Target (`coins = [2]`, `amount = 3`):** `sentinel = 4`. `dp = [0, 4, 1, 4]`. Since `dp[3] == 4 > 3`, returns `-1`.
- **Empty Coins (`coins = []`, `amount = 5`):** Guard `coins.Length == 0` returns `-1`.

---

## 🎒 Archetype 2: Fractional vs. 0/1 Knapsack

### 1. Clarifying Bounds & Contracts
- **Inputs:** Parallel integer arrays `weights` and `values` of length `N` (`0 <= N <= 10^3`, `weights[i] >= 1`, `values[i] >= 0`), and a non-negative integer `capacity` (`0 <= capacity <= 10^4`).
- **Contract:** Each item can be taken **at most once** (0/1 all-or-nothing). Return the maximum total value whose combined weight is `<= capacity`. If `capacity <= 0` or `N == 0`, return `0`. If `weights.Length != values.Length`, reject as invalid input.

### 2. Naive Baseline & Computational Bottleneck
- **Naive Baseline (Brute-Force Recursion):** For each item `i`, branch into two choices: **skip** item `i` or **take** item `i` (if `weights[i] <= remaining_capacity`).
  - **Naive Complexity:** `O(2^N)` time and `O(N)` recursion stack space.
- **Computational Bottleneck:** Different subsets of earlier items often land on the exact same `(item_index, remaining_capacity)` pair. Without memoization or a DP table, the recursion re-solves identical remaining capacities exponentially many times.

### 3. Pattern Pivot: Why Fractional is Greedy, but 0/1 Requires DP

Consider a knapsack with **Capacity: 5 kg** and three items:

| Item | Weight | Value | Value / Weight Ratio |
| :--- | :---: | :---: | :---: |
| **Item A** | `4 kg` | \$100 | \$25.0 / kg |
| **Item B** | `3 kg` | \$70 | \$23.3 / kg |
| **Item C** | `2 kg` | \$50 | \$25.0 / kg |

- **Fractional Knapsack (GREEDY):** Take `100%` of **Item A** (`4 kg`, \$100), then `33.3%` of **Item B** (`1 kg`, \$23.33). **Total = \$123.33** with zero wasted capacity.
- **0/1 Knapsack (DP REQUIRED):** Greedy by ratio picks **Item A** (\$100) and leaves `1 kg` of dead capacity. DP explores **Item B + Item C** (`3 kg + 2 kg = 5 kg`) for **\$120**, beating Greedy by **\$20**!

### 4. Why the 1D Loop Must Iterate Backward (Step-by-Step Trace)

Instead of a 2D `O(N * W)` table, we compress the state into a single 1D array `dp[cap]` representing the best value for capacity `cap`. **The direction of the inner loop changes the problem completely:**

- **Iterating Backward (`cap = capacity` down to `w`):** When computing `dp[cap]`, the entry `dp[cap - w]` still holds the result from **the previous item row** (before the current item was added). Thus, each item is used **at most once** (`0/1` Knapsack).
- **Iterating Forward (`cap = w` up to `capacity`):** `dp[cap - w]` has *already been updated* in the current item's pass, so `dp[cap]` can add the same item **again and again** (turning it into **Unbounded Knapsack**).

Let's trace a single item `(weight = 3, value = 70)` with `capacity = 6` starting from `dp = [0, 0, 0, 0, 0, 0, 0]`:

| Direction | Step | `cap` | Read `dp[cap - 3]` | Update `dp[cap]` | Resulting `dp[0..6]` | Meaning |
| :--- | :---: | :---: | :--- | :--- | :--- | :--- |
| **Backward (0/1)** | 1 | `6` | `dp[3] = 0` (old!) | `max(0, 0 + 70) = 70` | `[0, 0, 0, 0, 0, 0, 70]` | Item used once at cap 6 |
| **Backward (0/1)** | 2 | `5` | `dp[2] = 0` (old!) | `max(0, 0 + 70) = 70` | `[0, 0, 0, 0, 0, 70, 70]` | Item used once at cap 5 |
| **Backward (0/1)** | 3 | `4` | `dp[1] = 0` (old!) | `max(0, 0 + 70) = 70` | `[0, 0, 0, 0, 70, 70, 70]` | Item used once at cap 4 |
| **Backward (0/1)** | 4 | `3` | `dp[0] = 0` (old!) | `max(0, 0 + 70) = 70` | `[0, 0, 0, 70, 70, 70, 70]` | **Final 0/1: `dp[6] = 70`** |
| **Forward (Bug!)** | 1 | `3` | `dp[0] = 0` | `max(0, 0 + 70) = 70` | `[0, 0, 0, 70, 0, 0, 0]` | Item used once at cap 3 |
| **Forward (Bug!)** | 4 | `6` | `dp[3] = 70` (**new!**) | `max(0, 70 + 70) = 140` | `[0, 0, 0, 70, 70, 70, 140]` | **Reused same item twice!** |

### 5. Explicit Complexity Deconstruction
- **Time Complexity:** `O(N * capacity)`, where `N` is the number of items.
- **Auxiliary Space:** `O(capacity)` for the 1D rolling `dp` array of size `capacity + 1`.
- **Output Space:** `O(1)` (returns a single integer).

### 6. Idiomatic Code

#### C# (.NET 8/9)
```csharp
namespace Paradigms.DynamicProgramming;

public static class Knapsack01Solver
{
    public static int MaxValue(int[] weights, int[] values, int capacity)
    {
        if (weights is null || values is null) return 0;
        if (weights.Length != values.Length)
        {
            throw new ArgumentException("Weights and values arrays must have the same length.");
        }
        if (weights.Length == 0 || capacity <= 0) return 0;

        int n = weights.Length;
        // 1D rolling array: dp[cap] = max value achievable with capacity cap
        int[] dp = new int[capacity + 1];

        for (int i = 0; i < n; i++)
        {
            int w = weights[i];
            int v = values[i];
            if (w <= 0) continue; // Guard against invalid non-positive weights

            // Traverse backward so dp[cap - w] still reflects the previous item row,
            // preventing the current item from being picked more than once.
            for (int cap = capacity; cap >= w; cap--)
            {
                dp[cap] = Math.Max(dp[cap], dp[cap - w] + v);
            }
        }

        return dp[capacity];
    }
}
```

#### Python (3.11+)
```python
from typing import List

def knapsack_01(weights: List[int], values: List[int], capacity: int) -> int:
    if len(weights) != len(values):
        raise ValueError("weights and values must have the same length")
    if not weights or capacity <= 0:
        return 0

    dp = [0] * (capacity + 1)

    for w, v in zip(weights, values):
        if w <= 0:
            continue
        # Traverse backward so dp[cap - w] still holds the previous row's value,
        # ensuring each item is used at most once (0/1 constraint).
        for cap in range(capacity, w - 1, -1):
            dp[cap] = max(dp[cap], dp[cap - w] + v)

    return dp[capacity]
```

### 7. Concrete Edge-Case Dry Runs
- **Zero Capacity (`weights = [2, 3]`, `values = [10, 20]`, `capacity = 0`):** Guard `capacity <= 0` returns `0`.
- **Single Item Too Heavy (`weights = [10]`, `values = [100]`, `capacity = 5`):** Inner loop `cap = 5 down to 10` never executes; `dp[5]` remains `0`.
- **Mismatched Arrays (`weights = [1, 2]`, `values = [10]`):** Guard throws `ArgumentException` (C#) / `ValueError` (Python) immediately instead of silently truncating.

---

## 🧬 Archetype 3: Sequences & Substrings (Longest Common Subsequence — LeetCode 1143)

### 1. Clarifying Bounds & Contracts
- **Inputs:** Two strings `text1` (length `M`) and `text2` (length `N`), where `0 <= M, N <= 1000`.
- **Contract:** Return the length of their longest common subsequence (characters appear in the same relative order, not necessarily contiguous). Return `0` if either string is empty.

### 2. Naive Baseline & Computational Bottleneck
- **Naive Baseline (Brute-Force Recursion):** Compare `text1[i]` and `text2[j]`. If they match, take `1 + lcs(i + 1, j + 1)`. If they don't match, branch into `max(lcs(i + 1, j), lcs(i, j + 1))`.
  - **Naive Complexity:** `O(2^(M + N))` time in the worst case (when characters rarely match and every step branches in two), and `O(M + N)` stack space.
- **Computational Bottleneck:** Both `(i + 1, j)` and `(i, j + 1)` eventually converge on `(i + 1, j + 1)`, recomputing the exact same suffix pairs exponentially many times.

### 3. Pattern Pivot: Why Greedy Fails & How 2D/1D DP Solves It
- **Why Greedy Fails:** Suppose `text1 = "abcb"` and `text2 = "bdcab"`. If Greedy matches the first `'b'` in `text1` (index 1) with the first `'b'` in `text2` (index 0), it skips `'a'` and `'c'` in `text2`, locking itself out of the longer subsequence `"bcb"` (length 3).
- **DP Pivot:** Let `dp[i][j]` be the LCS length of `text1[0..i-1]` and `text2[0..j-1]`.
  - If `text1[i - 1] == text2[j - 1]`: `dp[i][j] = 1 + dp[i - 1][j - 1]`.
  - Otherwise: `dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])`.
  - By keeping only two rows (`prev` and `curr`), we reduce space from `O(M * N)` to `O(min(M, N))`.

### 4. Visual Napkin Trace (`text1 = "abc"`, `text2 = "ac"`)

| Prefix of `text1` \ `text2` | `""` | `"a"` | `"ac"` | Transition Note |
| :--- | :---: | :---: | :---: | :--- |
| **`""`** | `0` | `0` | `0` | Empty prefix has LCS `0` |
| **`"a"`** | `0` | **`1`** | `1` | `'a' == 'a'` -> `1 + dp[0][0] = 1` |
| **`"ab"`** | `0` | `1` | `1` | `'b' != 'c'` -> `max(dp[1][2], dp[2][1]) = 1` |
| **`"abc"`** | `0` | `1` | **`2`** | `'c' == 'c'` -> `1 + dp[2][1] = 2` |

### 5. Explicit Complexity Deconstruction
- **Time Complexity:** `O(M * N)`, filling `M * N` state transitions.
- **Auxiliary Space:** `O(min(M, N))` using two 1D rolling rows over the shorter string.
- **Output Space:** `O(1)` (returns a single integer).

### 6. Idiomatic Code

#### C# (.NET 8/9)
```csharp
namespace Paradigms.DynamicProgramming;

public static class LcsSolver
{
    public static int LongestCommonSubsequence(string text1, string text2)
    {
        if (string.IsNullOrEmpty(text1) || string.IsNullOrEmpty(text2)) return 0;

        // Always keep the shorter string as columns to minimize auxiliary memory
        if (text1.Length < text2.Length)
        {
            (text1, text2) = (text2, text1);
        }

        int m = text1.Length;
        int n = text2.Length;
        int[] prev = new int[n + 1];
        int[] curr = new int[n + 1];

        for (int i = 1; i <= m; i++)
        {
            for (int j = 1; j <= n; j++)
            {
                if (text1[i - 1] == text2[j - 1])
                {
                    curr[j] = 1 + prev[j - 1];
                }
                else
                {
                    curr[j] = Math.Max(prev[j], curr[j - 1]);
                }
            }

            // Swap rolling rows instead of allocating a new array each outer iteration
            (prev, curr) = (curr, prev);
        }

        return prev[n];
    }
}
```

#### Python (3.11+)
```python
def longest_common_subsequence(text1: str, text2: str) -> int:
    if not text1 or not text2:
        return 0

    # Keep the shorter string along columns for O(min(M, N)) space
    if len(text1) < len(text2):
        text1, text2 = text2, text1

    prev = [0] * (len(text2) + 1)

    for ch1 in text1:
        curr = [0] * (len(text2) + 1)
        for j, ch2 in enumerate(text2, start=1):
            if ch1 == ch2:
                curr[j] = 1 + prev[j - 1]
            else:
                curr[j] = max(prev[j], curr[j - 1])
        prev = curr

    return prev[-1]
```

### 7. Concrete Edge-Case Dry Runs
- **Empty String (`text1 = ""`, `text2 = "abc"`):** Guard returns `0` immediately.
- **No Common Characters (`text1 = "abc"`, `text2 = "xyz"`):** Every comparison mismatches; `curr[j]` stays `0`, returning `0`.
- **Single Matching Character (`text1 = "a"`, `text2 = "a"`):** `curr[1] = 1 + prev[0] = 1`, returning `1`.

---

## 🏠 Archetype 4: Skipping & Decision Boundaries (House Robber — LeetCode 198)

### 1. Clarifying Bounds & Contracts
- **Inputs:** Non-negative integer array `nums` (`0 <= nums.Length <= 100`, `0 <= nums[i] <= 400`).
- **Contract:** Return the maximum amount of money you can rob without robbing two adjacent houses. Return `0` if `nums` is empty.

### 2. Naive Baseline & Computational Bottleneck
- **Naive Baseline (Brute-Force Recursion):** At house `i`, return `max(rob(i - 1), nums[i] + rob(i - 2))`.
  - **Naive Complexity:** `O(2^N)` time (Fibonacci-style branching tree) and `O(N)` recursion stack space.
- **Computational Bottleneck:** Calculating `rob(i - 1)` and `rob(i - 2)` repeatedly recalculates `rob(0), rob(1), ..., rob(i - 3)` exponentially many times.

### 3. Pattern Pivot: Why Greedy Fails & Rolling `O(1)` DP Works
- **Why Greedy Fails:** Consider `nums = [2, 7, 9, 3, 1]` or `[10, 15, 10]`. Greedily picking the largest house `15` in `[10, 15, 10]` blocks both `10`s, yielding `15` instead of the optimal `10 + 10 = 20`.
- **The Intuitive Hook (Binary Choice at House `i`):**
  1. **Rob House `i`:** Collect `nums[i]`, skip House `i - 1`, and add `best(i - 2)`.
  2. **Skip House `i`:** Collect \$0 here and keep `best(i - 1)`.
  - Recurrence: `best(i) = max(best(i - 1), nums[i] + best(i - 2))`.
  - Since we only ever look back two steps, we replace the entire `dp` array with two rolling variables (`prev2` and `prev1`).

### 4. Explicit Complexity Deconstruction
- **Time Complexity:** `O(N)`, a single linear pass through `nums`.
- **Auxiliary Space:** `O(1)`, using only two rolling integer variables (`prev2`, `prev1`).
- **Output Space:** `O(1)` (returns a single integer).

### 5. Idiomatic Code

#### C# (.NET 8/9)
```csharp
namespace Paradigms.DynamicProgramming;

public static class HouseRobberSolver
{
    public static int Rob(int[] nums)
    {
        if (nums is null || nums.Length == 0) return 0;
        if (nums.Length == 1) return nums[0];

        int prev2 = 0;           // Best total up to house i - 2
        int prev1 = nums[0];     // Best total up to house i - 1

        for (int i = 1; i < nums.Length; i++)
        {
            int current = Math.Max(prev1, nums[i] + prev2);
            prev2 = prev1;       // Shift i - 1 into i - 2 for the next house
            prev1 = current;     // Current best becomes i - 1 for the next house
        }

        return prev1;
    }
}
```

#### Python (3.11+)
```python
from typing import List

def rob(nums: List[int]) -> int:
    if not nums:
        return 0
    if len(nums) == 1:
        return nums[0]

    prev2 = 0        # Best total up to house i - 2
    prev1 = nums[0]  # Best total up to house i - 1

    for i in range(1, len(nums)):
        # Either skip house i (keep prev1) or rob house i (nums[i] + prev2)
        current = max(prev1, nums[i] + prev2)
        prev2 = prev1    # Advance window: old i - 1 becomes i - 2
        prev1 = current  # Advance window: current best becomes i - 1

    return prev1
```

### 6. Concrete Edge-Case Dry Runs
- **Empty Input (`nums = []`):** Guard `not nums` returns `0`.
- **Single House (`nums = [5]`):** Guard `len(nums) == 1` returns `5`.
- **Greedy Trap (`nums = [10, 15, 10]`):**
  - Start: `prev2 = 0`, `prev1 = 10`.
  - `i = 1` (`15`): `current = max(10, 15 + 0) = 15` -> `prev2 = 10, prev1 = 15`.
  - `i = 2` (`10`): `current = max(15, 10 + 10) = 20` -> `prev2 = 15, prev1 = 20`. Returns **`20`**.

---

## 📊 Summary Comparison: How to Choose in an Interview

| Question to Ask Yourself | If YES... | If NO... |
| :--- | :--- | :--- |
| Can items be broken into fractions? | **⚡ Pick Greedy** (`O(N log N)`) | Check next question |
| Does an early choice restrict or eliminate future valid options? | **📝 Pick Dynamic Programming** (`O(N * W)`) | Pick Greedy |
| Do the subproblems overlap and repeat? | **📝 Pick Dynamic Programming** | Pick Divide & Conquer |
| Is `N <= 25` and we need all valid configurations? | **🧶 Pick Backtracking** | Pick Dynamic Programming |
