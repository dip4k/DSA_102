# Week 13 Extended Python Complete

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [💻 C# Extended Guide](Week_13_Extended_CSharp_Complete.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
>
> 💡 **Instructor Note:** *This Python 3.11+ companion guide provides complete, runnable, type-annotated implementations for backtracking, Best-First Branch & Bound (using `heapq` with tie-breaking counters), and amortized analysis. It emphasizes Python-idiomatic state management—mutating a single path buffer in place and rolling back after each recursive call, copying snapshots only when recording valid answers—and includes an executable `unittest` verification suite you can run directly. For the paired .NET 8/9 implementation using `Span<T>` and zero-allocation idioms, see the [C# Extended Guide](Week_13_Extended_CSharp_Complete.md).*

---

## Purpose & Study Focus

This guide gives you a clean, interview-ready Python toolkit for problems where you must explore a large decision space systematically without wasting time on dead ends. It covers three closely connected skills from Week 13: building a disciplined backtracking search with undo/rollback, pruning suboptimal branches early with Best-First Branch & Bound, and reasoning accurately about amortized cost when a dynamic list occasionally resizes behind the scenes.

Rather than memorizing disconnected code snippets, focus on mastering the core search rhythm first. You should feel completely comfortable writing the generic backtracking template from scratch, implementing subsets, permutations, and constraint-heavy board searches like N-Queens, and explaining why rollback avoids allocating a brand-new list at every recursive call. Once that foundation feels natural, move on to priority-queue Branch & Bound for optimization problems like 0/1 Knapsack, where an optimistic upper bound lets you skip entire subtrees safely. As a stretch goal, experiment with changing the order in which you explore candidate branches—trying high-ratio items or most-constrained positions first—and observe how much faster the search converges in practice.

## Choosing the Right Paradigm: Backtracking vs. Branch & Bound vs. DP

In a live interview, picking the wrong search paradigm eats up valuable minutes before you write a single line of code. Before coding, ask yourself two questions: do you need *all* valid configurations or just the *single best* value, and do different decision paths land on the exact same subproblem?

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Q1{"🎯 Need ALL valid<br/>configurations?"}
    Q1 -->|"Yes"| BT["🔄 Backtracking<br/>(DFS + Undo + Prune)"]
    Q1 -->|"No (Best value)"| Q2{"🔁 Overlapping<br/>subproblems?"}
    Q2 -->|"Yes, small state"| DP["📊 Dynamic Programming<br/>(Memoize / Tabulate)"]
    Q2 -->|"No / huge state"| Q3{"📐 Have a fast<br/>upper bound?"}
    Q3 -->|"Yes"| BB["⚡ Branch & Bound<br/>(heapq Best-First)"]
    Q3 -->|"No"| BTP["🛑 Backtracking +<br/>Constraint Pruning"]

    style Q1 fill:#fff3e0,stroke:#e65100,color:#bf360c
    style Q2 fill:#fff3e0,stroke:#e65100,color:#bf360c
    style Q3 fill:#fff3e0,stroke:#e65100,color:#bf360c
    style BT fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style DP fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style BB fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style BTP fill:#ffebee,stroke:#c62828,color:#b71c1c
```

Notice how each tool solves a distinct bottleneck. Backtracking shines when the problem asks you to enumerate every valid arrangement, such as generating all subsets or placing N queens on a board. Dynamic Programming takes over when you only need an optimal number and the same remaining state repeats often (for instance, 0/1 Knapsack with small integer weights). Branch & Bound fills the gap when you want an optimal solution, the state space is too huge or awkward for a DP table, and you can quickly calculate an optimistic ceiling to discard hopeless branches immediately.

---

## Pattern 1: Generic Backtracking Template

Think of backtracking like walking through a maze while holding a piece of chalk. At every fork, you mark a hallway as visited, walk forward to see where it leads, and erase your mark as soon as you step back to try the next hallway. Because you clean up behind yourself, the next branch always sees the exact same clean starting state.

- **Naive baseline:** You could clone the entire search state before every single recursive call, or generate every conceivable sequence first and filter out invalid ones at the end.
- **Bottleneck:** Cloning full state objects at every node wastes memory and time, while filtering only at the leaves explodes the search tree with dead ends that violated a constraint steps ago.
- **Optimal evolution:** Mutate a single shared state in place with `apply_choice` and `undo_choice`, and reject invalid candidates *before* recursing so dead subtrees are pruned immediately.

```python
from collections.abc import Callable, Iterable
from typing import TypeVar

StateT = TypeVar("StateT")
ChoiceT = TypeVar("ChoiceT")


def backtrack(
    state: StateT,
    is_complete: Callable[[StateT], bool],
    get_choices: Callable[[StateT], Iterable[ChoiceT]],
    apply_choice: Callable[[StateT, ChoiceT], None],
    undo_choice: Callable[[StateT, ChoiceT], None],
    record: Callable[[StateT], None],
) -> None:
    """Explore a decision tree using in-place mutation and explicit rollback.

    Args:
        state: Shared mutable state representing the current partial solution.
        is_complete: Predicate returning True when `state` is a valid answer.
        get_choices: Yields candidate next decisions (ideally already pruned).
        apply_choice: Applies a single candidate decision onto `state`.
        undo_choice: Reverts `state` to its exact condition before `apply_choice`.
        record: Copies/saves a snapshot of `state` when a complete answer is found.
    """
    if is_complete(state):
        record(state)
        return

    for choice in get_choices(state):
        apply_choice(state, choice)
        backtrack(state, is_complete, get_choices, apply_choice, undo_choice, record)
        # Always undo immediately after returning so sibling branches see clean state.
        undo_choice(state, choice)
```

---

## Pattern 2: Subsets & Combinations

Imagine standing at a pizza counter where you can add or skip each topping as you walk down the glass display. Because order does not matter—pepperoni and mushrooms is the exact same pizza as mushrooms and pepperoni—you only ever move forward along the counter and never double back to reconsider an earlier topping.

- **Naive baseline:** Generate all `2^N` binary bitmasks and scan all `N` bits per mask to build every subset, or generate all permutations and deduplicate them with a hash set.
- **Bottleneck:** Deduplicating permutations performs vastly more work (`N!` instead of `2^N`) because it treats different orders of the same items as separate answers.
- **Optimal evolution:** Pass a forward-moving `start_index` so every recursive step only chooses from elements to the right, guaranteeing each combination is produced once without duplicates and without a deduplication set.

```python
def subsets(nums: list[int]) -> list[list[int]]:
    """Return all 2^N subsets (the power set) of distinct integers in `nums`.

    Args:
        nums: Input list of integers. If duplicates exist, sort and skip equal
            neighbors at the same depth (shown in the curveballs section below).

    Returns:
        A list containing every subset as an independent list snapshot.
    """
    results: list[list[int]] = []
    path: list[int] = []

    def dfs(start_index: int) -> None:
        # Every prefix we reach is itself a valid subset, so snapshot `path` now.
        # Using `path[:]` is required because `path` will be mutated on return.
        results.append(path[:])

        for i in range(start_index, len(nums)):
            path.append(nums[i])
            # Advance to `i + 1` so we never reuse the same element or go backward.
            dfs(i + 1)
            path.pop()

    dfs(0)
    return results
```

---

## Pattern 3: Permutations with a Used Array

Picture seating `N` guests into `N` numbered chairs around a dinner table. Unlike pizza toppings, order matters completely here: placing Alice in Chair 1 and Bob in Chair 2 is a different seating plan from Bob in Chair 1 and Alice in Chair 2. You keep a simple checklist next to the guest list so you never seat the same person in two chairs at once.

- **Naive baseline:** Check `if value in path:` inside the loop at every recursive step to avoid picking an already-used element.
- **Bottleneck:** Scanning `path` with `in` costs `O(N)` linear time on every single candidate check inside an `O(N!)` search tree.
- **Optimal evolution:** Maintain a boolean `used` array indexed by position so checking and updating availability takes `O(1)` time, and remember that tracking by *index* also generalizes cleanly if duplicate values appear later.

```python
def permute(nums: list[int]) -> list[list[int]]:
    """Return all N! permutations of a list of distinct integers.

    Args:
        nums: Input list of distinct integers.

    Returns:
        A list containing every possible ordering as an independent snapshot.
    """
    results: list[list[int]] = []
    path: list[int] = []
    used: list[bool] = [False] * len(nums)

    def dfs() -> None:
        if len(path) == len(nums):
            # Snapshot the completed arrangement before backtracking modifies `path`.
            results.append(path[:])
            return

        for i, value in enumerate(nums):
            if used[i]:
                continue

            used[i] = True
            path.append(value)
            dfs()
            # Roll back both `path` and `used[i]` together to preserve consistency.
            path.pop()
            used[i] = False

    dfs()
    return results
```

---

## Pattern 4: N-Queens Constraint Pruning

Think of each queen as firing laser beams straight down its column and diagonally across the board in both directions. Instead of placing all `N` queens first and then inspecting the entire chessboard for collisions, we drop one queen per row and use three lightweight hash sets to detect in `O(1)` time whether any incoming laser beam already covers square `(r, c)`.

Why do the diagonal keys work so cleanly?
- **Main diagonal (top-left to bottom-right):** Every time you step down one row and right one column, both `r` and `c` increase by `1`. Their difference `r - c` cancels out those `+1` steps, so every cell on the same main diagonal shares the exact same `r - c` value.
- **Anti-diagonal (top-right to bottom-left):** Every time you step down one row and left one column, `r` increases by `1` while `c` decreases by `1`. Their sum `r + c` stays constant, so every cell on the same anti-diagonal shares the exact same `r + c` value.

- **Naive baseline:** Place one queen in every column across all `N` rows (`N^N` boards) and scan the full `N x N` board at the leaves to check attacks.
- **Bottleneck:** Validating each candidate square by scanning earlier rows takes `O(N)` per placement, and invalid early placements waste enormous subtrees.
- **Optimal evolution:** Track occupied columns (`c`), main diagonals (`r - c`), and anti-diagonals (`r + c`) in Python `set` objects for `O(1)` conflict checks, pruning attacked squares before recursing.

```python
def solve_n_queens(n: int) -> list[list[str]]:
    """Return all valid placements of `n` non-attacking queens on an `n x n` board.

    Args:
        n: Board dimension and number of queens to place.

    Returns:
        A list of board solutions, where each board is a list of `n` strings
        using `'Q'` for a queen and `'.'` for an empty square.
    """
    if n <= 0:
        return []

    cols: set[int] = set()
    diag1: set[int] = set()  # Main diagonals (top-left to bottom-right): constant r - c
    diag2: set[int] = set()  # Anti-diagonals (top-right to bottom-left): constant r + c
    board: list[list[str]] = [["."] * n for _ in range(n)]
    results: list[list[str]] = []

    def dfs(r: int) -> None:
        if r == n:
            # Convert each mutable character row into an immutable string snapshot.
            results.append(["".join(row) for row in board])
            return

        for c in range(n):
            main_diag = r - c
            anti_diag = r + c

            # O(1) laser-beam conflict check across column and both diagonals.
            if c in cols or main_diag in diag1 or anti_diag in diag2:
                continue

            # Place queen and mark its three attack lines as occupied.
            cols.add(c)
            diag1.add(main_diag)
            diag2.add(anti_diag)
            board[r][c] = "Q"

            dfs(r + 1)

            # Undo placement and free the three attack lines for the next column.
            board[r][c] = "."
            cols.remove(c)
            diag1.remove(main_diag)
            diag2.remove(anti_diag)

    dfs(0)
    return results
```

---

## Pattern 5: Best-First Branch & Bound (0/1 Knapsack)

Plain backtracking treats every surviving branch as equally promising and dives deep into the first one it sees. Branch & Bound upgrades that blind search with a realistic optimist: at every partial packing decision, it asks, "If I were allowed to slice the remaining items into fractions to fill my remaining bag capacity, what is the absolute highest value I could possibly reach from here?" That fractional answer is a guaranteed **upper bound**—no legal 0/1 packing of those remaining items can ever beat it.

Whenever we maintain a max-priority queue of unexplored branches (implemented in Python with `heapq` and a negated bound `-bound`), we always expand the most promising branch first. Better yet, the moment the highest upper bound remaining in the heap is less than or equal to our `best_value` so far, we can stop the entire search immediately because nothing left in the queue can possibly improve our answer.

- **Naive baseline:** Explore all `2^N` include/exclude combinations with DFS to find the highest-value valid knapsack packing.
- **Bottleneck:** Plain DFS wastes time exploring branches that are already guaranteed to fall short of the best feasible solution discovered so far.
- **Optimal evolution:** Sort items by value-to-weight ratio descending, compute a fractional upper bound at each partial state, and use a `heapq` priority queue with tuple `(-bound, seq, node)` so Python always breaks ties using the integer `seq` and never attempts to compare `_KnapsackNode` objects (which would raise a `TypeError`).

```python
from dataclasses import dataclass
import heapq
from itertools import count


@dataclass(frozen=True)
class _KnapsackNode:
    """Immutable search state representing a partial 0/1 knapsack decision."""

    level: int
    weight: int
    value: int
    bound: float


def _compute_upper_bound(
    level: int,
    current_weight: int,
    current_value: int,
    capacity: int,
    sorted_items: list[tuple[int, int]],
) -> float:
    """Compute an optimistic fractional-knapsack upper bound from this state.

    Items must already be sorted by descending value-to-weight ratio so the
    greedy fill produces the tightest valid upper bound.
    """
    if current_weight > capacity:
        return 0.0

    total_value = float(current_value)
    total_weight = current_weight
    idx = level

    # Take as many whole remaining items as fit completely.
    while idx < len(sorted_items) and total_weight + sorted_items[idx][0] <= capacity:
        item_weight, item_value = sorted_items[idx]
        total_weight += item_weight
        total_value += item_value
        idx += 1

    # Add a fractional slice of the next item to form an upper ceiling.
    if idx < len(sorted_items) and total_weight < capacity:
        item_weight, item_value = sorted_items[idx]
        remaining = capacity - total_weight
        total_value += remaining * (item_value / item_weight)

    return total_value


def knapsack_branch_and_bound(capacity: int, items: list[tuple[int, int]]) -> int:
    """Solve 0/1 Knapsack using Best-First Branch & Bound with `heapq`.

    Args:
        capacity: Maximum total weight allowed in the knapsack (non-negative).
        items: Sequence of `(weight, value)` pairs with positive integer weights
            and non-negative integer values.

    Returns:
        The maximum total value achievable without exceeding `capacity`.
    """
    if capacity <= 0 or not items:
        return 0

    for weight, value in items:
        if weight <= 0 or value < 0:
            raise ValueError("Item weights must be positive and values non-negative.")

    # Sorting by value/weight ratio descending yields tighter bounds earlier.
    sorted_items = sorted(items, key=lambda item: item[1] / item[0], reverse=True)
    n = len(sorted_items)
    best_value = 0

    # Python's `heapq` is a min-heap, so negate `bound` for max-priority order.
    # Include a monotonic `seq` counter so equal bounds never compare `_KnapsackNode`.
    tie_breaker = count()
    root_bound = _compute_upper_bound(0, 0, 0, capacity, sorted_items)
    heap: list[tuple[float, int, _KnapsackNode]] = []
    heapq.heappush(
        heap,
        (-root_bound, next(tie_breaker), _KnapsackNode(0, 0, 0, root_bound)),
    )

    while heap:
        _, _, node = heapq.heappop(heap)

        # Because the heap pops highest upper bound first, once the best remaining
        # bound cannot strictly beat `best_value`, every other node can be discarded.
        if node.bound <= best_value:
            break

        if node.level >= n:
            continue

        item_weight, item_value = sorted_items[node.level]
        next_level = node.level + 1

        # Branch 1: Include the current item if it fits within capacity.
        inc_weight = node.weight + item_weight
        inc_value = node.value + item_value
        if inc_weight <= capacity:
            if inc_value > best_value:
                best_value = inc_value

            inc_bound = _compute_upper_bound(
                next_level, inc_weight, inc_value, capacity, sorted_items
            )
            if inc_bound > best_value:
                heapq.heappush(
                    heap,
                    (
                        -inc_bound,
                        next(tie_breaker),
                        _KnapsackNode(next_level, inc_weight, inc_value, inc_bound),
                    ),
                )

        # Branch 2: Exclude the current item and evaluate what remains.
        exc_bound = _compute_upper_bound(
            next_level, node.weight, node.value, capacity, sorted_items
        )
        if exc_bound > best_value:
            heapq.heappush(
                heap,
                (
                    -exc_bound,
                    next(tie_breaker),
                    _KnapsackNode(next_level, node.weight, node.value, exc_bound),
                ),
            )

    return best_value
```

---

## Unified Complexity Breakdown

Always separate **Auxiliary Space** (working memory such as recursion depth, `path`, `used`, sets, or the priority queue) from **Output Space** (the returned list of answer snapshots). Interviewers frequently probe whether you remembered the hidden copy cost of `path[:]`.

| Pattern | Time Complexity | Auxiliary Space | Output Space | Notes on Hidden Costs |
| :--- | :--- | :--- | :--- | :--- |
| **1. Generic Template** | `O(b^d * f)` | `O(d)` recursion stack | Problem-dependent | `b` = branching factor, `d` = depth, `f` = cost of choice/check |
| **2. Subsets** | `O(N * 2^N)` | `O(N)` (`path` + stack) | `O(N * 2^N)` | `path[:]` copies up to `N` elements for each of the `2^N` subsets |
| **3. Permutations** | `O(N * N!)` | `O(N)` (`path` + `used` + stack) | `O(N * N!)` | `used` array keeps membership checks `O(1)`; copy costs `O(N)` per leaf |
| **4. N-Queens** | `O(N!)` upper bound | `O(N^2)` board + `O(N)` sets/stack | `O(S * N^2)` | `S` = number of valid solutions; joining rows costs `O(N^2)` per solution |
| **5. 0/1 Knapsack B&B** | `O(2^N)` worst case | `O(2^N)` worst-case heap | `O(1)` (single `int`) | Much faster than `2^N` in practice when bounds prune aggressively |

---

## Amortized Analysis: Why Dynamic List `append` Is Still `O(1)`

A common trap in backtracking reviews is assuming that because `path.append(...)` occasionally resizes Python's underlying array, appending must be slow. In reality, dynamic arrays grow geometrically (doubling capacity in the textbook model) so that rare expensive copies are paid for by many cheap appends that happened right before them.

Trace appending 9 items into a dynamic array starting with capacity 1 that doubles whenever it fills up:

| Append # | Item Action | Array Capacity After | Step Cost (Writes) | Cumulative Cost | Amortized Avg (`Cumulative / #`) |
| :---: | :--- | :---: | :---: | :---: | :---: |
| 1 | Write directly | 1 | 1 | 1 | 1.00 |
| 2 | Resize 1 -> 2 (copy 1) + write | 2 | 2 | 3 | 1.50 |
| 3 | Resize 2 -> 4 (copy 2) + write | 4 | 3 | 6 | 2.00 |
| 4 | Write directly | 4 | 1 | 7 | 1.75 |
| 5 | Resize 4 -> 8 (copy 4) + write | 8 | 5 | 12 | 2.40 |
| 6 | Write directly | 8 | 1 | 13 | 2.17 |
| 7 | Write directly | 8 | 1 | 14 | 2.00 |
| 8 | Write directly | 8 | 1 | 15 | 1.88 |
| 9 | Resize 8 -> 16 (copy 8) + write | 16 | 9 | 24 | 2.67 |

Notice the reassuring pattern: even right after a painful resize on append #9, the average cost per append stays bounded under **3 writes** (`O(1)` amortized). The key interview takeaway is simple: an occasional expensive operation does not mean poor performance across a sequence of operations, as long as the expensive work buys enough breathing room before the next resize.

---

## Interview Talk Track & Curveballs

When you walk an interviewer through a backtracking or Branch & Bound solution in Python, narrate these points clearly:

- **Explain snapshot copying up front:** State explicitly why you write `results.append(path[:])` instead of `results.append(path)`. Without the shallow copy, every entry in `results` would point to the same mutable list, which ends up empty after the final `path.pop()`.
- **Call out pruning order before optimizing code:** Say clearly that checking conflicts *before* recursing eliminates entire subtrees early, and in Branch & Bound, sorting items by descending value-to-weight ratio makes the initial feasible `best_value` climb fast so weak branches drop away sooner.
- **Name your rollback invariant:** Remind the interviewer that every state mutation before `dfs(...)` must be mirrored in reverse order immediately after `dfs(...)` returns so sibling branches remain isolated.

Be ready for these common follow-up curveballs:

1. **Duplicate inputs in Subsets / Permutations:** Sort `nums` first. For subsets, skip `if i > start_index and nums[i] == nums[i - 1]: continue` so you never generate two identical branches at the same recursion depth. For permutations, track `used` by index and skip `if i > 0 and nums[i] == nums[i - 1] and not used[i - 1]: continue` so identical values are only picked in a single canonical order.
2. **Iterative backtracking (avoiding recursion-limit errors):** Python defaults to a recursion limit around 1,000 frames. If depth `d` can exceed that limit, replace the call stack with an explicit list used as a stack holding `(state_or_index, action)` tuples, saving snapshots whenever a terminal frame is popped.
3. **Pruning-order experiments on large boards:** For N-Queens or Sudoku, choosing the next row or cell with the fewest legal candidates (the *Minimum Remaining Values* heuristic) leaves the big-O worst case unchanged while drastically cutting real-world runtime.

---

## Verification Tests (`unittest`)

Save the functions above alongside the test class below (for example as `week13_extended.py`) and run `py -m unittest week13_extended.py` to verify every pattern locally.

```python
import unittest


class TestWeek13ExtendedPython(unittest.TestCase):
    def test_subsets_three_elements(self) -> None:
        result = subsets([1, 2, 3])
        self.assertEqual(len(result), 8)
        self.assertEqual(
            {tuple(group) for group in result},
            {(), (1,), (2,), (3,), (1, 2), (1, 3), (2, 3), (1, 2, 3)},
        )

    def test_subsets_empty_input(self) -> None:
        self.assertEqual(subsets([]), [[]])

    def test_permute_three_elements(self) -> None:
        result = permute([1, 2, 3])
        self.assertEqual(len(result), 6)
        self.assertEqual(
            {tuple(order) for order in result},
            {(1, 2, 3), (1, 3, 2), (2, 1, 3), (2, 3, 1), (3, 1, 2), (3, 2, 1)},
        )

    def test_solve_n_queens_four_and_edge_cases(self) -> None:
        solutions_4 = solve_n_queens(4)
        self.assertEqual(len(solutions_4), 2)
        expected_4 = [
            [".Q..", "...Q", "Q...", "..Q."],
            ["..Q.", "Q...", "...Q", ".Q.."],
        ]
        self.assertEqual(sorted(solutions_4), sorted(expected_4))
        self.assertEqual(solve_n_queens(1), [["Q"]])
        self.assertEqual(solve_n_queens(2), [])
        self.assertEqual(solve_n_queens(3), [])
        self.assertEqual(solve_n_queens(0), [])

    def test_knapsack_branch_and_bound_optimal(self) -> None:
        items = [(2, 40), (3, 50), (4, 100), (5, 95)]
        self.assertEqual(knapsack_branch_and_bound(capacity=8, items=items), 150)

        # Classic tie-heavy dataset verifying the heap tie-breaker never fails.
        tied_items = [(2, 10), (2, 10), (2, 10), (3, 15)]
        self.assertEqual(knapsack_branch_and_bound(capacity=5, items=tied_items), 25)

    def test_knapsack_branch_and_bound_edge_cases(self) -> None:
        self.assertEqual(knapsack_branch_and_bound(capacity=0, items=[(1, 10)]), 0)
        self.assertEqual(knapsack_branch_and_bound(capacity=10, items=[]), 0)
        with self.assertRaises(ValueError):
            knapsack_branch_and_bound(capacity=5, items=[(0, 10)])


if __name__ == "__main__":
    unittest.main()
```

---

## Practice Ladder

Now that you have working reference implementations, turn passive reading into muscle memory by solving progressively harder problems in order:

- **Must-do foundations:** Implement `subsets`, `permute`, combinations of size `k`, `solve_n_queens`, and grid-based Word Search from a blank file while talking through your rollback invariant out loud.
- **Should-do upgrades:** Extend the N-Queens constraint-set approach to a Sudoku solver, run your Branch & Bound knapsack solver against a small DP table to double-check answers, and compare node counts with unsorted versus ratio-sorted items.
- **Optional stretch:** Sketch a lower-bound heuristic for the Traveling Salesperson Problem (TSP) using minimum outgoing edges, and practice deciding on the whiteboard when greedy bounds outperform pure backtracking.

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [💻 C# Extended Guide](Week_13_Extended_CSharp_Complete.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
