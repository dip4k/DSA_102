# 03. Hashing Traversal Mastery Guide

Hash maps and hash sets are your secret weapon for turning slow, repetitive `O(N)` scans into instant `O(1)` average-time lookups. Whenever you catch yourself thinking, *"Have I seen this before?"* or *"How many times has this appeared?"*, hashing is usually the bridge that collapses a brute-force `O(N^2)` solution into a clean, single-pass `O(N)` algorithm.

Use the decision tree and summary table below to pick the right hashing pattern in a live interview.

## Pattern Selection Decision Tree

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Q["🔍 What is the problem asking?"] --> D1{"Count frequencies or<br/>group identical items?"}
    D1 -->|"Yes"| L1["📊 Level 1: Frequency Map<br/>(Anagrams, Grouping)"]
    D1 -->|"No"| D2{"Find a pair or<br/>check past values?"}
    D2 -->|"Yes"| L2["🎯 Level 2: Complement Map<br/>(Two Sum, Streaks)"]
    D2 -->|"No"| D3{"Subarray sum equals K<br/>with negatives?"}
    D3 -->|"Yes"| L3["➕ Level 3: Prefix Sum + Map<br/>(Exact Subarray Sums)"]
    D3 -->|"No"| L4["🪟 Level 4: Sliding Window + Map<br/>(Contiguous Substring Match)"]

    style Q fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style L1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style L2 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style L3 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style L4 fill:#e0f7fa,stroke:#00838f,color:#006064
```

## Summary Table

| Level | Mental Model | Pointer / State | Drill Problems |
|---|---|---|---|
| **1. Frequency Counting** | Sort items into labeled tally jars to compare or group collections. | `curr_element -> count` | **LeetCode 242: Valid Anagram** (Easy), **LeetCode 49: Group Anagrams** (Medium), **LeetCode 387: First Unique Character in a String** (Easy) |
| **2. Complement Mapping** | Remember every past element so you can spot its missing puzzle piece in `O(1)` time. | `seen_element -> index` (or existence) | **LeetCode 1: Two Sum** (Easy), **LeetCode 128: Longest Consecutive Sequence** (Medium) |
| **3. Prefix-Sum + HashMap** | Track cumulative ledger checkpoints so any subarray sum becomes a difference of two checkpoints. | `running_sum -> count / index` | **LeetCode 560: Subarray Sum Equals K** (Medium), **LeetCode 525: Contiguous Array** (Medium) |
| **4. Sliding Window + HashMap** | Move a magnifying glass across the input while updating a live tally sheet for the active window. | `window_element -> count` | **LeetCode 76: Minimum Window Substring** (Hard), **LeetCode 438: Find All Anagrams in a String** (Medium) |

---

## Level 1: Frequency Counting

### Clarifying Inputs, Boundaries & Contracts
Before writing a single line of code for a frequency problem, align with your interviewer on the data boundaries:
- **Character Set:** Are we only dealing with lowercase English letters (`'a'`–`'z'`), full ASCII, or arbitrary Unicode characters? (Fixed `a`–`z` lets us use a tiny 26-slot array; Unicode requires a hash map).
- **Case Sensitivity & Whitespace:** Do `'A'` and `'a'` count as the same character? Should spaces or punctuation be ignored?
- **Empty or Null Inputs:** Are empty strings `""` valid anagrams of each other? (Usually yes: both have zero characters).

### First-Principles Progression (Naive -> Bottleneck -> Pattern Pivot)
1. **Naive Baseline:** To check if two strings `s` and `t` are anagrams, you could sort both strings and compare them character by character. Sorting takes `O(N log N)` time. Alternatively, for each character in `s`, you could linearly scan `t` and cross off a matching character, taking `O(N^2)` time.
2. **Computational Bottleneck:** Order does not matter for anagrams—only *counts* matter. Sorting forces us to pay `O(N log N)` to impose an order we never actually needed, while nested scanning repeats work across the entire string.
3. **Intuitive Hook (Labeled Tally Jars) & Pattern Pivot:** Imagine you have a shelf of **labeled tally jars**—one jar for each distinct character. As you read `s`, you drop a marble into the matching jar. As you read `t`, you take one marble back out of the matching jar. If you ever reach into an empty jar, or if any marbles remain at the end, the two strings cannot be anagrams. Because dropping and pulling marbles from a hash map takes `O(1)` average time, we eliminate sorting completely and finish in a single `O(N)` pass.
   - For **Group Anagrams**, the same principle applies: two words belong in the same bucket if and only if they produce the exact same **canonical signature** (either their sorted character string or their 26-character frequency tuple).

### Visual Proof & State Trace
Let's trace counting frequencies in `['a', 'b', 'a', 'c']`. At every step, our hash map holds the exact number of marbles currently in each labeled jar.

| Step | Element | Hash Map State | What Just Happened |
|---|---|---|---|
| 1 | `'a'` | `{'a': 1}` | Created jar `'a'` and dropped 1 marble. |
| 2 | `'b'` | `{'a': 1, 'b': 1}` | Created jar `'b'` and dropped 1 marble. |
| 3 | `'a'` | `{'a': 2, 'b': 1}` | Jar `'a'` exists; incremented count to 2. |
| 4 | `'c'` | `{'a': 2, 'b': 1, 'c': 1}` | Created jar `'c'` and dropped 1 marble. |

### Interview Readiness: What to Say Out Loud
> *"Since anagrams only depend on character frequencies and not order, I can avoid an `O(N log N)` sort by using a hash map to count occurrences in `O(N)` time. I'll increment counts while scanning the first string, decrement while scanning the second, and return `false` immediately if any character is missing or its count hits zero before decrementing."*

### Complexity Deconstruction
- **Valid Anagram (`is_anagram` / `IsAnagram`):**
  - **Time Complexity:** `O(N)`, where `N` is the length of the strings. Each character is inserted and decremented in `O(1)` average time.
  - **Auxiliary Space:** `O(U)`, where `U` is the number of unique characters (at most 26 for lowercase English, which is `O(1)`).
  - **Output Space:** `O(1)` (returns a single boolean).
- **Group Anagrams (`group_anagrams` / `GroupAnagrams`):**
  - **Time Complexity:** `O(N * K log K)`, where `N` is the number of strings and `K` is the maximum length of a string (for sorting each string to build its canonical key). *(Note: Using a 26-element count tuple key reduces this to `O(N * K)`).*
  - **Auxiliary Space:** `O(N * K)` to store the hash map keys and grouped lists.
  - **Output Space:** `O(N * K)` for the returned list of grouped strings.

### Idiomatic Code (Python & C#)

#### Problem 1A: Valid Anagram (LeetCode 242)
```python
def is_anagram(s: str, t: str) -> bool:
    # Guard clause: strings of different lengths can never be anagrams.
    if len(s) != len(t):
        return False

    counts: dict[str, int] = {}

    # 1. Fill the tally jars using characters from the first string.
    for char in s:
        counts[char] = counts.get(char, 0) + 1

    # 2. Empty the tally jars using characters from the second string.
    for char in t:
        # If the jar doesn't exist or is already empty, t has an extra/mismatched char.
        if counts.get(char, 0) == 0:
            return False
        counts[char] -= 1

    # Because len(s) == len(t) and no count went negative, all jars are guaranteed empty.
    return True
```

```csharp
public bool IsAnagram(string s, string t) {
    // Guard clause: strings of different lengths can never be anagrams.
    if (s.Length != t.Length) return false;

    var counts = new Dictionary<char, int>();

    // 1. Fill the tally jars using characters from the first string.
    foreach (char c in s) {
        counts[c] = counts.GetValueOrDefault(c, 0) + 1;
    }

    // 2. Empty the tally jars using characters from the second string.
    foreach (char c in t) {
        // If the jar doesn't exist or is already empty, t has an extra/mismatched char.
        if (!counts.TryGetValue(c, out int currentCount) || currentCount == 0) {
            return false;
        }
        counts[c] = currentCount - 1;
    }

    // Because s.Length == t.Length and no count went negative, all jars are empty.
    return true;
}
```

#### Problem 1B: Group Anagrams (LeetCode 49)
```python
def group_anagrams(strs: list[str]) -> list[list[str]]:
    # Map each canonical sorted signature to its bucket of original strings.
    groups: dict[str, list[str]] = {}

    for s in strs:
        # Canonical key: all anagrams produce the exact same sorted string.
        key = "".join(sorted(s))
        if key not in groups:
            groups[key] = []
        groups[key].append(s)

    return list(groups.values())
```

```csharp
public IList<IList<string>> GroupAnagrams(string[] strs) {
    // Map each canonical sorted signature to its bucket of original strings.
    var groups = new Dictionary<string, IList<string>>();

    foreach (string s in strs) {
        // Canonical key: sorting characters puts all anagrams into the same bucket.
        char[] chars = s.ToCharArray();
        Array.Sort(chars);
        string key = new string(chars);

        if (!groups.TryGetValue(key, out IList<string>? bucket)) {
            bucket = new List<string>();
            groups[key] = bucket;
        }
        bucket.Add(s);
    }

    return groups.Values.ToList();
}
```

### Concrete Edge-Case Dry Runs & Gotchas
- **Empty strings (`s = ""`, `t = ""`):** `len(s) == len(t) == 0`. Both loops are skipped, and the function returns `True`.
- **Single character (`s = "a"`, `t = "a"` vs `t = "b"`):** `"a"` increments `'a'` to `1`, `"a"` decrements to `0` -> `True`. `"b"` hits `counts.get('b', 0) == 0` -> `False`.
- **Same length, different frequencies (`s = "aabb"`, `t = "abbb"`):** `counts = {'a': 2, 'b': 2}`. Processing `t` reduces `'b'` to `1`, then `0`, then the third `'b'` hits `0` -> returns `False` immediately.
- **Gotcha — Unsafe Key Access:** Never do `counts[char] += 1` without checking if the key exists first; always use `.get(k, 0)` in Python or `GetValueOrDefault(k, 0)` / `TryGetValue` in C#.
- **Gotcha — Modifying While Iterating:** Never add or delete keys from a hash map while iterating over it.

---

## Level 2: Complement Mapping

### Clarifying Inputs, Boundaries & Contracts
- **Uniqueness & Duplicates:** Can the input array contain duplicate numbers (e.g., `[3, 3]` with `target = 6`)? Can we use the same element at the same index twice? (Usually no—indices must be distinct).
- **Solution Guarantee:** Is a valid pair guaranteed to exist, or should we return an empty array/list if none is found?
- **Order & Overflow:** Can indices be returned in any order? Could `target - nums[i]` overflow 32-bit integers? (In C#, check constraints; typically `nums[i]` and `target` fit in `int`, or cast to `long` if bounds reach `int.MaxValue`).

### First-Principles Progression (Naive -> Bottleneck -> Pattern Pivot)
1. **Naive Baseline:** Check every possible pair `(i, j)` with `i < j` using two nested loops. That tests `N * (N - 1) / 2` pairs, giving `O(N^2)` time and `O(1)` space.
2. **Computational Bottleneck:** For every number `x = nums[i]`, you already know the exact partner you need: `complement = target - x`. The only reason the naive approach takes `O(N^2)` is that it performs a linear scan over the rest of the array just to ask *"Does `complement` exist?"*
3. **Intuitive Hook (Looking Up a Missing Puzzle Piece) & Pattern Pivot:** Imagine you are holding a puzzle piece shaped like `7` and you need a `2` to complete a `9`. Instead of rummaging through the entire box for every piece, you lay each piece you've already inspected face-up on a small table (`seen` map: `value -> index`). When you pick up `7`, you glance at the table: *"Is `2` already on the table?"* If yes, you immediately grab its index and finish! If not, you place `7` on the table and move on.
   - **Why Check *Before* Inserting?** Checking the table before placing the current piece guarantees you never pair an element with itself (for example, `[3, 2, 4]` with `target = 6` won't falsely match `3` at index `0` with itself).
   - **Extension to Streaks (Longest Consecutive Sequence):** Put all numbers into a `HashSet`. Instead of starting a streak count from every number (which would be `O(N^2)`), only start counting upward when `num - 1` is **not** in the set. That guarantees we only walk each consecutive chain from its true starting head, so every number is visited at most twice (`O(N)` total).

### Visual Proof & State Trace
Let's trace `nums = [2, 7, 11, 15]` with `target = 9`.

| Step | Index `i` | Element `nums[i]` | Needed Complement (`9 - x`) | Action / Check | Hash Map State (`val: idx`) |
|---|---|---|---|---|---|
| 1 | `0` | `2` | `7` | `7` not on table. Place `2: 0`. | `{2: 0}` |
| 2 | `1` | `7` | `2` | `2` is on table at index `0`! Return `[0, 1]`. | `{2: 0}` |

### Interview Readiness: What to Say Out Loud
> *"A nested loop would take `O(N^2)` because we repeatedly scan for `target - nums[i]`. Instead, I'll trade `O(N)` space for `O(1)` lookups using a hash map of `value -> index`. Crucially, I'll check if the complement is already in the map before inserting the current element so we never reuse the same index twice."*

### Complexity Deconstruction
- **Two Sum (`two_sum` / `TwoSum`):**
  - **Time Complexity:** `O(N)`. Each element is looked up and inserted into the hash map at most once in `O(1)` average time.
  - **Auxiliary Space:** `O(N)` in the worst case to store up to `N - 1` seen elements in the hash map.
  - **Output Space:** `O(1)` (returns a fixed 2-element array/list).
- **Longest Consecutive Sequence (`longest_consecutive` / `LongestConsecutive`):**
  - **Time Complexity:** `O(N)`. Building the set takes `O(N)`, and the `while` loop only runs when `num` is the start of a sequence, meaning each element is visited at most twice across the entire execution.
  - **Auxiliary Space:** `O(N)` to store unique elements in the `HashSet`.
  - **Output Space:** `O(1)` (returns a single integer).

### Idiomatic Code (Python & C#)

#### Problem 2A: Two Sum (LeetCode 1)
```python
def two_sum(nums: list[int], target: int) -> list[int]:
    # Map each seen number to its index: value -> index.
    seen: dict[int, int] = {}

    for i, num in enumerate(nums):
        complement = target - num

        # Check BEFORE inserting so we never pair an element with itself.
        if complement in seen:
            return [seen[complement], i]

        # Record current element for future elements to look up.
        seen[num] = i

    return []
```

```csharp
public int[] TwoSum(int[] nums, int target) {
    // Map each seen number to its index: value -> index.
    var seen = new Dictionary<int, int>();

    for (int i = 0; i < nums.Length; i++) {
        int complement = target - nums[i];

        // Check BEFORE inserting so we never pair an element with itself.
        if (seen.TryGetValue(complement, out int prevIndex)) {
            return new int[] { prevIndex, i };
        }

        // Record current element for future elements to look up.
        seen[nums[i]] = i;
    }

    return Array.Empty<int>();
}
```

#### Problem 2B: Longest Consecutive Sequence (LeetCode 128)
```python
def longest_consecutive(nums: list[int]) -> int:
    # Deduplicate and enable O(1) membership checks.
    num_set = set(nums)
    longest = 0

    for num in num_set:
        # Only start counting if num is the true head of a sequence.
        if num - 1 not in num_set:
            curr_num = num
            curr_streak = 1

            # Walk forward as long as consecutive numbers exist.
            while curr_num + 1 in num_set:
                curr_num += 1
                curr_streak += 1

            longest = max(longest, curr_streak)

    return longest
```

```csharp
public int LongestConsecutive(int[] nums) {
    // Deduplicate and enable O(1) membership checks.
    var numSet = new HashSet<int>(nums);
    int longest = 0;

    foreach (int num in numSet) {
        // Only start counting if num is the true head of a sequence.
        if (!numSet.Contains(num - 1)) {
            int currNum = num;
            int currStreak = 1;

            // Walk forward as long as consecutive numbers exist.
            while (numSet.Contains(currNum + 1)) {
                currNum++;
                currStreak++;
            }

            longest = Math.Max(longest, currStreak);
        }
    }

    return longest;
}
```

### Concrete Edge-Case Dry Runs & Gotchas
- **Duplicate values forming the target (`nums = [3, 3]`, `target = 6`):**
  - `i = 0`: `complement = 3`, not in `seen` -> `seen = {3: 0}`.
  - `i = 1`: `complement = 3`, found in `seen` at `0` -> returns `[0, 1]`. Works cleanly because we checked before overwriting `seen[3]`.
- **Negative numbers (`nums = [-3, 4, 3, 90]`, `target = 0`):** `i = 0` stores `{-3: 0}`. At `i = 2` (`num = 3`), `complement = 0 - 3 = -3`, which is found in `seen` -> returns `[0, 2]`.
- **Empty or single-element array (`[]` or `[5]`):** Loop either doesn't run or finds no complement -> safely returns `[]` (or `0` for Longest Consecutive).
- **Gotcha — Iterating Over `nums` Instead of `num_set` in LC 128:** If the input has 100,000 duplicates of the same sequence head, iterating over `nums` instead of `num_set` would re-walk the same chain repeatedly and trigger Time Limit Exceeded. Always iterate over the deduplicated `HashSet`.

---

## Level 3: Prefix-Sum + HashMap

### Clarifying Inputs, Boundaries & Contracts
- **Negative Numbers & Zeros:** Can the array contain negative numbers or zeros? (Yes—this is the exact reason we cannot use a Sliding Window!).
- **Target `K`:** Can `K` be `0` or negative? (Yes; `K = 0` is a classic edge case that tests insertion order).
- **Return Type:** Are we counting the *total number* of valid subarrays (LeetCode 560), or finding the *longest* subarray (LeetCode 525)?
- **Empty Array:** If `nums` is empty, the count of subarrays is `0`.

### First-Principles Progression (Naive -> Bottleneck -> Pattern Pivot)
1. **Naive Baseline:** Generate every possible subarray `(j, i)` with `0 <= j <= i < N`, sum the elements between `j` and `i`, and increment a counter if the sum equals `K`. Even if you maintain a running sum in the inner loop, checking all pairs still takes `O(N^2)` time.
2. **Computational Bottleneck:** Why can't we just use a Sliding Window (`left`, `right`) to shrink when the sum gets too big? Because **negative numbers break monotonicity**. If `nums = [1, 2, -3, 3]` and `K = 3`, shrinking the window when the sum drops or grows can skip valid subarrays that rely on a negative number canceling out a later positive number.
3. **Intuitive Hook (Cumulative Ledger Checkpoints) & Pattern Pivot:** Think of `running_sum` as your **cumulative bank balance** (or hiking elevation) recorded after every step. The money you earned between day `j` and day `i` is simply your balance today minus your balance right before day `j`:
   - `subarray_sum(j..i) = prefix[i] - prefix[j - 1]`
   - We want `subarray_sum(j..i) == K`, so:
     `prefix[i] - prefix[j - 1] == K`
   - Rearranging that equation gives the magic lookup key:
     `prefix[j - 1] == prefix[i] - K` (i.e., `running_sum - K`)
   - Instead of re-scanning past indices, we keep a hash map of **how many times each past balance has occurred**. At every step `i`, we ask: *"How many past checkpoints had a balance of `running_sum - K`?"* Every matching checkpoint marks the start of a valid subarray ending right here at `i`!
   - **Why Initialize `{0: 1}`?** Before we take Step 1, our starting balance is `0` (we've seen a balance of `0` one time). If `running_sum` itself equals `K`, then `running_sum - K == 0`, and `{0: 1}` lets us count the subarray starting from index `0`.

### Visual Proof & State Trace
Let's trace `nums = [1, 2, 1, 2, 1]` with `K = 3`. Notice how every time `running_sum - 3` appears in our checkpoint map, we've found another contiguous subarray summing to `3`.

| Step | Element | `running_sum` | Target Prefix (`running_sum - 3`) | Matches Found | Total Subarrays | Hash Map State (`sum: freq`) |
|---|---|---|---|---|---|---|
| 0 | `-` | `0` | `-` | `0` | `0` | `{0: 1}` (Starting balance) |
| 1 | `1` | `1` | `1 - 3 = -2` | `0` | `0` | `{0: 1, 1: 1}` |
| 2 | `2` | `3` | `3 - 3 = 0` | `1` (`[1, 2]`) | `1` | `{0: 1, 1: 1, 3: 1}` |
| 3 | `1` | `4` | `4 - 3 = 1` | `1` (`[2, 1]`) | `2` | `{0: 1, 1: 1, 3: 1, 4: 1}` |
| 4 | `2` | `6` | `6 - 3 = 3` | `1` (`[1, 2]`) | `3` | `{0: 1, 1: 1, 3: 1, 4: 1, 6: 1}` |
| 5 | `1` | `7` | `7 - 3 = 4` | `1` (`[2, 1]`) | `4` | `{0: 1, 1: 1, 3: 1, 4: 1, 6: 1, 7: 1}` |

### Interview Readiness: What to Say Out Loud
> *"Because the array can contain negative numbers, a sliding window isn't monotonic and would miss valid subarrays. Instead, I'll track a running prefix sum and store prefix sum frequencies in a hash map seeded with `{0: 1}`. At each element, any previous prefix equal to `running_sum - k` defines a valid subarray ending at the current index, giving us an `O(N)` single-pass solution."*

### Complexity Deconstruction
- **Subarray Sum Equals K (`subarray_sum` / `SubarraySum`):**
  - **Time Complexity:** `O(N)`. We iterate through `nums` once, performing `O(1)` average-time dictionary lookups and updates per element.
  - **Auxiliary Space:** `O(N)` in the worst case, when every prefix sum is distinct and stored in `prefix_counts`.
  - **Output Space:** `O(1)` (returns a single integer count).

### Idiomatic Code (Python & C#)

#### Problem 3: Subarray Sum Equals K (LeetCode 560)
```python
def subarray_sum(nums: list[int], k: int) -> int:
    # Base case: a prefix sum of 0 has been seen once before index 0.
    # This handles subarrays that start at index 0.
    prefix_counts: dict[int, int] = {0: 1}
    running_sum = 0
    total_subarrays = 0

    for num in nums:
        running_sum += num
        target = running_sum - k

        # Check BEFORE inserting running_sum so k = 0 doesn't match the current index with itself.
        if target in prefix_counts:
            total_subarrays += prefix_counts[target]

        # Record the current checkpoint for future indices.
        prefix_counts[running_sum] = prefix_counts.get(running_sum, 0) + 1

    return total_subarrays
```

```csharp
public int SubarraySum(int[] nums, int k) {
    // Base case: a prefix sum of 0 has been seen once before index 0.
    // This handles subarrays that start at index 0.
    var prefixCounts = new Dictionary<int, int> { { 0, 1 } };
    int runningSum = 0;
    int totalSubarrays = 0;

    foreach (int num in nums) {
        runningSum += num;
        int target = runningSum - k;

        // Check BEFORE inserting runningSum so k = 0 doesn't match the current index with itself.
        if (prefixCounts.TryGetValue(target, out int count)) {
            totalSubarrays += count;
        }

        // Record the current checkpoint for future indices.
        prefixCounts[runningSum] = prefixCounts.GetValueOrDefault(runningSum, 0) + 1;
    }

    return totalSubarrays;
}
```

### Concrete Edge-Case Dry Runs & Gotchas
- **`k = 0` with `nums = [1, -1, 0]`:**
  - Start: `{0: 1}`.
  - `1`: `running_sum = 1`, `target = 1` (0 matches) -> `{0: 1, 1: 1}`.
  - `-1`: `running_sum = 0`, `target = 0` (1 match: `[1, -1]`) -> `{0: 2, 1: 1}`.
  - `0`: `running_sum = 0`, `target = 0` (2 matches: `[1, -1, 0]` and `[0]`) -> `{0: 3, 1: 1}`. Total = `3`. Checking *before* inserting prevents counting an empty subarray!
- **Negative numbers (`nums = [1, -1, 1]`, `k = 1`):** Finds `[1]` (idx 0), `[1, -1, 1]` (idx 0..2), and `[1]` (idx 2) -> returns `3`.
- **Single element (`nums = [3]`, `k = 3`):** `running_sum = 3`, `target = 0`, matches `{0: 1}` -> returns `1`.
- **Empty array (`nums = []`, `k = 0`):** Loop does not run -> returns `0`.
- **Gotcha — Missing `{0: 1}` Base Case:** Forgetting `{0: 1}` causes you to miss every valid subarray that starts at index `0`.

---

## Level 4: Sliding Window + HashMap

### Clarifying Inputs, Boundaries & Contracts
- **Length Relationship:** What if `len(p) > len(s)`? (An anagram of `p` cannot fit inside a shorter string `s`, so return `[]` immediately).
- **Empty Strings:** What if `s` or `p` is empty? (Handle cleanly with guard clauses).
- **Character Set:** Are `s` and `p` restricted to lowercase English letters `'a'`–`'z'`? (If yes, a 26-element array gives `O(1)` comparison; if arbitrary characters, use a hash map and delete keys when their count hits `0`).

### First-Principles Progression (Naive -> Bottleneck -> Pattern Pivot)
1. **Naive Baseline:** Slide a substring of length `M = len(p)` across every starting index `i` in `s` (`0` to `N - M`). For each slice, sort it or build a fresh frequency map and compare it with `p`'s frequency map. That takes `O(N * M)` (or `O(N * M log M)` with sorting).
2. **Computational Bottleneck:** When you shift the window one step to the right—from `[left, right]` to `[left + 1, right + 1]`—almost the entire window is identical! Only two characters changed: one character entered on the right, and one character left on the left. Re-counting all `M` characters from scratch throws away `M - 1` characters of work every single step.
3. **Intuitive Hook (Sliding Magnifying Glass + Live Tally Sheet) & Pattern Pivot:** Imagine holding a **magnifying glass** sized to fit `len(p)` characters over `s`, paired with a **live tally sheet** (`window_count`) on your desk. As you slide the glass one character to the right:
   - You add `1` to the tally for the new character entering on the right.
   - If the glass is now wider than `len(p)`, you subtract `1` from the tally for the character leaving on the left.
   - If a character's count drops to `0`, you **erase it from the sheet** so `{a: 1, b: 0}` never falsely fails to match `{a: 1}`.
   - Compare your live sheet to `p`'s target sheet—if they match, record `left`!

### Visual Proof & State Trace
Let's trace `s = "cbaebabacd"` and `p = "ab"` (`len(p) = 2`, `p_count = {'a': 1, 'b': 1}`). Watch how the window expands, checks, shrinks (deleting zero-count keys), and slides into matches.

| Step | `right` (`s[right]`) | Window Before Shrink | Action (Shrink if `size > 2`) | Window `[left..right]` | `window_count` | Match `p_count`? |
|---|---|---|---|---|---|---|
| 1 | `0` (`'c'`) | `"c"` | Size 1 <= 2 (no shrink) | `[0..0]` (`"c"`) | `{'c': 1}` | No |
| 2 | `1` (`'b'`) | `"cb"` | Size 2 <= 2 (no shrink) | `[0..1]` (`"cb"`) | `{'c': 1, 'b': 1}` | No |
| 3 | `2` (`'a'`) | `"cba"` | Size 3 > 2: remove `'c'` (delete key), `left = 1` | `[1..2]` (`"ba"`) | `{'b': 1, 'a': 1}` | **Yes! Record `1`** |
| 4 | `3` (`'e'`) | `"bae"` | Size 3 > 2: remove `'b'` (delete key), `left = 2` | `[2..3]` (`"ae"`) | `{'a': 1, 'e': 1}` | No |
| 5 | `4` (`'b'`) | `"aeb"` | Size 3 > 2: remove `'a'` (delete key), `left = 3` | `[3..4]` (`"eb"`) | `{'e': 1, 'b': 1}` | No |
| 6 | `5` (`'a'`) | `"eba"` | Size 3 > 2: remove `'e'` (delete key), `left = 4` | `[4..5]` (`"ba"`) | `{'b': 1, 'a': 1}` | **Yes! Record `4`** |
| 7 | `6` (`'b'`) | `"bab"` | Size 3 > 2: decrement `'b'` (`2 -> 1`), `left = 5` | `[5..6]` (`"ab"`) | `{'a': 1, 'b': 1}` | **Yes! Record `5`** |

### Interview Readiness: What to Say Out Loud
> *"Rebuilding a frequency map for every substring of length `M` would cost `O(N * M)`. Instead, I'll maintain a fixed-size sliding window of length `len(p)` with a live frequency map—incrementing for the incoming right character, decrementing (and deleting zero-count keys) for the outgoing left character. Since the alphabet is bounded, comparing the window map to the target map at each step takes `O(1)`, giving `O(N + M)` total time."*

### Complexity Deconstruction
- **Find All Anagrams in a String (`find_anagrams` / `FindAnagrams`):**
  - **Time Complexity:** `O(N + M)`, where `N = len(s)` and `M = len(p)`. Building `p_count` takes `O(M)`. Sliding `right` across `s` takes `O(N)` steps, and comparing two maps of at most `U` unique characters takes `O(U)` (`O(1)` when `U <= 26` for lowercase English; `O(N * U)` if the alphabet is unbounded unless you maintain a `matches` counter).
  - **Auxiliary Space:** `O(U)` for `p_count` and `window_count` (`O(1)` for lowercase English).
  - **Output Space:** `O(N)` in the worst case (when every valid window is a match, e.g., `s = "aaaa"`, `p = "aa"`).

### Idiomatic Code (Python & C#)

#### Problem 4: Find All Anagrams in a String (LeetCode 438)
```python
def find_anagrams(s: str, p: str) -> list[int]:
    # Guard clause: p cannot be an anagram of any substring if p is longer than s (or empty).
    if len(p) > len(s) or not p:
        return []

    p_count: dict[str, int] = {}
    for char in p:
        p_count[char] = p_count.get(char, 0) + 1

    window_count: dict[str, int] = {}
    result: list[int] = []
    left = 0

    for right, char in enumerate(s):
        # 1. Expand window by adding the incoming right character.
        window_count[char] = window_count.get(char, 0) + 1

        # 2. Shrink window from the left if it exceeds len(p).
        if right - left + 1 > len(p):
            left_char = s[left]
            window_count[left_char] -= 1
            # Delete zero-count keys so dictionary equality stays accurate.
            if window_count[left_char] == 0:
                del window_count[left_char]
            left += 1

        # 3. Check if the current window's frequencies match p's frequencies.
        if window_count == p_count:
            result.append(left)

    return result
```

```csharp
public IList<int> FindAnagrams(string s, string p) {
    var result = new List<int>();
    // Guard clause: p cannot be an anagram of any substring if p is longer than s (or empty).
    if (p.Length > s.Length || p.Length == 0) return result;

    var pCount = new Dictionary<char, int>();
    foreach (char c in p) {
        pCount[c] = pCount.GetValueOrDefault(c, 0) + 1;
    }

    var windowCount = new Dictionary<char, int>();
    int left = 0;

    for (int right = 0; right < s.Length; right++) {
        // 1. Expand window by adding the incoming right character.
        char rightChar = s[right];
        windowCount[rightChar] = windowCount.GetValueOrDefault(rightChar, 0) + 1;

        // 2. Shrink window from the left if it exceeds p.Length.
        if (right - left + 1 > p.Length) {
            char leftChar = s[left];
            windowCount[leftChar]--;
            // Remove zero-count keys so dictionary count and equality stay accurate.
            if (windowCount[leftChar] == 0) {
                windowCount.Remove(leftChar);
            }
            left++;
        }

        // 3. Check if the current window's frequencies match p's frequencies.
        if (MapsMatch(pCount, windowCount)) {
            result.Add(left);
        }
    }

    return result;
}

private static bool MapsMatch(Dictionary<char, int> expected, Dictionary<char, int> actual) {
    if (expected.Count != actual.Count) return false;
    foreach (var kvp in expected) {
        if (!actual.TryGetValue(kvp.Key, out int count) || count != kvp.Value) {
            return false;
        }
    }
    return true;
}
```

### Concrete Edge-Case Dry Runs & Gotchas
- **`len(p) > len(s)` (`s = "ab"`, `p = "abc"`):** Guard clause triggers immediately and returns `[]`.
- **Empty `s` or `p` (`s = ""`, `p = "a"` or `s = "a"`, `p = ""`):** Guard clause returns `[]` safely without index errors.
- **All identical characters (`s = "aaaa"`, `p = "aa"`):**
  - `right = 0, 1`: window `"aa"` -> match at `0`.
  - `right = 2`: `"aaa"` shrinks to `"aa"` (`'a'` goes `3 -> 2`, key stays) -> match at `1`.
  - `right = 3`: `"aaa"` shrinks to `"aa"` -> match at `2`. Returns `[0, 1, 2]`.
- **Gotcha — Stale Zero-Count Keys:** If you forget `del window_count[left_char]` / `windowCount.Remove(leftChar)` when a count hits `0`, then `{'a': 1, 'b': 1, 'c': 0}` will fail comparison against `{'a': 1, 'b': 1}`.
- **Gotcha — Shrink Condition:** Always shrink when `right - left + 1 > len(p)` (strictly greater than), *not* `>= len(p)`, because you want to keep the window at size `len(p)` when checking for a match.
