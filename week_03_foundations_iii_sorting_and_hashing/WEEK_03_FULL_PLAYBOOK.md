# 📚 WEEK 03: FOUNDATIONS III — SORTING, HEAPS & HASHING
> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
>
> 💡 **Instructor Note:** *This Comprehensive Playbook is your end-to-end reference for Week 03. Each day follows the FAANG interview delivery arc: clarifying contracts, starting from a naive baseline, spotting the bottleneck, building intuition, proving correctness visually, analyzing Time vs. Auxiliary vs. Output space, writing production-grade C# and Python code, and dry-running edge cases.*

---

## Elementary Sorts, Merge Sort, Quick Sort, Heaps, Hash Tables, Rolling Hash & Rabin-Karp

**Phase:** A (Foundations)

---

## 🎯 Learning Objectives

By the end of this week, you will be able to:

1. ✅ **Master Elementary Sorts** — Implement Bubble, Selection, and Insertion Sort, and explain why Insertion Sort wins on small or nearly sorted datasets.
2. ✅ **Master Divide-and-Conquer Sorts** — Derive and implement stable Merge Sort and randomized in-place Quick Sort, and explain their cache and space trade-offs.
3. ✅ **Master Binary Heaps & Priority Queues** — Map a complete binary tree into a 0-indexed array, prove why bottom-up `BuildHeap` runs in `O(N)` time, and implement Heap Sort.
4. ✅ **Build Hash Tables with Separate Chaining** — Handle negative and `int.MinValue` hash codes safely, resize at load factor `0.75`, and prove `O(1)` amortized insertion.
5. ✅ **Build Hash Tables with Open Addressing** — Implement Linear Probing, Quadratic Probing, Double Hashing with guaranteed full-table coverage, and tombstone deletion.
6. ✅ **Implement Polynomial Rolling Hash (Rabin-Karp)** — Slide a string fingerprint in `O(1)` per character to achieve `O(N + M)` expected-time substring search.
7. ✅ **Communicate Like a Senior Engineer** — Articulate trade-offs, invariants, and edge-case defenses out loud under 45-minute interview pressure.

---

## 📖 WEEK 03 OVERVIEW

Week 03 introduces the three foundational primitives that power almost every large-scale software system: **sorting**, **priority queues (heaps)**, and **hashing**. Before reaching for a library call in an interview, you need to understand what happens under the hood, because interviewers routinely test your ability to choose the right primitive—or adapt its internals—when constraints change.

| Component | Real-World Application | Scale | Typical Complexity |
| :--- | :--- | :--- | :--- |
| **Sorting** | Database indexing, file systems, analytics | 1B records | `O(N log N)` time |
| **Heaps** | Task scheduling, Dijkstra's shortest path, event simulation | 1M events | `O(log N)` per push/pop |
| **Hashing** | Caches, dictionaries, deduplication, rate limiters | 1B lookups/day | `O(1)` average lookup |
| **Rolling Hash** | Substring search, plagiarism detection, DNA matching | 1T characters | `O(N + M)` expected time |

**Prerequisites:**
- **Week 1:** Big-O analysis (`O(N)` vs. `O(N log N)` vs. `O(N^2)`).
- **Week 2:** Arrays, linked lists, and basic recursion.

**What Comes Next:**
- **Week 4:** Two-pointer and sliding-window patterns that rely directly on sorted arrays and hash maps.
- **Week 5+:** Graph algorithms (Dijkstra, Prim) and dynamic programming built on heaps and memoization tables.

---

# 🔁 DAY 1: ELEMENTARY SORTS — BUBBLE, SELECTION & INSERTION

## 🎓 Context & Problem Framing

### Engineering Scenario: Sorting Nearly-Sorted Sensor Telemetry

Imagine you are maintaining a real-time IoT ingestion pipeline that receives 1,000 temperature readings per second. Because network jitter occasionally delays a packet by a few milliseconds, 95% of the readings arrive in chronological order, and only a handful of elements are slightly out of place.

If you blindly reach for a general-purpose `O(N log N)` sort, you pay the overhead of recursion or auxiliary buffer allocations on every batch. By contrast, **Insertion Sort** exploits the existing order in the data and finishes in `O(N)` time with zero extra memory. Understanding elementary sorts is not about memorizing slow algorithms—it is about knowing when their low constant factors, stability, and adaptivity make them the best base case inside production hybrid sorts like Timsort and Introsort.

### 1. Clarify Inputs, Boundaries & Contracts

Before writing a single line of sorting code in an interview, lock down the contract:
- **Input type & mutability:** Are we sorting an `int[]` / `list[int]` in-place, or must we return a new array without mutating the caller's input?
- **Value range & duplicates:** Can the array contain negative numbers, `int.MinValue` / `int.MaxValue`, or duplicate values?
- **Stability requirement:** If we sort objects by a key (e.g., `(score, name)`), must elements with equal keys keep their original relative order?
- **Size & pre-sortedness:** Is `N` small (`N <= 64`), or is the input nearly sorted (few inversions)?

### 2. First-Principles Progression: Naive -> Bottleneck -> Pattern Pivot

- **Naive Baseline (Brute-Force Comparison):** To sort an array without extra memory, you can repeatedly scan for out-of-order pairs and fix them until the array is sorted. That naturally gives `O(N^2)` comparisons in the worst case.
- **Computational Bottleneck:** In Bubble Sort and Selection Sort, you still scan the entire unsorted suffix even when the data is almost sorted (Selection Sort always performs `N * (N - 1) / 2` comparisons regardless of input order, and Bubble Sort performs many redundant swaps).
- **Pattern Pivot:** Insertion Sort flips the perspective. Instead of scanning the unsorted suffix to find the minimum, it maintains a **sorted prefix** on the left and inserts each new element into its exact slot, stopping immediately as soon as it meets a smaller or equal element. When the array is nearly sorted, the inner `while` loop terminates in `O(1)` steps!

### 3. Intuitive Hook & Mental Model

- **Bubble Sort (Adjacent Rivalry):** Imagine runners in a line where adjacent runners compare speeds and swap if the faster one is behind. After each full pass, the slowest runner has "bubbled" all the way to the back.
- **Selection Sort (Draft Pick):** Imagine scanning the entire crowd each round to pick the shortest person and placing them directly at the front of the line. You make very few swaps (`O(N)`), but you always scan everyone left.
- **Insertion Sort (Sorting Playing Cards):** Imagine holding a sorted hand of playing cards. When you draw a new card, you slide larger cards one slot to the right until you find the right gap, then drop the card in.

### 4. Visual Proof: Stability & Why It Matters

**Stability** means that if two elements have equal keys, their original relative order is preserved after sorting. For example, sorting `[(5, 'a'), (2, 'b'), (5, 'c'), (1, 'd')]` by the number gives:
- **Stable:** `[(1, 'd'), (2, 'b'), (5, 'a'), (5, 'c')]` (`'a'` stays before `'c'`)
- **Unstable:** `[(1, 'd'), (2, 'b'), (5, 'c'), (5, 'a')]` (`'c'` jumped ahead of `'a'`)

Why is Selection Sort unstable while Bubble Sort and Insertion Sort are stable?
- **Selection Sort** performs **long-distance swaps**: in `[5a, 5b, 1]`, the first pass swaps `5a` with `1`, producing `[1, 5b, 5a]`—reversing `5a` and `5b`.
- **Bubble Sort** and **Insertion Sort** only swap or shift **adjacent** elements when the left element is **strictly greater** (`>`), never when they are equal (`==`).

### 5. What to Say Out Loud (Interview Talk Track)

> *"For small arrays (`N < 64`) or nearly sorted streams, Insertion Sort is my preferred elementary sort because it is in-place (`O(1)` auxiliary space), stable, and adaptive—it runs in `O(N)` time when inversions are bounded. Unlike Selection Sort, which always does `O(N^2)` comparisons and breaks stability with long-distance swaps, Insertion Sort only shifts elements that are strictly greater than the current key."*

---

## 🔧 Mechanics: Complete Elementary Sort Implementations

### Pattern 1: Bubble Sort (`O(N^2)` Worst/Avg, `O(N)` Best, Stable)

```csharp
public void BubbleSort(int[] arr)
{
    if (arr == null || arr.Length <= 1)
        return;

    int n = arr.Length;

    for (int i = 0; i < n - 1; i++)
    {
        bool swapped = false;

        // The last i elements are already in their final sorted positions,
        // so we only scan [0 .. n - i - 2].
        for (int j = 0; j < n - i - 1; j++)
        {
            // Strict > (not >=) preserves stability for equal elements.
            if (arr[j] > arr[j + 1])
            {
                (arr[j], arr[j + 1]) = (arr[j + 1], arr[j]);
                swapped = true;
            }
        }

        // Early-exit optimization: if a full pass makes zero swaps,
        // the array is already sorted in O(N) best-case time.
        if (!swapped)
            break;
    }
}
```

```python
def bubble_sort(arr: list[int]) -> list[int]:
    """Sort an array in-place using Bubble Sort with early-exit optimization."""
    n = len(arr)
    if n <= 1:
        return arr

    for i in range(n - 1):
        swapped = False

        # Last i elements are already in their final sorted positions
        for j in range(n - i - 1):
            # Strict > (not >=) preserves stability for equal elements
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swapped = True

        # Early exit: if no swaps occurred, the array is already sorted
        if not swapped:
            break

    return arr
```

#### Step-by-Step Trace: `BubbleSort([5, 2, 8, 1, 9])`

| Pass (`i`) | Inner Step (`j`) | Pair Compared | Action | Array State |
| :--- | :--- | :--- | :--- | :--- |
| `0` | `0` | `5 > 2` | Swap `5` and `2` | `[2, 5, 8, 1, 9]` |
| `0` | `1` | `5 > 8` | No swap | `[2, 5, 8, 1, 9]` |
| `0` | `2` | `8 > 1` | Swap `8` and `1` | `[2, 5, 1, 8, 9]` |
| `0` | `3` | `8 > 9` | No swap (`9` locked) | `[2, 5, 1, 8, 9]` |
| `1` | `0` | `2 > 5` | No swap | `[2, 5, 1, 8, 9]` |
| `1` | `1` | `5 > 1` | Swap `5` and `1` | `[2, 1, 5, 8, 9]` |
| `1` | `2` | `5 > 8` | No swap (`8` locked) | `[2, 1, 5, 8, 9]` |
| `2` | `0` | `2 > 1` | Swap `2` and `1` | `[1, 2, 5, 8, 9]` |
| `3` | `0` | `1 > 2` | No swaps in pass -> early exit | `[1, 2, 5, 8, 9]` |

---

### Pattern 2: Selection Sort (`O(N^2)` All Cases, Unstable)

```csharp
public void SelectionSort(int[] arr)
{
    if (arr == null || arr.Length <= 1)
        return;

    int n = arr.Length;

    for (int i = 0; i < n - 1; i++)
    {
        // Find the minimum element in the unsorted suffix [i .. n - 1].
        int minIdx = i;
        for (int j = i + 1; j < n; j++)
        {
            if (arr[j] < arr[minIdx])
                minIdx = j;
        }

        // Guard against redundant self-swap when arr[i] is already the minimum.
        if (minIdx != i)
        {
            (arr[i], arr[minIdx]) = (arr[minIdx], arr[i]);
        }
    }
}
```

```python
def selection_sort(arr: list[int]) -> list[int]:
    """Sort an array in-place by repeatedly selecting the minimum element."""
    n = len(arr)
    if n <= 1:
        return arr

    for i in range(n - 1):
        # Find the minimum element in the unsorted suffix [i .. n - 1]
        min_idx = i
        for j in range(i + 1, n):
            if arr[j] < arr[min_idx]:
                min_idx = j

        # Swap only when needed to avoid redundant self-swaps
        if min_idx != i:
            arr[i], arr[min_idx] = arr[min_idx], arr[i]

    return arr
```

#### Step-by-Step Trace: `SelectionSort([5, 2, 8, 1, 9])`

| Outer (`i`) | Unsorted Suffix | Minimum Found | Swap Action | Array State |
| :--- | :--- | :--- | :--- | :--- |
| `0` | `[5, 2, 8, 1, 9]` | `1` at index `3` | Swap indices `0` and `3` | `[1, 2, 8, 5, 9]` |
| `1` | `[2, 8, 5, 9]` | `2` at index `1` | `minIdx == i`, no swap | `[1, 2, 8, 5, 9]` |
| `2` | `[8, 5, 9]` | `5` at index `3` | Swap indices `2` and `3` | `[1, 2, 5, 8, 9]` |
| `3` | `[8, 9]` | `8` at index `3` | `minIdx == i`, no swap | `[1, 2, 5, 8, 9]` |

---

### Pattern 3: Insertion Sort (`O(N^2)` Avg/Worst, `O(N)` Best, Stable)

```csharp
public void InsertionSort(int[] arr)
{
    if (arr == null || arr.Length <= 1)
        return;

    int n = arr.Length;

    for (int i = 1; i < n; i++)
    {
        int key = arr[i];
        int j = i - 1;

        // Shift elements strictly greater than key one slot to the right.
        // Using strict > ensures equal elements stay in their original order (stability).
        while (j >= 0 && arr[j] > key)
        {
            arr[j + 1] = arr[j];
            j--;
        }

        // Drop key into the opened gap.
        arr[j + 1] = key;
    }
}
```

```python
def insertion_sort(arr: list[int]) -> list[int]:
    """Sort an array in-place by growing a sorted prefix one element at a time."""
    if len(arr) <= 1:
        return arr

    for i in range(1, len(arr)):
        key = arr[i]
        j = i - 1

        # Shift elements strictly greater than key one slot to the right (preserves stability)
        while j >= 0 and arr[j] > key:
            arr[j + 1] = arr[j]
            j -= 1

        # Place key into its sorted position
        arr[j + 1] = key

    return arr
```

#### Step-by-Step Trace: `InsertionSort([5, 2, 8, 1, 9])`

| Outer (`i`) | `key` | Shifts Performed | Final Insert Index | Array State |
| :--- | :--- | :--- | :--- | :--- |
| `1` | `2` | `5` shifts right to index `1` | `0` | `[2, 5, 8, 1, 9]` |
| `2` | `8` | None (`5 <= 8`) | `2` | `[2, 5, 8, 1, 9]` |
| `3` | `1` | `8`, `5`, `2` shift right | `0` | `[1, 2, 5, 8, 9]` |
| `4` | `9` | None (`8 <= 9`) | `4` | `[1, 2, 5, 8, 9]` |

---

## 🧪 Concrete Edge-Case Dry Runs (Day 1)

1. **Empty array `[]` or single element `[42]`:** The guard `arr.Length <= 1` returns immediately in `O(1)` time without entering any loop.
2. **Already sorted `[1, 2, 3, 4, 5]`:** Bubble Sort exits after pass `i = 0` (`swapped == false`) in `N - 1` comparisons (`O(N)`). Insertion Sort never enters the `while` loop (`O(N)`). Selection Sort still does `O(N^2)` comparisons.
3. **Reverse sorted `[5, 4, 3, 2, 1]`:** Worst case for Bubble and Insertion Sort—every pair is inverted, so both perform `N * (N - 1) / 2` comparisons and shifts/swaps (`O(N^2)`).
4. **All duplicates `[7, 7, 7, 7]`:** Strict `>` prevents any swaps or shifts. Bubble and Insertion Sort finish in `O(N)` time while preserving stability.

---

## ⚠️ Common Failure Modes: Day 1

### Failure 1: Off-by-One Bubble Loop

**❌ WRONG — Re-scans already-sorted suffix:**
```csharp
for (int j = 0; j < n - 1; j++)  // Wasteful: rechecks elements already locked at the end
```

**✅ CORRECT — Exclude the sorted suffix:**
```csharp
for (int j = 0; j < n - i - 1; j++)  // Only checks the unsorted prefix
```

### Failure 2: Insertion Sort Overwrites Instead of Shifting

**❌ WRONG — Overwrites elements with `key` inside the loop:**
```csharp
while (j >= 0 && arr[j] > key)
{
    arr[j + 1] = key;  // Destroys arr[j + 1] instead of shifting arr[j] right!
    j--;
}
```

**✅ CORRECT — Shift `arr[j]` right, then insert `key` once:**
```csharp
while (j >= 0 && arr[j] > key)
{
    arr[j + 1] = arr[j];
    j--;
}
arr[j + 1] = key;
```

### Failure 3: Redundant Self-Swap in Selection Sort

**❌ WRONG — Swaps `i` with `minIdx` unconditionally:**
```csharp
(arr[i], arr[minIdx]) = (arr[minIdx], arr[i]); // Unnecessary write when i == minIdx
```

**✅ CORRECT — Guard before swapping:**
```csharp
if (minIdx != i)
    (arr[i], arr[minIdx]) = (arr[minIdx], arr[i]);
```

---

## 📊 Day 1 Complexity Breakdown & Real-World Usage

| Sort | Time (Best) | Time (Avg) | Time (Worst) | Auxiliary Space | Output Space | Stable | Best Use Case |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Bubble Sort** | `O(N)` | `O(N^2)` | `O(N^2)` | `O(1)` | `O(1)` (in-place) | Yes | Teaching / tiny sorted checks |
| **Selection Sort** | `O(N^2)` | `O(N^2)` | `O(N^2)` | `O(1)` | `O(1)` (in-place) | No | Minimizing write/swap count |
| **Insertion Sort** | `O(N)` | `O(N^2)` | `O(N^2)` | `O(1)` | `O(1)` (in-place) | Yes | Small `N` (`< 64`), nearly sorted, hybrid base |

**Real Systems Note:** Both Python's `list.sort()` and Java's `Arrays.sort()` for objects use **Timsort**, which switches to Insertion Sort for small runs (`< 32` or `< 64` elements) because Insertion Sort has tiny constant factors, is cache-friendly on contiguous arrays, and preserves stability.

---

## 🎯 Key Takeaways & Day 1 Quiz

1. **Insertion Sort is adaptive:** It runs in `O(N)` when the array is nearly sorted because the inner shift loop stops immediately.
2. **Stability comes from strict `>`:** Never swap or shift equal elements.
3. **All three elementary sorts are in-place:** They require `O(1)` auxiliary space.

**Quick Check:**
- **Q1:** Insertion Sort's best-case time complexity is: **C) `O(N)`** (when the array is already sorted).
- **Q2:** Which elementary sort is NOT stable? **C) Selection Sort** (long-distance swaps can reorder equal keys).
- **Q3:** Bubble Sort's `swapped` flag optimization works because: **B) zero swaps in a full pass proves the array is already sorted**.

---

# ✂️ DAY 2: MERGE SORT & QUICK SORT

## 🎓 Context & Problem Framing

### Engineering Scenario: Sorting 1 Billion Database Records

Suppose a distributed analytics engine needs to sort 1 billion records (`~1 KB` each) during a `JOIN` or `ORDER BY` query. An `O(N^2)` elementary sort would require roughly `10^18` operations—taking years on a single core. Switching to an `O(N log N)` divide-and-conquer algorithm drops the work to roughly `3 * 10^10` operations, completing in seconds.

### 1. Clarify Inputs, Boundaries & Contracts

- **Input size & recursion depth:** Can `N` reach `10^6` or `10^7`? If so, `O(N)` worst-case recursion depth in deterministic Quick Sort will cause a `StackOverflowException` / `RecursionError`.
- **Stability requirement:** Do we need equal keys to stay in original order? (Yes -> Merge Sort; No -> Quick Sort).
- **Memory budget:** Can we afford `O(N)` auxiliary buffer space (Merge Sort), or must we sort in-place with `O(log N)` stack space (Quick Sort)?
- **Duplicate density:** Does the input contain many identical elements? (All-equal arrays trigger `O(N^2)` in naive Lomuto Quick Sort unless randomized or 3-way partitioned).

### 2. First-Principles Progression: Naive -> Bottleneck -> Pattern Pivot

- **Naive Baseline:** Elementary sorts compare elements one step at a time, taking `O(N^2)` work.
- **Computational Bottleneck:** In an `O(N^2)` sort, each element moves by at most one position per comparison, or we re-scan the entire remaining array for every single position.
- **Pattern Pivot (Divide & Conquer):** If we split the problem in half at every step, the recursion tree has only `log2(N)` levels!
  - **Merge Sort** splits blindly in the middle (`O(1)` split) and does the real work on the way back up by merging two already-sorted halves in `O(N)` time.
  - **Quick Sort** does the real work on the way down: it picks a pivot, partitions smaller elements to the left and larger elements to the right in `O(N)` time, and recurses on both sides.

### 3. Intuitive Hook & Visual Proof (Mermaid Recursion Trees)

Think of **Merge Sort** as two clerks sorting stacks of papers: each clerk sorts their half independently, and then you zip the two sorted stacks together by always taking the smaller top sheet. Think of **Quick Sort** as a librarian picking a random book title ("M") and tossing everything earlier to the left table and everything later to the right table—after that single pass, "M" is in its final resting spot forever.

#### Merge Sort Recursion Tree (`[5, 2, 8, 1]`)

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Root["📦 Split: [5, 2, 8, 1]"] --> L["✂️ Left: [5, 2]"]
    Root --> R["✂️ Right: [8, 1]"]
    L --> LL["[5]"]
    L --> LR["[2]"]
    R --> RL["[8]"]
    R --> RR["[1]"]
    LL --> ML["✅ Merge: [2, 5]"]
    LR --> ML
    RL --> MR["✅ Merge: [1, 8]"]
    RR --> MR
    ML --> Final["🎯 Final: [1, 2, 5, 8]"]
    MR --> Final

    style Root fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style ML fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style MR fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Final fill:#fff3e0,stroke:#ef6c00,color:#e65100
```

#### Quick Sort Partition Tree (`[5, 2, 8, 1, 3]`, Lomuto pivot = last element)

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    QRoot["📦 [5, 2, 8, 1, 3] (pivot 3)"] --> QLeft["⬅️ Left: [2, 1] (pivot 1)"]
    QRoot --> QMid["🎯 Pivot Locked: [3]"]
    QRoot --> QRight["➡️ Right: [5, 8] (pivot 8)"]
    QLeft --> QLL["[ ]"]
    QLeft --> QLR["✅ [2]"]
    QRight --> QRL["✅ [5]"]
    QRight --> QRR["[ ]"]

    style QRoot fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style QMid fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style QLeft fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style QRight fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
```

### 4. What to Say Out Loud (Interview Talk Track)

> *"When I need guaranteed `O(N log N)` worst-case time and stability, I choose Merge Sort, trading `O(N)` auxiliary buffer space for predictability. When I want in-place sorting with superior CPU cache locality and `O(N log N)` expected time, I choose Randomized Quick Sort—picking a random pivot prevents an adversary from feeding a sorted array that would degrade the recursion tree to `O(N^2)`."*

---

## 🔧 Mechanics: Complete Merge Sort & Quick Sort Implementations

### Pattern 1: Merge Sort (`O(N log N)` Worst Case, `O(N)` Auxiliary Space, Stable)

```csharp
using System;

public class MergeSortSolution
{
    public void MergeSort(int[] arr, int left, int right)
    {
        if (arr == null || left >= right)
            return;

        // Avoid integer overflow when left + right exceeds int.MaxValue.
        int mid = left + (right - left) / 2;

        // Recursively sort both halves, then merge them in linear time.
        MergeSort(arr, left, mid);
        MergeSort(arr, mid + 1, right);
        Merge(arr, left, mid, right);
    }

    private void Merge(int[] arr, int left, int mid, int right)
    {
        int[] temp = new int[right - left + 1];
        int i = left;
        int j = mid + 1;
        int k = 0;

        while (i <= mid && j <= right)
        {
            // Use <= (not <) so equal elements from the left half come first,
            // preserving stability.
            if (arr[i] <= arr[j])
                temp[k++] = arr[i++];
            else
                temp[k++] = arr[j++];
        }

        // Drain any leftover elements from either half.
        while (i <= mid)
            temp[k++] = arr[i++];

        while (j <= right)
            temp[k++] = arr[j++];

        Array.Copy(temp, 0, arr, left, temp.Length);
    }
}
```

```python
def merge_sort(arr: list[int], left: int = 0, right: int | None = None) -> list[int]:
    """Sort arr[left..right] in-place using stable Merge Sort."""
    if len(arr) <= 1:
        return arr

    if right is None:
        right = len(arr) - 1

    if left < right:
        # Use left + (right - left) // 2 to match overflow-safe midpoint math
        mid = left + (right - left) // 2
        merge_sort(arr, left, mid)
        merge_sort(arr, mid + 1, right)
        _merge(arr, left, mid, right)

    return arr


def _merge(arr: list[int], left: int, mid: int, right: int) -> None:
    """Merge two sorted subarrays arr[left..mid] and arr[mid+1..right]."""
    temp: list[int] = []
    i, j = left, mid + 1

    while i <= mid and j <= right:
        # Use <= to preserve relative order of equal elements (stability)
        if arr[i] <= arr[j]:
            temp.append(arr[i])
            i += 1
        else:
            temp.append(arr[j])
            j += 1

    # Copy any remaining elements from either half
    while i <= mid:
        temp.append(arr[i])
        i += 1
    while j <= right:
        temp.append(arr[j])
        j += 1

    arr[left : right + 1] = temp
```

#### Step-by-Step Trace: `MergeSort([5, 2, 8, 1])`

| Step | Call | Action | Subarray Result |
| :--- | :--- | :--- | :--- |
| `1` | `MergeSort(0, 3)` | `mid = 1`, split into `[0..1]` and `[2..3]` | `[5, 2]` and `[8, 1]` |
| `2` | `MergeSort(0, 1)` | `mid = 0`, base cases `[0..0]` and `[1..1]`, then `Merge(0, 0, 1)` | `[2, 5]` |
| `3` | `MergeSort(2, 3)` | `mid = 2`, base cases `[2..2]` and `[3..3]`, then `Merge(2, 2, 3)` | `[1, 8]` |
| `4` | `Merge(0, 1, 3)` | Compare `2` vs `1` -> `1`, `2` vs `8` -> `2`, `5` vs `8` -> `5`, drain `8` | `[1, 2, 5, 8]` |

---

### Pattern 2: Quick Sort (`O(N log N)` Expected, `O(log N)` Auxiliary Stack, Unstable)

```csharp
public class QuickSortSolution
{
    public void QuickSort(int[] arr, int left, int right)
    {
        if (arr == null || left >= right)
            return;

        int pi = Partition(arr, left, right);
        QuickSort(arr, left, pi - 1);
        QuickSort(arr, pi + 1, right);
    }

    private int Partition(int[] arr, int left, int right)
    {
        int pivot = arr[right];
        // i tracks the right boundary of elements strictly less than pivot.
        int i = left - 1;

        for (int j = left; j < right; j++)
        {
            if (arr[j] < pivot)
            {
                i++;
                (arr[i], arr[j]) = (arr[j], arr[i]);
            }
        }

        // Place pivot immediately after the smaller-elements region.
        (arr[i + 1], arr[right]) = (arr[right], arr[i + 1]);
        return i + 1;
    }
}
```

```python
def quick_sort(arr: list[int], left: int = 0, right: int | None = None) -> list[int]:
    """Sort arr[left..right] in-place using Lomuto partition Quick Sort."""
    if len(arr) <= 1:
        return arr

    if right is None:
        right = len(arr) - 1

    if left < right:
        pi = _partition(arr, left, right)
        quick_sort(arr, left, pi - 1)
        quick_sort(arr, pi + 1, right)

    return arr


def _partition(arr: list[int], left: int, right: int) -> int:
    """Partition arr[left..right] around pivot arr[right] and return pivot index."""
    pivot = arr[right]
    i = left - 1

    for j in range(left, right):
        if arr[j] < pivot:
            i += 1
            arr[i], arr[j] = arr[j], arr[i]

    # Place pivot immediately after the smaller-elements region
    arr[i + 1], arr[right] = arr[right], arr[i + 1]
    return i + 1
```

#### Step-by-Step Trace: `Partition([5, 2, 8, 1, 3], 0, 4)` (`pivot = 3`)

| `j` | `arr[j]` | Condition `arr[j] < 3` | `i` After | Action | Array State |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `0` | `5` | False | `-1` | No swap | `[5, 2, 8, 1, 3]` |
| `1` | `2` | True | `0` | Swap `arr[0]` and `arr[1]` | `[2, 5, 8, 1, 3]` |
| `2` | `8` | False | `0` | No swap | `[2, 5, 8, 1, 3]` |
| `3` | `1` | True | `1` | Swap `arr[1]` and `arr[3]` | `[2, 1, 8, 5, 3]` |
| End | — | Place pivot | `1` | Swap `arr[2]` and `arr[4]` | `[2, 1, 3, 5, 8]` (returns `2`) |

---

### Pattern 3: Randomized Quick Sort (Preventing Adversarial `O(N^2)`)

```csharp
using System;

public class RandomizedQuickSortSolution
{
    private static readonly Random Rng = new();

    public void QuickSortRandomized(int[] arr, int left, int right)
    {
        if (arr == null || left >= right)
            return;

        int pi = RandomPartition(arr, left, right);
        QuickSortRandomized(arr, left, pi - 1);
        QuickSortRandomized(arr, pi + 1, right);
    }

    private int RandomPartition(int[] arr, int left, int right)
    {
        // Pick a uniform random pivot in [left .. right] and swap it to arr[right]
        // so deterministic sorted/reverse-sorted inputs cannot force O(N^2) splits.
        int randomIdx = left + Rng.Next(right - left + 1);
        (arr[randomIdx], arr[right]) = (arr[right], arr[randomIdx]);
        return Partition(arr, left, right);
    }

    private int Partition(int[] arr, int left, int right)
    {
        int pivot = arr[right];
        int i = left - 1;
        for (int j = left; j < right; j++)
        {
            if (arr[j] < pivot)
            {
                i++;
                (arr[i], arr[j]) = (arr[j], arr[i]);
            }
        }
        (arr[i + 1], arr[right]) = (arr[right], arr[i + 1]);
        return i + 1;
    }
}
```

```python
import random


def quick_sort_randomized(
    arr: list[int], left: int = 0, right: int | None = None
) -> list[int]:
    """Sort arr[left..right] using randomized pivot selection to avoid O(N^2) traps."""
    if len(arr) <= 1:
        return arr

    if right is None:
        right = len(arr) - 1

    if left < right:
        pi = _random_partition(arr, left, right)
        quick_sort_randomized(arr, left, pi - 1)
        quick_sort_randomized(arr, pi + 1, right)

    return arr


def _random_partition(arr: list[int], left: int, right: int) -> int:
    """Choose a random pivot in [left..right], move it to right, and partition."""
    random_idx = random.randint(left, right)
    arr[random_idx], arr[right] = arr[right], arr[random_idx]
    return _partition(arr, left, right)
```

---

## 🧪 Concrete Edge-Case Dry Runs (Day 2)

1. **Empty `[]` or single element `[1]`:** `left >= right` triggers immediately; zero recursive calls or allocations occur.
2. **Already sorted `[1, 2, 3, 4, 5]`:** Deterministic Lomuto Quick Sort always picks the largest element as pivot, creating `N - 1` unbalanced partitions (`O(N^2)` time, `O(N)` stack). Randomized Quick Sort avoids this with high probability (`O(N log N)`).
3. **All duplicates `[5, 5, 5, 5]`:** Merge Sort stays `O(N log N)` and preserves original order via `<=`. Naive Lomuto Quick Sort puts every element on the right side (`< pivot` is always false), degrading to `O(N^2)`—mention 3-way Dutch National Flag partitioning (`<`, `==`, `>`) if the interviewer asks about heavy duplicates.
4. **Large indices (`left = 1_500_000_000`, `right = 2_000_000_000`):** `(left + right) / 2` overflows signed 32-bit `int` in C#; `left + (right - left) / 2` stays safe.

---

## ⚠️ Common Failure Modes: Day 2

### Failure 1: Breaking Merge Sort Stability

**❌ WRONG — Using `<` instead of `<=`:**
```csharp
if (arr[i] < arr[j])  // When equal, takes from the right half first—breaking stability!
    temp[k++] = arr[i++];
```

**✅ CORRECT — Use `<=`:**
```csharp
if (arr[i] <= arr[j])  // Equal elements from the left half always go first
    temp[k++] = arr[i++];
```

### Failure 2: Forgetting Remaining Elements in Merge

**❌ WRONG — Stopping after the main `while` loop:**
```csharp
while (i <= mid && j <= right) { /* merge */ }
// Missing loops to drain remaining elements from left or right!
```

**✅ CORRECT — Always drain both halves:**
```csharp
while (i <= mid) temp[k++] = arr[i++];
while (j <= right) temp[k++] = arr[j++];
```

### Failure 3: Off-by-One Pivot Placement in Quick Sort

**❌ WRONG — Returning `i` instead of `i + 1`:**
```csharp
(arr[i + 1], arr[right]) = (arr[right], arr[i + 1]);
return i;  // Wrong! The pivot was placed at i + 1, not i.
```

**✅ CORRECT — Return `i + 1`:**
```csharp
(arr[i + 1], arr[right]) = (arr[right], arr[i + 1]);
return i + 1;
```

---

## 📊 Day 2 Complexity Breakdown & Comparison

| Metric | Merge Sort | Quick Sort (Randomized) |
| :--- | :--- | :--- |
| **Time (Best)** | `O(N log N)` | `O(N log N)` |
| **Time (Average)** | `O(N log N)` | `O(N log N)` |
| **Time (Worst)** | `O(N log N)` | `O(N^2)` (negligible with random pivot) |
| **Auxiliary Space** | `O(N)` (temp buffer) + `O(log N)` stack | `O(log N)` expected stack (`O(N)` worst stack) |
| **Output Space** | `O(1)` (in-place write-back) | `O(1)` (in-place) |
| **Stable** | Yes | No |
| **Cache Locality** | Moderate (temp copy) | High (sequential in-place partition) |

---

## 🎯 Key Takeaways & Day 2 Quiz

1. **Merge Sort guarantees `O(N log N)`** and stability at the cost of `O(N)` auxiliary space.
2. **Quick Sort is cache-friendly and in-place**, with `O(N log N)` expected time when randomized.
3. **Always guard midpoint calculation** with `left + (right - left) / 2`.

**Quick Check:**
- **Q1:** Merge Sort is stable because of: **C) Using `<=` in the merge comparison**.
- **Q2:** Deterministic Quick Sort hits `O(N^2)` when: **B) The pivot is consistently the smallest or largest element**.
- **Q3:** Randomized Quick Sort prevents `O(N^2)` on sorted inputs by: **B) Selecting a random pivot each partition**.

---

# 🏔️ DAY 3: HEAPS, HEAPIFY & HEAP SORT

## 🎓 Context & Problem Framing

### Engineering Scenario: Cloud Job Scheduler with Dynamic Priorities

Imagine a cloud task scheduler managing 1 million queued jobs, where new jobs arrive continuously and the worker pool must always pick the highest-priority job next. If you keep the queue unsorted, finding the next job takes `O(N)` time. If you keep a fully sorted array, inserting a new job takes `O(N)` shifts. A **Binary Heap** gives you the sweet spot: `O(1)` peek at the top priority, `O(log N)` insertion, and `O(log N)` extraction.

### 1. Clarify Inputs, Boundaries & Contracts

- **Min-Heap vs. Max-Heap:** Are we extracting the smallest value (e.g., shortest distance in Dijkstra, earliest timestamp) or the largest value (e.g., highest priority)?
- **Empty heap behavior:** What should `Peek()` / `ExtractMin()` do when empty? (Throw `InvalidOperationException` in C# / `IndexError` in Python).
- **Duplicate priorities:** Are duplicate keys allowed, and do ties matter? (Standard binary heaps allow duplicates, though they do not preserve FIFO tie-breaking unless you include a sequence number).
- **In-place vs. container:** Are we building a dynamic `MinHeap` class or sorting an existing array in-place with `HeapSort`?

### 2. First-Principles Progression: Naive -> Bottleneck -> Pattern Pivot

- **Naive Baseline:** Maintain an array and scan for the minimum on every `ExtractMin` (`O(N)`), or re-sort on every `Insert` (`O(N log N)`).
- **Computational Bottleneck:** Full sorting maintains total order across all `N` elements, even though the scheduler only ever asks for the single *most* urgent element at any moment.
- **Pattern Pivot (Partial Ordering in a Complete Binary Tree):** A heap enforces just one local rule: every parent is smaller than (or equal to) its children. Because a complete binary tree of `N` nodes has height `floor(log2(N))`, restoring this local rule after an insert or extract only travels along one root-to-leaf path (`O(log N)`).

### 3. Intuitive Hook & Visual Proof (Tree-to-Array Mapping & Why `BuildHeap` is `O(N)`)

A complete binary tree has no gaps before the last level, so we can store it in a flat 0-indexed array with **zero pointer overhead**:
- **Parent of `i`:** `(i - 1) / 2`
- **Left child of `i`:** `2 * i + 1`
- **Right child of `i`:** `2 * i + 2`
- **Last non-leaf node:** `(n - 2) / 2` (because the last node is `n - 1`, and its parent is `((n - 1) - 1) / 2 = (n - 2) / 2`).

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    N0["idx 0: 1 (root)"] --> N1["idx 1: 2 (L = 2*0+1)"]
    N0 --> N2["idx 2: 7 (R = 2*0+2)"]
    N1 --> N3["idx 3: 3 (L = 2*1+1)"]
    N1 --> N4["idx 4: 5 (R = 2*1+2)"]
    N2 --> N5["idx 5: 8 (L = 2*2+1)"]

    style N0 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style N1 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style N2 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style N3 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style N4 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style N5 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

**Why is bottom-up `BuildHeap` `O(N)` instead of `O(N log N)`?**
If you insert `N` elements one by one from the top, most elements are near the bottom and can bubble up `log N` levels. When you build bottom-up from `(n - 2) / 2` down to `0` using `HeapifyDown`:
- `N / 2` nodes are leaves at height `0` -> **0 swaps**.
- `N / 4` nodes are at height `1` -> at most **1 swap** each.
- `N / 8` nodes are at height `2` -> at most **2 swaps** each.
Summing this geometric series (`N/4 * 1 + N/8 * 2 + N/16 * 3 + ...`) converges to at most `N` total swaps—meaning `BuildHeap` is strictly **`O(N)`**!

### 4. What to Say Out Loud (Interview Talk Track)

> *"Instead of maintaining a fully sorted array, I'll use a binary heap backed by a flat 0-indexed array. That gives `O(1)` peek, `O(log N)` insert and extract, and `O(N)` bottom-up heap construction because most nodes sit near the bottom of the tree and sift down at most one or two levels."*

---

## 🔧 Mechanics: Complete Heap Implementations

### Pattern 1: Min-Heap (`Insert`, `ExtractMin`, `Peek`)

```csharp
using System;
using System.Collections.Generic;

public class MinHeap
{
    private readonly List<int> heap = new();

    public int Count => heap.Count;

    public void Insert(int val)
    {
        heap.Add(val);
        BubbleUp(heap.Count - 1);
    }

    private void BubbleUp(int idx)
    {
        while (idx > 0)
        {
            int parentIdx = (idx - 1) / 2;

            if (heap[idx] < heap[parentIdx])
            {
                (heap[idx], heap[parentIdx]) = (heap[parentIdx], heap[idx]);
                idx = parentIdx;
            }
            else
            {
                break;
            }
        }
    }

    public int ExtractMin()
    {
        if (heap.Count == 0)
            throw new InvalidOperationException("Cannot extract from an empty heap.");

        int min = heap[0];

        // Move the last element to the root to preserve the complete-tree shape,
        // then sift it down until the min-heap invariant is restored.
        heap[0] = heap[heap.Count - 1];
        heap.RemoveAt(heap.Count - 1);

        if (heap.Count > 0)
            HeapifyDown(0);

        return min;
    }

    private void HeapifyDown(int idx)
    {
        while (true)
        {
            int smallest = idx;
            int left = 2 * idx + 1;
            int right = 2 * idx + 2;

            if (left < heap.Count && heap[left] < heap[smallest])
                smallest = left;

            if (right < heap.Count && heap[right] < heap[smallest])
                smallest = right;

            if (smallest != idx)
            {
                (heap[idx], heap[smallest]) = (heap[smallest], heap[idx]);
                idx = smallest;
            }
            else
            {
                break;
            }
        }
    }

    public int Peek()
    {
        if (heap.Count == 0)
            throw new InvalidOperationException("Cannot peek an empty heap.");

        return heap[0];
    }
}
```

```python
class MinHeap:
    """Array-backed binary min-heap supporting O(log N) insert and extract."""

    def __init__(self) -> None:
        self._heap: list[int] = []

    def __len__(self) -> int:
        return len(self._heap)

    def insert(self, val: int) -> None:
        """Insert a value and restore the min-heap invariant by bubbling up."""
        self._heap.append(val)
        self._bubble_up(len(self._heap) - 1)

    def _bubble_up(self, idx: int) -> None:
        while idx > 0:
            parent_idx = (idx - 1) // 2
            if self._heap[idx] < self._heap[parent_idx]:
                self._heap[idx], self._heap[parent_idx] = (
                    self._heap[parent_idx],
                    self._heap[idx],
                )
                idx = parent_idx
            else:
                break

    def extract_min(self) -> int:
        """Remove and return the smallest element, or raise IndexError if empty."""
        if not self._heap:
            raise IndexError("extract_min from empty heap")

        minimum = self._heap[0]
        last = self._heap.pop()
        if self._heap:
            self._heap[0] = last
            self._heapify_down(0)
        return minimum

    def _heapify_down(self, idx: int) -> None:
        n = len(self._heap)
        while True:
            smallest = idx
            left = 2 * idx + 1
            right = 2 * idx + 2

            if left < n and self._heap[left] < self._heap[smallest]:
                smallest = left
            if right < n and self._heap[right] < self._heap[smallest]:
                smallest = right

            if smallest != idx:
                self._heap[idx], self._heap[smallest] = (
                    self._heap[smallest],
                    self._heap[idx],
                )
                idx = smallest
            else:
                break

    def peek(self) -> int:
        """Return the smallest element without removing it."""
        if not self._heap:
            raise IndexError("peek from empty heap")
        return self._heap[0]
```

#### Step-by-Step Trace: `MinHeap` Inserting `5, 3, 7, 1`

| Step | Operation | Appended State | Bubble-Up Comparisons & Swaps | Resulting Heap |
| :--- | :--- | :--- | :--- | :--- |
| `1` | `Insert(5)` | `[5]` | Index `0` is root | `[5]` |
| `2` | `Insert(3)` | `[5, 3]` | `3 < 5` (parent `0`) -> swap | `[3, 5]` |
| `3` | `Insert(7)` | `[3, 5, 7]` | `7 >= 3` (parent `0`) -> stop | `[3, 5, 7]` |
| `4` | `Insert(1)` | `[3, 5, 7, 1]` | `1 < 5` -> `[3, 1, 7, 5]`; `1 < 3` -> `[1, 3, 7, 5]` | `[1, 3, 7, 5]` |

---

### Pattern 2: Bottom-Up Build Heap (`O(N)` Time, `O(1)` Auxiliary Space)

```csharp
public int[] BuildHeap(int[] arr)
{
    if (arr == null || arr.Length <= 1)
        return arr;

    int n = arr.Length;

    // (n - 2) / 2 is the parent of the last element (n - 1), i.e., the last non-leaf node.
    // Leaves at indices > (n - 2) / 2 have no children and are already valid 1-node heaps.
    for (int i = (n - 2) / 2; i >= 0; i--)
    {
        HeapifyDown(arr, i, n);
    }

    return arr;
}

private void HeapifyDown(int[] arr, int idx, int size)
{
    while (true)
    {
        int smallest = idx;
        int left = 2 * idx + 1;
        int right = 2 * idx + 2;

        if (left < size && arr[left] < arr[smallest])
            smallest = left;

        if (right < size && arr[right] < arr[smallest])
            smallest = right;

        if (smallest != idx)
        {
            (arr[idx], arr[smallest]) = (arr[smallest], arr[idx]);
            idx = smallest;
        }
        else
        {
            break;
        }
    }
}
```

```python
def build_heap(arr: list[int]) -> list[int]:
    """Convert an arbitrary array into a min-heap in-place in O(N) time."""
    n = len(arr)
    if n <= 1:
        return arr

    # Start from the last non-leaf node (parent of n - 1) because leaves are already valid heaps
    for i in range((n - 2) // 2, -1, -1):
        _heapify_down_min(arr, i, n)
    return arr


def _heapify_down_min(arr: list[int], idx: int, size: int) -> None:
    while True:
        smallest = idx
        left = 2 * idx + 1
        right = 2 * idx + 2

        if left < size and arr[left] < arr[smallest]:
            smallest = left
        if right < size and arr[right] < arr[smallest]:
            smallest = right

        if smallest != idx:
            arr[idx], arr[smallest] = arr[smallest], arr[idx]
            idx = smallest
        else:
            break
```

#### Step-by-Step Trace: `BuildHeap([5, 3, 8, 1, 2, 7])` (`n = 6`, start at `(6 - 2) / 2 = 2`)

| Index (`i`) | Node Value | Children Checked | Swaps Performed | Array State |
| :--- | :--- | :--- | :--- | :--- |
| `2` | `8` | `left=5` (`7`), `right` OOB | Swap `8` and `7` | `[5, 3, 7, 1, 2, 8]` |
| `1` | `3` | `left=3` (`1`), `right=4` (`2`) | Swap `3` and `1` | `[5, 1, 7, 3, 2, 8]` |
| `0` | `5` | `left=1` (`1`), `right=2` (`7`) -> then `3` vs `2` | Swap `5` and `1`, then `5` and `2` | `[1, 2, 7, 3, 5, 8]` |

---

### Pattern 3: Heap Sort (`O(N log N)` Time, `O(1)` Auxiliary Space)

```csharp
public void HeapSort(int[] arr)
{
    if (arr == null || arr.Length <= 1)
        return;

    int n = arr.Length;

    // Build a max-heap so the largest element sits at index 0 and can be
    // placed directly at the end of the array for ascending order.
    for (int i = (n - 2) / 2; i >= 0; i--)
    {
        HeapifyDownMax(arr, i, n);
    }

    // Repeatedly swap the max root with the last element of the active heap,
    // shrink the heap boundary to i, and restore the max-heap invariant.
    for (int i = n - 1; i >= 1; i--)
    {
        (arr[0], arr[i]) = (arr[i], arr[0]);
        HeapifyDownMax(arr, 0, i);
    }
}

private void HeapifyDownMax(int[] arr, int idx, int size)
{
    while (true)
    {
        int largest = idx;
        int left = 2 * idx + 1;
        int right = 2 * idx + 2;

        if (left < size && arr[left] > arr[largest])
            largest = left;

        if (right < size && arr[right] > arr[largest])
            largest = right;

        if (largest != idx)
        {
            (arr[idx], arr[largest]) = (arr[largest], arr[idx]);
            idx = largest;
        }
        else
        {
            break;
        }
    }
}
```

```python
def heap_sort(arr: list[int]) -> list[int]:
    """Sort an array in ascending order in-place using a max-heap."""
    n = len(arr)
    if n <= 1:
        return arr

    # Phase 1: Build max-heap in O(N)
    for i in range((n - 2) // 2, -1, -1):
        _heapify_down_max(arr, i, n)

    # Phase 2: Repeatedly move max root to the end and shrink heap boundary
    for i in range(n - 1, 0, -1):
        arr[0], arr[i] = arr[i], arr[0]
        _heapify_down_max(arr, 0, i)

    return arr


def _heapify_down_max(arr: list[int], idx: int, size: int) -> None:
    while True:
        largest = idx
        left = 2 * idx + 1
        right = 2 * idx + 2

        if left < size and arr[left] > arr[largest]:
            largest = left
        if right < size and arr[right] > arr[largest]:
            largest = right

        if largest != idx:
            arr[idx], arr[largest] = arr[largest], arr[idx]
            idx = largest
        else:
            break
```

#### Step-by-Step Trace: `HeapSort([5, 3, 8, 1, 2])`

| Phase / Step | Action | Active Heap | Sorted Suffix |
| :--- | :--- | :--- | :--- |
| Build Max-Heap | Bottom-up from `i = 1` to `0` | `[8, 3, 5, 1, 2]` | `[]` |
| `i = 4` | Swap `8` and `2`, sift down `[0..3]` | `[5, 3, 2, 1]` | `[8]` |
| `i = 3` | Swap `5` and `1`, sift down `[0..2]` | `[3, 1, 2]` | `[5, 8]` |
| `i = 2` | Swap `3` and `2`, sift down `[0..1]` | `[2, 1]` | `[3, 5, 8]` |
| `i = 1` | Swap `2` and `1`, sift down `[0..0]` | `[1]` | `[2, 3, 5, 8]` |

---

### Pattern 4: Generic Priority Queue

```csharp
using System;
using System.Collections.Generic;

public class PriorityQueue<T> where T : IComparable<T>
{
    private readonly List<T> heap = new();

    public int Count => heap.Count;

    public void Enqueue(T item)
    {
        heap.Add(item);
        int idx = heap.Count - 1;

        while (idx > 0)
        {
            int parentIdx = (idx - 1) / 2;
            if (heap[idx].CompareTo(heap[parentIdx]) < 0)
            {
                (heap[idx], heap[parentIdx]) = (heap[parentIdx], heap[idx]);
                idx = parentIdx;
            }
            else
            {
                break;
            }
        }
    }

    public T Dequeue()
    {
        if (heap.Count == 0)
            throw new InvalidOperationException("Cannot dequeue from an empty PriorityQueue.");

        T min = heap[0];
        heap[0] = heap[heap.Count - 1];
        heap.RemoveAt(heap.Count - 1);

        if (heap.Count > 0)
            HeapifyDown(0);

        return min;
    }

    public T Peek()
    {
        if (heap.Count == 0)
            throw new InvalidOperationException("Cannot peek an empty PriorityQueue.");

        return heap[0];
    }

    private void HeapifyDown(int idx)
    {
        while (true)
        {
            int smallest = idx;
            int left = 2 * idx + 1;
            int right = 2 * idx + 2;

            if (left < heap.Count && heap[left].CompareTo(heap[smallest]) < 0)
                smallest = left;
            if (right < heap.Count && heap[right].CompareTo(heap[smallest]) < 0)
                smallest = right;

            if (smallest != idx)
            {
                (heap[idx], heap[smallest]) = (heap[smallest], heap[idx]);
                idx = smallest;
            }
            else
            {
                break;
            }
        }
    }
}
```

```python
from typing import Generic, TypeVar

T = TypeVar("T")


class PriorityQueue(Generic[T]):
    """Generic min-priority queue backed by a binary heap (or use heapq in stdlib)."""

    def __init__(self) -> None:
        self._heap: list[T] = []

    def __len__(self) -> int:
        return len(self._heap)

    def enqueue(self, item: T) -> None:
        """Add an item and restore heap order."""
        self._heap.append(item)
        idx = len(self._heap) - 1
        while idx > 0:
            parent_idx = (idx - 1) // 2
            if self._heap[idx] < self._heap[parent_idx]:  # type: ignore[operator]
                self._heap[idx], self._heap[parent_idx] = (
                    self._heap[parent_idx],
                    self._heap[idx],
                )
                idx = parent_idx
            else:
                break

    def dequeue(self) -> T:
        """Remove and return the highest-priority (minimum) item."""
        if not self._heap:
            raise IndexError("dequeue from empty PriorityQueue")
        minimum = self._heap[0]
        last = self._heap.pop()
        if self._heap:
            self._heap[0] = last
            self._heapify_down(0)
        return minimum

    def peek(self) -> T:
        """Return the highest-priority item without removing it."""
        if not self._heap:
            raise IndexError("peek from empty PriorityQueue")
        return self._heap[0]

    def _heapify_down(self, idx: int) -> None:
        n = len(self._heap)
        while True:
            smallest = idx
            left = 2 * idx + 1
            right = 2 * idx + 2
            if left < n and self._heap[left] < self._heap[smallest]:  # type: ignore[operator]
                smallest = left
            if right < n and self._heap[right] < self._heap[smallest]:  # type: ignore[operator]
                smallest = right
            if smallest != idx:
                self._heap[idx], self._heap[smallest] = (
                    self._heap[smallest],
                    self._heap[idx],
                )
                idx = smallest
            else:
                break
```

---

## 🧪 Concrete Edge-Case Dry Runs (Day 3)

1. **Empty heap `Peek()` / `ExtractMin()` / `Dequeue()`:** Throws `InvalidOperationException` (C#) or `IndexError` (Python) immediately instead of crashing with an out-of-bounds index error.
2. **Single element `[42]`:** `ExtractMin()` saves `42`, pops the list to empty, skips `HeapifyDown` because `heap.Count == 0`, and returns `42`.
3. **All duplicates `[5, 5, 5, 5]`:** `HeapifyDown` checks strict `<` (or `>`), so `smallest == idx` and no unnecessary swaps occur.
4. **Already sorted `[1, 2, 3, 4]` in `BuildHeap`:** Every parent is already smaller than its children, so each `HeapifyDown` terminates on the first check in `O(1)`.

---

## ⚠️ Common Failure Modes: Day 3

### Failure 1: 1-Indexed Formulas on a 0-Indexed Array

**❌ WRONG:**
```csharp
int parentIdx = i / 2;  // Wrong for 0-indexed arrays!
int left = 2 * i;
```

**✅ CORRECT:**
```csharp
int parentIdx = (i - 1) / 2;
int left = 2 * i + 1;
int right = 2 * i + 2;
```

### Failure 2: Forgetting to Shrink the Heap Size During `HeapSort`

**❌ WRONG:**
```csharp
for (int i = n - 1; i >= 1; i--)
{
    (arr[0], arr[i]) = (arr[i], arr[0]);
    HeapifyDownMax(arr, 0, n);  // Bug: pulls already-sorted elements back into the heap!
}
```

**✅ CORRECT:**
```csharp
for (int i = n - 1; i >= 1; i--)
{
    (arr[0], arr[i]) = (arr[i], arr[0]);
    HeapifyDownMax(arr, 0, i);  // Use active heap size i, not n
}
```

---

## 📊 Day 3 Complexity Breakdown

| Operation | Time | Auxiliary Space | Output Space | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `Insert` / `Enqueue` | `O(log N)` | `O(1)` | `O(1)` | Bubble up along one root-to-leaf path |
| `ExtractMin` / `Dequeue` | `O(log N)` | `O(1)` | `O(1)` | Sift down along one root-to-leaf path |
| `Peek` | `O(1)` | `O(1)` | `O(1)` | Direct read of `heap[0]` |
| `BuildHeap` | `O(N)` | `O(1)` | `O(1)` | Bottom-up from `(n - 2) / 2` |
| `HeapSort` | `O(N log N)` | `O(1)` | `O(1)` | In-place, not stable |

---

## 🎯 Key Takeaways & Day 3 Quiz

1. **Complete tree in a flat array:** Zero pointer overhead using `(i - 1) / 2`, `2 * i + 1`, and `2 * i + 2`.
2. **Bottom-up `BuildHeap` is `O(N)`:** Half the nodes are leaves doing zero work.
3. **Always guard empty heaps** before `Peek()` or `ExtractMin()`/`Dequeue()`.

**Quick Check:**
- **Q1:** Parent of index `i` in a 0-indexed heap array is: **B) `(i - 1) / 2`**.
- **Q2:** `BuildHeap` starts from: **C) Index `(n - 2) / 2`**.
- **Q3:** `BuildHeap` is `O(N)` because: **B) Most nodes sit near the bottom and sift down very few levels**.

---

# 🔑 DAY 4: HASH TABLES I — SEPARATE CHAINING

## 🎓 Context & Problem Framing

### Engineering Scenario: Real-Time User Lookup at 1B Accounts

Imagine a social platform storing 1 billion user profiles where every incoming API request must resolve a `userId` in under 1 millisecond. A linear scan takes seconds; even a binary search on a sorted array takes `~30` comparisons and requires shifting elements on every insert. A **Hash Table** turns a key directly into an array slot index in `O(1)` expected time.

### 1. Clarify Inputs, Boundaries & Contracts

- **Key types & nullability:** Can keys be `null`, negative integers, or `int.MinValue`? (We must guard `null` keys and handle `int.MinValue` without `OverflowException`!).
- **Duplicate keys:** Should `Insert(key, value)` overwrite the existing value (upsert semantics) or reject duplicates?
- **Lookup miss behavior:** Should `Lookup` throw `KeyNotFoundException` / `KeyError` or return a `bool TryGetValue`?
- **Expected load & resizing:** Can the table grow dynamically, and what is our load factor threshold?

### 2. First-Principles Progression: Naive -> Bottleneck -> Pattern Pivot

- **Naive Baseline:** Store `(key, value)` pairs in an unsorted list and scan linearly on every lookup (`O(N)`).
- **Computational Bottleneck:** Searching `N` entries when we only care about one exact key wastes time proportional to total table size.
- **Pattern Pivot (Direct Addressing + Modulo + Separate Chaining):** If we map any key to an integer bucket `index = (key.GetHashCode() & 0x7FFFFFFF) % M`, we jump straight to one bucket in `O(1)`. Because two different keys can map to the same bucket (a **collision**), **Separate Chaining** stores a small linked list (chain) at each bucket. As long as we keep the **load factor** `alpha = N / M <= 0.75` by doubling `M` and rehashing, each chain has expected length `< 1`, keeping `Insert`, `Lookup`, and `Delete` at `O(1)` amortized time.

### 3. Intuitive Hook & Visual Proof (Separate Chaining vs. Open Addressing)

Think of **Separate Chaining** as an apartment mailroom where each mailbox has a hanging folder for overflow letters: if two tenants share a box number, you just drop both letters in that box's folder. Why does resizing by doubling (`M -> 2M`) still give `O(1)` **amortized** insertion? Suppose you insert `N` items and resize at powers of 2 (`16, 32, 64, ..., N`). The total number of rehash operations across all resizes is `16 + 32 + ... + N < 2N`, which averages out to less than 2 extra moves per insertion (`O(1)` amortized).

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    subgraph SC["🔗 Separate Chaining (α ≤ 0.75)"]
        B0["Bucket 0"] --> C0["(Alice, 100) → (Dave, 400)"]
        B1["Bucket 1"] --> C1["empty"]
        B2["Bucket 2"] --> C2["(Bob, 200)"]
    end

    subgraph OA["🚪 Open Addressing (α ≤ 0.50)"]
        S0["Slot 0: (Alice, 100)"]
        S1["Slot 1: (Dave, 400) ⬅️ probed"]
        S2["Slot 2: (Bob, 200)"]
    end

    style B0 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style B1 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style B2 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style S0 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style S1 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style S2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

### 4. What to Say Out Loud (Interview Talk Track)

> *"I'll use a hash table with separate chaining and a `0.75` load-factor threshold. In C#, I'll mask the hash code with `0x7FFFFFFF` before taking `% table.Length` rather than calling `Math.Abs`, because `Math.Abs(int.MinValue)` throws `OverflowException`. When `size >= table.Length * 0.75`, I'll double the bucket array and rehash every entry, giving `O(1)` amortized insertions."*

---

## 🔧 Mechanics: Complete Separate Chaining Implementation

```csharp
using System;
using System.Collections.Generic;

public class HashTable<K, V> where K : notnull
{
    private const int INITIAL_CAPACITY = 16;
    private const double LOAD_FACTOR_THRESHOLD = 0.75;

    private LinkedList<KeyValuePair<K, V>>[] table;
    private int size = 0;

    public int Count => size;

    public HashTable()
    {
        table = new LinkedList<KeyValuePair<K, V>>[INITIAL_CAPACITY];
        for (int i = 0; i < INITIAL_CAPACITY; i++)
        {
            table[i] = new LinkedList<KeyValuePair<K, V>>();
        }
    }

    private int Hash(K key, int capacity)
    {
        if (key == null)
            throw new ArgumentNullException(nameof(key));

        // Mask the sign bit with 0x7FFFFFFF instead of calling Math.Abs:
        // Math.Abs(int.MinValue) throws OverflowException in C#.
        int hashCode = key.GetHashCode() & 0x7FFFFFFF;
        return hashCode % capacity;
    }

    public void Insert(K key, V value)
    {
        if (key == null)
            throw new ArgumentNullException(nameof(key));

        if (size >= table.Length * LOAD_FACTOR_THRESHOLD)
            Resize();

        int index = Hash(key, table.Length);
        LinkedList<KeyValuePair<K, V>> chain = table[index];

        // Upsert: remove existing node with the same key before appending the new value.
        var node = chain.First;
        while (node != null)
        {
            if (EqualityComparer<K>.Default.Equals(node.Value.Key, key))
            {
                node.Value = new KeyValuePair<K, V>(key, value);
                return;
            }
            node = node.Next;
        }

        chain.AddLast(new KeyValuePair<K, V>(key, value));
        size++;
    }

    public V Lookup(K key)
    {
        int index = Hash(key, table.Length);
        foreach (var pair in table[index])
        {
            if (EqualityComparer<K>.Default.Equals(pair.Key, key))
                return pair.Value;
        }

        throw new KeyNotFoundException($"Key '{key}' was not found.");
    }

    public bool ContainsKey(K key)
    {
        int index = Hash(key, table.Length);
        foreach (var pair in table[index])
        {
            if (EqualityComparer<K>.Default.Equals(pair.Key, key))
                return true;
        }
        return false;
    }

    public void Delete(K key)
    {
        int index = Hash(key, table.Length);
        LinkedList<KeyValuePair<K, V>> chain = table[index];

        var node = chain.First;
        while (node != null)
        {
            if (EqualityComparer<K>.Default.Equals(node.Value.Key, key))
            {
                chain.Remove(node);
                size--;
                return;
            }
            node = node.Next;
        }

        throw new KeyNotFoundException($"Key '{key}' was not found.");
    }

    private void Resize()
    {
        int newCapacity = table.Length * 2;
        var newTable = new LinkedList<KeyValuePair<K, V>>[newCapacity];

        for (int i = 0; i < newCapacity; i++)
        {
            newTable[i] = new LinkedList<KeyValuePair<K, V>>();
        }

        // Rehash every entry because (hash & 0x7FFFFFFF) % newCapacity changes bucket indices.
        for (int i = 0; i < table.Length; i++)
        {
            foreach (var pair in table[i])
            {
                int newIndex = Hash(pair.Key, newCapacity);
                newTable[newIndex].AddLast(pair);
            }
        }

        table = newTable;
    }
}
```

```python
from typing import Generic, TypeVar

K = TypeVar("K")
V = TypeVar("V")


class HashTable(Generic[K, V]):
    """Hash table using separate chaining with automatic load-factor resizing."""

    INITIAL_CAPACITY = 16
    LOAD_FACTOR_THRESHOLD = 0.75

    def __init__(self) -> None:
        self._table: list[list[tuple[K, V]]] = [[] for _ in range(self.INITIAL_CAPACITY)]
        self._size = 0

    def _hash(self, key: K, capacity: int | None = None) -> int:
        if key is None:
            raise ValueError("HashTable keys cannot be None")
        cap = capacity if capacity is not None else len(self._table)
        # Python's % operator always returns a non-negative index in [0, cap - 1]
        return hash(key) % cap

    def insert(self, key: K, value: V) -> None:
        """Insert or update key-value pair, resizing if load factor exceeds threshold."""
        if self._size >= len(self._table) * self.LOAD_FACTOR_THRESHOLD:
            self._resize()

        index = self._hash(key)
        chain = self._table[index]

        for i, (existing_key, _) in enumerate(chain):
            if existing_key == key:
                chain[i] = (key, value)
                return

        chain.append((key, value))
        self._size += 1

    def lookup(self, key: K) -> V:
        """Return value for key or raise KeyError if not present."""
        index = self._hash(key)
        for existing_key, value in self._table[index]:
            if existing_key == key:
                return value
        raise KeyError(key)

    def contains_key(self, key: K) -> bool:
        """Return True if key exists in the hash table."""
        index = self._hash(key)
        return any(existing_key == key for existing_key, _ in self._table[index])

    def delete(self, key: K) -> None:
        """Remove key from the hash table or raise KeyError if not present."""
        index = self._hash(key)
        chain = self._table[index]
        for i, (existing_key, _) in enumerate(chain):
            if existing_key == key:
                chain.pop(i)
                self._size -= 1
                return
        raise KeyError(key)

    def _resize(self) -> None:
        """Double bucket capacity and rehash all existing entries."""
        new_capacity = len(self._table) * 2
        new_table: list[list[tuple[K, V]]] = [[] for _ in range(new_capacity)]

        for chain in self._table:
            for key, value in chain:
                new_index = self._hash(key, new_capacity)
                new_table[new_index].append((key, value))

        self._table = new_table

    @property
    def count(self) -> int:
        return self._size
```

#### Step-by-Step Trace: `Insert`, `Lookup`, `Delete` (Example Buckets)

| Step | Operation | Bucket (`hash % 16`) | Action | `Count` |
| :--- | :--- | :--- | :--- | :--- |
| `1` | `Insert("Alice", 100)` | `5` | Append `("Alice", 100)` to `table[5]` | `1` |
| `2` | `Insert("Bob", 200)` | `12` | Append `("Bob", 200)` to `table[12]` | `2` |
| `3` | `Insert("Alice", 150)` | `5` | Key `"Alice"` found in `table[5]` -> update in place | `2` |
| `4` | `Lookup("Alice")` | `5` | Scan `table[5]`, match `"Alice"` -> return `150` | `2` |
| `5` | `Delete("Alice")` | `5` | Remove `"Alice"` from `table[5]` | `1` |

---

## 🧪 Concrete Edge-Case Dry Runs (Day 4)

1. **`int.MinValue` hash code (`-2147483648`):** `(-2147483648 & 0x7FFFFFFF) == 0`, so `Hash` returns bucket `0` safely instead of throwing `OverflowException` from `Math.Abs`.
2. **Updating an existing key:** `Insert` updates the existing node's value in-place and returns without incrementing `size`.
3. **Deleting a missing key:** Scans the target bucket, finds no match, and throws `KeyNotFoundException` / `KeyError` without altering `size`.
4. **Resizing at threshold:** When `size == 12` on capacity `16` (`12 >= 16 * 0.75`), `Resize` allocates `32` buckets and rehashes all `12` entries before inserting the 13th.

---

## ⚠️ Common Failure Modes: Day 4

### Failure 1: `Math.Abs(hashCode % table.Length)` Overflow on `int.MinValue`

**❌ WRONG:**
```csharp
int index = Math.Abs(key.GetHashCode() % table.Length);  // Throws OverflowException if GetHashCode() == int.MinValue!
```

**✅ CORRECT:**
```csharp
int index = (key.GetHashCode() & 0x7FFFFFFF) % table.Length;  // Always in [0, table.Length - 1]
```

### Failure 2: Copying Buckets Without Rehashing on Resize

**❌ WRONG:**
```csharp
Array.Copy(table, newTable, table.Length);  // Keys stay at old % 16 indices instead of new % 32 indices!
```

**✅ CORRECT:**
```csharp
// Recompute (hash & 0x7FFFFFFF) % newCapacity for every existing pair.
```

---

## 📊 Day 4 Complexity Breakdown

| Operation | Average Time | Worst Time | Auxiliary Space | Output Space |
| :--- | :--- | :--- | :--- | :--- |
| `Insert` | `O(1)` amortized | `O(N)` | `O(1)` amortized (`O(N)` on resize) | `O(1)` |
| `Lookup` | `O(1)` | `O(N)` | `O(1)` | `O(1)` |
| `Delete` | `O(1)` | `O(N)` | `O(1)` | `O(1)` |

---

## 🎯 Key Takeaways & Day 4 Quiz

1. **Always mask the sign bit (`& 0x7FFFFFFF`)** in C# when converting a hash code to a non-negative bucket index.
2. **Load factor `alpha = N / M`** keeps chains short; resizing by `2x` amortizes to `O(1)` per insert.
3. **Rehashing is mandatory** on resize because modulo `2M` changes bucket assignments.

**Quick Check:**
- **Q1:** Load factor `alpha = N / M` represents: **B) Average chain length**.
- **Q2:** Resize is triggered in our Separate Chaining table when: **A) `alpha >= 0.75`**.
- **Q3:** Rehashing after resize is necessary because: **A) Bucket indices depend on `hash % newCapacity`**.

---

# 🚪 DAY 5: HASH TABLES II — OPEN ADDRESSING & ROLLING HASH (RABIN-KARP)

## 🎓 Context & Problem Framing

### Engineering Scenario I: Memory-Constrained Embedded Lookup Table

In a memory-constrained embedded device or high-frequency cache, allocating millions of `LinkedListNode` objects for separate chaining wastes memory on pointers and hurts CPU cache locality. **Open Addressing** stores every key-value pair directly inside a single flat array by probing alternative slots when a collision occurs.

### Engineering Scenario II: Plagiarism & DNA Substring Detection

Suppose you need to search for a pattern of length `M` inside a 1-terabyte text corpus of length `N`. Naive character-by-character comparison at every offset takes `O(N * M)` time. **Rabin-Karp Rolling Hash** computes a polynomial fingerprint for the pattern and slides a window across the text in `O(1)` per character, reducing expected search time to `O(N + M)`.

### 1. Clarify Inputs, Boundaries & Contracts

- **Open Addressing:**
  - Can keys be negative or `int.MinValue`? (Use `(key & 0x7FFFFFFF) % capacity`).
  - Must we support `Delete`? (Yes—deleting by simply clearing a slot breaks probe chains for keys inserted later, so we must use a **tombstone** marker!).
  - What load factor is safe? (`0.50`—much lower than Separate Chaining's `0.75`!).
- **Rabin-Karp:**
  - What if `pattern` is empty (`""`) or longer than `text` (`M > N`)? (Return empty matches `[]` immediately).
  - Could two different strings share the same polynomial hash modulo `10^9 + 7`? (Yes—always verify character-by-character when hashes match!).

### 2. First-Principles Progression: Why Open Addressing Needs `alpha <= 0.50` & Odd/Coprime Steps

- **Why `0.50` instead of `0.75`?** In Separate Chaining, a collision only affects one bucket. In Open Addressing, every collision spills into neighboring slots, creating **primary clustering** (long contiguous runs of occupied slots). Expected probe count grows as `1 / (1 - alpha)`: at `alpha = 0.50`, expected probes are `~2`; as `alpha -> 1.0`, probe chains explode toward `O(N)`.
- **Why Double Hashing must guarantee coprime step sizes:** If your table capacity is a power of 2 (e.g., `16, 32, 64`) and your second hash `Hash2(key)` returns an **even** number like `2, 4, 6`, then `(h1 + i * step) % 16` will only ever visit half (or a quarter) of the slots—causing an **infinite loop** when those slots are full! Ensuring `step` is always **odd** (`step | 1`) for power-of-2 tables guarantees `gcd(step, 2^k) = 1`, which mathematically guarantees visiting every single slot in the table.

### 3. Intuitive Hook & Mental Model

- **Open Addressing:** Imagine a parking lot with no overflow lot. If your assigned spot (`Hash(key)`) is taken, you drive to the next spot (`+1` linear, `+i^2` quadratic, or `+i * step` double hashing) until you find an empty space. If someone leaves a spot (`Delete`), you leave a "reserved/tombstone" cone so later cars don't stop searching too early.
- **Rolling Hash:** Imagine reading a 3-digit number `528` and sliding the window right to `281`. You don't re-read all digits from scratch: you subtract `5 * 100`, multiply the remainder `28` by `10`, and add `1` -> `281` in `O(1)`!

### 4. What to Say Out Loud (Interview Talk Track)

> *"For Open Addressing, I'll resize at a `0.50` load factor to prevent probe chains from degrading, and I'll use a three-state slot marker (`Empty`, `Occupied`, `Deleted` tombstone) so deletions never break downstream lookups. For Double Hashing on a power-of-2 table, I'll force the secondary step to be odd so it is always coprime to the capacity and visits every slot. For Rabin-Karp, I'll add `MOD` before taking `% MOD` on subtraction so the rolling hash never goes negative, and I'll always verify exact character equality on a hash match."*

---

## 🔧 Mechanics: Complete Open Addressing & Rolling Hash Implementations

### Pattern 1: Open Addressing with Linear Probing, Tombstone Deletion & Resize

```csharp
using System;
using System.Collections.Generic;

public class HashTableOpenAddressing
{
    private enum SlotState : byte { Empty, Occupied, Deleted }

    private const int INITIAL_CAPACITY = 16;
    private const double LOAD_FACTOR_THRESHOLD = 0.5;

    private int[] keys;
    private string[] values;
    private SlotState[] states;
    private int size = 0;

    public int Count => size;

    public HashTableOpenAddressing()
    {
        keys = new int[INITIAL_CAPACITY];
        values = new string[INITIAL_CAPACITY];
        states = new SlotState[INITIAL_CAPACITY];
    }

    private int Hash(int key)
    {
        // Mask sign bit to avoid OverflowException when key == int.MinValue.
        return (key & 0x7FFFFFFF) % keys.Length;
    }

    public void Insert(int key, string value)
    {
        if (size >= keys.Length * LOAD_FACTOR_THRESHOLD)
            Resize();

        int index = Hash(key);
        int firstTombstone = -1;

        // Probe until we find an Empty slot or the existing key.
        // Remember the first Deleted tombstone so we can reuse it if the key is new.
        while (states[index] != SlotState.Empty)
        {
            if (states[index] == SlotState.Occupied && keys[index] == key)
            {
                values[index] = value;
                return;
            }

            if (states[index] == SlotState.Deleted && firstTombstone == -1)
                firstTombstone = index;

            index = (index + 1) % keys.Length;
        }

        int targetIndex = firstTombstone != -1 ? firstTombstone : index;
        keys[targetIndex] = key;
        values[targetIndex] = value;
        states[targetIndex] = SlotState.Occupied;
        size++;
    }

    public string Lookup(int key)
    {
        int index = Hash(key);
        int start = index;

        while (states[index] != SlotState.Empty)
        {
            if (states[index] == SlotState.Occupied && keys[index] == key)
                return values[index];

            index = (index + 1) % keys.Length;
            if (index == start)
                break;
        }

        throw new KeyNotFoundException($"Key {key} was not found.");
    }

    public void Delete(int key)
    {
        int index = Hash(key);
        int start = index;

        while (states[index] != SlotState.Empty)
        {
            if (states[index] == SlotState.Occupied && keys[index] == key)
            {
                // Mark as Deleted (tombstone) rather than Empty so later keys
                // in this probe chain remain reachable.
                states[index] = SlotState.Deleted;
                values[index] = string.Empty;
                size--;
                return;
            }

            index = (index + 1) % keys.Length;
            if (index == start)
                break;
        }

        throw new KeyNotFoundException($"Key {key} was not found.");
    }

    private void Resize()
    {
        int[] oldKeys = keys;
        string[] oldValues = values;
        SlotState[] oldStates = states;

        int newCapacity = keys.Length * 2;
        keys = new int[newCapacity];
        values = new string[newCapacity];
        states = new SlotState[newCapacity];
        size = 0;

        // Rehash only Occupied slots; Deleted tombstones are naturally purged.
        for (int i = 0; i < oldKeys.Length; i++)
        {
            if (oldStates[i] == SlotState.Occupied)
                Insert(oldKeys[i], oldValues[i]);
        }
    }
}
```

```python
class HashTableOpenAddressing:
    """Open-addressing hash table using linear probing and tombstone deletion."""

    INITIAL_CAPACITY = 16
    LOAD_FACTOR_THRESHOLD = 0.5
    _TOMBSTONE = object()

    def __init__(self) -> None:
        self._keys: list[int | object | None] = [None] * self.INITIAL_CAPACITY
        self._values: list[str] = [""] * self.INITIAL_CAPACITY
        self._size = 0

    def _hash(self, key: int) -> int:
        # Python's % handles negative keys and arbitrary-precision ints safely
        return key % len(self._keys)

    def insert(self, key: int, value: str) -> None:
        """Insert or update key using linear probing, reusing tombstones."""
        if self._size >= len(self._keys) * self.LOAD_FACTOR_THRESHOLD:
            self._resize()

        index = self._hash(key)
        first_tombstone = -1

        while self._keys[index] is not None:
            if self._keys[index] == key:
                self._values[index] = value
                return
            if self._keys[index] is self._TOMBSTONE and first_tombstone == -1:
                first_tombstone = index
            index = (index + 1) % len(self._keys)

        target = first_tombstone if first_tombstone != -1 else index
        self._keys[target] = key
        self._values[target] = value
        self._size += 1

    def lookup(self, key: int) -> str:
        """Look up key using linear probing, raising KeyError if absent."""
        index = self._hash(key)
        start = index
        while self._keys[index] is not None:
            if self._keys[index] == key:
                return self._values[index]
            index = (index + 1) % len(self._keys)
            if index == start:
                break
        raise KeyError(key)

    def delete(self, key: int) -> None:
        """Delete key by placing a tombstone so probe chains remain intact."""
        index = self._hash(key)
        start = index
        while self._keys[index] is not None:
            if self._keys[index] == key:
                self._keys[index] = self._TOMBSTONE
                self._values[index] = ""
                self._size -= 1
                return
            index = (index + 1) % len(self._keys)
            if index == start:
                break
        raise KeyError(key)

    def _resize(self) -> None:
        old_keys = self._keys
        old_values = self._values
        new_cap = len(old_keys) * 2
        self._keys = [None] * new_cap
        self._values = [""] * new_cap
        self._size = 0

        # Rehash only active integer keys, purging tombstones
        for k, v in zip(old_keys, old_values):
            if isinstance(k, int):
                self.insert(k, v)
```

#### Step-by-Step Trace: Linear Probing Collisions (`capacity = 16`, `hash(key) = key % 16`)

| Step | Operation | Home Index | Probe Path | Final Action |
| :--- | :--- | :--- | :--- | :--- |
| `1` | `Insert(5, "A")` | `5` | `5` (Empty) | Stored at slot `5` |
| `2` | `Insert(21, "B")` | `5` | `5` (Occupied `5`) -> `6` (Empty) | Stored at slot `6` |
| `3` | `Insert(37, "C")` | `5` | `5` -> `6` -> `7` (Empty) | Stored at slot `7` |
| `4` | `Delete(21)` | `5` | `5` -> `6` (Match `21`) | Slot `6` marked `Deleted` |
| `5` | `Lookup(37)` | `5` | `5` -> `6` (`Deleted`, keep probing!) -> `7` | Returns `"C"` |

---

### Pattern 2: Quadratic Probing & Double Hashing (Coprime Step Guarantee)

```csharp
public void InsertQuadratic(int key, string value)
{
    if (size >= keys.Length * LOAD_FACTOR_THRESHOLD)
        Resize();

    int baseIdx = Hash(key);
    int i = 0;
    int index = baseIdx;

    while (states[index] == SlotState.Occupied && keys[index] != key)
    {
        i++;
        // Probe +1, +4, +9, ... to spread collisions out of a single linear cluster.
        index = (baseIdx + i * i) % keys.Length;
    }

    if (states[index] != SlotState.Occupied)
        size++;

    keys[index] = key;
    values[index] = value;
    states[index] = SlotState.Occupied;
}

private int Hash2Odd(int key, int capacity)
{
    // Because capacity is a power of 2 (16, 32, 64...), forcing the step to be odd
    // (bitwise OR with 1) guarantees gcd(step, capacity) == 1 so every slot is visited.
    int raw = (key & 0x7FFFFFFF) % (capacity - 1);
    return raw | 1;
}

public void InsertDoubleHash(int key, string value)
{
    if (size >= keys.Length * LOAD_FACTOR_THRESHOLD)
        Resize();

    int h1 = Hash(key);
    int step = Hash2Odd(key, keys.Length);
    int i = 0;
    int index = h1;

    while (states[index] == SlotState.Occupied && keys[index] != key)
    {
        i++;
        index = (h1 + i * step) % keys.Length;
    }

    if (states[index] != SlotState.Occupied)
        size++;

    keys[index] = key;
    values[index] = value;
    states[index] = SlotState.Occupied;
}
```

```python
def insert_double_hash(
    keys: list[int | None], values: list[str], key: int, value: str
) -> None:
    """Insert key-value pair using double hashing with guaranteed odd step for power-of-2 tables."""
    capacity = len(keys)
    h1 = key % capacity
    # Force an odd step size so gcd(h2, 2^k) == 1 and probing visits all slots
    h2 = (abs(key) % (capacity - 1)) | 1

    i = 0
    index = h1
    while keys[index] is not None and keys[index] != key:
        i += 1
        index = (h1 + i * h2) % capacity
        if i >= capacity:
            raise RuntimeError("Hash table is full")

    keys[index] = key
    values[index] = value
```

---

### Pattern 3: Rolling Hash & Rabin-Karp Substring Search (`O(N + M)` Expected)

```csharp
using System.Collections.Generic;

public class RollingHash
{
    private const long BASE = 256;
    private const long MOD = 1_000_000_007;
    private long hashValue = 0;
    private long basePower = 1; // BASE^(patternLength - 1) % MOD

    public long ComputeHash(string str)
    {
        int n = str.Length;
        basePower = 1;
        hashValue = 0;

        for (int i = 0; i < n; i++)
        {
            hashValue = (hashValue * BASE + str[i]) % MOD;
            if (i < n - 1)
                basePower = (basePower * BASE) % MOD;
        }

        return hashValue;
    }

    public long RollHash(char oldChar, char newChar)
    {
        // Add + MOD before taking % MOD to prevent negative modulo results in C#.
        hashValue = (hashValue - (oldChar * basePower) % MOD + MOD) % MOD;
        hashValue = (hashValue * BASE) % MOD;
        hashValue = (hashValue + newChar) % MOD;
        return hashValue;
    }
}

public class KarpRabinSearch
{
    public List<int> FindPattern(string text, string pattern)
    {
        List<int> matches = new();
        if (string.IsNullOrEmpty(pattern) || string.IsNullOrEmpty(text) || pattern.Length > text.Length)
            return matches;

        RollingHash rolling = new();
        long patternHash = rolling.ComputeHash(pattern);
        long textHash = rolling.ComputeHash(text.Substring(0, pattern.Length));

        if (textHash == patternHash && VerifyMatch(text, pattern, 0))
            matches.Add(0);

        for (int i = pattern.Length; i < text.Length; i++)
        {
            textHash = rolling.RollHash(text[i - pattern.Length], text[i]);
            int matchPos = i - pattern.Length + 1;

            // Always verify characters on a hash match to eliminate collision false positives.
            if (textHash == patternHash && VerifyMatch(text, pattern, matchPos))
                matches.Add(matchPos);
        }

        return matches;
    }

    private bool VerifyMatch(string text, string pattern, int pos)
    {
        for (int i = 0; i < pattern.Length; i++)
        {
            if (text[pos + i] != pattern[i])
                return false;
        }
        return true;
    }
}
```

```python
class RollingHash:
    """Polynomial rolling hash for O(1) sliding-window string fingerprints."""

    BASE = 256
    MOD = 1_000_000_007

    def __init__(self) -> None:
        self.hash_value = 0
        self.base_power = 1

    def compute_hash(self, s: str) -> int:
        """Compute initial polynomial hash and precompute BASE^(len-1) % MOD."""
        n = len(s)
        self.hash_value = 0
        self.base_power = 1

        for i, ch in enumerate(s):
            self.hash_value = (self.hash_value * self.BASE + ord(ch)) % self.MOD
            if i < n - 1:
                self.base_power = (self.base_power * self.BASE) % self.MOD

        return self.hash_value

    def roll_hash(self, old_char: str, new_char: str) -> int:
        """Slide the window by removing old_char and appending new_char in O(1)."""
        # Add MOD before % MOD to guard against negative intermediate values
        self.hash_value = (
            self.hash_value - (ord(old_char) * self.base_power) % self.MOD + self.MOD
        ) % self.MOD
        self.hash_value = (self.hash_value * self.BASE) % self.MOD
        self.hash_value = (self.hash_value + ord(new_char)) % self.MOD
        return self.hash_value


class KarpRabinSearch:
    """Rabin-Karp O(N + M) expected-time substring search."""

    def find_pattern(self, text: str, pattern: str) -> list[int]:
        """Return all starting indices where pattern occurs in text."""
        matches: list[int] = []
        m, n = len(pattern), len(text)
        if m == 0 or m > n:
            return matches

        rolling = RollingHash()
        pattern_hash = rolling.compute_hash(pattern)
        text_hash = rolling.compute_hash(text[:m])

        if text_hash == pattern_hash and text[:m] == pattern:
            matches.append(0)

        for i in range(m, n):
            text_hash = rolling.roll_hash(text[i - m], text[i])
            start = i - m + 1
            # Always verify exact characters on hash match to avoid collision false positives
            if text_hash == pattern_hash and text[start : start + m] == pattern:
                matches.append(start)

        return matches
```

#### Step-by-Step Trace: `KarpRabinSearch("AABCCDDAEFGBCC", "BCC")`

| Window Index | Substring | Operation | Hash Match? | Action |
| :--- | :--- | :--- | :--- | :--- |
| `0` | `"AAB"` | Initial `ComputeHash` | No | Continue |
| `1` | `"ABC"` | Roll out `'A'`, roll in `'C'` | No | Continue |
| `2` | `"BCC"` | Roll out `'A'`, roll in `'C'` | **Yes** | `VerifyMatch` -> True -> Add `2` |
| `3..10` | `"CCD".."FGB"` | Roll `O(1)` per step | No | Continue |
| `11` | `"BCC"` | Roll out `'G'`, roll in `'C'` | **Yes** | `VerifyMatch` -> True -> Add `11` |

---

## 🧪 Concrete Edge-Case Dry Runs (Day 5)

1. **Pattern longer than text (`text = "AB"`, `pattern = "ABC"`):** Guard `pattern.Length > text.Length` returns `[]` immediately without `Substring` out-of-range exceptions.
2. **Empty pattern `""` or empty text `""`:** Guard returns `[]` safely.
3. **`int.MinValue` key in `HashTableOpenAddressing`:** `(int.MinValue & 0x7FFFFFFF) % 16 == 0`, preventing `OverflowException`.
4. **Full cycle prevention in Double Hashing:** Because `Hash2Odd` forces `step | 1`, `step` is always odd and coprime to `2^k` capacity, so probing never gets trapped in a sub-cycle.

---

## ⚠️ Common Failure Modes: Day 5

### Failure 1: Deleting by Setting Slot to `Empty` in Open Addressing

**❌ WRONG:**
```csharp
states[index] = SlotState.Empty;  // Breaks lookup for keys placed further down the probe chain!
```

**✅ CORRECT:**
```csharp
states[index] = SlotState.Deleted;  // Tombstone lets lookups continue probing past this slot
```

### Failure 2: Negative Modulo in C# Rolling Hash

**❌ WRONG:**
```csharp
hashValue = (hashValue - (oldChar * basePower) % MOD) % MOD;  // Can become negative!
```

**✅ CORRECT:**
```csharp
hashValue = (hashValue - (oldChar * basePower) % MOD + MOD) % MOD;  // Always non-negative
```

### Failure 3: Skipping Verification on Hash Match

**❌ WRONG:**
```csharp
if (textHash == patternHash)
    matches.Add(matchPos);  // Vulnerable to hash collisions!
```

**✅ CORRECT:**
```csharp
if (textHash == patternHash && VerifyMatch(text, pattern, matchPos))
    matches.Add(matchPos);
```

---

## 📊 Day 5 Complexity Breakdown

| Strategy | Avg Time | Worst Time | Auxiliary Space | Output Space | Clustering |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Separate Chaining** | `O(1)` | `O(N)` | `O(N)` (nodes/buckets) | `O(1)` | None |
| **Linear Probing** | `O(1)` | `O(N)` | `O(N)` (flat array) | `O(1)` | Primary |
| **Quadratic Probing** | `O(1)` | `O(N)` | `O(N)` (flat array) | `O(1)` | Secondary |
| **Double Hashing** | `O(1)` | `O(N)` | `O(N)` (flat array) | `O(1)` | Minimal |
| **Rabin-Karp** | `O(N + M)` | `O(N * M)` | `O(1)` | `O(K)` matches | String-specific |

---

## 🎯 Key Takeaways & Day 5 Quiz

1. **Open Addressing needs `alpha <= 0.50`** and **tombstones** for safe deletion.
2. **Double Hashing requires coprime steps** (odd steps for power-of-2 tables).
3. **Rabin-Karp** turns substring search into `O(N + M)` expected time by sliding a polynomial hash in `O(1)`.

**Quick Check:**
- **Q1:** Linear probing suffers from primary clustering because: **B) Collisions at nearby keys merge into long contiguous probe runs**.
- **Q2:** Quadratic probing offsets are: **B) `+1, +4, +9, ...`**.
- **Q3:** Rabin-Karp reduces expected substring search from: **B) `O(N * M)` to `O(N + M)`**.

---

# 📊 WEEK 03: COMPLETE INTEGRATION & SYNTHESIS

## 🎯 Week 3 Pattern Decision Tree

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start{"🤔 What is your<br/>primary goal?"} -->|"Sort elements"| SortQ{"📏 Small / nearly<br/>sorted N?"}
    Start -->|"Priority ops / Top-K"| Heap["🏔️ Binary Heap<br/>O(log N) push/pop"]
    Start -->|"Key-value lookup"| HashQ{"💾 Tight memory<br/>budget?"}
    Start -->|"Substring match"| RK["🔍 Rabin-Karp<br/>O(N + M) expected"]

    SortQ -->|"Yes"| Ins["🃏 Insertion Sort<br/>O(N) best, O(1) aux"]
    SortQ -->|"No"| StableQ{"🔒 Need stability?"}
    StableQ -->|"Yes"| Merge["✂️ Merge Sort<br/>O(N log N), O(N) aux"]
    StableQ -->|"No"| Quick["⚡ Randomized Quick Sort<br/>O(N log N) exp, O(log N) aux"]

    HashQ -->|"No"| Chain["🔗 Separate Chaining<br/>α ≤ 0.75"]
    HashQ -->|"Yes"| Open["🚪 Open Addressing<br/>α ≤ 0.50 + tombstones"]

    style Start fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Heap fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style RK fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Ins fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Merge fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Quick fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Chain fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style Open fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
```

---

## 📋 Week 3 Algorithms Reference Table

| Day | Algorithm / Operation | Time (Avg / Worst) | Auxiliary Space | Output Space | Stable | Primary Use Case |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | Bubble Sort | `O(N^2)` / `O(N^2)` | `O(1)` | `O(1)` | Yes | Educational / sorted check |
| **1** | Selection Sort | `O(N^2)` / `O(N^2)` | `O(1)` | `O(1)` | No | Minimize write operations |
| **1** | Insertion Sort | `O(N^2)` / `O(N^2)` (`O(N)` best) | `O(1)` | `O(1)` | Yes | Small `N`, nearly sorted, Timsort base |
| **2** | Merge Sort | `O(N log N)` / `O(N log N)` | `O(N)` | `O(1)` | Yes | Guaranteed worst-case + stability |
| **2** | Quick Sort (Random) | `O(N log N)` / `O(N^2)` | `O(log N)` | `O(1)` | No | Cache-friendly in-place sorting |
| **3** | `BuildHeap` | `O(N)` / `O(N)` | `O(1)` | `O(1)` | N/A | Heapify array bottom-up |
| **3** | Heap Sort | `O(N log N)` / `O(N log N)` | `O(1)` | `O(1)` | No | Worst-case `O(N log N)` + `O(1)` aux |
| **3** | Heap `Insert` / `Extract` | `O(log N)` / `O(log N)` | `O(1)` | `O(1)` | N/A | Priority queues, Dijkstra, Top-K |
| **4** | Separate Chaining | `O(1)` avg / `O(N)` worst | `O(N)` | `O(1)` | N/A | General-purpose hash maps |
| **5** | Open Addressing | `O(1)` avg / `O(N)` worst | `O(N)` | `O(1)` | N/A | Cache-friendly, memory-tight maps |
| **5** | Rabin-Karp | `O(N + M)` exp / `O(N * M)` | `O(1)` | `O(K)` matches | N/A | Multi-pattern / rolling substring search |

---

## 🔗 Cross-Week Connections

- **Week 2 -> Week 3:** Arrays and linked lists from Week 2 become the physical backing stores for heaps (0-indexed arrays) and separate chaining (bucket arrays + linked lists).
- **Week 3 -> Week 4+:** Sorting unlocks Two Pointers and Binary Search in Week 4, while hash tables and priority queues power Graph traversals (Dijkstra), Sliding Window frequency maps, and Dynamic Programming memoization.

---

## 🚀 Week 3 Mastery Checklist

Verify you can implement and explain each item from memory:

- [ ] Bubble Sort with early-exit `swapped` flag
- [ ] Selection Sort with self-swap guard
- [ ] Insertion Sort on nearly sorted data (`O(N)` best case)
- [ ] Merge Sort with `<=` stability and overflow-safe midpoint
- [ ] Randomized Quick Sort with Lomuto partition
- [ ] Binary Heap `Insert` (bubble up) and `ExtractMin` (heapify down) with empty guards
- [ ] Bottom-up `BuildHeap` in `O(N)` starting from `(n - 2) / 2`
- [ ] In-place `HeapSort`
- [ ] Separate Chaining Hash Table with `& 0x7FFFFFFF` and `0.75` resize
- [ ] Open Addressing with `0.50` resize, tombstones, and odd-step Double Hashing
- [ ] Rabin-Karp Rolling Hash with `+ MOD` negative guard and exact verification

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
