# Phase 07: Stack & Monotonic Stack

> **Focus:** Monotonic Invariants, Bracket Matching, Constant-Time Minimums, Reverse Polish Parsing, Next Greater Elements, and Histogram Area Maximization.  
> **Source Curriculum:** [`Senior_dsa_question_list.md`](../Senior_dsa_question_list.md) — Phase 7 (Problems #36–#40)

### Phase 07 Pattern Selection Guide

```mermaid
flowchart TD
    Q["🔍 What does the problem ask?"] -->|"Match nested pairs or evaluate postfix"| S1["📚 Standard LIFO Stack<br/>(#36 Valid Parentheses, #38 RPN)"]
    Q -->|"Track running min/max in O(1)"| S2["📉 Prefix-Min Tuple Stack<br/>(#37 Min Stack)"]
    Q -->|"Find Next Greater / Warmer Element"| S3["⬇️ Monotonic Decreasing Stack<br/>(#39 Daily Temperatures)"]
    Q -->|"Find Left & Right Smaller Walls"| S4["⬆️ Monotonic Increasing Stack<br/>(#40 Largest Rectangle)"]

    style Q fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style S1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style S2 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style S3 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style S4 fill:#fce4ec,stroke:#c2185b,color:#880e4f
```

---

## 36. Valid Parentheses (LeetCode #20)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟢 Easy |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#stack` `#bracket-matching` `#hash-map` |
| **LeetCode Link** | [Valid Parentheses](https://leetcode.com/problems/valid-parentheses/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given a string `s` containing just the characters `'('`, `')'`, `'{'`, `'}'`, `'['` and `']'`, determine if the input string is valid. An input string is valid if:
  1. Open brackets must be closed by the same type of brackets.
  2. Open brackets must be closed in the correct order.
  3. Every close bracket has a corresponding open bracket of the same type.
- **Key Constraints:**
  - `1 <= s.Length <= 10^4`
  - `s` consists of parentheses only `'()[]{}'`.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Validate balanced, properly nested bracket scoping using a Last-In-First-Out (LIFO) stack.
- **Sample 1:**
  - **Input:** `s = "()"`
  - **Output:** `true`
- **Sample 2:**
  - **Input:** `s = "()[]{}"`
  - **Output:** `true`
- **Sample 3:**
  - **Input:** `s = "(]"`
  - **Output:** `false`
- **Sample 4:**
  - **Input:** `s = "([])"`
  - **Output:** `true`

### 3. Intuition & Step-by-Step Mental Model

#### 3.1 The Intuition & Physical Analogy
Think of nested brackets like a stack of Russian nesting dolls—or a stack of function calls in your code. Whichever doll you opened most recently *must* be the very first one you close before you can close any outer doll around it. If you open `(` then `[`, you have to close `]` before you can close `)`. If an inner scope tries to close with the wrong bracket type, or if you try to close something that was never opened, the structure is broken. A Last-In-First-Out (LIFO) stack naturally models this "most recently opened, first to be closed" rule.

#### 3.2 The Brute-Force Baseline & Where It Slows Down
If you wanted to brute-force this without a stack, you could repeatedly scan the string for adjacent matching pairs (`"()"`, `"[]"`, `"{}"`) and delete them:
```csharp
while (s.Contains("()") || s.Contains("[]") || s.Contains("{}"))
{
    s = s.Replace("()", "").Replace("[]", "").Replace("{}", "");
}
return s.Length == 0;
```
The bottleneck here is repeated scanning and string copying. Each pass removes at least one pair, so in the worst case (like `"((((...))))"`), you run up to `N / 2` passes, and every pass scans and allocates a new `O(N)` string. That gives `O(N^2)` time, which for `N = 10^4` means up to `10^8` character operations and heavy garbage collection.

#### 3.3 The Key Insight: Push What You Expect to See Later
Instead of pushing the opening bracket onto the stack and later using a lookup table to check if a closing bracket matches, we can flip the mental model: **push the exact closing bracket you expect to see later**.
- When you see `'('`, push `')'`.
- When you see `'{'`, push `'}'`.
- When you see `'['`, push `']'`.

Now, whenever a closing bracket arrives, you only need to check two things:
1. Is the stack non-empty? (If it is empty, you have an extra closing bracket with no opener.)
2. Does `stack.Pop() == c`? (If not, the brackets are mismatched or out of order.)

This turns every closing-bracket check into a single `O(1)` equality comparison.

> [!TIP]
> **What to Say Out Loud (Interview Talk Track):**
> "My brute-force baseline would be repeatedly stripping out adjacent `()`, `[]`, and `{}` pairs until the string stops shrinking, but that takes `O(N^2)` time because of repeated scans and string allocations. Since brackets always close in Last-In-First-Out order—the most recent opener must close first—I can do this in a single `O(N)` pass with a stack. Even cleaner: whenever I see an opener, I'll push its *expected closer* onto the stack so that when a closer arrives, I just pop and check for direct equality. Also, any odd-length string can immediately return `false` in `O(1)` time."

> [!NOTE]
> **How to Spot This Pattern in Unseen Problems:**
> Reach for a standard LIFO stack whenever a problem asks you to validate **nested scopes, balanced pairs, or undo/backtrack** operations where the most recently opened item must be resolved before earlier ones (e.g., HTML/XML tag validation, file path simplification, or removing adjacent duplicates).

#### 3.4 How the Stack Moves (Step-by-Step Mechanics)
Instead of picturing a static diagram, trace how the stack behaves as you scan `s = "([{}])"` from left to right:
1. **Parity shortcut:** First check `s.Length % 2 != 0`. If the length is odd, pairs can never balance, so return `false` right away.
2. **Reading openers (`'('`, `'['`, `'{'`):** At index 0 (`'('`), push `')'`. At index 1 (`'['`), push `']'`. At index 2 (`'{'`), push `'}'`. Your `expectedClosers` stack now holds `[')', ']', '}']` (with `'}'` on top).
3. **Reading closers (`'}'`, `']'`, `')'`):** At index 3 (`'}'`), the stack is non-empty and the top is `'}'`, which matches! Pop it, leaving `[')', ']']`. Continue popping and matching `']'` and `')'`.
4. **End of string:** The string is valid if and only if `expectedClosers` is completely empty at the end.

#### 3.5 Decision Flow & Transition Rules
```mermaid
flowchart TD
    C["🔍 Read char c"] -->|"Opener: ( { ["| P["📥 Push expected closer ) } ]"]
    C -->|"Closer: ) } ]"| G{"❓ Stack non-empty AND<br/>top == c?"}
    G -->|"✅ Yes"| POP["📤 Pop top & continue"]
    G -->|"❌ No"| F["🛑 Return false immediately"]

    style C fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style P fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style G fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style POP fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style F fill:#ffebee,stroke:#c62828,color:#b71c1c
```

1. **Odd Parity Check:** If `s.Length % 2 != 0`, return `false`.
2. **Opening Gate:**
   - If `c == '('` => `Push(')')`
   - Else if `c == '{'` => `Push('}')`
   - Else if `c == '['` => `Push(']')`
3. **Closing Gate:**
   - If `stack.Count == 0 || stack.Pop() != c` => return `false`.
4. **Final Scoping Check:**
   - At end of string, return `stack.Count == 0`. (If unclosed openers remain, count > 0).

#### 3.6 Dry Run & Edge-Case Traces
**Happy Path:** `s = "([{}])"`

| Step | Token `c` | Category | Action | Stack State (Top to Bottom) | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **0** | — | — | Pre-allocate capacity `N / 2` | `[ ]` | Length 6 is even |
| **1** | `'('` | Opener | Push expected `')'` | `[ ')' ]` | Valid prefix |
| **2** | `'['` | Opener | Push expected `']'` | `[ ']', ')' ]` | Valid prefix |
| **3** | `'{'` | Opener | Push expected `'}'` | `[ '}', ']', ')' ]` | Valid prefix |
| **4** | `'}'` | Closer | Pop and compare with `'}'` | `[ ']', ')' ]` | Matched `'}' == '}'` |
| **5** | `']'` | Closer | Pop and compare with `']'` | `[ ')' ]` | Matched `']' == ']'` |
| **6** | `')'` | Closer | Pop and compare with `')'` | `[ ]` | Matched `')' == ')'` |
| **End**| — | — | Check `stack.Count == 0` | `[ ]` | **Return `true`** |

**Edge-Case Dry Runs:**
1. **Odd length (`s = "(()"`):** Length is `3` (`3 % 2 != 0`). The parity guard triggers before allocating the stack and immediately returns `false` in `O(1)` time.
2. **Orphan closer (`s = ")"` or `s = "())("`):** For `s = ")"`, the parity guard catches length 1. For `s = "())("`, at index 2 (`')'`), `expectedClosers` is empty (`Count == 0`), so the closing check returns `false` immediately without underflowing.
3. **Unclosed openers (`s = "(("`):** Length 2 passes the parity check. Step 1 pushes `')'`, Step 2 pushes `')'`. The loop ends with `[')', ')']` still on the stack (`Count == 2 != 0`), so `expectedClosers.Count == 0` returns `false`.

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1 (Expected Closers Push):** The optimal production implementation. Eliminates dictionary lookups, reduces branching, and allows pre-sizing the stack capacity to N/2 elements.
- **Approach 2 (Standard Stack with Dictionary Lookup):** Idiomatic and flexible when bracket rules are dynamic or extensible via configuration files.

#### 4.2 Step-by-Step Natural Progression Flow
- **Step 1: Setup & Boundaries:** Guard with `s.Length % 2 != 0`. Initialize `Stack<char>` with `capacity: s.Length / 2`.
- **Step 2: Main Exploration Loop:** Iterate each character in `s`.
- **Step 3: Invariant Maintenance & Condition Gates:** Push expected closers for openers; pop and verify equality for closers.
- **Step 4: Resolution & Return:** Return `stack.Count == 0`.

#### 4.3 Alternative Approaches Analysis
- **Dictionary/Hash Table Mapping:**
  Store pairs in `Dictionary<char, char> { {')', '('}, {']', '['}, {'}', '{'} }`.
  When closer arrives, verify `stack.Pop() == map[c]`.
  *Trade-off:* Adds hash lookup overhead and dictionary heap allocation compared to direct expected closer push.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Metric | Approach 1: Expected Closers Push (Optimal) | Approach 2: Dictionary Matching |
| :--- | :--- | :--- |
| **Time Complexity (Best / Avg / Worst)** | `O(1)` (odd length) / `O(N)` / `O(N)` | `O(1)` / `O(N)` / `O(N)` |
| **Auxiliary Space** | `O(N)` (at most N/2 stack entries) | `O(N)` stack + O(1) dictionary |
| **Output Space** | `O(1)` boolean | `O(1)` boolean |
| **Cache Locality** | High (contiguous stack buffer) | High |
| **In-Place Mutability** | Non-destructive read-only | Non-destructive read-only |
| **Streaming Suitability** | High (validates characters online) | High |

---

### 5. Production C# Implementations

```csharp
// Problem #36: Valid Parentheses
// Pattern: LIFO Stack — push the expected closer for each opener for O(1) equality checks.
```

#### Implementation 1: Expected Closers Push (Optimal `O(N)` Time, `O(N)` Space)
```csharp
public class Solution
{
    public bool IsValid(string s)
    {
        // Boundary Defense: Odd-length strings can never form balanced pairs
        if (string.IsNullOrEmpty(s) || s.Length % 2 != 0)
        {
            return false;
        }

        // Pre-allocate stack capacity to avoid dynamic array resizing overhead
        var expectedClosers = new Stack<char>(capacity: s.Length / 2);

        foreach (char c in s)
        {
            // Gate 1: When an opener arrives, push the expected closer onto the stack
            if (c == '(')
            {
                expectedClosers.Push(')');
            }
            else if (c == '{')
            {
                expectedClosers.Push('}');
            }
            else if (c == '[')
            {
                expectedClosers.Push(']');
            }
            else
            {
                // Gate 2: Closing bracket arrived.
                // If stack is empty (orphan closer) or top does not match, sequence is invalid
                if (expectedClosers.Count == 0 || expectedClosers.Pop() != c)
                {
                    return false;
                }
            }
        }

        // Final Invariant: All opened scopes must be fully closed
        return expectedClosers.Count == 0;
    }
}
```

#### Implementation 2: Dictionary Matching Approach
```csharp
public class SolutionDictionary
{
    private static readonly Dictionary<char, char> BracketPairs = new()
    {
        { ')', '(' },
        { '}', '{' },
        { ']', '[' }
    };

    public bool IsValid(string s)
    {
        if (string.IsNullOrEmpty(s) || s.Length % 2 != 0) return false;

        var stack = new Stack<char>();

        foreach (char c in s)
        {
            if (BracketPairs.TryGetValue(c, out char matchingOpen))
            {
                // Closer encountered: verify matching open bracket on stack
                if (stack.Count == 0 || stack.Pop() != matchingOpen)
                {
                    return false;
                }
            }
            else
            {
                // Opener encountered: push directly
                stack.Push(c);
            }
        }

        return stack.Count == 0;
    }
}
```

---

### 6. Production Python Implementation (Python 3.11+)

```python
class Solution:
    def isValid(self, s: str) -> bool:
        # Boundary Defense: odd-length strings can never form balanced pairs
        if not s or len(s) % 2 != 0:
            return False

        expected_closers: list[str] = []
        opener_to_closer = {"(": ")", "{": "}", "[": "]"}

        for ch in s:
            if ch in opener_to_closer:
                # Push the exact closing bracket we expect to see later
                expected_closers.append(opener_to_closer[ch])
            else:
                # Closer arrived: stack must be non-empty and top must match
                if not expected_closers or expected_closers.pop() != ch:
                    return False

        # All opened scopes must be closed by the end of the string
        return len(expected_closers) == 0
```

---

## 37. Min Stack (LeetCode #155)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#stack` `#auxiliary-stack` `#constant-time-min` |
| **LeetCode Link** | [Min Stack](https://leetcode.com/problems/min-stack/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Design a stack that supports `push`, `pop`, `top`, and retrieving the minimum element in constant time `O(1)`.
  - `MinStack()` initializes the stack object.
  - `void Push(int val)` pushes the element `val` onto the stack.
  - `void Pop()` removes the element on the top of the stack.
  - `int Top()` gets the top element of the stack.
  - `int GetMin()` retrieves the minimum element in the stack.
- **Strict Requirement:** You must implement a solution with `O(1)` time complexity for each function.
- **Key Constraints:**
  - `-2^31 <= val <= 2^31 - 1`
  - Methods `pop`, `top` and `getMin` operations will always be called on non-empty stacks.
  - At most 3 x 10^4 calls will be made to `push`, `pop`, `top`, and `getMin`.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Track the historical prefix minimum alongside each stack frame so that popping naturally restores the previous minimum in O(1) time.
- **Sample 1:**
  - `MinStack minStack = new MinStack();`
  - `minStack.Push(-2);`
  - `minStack.Push(0);`
  - `minStack.Push(-3);`
  - `minStack.GetMin(); // return -3`
  - `minStack.Pop();`
  - `minStack.Top();    // return 0`
  - `minStack.GetMin(); // return -2`

### 3. Intuition & Step-by-Step Mental Model

#### 3.1 The Intuition & Physical Analogy
Imagine hiking along a mountain trail and keeping a pocket diary. At every step you take, you write down two numbers on a new line: your current elevation, and the lowest elevation you have seen anywhere on the trail *so far*. If you take a step backward (`Pop`), you simply tear off the last line of your diary. You don't need to re-read the whole trail to figure out the new lowest point—it is sitting right there on the previous line!

#### 3.2 The Brute-Force Baseline & Where It Slows Down
A regular stack only stores the pushed values. To support `GetMin()`, you would have to scan through all `N` items in the stack every time `GetMin()` is called, taking `O(N)` time per call. Across `3 * 10^4` operations, that could degrade to `O(Q * N)` (~`9 * 10^8` operations), timing out. Using a min-heap or sorted set instead would slow `Push` and `Pop` down to `O(log N)`, violating the strict `O(1)` requirement for all four methods.

#### 3.3 The Key Insight: Remembering the Lowest Point at Every Step
Because a stack only ever removes items in the exact reverse order they were added, the minimum of everything *below* a given element never changes while that element is on the stack.

So instead of storing just `val`, each stack frame stores a pair: `(Value: val, Min: runningMin)`.
- When the stack is empty, `runningMin` is simply `val`.
- Otherwise, `runningMin` is `min(val, previousTop.Min)`.

When you `Pop()` the top frame, the frame directly underneath already holds the exact minimum of the remaining stack, so `GetMin()` stays `O(1)` forever.

> [!TIP]
> **What to Say Out Loud (Interview Talk Track):**
> "A standard stack gives me `O(1)` `Push`, `Pop`, and `Top`, but `GetMin` would take `O(N)` to scan. A heap would make `Push` and `Pop` `O(log N)`. The key observation is that a stack only changes at the top—the minimum of the prefix below any item never changes until we pop back down to it. So if each stack entry stores a `(value, currentMin)` tuple, pushing computes `min(val, stack.Peek().Min)` in `O(1)`, popping naturally restores the previous minimum in `O(1)`, and `GetMin` just peeks at the tuple's `Min` field in `O(1)`."

> [!NOTE]
> **How to Spot This Pattern in Unseen Problems:**
> Whenever a problem asks for **`O(1)` aggregate queries** (min, max, sum) on a LIFO structure (`Stack` or even a `Queue` simulated with two stacks, like Sliding Window Max/Min), **augment each stack frame** with the running aggregate up to that depth.

#### 3.4 How the Stack Moves (Step-by-Step Mechanics)
Let's trace `Push(-2)`, `Push(0)`, `Push(-3)`, `Pop()` using our `(Value, Min)` pairs:
1. `Push(-2)`: Stack is empty, so push `(-2, -2)`. Current min is `-2`.
2. `Push(0)`: Compare `0` with top min `-2`. `min(0, -2) = -2`, so push `(0, -2)`. Stack bottom-to-top is `[(-2, -2), (0, -2)]`.
3. `Push(-3)`: Compare `-3` with top min `-2`. `min(-3, -2) = -3`, so push `(-3, -3)`. Stack bottom-to-top is `[(-2, -2), (0, -2), (-3, -3)]`.
4. `Pop()`: Remove `(-3, -3)`. The new top is `(0, -2)`, so `GetMin()` immediately reads `-2` in `O(1)` without scanning anything.

#### 3.5 Decision Flow & Transition Rules

```mermaid
flowchart TD
    OP["🔍 Operation called"] -->|"Push(val)"| EMP{"❓ Is stack empty?"}
    EMP -->|"✅ Yes"| P1["📥 Push (val, val)"]
    EMP -->|"❌ No"| P2["📥 Push (val, min(val, top.Min))"]
    OP -->|"Pop()"| POP["📤 Remove top frame"]
    OP -->|"Top()"| TOP["🎯 Return top.Value"]
    OP -->|"GetMin()"| MIN["📉 Return top.Min"]

    style OP fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style EMP fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style P1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style P2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style POP fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style TOP fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style MIN fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
```

- **`Push(val)`:**
  - If `Count == 0`: `Push((val, val))`
  - Else: `int currentMin = Math.Min(val, Peek().Min); Push((val, currentMin))`
- **`Pop()`:** `stack.Pop()`
- **`Top()`:** `return stack.Peek().Value`
- **`GetMin()`:** `return stack.Peek().Min`

#### 3.6 Dry Run & Edge-Case Traces
**Happy Path:** `Push(-2)`, `Push(0)`, `Push(-3)`, `GetMin()`, `Pop()`, `Top()`, `GetMin()`

| Operation | Input `val` | Stack State `(Value, Min)` [Bottom to Top] | Returned Value | Running Min Check |
| :--- | :--- | :--- | :--- | :--- |
| `Push(-2)` | `-2` | `[(-2, -2)]` | — | `Min = -2` |
| `Push(0)` | `0` | `[(-2, -2), (0, -2)]` | — | `Min = min(0, -2) = -2` |
| `Push(-3)` | `-3` | `[(-2, -2), (0, -2), (-3, -3)]` | — | `Min = min(-3, -2) = -3` |
| `GetMin()` | — | `[(-2, -2), (0, -2), (-3, -3)]` | `-3` | `Peek().Min == -3` |
| `Pop()` | — | `[(-2, -2), (0, -2)]` | — | Restores `Min = -2` |
| `Top()` | — | `[(-2, -2), (0, -2)]` | `0` | `Peek().Value == 0` |
| `GetMin()` | — | `[(-2, -2), (0, -2)]` | `-2` | `Peek().Min == -2` |

**Edge-Case Dry Runs:**
1. **Duplicate minimums (`Push(2)`, `Push(2)`, `Pop()`, `GetMin()`):**
   - `Push(2)` -> `[(2, 2)]`; `Push(2)` -> `[(2, 2), (2, 2)]`.
   - `Pop()` removes the top `(2, 2)`, leaving `[(2, 2)]`. `GetMin()` still returns `2` (no off-by-one bug where popping one copy erases the minimum).
2. **Negative values / `int.MinValue` (`Push(int.MinValue)`, `Push(5)`, `GetMin()`):**
   - `Push(int.MinValue)` -> `[(-2147483648, -2147483648)]`.
   - `Push(5)` -> `[(-2147483648, -2147483648), (5, -2147483648)]`.
   - `GetMin()` returns `-2147483648` cleanly with zero arithmetic overflow (unlike difference-encoding tricks).
3. **Popping the only minimum (`Push(5)`, `Push(1)`, `Pop()`, `GetMin()`):**
   - `Push(5)` -> `[(5, 5)]`; `Push(1)` -> `[(5, 5), (1, 1)]`.
   - `Pop()` removes `(1, 1)`, exposing `(5, 5)`. `GetMin()` immediately returns `5`.

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1 (Value-Min ValueTuple Stack):** Stores `(int Value, int Min)` in a single unified stack. Excellent cache locality, no secondary collection synchronization bugs, zero pointer dereferences.
- **Approach 2 (Two Synchronized Stacks):** Uses `Stack<int> _values` and `Stack<int> _mins`. Can be optimized to store duplicate minimums conditionally, saving space when minimums change infrequently.

#### 4.2 Step-by-Step Natural Progression Flow
- **Step 1: Setup & Boundaries:** Allocate underlying `Stack<(int Value, int Min)>`.
- **Step 2: Push Gate:** Compute running minimum against current stack top and push the tuple.
- **Step 3: Pop & Peek:** Expose standard LIFO operations with constant time lookups.

#### 4.3 Alternative Approaches Analysis
- **Difference Encoding (O(1) space without tuples):**
  Store `diff = val - min` on stack and update `min`.
  *Drawback:* Requires 64-bit integer casting to prevent 32-bit arithmetic overflow on `val = int.MinValue`. Adds arithmetic instruction overhead on every call.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Metric | Approach 1: ValueTuple Stack (Optimal) | Approach 2: Two Stacks |
| :--- | :--- | :--- |
| **Time Complexity (Push / Pop / Top / GetMin)** | `O(1)` / `O(1)` / `O(1)` / `O(1)` | `O(1)` / `O(1)` / `O(1)` / `O(1)` |
| **Auxiliary Space** | `O(N)` (8 bytes per node for tuple) | `O(N)` (split across two stacks) |
| **Memory Overhead** | Contiguous struct array buffer | Two separate heap stack buffers |
| **Cache Locality** | Maximum (value and min stored adjacently) | Moderate (two separate memory buffers) |
| **Thread Safety** | Requires external lock | Requires synchronized dual locks |

---

### 5. Production C# Implementations

```csharp
// Problem #37: Min Stack
// Pattern: Augmented Stack — each frame stores (Value, RunningMin) for O(1) GetMin().
```

#### Implementation 1: ValueTuple Stack (Optimal Contiguous Memory)
```csharp
public class MinStack
{
    // Single stack storing value paired with the historical minimum at that depth
    private readonly Stack<(int Value, int Min)> _stack;

    public MinStack()
    {
        _stack = new Stack<(int Value, int Min)>();
    }

    public void Push(int val)
    {
        // Gate 1: If stack is empty, val is the base minimum
        if (_stack.Count == 0)
        {
            _stack.Push((val, val));
        }
        else
        {
            // Gate 2: Compute running minimum between new val and previous prefix min
            int currentMin = Math.Min(val, _stack.Peek().Min);
            _stack.Push((val, currentMin));
        }
    }

    // Invariant: Popping automatically discards the local minimum and restores previous prefix min
    public void Pop()
    {
        _stack.Pop();
    }

    public int Top()
    {
        return _stack.Peek().Value;
    }

    public int GetMin()
    {
        return _stack.Peek().Min;
    }
}
```

#### Implementation 2: Two Stacks (Values and Sparse Minimums)
```csharp
public class MinStackTwoStacks
{
    private readonly Stack<int> _values = new();
    private readonly Stack<int> _mins = new();

    public void Push(int val)
    {
        _values.Push(val);

        // Push to min stack if val is less than or equal to current minimum
        if (_mins.Count == 0 || val <= _mins.Peek())
        {
            _mins.Push(val);
        }
    }

    public void Pop()
    {
        int popped = _values.Pop();
        // If the removed element is the current minimum, pop from min stack as well
        if (popped == _mins.Peek())
        {
            _mins.Pop();
        }
    }

    public int Top() => _values.Peek();
    public int GetMin() => _mins.Peek();
}
```

---

### 6. Production Python Implementation (Python 3.11+)

```python
class MinStack:
    def __init__(self) -> None:
        # Each frame stores (value, running_min_up_to_this_depth)
        self._stack: list[tuple[int, int]] = []

    def push(self, val: int) -> None:
        if not self._stack:
            self._stack.append((val, val))
        else:
            current_min = min(val, self._stack[-1][1])
            self._stack.append((val, current_min))

    def pop(self) -> None:
        # Removing the top frame automatically restores the previous prefix minimum
        self._stack.pop()

    def top(self) -> int:
        return self._stack[-1][0]

    def getMin(self) -> int:
        return self._stack[-1][1]
```

---

## 38. Evaluate Reverse Polish Notation (LeetCode #150)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | 🔥 High |
| **Pattern Tags** | `#stack` `#postfix-evaluation` `#expression-parsing` |
| **LeetCode Link** | [Evaluate Reverse Polish Notation](https://leetcode.com/problems/evaluate-reverse-polish-notation/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** You are given an array of strings `tokens` that represents an arithmetic expression in Reverse Polish Notation (RPN). Evaluate the expression. Return an integer that represents the value of the expression.
- **Arithmetic Rules:**
  - Valid operators are `'+'`, `'-'`, `'*'`, and `'/'`.
  - Each operand may be an integer or another expression.
  - Division between two integers always truncates toward zero.
  - No division by zero exists in the test cases.
- **Key Constraints:**
  - `1 <= tokens.Length <= 10^4`
  - `tokens[i]` is either an operator or an integer in range `[-200, 200]`.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Evaluate a postfix expression using an operand evaluation stack where binary operators consume the two most recently resolved values.
- **Sample 1:**
  - **Input:** `tokens = ["2","1","+","3","*"]`
  - **Output:** `9` (Explanation: `((2 + 1) * 3) = 9`)
- **Sample 2:**
  - **Input:** `tokens = ["4","13","5","/","+"]`
  - **Output:** `6` (Explanation: `(4 + (13 / 5)) = 6`)
- **Sample 3:**
  - **Input:** `tokens = ["10","6","9","3","+","-11","*","/","*","17","+","5","+"]`
  - **Output:** `22`

### 3. Intuition & Step-by-Step Mental Model

#### 3.1 The Intuition & Physical Analogy
Picture a classic Hewlett-Packard RPN calculator or the execution engine inside .NET's CLR or the JVM. Numbers sit on a tray (the stack) as they arrive. Whenever an operator (`+`, `-`, `*`, `/`) shows up, it grabs the top two numbers off the tray, combines them, and puts the result right back on top. Postfix notation is actually *easier* for a computer than normal math because there are no parentheses and no operator-precedence rules to juggle—the token order already tells you what happens first.

#### 3.2 The Brute-Force Baseline & Where It Slows Down
If you tried to convert Reverse Polish Notation back into standard infix math (like `"((2 + 1) * 3)"`), build an expression tree, and then recursively evaluate it, you would allocate `O(N)` tree nodes and add recursion overhead. Even worse, scanning the array repeatedly to collapse `["num1", "num2", "op"]` triples in place would require shifting elements on every collapse, taking `O(N^2)` time. RPN is specifically designed to be evaluated in a single left-to-right `O(N)` pass with a stack.

#### 3.3 The Key Insight: Order Matters for Subtraction and Division
Addition and multiplication don't care about order (`a + b == b + a`), so popping two numbers in either order works fine. **Subtraction and division DO care:** `13 - 5` is `8`, while `5 - 13` is `-8`.

In `["13", "5", "-"]`, `13` was pushed first, and `5` was pushed second (so `5` sits on top). When you pop from the stack:
1. The **first** number popped is the **right-hand** operand (`right = 5`).
2. The **second** number popped is the **left-hand** operand (`left = 13`).
3. You compute `left - right` (or `left / right`), then push the result back.

Mixing up `left` and `right` is the #1 bug in this problem. Also, in Python, remember that `//` floors toward negative infinity (`13 // -5 == -3`), whereas the problem requires **truncation toward zero** (`int(13 / -5) == -2`).

> [!TIP]
> **What to Say Out Loud (Interview Talk Track):**
> "Because RPN puts operators right after their operands, I don't need parentheses or precedence rules—I can evaluate it in one `O(N)` pass using a stack. Numbers get pushed onto the stack; operators pop the top two values, apply the operation, and push the result back. The two gotchas I'll guard against are operand order—the first pop is the *right* operand and the second pop is the *left* operand for `-` and `/`—and truncating division toward zero."

> [!NOTE]
> **How to Spot This Pattern in Unseen Problems:**
> Reach for an evaluation stack whenever a problem involves **postfix/prefix expressions, nested calculator expressions, or string decoding** (like `3[a2[c]]`) where inner sub-results are combined by an operator or multiplier.

#### 3.4 How the Stack Moves (Step-by-Step Mechanics)
Trace what happens when `"-"` arrives on a stack holding `[13, 5]` (with `5` on top):
1. **Pop `right`:** `right = stack.Pop()` -> `5`.
2. **Pop `left`:** `left = stack.Pop()` -> `13`.
3. **Compute & Push:** `result = left - right = 13 - 5 = 8`. Push `8` back onto the stack, leaving `[8]`.

#### 3.5 Decision Flow & Transition Rules

```mermaid
flowchart TD
    T["🔍 Read next token"] --> OP{"❓ Is token an operator<br/>(+ - * /)?"}
    OP -->|"❌ No (Number)"| PUSH["📥 Parse int & push onto stack"]
    OP -->|"✅ Yes"| POP["📤 Pop right, then pop left"]
    POP --> CALC["⚙️ Compute left op right<br/>(truncate / toward 0)"]
    CALC --> RES["📥 Push result back onto stack"]

    style T fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style OP fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style PUSH fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style POP fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style CALC fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style RES fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

For each `token` in `tokens`:
1. **Operator Check (`+`, `-`, `*`, `/`):**
   - Pop `right` operand, then pop `left` operand.
   - Compute `left <op> right` and push result back onto `stack`.
2. **Number Check:**
   - Parse integer via `int.Parse(token)` and push onto `stack`.
3. **Termination:**
   - Valid RPN guarantees one final integer remains on the stack. Return `stack.Pop()`.

#### 3.6 Dry Run & Edge-Case Traces
**Happy Path:** `tokens = ["4", "13", "5", "/", "+"]`

| Step | Token | Type | Operands Popped | Calculation | Stack Contents (Bottom to Top) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | `"4"` | Number | — | — | `[ 4 ]` |
| **2** | `"13"` | Number | — | — | `[ 4, 13 ]` |
| **3** | `"5"` | Number | — | — | `[ 4, 13, 5 ]` |
| **4** | `"/"` | Operator | `right = 5, left = 13` | `13 / 5 = 2` | `[ 4, 2 ]` |
| **5** | `"+"` | Operator | `right = 2, left = 4` | `4 + 2 = 6` | `[ 6 ]` |
| **End**| — | — | Pop final result | — | **Return `6`** |

**Edge-Case Dry Runs:**
1. **Negative division truncation toward zero (`tokens = ["13", "-5", "/"]`):**
   - Step 1 pushes `13`; Step 2 pushes `-5`; Step 3 pops `right = -5`, `left = 13`.
   - `13 / -5` in C# (and `int(13 / -5)` in Python) gives `-2`, truncating toward zero instead of flooring to `-3`. Stack ends with `[-2]`, returns `-2`.
2. **Non-commutative subtraction (`tokens = ["4", "13", "-"]`):**
   - Pops `right = 13`, `left = 4`. Computes `4 - 13 = -9` (not `13 - 4 = 9`). Returns `-9`.
3. **Single-number expression (`tokens = ["42"]`):**
   - Pushes `42`, loop ends, `stack.Pop()` returns `42`.

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1 (Stack with Pattern Matching):** Clear, highly readable, idiomatic C# with modern `switch` expression.
- **Approach 2 (Fixed Array Pointer Stack):** Simulates a stack using a raw `int[]` array and an integer index pointer `top`. Eliminates all heap allocations and BCL collection overhead. Ideal for high-throughput execution engines.

#### 4.2 Step-by-Step Natural Progression Flow
- **Step 1: Setup & Boundaries:** Instantiate stack (or pre-allocate array of size `tokens.Length`).
- **Step 2: Token Iteration:** Process each token sequentially.
- **Step 3: Operand vs Operator Branching:** Evaluate binary operations respecting operand order.
- **Step 4: Return:** Return single remaining element.

#### 4.3 Alternative Approaches Analysis
- **Simulated Array Stack:** Since each binary operation consumes two elements and produces one, the stack depth never exceeds `tokens.Length`. A raw array `int[tokens.Length]` with pointer `int top = 0` provides maximum possible execution speed.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Metric | Approach 1: BCL Stack with Pattern Matching | Approach 2: Array Buffer Simulated Stack |
| :--- | :--- | :--- |
| **Time Complexity (Best / Avg / Worst)** | `O(N)` / `O(N)` / `O(N)` | `O(N)` / `O(N)` / `O(N)` |
| **Auxiliary Space** | `O(N)` | `O(N)` pre-allocated array |
| **GC Pressure** | Minimal (struct pushes) | Zero (single stackalloc / array allocation) |
| **Cache Locality** | High | Maximum contiguous CPU cache locality |
| **Defensive Boundaries** | Checked BCL stack operations | Direct array index bounds |

---

### 5. Production C# Implementations

```csharp
// Problem #38: Evaluate Reverse Polish Notation
// Pattern: Evaluation Stack — first popped is right operand, second popped is left operand.
```

#### Implementation 1: BCL Stack with Switch Expression (Optimal `O(N)`)
```csharp
public class Solution
{
    public int EvalRPN(string[] tokens)
    {
        // Boundary Defense: Guaranteed valid expression has at least 1 token
        if (tokens == null || tokens.Length == 0)
        {
            return 0;
        }

        var stack = new Stack<int>(capacity: tokens.Length);

        foreach (string token in tokens)
        {
            // Gate 1: Check if the token is a binary operator
            if (token is "+" or "-" or "*" or "/")
            {
                // First popped is the right operand; second popped is the left operand.
                int right = stack.Pop();
                int left = stack.Pop();

                // Compute binary operation (division natively truncates toward zero in C#)
                int result = token switch
                {
                    "+" => left + right,
                    "-" => left - right,
                    "*" => left * right,
                    "/" => left / right,
                    _ => throw new InvalidOperationException($"Unsupported operator: {token}")
                };

                // Push evaluated sub-expression back onto evaluation stack
                stack.Push(result);
            }
            else
            {
                // Gate 2: Token is an integer operand
                stack.Push(int.Parse(token));
            }
        }

        // Final result is the single remaining value on the stack
        return stack.Pop();
    }
}
```

#### Implementation 2: Array Buffer Simulated Stack (Zero Heap Allocations)
```csharp
public class SolutionArrayStack
{
    public int EvalRPN(string[] tokens)
    {
        // Array acts as a raw LIFO stack; top tracks active index
        int[] stack = new int[tokens.Length];
        int top = 0;

        foreach (string token in tokens)
        {
            if (token is "+" or "-" or "*" or "/")
            {
                int right = stack[--top];
                int left = stack[--top];

                stack[top++] = token switch
                {
                    "+" => left + right,
                    "-" => left - right,
                    "*" => left * right,
                    "/" => left / right,
                    _ => 0
                };
            }
            else
            {
                stack[top++] = int.Parse(token);
            }
        }

        return stack[0];
    }
}
```

---

### 6. Production Python Implementation (Python 3.11+)

```python
class Solution:
    def evalRPN(self, tokens: list[str]) -> int:
        if not tokens:
            return 0

        stack: list[int] = []
        operators = {"+", "-", "*", "/"}

        for token in tokens:
            if token in operators:
                # First popped is the right operand; second popped is the left operand.
                right = stack.pop()
                left = stack.pop()

                if token == "+":
                    stack.append(left + right)
                elif token == "-":
                    stack.append(left - right)
                elif token == "*":
                    stack.append(left * right)
                else:
                    # Python's // floors toward -infinity; int(a / b) truncates toward zero
                    stack.append(int(left / right))
            else:
                stack.append(int(token))

        return stack.pop()
```

---

## 39. Daily Temperatures (LeetCode #739)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#monotonic-stack` `#next-greater-element` `#index-tracking` |
| **LeetCode Link** | [Daily Temperatures](https://leetcode.com/problems/daily-temperatures/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given an array of integers `temperatures` represents the daily temperatures, return an array `answer` such that `answer[i]` is the number of days you have to wait after the i-th day to get a warmer temperature. If there is no future day for which this is possible, keep `answer[i] == 0` instead.
- **Key Constraints:**
  - `1 <= temperatures.Length <= 10^5`
  - `30 <= temperatures[i] <= 100`

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Find the Next Greater Element (NGE) for every array position in amortized O(N) time using a monotonic decreasing stack of unresolved indices.
- **Sample 1:**
  - **Input:** `temperatures = [73, 74, 75, 71, 69, 72, 76, 73]`
  - **Output:** `[1, 1, 4, 2, 1, 1, 0, 0]`
- **Sample 2:**
  - **Input:** `temperatures = [30, 40, 50, 60]`
  - **Output:** `[1, 1, 1, 0]`
- **Sample 3:**
  - **Input:** `temperatures = [30, 60, 90]`
  - **Output:** `[1, 1, 0]`

### 3. Intuition & Step-by-Step Mental Model

#### 3.1 The Intuition & Physical Analogy
Imagine days sitting in a "waiting room" because they haven't seen a warmer day yet. Whenever a new day arrives, you look at the person sitting at the front of the waiting room (the top of the stack). If today is warmer than them, they finally got their answer—you record how many days they waited (`i - prevIndex`) and send them home! You keep checking the next person in the waiting room until someone is at least as warm as today, and then today takes a seat at the front of the waiting room to wait for an even warmer future day.

#### 3.2 The Brute-Force Baseline & Where It Slows Down
The brute-force solution uses two nested loops: for each day `i`, scan forward `j = i + 1, i + 2, ...` until you find `temperatures[j] > temperatures[i]`. If temperatures are strictly decreasing (like `[100, 99, 98, ..., 30]`), every single day scans all the way to the end of the array: `(N - 1) + (N - 2) + ... + 1`, which is `N * (N - 1) / 2`, or `O(N^2)`. For `N = 10^5`, that's ~`5 * 10^9` comparisons, which will time out.

#### 3.3 The Key Insight: Keeping a Decreasing "Waiting Room" Stack
Store the **indices** of days that are still waiting for a warmer temperature. Because we pop any colder day as soon as a warmer day arrives, the temperatures of the indices sitting in the stack are always **decreasing (or equal) from bottom to top**.

Why is this `O(N)` even though there's a `while` loop inside the `for` loop?
- Each day's index is pushed onto the stack **exactly once**.
- Each day's index is popped from the stack **at most once**.
- Therefore, the inner `while` loop can run at most `N` times *total* across the entire algorithm (`<= 2N` stack operations = `O(N)`).

> [!TIP]
> **What to Say Out Loud (Interview Talk Track):**
> "The brute-force approach checks every future day for each index, which is `O(N^2)` when temperatures only go down. Instead of scanning forward for each day, I'll flip the perspective: keep a monotonic decreasing stack of *indices* that are still waiting for a warmer day. When a warmer day `i` arrives, it immediately resolves every colder day at the top of the stack in `i - prevIndex` days. Since every index is pushed once and popped at most once, the total runtime is `O(N)`."

> [!NOTE]
> **How to Spot This Pattern in Unseen Problems:**
> Whenever a problem asks for the **"Next Greater Element"** (or next warmer, taller, larger item to the right/left), think **Monotonic Decreasing Stack** storing **indices** (not values, so you can compute distances!).

#### 3.4 How the Stack Moves (Step-by-Step Mechanics)
Suppose the stack currently holds `[2(75), 3(71), 4(69)]` (bottom to top, shown as `index(temp)`), and **Day 5** arrives with temperature `72`:
1. Compare `72` with top `4(69)`: `72 > 69`, so pop `4` and record `answer[4] = 5 - 4 = 1`.
2. Compare `72` with new top `3(71)`: `72 > 71`, so pop `3` and record `answer[3] = 5 - 3 = 2`.
3. Compare `72` with new top `2(75)`: `72 <= 75`, so stop popping!
4. Push `5(72)` onto the stack, leaving `[2(75), 5(72)]`. Notice the temperatures `75, 72` are still decreasing from bottom to top.

#### 3.5 Decision Flow & Transition Rules
```mermaid
flowchart TD
    D["🔍 Day i arrives with T["i"]"] --> W{"❓ Stack non-empty AND<br/>T["i"] &gt; T["stack.Peek()"]?"}
    W -->|"✅ Yes (Warmer!)"| POP["📤 Pop prev; answer["prev"] = i - prev"]
    POP --> W
    W -->|"❌ No"| PUSH["📥 Push i into waiting room"]

    style D fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style W fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style POP fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style PUSH fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
```

At each day i:
1. **Eviction / Resolution Gate:**
   - While `stack.Count > 0 && temperatures[i] > temperatures[stack.Peek()]`:
     - `int prev = stack.Pop()`
     - `answer[prev] = i - prev`
2. **Registration Gate:**
   - `stack.Push(i)`
3. **Termination:**
   - Any indices remaining in the stack have no future warmer day; their `answer` values remain 0.

#### 3.6 Dry Run & Edge-Case Traces
**Happy Path:** `temperatures = [73, 74, 75, 71, 69, 72, 76, 73]`

| Day `i` | Temp `T[i]` | Stack Before | Action / Popped Indices | Resolved `answer` Entry | Stack After |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **0** | 73 | `[]` | Push 0 | — | `[0(73)]` |
| **1** | 74 | `[0(73)]` | `74 > 73` -> Pop 0 | `answer[0] = 1 - 0 = 1` | `[1(74)]` |
| **2** | 75 | `[1(74)]` | `75 > 74` -> Pop 1 | `answer[1] = 2 - 1 = 1` | `[2(75)]` |
| **3** | 71 | `[2(75)]` | `71 <= 75` -> Push 3 | — | `[2(75), 3(71)]` |
| **4** | 69 | `[2, 3]` | `69 <= 71` -> Push 4 | — | `[2(75), 3(71), 4(69)]` |
| **5** | 72 | `[2, 3, 4]` | `72 > 69` -> Pop 4; `72 > 71` -> Pop 3 | `answer[4] = 1, answer[3] = 2` | `[2(75), 5(72)]` |
| **6** | 76 | `[2, 5]` | `76 > 72` -> Pop 5; `76 > 75` -> Pop 2 | `answer[5] = 1, answer[2] = 4` | `[6(76)]` |
| **7** | 73 | `[6(76)]` | `73 <= 76` -> Push 7 | — | `[6(76), 7(73)]` |

Final `answer`: `[1, 1, 4, 2, 1, 1, 0, 0]`

**Edge-Case Dry Runs:**
1. **Strictly decreasing (`[90, 60, 30]`):**
   - Day 0 pushes `0(90)`. Day 1 (`60 <= 90`) pushes `1(60)`. Day 2 (`30 <= 60`) pushes `2(30)`.
   - Nothing is ever popped; all `answer` slots remain at their default `0`, returning `[0, 0, 0]`.
2. **All equal temperatures (`[70, 70, 70]`):**
   - Because we need a *strictly warmer* day (`>`), `70 > 70` is `false`. Each index is pushed without popping the previous one, and `answer` returns `[0, 0, 0]`.
3. **Single day (`[75]`):**
   - Pushes `0`, loop ends, returns `[0]`.

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1 (Left-to-Right Online Processing):** The standard intuitive model. Processes days as an incoming event stream, immediately resolving waiting tasks as soon as the warmer event occurs.
- **Approach 2 (Right-to-Left Monotonic Stack):** Traverses from future to past. When examining day i, already possesses the full future horizon on the stack, resolving day i's answer before pushing it.

#### 4.2 Step-by-Step Natural Progression Flow
- **Step 1: Setup & Boundaries:** Instantiate `int[] answer = new int[n]`. Initialize `Stack<int>`.
- **Step 2: Linear Exploration Loop:** Iterate index i from 0 to n - 1.
- **Step 3: Monotonic Eviction Gate:** While current temperature exceeds stack top, pop and compute span.
- **Step 4: Push & Repeat:** Push i. Return `answer`.

#### 4.3 Alternative Approaches Analysis
- **Right-to-Left Traversal:**
  - Loop i = n - 1 down to 0.
  - Pop all elements where temperatures[stack.Peek()] <= temperatures[i] (since they can never serve as next warmer day for any day to the left of i).
  - `answer[i] = stack.Count == 0 ? 0 : stack.Peek() - i`.
  - Push i.
  - *Trade-off:* Symmetrical O(N) complexity, but requires full offline array access.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Metric | Approach 1: Left-to-Right Online Stack | Approach 2: Right-to-Left Offline Stack |
| :--- | :--- | :--- |
| **Time Complexity (Best / Avg / Worst)** | `O(N)` / `O(N)` / `O(N)` | `O(N)` / `O(N)` / `O(N)` |
| **Auxiliary Space** | `O(N)` (stack holds unresolved indices) | `O(N)` (stack holds candidate horizons) |
| **Output Space** | `O(N)` result array | `O(N)` result array |
| **Amortized Ops per Element** | <= 2 operations per index | <= 2 operations per index |
| **Streaming Suitability** | High (handles continuous data feeds) | Low (requires knowing array end) |

---

### 5. Production C# Implementations

```csharp
// Problem #39: Daily Temperatures
// Pattern: Monotonic Decreasing Stack — each index is pushed once and popped at most once -> O(N).
```

#### Implementation 1: Monotonic Stack (Left-to-Right Online Processing)
```csharp
public class Solution
{
    public int[] DailyTemperatures(int[] temperatures)
    {
        // Boundary Defense: Empty or single-day array has no future warmer days
        if (temperatures == null || temperatures.Length == 0)
        {
            return Array.Empty<int>();
        }

        int n = temperatures.Length;
        int[] answer = new int[n]; // Default initialized to 0
        var monotonicStack = new Stack<int>(); // Stores indices with unresolved temperatures

        for (int i = 0; i < n; i++)
        {
            int currentTemp = temperatures[i];

            // Gate 1: Monotonic Eviction Invariant
            // While current temperature is warmer than the temperature at the stack top,
            // day 'i' is the exact first warmer day for the day at stack.Peek().
            while (monotonicStack.Count > 0 && currentTemp > temperatures[monotonicStack.Peek()])
            {
                int prevDayIndex = monotonicStack.Pop();
                answer[prevDayIndex] = i - prevDayIndex; // Record waiting day span
            }

            // Gate 2: Push current day's index into the waiting room
            monotonicStack.Push(i);
        }

        // Indices remaining in the stack have no warmer future day; answer remains 0
        return answer;
    }
}
```

#### Implementation 2: Right-to-Left Traversal Approach
```csharp
public class SolutionRightToLeft
{
    public int[] DailyTemperatures(int[] temperatures)
    {
        if (temperatures == null || temperatures.Length == 0) return Array.Empty<int>();

        int n = temperatures.Length;
        int[] answer = new int[n];
        var stack = new Stack<int>();

        // Traverse backwards from future to past
        for (int i = n - 1; i >= 0; i--)
        {
            // Evict all future days that are colder or equal (they are shadowed by day i)
            while (stack.Count > 0 && temperatures[stack.Peek()] <= temperatures[i])
            {
                stack.Pop();
            }

            // Invariant: Nearest warmer day is sitting right at the top of the stack
            answer[i] = stack.Count == 0 ? 0 : stack.Peek() - i;

            stack.Push(i);
        }

        return answer;
    }
}
```

---

### 6. Production Python Implementation (Python 3.11+)

```python
class Solution:
    def dailyTemperatures(self, temperatures: list[int]) -> list[int]:
        if not temperatures:
            return []

        n = len(temperatures)
        answer = [0] * n
        # Monotonic decreasing stack storing indices of days waiting for a warmer day
        monotonic_stack: list[int] = []

        for i, current_temp in enumerate(temperatures):
            # Resolve all prior colder days that just found their first warmer day
            while monotonic_stack and current_temp > temperatures[monotonic_stack[-1]]:
                prev_day = monotonic_stack.pop()
                answer[prev_day] = i - prev_day

            monotonic_stack.append(i)

        return answer
```

---

## 40. Largest Rectangle in Histogram (LeetCode #84)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🔴 Hard |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#monotonic-stack` `#previous-next-smaller` `#boundary-expansion` |
| **LeetCode Link** | [Largest Rectangle in Histogram](https://leetcode.com/problems/largest-rectangle-in-histogram/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given an array of integers `heights` representing the histogram's bar height where the width of each bar is `1`, return the area of the largest rectangle in the histogram.
- **Key Constraints:**
  - `1 <= heights.Length <= 10^5`
  - `0 <= heights[i] <= 10^4`

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** For every bar of height H, compute the widest horizontal span [L+1, R-1] it can extend across without encountering a strictly shorter bar. Resolve all boundaries simultaneously in O(N) time using a monotonic increasing stack.
- **Sample 1:**
  - **Input:** `heights = [2, 1, 5, 6, 2, 3]`
  - **Output:** `10` (Explanation: Bars at index 2 and 3 have heights 5 and 6; rectangle of height 5 and width 2 has area 10)
- **Sample 2:**
  - **Input:** `heights = [2, 4]`
  - **Output:** `4`

### 3. Intuition & Step-by-Step Mental Model

#### 3.1 The Intuition & Physical Analogy
Imagine a row of buildings of different heights. If you stand on top of building `i` (with height `H`), you want to stretch a horizontal steel beam as far left and as far right as you can at that height. Your beam stretches freely until it hits a building **strictly shorter** than `H`:
- The **Left Wall** is the nearest shorter bar to your left.
- The **Right Wall** is the nearest shorter bar to your right.

The largest rectangle in the histogram is simply the maximum `height * width` across every bar when each bar stretches as far left and right as its walls allow.

#### 3.2 The Brute-Force Baseline & Where It Slows Down
For each bar `i`, you could run two loops—one walking left and one walking right—until you hit a shorter bar, then compute `heights[i] * width`. When the bars are strictly increasing (`[1, 2, 3, ..., N]`), every bar `i` walks all the way back to index `0`: `1 + 2 + ... + N`, which is `N * (N + 1) / 2` (`O(N^2)`). For `N = 10^5`, that's ~`5 * 10^9` steps, causing a timeout.

#### 3.3 The Key Insight: Finding Both Walls at Once with an Increasing Stack
Keep a stack of bar indices whose heights are **increasing** from bottom to top (`heights[stack[0]] <= heights[stack[1]] <= ...`).

Whenever a shorter bar `i` arrives (`heights[i] < heights[stack.Peek()]`):
1. The bar at the top of the stack (`poppedIdx`) just hit its **Right Wall**: index `i`!
2. What is its **Left Wall**? Since the stack is kept in increasing order, the item sitting *just below* `poppedIdx` on the stack is the nearest shorter bar to its left!
3. So we can compute `poppedIdx`'s exact maximum rectangle width in `O(1)` right then and there:
   `width = (stack.Count == 0) ? i : (i - stack.Peek() - 1)`

**The Virtual Zero-Height Bar Trick:**
At the end of the array, some bars might still be sitting on the stack waiting for a Right Wall. By pretending there is one extra bar of height `0` at index `N` (`i == n`), every remaining bar on the stack is guaranteed to be taller than `0` (or equal to `0`, which contributes `0` area anyway), so the loop automatically flushes and scores the entire stack with zero extra cleanup code!

> [!TIP]
> **What to Say Out Loud (Interview Talk Track):**
> "Every rectangle's height is limited by some bar `H`, and its widest possible span extends left and right until it hits a strictly shorter bar. Scanning left and right for each bar takes `O(N^2)` on ascending inputs. Instead, I can find both walls in one `O(N)` pass using a monotonic *increasing* stack of indices. Whenever a shorter bar `i` arrives, it acts as the right wall for everything taller on the stack: I pop each taller bar, look at the new stack top as its left wall, and compute `height * width`. Appending a virtual `0`-height sentinel at index `N` flushes any remaining bars cleanly."

> [!NOTE]
> **How to Spot This Pattern in Unseen Problems:**
> Whenever a problem asks for the **largest area, submatrix, or range bounded by a minimum** (e.g., Maximal Rectangle in a 2D binary matrix, Sum of Subarray Minimums), think **Monotonic Increasing Stack** to find the nearest smaller elements on both sides in `O(N)`.

#### 3.4 How the Stack Moves (Step-by-Step Mechanics)
Trace `heights = [2, 1, 5, 6, 2, 3]` right when `i = 4` (`height = 2`) arrives. At that moment, the increasing stack holds `[1(H=1), 2(H=5), 3(H=6)]` (bottom to top):
1. **Pop `3(H=6)`:** `2 < 6`, so index `4` is its Right Wall, and the new stack top `2` is its Left Wall. Width = `4 - 2 - 1 = 1`, Area = `6 * 1 = 6`.
2. **Pop `2(H=5)`:** `2 < 5`, so index `4` is its Right Wall, and the new stack top `1` is its Left Wall. Width = `4 - 1 - 1 = 2`, Area = `5 * 2 = 10` (new `maxArea = 10`).
3. **Stop & Push:** `2 < 1` is false, so stop popping and push `4(H=2)`. Stack is now `[1(H=1), 4(H=2)]`.

#### 3.5 Decision Flow & Transition Rules
```mermaid
flowchart TD
    I["🔍 Index i (height = 0 if i == n)"] --> W{"❓ Stack non-empty AND<br/>currH &lt; heights["top"]?"}
    W -->|"✅ Yes (Right Wall!)"| POP["📤 Pop bar; Left Wall = new top<br/>w = empty ? i : i - top - 1"]
    POP --> MAX["🎯 maxArea = max(maxArea, h * w)"]
    MAX --> W
    W -->|"❌ No"| PUSH["📥 Push i onto increasing stack"]

    style I fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style W fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style POP fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style MAX fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style PUSH fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
```

For i = 0 to N:
1. `currentHeight = (i == n) ? 0 : heights[i]`
2. **Eviction / Calculation Gate:**
   - While `stack.Count > 0 && currentHeight < heights[stack.Peek()]`:
     - `int h = heights[stack.Pop()]`
     - `int w = stack.Count == 0 ? i : (i - stack.Peek() - 1)`
     - `maxArea = Math.Max(maxArea, h * w)`
3. **Registration Gate:**
   - `stack.Push(i)`
4. **Return:** `maxArea`

#### 3.6 Dry Run & Edge-Case Traces
**Happy Path:** `heights = [2, 1, 5, 6, 2, 3]` (`N = 6`, with virtual sentinel `0` at `i = 6`)

| `i` | `H[i]` | Stack Action | Popped Bar (`H`) | Left Wall | Width (`w`) | Area (`H * w`) | `maxArea` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **0** | 2 | Push 0 | — | — | — | — | 0 |
| **1** | 1 | `1 < 2` -> Pop 0 | 0 (`H = 2`) | None (empty) | 1 | `2 * 1 = 2` | 2 |
| | | Push 1 | — | — | — | — | 2 |
| **2** | 5 | Push 2 | — | — | — | — | 2 |
| **3** | 6 | Push 3 | — | — | — | — | 2 |
| **4** | 2 | `2 < 6` -> Pop 3 | 3 (`H = 6`) | idx 2 | `4 - 2 - 1 = 1` | `6 * 1 = 6` | 6 |
| | | `2 < 5` -> Pop 2 | 2 (`H = 5`) | idx 1 | `4 - 1 - 1 = 2` | `5 * 2 = 10` | **10** |
| | | Push 4 | — | — | — | — | 10 |
| **5** | 3 | Push 5 | — | — | — | — | 10 |
| **6** | 0 | `0 < 3` -> Pop 5 | 5 (`H = 3`) | idx 4 | `6 - 4 - 1 = 1` | `3 * 1 = 3` | 10 |
| | | `0 < 2` -> Pop 4 | 4 (`H = 2`) | idx 1 | `6 - 1 - 1 = 4` | `2 * 4 = 8` | 10 |
| | | `0 < 1` -> Pop 1 | 1 (`H = 1`) | None (empty) | 6 | `1 * 6 = 6` | 10 |
| | | Push 6 | — | — | — | — | 10 |

**Edge-Case Dry Runs:**
1. **Single bar (`[5]`):** `i = 0` pushes `0`. `i = 1` (sentinel `0`) pops `0` (`stack` is empty, so `width = 1`, `area = 5 * 1 = 5`). Returns `5`.
2. **All-equal heights (`[4, 4, 4]`):** `i = 0, 1, 2` push `0, 1, 2` (since `4 < 4` is `false`). At `i = 3` (sentinel `0`): pops `2` (`w = 3 - 1 - 1 = 1, area = 4`), pops `1` (`w = 3 - 0 - 1 = 2, area = 8`), pops `0` (`stack` empty, `w = 3, area = 12`). Returns `12`.
3. **Strictly ascending (`[1, 2, 3]`):** Pushes `0, 1, 2`. At `i = 3` (sentinel `0`): pops `2` (`3 * 1 = 3`), pops `1` (`2 * 2 = 4`), pops `0` (`1 * 3 = 3`). Returns `4`.
4. **Zero-height bar (`[2, 0, 2]`):** `i = 0` pushes `0`. `i = 1` (`H = 0`) pops `0` (`2 * 1 = 2`) and pushes `1`. `i = 2` pushes `2`. `i = 3` (sentinel `0`) pops `2` (`2 * 1 = 2`), stops at `1` (`0 < 0` is `false`). Returns `2`.

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1 (Single-Pass Monotonic Stack with Sentinel 0):** The definitive optimal algorithm. 25 lines of code, strictly O(N) single pass, resolves both boundaries concurrently with zero code duplication.
- **Approach 2 (Precomputed Left and Right Smaller Arrays):** Uses two independent passes to populate `leftSmaller[]` and `rightSmaller[]` arrays. Helpful for pedagogical clarity, but uses 3 x O(N) passes and 3 x O(N) auxiliary memory.

#### 4.2 Step-by-Step Natural Progression Flow
- **Step 1: Setup & Boundaries:** Check if array is null or empty. Initialize `stack` and `maxArea = 0`.
- **Step 2: Traverse with Virtual Sentinel:** Loop i from 0 to N. If i == N, set height to 0.
- **Step 3: Invariant Maintenance & Area Resolution:** While stack top is taller than current bar, pop it, determine width from new top to i, compute area, update `maxArea`.
- **Step 4: Push & Return:** Push i. When loop terminates, return `maxArea`.

#### 4.3 Alternative Approaches Analysis
- **Divide and Conquer (Segment Tree):**
  Find the index of the minimum bar in the current range [L, R], compute `height[min] * (R - L + 1)`, and recurse on left and right subranges.
  *Complexity:* O(N log N) average, but degrades to O(N^2) in skewed histograms unless an expensive Range Minimum Query (RMQ) Segment Tree is constructed (O(N) build, O(log N) query).

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Metric | Approach 1: Single-Pass Sentinel Stack | Approach 2: Explicit Boundary Arrays |
| :--- | :--- | :--- |
| **Time Complexity (Best / Avg / Worst)** | `O(N)` / `O(N)` / `O(N)` | `O(N)` / `O(N)` / `O(N)` |
| **Auxiliary Space** | `O(N)` (stack only) | `3 * O(N)` (stack + 2 boundary arrays) |
| **Output Space** | `O(1)` integer | `O(1)` integer |
| **Pass Count** | Exactly 1 pass | 3 passes |
| **Code Footprint** | Extremely compact | Verbose (three separate loops) |

---

### 5. Production C# Implementations

```csharp
// Problem #40: Largest Rectangle in Histogram
// Pattern: Monotonic Increasing Stack + Virtual 0-Height Sentinel at index N -> single-pass O(N).
```

#### Implementation 1: Monotonic Stack with Virtual Sentinel (Optimal Single-Pass `O(N)`)
```csharp
public class Solution
{
    public int LargestRectangleArea(int[] heights)
    {
        // Boundary Defense: Empty histogram has area 0
        if (heights == null || heights.Length == 0)
        {
            return 0;
        }

        int n = heights.Length;
        var stack = new Stack<int>(); // Stores bar indices in strictly increasing height order
        int maxArea = 0;

        // Iterate up to n; index n acts as a virtual sentinel bar of height 0
        for (int i = 0; i <= n; i++)
        {
            // Gate 1: When i reaches n, virtual height 0 forces eviction of all remaining bars
            int currentHeight = (i == n) ? 0 : heights[i];

            // Gate 2: Monotonic Increasing Invariant Maintenance
            // If current bar is shorter than the bar at stack top, the bar at stack top
            // cannot expand rightwards past index 'i'. Index 'i' is its Right Limiting Wall!
            while (stack.Count > 0 && currentHeight < heights[stack.Peek()])
            {
                int poppedIndex = stack.Pop();
                int height = heights[poppedIndex];

                // Gate 3: Dual-Boundary Width Calculation
                // - Right Limiting Wall is current index 'i'.
                // - Left Limiting Wall is the new stack top (the nearest smaller bar to the left).
                // - If stack is empty, popped bar was the smallest seen so far and spans from 0 to i - 1.
                int width = (stack.Count == 0) ? i : (i - stack.Peek() - 1);

                maxArea = Math.Max(maxArea, height * width);
            }

            // Gate 4: Push current index to maintain monotonic increasing order
            stack.Push(i);
        }

        return maxArea;
    }
}
```

#### Implementation 2: Explicit Boundary Arrays Approach (`O(N)` Time, `O(N)` Memory)
```csharp
public class SolutionExplicitArrays
{
    public int LargestRectangleArea(int[] heights)
    {
        if (heights == null || heights.Length == 0) return 0;

        int n = heights.Length;
        int[] leftSmaller = new int[n];
        int[] rightSmaller = new int[n];
        var stack = new Stack<int>();

        // Pass 1: Find nearest smaller bar to the left
        for (int i = 0; i < n; i++)
        {
            while (stack.Count > 0 && heights[stack.Peek()] >= heights[i])
            {
                stack.Pop();
            }
            leftSmaller[i] = (stack.Count == 0) ? -1 : stack.Peek();
            stack.Push(i);
        }

        stack.Clear();

        // Pass 2: Find nearest smaller bar to the right
        for (int i = n - 1; i >= 0; i--)
        {
            while (stack.Count > 0 && heights[stack.Peek()] >= heights[i])
            {
                stack.Pop();
            }
            rightSmaller[i] = (stack.Count == 0) ? n : stack.Peek();
            stack.Push(i);
        }

        // Pass 3: Calculate maximum area across all bars
        int maxArea = 0;
        for (int i = 0; i < n; i++)
        {
            int width = rightSmaller[i] - leftSmaller[i] - 1;
            maxArea = Math.Max(maxArea, heights[i] * width);
        }

        return maxArea;
    }
}
```


### 6. Production Python Implementation (Python 3.11+)

```python
class Solution:
    def largestRectangleArea(self, heights: list[int]) -> int:
        if not heights:
            return 0

        n = len(heights)
        # Monotonic increasing stack of bar indices
        stack: list[int] = []
        max_area = 0

        # Iterate up to n inclusive; index n acts as a virtual sentinel bar of height 0
        # so every remaining bar in the stack is flushed and resolved.
        for i in range(n + 1):
            current_height = 0 if i == n else heights[i]

            while stack and current_height < heights[stack[-1]]:
                height = heights[stack.pop()]
                # Right limiting wall is i; Left limiting wall is the new stack top
                width = i if not stack else i - stack[-1] - 1
                max_area = max(max_area, height * width)

            stack.append(i)

        return max_area
```
