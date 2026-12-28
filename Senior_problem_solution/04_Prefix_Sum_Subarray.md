# Phase 04: Prefix Sum & Subarray Patterns

> **Focus:** Cumulative Running States, Balance Points, Prefix Sum + HashMap (`P[j] - P[i-1] = K`), Kadane's Algorithm, Divide & Conquer Parallel Sums, and Immutable Range Queries.  
> **Source Curriculum:** [`Senior_dsa_question_list.md`](../Senior_dsa_question_list.md) — Phase 4 (Problems #19–#23)

### Phase 04 Pattern Selection Guide

```mermaid
flowchart TD
    Start["🔍 Subarray or Range Sum Problem"] --> Q1{"Static range queries<br/>["L, R"]?"}
    Q1 -->|"Yes"| A1["📌 1-Indexed Sentinel Prefix<br/>O(N) build, O(1) query (#303)"]
    Q1 -->|"No"| Q2{"Need max contiguous<br/>sum?"}
    Q2 -->|"Yes"| A2["⚡ Kadane's Greedy Reset<br/>O(N) time, O(1) space (#53)"]
    Q2 -->|"No"| Q3{"Count subarrays with<br/>sum == K (negatives allowed)?"}
    Q3 -->|"Yes"| A3["🗺️ Prefix Sum + HashMap<br/>P["i-1"] = P["j"] - K (#560)"]
    Q3 -->|"No"| Q4{"Find left == right<br/>balance index?"}
    Q4 -->|"Yes"| A4["⚖️ Total Sum Conservation<br/>right = total - left - nums["i"] (#724)"]
    Q4 -->|"No"| A5["📈 Running Prefix Sum<br/>P["i"] = P["i-1"] + nums["i"] (#1480)"]

    style Start fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style A1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style A2 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style A3 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style A4 fill:#e0f7fa,stroke:#00838f,color:#006064
    style A5 fill:#fce4ec,stroke:#c2185b,color:#880e4f
```

---

## 19. Running Sum of 1d Array (LeetCode #1480)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟢 Easy |
| **Priority** | ⚪ Reinforcement |
| **Pattern Tags** | `#prefix-sum` `#running-sum` `#array` `#in-place-vs-immutable` |
| **LeetCode Link** | [Running Sum of 1d Array](https://leetcode.com/problems/running-sum-of-1d-array/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given an array `nums`. We define a running sum of an array as `runningSum[i] = sum(nums[0..i])`. Return the running sum of `nums`.
- **Key Constraints:**
  - `1 <= nums.Length <= 1000`
  - `-10^6 <= nums[i] <= 10^6`
- **Senior Edge Cases to Defend:**
  - `nums.Length == 1`: Loop does not execute; immediately returns `[nums[0]]`.
  - Integer overflow: While 1000 x 10^6 = 10^9 safely fits within a standard 32-bit signed integer (`int.MaxValue` ~ 2.14 x 10^9), production streaming systems must defend against wider ranges using 64-bit accumulators if bounds expand.
  - Caller Side-Effects: Mutating `nums` in-place alters caller memory, which violates functional purity and thread safety in multi-threaded environments. Always clarify whether in-place mutation or immutable output allocation is desired.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Accumulate running prefix sums such that each element stores the cumulative sum from the origin up to its position: P[i] = P[i-1] + nums[i].
- **Sample 1:**
  - **Input:** `nums = [1, 2, 3, 4]`
  - **Running Calculations:** `[1, 1+2, 1+2+3, 1+2+3+4]`
  - **Output:** `[1, 3, 6, 10]`

### 3. Traversal Theory & Mental Model (How to Think About It)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine you and I are watching the odometer in a car driving down a highway. Each time the car finishes a new mile marker segment, the odometer does not drive back to mile zero and recount every segment from scratch. Instead, it simply takes the reading already on the dashboard and adds the latest segment's distance. That dashboard reading is our settled running state, and it lets us move forward in one simple step.

#### 3.2 The Naive Bottleneck & Redundant Computation
If we calculate each running sum from scratch, we end up doing a lot of repeated work:
`runningSum[i] = sum(nums[0..i])`
- For index `0`, we do 1 addition.
- For index `1`, we do 2 additions.
- For index `N - 1`, we do `N` additions.
- Total work: `1 + 2 + ... + N = N * (N + 1) / 2`, which is `O(N^2)`.
- Why is this wasteful? Because every single step re-adds `nums[0 .. i - 1]` from scratch, even though we already computed that exact sum one step earlier.

#### 3.3 The Breakthrough Insight & Why It Works
**Carry Forward the Previous Total:**
Every running sum is just the previous running sum plus the current number:
`runningSum[i] = runningSum[i - 1] + nums[i]` (for `i >= 1`), starting with `runningSum[0] = nums[0]`.
Because we already saved `runningSum[i - 1]`, computing the next element takes **one single addition**. That drops our total runtime from `O(N^2)` straight down to `O(N)`.

#### 3.4 How We Partition the Array as We Walk

| Region | Index Range | What It Represents |
| :--- | :--- | :--- |
| **Already Summed** | `0 ... i - 1` | Finished running sums (`result[j] = sum(0..j)`) |
| **Current Element** | `i` | The number we are adding right now using `result[i - 1] + nums[i]` |
| **Not Visited Yet** | `i + 1 ... N - 1` | Upcoming elements waiting in the array |

As our index `i` walks from `1` to `N - 1`, the "Already Summed" region grows by one cell on every step.

#### 3.5 Step-by-Step Decision Flow
1. **Start at index `0`:** Set `result[0] = nums[0]` because there is nothing before index `0` to add.
2. **Walk `i` from `1` to `N - 1`:** Grab the previous running sum `result[i - 1]` and add `nums[i]` to get `result[i]`.
3. **Finish:** Once `i` reaches `N`, every position holds its full running sum, so return `result`.

#### 3.6 Concrete Step-by-Step State Traces

**Happy Path:** `nums = [1, 2, 3, 4]`

| Step `i` | Raw Element `nums[i]` | Previous Sum `result[i-1]` | Computation | Stored `result[i]` | Meaning |
| :---: | :---: | :---: | :---: | :---: | :--- |
| **0** | `1` | — | Base assignment | `1` | Sum of `nums[0..0]` = 1 |
| **1** | `2` | `1` | `1 + 2` | `3` | Sum of `nums[0..1]` = 3 |
| **2** | `3` | `3` | `3 + 3` | `6` | Sum of `nums[0..2]` = 6 |
| **3** | `4` | `6` | `6 + 4` | `10` | Sum of `nums[0..3]` = 10 |

Final Output: `[1, 3, 6, 10]`.

**Edge Case — Single-Element Array:** `nums = [42]`

| Step `i` | Raw Element `nums[i]` | Action | Stored `result[i]` | Meaning |
| :---: | :---: | :--- | :---: | :--- |
| **0** | `42` | `result[0] = nums[0]` | `42` | Loop `for i in 1..N-1` does not run |

Final Output: `[42]`. (And if `nums` is empty `[]`, our guard clause returns `[]` immediately.)

#### 3.7 What to Say Out Loud (Interview Talk Track)
> *"A brute-force approach would recompute `sum(nums[0..i])` from scratch at each index `i`, which takes `O(N^2)` time because we keep re-adding the same prefix over and over. Instead, if we carry forward the previous running sum, each new position is just `result[i - 1] + nums[i]`, bringing us down to `O(N)` time. Before coding, I want to clarify one API detail: should I return a new array to keep the caller's input immutable, or is mutating `nums` in-place preferred to save memory?"*

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1 (New Array Allocation - Optimal for API Safety):** Allocates a fresh `int[N]` result array. Leaves the input buffer completely untouched. This is the required pattern in production microservices where parameters may be passed by reference or shared across async tasks.
- **Approach 2 (In-Place Mutation - Optimal for Memory Constraints):** Directly overwrites `nums[i] += nums[i-1]`. Zero additional allocations; O(1) auxiliary space. Use when embedded systems or high-frequency loops demand absolute zero GC pressure.

#### 4.2 Step-by-Step Natural Progression Flow
- **Step 1: Edge Validation:** If `nums` is null or empty, return empty array.
- **Step 2: Buffer Allocation:** Allocate `int[] result = new int[nums.Length]`.
- **Step 3: Base Initialization:** `result[0] = nums[0]`.
- **Step 4: Accumulation Loop:** Iterate i = 1 ... nums.Length - 1, setting `result[i] = result[i - 1] + nums[i]`.
- **Step 5: Return:** Return `result`.

#### 4.3 Alternative Approaches Analysis
- **SIMD / Vectorized Prefix Sum (Hillis-Steele):** Using SIMD vector instructions (`Vector<int>`), parallel prefix scans can achieve O(log N) parallel depth on GPU architectures. For standard sequential CPU execution (N <= 1000), standard linear scan is far simpler, perfectly cache-friendly, and outperforms vectorization setup overhead.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Dimension | Approach 1: Immutable Output Array | Approach 2: In-Place Mutation |
| :--- | :--- | :--- |
| **Time Complexity** | `O(N)` | `O(N)` |
| **Auxiliary Space** | `O(1)` (excluding output) | `O(1)` |
| **Output Space** | `O(N)` (new array allocated) | `O(1)` (input reused) |
| **Thread Safety** | Safe (pure function, no mutation) | Unsafe (mutates shared array) |
| **Cache Locality** | Sequential read and sequential write | Single sequential read-modify-write stream |
| **Streaming Suitability** | Yes | No (requires mutable array buffer) |

---

### 5. Production Implementations (C# & Python)

#### C# (.NET 8+)

```csharp
// ============================================================================
// HEADER ANCHOR BLOCK: Running Sum of 1d Array (#1480)
// Core Pattern: First-Order Prefix Sum Accumulation
// Target Complexity: O(N) Time, O(1) Auxiliary Space
// Key Invariant: result[i] = result[i - 1] + nums[i]
// ============================================================================

public class Solution
{
    // ------------------------------------------------------------------------
    // Approach 1: Immutable Result Allocation (Production Standard)
    // Preserves caller data integrity and enforces functional purity.
    // ------------------------------------------------------------------------
    public int[] RunningSum(int[] nums)
    {
        if (nums == null || nums.Length == 0)
        {
            return Array.Empty<int>();
        }

        int[] result = new int[nums.Length];

        // Base Case: Index 0 running sum is identically the first element
        result[0] = nums[0];

        // Inductive Step: Accumulate running total in single linear pass
        for (int i = 1; i < nums.Length; i++)
        {
            // Invariant: result[i - 1] contains the exact sum of nums[0 .. i - 1]
            result[i] = result[i - 1] + nums[i];
        }

        return result;
    }
}

// ----------------------------------------------------------------------------
// Approach 2: In-Place Memory Reuse (Embedded / Zero-GC Alternative)
// ----------------------------------------------------------------------------
public class SolutionInPlace
{
    public int[] RunningSum(int[] nums)
    {
        if (nums == null || nums.Length <= 1)
        {
            return nums ?? Array.Empty<int>();
        }

        // Directly accumulate into input buffer to achieve O(1) output space
        for (int i = 1; i < nums.Length; i++)
        {
            nums[i] += nums[i - 1];
        }

        return nums;
    }
}
```

#### Python (3.11+)

```python
# ============================================================================
# Running Sum of 1d Array (#1480)
# Core Pattern: First-Order Prefix Sum Accumulation
# Target Complexity: O(N) Time, O(1) Auxiliary Space (excluding output)
# Key Invariant: result[i] = result[i - 1] + nums[i]
# ============================================================================


class Solution:
    def running_sum(self, nums: list[int]) -> list[int]:
        """Immutable output allocation: preserves caller's input list."""
        if not nums:
            return []

        result = [0] * len(nums)
        # Base Case: Index 0 running sum equals the first element
        result[0] = nums[0]

        # Inductive Step: Accumulate running total in a single linear pass
        for i in range(1, len(nums)):
            # Invariant: result[i - 1] holds the exact sum of nums[0 .. i - 1]
            result[i] = result[i - 1] + nums[i]

        return result


class SolutionInPlace:
    def running_sum(self, nums: list[int]) -> list[int]:
        """In-place mutation: O(1) extra space when caller permits mutation."""
        if not nums or len(nums) <= 1:
            return nums

        for i in range(1, len(nums)):
            nums[i] += nums[i - 1]

        return nums
```

---

## 20. Find Pivot Index (LeetCode #724)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟢 Easy |
| **Priority** | 🔥 High |
| **Pattern Tags** | `#prefix-sum` `#balance-point` `#total-sum` `#algebraic-reduction` |
| **LeetCode Link** | [Find Pivot Index](https://leetcode.com/problems/find-pivot-index/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given an array of integers `nums`, calculate the pivot index of this array. The pivot index is the index where the sum of all the numbers strictly to the left of the index is equal to the sum of all the numbers strictly to the index's right. If no such index exists, return `-1`. If there are multiple pivot indices, you should return the **leftmost** pivot index.
- **Key Constraints:**
  - `1 <= nums.Length <= 10^4`
  - `-1000 <= nums[i] <= 1000`
- **Senior Edge Cases to Defend:**
  - Pivot at boundary index 0: Left sum is 0 by definition. If elements at 1 ... N-1 sum to 0, index 0 is a valid pivot.
  - Pivot at boundary index N - 1: Right sum is 0 by definition. If elements at 0 ... N-2 sum to 0, index N - 1 is a valid pivot.
  - Negative numbers: Because negative numbers mean running sums do not increase steadily, a binary search or two-pointer approach will fail—checking the exact left-versus-right sum balance (`leftSum == totalSum - leftSum - nums[i]`) is required.
  - Multiple valid pivot indices: Must return the first (leftmost) index encountered.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Exploit the conservation of total sum: rightSum = totalSum - leftSum - nums[i]. A pivot occurs when leftSum == rightSum.
- **Sample 1:**
  - **Input:** `nums = [1, 7, 3, 6, 5, 6]`
  - **Calculations:**
    - At index 3 (`nums[3] = 6`): leftSum = 1 + 7 + 3 = 11.
    - rightSum = 5 + 6 = 11.
  - **Output:** `3`

### 3. Traversal Theory & Mental Model (How to Think About It)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Picture a seesaw with weights placed along a beam, and you and I are looking for the exact spot to place the fulcrum so the beam balances level. Any weight sitting directly on top of the fulcrum doesn't tip the seesaw either way. Instead of re-weighing both sides from scratch at every candidate spot, we weigh the whole beam once up front. Then, as we test each spot `i`, we already know the left side's weight, so whatever isn't on the left or on the fulcrum *must* be on the right.

#### 3.2 The Naive Bottleneck & Redundant Computation
A brute-force scan tests each candidate index `i` in `[0, N - 1]`:
- Sum the left slice `nums[0 .. i - 1]` in `O(i)` time.
- Sum the right slice `nums[i + 1 .. N - 1]` in `O(N - i)` time.
- Compare the two sums.
- Total work: roughly `N^2` additions. For `N = 10^4`, that wastes around `10^8` operations re-summing the same slices over and over.

#### 3.3 The Breakthrough Insight & Why It Works
**Use the Total Sum to Find the Right Side in `O(1)`:**
Since every element in the array belongs to the left side, the pivot itself, or the right side:
`totalSum = leftSum + nums[i] + rightSum`
Rearranging that gives us the right side instantly:
`rightSum = totalSum - leftSum - nums[i]`
So after one quick pass to compute `totalSum`, we can walk from left to right tracking `leftSum` and check `leftSum == totalSum - leftSum - nums[i]` in **`O(1)` time** at every index.

#### 3.4 How We Partition the Array as We Walk

| Region | Index Range | What It Represents |
| :--- | :--- | :--- |
| **Left Side** | `0 ... i - 1` | Tracked in `leftSum` before we test index `i` |
| **Pivot Candidate** | `i` | Excluded from both sides (`nums[i]`) |
| **Right Side** | `i + 1 ... N - 1` | Computed in `O(1)` via `totalSum - leftSum - nums[i]` |

Pass 1 computes `totalSum`. Pass 2 walks `i` from `0` to `N - 1` and checks if the two sides match.

#### 3.5 Step-by-Step Decision Flow
1. **Compute the whole sum first:** `totalSum = sum(nums)`, and start with `leftSum = 0`.
2. **Test each index `i` from left to right:**
   - Check whether `leftSum == totalSum - leftSum - nums[i]`.
   - If it matches, return `i` right away (this guarantees we return the leftmost pivot).
   - Otherwise, add `nums[i]` to `leftSum` before stepping to `i + 1`.
3. **If we finish the loop:** No index balanced the array, so return `-1`.

#### 3.6 Concrete Step-by-Step State Traces

**Happy Path:** `nums = [1, 7, 3, 6, 5, 6]`, `totalSum = 28`.

| Index `i` | Element `nums[i]` | `leftSum` | `rightSum` (`28 - left - nums[i]`) | Balance Check (`left == right`) | Next `leftSum` |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **0** | `1` | `0` | `28 - 0 - 1 = 27` | `0 != 27` | `0 + 1 = 1` |
| **1** | `7` | `1` | `28 - 1 - 7 = 20` | `1 != 20` | `1 + 7 = 8` |
| **2** | `3` | `8` | `28 - 8 - 3 = 17` | `8 != 17` | `8 + 3 = 11` |
| **3** | `6` | `11` | `28 - 11 - 6 = 11` | **`11 == 11` (MATCH!)** | **Return `3`** |

**Edge Case 1 — Boundary Pivot at Index `0`:** `nums = [2, 1, -1]`, `totalSum = 2`.

| Index `i` | Element `nums[i]` | `leftSum` | `rightSum` (`2 - left - nums[i]`) | Balance Check (`left == right`) | Action |
| :---: | :---: | :---: | :---: | :---: | :--- |
| **0** | `2` | `0` | `2 - 0 - 2 = 0` | **`0 == 0` (MATCH!)** | **Return `0`** |

Notice how `leftSum` starts at `0` for index `0`, and the right side (`1 + (-1) = 0`) also equals `0`, so index `0` is caught immediately.

**Edge Case 2 — No Valid Pivot:** `nums = [1, 2, 3]`, `totalSum = 6`.

| Index `i` | Element `nums[i]` | `leftSum` | `rightSum` (`6 - left - nums[i]`) | Balance Check (`left == right`) | Next `leftSum` |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **0** | `1` | `0` | `6 - 0 - 1 = 5` | `0 != 5` | `1` |
| **1** | `2` | `1` | `6 - 1 - 2 = 3` | `1 != 3` | `3` |
| **2** | `3` | `3` | `6 - 3 - 3 = 0` | `3 != 0` | Loop ends -> **Return `-1`** |

#### 3.7 What to Say Out Loud (Interview Talk Track)
> *"The brute-force solution checks every index `i` and loops left and right to sum both sides, which is `O(N^2)`. Notice we can't use two pointers moving inward because negative numbers mean the sums aren't monotonic. Instead, if I compute `totalSum` once up front, then at any index `i` the right sum is just `totalSum - leftSum - nums[i]`. That lets me check the balance condition in `O(1)` per index for an `O(N)` time, `O(1)` space solution—and scanning left to right automatically returns the leftmost pivot."*

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1 (Two-Pass Constant-Space Scan - Optimal):** The industry-standard approach. Pass 1 aggregates `totalSum`; Pass 2 identifies the balance point. O(N) time, O(1) space.
- **Approach 2 (Prefix and Suffix Arrays):** Allocates `prefix[N]` and `suffix[N]`. While conceptually straightforward, it consumes 2N extra heap memory with zero performance gain over Approach 1.

#### 4.2 Step-by-Step Natural Progression Flow
- **Step 1: Input Validation:** Return `-1` if array is empty.
- **Step 2: Aggregate Total:** Sum all elements in `nums` into `totalSum`.
- **Step 3: Linear Balance Scan:** Initialize `leftSum = 0`. Iterate i = 0 ... N - 1.
  - Evaluate algebraic balance condition.
  - If equal, return i.
  - Add `nums[i]` to `leftSum`.
- **Step 4: Default Exit:** If no index satisfies the equation, return `-1`.

#### 4.3 Alternative Approaches Analysis
- **Two Pointers Inward:** An opposing two-pointer technique (L=0, R=N-1) moving toward each other fails because negative numbers destroy monotonicity (moving a pointer inward might increase or decrease the sum arbitrarily).

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Dimension | Approach 1: Two-Pass Scalar Balance (Optimal) | Approach 2: Prefix & Suffix Arrays |
| :--- | :--- | :--- |
| **Time Complexity** | `O(N)` (Pass 1: N, Pass 2: <= N) | `O(N)` (3 linear passes) |
| **Auxiliary Space** | `O(1)` (scalars on stack) | `O(N)` (two length-N arrays) |
| **Memory Access Pattern** | Sequential cache-line read | Multiple array passes, higher cache churn |
| **Negative Numbers Support** | Fully supported | Fully supported |
| **Streaming Suitability** | Requires 2 passes (bounded stream) | Requires 3 passes (bounded stream) |

---

### 5. Production Implementations (C# & Python)

#### C# (.NET 8+)

```csharp
// ============================================================================
// HEADER ANCHOR BLOCK: Find Pivot Index (#724)
// Core Pattern: Left-Right Balance Using Total Sum
// Target Complexity: O(N) Time, O(1) Auxiliary Space
// Key Invariant: rightSum = totalSum - leftSum - nums[i]
// ============================================================================

public class Solution
{
    public int PivotIndex(int[] nums)
    {
        // --------------------------------------------------------------------
        // Defensive Guard: Validate input existence
        // --------------------------------------------------------------------
        if (nums == null || nums.Length == 0)
        {
            return -1;
        }

        // --------------------------------------------------------------------
        // Pass 1: Pre-calculate total sum of the entire array
        // --------------------------------------------------------------------
        int totalSum = 0;
        foreach (int num in nums)
        {
            totalSum += num;
        }

        // --------------------------------------------------------------------
        // Pass 2: Evaluate balance point at each candidate index
        // Invariant: At index i, leftSum represents sum(nums[0 .. i - 1])
        // --------------------------------------------------------------------
        int leftSum = 0;
        for (int i = 0; i < nums.Length; i++)
        {
            // Since totalSum = leftSum + nums[i] + rightSum,
            // we get rightSum = totalSum - leftSum - nums[i] in O(1) time.
            if (leftSum == totalSum - leftSum - nums[i])
            {
                // Return immediately upon first discovery to satisfy the
                // leftmost pivot constraint mandated by the specification
                return i;
            }

            // Accumulate current element into leftSum before moving to next candidate
            leftSum += nums[i];
        }

        return -1;
    }
}
```

#### Python (3.11+)

```python
# ============================================================================
# Find Pivot Index (#724)
# Core Pattern: Left-Right Balance Using Total Sum
# Target Complexity: O(N) Time, O(1) Auxiliary Space
# Key Invariant: right_sum = total_sum - left_sum - nums[i]
# ============================================================================


class Solution:
    def pivot_index(self, nums: list[int]) -> int:
        if not nums:
            return -1

        # Pass 1: Pre-calculate the total sum of the entire list
        total_sum = sum(nums)
        left_sum = 0

        # Pass 2: Check balance at each candidate index from left to right
        for i, num in enumerate(nums):
            # total_sum = left_sum + num + right_sum
            if left_sum == total_sum - left_sum - num:
                # Returning immediately guarantees the leftmost pivot index
                return i

            left_sum += num

        return -1
```

---

## 21. Subarray Sum Equals K (LeetCode #560)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#prefix-sum` `#hash-map` `#complement-lookup` `#negative-numbers` |
| **LeetCode Link** | [Subarray Sum Equals K](https://leetcode.com/problems/subarray-sum-equals-k/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given an array of integers `nums` and an integer `k`, return the total number of subarrays whose sum equals to `k`. A subarray is a contiguous non-empty sequence of elements within an array.
- **Key Constraints:**
  - `1 <= nums.Length <= 2 * 10^4`
  - `-1000 <= nums[i] <= 1000`
  - `-10^7 <= k <= 10^7`
- **Senior Edge Cases & Critical Defenses:**
  - **Negative Numbers Invalidate Sliding Window:** A sliding window *cannot* solve this problem. In a sliding window, expanding right must monotonically increase the sum, and advancing left must monotonically decrease it. Negative values destroy this monotonicity completely: expanding can reduce the sum, and shrinking can increase it. A hash map of prefix sums is strictly necessary.
  - Subarrays starting at index 0: Subarrays of the form `nums[0..j]` have sum equal to P[j]. When P[j] = k, we need P[j] - k = 0. Hence, the prefix sum 0 must have an initial frequency of 1 (`prefixCounts[0] = 1`).
  - Target k = 0: Valid subarrays can cancel out internally (e.g. `[1, -1, 1, -1]`).
  - Hash map capacity pre-allocation: Allocating initial capacity `nums.Length + 1` prevents costly internal dictionary rehashing.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Use the prefix difference identity:
  Sum(m=i..j) nums[m] = P[j] - P[i-1] = k <=> P[i-1] = P[j] - k
- **Sample 1:**
  - **Input:** `nums = [1, 1, 1]`, `k = 2` => `2` (`[1, 1]` at indices `0..1` and `1..2`)
- **Sample 2 (Negative Numbers):**
  - **Input:** `nums = [1, -1, 1, -1]`, `k = 0` => `4`

### 3. Traversal Theory & Mental Model (How to Think About It)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Imagine you and I are hiking along a mountain trail that goes both up and down. At every milestone `j`, your altimeter shows your current cumulative elevation `P[j]`. We want to know how many earlier viewpoints `i - 1` were at an elevation exactly `k` meters below where we are standing right now (`P[j] - k`). Instead of turning around and hiking back to check every past milestone, you keep a small notebook of every elevation you've seen and how many times you've stood at it. Whenever you reach a new milestone, you just ask your notebook: *"How many times have I already seen elevation `currentSum - k`?"* That number tells you immediately how many valid trails end right here.

#### 3.2 The Naive Bottleneck & Redundant Computation
A brute-force scan checks every pair `(i, j)` with `0 <= i <= j < N`:
- Summing `nums[i..j]` from scratch takes `O(N^3)` total time.
- Even if we track a running sum in the inner loop, checking all pairs still takes `O(N^2)` time.
- For `N = 2 * 10^4`, `N^2 = 4 * 10^8` operations, which will time out in interviews and production systems.

#### 3.3 The Breakthrough Insight & Why It Works
**Turn a Subarray Sum Into a Past Prefix Lookup:**
Any contiguous subarray sum `nums[i .. j]` is just the difference between two running totals from the start:
`sum(nums[i .. j]) = P[j] - P[i - 1]`
We want that difference to equal `k`, which means:
`P[j] - P[i - 1] = k`  is the exact same question as  `P[i - 1] = P[j] - k`
So as we walk through the array with our running sum `currentSum`:
- Looking up `prefixCounts[currentSum - k]` tells us in **`O(1)` average time** how many earlier starting points form a valid subarray ending right here at `j`.
- **Don't forget the empty prefix:** We seed `prefixCounts[0] = 1` before the loop starts. That way, if `currentSum` itself equals `k` (meaning `currentSum - k == 0`), we count the subarray starting from index `0`.

#### 3.4 How We Partition the Array as We Walk

| Region | Index Range | What It Represents |
| :--- | :--- | :--- |
| **Seen Prefixes** | `0 ... i - 1` | Prefix sums `P[i-1]` already saved in `prefixCounts` |
| **Matching Subarray** | `i ... j` | Contiguous slice whose sum is `P[j] - P[i-1] == k` |
| **Not Visited Yet** | `j + 1 ... N - 1` | Elements ahead of our cursor `j` |

```mermaid
flowchart LR
    Step1["📥 Add nums["j"]<br/>to currentSum"] --> Step2["🧮 Compute<br/>target = currentSum - k"]
    Step2 --> Step3{"target in<br/>prefixCounts?"}
    Step3 -->|"✅ Yes"| Step4["➕ total +=<br/>prefixCounts["target"]"]
    Step3 -->|"❌ No"| Step5["📝 Record currentSum<br/>in prefixCounts"]
    Step4 --> Step5

    style Step1 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Step2 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style Step3 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Step4 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Step5 fill:#e0f7fa,stroke:#00838f,color:#006064
```

#### 3.5 Step-by-Step Decision Flow
1. **Seed the map:** Put `prefixCounts[0] = 1` in the hash map, and set `currentSum = 0`, `totalSubarrays = 0`.
2. **Walk `j` from `0` to `N - 1`:**
   - Add `nums[j]` to `currentSum`.
   - Check if `currentSum - k` is already in `prefixCounts`. If yes, add its count to `totalSubarrays`.
   - Add `1` to `prefixCounts[currentSum]` *after* the lookup (so when `k = 0`, a prefix doesn't match itself as an empty subarray).
3. **Finish:** Return `totalSubarrays`.

#### 3.6 Concrete Step-by-Step State Traces

**Happy Path:** `nums = [1, -1, 1, 1, 1]`, `k = 2`.  
Initial State: `prefixCounts = { 0: 1 }`, `totalSubarrays = 0`.

| Step `j` | Element `nums[j]` | `currentSum` | `targetPrefix` (`curr - 2`) | Matches in Map? | Count Added | `totalSubarrays` | Updated `prefixCounts` |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Init** | — | `0` | — | — | — | `0` | `{ 0:1 }` |
| **0** | `1` | `1` | `1 - 2 = -1` | No | `0` | `0` | `{ 0:1, 1:1 }` |
| **1** | `-1` | `0` | `0 - 2 = -2` | No | `0` | `0` | `{ 0:2, 1:1 }` |
| **2** | `1` | `1` | `1 - 2 = -1` | No | `0` | `0` | `{ 0:2, 1:2 }` |
| **3** | `1` | `2` | `2 - 2 = 0` | **Yes (`0` has count 2)** | `+2` | **`2`** | `{ 0:2, 1:2, 2:1 }` |
| **4** | `1` | `3` | `3 - 2 = 1` | **Yes (`1` has count 2)** | `+2` | **`4`** | `{ 0:2, 1:2, 2:1, 3:1 }` |

Final Result: `4` (`[1, -1, 1, 1]`, `[1, 1]` at `2..3`, `[-1, 1, 1, 1]`, and `[1, 1]` at `3..4`).

**Edge Case — `k = 0` with Cancelling Negatives:** `nums = [1, -1, 1]`, `k = 0`.  
Initial State: `prefixCounts = { 0: 1 }`, `totalSubarrays = 0`.

| Step `j` | Element `nums[j]` | `currentSum` | `targetPrefix` (`curr - 0`) | Matches in Map? | Count Added | `totalSubarrays` | Updated `prefixCounts` |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Init** | — | `0` | — | — | — | `0` | `{ 0:1 }` |
| **0** | `1` | `1` | `1` | No | `0` | `0` | `{ 0:1, 1:1 }` |
| **1** | `-1` | `0` | `0` | **Yes (`0` has count 1)** | `+1` | **`1`** | `{ 0:2, 1:1 }` |
| **2** | `1` | `1` | `1` | **Yes (`1` has count 1)** | `+1` | **`2`** | `{ 0:2, 1:2 }` |

Final Result: `2` (`[1, -1]` at `0..1` and `[-1, 1]` at `1..2`). Notice how looking up *before* inserting `currentSum` prevents an element from matching itself as a zero-length subarray when `k = 0`.

#### 3.7 What to Say Out Loud (Interview Talk Track)
> *"Checking all `(i, j)` pairs takes `O(N^2)` time. My first thought for subarray sums is usually a sliding window, but `nums` can contain negative numbers, which breaks monotonicity—expanding the window might shrink the sum, and shrinking might grow it. Instead, I can rewrite `sum(i..j) == k` as `prefix[j] - prefix[i - 1] == k`, or `prefix[i - 1] == prefix[j] - k`. If I keep a hash map of how many times each prefix sum has appeared so far (seeded with `{0: 1}` for subarrays starting at index `0`), I can count all valid subarrays ending at each index in `O(1)` average time, giving `O(N)` time and `O(N)` space."*

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1 (Prefix Sum + HashMap - Optimal):** The only viable linear solution for arrays with arbitrary (positive, zero, and negative) numbers. O(N) time, O(N) space.
- **Why Not Sliding Window?** Monotonicity is violated. Mentioning this distinction in senior engineering interviews proves deep structural mastery.

#### 4.2 Step-by-Step Natural Progression Flow
- **Step 1: Input Validation:** Return 0 if array is null or empty.
- **Step 2: Dictionary Setup:** Create a `Dictionary<int, int>` with initial capacity `nums.Length + 1`. Insert seed entry `prefixCounts[0] = 1`.
- **Step 3: Linear Exploration:** Loop through each number in `nums`.
  - Add to `currentSum`.
  - Check for `currentSum - k` in dictionary; add matching occurrences to `totalSubarrays`.
  - Increment frequency of `currentSum` in dictionary.
- **Step 4: Return:** Return `totalSubarrays`.

#### 4.3 Alternative Approaches Analysis
- **Cumulative Prefix Array with Double Loop:** Build prefix array `P` of length N + 1. Iterate all i < j, checking if P[j] - P[i] == k. Time: O(N^2), Space: O(N). Useful only if memory is extremely constrained and hashing overhead cannot be tolerated, but unacceptable for large inputs.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Dimension | Approach 1: Prefix Sum + HashMap (Optimal) | Approach 2: Prefix Array Brute-Force |
| :--- | :--- | :--- |
| **Time Complexity** | `O(N)` average, `O(N^2)` worst-case hash collisions | `O(N^2)` deterministic |
| **Auxiliary Space** | `O(N)` (stores up to N + 1 unique prefix sums) | `O(N)` (stores N + 1 integers) |
| **Dictionary Overhead** | Boxing-free primitive types (`<int, int>`) | Zero hashing overhead |
| **Negative Value Handling**| Fully supported | Fully supported |
| **Streaming Suitability** | Yes (can run continuously on unbounded streams) | No |

---

### 5. Production Implementations (C# & Python)

#### C# (.NET 8+)

```csharp
// ============================================================================
// HEADER ANCHOR BLOCK: Subarray Sum Equals K (#560)
// Core Pattern: Prefix Sum Difference with Hash Complement Lookup
// Target Complexity: O(N) Time, O(N) Auxiliary Space
// Key Invariant: P[j] - P[i-1] = k <=> P[i-1] = P[j] - k
// ============================================================================

public class Solution
{
    public int SubarraySum(int[] nums, int k)
    {
        // --------------------------------------------------------------------
        // Defensive Guard: Validate input existence
        // --------------------------------------------------------------------
        if (nums == null || nums.Length == 0)
        {
            return 0;
        }

        // --------------------------------------------------------------------
        // Pre-allocate Dictionary capacity to avoid dynamic rehashing during growth.
        // Map stores: { prefixSum : numberOfTimesEncounteredSoFar }
        // --------------------------------------------------------------------
        var prefixCounts = new Dictionary<int, int>(capacity: nums.Length + 1);

        // Crucial Base Invariant:
        // A prefix sum of 0 has occurred exactly once before processing index 0
        // (representing the empty subarray prefix). This ensures subarrays starting
        // at index 0 whose sum equals k (currentSum - k == 0) are correctly tallied.
        prefixCounts[0] = 1;

        int currentSum = 0;
        int totalSubarrays = 0;

        // --------------------------------------------------------------------
        // Single Pass Traversal: Update running sum and query complement
        // --------------------------------------------------------------------
        foreach (int num in nums)
        {
            currentSum += num;

            // Algebraic identity:
            // currentSum - targetPrefix = k => targetPrefix = currentSum - k
            int targetPrefix = currentSum - k;

            // Check if complement prefix sum exists in our historical ledger
            if (prefixCounts.TryGetValue(targetPrefix, out int matchingCount))
            {
                totalSubarrays += matchingCount;
            }

            // Register current prefix sum into the ledger
            // CollectionsMarshal.GetValueRefOrAddDefault could be used in .NET 6+
            // for zero-lookup insertion, but GetValueOrDefault is universally portable.
            prefixCounts[currentSum] = prefixCounts.GetValueOrDefault(currentSum, 0) + 1;
        }

        return totalSubarrays;
    }
}
```

#### Python (3.11+)

```python
# ============================================================================
# Subarray Sum Equals K (#560)
# Core Pattern: Prefix Sum Difference with Hash Complement Lookup
# Target Complexity: O(N) Time, O(N) Auxiliary Space
# Key Invariant: P[j] - P[i-1] = k <=> P[i-1] = P[j] - k
# ============================================================================

from collections import defaultdict


class Solution:
    def subarray_sum(self, nums: list[int], k: int) -> int:
        if not nums:
            return 0

        # Base Invariant: An empty prefix sum of 0 has occurred once before index 0
        # so subarrays starting at index 0 with sum == k are counted properly.
        prefix_counts: dict[int, int] = defaultdict(int)
        prefix_counts[0] = 1

        current_sum = 0
        total_subarrays = 0

        for num in nums:
            current_sum += num

            # Look up how many historical prefixes equal current_sum - k
            target_prefix = current_sum - k
            total_subarrays += prefix_counts[target_prefix]

            # Record current_sum after the lookup so a zero-length subarray is never counted
            prefix_counts[current_sum] += 1

        return total_subarrays
```

---

## 22. Maximum Subarray (LeetCode #53)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#kadanes-algorithm` `#dynamic-programming` `#divide-and-conquer` `#greedy-reset` |
| **LeetCode Link** | [Maximum Subarray](https://leetcode.com/problems/maximum-subarray/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given an integer array `nums`, find the subarray with the largest sum, and return its sum.
- **Key Constraints:**
  - `1 <= nums.Length <= 10^5`
  - `-10^4 <= nums[i] <= 10^4`
- **Senior Edge Cases to Defend:**
  - All negative numbers (e.g. `nums = [-5, -2, -8, -1]`): Returning `0` is a catastrophic failure. The answer must be `-1` (the single maximum negative element). `currentMax` and `globalMax` must be initialized strictly to `nums[0]`.
  - Single element array (e.g. `nums = [-10]`): Loop should not iterate; return `nums[0]`.
  - Very large sums: Max sum could reach 10^5 x 10^4 = 10^9, which safely fits within a 32-bit signed integer (`int`), but accumulators should be tracked cleanly without overflow risk.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** At each element, decide whether to extend the previous running subarray or discard it and start fresh, capturing the maximum contiguous sum in O(N) time.
- **Sample 1:**
  - **Input:** `nums = [-2, 1, -3, 4, -1, 2, 1, -5, 4]`
  - **Optimal Subarray:** `[4, -1, 2, 1]`
  - **Output:** `6`

### 3. Traversal Theory & Mental Model (How to Think About It)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Think about managing a day-by-day investment portfolio. Each day brings either a profit or a loss. If the total balance of your current streak ever drops below zero, that streak has become dead weight—carrying a negative balance into tomorrow will only drag down whatever gains tomorrow brings. The smartest move is to walk away from the losing streak, reset your balance to zero, and start fresh with today's number.

#### 3.2 The Naive Bottleneck & Redundant Computation
A brute-force scan tries every possible subarray `[i .. j]`:
- Re-summing each subarray takes `O(N^3)` time, and even keeping a running sum in the inner loop takes `O(N^2)` time.
- For `N = 10^5`, `N^2 = 10^10` operations, which will time out immediately.

#### 3.3 The Breakthrough Insight & Why It Works
**Extend the Current Streak or Start Fresh (Kadane's Algorithm):**
At each index `i`, ask yourself one simple question: *"Is the best subarray ending right here better if I extend my previous streak, or if I start a brand-new subarray at `nums[i]`?"*
`currentMax = max(nums[i], currentMax + nums[i])`
If `currentMax` before `nums[i]` was negative, adding it to `nums[i]` can only make `nums[i]` smaller—so we drop the negative streak and start fresh at `nums[i]`. If it was `>= 0`, extending it helps (or at worst leaves it unchanged). Because we only ever need the previous step's `currentMax` and the best `globalMax` seen so far, we get `O(N)` time and **`O(1)` space**.

#### 3.4 How We Partition the Array as We Walk

| Region | Index Range | What It Represents |
| :--- | :--- | :--- |
| **Previous Streak** | `0 ... i - 1` | Summarized in `currentMax` (dropped if `< 0`) |
| **Current Element** | `i` | Either extends `currentMax` or starts a fresh subarray |
| **Not Visited Yet** | `i + 1 ... N - 1` | Remaining elements ahead of us |

```mermaid
flowchart TD
    Next["📥 Inspect nums["i"]"] --> Check{"currentMax &lt; 0?"}
    Check -->|"✅ Yes (Negative Debt)"| Reset["🔄 Reset: currentMax = nums["i"]"]
    Check -->|"❌ No (Asset &gt;= 0)"| Extend["➕ Extend: currentMax += nums["i"]"]
    Reset --> Global["🎯 globalMax = max(globalMax, currentMax)"]
    Extend --> Global

    style Next fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Check fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Reset fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style Extend fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Global fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
```

#### 3.5 Step-by-Step Decision Flow
1. **Start with index `0`:** Set `currentMax = nums[0]` and `globalMax = nums[0]` (never `0`, so all-negative arrays still work).
2. **Walk `i` from `1` to `N - 1`:**
   - Update `currentMax = max(nums[i], currentMax + nums[i])`.
   - Update `globalMax = max(globalMax, currentMax)`.
3. **Finish:** Return `globalMax`.

#### 3.6 Concrete Step-by-Step State Traces

**Happy Path:** `nums = [-2, 1, -3, 4, -1, 2, 1, -5, 4]`.

| `i` | `nums[i]` | Start Fresh (`nums[i]`) | Extend (`curr + nums[i]`) | `currentMax` | `globalMax` | Why |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **0** | `-2` | `-2` | — | `-2` | `-2` | Initialize both to `nums[0]` |
| **1** | `1` | `1` | `-2 + 1 = -1` | **`1`** | **`1`** | Drop negative streak (`-2`); start fresh |
| **2** | `-3` | `-3` | `1 + (-3) = -2` | **`-2`** | `1` | Extend (`-2 > -3`) |
| **3** | `4` | `4` | `-2 + 4 = 2` | **`4`** | **`4`** | Drop negative streak (`-2`); start fresh |
| **4** | `-1` | `-1` | `4 + (-1) = 3` | **`3`** | `4` | Extend (`3 > -1`) |
| **5** | `2` | `2` | `3 + 2 = 5` | **`5`** | **`5`** | Extend (`5 > 2`) |
| **6** | `1` | `1` | `5 + 1 = 6` | **`6`** | **`6`** | Extend (`6 > 1`) |
| **7** | `-5` | `-5` | `6 + (-5) = 1` | **`1`** | `6` | Extend (`1 > -5`) |
| **8** | `4` | `4` | `1 + 4 = 5` | **`5`** | `6` | Extend (`5 > 4`) |

Final Maximum Subarray Sum: `6` (subarray `[4, -1, 2, 1]`).

**Edge Case — All-Negative Input:** `nums = [-5, -2, -8, -1]`.

| `i` | `nums[i]` | Start Fresh (`nums[i]`) | Extend (`curr + nums[i]`) | `currentMax` | `globalMax` | Why |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **0** | `-5` | `-5` | — | `-5` | `-5` | Initialize to `nums[0]` (not `0`!) |
| **1** | `-2` | `-2` | `-5 + (-2) = -7` | **`-2`** | **`-2`** | Drop `-5`; `-2` is a better single element |
| **2** | `-8` | `-8` | `-2 + (-8) = -10` | **`-8`** | `-2` | Drop `-2`; `-8 > -10`, `globalMax` stays `-2` |
| **3** | `-1` | `-1` | `-8 + (-1) = -9` | **`-1`** | **`-1`** | Drop `-8`; `-1` beats `-2` |

Final Maximum Subarray Sum: `-1`. If we had initialized `globalMax` to `0`, we would have wrongly returned `0` for an array with no non-negative elements.

#### 3.7 What to Say Out Loud (Interview Talk Track)
> *"Checking every subarray takes `O(N^2)` time. To get to `O(N)`, I'll track the best subarray sum ending at the current index (`currentMax`). Whenever `currentMax` goes negative, carrying it forward only hurts the next element, so I reset it to `nums[i]`—otherwise I extend it by adding `nums[i]`. I'll initialize both `currentMax` and `globalMax` to `nums[0]` so all-negative arrays still return the largest single element instead of `0`. That gives `O(N)` time and `O(1)` space."*

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Approach 1 (Kadane's Algorithm - Optimal for Single-Core):** O(N) time, O(1) space. Strict sequential traversal with optimal CPU cache utilization.
- **Approach 2 (Divide & Conquer - Segment Tree Merge):** Recursively splits the array into halves. Merges segments by computing 4 attributes: `TotalSum`, `LeftMax`, `RightMax`, and `MaxSubSum`.
  - **Why Learn Divide & Conquer?** Kadane's algorithm is fundamentally sequential and cannot be parallelized easily across a cluster of 1,000 machines. The Divide and Conquer approach allows MapReduce and GPU architectures to compute maximum subarrays across massive distributed datasets in parallel O(log N) time.

#### 4.2 Step-by-Step Natural Progression Flow
- **Step 1: Input Validation:** Guard against empty array.
- **Step 2: Initialize States:** Set `currentMax` and `globalMax` to `nums[0]`.
- **Step 3: Exploration Loop:** Iterate i = 1 ... N - 1.
  - Update `currentMax = Math.Max(nums[i], currentMax + nums[i])`.
  - Update `globalMax = Math.Max(globalMax, currentMax)`.
- **Step 4: Return:** Return `globalMax`.

#### 4.3 Alternative Approaches Analysis
- **Divide and Conquer Segment Tree Formulation:**
  For any segment [L, R] with midpoint M:
  MaxSubSum = max(LeftSubSum, RightSubSum, Left.RightMax + Right.LeftMax)
  Recurrence: T(N) = 2T(N/2) + O(1) => O(N) time by Master Theorem. Stack space: O(log N).

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Dimension | Approach 1: Kadane's Algorithm (Optimal) | Approach 2: Divide & Conquer (Parallelizable) |
| :--- | :--- | :--- |
| **Time Complexity** | `O(N)` strictly linear | `O(N)` sequential (O(log N) parallel depth) |
| **Auxiliary Space** | `O(1)` strictly scalar | `O(log N)` recursion stack |
| **Distributed / Parallel** | No (inherently sequential state) | Yes (ideal for multi-threaded / MapReduce) |
| **Cache Locality** | Sequential memory stream | Tree-based memory access |
| **In-Place Mutability** | Read-only | Read-only |

---

### 5. Production Implementations (C# & Python)

#### C# (.NET 8+)

```csharp
// ============================================================================
// HEADER ANCHOR BLOCK: Maximum Subarray (#53)
// Core Pattern: Kadane's Algorithm & Divide and Conquer Segment Merge
// Target Complexity: O(N) Time, O(1) Auxiliary Space
// Key Invariant: currentMax[i] = max(nums[i], currentMax[i-1] + nums[i])
// ============================================================================

public class Solution
{
    // ------------------------------------------------------------------------
    // Approach 1: Kadane's Algorithm (Production Optimal O(N) Time, O(1) Space)
    // ------------------------------------------------------------------------
    public int MaxSubArray(int[] nums)
    {
        // Guard clause: Defend against invalid empty or null arrays
        if (nums == null || nums.Length == 0)
        {
            throw new ArgumentException("Array cannot be null or empty.", nameof(nums));
        }

        // Initialize strictly to nums[0] to correctly handle arrays of all negative numbers
        int currentMax = nums[0];
        int globalMax = nums[0];

        // Linear sweep: Decide at each element whether to extend or reset
        for (int i = 1; i < nums.Length; i++)
        {
            // Invariant:
            // If currentMax is negative, adding it to nums[i] makes the sum smaller
            // than nums[i] alone. Hence, reset to nums[i].
            // If currentMax >= 0, extend it by adding nums[i].
            currentMax = Math.Max(nums[i], currentMax + nums[i]);

            // Track the maximum contiguous sum observed across all examined prefixes
            if (currentMax > globalMax)
            {
                globalMax = currentMax;
            }
        }

        return globalMax;
    }
}

// ----------------------------------------------------------------------------
// Approach 2: Divide and Conquer (Parallel Segment Tree Merge Pattern)
// Used in high-performance distributed systems (MapReduce / GPU parallelism)
// ----------------------------------------------------------------------------
public class SolutionDivideAndConquer
{
    // Segment metadata representing range properties
    private readonly struct Segment
    {
        public readonly int TotalSum;
        public readonly int LeftMax;
        public readonly int RightMax;
        public readonly int MaxSubSum;

        public Segment(int totalSum, int leftMax, int rightMax, int maxSubSum)
        {
            TotalSum = totalSum;
            LeftMax = leftMax;
            RightMax = rightMax;
            MaxSubSum = maxSubSum;
        }
    }

    public int MaxSubArray(int[] nums)
    {
        if (nums == null || nums.Length == 0) return 0;
        return Divide(nums, 0, nums.Length - 1).MaxSubSum;
    }

    private static Segment Divide(int[] nums, int left, int right)
    {
        // Base Case: Single element leaf segment
        if (left == right)
        {
            int val = nums[left];
            return new Segment(val, val, val, val);
        }

        int mid = left + (right - left) / 2;

        // Conquer: Recursively solve left and right halves (can be parallelized across threads)
        Segment leftSeg = Divide(nums, left, mid);
        Segment rightSeg = Divide(nums, mid + 1, right);

        // Combine: Merge segment properties in O(1)
        int totalSum = leftSeg.TotalSum + rightSeg.TotalSum;
        int leftMax = Math.Max(leftSeg.LeftMax, leftSeg.TotalSum + rightSeg.LeftMax);
        int rightMax = Math.Max(rightSeg.RightMax, rightSeg.TotalSum + leftSeg.RightMax);

        // Best subarray is either entirely in left, entirely in right, or spans across the midpoint
        int maxSubSum = Math.Max(
            Math.Max(leftSeg.MaxSubSum, rightSeg.MaxSubSum),
            leftSeg.RightMax + rightSeg.LeftMax
        );

        return new Segment(totalSum, leftMax, rightMax, maxSubSum);
    }
}
```

#### Python (3.11+)

```python
# ============================================================================
# Maximum Subarray (#53)
# Core Pattern: Kadane's Algorithm & Divide and Conquer Segment Merge
# Target Complexity: O(N) Time, O(1) Auxiliary Space
# Key Invariant: current_max = max(nums[i], current_max + nums[i])
# ============================================================================

from dataclasses import dataclass


class Solution:
    def max_sub_array(self, nums: list[int]) -> int:
        """Kadane's Algorithm: O(N) time, O(1) space."""
        if not nums:
            raise ValueError("Input list cannot be empty.")

        # Initialize to nums[0] so all-negative inputs return the largest negative value
        current_max = nums[0]
        global_max = nums[0]

        for num in nums[1:]:
            # Discard negative prior streak if it drags down the current element
            current_max = max(num, current_max + num)
            if current_max > global_max:
                global_max = current_max

        return global_max


@dataclass(frozen=True, slots=True)
class _Segment:
    total_sum: int
    left_max: int
    right_max: int
    max_sub_sum: int


class SolutionDivideAndConquer:
    def max_sub_array(self, nums: list[int]) -> int:
        """Divide and Conquer segment merge: O(N) time, O(log N) recursion stack."""
        if not nums:
            return 0
        return self._divide(nums, 0, len(nums) - 1).max_sub_sum

    def _divide(self, nums: list[int], left: int, right: int) -> _Segment:
        if left == right:
            val = nums[left]
            return _Segment(val, val, val, val)

        mid = left + (right - left) // 2
        left_seg = self._divide(nums, left, mid)
        right_seg = self._divide(nums, mid + 1, right)

        total_sum = left_seg.total_sum + right_seg.total_sum
        left_max = max(left_seg.left_max, left_seg.total_sum + right_seg.left_max)
        right_max = max(right_seg.right_max, right_seg.total_sum + left_seg.right_max)
        max_sub_sum = max(
            left_seg.max_sub_sum,
            right_seg.max_sub_sum,
            left_seg.right_max + right_seg.left_max,
        )

        return _Segment(total_sum, left_max, right_max, max_sub_sum)
```

---

## 23. Range Sum Query — Immutable (LeetCode #303)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟢 Easy |
| **Priority** | ⚪ Reinforcement |
| **Pattern Tags** | `#prefix-sum` `#range-queries` `#precomputation` `#sentinel-indexing` |
| **LeetCode Link** | [Range Sum Query - Immutable](https://leetcode.com/problems/range-sum-query-immutable/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given an integer array `nums`, handle multiple queries of the following type: Calculate the sum of the elements of `nums` between indices `left` and `right` inclusive where `left <= right`. Implement the `NumArray` class:
  - `NumArray(int[] nums)`: Initializes the object with the integer array `nums`.
  - `int SumRange(int left, int right)`: Returns the sum of the elements of `nums` between indices `left` and `right` inclusive (i.e. `nums[left] + nums[left + 1] + ... + nums[right]`).
- **Key Constraints:**
  - `1 <= nums.Length <= 10^4`
  - `-10^5 <= nums[i] <= 10^5`
  - `0 <= left <= right < nums.Length`
  - At most 10^4 calls will be made to `SumRange`.
- **Senior Edge Cases to Defend:**
  - left = 0: Query spans from the very beginning of the array. Without a 1-indexed sentinel, this requires a branch (`if (left == 0) return prefix[right];`).
  - left = right: Single-element range query; must return `nums[left]`.
  - Repeated high-throughput queries: 10^4 queries against 10^4 elements must execute in microseconds, forbidding any per-query looping.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** Precompute a 1-indexed prefix sum array of size N + 1. Any range query [left, right] evaluates in strictly O(1) arithmetic via `prefix[right + 1] - prefix[left]`.
- **Sample 1:**
  - `nums = [-2, 0, 3, -5, 2, -1]`
  - `SumRange(0, 2)`: (-2) + 0 + 3 = 1
  - `SumRange(2, 5)`: 3 + (-5) + 2 + (-1) = -1
  - `SumRange(0, 5)`: (-2) + 0 + 3 + (-5) + 2 + (-1) = -3

### 3. Traversal Theory & Mental Model (How to Think About It)

#### 3.1 The Intuitive Spark & Conceptual Metaphor
Picture mile markers along a highway. Marker `0` is at the state border (Mile `0`), Marker `3` is at Mile `50`, and Marker `6` is at Mile `140`. If someone asks you and me, *"How long is the stretch between Marker `3` and Marker `6`?"*, we don't drive out and measure the road again. We just subtract: `140 - 50 = 90` miles. By putting those cumulative mile markers in place once during setup, every range question later takes a single subtraction.

#### 3.2 The Naive Bottleneck & Redundant Computation
Without precomputation, every call to `SumRange(left, right)` has to loop from `left` to `right`:
- Each query takes `O(R - L + 1)`, which is up to `O(N)`.
- Across `Q` queries, total work is `O(Q * N)`.
- With `Q = 10^4` and `N = 10^4`, that's `10^8` operations—far too slow when the array never changes.

#### 3.3 The Breakthrough Insight & Why It Works
**Use a 1-Indexed Prefix Array with a Leading Zero:**
We build a prefix array `_prefix` of size `N + 1` where `_prefix[0] = 0` and `_prefix[k]` holds the sum of `nums[0 .. k - 1]`.
Then any inclusive range `[left, right]` is simply:
`SumRange(left, right) = _prefix[right + 1] - _prefix[left]`
Why is `_prefix[0] = 0` so helpful? When `left = 0`, the formula becomes `_prefix[right + 1] - _prefix[0] = _prefix[right + 1] - 0`. You don't need an `if (left == 0)` special case at all—every query runs through the exact same `O(1)` subtraction.

#### 3.4 How `_prefix` Maps to `nums`

| Prefix Slice | Index Range in `_prefix` | What It Stores |
| :--- | :--- | :--- |
| **Leading Zero** | `_prefix[0]` | `0`, so queries starting at `left = 0` need no `if` branch |
| **Before `left`** | `_prefix[1] ... _prefix[left]` | Sum of `nums[0 ... left - 1]` |
| **Target Range `[left, right]`** | `_prefix[left + 1] ... _prefix[right + 1]` | Answered directly by `_prefix[right + 1] - _prefix[left]` |
| **After `right`** | `_prefix[right + 2] ... _prefix[N]` | Cumulative sums beyond `right` |

#### 3.5 Step-by-Step Decision Flow
1. **In the constructor (`NumArray`):** Allocate `_prefix` of length `N + 1` with `_prefix[0] = 0`, then walk `i` from `0` to `N - 1` setting `_prefix[i + 1] = _prefix[i] + nums[i]`.
2. **In `SumRange(left, right)`:** Validate bounds if needed, then return `_prefix[right + 1] - _prefix[left]`.

#### 3.6 Concrete Step-by-Step State Traces
Input: `nums = [-2, 0, 3, -5, 2, -1]`.

Prefix Array Construction:

| Index `k` | Corresponding Slice | Formula | Value `_prefix[k]` |
| :---: | :---: | :---: | :---: |
| **0** | Empty Prefix | Leading zero | `0` |
| **1** | `nums[0]` | `0 + (-2)` | `-2` |
| **2** | `nums[0..1]` | `-2 + 0` | `-2` |
| **3** | `nums[0..2]` | `-2 + 3` | `1` |
| **4** | `nums[0..3]` | `1 + (-5)` | `-4` |
| **5** | `nums[0..4]` | `-4 + 2` | `-2` |
| **6** | `nums[0..5]` | `-2 + (-1)` | `-3` |

**Happy-Path Queries:**
- `SumRange(0, 2)`: `_prefix[3] - _prefix[0]` = `1 - 0` = **`1`**.
- `SumRange(2, 5)`: `_prefix[6] - _prefix[2]` = `-3 - (-2)` = **`-1`**.
- `SumRange(0, 5)`: `_prefix[6] - _prefix[0]` = `-3 - 0` = **`-3`**.

**Edge-Case Queries (Single-Element & Boundary `0`):**
- `SumRange(2, 2)` (single middle element): `_prefix[3] - _prefix[2]` = `1 - (-2)` = **`3`**, which matches `nums[2] = 3`.
- `SumRange(0, 0)` (single element at boundary `0`): `_prefix[1] - _prefix[0]` = `-2 - 0` = **`-2`**, which matches `nums[0] = -2` without any `if (left == 0)` branch.

#### 3.7 What to Say Out Loud (Interview Talk Track)
> *"If I loop from `left` to `right` on every query, `Q` queries take `O(Q * N)` time. Since `nums` is immutable, I can precompute a cumulative prefix array of size `N + 1` in the constructor in `O(N)` time, with `prefix[0] = 0`. That extra leading zero lets every `SumRange(left, right)` query—even when `left == 0`—run in `O(1)` time as `prefix[right + 1] - prefix[left]` with no special-case branching."*

---

### 4. Approach & Complexity Deconstruction

#### 4.1 Anchor Points & Approach Selection Criteria
- **Prefix Sum Precomputation (Optimal):** Construction O(N), Query O(1), Auxiliary Space O(N). When data is static (immutable) and queries are frequent, this is the globally optimal data structure.
- **Fenwick Tree (Binary Indexed Tree) or Segment Tree:** Used only when the underlying array is *mutable* (frequent point updates mixed with range queries). For immutable arrays, Fenwick/Segment trees add O(log N) query latency and unnecessary structural complexity.

#### 4.2 Step-by-Step Natural Progression Flow
- **Step 1: Constructor Validation:** Verify `nums` is not null.
- **Step 2: Allocate Sentinel Buffer:** Allocate `_prefix` with size `nums.Length + 1`.
- **Step 3: Sequential Accumulation:** Populate `_prefix[i + 1] = _prefix[i] + nums[i]`.
- **Step 4: Branchless Query:** Implement `SumRange` returning `_prefix[right + 1] - _prefix[left]`.

#### 4.3 Alternative Approaches Analysis
- **0-Indexed Prefix Array:** Size N, where `prefix[i] = sum(0..i)`. Query requires an explicit branch: `left == 0 ? prefix[right] : prefix[right] - prefix[left - 1]`. The 1-indexed sentinel approach is universally preferred in production because it avoids branch misprediction on CPUs.

#### 4.4 Multi-Dimensional Complexity & Trade-Off Matrix

| Dimension | Approach 1: 1-Indexed Sentinel Prefix (Optimal) | Approach 2: Naive Per-Query Scan |
| :--- | :--- | :--- |
| **Precomputation Time** | `O(N)` | `O(1)` (zero setup) |
| **Query Time** | `O(1)` strictly branchless | `O(N)` linear search |
| **Total Time (Q Queries)** | `O(N + Q)` | `O(Q * N)` |
| **Auxiliary Space** | `O(N)` (array of size N + 1) | `O(1)` |
| **Branch Predictability** | 100% branch-free query execution | Dependent on loop count |
| **Cache Behavior** | 2 memory reads per query | Sequential read of (R - L + 1) elements |

---

### 5. Production Implementations (C# & Python)

#### C# (.NET 8+)

```csharp
// ============================================================================
// HEADER ANCHOR BLOCK: Range Sum Query - Immutable (#303)
// Core Pattern: Precomputed Prefix Sum with 1-Indexed Sentinel Identity
// Target Complexity: O(N) Precomputation, O(1) Query Time, O(N) Space
// Key Invariant: SumRange(L, R) = _prefix[R + 1] - _prefix[L]
// ============================================================================

public class NumArray
{
    // Immutable prefix buffer storing cumulative sums
    private readonly int[] _prefix;

    public NumArray(int[] nums)
    {
        // Guard against null input
        if (nums == null)
        {
            throw new ArgumentNullException(nameof(nums), "Input array cannot be null.");
        }

        // Allocate buffer of size N + 1.
        // _prefix[0] is initialized to 0 by the CLR.
        // Invariant: _prefix[k] stores the exact sum of nums[0 .. k - 1].
        _prefix = new int[nums.Length + 1];

        // Populate prefix sums in a single sequential pass
        for (int i = 0; i < nums.Length; i++)
        {
            _prefix[i + 1] = _prefix[i] + nums[i];
        }
    }

    public int SumRange(int left, int right)
    {
        // --------------------------------------------------------------------
        // Defensive Range Validation (Optional in competitive, essential in prod)
        // --------------------------------------------------------------------
        if (left < 0 || right >= _prefix.Length - 1 || left > right)
        {
            throw new ArgumentOutOfRangeException("Provided range [left, right] is out of valid array bounds.");
        }

        // --------------------------------------------------------------------
        // Branchless O(1) Query Execution:
        // The 1-indexed offset eliminates any 'if (left == 0)' conditional checks.
        // When left = 0: returns _prefix[right + 1] - _prefix[0] = _prefix[right + 1] - 0
        // --------------------------------------------------------------------
        return _prefix[right + 1] - _prefix[left];
    }
}
```

#### Python (3.11+)

```python
# ============================================================================
# Range Sum Query - Immutable (#303)
# Core Pattern: Precomputed Prefix Sum with 1-Indexed Sentinel Identity
# Target Complexity: O(N) Precomputation, O(1) Query Time, O(N) Space
# Key Invariant: sum_range(left, right) = _prefix[right + 1] - _prefix[left]
# ============================================================================


class NumArray:
    def __init__(self, nums: list[int]) -> None:
        if nums is None:
            raise ValueError("Input list cannot be None.")

        # _prefix[0] = 0 serves as the sentinel so queries starting at 0 need no branch
        self._prefix = [0] * (len(nums) + 1)
        for i, num in enumerate(nums):
            self._prefix[i + 1] = self._prefix[i] + num

    def sum_range(self, left: int, right: int) -> int:
        if left < 0 or right >= len(self._prefix) - 1 or left > right:
            raise IndexError("Provided range [left, right] is out of valid bounds.")

        return self._prefix[right + 1] - self._prefix[left]
```
