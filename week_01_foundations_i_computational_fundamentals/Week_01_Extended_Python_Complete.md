# Week 01 Extended Python Complete v13

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
>
> 💡 **Instructor Note:** *This Python (3.11+) companion guide builds memory model intuition, recursion-stack awareness, clean iterative fallbacks, and interview talk tracks. Use it alongside your daily Week 01 study as a practical reasoning blueprint.*

---

This guide turns Week 01's core ideas into fluent Python reasoning and clean, interview-ready code. By the time you finish reading it, you should be able to look at a small recursive problem, explain how Python executes it under the hood, spot repeated work before it explodes, and switch to an iterative solution whenever call-stack depth becomes a real risk.

## Week 01 Python Focus

Python is a forgiving language for Week 01 because its readable syntax stays out of your way while you learn recursion, memoization, and problem decomposition. That convenience comes with an important trade-off: Python hides low-level object allocation details and enforces a relatively shallow default call-stack limit. As a result, great Python interviewers expect you to separate the abstract RAM model on the whiteboard from how CPython actually behaves at runtime.

Throughout the next five sections, we will walk smoothly from basic linear recursion to overlapping tree recursion, then speed things up with memoization, examine Python's recursion-depth boundary, and close with binary-search peak finding. Each step builds directly on the previous one, so you can see *why* each optimization exists instead of memorizing disconnected templates.

## Pattern Recognition Map

Before diving into code, it helps to connect the phrasing of a problem directly to the Python pattern that solves it. When you read a prompt under time pressure, look for the underlying signal in the table below and use it to anchor your opening explanation.

| Signal in the Problem | Python Pattern | Why It Fits |
|---|---|---|
| "Process one element and solve a smaller version of the rest" | Linear recursion | Each frame shrinks the remaining work by one step until it hits a clean base case. |
| "The same smaller subproblem keeps showing up" | Memoization (`dict` or `lru_cache`) | Caching computed answers collapses an exponential branching tree into linear work. |
| "Input size could easily reach thousands or more" | Iterative rewrite with a loop or explicit stack | CPython's default recursion limit makes deep call chains unsafe in production code. |
| "Justify your time and space complexity" | Loop and call-count analysis | Counting frames, cache entries, and per-step work makes Big-O visible directly in the code. |

If you are ever unsure which path to take during an interview, trace the decision quickly with this flowchart before writing a single line of code.

```mermaid
flowchart TD
    Q1{"🤔 Does the problem split into<br/>smaller copies of itself?"}
    Q1 -->|No| LOOP["🔁 Use a direct loop"]
    Q1 -->|Yes| Q2{"🔁 Do subproblems<br/>repeat the same state?"}
    Q2 -->|No| Q3{"📏 Could call depth<br/>exceed ~1,000?"}
    Q2 -->|Yes| MEMO["🗒️ Cache results with<br/>dict or lru_cache"]
    MEMO --> Q3
    Q3 -->|Yes| STACK["🧱 Convert to explicit<br/>stack or bottom-up loop"]
    Q3 -->|No| REC["✅ Clean recursion<br/>with explicit base case"]

    style Q1 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Q2 fill:#fff3e0,stroke:#f57c00,color:#e65100
    style Q3 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style MEMO fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
    style STACK fill:#ffebee,stroke:#c62828,color:#b71c1c
    style REC fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style LOOP fill:#eceff1,stroke:#455a64,color:#263238
```

---

## 1. Linear Recursion

Think of linear recursion like opening a set of **Russian nesting dolls** or running a **baton relay**. Each runner handles exactly one small piece of the job (adding their own element to the total) and hands the baton to the next runner positioned one step closer to the finish line. Nobody can write down the final answer until the last runner reaches the empty lane at the end and starts passing the partial sum back up the chain.

```python
def sum_array(arr: list[int], i: int = 0) -> int:
    # Base case: stopping strictly at len(arr) means there are zero elements
    # left to add, so returning 0 leaves the accumulated sum unchanged.
    if i == len(arr):
        return 0

    # Progress invariant: i strictly increases by 1 on every call, guaranteeing
    # we eventually reach len(arr) and terminate without an infinite loop.
    return arr[i] + sum_array(arr, i + 1)
```

Notice how clean the division of responsibility is here. Each frame owns `arr[i]` and trusts `sum_array(arr, i + 1)` to return the sum of everything after index `i`. Because Python executes one frame per element and performs constant work in each frame, the time complexity is `O(n)` and the auxiliary call-stack space is also `O(n)`.

Two subtle mistakes trip learners up early. First, checking `if i > len(arr)` instead of `if i == len(arr)` misses the exact boundary and triggers an `IndexError` on `arr[len(arr)]`. Second, do not assume a recursive return gets flattened automatically: Python does **not** perform tail-call optimization, so even a tail-recursive rewrite still consumes `O(n)` stack frames.

---

## 2. Tree Recursion and Overlapping Subproblems

Once a function makes *two* recursive calls instead of one, the single relay line splits into a branching tree. The classic warm-up is naive Fibonacci, where every step asks for both the previous number and the one before that. It looks innocent on paper, yet it quickly becomes painfully slow because different branches keep asking the exact same question over and over.

```python
def fib_naive(n: int) -> int:
    # Guard against negative inputs so callers fail loudly rather than
    # recursing downward forever past 0.
    if n < 0:
        raise ValueError("n must be non-negative")

    # Base cases: fib(0) = 0 and fib(1) = 1 are defined directly and anchor
    # both recursive branches so every call shrinks toward a stopping point.
    if n < 2:
        return n

    # Tree branching: two recursive calls create overlapping work because
    # fib_naive(n - 1) internally recomputes fib_naive(n - 2) from scratch.
    return fib_naive(n - 1) + fib_naive(n - 2)
```

Because each call spawns two more calls down to the base cases, the call tree grows exponentially at roughly `O(2^n)` time, while the maximum depth of the call stack stays at `O(n)`. You should treat `fib_naive` strictly as a conceptual baseline to make repeated work visible before optimizing it in the next section.

---

## 3. Memoization: Naive vs. Optimal

To stop paying for the same answer twice, imagine keeping a **sticky-note cheat sheet** on your desk. The first time someone asks you for `fib(3)`, you do the work, jot `"3 -> 2"` on a sticky note, and return `2`. The next time another branch asks for `fib(3)`, you simply glance at your desk and read the answer off the note in `O(1)` time instead of rebuilding the entire subtree.

```python
def fib_memo(n: int, memo: dict[int, int] | None = None) -> int:
    # Guard against negative values before allocating or touching the cache.
    if n < 0:
        raise ValueError("n must be non-negative")

    # Avoid using a mutable dict as a default argument, because Python shares
    # default objects across unrelated top-level calls.
    if memo is None:
        memo = {}

    # Cache hit: if this state was already solved, return immediately in O(1)
    # time so we prune its entire duplicate subtree.
    if n in memo:
        return memo[n]

    # Base cases match the mathematical definition and stop further branching.
    if n < 2:
        return n

    # Store the result once before returning so future callers reuse it.
    memo[n] = fib_memo(n - 1, memo) + fib_memo(n - 2, memo)
    return memo[n]
```

With that sticky-note cache in place, each value from `2` to `n` is computed exactly once. That collapses time complexity from exponential `O(2^n)` down to linear `O(n)`, while auxiliary space stays `O(n)` because of the dictionary entries and the active recursion stack.

### Naive vs. Memoized Trace for `n = 5`

Comparing `fib_naive(5)` against `fib_memo(5)` side by side makes the payoff unmistakable, even on a tiny input.

| Metric | `fib_naive(5)` | `fib_memo(5)` |
|---|---|---|
| Total function calls | `15` calls | `9` calls |
| Calls to `fib(3)` | `2` (1 redundant subtree) | `1` computed + `1` cache hit |
| Calls to `fib(2)` | `3` (2 redundant subtrees) | `1` computed + `1` cache hit |
| Base-case calls (`0` or `1`) | `8` calls | `3` calls |
| Stored cache entries | None | `4` entries (`{2: 1, 3: 2, 4: 3, 5: 5}`) |
| Asymptotic growth | `O(2^n)` time, `O(n)` stack | `O(n)` time, `O(n)` memo + stack |

In interviews, writing the explicit dictionary first is the clearest way to prove you understand *what* is being cached and *why* the lookup key uniquely identifies the subproblem. Once the idea is clear, you can mention that Python's standard library packages the exact same sticky-note pattern cleanly behind `@lru_cache`.

```python
from functools import lru_cache


@lru_cache(maxsize=None)
def fib_cached(n: int) -> int:
    # Input validation prevents caching invalid states or recursing forever.
    if n < 0:
        raise ValueError("n must be non-negative")

    # Same base case invariant: values 0 and 1 terminate every branch.
    if n < 2:
        return n

    # lru_cache automatically checks and populates a hidden dict keyed by n.
    return fib_cached(n - 1) + fib_cached(n - 2)
```

Be mindful that `maxsize=None` tells Python to keep every computed result forever in memory. For a short interview run that is fine, yet in a long-running service you should bound `maxsize` or switch to an iterative two-variable loop that uses only `O(1)` extra memory.

---

## 4. Recursion Depth Reality in Python

Even after memoizing away redundant calls, linear chains still stack up one frame per step. CPython intentionally caps how tall that stack of frames can grow—usually around `1,000` frames—so runaway recursion raises a clean `RecursionError` instead of crashing the entire interpreter process.

```python
import sys

# Inspect the current interpreter's call-stack ceiling (typically 1000).
# On inputs larger than this limit, linear recursion will raise RecursionError.
print(sys.getrecursionlimit())
```

That gives you a practical rule of thumb for interviews and production code. Small recursive examples on a whiteboard are completely fine for explaining your thinking, yet you should immediately flag the depth risk whenever a tree could be skewed or an input list could hold tens of thousands of items. When safety matters, rewrite the recursion into a plain loop or manage your own explicit stack on the heap.

```python
def factorial_iterative(n: int) -> int:
    # Reject negative inputs since factorial is undefined below zero.
    if n < 0:
        raise ValueError("n must be non-negative")

    # Accumulator invariant: before each iteration for `value`,
    # `result` holds the exact factorial of `value - 1`.
    result = 1
    for value in range(2, n + 1):
        result *= value
    return result
```

This iterative version keeps time complexity at `O(n)` while dropping auxiliary stack space from `O(n)` to `O(1)`, and it never hits Python's recursion ceiling regardless of how large `n` gets.

---

## 5. Peak Finding Mindset in Python

Not every Week 01 problem asks you to visit every element. One-dimensional peak finding teaches you how to discard half the search space on every step without even needing a sorted array.

Picture yourself **walking uphill in thick fog** along a mountain ridge. You cannot see the whole range, so you look strictly at the step directly in front of you. If the slope goes upward to the right, there *must* be a peak somewhere ahead of you (either the ridge turns back down later, or you hit the far boundary). If the slope does not go upward to the right, you are either standing on a peak right now or a peak must lie to your left. Either way, you can safely throw away the half you did not follow.

```python
def peak_1d(nums: list[int]) -> int:
    # Guard clause: an empty array has no valid peak index to return.
    if not nums:
        raise ValueError("nums must be non-empty")

    # Search invariant: at the start of every iteration, at least one peak
    # is guaranteed to exist inside the closed interval [left, right].
    left, right = 0, len(nums) - 1
    while left < right:
        mid = (left + right) // 2

        # Because left < right, mid + 1 is always strictly in bounds.
        if nums[mid] < nums[mid + 1]:
            # Uphill to the right: discard [left, mid] and keep walking right.
            left = mid + 1
        else:
            # Slope is flat or downhill: mid itself could be the peak, so keep
            # mid inside [left, mid] instead of discarding it with mid - 1.
            right = mid

    # When left == right, the shrinking interval holds exactly one index,
    # which by our invariant must be a local peak.
    return left
```

Every iteration cuts the remaining interval roughly in half while keeping the peak-existence invariant intact. As a result, `peak_1d` finishes in `O(log n)` time using only `O(1)` auxiliary space for the two pointers `left` and `right`.

---

## Edge-Case Dry Run Table

Before wrapping up a solution in an interview, always walk through the quiet boundary cases where off-by-one bugs like to hide. The table below summarizes how each Week 01 function behaves at the edges.

| Function | Edge Case Input | Expected Behavior | Why It Matters |
|---|---|---|---|
| `sum_array` | `arr = []` | Returns `0` immediately because `i == 0 == len(arr)`. | Confirms the base case is checked before indexing `arr[i]`. |
| `factorial_iterative` | `n = 0` or `n = 1` | Loop `range(2, n + 1)` executes zero times; returns `1`. | Matches the standard mathematical definition without extra branches. |
| `fib_memo` | `n = 0` or `n = 1` | Returns `0` or `1` directly without inserting into `memo`. | Anchors the recurrence and avoids unnecessary cache entries. |
| `peak_1d` | Single element `[42]` | `left == right == 0`; loop is skipped and returns index `0`. | Avoids accessing `nums[mid + 1]` out of bounds. |
| `peak_1d` | Strictly increasing `[1, 2, 3, 4]` | Always follows `left = mid + 1` until returning last index `3`. | Proves the rightmost boundary counts as a valid peak. |
| `peak_1d` | Strictly decreasing `[4, 3, 2, 1]` | Always sets `right = mid` until returning first index `0`. | Proves keeping `mid` prevents accidentally skipping index `0`. |
| `sum_array` / `fib_memo` | `n > sys.getrecursionlimit()` | Raises `RecursionError` in CPython (~1,000+ frames). | Signals when to pivot to an explicit stack or iterative loop. |

---

## 45-Minute Interview Talk Track & Curveballs

Strong candidates do more than write working code—they narrate trade-offs calmly and handle follow-up constraints without panic. As you practice these problems aloud, aim to hit the following points naturally:

First, state the base case and the progress condition *before* typing. Explaining why the input strictly shrinks on every call reassures the interviewer that your function terminates and shows structured reasoning from the first minute. Next, briefly distinguish Python's object overhead from the abstract RAM model: Python integers and dictionary entries carry extra pointer and metadata overhead compared with contiguous C arrays, so `O(n)` space in Python is real heap memory rather than a tiny flat buffer.

When an interviewer throws a common curveball, keep these concise answers ready:

1. **Curveball — "What is the hidden memory cost of `@lru_cache(maxsize=None)`?"** Explain that `lru_cache` holds a strong reference to every argument tuple and return value in an unbounded internal dictionary for the lifetime of the function, so memory grows monotonically until you clear the cache, cap `maxsize`, or replace it with a bounded bottom-up loop.
2. **Curveball — "What if `n = 50,000` and Python throws `RecursionError`?"** Explain that you should never just bump `sys.setrecursionlimit()` blindly in production because it risks a C-level stack overflow crash. Instead, convert linear recursion into a simple `for`/`while` loop, or convert tree recursion into a heap-allocated `list` used as an explicit stack so depth is limited only by available RAM.

---

## Recommended Practice

To turn these concepts into muscle memory, work through the problems below in order. Start by mastering the **core drills**: implement factorial (both recursive and iterative), sum an array recursively, contrast naive Fibonacci against dictionary-memoized Fibonacci, solve climbing stairs with memoization, and write `peak_1d` from scratch without peeking.

Once those feel effortless, layer on **reinforcement exercises** by reversing a string recursively, finding the maximum element recursively, and tracing a small recursion tree by hand on paper so you can spot repeated states instantaneously. Finally, if you have extra time, stretch your intuition with **optional challenges** by reading through 2D peak-finding reasoning and comparing top-down memoization against bottom-up tabulation to see when eliminating the call stack entirely makes your code both faster and safer.

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
