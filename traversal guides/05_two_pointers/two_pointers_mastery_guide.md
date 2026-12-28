# 05. Two Pointers Traversal Mastery Guide

## 1. Summary Table

| Level | Mental Model | Pointer/State | Drill Problems |
| :--- | :--- | :--- | :--- |
| **L1: Converging Pointers** | Shrinking window from both ends. Move the pointer at the limiting boundary inward. | `left` (start), `right` (end) | **LeetCode 167:** Two Sum II (Medium), **LeetCode 15:** 3Sum (Medium), **LeetCode 42:** Trapping Rain Water (Hard) |
| **L2: Fast/Slow Pointers** | Cycle detection or finding the midpoint. Fast moves 2x the speed of slow. | `slow` (1x), `fast` (2x) | **LeetCode 141:** Linked List Cycle (Easy), **LeetCode 142:** Linked List Cycle II (Medium) |
| **L3: Partition Pointers** | Grouping elements into regions in-place without extra memory. | `read` (scanner), `write` (boundary) | **LeetCode 283:** Move Zeroes (Easy), **LeetCode 75:** Sort Colors (Medium) |

### Pattern Selection Decision Tree

When you see an array, string, or linked list problem that asks for `O(1)` extra space, use this decision tree to pick the right two-pointer variant:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start["🎯 Need O(1) Space<br/>Linear Traversal?"] --> Q1{"🔗 Linked List or<br/>Cycle / Middle?"}
    Q1 -->|"Yes"| L2["🐢⚡ L2: Fast & Slow<br/>(1x & 2x Pointers)"]
    Q1 -->|"No (Array / String)"| Q2{"📊 Sorted or Comparing<br/>Opposite Ends?"}
    Q2 -->|"Yes"| L1["👉👈 L1: Converging<br/>(left & right)"]
    Q2 -->|"No (In-Place Grouping)"| L3["✍️ L3: Partition<br/>(read & write)"]

    style Start fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Q1 fill:#fff8e1,stroke:#f57f17,color:#e65100
    style Q2 fill:#fff8e1,stroke:#f57f17,color:#e65100
    style L1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style L2 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style L3 fill:#fce4ec,stroke:#c2185b,color:#880e4f
```

---

## L1: Converging Pointers

### Mental Model & Invariants
Think of converging pointers like you and I holding a pair of **calipers closing inward from both ends** of a sorted array. We place `left` on the smallest remaining candidate and `right` on the largest remaining candidate. Everything outside `[left, right]` has already been safely ruled out, and everything inside `[left, right]` is still in play. Because the array is sorted (or bounded by the shorter wall, as in Trapping Rain Water), moving the limiting pointer inward is the only way we can improve our current answer—so we can discard an entire row or column of pairs in one step without ever skipping the true solution.

### From Naive to Optimal (The Pattern Pivot)
- **Naive Baseline:** Check every possible pair `(i, j)` with nested loops (`O(N^2)` time, `O(1)` auxiliary space), or use a HashSet/HashMap to store seen values (`O(N)` time, `O(N)` auxiliary space).
- **The Bottleneck:** Nested loops re-test combinations that are already guaranteed to be too big or too small. A HashMap avoids nested loops, but it ignores the sorted order and pays `O(N)` extra memory.
- **The Pattern Pivot:** Because the input is sorted, `numbers[left] + numbers[right]` moves predictably when we shift a pointer: moving `left` right increases the sum, and moving `right` left decreases it. That lets us eliminate `N - 1` impossible pairs on every single step and reach `O(N)` time with `O(1)` auxiliary space.

### Interview Readiness: Clarify, Say Out Loud & Edge Cases
- **Clarifying Questions & Bounds:**
  - *Is the array already sorted?* (If not, sorting costs `O(N log N)` time and may change original indices.)
  - *Are indices 0-indexed or 1-indexed?* (Two Sum II is 1-indexed.)
  - *Can we reuse the same element twice?* (No, so the loop condition must be `left < right`, not `left <= right`.)
  - *Could the sum of two or three `int` values overflow 32-bit signed integer bounds?* (In C#, cast to `long` before adding.)
  - *What should we return for `null` or arrays with fewer than 2 elements?*
- **What to Say Out Loud:**
  > "Since the array is sorted, a brute-force nested loop would take `O(N^2)` time, and a hash map would take `O(N)` extra space. Instead, I can place one pointer at the start and one at the end. If the sum is too small, only moving the left pointer can increase it; if it's too large, only moving the right pointer can decrease it. That gives us `O(N)` time and `O(1)` auxiliary space."

### Visual State Trace
Example: Two Sum II (`target = 9`), Array: `[2, 7, 11, 15]`

| Step | `left` (Val) | `right` (Val) | Sum | Choice/Action | Invariant Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `0` (2) | `3` (15) | 17 | `17 > 9`, move `right--` | `[0, 2]` remains to be checked |
| 2 | `0` (2) | `2` (11) | 13 | `13 > 9`, move `right--` | `[0, 1]` remains to be checked |
| 3 | `0` (2) | `1` (7) | 9 | `9 == 9`, Return `[left + 1, right + 1]` | Target Found |

### Concrete Edge-Case Dry Runs
1. **Empty or Single-Element Array (`[]` or `[5]`):** Guard clause returns `[]` immediately because no pair of distinct indices exists.
2. **All Duplicates (`[3, 3, 3]`, `target = 6`):** Step 1 checks `left = 0`, `right = 2`: `3 + 3 == 6` -> returns `[1, 3]`. For 3Sum (`[0, 0, 0, 0]`), `i = 0` finds `[0, 0, 0]`, inner deduplication advances `l` and `r` past duplicates, and outer `if (i > 0 && nums[i] == nums[i - 1]) continue` skips `i = 1`, returning `[[0, 0, 0]]`.
3. **Integer Overflow (`[int.MaxValue, int.MaxValue]`, `target = ...`):** Casting to `long` before adding prevents silent wraparound in C#.

### Code Implementation

#### 1. LeetCode 167: Two Sum II - Input Array Is Sorted (Medium)
**Problem:** Given a 1-indexed sorted array, find two numbers that add up to a specific target and return their indices.

```python
def twoSum(numbers: list[int], target: int) -> list[int]:
    # Guard against empty or single-element input where no pair can exist
    if not numbers or len(numbers) < 2:
        return []

    # 1. Initialize converging pointers at both ends of the sorted array
    left, right = 0, len(numbers) - 1

    # 2. Shrink the window while pointers haven't crossed (strictly distinct elements)
    while left < right:
        # 3. Compute the sum of the two candidates at the boundary
        curr_sum = numbers[left] + numbers[right]
        if curr_sum == target:
            # 4. Target found — return 1-indexed positions
            return [left + 1, right + 1]
        elif curr_sum < target:
            # 5. Sum too small — move left pointer inward to increase sum
            left += 1
        else:
            # 6. Sum too large — move right pointer inward to decrease sum
            right -= 1

    # 7. No valid pair found
    return []
```

```csharp
public int[] TwoSum(int[] numbers, int target) {
    // Guard against null or insufficient elements to form a pair
    if (numbers == null || numbers.Length < 2) {
        return Array.Empty<int>();
    }

    // 1. Initialize converging pointers at both ends of the sorted array
    int left = 0, right = numbers.Length - 1;

    // 2. Shrink the window while pointers haven't crossed (strictly distinct elements)
    while (left < right) {
        // 3. Cast to long to prevent 32-bit integer overflow on extreme values
        long sum = (long)numbers[left] + numbers[right];

        // 4. Target found — return 1-indexed positions
        if (sum == target) {
            return new int[] { left + 1, right + 1 };
        }
        // 5. Sum too small — move left inward to increase sum
        if (sum < target) {
            left++;
        }
        // 6. Sum too large — move right inward to decrease sum
        else {
            right--;
        }
    }

    // 7. No valid pair found
    return Array.Empty<int>();
}
```

- **Complexity Deconstruction (Two Sum II):**
  - **Time Complexity:** `O(N)` — each iteration advances `left` or `right` by 1, so the pointers meet in at most `N` steps.
  - **Auxiliary Space:** `O(1)` — only two index variables (`left`, `right`) and a scalar sum are allocated.
  - **Output Space:** `O(1)` — returns a fixed 2-element array.

---

#### 2. LeetCode 15: 3Sum (Medium)
**Problem:** Find all unique triplets that sum to zero using sorting and two pointers with outer and inner deduplication.

**Intuition (Anchor & Calipers):**
Imagine you want to pick three weights that balance to zero. Instead of guessing all three at once (`O(N^3)`), sort the weights first, pin one weight `nums[i]` as your **anchor**, and then run the exact same Two Sum II calipers (`l` and `r`) on the remaining suffix to hit `-nums[i]`. Sorting gives us a second superpower: identical numbers sit next to each other, so both the outer anchor loop and the inner `l`/`r` pointers can skip duplicates in `O(1)` space without needing a HashSet of triplets.

```python
def threeSum(nums: list[int]) -> list[list[int]]:
    # Guard against inputs with fewer than 3 numbers
    if not nums or len(nums) < 3:
        return []

    # Sort first so we can use converging pointers and skip duplicates cleanly
    nums.sort()
    res = []
    n = len(nums)

    for i in range(n - 2):
        # Optimization: if the smallest anchor is > 0, no triplet can sum to 0
        if nums[i] > 0:
            break
        # Skip duplicate anchor values to avoid duplicate triplets
        if i > 0 and nums[i] == nums[i - 1]:
            continue

        l, r = i + 1, n - 1
        while l < r:
            total = nums[i] + nums[l] + nums[r]
            if total == 0:
                res.append([nums[i], nums[l], nums[r]])
                # Advance both pointers past duplicate values before moving inward
                while l < r and nums[l] == nums[l + 1]:
                    l += 1
                while l < r and nums[r] == nums[r - 1]:
                    r -= 1
                l += 1
                r -= 1
            elif total < 0:
                l += 1  # Need a larger sum
            else:
                r -= 1  # Need a smaller sum

    return res
```

```csharp
public IList<IList<int>> ThreeSum(int[] nums) {
    var res = new List<IList<int>>();
    // Guard against null or inputs with fewer than 3 numbers
    if (nums == null || nums.Length < 3) {
        return res;
    }

    // Sort first so we can use converging pointers and skip duplicates cleanly
    Array.Sort(nums);
    int n = nums.Length;

    for (int i = 0; i < n - 2; i++) {
        // Optimization: if the smallest anchor is > 0, no triplet can sum to 0
        if (nums[i] > 0) break;
        // Skip duplicate anchor values to avoid duplicate triplets
        if (i > 0 && nums[i] == nums[i - 1]) continue;

        int l = i + 1, r = n - 1;
        while (l < r) {
            // Cast to long to prevent 32-bit overflow when summing three ints
            long total = (long)nums[i] + nums[l] + nums[r];
            if (total == 0) {
                res.Add(new List<int> { nums[i], nums[l], nums[r] });
                // Advance both pointers past duplicate values before moving inward
                while (l < r && nums[l] == nums[l + 1]) l++;
                while (l < r && nums[r] == nums[r - 1]) r--;
                l++;
                r--;
            } else if (total < 0) {
                l++; // Need a larger sum
            } else {
                r--; // Need a smaller sum
            }
        }
    }
    return res;
}
```

- **Complexity Deconstruction (3Sum):**
  - **Time Complexity:** `O(N^2)` — sorting takes `O(N log N)`, and for each of the `N` anchors, the inner converging pointers scan the suffix in `O(N)`, giving `O(N^2)` total.
  - **Auxiliary Space:** `O(1)` to `O(N)` depending on the language's sort implementation (e.g., `O(log N)` stack frames for IntroSort in C#, `O(N)` worst-case buffer for Timsort in Python), excluding output.
  - **Output Space:** `O(K)` where `K` is the number of unique triplets returned (worst case `O(N^2)`).

---

#### 3. LeetCode 42: Trapping Rain Water (Hard)
**Problem:** Compute trapped rainwater between elevation bars using two converging pointers maintaining running left and right peaks in `O(1)` space.

**Intuition (The Two-Wall Water Tank):**
Water trapped above any bar `i` is always limited by the **shorter** of two walls: the tallest bar anywhere to its left (`leftMax`) and the tallest bar anywhere to its right (`rightMax`). A naive approach computes prefix-max and suffix-max arrays in `O(N)` space. Why can we do it in `O(1)` space with converging pointers? Suppose `leftMax <= rightMax`. Even if we haven't seen the middle bars yet, we *already* know there is a wall on the right at least as tall as `rightMax` (and therefore `>= leftMax`). That means the water level at `left + 1` is **guaranteed** to be capped by `leftMax`, never by some unknown taller wall on the right. Symmetrically, when `rightMax < leftMax`, the water level at `right - 1` is guaranteed to be capped by `rightMax`.

```python
def trap(height: list[int]) -> int:
    # Guard against empty or <= 2-bar inputs (cannot form a basin)
    if not height or len(height) < 3:
        return 0

    left, right = 0, len(height) - 1
    left_max, right_max = height[left], height[right]
    water = 0

    while left < right:
        # The smaller peak bounds the water level at the inward step
        if left_max <= right_max:
            left += 1
            left_max = max(left_max, height[left])
            # Water above this bar equals the limiting left wall minus bar height
            water += left_max - height[left]
        else:
            right -= 1
            right_max = max(right_max, height[right])
            # Water above this bar equals the limiting right wall minus bar height
            water += right_max - height[right]

    return water
```

```csharp
public int Trap(int[] height) {
    // Guard against null or <= 2-bar inputs (cannot form a basin)
    if (height == null || height.Length < 3) {
        return 0;
    }

    int left = 0, right = height.Length - 1;
    int leftMax = height[left], rightMax = height[right];
    int water = 0;

    while (left < right) {
        // The smaller peak bounds the water level at the inward step
        if (leftMax <= rightMax) {
            left++;
            leftMax = Math.Max(leftMax, height[left]);
            // Water above this bar equals the limiting left wall minus bar height
            water += leftMax - height[left];
        } else {
            right--;
            rightMax = Math.Max(rightMax, height[right]);
            // Water above this bar equals the limiting right wall minus bar height
            water += rightMax - height[right];
        }
    }

    return water;
}
```

- **Complexity Deconstruction (Trapping Rain Water):**
  - **Time Complexity:** `O(N)` — each bar is visited at most once as `left` and `right` converge.
  - **Auxiliary Space:** `O(1)` — only four integer variables (`left`, `right`, `leftMax`, `rightMax`) and `water`.
  - **Output Space:** `O(1)` — returns a single integer.

### ⚠️ Gotchas & Pitfalls
- **Overlapping Pointers:** Using `while left <= right` when you need strictly distinct elements (e.g., Two Sum II where you cannot reuse the same index). Keep it `while left < right`.
- **Skipping Duplicates:** In 3Sum, failing to advance `left` and `right` past duplicate values (or forgetting to skip duplicate outer anchors `i`) produces duplicate triplets in the result.
- **Integer Overflow in C#:** Adding large `int` values in Two Sum II or 3Sum can overflow `int.MaxValue`; cast to `long` first.

---

## L2: Fast/Slow Pointers

### Mental Model & Invariants
Think of fast and slow pointers like **two runners on a track**, where `fast` runs at twice the speed of `slow`. Every time `slow` takes 1 step forward, `fast` takes 2 steps. That simple 2-to-1 ratio gives us two superpowers: on a straight track, `slow` is always halfway behind `fast`, so when `fast` crosses the finish line (`null`), `slow` is standing right at the middle. On a looped track, `fast` closes the gap to `slow` by 1 node on every single tick, which means they are guaranteed to collide without `fast` ever jumping over `slow`.

### From Naive to Optimal (The Pattern Pivot)
- **Naive Baseline:** Traverse the linked list and store every visited node reference in a `HashSet` (`O(N)` time, `O(N)` auxiliary space). If you see a node already in the set, that node is the cycle entry.
- **The Bottleneck:** Storing every node pointer in a `HashSet` costs `O(N)` extra memory, which fails interviews that explicitly require `O(1)` space.
- **The Pattern Pivot:** Relative speed replaces memory. Instead of remembering where we have been, we let `fast` lap `slow`. A `null` terminator proves there is no cycle; a collision proves there is one—all in `O(1)` auxiliary space.

### Interview Readiness: Clarify, Say Out Loud & Edge Cases
- **Clarifying Questions & Bounds:**
  - *Can the input `head` be `null` or a single node?* (Yes—must return `false` / `null` safely.)
  - *Are we allowed to modify node values or `next` pointers?* (Usually no—read-only traversal is expected.)
  - *Do we need just a boolean (LC 141) or the exact cycle entry node (LC 142)?*
- **What to Say Out Loud:**
  > "A HashSet would detect a cycle in `O(N)` time, but it uses `O(N)` extra space. By using a slow pointer moving 1 step and a fast pointer moving 2 steps, `fast` closes the gap by 1 node per iteration inside any cycle, so they're guaranteed to meet in `O(N)` time and `O(1)` space."

### Visual State Trace
Example: Cycle Detection. Cycle exists at node 2. Nodes: `3 -> 2 -> 0 -> -4 -> (back to 2)`

| Step | `slow` Node | `fast` Node | Choice/Action | Invariant Status |
| :--- | :--- | :--- | :--- | :--- |
| 0 | 3 | 3 | Initial state | Distance = 0 |
| 1 | 2 | 0 | `slow = slow.next`, `fast = fast.next.next` | `slow` at pos 1, `fast` at pos 2 |
| 2 | 0 | 2 | `slow = slow.next`, `fast = fast.next.next` | `slow` at pos 2, `fast` at pos 4 |
| 3 | -4 | -4 | `slow = slow.next`, `fast = fast.next.next` | `slow == fast`, Cycle Detected |

### Concrete Edge-Case Dry Runs
1. **Empty List (`head == null`):** `while (fast != null && fast.next != null)` doesn't execute; returns `false` (LC 141) or `null` (LC 142).
2. **1-Node List Without Cycle (`[1] -> null`):** `fast` is at node `1`, `fast.next` is `null`. Loop terminates immediately without null-reference error and returns `false` / `null`.
3. **1-Node Self-Loop (`[1] -> [1]`):** Step 1 moves `slow` to `1` and `fast` to `1`. `slow == fast` triggers immediately; Phase 2 sees `slow` (reset to `head`) already equals `fast` and returns `head`.

### Code Implementation

#### 1. LeetCode 141: Linked List Cycle (Easy)
**Problem:** Given the head of a linked list, determine if it contains a cycle (i.e., some node's `next` pointer points back to a previously visited node).

```python
class ListNode:
    def __init__(self, x):
        self.val = x
        self.next = None

def hasCycle(head: ListNode) -> bool:
    # 1. Initialize both pointers at the head (same starting position)
    slow, fast = head, head

    # 2. Advance while fast can take two steps (guards against null on empty/1-node lists)
    while fast and fast.next:
        # 3. Move slow by 1 step (baseline progression)
        slow = slow.next
        # 4. Move fast by 2 steps (explorer at double speed)
        fast = fast.next.next
        # 5. If they meet, the gap closed — cycle exists
        if slow == fast:
            return True

    # 6. fast reached the end — no cycle in the list
    return False
```

```csharp
public class ListNode {
    public int val;
    public ListNode next;
    public ListNode(int x) { val = x; next = null; }
}

public bool HasCycle(ListNode head) {
    // 1. Initialize both pointers at the head (same starting position)
    ListNode slow = head, fast = head;

    // 2. Advance while fast can take two steps (guards against null on empty/1-node lists)
    while (fast != null && fast.next != null) {
        // 3. Move slow by 1 step (baseline progression)
        slow = slow.next;
        // 4. Move fast by 2 steps (explorer at double speed)
        fast = fast.next.next;

        // 5. If they meet, the gap closed — cycle exists
        if (slow == fast) return true;
    }
    // 6. fast reached the end — no cycle in the list
    return false;
}
```

- **Complexity Deconstruction (Linked List Cycle):**
  - **Time Complexity:** `O(N)` — if acyclic, `fast` reaches `null` in `N / 2` steps; if cyclic, `fast` catches `slow` within at most one full cycle after `slow` enters the loop.
  - **Auxiliary Space:** `O(1)` — only two pointer references (`slow`, `fast`).
  - **Output Space:** `O(1)` — returns a single boolean.

---

#### 2. LeetCode 142: Linked List Cycle II (Medium)
**Problem:** Find the node where the cycle begins in a linked list using Floyd's Phase 2 algorithm.

**Intuition (Why Resetting `slow` to `head` Meets at the Cycle Entry):**
Picture a lollipop-shaped track: a straight trail of length `L` from `head` to the cycle entry, followed by a circular loop of length `C`. Suppose `slow` and `fast` first collide at `x` steps past the cycle entry.
1. Up to the collision, `slow` walked `L + x` steps, and `fast` (at 2x speed) walked `2 * (L + x)` steps.
2. Since they are at the exact same spot on the loop, the extra distance `fast` walked (`L + x`) must be some whole number of full laps around the loop (`k * C`).
3. That means `L = k * C - x`! In plain English: walking `L` steps from `head` lands at the cycle entry, and walking `L` steps from the meeting point (which is already `x` steps into the loop) completes `k` full laps and lands at the **exact same cycle entry**. So when we reset `slow` to `head` and walk both `slow` and `fast` 1 step at a time, they are guaranteed to meet at the cycle entry.

```python
def detectCycle(head: ListNode) -> ListNode:
    # Phase 1: Detect if a cycle exists and find the meeting point
    slow, fast = head, head
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
        if slow == fast:
            break
    else:
        # Loop exited normally without break -> no cycle
        return None

    # Phase 2: Reset slow to head; moving both 1 step at a time meets at cycle entry
    slow = head
    while slow != fast:
        slow = slow.next
        fast = fast.next
    return slow
```

```csharp
public ListNode DetectCycle(ListNode head) {
    // Phase 1: Detect if a cycle exists and find the meeting point
    ListNode slow = head, fast = head;
    bool hasCycle = false;
    while (fast != null && fast.next != null) {
        slow = slow.next;
        fast = fast.next.next;
        if (slow == fast) {
            hasCycle = true;
            break;
        }
    }
    if (!hasCycle) return null;

    // Phase 2: Reset slow to head; moving both 1 step at a time meets at cycle entry
    slow = head;
    while (slow != fast) {
        slow = slow.next;
        fast = fast.next;
    }
    return slow;
}
```

- **Complexity Deconstruction (Linked List Cycle II):**
  - **Time Complexity:** `O(N)` — Phase 1 takes `O(N)` steps to collide, and Phase 2 takes `L` steps (`<= N`) to reach the cycle entry.
  - **Auxiliary Space:** `O(1)` — only two pointer references (`slow`, `fast`) and a boolean flag.
  - **Output Space:** `O(1)` — returns a reference to an existing node.

> **Cross-Reference:** For in-depth linked list pointer mechanics and re-wiring, see the [Linked Lists Guide](../04_linked_lists/linked_lists_mastery_guide.md#level-3-the-multi-view-layer-two-pointers--stitching).

### ⚠️ Gotchas & Pitfalls
- **Null Reference on Fast:** Forgetting to check `fast != null && fast.next != null` before advancing `fast.next.next` causes Null Reference exceptions on empty, odd-length, or even-length lists.
- **Finding Cycle Start (Floyd's Phase 2):** Resetting `slow` to `head` and advancing both at **1x speed** (`fast = fast.next`, not `fast.next.next`) is essential—if `fast` stays at 2x speed, they will not necessarily meet at the entry node.

---

## L3: Partition Pointers

### Mental Model & Invariants
Think of partition pointers like you and I running a **read-head and a write-head** over a tape to organize items in-place without extra memory. The `read` pointer scans every element from left to right, while `write` marks the exact boundary where the next kept element belongs. At every moment, `[0, write - 1]` holds the clean, kept elements, `[write, read - 1]` holds the skipped elements (like zeroes), and `[read, end]` is still unexplored. Swapping `read` with `write` grows the clean region by one without ever losing data or allocating a second array.

### From Naive to Optimal (The Pattern Pivot)
- **Naive Baseline:** Allocate a new array of size `N`, copy all non-zero elements into it in order, and fill the rest with zeroes (`O(N)` time, `O(N)` auxiliary space). For Sort Colors, count `0`s, `1`s, and `2`s in a first pass and overwrite the array in a second pass (`O(2N)` time, `O(1)` space, two passes).
- **The Bottleneck:** Copying into a second array wastes `O(N)` memory, and a two-pass counting sort touches every element twice.
- **The Pattern Pivot:** By maintaining partition boundaries (`write` for 2-way partitions; `lt` and `gt` for 3-way Dutch National Flag), we route each element directly into its final region in a single pass with `O(1)` auxiliary space.

### Interview Readiness: Clarify, Say Out Loud & Edge Cases
- **Clarifying Questions & Bounds:**
  - *Must the relative order of non-zero elements be preserved?* (Yes for Move Zeroes; not applicable for Sort Colors since values are identical within each group.)
  - *Are we mutating the array in-place with `O(1)` extra space?* (Yes.)
  - *Can the array be empty, have 1 element, or consist entirely of zeroes?*
- **What to Say Out Loud:**
  > "Instead of allocating a new array (`O(N)` space) to filter non-zero elements, I'll use a `read` pointer to scan and a `write` pointer to mark the end of the kept region. Every non-zero we find gets swapped to `write`, preserving relative order in a single `O(N)` pass and `O(1)` space."

### Visual State Trace
Example: Move Zeroes, Array: `[0, 1, 0, 3, 12]`

| Step | `read` (Val) | `write` | Array State | Choice/Action | Invariant Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `0` (0) | 0 | `[0, 1, 0, 3, 12]` | Val is 0, skip | `[0, -1]` is valid (empty) |
| 2 | `1` (1) | 0 | `[0, 1, 0, 3, 12]` | Swap `read`/`write`, `write++` | `[0, 0]` contains `[1]` |
| 3 | `2` (0) | 1 | `[1, 0, 0, 3, 12]` | Val is 0, skip | `[0, 0]` contains `[1]` |
| 4 | `3` (3) | 1 | `[1, 0, 0, 3, 12]` | Swap `read`/`write`, `write++` | `[0, 1]` contains `[1, 3]` |
| 5 | `4` (12) | 2 | `[1, 3, 0, 0, 12]` | Swap `read`/`write`, `write++` | `[0, 2]` contains `[1, 3, 12]` |

Final Array: `[1, 3, 12, 0, 0]`

### Concrete Edge-Case Dry Runs
1. **Empty or Single-Element Array (`[]` or `[0]`):** Guard clause returns immediately; no out-of-bounds access.
2. **All Zeroes (`[0, 0, 0]`):** `read` visits each index, `nums[read] != 0` is never true, `write` stays at `0`, array remains `[0, 0, 0]`.
3. **No Zeroes (`[1, 2, 3]`):** `write` and `read` stay in lockstep; guarding `if (read != write)` avoids redundant self-swaps.

### Code Implementation

#### 1. LeetCode 283: Move Zeroes (Easy)
**Problem:** Given an integer array, move all zeroes to the end while maintaining the relative order of the non-zero elements, in-place.

```python
def moveZeroes(nums: list[int]) -> None:
    # Guard against empty or single-element arrays
    if not nums or len(nums) < 2:
        return

    # 1. Initialize write pointer at the start of the "kept" region
    write = 0
    # 2. Scan every element with the read pointer
    for read in range(len(nums)):
        # 3. If current element is non-zero, it belongs in the kept region
        if nums[read] != 0:
            # 4. Avoid redundant self-swap when read == write (e.g., no leading zeroes)
            if read != write:
                nums[write], nums[read] = nums[read], nums[write]
            # 5. Advance write — the kept region grows by one
            write += 1
```

```csharp
public void MoveZeroes(int[] nums) {
    // Guard against null, empty, or single-element arrays
    if (nums == null || nums.Length < 2) {
        return;
    }

    // 1. Initialize write pointer at the start of the "kept" region
    int write = 0;
    // 2. Scan every element with the read pointer
    for (int read = 0; read < nums.Length; read++) {
        // 3. If current element is non-zero, it belongs in the kept region
        if (nums[read] != 0) {
            // 4. Avoid redundant self-swap when read == write (e.g., no leading zeroes)
            if (read != write) {
                int temp = nums[write];
                nums[write] = nums[read];
                nums[read] = temp;
            }
            // 5. Advance write — the kept region grows by one
            write++;
        }
    }
}
```

- **Complexity Deconstruction (Move Zeroes):**
  - **Time Complexity:** `O(N)` — single pass over all `N` elements.
  - **Auxiliary Space:** `O(1)` — only `read`, `write`, and a temporary swap variable.
  - **Output Space:** `O(1)` — modifies the input array in-place.

---

#### 2. LeetCode 75: Sort Colors / Dutch National Flag (Medium)
**Problem:** Sort an array of `0`s, `1`s, and `2`s in-place in a single pass using 3 partition pointers.

```python
def sortColors(nums: list[int]) -> None:
    # Guard against empty or single-element arrays
    if not nums or len(nums) < 2:
        return

    # lt: boundary for 0s, i: scanner, gt: boundary for 2s
    lt, i, gt = 0, 0, len(nums) - 1
    while i <= gt:
        if nums[i] == 0:
            # Swap 0 into the left partition; both lt and i can advance
            nums[lt], nums[i] = nums[i], nums[lt]
            lt += 1
            i += 1
        elif nums[i] == 2:
            # Swap 2 into the right partition; do not increment i so we inspect the swapped value
            nums[i], nums[gt] = nums[gt], nums[i]
            gt -= 1
        else:
            # 1 belongs in the middle partition
            i += 1
```

```csharp
public void SortColors(int[] nums) {
    // Guard against null, empty, or single-element arrays
    if (nums == null || nums.Length < 2) {
        return;
    }

    // lt: boundary for 0s, i: scanner, gt: boundary for 2s
    int lt = 0, i = 0, gt = nums.Length - 1;
    while (i <= gt) {
        if (nums[i] == 0) {
            // Swap 0 into the left partition; both lt and i can advance
            (nums[lt], nums[i]) = (nums[i], nums[lt]);
            lt++;
            i++;
        } else if (nums[i] == 2) {
            // Swap 2 into the right partition; do not increment i so we inspect the swapped value
            (nums[i], nums[gt]) = (nums[gt], nums[i]);
            gt--;
        } else {
            // 1 belongs in the middle partition
            i++;
        }
    }
}
```

- **Complexity Deconstruction (Sort Colors):**
  - **Time Complexity:** `O(N)` — every iteration either increments `i` or decrements `gt`, shrinking the unexplored window `gt - i` by at least 1.
  - **Auxiliary Space:** `O(1)` — only three index variables (`lt`, `i`, `gt`).
  - **Output Space:** `O(1)` — modifies the input array in-place.

### ⚠️ Gotchas & Pitfalls
- **Overwriting Data:** Blindly assigning `nums[write] = nums[read]` without swapping destroys data if elements after `write` need to be preserved (like the zeroes in Move Zeroes).
- **Multiple Partitions (Dutch National Flag):** When dealing with 3 regions in Sort Colors, using `while i <= gt` is crucial because the element at `gt` is still unexamined when `i == gt`. Also, do **not** advance `i` when swapping with `gt`, because the element pulled back from `gt` hasn't been inspected yet (it could be `0` or `2`).
