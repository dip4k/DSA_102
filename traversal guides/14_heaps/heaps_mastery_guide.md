# 14. Heaps & Priority Queues Mastery Guide

## Summary Table

| Level | Mental Model | Pointer / State | Drill Problems |
|---|---|---|---|
| 1. Fundamentals | Root always holds the overall min or max | Heap size, root node | [LeetCode 1046: Last Stone Weight] (Easy) |
| 2. Top K Elements | Maintain a size-K gatekeeper heap for a stream | Heap size bounded to K | [LeetCode 215: Kth Largest Element in an Array] (Medium) |
| 3. Merge K Sorted Lists | Multi-way merge via a min-heap | 1 active pointer per list in heap | [LeetCode 23: Merge k Sorted Lists] (Hard) |
| 4. Two Heaps | Partition data into lower and upper halves | Max-heap (`small`) + Min-heap (`large`) | [LeetCode 295: Find Median from Data Stream] (Hard) |

### Heap Pattern Decision Tree

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Q1{"🎯 What is the heap<br/>use case?"}
    Q1 -->|"Dynamic min/max"| L1["⛰️ Level 1: Single Heap<br/>(Last Stone Weight)"]
    Q1 -->|"Top K or Kth element"| L2["🏆 Level 2: Bounded Size-K Heap<br/>(Min-Heap for Top K Largest)"]
    Q1 -->|"K sorted streams/lists"| L3["🔀 Level 3: K-Way Merge<br/>(1 Pointer per List in Heap)"]
    Q1 -->|"Running median / split"| L4["⚖️ Level 4: Two Heaps<br/>(Max-Heap Left + Min-Heap Right)"]

    style Q1 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style L1 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style L2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style L3 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style L4 fill:#fce4ec,stroke:#c2185b,color:#880e4f
```

---

## Level 1: Min/Max Heap Fundamentals

### Everyday Analogy & Intuition
Imagine working at an emergency room triage desk. Patients arrive in any order, and you do not need everyone in the waiting room lined up from least urgent to most urgent—you only ever need to grab the **single most urgent patient** right now, handle them, and occasionally add a new patient (or re-evaluate one) without reshuffling the entire room.

A **Heap (Priority Queue)** gives you that exact superpower. Instead of keeping all `N` elements sorted, a heap only enforces one simple **Golden Rule (Invariant)**: in a **Max-Heap**, every parent is greater than or equal to its children; in a **Min-Heap**, every parent is less than or equal to its children. That single rule guarantees the overall largest (or smallest) element is always sitting right at the root, ready in `O(1)` peek time, while adding or removing an element only ripples down one branch of the tree in `O(log N)` time.

### Clarifying Bounds & Constraints
*   **Input Size (`N`):** Typically `1 <= stones.length <= 30` in LeetCode 1046, though in interviews you should design for `0 <= N <= 10^5`.
*   **Value Range:** Positive integers (`1 <= stones[i] <= 1000` in LC 1046), with duplicates allowed.
*   **Empty / Single Input:** If `stones` is empty, return `0`. If only one stone exists, return its weight immediately.

### From Naive to Optimal (Long-Term Thinking)
1.  **Naive Baseline:** Sort the array (`O(N log N)`), smash the last two stones, insert the leftover stone, and re-sort the array after every smash. That takes `O(N^2 log N)` time (or `O(N^2)` if you linearly scan for the two largest stones each round).
2.  **Computational Bottleneck:** After smashing two stones, `N - 2` stones did not change at all, yet we are paying `O(N log N)` or `O(N)` every single round to rediscover the next largest stones.
3.  **Pattern Pivot:** Whenever a problem says *"repeatedly pick the largest/smallest, modify it, and put it back,"* reach for a **Heap**. Building a heap upfront takes `O(N)` time (or `O(N log N)` with individual insertions), and each smash-and-reinsert round drops from `O(N)` to `O(log N)`.

### What to Say Out Loud (Interview Talk Track)
> "Since we repeatedly need the two heaviest stones and then potentially insert a new stone back into the collection, sorting from scratch each round would cost `O(N^2 log N)`. Instead, I'll use a Max-Heap so we can extract the top two stones and push any leftover difference back in `O(log N)` per round, giving us `O(N log N)` total time."

### Visual Proof & State Transitions
*Simulating [LeetCode 1046: Last Stone Weight] with `[2, 7, 4, 1, 8, 1]`*:

| Step | Action | Heap State (Max-Heap) | Why It Works (Golden Rule) |
|---|---|---|---|
| 1 | Heapify `[2, 7, 4, 1, 8, 1]` | `[8, 7, 4, 1, 2, 1]` | Largest stone (`8`) sits at the root |
| 2 | Pop `8`, then pop `7` | `[4, 2, 1, 1]` | Extracted the two heaviest stones |
| 3 | Push `8 - 7 = 1` | `[4, 2, 1, 1, 1]` | Heap restores order in `O(log N)` |
| 4 | Pop `4`, then pop `2` | `[1, 1, 1]` | Extracted the next two heaviest |
| 5 | Push `4 - 2 = 2` | `[2, 1, 1, 1]` | New heaviest (`2`) bubbles to root |
| 6 | Pop `2`, pop `1`, push `1` | `[1, 1, 1]` -> `[1]` | Final remaining stone is `1` |

### Complexity Deconstruction
*   **Time Complexity:** `O(N log N)`. Heapifying `N` elements takes `O(N)` in Python (or `O(N log N)` if inserting one by one in C#), and the loop runs at most `N - 1` times, performing up to 3 heap operations (`O(log N)` each) per iteration.
*   **Auxiliary Space:** `O(N)` to store the heap elements.
*   **Output Space:** `O(1)` (returns a single integer).

### Complete Commented Code (Python & C#)

Problem: Given an array of integers representing stone weights, repeatedly smash the two heaviest stones together until at most one stone remains. Return the weight of the last remaining stone.

```python
import heapq

def lastStoneWeight(stones: list[int]) -> int:
    # Guard against empty input so we never index an empty heap
    if not stones:
        return 0

    # Python's heapq is a min-heap only, so negate values to simulate a max-heap
    max_heap = [-s for s in stones]
    heapq.heapify(max_heap)

    # Keep smashing while at least two stones remain
    while len(max_heap) > 1:
        # Pop the two heaviest stones (negate back to positive)
        y = -heapq.heappop(max_heap)
        x = -heapq.heappop(max_heap)

        # Only push the remainder back if the stones did not destroy each other
        if y != x:
            heapq.heappush(max_heap, -(y - x))

    # Return the last remaining stone, or 0 if all stones were destroyed
    return -max_heap[0] if max_heap else 0
```

```csharp
using System;
using System.Collections.Generic;

public class StoneSmasher {
    public int LastStoneWeight(int[] stones) {
        // Guard against null or empty input
        if (stones == null || stones.Length == 0) {
            return 0;
        }

        // C# PriorityQueue is a min-heap by default; invert the comparer for a max-heap
        var pq = new PriorityQueue<int, int>(Comparer<int>.Create((a, b) => b.CompareTo(a)));
        foreach (int s in stones) {
            pq.Enqueue(s, s);
        }

        // Keep smashing while at least two stones remain
        while (pq.Count > 1) {
            int y = pq.Dequeue();
            int x = pq.Dequeue();

            // Only push the remainder back if the stones did not destroy each other
            if (y != x) {
                int diff = y - x;
                pq.Enqueue(diff, diff);
            }
        }

        // Return the last remaining stone, or 0 if all stones were destroyed
        return pq.Count == 1 ? pq.Dequeue() : 0;
    }
}
```

### Edge-Case Dry Runs
*   **Empty array (`[]`):** Guard returns `0` immediately without touching the heap.
*   **Single stone (`[5]`):** Loop condition (`size > 1`) is false, so `5` is returned directly.
*   **Two equal stones (`[4, 4]`):** Both are popped; `4 == 4`, so nothing is pushed back; heap is empty, returning `0`.
*   **All equal odd count (`[3, 3, 3]`):** First two `3`s cancel out; one `3` remains and is returned.

### ⚠️ Gotchas & Pitfalls
*   **Python Max-Heap Negation:** Forgetting to negate back when reading `max_heap[0]` or `heappop(max_heap)` is a classic bug. Keep a consistent habit of negating on both push and pop.
*   **Custom Comparators in C#:** When storing objects, always pass a clear `IComparer<TPriority>` (or `Comparer<T>.Create(...)`) so priority ordering is explicit.

### Drill Problems
*   [LeetCode 1046: Last Stone Weight] (Easy)
*   [LeetCode 703: Kth Largest Element in a Stream] (Easy)

---

## Level 2: Top K Elements

### Everyday Analogy & Intuition
Think of a **3-seat VIP podium** at a race. As runners cross the finish line one by one, you do not need to remember every runner who ever ran—you only care about keeping the **3 fastest runners** on the podium. Who is sitting in the most vulnerable seat on that podium? Not the #1 fastest runner, but the **#3 slowest runner on the podium**! Whenever a new runner arrives, you only compare them against that #3 gatekeeper: if the new runner is faster, the #3 runner gets bumped off and the new runner steps onto the podium.

That is why **Top K Largest** uses a **Min-Heap of size K**. Even though the problem asks for "largest," a Min-Heap keeps the *smallest of the K largest elements* right at the root as our gatekeeper. Anything smaller than that gatekeeper can be safely thrown away forever.

### Clarifying Bounds & Constraints
*   **Input Size (`N`):** `1 <= k <= nums.length <= 10^5`.
*   **Value Range:** Elements can be negative, zero, positive, and contain duplicates (`-10^4 <= nums[i] <= 10^4`).
*   **Invalid Inputs:** Always clarify whether `nums` can be empty or if `k` can exceed `nums.length` (we will add explicit guards for both).

### From Naive to Optimal (Long-Term Thinking)
1.  **Naive Baseline:** Sort the entire array in descending order and return `nums[k - 1]`. That takes `O(N log N)` time.
2.  **Computational Bottleneck:** Sorting puts all `N` elements in order—even the `N - k` elements we do not care about—and it fails completely if the input is an unbounded data stream that does not fit in memory.
3.  **Pattern Pivot:** Keep a **Min-Heap bounded to size `K`**. By evicting the smallest element whenever the heap exceeds size `K`, we only pay `O(log K)` per element instead of `O(log N)`, and we only hold `K` items in memory at a time. *(Note: Quickselect gives `O(N)` average time for static arrays, but the size-K heap is simpler, has guaranteed `O(N log K)` worst-case time, and works seamlessly on streams.)*

### What to Say Out Loud (Interview Talk Track)
> "Sorting the whole array takes `O(N log N)` time and `O(N)` space, which is overkill when we only need the Kth largest element. Instead, I'll maintain a Min-Heap of size `K`—the root acts as a gatekeeper holding the smallest of the top `K` elements seen so far, so after one pass in `O(N log K)` time and `O(K)` space, the root is our answer."

### Visual Proof & State Transitions
*Finding Top 3 Largest (`k = 3`) in `[3, 2, 1, 5, 6, 4]`*:

| Step | Incoming `num` | Action | Min-Heap State | Gatekeeper Meaning |
|---|---|---|---|---|
| 1 | `3, 2, 1` | Push each (size `<= 3`) | `[1, 2, 3]` | Top 3 of `[3, 2, 1]`; gatekeeper is `1` |
| 2 | `5` | Push `5`, size is `4 > 3`, pop `1` | `[2, 5, 3]` | `1` cannot be in Top 3; gatekeeper is `2` |
| 3 | `6` | Push `6`, size is `4 > 3`, pop `2` | `[3, 5, 6]` | `2` is evicted; gatekeeper is `3` |
| 4 | `4` | Push `4`, size is `4 > 3`, pop `3` | `[4, 5, 6]` | `3` is evicted; root `4` is the 3rd largest |

### Complexity Deconstruction
*   **Time Complexity:** `O(N log K)`. We process each of the `N` elements once, and each heap push/pop operates on a heap of at most `K + 1` elements (`O(log K)`).
*   **Auxiliary Space:** `O(K)` for the bounded Min-Heap.
*   **Output Space:** `O(1)` (returns a single integer).

### Complete Commented Code (Python & C#)

Problem: Find the kth largest element in an unsorted array using a bounded min-heap to keep track of the largest k elements seen so far.

```python
import heapq

def findKthLargest(nums: list[int], k: int) -> int:
    # Guard against empty input or out-of-bounds k
    if not nums or k <= 0 or k > len(nums):
        raise ValueError("nums must be non-empty and 1 <= k <= len(nums).")

    min_heap: list[int] = []

    for num in nums:
        # Push first, then evict the smallest if we exceed capacity k
        heapq.heappush(min_heap, num)
        if len(min_heap) > k:
            heapq.heappop(min_heap)

    # The root is the smallest of the k largest elements = the kth largest overall
    return min_heap[0]
```

```csharp
using System;
using System.Collections.Generic;

public class KthLargestFinder {
    public int FindKthLargest(int[] nums, int k) {
        // Guard against null/empty input or out-of-bounds k
        if (nums == null || nums.Length == 0 || k <= 0 || k > nums.Length) {
            throw new ArgumentException("nums must be non-empty and 1 <= k <= nums.Length.");
        }

        var pq = new PriorityQueue<int, int>();

        foreach (int num in nums) {
            // Enqueue first, then dequeue the smallest if we exceed capacity k
            pq.Enqueue(num, num);
            if (pq.Count > k) {
                pq.Dequeue();
            }
        }

        // The root is the smallest of the k largest elements = the kth largest overall
        return pq.Peek();
    }
}
```

### Edge-Case Dry Runs
*   **Single element (`[7], k = 1`):** `7` is pushed, `len == 1 <= k`, returns `7`.
*   **`k = 1` (maximum element):** Heap size stays `1`, constantly evicting the smaller value; ends with the overall maximum.
*   **`k = N` (minimum element):** Nothing is ever evicted; heap holds all `N` elements and root is the overall minimum.
*   **Duplicates (`[3, 2, 3, 1, 2, 4, 5, 5, 6], k = 4`):** Duplicates are kept as distinct entries in the heap, so the 4th largest is `4` (top 4 are `[4, 5, 5, 6]`), matching standard LeetCode semantics.
*   **Negative numbers (`[-1, -5, -2], k = 2`):** Heap holds `[-2, -1]`, returning `-2`.
*   **Invalid `k` (`k = 0` or `k > N`):** Caught immediately by the guard clause before any heap work begins.

### ⚠️ Gotchas & Pitfalls
*   **Heap Direction Mix-Up:** Remember the gatekeeper rule: **"Top K Largest" needs a Min-Heap** (so you can kick out the smallest), while **"Top K Smallest" needs a Max-Heap** (so you can kick out the largest). It feels backwards at first until you picture the VIP podium!
*   **Premature Popping:** Always push the new element *before* checking `size > k` (or only push when `len == k` and `num > heap[0]`). Popping before pushing can evict the wrong element.

### Drill Problems
*   [LeetCode 215: Kth Largest Element in an Array] (Medium)
*   [LeetCode 347: Top K Frequent Elements] (Medium)

---

## Level 3: Merge K Sorted Lists

### Everyday Analogy & Intuition
Imagine you have `K` stacks of graded exam papers on your desk, and **each stack is already sorted** from lowest score at the top to highest score at the bottom. To combine all `K` stacks into one master sorted pile, you never need to dig into the middle of any stack. You only ever need to look at the **top paper of each of the `K` stacks**, pick the lowest score among those `K` tops, place it onto your master pile, and reveal the next paper from that same stack.

A **Min-Heap of size `K`** automates that comparison: instead of scanning all `K` stack tops by eye every single time, the heap keeps the current smallest top paper right at the root in `O(log K)` time.

### Clarifying Bounds & Constraints
*   **Number of Lists (`K`):** `0 <= lists.length <= 10^4`.
*   **Total Nodes (`N`):** Sum of all nodes across all lists is up to `10^4` (or `10^5` in follow-ups).
*   **Null / Empty Lists:** `lists` itself can be empty (`[]`), or individual entries inside `lists` can be `null` / `None` (e.g., `[null, [1, 3], null]`).
*   **Values:** Can be negative, zero, positive, and contain duplicates across different lists.

### From Naive to Optimal (Long-Term Thinking)
1.  **Naive Baseline:** Traverse every linked list, dump all `N` values into an array, sort the array (`O(N log N)`), and build a new linked list. Alternatively, merge lists one by one (`L1 + L2`, then `+ L3`, etc.), which takes `O(N * K)` time because early nodes get re-traversed up to `K` times.
2.  **Computational Bottleneck:** Dumping and sorting throws away the huge gift the problem gave us—each list is *already sorted*! Meanwhile, scanning all `K` list heads linearly on every step costs `O(K)` per node.
3.  **Pattern Pivot:** Hold **at most one active node per list** in a Min-Heap. Because each list is sorted, the next smallest node globally *must* be one of the `K` current heads. Popping the minimum takes `O(log K)` and pushing `node.next` keeps the heap fed.

> [!NOTE]
> Priority queues are frequently combined with greedy decision strategies (e.g., dynamically scheduling tasks or selecting earliest ending meetings). See [Greedy Traversal Mastery Curriculum](../19_greedy/greedy_mastery_guide.md#level-3-pqheap-greedy).

### What to Say Out Loud (Interview Talk Track)
> "Because each of the `K` lists is already sorted, the smallest remaining node globally has to be one of the `K` current list heads. Instead of scanning all `K` heads every step in `O(N * K)` time, I'll put the non-null heads into a Min-Heap of size at most `K`. Each pop and push takes `O(log K)`, giving `O(N log K)` total time and `O(K)` auxiliary space."

### Visual Proof & State Transitions
*Merging `L1: [1, 4, 5]`, `L2: [1, 3, 4]`, `L3: [2, 6]`*:

| Step | Action | Min-Heap State `(Val, ListIdx)` | Merged Output |
|---|---|---|---|
| 1 | Push non-null heads | `(1, L1), (1, L2), (2, L3)` | `[]` |
| 2 | Pop `(1, L1)`, push `L1.next (4)` | `(1, L2), (2, L3), (4, L1)` | `[1]` |
| 3 | Pop `(1, L2)`, push `L2.next (3)` | `(2, L3), (3, L2), (4, L1)` | `[1, 1]` |
| 4 | Pop `(2, L3)`, push `L3.next (6)` | `(3, L2), (4, L1), (6, L3)` | `[1, 1, 2]` |

### Complexity Deconstruction
*   **Time Complexity:** `O(N log K)`, where `N` is the total number of nodes across all `K` lists. Every node is pushed and popped from the heap exactly once, and the heap never holds more than `K` nodes.
*   **Auxiliary Space:** `O(K)` for the Min-Heap holding at most one node per list.
*   **Output Space:** `O(1)` extra space if we relink the existing `ListNode` pointers in-place (or `O(N)` if creating new nodes).

### Complete Commented Code (Python & C#)

Problem: Merge k sorted linked lists into a single sorted linked list by maintaining a min-heap of the current smallest elements from each list.

```python
import heapq
from typing import Optional

class ListNode:
    def __init__(self, val: int = 0, next: Optional["ListNode"] = None):
        self.val = val
        self.next = next

def mergeKLists(lists: list[Optional[ListNode]]) -> Optional[ListNode]:
    # Guard against empty input list
    if not lists:
        return None

    min_heap: list[tuple[int, int, ListNode]] = []

    # Push the head of every non-empty list; include index 'i' to break ties
    # because ListNode does not implement '<' comparisons in Python
    for i, node in enumerate(lists):
        if node is not None:
            heapq.heappush(min_heap, (node.val, i, node))

    dummy = ListNode(0)
    curr = dummy

    # Extract the global minimum and advance that list's pointer
    while min_heap:
        _, i, node = heapq.heappop(min_heap)
        curr.next = node
        curr = curr.next

        if node.next is not None:
            heapq.heappush(min_heap, (node.next.val, i, node.next))

    return dummy.next
```

```csharp
using System.Collections.Generic;

public class ListNode {
    public int val;
    public ListNode next;
    public ListNode(int val = 0, ListNode next = null) {
        this.val = val;
        this.next = next;
    }
}

public class KListMerger {
    public ListNode MergeKLists(ListNode[] lists) {
        // Guard against null or empty input array
        if (lists == null || lists.Length == 0) {
            return null;
        }

        var pq = new PriorityQueue<ListNode, int>();

        // Enqueue the head of every non-null list
        foreach (ListNode head in lists) {
            if (head != null) {
                pq.Enqueue(head, head.val);
            }
        }

        var dummy = new ListNode(0);
        ListNode curr = dummy;

        // Extract the global minimum and advance that list's pointer
        while (pq.Count > 0) {
            ListNode node = pq.Dequeue();
            curr.next = node;
            curr = curr.next;

            if (node.next != null) {
                pq.Enqueue(node.next, node.next.val);
            }
        }

        return dummy.next;
    }
}
```

### Edge-Case Dry Runs
*   **Empty outer list (`[]`):** Guard returns `None` / `null` immediately.
*   **List of empty/null lists (`[null, null]`):** Loop skips all `null` heads; heap stays empty; returns `dummy.next` (`None` / `null`).
*   **Single list (`[[1, 2, 3]]`):** Heap size stays `1`, simply walking through the single list in `O(N)` time.
*   **Duplicate values across lists (`[[1, 2], [1, 2]]`):** Python tie-breaker index `i` prevents `TypeError: '<' not supported between instances of 'ListNode'`.
*   **Negative numbers (`[[-5, -1], [-3, 0]]`):** Min-heap orders negatives naturally, producing `[-5, -3, -1, 0]`.

### ⚠️ Gotchas & Pitfalls
*   **Tie-Breaking in Python:** Pushing `(node.val, node)` crashes whenever two nodes share the same value because Python tries to compare the second tuple element (`ListNode`). Always insert a unique tie-breaker like `(node.val, i, node)`.
*   **Null Inner Lists:** Never push `null` / `None` heads into the heap; always check `if node is not None` first.

### Drill Problems
*   [LeetCode 23: Merge k Sorted Lists] (Hard)
*   [LeetCode 373: Find K Pairs with Smallest Sums] (Medium)

---

## Level 4: Two Heaps (Running Median)

### Everyday Analogy & Intuition
Imagine two groups of people standing in a hallway, facing each other at the **exact middle line** of the room. Everyone on the left side (`small`) is shorter than or equal to everyone on the right side (`large`). To find the median height of the whole room instantly, you only need to look at two people: the **tallest person on the left** (standing right at the middle line) and the **shortest person on the right** (also standing right at the middle line).

That is the **Two Heaps** pattern:
*   `small` is a **Max-Heap** holding the lower half of the numbers (its root is the *tallest* of the small half).
*   `large` is a **Min-Heap** holding the upper half of the numbers (its root is the *shortest* of the large half).

As long as we keep two simple **Golden Rules (Invariants)** true after every insert:
1.  **Order Rule:** Every number in `small` is less than or equal to every number in `large` (`max(small) <= min(large)`).
2.  **Balance Rule:** Both heaps stay equal in size, or `small` has at most **1 extra element** (`len(small) == len(large)` or `len(small) == len(large) + 1`).

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    In["📥 Push num to small (Max-Heap)"] --> V{"⚖️ max(small) &gt; min(large)?"}
    V -->|"Yes"| MoveR["➡️ Move top of small to large"]
    V -->|"No"| Size{"📏 Check Size Balance"}
    MoveR --> Size
    Size -->|"small &gt; large + 1"| BalR["➡️ Move top of small to large"]
    Size -->|"large &gt; small"| BalL["⬅️ Move top of large to small"]
    Size -->|"Balanced"| Done["✅ Invariants Preserved"]

    style In fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style V fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Size fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style MoveR fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style BalR fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style BalL fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style Done fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

### Clarifying Bounds & Constraints
*   **Call Volume:** Up to `5 * 10^4` calls to `addNum` and `findMedian`.
*   **Value Range:** `-10^5 <= num <= 10^5` in LeetCode 295, or full 32-bit signed integers (`int.MinValue` to `int.MaxValue`) in production interviews—which means averaging two integers requires overflow protection!
*   **Empty Stream:** Clarify what `findMedian()` should do if called before any `addNum()` call (we will throw an explicit exception).

### From Naive to Optimal (Long-Term Thinking)
1.  **Naive Baseline:** Append every number to an array and re-sort on `findMedian()` (`O(N log N)` per median query), or keep the array sorted via insertion sort on `addNum()` (`O(N)` per insert due to array shifting).
2.  **Computational Bottleneck:** We are paying `O(N)` or `O(N log N)` to keep *every* element sorted, even though the median only depends on the **1 or 2 middle elements**.
3.  **Pattern Pivot:** Split the stream at the median using two heaps (`small` Max-Heap + `large` Min-Heap). Now `addNum()` only rebalances two heap roots in `O(log N)` time, and `findMedian()` peeks at the two roots in `O(1)` time!

### What to Say Out Loud (Interview Talk Track)
> "Keeping a sorted list would cost `O(N)` per insertion because of element shifting. Since we only ever need the middle one or two values, I'll partition the stream into a Max-Heap for the lower half and a Min-Heap for the upper half, keeping their sizes within 1 of each other. That gives us `O(log N)` for `addNum` and `O(1)` for `findMedian`."

### Visual Proof & State Transitions
*Stream: `[2, 1, 5, 7, 2, 0, 5]`*

| Step | Input | `small` (Max-Heap) | `large` (Min-Heap) | Median | Balance Status |
|---|---|---|---|---|---|
| 1 | `2` | `[2]` | `[]` | `2.0` | `small` has +1 element |
| 2 | `1` | `[1]` | `[2]` | `1.5` | Sizes equal (`1 == 1`) |
| 3 | `5` | `[2, 1]` | `[5]` | `2.0` | `small` has +1 element |
| 4 | `7` | `[2, 1]` | `[5, 7]` | `3.5` | Sizes equal (`2 == 2`) |
| 5 | `2` | `[2, 2, 1]` | `[5, 7]` | `2.0` | `small` has +1 element |

### Complexity Deconstruction
*   **Time Complexity:**
    *   `addNum`: `O(log N)` — at most 2 pushes and 2 pops across heaps of size `~N/2`.
    *   `findMedian`: `O(1)` — peeks at the top of `small` (and `large` if total count is even).
*   **Auxiliary Space:** `O(N)` to store all elements seen so far across both heaps.
*   **Output Space:** `O(1)` per query (returns a single `double` / `float`).

### Complete Commented Code (Python & C#)

Problem: Design a data structure that supports adding integer numbers from a data stream and finding the median of all elements seen so far.

```python
import heapq

class MedianFinder:
    def __init__(self):
        # small is a max-heap (stored negated) for the lower half
        # large is a min-heap for the upper half
        self.small: list[int] = []
        self.large: list[int] = []

    def addNum(self, num: int) -> None:
        # 1. Always push into small first
        heapq.heappush(self.small, -num)

        # 2. Enforce Order Rule: max(small) <= min(large)
        if self.small and self.large and (-self.small[0] > self.large[0]):
            val = -heapq.heappop(self.small)
            heapq.heappush(self.large, val)

        # 3. Enforce Balance Rule: len(small) == len(large) or len(small) == len(large) + 1
        if len(self.small) > len(self.large) + 1:
            val = -heapq.heappop(self.small)
            heapq.heappush(self.large, val)
        elif len(self.large) > len(self.small):
            val = heapq.heappop(self.large)
            heapq.heappush(self.small, -val)

    def findMedian(self) -> float:
        # Guard against querying an empty stream
        if not self.small:
            raise ValueError("Cannot find median of an empty stream.")

        if len(self.small) > len(self.large):
            return float(-self.small[0])
        return (-self.small[0] + self.large[0]) / 2.0
```

```csharp
using System;
using System.Collections.Generic;

public class MedianFinder {
    // small is a max-heap for the lower half; large is a min-heap for the upper half
    private readonly PriorityQueue<int, int> small;
    private readonly PriorityQueue<int, int> large;

    public MedianFinder() {
        small = new PriorityQueue<int, int>(Comparer<int>.Create((a, b) => b.CompareTo(a)));
        large = new PriorityQueue<int, int>();
    }

    public void AddNum(int num) {
        // 1. Always enqueue into small first
        small.Enqueue(num, num);

        // 2. Enforce Order Rule: max(small) <= min(large)
        if (small.Count > 0 && large.Count > 0 && small.Peek() > large.Peek()) {
            int val = small.Dequeue();
            large.Enqueue(val, val);
        }

        // 3. Enforce Balance Rule: small.Count == large.Count or small.Count == large.Count + 1
        if (small.Count > large.Count + 1) {
            int val = small.Dequeue();
            large.Enqueue(val, val);
        } else if (large.Count > small.Count) {
            int val = large.Dequeue();
            small.Enqueue(val, val);
        }
    }

    public double FindMedian() {
        // Guard against querying an empty stream (small always holds >= large.Count items)
        if (small.Count == 0) {
            throw new InvalidOperationException("Cannot find median of an empty stream.");
        }

        if (small.Count > large.Count) {
            return small.Peek();
        }

        // Cast to long before adding so two large 32-bit ints (e.g., int.MaxValue) never overflow
        return ((long)small.Peek() + large.Peek()) / 2.0;
    }
}
```

### Edge-Case Dry Runs
*   **Empty stream (`FindMedian()` before any `AddNum`):** Caught by `small.Count == 0` / `not self.small` guard, throwing an explicit exception instead of crashing on an empty peek.
*   **Single element (`[5]`):** `small = [5], large = []`; `small.Count > large.Count` returns `5.0`.
*   **Two elements (`[1, 2]`):** `small = [1], large = [2]`; returns `(1 + 2) / 2.0 = 1.5`.
*   **Duplicates (`[2, 2, 2]`):** `small = [2, 2], large = [2]`; returns `2.0`.
*   **Negative numbers (`[-5, -1, -3]`):** `small = [-3, -5], large = [-1]`; returns `-3.0`.
*   **Extreme 32-bit integers (`[int.MaxValue, int.MaxValue]` in C#):** Casting to `long` before addition computes `4294967294L / 2.0 = 2147483647.0` cleanly without integer overflow.

### ⚠️ Gotchas & Pitfalls
*   **Integer Overflow in C#:** Writing `(small.Peek() + large.Peek()) / 2.0` performs `int` addition *first*, which silently overflows when both values are near `int.MaxValue` or `int.MinValue`. Always cast at least one operand to `long` or `double` before adding.
*   **Skipping the Order Check:** Pushing unconditionally to `small` without checking `max(small) > min(large)` breaks the sorted partition. Always enforce the Order Rule *before* the Balance Rule.

### Drill Problems
*   [LeetCode 295: Find Median from Data Stream] (Hard)
*   [LeetCode 480: Sliding Window Median] (Hard)
