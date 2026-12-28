# 09. Stacks Traversal Mastery Guide

**Goal:** Build interview-ready stack intuition. Move beyond basic mechanics so you and I can instantly recognize *when* a stack is the right tool, *why* it eliminates redundant work, and *how* to write bug-free code under 45-minute interview pressure.

**Contract: LENIENT**
- `pop()` or `peek()` on an empty stack returns `None` (or `default(T)` / `0` in strongly typed C# value methods) instead of crashing.
- Empty input -> empty output (or neutral base value like `0` or `true` when appropriate).

---

## 🚀 Curriculum 2.0 Summary Table

| Level | Mental Model | Pointer / Stack State | Drill Problems |
| :--- | :--- | :--- | :--- |
| **L1: Physical Layer** | LIFO Container | Top is the most recently pushed element. | `[LeetCode 1441: Build an Array With Stack Operations]` (Easy) |
| **L2: Structural Layer** | Matching Pairs / Control Flow | Stack holds unresolved "opening" elements. | `[LeetCode 20: Valid Parentheses]` (Easy) |
| **L3: Stateful Layer** | Monotonic Sequences | Stack strictly increasing/decreasing. Holds indices. | `[LeetCode 739: Daily Temperatures]` (Medium) |
| **L4: Derived Layer** | State Snapshots / Composition | Secondary stack/tuple maintains snapshot properties. | `[LeetCode 155: Min Stack]` (Medium) |
| **L5: Abstract Layer** | Consume & Reduce | Stack holds parsed tokens. Reduce when rules are met. | `[LeetCode 394: Decode String]` (Medium) |
| **L6: Pro Layer** | Range Contributions | Stack bounds regions. Sentinels trigger final flushes. | `[LeetCode 84: Largest Rectangle in Histogram]` (Hard) |

---

## 🧭 Stack Pattern Decision Tree

When you see a problem in an interview, use this quick decision tree to identify which stack layer applies:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Q1{"🔍 Nested pairs or<br/>reverse-order access?"} -->|"Yes"| A1["🧱 L1–L2: Basic LIFO<br/>or Bracket Matching"]
    Q1 -->|"No"| Q2{"📈 Finding Next Greater<br/>or Smaller element?"}
    Q2 -->|"Yes"| Q3{"📐 Need range width<br/>or rectangle area?"}
    Q3 -->|"Yes"| A2["📏 L6: Monotonic Stack<br/>+ Sentinel Bounds"]
    Q3 -->|"No"| A3["📊 L3: Monotonic Stack<br/>(Store Indices)"]
    Q2 -->|"No"| Q4{"⚡ O(1) Min/Max query<br/>or expression parsing?"}
    Q4 -->|"Min/Max"| A4["📸 L4: State Snapshot<br/>Tuple / Aux Stack"]
    Q4 -->|"Parsing"| A5["⚙️ L5: Consume & Reduce<br/>Parser Stack"]

    style Q1 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Q2 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Q3 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Q4 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style A1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style A2 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style A3 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style A4 fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style A5 fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
```

---

## Level 1: Physical Layer (Operations)

### Intuition & Physical Analogy
Think of a stack of clean cafeteria plates or your browser's **Back** button. Whenever you wash a plate, you place it on top of the pile, and whenever someone grabs a plate, they take the one on top. You never pull a plate out from the middle of the pile. In programming terms, the stack's position records the relative order of arrival, and its core rule is **Last-In, First-Out (LIFO)**: the most recent item you pushed is always the first one you pop back out.

### Clarifying Bounds & Contracts
- **Capacity & Size (`N`):** Confirm whether the stack can grow dynamically or has a fixed maximum capacity.
- **Empty Stack Behavior:** Under our LENIENT contract, calling `pop()` or `peek()` on an empty stack returns `None` (Python) or `default(T)` (C#) rather than throwing an exception.
- **Value Types:** Confirm if `null` values or negative numbers are valid entries.

### From Naive to Optimal (Why Dynamic Arrays Win)
- **Naive Baseline:** If you stored elements in an array and inserted or removed new items at index `0` (the front), every `push` or `pop` would force all `N` existing elements to shift by one slot, taking `O(N)` time per operation.
- **Bottleneck:** Shifting the entire array just to add or remove a single element at the front wastes `O(N)` work on every call.
- **Pattern Pivot:** By treating the **end** of a dynamic array (`list` in Python, `List<T>` in C#) as the top of the stack, adding and removing from the tail requires zero shifting. That gives us `O(1)` amortized `push` and `O(1)` `pop` and `peek`.

### Visual State Transitions: Pushing and Popping
| Step | Action | Stack State | Action / Invariant |
| :--- | :--- | :--- | :--- |
| 1 | `Push(10)` | `[10]` | `10` is at the top |
| 2 | `Push(20)` | `[10, 20]` | `20` is at the top |
| 3 | `Push(30)` | `[10, 20, 30]` | `30` is at the top |
| 4 | `Pop()` | `[10, 20]` | `30` removed, `20` is at the top again |

> [!TIP]
> **What to Say Out Loud:** "I'll back this stack with a dynamic array and treat the tail as the top of the stack. That way, `push`, `pop`, and `peek` all run in `O(1)` amortized time without shifting any elements, and I'll guard empty `pop` and `peek` calls so they return a safe default instead of crashing."

### Explicit Complexity
- **Time Complexity:** `O(1)` amortized for `push` (occasional array resize is `O(N)` but averages out to `O(1)` per call), and `O(1)` worst-case for `pop` and `peek`.
- **Auxiliary Space:** `O(N)` where `N` is the number of items currently stored on the stack.
- **Output Space:** `O(1)` per operation (returns a single element or `None`/`default(T)`).

### 🛠️ Code Snippet: Array-Backed Stack

**Problem:** Implement a basic stack data structure with `push`, `pop`, and `peek` operations using an underlying array or list, following the Last-In-First-Out (LIFO) principle and handling empty states gracefully.

```python
# Python
class Stack:
    def __init__(self):
        # Use a Python list as a dynamic array; the end of the list is the stack top.
        self.items = []

    def push(self, val) -> None:
        # Appending to the tail avoids shifting elements and runs in O(1) amortized time.
        self.items.append(val)

    def pop(self):
        # Lenient guard: return None instead of raising IndexError on an empty stack.
        return self.items.pop() if self.items else None

    def peek(self):
        # Read the tail element without removing it, returning None if empty.
        return self.items[-1] if self.items else None
```

```csharp
// C#
using System.Collections.Generic;

public class Stack<T> {
    // Use List<T> as a dynamic array; the last index acts as the stack top.
    private readonly List<T> items = new List<T>();

    // Appending to the tail is O(1) amortized because no elements need to shift.
    public void Push(T val) => items.Add(val);

    public T? Pop() {
        // Lenient guard: return default(T) instead of crashing when empty.
        if (items.Count == 0) return default;

        // Capture the top element, then remove it from the tail in O(1) time.
        T val = items[^1];
        items.RemoveAt(items.Count - 1);
        return val;
    }

    // View the top element without removing it, or return default(T) if empty.
    public T? Peek() => items.Count > 0 ? items[^1] : default;
}
```

### Edge-Case Dry Runs
- **Empty stack `pop()` / `peek()`:** `items` is empty (`Count == 0`), so both methods return `None` / `default(T)` safely without throwing.
- **Single element `push(-5)` then `pop()`:** Stack becomes `[-5]`, `peek()` returns `-5`, `pop()` returns `-5` and leaves `[]`.
- **Duplicate values `[7, 7]`:** Pushing two `7`s stores both independently; popping once leaves `[7]`.

### ⚠️ Gotchas & Pitfalls
- **Empty input crashes:** Calling `pop()` or `peek()` without verifying if the stack has elements, leading to `IndexError` or `InvalidOperationException`.
- **Hidden `O(N)` operations:** Inserting or removing at index `0` of a list/array turns every operation into `O(N)` instead of `O(1)`.

**🎯 Drill Problems:**
- **Easy:** `[LeetCode 1441: Build an Array With Stack Operations]`

---

## Level 2: Structural Layer (Matching & Control Flow)

### Intuition & Physical Analogy
Imagine packing **Russian nesting dolls** or **nested cardboard boxes**. Every time you open a new box, you cannot seal an outer box until the innermost box you just opened is closed first. When you scan a string of brackets from left to right, each opening bracket (`(`, `[`, `{`) is an unfinished task that you set aside on your desk. The moment you see a closing bracket, it *must* finish the most recent unfinished box sitting right on top of the pile.

### Clarifying Bounds & Contracts
- **Input Length (`N`):** Typically `0 <= N <= 10^4`.
- **Empty String:** Under our LENIENT contract, an empty string `""` has zero unmatched brackets, so it returns `true`.
- **Character Set:** Confirm whether the string contains only bracket characters (`()[]{}`) or also ignores regular letters/digits.
- **Odd-Length Shortcut:** If the string only contains brackets and its length is odd, it can never pair up completely—you can return `false` immediately.

### From Naive to Optimal (Why Linear Matching Works)
- **Naive Baseline:** Repeatedly scan the string for adjacent matching pairs like `"()"`, `"[]"`, or `"{}"`, delete them, and repeat from the start until no pairs remain. Because each pass can remove as little as one pair, you might do `N / 2` full passes, costing `O(N^2)` time.
- **Bottleneck:** Re-scanning the entire string from the beginning after every cancellation wastes `O(N)` work per match.
- **Pattern Pivot & First-Principles Justification:** Once two adjacent brackets cancel out, the only character that could possibly match the *next* closing bracket is the unmatched opening bracket immediately to their left. A stack keeps those unresolved opening brackets in exact reverse arrival order, letting us resolve every pair in a single `O(N)` pass.

### Visual State Transitions: `s = "{[()]}"`
| Step | Char | Stack State | Action / Invariant |
| :--- | :--- | :--- | :--- |
| 1 | `{` | `['{']` | Push unresolved opening bracket. |
| 2 | `[` | `['{', '[']` | Push unresolved opening bracket. |
| 3 | `(` | `['{', '[', '(']` | Push unresolved opening bracket. |
| 4 | `)` | `['{', '[']` | Match `)` with `(`. Pop. |
| 5 | `]` | `['{']` | Match `]` with `[`. Pop. |
| 6 | `}` | `[]` | Match `}` with `{`. Pop. Valid because stack is empty! |

> [!TIP]
> **What to Say Out Loud:** "Because brackets must close in reverse order of how they opened, I'll push opening brackets onto a stack. Whenever I hit a closing bracket, I'll check that the stack isn't empty and that its top matches the expected opener; at the end, the string is valid only if the stack is completely empty."

### Explicit Complexity
- **Time Complexity:** `O(N)` because we visit each character once and perform `O(1)` stack push/pop and dictionary lookup work.
- **Auxiliary Space:** `O(N)` in the worst case (for example, `"(((("` pushes all `N` characters onto the stack).
- **Output Space:** `O(1)` (returns a single boolean).

### 🛠️ Code Snippet: Valid Parentheses (LC 20)

**Problem:** Given a string `s` containing `'('`, `')'`, `'{'`, `'}'`, `'['`, and `']'`, determine if every opening bracket is closed by the same type of bracket in the correct nested order.

```python
# Python: Valid Parentheses [LeetCode 20]
def isValid(s: str) -> bool:
    # Lenient guard: an empty string has no unmatched brackets, so it is valid.
    if not s:
        return True
    # Quick parity check: an odd number of brackets can never form complete pairs.
    if len(s) % 2 == 1:
        return False

    # Map each closing bracket to its required opening partner for O(1) lookup.
    matching_opener = {")": "(", "]": "[", "}": "{"}
    stack = []

    for ch in s:
        if ch in matching_opener:
            # Fail fast if there is no opener left or the top opener doesn't match.
            if not stack or stack[-1] != matching_opener[ch]:
                return False
            stack.pop()
        else:
            # Unresolved opening bracket waits on top of the stack.
            stack.append(ch)

    # Valid only if every opening bracket was matched and popped.
    return len(stack) == 0
```

```csharp
// C#: Valid Parentheses [LeetCode 20]
using System.Collections.Generic;

public bool IsValid(string s) {
    // Lenient guard: null or empty input has zero unmatched brackets.
    if (string.IsNullOrEmpty(s)) return true;
    // Quick parity check: odd-length bracket strings cannot be balanced.
    if (s.Length % 2 == 1) return false;

    var stack = new Stack<char>();

    foreach (char ch in s) {
        if (ch is '(' or '[' or '{') {
            // Push unresolved opening bracket onto the stack.
            stack.Push(ch);
        } else {
            // Fail fast if stack is empty (e.g. leading ']') before peeking.
            if (stack.Count == 0) return false;

            char top = stack.Pop();
            if ((ch == ')' && top != '(') ||
                (ch == ']' && top != '[') ||
                (ch == '}' && top != '{')) {
                return false;
            }
        }
    }

    // Valid only if no dangling opening brackets remain.
    return stack.Count == 0;
}
```

### Edge-Case Dry Runs
- **Empty string `""`:** Guard returns `true` immediately.
- **Single character `"("` or `"]"`:** Odd length (`1 % 2 == 1`) returns `false` immediately.
- **Closing bracket on empty stack `")("`:** At index `0`, `stack` is empty when `)` arrives, so it returns `false` instead of crashing.
- **Unclosed openers `"(("`:** Loop finishes with `stack = ['(', '(']`; final check `stack.Count == 0` returns `false`.
- **Repeated valid pairs `"()[]{}"`:** Stack empties after each pair and ends empty -> returns `true`.

### ⚠️ Gotchas & Pitfalls
- **Dangling elements:** Forgetting to check if the stack is completely empty at the end of the string (e.g., input `"((("`).
- **Popping an empty stack:** Encountering a closing bracket when there is no opening bracket on the stack (e.g., `"]"`).
- **Mismatched types:** Popping without verifying the bracket type (e.g., matching `)` with `[`).

**🎯 Drill Problems:**
- **Easy:** `[LeetCode 20: Valid Parentheses]`, `[LeetCode 1047: Remove All Adjacent Duplicates In String]`

---

## Level 3: Stateful Layer (Monotonic Stacks)

### Intuition & Physical Analogy
Imagine a row of people standing in line facing right, and each person wants to know: *"Who is the first person ahead of me who is strictly taller than I am?"* If a tall person walks up behind a group of shorter people, that tall person immediately answers the question for all those shorter people—and once they have their answer, we don't need to keep tracking them anymore. On the stack, we store **indices** (not raw values) so we can both look up the temperature/height and subtract indices to get the exact distance in days.

### Clarifying Bounds & Contracts
- **Input Size (`N`):** Typically `0 <= N <= 10^5`.
- **Empty or Single-Element Input:** Returns `[]` for empty input, and `[0]` for a single day (no future warmer day exists).
- **Duplicates:** Clarify whether "warmer" means strictly greater (`>`) or greater-or-equal (`>=`). In Daily Temperatures, equal temperatures do *not* count as warmer, so we use strict `<`.
- **Value Range:** Temperatures are usually positive (`30` to `100`), though the algorithm works identically for negative numbers or zeros.

### From Naive to Optimal (Why Popped Elements Are Safe to Discard)
- **Naive Baseline:** For each day `i`, scan forward `j = i + 1 ... N - 1` until you find the first day with `temperatures[j] > temperatures[i]`. On a reverse-sorted (cooling) array, every day scans to the end, taking `O(N^2)` time.
- **Bottleneck:** Re-scanning the same cold days over and over for every earlier day in the array.
- **Pattern Pivot & First-Principles Justification:** We maintain a stack of unresolved indices whose temperatures are in **decreasing** order from bottom to top. Why is it safe to permanently discard an index once we pop it? Because the current day `i` is *the first* warmer day that popped index `prevIdx` ever saw, so `ans[prevIdx]` is now finalized forever—no future day can ever change `prevIdx`'s answer.

### Visual State Transitions: Next Greater Element for `[2, 1, 5, 3]`
| Step | Current | Stack (Indices) | Action / Invariant |
| :--- | :--- | :--- | :--- |
| 1 | `2` (idx 0) | `[0]` | Push unresolved index. |
| 2 | `1` (idx 1) | `[0, 1]` | `1 < 2`. Decreasing order holds. Push idx 1. |
| 3 | `5` (idx 2) | `[2]` | `5 > 1`, pop idx 1 (`ans[1] = 2 - 1 = 1`). `5 > 2`, pop idx 0 (`ans[0] = 2 - 0 = 2`). Push idx 2. |
| 4 | `3` (idx 3) | `[2, 3]` | `3 < 5`. Decreasing order holds. Push idx 3. |

> [!TIP]
> **What to Say Out Loud:** "Instead of scanning forward for each day in `O(N^2)`, I'll keep a decreasing monotonic stack of day indices that haven't seen a warmer day yet. Whenever today's temperature is warmer than the top of the stack, it resolves that earlier day's wait time in `O(1)`, and since every index is pushed once and popped at most once, the whole pass is `O(N)`."

### Explicit Complexity
- **Time Complexity:** `O(N)` amortized. Even though there is a `while` loop inside the `for` loop, each index is pushed onto the stack once and popped at most once, so total stack operations are at most `2 * N`.
- **Auxiliary Space:** `O(N)` in the worst case (a strictly decreasing input pushes all `N` indices onto the stack).
- **Output Space:** `O(N)` for the returned `ans` array.

### 🛠️ Code Snippet: Daily Temperatures (LC 739)

**Problem:** Given an array of daily temperatures, return an array where each element is the number of days you have to wait to get a warmer temperature (or `0` if no warmer day comes).

```python
# Python: Daily Temperatures [LeetCode 739]
def dailyTemperatures(temperatures: list[int]) -> list[int]:
    # Lenient guard: empty input returns an empty list.
    if not temperatures:
        return []

    # Default every answer to 0 so unresolved days at the end need no cleanup pass.
    ans = [0] * len(temperatures)
    # Store indices (not values) so we can compute day distances via i - prev_idx.
    stack = []

    for i, temp in enumerate(temperatures):
        # Strictly '<' ensures equal temperatures do not resolve an earlier day.
        while stack and temperatures[stack[-1]] < temp:
            prev_idx = stack.pop()
            ans[prev_idx] = i - prev_idx

        stack.append(i)

    return ans
```

```csharp
// C#: Daily Temperatures [LeetCode 739]
using System;
using System.Collections.Generic;

public int[] DailyTemperatures(int[] temperatures) {
    // Lenient guard: null or empty input returns an empty array.
    if (temperatures == null || temperatures.Length == 0) return Array.Empty<int>();

    // Default values are already 0, so days without a warmer future day stay 0.
    int[] ans = new int[temperatures.Length];
    // Store indices so we can calculate wait distance and look up temperatures.
    Stack<int> stack = new Stack<int>();

    for (int i = 0; i < temperatures.Length; i++) {
        // Strictly '<' keeps equal temperatures unresolved until a warmer day arrives.
        while (stack.Count > 0 && temperatures[stack.Peek()] < temperatures[i]) {
            int prevIdx = stack.Pop();
            ans[prevIdx] = i - prevIdx;
        }

        stack.Push(i);
    }

    return ans;
}
```

### Edge-Case Dry Runs
- **Empty input `[]`:** Guard returns `[]` immediately.
- **Single element `[75]`:** Pushes `0`, loop ends, returns `[0]`.
- **Duplicate temperatures `[70, 70, 70]`:** `70 < 70` is `false`, so nothing pops; returns `[0, 0, 0]`.
- **Already sorted increasing `[30, 40, 50]`:** Each day immediately pops the previous day -> returns `[1, 1, 0]`.
- **Reverse-sorted decreasing `[50, 40, 30]`:** Nothing ever pops; stack holds `[0, 1, 2]` -> returns `[0, 0, 0]`.
- **Negative temperatures `[-5, -2, -8]`:** `-2 > -5` resolves index `0` with distance `1` -> returns `[1, 0, 0]`.

### ⚠️ Gotchas & Pitfalls
- **Storing values instead of indices:** Saving raw values makes it impossible to compute distances or write back into `ans[prev_idx]`.
- **Strict vs. Non-strict bounds:** Mixing up `<` and `<=` causes duplicate values to falsely resolve each other.
- **Infinite loops:** Forgetting to `pop()` inside the `while` loop.

**🎯 Drill Problems:**
- **Easy:** `[LeetCode 496: Next Greater Element I]`
- **Medium:** `[LeetCode 739: Daily Temperatures]`, `[LeetCode 901: Online Stock Span]`

---

## Level 4: Derived Layer (Compositions)

### Intuition & Physical Analogy
Imagine hiking up and down a mountain trail while carrying a notebook. Every time you reach a new viewpoint, you write down two numbers on a new page: your **current elevation** and the **lowest elevation you've seen so far on the trip**. If you ever decide to backtrack by tearing off the top page, the page right underneath already remembers the lowest elevation up to that point—you never have to re-read the whole notebook!

### Clarifying Bounds & Contracts
- **Operation Count (`N`):** Up to `3 * 10^4` calls across `push`, `pop`, `top`, and `getMin`.
- **Value Range:** Values can be negative, zero, or `32`-bit signed integers (`-2^31` to `2^31 - 1`).
- **Empty Stack Contract:** Under our LENIENT contract, calling `pop()` on an empty `MinStack` is a safe no-op, and calling `top()` or `getMin()` on an empty stack returns `0` instead of crashing.

### From Naive to Optimal (Why State Snapshots Give `O(1)` Queries)
- **Naive Baseline:** Maintain a standard stack, and whenever `getMin()` is called, scan every element currently in the stack to find the minimum. That makes `getMin()` take `O(N)` time per query.
- **Bottleneck:** Re-scanning the stack on every `getMin()` call, especially after `pop()` removes the previous minimum.
- **Pattern Pivot & First-Principles Justification:** Because a stack only ever adds or removes from the top, the minimum of the elements below any index `k` never changes while `k` is on the stack. By pairing each value with the running minimum at that exact depth `(val, current_min)`, popping automatically restores the previous minimum in `O(1)` time.

### Visual State Transitions: Min Stack Operations
| Step | Operation | Main Value | Stack State `[(val, min)]` | `GetMin()` Result | Invariant / Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `Push(5)` | `5` | `[(5, 5)]` | `5` | First element: min is `5` |
| 2 | `Push(2)` | `2` | `[(5, 5), (2, 2)]` | `2` | `min(2, 5) = 2`: new historical min recorded |
| 3 | `Push(7)` | `7` | `[(5, 5), (2, 2), (7, 2)]` | `2` | `min(7, 2) = 2`: min stays `2` |
| 4 | `Pop()` | - | `[(5, 5), (2, 2)]` | `2` | Popped `7`; min is still `2` |
| 5 | `Pop()` | - | `[(5, 5)]` | `5` | Popped `2`; previous min `5` automatically restored |

> [!TIP]
> **What to Say Out Loud:** "To support `getMin()` in `O(1)` even after pops, I'll store a `(value, min_so_far)` snapshot on each push. Since elements underneath the top never change until they're popped, the top tuple's `min_so_far` always reflects the true minimum of the entire stack."

### Explicit Complexity
- **Time Complexity:** `O(1)` worst-case for every operation (`push`, `pop`, `top`, `getMin`).
- **Auxiliary Space:** `O(N)` where `N` is the number of elements currently in the stack (stores `2` integers per entry).
- **Output Space:** `O(1)` per query (`top` and `getMin` return a single integer).

### 🛠️ Code Snippet: Min Stack (LC 155)

**Problem:** Design a stack that supports `push`, `pop`, `top`, and retrieving the minimum element in constant `O(1)` time.

```python
# Python: Min Stack [LeetCode 155]
class MinStack:
    def __init__(self):
        # Each entry stores (value, minimum_at_this_depth).
        self.stack = []

    def push(self, val: int) -> None:
        # If empty, val is the min; otherwise compare val against the current top min.
        current_min = val if not self.stack else min(val, self.stack[-1][1])
        self.stack.append((val, current_min))

    def pop(self) -> None:
        # Lenient guard: ignore pop on an empty stack.
        if self.stack:
            self.stack.pop()

    def top(self) -> int:
        # Lenient guard: return 0 instead of raising IndexError when empty.
        return self.stack[-1][0] if self.stack else 0

    def getMin(self) -> int:
        # Lenient guard: return 0 when empty; otherwise O(1) snapshot lookup.
        return self.stack[-1][1] if self.stack else 0
```

```csharp
// C#: Min Stack [LeetCode 155]
using System;
using System.Collections.Generic;

public class MinStack {
    // Store (Val, MinAtThisDepth) tuples so GetMin() never scans the stack.
    private readonly Stack<(int Val, int Min)> stack = new();

    public void Push(int val) {
        // Compute the running minimum at this depth before pushing.
        int currentMin = stack.Count == 0 ? val : Math.Min(val, stack.Peek().Min);
        stack.Push((val, currentMin));
    }

    public void Pop() {
        // Lenient guard: no-op if the stack is already empty.
        if (stack.Count > 0) stack.Pop();
    }

    public int Top() {
        // Lenient guard: return 0 instead of throwing InvalidOperationException when empty.
        return stack.Count > 0 ? stack.Peek().Val : 0;
    }

    public int GetMin() {
        // Lenient guard: return 0 instead of throwing InvalidOperationException when empty.
        return stack.Count > 0 ? stack.Peek().Min : 0;
    }
}
```

### Edge-Case Dry Runs
- **Empty stack `top()` / `getMin()` / `pop()`:** All three check `Count > 0` / `self.stack`, returning `0` (for `top`/`getMin`) or doing nothing (for `pop`) without crashing.
- **Duplicate minimums `push(3)`, `push(3)`, `pop()`:** Stack becomes `[(3, 3), (3, 3)]`; popping once leaves `[(3, 3)]`, so `getMin()` still accurately returns `3`.
- **Negative values `push(-2)`, `push(0)`, `push(-3)`:** Snapshots record `-2`, `-2`, `-3`; popping `-3` cleanly restores `-2`.

### ⚠️ Gotchas & Pitfalls
- **Out-of-sync auxiliary stacks:** If using a separate `min_stack`, popping the main stack without checking whether the minimum also needs to be popped.
- **Memory bloat on duplicates:** Pushing a tuple on every push uses `2 * N` space; if memory is tight, an auxiliary stack that pushes only when `val <= min_stack.peek()` can save space on non-decreasing inputs.
- **Aggregate query on empty stack:** Calling `Peek()` on an empty stack without a guard throws an exception and breaks the LENIENT contract.

**🎯 Drill Problems:**
- **Easy:** `[LeetCode 232: Implement Queue using Stacks]`
- **Medium:** `[LeetCode 155: Min Stack]`

---

## Level 5: Abstract Layer (Consume & Reduce)

### Intuition & Physical Analogy
Think of a stack-based calculator or an **assembly line with a holding tray**. As tokens arrive from left to right, numbers and unfinished strings wait on the tray. The moment a **reduce trigger** arrives—like an arithmetic operator (`+`, `-`, `*`, `/`) in Reverse Polish Notation, or a closing bracket `]` in `Decode String`—you grab the top items off the tray, combine them into one finished piece, and place that single result back on top.

### Clarifying Bounds & Contracts
- **Input Size (`N`):** `1 <= N <= 10^4` tokens for RPN; `1 <= N <= 30` for Decode String (though decoded output can be larger).
- **Empty / Null Input:** Under our LENIENT contract, empty `tokens` returns `0` in `EvalRPN`, and empty `s` returns `""` in `DecodeString`.
- **Division & Negatives (RPN):** Confirm that integer division truncates toward zero (e.g., `6 / -132 == 0`, not `-1`) and operands can be negative integers.
- **Nested & Multi-Digit Repeats (Decode String):** Numbers can have multiple digits (like `12[a]`) and brackets can be nested (`3[a2[c]]`).

### From Naive to Optimal (Why Single-Pass Reduction Wins)
- **Naive Baseline:** Repeatedly scan the token list or string to find the innermost operator or bracketed group, evaluate it, splice the result back into a brand-new list/string, and repeat. Because each splice rebuilds the remaining sequence, this costs `O(N^2)` time.
- **Bottleneck:** Shifting or copying the rest of the expression after every single reduction.
- **Pattern Pivot & First-Principles Justification:** In both RPN and nested bracket strings, a reduction only ever depends on the **most recently seen** unresolved operands or outer string prefix. Keeping those on a stack lets us evaluate every operator or closing bracket in a single left-to-right pass without ever re-scanning earlier characters.

### Visual State Transitions: RPN `["2", "1", "+", "3", "*"]`
| Step | Token | Stack State | Action / Invariant |
| :--- | :--- | :--- | :--- |
| 1 | `"2"` | `[2]` | Push number. |
| 2 | `"1"` | `[2, 1]` | Push number. |
| 3 | `"+"` | `[3]` | Reduce: `1 + 2 = 3`. Pop two, push result. |
| 4 | `"3"` | `[3, 3]` | Push number. |
| 5 | `"*"` | `[9]` | Reduce: `3 * 3 = 9`. Pop two, push result. |

> [!TIP]
> **What to Say Out Loud:** "I'll treat the stack as a consume-and-reduce parser. Numbers or outer string contexts get pushed as we scan left to right; whenever we hit an operator in RPN or a `]` in Decode String, we pop the top context, compute the reduced result, and carry it forward in one linear pass."

### Explicit Complexity
- **EvalRPN (LC 150):**
  - **Time Complexity:** `O(N)` where `N` is the number of tokens; each token is pushed once and popped at most once.
  - **Auxiliary Space:** `O(N)` for the operand stack.
  - **Output Space:** `O(1)` (returns a single integer).
- **Decode String (LC 394):**
  - **Time Complexity:** `O(M)` where `M` is the length of the decoded output string (each output character is appended once per expansion).
  - **Auxiliary Space:** `O(N)` for the stack frames proportional to bracket nesting depth.
  - **Output Space:** `O(M)` for the decoded result string.

### 🛠️ Code Snippets

#### 1. Evaluate Reverse Polish Notation (LC 150)

**Problem:** Evaluate an arithmetic expression in Reverse Polish Notation (`+`, `-`, `*`, `/`), where division truncates toward zero.

```python
# Python: Evaluate Reverse Polish Notation [LeetCode 150]
def evalRPN(tokens: list[str]) -> int:
    # Lenient guard: empty token list evaluates to 0.
    if not tokens:
        return 0

    stack = []
    for token in tokens:
        if token in {"+", "-", "*", "/"}:
            # Lenient guard: ensure two operands exist before popping.
            if len(stack) < 2:
                return 0
            # Pop right operand (b) first, then left operand (a) so a - b and a / b keep order.
            b = stack.pop()
            a = stack.pop()
            if token == "+":
                stack.append(a + b)
            elif token == "-":
                stack.append(a - b)
            elif token == "*":
                stack.append(a * b)
            else:
                # int(a / b) truncates toward zero in Python (unlike // which floors negatives).
                stack.append(int(a / b))
        else:
            stack.append(int(token))

    return stack[-1] if stack else 0
```

```csharp
// C#: Evaluate Reverse Polish Notation [LeetCode 150]
using System.Collections.Generic;

public int EvalRPN(string[] tokens) {
    // Lenient guard: null or empty token array evaluates to 0.
    if (tokens == null || tokens.Length == 0) return 0;

    var stack = new Stack<int>();
    foreach (var token in tokens) {
        if (token is "+" or "-" or "*" or "/") {
            // Lenient guard: ensure two operands are available before popping.
            if (stack.Count < 2) return 0;
            // Pop right operand first, then left operand to preserve a - b and a / b order.
            int b = stack.Pop();
            int a = stack.Pop();
            int res = token switch {
                "+" => a + b,
                "-" => a - b,
                "*" => a * b,
                "/" => a / b, // C# integer division naturally truncates toward zero.
                _ => 0
            };
            stack.Push(res);
        } else {
            stack.Push(int.Parse(token));
        }
    }

    return stack.Count > 0 ? stack.Pop() : 0;
}
```

#### 2. Decode String (LC 394)

**Problem:** Given an encoded string like `"3[a2[c]]"`, return its decoded string (`"accaccacc"`).

```python
# Python: Decode String [LeetCode 394]
def decodeString(s: str) -> str:
    # Lenient guard: empty string decodes to empty string.
    if not s:
        return ""

    # Stack stores (outer_string_so_far, repeat_multiplier) for each '[' scope.
    stack = []
    curr_str = ""
    curr_num = 0

    for ch in s:
        if ch.isdigit():
            # Build multi-digit multipliers (e.g., "12" -> 12).
            curr_num = curr_num * 10 + int(ch)
        elif ch == "[":
            # Save outer context and reset inner accumulators.
            stack.append((curr_str, curr_num))
            curr_str = ""
            curr_num = 0
        elif ch == "]":
            # Reduce trigger: pop outer context and append repeated inner string.
            if not stack:
                continue
            prev_str, num = stack.pop()
            curr_str = prev_str + curr_str * num
        else:
            curr_str += ch

    return curr_str
```

```csharp
// C#: Decode String [LeetCode 394]
using System.Collections.Generic;
using System.Text;

public string DecodeString(string s) {
    // Lenient guard: null or empty input returns empty string.
    if (string.IsNullOrEmpty(s)) return string.Empty;

    var countStack = new Stack<int>();
    var stringStack = new Stack<StringBuilder>();
    var currStr = new StringBuilder();
    int currNum = 0;

    foreach (char ch in s) {
        if (char.IsDigit(ch)) {
            // Accumulate multi-digit repeat counts.
            currNum = currNum * 10 + (ch - '0');
        } else if (ch == '[') {
            // Snapshot outer string and multiplier before entering nested scope.
            countStack.Push(currNum);
            stringStack.Push(currStr);
            currStr = new StringBuilder();
            currNum = 0;
        } else if (ch == ']') {
            // Reduce trigger: restore outer StringBuilder and append repeated inner text.
            if (countStack.Count == 0 || stringStack.Count == 0) continue;
            int repeatCount = countStack.Pop();
            var prevStr = stringStack.Pop();
            for (int i = 0; i < repeatCount; i++) {
                prevStr.Append(currStr);
            }
            currStr = prevStr;
        } else {
            currStr.Append(ch);
        }
    }

    return currStr.ToString();
}
```

### Edge-Case Dry Runs
- **Empty RPN `[]` or Decode `""`:** Guards return `0` and `""` immediately.
- **Single-token RPN `["-42"]`:** Pushes `-42`, loop ends, returns `-42`.
- **Negative division in RPN `["7", "-3", "/"]`:** `7 / -3` truncates toward zero to `-2` (not `-3`).
- **Multi-digit nested Decode `"10[a]"` or `"2[a2[b]]"`:** `curr_num` accumulates `10`; nested `]` expands `"bb"` first, then `"abbabb"`.

### ⚠️ Gotchas & Pitfalls
- **Reverse operand order:** Popping `b` then `a` and computing `b - a` instead of `a - b`.
- **Python floor division `//`:** Using `a // b` instead of `int(a / b)` on negative numbers rounds toward negative infinity instead of truncating toward zero.
- **Multi-digit multipliers:** Reading digits one character at a time without `curr_num = curr_num * 10 + digit`.

**🎯 Drill Problems:**
- **Medium:** `[LeetCode 71: Simplify Path]`, `[LeetCode 150: Evaluate Reverse Polish Notation]`, `[LeetCode 394: Decode String]`

---

## Level 6: Pro Layer (Ranges & Contributions)

### Intuition & Physical Analogy
Imagine standing on top of bar `i` in a bar chart and trying to stretch a horizontal wooden plank as far left and right as you can without hitting empty air. You can only stretch until you bump into a bar that is **strictly shorter** than yours. So every bar's widest rectangle is bounded by its **Nearest Smaller to Left (NSL)** and **Nearest Smaller to Right (NSR)**. By keeping an **increasing** monotonic stack of bar indices and appending a `0`-height **sentinel** at the end, every bar automatically finds both its left wall and its right wall the moment a shorter bar forces it off the stack.

### Clarifying Bounds & Contracts
- **Input Size (`N`):** `0 <= N <= 10^5`.
- **Bar Heights:** Non-negative integers (`0 <= heights[i] <= 10^4`). Note that `0`-height bars can appear in the middle of the histogram, not just as our trailing sentinel.
- **Empty / Single-Element Input:** Empty array returns `0`; a single bar `[h]` returns `h * 1 = h`.
- **Overflow:** With `N <= 10^5` and `h <= 10^4`, max area is `10^9`, which fits safely in a `32`-bit signed integer.

### From Naive to Optimal (Why Increasing Stack + Sentinel Finds Both Bounds)
- **Naive Baseline:** For each bar `i`, walk left until you hit a shorter bar (`left_bound`), then walk right until you hit a shorter bar (`right_bound`), and compute `heights[i] * (right_bound - left_bound - 1)`. On an all-equal or sorted array, each bar walks up to `N` steps, taking `O(N^2)` time.
- **Bottleneck:** Re-scanning left and right from scratch for every single bar.
- **Pattern Pivot & First-Principles Justification:** Keep an **increasing** stack of indices. Whenever a shorter bar `curr_h` arrives at index `i`, it becomes the right wall (`i`) for the bar at `top = stack.pop()`. What is `top`'s left wall? It's the *new* `stack[-1]` right underneath it (or `-1` if the stack became empty, meaning `top` was shorter than everything to its left). Once `top` is popped, it has reached its maximum possible width and can never form a wider rectangle later—so discarding it is 100% safe. Appending a `0`-height sentinel at the end flushes every remaining bar without needing a duplicate cleanup loop.

### Visual State Transitions: Histogram Areas with Sentinel
For heights `[2, 1, 5]`, append `0` sentinel -> `[2, 1, 5, 0]`.

| Step | Current (Height) | Stack (Indices) | Action / Invariant |
| :--- | :--- | :--- | :--- |
| 1 | `2` (idx 0) | `[0]` | Push idx `0`. |
| 2 | `1` (idx 1) | `[1]` | `1 < 2`. Pop idx `0` (left `-1`, right `1`, width `1`): area `2 * 1 = 2`. Push idx `1`. |
| 3 | `5` (idx 2) | `[1, 2]` | `5 > 1`. Increasing order holds. Push idx `2`. |
| 4 | `0` (idx 3) | `[3]` | Sentinel forces pop. Pop `2` (width `3 - 1 - 1 = 1`): area `5 * 1 = 5`. Pop `1` (stack empty, width `3`): area `1 * 3 = 3`. Push idx `3`. |

> [!TIP]
> **What to Say Out Loud:** "Every bar's largest rectangle stretches between its nearest smaller bar on the left and its nearest smaller bar on the right. I'll maintain an increasing monotonic stack of indices and add a `0`-height sentinel at the end; whenever a shorter bar pops a taller bar, the current index is the right wall and the new stack top is the left wall, giving us `O(N)` total time."

### Explicit Complexity
- **Time Complexity:** `O(N)` amortized, because every bar index is pushed onto the stack once and popped at most once.
- **Auxiliary Space:** `O(N)` in the worst case (a strictly increasing histogram pushes all `N` indices onto the stack before the sentinel flushes them).
- **Output Space:** `O(1)` (returns a single integer `max_area`).

### 🛠️ Code Snippet: Largest Rectangle in Histogram (LC 84)

**Problem:** Given an array of non-negative integers `heights` representing histogram bar heights where each bar has width `1`, find the area of the largest rectangle in the histogram.

```python
# Python: Largest Rectangle in Histogram [LeetCode 84]
def largestRectangleArea(heights: list[int]) -> int:
    # Lenient guard: empty histogram has area 0.
    if not heights:
        return 0

    max_area = 0
    # Increasing monotonic stack of indices.
    stack = []
    n = len(heights)

    # Iterate through n (inclusive) using 0 as a virtual trailing sentinel
    # so all remaining bars flush cleanly without mutating the input list.
    for i in range(n + 1):
        curr_h = 0 if i == n else heights[i]

        while stack and heights[stack[-1]] > curr_h:
            height = heights[stack.pop()]
            # If stack is empty, popped bar was the shortest so far -> spans [0, i - 1].
            width = i if not stack else i - stack[-1] - 1
            max_area = max(max_area, height * width)

        stack.append(i)

    return max_area
```

```csharp
// C#: Largest Rectangle in Histogram [LeetCode 84]
using System;
using System.Collections.Generic;

public int LargestRectangleArea(int[] heights) {
    // Lenient guard: null or empty histogram has area 0.
    if (heights == null || heights.Length == 0) return 0;

    int maxArea = 0;
    // Increasing monotonic stack of indices.
    var stack = new Stack<int>();
    int n = heights.Length;

    // Loop up to n (inclusive), treating index n as a 0-height sentinel to flush the stack.
    for (int i = 0; i <= n; i++) {
        int currH = (i == n) ? 0 : heights[i];

        while (stack.Count > 0 && heights[stack.Peek()] > currH) {
            int height = heights[stack.Pop()];
            // Empty stack means no smaller bar to the left, so width reaches index 0.
            int width = stack.Count == 0 ? i : i - stack.Peek() - 1;
            maxArea = Math.Max(maxArea, height * width);
        }

        stack.Push(i);
    }

    return maxArea;
}
```

### Edge-Case Dry Runs
- **Empty array `[]`:** Guard returns `0` immediately.
- **Single bar `[4]`:** Pushes `0`, then sentinel `0` at `i = 1` pops `0` with `width = 1` -> returns `4`.
- **Duplicate heights `[2, 2, 2]`:** `heights[top] > currH` is `false` for equal bars, so all three stay until the sentinel flushes them; the first pushed `2` spans the full width `3` -> `2 * 3 = 6`.
- **Already sorted increasing `[1, 2, 3]`:** Stack holds `[0, 1, 2]` until sentinel `i = 3` pops `3*1=3`, `2*2=4`, `1*3=3` -> returns `4`.
- **Reverse-sorted decreasing `[3, 2, 1]`:** Each bar pops the previous taller one immediately, computing `3*1=3`, `2*2=4`, `1*3=3` -> returns `4`.

### ⚠️ Gotchas & Pitfalls
- **Off-by-one boundary logic:** Miscalculating the width. When the stack is non-empty after popping, the bar spans strictly *between* `stack.peek()` and `i`, so `width = i - stack.peek() - 1`.
- **Forgetting the sentinel:** Leaving unresolved indices on the stack at the end of the array and missing their rectangles.
- **Empty stack left boundary:** When `stack` becomes empty after popping, forgetting that the left boundary is `-1` (making `width = i`).

**🎯 Drill Problems:**
- **Medium:** `[LeetCode 907: Sum of Subarray Minimums]`
- **Hard:** `[LeetCode 84: Largest Rectangle in Histogram]`

---

## 🚨 Core Rules to Remember

1. **Store Indices, not Values:** When solving subarray/range problems (Next Greater, Histogram), you need the index to compute distance or width: `width = i - stack.peek() - 1`.
2. **Sentinel Padding:** Treat the end of the array (`i == n`) as a virtual sentinel (e.g., `0`) so every remaining bar flushes cleanly without a second cleanup loop.
3. **Strict Inequalities:** Pay attention to `<` vs `<=` (or `>` vs `>=`). Your monotonic condition dictates how duplicate values behave.
