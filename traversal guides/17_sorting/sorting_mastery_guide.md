# 17. Sorting & Quickselect Mastery Guide

Sorting and selection problems test whether you can control **partition boundaries** and **divide-and-conquer merges** without off-by-one bugs. In a 45-minute interview, recognizing *which* sorting primitive fits your constraints—in-place partitioning for `O(1)` auxiliary buffer space, 3-way partitioning for heavy duplicates, Quickselect for Kth-order statistics, or Mergesort for stability and linked lists—is what separates a clean `O(N log N)` or `O(N)` solution from an `O(N^2)` timeout.

---

## 📋 Clarifying Bounds & Contracts

Before writing a single line of sorting or selection code in an interview, lock down these edge cases and constraints with your interviewer:

* **Empty or Single-Element Input:** What should happen if the array is `null`, empty (`[]`), or has 1 element (`[42]`)? Sorting functions should return immediately without touching memory; selection functions should validate `k` and raise/throw an error on invalid input.
* **Duplicate Values:** Can the input contain many identical elements? Heavy duplicates cause standard Lomuto Quicksort to degrade to `O(N^2)` unless you use **3-Way Partitioning**.
* **Index Bounds for `k` (Quickselect):** Is `k` 1-indexed (e.g., `k = 1` means the largest element, `1 <= k <= N`) or 0-indexed? In LeetCode 215, `k` is 1-indexed, so the 0-based ascending index is `N - k`.
* **Stability Requirement:** If two items have the same key (like sorting objects by timestamp), must their original relative order be preserved? If yes, choose **Mergesort**—Quicksort swaps non-adjacent elements and breaks stability.
* **Data Structure & Memory:** Is the input an array (random access, in-place friendly) or a linked list (no random access, `O(1)` pointer rewiring in Mergesort)?

---

## 🗺️ Summary Table

| Pattern | Physical Analogy | Pointer State / Invariant | Drill Problems |
| :--- | :--- | :--- | :--- |
| **In-Place Partition (Quicksort)** | Sorting exam papers by a cutoff score: slide scores below the cutoff left, leave the rest right. | `[lo..store-1]` are `< pivot`. `[store..j-1]` are `>= pivot`. `[j..hi-1]` is unexplored. `pivot = a[hi]`. | 🟢 [LeetCode 283: Move Zeroes]<br>🟡 [LeetCode 215: Kth Largest Element in an Array]<br>🟡 [LeetCode 75: Sort Colors] (3-Way) |
| **3-Way Partition (Dutch National Flag)** | Sorting red, white, and blue chips into three zones in one pass so identical chips stay grouped. | `[lo..lt-1]` are `< pivot`. `[lt..i-1]` are `== pivot`. `[i..gt]` is unexplored. `[gt+1..hi]` are `> pivot`. | 🟡 [LeetCode 75: Sort Colors]<br>🟡 [LeetCode 912: Sort an Array] |
| **Quickselect (Pruned Partition)** | Finding the 10th highest score by splitting the class—discard the half that cannot hold the 10th student. | Partition around a random pivot `p`. If `p == targetIdx`, return `a[p]`; otherwise recurse on one side only. | 🟡 [LeetCode 215: Kth Largest Element in an Array]<br>🟡 [LeetCode 973: K Closest Points to Origin] |
| **Two-Cursor Merge (Mergesort)** | Merging two already-sorted stacks of playing cards face-up by always picking the smaller top card. | `a[i]` and `a[j]` compared; output written to `temp[k]`. Using `<=` preserves stability. | 🟢 [LeetCode 88: Merge Sorted Array]<br>🟡 [LeetCode 56: Merge Intervals]<br>🟡 [LeetCode 148: Sort List]<br>🔴 [LeetCode 23: Merge k Sorted Lists] |

---

## 🧭 Pattern Selection: Which Algorithm to Pick?

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start["📦 Unsorted Data"] --> Q1{"🎯 Need only Kth<br/>element?"}
    Q1 -->|"Yes"| QS["⚡ Quickselect<br/>O(N) avg, O(1) temp buffer"]
    Q1 -->|"No"| Q2{"🔗 Linked List or<br/>Stability Required?"}
    Q2 -->|"Yes"| MS["🧬 Mergesort<br/>O(N log N), O(N) temp buffer"]
    Q2 -->|"No"| Q3{"👯 Many Duplicates<br/>Expected?"}
    Q3 -->|"Yes"| Q3W["🇳🇱 3-Way Quicksort<br/>Avoids O(N^2) skew"]
    Q3 -->|"No"| QStd["⚡ Randomized Quicksort<br/>In-place O(log N) stack"]

    style Start fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Q1 fill:#fff8e1,stroke:#ffa000,color:#5d4037
    style Q2 fill:#fff8e1,stroke:#ffa000,color:#5d4037
    style Q3 fill:#fff8e1,stroke:#ffa000,color:#5d4037
    style QS fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
    style MS fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style Q3W fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
    style QStd fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
```

---

## ⚡ 1. Quicksort & Quickselect: Partitioning from First Principles

### 🌱 Naive Baseline -> Bottleneck -> Pattern Pivot

* **Naive Baseline:** Think about how Selection Sort or Bubble Sort works. To place one element in its final spot, you scan the entire remaining array of size `N`. Doing that `N` times gives `N + (N - 1) + ... + 1 = O(N^2)` comparisons.
* **Computational Bottleneck:** You are doing `O(N)` work just to settle **one** element per pass, and you throw away all the ordering information you learned about the other elements during that scan.
* **The Pattern Pivot (Divide & Conquer via Partitioning):** Instead of finding just the minimum element on each pass, pick a **pivot** and split the array into two groups in one `O(N)` sweep: everything smaller than the pivot goes left, and everything larger or equal goes right. That single pass permanently locks the pivot into its final sorted index *and* cuts the remaining work into two smaller subproblems. When splits are roughly balanced, the recursion tree has `log2(N)` levels with `O(N)` total work per level, giving `O(N log N)`.
* **Why Lomuto Degrades to `O(N^2)` (and How to Fix It):** If you always pick the rightmost element `a[hi]` as your pivot on an **already-sorted** array or an array of **all duplicates**, every single element is `>= pivot` (or `< pivot`). The pivot lands at the extreme edge, leaving one side empty (`0` elements) and the other side with `N - 1` elements. You are back to settling one element per `O(N)` pass (`O(N^2)` time and `O(N)` stack).
  * **Fix 1 (Sorted/Reverse Input):** Swap a **random index** `randIdx` in `[lo..hi]` into `a[hi]` before partitioning. Now no fixed input pattern can force worst-case splits.
  * **Fix 2 (Heavy Duplicates):** Use **3-Way Partitioning** so all elements equal to the pivot are grouped in the middle and excluded from both recursive calls.

### 🧹 In-Place Partitioning (Lomuto): Physical Analogy & Invariant

Imagine you have a messy stack of exam papers on your desk and you pick `75` as your cutoff score (`pivot`). You sweep through the stack from left to right. Every time you find a paper below `75`, you slide it to the left side of your desk and nudge your divider (`store`) one slot to the right. Papers `>= 75` stay where they are, forming the right side of the divider. At the end, you drop the `75` paper right at the divider.

*   `j`: The scanning cursor exploring the "unknown" region.
*   `store`: The boundary divider separating elements `< pivot` from elements `>= pivot`.

**The Invariant (True at the start of every step `j`):**
1.  `[lo .. store - 1]` contain elements strictly `< pivot`.
2.  `[store .. j - 1]` contain elements `>= pivot`.
3.  `[j .. hi - 1]` are unexplored.
4.  `a[hi]` holds the `pivot`.

**Happy-Path Trace:**
Array: `a = [9, 3, 7, 1, 8, 2, 5]`, `pivot = 5` (at `hi = 6`), `store = 0`.

| Step | Scan `j` | Val `a[j]` | Action / Invariant Maintained | Array State | Boundary `store` |
| :---: | :---: | :---: | :--- | :--- | :---: |
| Init | - | - | Unexplored: `[0..5]` | `[9, 3, 7, 1, 8, 2, 5]` | `0` |
| 0 | `0` | `9` | `9 >= 5`. Keep in `>=` region. `j++`. | `[9, 3, 7, 1, 8, 2, 5]` | `0` |
| 1 | `1` | `3` | `3 < 5`. Swap `a[1]` with `a[0]`. `store++`. | `[3, 9, 7, 1, 8, 2, 5]` | `1` |
| 2 | `2` | `7` | `7 >= 5`. Keep in `>=` region. `j++`. | `[3, 9, 7, 1, 8, 2, 5]` | `1` |
| 3 | `3` | `1` | `1 < 5`. Swap `a[3]` with `a[1]`. `store++`. | `[3, 1, 7, 9, 8, 2, 5]` | `2` |
| 4 | `4` | `8` | `8 >= 5`. Keep in `>=` region. `j++`. | `[3, 1, 7, 9, 8, 2, 5]` | `2` |
| 5 | `5` | `2` | `2 < 5`. Swap `a[5]` with `a[2]`. `store++`. | `[3, 1, 2, 9, 8, 7, 5]` | `3` |
| Final | - | - | Swap `pivot` at `hi` with `a[store]`. | **`[3, 1, 2, 5, 8, 7, 9]`** | `3` |

### ⚠️ Gotchas & Pitfalls
* **Off-by-one error on `j`:** Iterating `j` up to `hi` instead of `hi - 1` compares the pivot against itself and corrupts `store`.
* **Missing the final swap:** Forgetting to swap `a[hi]` with `a[store]` after the loop leaves the pivot stuck at the end of the subarray.
* **Empty or null input crashes:** Calling `partition(a, 0, len(a) - 1)` when `a` is empty passes `hi = -1`; always guard `lo >= hi` and `null` inputs before indexing `a[hi]`.

### 💻 Code Implementation: Randomized Quicksort (Lomuto)

```python
import random

def quicksort(a: list[int], lo: int, hi: int) -> None:
    # Guard against empty/null input or single-element ranges (already sorted)
    if not a or lo >= hi:
        return
    
    # Partition the subarray into '< pivot' and '>= pivot' regions
    p = partition(a, lo, hi)
    
    # Recursively sort the left and right subarrays around the finalized pivot
    quicksort(a, lo, p - 1)
    quicksort(a, p + 1, hi)

def partition(a: list[int], lo: int, hi: int) -> int:
    # Pick a random pivot and move it to hi so sorted inputs don't degrade to O(N^2)
    rand_idx = random.randint(lo, hi)
    a[rand_idx], a[hi] = a[hi], a[rand_idx]
    
    pivot = a[hi]
    store = lo  # Boundary where the next '< pivot' element will be placed
    
    # Scan through the unexplored region [lo .. hi - 1]
    for j in range(lo, hi):
        if a[j] < pivot:
            # Move smaller element to the left of the divider and advance it
            a[store], a[j] = a[j], a[store]
            store += 1
            
    # Place pivot at its final sorted position between the two regions
    a[store], a[hi] = a[hi], a[store]
    return store
```

```csharp
public static void QuickSort(int[] a, int lo, int hi) {
    // Guard against null/empty arrays and base case (1 or fewer elements)
    if (a is null || lo >= hi) return;
    
    // Partition the subarray into '< pivot' and '>= pivot' regions
    int p = Partition(a, lo, hi);
    
    // Recursively sort the left and right subarrays around the finalized pivot
    QuickSort(a, lo, p - 1);
    QuickSort(a, p + 1, hi);
}

private static int Partition(int[] a, int lo, int hi) {
    // Pick a random pivot and move it to hi so sorted inputs don't degrade to O(N^2)
    int randIdx = Random.Shared.Next(lo, hi + 1);
    (a[randIdx], a[hi]) = (a[hi], a[randIdx]);

    int pivot = a[hi];
    int store = lo; // Boundary where the next '< pivot' element will be placed
    
    // Scan through the unexplored region [lo .. hi - 1]
    for (int j = lo; j < hi; j++) { 
        if (a[j] < pivot) {
            // Move smaller element to the left of the divider and advance it
            (a[store], a[j]) = (a[j], a[store]);
            store++;
        }
    }
    
    // Place pivot at its final sorted position between the two regions
    (a[store], a[hi]) = (a[hi], a[store]);
    return store;
}
```

---

### 🇳🇱 3-Way Partition (Dutch National Flag) & Quickselect

#### 3-Way Quicksort: Physical Analogy & Why It Works
Imagine sorting a pile of red, white, and blue poker chips in a single pass. You keep three boundaries: red chips (`< pivot`) grow from the left, blue chips (`> pivot`) grow from the right, and white chips (`== pivot`) naturally settle in the middle. When you finish, every white chip is already in its final home, so your recursive calls skip the entire middle block. On an array of all duplicates, 3-Way Quicksort finishes in a single `O(N)` pass!

**The 4-Region Invariant:**
*   `[lo .. lt - 1]` are `< pivot`
*   `[lt .. i - 1]` are `== pivot`
*   `[i .. gt]` is unexplored
*   `[gt + 1 .. hi]` are `> pivot`

```python
import random

# Python: 3-Way Quicksort (Dutch National Flag)
def quicksort3way(a: list[int], lo: int, hi: int) -> None:
    if not a or lo >= hi:
        return
    
    # Randomize pivot to protect against already-sorted inputs
    rand_idx = random.randint(lo, hi)
    a[lo], a[rand_idx] = a[rand_idx], a[lo]
    
    lt, i, gt = lo, lo + 1, hi
    pivot = a[lo]
    
    while i <= gt:
        if a[i] < pivot:
            # a[lt] is guaranteed to equal pivot (already inspected), so advance both lt and i
            a[lt], a[i] = a[i], a[lt]
            lt += 1
            i += 1
        elif a[i] > pivot:
            # Swap with unexplored element at gt; do NOT increment i because the new a[i] hasn't been inspected yet
            a[i], a[gt] = a[gt], a[i]
            gt -= 1
        else:
            # Element equals pivot; keep it in the middle [lt..i] zone and move forward
            i += 1
            
    # Exclude [lt..gt] entirely—all elements equal to pivot are already in their final positions
    quicksort3way(a, lo, lt - 1)
    quicksort3way(a, gt + 1, hi)
```

```csharp
// C#: 3-Way Quicksort (Dutch National Flag)
public static void QuickSort3Way(int[] a, int lo, int hi) {
    if (a is null || lo >= hi) return;

    // Randomize pivot to protect against already-sorted inputs
    int randIdx = Random.Shared.Next(lo, hi + 1);
    (a[lo], a[randIdx]) = (a[randIdx], a[lo]);

    int lt = lo, i = lo + 1, gt = hi;
    int pivot = a[lo];

    while (i <= gt) {
        if (a[i] < pivot) {
            // a[lt] is guaranteed to equal pivot (already inspected), so advance both lt and i
            (a[lt], a[i]) = (a[i], a[lt]);
            lt++;
            i++;
        } else if (a[i] > pivot) {
            // Swap with unexplored element at gt; do NOT increment i because the new a[i] hasn't been inspected yet
            (a[i], a[gt]) = (a[gt], a[i]);
            gt--;
        } else {
            // Element equals pivot; keep it in the middle [lt..i] zone and move forward
            i++;
        }
    }

    // Exclude [lt..gt] entirely—all elements equal to pivot are already in their final positions
    QuickSort3Way(a, lo, lt - 1);
    QuickSort3Way(a, gt + 1, hi);
}
```

#### Quickselect: Physical Analogy & Why It Achieves `O(N)` Average Time
Suppose you want the **10th highest score** out of 100 students, and you don't care about the exact order of everyone else. You pick a random student's score and split the class into "scored lower" and "scored higher." If 15 students scored higher, you know the 10th highest *must* be in that top group—so you send the other 85 students home and never look at them again.

Because Quickselect discards roughly half the array at every step and recurses into **only one side**, the total work forms a shrinking geometric series:
`N + N/2 + N/4 + N/8 + ... < 2N` -> **`O(N)` average time**!

```python
import random

# Python: Quickselect (Kth Largest) [LeetCode 215]
def findKthLargest(nums: list[int], k: int) -> int:
    # Guard against empty arrays or out-of-range k
    if not nums or k < 1 or k > len(nums):
        raise ValueError("Invalid array or k out of bounds.")
        
    # Kth largest in ascending order sits at index (N - k)
    target_idx = len(nums) - k
    
    def select(lo: int, hi: int) -> int:
        if lo == hi:
            return nums[lo]
            
        # Randomize pivot so sorted inputs still hit O(N) expected time
        rand_idx = random.randint(lo, hi)
        nums[rand_idx], nums[hi] = nums[hi], nums[rand_idx]
        
        pivot = nums[hi]
        store = lo
        for j in range(lo, hi):
            if nums[j] <= pivot:
                nums[store], nums[j] = nums[j], nums[store]
                store += 1
        nums[store], nums[hi] = nums[hi], nums[store]
        
        # Pivot is now at its exact sorted index; discard the half that cannot hold target_idx
        if store == target_idx:
            return nums[store]
        elif store < target_idx:
            return select(store + 1, hi)
        else:
            return select(lo, store - 1)
            
    return select(0, len(nums) - 1)
```

```csharp
// C#: Quickselect (Kth Largest) [LeetCode 215]
public static int FindKthLargest(int[] nums, int k) {
    // Guard against null/empty arrays or out-of-range k
    if (nums is null || nums.Length == 0 || k < 1 || k > nums.Length) {
        throw new ArgumentException("Array must be non-empty and k must be within [1, nums.Length].");
    }

    // Kth largest in ascending order sits at index (N - k)
    int targetIdx = nums.Length - k;
    return Select(nums, 0, nums.Length - 1, targetIdx);
}

private static int Select(int[] nums, int lo, int hi, int targetIdx) {
    if (lo == hi) return nums[lo];

    // Randomize pivot so sorted inputs still hit O(N) expected time
    int randIdx = Random.Shared.Next(lo, hi + 1);
    (nums[randIdx], nums[hi]) = (nums[hi], nums[randIdx]);

    int pivot = nums[hi];
    int store = lo;
    for (int j = lo; j < hi; j++) {
        if (nums[j] <= pivot) {
            (nums[store], nums[j]) = (nums[j], nums[store]);
            store++;
        }
    }
    (nums[store], nums[hi]) = (nums[hi], nums[store]);

    // Pivot is now at its exact sorted index; discard the half that cannot hold targetIdx
    if (store == targetIdx) return nums[store];
    return store < targetIdx
        ? Select(nums, store + 1, hi, targetIdx)
        : Select(nums, lo, store - 1, targetIdx);
}
```

**Partitioning Drills:**
*   🟢 [LeetCode 283: Move Zeroes]
*   🟡 [LeetCode 75: Sort Colors]
*   🟡 [LeetCode 215: Kth Largest Element in an Array]
*   🟡 [LeetCode 912: Sort an Array]

---

## 🧬 2. Mergesort: Two-Cursor Merge & Divide-and-Conquer

### 🌱 Naive Baseline -> Bottleneck -> Pattern Pivot

* **Naive Baseline:** Insertion Sort builds a sorted prefix one item at a time by shifting larger elements right—taking `O(N^2)` in the worst case because each new item may travel across the entire prefix.
* **The Pattern Pivot:** What if you already had *two* sorted halves of size `N/2`? Merging two sorted lists takes only a single `O(N)` pass with two pointers. By recursively splitting the array in half until every piece has size `1` (which is trivially sorted) and merging back up, you guarantee `log2(N)` levels of `O(N)` merges—**`O(N log N)` worst-case time, no matter how adversarial the input is**.

### 🔀 Two-Cursor Merge: Physical Analogy & Invariant

Imagine two already-sorted stacks of playing cards lying face-up on a table. You want to combine them into one sorted stack. At each step, you only ever need to look at the **top card** of each stack: pick the smaller one, place it into your output pile, and expose the next card beneath it.

*   `i`: Cursor for the top card of the sorted Left half.
*   `j`: Cursor for the top card of the sorted Right half.
*   `k`: Cursor for writing the next card into the temporary output buffer `temp`.

**The Invariant:**
1.  `temp[lo .. k - 1]` contains the sorted combination of elements already drawn from `Left[lo .. i - 1]` and `Right[mid + 1 .. j - 1]`.
2.  `Left[i .. mid]` and `Right[j .. hi]` remain unexplored.
3.  **Stability Rule:** When `a[i] == a[j]`, always pick `a[i]` (from the Left half) so equal elements keep their original relative order.

**Happy-Path Trace:**
Left: `[1, 4, 9]`, Right: `[2, 3, 10]`

| Step | `i` (Left) | `j` (Right) | Action / Invariant Maintained | Output `temp[lo..k]` Buffer |
| :---: | :---: | :---: | :--- | :--- |
| 1 | `0` (val `1`) | `0` (val `2`) | `1 <= 2`. Pick Left. `i++`, `k++`. | `[1]` |
| 2 | `1` (val `4`) | `0` (val `2`) | `2 < 4`. Pick Right. `j++`, `k++`. | `[1, 2]` |
| 3 | `1` (val `4`) | `1` (val `3`) | `3 < 4`. Pick Right. `j++`, `k++`. | `[1, 2, 3]` |
| 4 | `1` (val `4`) | `2` (val `10`) | `4 <= 10`. Pick Left. `i++`, `k++`. | `[1, 2, 3, 4]` |
| 5 | `2` (val `9`) | `2` (val `10`) | `9 <= 10`. Pick Left. `i++`, `k++`. | `[1, 2, 3, 4, 9]` |
| 6 | Exhausted | `2` (val `10`) | Left exhausted. Drain remaining Right. | `[1, 2, 3, 4, 9, 10]` |

### ⚠️ Gotchas & Pitfalls
* **Integer overflow on `(lo + hi) / 2`:** In C#/Java/C++, `lo + hi` can overflow `int.MaxValue` on huge arrays. Always write `lo + (hi - lo) / 2`.
* **Breaking stability:** Writing `a[i] < a[j]` instead of `a[i] <= a[j]` pulls from the Right half on ties, reversing equal elements.
* **Allocating inside `merge`:** Creating a new temporary array inside every `merge()` call triggers excessive GC pressure; allocate one `temp` buffer of size `N` up front.

### 💻 Code Implementation: Mergesort

```python
def mergesort(a: list[int]) -> None:
    # Guard against empty or single-element arrays
    if not a or len(a) <= 1:
        return
        
    # Allocate a single O(N) buffer once to avoid repeated allocations
    temp = [0] * len(a)
    
    def sort(lo: int, hi: int) -> None:
        # Base case: a range of 1 element is already sorted
        if lo >= hi:
            return
        
        # Divide: find midpoint without integer overflow
        mid = lo + (hi - lo) // 2
        # Conquer: recursively sort left and right halves
        sort(lo, mid)
        sort(mid + 1, hi)
        # Combine: merge the two sorted halves
        merge(lo, mid, hi)
        
    def merge(lo: int, mid: int, hi: int) -> None:
        i, j, k = lo, mid + 1, lo
        
        # Pick the smaller front element from either half
        while i <= mid and j <= hi:
            # Use <= to keep the sort stable (Left wins ties)
            if a[i] <= a[j]:
                temp[k] = a[i]
                i += 1
            else:
                temp[k] = a[j]
                j += 1
            k += 1
            
        # Drain any leftover elements from the Left half
        while i <= mid: 
            temp[k] = a[i]
            i, k = i + 1, k + 1
            
        # Drain any leftover elements from the Right half
        while j <= hi: 
            temp[k] = a[j]
            j, k = j + 1, k + 1
            
        # Copy the merged range [lo..hi] back into the original array
        for t in range(lo, hi + 1):
            a[t] = temp[t]
            
    sort(0, len(a) - 1)
```

```csharp
public static void MergeSort(int[] a) {
    // Guard against null, empty, or single-element arrays
    if (a is null || a.Length <= 1) return;

    // Allocate a single O(N) buffer once to avoid repeated GC allocations
    int[] temp = new int[a.Length];
    Sort(a, temp, 0, a.Length - 1);
}

private static void Sort(int[] a, int[] temp, int lo, int hi) {
    // Base case: a range of 1 element is already sorted
    if (lo >= hi) return;
    
    // Divide: find midpoint without integer overflow
    int mid = lo + (hi - lo) / 2;
    // Conquer: recursively sort left and right halves
    Sort(a, temp, lo, mid);
    Sort(a, temp, mid + 1, hi);
    // Combine: merge the two sorted halves
    Merge(a, temp, lo, mid, hi);
}

private static void Merge(int[] a, int[] temp, int lo, int mid, int hi) {
    int i = lo, j = mid + 1, k = lo;
    
    // Pick the smaller front element from either half
    while (i <= mid && j <= hi) {
        // Use <= to keep the sort stable (Left wins ties)
        if (a[i] <= a[j]) temp[k++] = a[i++];
        else temp[k++] = a[j++];
    }
    
    // Drain any leftover elements from the Left half
    while (i <= mid) temp[k++] = a[i++];
    // Drain any leftover elements from the Right half
    while (j <= hi) temp[k++] = a[j++];
    
    // Copy the merged range [lo..hi] back into the original array
    for (int t = lo; t <= hi; t++) {
        a[t] = temp[t];
    }
}
```

**Divide & Merge Drills:**
*   🟢 [LeetCode 88: Merge Sorted Array]
*   🟡 [LeetCode 148: Sort List]
*   🟡 [LeetCode 56: Merge Intervals]
*   🔴 [LeetCode 23: Merge k Sorted Lists]

---

## 🧪 Concrete Edge-Case Dry Runs

Walking through edge cases before your interviewer asks proves production-grade thinking:

1. **Empty or Single Element (`[]` or `[42]`):**
   * `lo = 0, hi = -1` (empty) or `lo = 0, hi = 0` (single).
   * In both Quicksort and Mergesort, the base-case guard `if lo >= hi: return` triggers immediately—zero swaps, zero buffer writes, zero out-of-bounds reads.
   * In Quickselect, `[]` throws an `ArgumentException` / `ValueError`, while `[42]` with `k = 1` hits `if lo == hi: return nums[lo]` and returns `42`.
2. **All Duplicates (`[5, 5, 5, 5]`):**
   * *Fixed-pivot Lomuto Quicksort:* Every element `5` is `>= 5`, so `store` stays at `0`. After swapping `a[0]` with `a[3]`, `p = 0`. The right subarray has `3` elements, then `2`, then `1` -> `O(N^2)` work!
   * *3-Way Quicksort:* `pivot = 5`, `lt = 0, i = 1, gt = 3`. Every element equals `5`, so `i` marches straight to `4` in one pass. Then `quicksort3way(0, -1)` and `quicksort3way(4, 3)` both hit `lo >= hi` and return immediately -> **`O(N)` total time**.
3. **Already Sorted (`[1, 2, 3, 4, 5]`):**
   * *Fixed-pivot Lomuto:* Picks `5`, puts `[1, 2, 3, 4]` on the left and nothing on the right—degrading to `O(N^2)`.
   * *Randomized Quicksort:* Picks a random index (e.g., `3`), splits into `[1, 2]` and `[4, 5]`, and maintains `O(N log N)` expected time.

---

## 🎙️ What to Say Out Loud (Interview Talk Track)

* **Justifying Randomized Pivot Selection:** *"If I always pick the last element as the pivot, an already-sorted input will force unbalanced `0` vs `N - 1` splits and degrade to `O(N^2)`. By swapping a random index into `hi` before partitioning, I guarantee `O(N log N)` expected time regardless of input order."*
* **Choosing Mergesort vs. Quicksort:** *"For an in-memory array where `O(1)` extra heap memory matters and stability isn't required, Randomized Quicksort has better cache locality than Mergesort. However, if we're sorting a linked list or need a strict `O(N log N)` worst-case guarantee and stability, I'll use Mergesort."*
* **Explaining Quickselect Complexity:** *"Because Quickselect only recurses into the half that contains `targetIdx` and discards the other half, the work shrinks geometrically: `N + N/2 + N/4 + ...`, which converges to `O(N)` average time with `O(1)` auxiliary buffer space."*

---

## 🧠 Explicit Complexity Deconstruction

| Algorithm | Time Complexity (Avg / Worst) | Auxiliary Space (Working Memory) | Output Space | Stability & Best Use Case |
| :--- | :--- | :--- | :--- | :--- |
| **⚡ Randomized Quicksort** | `O(N log N)` avg / `O(N^2)` worst | `O(log N)` avg recursion stack (`O(N)` worst) | `O(1)` (in-place) | ❌ Not stable. Best for general in-memory array sorting. |
| **🇳🇱 3-Way Quicksort** | `O(N log N)` avg (`O(N)` if few unique keys) / `O(N^2)` worst | `O(log N)` avg recursion stack | `O(1)` (in-place) | ❌ Not stable. Best when arrays have heavy duplicates. |
| **🎯 Quickselect** | `O(N)` avg / `O(N^2)` worst | `O(log N)` avg recursion stack (`O(1)` if iterative) | `O(1)` (returns single scalar) | ❌ Not stable. Best for Kth largest/smallest without full sort. |
| **🧬 Mergesort** | `O(N log N)` guaranteed (avg & worst) | `O(N)` temp buffer + `O(log N)` recursion stack | `O(1)` (modifies array in-place via buffer) | ✅ Stable. Best for linked lists, external sort, and strict worst-case bounds. |
