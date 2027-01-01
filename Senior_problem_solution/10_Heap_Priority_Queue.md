# Phase 10: Heap / Priority Queue

> **Focus:** Partial Ordering, Min-Heap vs Max-Heap Selection, Quickselect Trade-offs, Top-K Streaming Invariants, and Dual Balanced Heaps for Dynamic Median.  
> **Source Curriculum:** [`Senior_dsa_question_list.md`](../Senior_dsa_question_list.md) — Phase 10 (Problems #56–#59)

---

## Pattern Recognition Cheat Sheet (How to Spot the Right Tool)

When you see a "Top K", "Kth", or "Streaming Order" problem in an interview, your choice of data structure comes down to what you are keeping, whether the input can be mutated, and whether the score is bounded:

| Interview Trigger | Pattern to Reach For | Why It Works |
| :--- | :--- | :--- |
| **"Find the `k` largest"** or streaming data you cannot sort | **Min-Heap of size `k`** | The smallest of your `k` winners sits at the root, ready to be evicted the moment a bigger candidate arrives. |
| **"Find the `k` smallest" or "`k` closest"** | **Max-Heap of size `k`** | Flip the heap! Keeping the *worst* (largest) of your `k` best candidates at the root lets you evict it in `O(log k)`. |
| **"Top `k` most frequent"** (or any score bounded by `N`) | **Bucket Sort** | Frequencies never exceed `N`, so you can index directly into `buckets[freq]` and skip `O(N log N)` sorting altogether. |
| **"Find the `k`-th element"** in a mutable in-memory array | **3-Way Quickselect** | Partitions around a random pivot and throws away the half you do not need, giving `O(N)` average time and `O(1)` extra space. |
| **"Running median"** or dynamic lower/upper split | **Two Heaps (Max + Min)** | A Max-Heap holds the lower half and a Min-Heap holds the upper half, keeping both middle boundaries at the roots in `O(1)`. |

---

## 56. Kth Largest Element in an Array (LeetCode #215)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#min-heap` `#quickselect` `#top-k` `#partial-sort` |
| **LeetCode Link** | [Kth Largest Element in an Array](https://leetcode.com/problems/kth-largest-element-in-an-array/) |

### 1. Problem Detail & Constraints

Given an integer array `nums` and an integer `k`, return the `k`-th largest element in the array. Note that this asks for the `k`-th largest element in sorted order rather than the `k`-th distinct element, and the interviewer will typically ask whether you can solve it without sorting the entire array.

- **Key Constraints:** `1 <= k <= nums.Length <= 10^5` and `-10^4 <= nums[i] <= 10^4`.
- **Senior Edge Cases to Defend:** Be ready for boundary values like `k = 1` (the maximum element) or `k = nums.Length` (the minimum element). You should also defend against duplicate-heavy inputs where every element is identical, because a naive Quickselect partition can degrade to `O(N^2)` without 3-way Dutch National Flag partitioning, as well as streaming inputs that cannot fit entirely into memory.

### 2. Summary & Sample Input / Output

The core idea is to maintain a Min-Heap of size `k` representing the `k` largest elements encountered so far. Because the heap root always holds the smallest element among those top `k` winners, it is precisely the `k`-th largest element overall. When the array fits in memory and can be mutated, randomized 3-way Quickselect achieves `O(N)` average time in place.

- **Sample 1:** `nums = [3, 2, 1, 5, 6, 4]`, `k = 2` -> Output: `5`.
- **Sample 2:** `nums = [3, 2, 3, 1, 2, 4, 5, 5, 6]`, `k = 4` -> Output: `4`.

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor

Think of the **VIP Velvet Rope** when building a Min-Heap of size `k`. Imagine an exclusive club with exactly `k` VIP seats, where the bouncer only needs to remember the *poorest* person currently inside the VIP room (the root of the min-heap). Whenever a newcomer arrives and the room is full, the bouncer compares them against the poorest VIP: if the newcomer is wealthier, the poorest VIP is evicted and the newcomer takes their seat. After every one of the `N` candidates passes the door, the person sitting right at the front of the VIP room is guaranteed to be the `k`-th wealthiest person.

For the in-place alternative, think of the **Targeted Searchlight** behind Quickselect. Sorting the entire array does way too much work because we never care about the relative order of elements far above or far below rank `k`. Quickselect picks a random pivot, partitions the array into three clean zones (`< pivot`, `== pivot`, and `> pivot`), and aims its searchlight *only* at the single zone containing our target index `N - k`.

#### 3.2 The Naive Bottleneck & Redundant Computation

A full comparison sort takes `O(N log N)` time because it insists on placing every single element into exact global order, even though we are about to throw away almost all of that ordering information. By contrast, a bounded Min-Heap of size `k` spends only `O(log k)` work per element, reducing runtime to `O(N log k)` while keeping auxiliary memory tightly capped at `O(k)`. Quickselect pushes the efficiency even further by discarding roughly half of the remaining search space on each pass, turning the total work into the converging geometric series `N + N/2 + N/4 + ...`, which averages out to `O(N)`.

#### 3.3 The Breakthrough Insight & Why It Works

The **Min-Heap Rule** guarantees that every number currently inside our heap is at least as large as the root (`Heap.Peek()`), and the heap never stores more than `k` elements. Because every candidate we ever evicted was smaller than or equal to the root, once all `N` elements have been processed, `Heap.Peek()` must be the `k`-th largest element.

The **Dutch National Flag (3-Way) Partition Rule** is what makes Quickselect resilient on real-world inputs packed with duplicates. Instead of splitting into just two sides, we divide the active range into three zones: `[left ... lt - 1]` holds values `< pivot`, `[lt ... gt]` holds values `== pivot`, and `[gt + 1 ... right]` holds values `> pivot`. If our target index `N - k` lands anywhere inside `[lt, gt]`, every duplicate in that zone is an exact answer and we can stop immediately without recursing further.

#### 3.4 Visual Architecture & Decision Flow

The decision flow below illustrates how each arriving value passes through the bounded Min-Heap. Notice that the eviction check keeps the structure strictly limited to `k` candidates at all times.

```mermaid
flowchart LR
    In["📥 Incoming num"] --> Push["Push to Min-Heap"]
    Push --> Check{"Size &gt; k?"}
    Check -->|"Yes"| Evict["❌ Evict Root (Smallest)"]
    Check -->|"No"| Keep["✅ Keep in Top-k"]
    Evict --> Root["🎯 Root = k-th Largest"]
    Keep --> Root

    style In fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Push fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style Check fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Evict fill:#ffebee,stroke:#c62828,color:#b71c1c
    style Keep fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Root fill:#e0f2f1,stroke:#00695c,color:#004d40
```

When using Quickselect instead of a heap, track the three partition zones in place: `[0 ... lt - 1]` holds elements `< pivot`, `[lt ... gt]` holds elements `== pivot`, and `[gt + 1 ... N - 1]` holds elements `> pivot`. Whenever target index `N - k` falls inside `[lt, gt]`, the search terminates immediately.

#### 3.5 State Transition Triggers & Decision Gates

In the Min-Heap approach, every arriving number triggers the same two-step rhythm: always enqueue the value, and whenever `minHeap.Count > k`, immediately dequeue the root to evict the smallest surviving candidate.

In 3-way Quickselect, once a partition completes around `pivotValue`, compare `targetIndex` against the equal-zone boundaries `[lt, gt]`:
- If `targetIndex` falls inside `[lt, gt]`, return `nums[targetIndex]` immediately.
- If `targetIndex < lt`, narrow the search strictly left into `[left, lt - 1]`.
- If `targetIndex > gt`, narrow the search strictly right into `[gt + 1, right]`.

#### 3.6 Concrete Step-by-Step State Trace (Happy Path & Edge Case)

Let us trace the happy path on `nums = [3, 2, 1, 5, 6, 4]` with `k = 2`. We are looking for the 2nd largest element, which sits at index `6 - 2 = 4` in ascending sorted order.

| Step | Processed `num` | Heap Before Eviction | Action | Heap After Eviction | Root Value (`Peek`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 3 | `[3]` | Count <= 2 | `[3]` | 3 |
| 2 | 2 | `[2, 3]` | Count <= 2 | `[2, 3]` | 2 |
| 3 | 1 | `[1, 3, 2]` | Count > 2 => Dequeue 1 | `[2, 3]` | 2 |
| 4 | 5 | `[2, 3, 5]` | Count > 2 => Dequeue 2 | `[3, 5]` | 3 |
| 5 | 6 | `[3, 5, 6]` | Count > 2 => Dequeue 3 | `[5, 6]` | 5 |
| 6 | 4 | `[4, 6, 5]` | Count > 2 => Dequeue 4 | `[5, 6]` | **5** |

At the end of the stream, `minHeap.Peek()` returns `5`, which matches the 2nd largest element in `[1, 2, 3, 4, 5, 6]`.

Now consider the duplicate-heavy edge case `nums = [4, 4, 4, 4]` with `k = 2`. With the Min-Heap, each element enters and pushes the size past `2` on Steps 3 and 4, evicting a `4` each time and returning `4`. With 3-way Quickselect, we pick pivot `4`, and after a single pass `lt = 0` and `gt = 3`, placing the entire array inside the equal zone. Because `targetIndex = 4 - 2 = 2` falls inside `[0, 3]`, Quickselect finishes in one `O(N)` pass instead of degrading to `O(N^2)`.

#### 3.7 What to Say Out Loud (45-Minute Interview Talk Track)

> "The simplest baseline is sorting the array and returning `nums[N - k]`, which takes `O(N log N)` time. The bottleneck there is that we spend work ordering all `N` elements when we only care about the top `k`. If the data is streaming or we cannot mutate the input, I can keep a Min-Heap of size `k` so the `k`-th largest element always sits at the root, bringing time down to `O(N log k)` and space to `O(k)`. If we *can* mutate the array in memory, I can pivot to randomized 3-way Quickselect to discard half the array each step for `O(N)` average time and `O(1)` extra space—and using 3-way partitioning protects us from `O(N^2)` blowups on duplicate-heavy inputs."

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria

Use the **Min-Heap of Size `k`** when you are designing for streaming data, read-only arrays, or multi-threaded pipelines where mutating the input is unacceptable; memory stays strictly bounded at `O(k)` with predictable `O(N log k)` worst-case latency. Reach for **In-Place 3-Way Quickselect** when the dataset already sits in a mutable array in memory and you want `O(N)` average runtime with zero extra heap allocations.

#### 4.2 Step-by-Step Natural Progression Flow

Start by validating that `k` lies between `1` and `N`, and compute `targetIndex = N - k` if you are taking the Quickselect route. Next, run the main loop: either stream each number through the bounded Min-Heap or iteratively partition the active `[left, right]` range around a randomly chosen pivot. Maintain the core rule on every step by evicting the root when `minHeap.Count > k` or by advancing the Dutch National Flag pointers `lt`, `i`, and `gt`. Finally, return `minHeap.Peek()` or `nums[targetIndex]`.

#### 4.3 Alternative Approaches Analysis

An alternative worth mentioning in senior interviews is building a **Max-Heap of size `N`**. Bottom-up heapification runs in `O(N)` time, and calling `Dequeue` `k` times adds `O(k log N)`. When `k` is very small compared to `N`, this can be competitive, but it requires `O(N)` auxiliary memory and still cannot process an unbounded stream.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Approach | Time (Best) | Time (Avg) | Time (Worst) | Aux Space | Output Space | In-Place Mutability | Streaming Suitability |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Min-Heap of Size k** | O(N log k) | O(N log k) | O(N log k) | O(k) | O(1) | Read-Only | Optimal (O(k) memory) |
| **3-Way Quickselect** | O(N) | O(N) | O(N^2) (adversarial) | O(1) | O(1) | Mutates Input | Poor (requires random access) |
| **Full Array Sort** | O(N log N) | O(N log N) | O(N log N) | O(1) or O(N) | O(1) | Mutates / Clones | Unsuitable |

### 5. Production C# & Python Implementations

#### C# (.NET 8/9)
```csharp
// ============================================================================
// ARCHITECTURE ANCHOR: Kth Largest Element in an Array
// Primary: Min-Heap of Capacity k (O(N log k) Time, O(k) Space, Streaming-Safe)
// Secondary: Randomized 3-Way Quickselect (O(N) Avg Time, O(1) Extra Space)
// Invariant: Min-Heap of size k holds the k largest elements; root is k-th largest
// ============================================================================

public class Solution
{
    /// <summary>
    /// Finds k-th largest element using an online Min-Heap of capacity k.
    /// Non-destructive, ideal for streaming or read-only input sources.
    /// </summary>
    public int FindKthLargest(int[] nums, int k)
    {
        ArgumentNullException.ThrowIfNull(nums);
        if (k <= 0 || k > nums.Length)
        {
            throw new ArgumentOutOfRangeException(nameof(k), "k must be between 1 and nums.Length.");
        }

        // Min-heap prioritizes smaller values at the root for eviction
        var minHeap = new PriorityQueue<int, int>(capacity: k + 1);

        foreach (int num in nums)
        {
            // Priority equals value for natural ascending min-heap ordering
            minHeap.Enqueue(num, num);

            // Invariant Gate: Bounded capacity ensures only top-k candidates survive
            if (minHeap.Count > k)
            {
                minHeap.Dequeue();
            }
        }

        // The minimum of the k largest elements is the k-th largest overall
        return minHeap.Peek();
    }
}

public class SolutionQuickselect
{
    /// <summary>
    /// Finds k-th largest element in-place using randomized 3-way Quickselect.
    /// Defends against adversarial quadratic degradation on duplicated arrays.
    /// </summary>
    public int FindKthLargest(int[] nums, int k)
    {
        ArgumentNullException.ThrowIfNull(nums);
        if (k <= 0 || k > nums.Length)
        {
            throw new ArgumentOutOfRangeException(nameof(k), "Invalid k.");
        }

        // The k-th largest element sits at index (nums.Length - k) in ascending order
        int targetIndex = nums.Length - k;
        Quickselect(nums, 0, nums.Length - 1, targetIndex);
        return nums[targetIndex];
    }

    private static void Quickselect(int[] nums, int left, int right, int targetIndex)
    {
        // Base Gate: Single element partition is already settled
        if (left >= right)
        {
            return;
        }

        // Random Pivot Selection: Defends against pre-sorted adversarial worst-case inputs
        int pivotIndex = Random.Shared.Next(left, right + 1);
        int pivotValue = nums[pivotIndex];

        // 3-Way Dutch National Flag Partitioning
        int lt = left;
        int gt = right;
        int i = left;

        while (i <= gt)
        {
            if (nums[i] < pivotValue)
            {
                (nums[lt], nums[i]) = (nums[i], nums[lt]);
                lt++;
                i++;
            }
            else if (nums[i] > pivotValue)
            {
                (nums[gt], nums[i]) = (nums[i], nums[gt]);
                gt--;
            }
            else
            {
                i++;
            }
        }

        // Decision Gate: Check which partition contains the target rank index
        if (targetIndex >= lt && targetIndex <= gt)
        {
            // Target lies within the pivot duplicate cluster: Exact match found!
            return;
        }
        else if (targetIndex < lt)
        {
            // Search strictly within the smaller-element left partition
            Quickselect(nums, left, lt - 1, targetIndex);
        }
        else
        {
            // Search strictly within the larger-element right partition
            Quickselect(nums, gt + 1, right, targetIndex);
        }
    }
}
```

#### Python (3.11+)
```python
import heapq
import random
from typing import List


class Solution:
    def findKthLargest(self, nums: List[int], k: int) -> int:
        """
        Finds the k-th largest element using a Min-Heap of capacity k.
        Time: O(N log k) | Space: O(k) | Non-destructive & streaming-safe.
        """
        if not nums or k <= 0 or k > len(nums):
            raise ValueError("k must be between 1 and len(nums).")

        min_heap: List[int] = []
        for num in nums:
            # Maintain a min-heap of at most k largest elements seen so far
            if len(min_heap) < k:
                heapq.heappush(min_heap, num)
            elif num > min_heap[0]:
                # heappushpop is faster than push + pop because it sifts only once
                heapq.heappushpop(min_heap, num)

        # Root of the size-k min-heap is the smallest of the top k => k-th largest
        return min_heap[0]


class SolutionQuickselect:
    def findKthLargest(self, nums: List[int], k: int) -> int:
        """
        Finds the k-th largest element in-place using randomized 3-way Quickselect.
        Time: O(N) average | Space: O(1) iterative.
        """
        if not nums or k <= 0 or k > len(nums):
            raise ValueError("k must be between 1 and len(nums).")

        target_index = len(nums) - k
        left, right = 0, len(nums) - 1

        while left <= right:
            # Random pivot defends against pre-sorted worst-case inputs
            pivot_val = nums[random.randint(left, right)]

            # 3-way Dutch National Flag partition: [< pivot | == pivot | > pivot]
            lt, i, gt = left, left, right
            while i <= gt:
                if nums[i] < pivot_val:
                    nums[lt], nums[i] = nums[i], nums[lt]
                    lt += 1
                    i += 1
                elif nums[i] > pivot_val:
                    nums[gt], nums[i] = nums[i], nums[gt]
                    gt -= 1
                else:
                    i += 1

            if lt <= target_index <= gt:
                return nums[target_index]
            elif target_index < lt:
                right = lt - 1
            else:
                left = gt + 1

        return nums[target_index]
```

---

## 57. Top K Frequent Elements (LeetCode #347)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#hash-map` `#bucket-sort` `#min-heap` `#top-k` |
| **LeetCode Link** | [Top K Frequent Elements](https://leetcode.com/problems/top-k-frequent-elements/) |

### 1. Problem Detail & Constraints

Given an integer array `nums` and an integer `k`, return the `k` most frequent elements in any order. The follow-up requirement is strict: your time complexity must be better than `O(N log N)`.

- **Key Constraints:** `1 <= nums.Length <= 10^5`, `k` is in `[1, number of unique elements]`, and the answer is guaranteed to be unique.
- **Senior Edge Cases to Defend:** Watch out for uniform frequencies where every element appears exactly once (`k` equals the unique count), negative integers used as dictionary keys (which hash cleanly without special cases), and `k = 1` when a single dominant element exists.

### 2. Summary & Sample Input / Output

Start by counting how often each number appears using a hash map. Then invert that mapping with Bucket Sort—where each array index represents a frequency from `1` to `N`—to achieve guaranteed `O(N)` linear time. When memory is tighter or `k` is much smaller than the number of unique values, stream the frequency pairs through a Min-Heap of size `k` for `O(N + U log k)` time.

- **Sample 1:** `nums = [1, 1, 1, 2, 2, 3]`, `k = 2` -> Output: `[1, 2]`.
- **Sample 2:** `nums = [1]`, `k = 1` -> Output: `[1]`.

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor

Think of **Frequency Inversion / Pigeonhole Buckets**. The highest frequency any number can possibly reach in an array of length `N` is `N` itself. Instead of sorting unique numbers by their count (which costs `O(U log U)`), create `N + 1` buckets where slot `f` holds every number that appeared exactly `f` times. Walking backward from bucket `N` down to bucket `1` lets you scoop up the top `k` elements immediately, completely bypassing comparison sorting.

#### 3.2 The Naive Bottleneck & Redundant Computation

Sorting unique elements by frequency using `Array.Sort` or LINQ `OrderByDescending` takes `O(U log U)` time, where `U` is the number of unique elements. When most numbers in the array are distinct, `U` approaches `N`, so sorting wastes logarithmic effort even though every frequency is already bounded between `1` and `N`.

#### 3.3 The Breakthrough Insight & Why It Works

Because every number in `nums` appears at least once and at most `N` times, its frequency maps directly to a valid bucket index in `[1 ... N]`. Scanning those buckets backward from `N` down to `1` guarantees that every element we collect has a frequency greater than or equal to every element remaining in lower buckets. That gives us the exact top `k` most frequent values without performing a single comparison sort.

#### 3.4 Visual Architecture & Bucket Inversion

First count occurrences in a hash map `{num: freq}`, then place each unique `num` into `buckets[freq]`. Finally, walk `f` backward from `N` down to `1` and gather items until `k` values are collected. On `nums = [1, 1, 1, 2, 2, 3]` with `k = 2`, the buckets settle into `buckets[3] = [1]`, `buckets[2] = [2]`, and `buckets[1] = [3]`, so scanning downward immediately yields `[1, 2]` in `O(N)` time.

#### 3.5 State Transition Triggers & Decision Gates

The algorithm moves cleanly through three short gates: count every value with `map[num] = map.GetValueOrDefault(num, 0) + 1`, place each `(val, freq)` pair into `buckets[freq].Add(val)`, and stop harvesting the instant `gathered == k`.

#### 3.6 Concrete Step-by-Step State Trace (Happy Path & Edge Case)

Let us trace the happy path on `nums = [1, 1, 1, 2, 2, 3]` with `k = 2`.

| Phase | Structure State | Detail |
| :--- | :--- | :--- |
| Freq Map | `{ 1: 3, 2: 2, 3: 1 }` | Count completed in O(N) pass |
| Inverted Buckets | `bucket[1] = [3]`, `bucket[2] = [2]`, `bucket[3] = [1]` | Grouped by frequency |
| Harvest f = 6 ... 4 | Null / Empty | Skipped |
| Harvest f = 3 | `bucket[3]` contains `1` | Gathered: `[1]`, count = 1 |
| Harvest f = 2 | `bucket[2]` contains `2` | Gathered: `[1, 2]`, count = 2 => **STOP (k reached)** |

Now check the edge case with uniform frequencies and negative keys: `nums = [7, -3, 10]` and `k = 3`. The frequency map records `{ 7: 1, -3: 1, 10: 1 }` (negative values hash cleanly as standard dictionary keys), and all three values land in `bucket[1] = [7, -3, 10]` while `bucket[2]` and `bucket[3]` stay empty. As the harvest loop walks down from `f = 3`, it skips the empty buckets and collects `7`, `-3`, and `10` at `f = 1`, stopping as soon as `gathered == 3`.

#### 3.7 What to Say Out Loud (45-Minute Interview Talk Track)

> "After counting frequencies in an `O(N)` hash map, the naive next step is sorting the unique `(value, frequency)` pairs, which costs `O(U log U)`—or `O(N log N)` when every number is unique. Since the prompt asks for better than `O(N log N)`, the key observation is that a number's frequency can never exceed `N`. So instead of sorting, I can invert the map into `N + 1` frequency buckets and walk backward from `N` down to `1` until I collect `k` items in `O(N)` time. If memory is tight or `k` is tiny compared to `U`, I can instead stream the frequency pairs through a Min-Heap of size `k` in `O(N + U log k)` time—or use 3-way Quickselect on the unique pairs for `O(N + U)` average time."

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria

Reach for **Bucket Sort** when you want guaranteed linear `O(N)` runtime and memory comfortably allows allocating `N + 1` bucket slots. Choose the **Min-Heap of Size `k`** when memory must stay bounded to `O(U + k)` or when `k` is much smaller than the number of unique elements `U`, avoiding the overhead of empty buckets.

#### 4.2 Step-by-Step Natural Progression Flow

First, scan `nums` once to accumulate counts in a hash map. Next, either populate the inverted frequency buckets or push each `(val, freq)` entry into a bounded Min-Heap of size `k`. Finally, harvest elements from highest frequency downward (or dequeue the surviving heap entries) until you have gathered exactly `k` results.

#### 4.3 Alternative Approaches Analysis

You can also run **3-way Quickselect** directly on the array of unique `(value, frequency)` pairs. That achieves `O(N + U)` average time and `O(U)` auxiliary space without allocating `N + 1` buckets, though it takes more code to implement cleanly than Bucket Sort.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Approach | Time (Best/Avg/Worst) | Aux Space | Output Space | Cache Locality | Streaming Friendly |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Bucket Sort** | O(N) | O(N) | O(k) | High | No (requires total frequencies) |
| **Min-Heap of Size k** | O(N + U log k) | O(U + k) | O(k) | Medium | Semi (streaming with map) |
| **Quickselect on Pairs** | O(N + U) avg, O(U^2) worst | O(U) | O(k) | High | No |

### 5. Production C# & Python Implementations

#### C# (.NET 8/9)
```csharp
// ============================================================================
// ARCHITECTURE ANCHOR: Top K Frequent Elements
// Primary: Frequency Bucket Sort (Guaranteed O(N) Time, O(N) Space)
// Secondary: Min-Heap of Size k (O(N + U log k) Time, O(U + k) Space)
// Invariant: Bucket index equals frequency; scan descending to collect top-k
// ============================================================================

public class Solution
{
    /// <summary>
    /// Gathers top k frequent elements in guaranteed linear O(N) time using bucket sort.
    /// Completely avoids comparison-based sorting overhead.
    /// </summary>
    public int[] TopKFrequent(int[] nums, int k)
    {
        ArgumentNullException.ThrowIfNull(nums);
        if (k <= 0) return Array.Empty<int>();

        // Step 1: Accumulate occurrence frequencies
        var freqMap = new Dictionary<int, int>();
        foreach (int num in nums)
        {
            freqMap[num] = freqMap.GetValueOrDefault(num, 0) + 1;
        }

        // Step 2: Bucket array where index corresponds directly to frequency (1 .. nums.Length)
        var buckets = new List<int>[nums.Length + 1];
        foreach (var (val, freq) in freqMap)
        {
            buckets[freq] ??= new List<int>();
            buckets[freq].Add(val);
        }

        // Step 3: Descending harvest from maximum possible frequency down to 1
        int[] result = new int[k];
        int gathered = 0;

        for (int f = buckets.Length - 1; f >= 1 && gathered < k; f--)
        {
            if (buckets[f] == null)
            {
                continue;
            }

            foreach (int num in buckets[f])
            {
                result[gathered++] = num;
                if (gathered == k)
                {
                    break;
                }
            }
        }

        return result;
    }
}

public class SolutionHeap
{
    /// <summary>
    /// Gathers top k frequent elements using a bounded Min-Heap of size k.
    /// Memory efficient when k is significantly smaller than unique element count.
    /// </summary>
    public int[] TopKFrequent(int[] nums, int k)
    {
        var freqMap = new Dictionary<int, int>();
        foreach (int num in nums)
        {
            freqMap[num] = freqMap.GetValueOrDefault(num, 0) + 1;
        }

        // Min-heap ordered by frequency: evicts the least frequent candidate among top-k
        var minHeap = new PriorityQueue<int, int>(capacity: k + 1);

        foreach (var (val, freq) in freqMap)
        {
            minHeap.Enqueue(val, freq);

            if (minHeap.Count > k)
            {
                minHeap.Dequeue();
            }
        }

        int[] result = new int[k];
        for (int i = 0; i < k; i++)
        {
            result[i] = minHeap.Dequeue();
        }

        return result;
    }
}
```

#### Python (3.11+)
```python
from collections import Counter
import heapq
from typing import List


class Solution:
    def topKFrequent(self, nums: List[int], k: int) -> List[int]:
        """
        Gathers the k most frequent elements in guaranteed O(N) time using Bucket Sort.
        """
        if not nums or k <= 0:
            return []

        freq_map = Counter(nums)

        # Bucket index equals frequency; maximum possible frequency is len(nums)
        buckets: List[List[int]] = [[] for _ in range(len(nums) + 1)]
        for val, freq in freq_map.items():
            buckets[freq].append(val)

        # Harvest from highest frequency down to 1 until k elements are collected
        result: List[int] = []
        for freq in range(len(buckets) - 1, 0, -1):
            for val in buckets[freq]:
                result.append(val)
                if len(result) == k:
                    return result

        return result


class SolutionHeap:
    def topKFrequent(self, nums: List[int], k: int) -> List[int]:
        """
        Gathers the k most frequent elements using a bounded Min-Heap of size k.
        Time: O(N + U log k) | Space: O(U + k).
        """
        if not nums or k <= 0:
            return []

        freq_map = Counter(nums)
        min_heap: List[tuple[int, int]] = []

        for val, freq in freq_map.items():
            heapq.heappush(min_heap, (freq, val))
            # Evict the lowest-frequency item whenever heap exceeds k
            if len(min_heap) > k:
                heapq.heappop(min_heap)

        return [val for _, val in min_heap]
```

---

## 58. K Closest Points to Origin (LeetCode #973)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | 🔥 High |
| **Pattern Tags** | `#max-heap` `#quickselect` `#geometry` `#top-k` |
| **LeetCode Link** | [K Closest Points to Origin](https://leetcode.com/problems/k-closest-points-to-origin/) |

### 1. Problem Detail & Constraints

Given an array of `points` where `points[i] = [x_i, y_i]` represents a coordinate on the X-Y plane and an integer `k`, return the `k` closest points to the origin `(0, 0)`. Euclidean distance is defined as `sqrt(x^2 + y^2)`, and the answer may be returned in any order.

- **Key Constraints:** `1 <= k <= points.Length <= 10^4` and `-10^4 <= x_i, y_i <= 10^4`.
- **Senior Edge Cases to Defend:** Confirm 32-bit integer overflow safety: with coordinates up to `10^4`, `x^2 <= 10^8` and `x^2 + y^2 <= 2 * 10^8`, which fits safely inside a signed 32-bit `int` (`int.MaxValue` is roughly `2.14 * 10^9`). Also note that distance ties do not require stable ordering, and you should skip `Math.Sqrt` completely to avoid floating-point drift.

### 2. Summary & Sample Input / Output

Maintain a **Max-Heap** of size `k` keyed by squared Euclidean distance so the farthest candidate among your `k` closest points is always ready to be evicted. When the array can be mutated in place, randomized 3-way Quickselect finds the same `k` closest points in `O(N)` average time.

- **Sample 1:** `points = [[1, 3], [-2, 2]]`, `k = 1` -> Output: `[[-2, 2]]`.
- **Sample 2:** `points = [[3, 3], [5, -1], [-2, 4]]`, `k = 2` -> Output: `[[3, 3], [-2, 4]]`.

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor

Use **Max-Heap Funnel Inversion**. When someone asks for the `k` *closest* points, the common trap is reaching for a Min-Heap. Instead, you want a **Max-Heap** because the *worst* (farthest) of your `k` best candidates needs to sit right at the root. Every time a new point arrives, if it is closer than the root, you pop that farthest point and let the closer point take its place. The Max-Heap acts as a tightening ceiling filter around the origin.

#### 3.2 The Naive Bottleneck & Redundant Computation

Computing `sqrt(x^2 + y^2)` wastes CPU cycles and introduces floating-point rounding concerns without changing the relative order of any two points. Beyond that, sorting all `N` points takes `O(N log N)` time even though we only need to separate the `k` closest points from the remaining `N - k`.

#### 3.3 The Breakthrough Insight & Why It Works

Because distances are never negative, `sqrt(d1) < sqrt(d2)` holds if and only if `d1 < d2`, so comparing squared distances `x^2 + y^2` as plain integers is both exact and faster. Pairing that comparison with a **Max-Heap** of capacity `k` guarantees that every evicted point is at least as far from the origin as every point remaining inside the heap.

#### 3.4 Visual Architecture & Ceiling Filter

Picture the bounded Max-Heap as an adaptive ceiling filter of size `k`. The root always holds the *farthest* point among our `k` surviving closest candidates. Whenever adding a new point pushes the heap size past `k`, that farthest root is immediately evicted, leaving only the `k` closest points seen so far.

#### 3.5 State Transition Triggers & Decision Gates

Enqueue each point using a reversed distance priority so the largest squared distance floats to the top (`maxHeap.Enqueue(pt, distSquared)` with a descending comparer in C#, or negated squared distance in Python's `heapq`). Immediately after enqueueing, enforce the ceiling gate: whenever `maxHeap.Count > k`, call `maxHeap.Dequeue()`.

#### 3.6 Concrete Step-by-Step State Trace (Happy Path & Edge Case)

Let us trace the happy path on `points = [[1, 3], [-2, 2]]` with `k = 1`. Their squared distances are `1^2 + 3^2 = 10` for `[1, 3]` and `(-2)^2 + 2^2 = 8` for `[-2, 2]`.

| Step | Point | Dist^2 | Heap Contents (Max at Root) | Action | Resulting Heap |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `[1, 3]` | 10 | `[ [1, 3]: 10 ]` | Count <= 1 | `[ [1, 3]: 10 ]` |
| 2 | `[-2, 2]` | 8 | `[ [1, 3]: 10, [-2, 2]: 8 ]` | Count > 1 => Dequeue root `[1, 3]` | `[ [-2, 2]: 8 ]` |

The sole surviving entry is `[-2, 2]` with squared distance `8`.

Now test distance ties and negative coordinates with `points = [[-1, 2], [2, -1], [0, 3]]` and `k = 2`. Point `[-1, 2]` (dist^2 = `5`) enters first, followed by `[2, -1]` (dist^2 = `5`), filling the heap to capacity `2` with the tie preserved. When `[0, 3]` (dist^2 = `9`) arrives, the heap size hits `3`, so the farthest point `[0, 3]` is evicted from the root and `[[-1, 2], [2, -1]]` remain.

#### 3.7 What to Say Out Loud (45-Minute Interview Talk Track)

> "A straightforward baseline is sorting all `N` points by `x^2 + y^2` in `O(N log N)` time—dropping the square root right away since `x^2 + y^2` preserves distance order without floating-point issues. The bottleneck is sorting all `N` points when we only need the `k` closest. To improve to `O(N log k)` with `O(k)` memory, I will use a **Max-Heap** of size `k`—not a Min-Heap—so the farthest of our `k` candidates sits at the root and gets evicted whenever a closer point arrives. If mutating the input array is allowed, I can pivot to randomized 3-way Quickselect for `O(N)` average time and `O(1)` extra space while guarding against duplicate-distance blowups."

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria

Choose the **Max-Heap of Size `k`** for online or streaming workloads where coordinates arrive continuously and you want read-only input handling with strictly bounded `O(k)` memory. Choose **In-Place 3-Way Quickselect** for offline batch datasets where mutating `points` is permitted and `O(N)` average latency matters most.

#### 4.2 Step-by-Step Natural Progression Flow

Initialize a Max-Heap using a descending integer comparer (or negated priorities in Python). Iterate through every point, compute `x * x + y * y`, enqueue the point, and evict the root whenever the heap count exceeds `k`. Once every point has been processed, drain the heap into the result array.

#### 4.3 Alternative Approaches Analysis

A full sort by squared distance takes `O(N log N)` time and can be written as a concise one-liner, which makes it a useful baseline when `N` is small. However, when `N` is large and `k` is small, sorting wastes significant CPU cycles ordering points that are never returned.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Approach | Time (Best/Avg) | Time (Worst) | Aux Space | Output Space | In-Place Mutability | Streaming Friendly |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Max-Heap of Size k** | O(N log k) | O(N log k) | O(k) | O(k) | Read-Only | Optimal |
| **In-Place Quickselect** | O(N) | O(N^2) | O(1) | O(k) | Mutates Input | No |
| **Full Array Sort** | O(N log N) | O(N log N) | O(1) or O(N) | O(k) | Mutates / Clones | No |

### 5. Production C# & Python Implementations

#### C# (.NET 8/9)
```csharp
// ============================================================================
// ARCHITECTURE ANCHOR: K Closest Points to Origin
// Primary: Max-Heap of Size k (O(N log k) Time, O(k) Space, Streaming-Safe)
// Secondary: In-Place 3-Way Quickselect (O(N) Avg Time, O(1) Extra Space)
// Invariant: Max-Heap tracks k closest; root holds the largest distance among them
// ============================================================================

public class Solution
{
    /// <summary>
    /// Finds k closest points using a bounded Max-Heap of size k.
    /// Operates on squared Euclidean distance to eliminate floating-point square root costs.
    /// </summary>
    public int[][] KClosest(int[][] points, int k)
    {
        ArgumentNullException.ThrowIfNull(points);
        if (k <= 0 || k > points.Length) return Array.Empty<int[]>();

        // Custom reverse comparer creates a Max-Heap where largest distance is at the root
        var maxHeap = new PriorityQueue<int[], int>(
            Comparer<int>.Create((d1, d2) => d2.CompareTo(d1))
        );

        foreach (var pt in points)
        {
            // Squared Euclidean distance: Fits safely inside signed 32-bit int
            int distSquared = pt[0] * pt[0] + pt[1] * pt[1];
            maxHeap.Enqueue(pt, distSquared);

            // Invariant Gate: Bounded ceiling eviction
            if (maxHeap.Count > k)
            {
                maxHeap.Dequeue();
            }
        }

        int[][] result = new int[k][];
        for (int i = 0; i < k; i++)
        {
            result[i] = maxHeap.Dequeue();
        }

        return result;
    }
}

public class SolutionQuickselect
{
    /// <summary>
    /// Partitions array in-place so that points[0 .. k-1] contain the k closest points.
    /// </summary>
    public int[][] KClosest(int[][] points, int k)
    {
        ArgumentNullException.ThrowIfNull(points);
        if (k <= 0 || k > points.Length) return Array.Empty<int[]>();
        Quickselect(points, 0, points.Length - 1, k);

        int[][] result = new int[k][];
        Array.Copy(points, result, k);
        return result;
    }

    private static void Quickselect(int[][] points, int left, int right, int k)
    {
        if (left >= right) return;

        int pivotIdx = Random.Shared.Next(left, right + 1);
        int pivotDist = Dist(points[pivotIdx]);

        int lt = left, gt = right, i = left;
        while (i <= gt)
        {
            int d = Dist(points[i]);
            if (d < pivotDist)
            {
                (points[lt], points[i]) = (points[i], points[lt]);
                lt++;
                i++;
            }
            else if (d > pivotDist)
            {
                (points[gt], points[i]) = (points[i], points[gt]);
                gt--;
            }
            else
            {
                i++;
            }
        }

        // Check if target k boundary is resolved
        if (k >= lt && k <= gt + 1)
        {
            return;
        }
        else if (k < lt)
        {
            Quickselect(points, left, lt - 1, k);
        }
        else
        {
            Quickselect(points, gt + 1, right, k);
        }
    }

    private static int Dist(int[] pt) => pt[0] * pt[0] + pt[1] * pt[1];
}
```

#### Python (3.11+)
```python
import heapq
import random
from typing import List


class Solution:
    def kClosest(self, points: List[List[int]], k: int) -> List[List[int]]:
        """
        Finds the k closest points to the origin using a bounded Max-Heap of size k.
        Negates squared distance to simulate a Max-Heap using Python's min-heap (heapq).
        Time: O(N log k) | Space: O(k).
        """
        if not points or k <= 0:
            return []

        max_heap: List[tuple[int, int, int]] = []
        for x, y in points:
            # Negate squared distance so the farthest point sits at index 0
            neg_dist = -(x * x + y * y)
            if len(max_heap) < k:
                heapq.heappush(max_heap, (neg_dist, x, y))
            elif neg_dist > max_heap[0][0]:
                # Closer than the current farthest top-k point; swap and sift
                heapq.heappushpop(max_heap, (neg_dist, x, y))

        return [[x, y] for _, x, y in max_heap]


class SolutionQuickselect:
    def kClosest(self, points: List[List[int]], k: int) -> List[List[int]]:
        """
        Partitions points in-place using randomized 3-way Quickselect.
        Time: O(N) average | Space: O(1) extra.
        """
        if not points or k <= 0:
            return []

        def dist(pt: List[int]) -> int:
            return pt[0] * pt[0] + pt[1] * pt[1]

        left, right = 0, len(points) - 1
        while left <= right:
            pivot_dist = dist(points[random.randint(left, right)])
            lt, i, gt = left, left, right

            while i <= gt:
                d = dist(points[i])
                if d < pivot_dist:
                    points[lt], points[i] = points[i], points[lt]
                    lt += 1
                    i += 1
                elif d > pivot_dist:
                    points[gt], points[i] = points[i], points[gt]
                    gt -= 1
                else:
                    i += 1

            if lt <= k <= gt + 1:
                break
            elif k < lt:
                right = lt - 1
            else:
                left = gt + 1

        return points[:k]
```

---

## 59. Find Median from Data Stream (LeetCode #295)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🔴 Hard |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#two-heaps` `#min-max-heap-balance` `#streaming-median` `#dynamic-order-statistics` |
| **LeetCode Link** | [Find Median from Data Stream](https://leetcode.com/problems/find-median-from-data-stream/) |

### 1. Problem Detail & Constraints

Design a data structure that accepts integers from a continuous data stream and returns the running median of all elements seen so far in `O(1)` query time. Your class must expose `void AddNum(int num)` to add an integer to the stream and `double FindMedian()` to return the current median.

- **Key Constraints:** `-10^5 <= num <= 10^5`, up to `5 * 10^4` total calls to `AddNum` and `FindMedian`, and at least one element is guaranteed to exist before `FindMedian` is called.
- **Senior Edge Cases to Defend:** When the total count is even, the median is the mean of the two middle values, so use floating-point division (`(a + b) / 2.0`). Cast to `double` before adding in generic code to guard against integer overflow, and make sure identical streaming values never skew heap sizes.

### 2. Summary & Sample Input / Output

Split the stream symmetrically into two balanced halves: a **Max-Heap** holds the smaller half of numbers, and a **Min-Heap** holds the larger half. Keeping both middle boundaries exposed at the heap roots lets you compute the running median in `O(1)` time.

- **Sample 1:** `AddNum(1); AddNum(2); FindMedian()` -> `1.5`, then `AddNum(3); FindMedian()` -> `2.0`.

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor

Picture the **Balanced Hydraulic Seesaw** made of two reservoirs meeting head-to-head at the middle. The left reservoir is a **Max-Heap** whose peak holds the largest value of the lower half, while the right reservoir is a **Min-Heap** whose floor holds the smallest value of the upper half. Every arriving number first passes through the left reservoir, which bubbles its largest element over to the right reservoir so ordering stays clean. If the right reservoir ever ends up larger than the left, its smallest value flows right back, keeping the left side equal in size or at most one element ahead.

#### 3.2 The Naive Bottleneck & Redundant Computation

Maintaining a sorted list via insertion sort costs `O(N)` per insert because of array shifting, turning `N` insertions into `O(N^2)` total work. Re-sorting on every median query is even worse at `O(N log N)` per call. Dual balanced heaps eliminate global sorting altogether, bringing insertion down to `O(log N)` and median queries to `O(1)`.

#### 3.3 The Breakthrough Insight & Why It Works

Two simple rules keep the seesaw accurate after every insertion. First, the **Ordering Rule** ensures every element in the lower half is less than or equal to every element in the upper half (`max(MaxHeap) <= min(MinHeap)`). Second, the **Size Balance Rule** keeps `0 <= MaxHeap.Count - MinHeap.Count <= 1`. Whenever those two rules hold, an odd total count puts the median directly at `MaxHeap.Peek()`, while an even total count puts the median at `(MaxHeap.Peek() + MinHeap.Peek()) / 2.0`.

#### 3.4 Visual Architecture & Rebalancing Flow

The rebalancing flow below traces the exact three-step path every incoming value takes inside `AddNum`. Routing through `Max-Heap` into `Min-Heap` and rebalancing only when `Min-Heap` outgrows `Max-Heap` guarantees both rules hold with minimal branching.

```mermaid
flowchart LR
    In["📥 AddNum(num)"] --> MaxH["Push to Lower Half (Max-Heap)"]
    MaxH --> Move["Move Max-Heap Root -&gt; Upper Half (Min-Heap)"]
    Move --> Bal{"Min-Heap &gt; Max-Heap?"}
    Bal -->|"Yes"| Rebal["⚖️ Move Min-Heap Root -&gt; Max-Heap"]
    Bal -->|"No"| Ready["✅ Invariants Satisfied"]
    Rebal --> Ready

    style In fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style MaxH fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style Move fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Bal fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style Rebal fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Ready fill:#e0f2f1,stroke:#00695c,color:#004d40
```

#### 3.5 State Transition Triggers & Decision Gates

Every call to `AddNum` executes three deterministic phases: push `num` into `maxHeap`, pop the largest value from `maxHeap` and push it into `minHeap` to preserve ordering, and finally—whenever `minHeap.Count > maxHeap.Count`—pop the smallest value from `minHeap` back into `maxHeap` to restore size balance.

#### 3.6 Concrete Step-by-Step State Trace (Happy Path & Edge Case)

Let us trace the happy path sequence `AddNum(1)`, `AddNum(2)`, `FindMedian()`, `AddNum(3)`, `FindMedian()`.

| Step | Operation | Action Detail | Max-Heap State | Min-Heap State | Balance Check | Computed Median |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `AddNum(1)` | Push 1 to Max -> Pop 1 to Min -> Balance: Pop 1 to Max | `[1]` (Count 1) | `[]` (Count 0) | 1 - 0 = 1 (OK) | - |
| 2 | `AddNum(2)` | Push 2 to Max -> Pop 2 to Min | `[1]` (Count 1) | `[2]` (Count 1) | 1 - 1 = 0 (OK) | - |
| 3 | `FindMedian()`| Even count (1 == 1) | `[1]` (Root 1) | `[2]` (Root 2) | - | (1 + 2) / 2.0 = 1.5 |
| 4 | `AddNum(3)` | Push 3 to Max -> Pop 3 to Min -> Balance: Min count (2) > Max (1) => Pop 2 from Min to Max | `[2, 1]` (Count 2) | `[3]` (Count 1) | 2 - 1 = 1 (OK) | - |
| 5 | `FindMedian()`| Odd count (2 > 1) | `[2, 1]` (Root 2) | `[3]` (Root 3) | - | Max.Peek() = 2.0 |

Now verify the duplicate-stream edge case across odd and even parity transitions with `AddNum(5)`, `AddNum(5)`, `FindMedian()`, `AddNum(5)`, `FindMedian()`.

| Step | Operation | Action Detail | Max-Heap State | Min-Heap State | Parity | Computed Median |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `AddNum(5)` | Push 5 to Max -> Pop 5 to Min -> Rebalance 5 back to Max | `[5]` (Count 1) | `[]` (Count 0) | Odd | - |
| 2 | `AddNum(5)` | Push 5 to Max -> Pop 5 to Min | `[5]` (Count 1) | `[5]` (Count 1) | Even | - |
| 3 | `FindMedian()`| Even parity: average both roots | `[5]` (Root 5) | `[5]` (Root 5) | Even | `(5 + 5) / 2.0 = 5.0` |
| 4 | `AddNum(5)` | Push 5 to Max -> Pop 5 to Min -> Rebalance 5 back to Max | `[5, 5]` (Count 2) | `[5]` (Count 1) | Odd | - |
| 5 | `FindMedian()`| Odd parity: return `Max.Peek()` | `[5, 5]` (Root 5) | `[5]` (Root 5) | Odd | `5.0` |

#### 3.7 What to Say Out Loud (45-Minute Interview Talk Track)

> "A naive baseline is keeping a sorted array and binary-searching on `AddNum`, which gives `O(1)` `FindMedian`—but shifting array elements on every insert makes `AddNum` `O(N)` and `O(N^2)` overall. Re-sorting on every query is `O(N log N)` per lookup. The bottleneck is maintaining total sorted order when we only ever need the middle one or two values. Instead, I can split the stream into two balanced heaps: a Max-Heap for the lower half and a Min-Heap for the upper half, keeping their sizes within `1` of each other. Every `AddNum` routes through both heaps in `O(log N)` time, and `FindMedian` just peeks at the roots in `O(1)`."

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria

The **Two Heaps** design is the industry-standard solution because it gives `O(log N)` insertion and `O(1)` median lookup using only built-in priority queues. A self-balancing binary search tree (AVL or Red-Black Tree) can also track running medians via order statistics, but it requires augmented `subtreeSize` nodes that standard libraries rarely expose.

#### 4.2 Step-by-Step Natural Progression Flow

Initialize `maxHeap` with a reverse comparer (or negated priorities in Python) and `minHeap` with natural ascending ordering. Inside `AddNum`, route each candidate through `maxHeap`, pass the largest lower value into `minHeap`, and rebalance counts whenever `minHeap` grows larger than `maxHeap`. Inside `FindMedian`, check whether heap counts are equal or differ by one and return either the average of both roots or `maxHeap.Peek()`.

#### 4.3 Alternative Approaches Analysis

Keeping a sorted `List<int>` with `BinarySearch` finds the insertion slot in `O(log N)` time, yet shifting subsequent elements still costs `O(N)` per insert and `O(N^2)` overall. That trade-off only makes sense when the stream is tiny or read-dominated after a one-time load.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Operation | Two Heaps | Insertion-Sorted List | Augmented Order-Statistic Tree |
| :--- | :--- | :--- | :--- |
| **AddNum Time** | O(log N) | O(N) (due to array shifts) | O(log N) |
| **FindMedian Time** | O(1) | O(1) | O(log N) or O(1) with pointer |
| **Aux Space** | O(N) | O(N) | O(N) |
| **Output Space** | O(1) | O(1) | O(1) |
| **Implementation Complexity** | Low (Standard library queues) | Low | High (Custom tree rotations) |

### 5. Production C# & Python Implementations

#### C# (.NET 8/9)
```csharp
// ============================================================================
// ARCHITECTURE ANCHOR: Find Median from Data Stream
// Primary: Two Balanced Heaps (Max-Heap lower half, Min-Heap upper half)
// Invariants:
//   1. Ordering: MaxHeap.Peek() <= MinHeap.Peek()
//   2. Balance: 0 <= MaxHeap.Count - MinHeap.Count <= 1
// Complexity: AddNum: O(log N), FindMedian: O(1), Space: O(N)
// ============================================================================

public class MedianFinder
{
    // maxHeap stores the lower half of sorted numbers; root is the largest of the lower half
    private readonly PriorityQueue<int, int> _maxHeap;

    // minHeap stores the upper half of sorted numbers; root is the smallest of the upper half
    private readonly PriorityQueue<int, int> _minHeap;

    public MedianFinder()
    {
        // Reverse comparer creates Max-Heap behavior
        _maxHeap = new PriorityQueue<int, int>(Comparer<int>.Create((a, b) => b.CompareTo(a)));
        // Natural comparer creates Min-Heap behavior
        _minHeap = new PriorityQueue<int, int>();
    }

    /// <summary>
    /// Adds a number to the stream while strictly maintaining dual-heap ordering and size balance invariants.
    /// </summary>
    public void AddNum(int num)
    {
        // Phase 1: Tentatively insert candidate into the lower half
        _maxHeap.Enqueue(num, num);

        // Phase 2 (Order Invariant Gate):
        // Route the largest element of lower half into upper half to maintain: max(lower) <= min(upper)
        int largestLower = _maxHeap.Dequeue();
        _minHeap.Enqueue(largestLower, largestLower);

        // Phase 3 (Size Balance Invariant Gate):
        // Ensure MaxHeap size is either equal to MinHeap (even) or 1 greater (odd)
        if (_minHeap.Count > _maxHeap.Count)
        {
            int smallestUpper = _minHeap.Dequeue();
            _maxHeap.Enqueue(smallestUpper, smallestUpper);
        }
    }

    /// <summary>
    /// Computes the running median in O(1) time by querying heap roots.
    /// </summary>
    public double FindMedian()
    {
        if (_maxHeap.Count == 0)
        {
            throw new InvalidOperationException("Stream contains no elements.");
        }

        // Odd Parity Gate: Median is precisely the root of the lower half
        if (_maxHeap.Count > _minHeap.Count)
        {
            return _maxHeap.Peek();
        }

        // Even Parity Gate: Median is the arithmetic mean of both roots
        // Defensive double cast ensures floating point division without integer truncation
        return (_maxHeap.Peek() + (double)_minHeap.Peek()) / 2.0;
    }
}
```

#### Python (3.11+)
```python
import heapq
from typing import List


class MedianFinder:
    """
    Maintains the running median of a data stream using two balanced heaps:
    - _max_heap (negated values): stores the smaller half; root is max(lower_half).
    - _min_heap (normal values): stores the larger half; root is min(upper_half).
    Time: AddNum O(log N), FindMedian O(1) | Space: O(N).
    """

    def __init__(self) -> None:
        self._max_heap: List[int] = []
        self._min_heap: List[int] = []

    def addNum(self, num: int) -> None:
        # Phase 1: Push to lower half (negated to simulate Max-Heap)
        heapq.heappush(self._max_heap, -num)

        # Phase 2 (Order Invariant): Move largest of lower half into upper half
        largest_lower = -heapq.heappop(self._max_heap)
        heapq.heappush(self._min_heap, largest_lower)

        # Phase 3 (Balance Invariant): Keep len(_max_heap) >= len(_min_heap)
        if len(self._min_heap) > len(self._max_heap):
            smallest_upper = heapq.heappop(self._min_heap)
            heapq.heappush(self._max_heap, -smallest_upper)

    def findMedian(self) -> float:
        if not self._max_heap:
            raise ValueError("Stream contains no elements.")

        # Odd total count: lower half holds the extra middle element
        if len(self._max_heap) > len(self._min_heap):
            return float(-self._max_heap[0])

        # Even total count: average the two middle roots
        return (-self._max_heap[0] + self._min_heap[0]) / 2.0
```
