# 04. Linked Lists Traversal Mastery Guide

## 🧭 Summary Table: Linked List Traversal Blueprint

| Level | Physical Analogy & Core Idea | Pointer State (Invariant) | Drill Problems |
| :---: | :--- | :--- | :--- |
| **L1: Physical Layer** | Scavenger hunt / train cars: follow each clue one by one until `null`. | `curr` points to the next unvisited node; everything before `curr` is already processed. | [LeetCode 1290: Convert Binary Number in a Linked List to Integer], [LeetCode 83: Remove Duplicates from Sorted List] |
| **L2: Structural Layer** | Placeholder bookmark: anchor before the head so deletions never break the chain. | `prev` always sits one step *before* `curr`; `curr.next` is bypassed safely. | [LeetCode 203: Remove Linked List Elements], [LeetCode 24: Swap Nodes in Pairs] |
| **L3: Multi-View Layer** | Two runners on a track (Fast/Slow) & flipping train couplings (Reversal). | `fast` moves 2x `slow` to detect cycles; in reversal, `prev` holds the reversed prefix. | [LeetCode 141: Linked List Cycle], [LeetCode 206: Reverse Linked List] |
| **L4: Range Layer** | Bookmarking chapter boundaries: hold anchors before/after a sublist, then stitch. | `less`/`greater` tails or range anchors stay connected; final tail terminates at `null`. | [LeetCode 92: Reverse Linked List II], [LeetCode 86: Partition List] |
| **L5: Abstract Layer** | Composing modular tools (Split -> Reverse -> Weave) & VIP coat check (LRU). | Each stage produces a valid, cycle-free list; DLL + HashMap gives `O(1)` eviction. | [LeetCode 234: Palindrome Linked List], [LeetCode 143: Reorder List], [LeetCode 146: LRU Cache] |

### 🧭 Pattern Selection Decision Tree

Before writing any pointer logic, walk through this quick decision flow to pick the right traversal layer for the problem in front of you:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 18}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start["🔗 Linked List Problem"] --> Q1{"Head may change<br/>or be deleted?"}
    Q1 -->|"Yes"| L2["🛡️ L2: Dummy Sentinel<br/>+ prev/curr"]
    Q1 -->|"No"| Q2{"Middle, cycle, or<br/>Nth from end?"}
    Q2 -->|"Yes"| L3["⚡ L3: Fast & Slow<br/>or Fixed-Gap"]
    Q2 -->|"No"| Q3{"Modify a sublist<br/>range [L..R]?"}
    Q3 -->|"Yes"| L4["⚓ L4: Sublist Anchors<br/>& Stitching"]
    Q3 -->|"No"| Q4{"Multi-stage or<br/>O(1) Cache?"}
    Q4 -->|"Yes"| L5["🧩 L5: Compose Stages<br/>or DLL + Map"]
    Q4 -->|"No"| L1["🚶 L1: Single Pointer<br/>Safe Traversal"]

    style Start fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style L1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style L2 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style L3 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style L4 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style L5 fill:#ffebee,stroke:#c62828,color:#b71c1c
```

---

## 🧱 Baseline Node Definitions

Every linked list problem starts with the same building block. Unlike an array, where elements sit side by side in contiguous memory, a linked list scatters nodes across memory and connects them with explicit `next` (and optionally `prev`) references.

```python
# Python (3.11+)
from typing import Optional


class ListNode:
    def __init__(self, val: int = 0, next: Optional["ListNode"] = None):
        # Store the payload and the reference to the next node in the chain
        self.val = val
        self.next = next


class DoublyListNode:
    def __init__(
        self,
        key: int = 0,
        val: int = 0,
        prev: Optional["DoublyListNode"] = None,
        next: Optional["DoublyListNode"] = None,
    ):
        # Store both key and value so O(1) cache eviction can delete from the HashMap too
        self.key = key
        self.val = val
        self.prev = prev
        self.next = next
```

```csharp
// C# (.NET 8/9)
public class ListNode {
    public int val;
    public ListNode? next;

    public ListNode(int val = 0, ListNode? next = null) {
        this.val = val;
        this.next = next;
    }
}

public class DoublyListNode {
    public int key;
    public int val;
    public DoublyListNode? prev;
    public DoublyListNode? next;

    public DoublyListNode(int key = 0, int val = 0, DoublyListNode? prev = null, DoublyListNode? next = null) {
        this.key = key;
        this.val = val;
        this.prev = prev;
        this.next = next;
    }
}
```

---

## 🟢 Level 1: The Physical Layer (Pointer Movement)

Think of a singly linked list like a **scavenger hunt** or a **line of train cars** coupled together in one direction. You cannot jump straight to car #5 because you only hold the ticket for car #1 (`head`). To read every car, you step from one car to the next using its coupling (`curr = curr.next`) until you hit the empty track (`null`) at the end of the line.

### Clarifying Bounds & What to Say Out Loud
Before you write a single line of traversal code in an interview, confirm the boundaries:
- **Empty list:** Can `head` be `null`? (Almost always yes.)
- **Length & value bounds:** Is `N` up to `10^5`? Can values be negative or duplicated?
- **Cycle guarantee:** Is the list guaranteed to be acyclic? (If not, a plain `while curr` loop will run forever!)

> **What to Say Out Loud:** "Because a linked list doesn't give us random `O(1)` indexing, I'll walk the chain sequentially with a single `curr` pointer starting at `head`. I'll keep `head` untouched so we don't lose the start of the list, and I'll stop cleanly when `curr` reaches `null`."

### Naive Baseline -> Bottleneck -> Pattern Pivot
- **Naive Baseline:** Copy every node's value into an array as you walk, then loop over the array to process values. That takes `O(N)` time and `O(N)` extra memory.
- **Bottleneck:** If you only need to inspect or aggregate values in forward order, allocating an intermediate array wastes `O(N)` memory for no reason.
- **Pattern Pivot:** Use a single moving pointer (`curr`) that advances one link at a time. Everything behind `curr` is already processed; `curr` itself is the next node to handle; `null` is your safe stopping wall.

### Visual Proof & Concrete Dry Run
Let's trace `10 -> 20 -> 30 -> null`:

| Step | `curr` | Action / What Happens | Collected Values |
| :---: | :--- | :--- | :--- |
| 0 | `10` | Start `curr = head`. Guard: `head` is not `null`. | `[]` |
| 1 | `10` | Read `10`, advance `curr = curr.next` (`20`). | `[10]` |
| 2 | `20` | Read `20`, advance `curr = curr.next` (`30`). | `[10, 20]` |
| 3 | `30` | Read `30`, advance `curr = curr.next` (`null`). | `[10, 20, 30]` |
| 4 | `null` | Loop condition `curr != null` is false. Stop safely. | `[10, 20, 30]` |

**Edge-Case Dry Runs:**
- **`head = null` (empty list):** `while curr` never executes, so we return `[]` immediately without dereferencing `null`.
- **Single node `[42]`:** Step 1 reads `42`, advances `curr` to `null`, and exits cleanly returning `[42]`.

### Explicit Complexity
- **Time Complexity:** `O(N)`, because we visit each of the `N` nodes exactly once.
- **Auxiliary Space:** `O(1)` for the traversal pointer `curr` itself.
- **Output Space:** `O(N)` if returning a collected list of values (or `O(1)` if aggregating into a single sum/integer).

### Idiomatic Code (L1)

Below is a complete, runnable traversal function in both Python and C# that safely collects node values while guarding against empty inputs.

```python
# Python (3.11+)
def traverse_values(head: Optional[ListNode]) -> list[int]:
    result: list[int] = []
    # Keep head untouched; use a separate moving pointer to walk the chain
    curr = head

    # Stop safely at the null boundary so we never dereference None.val
    while curr is not None:
        result.append(curr.val)
        # Always advance curr before the next iteration to guarantee termination
        curr = curr.next

    return result
```

```csharp
// C# (.NET 8/9)
public List<int> TraverseValues(ListNode? head) {
    List<int> result = new();
    // Keep head untouched; use a separate moving pointer to walk the chain
    ListNode? curr = head;

    // Stop safely at the null boundary so we never throw NullReferenceException
    while (curr != null) {
        result.Add(curr.val);
        // Always advance curr before the next iteration to guarantee termination
        curr = curr.next;
    }

    return result;
}
```

### ⚠️ Gotchas & Pitfalls
- **Null Pointer Exception on Empty Input:** Never read `head.val` or `head.next` before checking `head != null`.
- **Infinite Loops:** Forgetting `curr = curr.next` inside the loop stalls your pointer on the same node forever.
- **Losing the List Start:** Moving `head` itself instead of `curr` leaves you with `head == null` at the end of the loop.

**Drill Problems (L1):**
- **Easy:** [LeetCode 1290: Convert Binary Number in a Linked List to Integer], [LeetCode 83: Remove Duplicates from Sorted List]
- **Medium:** [LeetCode 1721: Swapping Nodes in a Linked List], [LeetCode 328: Odd Even Linked List]

---

## 🔵 Level 2: The Structural Layer (Local Rewiring)

When you want to **delete** or **insert** a node, standing on that node is too late—you cannot reach backward in a singly linked list to change the previous node's `next` pointer. You need a pointer (`prev`) standing one step *behind* the target.

And what if the very first node (`head`) needs to be deleted? Instead of writing messy `if (head.val == target)` special-case loops, place a **placeholder bookmark** (`dummy` node) right before `head`. Now even the real `head` has a node before it, so every deletion follows one unified rule!

### Clarifying Bounds & What to Say Out Loud
- **All nodes match:** What if every node in the list matches `target`? (We must return `null`.)
- **In-place vs. new list:** Should we rewire existing nodes in-place or allocate new ones? (In-place rewiring gives `O(1)` auxiliary space.)

> **What to Say Out Loud:** "Because deleting the head node changes what `head` points to, I'll place a `dummy` sentinel node before `head`. That way, `prev` always has a valid node to stand on, and `dummy.next` will automatically point to the true surviving head at the end."

### Naive Baseline -> Bottleneck -> Pattern Pivot
- **Naive Baseline:** Walk the list, copy every non-target value into a dynamic array, and allocate a brand-new linked list from the surviving values (`O(N)` time, `O(N)` extra space).
- **Bottleneck:** Allocating `N` new `ListNode` objects wastes `O(N)` memory, and handling head deletions without a sentinel forces duplicate `while (head != null && head.val == target)` logic.
- **Pattern Pivot:** Attach `dummy = ListNode(0, head)`, track `prev = dummy` and `curr = head`, and bypass targets in-place with `prev.next = curr.next`. Notice the golden rule: **only advance `prev` when you do NOT delete `curr`**, because if you delete `curr`, `prev` is already sitting right before the next node!

### Visual Proof & Concrete Dry Run (Deletion)
Let's trace `7 -> 7 -> 3 -> 7 -> null` with `target = 7`:

| Step | `prev` | `curr` | `curr.val == 7`? | Action / Rewiring | Current Chain from `dummy` |
| :---: | :--- | :--- | :---: | :--- | :--- |
| 0 | `dummy` | `7` (1st) | — | Setup `dummy.next = head` | `dummy -> 7 -> 7 -> 3 -> 7 -> null` |
| 1 | `dummy` | `7` (1st) | Yes | Bypass: `prev.next = curr.next` (`7` 2nd). Keep `prev` at `dummy`! | `dummy -> 7 -> 3 -> 7 -> null` |
| 2 | `dummy` | `7` (2nd) | Yes | Bypass: `prev.next = curr.next` (`3`). Keep `prev` at `dummy`! | `dummy -> 3 -> 7 -> null` |
| 3 | `dummy` | `3` | No | Keep `3`: advance `prev = curr` (`3`). | `dummy -> 3 -> 7 -> null` |
| 4 | `3` | `7` (3rd) | Yes | Bypass: `prev.next = curr.next` (`null`). Keep `prev` at `3`. | `dummy -> 3 -> null` |
| 5 | `3` | `null` | — | Loop ends. Return `dummy.next` (`3`). | `3 -> null` |

**Edge-Case Dry Runs:**
- **`head = null`:** `dummy.next` is `null`, the loop does not run, and we return `dummy.next` (`null`).
- **All nodes match (`7 -> 7 -> null`, `target = 7`):** `prev` stays at `dummy` the entire time, `dummy.next` ends up `null`, and we return `null`.

### Explicit Complexity (Deletion & Merging)
- **Time Complexity:** `O(N)` for deletion (and `O(N + M)` for merging two sorted lists of lengths `N` and `M`).
- **Auxiliary Space:** `O(1)` because we only allocate one `dummy` node and a couple of pointers.
- **Output Space:** `O(1)` extra space because nodes are rewired in-place.

### Idiomatic Code (L2)

First, here is the complete, runnable in-place deletion method using a `dummy` sentinel.

```python
# Python (3.11+)
def remove_elements(head: Optional[ListNode], target: int) -> Optional[ListNode]:
    # Dummy sentinel eliminates special cases when the head itself must be deleted
    dummy = ListNode(0, head)
    prev, curr = dummy, head

    while curr is not None:
        if curr.val == target:
            # Bypass curr; do NOT advance prev so consecutive targets are also caught
            prev.next = curr.next
        else:
            # Only advance prev when curr is kept in the list
            prev = curr
        curr = curr.next

    # dummy.next always points to the true surviving head (or None if all deleted)
    return dummy.next
```

```csharp
// C# (.NET 8/9)
public ListNode? RemoveElements(ListNode? head, int target) {
    // Dummy sentinel eliminates special cases when the head itself must be deleted
    ListNode dummy = new ListNode(0, head);
    ListNode prev = dummy;
    ListNode? curr = head;

    while (curr != null) {
        if (curr.val == target) {
            // Bypass curr; do NOT advance prev so consecutive targets are also caught
            prev.next = curr.next;
        } else {
            // Only advance prev when curr is kept in the list
            prev = curr;
        }
        curr = curr.next;
    }

    // dummy.next always points to the true surviving head (or null if all deleted)
    return dummy.next;
}
```

The exact same `dummy` sentinel trick powers **Merge Two Sorted Lists** ([LeetCode 21: Merge Two Sorted Lists]). Here, `tail` grows the merged chain one smallest node at a time, and whichever list has leftovers at the end gets attached in `O(1)` time without needing another loop.

```python
# Python (3.11+)
def mergeTwoLists(list1: Optional[ListNode], list2: Optional[ListNode]) -> Optional[ListNode]:
    # Dummy node acts as permanent anchor for the merged head
    dummy = ListNode(0)
    tail = dummy

    # Compare elements from both lists while neither is exhausted
    while list1 is not None and list2 is not None:
        if list1.val <= list2.val:
            tail.next = list1
            list1 = list1.next
        else:
            tail.next = list2
            list2 = list2.next
        tail = tail.next

    # Attach the remaining non-empty list in O(1) without extra loops
    tail.next = list1 if list1 is not None else list2

    return dummy.next
```

```csharp
// C# (.NET 8/9)
public ListNode? MergeTwoLists(ListNode? list1, ListNode? list2) {
    // Dummy node acts as permanent anchor for the merged head
    ListNode dummy = new ListNode(0);
    ListNode tail = dummy;

    // Compare elements from both lists while neither is exhausted
    while (list1 != null && list2 != null) {
        if (list1.val <= list2.val) {
            tail.next = list1;
            list1 = list1.next;
        } else {
            tail.next = list2;
            list2 = list2.next;
        }
        tail = tail.next;
    }

    // Attach the remaining non-empty list in O(1) without extra loops
    tail.next = list1 != null ? list1 : list2;

    return dummy.next;
}
```

### ⚠️ Gotchas & Pitfalls
- **Losing the Head Node:** Returning `head` instead of `dummy.next` will return a deleted node if the original head matched `target`.
- **Skipping Consecutive Targets:** Advancing `prev = curr` inside the `if (curr.val == target)` branch will skip the second of two adjacent targets.

**Drill Problems (L2):**
- **Easy:** [LeetCode 21: Merge Two Sorted Lists], [LeetCode 203: Remove Linked List Elements]
- **Medium:** [LeetCode 82: Remove Duplicates from Sorted List II], [LeetCode 24: Swap Nodes in Pairs]

---

## 🟠 Level 3: The Multi-View Layer (Two Pointers & Reversal)

Sometimes one pointer isn't enough. In Level 3, we keep **two independent views** of the list at once:
1. **In-Place Reversal:** Think of uncoupling train cars one by one and snapping them onto a new backward-facing train (`prev`). Before you break `curr.next`, you **must** save `nxt = curr.next` so the rest of the train doesn't roll away lost in memory.
2. **Fast & Slow Pointers (Tortoise and Hare):** Picture **two runners on a track** where `fast` runs at twice the speed of `slow`. On a straight track, `fast` hits the finish line (`null`) when `slow` is at the exact middle. On a circular track (a cycle), `fast` inevitably laps `slow` and they collide.

> [!NOTE]
> For array-based slow/fast pointer traversal (e.g., cycle detection in array-as-graph LC 287), see the [Two Pointers Mastery Curriculum](../05_two_pointers/two_pointers_mastery_guide.md#level-2-slow-fast-pointers).

### Clarifying Bounds & What to Say Out Loud
- **Empty or 1-node list:** Reversing `null` or `[1]` should return `null` or `[1]` unchanged.
- **No cycle case:** If there is no cycle, `detectCycle` must return `null` without crashing on `fast.next.next`.

> **What to Say Out Loud:** "To reverse in `O(1)` space, I'll maintain `prev` as the reversed prefix and `curr` as the next unvisited node, saving `curr.next` before flipping the link. For cycle detection, I'll use a 1x/2x fast-and-slow pair to confirm a cycle in `O(1)` space, then reset one pointer to `head` to walk into the cycle entry."

### Pattern A: Reversing a Linked List

#### Naive Baseline -> Bottleneck -> Pattern Pivot
- **Naive Baseline:** Walk the list and push every node onto a stack (or array), then pop them off one by one to rebuild the links in reverse (`O(N)` time, `O(N)` auxiliary space).
- **Bottleneck:** The stack uses `O(N)` extra memory just to remember the backward order.
- **Pattern Pivot:** Reverse the links *as you walk* using three pointers: `prev` (the reversed prefix, starting at `null`), `curr` (current node), and `nxt` (saved remainder).

#### Visual Proof & Concrete Dry Run
Let's trace `1 -> 2 -> 3 -> null`:

| Step | `prev` | `curr` | `nxt` | Action / Rewiring | Reversed Prefix (`prev`) |
| :---: | :--- | :--- | :--- | :--- | :--- |
| 0 | `null` | `1` | — | Setup: reversed prefix is empty. | `null` |
| 1 | `null` | `1` | `2` | Save `nxt = 2`, set `1.next = null`, move `prev = 1`, `curr = 2`. | `1 -> null` |
| 2 | `1` | `2` | `3` | Save `nxt = 3`, set `2.next = 1`, move `prev = 2`, `curr = 3`. | `2 -> 1 -> null` |
| 3 | `2` | `3` | `null` | Save `nxt = null`, set `3.next = 2`, move `prev = 3`, `curr = null`. | `3 -> 2 -> 1 -> null` |
| 4 | `3` | `null` | — | `curr == null`. Stop and return `prev` (`3`). | `3 -> 2 -> 1 -> null` |

**Edge-Case Dry Runs:**
- **`head = null`:** Loop never runs; returns `prev` (`null`).
- **Single node `[1]`:** Step 1 sets `1.next = null`, `prev = 1`, `curr = null`, and returns `1`.

#### Explicit Complexity (Reversal)
- **Time Complexity:** `O(N)` — one pass over `N` nodes.
- **Auxiliary Space:** `O(1)` — only three pointers (`prev`, `curr`, `nxt`).
- **Output Space:** `O(1)` — in-place pointer reversal.

#### Idiomatic Code (Reversal)

```python
# Python (3.11+)
def reverse_list(head: Optional[ListNode]) -> Optional[ListNode]:
    # prev holds the fully reversed prefix (empty at the start)
    prev: Optional[ListNode] = None
    curr = head

    while curr is not None:
        # Save the rest of the list BEFORE breaking curr.next
        nxt = curr.next
        # Flip the pointer backward onto the reversed prefix
        curr.next = prev
        # Advance both pointers one step forward
        prev = curr
        curr = nxt

    # When curr hits None, prev sits on the new head of the reversed list
    return prev
```

```csharp
// C# (.NET 8/9)
public ListNode? ReverseList(ListNode? head) {
    // prev holds the fully reversed prefix (empty at the start)
    ListNode? prev = null;
    ListNode? curr = head;

    while (curr != null) {
        // Save the rest of the list BEFORE breaking curr.next
        ListNode? nxt = curr.next;
        // Flip the pointer backward onto the reversed prefix
        curr.next = prev;
        // Advance both pointers one step forward
        prev = curr;
        curr = nxt;
    }

    // When curr hits null, prev sits on the new head of the reversed list
    return prev;
}
```

---

### Pattern B: Floyd's Cycle Detection (Phase 1 & Phase 2)

#### Naive Baseline -> Bottleneck -> Pattern Pivot
- **Naive Baseline:** Store every visited node reference in a `HashSet`. The first node you see twice is the cycle entry (`O(N)` time, `O(N)` auxiliary space).
- **Bottleneck:** The `HashSet` consumes `O(N)` memory, which fails `O(1)` space constraints on large lists.
- **Pattern Pivot:** Use Floyd's Tortoise and Hare algorithm (`slow` moves 1 step, `fast` moves 2 steps).

#### First-Principles Proof: Why Phase 2 Always Meets at the Cycle Entry
Why does resetting `slow` to `head` and moving both `slow` and `fast` at **1 step at a time** guarantee they collide at the exact cycle entry? Let's prove it with simple distances:
1. Suppose it takes `F` steps to walk from `head` to the **cycle entry**.
2. Suppose `slow` and `fast` first meet `a` steps *past* the cycle entry, and the cycle's total loop length is `C`.
3. By the time they meet in Phase 1:
   - `slow` has walked `F + a` steps.
   - `fast` has walked twice as far: `2 * (F + a)` steps.
   - Because `fast` lapped `slow` inside the cycle, the extra distance `fast` walked is some whole number `k` of full loops: `2 * (F + a) - (F + a) = k * C`, which simplifies to **`F + a = k * C`**.
4. Rearrange that equation: **`F = k * C - a = (k - 1) * C + (C - a)`**.
   - What is `C - a`? It is the exact remaining distance from the meeting point forward to the cycle entry!
   - So if `slow` starts at `head` and walks `F` steps, it lands at the cycle entry. At the same time, `fast` starts at the meeting point and walks `F` steps—which equals `(k - 1)` full laps plus `C - a` steps—landing at the **exact same cycle entry**!

#### Concrete Dry Run
Let's trace `1 -> 2 -> 3 -> 4 -> 5 -> (back to 3)`. Here `F = 2` (nodes `1 -> 2 -> 3`) and `C = 3` (`3 -> 4 -> 5 -> 3`).

- **Phase 1 (Find Meeting Point):**
  - Start: `slow = 1`, `fast = 1`
  - Step 1: `slow = 2`, `fast = 3`
  - Step 2: `slow = 3`, `fast = 5`
  - Step 3: `slow = 4`, `fast = 4` -> **Meet at `4`!** (Note `a = 1` step past entry `3`, and `F + a = 2 + 1 = 3 = 1 * C`.)
- **Phase 2 (Find Cycle Entry):**
  - Reset `slow = 1` (`head`), keep `fast = 4` (meeting point). Move both 1 step at a time:
  - Step 1: `slow = 2`, `fast = 5`
  - Step 2: `slow = 3`, `fast = 3` -> **Meet at `3` (Cycle Entry)!**

**Edge-Case Dry Runs:**
- **No cycle `[1, 2]`:** `fast` reaches `null` in 1 step; `hasCycle` is false and we return `null`.
- **Single node `[1]` (no cycle):** Guard `head.next == null` returns `null` immediately.

#### Explicit Complexity (Floyd's Cycle Detection)
- **Time Complexity:** `O(N)` — Phase 1 takes at most `N` steps, and Phase 2 takes `F <= N` steps.
- **Auxiliary Space:** `O(1)` — only two pointers (`slow` and `fast`).
- **Output Space:** `O(1)` — returns a reference to an existing node.

#### Idiomatic Code (Cycle Detection)

```python
# Python (3.11+)
def detectCycle(head: Optional[ListNode]) -> Optional[ListNode]:
    # Guard: fewer than 2 nodes without a self-loop cannot have a cycle
    if head is None or head.next is None:
        return None

    # Phase 1: Detect intersection using slow (1x) and fast (2x) pointers
    slow, fast = head, head
    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next
        if slow == fast:
            break
    else:
        # fast reached the null boundary, so no cycle exists
        return None

    # Phase 2: Distance from head to entry equals distance from meeting point to entry
    slow = head
    while slow != fast:
        slow = slow.next
        fast = fast.next

    return slow
```

```csharp
// C# (.NET 8/9)
public ListNode? DetectCycle(ListNode? head) {
    // Guard: fewer than 2 nodes without a self-loop cannot have a cycle
    if (head == null || head.next == null) return null;

    // Phase 1: Detect intersection using slow (1x) and fast (2x) pointers
    ListNode? slow = head;
    ListNode? fast = head;
    bool hasCycle = false;

    while (fast != null && fast.next != null) {
        slow = slow!.next;
        fast = fast.next.next;
        if (slow == fast) {
            hasCycle = true;
            break;
        }
    }

    if (!hasCycle) return null;

    // Phase 2: Distance from head to entry equals distance from meeting point to entry
    slow = head;
    while (slow != fast) {
        slow = slow!.next;
        fast = fast!.next;
    }

    return slow;
}
```

### ⚠️ Gotchas & Pitfalls
- **Cycle Check `NullReferenceException`:** Always check `fast != null && fast.next != null` before calling `fast.next.next`.
- **Initialization Mismatch:** For Phase 2's distance formula (`F = kC - a`) to hold, both `slow` and `fast` **must** start at `head` in Phase 1.
- **Lost `next` Reference in Reversal:** Modifying `curr.next` before saving `nxt = curr.next` severs the rest of the list.

**Drill Problems (L3):**
- **Easy:** [LeetCode 206: Reverse Linked List], [LeetCode 141: Linked List Cycle], [LeetCode 876: Middle of the Linked List]
- **Medium:** [LeetCode 142: Linked List Cycle II], [LeetCode 19: Remove Nth Node From End of List]

---

## 🟣 Level 4: The Range Layer (Sublist Anchoring & Partitioning)

When an interview problem asks you to modify only a **segment** of a list—like reversing from index `left` to `right` ([LeetCode 92: Reverse Linked List II]) or partitioning around a pivot `x` ([LeetCode 86: Partition List])—think of **bookmarking chapter boundaries** in a book. You hold onto the anchor nodes at the start and end of each chain, rewire inside, and then stitch the boundaries cleanly.

### Clarifying Bounds & What to Say Out Loud
- **Relative order:** In Partition List, must nodes preserve their original relative order? (Yes, it's a stable partition.)
- **Boundary cases:** What if `left = 1` in a sublist operation, or what if all nodes are `< x` or all nodes are `>= x`? (Using dummy heads handles both seamlessly.)

> **What to Say Out Loud:** "Instead of shifting nodes around inside one chain, I'll build two separate dummy-anchored chains: `less` for values `< x` and `greater` for values `>= x`. After one pass, I'll stitch `less.next` to `greater_dummy.next`, and explicitly set `greater.next = null` so we never accidentally leave a cycle."

### Naive Baseline -> Bottleneck -> Pattern Pivot
- **Naive Baseline:** Copy values into two arrays (`less` and `greater`), concatenate them, and build a new linked list (`O(N)` time, `O(N)` auxiliary space).
- **Bottleneck:** Extra `O(N)` node allocations when the existing nodes can simply be re-routed.
- **Pattern Pivot:** Maintain two dummy-anchored tails (`less` and `greater`), append each existing node to its bucket in one pass, stitch `less.next = greater_dummy.next`, and **terminate `greater.next = null`**.

### Visual Proof & Concrete Dry Run (Partition List)
Let's trace `1 -> 4 -> 3 -> 2 -> 5 -> 2 -> null` with `x = 3`:

| Step | `curr` | `curr.val < 3`? | `less` chain | `greater` chain |
| :---: | :--- | :---: | :--- | :--- |
| 0 | `1` | — | `less_dummy` | `greater_dummy` |
| 1 | `1` | Yes | `less_dummy -> 1` | `greater_dummy` |
| 2 | `4` | No | `less_dummy -> 1` | `greater_dummy -> 4` |
| 3 | `3` | No | `less_dummy -> 1` | `greater_dummy -> 4 -> 3` |
| 4 | `2` | Yes | `less_dummy -> 1 -> 2` | `greater_dummy -> 4 -> 3` |
| 5 | `5` | No | `less_dummy -> 1 -> 2` | `greater_dummy -> 4 -> 3 -> 5` |
| 6 | `2` | Yes | `less_dummy -> 1 -> 2 -> 2` | `greater_dummy -> 4 -> 3 -> 5` |
| Final | `null` | — | Stitch `2 -> 4`: `1 -> 2 -> 2 -> 4 -> 3 -> 5 -> null` | Set `5.next = null`! |

Look at Step 6: before we set `5.next = null`, node `5` was still pointing to the last `2` from the original list! Without `greater.next = null`, node `2` would point to `4 -> 3 -> 5 -> 2 -> ...`, creating an **infinite cycle**.

**Edge-Case Dry Runs:**
- **`head = null`:** Loop never runs; `less.next = greater_dummy.next` (`null`), `greater.next = null`, returns `null`.
- **All nodes `< x` (e.g., `1 -> 2 -> null`, `x = 5`):** `greater_dummy.next` is `null`, so `less.next = null`, returning `1 -> 2 -> null`.
- **Sublist `left = 1` (in LC 92):** Always attach a `dummy` before `head` so even when `left = 1`, `pre_left` safely anchors at `dummy`.

### Explicit Complexity
- **Time Complexity:** `O(N)` — single pass over all `N` nodes.
- **Auxiliary Space:** `O(1)` — only two dummy nodes and tail pointers.
- **Output Space:** `O(1)` — nodes are re-linked in-place.

### Idiomatic Code (L4)

```python
# Python (3.11+)
def partition_list(head: Optional[ListNode], x: int) -> Optional[ListNode]:
    # Dummy heads anchor both partitions so empty-partition edge cases vanish
    less_dummy = ListNode(0)
    greater_dummy = ListNode(0)
    less, greater = less_dummy, greater_dummy
    curr = head

    while curr is not None:
        if curr.val < x:
            less.next = curr
            less = less.next
        else:
            greater.next = curr
            greater = greater.next
        curr = curr.next

    # Terminate the greater chain FIRST to prevent an accidental cycle back into less
    greater.next = None
    # Stitch the end of the less chain to the start of the greater chain
    less.next = greater_dummy.next

    return less_dummy.next
```

```csharp
// C# (.NET 8/9)
public ListNode? PartitionList(ListNode? head, int x) {
    // Dummy heads anchor both partitions so empty-partition edge cases vanish
    ListNode lessDummy = new ListNode(0);
    ListNode greaterDummy = new ListNode(0);
    ListNode less = lessDummy;
    ListNode greater = greaterDummy;
    ListNode? curr = head;

    while (curr != null) {
        if (curr.val < x) {
            less.next = curr;
            less = less.next;
        } else {
            greater.next = curr;
            greater = greater.next;
        }
        curr = curr.next;
    }

    // Terminate the greater chain FIRST to prevent an accidental cycle back into less
    greater.next = null;
    // Stitch the end of the less chain to the start of the greater chain
    less.next = greaterDummy.next;

    return lessDummy.next;
}
```

### ⚠️ Gotchas & Pitfalls
- **Accidental Cycles on Reconnection:** Forgetting `greater.next = null` leaves the last `greater` node pointing to a node that moved into `less`.
- **Orphaned Sublists:** In range-reversal problems (`left` to `right`), always save the node *before* `left` using a `dummy` head so `left = 1` doesn't break.

**Drill Problems (L4):**
- **Medium:** [LeetCode 92: Reverse Linked List II], [LeetCode 86: Partition List]
- **Hard:** [LeetCode 25: Reverse Nodes in k-Group]

---

## 🔴 Level 5: The Abstract Layer (Composition & LRU Cache)

Harder linked list problems aren't new tricks—they are **combinations of Levels 1 through 4**. Just like shuffling two halves of a deck of cards, **Reorder List** ([LeetCode 143: Reorder List]) composes three clean stages:
1. **Find the middle** (Level 3 Fast/Slow) and **sever** the first half (`slow.next = null`).
2. **Reverse the second half** (Level 3 Reversal).
3. **Weave the two halves** in lockstep (Level 1/2 pointer saving).

### Clarifying Bounds & What to Say Out Loud
- **Odd vs. even lengths:** Does the middle node stay at the end of the first half or the second? (If we sever at `slow.next = null` when `fast` stops, the first half has `ceil(N/2)` nodes and the second half has `floor(N/2)` nodes—so `while p2` cleanly weaves both odd and even lengths!)
- **Short lists:** What if `head` is `null`, 1 node, or 2 nodes? (Return immediately when `head == null || head.next == null`.)

> **What to Say Out Loud:** "Instead of dumping nodes into an array for `O(N)` space, I'll compose three `O(1)`-space building blocks: find the middle with fast/slow pointers and split the list, reverse the second half in-place, and weave both halves together in lockstep."

### Naive Baseline -> Bottleneck -> Pattern Pivot (Reorder List)
- **Naive Baseline:** Store all node references in an array `nodes[]`, then use two indices (`left = 0`, `right = N - 1`) to rewire them (`O(N)` time, `O(N)` auxiliary space).
- **Bottleneck:** The array requires `O(N)` extra memory.
- **Pattern Pivot:** Split -> Reverse -> Weave in-place using `O(1)` auxiliary space.

### Visual Proof & Concrete Dry Run (Reorder List)
- **Even Length (`1 -> 2 -> 3 -> 4 -> null`):**
  - Stage 1 (Mid): `slow` stops at `2`, `fast` stops at `3` (`fast.next.next == null`). Split: `L1 = 1 -> 2 -> null`, `L2 = 3 -> 4 -> null`.
  - Stage 2 (Reverse `L2`): `L2` becomes `4 -> 3 -> null`.
  - Stage 3 (Weave `L1` and `L2`):
    - Step 1: `1 -> 4 -> 2`, `p1 = 2`, `p2 = 3`.
    - Step 2: `2 -> 3 -> null`, `p1 = null`, `p2 = null`.
    - Final: `1 -> 4 -> 2 -> 3 -> null`.
- **Odd Length (`1 -> 2 -> 3 -> 4 -> 5 -> null`):**
  - Stage 1 (Mid): `slow` stops at `3`. Split: `L1 = 1 -> 2 -> 3 -> null`, `L2 = 4 -> 5 -> null`.
  - Stage 2 (Reverse `L2`): `L2` becomes `5 -> 4 -> null`.
  - Stage 3 (Weave `L1` and `L2`):
    - Step 1: `1 -> 5 -> 2`, `p1 = 2`, `p2 = 4`.
    - Step 2: `2 -> 4 -> 3`, `p1 = 3`, `p2 = null`. Loop ends cleanly because `3.next` is already `null`!
    - Final: `1 -> 5 -> 2 -> 4 -> 3 -> null`.
- **Single node `[1]` or 2 nodes `[1, 2]`:** Guard `if not head or not head.next` (and `while p2`) leaves `[1]` and `[1, 2]` intact.

### Explicit Complexity (Reorder List)
- **Time Complexity:** `O(N)` — `O(N/2)` to find middle, `O(N/2)` to reverse, `O(N/2)` to weave.
- **Auxiliary Space:** `O(1)` — only local pointers.
- **Output Space:** `O(1)` — modified in-place.

### Idiomatic Code (Reorder List Composition)

```python
# Python (3.11+)
def reorder_list(head: Optional[ListNode]) -> None:
    # Guard: lists of length 0 or 1 are already reordered
    if head is None or head.next is None:
        return

    # Stage 1 (L3): Find middle using fast/slow pointers
    slow, fast = head, head
    while fast.next is not None and fast.next.next is not None:
        slow = slow.next
        fast = fast.next.next

    # Sever the first half so it terminates cleanly at None (prevents cycles)
    second_half = slow.next
    slow.next = None

    # Stage 2 (L3): Reverse the second half in-place
    prev: Optional[ListNode] = None
    curr = second_half
    while curr is not None:
        nxt = curr.next
        curr.next = prev
        prev = curr
        curr = nxt

    # Stage 3 (L1/L2): Weave first half (p1) and reversed second half (p2)
    p1, p2 = head, prev
    while p2 is not None:
        nxt1, nxt2 = p1.next, p2.next
        p1.next = p2
        p2.next = nxt1
        p1, p2 = nxt1, nxt2
```

```csharp
// C# (.NET 8/9)
public void ReorderList(ListNode? head) {
    // Guard: lists of length 0 or 1 are already reordered
    if (head == null || head.next == null) return;

    // Stage 1 (L3): Find middle using fast/slow pointers
    ListNode slow = head;
    ListNode fast = head;
    while (fast.next != null && fast.next.next != null) {
        slow = slow.next!;
        fast = fast.next.next;
    }

    // Sever the first half so it terminates cleanly at null (prevents cycles)
    ListNode? secondHalf = slow.next;
    slow.next = null;

    // Stage 2 (L3): Reverse the second half in-place
    ListNode? prev = null;
    ListNode? curr = secondHalf;
    while (curr != null) {
        ListNode? nxt = curr.next;
        curr.next = prev;
        prev = curr;
        curr = nxt;
    }

    // Stage 3 (L1/L2): Weave first half (p1) and reversed second half (p2)
    ListNode? p1 = head;
    ListNode? p2 = prev;
    while (p2 != null) {
        ListNode? nxt1 = p1!.next;
        ListNode? nxt2 = p2.next;
        p1.next = p2;
        p2.next = nxt1;
        p1 = nxt1;
        p2 = nxt2;
    }
}
```

---

### Capstone: LRU Cache (Doubly Linked List + Hash Map)

Think of an **LRU Cache** ([LeetCode 146: LRU Cache]) like a **VIP coat check with a numbered ticket index**. You need two superpowers at the same time:
1. Find any coat instantly by its ticket number (`get(key)` in `O(1)`).
2. Move a recently worn coat to the "Most Recent" end of the rack, or evict the dustiest coat at the "Least Recent" end (`put(key, val)` in `O(1)`).

#### Why Doubly Linked List + HashMap? (First-Principles Trade-Off)
- **Why not just an Array / List?** An array gives `O(1)` end-append, but moving a middle item to the front/back or evicting from the front requires shifting `O(N)` elements.
- **Why not a HashMap + Singly Linked List?** A HashMap finds a node in `O(1)`, but to **remove** that node from the middle of a singly linked list, you need its `prev` node—which takes `O(N)` to find by walking from `head`!
- **Why Doubly Linked List + HashMap?** Each `DoublyListNode` carries its own `prev` and `next` pointers, so removing any node from the middle is `O(1)` (`node.prev.next = node.next`). Adding `head` and `tail` sentinel nodes eliminates every empty-list or 1-element edge case.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 18}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    Map["🗺️ HashMap<br/>key -&gt; Node"] -.->|"O(1) Lookup"| N1
    Map -.->|"O(1) Lookup"| N2
    H["🛡️ head<br/>(LRU Sentinel)"] <--> N1["📦 Node A<br/>(Least Recent)"]
    N1 <--> N2["📦 Node B<br/>(Most Recent)"]
    N2 <--> T["🛡️ tail<br/>(MRU Sentinel)"]

    style Map fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style H fill:#eceff1,stroke:#455a64,color:#263238
    style T fill:#eceff1,stroke:#455a64,color:#263238
    style N1 fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style N2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

#### Clarifying Bounds & What to Say Out Loud
- **Capacity:** Is `capacity >= 1`? (Yes, in LeetCode 146 `capacity >= 1`, and we should still guard `capacity <= 0` cleanly in production.)
- **Existing key on `put`:** Updating an existing key's value must also refresh it to Most Recently Used (MRU), and must **not** trigger eviction if capacity isn't exceeded.

> **What to Say Out Loud:** "To guarantee strict `O(1)` time for both `get` and `put`, I'll pair a HashMap for `O(1)` key-to-node lookup with a Doubly Linked List for `O(1)` removal and insertion. Dummy `head` and `tail` sentinels will represent the LRU and MRU boundaries so we never write null checks during pointer rewiring."

#### Concrete Dry Runs (LRU Cache)
- **Standard Trace (`capacity = 2`):**
  - `put(1, 10)` -> List: `[1:10]` (MRU)
  - `put(2, 20)` -> List: `[1:10, 2:20]`
  - `get(1)` -> Returns `10`, promotes `1` to MRU -> List: `[2:20, 1:10]`
  - `put(3, 30)` -> Capacity exceeded (`3 > 2`): evict `head.next` (`2:20`) from both list and map -> List: `[1:10, 3:30]`
- **Edge Case (`capacity = 1`):**
  - `put(1, 10)` -> List: `[1:10]`
  - `put(2, 20)` -> Insert `2`, size is `2 > 1`, evict `head.next` (`1:10`) -> List: `[2:20]`. `get(1)` returns `-1`, `get(2)` returns `20`.

#### Explicit Complexity (LRU Cache)
- **Time Complexity:** `O(1)` for both `get` and `put`.
- **Auxiliary Space:** `O(capacity)` to store up to `capacity` nodes in the HashMap and Doubly Linked List.
- **Output Space:** `O(1)` per operation.

#### Idiomatic Code (LRU Cache)

```python
# Python (3.11+): LRU Cache [LeetCode 146]
class LRUCache:
    def __init__(self, capacity: int):
        self.cap = capacity
        # Map key -> DoublyListNode for O(1) lookup
        self.cache: dict[int, DoublyListNode] = {}
        # Sentinels: head (LRU side) and tail (MRU side) eliminate boundary null checks
        self.head, self.tail = DoublyListNode(0, 0), DoublyListNode(0, 0)
        self.head.next = self.tail
        self.tail.prev = self.head

    def _remove(self, node: DoublyListNode) -> None:
        # Disconnect node from its neighbors in O(1)
        prev_node, next_node = node.prev, node.next
        if prev_node is not None and next_node is not None:
            prev_node.next = next_node
            next_node.prev = prev_node

    def _insert_at_tail(self, node: DoublyListNode) -> None:
        # Insert right before tail sentinel to mark as Most Recently Used
        prev_node = self.tail.prev
        if prev_node is not None:
            prev_node.next = node
            node.prev = prev_node
            node.next = self.tail
            self.tail.prev = node

    def get(self, key: int) -> int:
        if key not in self.cache:
            return -1
        node = self.cache[key]
        # Refresh recency: detach and re-insert at MRU tail
        self._remove(node)
        self._insert_at_tail(node)
        return node.val

    def put(self, key: int, value: int) -> None:
        if self.cap <= 0:
            return
        if key in self.cache:
            # Remove old node before inserting updated node at MRU tail
            self._remove(self.cache[key])
        node = DoublyListNode(key, value)
        self.cache[key] = node
        self._insert_at_tail(node)

        # Evict the Least Recently Used node (head.next) if capacity is exceeded
        if len(self.cache) > self.cap:
            lru = self.head.next
            if lru is not None and lru is not self.tail:
                self._remove(lru)
                del self.cache[lru.key]
```

```csharp
// C# (.NET 8/9): LRU Cache [LeetCode 146]
public class LRUCache {
    private readonly int capacity;
    // Map key -> DoublyListNode for O(1) lookup
    private readonly Dictionary<int, DoublyListNode> cache = new();
    // Sentinels: head (LRU side) and tail (MRU side) eliminate boundary null checks
    private readonly DoublyListNode head = new(0, 0);
    private readonly DoublyListNode tail = new(0, 0);

    public LRUCache(int capacity) {
        this.capacity = capacity;
        head.next = tail;
        tail.prev = head;
    }

    private void Remove(DoublyListNode node) {
        // Disconnect node from its neighbors in O(1)
        node.prev!.next = node.next;
        node.next!.prev = node.prev;
    }

    private void InsertAtTail(DoublyListNode node) {
        // Insert right before tail sentinel to mark as Most Recently Used
        DoublyListNode prevNode = tail.prev!;
        prevNode.next = node;
        node.prev = prevNode;
        node.next = tail;
        tail.prev = node;
    }

    public int Get(int key) {
        if (!cache.TryGetValue(key, out var node)) {
            return -1;
        }
        // Refresh recency: detach and re-insert at MRU tail
        Remove(node);
        InsertAtTail(node);
        return node.val;
    }

    public void Put(int key, int value) {
        if (capacity <= 0) return;
        if (cache.TryGetValue(key, out var existing)) {
            // Remove old node before inserting updated node at MRU tail
            Remove(existing);
        }
        var node = new DoublyListNode(key, value);
        cache[key] = node;
        InsertAtTail(node);

        // Evict the Least Recently Used node (head.next) if capacity is exceeded
        if (cache.Count > capacity) {
            DoublyListNode lru = head.next!;
            Remove(lru);
            cache.Remove(lru.key);
        }
    }
}
```

### ⚠️ Gotchas & Pitfalls
- **Unterminated Halves:** In Reorder List, forgetting `slow.next = null` leaves the first half pointing into the reversed second half, creating a cycle.
- **Mismatched Lengths in Weaving:** Always check `while p2 != null` (when `L1` is `>= L2` in length) so weaving terminates cleanly for both odd and even lists.
- **Storing Only `val` in LRU Node:** If `DoublyListNode` doesn't store `key`, you cannot delete `lru.key` from the HashMap in `O(1)` during eviction!

**Drill Problems (L5):**
- **Medium:** [LeetCode 146: LRU Cache], [LeetCode 143: Reorder List], [LeetCode 148: Sort List]
- **Easy/Medium:** [LeetCode 234: Palindrome Linked List]

---

## ✅ Safety Rules Checklist
- [ ] **Did I save `nxt` before modifying `curr.next`?**
- [ ] **Did I use a `dummy` node if the `head` might change or be deleted?**
- [ ] **Did I explicitly set my final node's `.next` to `null` to prevent cycles?**
- [ ] **Are my `while` boundaries safe?** (`while curr != null` vs `while fast != null && fast.next != null`)
