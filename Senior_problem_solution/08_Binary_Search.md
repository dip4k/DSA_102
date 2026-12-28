# Phase 08: Binary Search

> **Focus:** Search Space Invariants, Boundary Searches (Lower/Upper Bound), Rotated Sorted Partitions, Monotonic Feasibility Predicates (Search on Answer Space), and Virtual 2D Coordinate Mapping.  
> **Source Curriculum:** [`Senior_dsa_question_list.md`](../Senior_dsa_question_list.md) — Phase 8 (Problems #41–#47)

---

## 41. Binary Search (LeetCode #704)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟢 Easy |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#binary-search` `#search-template` `#overflow-prevention` |
| **LeetCode Link** | [Binary Search](https://leetcode.com/problems/binary-search/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given an array of integers `nums` which is sorted in ascending order, and an integer `target`, write a function to search `target` in `nums`. If `target` exists, then return its index. Otherwise, return `-1`. You must write an algorithm with O(log n) runtime complexity.
- **Key Constraints:**
  - `1 <= nums.Length <= 10^4`
  - `-10^4 < nums[i], target < 10^4`
  - All integers in `nums` are unique.
  - `nums` is sorted in ascending order.
- **Senior Arithmetic Edge Case:** Never calculate the midpoint as `(left + right) / 2`, because their sum can overflow a 32-bit signed integer when `left + right > 2^31 - 1`. Always use:
  `mid = left + (right - left) / 2`

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Halve the active candidate search space on every iteration by comparing the midpoint against the target value.
- **Sample 1:**
  - **Input:** `nums = [-1, 0, 3, 5, 9, 12]`, `target = 9`
  - **Output:** `4` (Explanation: 9 exists in nums and its index is 4)
- **Sample 2:**
  - **Input:** `nums = [-1, 0, 3, 5, 9, 12]`, `target = 2`
  - **Output:** `-1` (Explanation: 2 does not exist in nums so return -1)

### 3. Intuition & Mental Model

#### 3.1 The Core Idea & Real-World Analogy
Picture a massive physical dictionary. When you are looking for "Newton", you do not read every word starting from page 1 ("Aardvark"). Instead, you open the book right to the middle. If you land on "Miller", you immediately know that "Newton" has to be in the second half of the book because the pages are sorted alphabetically. In your mind, you toss aside the entire first half and repeat the same move on what is left. Each split cuts the remaining pages in half (`N -> N/2 -> N/4 ... -> 1`), getting you to your word in about `log_2 N` steps.

#### 3.2 Why the Brute-Force Approach Falls Short
A linear scan checks every element from index `0` to `N - 1`. While it is simple to write, it takes `O(N)` comparisons. On `N = 10^9` elements (common in large database indexes), a linear scan could do a billion comparisons (roughly a second of CPU time). Binary search finds the target in at most `ceil(log_2 10^9)` ~ 30 comparisons (under a microsecond)—an efficiency jump of seven orders of magnitude.

#### 3.3 The Key Insight & Why It Is Safe to Discard
Because `nums` is strictly increasing from left to right (for any `i < j`, `nums[i] < nums[j]`), every comparison at `mid` gives us enough information to safely throw away half of our current window `[left, right]`:
- **If `nums[mid] < target`:** Since everything to the left of `mid` is even smaller than `nums[mid]`, no element in `[left, mid]` can equal `target`. You can safely move `left = mid + 1`.
- **If `nums[mid] > target`:** Since everything to the right of `mid` is even larger than `nums[mid]`, no element in `[mid, right]` can equal `target`. You can safely move `right = mid - 1`.
- **If `nums[mid] == target`:** You found it—return `mid` right away.

#### 3.4 How the Search Window & Pointers Work

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    S["🔍 Window [left, right]<br/>mid = left + (right - left) / 2"] --> C1{"🎯 nums["mid"] == target?"}
    C1 -->|"Yes"| F["✅ Return mid"]
    C1 -->|"No"| C2{"⚖️ nums["mid"] &lt; target?"}
    C2 -->|"Yes: Left Half Too Small"| R["👉 Move Right: left = mid + 1"]
    C2 -->|"No: Right Half Too Large"| L["👈 Move Left: right = mid - 1"]

    style S fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style F fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style R fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style L fill:#fce4ec,stroke:#c2185b,color:#880e4f
```

| Partition | Index Range | Guarantee |
| :--- | :--- | :--- |
| **Discarded Left** | `[0 ... left - 1]` | All values strictly `< target` |
| **Active Window** | `[left ... right]` | Contains `target` if it exists in `nums` |
| **Discarded Right** | `[right + 1 ... N - 1]` | All values strictly `> target` |

- `left`: Lower bound of the active search window (0-indexed).
- `right`: Upper bound of the active search window (0-indexed).
- `mid`: Overflow-safe midpoint index.

#### 3.5 How the Algorithm Moves Step by Step
You keep looping as long as `left <= right`, which means your active window still has at least one element left to check. On each pass, you compute the overflow-safe midpoint `mid = left + (right - left) / 2`. If `nums[mid]` matches `target`, you return `mid` immediately. Otherwise, if `nums[mid]` is smaller than `target`, you know the target cannot be anywhere at or before `mid`, so you slide `left` up to `mid + 1`. If `nums[mid]` is larger, you slide `right` down to `mid - 1`. When `left` crosses past `right` (`left > right`), the window is empty, so you return `-1`.

#### 3.6 Step-by-Step Dry Run
Trace input: `nums = [-1, 0, 3, 5, 9, 12]`, `target = 9`

| Iteration | `left` | `right` | `mid` Calculation | `nums[mid]` | Comparison vs Target (`9`) | Next Action |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Iter 1** | 0 | 5 | `0 + (5 - 0) / 2 = 2` | 3 | `3 < 9` | Target in right half => `left = 3` |
| **Iter 2** | 3 | 5 | `3 + (5 - 3) / 2 = 4` | 9 | `9 == 9` | **Target matched! Return `mid = 4`** |

Trace input: `nums = [-1, 0, 3, 5, 9, 12]`, `target = 2`

| Iteration | `left` | `right` | `mid` | `nums[mid]` | Comparison vs Target (`2`) | Next Action |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Iter 1** | 0 | 5 | 2 | 3 | `3 > 2` | Target in left half => `right = 1` |
| **Iter 2** | 0 | 1 | 0 | -1 | `-1 < 2` | Target in right half => `left = 1` |
| **Iter 3** | 1 | 1 | 1 | 0 | `0 < 2` | Target in right half => `left = 2` |
| **End** | 2 | 1 | — | — | `left > right` | Loop terminates => **Return `-1`** |

#### 3.7 Edge-Case Dry Runs
- **Empty or null array (`nums = []`, `target = 5`):** The guard clause catches `nums.Length == 0` right away and returns `-1` without touching indices.
- **Single-element array (`nums = [5]`, `target = 5` vs `target = 2`):** `left = 0`, `right = 0`, so `mid = 0`. For `target = 5`, `nums[0] == 5` returns `0`. For `target = 2`, `5 > 2` sets `right = -1`, `left > right` exits the loop, and we return `-1`.
- **Target at index `0` or `N - 1` (`nums = [1, 3, 5]`, `target = 1`):** `mid = 1` (`3 > 1`) -> `right = 0`. Next iteration `left = 0, right = 0, mid = 0` (`1 == 1`) -> returns `0`. Using `while (left <= right)` ensures we never skip the final single-element window.
- **Large index overflow (`left = 1_500_000_000`, `right = 2_000_000_000`):** `(left + right) / 2` overflows 32-bit `int`, whereas `left + (right - left) / 2` computes `1_500_000_000 + 250_000_000 = 1_750_000_000` safely.

---

### 4. Approach, Pattern Recognition & Complexity

#### 4.1 Choosing the Right Approach & Spotting the Pattern
- **How to Spot This Pattern in an Unseen Interview:** Whenever you are given a **sorted** collection (or a monotonic property) and asked to find a specific value or index in **`O(log N)`** time, binary search should be your immediate first instinct.
- **Approach 1 (Iterative Inclusive Window `[left, right]`):** The cleanest default in interviews. It uses `O(1)` auxiliary space, has zero recursion overhead, and avoids stack-overflow risks.
- **Approach 2 (Tail-Recursive Binary Search):** Expressive, but uses `O(log N)` call-stack space because C# / .NET JIT does not guarantee tail-call elimination across all runtimes.

#### 4.2 Putting the Algorithm Together
Start by guarding against null or empty arrays, then set `left = 0` and `right = nums.Length - 1`. Run a `while (left <= right)` loop, compute `mid = left + (right - left) / 2`, and branch on whether `nums[mid]` equals, is smaller than, or is larger than `target`. If the loop finishes without returning, `left` has crossed `right`, meaning the element is not in the array, so return `-1`.

#### 4.3 Alternative Approaches
- **Left-Closed, Right-Open Window (`[left, right)`):**
  Uses `while (left < right)` and `right = mid`. Popular in C++ STL (`std::lower_bound`). Functionally equivalent, though the inclusive `[left, right]` template is usually easier to reason about for exact-match searches.

#### 4.4 Complexity & Trade-Off Breakdown

| Metric | Approach 1: Iterative Inclusive (Optimal) | Approach 2: Recursive Binary Search |
| :--- | :--- | :--- |
| **Time Complexity (Best / Avg / Worst)** | `O(1)` / `O(log N)` / `O(log N)` | `O(1)` / `O(log N)` / `O(log N)` |
| **Auxiliary Space** | `O(1)` strictly | `O(log N)` call stack frames |
| **Output Space** | `O(1)` integer | `O(1)` integer |
| **Arithmetic Overflow Risk** | Defended via `left + (right - left) / 2` | Defended via `left + (right - left) / 2` |

#### 4.5 What to Say Out Loud (Interview Talk Track)
> *"Since the input array is sorted and we need `O(log N)` time, I'll use a standard iterative binary search over an inclusive `[left, right]` window. On each step, I'll calculate `mid` using `left + (right - left) / 2` to prevent 32-bit integer overflow. If `nums[mid]` is smaller than the target, everything up to `mid` can be safely discarded, so I'll move `left = mid + 1`; if it's larger, I'll move `right = mid - 1`. That gives us `O(log N)` time and `O(1)` auxiliary space."*

---

### 5. Production C# & Python Implementations

#### Implementation 1: Iterative Standard Template (Optimal `O(1)` Space)
```csharp
public class Solution
{
    public int Search(int[] nums, int target)
    {
        // Boundary Defense: Null or empty arrays cannot contain target
        if (nums == null || nums.Length == 0)
        {
            return -1;
        }

        int left = 0;
        int right = nums.Length - 1;

        // Invariant: Target index is within inclusive bounds [left, right] if present
        while (left <= right)
        {
            // Overflow Defense: Avoid (left + right) / 2 which overflows when sum > 2^31 - 1
            int mid = left + (right - left) / 2;

            // Gate 1: Exact match detected
            if (nums[mid] == target)
            {
                return mid;
            }
            // Gate 2: Target lies strictly in the right partition [mid + 1, right]
            else if (nums[mid] < target)
            {
                left = mid + 1;
            }
            // Gate 3: Target lies strictly in the left partition [left, mid - 1]
            else
            {
                right = mid - 1;
            }
        }

        // Exhaustion: left > right implies candidate search space is empty
        return -1;
    }
}
```

#### Implementation 2: Tail-Recursive Binary Search (`O(log N)` Stack Space)
```csharp
public class SolutionRecursive
{
    public int Search(int[] nums, int target)
    {
        if (nums == null || nums.Length == 0) return -1;
        return BinarySearchRecursive(nums, target, 0, nums.Length - 1);
    }

    private static int BinarySearchRecursive(int[] nums, int target, int left, int right)
    {
        // Base Case: Empty search window
        if (left > right)
        {
            return -1;
        }

        int mid = left + (right - left) / 2;

        if (nums[mid] == target) return mid;
        if (nums[mid] < target) return BinarySearchRecursive(nums, target, mid + 1, right);
        return BinarySearchRecursive(nums, target, left, mid - 1);
    }
}
```

#### Implementation 3: Idiomatic Python 3.11+ (`O(1)` Auxiliary Space)
```python
class Solution:
    def search(self, nums: list[int], target: int) -> int:
        # Guard against empty input
        if not nums:
            return -1

        left, right = 0, len(nums) - 1

        # Invariant: if target exists, its index lies within [left, right]
        while left <= right:
            # Overflow-safe midpoint pattern (good habit across languages)
            mid = left + (right - left) // 2

            if nums[mid] == target:
                return mid
            elif nums[mid] < target:
                # Target must be in the right half; discard [left, mid]
                left = mid + 1
            else:
                # Target must be in the left half; discard [mid, right]
                right = mid - 1

        # Search window exhausted (left > right)
        return -1
```

---

## 42. Search Insert Position (LeetCode #35)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟢 Easy |
| **Priority** | ⚪ Reinforcement |
| **Pattern Tags** | `#binary-search` `#lower-bound` `#insert-position` |
| **LeetCode Link** | [Search Insert Position](https://leetcode.com/problems/search-insert-position/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given a sorted array of distinct integers and a target value, return the index if the target is found. If not, return the index where it would be if it were inserted in order. You must write an algorithm with O(log n) runtime complexity.
- **Key Constraints:**
  - `1 <= nums.Length <= 10^4`
  - `-10^4 <= nums[i], target <= 10^4`
  - `nums` contains distinct values sorted in ascending order.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Locate the **Lower Bound** index: the first element index i such that nums[i] >= target.
- **Sample 1:**
  - **Input:** `nums = [1, 3, 5, 6]`, `target = 5` => `2`
- **Sample 2:**
  - **Input:** `nums = [1, 3, 5, 6]`, `target = 2` => `1`
- **Sample 3:**
  - **Input:** `nums = [1, 3, 5, 6]`, `target = 7` => `4`

### 3. Intuition & Mental Model

#### 3.1 The Core Idea & Real-World Analogy
Imagine sliding a new book onto a sorted bookshelf. If that exact book is already there, you point to its spot. If it is not, you look for the **first book on the shelf that comes after it alphabetically**—that exact slot is where your new book belongs. In array terms, you are simply looking for the **first index `i` where `nums[i] >= target`** (the lower bound).

#### 3.2 Why the Brute-Force Approach Falls Short
A naive approach scans from left to right:
```csharp
for (int i = 0; i < nums.Length; i++) {
    if (nums[i] >= target) return i;
}
return nums.Length;
```
When `target` is larger than every element, you end up scanning all `N` elements in `O(N)` time. Binary search finds that same insertion boundary in `O(log N)` time.

#### 3.3 The Key Insight & Why `left` Always Lands on the Exact Insert Slot
Think about what happens when standard binary search finishes without finding an exact match (`left > right`). Throughout the loop, we maintain two simple guarantees:
1. Every index strictly to the left of `left` holds a value `< target`.
2. Every index strictly to the right of `right` holds a value `> target`.

When the loop finally exits, `left` has just stepped one past `right` (`left == right + 1`). At that exact crossover point:
- Everything in `[0 ... left - 1]` is `< target`
- Everything in `[left ... N - 1]` is `>= target`

So `left` is guaranteed to be the exact insertion index—even if `target` belongs at index `0` or at the very end (`nums.Length`).

#### 3.4 How the Search Window & Pointers Work

For `nums = [1, 3, 5, 6]` and `target = 2`, the loop stops when `left` and `right` cross over:

| Index | `0` | `1` | `2` | `3` |
| :--- | :--- | :--- | :--- | :--- |
| **Value** | `1` | `3` | `5` | `6` |
| **Pointer at Exit** | `right = 0` (`< 2`) | `left = 1` (`>= 2`) | — | — |
| **Partition** | `[0 ... left - 1]` (`< target`) | `[left ... N - 1]` (`>= target`) | `[left ... N - 1]` | `[left ... N - 1]` |

1. **Step 1:** Every index `< left` holds a value strictly smaller than `target`.
2. **Step 2:** Every index `>= left` holds a value greater than or equal to `target`.
3. **Step 3:** Therefore, `left` (index `1`) is the exact lower-bound insertion slot.

- `left`: Converges to the exact lower-bound insertion index.
- `right`: Sits on the largest element strictly smaller than `target`.

#### 3.5 How the Algorithm Moves Step by Step
You run a standard inclusive binary search with `while (left <= right)`. At each midpoint `mid`, if `nums[mid] == target`, you return `mid` right away. If `nums[mid] < target`, you know `target` must go somewhere after `mid`, so you move `left = mid + 1`. Otherwise (`nums[mid] > target`), `mid` or an earlier index could be the insertion slot, so you move `right = mid - 1`. If the loop finishes without a match, `left` is sitting right on the first element greater than `target` (or `nums.Length` if all elements are smaller), so you simply return `left`.

#### 3.6 Step-by-Step Dry Run
Trace: `nums = [1, 3, 5, 6]`, `target = 2`

| Iteration | `left` | `right` | `mid` | `nums[mid]` | Comparison vs 2 | Action |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Iter 1** | 0 | 3 | 1 | 3 | `3 > 2` | `right = mid - 1 = 0` |
| **Iter 2** | 0 | 0 | 0 | 1 | `1 < 2` | `left = mid + 1 = 1` |
| **End** | 1 | 0 | — | — | `left > right` | Loop terminates. **Return `left = 1`** |

#### 3.7 Edge-Case Dry Runs
- **Target smaller than all elements (`nums = [1, 3, 5, 6]`, `target = 0`):** `left` stays at `0` while `right` shrinks down to `-1`. When the loop ends, `left = 0` is returned—inserting `0` at the front.
- **Target larger than all elements (`nums = [1, 3, 5, 6]`, `target = 7`):** `right` stays at `3` while `left` advances to `4`. When the loop ends, `left = 4` (`nums.Length`) is returned—appending `7` at the end.
- **Single-element array (`nums = [5]`, `target = 2` vs `target = 5` vs `target = 9`):** `mid = 0`. `target = 2` sets `right = -1` and returns `left = 0`; `target = 5` returns `0`; `target = 9` sets `left = 1` and returns `1`.

---

### 4. Approach, Pattern Recognition & Complexity

#### 4.1 Choosing the Right Approach & Spotting the Pattern
- **How to Spot This Pattern in an Unseen Interview:** Whenever a problem asks for "the first element `>= target`" or "where an element would be inserted in a sorted array" in `O(log N)` time, it is a **lower-bound binary search**.
- **Approach 1 (Inclusive Loop Returning `left`):** Clean, easy to memorize, and reuses the exact standard binary search loop without any special-case branches for index `0` or `N`.
- **Approach 2 (Half-Open `[left, right)` Lower-Bound):** Classic C++ `std::lower_bound` style. Great to know for range queries and problems with duplicates (where you want the leftmost match).

#### 4.2 Putting the Algorithm Together
Initialize `left = 0` and `right = nums.Length - 1`. Run `while (left <= right)` and check `nums[mid]` against `target`, returning `mid` on an exact match or narrowing `[left, right]` otherwise. Once the loop exits, return `left`, which is guaranteed to hold the exact insertion index.

#### 4.3 Alternative Approaches
- **Bisect-Left Template:**
  Set `right = nums.Length` and loop `while (left < right)`. If `nums[mid] < target`, set `left = mid + 1`; else set `right = mid`. Return `left`.

#### 4.4 Complexity & Trade-Off Breakdown

| Metric | Approach 1: Inclusive Template (Optimal) | Approach 2: Bisect-Left Style |
| :--- | :--- | :--- |
| **Time Complexity** | `O(log N)` | `O(log N)` |
| **Auxiliary Space** | `O(1)` | `O(1)` |
| **Output Space** | `O(1)` integer | `O(1)` integer |
| **Boundary Invariant** | Terminates at `left = right + 1` | Terminates at `left == right` |
| **Edge Case Handling** | Handles index `0` and `N` automatically | Handles index `0` and `N` automatically |

#### 4.5 What to Say Out Loud (Interview Talk Track)
> *"This is a classic lower-bound binary search: we want the first index where `nums[i] >= target`. I'll use our standard inclusive binary search loop. If we hit an exact match, I'll return `mid`. If the loop finishes without a match, `left` will have just crossed `right`, which guarantees every element before `left` is strictly smaller than `target` and everything from `left` onward is greater. So returning `left` handles insertion at index `0`, in the middle, or at `nums.Length` in `O(log N)` time and `O(1)` space."*

---

### 5. Production C# & Python Implementations

#### Implementation 1: Standard Inclusive Range with Return `left` (Optimal `O(1)` Space)
```csharp
public class Solution
{
    public int SearchInsert(int[] nums, int target)
    {
        int left = 0;
        int right = nums.Length - 1;

        // Invariant: Target belongs in [left, right + 1]
        while (left <= right)
        {
            int mid = left + (right - left) / 2;

            if (nums[mid] == target)
            {
                return mid; // Exact match found
            }
            else if (nums[mid] < target)
            {
                left = mid + 1; // Discard left half
            }
            else
            {
                right = mid - 1; // Discard right half
            }
        }

        // CRITICAL INVARIANT: Upon loop termination (left == right + 1),
        // 'left' points to the first element strictly greater than target (or nums.Length)
        return left;
    }
}
```

#### Implementation 2: Bisect-Left Style Lower Bound (`[left, right)`)
```csharp
public class SolutionBisectLeft
{
    public int SearchInsert(int[] nums, int target)
    {
        int left = 0;
        int right = nums.Length; // Half-open interval [left, right)

        while (left < right)
        {
            int mid = left + (right - left) / 2;

            if (nums[mid] < target)
            {
                left = mid + 1;
            }
            else
            {
                right = mid; // Squeeze right bound to mid
            }
        }

        return left;
    }
}
```

#### Implementation 3: Idiomatic Python 3.11+ (`O(1)` Auxiliary Space)
```python
class Solution:
    def searchInsert(self, nums: list[int], target: int) -> int:
        left, right = 0, len(nums) - 1

        # Invariant: insertion index always remains within [left, right + 1]
        while left <= right:
            mid = left + (right - left) // 2

            if nums[mid] == target:
                return mid
            elif nums[mid] < target:
                # All values up to mid are strictly smaller than target
                left = mid + 1
            else:
                # nums[mid] > target; mid or earlier could be the insert slot
                right = mid - 1

        # At termination (left == right + 1), left is the first index >= target
        return left
```

---

## 43. Find First and Last Position of Element in Sorted Array (LeetCode #34)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#binary-search` `#lower-bound` `#upper-bound` |
| **LeetCode Link** | [Find First and Last Position](https://leetcode.com/problems/find-first-and-last-position-of-element-in-sorted-array/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given an array of integers `nums` sorted in non-decreasing order, find the starting and ending position of a given `target` value. If `target` is not found in the array, return `[-1, -1]`. You must write an algorithm with O(log n) runtime complexity.
- **Key Constraints:**
  - `0 <= nums.Length <= 10^5`
  - `-10^9 <= nums[i], target <= 10^9`
  - `nums` is a non-decreasing array.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Run two specialized logarithmic boundary searches: one finding the leftmost boundary (first occurrence), and the second finding the rightmost boundary (last occurrence).
- **Sample 1:**
  - **Input:** `nums = [5, 7, 7, 8, 8, 10]`, `target = 8`
  - **Output:** `[3, 4]`
- **Sample 2:**
  - **Input:** `nums = [5, 7, 7, 8, 8, 10]`, `target = 6`
  - **Output:** `[-1, -1]`
- **Sample 3:**
  - **Input:** `nums = []`, `target = 0`
  - **Output:** `[-1, -1]`

### 3. Intuition & Mental Model

#### 3.1 The Core Idea & Real-World Analogy
Imagine looking for the start and end volume of a 10-volume encyclopedia entry on "Astronomy". You pull a volume from the shelf and see it is indeed "Astronomy". You cannot stop there, and you do not want to walk volume by volume (which would be way too slow if there were a million volumes). To find the **first volume**, you jot down the current index as your best candidate so far, then intentionally force your search **to the left**. To find the **last volume**, you record the candidate and force your search **to the right**.

#### 3.2 Why the Brute-Force Approach Falls Short
A common mistake is using binary search to find *any* match at index `m`, and then expanding outward with two `while` loops:
```csharp
while (left >= 0 && nums[left] == target) left--;
while (right < n && nums[right] == target) right++;
```
If the array is `[8, 8, 8, ..., 8]` with `10^5` identical elements, that linear expansion degrades to `O(N)` time and violates the `O(log N)` requirement. Both boundaries have to be found with binary search.

#### 3.3 The Key Insight & Why We Keep Searching After Finding a Match
When `nums[mid] == target`, we do not stop—we save `mid` as our best candidate (`bound = mid`) and keep shrinking the window toward the boundary we want:
- **To find the first occurrence:** Any earlier match must sit to the left of `mid`, so we discard `mid` and everything to its right by setting `right = mid - 1`.
- **To find the last occurrence:** Any later match must sit to the right of `mid`, so we discard `mid` and everything to its left by setting `left = mid + 1`.

Each pass takes `O(log N)` time, so running both passes gives `2 * O(log N) = O(log N)` total runtime.

#### 3.4 How the Search Window & Pointers Work

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    M["🎯 Match Found: nums["mid"] == target<br/>Save bound = mid"] --> G{"🔍 Which Boundary?"}
    G -->|"findFirst == true"| L["👈 Seek Earlier Occurrence<br/>right = mid - 1"]
    G -->|"findFirst == false"| R["👉 Seek Later Occurrence<br/>left = mid + 1"]

    style M fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style G fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style L fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style R fill:#fff3e0,stroke:#ef6c00,color:#e65100
```

#### 3.5 How the Algorithm Moves Step by Step
You write one parameterized helper, `FindBound(nums, target, findFirst)`, that runs a standard `while (left <= right)` binary search with `bound = -1`. Whenever `nums[mid] == target`, you record `bound = mid` and then either move `right = mid - 1` (if `findFirst` is true) to hunt for an earlier match, or move `left = mid + 1` (if `findFirst` is false) to hunt for a later match. Otherwise, you move `left` or `right` just like a normal binary search. When the loop ends, `bound` holds the tightest boundary found, or `-1` if `target` never appeared.

#### 3.6 Step-by-Step Dry Run
Trace input: `nums = [5, 7, 7, 8, 8, 10]`, `target = 8`

**Pass 1: Find First Position (`findFirst = true`)**
| Iter | `left` | `right` | `mid` | `nums[mid]` | Action | Candidate `bound` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 0 | 5 | 2 | 7 | `7 < 8 => left = 3` | -1 |
| 2 | 3 | 5 | 4 | 8 | `8 == 8 => bound = 4, right = 3` | 4 |
| 3 | 3 | 3 | 3 | 8 | `8 == 8 => bound = 3, right = 2` | 3 |
| End | 3 | 2 | — | — | `left > right => Exit` | **Returns 3** |

**Pass 2: Find Last Position (`findFirst = false`)**
| Iter | `left` | `right` | `mid` | `nums[mid]` | Action | Candidate `bound` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 0 | 5 | 2 | 7 | `7 < 8 => left = 3` | -1 |
| 2 | 3 | 5 | 4 | 8 | `8 == 8 => bound = 4, left = 5` | 4 |
| 3 | 5 | 5 | 5 | 10 | `10 > 8 => right = 4` | 4 |
| End | 5 | 4 | — | — | `left > right => Exit` | **Returns 4** |

Result: `[3, 4]`

#### 3.7 Edge-Case Dry Runs
- **Empty array (`nums = []`, `target = 0`):** The initial guard returns `[-1, -1]` immediately.
- **All elements equal (`nums = [8, 8, 8, 8]`, `target = 8`):** Pass 1 keeps pulling `right = mid - 1` until `bound = 0`; Pass 2 keeps pushing `left = mid + 1` until `bound = 3`. Returns `[0, 3]` in `O(log N)` without any linear scan.
- **Single-element array (`nums = [8]`, `target = 8` vs `target = 5`):** For `8`, both passes set `bound = 0` and return `[0, 0]`. For `5`, Pass 1 returns `-1`, so we skip Pass 2 and return `[-1, -1]`.
- **Target appears only once (`nums = [5, 7, 8, 10]`, `target = 8`):** Both Pass 1 and Pass 2 converge on `bound = 2`, returning `[2, 2]`.

---

### 4. Approach, Pattern Recognition & Complexity

#### 4.1 Choosing the Right Approach & Spotting the Pattern
- **How to Spot This Pattern in an Unseen Interview:** Whenever an array is sorted **with duplicates** and you need the **first occurrence**, **last occurrence**, or **count** of a target in `O(log N)` time, run two boundary-seeking binary searches instead of stopping on the first match.
- **Approach 1 (Unified Parameterized Helper):** Keeps both searches in a single helper controlled by a `findFirst` flag, avoiding duplicated binary-search boilerplate and off-by-one typos.
- **Approach 2 (Dual Lower Bounds):** Computes `lower_bound(target)` and `lower_bound(target + 1) - 1`. Concise, though you have to be careful about `target + 1` overflowing if `target == int.MaxValue`.

#### 4.2 Putting the Algorithm Together
First check if `nums` is null or empty and return `[-1, -1]` if so. Run `FindBound(nums, target, findFirst: true)` to get the leftmost index. If it returns `-1`, the target is not in the array at all, so you can return `[-1, -1]` immediately without running the second search. Otherwise, run `FindBound(nums, target, findFirst: false)` for the rightmost index and return `[first, last]`.

#### 4.3 Alternative Approaches
- **Two Lower Bounds:**
  First occurrence is `idx1 = LowerBound(target)`. If `idx1 == N || nums[idx1] != target`, return `[-1, -1]`.
  Last occurrence is `idx2 = LowerBound(target + 1) - 1`. Return `[idx1, idx2]`.

#### 4.4 Complexity & Trade-Off Breakdown

| Metric | Approach 1: Unified Parameterized Search | Approach 2: Dual Lower Bounds |
| :--- | :--- | :--- |
| **Time Complexity** | `2 * O(log N) = O(log N)` | `2 * O(log N) = O(log N)` |
| **Auxiliary Space** | `O(1)` | `O(1)` |
| **Output Space** | `O(1)` (2-element array) | `O(1)` (2-element array) |
| **Linear Scan Risk** | Zero (strictly logarithmic) | Zero (strictly logarithmic) |
| **Readability** | High (explicit intent) | Moderate (requires `target + 1` shift) |

#### 4.5 What to Say Out Loud (Interview Talk Track)
> *"If we found a match with standard binary search and walked outward linearly, an array full of duplicates would degrade to `O(N)`. Instead, I'll run two `O(log N)` boundary searches using one shared helper. When `nums[mid] == target`, I'll save `mid` as my candidate and keep squeezing `right = mid - 1` to find the first position, or `left = mid + 1` to find the last position. If the first search returns `-1`, I can short-circuit and skip the second search. Total time is `O(log N)` and auxiliary space is `O(1)`."*

---

### 5. Production C# & Python Implementations

#### Implementation 1: Unified Parameterized Binary Search Helper (Optimal `O(log N)`)
```csharp
public class Solution
{
    public int[] SearchRange(int[] nums, int target)
    {
        // Boundary Defense: Empty array cannot contain target
        if (nums == null || nums.Length == 0)
        {
            return new int[] { -1, -1 };
        }

        // Pass 1: Find leftmost boundary
        int first = FindBound(nums, target, findFirst: true);

        // Optimization: If target does not exist, skip the second binary search entirely
        if (first == -1)
        {
            return new int[] { -1, -1 };
        }

        // Pass 2: Find rightmost boundary
        int last = FindBound(nums, target, findFirst: false);

        return new int[] { first, last };
    }

    private static int FindBound(int[] nums, int target, bool findFirst)
    {
        int left = 0;
        int right = nums.Length - 1;
        int bound = -1;

        while (left <= right)
        {
            int mid = left + (right - left) / 2;

            if (nums[mid] == target)
            {
                bound = mid; // Record valid occurrence candidate

                // Gate: Contract search space towards the desired boundary
                if (findFirst)
                {
                    right = mid - 1; // Seek earlier occurrence to the left
                }
                else
                {
                    left = mid + 1;  // Seek later occurrence to the right
                }
            }
            else if (nums[mid] < target)
            {
                left = mid + 1;
            }
            else
            {
                right = mid - 1;
            }
        }

        return bound;
    }
}
```

#### Implementation 2: Dual Lower Bounds (C++ STL Style)
```csharp
public class SolutionDualLowerBound
{
    public int[] SearchRange(int[] nums, int target)
    {
        if (nums == null || nums.Length == 0) return new int[] { -1, -1 };

        int first = LowerBound(nums, target);
        // If target is out of bounds or not equal, target does not exist
        if (first == nums.Length || nums[first] != target)
        {
            return new int[] { -1, -1 };
        }

        // Last position is the predecessor of lower bound for (target + 1)
        int last = LowerBound(nums, target + 1) - 1;

        return new int[] { first, last };
    }

    private static int LowerBound(int[] nums, int target)
    {
        int left = 0, right = nums.Length;
        while (left < right)
        {
            int mid = left + (right - left) / 2;
            if (nums[mid] < target) left = mid + 1;
            else right = mid;
        }
        return left;
    }
}
```

#### Implementation 3: Idiomatic Python 3.11+ (`O(log N)` Time, `O(1)` Space)
```python
class Solution:
    def searchRange(self, nums: list[int], target: int) -> list[int]:
        if not nums:
            return [-1, -1]

        def find_bound(find_first: bool) -> int:
            left, right = 0, len(nums) - 1
            bound = -1

            while left <= right:
                mid = left + (right - left) // 2

                if nums[mid] == target:
                    bound = mid  # Record best candidate so far
                    if find_first:
                        # Keep squeezing left to find an earlier occurrence
                        right = mid - 1
                    else:
                        # Keep squeezing right to find a later occurrence
                        left = mid + 1
                elif nums[mid] < target:
                    left = mid + 1
                else:
                    right = mid - 1

            return bound

        first = find_bound(find_first=True)
        # Early exit: if target is absent, no need for the second search
        if first == -1:
            return [-1, -1]

        last = find_bound(find_first=False)
        return [first, last]
```

---

## 44. Search in Rotated Sorted Array (LeetCode #33)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#binary-search` `#rotated-sorted-array` `#pivot-partition` |
| **LeetCode Link** | [Search in Rotated Sorted Array](https://leetcode.com/problems/search-in-rotated-sorted-array/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** There is an integer array `nums` sorted in ascending order (with distinct values). Prior to being passed to your function, `nums` is possibly rotated at an unknown pivot index k (1 <= k < nums.length). Given the array `nums` after the possible rotation and an integer `target`, return the index of `target` if it is in `nums`, or `-1` if it is not in `nums`. You must achieve O(log n) runtime complexity.
- **Key Constraints:**
  - `1 <= nums.Length <= 5000`
  - `-10^4 <= nums[i], target <= 10^4`
  - All values of `nums` are unique.
  - `nums` is an ascending array that is possibly rotated.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** At any midpoint division in a rotated sorted array, at least one of the two halves is guaranteed to be monotonically sorted. Test if the target resides within that sorted half to discard the opposite half.
- **Sample 1:**
  - **Input:** `nums = [4, 5, 6, 7, 0, 1, 2]`, `target = 0` => `4`
- **Sample 2:**
  - **Input:** `nums = [4, 5, 6, 7, 0, 1, 2]`, `target = 3` => `-1`
- **Sample 3:**
  - **Input:** `nums = [1]`, `target = 0` => `-1`

### 3. Intuition & Mental Model

#### 3.1 The Core Idea & Real-World Analogy
Picture a straight staircase that was cut in two, with the top section moved to the bottom. Now it has two rising ramps separated by a sudden drop. Here is the neat trick: whenever you slice that staircase down the middle, **at least one of the two halves is guaranteed to be a smooth, unbroken rising ramp**. If your target elevation sits between the start and end of that unbroken ramp, you know for sure whether to search inside it—and if it does not, you can safely throw that entire sorted half away and search the other side.

#### 3.2 Why the Brute-Force Approach Falls Short
A linear scan takes `O(N)` time. Another common two-pass approach first runs a binary search to find the pivot (minimum element), splits the array into two sorted pieces, and runs a second binary search on the right piece. While `2 * O(log N)` is still `O(log N)`, it means writing multiple helper loops and handling pivot boundary cases. A single-pass binary search solves it cleanly in one loop.

#### 3.3 The Key Insight & At Least One Half Is Always Normally Sorted
When you split `[left, right]` at `mid`, compare `nums[left]` with `nums[mid]`:
- **If `nums[left] <= nums[mid]`, the left half `[left, mid]` is normally sorted:**
  There is no sudden drop between `left` and `mid`.
  - If `nums[left] <= target && target < nums[mid]`, `target` must be in that sorted left half, so move `right = mid - 1`.
  - Otherwise, `target` cannot be in the left half, so move `left = mid + 1`.
- **If `nums[left] > nums[mid]`, the right half `[mid, right]` is normally sorted:**
  The drop happened somewhere on the left, which means the right side is unbroken.
  - If `nums[mid] < target && target <= nums[right]`, `target` must be in that sorted right half, so move `left = mid + 1`.
  - Otherwise, `target` cannot be in the right half, so move `right = mid - 1`.

*(Note the `<=` in `nums[left] <= nums[mid]`: when the window shrinks down to 2 elements, `mid` equals `left`, and `<=` correctly treats that single-element left side as sorted.)*

#### 3.4 How the Search Window & Pointers Work

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    S["🔍 Check Sorted Half<br/>nums["left"] &lt;= nums["mid"]?"] -->|"Yes: Left Half Sorted"| L{"🎯 nums["left"] &lt;= target &lt; nums["mid"]?"}
    S -->|"No: Right Half Sorted"| R{"🎯 nums["mid"] &lt; target &lt;= nums["right"]?"}
    L -->|"Yes"| L1["👈 Search Left: right = mid - 1"]
    L -->|"No"| L2["👉 Search Right: left = mid + 1"]
    R -->|"Yes"| R1["👉 Search Right: left = mid + 1"]
    R -->|"No"| R2["👈 Search Left: right = mid - 1"]

    style S fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style L fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style R fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style L1 fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style L2 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style R1 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style R2 fill:#fce4ec,stroke:#c2185b,color:#880e4f
```

For `nums = [4, 5, 6, 7, 0, 1, 2]` and `target = 0`:
1. **Step 1:** `left = 0` (`4`), `mid = 3` (`7`), `right = 6` (`2`). Since `4 <= 7`, the left half `[4, 5, 6, 7]` is sorted.
2. **Step 2:** Is `4 <= 0 < 7`? No. So `0` cannot be in the sorted left half; shift `left = mid + 1 = 4`.

- `left`, `right`: Active search boundaries.
- `mid`: Midpoint splitting the window into one normally sorted half and one potentially rotated half.

#### 3.5 How the Algorithm Moves Step by Step
You loop while `left <= right`. First, check if `nums[mid] == target` and return `mid` if it matches. Next, check `nums[left] <= nums[mid]` to see which half is unbroken. If the left half is sorted, check whether `target` sits inside `[nums[left], nums[mid])`; if so, shrink `right = mid - 1`, otherwise push `left = mid + 1`. If the right half is sorted instead, check whether `target` sits inside `(nums[mid], nums[right]]`; if so, push `left = mid + 1`, otherwise shrink `right = mid - 1`. If the loop ends without a match, return `-1`.

#### 3.6 Step-by-Step Dry Run
Trace input: `nums = [4, 5, 6, 7, 0, 1, 2]`, `target = 0`

| Iter | `left` | `right` | `mid` | `nums[mid]` | Sorted Half | In Range Check | Action |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | 0 | 6 | 3 | 7 | Left (`4 <= 7`) | Is `4 <= 0 < 7`? False | `left = mid + 1 = 4` |
| **2** | 4 | 6 | 5 | 1 | Right (`1 <= 2`) | Is `1 < 0 <= 2`? False | `right = mid - 1 = 4` |
| **3** | 4 | 4 | 4 | 0 | Match! | `nums[4] == 0` | **Return `mid = 4`** |

#### 3.7 Edge-Case Dry Runs
- **2-element rotated array (`nums = [2, 1]`, `target = 1`):** `left = 0, right = 1, mid = 0` (`nums[0] = 2`). `nums[left] <= nums[mid]` (`2 <= 2`) is true! Is `2 <= 1 < 2`? False, so `left = mid + 1 = 1`. Next pass: `left = 1, right = 1, mid = 1`, `nums[1] == 1` -> returns `1`. (Notice how `<` instead of `<=` in `nums[left] <= nums[mid]` would have broken this case!)
- **Unrotated array (`nums = [1, 2, 3, 4, 5]`, `target = 4`):** `nums[left] <= nums[mid]` is always true on the left half, so it behaves identically to standard binary search and returns `3`.
- **Single-element array (`nums = [1]`, `target = 0`):** `mid = 0`, `1 != 0`, `left` becomes `1 > right` -> returns `-1`.

---

### 4. Approach, Pattern Recognition & Complexity

#### 4.1 Choosing the Right Approach & Spotting the Pattern
- **How to Spot This Pattern in an Unseen Interview:** Whenever an array is described as **"sorted, then rotated at an unknown pivot"** and you need `O(log N)` search, remember that **at least one half around `mid` is always normally sorted**.
- **Approach 1 (Single-Pass Sorted-Half Check):** The industry standard—runs in one `O(log N)` pass with `O(1)` space and no extra helper functions.
- **Approach 2 (Two-Pass: Find Pivot, Then Binary Search):** Easier to derive on a whiteboard if you get nervous, because you break the problem into two simpler subproblems (`FindMinIndex` + `BinarySearch`).

#### 4.2 Putting the Algorithm Together
Guard against null or empty input, set `left = 0` and `right = nums.Length - 1`, and loop while `left <= right`. On each step, return `mid` if `nums[mid] == target`; otherwise, use `nums[left] <= nums[mid]` to identify the sorted half and test whether `target` falls within its min and max bounds to decide which half to keep. Return `-1` if the window closes.

#### 4.3 Alternative Approaches
- **Two-Pass Approach:**
  Find pivot using `FindMinIndex(nums)`. If `target >= nums[pivot] && target <= nums[n-1]`, search the right ramp; else search the left ramp. Takes `2 * O(log N) = O(log N)` time.

#### 4.4 Complexity & Trade-Off Breakdown

| Metric | Approach 1: Single-Pass Sorted-Half Check | Approach 2: Two-Pass Pivot Search |
| :--- | :--- | :--- |
| **Time Complexity** | `O(log N)` (single pass) | `2 * O(log N) = O(log N)` |
| **Auxiliary Space** | `O(1)` | `O(1)` |
| **Output Space** | `O(1)` integer | `O(1)` integer |
| **Code Footprint** | Compact (one loop) | Verbose (three separate functions) |
| **Structure** | Nested `if-else` decision tree | Two clean, sequential helper steps |

#### 4.5 What to Say Out Loud (Interview Talk Track)
> *"Even though the array is rotated, if I split it at `mid`, at least one of the two halves is guaranteed to be normally sorted. I can check `nums[left] <= nums[mid]` to see if the left half is sorted. If it is, I check whether `target` falls between `nums[left]` and `nums[mid]`—if yes, I search left; if not, I discard the left half and search right. Otherwise, the right half must be sorted and I do the symmetric check there. That gives us a single-pass `O(log N)` solution in `O(1)` space."*

---

### 5. Production C# & Python Implementations

#### Implementation 1: Single-Pass Monotonic Half Check (Optimal `O(log N)`)
```csharp
public class Solution
{
    public int Search(int[] nums, int target)
    {
        // Boundary Defense: Empty array check
        if (nums == null || nums.Length == 0)
        {
            return -1;
        }

        int left = 0;
        int right = nums.Length - 1;

        while (left <= right)
        {
            int mid = left + (right - left) / 2;

            // Gate 1: Exact match found
            if (nums[mid] == target)
            {
                return mid;
            }

            // Gate 2: Determine which half is monotonically sorted
            if (nums[left] <= nums[mid])
            {
                // Invariant: The left partition [left ... mid] is strictly sorted
                if (nums[left] <= target && target < nums[mid])
                {
                    // Target lies strictly within sorted left partition
                    right = mid - 1;
                }
                else
                {
                    // Target must lie in the right partition
                    left = mid + 1;
                }
            }
            else
            {
                // Invariant: The right partition [mid ... right] is strictly sorted
                if (nums[mid] < target && target <= nums[right])
                {
                    // Target lies strictly within sorted right partition
                    left = mid + 1;
                }
                else
                {
                    // Target must lie in the left partition
                    right = mid - 1;
                }
            }
        }

        return -1; // Target not found
    }
}
```

#### Implementation 2: Two-Pass (Find Pivot Min Index + Standard Binary Search)
```csharp
public class SolutionTwoPass
{
    public int Search(int[] nums, int target)
    {
        if (nums == null || nums.Length == 0) return -1;

        // Step 1: Find inflection pivot index (minimum element index)
        int pivot = FindMinIndex(nums);

        // Step 2: Binary search appropriate sorted half
        if (target >= nums[pivot] && target <= nums[nums.Length - 1])
        {
            return BinarySearch(nums, pivot, nums.Length - 1, target);
        }
        else
        {
            return BinarySearch(nums, 0, pivot - 1, target);
        }
    }

    private static int FindMinIndex(int[] nums)
    {
        int l = 0, r = nums.Length - 1;
        while (l < r)
        {
            int m = l + (r - l) / 2;
            if (nums[m] > nums[r]) l = m + 1;
            else r = m;
        }
        return l;
    }

    private static int BinarySearch(int[] nums, int l, int r, int target)
    {
        while (l <= r)
        {
            int m = l + (r - l) / 2;
            if (nums[m] == target) return m;
            else if (nums[m] < target) l = m + 1;
            else r = m - 1;
        }
        return -1;
    }
}
```

#### Implementation 3: Idiomatic Python 3.11+ (`O(log N)` Single Pass)
```python
class Solution:
    def search(self, nums: list[int], target: int) -> int:
        if not nums:
            return -1

        left, right = 0, len(nums) - 1

        while left <= right:
            mid = left + (right - left) // 2

            if nums[mid] == target:
                return mid

            # At least one half of [left, right] is guaranteed to be sorted
            if nums[left] <= nums[mid]:
                # Left half [left, mid] is sorted
                if nums[left] <= target < nums[mid]:
                    right = mid - 1
                else:
                    left = mid + 1
            else:
                # Right half [mid, right] is sorted
                if nums[mid] < target <= nums[right]:
                    left = mid + 1
                else:
                    right = mid - 1

        return -1
```

---

## 45. Find Minimum in Rotated Sorted Array (LeetCode #153)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | 🔥 High |
| **Pattern Tags** | `#binary-search` `#rotated-sorted-array` `#inflection-point` |
| **LeetCode Link** | [Find Minimum in Rotated Sorted Array](https://leetcode.com/problems/find-minimum-in-rotated-sorted-array/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Suppose an array of length n sorted in ascending order is rotated between 1 and n times. Given the sorted rotated array `nums` of unique elements, return the minimum element of this array in O(log n) time.
- **Key Constraints:**
  - `n == nums.Length`
  - `1 <= n <= 5000`
  - `-5000 <= nums[i] <= 5000`
  - All integers of `nums` are unique.
  - `nums` is sorted and rotated between 1 and n times.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Binary search the inflection drop cliff where nums[i] > nums[i+1] by comparing nums[mid] against the right boundary nums[right].
- **Sample 1:**
  - **Input:** `nums = [3, 4, 5, 1, 2]` => `1`
- **Sample 2:**
  - **Input:** `nums = [4, 5, 6, 7, 0, 1, 2]` => `0`
- **Sample 3:**
  - **Input:** `nums = [11, 13, 15, 17]` => `11`

### 3. Intuition & Mental Model

#### 3.1 The Core Idea & Real-World Analogy
Think of an escalator that has been split into two sections: an upper ramp and a lower ramp. The minimum element is the very first step of the lower ramp (right at the bottom of the drop). How do you know whether your current position `mid` is on the upper ramp or the lower ramp? You simply compare your height to the **last step on the right** (`nums[right]`). If you are higher than the rightmost step, you must be standing on the upper ramp, so the drop—and the minimum—lies to your right. If you are lower than or equal to the rightmost step, you are already on the lower ramp, so the start of this lower ramp is either `mid` itself or somewhere to your left.

#### 3.2 Why the Brute-Force Approach Falls Short
A linear scan takes `O(N)` time.
A classic trap is comparing `nums[mid]` with `nums[left]` instead of `nums[right]`. Why does that fail?
Look at an unrotated array `[1, 2, 3, 4, 5]`: `nums[mid] (3) > nums[left] (1)`, and the minimum is on the **left**.
Now look at a rotated array `[3, 4, 5, 1, 2]`: `nums[mid] (5) > nums[left] (3)`, and the minimum is on the **right**.
`nums[mid] > nums[left]` is true in both cases, so comparing against `left` cannot tell them apart! Comparing against `nums[right]` is always unambiguous.

#### 3.3 The Key Insight & Why Comparing Against the Right End Never Lies
Compare `nums[mid]` against `nums[right]`:
- **Case 1 (`nums[mid] > nums[right]`):**
  Because the array is sorted and rotated, the only way `mid` can be larger than `right` is if the drop-off happens strictly to the right of `mid`. So `mid` and everything to its left can be thrown away: `left = mid + 1`.
- **Case 2 (`nums[mid] <= nums[right]`):**
  The segment `[mid, right]` is rising normally, which means the drop-off is not to the right of `mid`. The minimum could be `mid` itself or something to its left, so we keep `mid` in play: `right = mid` (not `mid - 1`!).

Because `left < right` is our loop condition, `left` and `right` squeeze together until `left == right`, landing right on the minimum element.

#### 3.4 How the Search Window & Pointers Work

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    S["🔍 Compare Mid vs Right<br/>nums["mid"] &gt; nums["right"]?"] -->|"Yes: Upper Ramp"| R["👉 Drop is to the Right<br/>left = mid + 1 (discard mid)"]
    S -->|"No: Lower Ramp"| L["👈 Min is at or Left of mid<br/>right = mid (keep mid)"]

    style S fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style R fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style L fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

#### 3.5 How the Algorithm Moves Step by Step
You initialize `left = 0` and `right = nums.Length - 1`, and loop while `left < right` (strictly less than, so you stop as soon as both pointers meet on a single element). On each step, compute `mid = left + (right - left) / 2`. If `nums[mid] > nums[right]`, `mid` is too high to be the minimum, so you advance `left = mid + 1`. Otherwise, `mid` could be the minimum, so you pull `right = mid`. When the loop finishes, `left` and `right` point to the same index, and you return `nums[left]`.

#### 3.6 Step-by-Step Dry Run
Trace input: `nums = [3, 4, 5, 1, 2]`

| Iteration | `left` | `right` | `mid` | `nums[mid]` | `nums[right]` | Comparison | Action |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Iter 1** | 0 | 4 | 2 | 5 | 2 | `5 > 2` | `left = mid + 1 = 3` |
| **Iter 2** | 3 | 4 | 3 | 1 | 2 | `1 <= 2` | `right = mid = 3` |
| **End** | 3 | 3 | — | — | — | `left == right` | Loop terminates. **Return `nums[3] = 1`** |

#### 3.7 Edge-Case Dry Runs
- **Unrotated array (`nums = [11, 13, 15, 17]`):** `nums[mid]` is always `<= nums[right]`, so `right` keeps shrinking down to `0` (`left == right == 0`) without any special-case check, returning `11`.
- **2-element rotated array (`nums = [2, 1]`):** `left = 0, right = 1, mid = 0`. `nums[0] (2) > nums[1] (1)` sets `left = 1`. Now `left == right == 1`, loop exits, returns `nums[1] = 1`.
- **Single-element array (`nums = [1]`):** `left = 0, right = 0`, loop condition `left < right` is immediately false, returns `nums[0] = 1`.
- **Rotated `n - 1` times (`nums = [2, 3, 4, 5, 1]`):** `mid = 2` (`4 > 1`) -> `left = 3`; `mid = 3` (`5 > 1`) -> `left = 4`. `left == right == 4`, returns `1`.

---

### 4. Approach, Pattern Recognition & Complexity

#### 4.1 Choosing the Right Approach & Spotting the Pattern
- **How to Spot This Pattern in an Unseen Interview:** Whenever you need the **minimum element**, **inflection point**, or **rotation count** in a rotated sorted array with unique elements in `O(log N)` time, use a `while (left < right)` loop comparing `nums[mid]` against `nums[right]`.
- **Approach 1 (Right-Boundary Squeeze `left < right`):** The cleanest, most bug-free template. It handles unrotated arrays naturally and never needs out-of-bounds checks for `mid + 1` or `mid - 1`.
- **Approach 2 (Adjacent Cliff Detection `left <= right`):** Looks directly for `nums[mid] > nums[mid + 1]`, which requires extra boundary guards and an upfront check for unrotated arrays.

#### 4.2 Putting the Algorithm Together
Validate that `nums` is non-empty, set `left = 0` and `right = nums.Length - 1`, and loop while `left < right`. Compare `nums[mid]` with `nums[right]`: move `left = mid + 1` when `nums[mid] > nums[right]`, and pull `right = mid` otherwise. Once `left` meets `right`, return `nums[left]`.

#### 4.3 Alternative Approaches
- **Adjacent Cliff Check:**
  Check `if (nums[mid] > nums[mid + 1]) return nums[mid + 1];`
  Requires checking `mid > 0` and `mid < n - 1` bounds, making it more error-prone than the right-boundary squeeze.

#### 4.4 Complexity & Trade-Off Breakdown

| Metric | Approach 1: Convergent Right-Squeeze (Optimal) | Approach 2: Adjacent Cliff Detection |
| :--- | :--- | :--- |
| **Time Complexity** | `O(log N)` | `O(log N)` |
| **Auxiliary Space** | `O(1)` | `O(1)` |
| **Output Space** | `O(1)` integer | `O(1)` integer |
| **Loop Condition** | `while (left < right)` | `while (left <= right)` |
| **0-Rotation Handling** | Handled natively without extra code | Requires upfront check `nums[0] <= nums[n-1]` |

#### 4.5 What to Say Out Loud (Interview Talk Track)
> *"To find the minimum in a rotated sorted array in `O(log N)` time, I'll compare `nums[mid]` against `nums[right]` inside a `while (left < right)` loop. Comparing against `left` is ambiguous on unrotated arrays, but comparing against `right` always tells us which side of the drop we're on: if `nums[mid] > nums[right]`, `mid` is on the upper ramp so the minimum is strictly to the right (`left = mid + 1`); otherwise `mid` is on the lower ramp so `mid` itself could be the minimum (`right = mid`). When `left == right`, we've pinpointed the minimum in `O(1)` space."*

---

### 5. Production C# & Python Implementations

#### Implementation 1: Convergent Range `left < right` (Optimal `O(log N)`)
```csharp
public class Solution
{
    public int FindMin(int[] nums)
    {
        // Boundary Defense: Array must not be null or empty
        if (nums == null || nums.Length == 0)
        {
            throw new ArgumentException("Input array must contain at least one element.");
        }

        int left = 0;
        int right = nums.Length - 1;

        // Invariant: Minimum element is always within [left, right]
        // Loop terminates when left == right, pinpointing the minimum element
        while (left < right)
        {
            int mid = left + (right - left) / 2;

            // Gate 1: If nums[mid] > nums[right], mid is on the upper ramp.
            // The inflection drop MUST occur to the right of mid.
            if (nums[mid] > nums[right])
            {
                left = mid + 1; // Discard mid and everything to the left
            }
            // Gate 2: nums[mid] <= nums[right], mid is on the lower ramp.
            // mid could be the minimum, or the minimum is to its left.
            else
            {
                right = mid; // Preserve mid as a candidate
            }
        }

        // 'left' and 'right' converge on the exact minimum element index
        return nums[left];
    }
}
```

#### Implementation 2: Inclusive `left <= right` with Adjacent Inflection Check
```csharp
public class SolutionAdjacentCheck
{
    public int FindMin(int[] nums)
    {
        if (nums.Length == 1) return nums[0];

        // If list is not rotated at all (or rotated n times)
        if (nums[0] < nums[nums.Length - 1]) return nums[0];

        int left = 0;
        int right = nums.Length - 1;

        while (left <= right)
        {
            int mid = left + (right - left) / 2;

            // Direct inflection check: element drops immediately after mid
            if (mid < nums.Length - 1 && nums[mid] > nums[mid + 1])
            {
                return nums[mid + 1];
            }

            // Direct inflection check: mid itself is the drop from mid - 1
            if (mid > 0 && nums[mid - 1] > nums[mid])
            {
                return nums[mid];
            }

            // Determine search direction
            if (nums[mid] > nums[0])
            {
                left = mid + 1;
            }
            else
            {
                right = mid - 1;
            }
        }

        return nums[0];
    }
}
```

#### Implementation 3: Idiomatic Python 3.11+ (`O(log N)` Convergent Squeeze)
```python
class Solution:
    def findMin(self, nums: list[int]) -> int:
        if not nums:
            raise ValueError("Input array must contain at least one element.")

        left, right = 0, len(nums) - 1

        # Converge until left == right, which pinpoints the minimum element
        while left < right:
            mid = left + (right - left) // 2

            if nums[mid] > nums[right]:
                # mid is on the upper ramp; the inflection drop is strictly to the right
                left = mid + 1
            else:
                # mid is on the lower ramp; mid itself could be the minimum
                right = mid

        return nums[left]
```

---

## 46. Koko Eating Bananas (LeetCode #875)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#binary-search-on-answer` `#monotonic-feasibility` |
| **LeetCode Link** | [Koko Eating Bananas](https://leetcode.com/problems/koko-eating-bananas/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Koko loves to eat bananas. There are `n` piles of bananas, the i-th pile has `piles[i]` bananas. The guards have gone and will come back in `h` hours. Koko can decide her bananas-per-hour eating speed of `k`. Each hour, she chooses some pile of bananas and eats `k` bananas from that pile. If the pile has less than `k` bananas, she eats all of them instead and will not eat any more bananas during this hour. Koko likes to eat slowly but still wants to finish eating all the bananas before the guards return. Return the minimum integer `k` such that she can eat all the bananas within `h` hours.
- **Key Constraints:**
  - `1 <= piles.Length <= 10^4`
  - `piles.Length <= h <= 10^9`
  - `1 <= piles[i] <= 10^9`

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Binary search on the monotonic answer space [1, max(piles)] to find the minimum feasible speed using a validation predicate function.
- **Sample 1:**
  - **Input:** `piles = [3, 6, 7, 11]`, `h = 8` => `4`
- **Sample 2:**
  - **Input:** `piles = [30, 11, 23, 4, 20]`, `h = 5` => `30`
- **Sample 3:**
  - **Input:** `piles = [30, 11, 23, 4, 20]`, `h = 6` => `23`

### 3. Intuition & Mental Model

#### 3.1 The Core Idea & Real-World Analogy
Think of an adjustable speed dial on a conveyor belt.
- At speed `k = 1` banana/hour, it takes forever and the guards catch Koko.
- At speed `k = max(piles)`, Koko finishes every pile in 1 hour each (`N` hours total). Since `h >= N`, that speed is always fast enough.

Notice that if you test every speed from `1` to `max(piles)`, the answer to "Can Koko finish in time?" forms a clean step function:
`[ False, False, ..., False, True, True, ..., True ]`
We are not searching inside the `piles` array at all—we are binary searching across the **range of possible speeds `[1, max(piles)]`** to find the very first `True`.

#### 3.2 Why the Brute-Force Approach Falls Short
A brute-force solution starts at `k = 1` and increments `k` by 1 until `CanFinish(k)` returns `true`:
```csharp
for (int k = 1; k <= maxPile; k++) {
    if (CanFinish(piles, k, h)) return k;
}
```
When `max(piles) = 10^9` and `N = 10^4`, that takes `10^9 * 10^4 = 10^13` operations—hours of runtime. Binary search cuts the `10^9` speed range down to `ceil(log_2 10^9)` ~ 30 checks, dropping total operations to `30 * 10^4` ~ `3 * 10^5` (under 2 milliseconds).

#### 3.3 The Key Insight & Ceiling Arithmetic
For a given speed `k`, the hours needed for pile `p` is `ceil(p / k)`, which we can compute in pure integer math without floating-point rounding bugs as:
`(p + k - 1) / k`
Summing this across all piles gives `totalHours`:
- **If `totalHours <= h`:** Speed `k` works! Any faster speed also works, but we want the **minimum** speed. So we record `optimalSpeed = midSpeed` and look for a slower speed on the left: `high = midSpeed - 1`.
- **If `totalHours > h`:** Speed `k` is too slow, and any slower speed will also fail. We must eat faster: `low = midSpeed + 1`.

**Watch out for 32-bit integer overflow:** Since `piles[i] <= 10^9` and `N <= 10^4`, `totalHours` can reach `10^13`, which overflows a 32-bit `int` (`~2 * 10^9`). Always type `totalHours` as `long` in C#.

#### 3.4 How the Search Window & Pointers Work

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    S["🔍 Test Speed midSpeed<br/>range [low, high]"] --> C{"⏱️ CanFinish(midSpeed)?"}
    C -->|"True: Feasible"| Y["✅ Save optimalSpeed = midSpeed<br/>high = midSpeed - 1 (Try Slower)"]
    C -->|"False: Too Slow"| N["⚡ low = midSpeed + 1 (Eat Faster)"]

    style S fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style C fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Y fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style N fill:#fce4ec,stroke:#c2185b,color:#880e4f
```

For `piles = [3, 6, 7, 11]` and `h = 8`, the yes/no check forms a monotonic step function:

| Speed `k` | `1` | `2` | `3` | `4` (Target) | `5` | `6` ... `11` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Feasible (`<= 8` hrs)?** | `False` | `False` | `False` | **`True`** | `True` | `True` |

- `low`: Minimum possible speed (`1`).
- `high`: Maximum necessary speed (`max(piles)`).
- `midSpeed`: Candidate speed tested on each iteration.

#### 3.5 How the Algorithm Moves Step by Step
First, scan `piles` to find `high = max(piles)`, and set `low = 1` and `optimalSpeed = high`. While `low <= high`, pick `midSpeed = low + (high - low) / 2` and ask `CanFinish(piles, midSpeed, h)` whether Koko can finish within `h` hours. Inside `CanFinish`, sum `(pile + (long)speed - 1) / speed` into a 64-bit `long`, returning `false` early if it ever exceeds `h`. If `CanFinish` returns `true`, save `optimalSpeed = midSpeed` and pull `high = midSpeed - 1` to test slower speeds; otherwise push `low = midSpeed + 1`. When the loop ends, return `optimalSpeed`.

#### 3.6 Step-by-Step Dry Run
Trace input: `piles = [3, 6, 7, 11]`, `h = 8` (max = 11)

| Iter | `low` | `high` | `midSpeed` | Hours Calculation: `ceil(p / k)` | Total Hours | `<= 8`? | Action |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | 1 | 11 | 6 | `ceil(3/6)=1, ceil(6/6)=1, ceil(7/6)=2, ceil(11/6)=2` | `1+1+2+2 = 6` | True | Feasible! `ans = 6, high = 5` |
| **2** | 1 | 5 | 3 | `ceil(3/3)=1, ceil(6/3)=2, ceil(7/3)=3, ceil(11/3)=4` | `1+2+3+4 = 10` | False | Too slow! `low = 4` |
| **3** | 4 | 5 | 4 | `ceil(3/4)=1, ceil(6/4)=2, ceil(7/4)=2, ceil(11/4)=3` | `1+2+2+3 = 8` | True | Feasible! `ans = 4, high = 3` |
| **End**| 4 | 3 | — | — | — | — | `low > high` => **Return `4`** |

#### 3.7 Edge-Case Dry Runs
- **`h == piles.Length` (`piles = [30, 11, 23, 4, 20]`, `h = 5`):** Since Koko can eat at most one pile per hour, she must finish every pile in 1 hour flat. Only `k >= 30` works, so `low` advances all the way up to `30` and returns `30`.
- **Single pile (`piles = [100]`, `h = 3`):** Speed `33` takes `ceil(100 / 33) = 4 > 3` (too slow), while `34` takes `ceil(100 / 34) = 3 <= 3` (works!). Returns `34`.
- **Huge piles causing 32-bit overflow (`piles = [10^9, 10^9, 10^9]`, `h = 10^9`):** At `speed = 1`, `totalHours = 3 * 10^9`, which overflows a 32-bit `int` to a negative number (making `totalHours <= h` falsely true!). Using `long` in C# prevents this bug.

---

### 4. Approach, Pattern Recognition & Complexity

#### 4.1 Choosing the Right Approach & Spotting the Pattern
- **How to Spot This Pattern in an Unseen Interview:** Identify **Binary Search on Answer Space** whenever:
  1. The problem asks for the **minimum** or **maximum** value of a parameter that satisfies a constraint ("minimum speed", "minimum capacity", "maximum distance").
  2. Checking whether a candidate value works takes fast linear/polynomial time (`O(N)` here).
  3. The check flips monotonically (`False ... False, True ... True` or vice versa).
- **Ceiling Division Trick:** Use `(pile + speed - 1) / speed` in pure integer math instead of floating-point `Math.Ceiling` to avoid precision issues.

#### 4.2 Putting the Algorithm Together
Find the upper bound `high = max(piles)` and start `low = 1`. Binary search over `[low, high]`, running the `O(N)` feasibility check `CanFinish` at each midpoint using a `long` accumulator with an early exit as soon as `totalHours > h`. Whenever `midSpeed` is feasible, record it and shrink `high = midSpeed - 1`; otherwise raise `low = midSpeed + 1`.

#### 4.3 Alternative Approaches
- **Convergent `low < high` Template:**
  Set `high = max(piles)`. Loop `while (low < high)`: if `CanFinish(mid)` then `high = mid`, else `low = mid + 1`. Return `low`.

#### 4.4 Complexity & Trade-Off Breakdown

| Metric | Binary Search on Answer Space (Optimal) | Linear Speed Search (Naive) |
| :--- | :--- | :--- |
| **Time Complexity** | `O(N * log(max(P)))` | `O(N * max(P))` |
| **Auxiliary Space** | `O(1)` | `O(1)` |
| **Output Space** | `O(1)` integer | `O(1)` integer |
| **Operations (`N=10^4, P=10^9`)** | `~ 3 * 10^5` (`< 2 ms`) | `~ 10^13` (Time Limit Exceeded) |
| **Integer Overflow Risk** | Defended via `long totalHours` | Vulnerable if accumulating `int` |

#### 4.5 What to Say Out Loud (Interview Talk Track)
> *"Instead of searching inside `piles`, I'll binary search on the answer space of eating speeds from `1` to `max(piles)`. If Koko can finish at speed `k`, she can also finish at any faster speed, so the feasibility check is monotonic. For any candidate speed `k`, I can compute total hours in `O(N)` time using integer ceiling division `(pile + k - 1) / k`, accumulating into a `long` so large piles don't overflow a 32-bit `int`. That gives `O(N log(max(P)))` time and `O(1)` space."*

---

### 5. Production C# & Python Implementations

#### Implementation 1: Binary Search on Answer with Ceiling Arithmetic (Optimal `O(1)` Space)
```csharp
public class Solution
{
    public int MinEatingSpeed(int[] piles, int h)
    {
        // Boundary check
        if (piles == null || piles.Length == 0) return 0;

        int low = 1; // Minimum possible eating speed
        int high = 0;

        // Determine the maximum pile size to establish upper search boundary
        foreach (int pile in piles)
        {
            if (pile > high)
            {
                high = pile;
            }
        }

        int optimalSpeed = high;

        // Invariant: Optimal speed lies within [low, high]
        while (low <= high)
        {
            int midSpeed = low + (high - low) / 2;

            // Gate: Check feasibility of midSpeed
            if (CanFinish(piles, midSpeed, h))
            {
                optimalSpeed = midSpeed; // Record viable speed candidate
                high = midSpeed - 1;     // Seek slower viable speed to the left
            }
            else
            {
                low = midSpeed + 1;      // Speed is too slow; must eat faster
            }
        }

        return optimalSpeed;
    }

    private static bool CanFinish(int[] piles, int speed, int maxHours)
    {
        long totalHours = 0; // 64-bit integer prevents arithmetic overflow

        foreach (int pile in piles)
        {
            // Integer ceiling formula: ceil(a / b) = (a + b - 1) / b
            totalHours += (pile + (long)speed - 1) / speed;

            // Early exit optimization: prune iteration if budget already exceeded
            if (totalHours > maxHours)
            {
                return false;
            }
        }

        return totalHours <= maxHours;
    }
}
```

#### Implementation 2: Convergent Lower Bound Template (`low < high`)
```csharp
public class SolutionConvergent
{
    public int MinEatingSpeed(int[] piles, int h)
    {
        int low = 1, high = 1;
        foreach (int p in piles) if (p > high) high = p;

        while (low < high)
        {
            int mid = low + (high - low) / 2;
            long hours = 0;
            foreach (int p in piles)
            {
                hours += (p + (long)mid - 1) / mid;
            }

            if (hours <= h)
            {
                high = mid; // Preserve mid as possible minimum
            }
            else
            {
                low = mid + 1; // Discard mid
            }
        }

        return low;
    }
}
```

#### Implementation 3: Idiomatic Python 3.11+ (`O(N log(max(P)))`)
```python
class Solution:
    def minEatingSpeed(self, piles: list[int], h: int) -> int:
        if not piles:
            return 0

        low, high = 1, max(piles)
        optimal_speed = high

        def can_finish(speed: int) -> bool:
            total_hours = 0
            for pile in piles:
                # Integer ceiling division avoids floating-point precision loss
                total_hours += (pile + speed - 1) // speed
                if total_hours > h:
                    return False  # Early exit once budget is exceeded
            return True

        while low <= high:
            mid_speed = low + (high - low) // 2
            if can_finish(mid_speed):
                optimal_speed = mid_speed  # Record valid candidate
                high = mid_speed - 1       # Try a slower eating speed
            else:
                low = mid_speed + 1        # Must eat faster

        return optimal_speed
```

---

## 47. Search a 2D Matrix (LeetCode #74)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | 🔥 High |
| **Pattern Tags** | `#binary-search` `#virtual-flattening` `#matrix-coordinate-mapping` |
| **LeetCode Link** | [Search a 2D Matrix](https://leetcode.com/problems/search-a-2d-matrix/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** You are given an m x n integer matrix `matrix` with the following two properties:
  1. Each row is sorted in non-decreasing order.
  2. The first integer of each row is greater than the last integer of the previous row.
  Given an integer `target`, return `true` if `target` is in `matrix` or `false` otherwise.
- **Strict Requirement:** You must write a solution in O(log(m x n)) time complexity.
- **Key Constraints:**
  - m == matrix.length
  - n == matrix[i].length
  - 1 <= m, n <= 100
  - -10^4 <= matrix[i][j], target <= 10^4

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Treat the m x n 2D matrix as a contiguous virtual 1D sorted array of length m x n. Map any virtual index k to 2D coordinates `(k / n, k % n)` in O(1) time to run standard binary search without allocating memory.
- **Sample 1:**
  - **Input:** `matrix = [[1,3,5,7],[10,11,16,20],[23,30,34,60]]`, `target = 3`
  - **Output:** `true`
- **Sample 2:**
  - **Input:** `matrix = [[1,3,5,7],[10,11,16,20],[23,30,34,60]]`, `target = 13`
  - **Output:** `false`

### 3. Intuition & Mental Model

#### 3.1 The Core Idea & Real-World Analogy
Imagine a book divided into `m` chapters, with exactly `n` sentences per chapter. Because sentence 1 of chapter 2 picks up right after the last sentence of chapter 1, the entire book is really **one continuous sorted list**. Even though it is laid out on a 2D grid, you can treat all `m * n` items as a single 1D strip. If someone asks for item `#7` in a grid with `4` items per row, you immediately know it lives at row `7 / 4 = 1` and column `7 % 4 = 3` (0-indexed).

#### 3.2 Why the Brute-Force Approach Falls Short
1. **Physical Flattening:** Allocating a brand-new 1D array of size `m * n` and copying every element takes `O(m * n)` time and `O(m * n)` extra memory—completely breaking the `O(log(m * n))` requirement.
2. **Row-by-Row Binary Search:** Running binary search on every row takes `O(m * log n)` time, which degrades to linear in `m` when the matrix is tall.

#### 3.3 The Key Insight & Mapping a 1D Index to a 2D Row and Column
A matrix with `m` rows and `n` columns has `m * n` elements indexed virtually from `0` to `m * n - 1`. Because each row is sorted and starts strictly higher than the previous row's end, that virtual 1D sequence is sorted from start to finish:
`for all k_1 < k_2, matrix[k_1 / n][k_1 % n] <= matrix[k_2 / n][k_2 % n]`

Whenever binary search picks a midpoint `mid` in `[0, m * n - 1]`, you translate it back to 2D coordinates in `O(1)` time with zero extra memory:
`row = mid / n`, `col = mid % n`, `val = matrix[row][col]`

From there, it is just standard binary search.

#### 3.4 How the Search Window & Pointers Work

For an `m = 3, n = 4` matrix (`12` elements indexed `0` to `11`):

| Matrix Row | Values | Virtual 1D Indices |
| :--- | :--- | :--- |
| **Row 0** | `[1, 3, 5, 7]` | `0, 1, 2, 3` |
| **Row 1** | `[10, 11, 16, 20]` | `4, 5, 6, 7` |
| **Row 2** | `[23, 30, 34, 60]` | `8, 9, 10, 11` |

1. **Step 1:** Treat the matrix as a single sorted 1D array of length `m * n = 12` with `left = 0`, `right = 11`.
2. **Step 2:** For `mid = 6`, project back to 2D coordinates in `O(1)` time: `row = 6 / 4 = 1`, `col = 6 % 4 = 2`.
3. **Step 3:** Read `matrix[1][2] = 16` without allocating any extra array.

- `left`: Virtual index `0`.
- `right`: Virtual index `m * n - 1`.
- `row = mid / n`, `col = mid % n`: `O(1)` projection from 1D space into 2D coordinates.

#### 3.5 How the Algorithm Moves Step by Step
After checking that the matrix is non-empty, you grab `m = matrix.Length` and `n = matrix[0].Length`, and set `left = 0` and `right = m * n - 1`. Inside a standard `while (left <= right)` loop, compute `mid = left + (right - left) / 2`, then map it to `midVal = matrix[mid / n][mid % n]`. If `midVal == target`, return `true`. If `midVal < target`, shift `left = mid + 1`; otherwise shift `right = mid - 1`. If the loop finishes without a match, return `false`.

#### 3.6 Step-by-Step Dry Run
Trace input: `matrix = [[1, 3, 5, 7], [10, 11, 16, 20], [23, 30, 34, 60]]`, `target = 3` (`m = 3, n = 4`)

| Iter | `left` | `right` | `mid` | `(row, col)` | `matrix[row][col]` | Comparison vs 3 | Action |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | 0 | 11 | 5 | `(5/4, 5%4) = (1, 1)` | 11 | `11 > 3` | `right = mid - 1 = 4` |
| **2** | 0 | 4 | 2 | `(2/4, 2%4) = (0, 2)` | 5 | `5 > 3` | `right = mid - 1 = 1` |
| **3** | 0 | 1 | 0 | `(0/4, 0%4) = (0, 0)` | 1 | `1 < 3` | `left = mid + 1 = 1` |
| **4** | 1 | 1 | 1 | `(1/4, 1%4) = (0, 1)` | 3 | `3 == 3` | **Match found! Return `true`** |

#### 3.7 Edge-Case Dry Runs
- **1x1 matrix (`matrix = [[5]]`, `target = 5` vs `target = 1`):** `m = 1, n = 1`, so `left = 0, right = 0, mid = 0`. `row = 0 / 1 = 0, col = 0 % 1 = 0`. Returns `true` for `5` and `false` for `1`.
- **Single-column matrix (`matrix = [[1], [3], [5]]`, `target = 3`):** `m = 3, n = 1`. At `mid = 1`, `row = 1 / 1 = 1, col = 1 % 1 = 0`, reading `matrix[1][0] = 3` -> returns `true`.
- **Target smaller than `matrix[0][0]` or larger than `matrix[m-1][n-1]`:** The search quickly collapses past `0` or `m * n - 1` and returns `false` without any out-of-bounds access.
- **Target falls between rows (`matrix = [[1, 3], [10, 12]]`, `target = 5`):** Virtual search checks `mid = 1` (`3 < 5` -> `left = 2`), then `mid = 2` (`10 > 5` -> `right = 1`), `left > right` exits and returns `false`.

---

### 4. Approach, Pattern Recognition & Complexity

#### 4.1 Choosing the Right Approach & Spotting the Pattern
- **How to Spot This Pattern in an Unseen Interview:** Whenever a 2D matrix is sorted **row-by-row AND each row's first element is greater than the previous row's last element**, you can virtually flatten it into a 1D sorted array using `row = mid / cols` and `col = mid % cols` to hit `O(log(m * n))` in one loop. *(Note: if rows and columns are sorted independently without the row-to-row continuity guarantee—as in LeetCode #240—use a staircase search from the top-right corner instead.)*
- **Approach 1 (Virtual 1D Coordinate Mapping):** Optimal `O(log(m * n))` time and `O(1)` space in a single clean loop.
- **Approach 2 (Two-Pass Binary Search):** First binary search column `0` to pick the row, then binary search within that row (`O(log m + log n) = O(log(m * n))`). Slightly more code, though it avoids `/` and `%` on every step.

#### 4.2 Putting the Algorithm Together
Check for null or empty rows/columns, grab `m` and `n`, and set `left = 0`, `right = m * n - 1`. Loop while `left <= right`, projecting `mid` to `(mid / n, mid % n)` on each iteration and comparing `matrix[row][col]` against `target` just like a 1D binary search. Return `true` on match or `false` if the loop exits.

#### 4.3 Alternative Approaches
- **Two-Pass Binary Search:**
  1. Pass 1: Search row boundaries to find the row where `matrix[r][0] <= target <= matrix[r][n-1]`.
  2. Pass 2: Standard binary search within that row.
  Total comparisons: `log_2 m + log_2 n = log_2(m * n)`. Same asymptotic complexity, but twice the code.

#### 4.4 Complexity & Trade-Off Breakdown

| Metric | Approach 1: Virtual 1D Mapping (Optimal) | Approach 2: Two-Pass (Row then Col) |
| :--- | :--- | :--- |
| **Time Complexity** | `O(log(m * n))` | `O(log m + log n) = O(log(m * n))` |
| **Auxiliary Space** | `O(1)` | `O(1)` |
| **Output Space** | `O(1)` boolean | `O(1)` boolean |
| **Loop Count** | Exactly 1 loop | 2 sequential loops |
| **Memory Allocations** | Zero | Zero |
| **Arithmetic Operations** | Uses `/` and `%` on each iteration | Standard 1D index addition |

#### 4.5 What to Say Out Loud (Interview Talk Track)
> *"Because every row is sorted and each row starts strictly greater than the previous row's end, the entire `m x n` matrix behaves like one contiguous sorted 1D array of length `m * n`. Instead of copying it into a new array—which would take `O(m * n)` time and space—I can run a single binary search over virtual indices `[0, m * n - 1]` and map any `mid` back to 2D coordinates with `row = mid / n` and `col = mid % n`. That gives `O(log(m * n))` time and `O(1)` space."*

---

### 5. Production C# & Python Implementations

#### Implementation 1: Virtual 1D Coordinate Mapping (Optimal `O(1)` Space)
```csharp
public class Solution
{
    public bool SearchMatrix(int[][] matrix, int target)
    {
        // Boundary Defense: Check for null or empty matrix
        if (matrix == null || matrix.Length == 0 || matrix[0].Length == 0)
        {
            return false;
        }

        int m = matrix.Length;
        int n = matrix[0].Length;

        int left = 0;
        int right = m * n - 1; // Virtual 1D upper bound

        // Invariant: Target resides in virtual range [left, right] if present
        while (left <= right)
        {
            int mid = left + (right - left) / 2;

            // Gate 1: O(1) Virtual 1D to 2D Coordinate Projection
            int row = mid / n;
            int col = mid % n;
            int midVal = matrix[row][col];

            // Gate 2: Binary search condition check
            if (midVal == target)
            {
                return true;
            }
            else if (midVal < target)
            {
                left = mid + 1; // Target lies in upper virtual half
            }
            else
            {
                right = mid - 1; // Target lies in lower virtual half
            }
        }

        // Virtual search space exhausted; target is absent
        return false;
    }
}
```

#### Implementation 2: Two-Pass Binary Search (Row Search + Column Search)
```csharp
public class SolutionTwoPass
{
    public bool SearchMatrix(int[][] matrix, int target)
    {
        if (matrix == null || matrix.Length == 0 || matrix[0].Length == 0) return false;

        int m = matrix.Length;
        int n = matrix[0].Length;

        // Pass 1: Binary search to find the correct row
        int top = 0;
        int bottom = m - 1;
        int targetRow = -1;

        while (top <= bottom)
        {
            int midRow = top + (bottom - top) / 2;

            if (target >= matrix[midRow][0] && target <= matrix[midRow][n - 1])
            {
                targetRow = midRow;
                break;
            }
            else if (target < matrix[midRow][0])
            {
                bottom = midRow - 1;
            }
            else
            {
                top = midRow + 1;
            }
        }

        if (targetRow == -1) return false; // Target outside matrix range

        // Pass 2: Binary search within the identified target row
        int left = 0;
        int right = n - 1;

        while (left <= right)
        {
            int mid = left + (right - left) / 2;

            if (matrix[targetRow][mid] == target) return true;
            else if (matrix[targetRow][mid] < target) left = mid + 1;
            else right = mid - 1;
        }

        return false;
    }
}
```

#### Implementation 3: Idiomatic Python 3.11+ (`O(log(m * n))` Time, `O(1)` Space)
```python
class Solution:
    def searchMatrix(self, matrix: list[list[int]], target: int) -> bool:
        if not matrix or not matrix[0]:
            return False

        rows, cols = len(matrix), len(matrix[0])
        left, right = 0, rows * cols - 1

        # Virtual 1D binary search over indices [0, rows * cols - 1]
        while left <= right:
            mid = left + (right - left) // 2
            # Project 1D virtual index back to 2D matrix coordinates
            row, col = divmod(mid, cols)
            mid_val = matrix[row][col]

            if mid_val == target:
                return True
            elif mid_val < target:
                left = mid + 1
            else:
                right = mid - 1

        return False
```
