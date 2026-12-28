# Phase 06: Linked Lists

> **Focus:** Pointer Rewiring Invariants, Sentinel Dummy Nodes, Fast & Slow Pointers (Floyd's Tortoise and Hare), In-Place Reversal, Interleaved Merging, K-Way Merge with Priority Queues, and Subsegment K-Group Reversals.  
> **Source Curriculum:** [`Senior_dsa_question_list.md`](../Senior_dsa_question_list.md) — Phase 6 (Problems #29–#35)

---

## ListNode Definition

```csharp
public class ListNode
{
    public int val;
    public ListNode next;
    public ListNode(int val = 0, ListNode next = null)
    {
        this.val = val;
        this.next = next;
    }
}
```

```python
from typing import Optional


class ListNode:
    def __init__(self, val: int = 0, next: Optional["ListNode"] = None) -> None:
        self.val = val
        self.next = next
```

### Linked List Pattern Decision Tree

```mermaid
flowchart TD
    Start["🔗 Linked List Problem"] --> Q1{"Need to modify
head or merge?"}
    Q1 -->|"Yes"| P1["🧱 Sentinel Dummy Node
(Merge, Remove Nth, K-Group)"]
    Q1 -->|"No"| Q2{"Detect cycle or
find midpoint?"}
    Q2 -->|"Yes"| P2["🐢⚡ Fast & Slow Pointers
(Cycle, Middle, Reorder)"]
    Q2 -->|"No"| Q3{"Reverse links
in-place?"}
    Q3 -->|"Yes"| P3["🔄 Three-Pointer Reversal
(prev, curr, nextTemp)"]
    Q3 -->|"No"| P4["📊 Min-Heap or Divide & Conquer
(Merge K Sorted Lists)"]

    style Start fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style P1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style P2 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style P3 fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style P4 fill:#fce4ec,stroke:#c2185b,color:#880e4f
```

---

## 29. Reverse Linked List (LeetCode #206)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟢 Easy |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#linked-list` `#pointer-reversal` `#iterative-recursive` |
| **LeetCode Link** | [Reverse Linked List](https://leetcode.com/problems/reverse-linked-list/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given the `head` of a singly linked list, reverse the list, and return the reversed list.
- **Key Constraints:**
  - The number of nodes in the list is in the range [0, 5000].
  - `-5000 <= Node.val <= 5000`
  - Follow-up: Can you reverse it both iteratively and recursively?

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Invert the directed edge between every adjacent pair of nodes so that each node points to its predecessor rather than its successor.
- **Sample 1:**
  - **Input:** `head = [1, 2, 3, 4, 5]`
  - **Output:** `[5, 4, 3, 2, 1]`
- **Sample 2:**
  - **Input:** `head = [1, 2]`
  - **Output:** `[2, 1]`
- **Sample 3:**
  - **Input:** `head = []`
  - **Output:** `[]`

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine a line of train cars coupled in one direction: each car has a latch hooking only onto the car ahead. You stand between two cars. To invert the train's travel direction, you must decouple the forward link and reconnect it backward. However, the moment you unhook the car in front of you, the rest of the train rolls away into the void unless you hold onto it with a third hand. Thus, reversing a singly linked list is fundamentally an exercise in **safely caching the forward universe** (`nextTemp`) before inverting the current local coupling (`curr.next = prev`).

#### 3.2 Why the Naive Approach Wastes Work
A naive approach pushes all node references onto an auxiliary stack or extracts all values into a dynamic array (`O(N)` space), and then reconstructs a brand-new list or overwrites values. That costs `O(N)` extra heap memory, creates unnecessary allocations, and doesn't actually rewire the original node links. A brute-force pointer chase that walks to the tail on every step is even worse, taking `O(N^2)` time because you re-scan the remaining chain over and over. To beat both, we want a single-pass `O(N)` in-place rewiring where each pointer is redirected once.

#### 3.3 The Core Insight & Why It Works
Think of the list as two separate pieces at every step of the loop:
1. **The Reversed Front:** A valid reversed list ending at `null`, with its new head pointed to by `prev`.
2. **The Unreversed Rest:** The remaining original nodes starting at `curr`.

At every step, every node before `curr` already points backward to its predecessor, and every node from `curr` onward still points forward as it originally did. By saving `curr.next` in `nextTemp` *before* we overwrite `curr.next = prev`, we safely move `curr` from the front of the unreversed rest to the front of the reversed front—without ever dropping the rest of the chain.

> [!TIP]
> **How to Spot This Pattern in Unseen Problems:** Whenever a problem asks you to reverse a full list, reverse a sublist between positions `left` and `right`, check if a linked list is a palindrome in `O(1)` space, or reorder halves in-place, reach for the **three-pointer reversal (`prev`, `curr`, `nextTemp`)** pattern.

#### 3.4 Pointer Roles & Step-by-Step Mechanics

**Initial State:** `prev = null`, `curr = Node(1)`

**During Iteration:**
- **Reversed Front (Settled):** `... <- (1) <- prev` (links already flipped)
- **Active Node:** `curr` (the node we are flipping right now)
- **Unreversed Rest (Unexplored):** `nextTemp -> (3) -> (4) -> null` (saved forward link)

**Each Step Moves Three Things:**
1. `curr.next = prev` -> flips `curr` to point backward to `prev`.
2. `prev = curr` -> slides the settled boundary forward to `curr`.
3. `curr = nextTemp` -> slides the active cursor forward to the saved next node.

- `prev`: Tracks the head of the already-reversed front (starts at `null`).
- `curr`: Tracks the node we are currently rewiring.
- `nextTemp`: Temporary bookmark so we don't lose the rest of the list when we flip `curr.next`.

#### 3.5 Key Decisions at Every Step
At each step of `while (curr != null)`:
1. **Save first:** `nextTemp = curr.next` (Never flip `curr.next` before saving where the rest of the list lives).
2. **Flip link:** `curr.next = prev` (Point `curr` backward).
3. **Advance `prev`:** `prev = curr` (`curr` is now the new head of the reversed front).
4. **Advance `curr`:** `curr = nextTemp` (Move on to the next unreversed node).
5. **Done:** When `curr == null`, every node has been flipped. Return `prev`.

#### 3.6 Concrete Step-by-Step State Trace
**Happy Path:** `head = [1 -> 2 -> 3 -> null]`

| Step | `prev` | `curr` | `nextTemp` | Rewiring Action (`curr.next`) | Resulting Reversed Chain |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Init** | `null` | `1` | — | None | `null` |
| **Iter 1** | `null` | `1` | `2` | `1.next = null` | `1 -> null` |
| **After 1** | `1` | `2` | `2` | State shift: `prev=1, curr=2` | `1 -> null` |
| **Iter 2** | `1` | `2` | `3` | `2.next = 1` | `2 -> 1 -> null` |
| **After 2** | `2` | `3` | `3` | State shift: `prev=2, curr=3` | `2 -> 1 -> null` |
| **Iter 3** | `2` | `3` | `null` | `3.next = 2` | `3 -> 2 -> 1 -> null` |
| **After 3** | `3` | `null`| `null`| State shift: `prev=3, curr=null` | `3 -> 2 -> 1 -> null` |
| **End** | `3` | `null`| — | Loop terminates (`curr == null`) | Return `prev` (`3`) |

**Edge-Case Dry Runs:**
- **Empty list (`head = []`):** The guard `head == null` triggers immediately and returns `null` without entering the loop.
- **Single node (`head = [1]`):** The guard `head.next == null` triggers immediately and returns `1` unchanged (even without the guard, one iteration sets `1.next = null`, `prev = 1`, `curr = null`, and returns `1`).

#### 3.7 What to Say Out Loud (45-Minute Interview Talk Track)
> "A quick brute-force idea would be to copy the node values into an array or stack and rebuild the list in reverse, which takes `O(N)` time and `O(N)` extra space. We can do better by rewiring the `next` pointers in-place for `O(1)` space. The catch is that once I point `curr.next` backward to `prev`, I lose my link to the rest of the list—so I'll save `curr.next` in a temporary pointer first, flip the link, and slide both `prev` and `curr` forward until `curr` hits `null`."

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1 (Iterative Three-Pointer):** The industry standard for production systems. Operates in strict O(1) auxiliary space, eliminates stack overflow vulnerabilities, and optimizes CPU instruction pipelining.
- **Approach 2 (Recursive Post-Order):** Elegant mathematical formulation utilizing the call stack as an implicit storage mechanism. Crucial for understanding post-order tree traversals and backtracking, but incurs O(N) call stack memory, making it vulnerable to stack overflow on deep lists (N > 5000).

#### 4.2 Step-by-Step Natural Progression Flow
- **Step 1: Setup & Boundaries:** Initialize `prev = null` and `curr = head`. Check for empty list or single-node list (where loop terminates immediately or executes once safely).
- **Step 2: Main Exploration Loop:** Loop as long as `curr != null`.
- **Step 3: Invariant Maintenance & Condition Gates:** Cache `curr.next`, rewire `curr.next = prev`, shift `prev = curr`, shift `curr = nextTemp`.
- **Step 4: Resolution & Return:** When `curr` falls off the end (`null`), `prev` points to the old tail, which is the new head. Return `prev`.

#### 4.3 Alternative Approaches Analysis
- **Recursive Post-Order Inversion:**
  - Base case: `if (head == null || head.next == null) return head;`
  - Inductive step: Recursively reverse the sublist starting at `head.next`:
    `ListNode newHead = ReverseList(head.next);`
  - Rewiring step: At this point, `head.next` is the tail of the newly reversed sublist. We wire `head.next.next = head` and break the old forward link with `head.next = null`.
  - Return `newHead` up the stack.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Metric | Approach 1: Iterative Three-Pointer (Optimal) | Approach 2: Recursive Post-Order |
| :--- | :--- | :--- |
| **Time Complexity (Best / Avg / Worst)** | `O(N)` / `O(N)` / `O(N)` | `O(N)` / `O(N)` / `O(N)` |
| **Auxiliary Space** | `O(1)` strictly | `O(N)` stack frames |
| **Output Space** | `O(1)` (in-place rewiring) | `O(1)` (in-place rewiring) |
| **Cache Locality** | High spatial locality along traversal | Moderate (call stack thrashing) |
| **In-Place Mutability** | In-place destructive mutator | In-place destructive mutator |
| **Streaming Suitability** | High (single pass, immediate output pointer) | Low (must reach terminal node before rewiring) |

---

### 5. Production C# Implementations

```csharp
// ============================================================================
// HEADER ANCHOR BLOCK: Problem #29 - Reverse Linked List
// Core Pattern: Three-Pointer In-Place Edge Inversion
// Primary Invariant: prev anchors reversed prefix; curr anchors unreversed suffix.
// Overflow Defense: Iterative avoids call-stack exhaustion on lists of N >= 10^5.
// ============================================================================
```

#### Implementation 1: Iterative Three-Pointer (Optimal `O(1)` Space)
```csharp
public class Solution
{
    public ListNode ReverseList(ListNode head)
    {
        // Sentinel/Boundary Check: Empty list or single node requires no rewiring
        if (head == null || head.next == null)
        {
            return head;
        }

        ListNode prev = null;       // Settled frontier: head of reversed prefix
        ListNode curr = head;       // Active frontier: node being redirected

        // Invariant: Nodes before 'curr' are fully reversed with head at 'prev'
        while (curr != null)
        {
            // Gate 1: Cache the forward pointer before decoupling
            ListNode nextTemp = curr.next;

            // Gate 2: Invert the local pointer to reference predecessor
            curr.next = prev;

            // Gate 3: Advance settled frontier to include curr
            prev = curr;

            // Gate 4: Step forward into unexplored territory
            curr = nextTemp;
        }

        // 'prev' now rests on the former tail, which is the new head of the reversed list
        return prev;
    }
}
```

#### Implementation 2: Recursive Post-Order (`O(N)` Call Stack)
```csharp
public class SolutionRecursive
{
    public ListNode ReverseList(ListNode head)
    {
        // Base Case: Empty list or reached the original tail node
        if (head == null || head.next == null)
        {
            return head; // This tail becomes the new overall head
        }

        // Recursive Step: Reverse the remaining sublist; newHead propagates up unchanged
        ListNode newHead = ReverseList(head.next);

        // Rewire Invariant: head.next is currently the tail of the reversed sublist.
        // Direct its next pointer back to head.
        head.next.next = head;

        // Decouple original forward link to eliminate circular reference
        head.next = null;

        return newHead;
    }
}
```

---

### 6. Production Python Implementations

#### Implementation 1: Iterative Three-Pointer (Optimal `O(1)` Space)
```python
from typing import Optional


class Solution:
    def reverseList(self, head: Optional[ListNode]) -> Optional[ListNode]:
        # Guard: Empty list or single node requires no rewiring
        if head is None or head.next is None:
            return head

        prev: Optional[ListNode] = None  # Settled frontier: head of reversed prefix
        curr: Optional[ListNode] = head  # Active frontier: node being redirected

        while curr is not None:
            # Cache the forward pointer before decoupling curr.next
            next_temp = curr.next
            # Invert the local pointer to reference predecessor
            curr.next = prev
            # Advance settled frontier and exploration cursor
            prev = curr
            curr = next_temp

        # prev now rests on the former tail, which is the new head
        return prev
```

#### Implementation 2: Recursive Post-Order (`O(N)` Call Stack)
```python
from typing import Optional


class SolutionRecursive:
    def reverseList(self, head: Optional[ListNode]) -> Optional[ListNode]:
        # Base Case: Empty list or reached the original tail node
        if head is None or head.next is None:
            return head

        # Reverse the remaining sublist; new_head propagates up unchanged
        new_head = self.reverseList(head.next)

        # head.next is now the tail of the reversed sublist; point it back to head
        head.next.next = head
        # Break original forward link to avoid a 2-node cycle
        head.next = None

        return new_head
```

---

## 30. Merge Two Sorted Lists (LeetCode #21)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟢 Easy |
| **Priority** | ⚪ Reinforcement |
| **Pattern Tags** | `#linked-list` `#sentinel-node` `#two-pointers` |
| **LeetCode Link** | [Merge Two Sorted Lists](https://leetcode.com/problems/merge-two-sorted-lists/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** You are given the heads of two sorted linked lists `list1` and `list2`. Merge the two lists into one sorted list by splicing together the nodes of the first two lists. Return the head of the merged linked list.
- **Key Constraints:**
  - The number of nodes in both lists is in the range [0, 50].
  - `-100 <= Node.val <= 100`
  - Both `list1` and `list2` are sorted in non-decreasing order.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Zipper-merge two monotonically non-decreasing linked sequences into a single sorted chain by comparing heads and splicing pointers in-place.
- **Sample 1:**
  - **Input:** `list1 = [1, 2, 4]`, `list2 = [1, 3, 4]`
  - **Output:** `[1, 1, 2, 3, 4, 4]`
- **Sample 2:**
  - **Input:** `list1 = []`, `list2 = []`
  - **Output:** `[]`
- **Sample 3:**
  - **Input:** `list1 = []`, `list2 = [0]`
  - **Output:** `[0]`

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Picture two sorted conveyor belts delivering items to a single packing station. At each instant, the operator looks at the items at the front of both belts, picks the smaller one, and attaches it to the end of the finished line. A **sentinel dummy node** acts as a permanent immovable anchor peg driven into the ground: rather than writing complex conditional branches to figure out which belt provides the very first item (the true head), we anchor our building chain to the dummy node and let the cursor append uniformly.

#### 3.2 Why the Naive Approach Wastes Work
A naive approach might dump all values from both lists into an array, sort the array (`O((M + N) log(M + N))` time), and allocate a brand-new linked list (`O(M + N)` space). That throws away the fact that both lists are already sorted and wastes heap memory. Also, if you skip the sentinel dummy node, you have to write extra `if (mergedHead == null)` checks just to pick the very first node.

#### 3.3 The Core Insight & Why It Works
Because both lists are already sorted from smallest to largest, the smallest remaining node overall *must* be sitting at the front of either `list1` (`p1`) or `list2` (`p2`). At each step, we simply compare `p1.val` and `p2.val`, attach the smaller node to `tail.next`, and advance that list's pointer. Even better: as soon as one list runs out, everything left in the other list is already sorted and greater than or equal to what we've merged so far, so we can splice the entire remainder in one `O(1)` step with `tail.next = p1 ?? p2`.

> [!TIP]
> **How to Spot This Pattern in Unseen Problems:** Whenever a problem asks you to build a new list from scratch, merge sorted lists, or modify/delete the `head` node without awkward `if (head == null)` special cases, immediately create a **sentinel `dummy` node** and return `dummy.next`.

#### 3.4 Pointer Roles & Step-by-Step Mechanics

**Sentinel Anchor & Cursor Flow:**
1. **Settled Chain:** `dummy (-1) -> 1 -> 1 -> tail` (`tail` always points to the last settled node).
2. **Active Streams:** `p1 -> 2 -> 4 -> null` and `p2 -> 3 -> 4 -> null`.
3. **Comparison & Splice:** Since `p1.val (2) <= p2.val (3)`, we splice `tail.next = p1`, advance `p1 = p1.next`, and advance `tail = tail.next`.

- `dummy`: Anchor node sitting right before the real merged head, eliminating null-head edge cases.
- `tail`: Builder pointer that always points to the last node we attached.
- `p1`, `p2`: Read cursors scanning `list1` and `list2`.

#### 3.5 Key Decisions at Every Step
At each step of `while (p1 != null && p2 != null)`:
- **Compare:** If `p1.val <= p2.val`:
  - `tail.next = p1` (attach `p1` to the merged chain).
  - `p1 = p1.next` (advance `list1`).
- **Otherwise:**
  - `tail.next = p2` (attach `p2` to the merged chain).
  - `p2 = p2.next` (advance `list2`).
- **Advance `tail`:** `tail = tail.next` so `tail` stays at the end of the merged list.
- **Attach remainder:** Once the loop ends, at most one list still has nodes left. Run `tail.next = p1 ?? p2`.

#### 3.6 Concrete Step-by-Step State Trace
**Happy Path:** `list1 = [1, 2, 4]`, `list2 = [1, 3, 4]`

| Step | `p1.val` | `p2.val` | Decision (`<=`) | Spliced Node | `tail` Position | Remaining Streams |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Init** | `1` | `1` | `p1 <= p2` | Node `1` (from L1) | `dummy -> 1(L1)` | L1: `[2, 4]`, L2: `[1, 3, 4]` |
| **Iter 1** | `2` | `1` | `p2 < p1` | Node `1` (from L2) | `... -> 1(L2)` | L1: `[2, 4]`, L2: `[3, 4]` |
| **Iter 2** | `2` | `3` | `p1 <= p2` | Node `2` (from L1) | `... -> 2(L1)` | L1: `[4]`, L2: `[3, 4]` |
| **Iter 3** | `4` | `3` | `p2 < p1` | Node `3` (from L2) | `... -> 3(L2)` | L1: `[4]`, L2: `[4]` |
| **Iter 4** | `4` | `4` | `p1 <= p2` | Node `4` (from L1) | `... -> 4(L1)` | L1: `null`, L2: `[4]` |
| **Residual**| `null`| `4` | Loop exited | Attach `p2` (`4`) | `... -> 4(L2)` | Done in O(1) |

**Edge-Case Dry Runs:**
- **One empty list (`list1 = []`, `list2 = [0]`):** `p1` is `null`, so the `while` loop never runs. The residual step sets `dummy.next = p2` (`[0]`), and we return `dummy.next` (`[0]`).
- **Both empty (`list1 = []`, `list2 = []`):** The `while` loop never runs, `tail.next = null`, and `dummy.next` returns `null` (`[]`).

#### 3.7 What to Say Out Loud (45-Minute Interview Talk Track)
> "We could collect all values into an array and sort them in `O((M + N) log(M + N))` time, but that ignores the fact that both lists are already sorted. Instead, I'll use a sentinel `dummy` node so I don't need special-case logic for the head, walk both lists with two pointers, and always splice the smaller node onto `tail.next`. Once one list finishes, I can attach the remaining sorted tail in `O(1)` time, giving `O(M + N)` time and `O(1)` extra space."

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1 (Iterative with Sentinel Dummy Node):** Optimal O(1) space, zero heap allocation overhead, highly defensive against empty lists. Recommended for all production systems.
- **Approach 2 (Recursive Divide & Conquer):** Concise code representation matching mathematical induction. Incurs O(M + N) call stack memory, creating risk of stack overflow when lists contain thousands of elements.

#### 4.2 Step-by-Step Natural Progression Flow
- **Step 1: Setup & Boundaries:** Instantiate a sentinel `dummy` node. Initialize `tail = dummy`.
- **Step 2: Main Exploration Loop:** While both `p1 != null` and `p2 != null`, compare values and splice the smaller node to `tail.next`. Advance both the chosen list cursor and `tail`.
- **Step 3: Residual Splicing:** Once either list is exhausted, assign `tail.next = p1 ?? p2`.
- **Step 4: Resolution & Return:** The merged list starts at `dummy.next`. Return `dummy.next`.

#### 4.3 Alternative Approaches Analysis
- **Recursive Merge Formulation:**
  - Base cases: If `list1 == null`, return `list2`. If `list2 == null`, return `list1`.
  - Recursive step:
    - If `list1.val <= list2.val`, attach `list1` to `Merge(list1.next, list2)` and return `list1`.
    - Otherwise, attach `list2` to `Merge(list1, list2.next)` and return `list2`.
  - Call stack depth equals `M + N`.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Metric | Approach 1: Iterative Sentinel (Optimal) | Approach 2: Recursive Merge |
| :--- | :--- | :--- |
| **Time Complexity (Best / Avg / Worst)** | `O(min(M,N))` / `O(M+N)` / `O(M+N)` | `O(min(M,N))` / `O(M+N)` / `O(M+N)` |
| **Auxiliary Space** | `O(1)` strictly | `O(M + N)` call stack |
| **Output Space** | `O(1)` (in-place pointer splicing) | `O(1)` (in-place pointer splicing) |
| **Cache Locality** | High linear pointer traversal | Low (interleaved activation frames) |
| **In-Place Mutability** | Reuses existing nodes without reallocation | Reuses existing nodes |
| **Streaming Suitability** | High (can yield elements lazily) | Low (requires call stack evaluation) |

---

### 5. Production C# Implementations

```csharp
// ============================================================================
// HEADER ANCHOR BLOCK: Problem #30 - Merge Two Sorted Lists
// Core Pattern: Two-Pointer Zipper Merge with Sentinel Dummy Anchor
// Primary Invariant: tail.next is always spliced to min(p1.val, p2.val)
// Residual Optimization: Splicing remaining sublist in O(1) time
// ============================================================================
```

#### Implementation 1: Iterative with Sentinel (Optimal `O(1)` Space)
```csharp
public class Solution
{
    public ListNode MergeTwoLists(ListNode list1, ListNode list2)
    {
        // Sentinel dummy node simplifies head initialization and boundary branches
        ListNode dummy = new ListNode(-1);
        ListNode tail = dummy; // Scribe pointer for the merged chain

        ListNode p1 = list1;
        ListNode p2 = list2;

        // Invariant: Both streams have valid candidate nodes; choose the minimum
        while (p1 != null && p2 != null)
        {
            if (p1.val <= p2.val)
            {
                tail.next = p1; // Splice p1 into merged sequence
                p1 = p1.next;   // Advance stream 1
            }
            else
            {
                tail.next = p2; // Splice p2 into merged sequence
                p2 = p2.next;   // Advance stream 2
            }

            tail = tail.next;   // Advance scribe cursor
        }

        // Invariant: Exactly one stream may have residual sorted nodes.
        // Splice the remaining sublist in O(1) operations.
        tail.next = p1 ?? p2;

        return dummy.next; // Head of merged list resides immediately after dummy
    }
}
```

#### Implementation 2: Recursive Merge (`O(M + N)` Stack Space)
```csharp
public class SolutionRecursive
{
    public ListNode MergeTwoLists(ListNode list1, ListNode list2)
    {
        // Base Cases: If either list is null, return the other list directly
        if (list1 == null) return list2;
        if (list2 == null) return list1;

        // Inductive Step: Pick smaller node and recurse on its successor
        if (list1.val <= list2.val)
        {
            list1.next = MergeTwoLists(list1.next, list2);
            return list1;
        }
        else
        {
            list2.next = MergeTwoLists(list1, list2.next);
            return list2;
        }
    }
}
```

---

### 6. Production Python Implementations

#### Implementation 1: Iterative with Sentinel (Optimal `O(1)` Space)
```python
from typing import Optional


class Solution:
    def mergeTwoLists(
        self, list1: Optional[ListNode], list2: Optional[ListNode]
    ) -> Optional[ListNode]:
        # Sentinel dummy node removes null-head branching
        dummy = ListNode(-1)
        tail = dummy

        p1, p2 = list1, list2

        while p1 is not None and p2 is not None:
            if p1.val <= p2.val:
                tail.next = p1
                p1 = p1.next
            else:
                tail.next = p2
                p2 = p2.next
            tail = tail.next

        # Attach whichever sorted remainder is non-empty in O(1)
        tail.next = p1 if p1 is not None else p2
        return dummy.next
```

#### Implementation 2: Recursive Merge (`O(M + N)` Stack Space)
```python
from typing import Optional


class SolutionRecursive:
    def mergeTwoLists(
        self, list1: Optional[ListNode], list2: Optional[ListNode]
    ) -> Optional[ListNode]:
        # Base cases: when one list is exhausted, the other is already sorted
        if list1 is None:
            return list2
        if list2 is None:
            return list1

        # Pick the smaller head so the sorted order holds, then merge the rest
        if list1.val <= list2.val:
            # Attach the merged remainder to list1.next and bubble list1 up as head
            list1.next = self.mergeTwoLists(list1.next, list2)
            return list1
        else:
            # Attach the merged remainder to list2.next and bubble list2 up as head
            list2.next = self.mergeTwoLists(list1, list2.next)
            return list2
```

---

## 31. Linked List Cycle (LeetCode #141)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟢 Easy |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#linked-list` `#fast-slow-pointers` `#floyd-tortoise-hare` |
| **LeetCode Link** | [Linked List Cycle](https://leetcode.com/problems/linked-list-cycle/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given `head`, the head of a linked list, determine if the linked list has a cycle in it. Return `true` if there is a cycle, otherwise return `false`.
- **Strict Constraint:** Solve it using O(1) (i.e. constant) memory.
- **Key Constraints:**
  - The number of the nodes in the list is in the range [0, 10^4].
  - `-10^5 <= Node.val <= 10^5`
  - `pos` is `-1` or a valid index in the linked-list.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Detect if a closed loop exists within a singly linked chain without allocating memory or mutating the underlying node structures.
- **Sample 1:**
  - **Input:** `head = [3, 2, 0, -4]`, `pos = 1` (tail links to node index 1)
  - **Output:** `true`
- **Sample 2:**
  - **Input:** `head = [1, 2]`, `pos = 0`
  - **Output:** `true`
- **Sample 3:**
  - **Input:** `head = [1]`, `pos = -1`
  - **Output:** `false`

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Envision two runners on a running track: a Tortoise moving at speed 1 and a Hare moving at speed 2. If the track is a straight open highway, the Hare will reach the end (`null`) and the run will terminate. However, if the track loops back into a closed circuit, both runners will eventually enter the loop. Because the Hare runs twice as fast as the Tortoise, the distance between them shrinks by exactly 1 meter per second inside the loop. The Hare is mathematically guaranteed to lap and collide with the Tortoise without ever skipping past it.

#### 3.2 Why the Naive Approach Wastes Work
The naive approach stores every visited node reference in a `HashSet<ListNode>` and checks on each step whether we've seen the current node before. That runs in `O(N)` time, but uses `O(N)` extra heap memory—which violates the strict `O(1)` space requirement and adds garbage collection overhead. Another flawed shortcut is mutating `node.val` to a magic sentinel (like `int.MinValue`) to mark visited nodes, which corrupts the input data and breaks in read-only or concurrent environments.

#### 3.3 The Core Insight & Why It Works
Floyd's Cycle-Finding Algorithm (Tortoise and Hare) works because of a simple speed difference: `slow` moves 1 node per step, and `fast` moves 2 nodes per step.
- **If there is no cycle:** `fast` reaches `null` first and we immediately return `false`.
- **If there is a cycle of length `C`:** Both pointers eventually enter the loop. Once both are inside the cycle, `fast` closes the distance to `slow` by `2 - 1 = 1` node on every single tick. Because the gap shrinks by exactly 1 each step, `fast` can never jump over `slow`—within at most `C` steps inside the cycle, they are guaranteed to land on the exact same node. Total steps are at most `N`, giving `O(N)` time and `O(1)` space.

> [!TIP]
> **How to Spot This Pattern in Unseen Problems:** Whenever a problem asks for cycle detection, finding the start of a cycle, finding a list's midpoint, or finding a duplicate in a read-only array (`LeetCode #287`) using **`O(1)` extra space**, reach for **Floyd's Fast & Slow Pointers**.

#### 3.4 Pointer Roles & Visual Loop

```mermaid
flowchart LR
    H["🏁 head (0)"] --> N1["(1)"] --> E["🎯 Cycle Entry"]
    E --> C1["(e1)"] --> C2["(e2)"] --> C3["(e3)"] --> C4["(e4)"] --> E

    style H fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style E fill:#fff3e0,stroke:#ef6c00,color:#e65100
```

**Why They Must Collide:**
- After `t` steps, `slow` has moved `t` nodes and `fast` has moved `2t` nodes.
- Once both are in the cycle, the gap between `fast` and `slow` shrinks by 1 node on every tick until it hits 0.

- `slow`: Moves 1 node per step.
- `fast`: Moves 2 nodes per step, guarded by `fast != null && fast.next != null`.

#### 3.5 Key Decisions at Every Step
1. **Boundary Guard:** If `head == null || head.next == null`, return `false` (0 or 1 node with no self-loop can't cycle).
2. **Loop Condition:** `while (fast != null && fast.next != null)`
   - If `fast` or `fast.next` hits `null`, there is no cycle; exit and return `false`.
3. **Advance Both:**
   - `slow = slow.next`
   - `fast = fast.next.next`
4. **Check Collision:**
   - `if (slow == fast)` -> `fast` has lapped `slow` inside a cycle, so return `true`.

#### 3.6 Concrete Step-by-Step State Trace
**Happy Path (Cycle):** `head = [3 -> 2 -> 0 -> -4 -> (back to 2)]` (cycle entry at `2`, cycle length `3`)

| Tick | `slow` Node (`val`) | `fast` Node (`val`) | Distance Apart in Cycle | Collision Check (`slow == fast`) |
| :--- | :--- | :--- | :--- | :--- |
| **0** | Node `3` | Node `3` | Outside cycle | Not checked at entry |
| **1** | Node `2` (cycle entry)| Node `0` | Fast is 1 ahead (2 behind) | `2 != 0` |
| **2** | Node `0` | Node `2` (cycled) | Fast is 2 ahead (1 behind) | `0 != 2` |
| **3** | Node `-4`| Node `-4` (cycled)| Fast caught slow (gap 0) | `slow == fast` => **Return `true`** |

**Edge-Case Dry Runs:**
- **Single node, no cycle (`head = [1]`, `pos = -1`):** `head.next == null`, so the boundary guard immediately returns `false`.
- **Two-node cycle (`head = [1, 2]`, `pos = 0`):** Tick 0 starts at `1`. Tick 1: `slow` moves to `2`, `fast` moves `1 -> 2 -> 1` (back to `1`). Tick 2: `slow` moves to `1`, `fast` moves `1 -> 2 -> 1`. Now `slow == fast` at Node `1` -> returns `true`.

#### 3.7 What to Say Out Loud (45-Minute Interview Talk Track)
> "The straightforward way to detect a cycle is a `HashSet` of visited node references, which is `O(N)` time and `O(N)` space. Since the follow-up asks for `O(1)` space, I'll use Floyd's Tortoise and Hare: a `slow` pointer moving 1 step and a `fast` pointer moving 2 steps. If the list ends at `null`, `fast` hits it first and we return `false`. If there's a cycle, `fast` closes the gap by 1 node every step inside the loop, so they're guaranteed to meet in `O(N)` time."

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1 (Floyd's Fast & Slow Pointers):** Optimal O(1) space, zero data mutation, highly defensible in senior engineering interviews. Standard choice for embedded and systems-level programming.
- **Approach 2 (HashSet Visited Set):** Simple to reason about, but incurs O(N) auxiliary memory and garbage collection pressure. Only appropriate when nodes can be uniquely identified and memory is unconstrained.

#### 4.2 Step-by-Step Natural Progression Flow
- **Step 1: Setup & Boundaries:** Guard against null head or single isolated node. Initialize `slow = head`, `fast = head`.
- **Step 2: Main Exploration Loop:** Loop while `fast != null && fast.next != null`.
- **Step 3: Invariant Maintenance & Condition Gates:** Advance `slow` by 1, `fast` by 2. Check if `slow == fast`.
- **Step 4: Resolution & Return:** If loop exits, fast hit `null` => return `false`. If collision occurs, return `true`.

#### 4.3 Alternative Approaches Analysis
- **Node Mutation Flagging:** Overwrite `node.val` with a sentinel constant or point `node.next` to a designated sentinel dummy node.
  - *Major Flaw:* Destroys the data structure, makes it impossible to restore on read-only threads, and causes catastrophic side effects in concurrent systems.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Metric | Approach 1: Floyd's Tortoise & Hare (Optimal) | Approach 2: HashSet Visited Set |
| :--- | :--- | :--- |
| **Time Complexity (Best / Avg / Worst)** | `O(1)` (acyclic short) / `O(N)` / `O(N)` | `O(1)` / `O(N)` / `O(N)` |
| **Auxiliary Space** | `O(1)` strictly | `O(N)` heap allocations |
| **Output Space** | `O(1)` boolean | `O(1)` boolean |
| **Cache Locality** | High (streaming pointer lookahead) | Low (hash table node pointer lookups) |
| **In-Place Mutability** | Non-destructive read-only | Non-destructive read-only |
| **Streaming Suitability** | High (infinite streams can be checked) | Low (infinite cycle causes OutOfMemoryException) |

---

### 5. Production C# Implementations

```csharp
// ============================================================================
// HEADER ANCHOR BLOCK: Problem #31 - Linked List Cycle
// Core Pattern: Floyd's Tortoise and Hare (Fast & Slow Pointers)
// Primary Invariant: Relative speed differential of 1 node/step forces collision
// Memory Guarantee: Strictly O(1) auxiliary space; non-destructive read traversal
// ============================================================================
```

#### Implementation 1: Floyd's Fast & Slow Pointers (Optimal `O(1)` Space)
```csharp
public class Solution
{
    public bool HasCycle(ListNode head)
    {
        // Boundary Defense: An empty list or single isolated node cannot contain a cycle
        if (head == null || head.next == null)
        {
            return false;
        }

        ListNode slow = head; // Advances 1 node per iteration
        ListNode fast = head; // Advances 2 nodes per iteration

        // Invariant: Fast pointer safely scouts two steps ahead.
        // If fast encounters null, list is linear and acyclic.
        while (fast != null && fast.next != null)
        {
            slow = slow.next;       // Advance 1 step
            fast = fast.next.next;  // Advance 2 steps

            // Collision Gate: If fast laps slow, a cycle is mathematically proven
            if (slow == fast)
            {
                return true;
            }
        }

        // Fast pointer reached the terminal null boundary
        return false;
    }
}
```

#### Implementation 2: HashSet Visited Nodes (`O(N)` Auxiliary Space)
```csharp
public class SolutionHashSet
{
    public bool HasCycle(ListNode head)
    {
        if (head == null || head.next == null) return false;

        // Track node references in a hash table
        var visited = new HashSet<ListNode>();
        ListNode curr = head;

        while (curr != null)
        {
            // If Add returns false, the node pointer already exists in the set
            if (!visited.Add(curr))
            {
                return true;
            }
            curr = curr.next;
        }

        return false;
    }
}
```

---

### 6. Production Python Implementations

#### Implementation 1: Floyd's Fast & Slow Pointers (Optimal `O(1)` Space)
```python
from typing import Optional


class Solution:
    def hasCycle(self, head: Optional[ListNode]) -> bool:
        # Empty list or single isolated node cannot form a cycle
        if head is None or head.next is None:
            return False

        slow = head
        fast = head

        # Fast scouts two steps ahead; hitting None proves the list is acyclic
        while fast is not None and fast.next is not None:
            slow = slow.next
            fast = fast.next.next

            if slow is fast:
                return True

        return False
```

#### Implementation 2: HashSet Visited Nodes (`O(N)` Auxiliary Space)
```python
from typing import Optional


class SolutionHashSet:
    def hasCycle(self, head: Optional[ListNode]) -> bool:
        if head is None or head.next is None:
            return False

        visited: set[ListNode] = set()
        curr: Optional[ListNode] = head

        while curr is not None:
            if curr in visited:
                return True
            visited.add(curr)
            curr = curr.next

        return False
```

---

## 32. Remove Nth Node From End of List (LeetCode #19)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#linked-list` `#fast-slow-gap` `#sentinel-node` |
| **LeetCode Link** | [Remove Nth Node From End of List](https://leetcode.com/problems/remove-nth-node-from-end-of-list/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given the `head` of a linked list, remove the n-th node from the end of the list and return its head in a single pass.
- **Key Constraints:**
  - The number of nodes in the list is sz.
  - 1 <= sz <= 30
  - 0 <= Node.val <= 100
  - 1 <= n <= sz

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Maintain a fixed sliding window gap of n + 1 nodes between two pointers so that when the lead pointer hits the end (`null`), the trail pointer rests precisely on the predecessor of the target node.
- **Sample 1:**
  - **Input:** `head = [1, 2, 3, 4, 5]`, `n = 2`
  - **Output:** `[1, 2, 3, 5]`
- **Sample 2:**
  - **Input:** `head = [1]`, `n = 1`
  - **Output:** `[]`
- **Sample 3:**
  - **Input:** `head = [1, 2]`, `n = 1`
  - **Output:** `[1]`

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine holding a rigid measuring rod of length n + 1 nodes. You place the front of the rod at the start of the list and slide the entire rod forward until the front end drops off the edge of the list into `null`. Because the rod has a fixed length of n + 1, its back end must now be resting on the node immediately preceding the node that must be deleted. Splicing `slow.next = slow.next.next` unhooks the target node in a single move.

#### 3.2 Why the Naive Approach Wastes Work
A two-pass approach walks the entire list once to count its length `L` (`O(N)`), then walks a second time for `L - n - 1` steps to reach the node right before the one we want to delete. That doubles the memory reads and fails completely if you only get one streaming pass over the nodes. You also end up needing a special `if (n == length)` branch when the head itself is deleted.

#### 3.3 The Core Insight & Why It Works
If we place a sentinel `dummy` node right before `head`, the list has `L + 1` nodes from `dummy` to the end. Now suppose we keep two pointers, `slow` and `fast`, separated by a fixed gap of `n + 1` steps:
- Start both `slow` and `fast` at `dummy`.
- Move `fast` forward `n + 1` times so it sits `n + 1` nodes ahead of `slow`.
- Slide both pointers forward together one step at a time until `fast` hits `null`.

Because `fast` is `n + 1` steps ahead when it steps off the end (`null`), `slow` is sitting `n + 1` nodes back from `null`—which is the exact node *right before* the `n`-th node from the end!

> [!TIP]
> **How to Spot This Pattern in Unseen Problems:** Whenever a problem asks for the `k`-th node from the end in **one pass** (or finding/removing a node at a fixed offset from the tail), reach for a **fixed-gap two-pointer window (`n + 1` lead) plus a sentinel `dummy` node**.

#### 3.4 Pointer Roles & Step-by-Step Mechanics

**Sentinel Gap Flow (`n = 2`, `gap = n + 1 = 3` steps):**
1. **Anchor:** `dummy -> [1] -> [2] -> [3] -> [4] -> [5] -> null`. Both `slow` and `fast` start at `dummy`.
2. **Create Gap:** Advance `fast` by `n + 1 = 3` steps so `slow` is at `dummy` and `fast` is at `[3]`.
3. **Synchronized Slide:** Move `slow` and `fast` together until `fast == null`. Now `slow` rests on `[3]`, immediately before target `[4]`.
4. **Deletion:** Rewire `slow.next = slow.next.next` so `[3]` links directly to `[5]`.

- `dummy`: Anchor node prepended to `head`. Makes deleting the first node identical to deleting any middle node.
- `fast`: Lead scout placed `n + 1` steps ahead.
- `slow`: Trailing pointer that lands on the target's predecessor.

#### 3.5 Key Decisions at Every Step
1. **Attach Sentinel:** `ListNode dummy = new ListNode(0, head); fast = dummy; slow = dummy;`
2. **Open the Gap:** Loop `n + 1` times: `fast = fast.next`.
3. **Slide Together:** `while (fast != null) { fast = fast.next; slow = slow.next; }`
4. **Unlink Target:** `slow.next = slow.next.next`
5. **Return Head:** `dummy.next`

#### 3.6 Concrete Step-by-Step State Trace
**Happy Path:** `head = [1 -> 2 -> 3 -> 4 -> 5]`, `n = 2`

| Phase | `slow` Position | `fast` Position | Gap Distance | Invariant / Action |
| :--- | :--- | :--- | :--- | :--- |
| **Init** | `dummy` | `dummy` | 0 | Sentinel attached |
| **Advance Fast (1)** | `dummy` | Node `1` | 1 | Advancing scout |
| **Advance Fast (2)** | `dummy` | Node `2` | 2 | Advancing scout |
| **Advance Fast (3)** | `dummy` | Node `3` | 3 (n + 1) | Gap established |
| **Sync Step 1** | Node `1` | Node `4` | 3 | Both advance 1 step |
| **Sync Step 2** | Node `2` | Node `5` | 3 | Both advance 1 step |
| **Sync Step 3** | Node `3` | `null` | 3 | `fast == null` => Loop terminates |
| **Deletion** | Node `3` | `null` | — | `3.next = 3.next.next (Node 5)` |

Result: `[1 -> 2 -> 3 -> 5 -> null]`

**Edge-Case Dry Runs:**
- **Deleting the head node (`head = [1, 2]`, `n = 2`, so `n == length`):** After `n + 1 = 3` steps, `fast` moves `dummy -> 1 -> 2 -> null`. The sync loop doesn't run because `fast` is already `null`. `slow` is still on `dummy`, so `dummy.next = dummy.next.next` unlinks Node `1` and returns `[2]`.
- **Single node (`head = [1]`, `n = 1`):** After `n + 1 = 2` steps, `fast` moves `dummy -> 1 -> null`. `slow` stays on `dummy`, `dummy.next = null`, and we return `[]`.

#### 3.7 What to Say Out Loud (45-Minute Interview Talk Track)
> "The two-pass solution counts the length `L` first and then walks `L - n` steps, which works in `O(N)` time and `O(1)` space, though it reads the list twice. To do it in a single pass, I'll prepend a `dummy` node so deleting the head needs no special case, then advance `fast` by `n + 1` steps ahead of `slow`. When I slide both together until `fast` hits `null`, `slow` lands right on the predecessor of the target node, and one pointer skip removes it."

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1 (One-Pass Two-Pointer with Sentinel):** Optimal single pass, O(1) auxiliary space, handles head removal seamlessly via sentinel. Preferred in all production environments and streaming pipelines.
- **Approach 2 (Two-Pass Length Counting):** Simpler to formulate conceptually, but requires two traversals and extra conditional handling for deleting the head.

#### 4.2 Step-by-Step Natural Progression Flow
- **Step 1: Setup & Boundaries:** Prepend sentinel `dummy` node to `head`. Set `fast = dummy`, `slow = dummy`.
- **Step 2: Establish Gap:** Advance `fast` n + 1 steps forward.
- **Step 3: Synchronized Advance:** Advance `fast` and `slow` together until `fast == null`.
- **Step 4: Deletion & Return:** Rewire `slow.next = slow.next.next`. Return `dummy.next`.

#### 4.3 Alternative Approaches Analysis
- **Two-Pass Traversal:**
  1. Pass 1: Walk to end to find length L.
  2. If n == L, return `head.next` (head deletion special case).
  3. Pass 2: Walk L - n - 1 steps to reach target's predecessor.
  4. Perform deletion.
  - *Trade-off:* Double memory reads, redundant pointer dereferences.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Metric | Approach 1: One-Pass Two-Pointer (Optimal) | Approach 2: Two-Pass Length Counter |
| :--- | :--- | :--- |
| **Time Complexity (Best / Avg / Worst)** | `O(N)` / `O(N)` / `O(N)` | `O(N)` / `O(N)` / `O(N)` (2 passes) |
| **Auxiliary Space** | `O(1)` | `O(1)` |
| **Output Space** | `O(1)` in-place | `O(1)` in-place |
| **Cache Locality** | High (single streaming read) | Moderate (re-traverses list from memory) |
| **In-Place Mutability** | In-place pointer modification | In-place pointer modification |
| **Streaming Suitability** | High (fixed lookahead buffer) | Impossible (cannot re-read stream) |

---

### 5. Production C# Implementations

```csharp
// ============================================================================
// HEADER ANCHOR BLOCK: Problem #32 - Remove Nth Node From End of List
// Core Pattern: Fixed Window Gap (n + 1) with Sentinel Dummy Anchor
// Primary Invariant: distance(slow, fast) == n + 1 => slow rests on predecessor
// Edge Case Immunity: Deleting original head node requires zero special-casing
// ============================================================================
```

#### Implementation 1: One-Pass Fast/Slow Gap with Sentinel (Optimal `O(1)` Space)
```csharp
public class Solution
{
    public ListNode RemoveNthFromEnd(ListNode head, int n)
    {
        // Sentinel dummy node handles edge case where the head node itself is removed
        ListNode dummy = new ListNode(0, head);
        ListNode fast = dummy;
        ListNode slow = dummy;

        // Gate 1: Advance 'fast' pointer to establish a gap of (n + 1) nodes.
        // Because n <= list length, fast will not encounter null prematurely.
        for (int i = 0; i <= n; i++)
        {
            fast = fast.next;
        }

        // Gate 2: Advance both pointers synchronously until fast falls off the end
        // Invariant: Distance between slow and fast remains strictly (n + 1)
        while (fast != null)
        {
            fast = fast.next;
            slow = slow.next;
        }

        // Gate 3: 'slow' now rests strictly on the node PRECEDING the target node.
        // Bypass the target node to delete it from the chain.
        slow.next = slow.next.next;

        // Return new head anchored by dummy
        return dummy.next;
    }
}
```

#### Implementation 2: Two-Pass Length Calculation (`O(1)` Auxiliary Space)
```csharp
public class SolutionTwoPass
{
    public ListNode RemoveNthFromEnd(ListNode head, int n)
    {
        // Pass 1: Compute total length of the linked list
        int length = 0;
        ListNode curr = head;
        while (curr != null)
        {
            length++;
            curr = curr.next;
        }

        // Edge case: Target to delete is the head node
        if (n == length)
        {
            return head.next;
        }

        // Pass 2: Advance to node (length - n - 1), which is the predecessor
        curr = head;
        for (int i = 0; i < length - n - 1; i++)
        {
            curr = curr.next;
        }

        // Bypass target node
        curr.next = curr.next.next;

        return head;
    }
}
```

---

### 6. Production Python Implementations

#### Implementation 1: One-Pass Fast/Slow Gap with Sentinel (Optimal `O(1)` Space)
```python
from typing import Optional


class Solution:
    def removeNthFromEnd(self, head: Optional[ListNode], n: int) -> Optional[ListNode]:
        # Sentinel dummy node handles removing the head node uniformly
        dummy = ListNode(0, head)
        fast: Optional[ListNode] = dummy
        slow: Optional[ListNode] = dummy

        # Advance fast by n + 1 steps to lock in the predecessor gap
        for _ in range(n + 1):
            if fast is None:
                return head
            fast = fast.next

        # Slide both pointers until fast falls off the end
        while fast is not None:
            fast = fast.next
            slow = slow.next  # type: ignore[assignment]

        # slow now points to the node immediately before the target
        if slow is not None and slow.next is not None:
            slow.next = slow.next.next

        return dummy.next
```

#### Implementation 2: Two-Pass Length Calculation (`O(1)` Auxiliary Space)
```python
from typing import Optional


class SolutionTwoPass:
    def removeNthFromEnd(self, head: Optional[ListNode], n: int) -> Optional[ListNode]:
        # Pass 1: Compute total length
        length = 0
        curr = head
        while curr is not None:
            length += 1
            curr = curr.next

        # Edge case: Target is the head node
        if n == length:
            return head.next if head is not None else None

        # Pass 2: Advance to predecessor at index (length - n - 1)
        curr = head
        for _ in range(length - n - 1):
            curr = curr.next  # type: ignore[union-attr]

        if curr is not None and curr.next is not None:
            curr.next = curr.next.next

        return head
```

---

## 33. Reorder List (LeetCode #143)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#linked-list` `#fast-slow-split` `#reversal` `#interleave-merge` |
| **LeetCode Link** | [Reorder List](https://leetcode.com/problems/reorder-list/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** You are given the head of a singly linked-list:
  L_0 -> L_1 -> ... -> L_n-1 -> L_n
  Reorder the list to be on the following form:
  L_0 -> L_n -> L_1 -> L_n-1 -> L_2 -> L_n-2 -> ...
- **Strict Requirement:** You may not modify the values in the list's nodes. Only nodes themselves may be changed (pure in-place pointer rewiring).
- **Key Constraints:**
  - The number of nodes in the list is in the range [1, 5 x 10^4].
  - 1 <= Node.val <= 1000

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Interleave the first half of a linked list with the reversed second half using a three-phase in-place pipeline.
- **Sample 1:**
  - **Input:** `head = [1, 2, 3, 4]`
  - **Output:** `[1, 4, 2, 3]`
- **Sample 2:**
  - **Input:** `head = [1, 2, 3, 4, 5]`
  - **Output:** `[1, 5, 2, 4, 3]`

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine a long strip of paper printed with sequential numbers. You fold the paper in half, tear it at the crease, and flip the right half upside-down so the original end is now on top. Finally, you take cards alternating from the top of the left stack and the top of the right stack, weaving them together like teeth on a zipper. This composite problem is solved by chaining **three foundational linked list primitives**: (1) Halving via Tortoise & Hare, (2) In-place list reversal, and (3) Two-pointer interleaved weaving.

#### 3.2 Why the Naive Approach Wastes Work
A naive approach copies all node references into a dynamic array (`List<ListNode>`), which costs `O(N)` extra heap memory. You can then weave from both ends (`left++`, `right--`) in `O(N)` time, but that fails if the interviewer wants strict `O(1)` extra space. A brute-force pointer chase that walks to the tail on every single step is even worse, degrading to `O(N^2)` time.

#### 3.3 The Core Insight & Why It Works
Instead of storing nodes in an array, we can solve this in `O(N)` time and `O(1)` space by snapping together three classic linked-list moves:
1. **Split at the midpoint:** Use `slow` and `fast` pointers so `slow` lands at the end of the first half. Cut the link with `slow.next = null` to get two clean halves (for odd lengths, the first half has one extra node; for even lengths, both halves have the exact same length).
2. **Reverse the second half:** Run our standard three-pointer reversal on the second half so its nodes now run from the original tail inward.
3. **Weave the two halves together:** Step through both halves side-by-side (`p1` and `p2`), alternating `p1 -> p2 -> next_p1` until the second half runs out.

> [!TIP]
> **How to Spot This Pattern in Unseen Problems:** Whenever a problem asks you to fold a list from both ends, check a palindrome linked list in `O(1)` space (`LeetCode #234`), or pair front-and-back nodes without extra memory, reach for the **Fast/Slow Split + In-Place Reversal + Interleave** combo.

#### 3.4 Pointer Roles & Step-by-Step Mechanics

```mermaid
flowchart LR
    P1["✂️ Phase 1: Split at Mid
(slow at 3, fast at 5)"] --&gt; P2["🔄 Phase 2: Reverse Half 2
(4->5 becomes 5->4)"]
    P2 --> P3["🧵 Phase 3: Interleave Weave
(1->5->2->4->3)"]

    style P1 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style P2 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style P3 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

1. **Phase 1 (Split):** For `1 -> 2 -> 3 -> 4 -> 5 -> null`, `slow` stops at `3` (`fast.next.next == null`). Sever `slow.next = null` into Half 1 (`1 -> 2 -> 3 -> null`) and Half 2 (`4 -> 5 -> null`).
2. **Phase 2 (Reverse Second Half):** Half 2 becomes `5 -> 4 -> null`, anchored by `p2`.
3. **Phase 3 (Interleave Weave):** Cache `temp1 = p1.next` (`2`) and `temp2 = p2.next` (`4`), wire `p1.next = p2` (`1 -> 5`) and `p2.next = temp1` (`5 -> 2`), then advance `p1 = temp1`, `p2 = temp2`.

- `slow`, `fast`: Find the midpoint in Phase 1.
- `prev`, `curr`: Reverse the second half in Phase 2.
- `p1`, `p2`: Walk the two halves side-by-side during Phase 3.
- `temp1`, `temp2`: Save the next nodes before rewiring so we don't drop either half.

#### 3.5 Key Decisions at Every Step
- **Phase 1 Loop:** `while (fast.next != null && fast.next.next != null)` ensures `slow` lands at the end of the first half for both odd and even list lengths.
- **Cut the List:** `ListNode secondHalf = slow.next; slow.next = null;`
- **Phase 2 Reversal:** Standard three-pointer reversal starting at `secondHalf`.
- **Phase 3 Weave:** `while (p2 != null)` (the second half is never longer than the first half):
  - `temp1 = p1.next; temp2 = p2.next;`
  - `p1.next = p2; p2.next = temp1;`
  - `p1 = temp1; p2 = temp2;`

#### 3.6 Concrete Step-by-Step State Trace
**Happy Path (Odd Length):** `head = [1 -> 2 -> 3 -> 4 -> 5]`

| Phase | Action / Pointers | Resulting State |
| :--- | :--- | :--- |
| **Phase 1: Split** | `slow` stops at Node `3`, `fast` at Node `5` | Half 1: `[1 -> 2 -> 3 -> null]`, Half 2: `[4 -> 5 -> null]` |
| **Phase 2: Reverse** | Reverse Half 2 starting at `4` | `p1 = 1 -> 2 -> 3 -> null`, `p2 = 5 -> 4 -> null` |
| **Phase 3: Weave 1** | Wire `1.next = 5`, `5.next = 2` | `1 -> 5 -> 2`, `p1 = 2`, `p2 = 4` |
| **Phase 3: Weave 2** | Wire `2.next = 4`, `4.next = 3` | `1 -> 5 -> 2 -> 4 -> 3`, `p1 = 3`, `p2 = null` |
| **Termination** | `p2 == null` => Loop terminates | Fully reordered: `[1 -> 5 -> 2 -> 4 -> 3]` |

**Edge-Case Dry Runs:**
- **Even-length list (`head = [1, 2, 3, 4]`):** In Phase 1, `slow` stops at `2` (`fast` is at `3`, `fast.next.next == null`). Splitting gives Half 1 `[1, 2]` and Half 2 `[3, 4]`. Phase 2 reverses Half 2 to `[4, 3]`. Phase 3 weaves `1 -> 4 -> 2 -> 3` (`temp1` is `null` on the second weave, so `3.next = null` terminates cleanly).
- **Single node (`head = [1]`):** The boundary guard `head.next == null` returns immediately with `[1]` unchanged.

#### 3.7 What to Say Out Loud (45-Minute Interview Talk Track)
> "A quick `O(N)`-space option is putting all node pointers into an array and weaving from `left` and `right` inward. To hit `O(1)` extra space instead, I'll compose three primitives: first use fast and slow pointers to split the list at the midpoint, then reverse the second half in-place, and finally weave the two halves together one node at a time."

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1 (Three-Phase In-Place Pipeline):** Strictly O(1) auxiliary space and O(N) linear time. The gold standard in technical interviews demonstrating mastery of linked list composability.
- **Approach 2 (Array / Deque Index Buffering):** Reads all nodes into an array and rewires pointers from boundaries inward. Incurs O(N) heap memory; easy to write quickly under time pressure, but rejected if interviewer mandates O(1) space.

#### 4.2 Step-by-Step Natural Progression Flow
- **Step 1: Setup & Boundaries:** If `head == null || head.next == null || head.next.next == null`, return immediately (0, 1, or 2 nodes are already reordered).
- **Step 2: Find Midpoint & Split:** Run fast/slow pointers. Decouple `slow.next = null`.
- **Step 3: Invert Second Half:** Reverse second half sublist.
- **Step 4: Interleaved Splicing:** Weave `p1` and `p2` alternately until `p2 == null`.

#### 4.3 Alternative Approaches Analysis
- **Deque / Vector Buffer Approach:**
  - Copy all N pointers into `ListNode[] nodes`.
  - Use opposing pointers `i = 0, j = N - 1`.
  - While `i < j`: `nodes[i].next = nodes[j]; i++; nodes[j].next = nodes[i]; j--;`
  - Finally, set `nodes[i].next = null`.
  - *Trade-off:* O(N) memory allocations vs O(1) in-place pipeline.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Metric | Approach 1: In-Place Three-Phase (Optimal) | Approach 2: Array / Deque Buffer |
| :--- | :--- | :--- |
| **Time Complexity (Best / Avg / Worst)** | `O(N)` / `O(N)` / `O(N)` | `O(N)` / `O(N)` / `O(N)` |
| **Auxiliary Space** | `O(1)` strictly | `O(N)` heap array |
| **Output Space** | `O(1)` in-place | `O(1)` in-place |
| **Cache Locality** | High (sequential passes) | High for array, poor for node pointer hops |
| **In-Place Mutability** | Pure in-place pointer mutator | Mutates pointers via buffer |
| **Streaming Suitability** | Low (must reach tail to reverse) | Low (requires full list buffer) |

---

### 5. Production C# Implementations

```csharp
// ============================================================================
// HEADER ANCHOR BLOCK: Problem #33 - Reorder List
// Core Pattern: Tri-Primitive Pipeline (Find Mid -> Reverse Half -> Weave)
// Space Guarantee: O(1) auxiliary space strictly; zero array allocations
// Midpoint Invariant: fast.next != null && fast.next.next != null lands on exact cut
// ============================================================================
```

#### Implementation 1: In-Place Three-Phase Pipeline (Optimal `O(1)` Space)
```csharp
public class Solution
{
    public void ReorderList(ListNode head)
    {
        // Boundary Defense: Lists of length 0, 1, or 2 are already in reordered state
        if (head == null || head.next == null || head.next.next == null)
        {
            return;
        }

        // ====================================================================
        // PHASE 1: Locate Midpoint via Fast & Slow Pointers and Split
        // ====================================================================
        ListNode slow = head;
        ListNode fast = head;

        // Invariant: Fast moves 2 steps; slow moves 1 step.
        // Stopping when fast.next or fast.next.next is null ensures slow lands on the split tail.
        while (fast.next != null && fast.next.next != null)
        {
            slow = slow.next;
            fast = fast.next.next;
        }

        // Sever the list into two independent sublists
        ListNode secondHalf = slow.next;
        slow.next = null; // Terminate first half cleanly

        // ====================================================================
        // PHASE 2: In-Place Reversal of the Second Half Sublist
        // ====================================================================
        ListNode prev = null;
        ListNode curr = secondHalf;

        while (curr != null)
        {
            ListNode nextTemp = curr.next; // Cache forward link
            curr.next = prev;              // Invert pointer
            prev = curr;                   // Advance settled head
            curr = nextTemp;               // Advance unreversed cursor
        }

        // 'prev' is now the head of the reversed second half
        ListNode p1 = head; // First half cursor
        ListNode p2 = prev; // Second half cursor

        // ====================================================================
        // PHASE 3: Interleaved Weaving of Both Halves
        // ====================================================================
        // Invariant: Second half length is always <= first half length.
        while (p2 != null)
        {
            // Cache next forward pointers for both streams
            ListNode temp1 = p1.next;
            ListNode temp2 = p2.next;

            // Rewire: p1 -> p2 -> temp1
            p1.next = p2;
            p2.next = temp1;

            // Advance cursors to their cached forward positions
            p1 = temp1;
            p2 = temp2;
        }
    }
}
```

#### Implementation 2: Array Index Buffer (`O(N)` Memory)
```csharp
public class SolutionArrayBuffer
{
    public void ReorderList(ListNode head)
    {
        if (head == null || head.next == null || head.next.next == null) return;

        // Step 1: Collect node pointers into an indexed list
        var nodes = new List<ListNode>();
        ListNode curr = head;
        while (curr != null)
        {
            nodes.Add(curr);
            curr = curr.next;
        }

        // Step 2: Opposing two-pointer interleaved rewiring
        int left = 0;
        int right = nodes.Count - 1;

        while (left < right)
        {
            nodes[left].next = nodes[right];
            left++;

            if (left == right) break;

            nodes[right].next = nodes[left];
            right--;
        }

        // Nullify terminal tail node to prevent cycle
        nodes[left].next = null;
    }
}
```

---

### 6. Production Python Implementations

#### Implementation 1: In-Place Three-Phase Pipeline (Optimal `O(1)` Space)
```python
from typing import Optional


class Solution:
    def reorderList(self, head: Optional[ListNode]) -> None:
        # Lists of length 0, 1, or 2 are already reordered
        if head is None or head.next is None or head.next.next is None:
            return

        # Phase 1: Locate midpoint and split into two independent halves
        slow, fast = head, head
        while fast.next is not None and fast.next.next is not None:
            slow = slow.next  # type: ignore[assignment]
            fast = fast.next.next

        second_half = slow.next
        slow.next = None  # Terminate first half cleanly

        # Phase 2: In-place reversal of the second half
        prev: Optional[ListNode] = None
        curr = second_half
        while curr is not None:
            next_temp = curr.next
            curr.next = prev
            prev = curr
            curr = next_temp

        # Phase 3: Interleave first half (p1) and reversed second half (p2)
        p1: Optional[ListNode] = head
        p2: Optional[ListNode] = prev
        while p2 is not None and p1 is not None:
            temp1 = p1.next
            temp2 = p2.next
            p1.next = p2
            p2.next = temp1
            p1 = temp1
            p2 = temp2
```

#### Implementation 2: Array Index Buffer (`O(N)` Memory)
```python
from typing import Optional


class SolutionArrayBuffer:
    def reorderList(self, head: Optional[ListNode]) -> None:
        # Guard: Lists of length 0, 1, or 2 are already in reordered form
        if head is None or head.next is None or head.next.next is None:
            return

        # Collect node references in order so we can jump directly to both ends
        nodes: list[ListNode] = []
        curr: Optional[ListNode] = head
        while curr is not None:
            nodes.append(curr)
            curr = curr.next

        # Rewire pointers from the outside in using opposing indices
        left, right = 0, len(nodes) - 1
        while left < right:
            nodes[left].next = nodes[right]
            left += 1
            # Stop early for even-length lists once left and right meet
            if left == right:
                break
            nodes[right].next = nodes[left]
            right -= 1

        # Explicitly terminate the new tail to avoid leaving a cycle
        nodes[left].next = None
```

---

## 34. Merge K Sorted Lists (LeetCode #23)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🔴 Hard |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#min-heap` `#divide-and-conquer` `#k-way-merge` `#linked-list` |
| **LeetCode Link** | [Merge K Sorted Lists](https://leetcode.com/problems/merge-k-sorted-lists/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** You are given an array of `k` linked-lists `lists`, each linked-list is sorted in ascending order. Merge all the linked-lists into one sorted linked-list and return it.
- **Key Constraints:**
  - k == lists.length
  - 0 <= k <= 10^4
  - 0 <= lists[i].length <= 500
  - -10^4 <= lists[i][j] <= 10^4
  - Each `lists[i]` is sorted in ascending order.
  - The sum of `lists[i].length` will not exceed 10^4.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Perform a multi-way merge across k sorted streams into a single sorted list in O(N log k) time, where N is total nodes across all lists.
- **Sample 1:**
  - **Input:** `lists = [[1,4,5],[1,3,4],[2,6]]`
  - **Output:** `[1,1,2,3,4,4,5,6]`
- **Sample 2:**
  - **Input:** `lists = []`
  - **Output:** `[]`
- **Sample 3:**
  - **Input:** `lists = [[]]`
  - **Output:** `[]`

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine k airport check-in lines, all feeding into a single boarding gate. At any given moment, the gate agent only needs to compare the passengers standing at the very front of each of the k lines. To do this efficiently, the agent maintains a small scoreboard of size k (a Min-Heap). The agent calls the passenger with the lowest ticket number, and immediately invites the next passenger from that exact same line to join the scoreboard. Alternatively, the lines can be paired up and merged two by two in rounds, like a tennis tournament bracket.

#### 3.2 Why the Naive Approach Wastes Work
1. **Merging One-by-One:** Merging list 1 with list 2, then merging that result with list 3, and so on, forces nodes from the first list to be re-scanned up to `k - 1` times. That degrades to `O(N * k)` time—so when `k = 10^4`, it times out.
2. **Collect and Sort:** Dumping all `N` node values into an array and sorting takes `O(N log N)` time and `O(N)` extra space, throwing away the fact that all `k` lists are already sorted.

#### 3.3 The Core Insight & Why It Works
Instead of scanning all `k` heads on every step (`O(k)`) or sorting everything from scratch (`O(N log N)`), we can find the smallest active node in `O(log k)` time using two complementary strategies:
- **Strategy A (Min-Heap / PriorityQueue):** Keep at most `k` nodes in a Min-Heap—one current head from each non-empty list. Pop the smallest node (`O(log k)`), attach it to `tail.next`, and push its `.next` node into the heap. Doing this for all `N` nodes gives `O(N log k)` time and `O(k)` space, which is ideal for live streaming data.
- **Strategy B (Divide & Conquer Tournament Merge):** Pair up the `k` lists and merge each pair into `k / 2` lists, then `k / 4`, and so on like a tournament bracket. Every round touches all `N` nodes once, and there are `log2(k)` rounds, giving `O(N log k)` time and `O(1)` extra space.

> [!TIP]
> **How to Spot This Pattern in Unseen Problems:** Whenever a problem gives you `k` sorted streams, sorted arrays, or sorted linked lists and asks to merge them or find the smallest range covering all `k` lists (`LeetCode #632`), reach for a **Min-Heap of size `k`** (for streaming) or **Divide & Conquer pairwise merging** (for `O(1)` space batch merging).

#### 3.4 Pointer Roles & Visual Tournament

**Min-Heap Paradigm (Capacity `k`):**
1. **Seed Heap:** `[1 (L1), 1 (L2), 2 (L3)]`.
2. **Extract & Refill:** Dequeue `1 (L1)`, attach `tail.next = 1 (L1)`, and enqueue its successor `4 (L1)`.
3. **Updated Heap:** `[1 (L2), 2 (L3), 4 (L1)]`.

**Divide & Conquer Tournament Bracket (`k = 4` Lists):**

```mermaid
flowchart TD
    L0["📄 L0"] --> M01["🔗 M01"]
    L1["📄 L1"] --> M01
    L2["📄 L2"] --> M23["🔗 M23"]
    L3["📄 L3"] --> M23
    M01 --> MALL["🏆 M_ALL"]
    M23 --> MALL

    style L0 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style L1 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style L2 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style L3 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style M01 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style M23 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style MALL fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

- `tail`: Builder pointer tracking the end of the merged list.
- `minHeap`: Stores at most `k` active head nodes ordered by `val`.
- `interval`: Pairing stride (`1, 2, 4, ...`) for the Divide & Conquer rounds.

#### 3.5 Key Decisions at Every Step
- **Heap Approach:**
  - Push every non-null `lists[i]` into `minHeap`.
  - While `minHeap` is non-empty:
    - Pop `smallest`, append to `tail.next`, and advance `tail`.
    - If `smallest.next != null`, push `smallest.next` into `minHeap`.
- **Divide & Conquer Approach:**
  - Start with `interval = 1`.
  - While `interval < k`:
    - Merge `lists[i]` with `lists[i + interval]` for `i = 0, 2 * interval, 4 * interval, ...`.
    - Double `interval *= 2`.

#### 3.6 Concrete Step-by-Step State Trace
**Happy Path:** `lists = [[1, 4, 5], [1, 3, 4], [2, 6]]` (k=3)

| Round / Step | Action | Active Heap / Merged Pairs | Merged Result So Far |
| :--- | :--- | :--- | :--- |
| **Heap Init** | Enqueue heads: `1(L1), 1(L2), 2(L3)` | Heap size: 3 | `dummy` |
| **Step 1** | Dequeue `1(L1)`, enqueue `4(L1)` | Heap: `[1(L2), 2(L3), 4(L1)]` | `dummy -> 1` |
| **Step 2** | Dequeue `1(L2)`, enqueue `3(L2)` | Heap: `[2(L3), 3(L2), 4(L1)]` | `... -> 1 -> 1` |
| **Step 3** | Dequeue `2(L3)`, enqueue `6(L3)` | Heap: `[3(L2), 4(L1), 6(L3)]` | `... -> 1 -> 1 -> 2` |
| **Step 4** | Dequeue `3(L2)`, enqueue `4(L2)` | Heap: `[4(L1), 4(L2), 6(L3)]` | `... -> 2 -> 3` |
| **Step 5** | Dequeue `4(L1)`, enqueue `5(L1)` | Heap: `[4(L2), 5(L1), 6(L3)]` | `... -> 3 -> 4` |
| **Step 6** | Dequeue `4(L2)`, no successor | Heap: `[5(L1), 6(L3)]` | `... -> 4 -> 4` |
| **Step 7** | Dequeue `5(L1)`, no successor | Heap: `[6(L3)]` | `... -> 4 -> 5` |
| **Step 8** | Dequeue `6(L3)`, no successor | Heap: `[]` (empty) | `... -> 5 -> 6` |

**Edge-Case Dry Runs:**
- **Empty outer array (`lists = []`):** The boundary guard `lists.Length == 0` returns `null` (`[]`) immediately.
- **Array of empty lists (`lists = [[]]`):** Every `headNode` is `null`, so nothing is pushed to `minHeap`; the loop is skipped and `dummy.next` returns `null` (`[]`).
- **Mixed empty and non-empty (`lists = [[], [1, 3]]`):** Only `[1, 3]` is pushed into the heap, producing `[1, 3]`.

#### 3.7 What to Say Out Loud (45-Minute Interview Talk Track)
> "Merging the lists one by one would take `O(N * k)` time because early nodes get re-scanned every round, and flattening into an array to sort takes `O(N log N)` time and `O(N)` space. Instead, we can keep a Min-Heap of the `k` current heads so each pop-and-push takes `O(log k)`—giving `O(N log k)` time and `O(k)` space. Or, if we want `O(1)` extra space, we can pair-merge the lists in tournament rounds like merge sort, which also runs in `O(N log k)` time."

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1 (Min-Heap / PriorityQueue):** The definitive choice for streaming, asynchronous, or distributed systems. Can process infinite streams online because memory consumption is bounded strictly by O(k).
- **Approach 2 (Divide & Conquer Pairwise Merging):** The optimal batch processing algorithm when all k list heads are pre-loaded in memory. Operates in O(1) auxiliary space by reusing node pointers and the input array.

#### 4.2 Step-by-Step Natural Progression Flow
- **Heap Progression:**
  - Step 1: Validate input. Instantiate `PriorityQueue<ListNode, int>(capacity: k)`.
  - Step 2: Enqueue head of each non-empty list.
  - Step 3: Dequeue minimum node, append to merged `tail`, and enqueue successor if non-null.
  - Step 4: Return `dummy.next`.
- **Divide & Conquer Progression:**
  - Step 1: Validate input. Initialize `interval = 1`.
  - Step 2: Iteratively pair lists `i` and `i + interval`, merging via standard two-list merge.
  - Step 3: Double `interval` after each pass until `interval >= k`.
  - Step 4: Return `lists[0]`.

#### 4.3 Alternative Approaches Analysis
- **Sequential Pairwise Merging:** Merge L_0 with L_1, then with L_2 ...
  - Time: O(N * k) — unacceptably slow.
- **Array Flattening & QuickSort:**
  - Time: O(N log N)
  - Space: O(N) allocations. Disregards pre-sorted properties of lists.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Metric | Approach 1: Min-Heap PriorityQueue | Approach 2: Divide & Conquer (Optimal Space) |
| :--- | :--- | :--- |
| **Time Complexity (Best / Avg / Worst)** | `O(N log k)` | `O(N log k)` |
| **Auxiliary Space** | `O(k)` (heap capacity) | `O(1)` strictly (iterative) |
| **Output Space** | `O(1)` (in-place rewiring) | `O(1)` (in-place rewiring) |
| **Cache Locality** | Moderate (heap array dereferencing) | High (sequential paired scans) |
| **In-Place Mutability** | In-place node splicing | In-place node splicing |
| **Streaming Suitability** | High (ideal for online streaming) | Low (requires all lists upfront) |

---

### 5. Production C# Implementations

```csharp
// ============================================================================
// HEADER ANCHOR BLOCK: Problem #34 - Merge K Sorted Lists
// Core Pattern: K-Way Min-Heap vs Iterative Divide-and-Conquer Tournament
// Complexity Anchor: O(N log k) Time across both implementations
// Space Trade-off: Heap requires O(k) memory; Divide & Conquer requires O(1)
// ============================================================================
```

#### Implementation 1: Min-Heap PriorityQueue (Optimal for Streaming)
```csharp
public class Solution
{
    public ListNode MergeKLists(ListNode[] lists)
    {
        // Boundary Defense: Null or empty input array requires no merge
        if (lists == null || lists.Length == 0)
        {
            return null;
        }

        // Min-Heap bounded to size k storing (Node, Priority: val)
        var minHeap = new PriorityQueue<ListNode, int>(capacity: lists.Length);

        // Gate 1: Seed the heap with the head of each non-empty linked list
        foreach (ListNode headNode in lists)
        {
            if (headNode != null)
            {
                minHeap.Enqueue(headNode, headNode.val);
            }
        }

        ListNode dummy = new ListNode(0); // Sentinel anchor for result
        ListNode tail = dummy;            // Scribe cursor

        // Invariant: At each tick, minHeap top is the global minimum across all active stream heads
        while (minHeap.Count > 0)
        {
            ListNode smallest = minHeap.Dequeue();
            tail.next = smallest; // Splice smallest node
            tail = tail.next;     // Advance scribe cursor

            // If the extracted node has a successor, feed it into the heap competition
            if (smallest.next != null)
            {
                minHeap.Enqueue(smallest.next, smallest.next.val);
            }
        }

        return dummy.next;
    }
}
```

#### Implementation 2: Divide and Conquer Pairwise Merging (`O(1)` Auxiliary Space)
```csharp
public class SolutionDivideAndConquer
{
    public ListNode MergeKLists(ListNode[] lists)
    {
        if (lists == null || lists.Length == 0) return null;

        int interval = 1;
        int k = lists.Length;

        // Invariant: In each tournament round, pair lists at (i, i + interval)
        // Halves the number of active lists in ceil(log2 k) rounds.
        while (interval < k)
        {
            for (int i = 0; i + interval < k; i += interval * 2)
            {
                lists[i] = MergeTwoLists(lists[i], lists[i + interval]);
            }
            interval *= 2; // Double stride for next tournament round
        }

        return lists[0];
    }

    private static ListNode MergeTwoLists(ListNode l1, ListNode l2)
    {
        ListNode dummy = new ListNode(0);
        ListNode tail = dummy;

        while (l1 != null && l2 != null)
        {
            if (l1.val <= l2.val)
            {
                tail.next = l1;
                l1 = l1.next;
            }
            else
            {
                tail.next = l2;
                l2 = l2.next;
            }
            tail = tail.next;
        }

        tail.next = l1 ?? l2; // O(1) residual splice
        return dummy.next;
    }
}
```

---

### 6. Production Python Implementations

#### Implementation 1: Min-Heap (`heapq`) (Optimal for Streaming)
```python
import heapq
from typing import Optional


class Solution:
    def mergeKLists(self, lists: list[Optional[ListNode]]) -> Optional[ListNode]:
        if not lists:
            return None

        # Store (val, tie_breaker_index, node) so ListNode never needs __lt__
        min_heap: list[tuple[int, int, ListNode]] = []
        for idx, head_node in enumerate(lists):
            if head_node is not None:
                heapq.heappush(min_heap, (head_node.val, idx, head_node))

        dummy = ListNode(0)
        tail = dummy
        counter = len(lists)

        while min_heap:
            _, _, smallest = heapq.heappop(min_heap)
            tail.next = smallest
            tail = tail.next

            if smallest.next is not None:
                heapq.heappush(min_heap, (smallest.next.val, counter, smallest.next))
                counter += 1

        return dummy.next
```

#### Implementation 2: Divide and Conquer Pairwise Merging (`O(1)` Auxiliary Space)
```python
from typing import Optional


class SolutionDivideAndConquer:
    def mergeKLists(self, lists: list[Optional[ListNode]]) -> Optional[ListNode]:
        # Guard: empty input array has no lists to merge
        if not lists:
            return None

        interval = 1
        k = len(lists)

        # Tournament merge: pair lists separated by `interval`, halving active lists each round
        while interval < k:
            for i in range(0, k - interval, interval * 2):
                lists[i] = self._merge_two_lists(lists[i], lists[i + interval])
            # Double the stride so the next round merges the newly combined lists
            interval *= 2

        return lists[0]

    @staticmethod
    def _merge_two_lists(
        l1: Optional[ListNode], l2: Optional[ListNode]
    ) -> Optional[ListNode]:
        # Sentinel dummy avoids null-head special cases while splicing
        dummy = ListNode(0)
        tail = dummy

        while l1 is not None and l2 is not None:
            if l1.val <= l2.val:
                tail.next = l1
                l1 = l1.next
            else:
                tail.next = l2
                l2 = l2.next
            tail = tail.next

        # Attach whichever sorted remainder is non-empty in O(1)
        tail.next = l1 if l1 is not None else l2
        return dummy.next
```

---

## 35. Reverse Nodes in K-Group (LeetCode #25)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🔴 Hard |
| **Priority** | 🔥 High |
| **Pattern Tags** | `#linked-list` `#k-group-reversal` `#subsegment-reversal` |
| **LeetCode Link** | [Reverse Nodes in K-Group](https://leetcode.com/problems/reverse-nodes-in-k-group/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given the `head` of a linked list, reverse the nodes of the list `k` at a time, and return the modified list. `k` is a positive integer and is less than or equal to the length of the linked list. If the number of nodes is not a multiple of `k` then left-out nodes, in the end, should remain as it is.
- **Strict Constraints:**
  - You may not alter the values in the list's nodes, only nodes themselves may be changed.
  - Solve it in O(1) extra memory space.
- **Key Constraints:**
  - The number of nodes in the list is n.
  - 1 <= k <= n <= 5000
  - 0 <= Node.val <= 1000

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Divide the linked list into consecutive blocks of size k. Reverse each full block in-place while keeping terminal sub-blocks of length < k completely untouched.
- **Sample 1:**
  - **Input:** `head = [1, 2, 3, 4, 5]`, `k = 2`
  - **Output:** `[2, 1, 4, 3, 5]`
- **Sample 2:**
  - **Input:** `head = [1, 2, 3, 4, 5]`, `k = 3`
  - **Output:** `[3, 2, 1, 4, 5]`

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Picture a train made of cargo containers. An inspection crane is programmed to reverse containers in batches of k. Before touching a single coupling, the crane sends a scout forward to count k containers. If fewer than k containers remain before the end of the track, the crane halts and leaves them untouched. If a full batch of k exists, the crane uncouples the batch, flips its internal order, connects the previous train segment to the batch's new head, and wires the batch's new tail to the unreversed remainder.

#### 3.2 Why the Naive Approach Wastes Work
A naive approach copies node values into an array, reverses slices of size `k`, and writes the values back. That violates the rule against modifying node values and wastes `O(N)` extra space. Even if you reverse pointers in-place, starting to flip links *before* checking that `k` nodes remain will trap you halfway through an incomplete tail group—forcing a messy second pass to undo the reversal.

#### 3.3 The Core Insight & Why It Works
Use a **lookahead probe** before touching any pointer:
- Starting from `groupPrev` (the node right before the current group), step a `kth` scout forward `k` times.
- If `kth` hits `null` before `k` steps, fewer than `k` nodes remain—stop immediately and leave the tail untouched.
- Otherwise, reverse those `k` nodes in-place. Notice that the node that started as the **head** of this group (`groupPrev.next`) automatically becomes the **tail** of the reversed group! By seeding `prev = groupNext` (the node right after the `k`-group), the group's new tail already points to the rest of the list, and we just stitch `groupPrev.next = prev` and advance `groupPrev` to that new tail.

> [!TIP]
> **How to Spot This Pattern in Unseen Problems:** Whenever a problem asks you to reverse or transform a linked list in **fixed-size chunks of `k`** while leaving any partial remainder untouched (`LeetCode #25`, `Swap Nodes in Pairs #24`), reach for a **lookahead probe of size `k` + sentinel `groupPrev` + subsegment reversal**.

#### 3.4 Pointer Roles & Step-by-Step Mechanics

```mermaid
flowchart LR
    Start["🔍 Probe k nodes
from groupPrev"] --&gt; Check{"k nodes
found?"}
    Check -->|"No (&lt; k)"| Stop["🛑 Leave tail
untouched & return"]
    Check -->|"Yes (= k)"| Rev["🔄 Reverse k nodes
in-place"]
    Rev --> Stitch["🧵 Stitch groupPrev
& advance to new tail"]
    Stitch --> Start

    style Check fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Stop fill:#ffebee,stroke:#c62828,color:#b71c1c
    style Rev fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Stitch fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

**Lookahead & Stitching Steps (`k = 3` on `dummy -> 1 -> 2 -> 3 -> 4 -> 5 -> null`):**
1. **Probe:** Step `kth` 3 times from `groupPrev` (`dummy`) to confirm nodes `1, 2, 3` exist.
2. **Reverse:** Invert `[1 -> 2 -> 3]` into `[3 -> 2 -> 1]`.
3. **Stitch:** Wire `groupPrev.next = 3` (new group head) and `1.next = 4` (former head `1` is now tail, linked to `4`), then advance `groupPrev = 1`.

- `dummy`: Sentinel anchor before the overall head.
- `groupPrev`: Node immediately before the current `k`-group.
- `kth` / `probe`: Scout pointer checking that `k` nodes exist before any reversal starts.
- `curr`, `prev`: Pointers performing the `k`-node in-place reversal.

#### 3.5 Key Decisions at Every Step
1. **Lookahead Check:** Step `kth` `k` times from `groupPrev`. If `kth == null` at any step, return `dummy.next` immediately.
2. **Reverse `k` Nodes:** Seed `prev = groupNext` (`kth.next`) and loop `k` times:
   - `nextTemp = curr.next; curr.next = prev; prev = curr; curr = nextTemp;`
3. **Stitch & Advance:**
   - Wire `groupPrev.next = prev` (connects previous segment to the new group head).
   - Advance `groupPrev = groupHead` (the former head is now the tail right before the next group).

#### 3.6 Concrete Step-by-Step State Trace
**Happy Path:** `head = [1 -> 2 -> 3 -> 4 -> 5]`, `k = 2`

| Iteration | Group Candidate | Lookahead Probe (k=2) | Reversal Result | Stitched Chain |
| :--- | :--- | :--- | :--- | :--- |
| **Group 1** | Nodes `1, 2` | Probe finds `1, 2` => valid | `2 -> 1` | `dummy -> 2 -> 1` |
| **Group 2** | Nodes `3, 4` | Probe finds `3, 4` => valid | `4 -> 3` | `... -> 1 -> 4 -> 3` |
| **Group 3** | Node `5` | Probe hits `null` at step 1 (< 2) | Untouched (`5`) | `... -> 3 -> 5 -> null` |
| **Return** | Complete | — | — | `[2 -> 1 -> 4 -> 3 -> 5]` |

**Edge-Case Dry Runs:**
- **`k == 1` (`head = [1, 2, 3]`, `k = 1`):** The boundary guard `k <= 1` triggers immediately and returns `head` unchanged (`[1, 2, 3]`).
- **Exact multiple `n % k == 0` (`head = [1, 2, 3, 4]`, `k = 2`):** Group 1 reverses `[1, 2]` -> `[2, 1]`; Group 2 reverses `[3, 4]` -> `[4, 3]` with `groupNext = null`, so `3.next = null`. On the next loop, `kth` steps from `3` to `null` on step 1 and returns `[2, 1, 4, 3]`.

#### 3.7 What to Say Out Loud (45-Minute Interview Talk Track)
> "A naive approach would copy values into an array and reverse slices of size `k`, which violates the no-value-mutation rule and uses `O(N)` space. Instead, I'll use a `dummy` node and a `groupPrev` anchor. Before reversing any group, I'll send a scout pointer `k` steps ahead—if it hits `null`, I stop and leave the tail alone. Otherwise, I reverse those `k` nodes in-place, stitch `groupPrev` to the new head, and advance `groupPrev` to the former head, giving `O(N)` time and `O(1)` space."

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1 (Iterative with Sentinel Dummy):** Strictly O(1) auxiliary space. Fulfills the strict follow-up constraint of the problem with zero risk of stack overflow on large inputs.
- **Approach 2 (Recursive Subsegment Reversal):** Highly readable and elegant. Incurs O(N / k) call stack memory. Acceptable in interviews when recursion is permitted, but must be paired with knowledge of the O(1) iterative variant.

#### 4.2 Step-by-Step Natural Progression Flow
- **Step 1: Setup & Sentinel:** Create `dummy` node pointing to `head`. Initialize `groupPrev = dummy`.
- **Step 2: Lookahead Probe:** Count k nodes from `groupPrev.next`. If fewer than k nodes exist, break.
- **Step 3: In-Place Reverse:** Reverse the k nodes between `groupPrev.next` and `probe.next`.
- **Step 4: Subsegment Stitch:** Connect `groupPrev` to new group head, and new group tail to next group head.
- **Step 5: Advance Anchor:** Set `groupPrev` to the group's new tail. Repeat.

#### 4.3 Alternative Approaches Analysis
- **Recursive Formulation:**
  - Probe k nodes. If < k, return `head`.
  - Reverse k nodes.
  - `head.next = ReverseKGroup(curr, k)`
  - Return `prev`.
  - Space: O(N / k) stack frames.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Metric | Approach 1: Iterative Sentinel (Optimal `O(1)`) | Approach 2: Recursive Formulation |
| :--- | :--- | :--- |
| **Time Complexity (Best / Avg / Worst)** | `O(N)` / `O(N)` / `O(N)` | `O(N)` / `O(N)` / `O(N)` |
| **Auxiliary Space** | `O(1)` strictly | `O(N / k)` call stack |
| **Output Space** | `O(1)` in-place | `O(1)` in-place |
| **Cache Locality** | High (localized block traversals) | Moderate (stack frames) |
| **In-Place Mutability** | In-place pointer mutator | In-place pointer mutator |
| **Streaming Suitability** | High (buffer size k) | Moderate (buffers call stack) |

---

### 5. Production C# Implementations

```csharp
// ============================================================================
// HEADER ANCHOR BLOCK: Problem #35 - Reverse Nodes in K-Group
// Core Pattern: Lookahead Scout Verification + In-Place Subsegment Inversion
// Primary Invariant: Only full groups of size k undergo pointer inversion
// Space Guarantee: Approach 1 operates in strictly O(1) auxiliary heap/stack memory
// ============================================================================
```

#### Implementation 1: Iterative Lookahead with Sentinel (Optimal `O(1)` Space)
```csharp
public class Solution
{
    public ListNode ReverseKGroup(ListNode head, int k)
    {
        // Boundary Defense: If list is empty or k is 1, no reordering is needed
        if (head == null || k <= 1)
        {
            return head;
        }

        ListNode dummy = new ListNode(0, head);
        ListNode groupPrev = dummy; // Anchor immediately preceding the active k-group

        while (true)
        {
            // Gate 1: Lookahead Probe - Verify that at least k nodes remain
            ListNode kth = groupPrev;
            for (int i = 0; i < k; i++)
            {
                kth = kth.next;
                if (kth == null)
                {
                    // Fewer than k nodes remain; leave trailing sublist intact
                    return dummy.next;
                }
            }

            ListNode groupNext = kth.next;      // Node immediately after the k-group
            ListNode prev = groupNext;          // Seed prev with groupNext to link tail automatically
            ListNode curr = groupPrev.next;     // Head of the unreversed k-group
            ListNode groupHead = groupPrev.next;// Will become the new tail after reversal

            // Gate 2: In-place reversal of exactly k nodes
            for (int i = 0; i < k; i++)
            {
                ListNode nextTemp = curr.next;
                curr.next = prev;
                prev = curr;
                curr = nextTemp;
            }

            // Gate 3: Stitching - wire preceding group anchor to the new group head
            groupPrev.next = prev;

            // Gate 4: Advance groupPrev to the tail of the newly reversed group
            groupPrev = groupHead;
        }
    }
}
```

#### Implementation 2: Recursive Lookahead Formulation (`O(N/k)` Stack Space)
```csharp
public class SolutionRecursive
{
    public ListNode ReverseKGroup(ListNode head, int k)
    {
        if (head == null || k <= 1) return head;

        // Step 1: Lookahead probe to ensure at least k nodes exist
        ListNode probe = head;
        for (int i = 0; i < k; i++)
        {
            if (probe == null)
            {
                return head; // Fewer than k nodes; return sublist unchanged
            }
            probe = probe.next;
        }

        // Step 2: Reverse exactly k nodes
        ListNode prev = null;
        ListNode curr = head;
        for (int i = 0; i < k; i++)
        {
            ListNode nextTemp = curr.next;
            curr.next = prev;
            prev = curr;
            curr = nextTemp;
        }

        // Invariant: 'head' is now the tail of this segment.
        // Wire its next pointer to the result of recursively reversing subsequent groups.
        head.next = ReverseKGroup(curr, k);

        // 'prev' is the new head of this reversed k-group
        return prev;
    }
}
```

---

### 6. Production Python Implementations

#### Implementation 1: Iterative Lookahead with Sentinel (Optimal `O(1)` Space)
```python
from typing import Optional


class Solution:
    def reverseKGroup(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
        if head is None or k <= 1:
            return head

        dummy = ListNode(0, head)
        group_prev: ListNode = dummy

        while True:
            # Lookahead probe: verify at least k nodes remain
            kth: Optional[ListNode] = group_prev
            for _ in range(k):
                kth = kth.next
                if kth is None:
                    return dummy.next

            group_next = kth.next
            # Seed prev with group_next so the reversed group's tail links automatically
            prev: Optional[ListNode] = group_next
            curr = group_prev.next
            group_head = group_prev.next  # Becomes the tail after reversal

            for _ in range(k):
                next_temp = curr.next  # type: ignore[union-attr]
                curr.next = prev       # type: ignore[union-attr]
                prev = curr
                curr = next_temp

            group_prev.next = prev
            group_prev = group_head  # type: ignore[assignment]
```

#### Implementation 2: Recursive Lookahead Formulation (`O(N/k)` Stack Space)
```python
from typing import Optional


class SolutionRecursive:
    def reverseKGroup(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
        if head is None or k <= 1:
            return head

        # Probe k nodes ahead before reversing
        probe: Optional[ListNode] = head
        for _ in range(k):
            if probe is None:
                return head
            probe = probe.next

        # Reverse exactly k nodes
        prev: Optional[ListNode] = None
        curr: Optional[ListNode] = head
        for _ in range(k):
            next_temp = curr.next  # type: ignore[union-attr]
            curr.next = prev       # type: ignore[union-attr]
            prev = curr
            curr = next_temp

        # head is now the tail of this reversed block
        head.next = self.reverseKGroup(curr, k)
        return prev
```
