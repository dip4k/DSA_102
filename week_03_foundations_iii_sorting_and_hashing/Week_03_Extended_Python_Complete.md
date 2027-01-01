# Week 03 Extended Python Complete Reference (Python 3.11+)

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
>
> 💡 **Instructor Note:** *This Python (3.11+) guide provides typed reference implementations, complexity trade-offs, and interview talk tracks for Week 03 sorting, heap, and hashing patterns. Use it alongside daily study as a practical code blueprint.*

---

Week 03 is where you turn sorting, heap, and hashing theory into fluent Python execution. Python gives you battle-tested built-ins such as `sorted()`, `heapq`, `dict`, and `set`, which makes production code concise and readable. In a live technical interview, however, relying on a built-in is only half the story: you also need to explain the invariant underneath it, justify why it beats the naive approach, and recognize the edge cases where its performance can degrade.

This guide walks through elementary sorting, divide-and-conquer merge sort and quicksort, TimSort, binary heaps with `heapq`, hash-table behavior in `dict` and `set`, and rolling-hash substring search with Rabin-Karp. Each section follows the **Naive -> Bottleneck -> Optimal** progression so you build lasting intuition you can transfer to unseen interview problems.

---

## Pattern recognition map

When you read a problem statement, scan for the operational bottleneck first. The table below maps common signals to the right Python tool and explains the core trade-off you should state out loud.

| Signal | Python tool / pattern | Complexity & trade-off |
|---|---|---|
| Tiny or nearly sorted input | Insertion-sort reasoning | `O(N^2)` worst case, `O(N)` nearly sorted; explains hybrid sort efficiency |
| General-purpose stable sort | `sorted()`, `.sort()` | TimSort: `O(N log N)` worst case, `O(N)` nearly sorted, stable |
| Repeated minimum/maximum extraction | `heapq` | Binary min-heap with `O(log N)` push/pop and `O(1)` peek |
| Fast membership or frequency lookup | `dict` / `set` | Hash-table backbone with expected `O(1)` lookup and update |
| Repeated substring checks in text | Polynomial rolling hash | Rabin-Karp: expected `O(N + M)`, worst-case `O(N * M)` |

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Q["🎯 What is the bottleneck?"] --> C1{"Repeated min/max<br/>on dynamic data?"}
    C1 -->|Yes| H["⚡ Use heapq<br/>O(log N) push/pop"]
    C1 -->|No| C2{"Key lookup or<br/>counting matches?"}
    C2 -->|Yes| D["🗂️ Use dict / set<br/>expected O(1)"]
    C2 -->|No| C3{"Substring search<br/>with sliding window?"}
    C3 -->|Yes| R["🔍 Rolling hash<br/>expected O(N + M)"]
    C3 -->|No| S["📚 Sort with TimSort<br/>O(N log N) stable"]

    style Q fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style H fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style D fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style R fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style S fill:#e0f7fa,stroke:#00838f,color:#006064
```

---

## 1. Elementary sorts and the sorted-prefix invariant

Think of insertion sort the way you organize a hand of playing cards. You keep the cards on the left side of your hand neatly ordered, pick up the next unsorted card on the right, and slide larger cards one slot to the right until you find the exact gap where the new card belongs.

That physical picture gives you the core loop invariant: **before each outer iteration `i`, the prefix `a[0:i]` is already sorted in non-decreasing order.** When an array is already nearly sorted, the inner `while` loop stops almost immediately, so the algorithm finishes in roughly linear time `O(N)`. On a reverse-sorted array, however, every new element must shift the entire sorted prefix to the right, producing quadratic `O(N^2)` work. Because of that low overhead on small or nearly sorted runs, insertion sort survives inside real-world hybrid sorts like Python's TimSort.

```python
def insertion_sort(nums: list[int]) -> list[int]:
    # Copy the input so the caller's list is never mutated unexpectedly.
    a: list[int] = nums[:]
    for i in range(1, len(a)):
        # Invariant: a[0:i] is sorted before we place key = a[i].
        key: int = a[i]
        j: int = i - 1
        # Shift elements strictly greater than key one position to the right.
        # Using '>' instead of '>=' preserves stability for duplicate values.
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
        # Drop key into the gap opened just after the first element <= key.
        a[j + 1] = key
    return a
```

### Naive -> Bottleneck -> Optimal bridge

Insertion sort is our clean baseline, but its bottleneck is obvious as soon as `N` grows: each element can only step one position closer to its final home per shift, which costs `O(N^2)` total moves in the worst case. To break through that quadratic wall, we need an algorithm that moves elements across long distances in a single phase by splitting the problem in half. That motivates divide-and-conquer sorting with merge sort and quicksort.

---

## 2. Divide-and-conquer sorting: merge sort and quicksort

Imagine you have two already-sorted stacks of playing cards resting face-up on a table. To combine them into one sorted deck, you never need to re-examine either stack from scratch: you simply compare the two top cards, take the smaller one, and repeat until both stacks are empty. That linear-time merge is the engine behind merge sort.

Merge sort repeatedly splits the list in half until each piece has zero or one element, because a single-element list is trivially sorted. On the way back up the recursion tree, it merges pairs of sorted halves into one larger sorted list. Because there are `log N` split levels and each level touches every element once during merging, merge sort guarantees `O(N log N)` time in the best, average, and worst cases at the cost of `O(N)` auxiliary space for the merged output buffers.

```python
def merge_sort(nums: list[int]) -> list[int]:
    # Base case: an empty or single-element list is already sorted.
    if len(nums) <= 1:
        return nums[:]

    mid: int = len(nums) // 2
    # Recursively sort each half independently before combining them.
    left: list[int] = merge_sort(nums[:mid])
    right: list[int] = merge_sort(nums[mid:])

    out: list[int] = []
    i: int = 0
    j: int = 0

    while i < len(left) and j < len(right):
        # Using '<=' guarantees stability: equal keys from the left half
        # always come out before matching keys from the right half.
        if left[i] <= right[j]:
            out.append(left[i])
            i += 1
        else:
            out.append(right[j])
            j += 1

    # Append whichever half still has unconsumed sorted elements.
    out.extend(left[i:])
    out.extend(right[j:])
    return out
```

A quick trace of merging `left = [2a, 5]` and `right = [2b, 4]` makes the stability rule concrete:

| Step | `left[i]` | `right[j]` | Comparison | Appended to `out` |
|---|---|---|---|---|
| 1 | `2a` | `2b` | `2a <= 2b` (True) | `2a` (left wins tie) |
| 2 | `5` | `2b` | `5 <= 2b` (False) | `2b` |
| 3 | `5` | `4` | `5 <= 4` (False) | `4` |
| 4 | `5` | exhausted | extend remainder | `5` |

Quicksort solves the same divide-and-conquer problem from the opposite direction. Instead of doing the hard work during the merge step after recursing, it does the work up front by picking a pivot value and partitioning the array into elements `< pivot` and elements `>= pivot`. Once the pivot lands in its final sorted index, the two subranges are sorted independently. In Python interviews, you are rarely expected to hand-write a low-level in-place quicksort unless the prompt explicitly asks for partitioning (such as Kth Largest Element or Dutch National Flag). Be ready to explain the trade-off clearly: quicksort is typically in-place with `O(log N)` average stack space and `O(N log N)` expected time, but poor pivot choices can degrade it to `O(N^2)` worst-case time, and standard partitioning is not stable.

---

## 3. Built-in sorting in Python (TimSort)

In real production code and most algorithmic interviews where sorting is just a preprocessing step, you should reach for `sorted()` or `list.sort()`. Python implements both using **TimSort**, a hybrid algorithm that detects naturally ordered runs in the data, extends short runs with insertion sort, and combines runs with merge sort.

```python
items: list[tuple[int, str]] = [(2, "b"), (1, "a"), (2, "a")]

# Sort primarily by the integer key and secondarily by the string key.
# Because TimSort is stable, ties on the full key keep their original order.
items.sort(key=lambda item: (item[0], item[1]))
```

When an interviewer asks why you chose `sorted()`, give a concise three-part answer: TimSort is **stable** (equal keys preserve their input order), runs in **`O(N log N)` worst-case time** (and approaches `O(N)` on nearly sorted data), and eliminates the risk of off-by-one bugs during a preprocessing step. Still, keep merge sort and quicksort sharp in your head for follow-up questions about auxiliary memory, stability, or custom partitioning.

### Naive -> Bottleneck -> Optimal bridge

Sorting is unbeatable when you need the entire collection ordered once. A subtle bottleneck appears, however, when items keep arriving and you repeatedly ask for the smallest or largest element. Re-sorting the whole list after every insertion costs `O(N log N)` per query, or `O(K * N log N)` across `K` updates. When you only need fast access to the extreme element rather than a completely sorted list, a binary heap is the optimal tool.

---

## 4. Heap operations and priority queues with `heapq`

Python's `heapq` module stores a binary **min-heap** directly inside a regular `list`. You can picture a heap as a loose tournament bracket: the smallest element is always guaranteed to sit at the champion slot (`heap[0]`), while the remaining elements are only partially ordered along parent-to-child paths. Maintaining that partial order after a push or pop only requires walking up or down the tree height, which gives you `O(log N)` push, `O(log N)` pop, and `O(1)` peek without ever paying to sort the whole list.

```python
import heapq

def demonstrate_min_and_max_heap(values: list[int]) -> tuple[list[int], list[int]]:
    min_heap: list[int] = []
    max_heap: list[int] = []

    for value in values:
        # Standard min-heap: smallest value always stays at index 0.
        heapq.heappush(min_heap, value)
        # Max-heap trick: negate on push so the largest original value
        # becomes the most negative number and rises to index 0.
        heapq.heappush(max_heap, -value)

    ascending: list[int] = []
    while min_heap:
        ascending.append(heapq.heappop(min_heap))

    descending: list[int] = []
    while max_heap:
        # Negate again on pop to restore the original sign—even for negative inputs.
        descending.append(-heapq.heappop(max_heap))

    return ascending, descending
```

The negation pattern for a max-heap works reliably for negative numbers as well as positive ones. For example, if your input is `[-10, -2, -5]`, negating turns them into `[10, 2, 5]`. The min-heap pops `2` first, and negating it again restores `-2`, which is indeed the largest original number. Use `heapq` whenever you see top-K smallest/largest problems, task scheduling by priority, merging K sorted streams, or shortest-path algorithms like Dijkstra and Prim later in the curriculum.

### Naive -> Bottleneck -> Optimal bridge

Heaps excel at tracking the minimum or maximum, yet they do not help when you need to look up an arbitrary key such as "have I already seen target minus `x`?" Checking a plain list linearly costs `O(N)` per lookup, turning a simple pass into `O(N^2)` work. To answer arbitrary membership and counting queries directly without scanning, we turn to hash tables via `dict` and `set`.

---

## 5. Hash tables in Python (`dict` and `set`)

Think of a hash table as a wall of numbered pigeonholes. Instead of reading the label on every slot from left to right, you pass a key through a hash function that computes the exact slot number immediately. If the slot is empty or holds your key, you are done in a single hop.

In Python, both `dict` and `set` are built on open-addressing hash tables. That design gives you **expected `O(1)`** time for lookup, insertion, and deletion under normal hashing conditions. Because multiple keys can theoretically collide into the same slot and trigger probing or table resizing, always say **"expected `O(1)`"** or **"average `O(1)`"** in interviews rather than claiming unconditional worst-case `O(1)`. Also remember that keys must be immutable and hashable (for example, `str`, `int`, or `tuple` of hashables—never a raw `list`).

```python
def count_frequencies(nums: list[int]) -> dict[int, int]:
    counts: dict[int, int] = {}
    for x in nums:
        # dict.get returns 0 when x is missing, avoiding a separate membership check.
        # Lookup and assignment are both expected O(1) for hashable keys.
        counts[x] = counts.get(x, 0) + 1
    return counts
```

### Naive -> Bottleneck -> Optimal bridge

Hash tables are great for whole keys, but what happens when you need to check whether a pattern of length `M` appears inside a long text of length `N`? The naive approach slides the pattern across every starting index and compares up to `M` characters from scratch each time, which costs `O(N * M)` comparisons. If we treat each window of `M` characters like a number and update it incrementally as it slides, we avoid re-reading overlapping characters. That is the core idea behind rolling hash and Rabin-Karp.

---

## 6. Rolling hash and Rabin-Karp substring search

Picture a sliding odometer window moving across a string of length `N`. When the window shifts one character to the right, `M - 1` characters are still inside the window—only the leftmost character leaves and one new rightmost character enters. Instead of recomputing the hash of all `M` characters from zero, you subtract the leaving character's weighted contribution, multiply by the base to shift the remaining digits left, and add the entering character. Each slide updates the window fingerprint in `O(1)` time.

```python
def rabin_karp(text: str, pattern: str) -> list[int]:
    # Guard against empty patterns or patterns longer than the search text.
    if not pattern or len(pattern) > len(text):
        return []

    base: int = 257
    mod: int = 10**9 + 7
    m: int = len(pattern)

    # Precompute base^(m - 1) % mod so we can remove the leftmost character in O(1).
    power: int = pow(base, m - 1, mod)
    pattern_hash: int = 0
    window_hash: int = 0

    for i in range(m):
        pattern_hash = (pattern_hash * base + ord(pattern[i])) % mod
        window_hash = (window_hash * base + ord(text[i])) % mod

    matches: list[int] = []
    for i in range(len(text) - m + 1):
        # Always verify exact string equality on a hash match to rule out collisions.
        if pattern_hash == window_hash and text[i : i + m] == pattern:
            matches.append(i)

        if i + m < len(text):
            # Subtract the outgoing leftmost character, shift left, and add incoming char.
            # Python's '%' always returns a value in [0, mod - 1] when mod > 0,
            # so a negative difference before '%' wraps cleanly to a non-negative hash.
            window_hash = (window_hash - ord(text[i]) * power) % mod
            window_hash = (window_hash * base + ord(text[i + m])) % mod

    return matches
```

> [!IMPORTANT]
> **Python `%` vs. C# `%` negative remainder pitfall:** In Python, when `mod` is positive, `(a - b) % mod` is always non-negative (`[0, mod - 1]`). In C# (and Java/C++), `%` is a *remainder* operator whose result keeps the sign of the dividend, so subtracting a large leading term can produce a negative hash. When porting Rabin-Karp to C#, normalize after subtraction:
> ```csharp
> windowHash = (windowHash - text[i] * power) % mod;
> if (windowHash < 0)
> {
>     windowHash += mod;
> }
> windowHash = (windowHash * baseValue + text[i + m]) % mod;
> ```

When stating complexity for Rabin-Karp in an interview, use exact phrasing: **expected `O(N + M)`** time with a well-behaved rolling hash and `O(1)` auxiliary working space (excluding the output list of match indices), and **worst-case `O(N * M)`** if frequent hash collisions force full slice verifications at every window.

---

## Interview talk track and edge-case checklist

Before you write code in a Week 03 interview, walk through this checklist aloud so the interviewer hears both your algorithmic judgment and your defensive engineering habits:

| Topic | Edge case to test or mention | Exact phrasing to use |
|---|---|---|
| Insertion sort / Merge sort | Empty list `[]`, single element `[7]`, already-sorted input, all-duplicate keys `[3, 3, 3]` | "My invariant keeps `a[0:i]` sorted; using `<=` in merge guarantees stability." |
| Built-in `sorted()` | Custom multi-field keys, preserving relative order on ties | "TimSort is stable with `O(N log N)` worst-case time and approaches `O(N)` on nearly sorted runs." |
| `heapq` | Popping from an empty heap, negative inputs when simulating a max-heap | "I negate values on both push and pop so negative numbers keep their exact reversed ordering." |
| `dict` / `set` | Unhashable keys (such as `list` instead of `tuple`), empty input map | "`dict` and `set` lookups are expected `O(1)`, not unconditional worst-case `O(1)`." |
| Rabin-Karp | Empty pattern, `len(pattern) > len(text)`, overlapping matches (e.g. `"aa"` in `"aaa"`), hash collisions | "Expected `O(N + M)` time, worst-case `O(N * M)`; I always verify exact equality on a hash match." |

---

## Recommended practice

Start with the **Must** drills to lock in the core mechanics until you can trace them from memory:

- Trace insertion sort step by step on a small array, verifying the sorted-prefix invariant after each outer pass.
- Implement merging two sorted lists in linear time and check how `<=` preserves stability on duplicate keys.
- Solve Top-K Frequent Elements using both a heap (`heapq`) and a frequency map (`dict`).
- Solve Valid Anagram and Group Anagrams using hash-table counting and immutable tuple keys.
- Implement Rabin-Karp pattern search and test it on overlapping matches, empty inputs, and a deliberately small modulus to verify collision handling.

Once those feel automatic, move on to the **Should** drills to sharpen your design trade-offs: write merge sort from scratch with type hints, walk through quicksort partitioning on a whiteboard with duplicate values, and contrast min-heap vs. max-heap patterns on negative inputs. As an **Optional** stretch, benchmark a `heapq` top-K solution against a full `sorted()` call on large inputs, and practice sorting custom dataclasses with multi-field tuple keys.

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
