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
- **Formal Statement:** Given an integer array `nums` and an integer `k`, return the k-th largest element in the array. Note that it is the k-th largest element in sorted order, not the k-th distinct element. Can you solve it without full sorting?
- **Key Constraints:**
  - 1 <= k <= nums.Length <= 10^5.
  - -10^4 <= nums[i] <= 10^4.
- **Senior Edge Cases to Defend:**
  - k = 1 (maximum element) or k = nums.Length (minimum element).
  - Massive duplicates (e.g. array where all elements are identical; a naive quickselect partition can degrade to O(N^2) without 3-way Dutch National Flag partitioning).
  - Production streaming inputs where the entire array cannot fit into memory at once.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Maintain a Min-Heap of size k representing the k largest elements encountered; the heap root is the minimum among the top k, which is precisely the k-th largest element. Alternatively, use Quickselect for average O(N) in-place selection.
- **Sample 1:**
  - **Input:** `nums = [3, 2, 1, 5, 6, 4]`, `k = 2`
  - **Output:** `5`
- **Sample 2:**
  - **Input:** `nums = [3, 2, 3, 1, 2, 4, 5, 5, 6]`, `k = 4`
  - **Output:** `4`

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)
- **3.1 The Intuitive Spark & Conceptual Metaphor:**
  - *The VIP Velvet Rope (Min-Heap of size k):* Imagine an exclusive club with exactly `k` VIP seats. The bouncer only tracks the *poorest* person in the VIP room (the root of the min-heap). When a newcomer arrives, if the VIP room is not full, they enter. If it is full, the bouncer compares the newcomer with the poorest VIP: if the newcomer is wealthier, the poorest VIP is evicted and the newcomer enters. After checking the entire queue of `N` candidates, the person sitting right at the door of the VIP room is precisely the `k`-th wealthiest person!
  - *The Targeted Searchlight (Quickselect):* Sorting the entire array (`O(N log N)`) is overkill because we do not care about the relative order of elements above or below rank `k`. Quickselect picks a pivot, partitions the array into three zones (`< pivot`, `== pivot`, and `> pivot`), and points its searchlight *only* into the partition containing our target index `N - k`.
- **3.2 The Naive Bottleneck & Redundant Computation:**
  - A full comparison sort (`O(N log N)`) arranges every single element into exact global order, doing a lot of extra work on elements we are about to ignore.
  - By contrast, a Min-Heap of size `k` spends only `O(log k)` per element, giving `O(N log k)` total time with bounded `O(k)` memory.
  - Quickselect goes even further by discarding roughly half of the search space on each pass, yielding an `O(N)` average geometric series (`N + N/2 + N/4 + ... = 2N`).
- **3.3 The Breakthrough Insight & Why It Works:**
  - **Min-Heap Rule:** Every number inside our Min-Heap is at least as large as the root (`Heap.Peek()`), and the heap never holds more than `k` elements. Because every element we ever evicted was smaller than or equal to the root, once all `N` numbers pass through, `Heap.Peek()` is guaranteed to be the `k`-th largest element.
  - **Dutch National Flag (3-Way) Partition Rule:** To keep linear average time even when the input has thousands of duplicate values, we partition the array into three clean zones: `[0 ... lt - 1]` holds values `< pivot`, `[lt ... gt]` holds values `== pivot`, and `[gt + 1 ... N - 1]` holds values `> pivot`. If our target index `T` lands anywhere inside `[lt, gt]`, we can stop immediately!
- **3.4 Visual Architecture & Decision Flow:**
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
  - **Quickselect 3-Way Partition Zones:** `[0 ... lt - 1]` holds elements `< pivot`, `[lt ... gt]` holds elements `== pivot`, and `[gt + 1 ... N - 1]` holds elements `> pivot`. If target index `N - k` lands inside `[lt, gt]`, we return immediately.
- **3.5 State Transition Triggers & Decision Gates:**
  - **Heap Enqueue Gate:** Always enqueue the arriving number.
  - **Heap Eviction Gate:** If `minHeap.Count > k`, immediately call `minHeap.Dequeue()` to evict the smallest candidate.
  - **Quickselect Target Gate:**
    - If `targetIndex` lands inside `[lt, gt]`, return `nums[targetIndex]` right away.
    - If `targetIndex < lt`, recurse left on `[left, lt - 1]`.
    - If `targetIndex > gt`, recurse right on `[gt + 1, right]`.
- **3.6 Concrete Step-by-Step State Trace (Happy Path & Edge Case):**
  - **Happy Path:** `nums = [3, 2, 1, 5, 6, 4]`, `k = 2` (Target: 2-nd largest => index `6 - 2 = 4` in sorted order).

  | Step | Processed `num` | Heap Before Eviction | Action | Heap After Eviction | Root Value (`Peek`) |
  | :--- | :--- | :--- | :--- | :--- | :--- |
  | 1 | 3 | `[3]` | Count <= 2 | `[3]` | 3 |
  | 2 | 2 | `[2, 3]` | Count <= 2 | `[2, 3]` | 2 |
  | 3 | 1 | `[1, 3, 2]` | Count > 2 => Dequeue 1 | `[2, 3]` | 2 |
  | 4 | 5 | `[2, 3, 5]` | Count > 2 => Dequeue 2 | `[3, 5]` | 3 |
  | 5 | 6 | `[3, 5, 6]` | Count > 2 => Dequeue 3 | `[5, 6]` | 5 |
  | 6 | 4 | `[4, 6, 5]` | Count > 2 => Dequeue 4 | `[5, 6]` | **5** |

  *Result:* `minHeap.Peek() == 5`.

  - **Edge Case (All Duplicates & `k = 1` vs `k = 2`):** `nums = [4, 4, 4, 4]`, `k = 2`.
    - *Min-Heap Trace:* Step 1 pushes `4` (`[4]`); Step 2 pushes `4` (`[4, 4]`); Step 3 pushes `4` and evicts `4` (`[4, 4]`); Step 4 pushes `4` and evicts `4` (`[4, 4]`). `Peek()` returns `4`.
    - *3-Way Quickselect Trace:* We pick pivot `4`. After one pass, `lt = 0` and `gt = 3` (`[0 ... 3]` all equal `4`). Since `targetIndex = 4 - 2 = 2` falls inside `[0, 3]`, Quickselect terminates in a single `O(N)` pass instead of degrading to `O(N^2)`.

- **3.7 What to Say Out Loud (45-Minute Interview Talk Track):**
  > "The simplest baseline is sorting the array and returning `nums[N - k]`, which takes `O(N log N)` time. The bottleneck there is that we spend work ordering all `N` elements when we only care about the top `k`. If the data is streaming or we cannot mutate the input, I can keep a Min-Heap of size `k` so the `k`-th largest element always sits at the root, bringing time down to `O(N log k)` and space to `O(k)`. If we *can* mutate the array in memory, I can pivot to randomized 3-way Quickselect to discard half the array each step for `O(N)` average time and `O(1)` extra space—and using 3-way partitioning protects us from `O(N^2)` blowups on duplicate-heavy inputs."

### 4. Approach & Complexity Deconstruction
- **4.1 Anchor Points & Approach Selection Criteria:**
  - **Approach 1 (Min-Heap of Size k):** The production standard for streaming data, read-only constraints, or multi-threaded pipelines. Memory is strictly O(k) and the input array is never mutated.
  - **Approach 2 (In-Place 3-Way Quickselect):** Optimal for offline in-memory data where mutating `nums` is permitted. Provides average O(N) execution with zero auxiliary heap allocations.
- **4.2 Step-by-Step Natural Progression Flow:**
  - *Step 1 (Setup & Boundaries):* Validate that `k` is between `1` and `N`, and compute the target index `N - k` if using Quickselect.
  - *Step 2 (Main Exploration Loop):* Stream through elements (Heap) or recursively partition the active sub-array (Quickselect).
  - *Step 3 (Invariant Maintenance & Condition Gates):* Evict the root whenever the heap count exceeds `k`, or advance the Dutch National Flag pointers `lt`, `i`, and `gt`.
  - *Step 4 (Resolution & Return):* Return `minHeap.Peek()` or `nums[targetIndex]`.
- **4.3 Alternative Approaches Analysis:**
  - Max-Heap of size N: Heapifying all N elements takes O(N) time, followed by k deletions taking O(k log N). When k << N, this is competitive, but consumes O(N) auxiliary memory.
- **4.4 Multi-Dimensional Complexity & Trade-Off Matrix:**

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
- **Formal Statement:** Given an integer array `nums` and an integer `k`, return the `k` most frequent elements in any order. The time complexity must be better than O(N log N).
- **Key Constraints:**
  - 1 <= nums.Length <= 10^5.
  - k in [1, number of unique elements].
  - It is guaranteed that the answer is unique.
- **Senior Edge Cases to Defend:**
  - Uniform frequency: All elements appear exactly once (k = unique count).
  - Negative values as dictionary keys (handled naturally by 2's complement hash keys).
  - k = 1 when a single dominant element exists.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Count frequencies with a hash map. Then, invert the relationship using Bucket Sort where index represents frequency [1, N] for guaranteed O(N) linear time; or stream through a Min-Heap of size k for O(N log k) online processing.
- **Sample 1:**
  - **Input:** `nums = [1, 1, 1, 2, 2, 3]`, `k = 2`
  - **Output:** `[1, 2]`
- **Sample 2:**
  - **Input:** `nums = [1]`, `k = 1`
  - **Output:** `[1]`

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)
- **3.1 The Intuitive Spark & Conceptual Metaphor:**
  - *Frequency Inversion / Pigeonhole Buckets:* The maximum frequency any number can possibly achieve in an array of length N is N. Instead of sorting unique numbers by frequency (which takes O(U log U)), create N + 1 distinct buckets where slot f contains all numbers that occurred exactly f times. Walk backward from bucket N down to 1, harvesting numbers until k items are gathered. This completely bypasses comparison sorting!
- **3.2 The Naive Bottleneck & Redundant Computation:**
  - Sorting unique elements by frequency using `Array.Sort` or LINQ `OrderByDescending` takes `O(U log U)` time, where `U` is the number of unique elements. When most numbers in the array are unique, `U` is nearly as large as `N`, so sorting them burns unnecessary logarithmic time even though every frequency is already capped at `N`.
- **3.3 The Breakthrough Insight & Why It Works:**
  - **Bucket Boundedness Rule:** Every number in `nums` must appear at least once and at most `N` times, so its frequency always fits cleanly into a bucket index from `1` to `N`.
  - Scanning buckets backward from `N` down to `1` guarantees that every element we collect has a frequency greater than or equal to anything left in lower buckets—giving us the top `k` without a single comparison sort.
- **3.4 Visual Architecture & Bucket Inversion:**
  - **Frequency Map -> Inverted Buckets:** First count occurrences in `{num: freq}`, then place each `num` into `buckets[freq]`. Finally, walk `f` backward from `N` down to `1` and collect until `k` items are gathered.
  - **Example (`nums = [1, 1, 1, 2, 2, 3], k = 2`):** `buckets[3] = [1]` -> `buckets[2] = [2]` -> `buckets[1] = [3]`. Scanning from `N` downward yields `[1, 2]` in `O(N)` time without sorting.
- **3.5 State Transition Triggers & Decision Gates:**
  - Frequency Counting Gate: `map[num] = map.GetValueOrDefault(num, 0) + 1;`
  - Bucket Placement Gate: `buckets[freq].Add(num);`
  - Harvest Termination Gate: `if (gathered == k) break;`
- **3.6 Concrete Step-by-Step State Trace (Happy Path & Edge Case):**
  - **Happy Path:** `nums = [1, 1, 1, 2, 2, 3]`, `k = 2`

  | Phase | Structure State | Detail |
  | :--- | :--- | :--- |
  | Freq Map | `{ 1: 3, 2: 2, 3: 1 }` | Count completed in O(N) pass |
  | Inverted Buckets | `bucket[1] = [3]`, `bucket[2] = [2]`, `bucket[3] = [1]` | Grouped by frequency |
  | Harvest f = 6 ... 4 | Null / Empty | Skipped |
  | Harvest f = 3 | `bucket[3]` contains `1` | Gathered: `[1]`, count = 1 |
  | Harvest f = 2 | `bucket[2]` contains `2` | Gathered: `[1, 2]`, count = 2 => **STOP (k reached)** |

  - **Edge Case (Uniform Frequencies & Negative Values):** `nums = [7, -3, 10]`, `k = 3`.
    - *Step 1 (Freq Map):* `{ 7: 1, -3: 1, 10: 1 }` (negative keys hash cleanly).
    - *Step 2 (Buckets):* `bucket[1] = [7, -3, 10]`, `bucket[2] = null`, `bucket[3] = null`.
    - *Step 3 (Harvest):* `f = 3` and `f = 2` are skipped; at `f = 1`, we collect `7`, `-3`, and `10`, hitting `gathered == 3` and returning `[7, -3, 10]`.

- **3.7 What to Say Out Loud (45-Minute Interview Talk Track):**
  > "After counting frequencies in an `O(N)` hash map, the naive next step is sorting the unique `(value, frequency)` pairs, which costs `O(U log U)`—or `O(N log N)` when every number is unique. Since the prompt asks for better than `O(N log N)`, the key observation is that a number's frequency can never exceed `N`. So instead of sorting, I can invert the map into `N + 1` frequency buckets and walk backward from `N` down to `1` until I collect `k` items in `O(N)` time. If memory is tight or `k` is tiny compared to `U`, I can instead stream the frequency pairs through a Min-Heap of size `k` in `O(N + U log k)` time."

### 4. Approach & Complexity Deconstruction
- **4.1 Anchor Points & Approach Selection Criteria:**
  - **Approach 1 (Bucket Sort):** Optimal linear O(N) algorithm. Best when memory permits an array of lists of size N + 1.
  - **Approach 2 (Min-Heap of Size k):** Best when input is streaming or memory footprint must be restricted to O(U + k) without allocating N bucket references.
- **4.2 Step-by-Step Natural Progression Flow:**
  - *Step 1:* Frequency map accumulation.
  - *Step 2:* Populate inverted buckets or push to size-k min-heap.
  - *Step 3:* Harvest elements descending until k elements are found.
  - *Step 4:* Return array.
- **4.3 Alternative Approaches Analysis:**
  - Quickselect on unique pairs `(value, frequency)` achieves average O(U) time and O(U) space, but requires more code than bucket sort.
- **4.4 Multi-Dimensional Complexity & Trade-Off Matrix:**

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
- **Formal Statement:** Given an array of `points` where points[i] = [x_i, y_i] represents a point on the X-Y plane and an integer `k`, return the `k` closest points to the origin (0, 0). Euclidean distance is sqrt(x^2 + y^2).
- **Key Constraints:**
  - 1 <= k <= points.Length <= 10^4.
  - -10^4 <= x_i, y_i <= 10^4.
- **Senior Edge Cases to Defend:**
  - 32-bit Integer Overflow: For coordinates up to 10^4, x^2 <= 10^8, and x^2 + y^2 <= 2 x 10^8, which comfortably fits inside signed 32-bit `int` (`int.MaxValue` ~ 2.14 x 10^9).
  - Distance ties: Any order is valid; tie-breaking stability is not required.
  - Floating point drift: Avoid `Math.Sqrt` entirely; compare squared Euclidean distances directly.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Track the k smallest squared distances using a **Max-Heap** of size k to continually evict the farthest candidate, or use in-place Quickselect for average O(N) performance.
- **Sample 1:**
  - **Input:** `points = [[1, 3], [-2, 2]]`, `k = 1`
  - **Output:** `[[-2, 2]]`
- **Sample 2:**
  - **Input:** `points = [[3, 3], [5, -1], [-2, 4]]`, `k = 2`
  - **Output:** `[[3, 3], [-2, 4]]`

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)
- **3.1 The Intuitive Spark & Conceptual Metaphor:**
  - *Max-Heap Funnel Inversion:* To retain the k *closest* points, you do NOT use a min-heap; you use a **Max-Heap**! Why? Because the *worst* of your current k best candidates sits directly at the root. When a new point arrives, if it is closer than the root, you decapitate the root and insert the closer point. The Max-Heap acts as an adaptive filter ceiling.
- **3.2 The Naive Bottleneck & Redundant Computation:**
  - Computing `sqrt(x^2 + y^2)` is unnecessary work. Because distances are never negative, comparing `x^2 + y^2` gives the exact same ordering as comparing `sqrt(x^2 + y^2)`, without any slow floating-point square roots or precision drift.
  - Sorting all points takes `O(N log N)` time and shuffles elements we do not need in order.
- **3.3 The Breakthrough Insight & Why It Works:**
  - **Monotonic Distance Rule:** Avoid floating-point arithmetic altogether by comparing `x^2 + y^2` as integers.
  - **Max-Heap Eviction Rule:** By keeping a Max-Heap of size `k`, the farthest point among our `k` candidates always sits at the root. Any point we evict is guaranteed to be at least as far away as every point still inside the heap.
- **3.4 Visual Architecture & Ceiling Filter:**
  - **Max-Heap Ceiling Filter (Size `k`):** The heap root always holds the *farthest* point among our current `k` closest candidates. Whenever the heap size exceeds `k`, the root is evicted, leaving only the `k` closest points inside.
- **3.5 State Transition Triggers & Decision Gates:**
  - Enqueue with reversed priority: `maxHeap.Enqueue(pt, distSquared);` (using custom descending comparer).
  - Eviction Gate: `if (maxHeap.Count > k) maxHeap.Dequeue();`
- **3.6 Concrete Step-by-Step State Trace (Happy Path & Edge Case):**
  - **Happy Path:** `points = [[1, 3], [-2, 2]]`, `k = 1`
    - Distances: `P1(1, 3) => 1^2 + 3^2 = 10`; `P2(-2, 2) => (-2)^2 + 2^2 = 8`.

  | Step | Point | Dist^2 | Heap Contents (Max at Root) | Action | Resulting Heap |
  | :--- | :--- | :--- | :--- | :--- | :--- |
  | 1 | `[1, 3]` | 10 | `[ [1, 3]: 10 ]` | Count <= 1 | `[ [1, 3]: 10 ]` |
  | 2 | `[-2, 2]` | 8 | `[ [1, 3]: 10, [-2, 2]: 8 ]` | Count > 1 => Dequeue root `[1, 3]` | `[ [-2, 2]: 8 ]` |

  *Result:* `[-2, 2]` with squared distance `8`.

  - **Edge Case (Distance Ties & Negative Coordinates):** `points = [[-1, 2], [2, -1], [0, 3]]`, `k = 2`.
    - *Step 1 (`[-1, 2]`, dist^2 = 5):* Heap becomes `[ [-1, 2]: 5 ]` (size 1 <= 2).
    - *Step 2 (`[2, -1]`, dist^2 = 5):* Heap becomes `[ [-1, 2]: 5, [2, -1]: 5 ]` (size 2 <= 2; tie preserved).
    - *Step 3 (`[0, 3]`, dist^2 = 9):* Heap becomes `[ [0, 3]: 9, [-1, 2]: 5, [2, -1]: 5 ]` (size 3 > 2). Root `[0, 3]: 9` is evicted, leaving `[ [-1, 2], [2, -1] ]`.

- **3.7 What to Say Out Loud (45-Minute Interview Talk Track):**
  > "A straightforward baseline is sorting all `N` points by `x^2 + y^2` in `O(N log N)` time—dropping the square root right away since `x^2 + y^2` preserves distance order without floating-point issues. The bottleneck is sorting all `N` points when we only need the `k` closest. To improve to `O(N log k)` with `O(k)` memory, I will use a **Max-Heap** of size `k`—not a Min-Heap—so the farthest of our `k` candidates sits at the root and gets evicted whenever a closer point arrives. If mutating the input array is allowed, we can also pivot to Quickselect for `O(N)` average time."

### 4. Approach & Complexity Deconstruction
- **4.1 Anchor Points & Approach Selection Criteria:**
  - **Approach 1 (Max-Heap of Size k):** Best for online/streaming data where points arrive continuously and cannot be stored in an array.
  - **Approach 2 (In-Place Quickselect):** Optimal for batch offline datasets. O(N) average time, O(1) auxiliary space.
- **4.2 Step-by-Step Natural Progression Flow:**
  - *Step 1:* Initialize Max-Heap with custom descending integer comparer.
  - *Step 2:* Iterate over points, compute squared Euclidean distance.
  - *Step 3:* Enqueue; if count exceeds k, dequeue.
  - *Step 4:* Drain heap into output array.
- **4.3 Alternative Approaches Analysis:**
  - Full sort by distance: O(N log N) time, simple one-liner with `Array.Sort`, but wastes significant cycles on large N.
- **4.4 Multi-Dimensional Complexity & Trade-Off Matrix:**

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
- **Formal Statement:** Design a data structure that supports adding numbers from a continuous data stream and finding the running median of all elements received so far in O(1) query time:
  - `void AddNum(int num)`: Adds an integer `num` to the data stream.
  - `double FindMedian()`: Returns the median of all elements so far.
- **Key Constraints:**
  - -10^5 <= num <= 10^5.
  - Up to 5 x 10^4 total calls to `AddNum` and `FindMedian`.
  - At least one element exists before `FindMedian` is called.
- **Senior Edge Cases to Defend:**
  - Even total count: Median is the arithmetic mean of the two middle elements, requiring `double` division `(a + b) / 2.0`.
  - Integer overflow: When adding two large numbers around 10^5, sum does not overflow 32-bit `int`, but defensive casting to `(double)` avoids overflow in generic settings.
  - Streaming identical elements: Dual heaps must handle duplicates without balance skew.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Split data symmetrically into two balanced halves: a **Max-Heap** holds the smaller half of numbers, and a **Min-Heap** holds the larger half. The median sits directly between their roots.
- **Sample 1:**
  - `AddNum(1); AddNum(2); FindMedian()` => 1.5
  - `AddNum(3); FindMedian()` => 2.0

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)
- **3.1 The Intuitive Spark & Conceptual Metaphor:**
  - *The Balanced Hydraulic Seesaw:* Imagine two reservoirs meeting at a central observation point:
    - The left reservoir is capped with a **Max-Heap**; its highest peak is the largest number of the lower half.
    - The right reservoir is seated in a **Min-Heap**; its lowest floor is the smallest number of the upper half.
    - The two roots touch head-to-head at the center!
    - When a new number pours in, it must first be filtered through the left reservoir and bubble its maximum to the right reservoir. If the right reservoir overflows, its smallest element flows back to the left. The water level is maintained such that the left reservoir always holds either the exact same number of elements or exactly 1 more than the right.
- **3.2 The Naive Bottleneck & Redundant Computation:**
  - Maintaining a sorted list via insertion sort takes O(N) time per insertion => O(N^2) across N operations.
  - Re-sorting on every median query takes O(N log N) per query.
  - Dual heaps reduce insertion to O(log N) and median lookup to O(1).
- **3.3 The Breakthrough Insight & Why It Works:**
  - **Ordering Rule:** Every element in the lower half is less than or equal to every element in the upper half (`max(MaxHeap) <= min(MinHeap)`).
  - **Size Balance Rule:** `MaxHeap` always holds either the exact same number of elements as `MinHeap`, or at most `1` extra element (`0 <= MaxHeap.Count - MinHeap.Count <= 1`).
  - **Median Lookup:**
    - If the total count is **odd**, the median is simply `MaxHeap.Peek()`.
    - If the total count is **even**, the median is `(MaxHeap.Peek() + MinHeap.Peek()) / 2.0`.
- **3.4 Visual Architecture & Rebalancing Flow:**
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
- **3.5 State Transition Triggers & Decision Gates:**
  - Phase 1 (Insert): Push `num` into `maxHeap`.
  - Phase 2 (Order Invariant Restoration): Pop largest from `maxHeap` and push into `minHeap`.
  - Phase 3 (Size Invariant Restoration): If `minHeap.Count > maxHeap.Count`, pop smallest from `minHeap` and return to `maxHeap`.
- **3.6 Concrete Step-by-Step State Trace (Happy Path & Edge Case):**
  - **Happy Path:** `AddNum(1)`, `AddNum(2)`, `FindMedian()`, `AddNum(3)`, `FindMedian()`

  | Step | Operation | Action Detail | Max-Heap State | Min-Heap State | Balance Check | Computed Median |
  | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
  | 1 | `AddNum(1)` | Push 1 to Max -> Pop 1 to Min -> Balance: Pop 1 to Max | `[1]` (Count 1) | `[]` (Count 0) | 1 - 0 = 1 (OK) | - |
  | 2 | `AddNum(2)` | Push 2 to Max -> Pop 2 to Min | `[1]` (Count 1) | `[2]` (Count 1) | 1 - 1 = 0 (OK) | - |
  | 3 | `FindMedian()`| Even count (1 == 1) | `[1]` (Root 1) | `[2]` (Root 2) | - | (1 + 2) / 2.0 = 1.5 |
  | 4 | `AddNum(3)` | Push 3 to Max -> Pop 3 to Min -> Balance: Min count (2) > Max (1) => Pop 2 from Min to Max | `[2, 1]` (Count 2) | `[3]` (Count 1) | 2 - 1 = 1 (OK) | - |
  | 5 | `FindMedian()`| Odd count (2 > 1) | `[2, 1]` (Root 2) | `[3]` (Root 3) | - | Max.Peek() = 2.0 |

  - **Edge Case (Duplicate Stream Values & Odd/Even Parity Transitions):** `AddNum(5)`, `AddNum(5)`, `FindMedian()`, `AddNum(5)`, `FindMedian()`

  | Step | Operation | Action Detail | Max-Heap State | Min-Heap State | Parity | Computed Median |
  | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
  | 1 | `AddNum(5)` | Push 5 to Max -> Pop 5 to Min -> Rebalance 5 back to Max | `[5]` (Count 1) | `[]` (Count 0) | Odd | - |
  | 2 | `AddNum(5)` | Push 5 to Max -> Pop 5 to Min | `[5]` (Count 1) | `[5]` (Count 1) | Even | - |
  | 3 | `FindMedian()`| Even parity: average both roots | `[5]` (Root 5) | `[5]` (Root 5) | Even | `(5 + 5) / 2.0 = 5.0` |
  | 4 | `AddNum(5)` | Push 5 to Max -> Pop 5 to Min -> Rebalance 5 back to Max | `[5, 5]` (Count 2) | `[5]` (Count 1) | Odd | - |
  | 5 | `FindMedian()`| Odd parity: return `Max.Peek()` | `[5, 5]` (Root 5) | `[5]` (Root 5) | Odd | `5.0` |

- **3.7 What to Say Out Loud (45-Minute Interview Talk Track):**
  > "A naive baseline is keeping a sorted array and binary-searching on `AddNum`, which gives `O(1)` `FindMedian`—but shifting array elements on every insert makes `AddNum` `O(N)` and `O(N^2)` overall. The bottleneck is maintaining total sorted order when we only ever need the middle one or two values. Instead, I can split the stream into two balanced heaps: a Max-Heap for the lower half and a Min-Heap for the upper half, keeping their sizes within `1` of each other. Every `AddNum` routes through both heaps in `O(log N)` time, and `FindMedian` just peeks at the roots in `O(1)`."

### 4. Approach & Complexity Deconstruction
- **4.1 Anchor Points & Approach Selection Criteria:**
  - **Two Heaps (Standard Industry Solution):** O(log N) insertion, O(1) query. Uses standard language priority queues without complex pointer-based balancing.
  - **Self-Balancing Binary Search Tree / AVL / Red-Black Tree:** Can track median via order statistics, but requires augmented tree nodes (`node.subtreeSize`) which is rarely available in standard libraries.
- **4.2 Step-by-Step Natural Progression Flow:**
  - *Step 1: Setup & Initialization:* Construct `maxHeap` with reverse comparer and `minHeap` with natural comparer.
  - *Step 2: AddNum Routine:* Route candidate through `maxHeap`, filter top into `minHeap`, rebalance counts.
  - *Step 3: FindMedian Routine:* Check parity of heap counts; return top or average.
- **4.3 Alternative Approaches Analysis:**
  - Binary Search insertion on `List<int>`: `BinarySearch` in O(log N) time, followed by `Insert` taking O(N) shift time. Median query is O(1), but total insertion time is O(N^2).
- **4.4 Multi-Dimensional Complexity & Trade-Off Matrix:**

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
