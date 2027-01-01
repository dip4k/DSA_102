# Week 10 Extended Python Complete: Dynamic Programming Fundamentals

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [💻 C# Companion](Week_10_Extended_CSharp_Complete.md)
>
> 💡 **Instructor Note:** *This Python (3.11+) guide walks you through five foundational dynamic programming patterns—from naive recursion to memoization, bottom-up tabulation, and rolling-variable space compression. It includes plain-English state definitions, explicit complexity breakdowns, step-by-step trace tables, and runnable `assert`-based verification drills you can execute directly with `py` or `python3`.*

---

## Why Dynamic Programming Feels Hard (And How to Make It Click)

Dynamic programming is rarely about memorizing clever formulas. Think of it like **keeping a stack of sticky notes on your desk while doing long calculations**. Imagine a teammate asks you to compute the result for problem size 5, and halfway through you realize you need the answer for problem size 3. Instead of re-running that calculation from scratch the next time size 3 shows up, you glance down at the sticky note you already wrote, read the answer in constant time, and keep moving.

That single habit—**remembering work you already finished**—is the heart of dynamic programming. In technical interviews, you will almost always evolve your solution through four predictable stages:

1. **Naive Recursion (Brute Force):** You write down the natural branching decision directly from the problem statement. It is easy to read, but it solves the exact same smaller subproblems over and over again, exploding to exponential time such as `O(2^N)`.
2. **Memoization (Top-Down DP):** You keep the exact same recursive structure, but add a sticky-note lookup table (`dict` or `functools.cache`). The first time you solve a state, you save it; every future request reads it in `O(1)` time.
3. **Tabulation (Bottom-Up DP):** You flip the direction. Instead of starting at the big answer and recursing downward, you fill a list or 2D grid iteratively from the smallest base cases up to the target. This removes recursive call-stack overhead and protects you from Python's default recursion limit.
4. **Space Compression (Rolling Variables / 1D Array):** Once the table works, you ask, *"Which previous rows or cells do I actually read to compute the current answer?"* If you only ever look at the last one or two entries, you drop the full table and keep only a handful of variables or a single rolling row.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    Start["🤔 Repeated Subproblems?"] -->|No| Other["🧭 Plain Recursion or Greedy"]
    Start -->|Yes| Memo["📝 Top-Down Memo<br/>(dict / @cache)"]
    Memo --> Tab["📊 Bottom-Up Table<br/>(Iterative dp array)"]
    Tab --> Q{"🔍 Only reads last<br/>1-2 states or 1 row?"}
    Q -->|Yes| Roll["⚡ Space Compress<br/>(Rolling vars / 1D row)"]
    Q -->|No| Keep["📦 Keep Full Table<br/>(Needed for lookups/path)"]

    style Start fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Other fill:#f5f5f5,stroke:#616161,color:#212121
    style Memo fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Tab fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Q fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style Roll fill:#e0f7fa,stroke:#00838f,color:#006064
    style Keep fill:#fce4ec,stroke:#c2185b,color:#880e4f
```

### The `Naive -> Bottleneck -> Optimal` Progression

To see why naive recursion hits a wall, trace a naive call to `fib(5)`. Each call splits into two smaller calls, creating a branching tree where identical subproblems appear repeatedly:

| Call Depth | Subproblems Computed (Naive) | Repeated Work Spotted |
| :--- | :--- | :--- |
| Level 0 | `fib(5)` | Starting target problem. |
| Level 1 | `fib(4)`, `fib(3)` | First split into two branches. |
| Level 2 | `fib(3)`, `fib(2)`, `fib(2)`, `fib(1)` | `fib(3)` is now queued twice; `fib(2)` is queued twice. |
| Level 3 | `fib(2)`, `fib(1)`, `fib(1)`, `fib(0)`, `fib(1)`, `fib(0)` | `fib(2)` runs 3 times; `fib(1)` runs 5 times. |

- **Naive approach:** Recompute every branch from scratch in `O(2^N)` time. For `n = 40`, that is hundreds of millions of redundant calls.
- **Bottleneck:** Overlapping subproblems. The value of `fib(3)` never changes regardless of which branch asked for it, yet naive recursion throws the answer away after returning it.
- **Optimal fix:** Cache each subproblem once (`O(N)` time) and, when transitioning bottom-up, keep only the two most recent values (`O(1)` auxiliary space).

### Python 3.11+ DP Toolkit: `dict` vs. `@lru_cache` / `@cache`

Python gives you two clean ways to memoize top-down recursion. An explicit `dict` (created inside the function when `memo is None`) makes the state key and memory lifetime completely visible, which interviewers love because you never rely on hidden magic. Python's standard library also offers `functools.cache` (unbounded) and `functools.lru_cache(maxsize=None)` for concise prototyping when every argument is hashable. Remember two practical Python rules during interviews:

- **Never use a mutable default argument** like `def fib(n, memo={}):` because that dictionary persists across separate function calls and can leak stale state between test cases. Always default to `memo: dict[int, int] | None = None`.
- **Watch Python's recursion limit:** CPython defaults to roughly 1,000 nested stack frames. For large inputs (`n >= 1000`), convert top-down memoization into an iterative bottom-up loop rather than relying on `sys.setrecursionlimit()`.

---

## Focus Roadmap

Before diving into code, use this roadmap to prioritize your study time across Week 10:

- **Must-know core:** Learn how to move fluently between memoization, tabulation, 1D DP (`fib`, `climb_stairs`, `rob`), 2D string DP (`edit_distance`), and sequence DP (`lis`, plus its sibling LCS).
- **Should-know extensions:** Once the five core patterns feel automatic, practice the knapsack family (bounded and unbounded choices) and weighted interval scheduling.
- **Optional mastery:** Explore story-driven DP formulations (where the hardest step is naming the state) and path reconstruction so you can return the actual chosen items or edit script rather than just a number.

---

## Pattern 1: Memoized Recursion (`fib`)

Fibonacci is the cleanest sandbox for learning top-down memoization because its rule has zero distractions: every number is the sum of the two before it. Here, the state `memo[k]` stores the exact `k`-th Fibonacci number, defined as `fib(0) = 0`, `fib(1) = 1`, and `fib(k) = fib(k - 1) + fib(k - 2)` for `k >= 2`.

We begin with a guard clause rejecting negative inputs with a `ValueError`, because Fibonacci is not defined for negative indices under the standard contract. We then initialize a fresh `dict` if the caller did not supply one. On each recursive step, we check `memo` first so no index is ever computed twice, compute the result only on a cache miss, save it, and return it.

```python
from functools import cache


def fib_memo(n: int, memo: dict[int, int] | None = None) -> int:
    """Return the n-th Fibonacci number using explicit top-down memoization."""
    if n < 0:
        raise ValueError("n must be a non-negative integer.")

    # Avoid mutable default arguments so state never leaks across calls.
    if memo is None:
        memo = {}

    # Cache hit: reuse the solved sticky note in O(1) average time.
    if n in memo:
        return memo[n]

    # Base cases: fib(0) = 0 and fib(1) = 1.
    if n < 2:
        return n

    # State definition: memo[n] stores the n-th Fibonacci number.
    memo[n] = fib_memo(n - 1, memo) + fib_memo(n - 2, memo)
    return memo[n]


@cache
def fib_cached(n: int) -> int:
    """Compact alternative using functools.cache (hashable args only)."""
    if n < 0:
        raise ValueError("n must be a non-negative integer.")
    if n < 2:
        return n
    return fib_cached(n - 1) + fib_cached(n - 2)


def fib_rolling(n: int) -> int:
    """Bottom-up space-compressed Fibonacci using two rolling variables."""
    if n < 0:
        raise ValueError("n must be a non-negative integer.")
    if n < 2:
        return n

    # Invariant: before step i, prev2 = fib(i - 2) and prev1 = fib(i - 1).
    prev2, prev1 = 0, 1
    for _ in range(2, n + 1):
        prev2, prev1 = prev1, prev2 + prev1
    return prev1
```

Notice how `fib_cached` shrinks the boilerplate using `@cache` (in Python 3.9+, equivalent to `@lru_cache(maxsize=None)`). In an interview, ask if your interviewer prefers explicit dictionary state—explicit `dict` shows clearer ownership of memory and makes it trivial to inspect or bound cache size. When the interviewer asks how to eliminate recursion and extra memory, pivot straight to `fib_rolling`.

| Approach | Time Complexity | Auxiliary Space | Output Space |
| :--- | :--- | :--- | :--- |
| Naive Recursion | `O(2^N)` | `O(N)` call stack | `O(1)` |
| Top-Down Memo (`dict` / `@cache`) | `O(N)` | `O(N)` cache + `O(N)` stack | `O(1)` |
| Bottom-Up Rolling Variables | `O(N)` | `O(1)` | `O(1)` |

---

## Pattern 2: Bottom-Up 1D DP & Space Compression (`climb_stairs`)

In Climbing Stairs, you can move up either 1 step or 2 steps at a time, and you want to know how many distinct ways reach step `n`. The mental shift happens when you look *backward* from step `i`: to land on step `i`, your final move was either a 1-step hop from `i - 1` or a 2-step hop from `i - 2`.

So our plain-English state definition is: **`dp[i]` is the number of distinct ways to reach step `i`**. Because those two last moves are mutually exclusive, `dp[i] = dp[i - 1] + dp[i - 2]`. You start with `dp[0] = 1` (one way to stand at the start: take zero steps) and `dp[1] = 1` (one single hop).

If you build a full list `dp = [0] * (n + 1)`, you consume `O(N)` auxiliary space. Looking closely at the transition `dp[i] = dp[i - 1] + dp[i - 2]`, you never touch `dp[i - 3]` or anything older. That observation lets us compress the entire table into just two rolling variables, `prev2` and `prev1`.

```python
def climb_stairs_tabulated(n: int) -> int:
    """Return ways to climb n stairs using a full 1D bottom-up DP array."""
    if n < 0:
        raise ValueError("n must be a non-negative integer.")
    if n <= 1:
        return 1

    # State definition: dp[i] = distinct ways to reach step i.
    dp = [0] * (n + 1)
    dp[0] = 1  # Standing at the base (0 steps taken).
    dp[1] = 1  # Only one way: a single 1-step hop.

    for i in range(2, n + 1):
        # Reach step i by taking 1 step from i-1 or 2 steps from i-2.
        dp[i] = dp[i - 1] + dp[i - 2]
    return dp[n]


def climb_stairs(n: int) -> int:
    """Space-compressed bottom-up Climbing Stairs using O(1) extra space."""
    if n < 0:
        raise ValueError("n must be a non-negative integer.")
    if n <= 1:
        return 1

    # Rolling window representing dp[i - 2] and dp[i - 1].
    prev2, prev1 = 1, 1
    for _ in range(2, n + 1):
        prev2, prev1 = prev1, prev2 + prev1
    return prev1
```

Trace `climb_stairs(5)` step by step to watch the rolling window slide forward:

| Step (`i`) | `prev2` (Before) | `prev1` (Before) | New Ways (`prev2 + prev1`) | `prev2, prev1` (After) |
| :--- | :--- | :--- | :--- | :--- |
| Init (`i = 1`) | `1` (`dp[0]`) | `1` (`dp[1]`) | — | `(1, 1)` |
| `i = 2` | `1` | `1` | `2` (`1+1`, `2`) | `(1, 2)` |
| `i = 3` | `1` | `2` | `3` | `(2, 3)` |
| `i = 4` | `2` | `3` | `5` | `(3, 5)` |
| `i = 5` | `3` | `5` | `8` | `(5, 8)` |

| Approach | Time Complexity | Auxiliary Space | Output Space |
| :--- | :--- | :--- | :--- |
| Naive Recursion | `O(2^N)` | `O(N)` call stack | `O(1)` |
| Memoized Top-Down | `O(N)` | `O(N)` cache + `O(N)` stack | `O(1)` |
| Tabulated 1D Array | `O(N)` | `O(N)` | `O(1)` |
| Rolling Variables | `O(N)` | `O(1)` | `O(1)` |

---

## Pattern 3: Non-Adjacent Choice DP (`rob` / House Robber)

House Robber introduces the classic **include-or-exclude decision**. You walk down a street of houses where each house holds `nums[i]` dollars, and you cannot rob two adjacent houses.

A greedy strategy—like always picking the largest available house—breaks immediately on `[2, 7, 9, 3, 1]` or `[4, 1, 1, 4]` if your choices block better neighbors. Instead, define the state cleanly: **`dp[i]` is the maximum money you can safely collect from the first `i` houses** (indices `0` through `i - 1`).

At house `value`, you face exactly two options:
- **Skip this house:** Keep whatever best total you had at the previous house (`prev1`).
- **Rob this house:** Add `value` to the best total from *two* houses ago (`prev2 + value`), guaranteeing you never touch the adjacent neighbor.

Because `dp[i]` depends solely on `dp[i - 1]` and `dp[i - 2]`, we skip allocating the full array right away and track only `prev2` and `prev1`. Notice the Python tuple-unpacking line `prev2, prev1 = prev1, max(prev1, prev2 + value)`: Python evaluates the entire right-hand side before assigning to either variable on the left, so `prev2 + value` safely reads the *old* `prev2` without needing a temporary variable.

```python
def rob(nums: list[int]) -> int:
    """Return max non-adjacent sum in nums using O(1) rolling-variable DP."""
    if not nums:
        return 0

    # State definition:
    # prev1 = best total up to the previous house (dp[i - 1]).
    # prev2 = best total up to two houses ago (dp[i - 2]).
    prev2 = 0
    prev1 = 0

    for value in nums:
        # Choice at current house: skip it (prev1) or take it (prev2 + value).
        # If negative values can appear, skipping with prev1 already protects
        # us from taking a loss because both variables start at 0 (empty pick).
        prev2, prev1 = prev1, max(prev1, prev2 + value)

    return prev1
```

Let's walk through `[2, 7, 9, 3, 1]` to verify that the best answer is `2 + 9 + 1 = 12`:

| House Index | Value | `prev2` (Before) | `prev1` (Before) | Skip (`prev1`) vs. Rob (`prev2 + value`) | `prev2, prev1` (After) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 0 | `2` | `0` | `0` | `max(0, 0 + 2) = 2` | `(0, 2)` |
| 1 | `7` | `0` | `2` | `max(2, 0 + 7) = 7` | `(2, 7)` |
| 2 | `9` | `2` | `7` | `max(7, 2 + 9) = 11` | `(7, 11)` |
| 3 | `3` | `7` | `11` | `max(11, 7 + 3) = 11` | `(11, 11)` |
| 4 | `1` | `11` | `11` | `max(11, 11 + 1) = 12` | `(11, 12)` |

| Approach | Time Complexity | Auxiliary Space | Output Space |
| :--- | :--- | :--- | :--- |
| Naive Recursion (branch take/skip) | `O(2^N)` | `O(N)` call stack | `O(1)` |
| Memoized Top-Down / 1D Array | `O(N)` | `O(N)` | `O(1)` |
| Rolling Variables | `O(N)` | `O(1)` | `O(1)` |

---

## Pattern 4: 2D String Transformation DP (`edit_distance`)

Edit Distance (Levenshtein distance) asks for the minimum number of single-character edits—**insert**, **delete**, or **replace**—needed to turn string `a` into string `b`. Whenever a problem compares two sequences from left to right, reach immediately for a 2D prefix table.

Define the state in plain English: **`dp[i][j]` is the minimum edits needed to transform the first `i` characters of `a` (`a[:i]`) into the first `j` characters of `b` (`b[:j]`)**.

- **Base cases:** Transforming an `i`-character string into an empty string `""` takes `i` deletions (`dp[i][0] = i`). Transforming `""` into a `j`-character string takes `j` insertions (`dp[0][j] = j`).
- **When characters match (`a[i - 1] == b[j - 1]`):** No edit is needed, so we copy the diagonal cost `dp[i - 1][j - 1]`.
- **When characters differ:** We pay `1` edit and pick the cheapest of three neighbors:
  - `dp[i - 1][j]` — **Delete** `a[i - 1]` from `a`.
  - `dp[i][j - 1]` — **Insert** `b[j - 1]` into `a`.
  - `dp[i - 1][j - 1]` — **Replace** `a[i - 1]` with `b[j - 1]`.

Because computing row `i` only ever reads the current row (to the left) and the immediately preceding row (above and up-left), we can also compress this 2D grid into a single 1D rolling array of size `min(len(a), len(b)) + 1`. Both versions are shown below.

```python
def edit_distance(a: str, b: str) -> int:
    """Return Levenshtein edit distance using a full 2D DP table."""
    m, n = len(a), len(b)

    # Fast guards for empty or identical strings.
    if m == 0:
        return n
    if n == 0:
        return m
    if a == b:
        return 0

    # State definition: dp[i][j] = min edits to convert a[:i] into b[:j].
    dp = [[0] * (n + 1) for _ in range(m + 1)]

    # Base cases: converting to or from an empty prefix.
    for i in range(m + 1):
        dp[i][0] = i
    for j in range(n + 1):
        dp[0][j] = j

    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                # Characters match: carry forward diagonal cost with zero edits.
                dp[i][j] = dp[i - 1][j - 1]
            else:
                # Pay 1 edit: cheapest of delete, insert, or replace.
                dp[i][j] = 1 + min(
                    dp[i - 1][j],      # Delete a[i - 1]
                    dp[i][j - 1],      # Insert b[j - 1]
                    dp[i - 1][j - 1],  # Replace a[i - 1] with b[j - 1]
                )

    return dp[m][n]


def edit_distance_rolling(a: str, b: str) -> int:
    """Space-compressed Levenshtein distance using O(min(M, N)) extra space."""
    # Ensure b is the shorter string so the rolling row is as small as possible.
    if len(a) < len(b):
        a, b = b, a

    m, n = len(a), len(b)
    if n == 0:
        return m
    if a == b:
        return 0

    # prev[j] represents dp[i - 1][j] for the previous row.
    prev = list(range(n + 1))

    for i in range(1, m + 1):
        # Save dp[i - 1][0] before overwriting prev[0] with dp[i][0].
        prev_diag = prev[0]
        prev[0] = i
        for j in range(1, n + 1):
            temp = prev[j]  # Remember old dp[i - 1][j] for the next column's diagonal.
            if a[i - 1] == b[j - 1]:
                prev[j] = prev_diag
            else:
                prev[j] = 1 + min(
                    prev[j],       # Delete (dp[i - 1][j])
                    prev[j - 1],   # Insert (dp[i][j - 1])
                    prev_diag,     # Replace (dp[i - 1][j - 1])
                )
            prev_diag = temp

    return prev[n]
```

Tracing `edit_distance("cat", "cut")` makes the table concrete. Each row corresponds to a prefix of `"cat"`, and each column corresponds to a prefix of `"cut"`:

| Prefix `a[:i]` / `b[:j]` | `""` | `"c"` | `"cu"` | `"cut"` |
| :--- | :---: | :---: | :---: | :---: |
| `""` | `0` | `1` | `2` | `3` |
| `"c"` | `1` | `0` | `1` | `2` |
| `"ca"` | `2` | `1` | `1` | `2` |
| `"cat"` | `3` | `2` | `2` | `1` |

The bottom-right cell `dp[3][3] = 1` confirms that replacing `'a'` with `'u'` transforms `"cat"` into `"cut"` in a single edit.

| Approach | Time Complexity | Auxiliary Space | Output Space |
| :--- | :--- | :--- | :--- |
| Naive Recursion (3-way branch) | `O(3^max(M, N))` | `O(max(M, N))` call stack | `O(1)` |
| Full 2D Table | `O(M * N)` | `O(M * N)` | `O(1)` |
| Rolling 1D Row | `O(M * N)` | `O(min(M, N))` | `O(1)` |

---

## Pattern 5: Sequence DP (`lis` — Longest Increasing Subsequence)

In Longest Increasing Subsequence (LIS), you are given an integer list `nums` and asked for the length of the longest strictly increasing subsequence. Unlike subarrays, subsequences do not have to be contiguous—you may skip elements as long as the remaining order moves forward.

The secret to solving LIS cleanly is framing the state **ending at index `i`**. Define **`dp[i]` as the length of the longest strictly increasing subsequence that ends specifically at `nums[i]`**. Every element by itself forms a valid subsequence of length `1`, so we initialize `dp = [1] * len(nums)`.

Then, for each position `i`, scan every earlier index `j < i`. Whenever `nums[j] < nums[i]`, you can legally append `nums[i]` onto the increasing subsequence ending at `j`, forming a candidate of length `dp[j] + 1`. Keeping the largest candidate across all valid `j` fills `dp[i]`. Finally, the global answer is `max(dp)` because the longest subsequence could end at *any* index, not necessarily the last one.

```python
from bisect import bisect_left


def lis(nums: list[int]) -> int:
    """Return length of the longest strictly increasing subsequence in O(N^2)."""
    if not nums:
        return 0

    # State definition: dp[i] = length of longest strictly increasing
    # subsequence ending specifically at index i.
    dp = [1] * len(nums)

    for i in range(len(nums)):
        for j in range(i):
            # Strict inequality ensures equal values do not extend the sequence.
            if nums[j] < nums[i]:
                dp[i] = max(dp[i], dp[j] + 1)

    # The overall best subsequence can end at any position in nums.
    return max(dp)


def lis_patience_sorting(nums: list[int]) -> int:
    """Optimal O(N log N) teaser using binary search on smallest pile tails."""
    if not nums:
        return 0

    # tails[k] holds the smallest possible ending value of an increasing
    # subsequence of length k + 1 seen so far. It is always strictly sorted.
    tails: list[int] = []
    for num in nums:
        idx = bisect_left(tails, num)
        if idx == len(tails):
            tails.append(num)
        else:
            tails[idx] = num
    return len(tails)
```

Notice the `O(N log N)` teaser right below the classic DP. Think of **patience sorting** (dealing playing cards into piles): `tails` stays sorted because each card `num` replaces the smallest existing tail that is `>= num` (found via `bisect_left`). Replacing a larger tail with a smaller one never shortens the longest sequence, and it leaves *more room* for future larger numbers. Be careful in interviews: **`tails` gives you the exact length, not the actual subsequence itself**—if the interviewer asks to print the sequence, track parent pointers with the `O(N^2)` DP or maintain extra index arrays alongside `tails`.

| Approach | Time Complexity | Auxiliary Space | Output Space |
| :--- | :--- | :--- | :--- |
| Naive Recursion (include/exclude) | `O(2^N)` | `O(N)` call stack | `O(1)` |
| Bottom-Up DP (`dp[i]` ends at `i`) | `O(N^2)` | `O(N)` | `O(1)` |
| Patience Sorting (`bisect_left`) | `O(N log N)` | `O(N)` | `O(1)` |

---

## Interview Talk-Track & Common Curveballs

When you recognize a DP problem in a live 45-minute interview, narrate your thinking in four calm, crisp sentences before typing a single line of code:

1. **State Definition:** *"Let `dp[i]` (or `dp[i][j]`) represent the optimal answer for the prefix ending at `i` (or transforming `a[:i]` into `b[:j]`)."*
2. **Transition:** *"To compute the current state, I choose between these exact mutually exclusive options..."*
3. **Base Cases:** *"The smallest subproblems I can answer immediately without recursing are..."*
4. **Space Optimization:** *"Because each transition only reads the previous one or two states (or the previous row), I can compress the table down to rolling variables (or a 1D row) once the baseline passes."*

### Three Follow-Up Curveballs to Expect

- **Curveball 1 — "Reconstruct the actual path or subsequence":** Space compression discards the history you need for reconstruction. For `lis`, keep a `parent = [-1] * len(nums)` array alongside `dp`; whenever `dp[j] + 1 > dp[i]`, record `parent[i] = j`. After finding `best_idx`, walk `parent` backward until `-1` and reverse the list. For `edit_distance`, keep the full 2D table and walk backward from `(m, n)` to `(0, 0)`, recording which of diagonal/up/left produced `dp[i][j]`.
- **Curveball 2 — "What if `rob` allows negative house values?":** In our `rob` implementation above, `prev2` and `prev1` both start at `0`, representing *"rob nothing."* Because `max(prev1, prev2 + value)` always lets you skip a negative house, the function gracefully returns `0` for `[-5, -2, -9]`. Always clarify with your interviewer whether *"skip every house"* (returning `0`) is allowed or if at least one house must be robbed (in which case you would return `max(nums)`).
- **Curveball 3 — "Optimize memory for `edit_distance` on huge strings":** Point out that the 2D table allocates `O(M * N)` integers, which can blow up memory for long strings. Swap the arguments so the shorter string drives the inner loop and use `edit_distance_rolling`, slashing auxiliary space to `O(min(M, N))` while keeping `O(M * N)` time.

---

## Runnable Verification Drills

Save or run this script directly in Python 3.11+ to verify every function, base case, guard clause, and edge case across all five patterns:

```python
if __name__ == "__main__":
    # --- Pattern 1: Fibonacci ---
    assert fib_memo(0) == 0
    assert fib_memo(1) == 1
    assert fib_memo(10) == 55
    assert fib_cached(10) == 55
    assert fib_rolling(10) == 55
    try:
        fib_memo(-1)
        raise AssertionError("Expected ValueError for negative Fibonacci input")
    except ValueError:
        pass

    # --- Pattern 2: Climbing Stairs ---
    assert climb_stairs(0) == 1
    assert climb_stairs(1) == 1
    assert climb_stairs(5) == 8
    assert climb_stairs_tabulated(5) == climb_stairs(5)
    try:
        climb_stairs(-2)
        raise AssertionError("Expected ValueError for negative stairs input")
    except ValueError:
        pass

    # --- Pattern 3: House Robber ---
    assert rob([]) == 0
    assert rob([5]) == 5
    assert rob([2, 7, 9, 3, 1]) == 12
    assert rob([4, 1, 1, 4]) == 8
    assert rob([-5, -2, -9]) == 0  # Skipping all negative values yields 0.

    # --- Pattern 4: Edit Distance ---
    assert edit_distance("", "") == 0
    assert edit_distance("", "abc") == 3
    assert edit_distance("abc", "") == 3
    assert edit_distance("same", "same") == 0          # Identical strings.
    assert edit_distance("abc", "xyz") == 3            # Completely disjoint strings.
    assert edit_distance("cat", "cut") == 1            # Single replacement.
    assert edit_distance("intention", "execution") == 5
    # Verify rolling 1D optimization matches full 2D table on every pair.
    for s1, s2 in [("", ""), ("abc", ""), ("", "xyz"), ("same", "same"), ("abc", "xyz"), ("intention", "execution")]:
        assert edit_distance_rolling(s1, s2) == edit_distance(s1, s2)

    # --- Pattern 5: Longest Increasing Subsequence ---
    assert lis([]) == 0
    assert lis([7]) == 1
    assert lis([5, 5, 5, 5]) == 1                      # Strictly increasing rejects duplicates.
    assert lis([10, 9, 2, 5, 3, 7, 101, 18]) == 4
    assert lis_patience_sorting([]) == 0
    assert lis_patience_sorting([5, 5, 5, 5]) == 1
    assert lis_patience_sorting([10, 9, 2, 5, 3, 7, 101, 18]) == 4

    print("All Week 10 Python DP verification drills passed!")
```

---

## Practice Ladder

Work through these tiers sequentially to build long-term pattern recognition rather than memorizing isolated answers:

- **Must-do foundation:** Rebuild `climb_stairs`, `rob`, `coin_change`, `unique_paths`, `edit_distance`, and `lcs`/`lis` from scratch without looking at the code—first with memoization, then with a table, then with compressed space whenever possible.
- **Should-do expansion:** Move into weighted interval scheduling, maximum subarray (Kadane's algorithm as a 1-variable DP), and the intuition behind matrix chain multiplication (interval DP).
- **Optional mastery:** Tackle story-driven DP problems where you invent a custom state tuple, and practice adding parent-pointer arrays to reconstruct the exact optimal solution.

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [💻 C# Companion](Week_10_Extended_CSharp_Complete.md)
