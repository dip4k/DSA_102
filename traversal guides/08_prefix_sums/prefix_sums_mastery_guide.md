# 08. Prefix Sums & Difference Arrays Mastery Guide

## 1. Summary Table

| Level | Topic | Mental Model | Pointer/State | Drill Problems |
| --- | --- | --- | --- | --- |
| L1 | 1D Prefix Sum | Precompute running totals to query subarray sums in `O(1)`. | `P[i]`: Sum of first `i` elements. | [LeetCode 303: Range Sum Query - Immutable] (Easy) |
| L2 | Prefix Sum + Hashing | Store prefix sums in a hash map to find subarrays with specific properties (sum, parity). | `sum_freq`: Map of `prefix_sum` to its frequency or first seen index. | [LeetCode 560: Subarray Sum Equals K] (Medium) |
| L3 | 2D Prefix Sum | Precompute area totals for 2D subgrid sum queries in `O(1)`. | `P[i][j]`: Sum of grid from `(0,0)` to `(i-1,j-1)`. | [LeetCode 304: Range Sum Query 2D - Immutable] (Medium) |
| L4 | Difference Arrays | Track relative changes between adjacent elements for `O(1)` range updates. | `D[i] = A[i] - A[i-1]`. Update: `D[L] += V`, `D[R+1] -= V`. | [LeetCode 1094: Car Pooling] (Medium), [LeetCode 1109: Corporate Flight Bookings] (Medium) |
| L5 | Prefix XOR & Bitmask Parity | Running XOR precomputation and parity bitmasks for `O(1)` subarray XOR and even-count constraints. | `xor_prefix[i]`: XOR of first `i` elements. Range XOR: `xor_prefix[R+1] ^ xor_prefix[L]`. | [LeetCode 1310: XOR Queries of a Subarray] (Medium), [LeetCode 1371: Find Longest Substring Containing Vowels in Even Counts] (Medium) |

---

## 2. Pattern Recognition Decision Tree

When you see a subarray or range problem in an interview, use this quick decision flow to pick the right prefix-based technique:

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Q1{"🔍 What is the core operation?"} -->|"Range Updates [L..R] + V"| L4["⚡ Level 4: Difference Array<br/>O(1) update, O(N) sweep"]
    Q1 -->|"Range Queries"| Q2{"📊 1D or 2D Grid?"}
    Q2 -->|"2D Submatrix"| L3["📐 Level 3: 2D Prefix Sum<br/>Inclusion-Exclusion O(1)"]
    Q2 -->|"1D Array / String"| Q3{"🎯 What are we querying?"}
    Q3 -->|"Fixed Range Sum [L..R]"| L1["➕ Level 1: 1D Prefix Sum<br/>P["R+1"] - P["L"]"]
    Q3 -->|"Count / Longest Subarray = K"| L2["🗂️ Level 2: Prefix Sum + Hash Map<br/>Lookup (curr_sum - K)"]
    Q3 -->|"Range XOR / Even Parity"| L5["🔀 Level 5: Prefix XOR & Bitmask<br/>P["R+1"] ^ P["L"]"]

    style Q1 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Q2 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Q3 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style L1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style L2 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style L3 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style L4 fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style L5 fill:#e0f7fa,stroke:#00838f,color:#006064
```

---

## Level 1: 1D Prefix Sum

### Clarifying Bounds & Contracts
Before writing a single line of code in an interview, you and I should lock down the problem's boundaries:
- **Array Size & Queries:** `N` can be up to `10^4` or `10^5`, and we may receive up to `Q = 10^4` or `10^5` range queries.
- **Value Range & Overflow:** Elements `nums[i]` can be negative, zero, or positive (for example, `-10^5 <= nums[i] <= 10^5`). Multiplying `10^5 * 10^5` gives `10^10`, which overflows a 32-bit signed `int` (`2.14 * 10^9`). In C#, we should store prefix sums in `long[]`.
- **Query Bounds:** Indices satisfy `0 <= left <= right < N`. The array is immutable after construction.

### Physical Analogy: The Car Odometer
Think of a 1D prefix sum like your car's odometer on a road trip. Suppose you want to know how many miles you drove between Mile Marker `L` and Mile Marker `R`. You do not need to re-measure every inch of highway between those two exits. Instead, you just check the odometer reading at the end of the trip (`P[R + 1]`) and subtract the odometer reading you wrote down right before entering the stretch (`P[L]`). Everything driven before `L` cancels out cleanly, leaving only the distance in `[L..R]`.

### From Naive to Optimal (First Principles)
1. **Naive Baseline:** For each `sumRange(left, right)` query, loop from `left` to `right` and add up the elements. That takes `O(N)` per query and `O(Q * N)` total time—far too slow when `Q` and `N` are both `10^5` (`10^10` operations).
2. **Bottleneck:** Every overlapping query re-adds the exact same middle elements over and over again.
3. **Pattern Pivot:** Since the array never changes, we can pay a one-time `O(N)` cost up front to record the running total at every position. We use a 1-indexed array `P` of size `N + 1` where `P[0] = 0` represents an empty prefix, and `P[i]` holds the sum of the first `i` elements (`nums[0..i-1]`).
4. **Visual Proof & Why It Works:** Because addition is associative, `P[R + 1]` equals `(nums[0] + ... + nums[L - 1]) + (nums[L] + ... + nums[R])`. Subtracting `P[L]` (`nums[0] + ... + nums[L - 1]`) strips away the unwanted prefix and leaves `nums[L] + ... + nums[R]` in `O(1)` time.

### Visual State Trace
Building `P` for `A = [2, -1, 3]`:

| Step | Element `A[i]` | Prefix Sum `P[i+1]` | What `P[i+1]` Represents |
| --- | --- | --- | --- |
| 0 | - | `P[0] = 0` | Empty prefix (0 elements) |
| 1 | `A[0] = 2` | `P[1] = 0 + 2 = 2` | Sum of `A[0..0]` |
| 2 | `A[1] = -1` | `P[2] = 2 + (-1) = 1` | Sum of `A[0..1]` |
| 3 | `A[2] = 3` | `P[3] = 1 + 3 = 4` | Sum of `A[0..2]` |

### What to Say Out Loud (Interview Talk Track)
> "Since the array is immutable and we have many range-sum queries, a brute-force loop would take `O(N)` per query. Instead, I will precompute a 1-indexed prefix sum array `P` of size `N + 1` in `O(N)` time, where `P[0] = 0`. Using `N + 1` lets me answer any `[left, right]` query as `P[right + 1] - P[left]` in `O(1)` time without special-casing `left == 0`. I will also use `long` in C# so large sums never overflow 32-bit integers."

### Complexity Breakdown
- **Time Complexity:** `O(N)` to build `P` in the constructor; `O(1)` per `Query` call (`O(N + Q)` total).
- **Auxiliary Space:** `O(N)` for the `P` array of length `N + 1`.
- **Output Space:** `O(1)` per query (returns a single scalar).

### Idiomatic Code (Python & C#)

Problem: Given an integer array, preprocess it to answer multiple range-sum queries `sumRange(left, right)` in `O(1)` time each.

```python
class PrefixSum1D:
    def __init__(self, nums: list[int]):
        # Guard against an empty array so P still has a valid base element.
        if not nums:
            self.P = [0]
            return

        # Allocate P with size N + 1 so P[0] = 0 acts as the empty prefix.
        # This avoids a special `if left == 0` branch during queries.
        self.P = [0] * (len(nums) + 1)
        for i, num in enumerate(nums):
            # P[i + 1] stores the running sum of nums[0..i].
            self.P[i + 1] = self.P[i] + num

    def query(self, left: int, right: int) -> int:
        # Subtracting P[left] cancels out nums[0..left - 1], leaving nums[left..right].
        return self.P[right + 1] - self.P[left]
```

```csharp
public class PrefixSum1D {
    // Store prefix sums as long to prevent 32-bit integer overflow when N * maxVal > 2^31 - 1.
    private readonly long[] P;

    public PrefixSum1D(int[] nums) {
        if (nums == null || nums.Length == 0) {
            P = new long[] { 0 };
            return;
        }

        // Allocate N + 1 slots so P[0] = 0 represents the empty prefix.
        P = new long[nums.Length + 1];
        for (int i = 0; i < nums.Length; i++) {
            // Accumulate as long so intermediate additions never wrap around.
            P[i + 1] = P[i] + nums[i];
        }
    }

    public long Query(int left, int right) {
        // P[right + 1] - P[left] removes the unwanted prefix nums[0..left - 1].
        return P[right + 1] - P[left];
    }
}
```

### Edge-Case Dry Runs
- **Query starting at index 0 (`left = 0, right = 2` on `A = [2, -1, 3]`):** `P = [0, 2, 1, 4]`. `Query(0, 2)` computes `P[3] - P[0] = 4 - 0 = 4`. Because `P[0] = 0`, we do not need an `if left == 0` branch.
- **Single-element array (`A = [-7]`, `left = 0, right = 0`):** `P = [0, -7]`. `Query(0, 0)` computes `P[1] - P[0] = -7 - 0 = -7`.

### Gotchas & Pitfalls
- **0-indexing vs. 1-indexing:** Using a 0-indexed prefix array forces an extra `if left == 0` check on every query. Always allocate `N + 1` elements.
- **32-bit Overflow:** Always check `N * max(|nums[i]|)`. If it can exceed `2 * 10^9`, use `long` in C#.

**Drill Problems**
- [LeetCode 303: Range Sum Query - Immutable] (Easy)

---

## Level 2: Prefix Sum + Hashing

### Clarifying Bounds & Contracts
- **Array Size & Values:** `N` can be up to `2 * 10^4` or `10^5`. Crucially, `nums[i]` **can be negative, zero, or positive**, and `k` can also be negative, zero, or positive.
- **Return Contract:** Return the total count of contiguous subarrays whose sum equals `k` (or, in related problems, the longest length). An empty subarray does not count unless specified.

### Physical Analogy: Checking Your Bank Statement
Imagine you are tracking your checking account balance day by day, and you want to know how many stretches of days had a net change of `+300` dollars. On Day 10, your balance is `1,500` dollars. Instead of re-adding every past transaction, you ask a single question: *"On how many earlier days was my balance `1,200` dollars (`1,500 - 300`)?"* Every earlier day where your balance sat at `1,200` dollars marks the start of a valid stretch ending today that netted `+300` dollars.

### From Naive to Optimal (First Principles)
1. **Naive Baseline:** Try every `(start, end)` pair with nested loops and compute each subarray's sum. That takes `O(N^2)` time (or `O(N^3)` without a running sum), which times out for `N = 10^5`.
2. **Bottleneck (and Why Sliding Window Fails Here):** You might be tempted to use a two-pointer sliding window in `O(N)` time. **Here is why sliding window fails when negative numbers exist:** a sliding window relies on *monotonicity*—expanding the right pointer must never decrease the sum, and shrinking the left pointer must never increase it. With negative numbers, adding an element can *drop* the sum, and removing an element can *raise* it. You can never safely discard a left boundary because a negative number further right might bring the sum back to `k`.
3. **Pattern Pivot:** Instead of moving two pointers, we scan left to right once, maintaining `curr_sum` and a hash map `counts` of every prefix sum we have seen so far and how many times it appeared.
4. **Visual Proof & Why It Works:** Any subarray `nums[j..i]` has sum `P[i + 1] - P[j]`. We want `P[i + 1] - P[j] == k`, which rearranges to `P[j] == P[i + 1] - k`. So at index `i`, we simply look up how many times `curr_sum - k` appeared as an earlier prefix sum.

### Visual State Trace
Finding subarrays summing to `K = 3` for `A = [1, 2, 3]`:

| Step | `A[i]` | `curr_sum` | Target `curr_sum - K` | Hash Map `counts` (after step) | Action / Result |
| --- | --- | --- | --- | --- | --- |
| Init | - | `0` | - | `{0: 1}` | Seed empty prefix `0` seen once |
| 0 | `1` | `1` | `1 - 3 = -2` | `{0: 1, 1: 1}` | `-2` not in map (`ans = 0`) |
| 1 | `2` | `3` | `3 - 3 = 0` | `{0: 1, 1: 1, 3: 1}` | Found `0` once -> `ans += 1` (`ans = 1`) |
| 2 | `3` | `6` | `6 - 3 = 3` | `{0: 1, 1: 1, 3: 1, 6: 1}` | Found `3` once -> `ans += 1` (`ans = 2`) |

### What to Say Out Loud (Interview Talk Track)
> "Because the array can contain negative numbers and zeros, a sliding window loses monotonicity—expanding or shrinking no longer changes the sum in a predictable direction. Instead, I will use a running prefix sum paired with a hash map of prefix frequencies. At each element, a subarray ending here sums to `k` if and only if we previously saw a prefix sum of `curr_sum - k`. I will seed the map with `{0: 1}` before the loop so subarrays starting at index `0` are counted."

### Complexity Breakdown
- **Time Complexity:** `O(N)` single pass, with `O(1)` average-case hash map lookups and updates per element.
- **Auxiliary Space:** `O(N)` in the worst case when all prefix sums are distinct.
- **Output Space:** `O(1)` (returns a single integer count).

### Idiomatic Code (Python & C#)

Problem: Given an integer array and a target `k`, count the total number of contiguous subarrays whose elements sum to `k`.

```python
def subarraySum(nums: list[int], k: int) -> int:
    if not nums:
        return 0

    # Seed {0: 1} for the empty prefix so subarrays starting at index 0 are counted.
    counts = {0: 1}
    curr_sum = 0
    ans = 0

    for num in nums:
        curr_sum += num
        # Look up how many earlier prefixes had sum (curr_sum - k).
        # Query BEFORE inserting curr_sum so we never match a zero-length subarray when k == 0.
        if (curr_sum - k) in counts:
            ans += counts[curr_sum - k]
        counts[curr_sum] = counts.get(curr_sum, 0) + 1

    return ans
```

```csharp
public int SubarraySum(int[] nums, int k) {
    if (nums == null || nums.Length == 0) {
        return 0;
    }

    // Seed {0: 1} for the empty prefix so subarrays starting at index 0 are detected.
    var counts = new Dictionary<int, int> { [0] = 1 };
    int currSum = 0;
    int ans = 0;

    foreach (int num in nums) {
        currSum += num;
        // Query before recording currSum so k == 0 does not count the current empty slice.
        if (counts.TryGetValue(currSum - k, out int freq)) {
            ans += freq;
        }
        counts[currSum] = counts.GetValueOrDefault(currSum, 0) + 1;
    }

    return ans;
}
```

### Edge-Case Dry Runs
- **Subarray starting at index 0 (`nums = [3, 1]`, `k = 3`):**
  - Start with `counts = {0: 1}`.
  - At `i = 0` (`num = 3`): `curr_sum = 3`, target `3 - 3 = 0`. `0` is in `counts` with frequency `1`, so `ans` becomes `1`. Without `{0: 1}`, this subarray would be missed.
- **Negative numbers & `k = 0` (`nums = [1, -1, 1]`, `k = 0`):**
  - Start: `counts = {0: 1}`, `curr_sum = 0`, `ans = 0`.
  - `i = 0` (`1`): `curr_sum = 1`, target `1` not in map. `counts = {0: 1, 1: 1}`.
  - `i = 1` (`-1`): `curr_sum = 0`, target `0` is in map (`1`), so `ans = 1` (subarray `[1, -1]`). `counts = {0: 2, 1: 1}`.
  - `i = 2` (`1`): `curr_sum = 1`, target `1` is in map (`1`), so `ans = 2` (subarray `[-1, 1]`).

### Gotchas & Pitfalls
- **Missing `{0: 1}` Base Case:** Forgetting to seed `{0: 1}` misses every valid subarray that starts at index `0`.
- **Inserting Before Querying:** If `k == 0` and you insert `curr_sum` into `counts` *before* checking `curr_sum - k`, every element will falsely match itself. Always query first, then update the map.

**Drill Problems**
- [LeetCode 560: Subarray Sum Equals K] (Medium)
- [LeetCode 974: Subarray Sums Divisible by K] (Medium)

---

## Level 3: 2D Prefix Sum

### Clarifying Bounds & Contracts
- **Grid Dimensions:** `R` rows and `C` columns (`1 <= R, C <= 200` or `10^3`), though we should still guard against an empty matrix (`R == 0` or `C == 0`).
- **Query Bounds:** `(r1, c1)` is the top-left corner and `(r2, c2)` is the bottom-right corner, with `0 <= r1 <= r2 < R` and `0 <= c1 <= c2 < C`.
- **Value Range:** Cell values can be negative or positive; if `R * C * maxVal` can exceed `2^31 - 1`, use `long` in C#.

### Physical Analogy: Overlapping Paper Rectangles
Imagine a large rectangular sheet of graph paper pinned to a corkboard, where every square has a number written on it. You already know the total sum of any rectangle anchored at the top-left corner `(0, 0)`. Now someone asks for the sum of a smaller rectangle in the middle, from `(r1, c1)` to `(r2, c2)`. You take the big sheet covering `(0, 0)` down to `(r2, c2)`, tear off the strip above row `r1`, and tear off the strip to the left of column `c1`. Because the top-left corner rectangle `(0, 0)` to `(r1 - 1, c1 - 1)` sat inside *both* strips you tore off, you accidentally removed it twice—so you glue that one corner piece back on.

### From Naive to Optimal (First Principles)
1. **Naive Baseline:** For each `sumRegion(r1, c1, r2, c2)` query, loop over all rows `r1..r2` and columns `c1..c2`. That takes `O(R * C)` per query, which is `O(Q * R * C)` total.
2. **Bottleneck:** Even if you precompute 1D row prefix sums, you still spend `O(R)` per query summing across rows.
3. **Pattern Pivot:** Precompute a 2D prefix sum table `P` of size `(R + 1) x (C + 1)` with a zero-padded top row and left column. Each cell `P[r + 1][c + 1]` stores the sum of the entire rectangle from `(0, 0)` to `(r, c)`.
4. **Visual Proof & Why It Works:** Using inclusion-exclusion, any rectangle `(r1, c1)..(r2, c2)` is built from four corner-anchored rectangles:
   - Start with the full rectangle: `+ P[r2 + 1][c2 + 1]`
   - Remove the top strip above `r1`: `- P[r1][c2 + 1]`
   - Remove the left strip left of `c1`: `- P[r2 + 1][c1]`
   - Add back the top-left overlap subtracted twice: `+ P[r1][c1]`

### Visual State Trace
Inclusion-Exclusion components for querying `(r1, c1)` to `(r2, c2)`:

| Region | Formula Term | Sign | Role |
| --- | --- | --- | --- |
| Full Rectangle `(0,0)..(r2,c2)` | `P[r2 + 1][c2 + 1]` | `+` | Contains target plus top, left, and corner regions |
| Top Strip `(0,0)..(r1-1,c2)` | `P[r1][c2 + 1]` | `-` | Removes rows above `r1` |
| Left Strip `(0,0)..(r2,c1-1)` | `P[r2 + 1][c1]` | `-` | Removes columns left of `c1` |
| Top-Left Overlap `(0,0)..(r1-1,c1-1)` | `P[r1][c1]` | `+` | Restores the corner subtracted twice |

### What to Say Out Loud (Interview Talk Track)
> "To answer 2D submatrix sum queries in `O(1)` time, I will precompute an `(R + 1) x (C + 1)` prefix sum matrix `P` with zero-padding on row `0` and column `0`. That padding eliminates boundary checks during both build and query. Each query then reduces to four `O(1)` lookups via inclusion-exclusion: full rectangle minus top strip minus left strip plus the double-subtracted top-left corner."

### Complexity Breakdown
- **Time Complexity:** `O(R * C)` to build `P`; `O(1)` per `sumRegion` query (`O(R * C + Q)` total).
- **Auxiliary Space:** `O(R * C)` for the `(R + 1) x (C + 1)` prefix matrix `P`.
- **Output Space:** `O(1)` per query.

### Idiomatic Code (Python & C#)

Problem: Given a 2D matrix, preprocess it to answer multiple sub-rectangle sum queries `sumRegion(r1, c1, r2, c2)` in `O(1)` time each.

```python
class NumMatrix:
    def __init__(self, matrix: list[list[int]]):
        # Guard against empty matrix or empty rows so indexing matrix[0] never crashes.
        if not matrix or not matrix[0]:
            self.P = [[0]]
            return

        R, C = len(matrix), len(matrix[0])
        # Allocate (R + 1) x (C + 1) with zero-padding on row 0 and col 0
        # so inclusion-exclusion never needs boundary checks.
        self.P = [[0] * (C + 1) for _ in range(R + 1)]

        for r in range(R):
            for c in range(C):
                # Build P[r + 1][c + 1]: current cell + top + left - overlap.
                self.P[r + 1][c + 1] = (
                    matrix[r][c]
                    + self.P[r][c + 1]
                    + self.P[r + 1][c]
                    - self.P[r][c]
                )

    def sumRegion(self, r1: int, c1: int, r2: int, c2: int) -> int:
        # Inclusion-Exclusion: full area - top strip - left strip + corner overlap.
        return (
            self.P[r2 + 1][c2 + 1]
            - self.P[r1][c2 + 1]
            - self.P[r2 + 1][c1]
            + self.P[r1][c1]
        )
```

```csharp
public class NumMatrix {
    private readonly int[,] P;

    public NumMatrix(int[][] matrix) {
        // Guard against null or empty matrices before accessing matrix[0].
        if (matrix == null || matrix.Length == 0 || matrix[0].Length == 0) {
            P = new int[1, 1];
            return;
        }

        int R = matrix.Length, C = matrix[0].Length;
        // Allocate (R + 1) x (C + 1) grid; row 0 and col 0 remain 0 as padding.
        P = new int[R + 1, C + 1];

        for (int r = 0; r < R; r++) {
            for (int c = 0; c < C; c++) {
                // Build via inclusion-exclusion: cell + above + left - double-counted corner.
                P[r + 1, c + 1] = matrix[r][c] + P[r, c + 1] + P[r + 1, c] - P[r, c];
            }
        }
    }

    public int SumRegion(int r1, int c1, int r2, int c2) {
        // Inclusion-Exclusion: full area - top strip - left strip + overlap restored.
        return P[r2 + 1, c2 + 1] - P[r1, c2 + 1] - P[r2 + 1, c1] + P[r1, c1];
    }
}
```

### Edge-Case Dry Runs
- **`1x1` submatrix (`r1 = 1, c1 = 1, r2 = 1, c2 = 1` on `[[1, 2], [3, 4]]`):**
  - `P` has `P[1][1] = 1`, `P[1][2] = 3`, `P[2][1] = 4`, `P[2][2] = 10`.
  - `SumRegion(1, 1, 1, 1)` = `P[2][2] - P[1][2] - P[2][1] + P[1][1] = 10 - 3 - 4 + 1 = 4`.
- **Empty matrix (`matrix = []` or `[[]]`):** The guard clause initializes `P` safely without throwing `IndexOutOfRangeException`.

### Gotchas & Pitfalls
- **Off-By-One Errors:** Skipping the `(R + 1) x (C + 1)` zero-padding forces four separate `if r1 > 0`, `if c1 > 0` branches.
- **Sign Flipping:** Forgetting to *add* `+ P[r1][c1]` at the end (or accidentally subtracting it) is the #1 bug in 2D prefix sums.

**Drill Problems**
- [LeetCode 304: Range Sum Query 2D - Immutable] (Medium)

---

## Level 4: Difference Arrays

### Clarifying Bounds & Contracts
- **Array Length & Updates:** `length` can be up to `10^5`, and `updates` can have `U` operations up to `10^5`.
- **Operation Format:** Each update `[L, R, V]` satisfies `0 <= L <= R < length`, where `V` can be positive or negative.
- **Offline Contract:** All range updates are applied *before* we need to read the final array (offline batching).

### Physical Analogy: Faucet On/Off Markers
Imagine you are walking down a long row of `N` buckets and several workers tell you: *"Pour `+2` gallons per second from bucket `1` through bucket `3`."* Instead of walking back and forth pouring water into every single bucket for every instruction, you just tape two sticky notes on the row: a `"+2"` note at bucket `1` (turn the faucet on) and a `"-2"` note at bucket `4` (turn the faucet off right after bucket `3`). After everyone places their sticky notes, you walk down the row **once** with a running flow total. Every bucket between `1` and `3` receives the `+2` flow, and at bucket `4` the `-2` note cancels it back to `0`.

### From Naive to Optimal (First Principles)
1. **Naive Baseline:** For each `[L, R, V]` update, loop from `L` to `R` and add `V` to every element. That takes `O(N)` per update, or `O(U * N)` total—`10^10` operations when `U = N = 10^5`.
2. **Bottleneck:** We are touching every element inside `[L..R]` for every single update, even though all elements inside the range change by the exact same amount.
3. **Pattern Pivot:** Store *changes between neighbors* in a difference array `D` of size `length + 1`. An update `[L, R, V]` only modifies two boundary slots: `D[L] += V` and `D[R + 1] -= V`. Once all updates are recorded, one left-to-right prefix sum sweep over `D` reconstructs the final array.
4. **Visual Proof & Why It Works:** Because `D[L]` adds `+V`, every index `i >= L` inherits `+V` during the prefix sum sweep. Because `D[R + 1]` subtracts `-V`, every index `i >= R + 1` receives `+V - V = 0`, leaving only `[L..R]` modified.

### Visual State Trace
Apply `+2` to range `[1, 3]` on an array of `5` zeros:

| Step | Action | Diff Array `D` (size `6`) | Reconstructed `A` (Prefix Sum of `D`) |
| --- | --- | --- | --- |
| 0 | Init | `[0, 0, 0, 0, 0, 0]` | `[0, 0, 0, 0, 0]` |
| 1 | `D[1] += 2` | `[0, 2, 0, 0, 0, 0]` | (Pending sweep) |
| 2 | `D[3 + 1] -= 2` | `[0, 2, 0, 0, -2, 0]` | (Pending sweep) |
| 3 | Prefix Sum Sweep | `[0, 2, 0, 0, -2, 0]` | `[0, 2, 2, 2, 0]` |

### What to Say Out Loud (Interview Talk Track)
> "Updating every index in `[L, R]` for each operation would be `O(U * N)`. Since all updates happen before we read the final values, I will use a difference array `D` of size `length + 1`. Each range update takes `O(1)` time by marking `+V` at `L` and `-V` at `R + 1`—the extra slot at index `length` safely absorbs `R + 1` when `R == length - 1`. Finally, one `O(N)` prefix sum sweep reconstructs the result."

### Complexity Breakdown
- **Time Complexity:** `O(U + N)` total (`O(1)` per update for `U` updates, plus `O(N)` for the final prefix sum sweep).
- **Auxiliary Space:** `O(N)` for the difference array `D` of size `length + 1`.
- **Output Space:** `O(N)` for the returned result array of size `length`.

### Idiomatic Code (Python & C#)

Problem: Given an array initially filled with zeros and a list of range-update operations `[L, R, V]`, return the final array after applying all additions.

```python
def getModifiedArray(length: int, updates: list[list[int]]) -> list[int]:
    if length <= 0:
        return []

    # Allocate length + 1 slots so D[R + 1] never goes out of bounds when R == length - 1.
    D = [0] * (length + 1)

    for L, R, V in updates:
        # Start the +V effect at index L.
        D[L] += V
        # Cancel the +V effect right after index R.
        D[R + 1] -= V

    # Reconstruct the final array with a single prefix-sum sweep.
    res = [0] * length
    curr = 0
    for i in range(length):
        curr += D[i]
        res[i] = curr

    return res
```

```csharp
public int[] GetModifiedArray(int length, int[][] updates) {
    if (length <= 0) {
        return Array.Empty<int>();
    }

    // Allocate length + 1 slots so R == length - 1 safely writes to D[length].
    int[] D = new int[length + 1];

    if (updates != null) {
        foreach (var update in updates) {
            int L = update[0], R = update[1], V = update[2];
            // Turn on +V at L, and turn it off at R + 1.
            D[L] += V;
            D[R + 1] -= V;
        }
    }

    // Sweep left-to-right: the prefix sum of D produces the final modified array.
    int[] res = new int[length];
    int curr = 0;
    for (int i = 0; i < length; i++) {
        curr += D[i];
        res[i] = curr;
    }

    return res;
}
```

### Edge-Case Dry Runs
- **Right boundary `R = N - 1` (`length = 4`, update `[2, 3, 5]`):**
  - `D` has length `5` (indices `0..4`).
  - `D[2] += 5`, `D[3 + 1] = D[4] -= 5`. Index `4` is valid!
  - Sweep over `i = 0..3`: `res = [0, 0, 5, 5]`. Notice we never read `D[4]` into `res`, it only absorbs the `-5` cleanly.

### Gotchas & Pitfalls
- **Out-of-Bounds at `R = N - 1`:** Always allocate `D` with size `N + 1` (or guard `if R + 1 < N`) so updating `D[R + 1]` never crashes when `R` is the last index.
- **Online Queries:** Difference arrays excel at batching offline updates. If you must interleave arbitrary point queries and range updates, use a Fenwick Tree or Segment Tree instead.

**Drill Problems**
- [LeetCode 1094: Car Pooling] (Medium)
- [LeetCode 1109: Corporate Flight Bookings] (Medium)

---

## Level 5: Prefix XOR & Bitmask Parity

### Clarifying Bounds & Contracts
- **Range XOR Queries (LC 1310):** `arr` has length up to `3 * 10^4` with non-negative integers, and `queries` has up to `3 * 10^4` pairs `[left, right]` (`0 <= left <= right < N`).
- **Bitmask Parity (LC 1371):** String `s` has length up to `5 * 10^5` of lowercase English letters. We want the length of the longest substring where every vowel (`a, e, i, o, u`) appears an **even** number of times (zero counts as even).

### Physical Analogy: Light-Switch Toggles
Think of XOR like a bank of light switches on a wall—one switch for each bit position (or one switch for each vowel: `a`, `e`, `i`, `o`, `u`). Flipping a switch twice brings it right back to where it started (`x ^ x = 0`).
- For **Range XOR**, if you know the switch positions after elements `0..R` (`P_xor[R + 1]`) and you know what the switches looked like before element `L` (`P_xor[L]`), XORing those two snapshots cancels out every switch flip that happened before `L`, leaving only the flips inside `[L..R]`.
- For **Vowel Parity**, each vowel toggles its own switch between `0` (even count) and `1` (odd count). If the wall of 5 switches looks *identical* at index `j` and again at index `i`, then every single switch in between was flipped an **even** number of times—meaning every vowel in `s[j + 1..i]` appeared an even number of times!

### From Naive to Optimal (First Principles)
1. **Naive Baseline:** For Range XOR, looping `left..right` per query takes `O(Q * N)`. For Vowel Parity, checking all `O(N^2)` substrings takes `O(N^2)` or `O(N^3)` time.
2. **Bottleneck:** Both problems repeatedly recompute cumulative XORs or character counts over overlapping ranges.
3. **Pattern Pivot:**
   - For **Range XOR**, build a 1-indexed `prefix_xor` array of size `N + 1` with `prefix_xor[0] = 0`, and answer each query in `O(1)` via `prefix_xor[right + 1] ^ prefix_xor[left]`.
   - For **Vowel Parity**, compress the 5 vowel parities into a 5-bit integer (`0..31`) and record the **first** index where each bitmask appears in `first_seen` (seeded with `first_seen[0] = -1`).
4. **Visual Proof & Why It Works:** Since XOR is its own inverse (`A ^ A = 0`), `P_xor[R + 1] ^ P_xor[L]` cancels `arr[0] ^ ... ^ arr[L - 1]`. Likewise, `mask[i] ^ mask[j] == 0` holds if and only if `mask[i] == mask[j]`, which guarantees even counts for all 5 vowels in `s[j + 1..i]`.

### Visual State Trace
Example: `arr = [1, 3, 4, 8]`, queries = `[[0, 1], [1, 2]]`

| Index `i` | Element `arr[i]` | Binary | Prefix XOR `P_xor[i + 1]` | Binary |
| --- | --- | --- | --- | --- |
| Base | - | - | `P_xor[0] = 0` | `0000` |
| 0 | `1` | `0001` | `P_xor[1] = 0 ^ 1 = 1` | `0001` |
| 1 | `3` | `0011` | `P_xor[2] = 1 ^ 3 = 2` | `0010` |
| 2 | `4` | `0100` | `P_xor[3] = 2 ^ 4 = 6` | `0110` |
| 3 | `8` | `1000` | `P_xor[4] = 6 ^ 8 = 14` | `1110` |

- Query `[0, 1]`: `P_xor[2] ^ P_xor[0] = 2 ^ 0 = 2` (check: `1 ^ 3 = 2`).
- Query `[1, 2]`: `P_xor[3] ^ P_xor[1] = 6 ^ 1 = 7` (check: `3 ^ 4 = 7`).

### What to Say Out Loud (Interview Talk Track)
> "XOR is its own inverse, so it behaves just like prefix sums—except instead of subtracting `P[L]`, we XOR with `P[L]` to cancel out the prefix before `left`. For vowel parity, we only care whether each vowel's count is even or odd, so 5 bits (`2^5 = 32` states) are enough. Whenever we see the same bitmask twice, the substring between its first occurrence and now has even counts for all five vowels."

### Complexity Breakdown
- **Range XOR (LC 1310):**
  - **Time Complexity:** `O(N + Q)` (`O(N)` build + `O(1)` per query).
  - **Auxiliary Space:** `O(N)` for `prefix_xor`.
  - **Output Space:** `O(Q)` for the result array.
- **Vowel Parity (LC 1371):**
  - **Time Complexity:** `O(N)` single pass through `s`.
  - **Auxiliary Space:** `O(1)` (`32`-slot array or at most `32` keys in a hash map).
  - **Output Space:** `O(1)` (returns a single integer length).

### Idiomatic Code (Python & C#)

#### 1. Range XOR Queries (LeetCode 1310 - Medium)

```python
def xorQueries(arr: list[int], queries: list[list[int]]) -> list[int]:
    if not arr or not queries:
        return []

    # 1-indexed prefix XOR array with base case P[0] = 0.
    prefix_xor = [0] * (len(arr) + 1)
    for i, num in enumerate(arr):
        prefix_xor[i + 1] = prefix_xor[i] ^ num

    res = []
    for left, right in queries:
        # XORing with prefix_xor[left] cancels out arr[0..left - 1].
        res.append(prefix_xor[right + 1] ^ prefix_xor[left])

    return res
```

```csharp
public int[] XorQueries(int[] arr, int[][] queries) {
    if (arr == null || arr.Length == 0 || queries == null || queries.Length == 0) {
        return Array.Empty<int>();
    }

    // 1-indexed prefix XOR array with base case prefixXor[0] = 0.
    int[] prefixXor = new int[arr.Length + 1];
    for (int i = 0; i < arr.Length; i++) {
        prefixXor[i + 1] = prefixXor[i] ^ arr[i];
    }

    int[] res = new int[queries.Length];
    for (int i = 0; i < queries.Length; i++) {
        int left = queries[i][0];
        int right = queries[i][1];
        // Self-inverse property cancels arr[0..left - 1], leaving XOR(left..right).
        res[i] = prefixXor[right + 1] ^ prefixXor[left];
    }

    return res;
}
```

#### 2. Longest Substring Containing Vowels in Even Counts (LeetCode 1371 - Medium)

```python
def findTheLongestSubstring(s: str) -> int:
    if not s:
        return 0

    vowel_mask = {'a': 1, 'e': 2, 'i': 4, 'o': 8, 'u': 16}

    # Base state 0 (all vowels even) is seen before index 0 at -1.
    first_seen = {0: -1}
    curr_mask = 0
    max_len = 0

    for i, ch in enumerate(s):
        # Non-vowels do not change vowel parity.
        if ch in vowel_mask:
            curr_mask ^= vowel_mask[ch]

        # If curr_mask appeared before at j, s[j + 1..i] has even vowel counts.
        if curr_mask in first_seen:
            max_len = max(max_len, i - first_seen[curr_mask])
        else:
            # Only store the earliest index to maximize future substring lengths.
            first_seen[curr_mask] = i

    return max_len
```

```csharp
public int FindTheLongestSubstring(string s) {
    if (string.IsNullOrEmpty(s)) {
        return 0;
    }

    // Static 32-slot array (2^5) avoids dictionary allocations; -2 means unseen.
    int[] firstSeen = new int[32];
    Array.Fill(firstSeen, -2);
    // Mask 0 is seen before index 0 (at -1) so prefixes starting at 0 work.
    firstSeen[0] = -1;

    int currMask = 0;
    int maxLen = 0;

    for (int i = 0; i < s.Length; i++) {
        switch (s[i]) {
            case 'a': currMask ^= 1;  break;
            case 'e': currMask ^= 2;  break;
            case 'i': currMask ^= 4;  break;
            case 'o': currMask ^= 8;  break;
            case 'u': currMask ^= 16; break;
        }

        if (firstSeen[currMask] != -2) {
            maxLen = Math.Max(maxLen, i - firstSeen[currMask]);
        } else {
            // Keep only the first occurrence to maximize (i - firstSeen[currMask]).
            firstSeen[currMask] = i;
        }
    }

    return maxLen;
}
```

### Edge-Case Dry Runs
- **No-vowel string (`s = "bcd"`):** `curr_mask` stays `0` at every character. Since `first_seen[0] = -1`, at `i = 2` we get `max_len = 2 - (-1) = 3`.
- **Single-character vowel (`s = "a"`):** At `i = 0`, `curr_mask` becomes `1`. `1` is unseen, so `first_seen[1] = 0`, and `max_len` stays `0`.
- **Single-character consonant (`s = "z"`):** At `i = 0`, `curr_mask` stays `0`. `first_seen[0] = -1`, so `max_len = 0 - (-1) = 1`.

### Gotchas & Pitfalls
- **Subtracting Instead of XORing:** In Range XOR, never subtract `prefix_xor[left]`; always use `^`.
- **Missing `first_seen[0] = -1`:** Without seeding mask `0` at index `-1`, any valid substring starting at index `0` (including a string with zero vowels) is missed.
- **Overwriting `first_seen[curr_mask]`:** Only record `first_seen[curr_mask]` the *first* time you see that mask, because an earlier start index always yields a longer substring.

**Drill Problems**
- [LeetCode 1310: XOR Queries of a Subarray] (Medium)
- [LeetCode 1371: Find Longest Substring Containing Vowels in Even Counts] (Medium)
