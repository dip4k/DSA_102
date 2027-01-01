# Week 02 Extended Python Complete

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [⚙️ C# Companion](Week_02_Extended_CSharp_Complete.md)
>
> 💡 **Instructor Note:** *This Python 3.11+ guide provides reference implementations, explicit complexity breakdowns, and runnable `assert` verification drills. Unlike C#, where you can reach for `List<T>` and stack-allocated `Span<T>` slices for zero-allocation scanning (see the sibling [Week 02 Extended C# Complete](Week_02_Extended_CSharp_Complete.md) guide), Python manages every object on the heap behind dynamic `list` and `collections.deque` containers. Use this guide to master the real runtime costs behind Python's clean syntax.*

---

## Week 02 Python Focus

This guide translates Week 02 linear data structures and binary search into fluent, interview-ready Python. Python makes it effortless to spin up containers in one line of code, which is wonderful for prototyping during a 45-minute interview. That same convenience can trip you up if you treat every built-in container as free, because hiding memory management does not eliminate the work happening underneath.

As you work through this guide, focus on connecting high-level Python idioms to their underlying memory costs:

- **Dynamic arrays (`list`):** Understand why appending at the back is fast on average while removing from the front quietly shifts the entire array.
- **Singly linked lists (`ListNode`):** Build clean, custom node templates and practice rewiring pointers iteratively without losing references to the rest of the list.
- **Stacks and queues (`list` vs. `collections.deque`):** Pick the container whose internal layout matches which end of the sequence you touch.
- **Binary search invariants:** Write loop boundaries you can prove on the whiteboard by tracking where a valid answer is still allowed to live.
- **Strings and integers:** Respect string immutability when assembling large outputs, and handle signs, whitespace, and cross-language overflow talk-tracks cleanly when parsing numbers.

---

## Pattern Recognition Map

Use this quick decision flowchart when an unseen Week 02 problem asks you to choose a linear container or search strategy in Python:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Q["🔍 What operation dominates?"] -->|"Push / pop at back"| L["📦 list (Stack / Array)"]
    Q -->|"Pop from front (FIFO)"| D["🔁 collections.deque"]
    Q -->|"Rewire next pointers"| N["🔗 Custom ListNode"]
    Q -->|"Sorted search / boundary"| B["🎯 Binary Search Loop"]
    Q -->|"Build string in loop"| S["🧱 list + ''.join(...)"]
    style Q fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style L fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style D fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style N fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style B fill:#e0f7fa,stroke:#00838f,color:#006064
    style S fill:#fce4ec,stroke:#c2185b,color:#880e4f
```

| Problem Signal | Preferred Python Structure | Why It Wins |
|---|---|---|
| Append or pop at the right end | `list` | Contiguous dynamic array gives amortized `O(1)` tail operations and `O(1)` random indexing. |
| FIFO queue or double-ended push/pop | `collections.deque` | Doubly linked block chunks support `O(1)` `append`, `appendleft`, `pop`, and `popleft` without shifting. |
| Linked-list manipulation | Custom `ListNode` class | Python has no built-in singly linked list matching standard interview definitions. |
| Sorted target or first-valid boundary | `while` loop with explicit invariant | Easier to explain and debug under pressure than blindly recalling `bisect` edge cases. |
| Assembling text across many iterations | `list[str]` + `''.join(parts)` | Avoids repeated copying of immutable string objects inside a loop. |

> **Python vs. C# Mental Model:** A Python `list` holds a contiguous array of *object references* (pointers) rather than packed value types, so it behaves closer to C#'s `List<object>` than `List<int>` or a zero-copy `Span<int>` slice. Meanwhile, Python's `collections.deque` replaces the fixed-array queue shifting problem using a doubly linked list of small pointer blocks. For the packed-memory and zero-allocation C# equivalents, compare side by side with [Week 02 Extended C# Complete](Week_02_Extended_CSharp_Complete.md).

---

## 1. Dynamic Arrays in Python (`list`)

### Intuition & Physical Analogy

Picture a Python `list` as a row of numbered books packed tightly together on a bookshelf. Reading book number 42 is instant because you can walk straight to slot 42 in `O(1)` time. Adding a new book at the far right end is usually instant as well, because Python deliberately leaves a few spare empty slots at the end of the shelf. When that spare room eventually runs out, Python allocates a larger shelf, copies the existing references over, and continues appending. Because those resizes grow geometrically rather than by one slot at a time, the occasional expensive copy spreads out across many cheap appends, giving an amortized `O(1)` cost per `append`.

### Naive -> Bottleneck -> Optimal

- **Naive:** Using `values.pop(0)` or `values.insert(0, item)` to treat a Python `list` like a queue.
- **Bottleneck:** Removing the first book from a tightly packed shelf leaves a gap at index `0`. To keep indexing valid, Python must shift every remaining reference one slot to the left, turning a single front removal into `O(N)` work. Doing that inside a loop over `N` items quietly escalates to `O(N^2)`.
- **Optimal:** Keep mutations strictly at the right end (`append` / `pop`) when using `list`, or switch to `collections.deque` whenever you need front-end removals or insertions.

```python
def append_demo(count: int) -> list[int]:
    """Demonstrate amortized O(1) tail appends into a dynamic array."""
    if count <= 0:
        return []

    values: list[int] = []
    for x in range(count):
        # Amortized O(1): Python over-allocates backing storage on growth.
        values.append(x)
    return values


# Verification drill
result = append_demo(10)
assert len(result) == 10
assert result[0] == 0 and result[-1] == 9
assert append_demo(0) == []
```

**Complexity Breakdown (`append_demo`):**
- **Time:** `O(N)` total across `N` appends (amortized `O(1)` per `append`).
- **Auxiliary Space:** `O(1)` extra working memory beyond the list being built.
- **Output Space:** `O(N)` for the returned list of `N` integer references.

> [!WARNING]
> **Interview Pitfall:** Never assume `list.pop(0)` is acceptable for a BFS queue or sliding-window queue. Even though it works cleanly on small sample inputs, interviewers immediately flag it as an `O(N)` shift hiding inside a loop. Always explain *why* shifting breaks contiguity cost and switch to `collections.deque`.

---

## 2. Linked Lists & Iterative Pointer Rewiring

### Intuition & Physical Analogy

Think of a singly linked list like a freight train where each car only knows which car sits directly behind it. Reversing the train in place means flipping every coupler one car at a time. The single rule that keeps you from losing half the train in the dark is simple: **grab hold of the next car (`nxt = curr.next`) before you unhook the current car and point it backward (`curr.next = prev`).** Once flipped, you step both hands forward by one car and repeat until there are no unflipped cars left.

### Naive -> Bottleneck -> Optimal

- **Naive:** Collecting all node values into a Python `list`, reversing the list, and overwriting values or building new nodes. That works, but it allocates `O(N)` extra space and often violates "in-place pointer rewiring" requirements.
- **Better:** Recursive reversal, which looks concise on the whiteboard but silently consumes `O(N)` call-stack space and can hit Python's recursion limit on long lists.
- **Optimal:** Iterative three-pointer rewiring (`prev`, `curr`, `nxt`), which reverses every link in a single pass with strictly `O(1)` auxiliary space.

```python
from __future__ import annotations


class ListNode:
    """Minimal singly linked list node matching standard interview definitions."""

    def __init__(self, val: int = 0, next: ListNode | None = None) -> None:
        self.val = val
        self.next = next


def reverse_list(head: ListNode | None) -> ListNode | None:
    """Reverse a singly linked list iteratively in place and return the new head."""
    # Guard clause: an empty list or single-node list is already reversed.
    if head is None or head.next is None:
        return head

    prev: ListNode | None = None
    curr: ListNode | None = head

    while curr is not None:
        # Invariant at loop start:
        #   `prev` is the head of the already-reversed prefix.
        #   `curr` is the head of the remaining unreversed suffix.
        nxt = curr.next      # Save the next node before breaking the link.
        curr.next = prev     # Flip the current node's pointer backward.
        prev = curr          # Advance the reversed prefix boundary.
        curr = nxt           # Move forward into the saved suffix.

    # When curr reaches None, prev points to the original tail (new head).
    return prev
```

**Execution Trace (`1 -> 2 -> 3 -> None`):**

| Step | `prev` (Reversed Prefix) | `curr` (Remaining Suffix) | `nxt` (Saved) | Action Taken |
|---|---|---|---|---|
| Start | `None` | `1 -> 2 -> 3` | — | Enter loop |
| 1 | `1 -> None` | `2 -> 3` | `2` | Save `2`, point `1 -> None`, advance |
| 2 | `2 -> 1 -> None` | `3` | `3` | Save `3`, point `2 -> 1`, advance |
| 3 | `3 -> 2 -> 1 -> None` | `None` | `None` | Save `None`, point `3 -> 2`, advance |
| Done | `3 -> 2 -> 1 -> None` | `None` | — | Return `prev` |

```python
def _build_list(values: list[int]) -> ListNode | None:
    dummy = ListNode()
    tail = dummy
    for v in values:
        tail.next = ListNode(v)
        tail = tail.next
    return dummy.next


def _to_values(head: ListNode | None) -> list[int]:
    out: list[int] = []
    curr = head
    while curr is not None:
        out.append(curr.val)
        curr = curr.next
    return out


# Verification drills: empty, single-node, two-node, and multi-node lists
assert _to_values(reverse_list(None)) == []
assert _to_values(reverse_list(_build_list([42]))) == [42]
assert _to_values(reverse_list(_build_list([1, 2]))) == [2, 1]
assert _to_values(reverse_list(_build_list([1, 2, 3, 4]))) == [4, 3, 2, 1]
```

**Complexity Breakdown (`reverse_list`):**
- **Time:** `O(N)`, because each node is visited and rewired exactly once.
- **Auxiliary Space:** `O(1)`, because only three local pointer variables (`prev`, `curr`, `nxt`) are used.
- **Output Space:** `O(1)`, because nodes are rewired in place and no new nodes are allocated.

---

## 3. Stacks, Queues, and Deques in Python

### Intuition & Physical Analogy

A **stack** works like a spring-loaded stack of cafeteria plates: you always place new plates on top and lift the top plate off, which matches the right end of a Python `list` (`append` and `pop`). A **queue** or **deque** works like a double-ended conveyor belt where items enter and exit smoothly from either side without forcing every other item to slide down a slot. Under the hood, Python's `collections.deque` chains together small fixed-size blocks of references, so touching either the front or the back takes `O(1)` time without copying or shifting the whole collection.

### Rule of Thumb

Choose a Python `list` whenever you need LIFO stack behavior (DFS, monotonic stack, undo history, bracket matching), because its right-end `append` and `pop` are fast, cache-friendly, and require zero imports. Reach for `collections.deque` the moment you need FIFO queue behavior (BFS, task scheduling) or double-ended operations (sliding-window maximum), because `popleft()` stays `O(1)` regardless of how large the queue grows.

```python
from collections import deque


def stack_and_queue_demo() -> tuple[int, int]:
    """Show idiomatic LIFO stack (list) and FIFO queue (deque) operations."""
    # LIFO stack backed by dynamic array: both push and pop happen at the tail.
    stack: list[int] = []
    stack.append(10)
    stack.append(20)
    top = stack.pop()  # 20 (O(1) amortized/worst-case at tail)

    # FIFO queue backed by deque: enqueue at right, dequeue from left in O(1).
    queue: deque[int] = deque()
    queue.append(10)
    queue.append(20)
    front = queue.popleft()  # 10 (O(1), no shifting)

    return top, front


# Verification drill
assert stack_and_queue_demo() == (20, 10)
```

**Complexity Breakdown (`append` / `pop` / `popleft`):**
- **Time:** `O(1)` per operation (amortized for `list.append`; worst-case `O(1)` for `deque.append`, `deque.appendleft`, `deque.pop`, and `deque.popleft`). Note that random indexing `dq[i]` in the middle of a `deque` is `O(N)`, so do not use a `deque` when you need frequent indexed lookups.
- **Auxiliary Space:** `O(1)` extra working memory per operation.
- **Output Space:** `O(1)` for the popped element.

---

## 4. Binary Search with Explicit Invariants

### Intuition & Physical Analogy

Imagine looking up a word in a thick paper dictionary. You do not flip pages one by one from page 1. You open near the middle, compare the word you see against the word you want, and immediately discard the entire half where your word cannot possibly live. Standard `binary_search` answers "does this exact word exist, and where?" The `lower_bound` variant answers a slightly sharper question that shows up constantly in interviews: "what is the *very first* index where this value belongs without breaking sorted order?"

### Naive -> Bottleneck -> Optimal

- **Naive:** Scanning from index `0` to `len(nums) - 1` looking for the target or insertion point.
- **Bottleneck:** Linear scanning takes `O(N)` time and completely ignores the fact that the array is already sorted.
- **Optimal:** Halving the search space on each iteration drops the runtime to `O(log N)` while using `O(1)` extra space.

> **Why `mid = left + (right - left) // 2` in Python?** Python integers have arbitrary precision, so `(left + right) // 2` will not overflow in Python. Even so, writing `left + (right - left) // 2` is a great habit to mention out loud during interviews because it demonstrates cross-language overflow awareness for C#, Java, and C++, where adding two large 32-bit signed integers can wrap around into a negative index.

### Exact Match (`binary_search`)

```python
def binary_search(nums: list[int], target: int) -> int:
    """Return an index where nums[idx] == target in a sorted list, or -1 if absent."""
    # Guard clause: an empty list can never contain the target.
    if not nums:
        return -1

    # Closed search interval [left, right]: if target exists, it is inside [left, right].
    left, right = 0, len(nums) - 1

    while left <= right:
        # Written in overflow-safe form for cross-language interview fluency.
        mid = left + (right - left) // 2
        if nums[mid] == target:
            return mid
        if nums[mid] < target:
            # Everything at or left of mid is strictly smaller than target.
            left = mid + 1
        else:
            # Everything at or right of mid is strictly larger than target.
            right = mid - 1

    return -1
```

**Complexity Breakdown (`binary_search`):**
- **Time:** `O(log N)`, because each comparison discards half of the remaining search interval.
- **Auxiliary Space:** `O(1)`, because only `left`, `right`, and `mid` are tracked.
- **Output Space:** `O(1)` for the returned integer index.

### First Valid Position (`lower_bound`)

Use a half-open interval `[left, right)` starting at `right = len(nums)` so that when a target is larger than every element in the list, the loop naturally converges to the valid insertion index `len(nums)`. Notice the subtle difference: when `nums[mid] >= target`, we keep `mid` inside the search space (`right = mid`) because `mid` might be the *first* occurrence of `target`.

```python
def lower_bound(nums: list[int], target: int) -> int:
    """Return the first index i in sorted nums such that nums[i] >= target (or len(nums))."""
    # Half-open interval [left, right): answers live inside [left, right].
    # Starting right at len(nums) handles empty lists and targets greater than all values.
    left, right = 0, len(nums)

    while left < right:
        mid = left + (right - left) // 2
        if nums[mid] < target:
            # mid is strictly too small, so the first valid index must be after mid.
            left = mid + 1
        else:
            # mid is valid, so keep it as a candidate and search left for an earlier one.
            right = mid

    # When left == right, we have converged on the leftmost valid index.
    return left


# Verification drills: empty, single, absent, duplicates, below-min, above-max
assert binary_search([], 5) == -1
assert binary_search([7], 7) == 0
assert binary_search([7], 3) == -1
assert binary_search([1, 3, 5, 7, 9], 7) == 3
assert binary_search([1, 3, 5, 7, 9], 4) == -1

assert lower_bound([], 5) == 0
assert lower_bound([1, 2, 2, 2, 5], 2) == 1       # First duplicate occurrence
assert lower_bound([2, 2, 2, 2], 2) == 0          # All duplicates match target
assert lower_bound([2, 2, 2, 2], 1) == 0          # Target smaller than all elements
assert lower_bound([2, 2, 2, 2], 9) == 4          # Target larger than all elements
assert lower_bound([1, 3, 5, 7], 4) == 2          # Absent target insertion index
```

**Complexity Breakdown (`lower_bound`):**
- **Time:** `O(log N)`, halving the candidate interval on every iteration.
- **Auxiliary Space:** `O(1)` working variables (`left`, `right`, `mid`).
- **Output Space:** `O(1)` for the returned index.

---

## 5. Strings and Numbers in Python

### String Immutability & Building Outputs Efficiently

In Python, strings are **immutable**: once a string object is created, its characters can never be modified in place. If you think of building a sentence by writing each new word onto a fresh sheet of paper by re-copying the entire paragraph so far (`result += word`), the total copying work explodes quadratically (`O(N^2)`) across runtimes that do not optimize the buffer away. A far more reliable strategy is to collect each word on an index card inside a `list` and then tape all the cards together once at the end with `''.join(out)`, guaranteeing linear `O(N)` total work.

- **Naive:** `result = ""; for p in parts: result += p` (risks `O(N^2)` repeated allocations and copies).
- **Bottleneck:** Immutability forces conceptual reallocation of the entire growing prefix whenever the reference cannot be resized in place.
- **Optimal:** Accumulate chunks in a `list[str]` and call `''.join(out)` once after the loop.

```python
def build_words(parts: list[str]) -> str:
    """Concatenate string chunks in linear time using list accumulation and join."""
    if not parts:
        return ""

    out: list[str] = []
    for part in parts:
        # Appending a reference to the list is amortized O(1).
        out.append(part)

    # Single allocation sized to the sum of all chunk lengths.
    return "".join(out)


# Verification drills
assert build_words([]) == ""
assert build_words(["", ""]) == ""
assert build_words(["inter", "view", "-", "ready"]) == "interview-ready"
```

**Complexity Breakdown (`build_words`):**
Let `K = len(parts)` and `N` be the total number of characters across all chunks.
- **Time:** `O(K + N)` (commonly written `O(N)` when chunks are non-empty), because each reference is appended once and each character is copied into the final buffer once.
- **Auxiliary Space:** `O(K)` for the temporary `out` list of string references (which is `O(N)` in the worst case when each chunk is a single character).
- **Output Space:** `O(N)` for the returned concatenated string.

### Parsing Integers Carefully (`atoi`-Style)

String-to-integer parsing is a classic Week 02 edge-case test. Instead of trusting `int(s)` directly (which rejects trailing words like `"42px"` and allows underscores like `"1_000"`), interviewers expect you to walk through the string once with clear phases: skip leading whitespace, read at most one optional sign, accumulate digits using `ord(ch) - ord('0')`, and stop at the first non-digit character.

> **32-Bit Clamping Note for FAANG Interviews:** Python integers never overflow, so `parse_int` normally returns the exact arbitrary-precision value. However, LeetCode 8 (`String to Integer (atoi)`) and interviewers coming from C#/Java/C++ often ask you to clamp the result to the signed 32-bit range `[-2^31, 2^31 - 1]` (`[-2147483648, 2147483647]`). Ask your interviewer up front whether clamping is expected—supporting an explicit `clamp_32bit` flag keeps the contract unmistakable.

```python
INT32_MIN = -(2**31)
INT32_MAX = 2**31 - 1


def parse_int(s: str, clamp_32bit: bool = False) -> int:
    """Parse a leading base-10 integer from text, handling whitespace, sign, and non-digits."""
    if not s:
        return 0

    n = len(s)
    i = 0

    # Phase 1: skip leading whitespace.
    while i < n and s[i].isspace():
        i += 1

    # Guard: string contained only whitespace.
    if i >= n:
        return 0

    # Phase 2: read an optional single '+' or '-' sign.
    sign = 1
    if s[i] in "+-":
        sign = -1 if s[i] == "-" else 1
        i += 1

    # Phase 3: accumulate consecutive ASCII digits and stop at the first non-digit.
    value = 0
    while i < n and "0" <= s[i] <= "9":
        digit = ord(s[i]) - ord("0")
        value = value * 10 + digit

        # Optional 32-bit overflow clamp checked inside the loop (matches atoi contracts).
        if clamp_32bit:
            signed_val = sign * value
            if signed_val > INT32_MAX:
                return INT32_MAX
            if signed_val < INT32_MIN:
                return INT32_MIN
        i += 1

    return sign * value


# Verification drills: empty, whitespace-only, sign-only, trailing text, leading zeros, clamping
assert parse_int("") == 0
assert parse_int("   \t\n") == 0
assert parse_int("+") == 0
assert parse_int("-") == 0
assert parse_int("   -0042abc") == -42
assert parse_int("4193 with words") == 4193
assert parse_int("words and 987") == 0
assert parse_int("999999999999999", clamp_32bit=True) == INT32_MAX
assert parse_int("-999999999999999", clamp_32bit=True) == INT32_MIN
assert parse_int("999999999999999", clamp_32bit=False) == 999999999999999
```

**Complexity Breakdown (`parse_int`):**
Let `N = len(s)`.
- **Time:** `O(N)`, because index `i` moves strictly forward and visits each character at most once.
- **Auxiliary Space:** `O(1)` for the cursor, sign flag, and integer accumulator (with `clamp_32bit=True`, the accumulator stays bounded to 32 bits; without clamping, Python grows the big integer proportionally to the digit count).
- **Output Space:** `O(1)` when clamped to 32 bits (or `O(D)` bits where `D` is the number of digits for unbounded Python ints).

---

## Interview Talk-Track & Edge-Case Drills

When you walk an interviewer through a Week 02 Python solution, narrate *why* your container and loop choices hold up before typing:

1. **Container choice talk-track:** *"I'm using a Python `list` here because we only push and pop at the right end, which is amortized `O(1)`. If we needed FIFO removals from the front, I would switch to `collections.deque` so we avoid `O(N)` shifting on `pop(0)`."*
2. **Linked-list safety talk-track:** *"Before overwriting `curr.next`, I save `nxt = curr.next` so the rest of the list is never orphaned. That lets me reverse in place with `O(1)` auxiliary space instead of paying for a recursion stack."*
3. **Binary search & overflow talk-track:** *"My loop maintains the invariant that if the target exists, it remains inside `[left, right]`. Even though Python ints won't overflow, I write `mid = left + (right - left) // 2` so the formula stays safe in fixed-width languages like C# or Java."*
4. **String parsing talk-track:** *"I avoid `+=` concatenation in loops because Python strings are immutable; collecting into a list and calling `''.join(...)` guarantees linear output assembly. For `parse_int`, I'll clarify up front whether we should clamp to 32-bit signed bounds."*

### High-ROI Edge Cases to Verify Before Saying "Done"

| Problem Area | Edge Case to Test | Expected Behavior |
|---|---|---|
| Dynamic array / deque | Empty container or single item | No `IndexError`; guard before `pop()` / `popleft()`. |
| Linked list | `head is None` or single-node list | Return `head` unchanged; no `AttributeError` on `.next`. |
| Binary search / `lower_bound` | All-duplicate array `[2, 2, 2, 2]` | `lower_bound(..., 2)` returns `0`; `binary_search` returns any matching index. |
| Binary search / `lower_bound` | Target below min or above max | `lower_bound` returns `0` or `len(nums)`; `binary_search` returns `-1`. |
| String parsing (`parse_int`) | `""`, `"   "`, `"+"`, `"-"`, `"+-12"` | Returns `0` cleanly without crashing or misreading a second sign. |
| String parsing (`parse_int`) | Trailing non-digits like `"42px"` or `"2147483648"` | Stops at `'p'` returning `42`; clamps if 32-bit contract is requested. |

---

## Python Interview Checklist for Week 02

Before wrapping up any Week 02 mock or real interview, verify that you explicitly communicated each of these habits:

- **Explain `list` as a dynamic array of references:** Call out amortized `O(1)` tail appends, `O(1)` indexing, and why `pop(0)` shifts `O(N)` elements.
- **Reach for `collections.deque` on FIFO workloads:** Use `append` and `popleft` rather than paying hidden front-removal costs on a `list`.
- **Define a clean `ListNode` and guard pointer steps:** Always check `head is None` and save `curr.next` before rewiring links in place.
- **State your binary search invariant before coding:** Clarify whether your window is closed `[left, right]` (exact match) or half-open `[left, right)` (`lower_bound`).
- **Separate Time, Auxiliary Space, and Output Space:** Always call out whether your solution builds a new output structure (like `''.join` returning `O(N)`) or mutates in place (like iterative `reverse_list` using `O(1)` auxiliary space).
- **Respect string immutability:** Use list accumulation plus `''.join(...)` when assembling text dynamically inside a loop.

---

## Recommended Practice

Work through these problems in priority order, narrating your invariant and running edge-case assertions on every solution:

- **Must-Do Core:** Reverse a singly linked list iteratively, find the middle of a linked list with slow/fast pointers, validate balanced parentheses with a `list` stack, implement binary search and `lower_bound` (first occurrence) from scratch, and build a FIFO queue with `collections.deque`.
- **Should-Do Follow-Ups:** Reason through circular buffer wrap-around indexing, remove duplicates from a sorted array in place, and merge two sorted arrays from the back.
- **Optional Stretch:** Write a minimal bounded deque wrapper class, and cross-check your hand-written `lower_bound` against Python's `bisect.bisect_left` on randomized sorted arrays with duplicates.

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md) • [⚙️ C# Companion](Week_02_Extended_CSharp_Complete.md)
