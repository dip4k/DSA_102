# 📚 WEEK 01: FOUNDATIONS I - COMPUTATIONAL THINKING
> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
> 
> 💡 **Instructor Note:** *This playbook is your complete, end-to-end companion for Week 1. Read it sequentially like a conversation with a senior mentor—we will build your intuition first, trace real numbers by hand, write production-grade C# and Python code, and practice exactly what to say out loud in a FAANG interview.*

---

## RAM, Big-O Complexity Analysis, Space Complexity, Recursion, Peak Finding

**Phase:** A (Foundations)  

---

## 🎯 Learning Objectives

By the end of this week, you and I will make sure you can:

1. ✅ **Reason with the RAM model** — Understand how memory addressing and primitive operations form the cost model behind every runtime analysis.
2. ✅ **Analyze time complexity rigorously** — Use Big-O notation to compare competing algorithms before writing a single line of production code.
3. ✅ **Separate space complexity components** — Distinguish between input space, auxiliary working space, output space, and recursive call-stack overhead.
4. ✅ **Master recursion from first principles** — Design rock-solid base cases, trace call stacks as they unwind, and spot exponential traps early.
5. ✅ **Solve peak finding in `O(log N)`** — Apply divide-and-conquer thinking to discard half of the search space on every step.
6. ✅ **Make deliberate time-space trade-offs** — Recognize when spending extra memory (like memoization) unlocks massive speedups, and when memory constraints forbid it.
7. ✅ **Communicate like a Senior Engineer** — Articulate complexity, edge cases, and trade-offs out loud with confidence during a 45-minute technical interview.

---

## 📖 WEEK 01 OVERVIEW

### Why This Week Matters

Week 1 builds the **mental foundation** for every algorithm you will ever write or review. Without a solid grasp of Big-O, you are guessing whether your code will survive production traffic. Without recursion intuition, divide-and-conquer, trees, graphs, and dynamic programming will feel like memorizing magic tricks instead of applying simple rules.

Here is how each day connects directly to real engineering and FAANG interviews:

- **Day 1 (RAM & Cost Model):** Explains why direct array indexing is instant while scanning a list scales with its length.
- **Day 2 (Big-O Complexity):** Lets you predict whether a solution will finish in 20 operations or 1 trillion operations on 1 million items—before you ever hit "Run."
- **Day 3 (Space Complexity):** Keeps your services from running out of RAM on memory-constrained devices or massive datasets, and teaches you when to trade memory for speed.
- **Day 4 (Recursion):** Trains you to break intimidating problems into smaller, identical subproblems—the backbone of trees, graphs, and sorting.
- **Day 5 (Peak Finding):** Shows you how divide-and-conquer turns an `O(N)` scan into an `O(log N)` search, even when the array is not globally sorted.

**Prerequisites:** None. We start from the ground up.

**What Comes Next:** In Week 2, we apply these tools to linear data structures (arrays, linked lists, and binary search) so you can evaluate data structure trade-offs effortlessly.

---

# 💻 DAY 1: RAM MODEL AND COST MODEL

## 🎓 Context: Why Analysis Matters

Imagine you are tasked with building a search feature for 1 billion records. Two engineers on your team propose different designs:

- **Design A** runs in `O(N)` time, taking roughly 1 billion operations per search.
- **Design B** runs in `O(log N)` time, taking roughly 30 operations per search.

If your server executes 1 billion operations per second, Design A takes **1 full second** for a single search—meaning just a handful of concurrent users will bring your service to its knees. Design B finishes in **0.00003 milliseconds** (30 nanoseconds), handling millions of queries effortlessly.

How do we predict that massive gap *before* we build and benchmark both systems? We use the **RAM (Random Access Machine) model** and **operation counting**.

### What is the RAM Model?

The RAM model is a simplified, hardware-independent blueprint of a computer that lets us compare algorithms fairly:

- **Memory as a numbered shelf:** Memory is a giant array of words, and your program can jump directly to any address in `O(1)` constant time.
- **Primitive operations cost 1 unit:** Simple CPU instructions—reading or writing a variable, arithmetic (`+`, `-`, `*`, `/`), comparisons (`==`, `<`, `>`), assignments, and function call/return overhead—each take 1 constant unit of time (`O(1)`).
- **The Cost Model:** Instead of measuring wall-clock milliseconds (which depend on your laptop's CPU or background apps), we count how many primitive operations an algorithm performs as a function of the input size `N`.

---

## 💡 Mental Model: RAM as a Magic Library

Think about how a physical library works compared to computer memory. In a physical library, if you want a book on the fifth floor, you have to walk up the stairs and down the aisles—the farther away the book is, the longer it takes.

Computer RAM works like a **magic library with a teleportation card catalog**. Whether a piece of data sits at memory address `0` or memory address `1,000,000,000`, looking it up takes the exact same single step.

| Model | Finding an Item | Reading an Item | Predictability |
| :--- | :--- | :--- | :--- |
| **Physical Library** | Walk down aisles (depends on physical distance) | Fixed time per page | Variable; depends on location |
| **RAM Model** | Direct address lookup (`O(1)` instant jump) | Fixed `O(1)` time per word | Uniform and predictable regardless of address |

> [!NOTE]
> Real hardware has CPU caches (L1/L2/L3) that make sequential memory access faster than random jumps. In Week 1, the RAM model intentionally abstracts away cache lines so you can master asymptotic growth first.

---

## 🔧 Mechanics: Cost Model and Operation Counting

Let's walk through three concrete examples in C# and Python and count the operations together so you can see exactly where `O(N)`, `O(N^2)`, and `O(log N)` come from.

### C# Example: Operation Counting

```csharp
using System;

public class CostModelExample
{
    // Example 1: Simple linear scan -> O(N) Time, O(1) Auxiliary Space
    public int LinearSum(int[] arr)
    {
        if (arr == null || arr.Length == 0)
            return 0; // Guard clause: 1 comparison + 1 return

        int sum = 0; // 1 operation (assignment)

        // Loop runs N times; each iteration performs a fixed number of O(1) ops:
        // 1. Check i < arr.Length
        // 2. Read arr[i] from memory
        // 3. Add sum + arr[i] and assign back to sum
        // 4. Increment i++
        for (int i = 0; i < arr.Length; i++)
        {
            sum += arr[i];
        }

        return sum; // 1 operation
    }
    // Total cost: roughly 5N + 4 operations.
    // As N grows large, the constant 5 and +4 fade into the background -> O(N).

    // Example 2: Nested loops -> O(N^2) Time, O(1) Auxiliary Space
    public int PairSum(int[] arr)
    {
        if (arr == null || arr.Length == 0)
            return 0;

        int count = 0;

        for (int i = 0; i < arr.Length; i++) // Outer loop: N iterations
        {
            for (int j = 0; j < arr.Length; j++) // Inner loop: N iterations per outer step
            {
                // Use long cast to prevent integer overflow when summing two large ints
                if ((long)arr[i] + arr[j] > 0)
                    count++;
            }
        }

        return count;
    }
    // Cost analysis: N outer steps * N inner steps * ~6 ops = ~6N^2 ops -> O(N^2).

    // Example 3: Binary search -> O(log N) Time, O(1) Auxiliary Space
    public bool BinarySearch(int[] arr, int target)
    {
        if (arr == null || arr.Length == 0)
            return false;

        int left = 0;
        int right = arr.Length - 1;

        // Each iteration cuts the remaining search range in half
        while (left <= right)
        {
            // Prevent (left + right) integer overflow on huge arrays
            int mid = left + (right - left) / 2;

            if (arr[mid] == target)
                return true;
            else if (arr[mid] < target)
                left = mid + 1;
            else
                right = mid - 1;
        }

        return false;
    }
    // Cost analysis: ~12 ops per iteration * log2(N) iterations -> O(log N).
}
```

### Python Example: Operation Counting

```python
def linear_sum(arr: list[int]) -> int:
    """Computes the sum of all elements in O(N) time and O(1) auxiliary space."""
    if not arr:
        return 0

    total = 0  # 1 operation (assignment)

    # Loop runs N times; each iteration performs constant work
    for num in arr:
        total += num  # Read, add, and write -> O(1) per iteration

    return total  # 1 operation


def pair_sum(arr: list[int]) -> int:
    """Counts ordered pairs whose sum is positive in O(N^2) time and O(1) space."""
    if not arr:
        return 0

    count = 0
    n = len(arr)

    # Nested loops: N * N iterations -> O(N^2) total operations
    for i in range(n):
        for j in range(n):
            if arr[i] + arr[j] > 0:
                count += 1

    return count


def binary_search(arr: list[int], target: int) -> bool:
    """Searches a sorted list in O(log N) time and O(1) auxiliary space."""
    if not arr:
        return False

    left, right = 0, len(arr) - 1

    while left <= right:
        # Compute midpoint cleanly
        mid = left + (right - left) // 2

        if arr[mid] == target:
            return True
        elif arr[mid] < target:
            left = mid + 1  # Discard left half including mid
        else:
            right = mid - 1  # Discard right half including mid

    return False
```

### Trace Table: Operation Counting for `LinearSum([10, 20, 30])`

Let's trace `LinearSum([10, 20, 30])` (`N = 3`) line by line so you can see how the `5N + 3` operation count adds up:

| Step | Statement / Action | Count | Cumulative Ops |
| :--- | :--- | :--- | :--- |
| 1 | `int sum = 0;` (initialize accumulator) | 1 | 1 |
| 2 | `int i = 0;` (loop setup) | 1 | 2 |
| 3 | `i < 3` (true), read `arr[0] = 10`, `sum = 0 + 10`, `i++` (now `1`) | 5 | 7 |
| 4 | `i < 3` (true), read `arr[1] = 20`, `sum = 10 + 20`, `i++` (now `2`) | 5 | 12 |
| 5 | `i < 3` (true), read `arr[2] = 30`, `sum = 30 + 30`, `i++` (now `3`) | 5 | 17 |
| 6 | `i < 3` (false, exits loop) | 1 | 18 |
| 7 | `return sum;` (returns `60`) | 1 | 19 |

Notice that for `N = 3`, we did `5(3) + 4 = 19` primitive operations. Whether we count `5N + 4` or `2N + 2`, the important part is that the work grows **linearly** with `N`.

---

## ⚠️ Common Failure Modes: Day 1

### Failure 1: Assuming Function Calls or Property Lookups Are Free

When people first count operations, they often ignore loop conditions, `arr.Length` lookups, or helper function calls. While each one is `O(1)`, forgetting them inside a tight loop can cause you to underestimate real-world runtime by 2x to 3x. Always remember that a loop condition runs `N + 1` times (once for every iteration, plus the final check that exits the loop).

### Failure 2: Obsessing Over Constant Multipliers

**WRONG mindset:** *"Algorithm 1 takes `5N + 2` operations and Algorithm 2 takes `5N + 10` operations, so Algorithm 2 is much worse."*

When `N = 1,000,000`, the difference between `5,000,002` and `5,000,010` operations is **8 operations**—less than a microsecond! Both algorithms are `O(N)`. Save your energy for distinguishing `O(N)` from `O(N^2)`—that is where real systems win or fail.

### Failure 3: Confusing Operation Count with Wall-Clock Seconds

Operation count is a property of the **algorithm**, completely independent of hardware. Real execution time equals `(Operation Count) * (Time per Operation)`. If you run `2,000,000` operations on a 1 billion ops/sec CPU, it takes 2 milliseconds; on a slower embedded chip, it might take 200 milliseconds. Big-O gives you a hardware-agnostic way to compare algorithms first.

---

## 📊 RAM Model Characteristics

| Property | Impact on Analysis | Notes |
| :--- | :--- | :--- |
| **Word size** | Fixed (32 or 64 bits) | Basic integers fit in a single word |
| **Access time** | Uniform `O(1)` | Address `0` and address `10^9` take the same time |
| **Memory hierarchy** | Abstracted away | Real CPUs use L1/L2/L3 caches (we keep the model simple here) |
| **Primitive ops** | Unit cost `O(1)` | Arithmetic, comparisons, and assignments cost 1 unit |
| **Portability** | Hardware-independent | Predictions hold across languages and CPUs |

---

## 💾 Real Systems: Why the RAM Model Matters

Consider a database query against a sorted index of 1 billion user IDs. Using the RAM model:
- A **linear scan** takes ~1 billion operations (~1 second at 1B ops/sec).
- A **binary search** takes ~30 operations (~30 nanoseconds).

That is a theoretical speedup of roughly **33 million times**. Even with real-world cache effects and disk/memory latency, binary search finishes in microseconds while a linear scan takes seconds—proving that the RAM model's predictions match production reality.

---

## 🎤 Interview Readiness: Day 1

### What to Say Out Loud

> *"Under the standard RAM model, every primitive operation—array indexing, comparison, and arithmetic—takes `O(1)` constant time. Because this loop visits each of the `N` elements once and performs a constant amount of work per element, the total runtime scales linearly as `O(N)`, and we only use a few local variables, so auxiliary space is `O(1)`."*

### Complexity Deconstruction (`LinearSum` & `BinarySearch`)

| Algorithm | Time Complexity | Auxiliary Space | Output Space |
| :--- | :--- | :--- | :--- |
| `LinearSum` | `O(N)` | `O(1)` (just `sum` and `i`) | `O(1)` (returns a single `int`) |
| `PairSum` | `O(N^2)` | `O(1)` (just `count`, `i`, `j`) | `O(1)` (returns a single `int`) |
| `BinarySearch` | `O(log N)` | `O(1)` (just `left`, `right`, `mid`) | `O(1)` (returns a single `bool`) |

### Concrete Edge-Case Dry Runs

1. **Empty Array (`arr = []`):**
   - `LinearSum([])`: Guard clause `arr.Length == 0` triggers immediately and returns `0` in `O(1)` time.
   - `BinarySearch([], 5)`: Guard clause returns `false` safely without accessing `arr[0]`.
2. **Single Element (`arr = [42]`):**
   - `LinearSum([42])`: Loop runs once (`i = 0`), adds `42`, returns `42`.
   - `BinarySearch([42], 42)`: `left = 0, right = 0, mid = 0`. `arr[0] == 42` -> returns `true`.
3. **Integer Overflow (`arr = [2_000_000_000, 2_000_000_000]`):**
   - In `PairSum`, adding two `int` values near `int.MaxValue` (`2,147,483,647`) wraps around to a negative number if done in 32-bit `int`! Casting `(long)arr[i] + arr[j]` prevents silent overflow.
   - In `BinarySearch`, `left + (right - left) / 2` avoids overflowing `(left + right)` when `left` and `right` are near `int.MaxValue`.

---

## 🎯 Key Takeaways: Day 1

1. ✅ **RAM model:** Treats memory as `O(1)` random-access words and primitive instructions as unit cost.
2. ✅ **Cost model:** Counts operations as a function of input size `N` rather than hardware-dependent seconds.
3. ✅ **Loops dominate:** Total runtime is driven by how many times your loops execute.
4. ✅ **Drop constants:** `5N + 4` and `2N + 1` both represent linear growth, `O(N)`.

---

## ✅ Day 1 Quiz

**Q1:** In the RAM model, accessing memory address `0` vs `1,000,000` takes:  
A) The same time (both `O(1)`) ✅  
B) Address `0` is faster  
C) Address `1,000,000` is faster  
D) Depends on the array length  

**Q2:** An operation count of `5N + 100` is classified in Big-O as:  
A) `O(5N)`  
B) `O(N)` ✅  
C) `O(100)`  
D) `O(5N + 100)`  

**Q3:** A single function call and return in the RAM model has:  
A) Zero cost  
B) `O(1)` cost ✅  
C) `O(N)` cost  
D) `O(log N)` cost  

---
# 📊 DAY 2: BIG-O ANALYSIS AND COMPLEXITY CLASSES

## 🎓 Context: Comparing Algorithms at Scale

Suppose your backend processes 1 million search queries per day and needs to sort a batch of 1 million items. You have two choices:
- **Bubble Sort (`O(N^2)`):** Roughly `1,000,000^2 = 1 trillion` operations. At 1 billion ops/sec, that takes **1,000 seconds (over 16 minutes)** for a single batch.
- **Merge Sort (`O(N log N)`):** Roughly `1,000,000 * 20 = 20 million` operations. At 1 billion ops/sec, that takes **0.02 seconds (20 milliseconds)**.

Big-O notation gives us the mathematical language to prove *why* Merge Sort crushes Bubble Sort as `N` grows, without ever running a benchmark.

### What is Big-O Notation?

Big-O measures the **worst-case upper bound** on how an algorithm's runtime grows as the input size `N` approaches infinity. Two simple rules govern Big-O simplification:
1. **Drop constant multipliers:** `5N` and `100N` are both `O(N)`.
2. **Drop lower-order terms:** `N^2 + 1000N + 50` is simply `O(N^2)`, because as `N` gets huge, `N^2` completely dwarfs `1000N`.

Here is the hierarchy of complexity classes from fastest to slowest:

| Rank | Notation | Name | Intuitive Feel | Classic Example |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `O(1)` | Constant | Instant, regardless of `N` | Array index lookup `arr[0]` |
| 2 | `O(log N)` | Logarithmic | Cuts problem in half each step | Binary search |
| 3 | `O(N)` | Linear | Touches each item once | Finding the maximum in an unsorted array |
| 4 | `O(N log N)` | Linearithmic | Splits and merges efficiently | Merge sort |
| 5 | `O(N^2)` | Quadratic | Compares every item to every other item | Nested loops / Bubble sort |
| 6 | `O(N^3)` | Cubic | Triple nested loops | Naive triplet sum |
| 7 | `O(2^N)` | Exponential | Doubles work for every `+1` in `N` | Naive recursive Fibonacci / Subsets |
| 8 | `O(N!)` | Factorial | Explodes combinatorially | Generating all permutations |

---

## 💡 Mental Model: Complexity as Growth Rate

Instead of memorizing formulas, feel how each class reacts when you **double `N`** (or increase `N` by 1):

- **`O(1)`:** Time stays flat.
- **`O(log N)`:** Time only increases by **1 extra step** when `N` doubles!
- **`O(N)`:** Time doubles when `N` doubles.
- **`O(N^2)`:** Time **quadruples** (`4x`) when `N` doubles.
- **`O(2^N)`:** Time **doubles** every time `N` increases by just `1`!

Look at how quickly those numbers diverge as `N` grows:

| `N` | `O(1)` | `O(log N)` | `O(N)` | `O(N log N)` | `O(N^2)` | `O(2^N)` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `10` | `1` | `3` | `10` | `33` | `100` | `1,024` |
| `100` | `1` | `7` | `100` | `664` | `10,000` | `~1.27 * 10^30` |
| `1,000` | `1` | `10` | `1,000` | `9,966` | `1,000,000` | `~1.07 * 10^301` |
| `1,000,000` | `1` | `20` | `1,000,000` | `~20,000,000` | `1,000,000,000,000` | Infeasible (heat death of universe) |

---

## 🔧 Mechanics: Big-O Analysis Examples

Let's examine complete, runnable implementations of all eight complexity classes in both C# and Python.

### C# Big-O Examples

```csharp
using System;
using System.Collections.Generic;

public class BigOExamples
{
    // 1. O(1) - Constant time
    public int GetFirst(int[] arr)
    {
        if (arr == null || arr.Length == 0)
            throw new ArgumentException("Array cannot be empty.", nameof(arr));

        return arr[0]; // Always 1 operation, regardless of N
    }

    // 2. O(log N) - Logarithmic time (Binary search)
    public bool BinarySearch(int[] arr, int target)
    {
        if (arr == null || arr.Length == 0)
            return false;

        int left = 0, right = arr.Length - 1;

        while (left <= right)
        {
            int mid = left + (right - left) / 2;
            if (arr[mid] == target) return true;
            else if (arr[mid] < target) left = mid + 1;
            else right = mid - 1;
        }

        return false;
    }

    // 3. O(N) - Linear time
    public int FindMax(int[] arr)
    {
        if (arr == null || arr.Length == 0)
            throw new ArgumentException("Array cannot be empty.", nameof(arr));

        int max = arr[0];
        for (int i = 1; i < arr.Length; i++)
        {
            if (arr[i] > max)
                max = arr[i];
        }

        return max;
    }

    // 4. O(N log N) - Linearithmic time (Merge Sort)
    public void MergeSort(int[] arr)
    {
        if (arr == null || arr.Length <= 1)
            return;

        MergeSortHelper(arr, 0, arr.Length - 1);
    }

    private void MergeSortHelper(int[] arr, int left, int right)
    {
        if (left >= right)
            return; // Base case: 1 element is already sorted

        int mid = left + (right - left) / 2;
        MergeSortHelper(arr, left, mid);        // Sort left half
        MergeSortHelper(arr, mid + 1, right);   // Sort right half
        Merge(arr, left, mid, right);           // Merge sorted halves in O(N)
    }

    private void Merge(int[] arr, int left, int mid, int right)
    {
        int leftLen = mid - left + 1;
        int rightLen = right - mid;

        // Allocate temporary buffers for the two sorted halves
        int[] leftArr = new int[leftLen];
        int[] rightArr = new int[rightLen];

        Array.Copy(arr, left, leftArr, 0, leftLen);
        Array.Copy(arr, mid + 1, rightArr, 0, rightLen);

        int i = 0, j = 0, k = left;

        // Pick the smaller front element from either half
        while (i < leftLen && j < rightLen)
        {
            if (leftArr[i] <= rightArr[j])
                arr[k++] = leftArr[i++];
            else
                arr[k++] = rightArr[j++];
        }

        // Copy any leftover elements
        while (i < leftLen)
            arr[k++] = leftArr[i++];

        while (j < rightLen)
            arr[k++] = rightArr[j++];
    }

    // 5. O(N^2) - Quadratic time (Nested loops)
    public int CountPairs(int[] arr)
    {
        if (arr == null || arr.Length == 0)
            return 0;

        int count = 0;
        for (int i = 0; i < arr.Length; i++)
        {
            for (int j = 0; j < arr.Length; j++)
            {
                if ((long)arr[i] + arr[j] == 0)
                    count++;
            }
        }

        return count;
    }

    // 6. O(N^3) - Cubic time (Triple nested loops)
    public int CountTriplets(int[] arr)
    {
        if (arr == null || arr.Length == 0)
            return 0;

        int count = 0;
        for (int i = 0; i < arr.Length; i++)
        {
            for (int j = 0; j < arr.Length; j++)
            {
                for (int k = 0; k < arr.Length; k++)
                {
                    if ((long)arr[i] + arr[j] + arr[k] == 0)
                        count++;
                }
            }
        }

        return count;
    }

    // 7. O(2^N) - Exponential time (Naive Fibonacci)
    public long Fibonacci(int n)
    {
        if (n < 0)
            throw new ArgumentOutOfRangeException(nameof(n), "n must be non-negative.");
        if (n <= 1)
            return n;

        return Fibonacci(n - 1) + Fibonacci(n - 2);
    }

    // 8. O(N! * N) - Factorial time (Permutations)
    public void GeneratePermutations(List<int> nums, int start = 0)
    {
        if (nums == null || nums.Count == 0)
            return;

        // Base case: all positions fixed; print and return immediately
        if (start == nums.Count - 1)
        {
            Console.WriteLine(string.Join(",", nums));
            return;
        }

        for (int i = start; i < nums.Count; i++)
        {
            Swap(nums, start, i);                  // Choose element i for position 'start'
            GeneratePermutations(nums, start + 1); // Recurse on remaining suffix
            Swap(nums, start, i);                  // Backtrack to restore original order
        }
    }

    private void Swap(List<int> nums, int i, int j)
    {
        if (i == j) return;
        int temp = nums[i];
        nums[i] = nums[j];
        nums[j] = temp;
    }
}
```

### Python Big-O Examples

```python
def get_first(arr: list[int]) -> int:
    """O(1) - Constant time lookup regardless of input size."""
    if not arr:
        raise ValueError("Array cannot be empty")
    return arr[0]


def binary_search_big_o(arr: list[int], target: int) -> bool:
    """O(log N) - Halves the search space on every step."""
    if not arr:
        return False

    left, right = 0, len(arr) - 1

    while left <= right:
        mid = left + (right - left) // 2
        if arr[mid] == target:
            return True
        elif arr[mid] < target:
            left = mid + 1
        else:
            right = mid - 1

    return False


def find_max(arr: list[int]) -> int:
    """O(N) - Scans every element once to track the maximum."""
    if not arr:
        raise ValueError("Array cannot be empty")

    max_val = arr[0]
    for num in arr[1:]:
        if num > max_val:
            max_val = num
    return max_val


def merge_sort(arr: list[int], left: int = 0, right: int | None = None) -> None:
    """O(N log N) - Divide and conquer sort."""
    if len(arr) <= 1:
        return
    if right is None:
        right = len(arr) - 1
    if left >= right:
        return

    mid = left + (right - left) // 2
    merge_sort(arr, left, mid)       # Sort left half
    merge_sort(arr, mid + 1, right)  # Sort right half
    _merge(arr, left, mid, right)    # Merge in O(N) time


def _merge(arr: list[int], left: int, mid: int, right: int) -> None:
    """Merges two sorted subarrays arr[left..mid] and arr[mid+1..right]."""
    left_part = arr[left : mid + 1]
    right_part = arr[mid + 1 : right + 1]

    i = j = 0
    k = left

    while i < len(left_part) and j < len(right_part):
        if left_part[i] <= right_part[j]:
            arr[k] = left_part[i]
            i += 1
        else:
            arr[k] = right_part[j]
            j += 1
        k += 1

    # Copy any remaining elements
    while i < len(left_part):
        arr[k] = left_part[i]
        i += 1
        k += 1

    while j < len(right_part):
        arr[k] = right_part[j]
        j += 1
        k += 1


def count_pairs(arr: list[int]) -> int:
    """O(N^2) - Two nested loops over the array."""
    count = 0
    for i in range(len(arr)):
        for j in range(len(arr)):
            if arr[i] + arr[j] == 0:
                count += 1
    return count


def count_triplets(arr: list[int]) -> int:
    """O(N^3) - Three nested loops over the array."""
    count = 0
    n = len(arr)
    for i in range(n):
        for j in range(n):
            for k in range(n):
                if arr[i] + arr[j] + arr[k] == 0:
                    count += 1
    return count


def fibonacci_exp(n: int) -> int:
    """O(2^N) - Exponential time due to overlapping subproblems."""
    if n < 0:
        raise ValueError("n must be non-negative")
    if n <= 1:
        return n
    return fibonacci_exp(n - 1) + fibonacci_exp(n - 2)


def generate_permutations(nums: list[int], start: int = 0) -> None:
    """O(N! * N) - Generates and prints all permutations."""
    if not nums:
        return
    if start == len(nums) - 1:
        print(",".join(map(str, nums)))
        return

    for i in range(start, len(nums)):
        nums[start], nums[i] = nums[i], nums[start]
        generate_permutations(nums, start + 1)
        nums[start], nums[i] = nums[i], nums[start]  # Backtrack
```

### Trace Table: Binary Search vs. Linear Search Speedup

| Array Size (`N`) | Linear Search (`O(N)` avg) | Binary Search (`O(log N)` worst) | Speedup Ratio |
| :--- | :--- | :--- | :--- |
| `1,000` | `500` ops | `10` ops | `50x` |
| `10,000` | `5,000` ops | `13` ops | `385x` |
| `100,000` | `50,000` ops | `17` ops | `2,941x` |
| `1,000,000` | `500,000` ops | `20` ops | `25,000x` |
| `1,000,000,000` | `500,000,000` ops | `30` ops | `16.7 Million x` |

---

## ⚠️ Common Failure Modes: Day 2

### Failure 1: Confusing Best-Case (`Big-Omega`) with Worst-Case (`Big-O`)

If you scan an array for a target and return early when you find it, the **best case** is `O(1)` (when the target is at index `0`). However, interviews almost always ask for **Big-O**, which is the **worst-case** upper bound: `O(N)` when the target is at the very end or missing altogether. Always state clearly: *"Worst-case is `O(N)`, though best-case is `O(1)` if we hit early."*

### Failure 2: Multiplying Sequential Steps Instead of Adding Them

When steps happen **one after another** (sequentially), you **add** their complexities and keep the dominant term:
- Sort (`O(N log N)`) followed by Binary Search (`O(log N)`) -> `O(N log N + log N) = O(N log N)`.

When one step happens **inside** another (nested), you **multiply** them:
- For each of `N` elements, run Binary Search (`O(log N)`) -> `O(N * log N) = O(N log N)`.

### Failure 3: Ignoring Recursion Depth in Complexity

A recursive function that calls itself once with `n - 1` does not have `O(1)` runtime just because there is no `for` loop! It creates a chain of `N` calls, each doing `O(1)` work, for a total of `O(N)` time and `O(N)` call-stack space.

---

## 📊 Big-O Complexity Chart

| Notation | Name | Example | `N = 1K` | `N = 1M` | `N = 1B` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `O(1)` | Constant | Array lookup | `1` | `1` | `1` |
| `O(log N)` | Logarithmic | Binary search | `10` | `20` | `30` |
| `O(N)` | Linear | Array scan | `1K` | `1M` | `1B` |
| `O(N log N)` | Linearithmic | Merge sort | `10K` | `20M` | `30B` |
| `O(N^2)` | Quadratic | Bubble sort | `1M` | `1T` | `10^18` |
| `O(N^3)` | Cubic | Triple nested loops | `1B` | `10^18` | `10^27` |
| `O(2^N)` | Exponential | Subset enumeration | `~10^301` | Impossible | Impossible |
| `O(N!)` | Factorial | Permutations | `~10^2567` | Impossible | Impossible |

---

## 💾 Real Systems: Algorithm Choice Impact

Think about indexing 1 billion web pages in a search engine. Choosing an `O(N^2)` sort requires roughly `10^18` operations—taking days or weeks of compute. Choosing an `O(N log N)` sort drops that to ~30 billion operations, finishing in hours or minutes on distributed workers. Picking the right complexity class is often the difference between a viable product and a system that never finishes.

---

## 🎤 Interview Readiness: Day 2

### What to Say Out Loud

> *"Since we sort the input first in `O(N log N)` and then perform a single `O(N)` pass, these steps are sequential, so the dominant `O(N log N)` term governs our overall time complexity. For space, Merge Sort allocates temporary arrays of size `N`, giving us `O(N)` auxiliary space."*

### Complexity Deconstruction (Day 2 Algorithms)

| Algorithm | Time Complexity | Auxiliary Space | Output Space |
| :--- | :--- | :--- | :--- |
| `GetFirst` | `O(1)` | `O(1)` | `O(1)` |
| `FindMax` | `O(N)` | `O(1)` | `O(1)` |
| `MergeSort` | `O(N log N)` | `O(N)` (temp merge arrays + `O(log N)` stack) | `O(1)` (sorts in-place) |
| `CountPairs` | `O(N^2)` | `O(1)` | `O(1)` |
| `GeneratePermutations` | `O(N! * N)` | `O(N)` (recursion stack depth `N`) | `O(1)` (prints directly; `O(N! * N)` if stored) |

### Concrete Edge-Case Dry Runs

1. **Empty or Single-Element Array (`arr = []` or `[7]`):**
   - `MergeSort([])` and `MergeSort([7])`: The guard `arr.Length <= 1` returns immediately in `O(1)` without allocating any temporary arrays.
   - `GetFirst([])` and `FindMax([])`: Throw `ArgumentException` cleanly rather than crashing with `IndexOutOfRangeException`.
2. **Duplicates / All Equal Elements (`arr = [2, 2, 2]`):**
   - `MergeSort([2, 2, 2])`: `leftArr[i] <= rightArr[j]` preserves stability (relative order of equal elements) and sorts cleanly in `O(N log N)`.
   - `CountPairs([2, 2, 2])`: No pair sums to `0`, returns `0`.
3. **Integer Overflow (`arr = [int.MaxValue, int.MaxValue]`):**
   - `CountPairs` casts `(long)arr[i] + arr[j]` so two large positive integers never wrap around to `0` or a negative number.

---

## 🎯 Key Takeaways: Day 2

1. ✅ **Big-O:** Measures the worst-case upper bound as `N` grows.
2. ✅ **Drop constants and lower terms:** Keep only the fastest-growing term.
3. ✅ **Add vs. Multiply:** Sequential steps add (take the max); nested steps multiply.
4. ✅ **Complexity classes:** Know `O(1) < O(log N) < O(N) < O(N log N) < O(N^2) < O(2^N) < O(N!)` cold.

---

## ✅ Day 2 Quiz

**Q1:** `O(2N + 100)` simplifies to:  
A) `O(2N)`  
B) `O(N)` ✅  
C) `O(100)`  
D) `O(2N + 100)`  

**Q2:** For `N = 1,000,000`, which complexity is fastest?  
A) `O(N)` = 1M ops  
B) `O(N log N)` = 20M ops  
C) `O(N^2)` = 1T ops  
D) `O(log N)` = 20 ops ✅  

**Q3:** Sequential operations `O(N)` followed by `O(N^2)` simplify to:  
A) `O(N + N^2) = O(N^2)` ✅  
B) `O(N * N^2) = O(N^3)`  
C) `O(N^3)`  
D) `O(N)`  

---
# 💾 DAY 3: SPACE COMPLEXITY AND TRADE-OFFS

## 🎓 Context: Memory Constraints

Imagine a mobile app processing 100,000 sensor readings on a device with 512 MB of RAM:
- **Algorithm A** uses `O(N)` extra space: `100,000 * 32 bytes ≈ 3.2 MB`—fits comfortably!
- **Algorithm B** uses `O(N^2)` extra space: `100,000^2 * 32 bytes ≈ 320 GB`—instant out-of-memory crash!

Even when an algorithm is fast, memory limits can disqualify it. Understanding space complexity also unlocks **time-space trade-offs**: knowing when spending a little extra RAM can turn an unusable `O(2^N)` algorithm into an instant `O(N)` one.

### What is Space Complexity?

In interviews, you should always distinguish between three components of memory usage:

- **Input Space:** The memory already occupied by the caller's input (for example, an `int[]` of size `N` takes `O(N)` space).
- **Auxiliary Space:** The extra temporary working memory your algorithm allocates (variables, hash maps, helper arrays, and the **recursion call stack**). When an interviewer asks *"What is the space complexity?"*, they almost always mean **auxiliary space**.
- **Output Space:** Memory allocated specifically to hold the returned result (e.g., returning a new array of size `N`).

```text
Total Memory = Input Space + Auxiliary Space (Working Memory + Call Stack) + Output Space
```

---

## 💡 Mental Model: Space as Storage Costs

Think of memory like renting storage units for `N = 1,000,000` integers (4 bytes each):

| Space Class | Concrete Example | Memory Footprint (`N = 1M`) | Practical Cost |
| :--- | :--- | :--- | :--- |
| **`O(1)`** | A few local variables (`left`, `right`, `temp`) | ~12 bytes | Negligible (free) |
| **`O(log N)`** | Recursive binary search call stack (20 frames * ~64B) | ~1.3 KB | Negligible |
| **`O(N)`** | A helper array or hash set of size `N` | ~4 MB | Moderate (usually fine) |
| **`O(N^2)`** | An `N x N` 2D matrix | ~4 TB | Impossible on a single machine |

---

## 🔧 Mechanics: Space Analysis Examples

### C# Space Complexity Examples

```csharp
using System;

public class SpaceComplexityExamples
{
    // 1. O(1) Auxiliary Space - In-place array reversal
    public void ReverseArray(int[] arr)
    {
        if (arr == null || arr.Length <= 1)
            return;

        int left = 0, right = arr.Length - 1;

        while (left < right)
        {
            // Swap in place using a single temporary variable
            int temp = arr[left];
            arr[left] = arr[right];
            arr[right] = temp;

            left++;
            right--;
        }
    }
    // Auxiliary space: O(1) (only 3 ints: left, right, temp)

    // 2. O(N) Output Space - Copying an array
    public int[] CopyArray(int[] original)
    {
        if (original == null)
            return Array.Empty<int>();

        int[] copy = new int[original.Length]; // O(N) output allocation
        for (int i = 0; i < original.Length; i++)
            copy[i] = original[i];

        return copy;
    }

    // 3. O(log N) Auxiliary Space - Recursive binary search (call stack)
    public bool BinarySearchRecursive(int[] arr, int target, int left, int right)
    {
        if (arr == null || arr.Length == 0 || left > right)
            return false;

        int mid = left + (right - left) / 2;
        if (arr[mid] == target)
            return true;
        else if (arr[mid] < target)
            return BinarySearchRecursive(arr, target, mid + 1, right);
        else
            return BinarySearchRecursive(arr, target, left, mid - 1);
    }
    // Auxiliary space: O(log N) because up to log2(N) stack frames are active at once.

    // 4. O(N^2) Output Space - 2D matrix
    public int[,] CreateMatrix(int n)
    {
        if (n <= 0)
            return new int[0, 0];

        int[,] matrix = new int[n, n]; // n * n = O(N^2) space
        for (int i = 0; i < n; i++)
            for (int j = 0; j < n; j++)
                matrix[i, j] = i + j;

        return matrix;
    }

    // 5. O(N) Auxiliary Space - Memoization (Trading space for speed)
    public long FibonacciWithMemo(int n)
    {
        if (n < 0)
            throw new ArgumentOutOfRangeException(nameof(n), "n must be non-negative.");
        if (n <= 1)
            return n;

        long[] memo = new long[n + 1];
        Array.Fill(memo, -1);

        long ComputeFib(int k)
        {
            if (k <= 1) return k;
            if (memo[k] != -1) return memo[k]; // Return cached result in O(1)

            memo[k] = ComputeFib(k - 1) + ComputeFib(k - 2);
            return memo[k];
        }

        return ComputeFib(n);
    }
    // Time drops from O(2^N) -> O(N).
    // Auxiliary space is O(N) for the memo array + O(N) call stack = O(N).
}
```

### Python Space Complexity Examples

```python
def reverse_array(arr: list[int]) -> None:
    """O(1) auxiliary space - swaps elements in place."""
    if len(arr) <= 1:
        return

    left, right = 0, len(arr) - 1
    while left < right:
        arr[left], arr[right] = arr[right], arr[left]
        left += 1
        right -= 1


def copy_array(original: list[int]) -> list[int]:
    """O(N) output space - allocates a new list of size N."""
    return [x for x in original]


def binary_search_recursive(arr: list[int], target: int, left: int, right: int) -> bool:
    """O(log N) auxiliary space due to recursive call stack depth."""
    if not arr or left > right:
        return False

    mid = left + (right - left) // 2
    if arr[mid] == target:
        return True
    elif arr[mid] < target:
        return binary_search_recursive(arr, target, mid + 1, right)
    else:
        return binary_search_recursive(arr, target, left, mid - 1)


def create_matrix(n: int) -> list[list[int]]:
    """O(N^2) output space - allocates an N x N 2D grid."""
    if n <= 0:
        return []
    return [[i + j for j in range(n)] for i in range(n)]


def fibonacci_with_memo(n: int) -> int:
    """Trades O(N) auxiliary space for O(N) time by caching subproblems."""
    if n < 0:
        raise ValueError("n must be non-negative")
    if n <= 1:
        return n

    memo = [-1] * (n + 1)

    def compute_fib(k: int) -> int:
        if k <= 1:
            return k
        if memo[k] != -1:
            return memo[k]

        memo[k] = compute_fib(k - 1) + compute_fib(k - 2)
        return memo[k]

    return compute_fib(n)
```

### Space Breakdown: Recursive `BinarySearch(arr, target, 0, 1023)`

Let's look closely at what sits in memory during a recursive binary search on an array of `1,024` integers (`N = 1024`), where each call frame takes ~64 bytes (return address + parameters + `mid`):

| Memory Component | Calculation (`N = 1,024`) | Footprint | Complexity Class |
| :--- | :--- | :--- | :--- |
| **Input Space (`arr`)** | `1,024 * 4 bytes` | `4,096 bytes` (~4 KB) | `O(N)` |
| **Auxiliary Call Stack** | `log2(1,024) = 10 frames * 64 bytes` | `640 bytes` (~0.64 KB) | `O(log N)` |
| **Local Variables** | Negligible (included in frame) | `~0` extra | `O(1)` |
| **Total Memory** | `4,096 + 640 bytes` | `~4.74 KB` | `O(N)` (dominated by input) |

Notice the crucial distinction: **auxiliary (call-stack) space is `O(log N)`**, while **total memory including the input array is `O(N)`**. If `N = 1 billion`, the input array takes `4 GB`, while the call stack is still only `30 * 64 = 1.9 KB`!

---

## ⚠️ Common Failure Modes: Day 3

### Failure 1: Mixing Up Input Space and Auxiliary Space

If you say *"ReverseArray uses `O(N)` space because the array has `N` elements,"* an interviewer will correct you. Always clarify: *"Auxiliary space is `O(1)` because we mutate in place, while total space including the caller's input is `O(N)`."*

### Failure 2: Ignoring the Recursion Call Stack

A recursive function with no extra arrays or lists does **not** use `O(1)` auxiliary space. Every active recursive call pushes a frame onto the thread's call stack. If your recursion goes `N` levels deep (like `Factorial(N)`), that is `O(N)` auxiliary space—and if `N` is `100,000`, it will crash with a `StackOverflowException`.

### Failure 3: Missing Time-Space Trade-Offs

Do not treat `O(1)` space as automatically superior if it forces `O(2^N)` time. Caching subproblems with an `O(N)` memoization array turns exponential Fibonacci (`O(2^N)`) into linear time (`O(N)`). In modern backend systems, trading a few megabytes of RAM to cut latency from minutes to microseconds is almost always the right call.

---

## 📊 Space Complexity Comparison

| Algorithm | Time | Auxiliary Space | Trade-off |
| :--- | :--- | :--- | :--- |
| Bubble Sort | `O(N^2)` | `O(1)` | Slow, but zero extra memory |
| Merge Sort | `O(N log N)` | `O(N)` | Fast, needs temporary merge buffer |
| Fibonacci (Naive) | `O(2^N)` | `O(N)` call stack | Both slow and uses stack space |
| Fibonacci (Memoized) | `O(N)` | `O(N)` | Trades `O(N)` array for massive speedup |
| Binary Search (Iterative) | `O(log N)` | `O(1)` | Fast and zero stack overhead |
| Hash Table Lookup | `O(1)` avg | `O(N)` | Trades `O(N)` memory for instant lookups |

---

## 💾 Real Systems: Cache Optimization & Paging

Space complexity does not just affect whether your program fits in RAM—it directly impacts speed. When an algorithm stays in `O(1)` or small `O(N)` space, its working data often fits inside the CPU's L1/L2 cache (nanosecond access). Once an `O(N^2)` structure exceeds physical RAM, the operating system starts paging memory to disk, making every access **1,000x to 100,000x slower**.

---

## 🎤 Interview Readiness: Day 3

### What to Say Out Loud

> *"The recursive solution takes `O(log N)` auxiliary space for the call stack. If we want to eliminate that stack overhead entirely—say, for an embedded environment or huge `N`—we can convert it to an iterative `while` loop, bringing auxiliary space down to strict `O(1)`."*

### Complexity Deconstruction (Day 3 Algorithms)

| Algorithm | Time Complexity | Auxiliary Space | Output Space |
| :--- | :--- | :--- | :--- |
| `ReverseArray` | `O(N)` | `O(1)` | `O(1)` (in-place) |
| `CopyArray` | `O(N)` | `O(1)` (loop index) | `O(N)` (new array) |
| `BinarySearchRecursive` | `O(log N)` | `O(log N)` (call stack) | `O(1)` |
| `CreateMatrix` | `O(N^2)` | `O(1)` (loop indices) | `O(N^2)` (`N x N` grid) |
| `FibonacciWithMemo` | `O(N)` | `O(N)` (memo array + stack) | `O(1)` |

### Concrete Edge-Case Dry Runs

1. **Empty or Single-Element Array (`ReverseArray([])` / `ReverseArray([5])`):**
   - Guard `arr.Length <= 1` returns immediately without entering the loop.
2. **Even vs. Odd Length (`ReverseArray([1, 2, 3, 4])` vs. `[1, 2, 3]`):**
   - Even: swaps `(1, 4)` -> `left=1, right=2`; swaps `(2, 3)` -> `left=2, right=1` -> loop terminates.
   - Odd: swaps `(1, 3)` -> `left=1, right=1` -> `left < right` is false -> middle element stays put.
3. **Large `n` in `FibonacciWithMemo(n)`:**
   - Using `long` in C# handles up to `Fibonacci(92)` (`7,540,113,804,746,346,429`) before `long.MaxValue` overflows.

---

## 🎯 Key Takeaways: Day 3

1. ✅ **Separate space types:** Always distinguish Input Space, Auxiliary Space (working memory + call stack), and Output Space.
2. ✅ **Call stack counts:** Every active recursive frame consumes memory; depth `D` means `O(D)` auxiliary space.
3. ✅ **Trade memory for speed:** Memoization and hash tables trade `O(N)` space to unlock `O(N)` or `O(1)` time.

---

## ✅ Day 3 Quiz

**Q1:** Auxiliary space complexity of recursive binary search on 1 billion items is:  
A) `O(1)`  
B) `O(N)`  
C) `O(log N)` ✅  
D) `O(N^2)`  

**Q2:** An algorithm with `O(N)` time and `O(N^2)` space is:  
A) Fast and memory efficient  
B) Fast, but memory inefficient ✅  
C) Slow and memory inefficient  
D) Ideal for a 1-billion-item array  

**Q3:** Memoization trades:  
A) Space (extra memory) for speed (`O(2^N) -> O(N)`) ✅  
B) Speed for less memory  
C) Nothing, it is just slower  
D) Correctness for speed  

---
# 🔄 DAY 4: RECURSION - THEORY AND PRACTICE

## 🎓 Context: Divide-and-Conquer Thinking

Suppose you need to compute `N!`. You can write a simple `for` loop (`O(N)` time, `O(1)` space), or you can write a recursive function (`O(N)` time, `O(N)` space). For a simple factorial, the loop is actually slightly cheaper in memory. So why do we practice recursion?

Because real interview problems—tree traversals, Merge Sort, Quick Sort, backtracking, and graph DFS—cannot be solved cleanly without thinking recursively. Recursion trains you to **trust the smaller subproblem**: solve one small piece of the puzzle, assume the recursive call handles the rest, and combine the result.

### What is Recursion?

Every valid recursive function has two mandatory parts:
1. **Base Case:** The smallest, trivial input where you know the answer immediately without making another recursive call. Without a base case, your function loops forever until it crashes with a `StackOverflowException`.
2. **Recursive Case:** A step that shrinks the problem toward the base case and calls the function on that smaller input.

Let's trace `Factorial(4)` down and back up:

- `Factorial(4)` calls `4 * Factorial(3)`
  - `Factorial(3)` calls `3 * Factorial(2)`
    - `Factorial(2)` calls `2 * Factorial(1)`
      - `Factorial(1)` hits the base case and returns `1`
    - `Factorial(2)` returns `2 * 1 = 2`
  - `Factorial(3)` returns `3 * 2 = 6`
- `Factorial(4)` returns `4 * 6 = 24`

---

## 💡 Mental Model: Recursion as Russian Nesting Dolls

Think of recursion like opening a set of Russian nesting dolls:
- **Unpacking (Recursing down):** You open the largest doll (`N = 4`), find a smaller doll inside (`N = 3`), open that, and keep going until you reach the tiny solid doll (`N = 1`) that cannot be opened. That solid doll is your **base case**.
- **Reassembling (Unwinding back up):** Once you hit the solid doll, you take its value and hand it back up to each outer doll, multiplying or combining results at every level until the outermost doll has the final answer.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef dollLarge fill:#e1f5fe,stroke:#0288d1,stroke-width:2px,color:#01579b
    classDef dollMed fill:#b3e5fc,stroke:#0288d1,stroke-width:2px,color:#01579b
    classDef dollSmall fill:#81d4fa,stroke:#0288d1,stroke-width:2px,color:#01579b
    classDef baseDoll fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20

    D4["🪆 Factorial(4)<br/>Waits for 4 * Factorial(3)"]:::dollLarge
    D3["🪆 Factorial(3)<br/>Waits for 3 * Factorial(2)"]:::dollMed
    D2["🪆 Factorial(2)<br/>Waits for 2 * Factorial(1)"]:::dollSmall
    D1["🛑 Base Case: Factorial(1)<br/>Returns 1"]:::baseDoll

    D4 -->|"Unpack (n-1)"| D3
    D3 -->|"Unpack (n-1)"| D2
    D2 -->|"Unpack (n-1)"| D1
    D1 -->|"Returns 1"| D2
    D2 -->|"Returns 2"| D3
    D3 -->|"Returns 6 -&gt; Final: 24"| D4
```

---

## 🔧 Mechanics: Recursion Implementation

### Visualizing Exponential Overlap in `Fibonacci(4)`

When a function makes **two** recursive calls on overlapping inputs (like `Fibonacci(n - 1) + Fibonacci(n - 2)`), the call tree branches outward. Look at how `fib(2)` and `fib(1)` are recomputed multiple times for `fib(4)`:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef root fill:#e1f5fe,stroke:#0288d1,stroke-width:2px,color:#01579b
    classDef overlap fill:#fff3e0,stroke:#ef6c00,stroke-width:2px,color:#e65100
    classDef base fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20

    F4["fib(4) = 3"]:::root
    F3["fib(3) = 2"]:::root
    F2A["fib(2) = 1 (repeated)"]:::overlap
    F2B["fib(2) = 1 (repeated)"]:::overlap
    F1A["🛑 fib(1) = 1"]:::base
    F1B["🛑 fib(1) = 1"]:::base
    F0A["🛑 fib(0) = 0"]:::base
    F1C["🛑 fib(1) = 1"]:::base
    F0B["🛑 fib(0) = 0"]:::base

    F4 --> F3
    F4 --> F2B
    F3 --> F2A
    F3 --> F1B
    F2A --> F1A
    F2A --> F0A
    F2B --> F1C
    F2B --> F0B
```

### C# Recursion Examples

```csharp
using System;

public class RecursionExamples
{
    // 1. Factorial - Single linear recursion: O(N) Time, O(N) Auxiliary Stack Space
    public long Factorial(int n)
    {
        if (n < 0)
            throw new ArgumentOutOfRangeException(nameof(n), "n must be non-negative.");
        if (n <= 1)
            return 1; // Base case: 0! = 1 and 1! = 1

        return n * Factorial(n - 1);
    }

    // 2. Naive Fibonacci - Branching recursion: O(2^N) Time, O(N) Auxiliary Stack Space
    public long Fibonacci(int n)
    {
        if (n < 0)
            throw new ArgumentOutOfRangeException(nameof(n), "n must be non-negative.");
        if (n <= 1)
            return n; // Base cases: fib(0) = 0, fib(1) = 1

        return Fibonacci(n - 1) + Fibonacci(n - 2);
    }

    // 3. Recursive Binary Search: O(log N) Time, O(log N) Auxiliary Stack Space
    public bool BinarySearchRecursive(int[] arr, int target, int left, int right)
    {
        if (arr == null || arr.Length == 0 || left > right)
            return false; // Base case: empty range

        int mid = left + (right - left) / 2;
        if (arr[mid] == target)
            return true;

        if (arr[mid] < target)
            return BinarySearchRecursive(arr, target, mid + 1, right);
        else
            return BinarySearchRecursive(arr, target, left, mid - 1);
    }

    // 4. Merge Sort - Divide and Conquer: O(N log N) Time, O(N) Auxiliary Space
    public void MergeSort(int[] arr)
    {
        if (arr == null || arr.Length <= 1)
            return;

        MergeSortRange(arr, 0, arr.Length - 1);
    }

    private void MergeSortRange(int[] arr, int left, int right)
    {
        if (left >= right)
            return; // Base case: single element is already sorted

        int mid = left + (right - left) / 2;
        MergeSortRange(arr, left, mid);      // Recursively sort left half
        MergeSortRange(arr, mid + 1, right); // Recursively sort right half
        Merge(arr, left, mid, right);        // Combine the two sorted halves
    }

    private void Merge(int[] arr, int left, int mid, int right)
    {
        int leftLen = mid - left + 1;
        int rightLen = right - mid;

        int[] leftTemp = new int[leftLen];
        int[] rightTemp = new int[rightLen];

        Array.Copy(arr, left, leftTemp, 0, leftLen);
        Array.Copy(arr, mid + 1, rightTemp, 0, rightLen);

        int i = 0, j = 0, k = left;

        while (i < leftLen && j < rightLen)
        {
            if (leftTemp[i] <= rightTemp[j])
                arr[k++] = leftTemp[i++];
            else
                arr[k++] = rightTemp[j++];
        }

        while (i < leftLen)
            arr[k++] = leftTemp[i++];

        while (j < rightLen)
            arr[k++] = rightTemp[j++];
    }

    // 5. Sum Array - Linear recursion: O(N) Time, O(N) Auxiliary Stack Space
    public int SumArray(int[] arr, int index = 0)
    {
        if (arr == null || index >= arr.Length)
            return 0; // Base case: past the end of the array

        return arr[index] + SumArray(arr, index + 1);
    }
}
```

### Python Recursion Examples

```python
def factorial(n: int) -> int:
    """Computes N! recursively in O(N) time and O(N) call-stack space."""
    if n < 0:
        raise ValueError("n must be non-negative")
    if n <= 1:
        return 1

    return n * factorial(n - 1)


def fibonacci_recursive(n: int) -> int:
    """Computes the Nth Fibonacci number in O(2^N) time and O(N) stack space."""
    if n < 0:
        raise ValueError("n must be non-negative")
    if n <= 1:
        return n
    return fibonacci_recursive(n - 1) + fibonacci_recursive(n - 2)


def binary_search_rec(arr: list[int], target: int, left: int, right: int) -> bool:
    """Logarithmic recursion: O(log N) time and O(log N) call-stack space."""
    if not arr or left > right:
        return False

    mid = left + (right - left) // 2
    if arr[mid] == target:
        return True
    if arr[mid] < target:
        return binary_search_rec(arr, target, mid + 1, right)
    return binary_search_rec(arr, target, left, mid - 1)


def merge_sort_rec(arr: list[int], left: int = 0, right: int | None = None) -> None:
    """Divide-and-conquer sort in O(N log N) time and O(N) auxiliary space."""
    if len(arr) <= 1:
        return
    if right is None:
        right = len(arr) - 1
    if left >= right:
        return

    mid = left + (right - left) // 2
    merge_sort_rec(arr, left, mid)
    merge_sort_rec(arr, mid + 1, right)
    _merge_halves(arr, left, mid, right)


def _merge_halves(arr: list[int], left: int, mid: int, right: int) -> None:
    """Merges two sorted slices back into arr[left..right]."""
    merged: list[int] = []
    i, j = left, mid + 1

    while i <= mid and j <= right:
        if arr[i] <= arr[j]:
            merged.append(arr[i])
            i += 1
        else:
            merged.append(arr[j])
            j += 1

    merged.extend(arr[i : mid + 1])
    merged.extend(arr[j : right + 1])
    arr[left : right + 1] = merged


def sum_array(arr: list[int], index: int = 0) -> int:
    """Sums an array recursively in O(N) time and O(N) stack space."""
    if not arr or index >= len(arr):
        return 0
    return arr[index] + sum_array(arr, index + 1)
```

### Trace Table: Recursive Calls for `Fibonacci(4)`

| Call Order | Call | Stack Depth | Operation | Returns |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `fib(4)` | 1 | `4 > 1`, calls `fib(3) + fib(2)` | waits (`2 + 1 = 3`) |
| 2 | `fib(3)` | 2 | `3 > 1`, calls `fib(2) + fib(1)` | waits (`1 + 1 = 2`) |
| 3 | `fib(2)` | 3 | `2 > 1`, calls `fib(1) + fib(0)` | waits (`1 + 0 = 1`) |
| 4 | `fib(1)` | 4 | Base case (`1 <= 1`) | `1` |
| 5 | `fib(0)` | 4 | Base case (`0 <= 1`) | `0` |
| 6 | `fib(1)` | 3 | Base case (`1 <= 1`) | `1` |
| 7 | `fib(2)` | 2 | `2 > 1`, calls `fib(1) + fib(0)` | waits (`1 + 0 = 1`) |
| 8 | `fib(1)` | 3 | Base case (`1 <= 1`) | `1` |
| 9 | `fib(0)` | 3 | Base case (`0 <= 1`) | `0` |

**Why `9` calls vs. `O(2^N)`?**  
Notice that `fib(4)` executes **9** actual calls (`9 < 16 = 2^4`). Because one branch shrinks by `1` (`n - 1`) and the other shrinks by `2` (`n - 2`), the exact growth rate is `O(1.618^N)` (the golden ratio). In interviews, we use **`O(2^N)`** as a clean, standard upper bound because `2` branches per node of depth `N` can never exceed `2^N` calls.

---

## ⚠️ Common Failure Modes: Day 4

### Failure 1: Missing or Unreachable Base Case

If you forget `if (n <= 1) return 1;`—or if your recursive step doesn't actually move `n` closer to the base case (for example, calling `Factorial(n)` instead of `Factorial(n - 1)`)—your program will recurse infinitely until it crashes with a `StackOverflowException`. Always write and verify your base case **first**.

### Failure 2: Ignoring Exponential Blowup

Naive recursive `Fibonacci(40)` looks completely harmless in 4 lines of code, yet it triggers over `331 million` calls—and `Fibonacci(50)` triggers over `40 billion`! Whenever a recursive function branches into 2+ calls *and* recomputes the same inputs (`fib(2)` over and over), immediately reach for **memoization** (`O(N)`).

### Failure 3: Underestimating Call-Stack Memory

Even when a recursive function has no `new` allocations, each active frame on the call stack consumes memory (~64 bytes). For `Factorial(N)`, the stack reaches depth `N`, which is `O(N)` auxiliary space. If `N` can be `10^5` or `10^6`, convert linear recursion to an iterative loop so you never blow the call stack.

---

## 📊 Recursion Complexity Patterns

| Pattern | Example | Time | Auxiliary Space | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **Single reduction** | `Factorial(n - 1)` | `O(N)` | `O(N)` | Linear stack depth |
| **Half reduction** | Binary search | `O(log N)` | `O(log N)` | Logarithmic stack depth |
| **Binary split + merge** | Merge sort | `O(N log N)` | `O(N)` | Balanced tree of depth `log N` |
| **Overlapping branches** | Naive Fibonacci | `O(2^N)` upper bound | `O(N)` | Fix with memoization -> `O(N)` |

---

## 💾 Real Systems: Recursive JSON Parsing

Think about how a JSON parser reads nested objects like `{"user": {"name": "Alice", "age": 30}}`. Because a JSON object can contain another JSON object inside it, parsers naturally use recursion:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef step fill:#e1f5fe,stroke:#0288d1,stroke-width:2px,color:#01579b
    classDef check fill:#fff3e0,stroke:#ef6c00,stroke-width:2px,color:#e65100
    classDef base fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20

    S1["📥 ParseObject()"]:::step --> S2["🔑 Parse Key"]:::step
    S2 --> S3{"🔍 What is the Value?"}:::check
    S3 -->|"Number / String"| S4["🛑 Base Case: Parse Primitive"]:::base
    S3 -->|"Nested { ... }"| S1
    S4 --> S5["✅ Continue until }"]:::base
```

In production systems, this also creates a classic security risk: a malicious user can send a JSON payload nested 10,000 levels deep (`{{{{...}}}}`) to trigger a `StackOverflowException` and crash your server! That is why real parsers enforce a **maximum recursion depth** (e.g., `MaxDepth = 64` in `System.Text.Json`).

---

## 🎤 Interview Readiness: Day 4

### What to Say Out Loud

> *"For Merge Sort, our base case is a subarray of length 0 or 1, which is already sorted. At each level we split the array in half (`log N` levels deep) and merge in `O(N)` linear work per level, giving `O(N log N)` total time and `O(N)` auxiliary space for the temporary merge buffers."*

### Complexity Deconstruction (Day 4 Algorithms)

| Algorithm | Time Complexity | Auxiliary Space | Output Space |
| :--- | :--- | :--- | :--- |
| `Factorial` | `O(N)` | `O(N)` (call stack) | `O(1)` |
| `Fibonacci` (Naive) | `O(2^N)` upper bound | `O(N)` (max stack depth) | `O(1)` |
| `BinarySearchRecursive` | `O(log N)` | `O(log N)` (call stack) | `O(1)` |
| `MergeSort` | `O(N log N)` | `O(N)` (temp arrays + `O(log N)` stack) | `O(1)` (sorts in-place) |
| `SumArray` | `O(N)` | `O(N)` (call stack) | `O(1)` |

### Concrete Edge-Case Dry Runs

1. **Empty or Single-Element Input (`MergeSort([])`, `Factorial(0)`, `SumArray([])`):**
   - `Factorial(0)` hits `n <= 1` and returns `1`.
   - `MergeSort([])` and `SumArray([])` hit their base/guard checks and return immediately in `O(1)`.
2. **Duplicates (`MergeSort([2, 2, 2])`):**
   - `leftTemp[i] <= rightTemp[j]` copies from `leftTemp` first, keeping the sort stable and terminating cleanly.
3. **Overflow (`Factorial(21)`):**
   - `20!` (`2,432,902,008,176,640,000`) fits in a 64-bit `long`, whereas `21!` overflows `long.MaxValue`. Mentioning `BigInteger` for `n > 20` is a great senior-level touch.

---

## 🎯 Key Takeaways: Day 4

1. ✅ **Base case first:** Always define the stopping condition before writing the recursive call.
2. ✅ **Trust the recursion:** Solve the current step and let the recursive call handle the smaller subproblem.
3. ✅ **Watch the call stack:** Recursion depth determines your auxiliary stack space (`O(D)`).
4. ✅ **Spot overlapping subproblems:** Two+ recursive calls on overlapping inputs mean `O(2^N)`—use memoization!

---

## ✅ Day 4 Quiz

**Q1:** Recursion without a base case causes:  
A) Infinite recursion until `StackOverflowException` ✅  
B) An immediate compile-time error  
C) Returning `null`  
D) Graceful termination  

**Q2:** The call stack depth of `Factorial(N)` is:  
A) `1`  
B) `N` ✅  
C) `log N`  
D) `N^2`  

**Q3:** The auxiliary space complexity of naive `Fibonacci(N)` (no memoization) is:  
A) `O(1)`  
B) `O(2^N)`  
C) `O(N)` (the maximum depth of the call stack) ✅  
D) `O(log N)`  

---
# 🔍 DAY 5: PEAK FINDING AND DIVIDE & CONQUER

## 🎓 Context: Optimal Search Strategies

Suppose a stock-trading engine monitors a stream of prices and needs to find **any local peak**—an index where the price is greater than or equal to its immediate neighbors.
- A **linear scan** checks every element from left to right: `O(N)` time.
- A **divide-and-conquer binary search** checks the middle element and discards half the array on every step: `O(log N)` time!

Wait—how can binary search work on an **unsorted** array? That is the magic of Peak Finding, and it teaches you one of the most valuable binary search insights in FAANG interviews: **you do not need a sorted array to use binary search; you only need a reliable rule to discard half the search space.**

### What is Peak Finding?

An element `arr[i]` is a **1D peak** if it is greater than or equal to its neighbors:
- For middle elements: `arr[i] >= arr[i - 1]` and `arr[i] >= arr[i + 1]`.
- For boundary elements: `arr[0] >= arr[1]` (left edge) or `arr[N - 1] >= arr[N - 2]` (right edge).
- For a single-element array `[x]`: index `0` is always a peak.

For example, in `[1, 3, 5, 4, 2]`, index `2` (`5`) is a peak because `5 >= 3` and `5 >= 4`.

---

## 💡 Mental Model: Peak Finding as Mountain Climbing

Imagine you are dropped onto the middle of a mountain range in thick fog. You can only see one step to your left and one step to your right:
- **If both neighbors are lower or equal:** You are already standing on a peak! Stop and celebrate.
- **If the slope goes up to your right (`arr[mid + 1] > arr[mid]`):** Walk right! Why? Because the terrain is climbing upward—either it keeps rising all the way to the right boundary (which is then a peak), or it eventually drops down (creating a peak right before the drop). Either way, a peak is **guaranteed** to exist in the right half!
- **If the slope goes up to your left (`arr[mid - 1] > arr[mid]`):** Walk left for the exact same reason!

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef step fill:#e1f5fe,stroke:#0288d1,stroke-width:2px,color:#01579b
    classDef decision fill:#fff3e0,stroke:#ef6c00,stroke-width:2px,color:#e65100
    classDef found fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20

    M["🎯 Inspect mid = (left + right) / 2"]:::step --> C1{"Is arr["mid"] &gt;= both neighbors?"}:::decision
    C1 -->|"Yes"| P["✅ Peak Found at mid!"]:::found
    C1 -->|"No: Left neighbor &gt; arr["mid"]"| L["👈 Search Left Half: right = mid - 1"]:::step
    C1 -->|"No: Right neighbor &gt; arr["mid"]"| R["👉 Search Right Half: left = mid + 1"]:::step
    L --> M
    R --> M
```

---

## 🔧 Mechanics: Peak Finding Implementation

### C# Peak Finding Algorithms

```csharp
using System;

public class PeakFinding
{
    // 1. Naive O(N) approach - Linear scan: O(N) Time, O(1) Auxiliary Space
    public int FindPeakNaive(int[] arr)
    {
        if (arr == null || arr.Length == 0)
            return -1; // Guard against null or empty array

        if (arr.Length == 1)
            return 0;

        if (arr[0] >= arr[1])
            return 0; // Left boundary is a peak

        for (int i = 1; i < arr.Length - 1; i++)
        {
            if (arr[i] >= arr[i - 1] && arr[i] >= arr[i + 1])
                return i;
        }

        if (arr[arr.Length - 1] >= arr[arr.Length - 2])
            return arr.Length - 1; // Right boundary is a peak

        return -1;
    }

    // 2. Recursive Divide & Conquer: O(log N) Time, O(log N) Auxiliary Stack Space
    public int FindPeakDivideConquer(int[] arr)
    {
        if (arr == null || arr.Length == 0)
            return -1; // Guard against null or empty array

        return FindPeakHelper(arr, 0, arr.Length - 1);
    }

    private int FindPeakHelper(int[] arr, int left, int right)
    {
        if (left == right)
            return left; // Base case: single element left

        // Base case for 2 elements avoids out-of-bounds neighbor checks
        if (right - left == 1)
            return arr[left] >= arr[right] ? left : right;

        int mid = left + (right - left) / 2;

        if (arr[mid] >= arr[mid - 1] && arr[mid] >= arr[mid + 1])
            return mid;

        // Uphill to the left guarantees a peak exists in [left, mid - 1]
        if (arr[mid - 1] > arr[mid])
            return FindPeakHelper(arr, left, mid - 1);

        // Otherwise, uphill to the right guarantees a peak in [mid + 1, right]
        return FindPeakHelper(arr, mid + 1, right);
    }

    // 3. Iterative Divide & Conquer: O(log N) Time, O(1) Auxiliary Space (Optimal!)
    public int FindPeakIterative(int[] arr)
    {
        if (arr == null || arr.Length == 0)
            return -1; // Guard against null or empty array

        int left = 0;
        int right = arr.Length - 1;

        while (left < right)
        {
            int mid = left + (right - left) / 2;

            bool leftOk = (mid == 0) || (arr[mid] >= arr[mid - 1]);
            bool rightOk = (mid == arr.Length - 1) || (arr[mid] >= arr[mid + 1]);

            if (leftOk && rightOk)
                return mid;

            if (mid > 0 && arr[mid - 1] > arr[mid])
                right = mid - 1; // Move left
            else
                left = mid + 1;  // Move right
        }

        return left; // Converged to a single element, which is a guaranteed peak
    }

    // 4. 2D Matrix Peak: O(N log M) Time (N rows, M cols), O(1) Auxiliary Space
    public (int Row, int Col) FindPeak2D(int[,] matrix)
    {
        if (matrix == null || matrix.GetLength(0) == 0 || matrix.GetLength(1) == 0)
            return (-1, -1);

        int rows = matrix.GetLength(0);
        int cols = matrix.GetLength(1);
        int left = 0, right = cols - 1;

        while (left <= right)
        {
            int mid = left + (right - left) / 2;

            // Find the global maximum in column 'mid' so vertical neighbors are <= peak
            int maxRow = 0;
            for (int i = 1; i < rows; i++)
            {
                if (matrix[i, mid] > matrix[maxRow, mid])
                    maxRow = i;
            }

            int peak = matrix[maxRow, mid];

            if (mid > 0 && matrix[maxRow, mid - 1] > peak)
                right = mid - 1; // Higher neighbor to the left -> search left columns
            else if (mid < cols - 1 && matrix[maxRow, mid + 1] > peak)
                left = mid + 1;  // Higher neighbor to the right -> search right columns
            else
                return (maxRow, mid); // Greater than or equal to all 4 neighbors
        }

        return (-1, -1);
    }
}
```

### Python Peak Finding Algorithms

```python
def find_peak_naive(arr: list[int]) -> int:
    """O(N) time, O(1) auxiliary space - Linear scan for any peak element."""
    n = len(arr)
    if n == 0:
        return -1
    if n == 1 or arr[0] >= arr[1]:
        return 0

    for i in range(1, n - 1):
        if arr[i] >= arr[i - 1] and arr[i] >= arr[i + 1]:
            return i

    if arr[n - 1] >= arr[n - 2]:
        return n - 1

    return -1


def find_peak_divide_conquer(arr: list[int]) -> int:
    """O(log N) time, O(log N) auxiliary space - Recursive divide & conquer."""
    if not arr:
        return -1
    return _find_peak_helper(arr, 0, len(arr) - 1)


def _find_peak_helper(arr: list[int], left: int, right: int) -> int:
    if left == right:
        return left

    # Handle 2-element subarray directly to avoid out-of-bounds neighbor checks
    if right - left == 1:
        return left if arr[left] >= arr[right] else right

    mid = left + (right - left) // 2

    if arr[mid] >= arr[mid - 1] and arr[mid] >= arr[mid + 1]:
        return mid
    elif arr[mid - 1] > arr[mid]:
        # Uphill to the left guarantees a peak exists in [left, mid - 1]
        return _find_peak_helper(arr, left, mid - 1)
    else:
        # Uphill to the right guarantees a peak exists in [mid + 1, right]
        return _find_peak_helper(arr, mid + 1, right)


def find_peak_iterative(arr: list[int]) -> int:
    """O(log N) time, O(1) auxiliary space - Iterative divide & conquer."""
    if not arr:
        return -1

    left, right = 0, len(arr) - 1
    while left < right:
        mid = left + (right - left) // 2

        if (mid == 0 or arr[mid] >= arr[mid - 1]) and (
            mid == len(arr) - 1 or arr[mid] >= arr[mid + 1]
        ):
            return mid

        if mid > 0 and arr[mid - 1] > arr[mid]:
            right = mid - 1
        else:
            left = mid + 1

    return left


def find_peak_2d(matrix: list[list[int]]) -> tuple[int, int]:
    """O(N log M) time, O(1) auxiliary space - Binary search over columns."""
    if not matrix or not matrix[0]:
        return (-1, -1)

    rows, cols = len(matrix), len(matrix[0])
    left, right = 0, cols - 1

    while left <= right:
        mid = left + (right - left) // 2

        # Find the global maximum in column `mid`
        max_row = 0
        for i in range(1, rows):
            if matrix[i][mid] > matrix[max_row][mid]:
                max_row = i

        peak_val = matrix[max_row][mid]

        # Compare against horizontal neighbors; vertical neighbors are already <= peak_val
        if mid > 0 and matrix[max_row][mid - 1] > peak_val:
            right = mid - 1
        elif mid < cols - 1 and matrix[max_row][mid + 1] > peak_val:
            left = mid + 1
        else:
            return (max_row, mid)

    return (-1, -1)


if __name__ == "__main__":
    sample = [1, 3, 5, 4, 2]
    idx = find_peak_divide_conquer(sample)
    print(f"Peak found at index {idx}: {sample[idx]}")
    # Output: Peak found at index 2: 5
```

### Trace Table: Peak Finding on `[1, 3, 5, 7, 4, 2]`

| Step | `left` | `right` | `mid` | `arr[mid]` | Neighbor Check | Action |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `0` | `5` | `2` | `5` | `5 >= 3` (left), `5 < 7` (right) | Move right: `left = 3` |
| 2 | `3` | `5` | `4` | `4` | `7 > 4` (left) | Move left: `right = 3` |
| 3 | `3` | `3` | `3` | `7` | `left == right` (and `7 >= 5`, `7 >= 4`) | Return index `3` (`7`) ✅ |

Total steps: **3** (`log2(6) ≈ 2.6`), confirming `O(log N)` performance!

---

## ⚠️ Common Failure Modes: Day 5

### Failure 1: Checking Only One Neighbor

If you only check `arr[mid] >= arr[mid + 1]`, you might return an element that is actually smaller than its left neighbor (`arr[mid - 1]`). Always verify **both** neighbors (with boundary checks for index `0` and `N - 1`).

### Failure 2: Moving Toward the Smaller Neighbor

If `arr[mid - 1] > arr[mid]`, the uphill slope is to the **left**, so you must set `right = mid - 1` (not `left = mid`). Walking downhill can lead you into a valley instead of a peak!

### Failure 3: Out-of-Bounds Crashes on Empty or 1-Element Arrays

Forgetting `arr == null || arr.Length == 0` or blindly accessing `arr[mid - 1]` when `mid == 0` causes `IndexOutOfRangeException`. Guard empty arrays up front and handle boundary indices explicitly.

---

## 📊 Peak Finding Performance

| Approach | Time | Auxiliary Space | Notes |
| :--- | :--- | :--- | :--- |
| **Linear scan** | `O(N)` | `O(1)` | Simple baseline, checks all elements |
| **Divide & conquer (Recursive)** | `O(log N)` | `O(log N)` | Clean, uses call stack |
| **Divide & conquer (Iterative)** | `O(log N)` | `O(1)` | Optimal time and space |
| **2D matrix peak** | `O(N log M)` | `O(1)` | `N` rows, `M` columns |

---

## 💾 Real Systems: Finding Optimal Signal Peaks

In real-time telemetry and financial momentum indicators, scanning 1 million recent data points linearly takes ~1 million operations (~1 ms). Using divide-and-conquer peak finding drops that to ~20 operations (~20 nanoseconds)—a **50,000x speedup** that keeps latency predictable under heavy load.

---

## 🎤 Interview Readiness: Day 5

### What to Say Out Loud

> *"Even though the array isn't sorted, we can still use binary search because a peak is defined locally. If `arr[mid]` isn't a peak, at least one neighbor is strictly greater. By stepping toward that strictly greater neighbor, we are guaranteed a peak exists in that half—allowing us to discard the other half in `O(log N)` time and `O(1)` auxiliary space."*

### Complexity Deconstruction (Day 5 Algorithms)

| Algorithm | Time Complexity | Auxiliary Space | Output Space |
| :--- | :--- | :--- | :--- |
| `FindPeakNaive` | `O(N)` | `O(1)` | `O(1)` |
| `FindPeakDivideConquer` | `O(log N)` | `O(log N)` (call stack) | `O(1)` |
| `FindPeakIterative` | `O(log N)` | `O(1)` | `O(1)` |
| `FindPeak2D` | `O(N log M)` | `O(1)` | `O(1)` |

### Concrete Edge-Case Dry Runs

1. **Empty Array (`arr = []`):**
   - All three 1D methods return `-1` immediately via the null/empty guard.
2. **Single Element (`arr = [42]`):**
   - `FindPeakIterative([42])`: `left = 0, right = 0` -> skips `while (left < right)` and returns `0` (`42`).
3. **Duplicates / Plateau (`arr = [2, 2, 2]`):**
   - `left = 0, right = 2, mid = 1`: `arr[1] >= arr[0]` (`2 >= 2`) and `arr[1] >= arr[2]` (`2 >= 2`) -> returns index `1` immediately! Notice why `>=` (non-strict inequality) in the peak definition guarantees plateaus still have valid peaks.
4. **Strictly Decreasing / Increasing (`arr = [5, 4, 3, 2, 1]`):**
   - `mid = 2` (`3`): `arr[1] = 4 > 3`, moves left -> `right = 1`; `mid = 0` (`5`): `mid == 0` and `5 >= 4` -> returns `0`.

---

## 🎯 Key Takeaways: Day 5

1. ✅ **Local definition:** A peak only needs to be `>=` its immediate neighbors.
2. ✅ **Discard-half rule:** Walking uphill guarantees you will hit a peak before or at the boundary.
3. ✅ **Iterative is optimal:** Achieves `O(log N)` time with `O(1)` auxiliary space.
4. ✅ **Guard boundaries:** Always protect against empty arrays, single elements, and index `0` / `N - 1`.

---

## ✅ Day 5 Quiz

**Q1:** Divide-and-conquer peak finding runs in:  
A) `O(N)`  
B) `O(log N)` ✅  
C) `O(N^2)`  
D) `O(2^N)`  

**Q2:** A 1D peak element must be:  
A) Larger than its left neighbor only  
B) Larger than its right neighbor only  
C) Greater than or equal to both immediate neighbors ✅  
D) The global maximum of the entire array  

**Q3:** If `arr[mid - 1] > arr[mid]` during peak finding, you should:  
A) Search the right half  
B) Search the left half ✅  
C) Return `mid`  
D) Return `-1`  

---
# 🎓 WEEK 01: INTEGRATION & SYNTHESIS

## 📊 Week 1 Complexity Reference Table

| Category | Notation | Name | Example | Characteristic |
| :--- | :--- | :--- | :--- | :--- |
| **Time** | `O(1)` | Constant | Array access | Independent of `N` |
| **Time** | `O(log N)` | Logarithmic | Binary search / Peak finding | Halves search space each step |
| **Time** | `O(N)` | Linear | Single loop scan | Proportional to `N` |
| **Time** | `O(N log N)` | Linearithmic | Merge sort | Scalable sorting |
| **Time** | `O(N^2)` | Quadratic | Nested loops | Too slow for `N > 10^4` |
| **Time** | `O(N^3)` | Cubic | Triple nested loops | Too slow for `N > 500` |
| **Time** | `O(2^N)` | Exponential | Naive Fibonacci | Too slow for `N > 30` |
| **Space** | `O(1)` | Constant | Two pointers / Iterative binary search | Fixed variables |
| **Space** | `O(log N)` | Logarithmic | Recursive binary search stack | Very small stack overhead |
| **Space** | `O(N)` | Linear | Memo array / Merge buffer | Proportional to `N` |
| **Space** | `O(N^2)` | Quadratic | 2D matrix | Expensive for large `N` |

---

## 🔗 Cross-Week Connections

Everything you learned in Week 1 powers the rest of the curriculum:
- **Week 2 (Linear Data Structures):** You will use Big-O to decide between arrays (`O(1)` random access, `O(N)` middle insert) and linked lists (`O(N)` access, `O(1)` head insert).
- **Week 3+ (Sorting & Searching):** You will analyze why `O(N log N)` sorts dominate `O(N^2)` sorts and apply binary search patterns to unseen problems.
- **Week 4+ (Two Pointers & Sliding Window):** You will prove how two pointers collapse an `O(N^2)` brute-force pair search down to `O(N)`.
- **Weeks 7–10 (Graphs & Dynamic Programming):** You will combine recursion (`O(V + E)` DFS) with memoization (`O(2^N) -> O(N)`) to solve hard interview problems.

---

## 🎯 Pattern Selection Decision Tree

When you face an unseen interview problem, **always read the input constraints `N` first**—they act as a compass pointing directly to the expected time complexity. Then check your memory budget to decide whether to write it iteratively or recursively/memoized:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef q fill:#e1f5fe,stroke:#0288d1,stroke-width:2px,color:#01579b
    classDef ans fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
    classDef warn fill:#fff3e0,stroke:#ef6c00,stroke-width:2px,color:#e65100

    Q1{"📏 What is input size N?"}:::q
    Q1 -->|"N &lt;= 20"| A1["🔄 Backtracking / Exponential O(2^N) or O(N!) is fine"]:::ans
    Q1 -->|"N &lt;= 5,000"| A2["🔁 O(N^2) nested loops acceptable"]:::ans
    Q1 -->|"N &lt;= 10^6"| Q2{"🔍 Can we discard half per step?"}:::q
    Q1 -->|"N &gt; 10^7"| A3["⚡ Must use O(log N) or O(1)"]:::ans

    Q2 -->|"Yes (sorted / local peak)"| A4["🎯 Binary Search / Divide & Conquer O(log N)"]:::ans
    Q2 -->|"No"| A5["📏 Linear Scan / Two Pointers / Sort O(N) or O(N log N)"]:::ans

    A4 --> Q3{"💾 Tight memory (embedded / huge depth)?"}:::warn
    Q3 -->|"Yes"| A6["✅ Use Iterative O(1) space"]:::ans
    Q3 -->|"No"| A7["✅ Recursion O(log N) or Memoization O(N) is fine"]:::ans
```

### How to Spot Triggers in Unseen Problems

- **If `N >= 10^5`:** Never submit an `O(N^2)` brute-force solution as your final answer—it will time out (`10^10` ops). Look for `O(N log N)`, `O(N)`, or `O(log N)`.
- **If `N <= 20`:** That tiny constraint is a huge hint that the problem expects recursion/backtracking (subsets, permutations, or combinations).
- **If you see overlapping subproblems:** Whenever a recursive tree recomputes the same state (`fib(2)`), immediately add a memoization table to trade `O(N)` space for exponential speedup.

---

## 📝 Week 1 Practice Path

**Tier 1 (Foundation):**
- Count operations and derive Big-O for single and nested loops.
- Trace `Factorial` and `SumArray` by hand down to the base case and back up.
- Implement `FindPeakIterative` without looking at the solution.

**Tier 2 (Reinforcement):**
- Distinguish Input Space, Auxiliary Space, Output Space, and Call-Stack Space on every problem.
- Trace `Fibonacci(4)` and explain why `9` calls occur under an `O(2^N)` upper bound.
- Compare recursive vs. iterative Binary Search and Peak Finding.

**Tier 3 (Mastery):**
- Explain *why* stepping toward a higher neighbor guarantees a peak exists in 1D and 2D.
- Optimize exponential recursion with memoization and articulate the time-space trade-off out loud.

---

## ✅ Week 1 Summary Table

| Day | Concept | Real System Application | Key Insight |
| :--- | :--- | :--- | :--- |
| 1 | RAM & Cost Model | Database index addressing | Direct address lookup is `O(1)`; loops dominate cost |
| 2 | Big-O Complexity | Sorting 1M+ records | `O(N log N)` vs `O(N^2)` is seconds vs. days |
| 3 | Space Complexity | Mobile & embedded RAM limits | Separate auxiliary/stack space from input space |
| 4 | Recursion | JSON & tree parsing | Base case prevents overflow; memoize overlapping calls |
| 5 | Peak Finding | Telemetry & signal peaks | Discard half the space using local neighbor rules (`O(log N)`) |

---

## 🚀 Week 1 Mastery Checklist

- [ ] Explain the RAM model and why we drop constants and lower-order terms.
- [ ] Identify `O(1)`, `O(log N)`, `O(N)`, `O(N log N)`, `O(N^2)`, `O(2^N)`, and `O(N!)` from code.
- [ ] Separate Time, Auxiliary Space (including call stack), and Output Space in every answer.
- [ ] Convert exponential recursion into `O(N)` using memoization.
- [ ] Implement iterative `O(log N)` / `O(1)`-space Peak Finding with null/empty guards.
- [ ] Use input constraints `N` to pick the right complexity class before coding.

---

## 📚 Supplementary Reading & Practice

- **Reading:** *Introduction to Algorithms* (CLRS), Chapters 1–4 (growth of functions, recurrences, divide and conquer).
- **Practice:** Solve 5–10 easy recursion and binary-search warm-ups (such as LeetCode 704 Binary Search, LeetCode 162 Find Peak Element, and LeetCode 509 Fibonacci Number) while speaking your complexity analysis and edge cases out loud.

---

## 💡 Final Thoughts: Week 1 Philosophy

Week 1 gives you the compass for every technical interview and system design you will ever tackle:
- The **RAM model** grounds your intuition in how computers actually execute instructions.
- **Big-O notation** lets you predict scale before writing a single line of code.
- **Space complexity** keeps your solutions practical under real memory budgets.
- **Recursion** and **divide-and-conquer** unlock logarithmic speedups where linear scans fail.

**Next:** Week 02 - Linear Data Structures

---

> 🧭 **Navigation:** [🏠 Week Overview](README.md) • [📘 Curriculum Syllabus](../COMPLETE_SYLLABUS.md)
