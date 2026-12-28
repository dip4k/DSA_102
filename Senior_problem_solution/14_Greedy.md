# Phase 14: Greedy

> **Focus:** Making smart local choices that lock in a global win—tracking how far you can reach, resetting when a circular fuel tank runs dry, stretching substring boundaries to their last appearance, and counting minimum jumps layer by layer.  
> **Source Curriculum:** [`Senior_dsa_question_list.md`](../Senior_dsa_question_list.md) — Phase 14 (Problems #75–#78)

---

## 75. Jump Game (LeetCode #55)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#greedy` `#max-reach` `#boundary-scanning` |
| **LeetCode Link** | [Jump Game](https://leetcode.com/problems/jump-game/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** You are given an integer array `nums`. You are initially positioned at the array's first index (`nums[0]`), and each element in the array represents your maximum jump length at that position. Return `true` if you can reach the last index, or `false` otherwise.
- **Key Constraints:**
  - 1 <= nums.Length <= 10^4.
  - 0 <= nums[i] <= 10^5.
- **Senior Edge Cases to Defend:**
  - Single element array (nums.Length == 1 => true immediately without jumping).
  - Trapping zeros (e.g. [3, 2, 1, 0, 4] where index 3 holds 0, preventing progress).
  - Leading zero in multi-element array ([0, 2, 3] => false).
  - Huge jump capacities (nums[0] = 10^5 immediately covers the array).

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** You maintain a moving reach boundary called `maxReach`. As you walk from left to right, as long as your current index `i` is within `maxReach`, you know you can stand there and expand your reach to `max(maxReach, i + nums[i])`. If you ever reach an index `i` that sits beyond `maxReach`, there is a gap you cannot cross, so you immediately return `false`.
- **Sample 1:**
  - **Input:** `nums = [2, 3, 1, 1, 4]` => `true`
- **Sample 2:**
  - **Input:** `nums = [3, 2, 1, 0, 4]` => `false`

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)
- **3.1 The Intuitive Spark & Conceptual Metaphor:**
  - *The Expanding Flashlight Beam in the Dark:* You are stepping through a pitch-black cave across a series of stepping stones. Standing at stone i, your flashlight illuminates stones ahead up to i + nums[i]. As you walk forward, you keep updating the farthest stone illuminated so far: maxReach = max(maxReach, i + nums[i]). But there is one strict rule: you can only step on a stone if it is ALREADY illuminated (i <= maxReach). If you ever arrive at a stone i > maxReach, you are stepping into a bottomless abyss => game over, return `false`. If the illuminated beam ever touches or surpasses the final stone (maxReach >= N - 1), you are guaranteed to reach the exit!
- **3.2 The Naive Bottleneck & Redundant Computation:**
  - Recursive backtracking tries every jump length from 1 to nums[i], leading to O(2^N) overlapping paths.
  - 1D Dynamic Programming checks if any previous reachable index can jump to i, requiring O(N^2) nested loops.
  - The Greedy insight observes that we do not need to know *which* specific sequence of jumps got us to index i; as long as i <= maxReach, index i is guaranteed reachable by some valid sequence. This reduces O(N^2) to a single O(N) pass with O(1) memory.
- **3.3 The Breakthrough Insight (Why It Works):**
  - **Forward Max-Reach:** Think of `maxReach` as the farthest stone your flashlight has lit up so far. When you arrive at index `i` and see that `i <= maxReach`, you know for sure that some sequence of earlier jumps can land you on `i`—you do not need to remember *which* exact stones you stepped on. From stone `i`, you can reach up to `i + nums[i]`, so you simply stretch `maxReach` to `max(maxReach, i + nums[i])`.
  - **Backward Goal Shift:** You can also work backward from the finish line. Start with `goal = N - 1`, and walk backward from `N - 2` down to `0`. Whenever you find a stone `i` that can reach or pass your current `goal` (`i + nums[i] >= goal`), reaching `i` is now enough to guarantee you can reach the end, so you pull `goal` back to `i`. If `goal` makes it all the way back to `0`, the jump chain is valid.
- **3.4 Decision Flow & Horizon Gate (Mermaid):**

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    S["🚶 Visit index i"] --> G1{"i &lt;= maxReach?"}
    G1 -->|"❌ No (Void)"| R1["🛑 Return false"]
    G1 -->|"✅ Yes"| E["🔦 maxReach = max(maxReach, i + nums["i"])"]
    E --> G2{"maxReach &gt;= N - 1?"}
    G2 -->|"🎯 Yes"| R2["✅ Return true"]
    G2 -->|"➡️ No"| N["Advance to i + 1"]

    style S fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style G1 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style E fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style G2 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style R1 fill:#ffebee,stroke:#c62828,color:#b71c1c
    style R2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```
- **3.5 State Transition Triggers & Decision Gates:**
  - Void Gate: `if (i > maxReach) return false;`
  - Horizon Expansion: `maxReach = Math.Max(maxReach, i + nums[i]);`
  - Early Exit Gate: `if (maxReach >= nums.Length - 1) return true;`
- **3.6 Concrete Step-by-Step State Trace:**
  - *Positive Trace:* `nums = [2, 3, 1, 1, 4]`

  | Index `i` | `nums[i]` | Jump Reach (i + nums[i]) | `i <= maxReach`? | Updated `maxReach` | Victory Check (maxReach >= 4) |
  | :--- | :--- | :--- | :--- | :--- | :--- |
  | 0 | 2 | 0 + 2 = 2 | 0 <= 0 (OK) | max(0, 2) = 2 | 2 >= 4 (False) |
  | 1 | 3 | 1 + 3 = 4 | 1 <= 2 (OK) | max(2, 4) = 4 | 4 >= 4 (**True! Return true**) |

  - *Negative Trace:* `nums = [3, 2, 1, 0, 4]`

  | Index `i` | `nums[i]` | Jump Reach (i + nums[i]) | `i <= maxReach`? | Updated `maxReach` | Status |
  | :--- | :--- | :--- | :--- | :--- | :--- |
  | 0 | 3 | 0 + 3 = 3 | 0 <= 0 (OK) | 3 | Continue |
  | 1 | 2 | 1 + 2 = 3 | 1 <= 3 (OK) | 3 | Continue |
  | 2 | 1 | 2 + 1 = 3 | 2 <= 3 (OK) | 3 | Continue |
  | 3 | 0 | 3 + 0 = 3 | 3 <= 3 (OK) | 3 | Continue |
  | 4 | 4 | - | 4 <= 3 (**FAIL**) | - | **Void Breach**: Return `false` |

  - *Edge-Case Dry Runs:*
    - **Single-Element Array (`nums = [0]`):** You start at index `0`, which is already the last index (`nums.Length == 1`), so the guard clause returns `true` immediately with zero jumps.
    - **Leading Zero (`nums = [0, 2, 3]`):** At `i = 0`, `0 <= 0` passes and `maxReach` stays `0 + 0 = 0`. Next, at `i = 1`, `1 > maxReach` triggers the void check and returns `false` right away.

- **3.7 How to Recognize This Pattern (Interview Trigger Cues):**
  - Look for problems asking *whether* you can reach the end of an array or timeline where each position gives you a forward reach `[i, i + jump[i]]`.
  - Notice that landing on an earlier stone never hurts your future options, which means you do not need to track every possible path—only the single farthest boundary `maxReach` you can reach so far.

- **3.8 What to Say Out Loud (Live Interview Talk Track):**
  - **Naive Baseline:** *"A straightforward brute-force approach would use recursion or 1D Dynamic Programming, checking from each reachable index `i` whether we can jump to any `i + step`, which takes `O(N^2)` time."*
  - **Spotting the Bottleneck:** *"The bottleneck is that we keep re-checking the same downstream indices from multiple starting stones, even though we only care whether an index is reachable, not how many ways we can get there."*
  - **The Greedy Pivot:** *"Instead of tracking a boolean `dp` array, I can track a single integer `maxReach`—the farthest index reachable so far. As I scan left to right, if `i > maxReach`, I'm stuck and return `false`. Otherwise, I update `maxReach = max(maxReach, i + nums[i])` and return `true` as soon as `maxReach >= N - 1`. That drops time to `O(N)` and space to `O(1)`."*

### 4. Approach & Complexity Deconstruction
- **4.1 Anchor Points & Approach Selection Criteria:**
  - **Approach 1 (Forward Max-Reach Expansion):** This is the preferred choice in production and interviews because it can exit early the moment `maxReach >= n - 1` without scanning the rest of the array.
  - **Approach 2 (Backward Goal Shift):** This alternative scans backward from the end toward index `0` and is great if an interviewer asks you to explain the intuition from the finish line back to the start.
- **4.2 Step-by-Step Natural Progression Flow:**
  - *Step 1:* Start by handling small arrays (`nums.Length == 1` returns `true` immediately) and initialize `maxReach = 0`.
  - *Step 2:* Walk through each index `i` from `0` to `n - 1`.
  - *Step 3:* First check if `i > maxReach`; if so, you have hit an unreachable gap and must return `false`. Otherwise, expand `maxReach` to `max(maxReach, i + nums[i])`, and return `true` early if `maxReach >= n - 1`.
  - *Step 4:* If the loop completes without hitting any gap, return `true`.
- **4.3 Alternative Approaches Analysis:**
  - You could solve this with 1D Dynamic Programming by maintaining a `bool[] dp` array where `dp[0] = true` and marking every reachable `i + step` as `true`. While easy to reason about, it requires `O(N^2)` time and `O(N)` space, making it much slower than the greedy pass.
- **4.4 Multi-Dimensional Complexity & Trade-Off Matrix:**

| Approach | Time (Best) | Time (Avg/Worst) | Auxiliary Space | Early Termination |
| :--- | :--- | :--- | :--- | :--- |
| **Forward Max-Reach** | O(1) | O(N) | O(1) | Yes (Instant exit on maxReach >= N-1) |
| **Backward Goal Shift**| O(N) | O(N) | O(1) | No (Full backward scan) |
| **1D Dynamic Programming**| O(N) | O(N^2) | O(N) | Moderate |

### 5. Production Implementations (C# & Python)

#### C# (.NET 8/9)

```csharp
// ============================================================================
// ARCHITECTURE ANCHOR: Jump Game
// Primary: Forward Max-Reach Greedy Horizon (O(N) Time, O(1) Space, Early Exit)
// Secondary: Backward Target Goal Pull (O(N) Time, O(1) Space)
// Invariant: If cursor i <= maxReach, position i is reachable from origin
// ============================================================================

public class Solution
{
    /// <summary>
    /// Evaluates reachability to the last index using forward max-reach horizon expansion.
    /// Exits early the instant the last index falls within reach.
    /// </summary>
    public bool CanJump(int[] nums)
    {
        if (nums == null || nums.Length == 0) return false;
        if (nums.Length == 1) return true;

        int maxReach = 0;
        int target = nums.Length - 1;

        for (int i = 0; i < nums.Length; i++)
        {
            // Void Breach Gate: Stepped beyond the maximum reachable horizon
            if (i > maxReach)
            {
                return false;
            }

            // Invariant Expansion: Update the farthest reachable stepping stone
            maxReach = Math.Max(maxReach, i + nums[i]);

            // Early Victory Gate: Target is already reachable; skip remaining computations
            if (maxReach >= target)
            {
                return true;
            }
        }

        return true;
    }
}

public class SolutionBackward
{
    /// <summary>
    /// Evaluates reachability by pulling the target goal backward from N-1 toward 0.
    /// </summary>
    public bool CanJump(int[] nums)
    {
        if (nums == null || nums.Length == 0) return false;

        int goal = nums.Length - 1;

        // Invariant: If index i can reach the current goal, i becomes the new goal
        for (int i = nums.Length - 2; i >= 0; i--)
        {
            if (i + nums[i] >= goal)
            {
                goal = i;
            }
        }

        // Complete reachability implies origin index 0 is capable of initiating the chain
        return goal == 0;
    }
}
```

#### Python (3.11+)

```python
from typing import List


class Solution:
    def can_jump(self, nums: List[int]) -> bool:
        """
        Determines whether the last index is reachable using a forward max-reach horizon.
        Time: O(N) | Auxiliary Space: O(1)
        """
        if not nums:
            return False
        if len(nums) == 1:
            return True

        max_reach = 0
        target = len(nums) - 1

        for i, jump in enumerate(nums):
            # Void Breach Gate: we cannot even reach index i from any earlier stone
            if i > max_reach:
                return False

            # Expand the illuminated horizon from index i
            max_reach = max(max_reach, i + jump)

            # Early Exit Gate: the final index is already within reach
            if max_reach >= target:
                return True

        return True


class SolutionBackward:
    def can_jump(self, nums: List[int]) -> bool:
        """
        Pulls the target goal backward from the end toward index 0.
        Time: O(N) | Auxiliary Space: O(1)
        """
        if not nums:
            return False

        goal = len(nums) - 1

        # If index i can reach the current goal, i becomes the new goal
        for i in range(len(nums) - 2, -1, -1):
            if i + nums[i] >= goal:
                goal = i

        return goal == 0
```

---

## 76. Gas Station (LeetCode #134)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#greedy` `#circular-array` `#running-deficit` `#prefix-inversion` |
| **LeetCode Link** | [Gas Station](https://leetcode.com/problems/gas-station/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** There are n gas stations along a circular route, where the amount of gas at the i-th station is `gas[i]`. It costs `cost[i]` of gas to travel from station i to station i + 1. You begin the journey with an empty tank at one of the gas stations. Return the starting gas station's index if you can travel around the circuit once in the clockwise direction; otherwise return `-1`. If a solution exists, it is guaranteed to be unique.
- **Key Constraints:**
  - n == gas.Length == cost.Length in [1, 10^5].
  - 0 <= gas[i], cost[i] <= 10^4.
- **Senior Edge Cases to Defend:**
  - Sum gas < Sum cost (Total gas across all stations is strictly less than total cost; mathematically impossible, return `-1`).
  - Single station circuit (n = 1: can complete if gas[0] >= cost[0], else `-1`).
  - Massive deficit at station 0, followed by huge surpluses later in the circuit.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** You combine a global fuel check with a local reset rule. If total gas across all stations is at least total cost, a valid starting point is guaranteed to exist. As you drive from a candidate `start`, if your `currentTank` ever drops below `0` at station `i`, none of the stations from `start` through `i` can succeed either—so you reset your tank to `0` and jump your candidate `start` directly to `i + 1`.
- **Sample 1:**
  - **Input:** `gas = [1, 2, 3, 4, 5]`, `cost = [3, 4, 5, 1, 2]`
  - **Output:** `3`
- **Sample 2:**
  - **Input:** `gas = [2, 3, 4]`, `cost = [3, 4, 3]`
  - **Output:** `-1` (Total gas 9 < Total cost 10)

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)
- **3.1 The Intuitive Spark & Conceptual Metaphor:**
  - *The Car with the Fuel Deficit:* Imagine driving around a circular racetrack. At each station, your net fuel gain is diff[i] = gas[i] - cost[i].
    1. **The Global Balance:** If the entire circuit runs a net deficit (Sum diff < 0), no car can ever complete a lap, regardless of where it starts.
    2. **The Candidate Pruning Leap:** Suppose you start at station A with tank 0 and run completely dry between station B and B+1 (currentTank < 0). Could any intermediate station C between A and B have been the valid starting point? **NO!** Why? Because when driving from A to C, your tank was >= 0 (otherwise you would have stalled before reaching C). Thus, arriving at C from A gave you *bonus* gas! If starting at A and arriving at C with bonus gas still caused you to fail at B, starting at C with *zero* gas will fail even faster!
    - Therefore, the entire range [A, B] is disqualified in one fell swoop! Jump candidate start to B + 1!
- **3.2 The Naive Bottleneck & Redundant Computation:**
  - Simulating a full circuit starting from each station i in [0, n - 1] takes O(N^2) time.
  - The deficit reset pruning eliminates re-testing disqualified candidate stations, reducing exploration to a single O(N) pass.
- **3.3 The Breakthrough Insight (Why It Works):**
  - **Why Skipping `[start .. i]` Is Safe:** Suppose you start at station `start` with an empty tank and make it through some middle station `C` before finally running out of gas at station `i`. Because you didn't stall at `C`, you arrived at `C` with zero or more gallons of leftover gas in your tank. Now ask yourself: if you couldn't survive to station `i` even with that extra fuel cushion, could you possibly survive if you started fresh at `C` with an empty tank? Of course not—you would run dry even sooner. That is why we can safely throw away every station from `start` through `i` in one jump and try `i + 1` next.
  - **Why One Pass Is Enough:** As long as the entire circuit has at least as much total gas as total cost (`totalSurplus >= 0`), any surplus waiting in the remaining stations is guaranteed to cover the deficits we hit earlier. So the last surviving candidate `startingStation` is guaranteed to make it all the way around.
- **3.4 Deficit Reset & Candidate Pruning Flow (Mermaid):**

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    S["⛽ Station i: net = gas["i"] - cost["i"]"] --> A["totalSurplus += net<br/>currentTank += net"]
    A --> G1{"currentTank &lt; 0?"}
    G1 -->|"❌ Yes (Empty)"| R["🔄 Discard [start..i]<br/>start = i + 1, tank = 0"]
    G1 -->|"✅ No (OK)"| K["Keep current start"]
    R --> E{"End of circuit?"}
    K --> E
    E -->|"Yes"| F{"totalSurplus &gt;= 0?"}
    F -->|"✅ Yes"| OK["🎯 Return start"]
    F -->|"❌ No"| NO["🛑 Return -1"]

    style S fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style G1 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style R fill:#ffebee,stroke:#c62828,color:#b71c1c
    style OK fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style NO fill:#ffebee,stroke:#c62828,color:#b71c1c
```
- **3.5 State Transition Triggers & Decision Gates:**
  - Accumulation: `totalSurplus += diff; currentTank += diff;`
  - Deficit Reset Gate:
    ```csharp
    if (currentTank < 0)
    {
        startingStation = i + 1;
        currentTank = 0;
    }
    ```
  - Global Solvability Gate: `return totalSurplus >= 0 ? startingStation : -1;`
- **3.6 Concrete Step-by-Step State Trace:**
  - Input: `gas = [1, 2, 3, 4, 5]`, `cost = [3, 4, 5, 1, 2]`
  - Net diffs: `[-2, -2, -2, +3, +3]`

  | Station `i` | `gas[i]` | `cost[i]` | Net `diff` | `totalSurplus` | `currentTank` Before | `currentTank` After | Reset Triggered? | Candidate `startingStation` |
  | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
  | 0 | 1 | 3 | -2 | -2 | 0 | -2 | **Yes** (< 0) | 0 + 1 = 1 |
  | 1 | 2 | 4 | -2 | -4 | 0 | -2 | **Yes** (< 0) | 1 + 1 = 2 |
  | 2 | 3 | 5 | -2 | -6 | 0 | -2 | **Yes** (< 0) | 2 + 1 = 3 |
  | 3 | 4 | 1 | +3 | -3 | 0 | +3 | No (>= 0) | 3 |
  | 4 | 5 | 2 | +3 | 0 | +3 | +6 | No (>= 0) | 3 |

  *Termination Check:* `totalSurplus == 0 >= 0` => Return `startingStation = 3`.

  - *Edge-Case Dry Runs:*
    - **Single Station Deficit (`gas = [2]`, `cost = [3]`):** At `i = 0`, `net = -1`, `totalSurplus = -1`, and `currentTank = -1 < 0`, which sets `startingStation = 1` and `currentTank = 0`. After the loop, `totalSurplus < 0` returns `-1`.
    - **Single Station Break-Even (`gas = [4]`, `cost = [4]`):** At `i = 0`, `net = 0`, `totalSurplus = 0`, and `currentTank = 0 >= 0`. Since `totalSurplus >= 0`, it returns `0`.

- **3.7 How to Recognize This Pattern (Interview Trigger Cues):**
  - Look for circular array problems where each step adds a gain and subtracts a cost (`gas[i] - cost[i]`), and you need to find a starting index that keeps a running total non-negative.
  - Whenever running into a negative balance at index `i` disqualifies the entire prefix `[start .. i]`, you can combine a global sum check with a single-pass greedy reset.

- **3.8 What to Say Out Loud (Live Interview Talk Track):**
  - **Naive Baseline:** *"The brute-force approach is to try starting at every station from `0` to `n - 1` and simulate a full lap around the circle, which takes `O(N^2)` time."*
  - **Spotting the Bottleneck:** *"We're doing a lot of repeated work by re-testing intermediate stations that we already drove through and failed from."*
  - **The Greedy Pivot:** *"If I start at `A` and run out of gas at `B`, I had non-negative gas when I passed any station `C` in between. Starting fresh at `C` with zero gas would give me even less fuel, so `C` can't succeed either. That lets me skip the whole `[A .. B]` range and set my next candidate to `B + 1`. As long as total gas is at least total cost, that surviving candidate is guaranteed to finish the loop in `O(N)` time and `O(1)` space."*

### 4. Approach & Complexity Deconstruction
- **4.1 Anchor Points & Approach Selection Criteria:**
  - **Approach 1 (Single-Pass Greedy Deficit Jump):** This is the standard optimal approach for interviews. It tracks both the running tank and the total surplus in one linear pass using `O(N)` time and `O(1)` auxiliary space.
  - **Approach 2 (Minimum Valley Prefix Sum):** This alternative tracks the deepest dip in the cumulative fuel curve. Starting right after that lowest valley ensures your tank never dips below zero for the rest of the lap.
- **4.2 Step-by-Step Natural Progression Flow:**
  - *Step 1:* Initialize `totalSurplus = 0`, `currentTank = 0`, and `startingStation = 0`.
  - *Step 2:* Loop through each station `i`, compute `netGain = gas[i] - cost[i]`, and add it to both `totalSurplus` and `currentTank`.
  - *Step 3:* Whenever `currentTank < 0`, discard the current prefix by setting `startingStation = i + 1` and resetting `currentTank = 0`.
  - *Step 4:* After the loop, return `startingStation` if `totalSurplus >= 0`; otherwise, return `-1`.
- **4.3 Alternative Approaches Analysis:**
  - The brute-force alternative simulates a full `N`-step circular lap from each of the `N` possible starting stations. While easy to verify, it takes `O(N^2)` time and times out on `N = 10^5` inputs.
- **4.4 Multi-Dimensional Complexity & Trade-Off Matrix:**

| Approach | Time Complexity | Auxiliary Space | Pass Count | Mathematical Foundation |
| :--- | :--- | :--- | :--- | :--- |
| **Greedy Deficit Jump** | O(N) | O(1) | 1 Pass | Disqualification Induction |
| **Min Valley Prefix Sum** | O(N) | O(1) | 1 Pass | Cumulative Inflection Point |
| **Brute Force Simulation** | O(N^2) | O(1) | N Passes | Direct Verification |

### 5. Production Implementations (C# & Python)

#### C# (.NET 8/9)

```csharp
// ============================================================================
// ARCHITECTURE ANCHOR: Gas Station
// Primary: Single-Pass Greedy Deficit Reset (O(N) Time, O(1) Space)
// Secondary: Minimum Valley Prefix Sum Invariant (O(N) Time, O(1) Space)
// Invariant: If path from start to i fails, no station in [start, i] can succeed
// ============================================================================

public class Solution
{
    /// <summary>
    /// Determines the starting gas station in a single linear pass using greedy deficit resets.
    /// </summary>
    public int CanCompleteCircuit(int[] gas, int[] cost)
    {
        ArgumentNullException.ThrowIfNull(gas);
        ArgumentNullException.ThrowIfNull(cost);

        int totalSurplus = 0;
        int currentTank = 0;
        int startingStation = 0;

        for (int i = 0; i < gas.Length; i++)
        {
            int netGain = gas[i] - cost[i];
            totalSurplus += netGain;
            currentTank += netGain;

            // Invariant Gate: Running deficit detected
            // If currentTank drops below zero, starting at any station in [startingStation, i] is doomed
            if (currentTank < 0)
            {
                // Greedily advance candidate start to the next unexplored station
                startingStation = i + 1;
                // Reset active tank to zero for the new candidate journey
                currentTank = 0;
            }
        }

        // Global Conservation Gate: If total fuel >= total cost, startingStation is guaranteed valid
        return totalSurplus >= 0 ? startingStation : -1;
    }
}

public class SolutionValley
{
    /// <summary>
    /// Determines the starting station by finding the global minimum valley of the cumulative prefix fuel curve.
    /// The station immediately following the deepest valley eliminates all negative tank dips.
    /// </summary>
    public int CanCompleteCircuit(int[] gas, int[] cost)
    {
        int totalSurplus = 0;
        int minSurplus = int.MaxValue;
        int minIndex = -1;

        for (int i = 0; i < gas.Length; i++)
        {
            totalSurplus += gas[i] - cost[i];

            // Track deepest cumulative deficit point along the circuit
            if (totalSurplus < minSurplus)
            {
                minSurplus = totalSurplus;
                minIndex = i;
            }
        }

        // If circuit is globally feasible, start at station right after the deepest deficit
        return totalSurplus >= 0 ? (minIndex + 1) % gas.Length : -1;
    }
}
```

#### Python (3.11+)

```python
from typing import List


class Solution:
    def can_complete_circuit(self, gas: List[int], cost: List[int]) -> int:
        """
        Finds the unique valid starting station in one pass using greedy deficit resets.
        Time: O(N) | Auxiliary Space: O(1)
        """
        total_surplus = 0
        current_tank = 0
        starting_station = 0

        for i in range(len(gas)):
            net_gain = gas[i] - cost[i]
            total_surplus += net_gain
            current_tank += net_gain

            # If the tank drops below 0, no station in [starting_station, i] can succeed
            if current_tank < 0:
                starting_station = i + 1
                current_tank = 0

        # Total gas must be at least total cost for any valid circuit to exist
        return starting_station if total_surplus >= 0 else -1


class SolutionValley:
    def can_complete_circuit(self, gas: List[int], cost: List[int]) -> int:
        """
        Starts immediately after the deepest cumulative fuel deficit valley.
        Time: O(N) | Auxiliary Space: O(1)
        """
        total_surplus = 0
        min_surplus = float("inf")
        min_index = -1

        for i in range(len(gas)):
            total_surplus += gas[i] - cost[i]
            if total_surplus < min_surplus:
                min_surplus = total_surplus
                min_index = i

        return (min_index + 1) % len(gas) if total_surplus >= 0 else -1
```

---

## 77. Partition Labels (LeetCode #763)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | 🔥 High |
| **Pattern Tags** | `#greedy` `#two-pointers` `#last-occurrence-map` `#interval-merge` |
| **LeetCode Link** | [Partition Labels](https://leetcode.com/problems/partition-labels/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** You are given a string `s`. We want to partition the string into as many parts as possible so that each letter appears in at most one part. Return a list of integers representing the size of these parts.
- **Key Constraints:**
  - 1 <= s.Length <= 500.
  - `s` consists of lowercase English letters (`'a'` through `'z'`).
- **Senior Edge Cases to Defend:**
  - All characters identical (s = "aaaaa" => [5]).
  - All characters unique (s = "abcdef" => [1, 1, 1, 1, 1, 1]).
  - Interlocking characters extending across the entire string.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** First, record the last index where each character appears in `s`. Then sweep left to right, stretching your active partition boundary `end = max(end, last[s[i]])` to cover every character you have seen so far. The moment your cursor `i` catches up to `end`, none of those characters appear again later, so you can safely close the partition and start a new one.
- **Sample 1:**
  - **Input:** `s = "ababcbacadefegdehijhklij"`
  - **Output:** `[9, 7, 8]` (partitions: `"ababcbaca"`, `"defegde"`, `"hijhklij"`)
- **Sample 2:**
  - **Input:** `s = "eccbbbbdec"`
  - **Output:** `[10]`

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)
- **3.1 The Intuitive Spark & Conceptual Metaphor:**
  - *The Elastic Leash / Captive Character Horizon:* Imagine every character in the string holds an elastic leash anchored to its final appearance in the string: last[c]. As you walk from left to right:
    - You grab the leash of character s[i].
    - Your active boundary end must stretch to the farthest leash you are holding: end = max(end, last[s[i]]).
    - You must continue walking until you reach end.
    - The magical moment i == end: You have walked past the anchor of *every single leash* you picked up since start! Not a single character inside [start, end] exists beyond this line. Snip the partition, record its length (end - start + 1), and start walking the next segment.
- **3.2 The Naive Bottleneck & Redundant Computation:**
  - Repeatedly scanning forward to find the remaining occurrences of characters takes O(N^2) time.
  - A pre-computation pass records the last occurrence of all 26 lowercase English letters in O(N) time and O(1) fixed auxiliary memory (26 integers).
- **3.3 The Breakthrough Insight (Why It Works):**
  - **Why Cutting at `i == end` Is Always Optimal:** As you scan from left to right, `end` tracks the farthest last-appearance of every character you have picked up in the current chunk. The moment your cursor `i` catches up to `end`, you know for certain that none of the characters inside `[start ... i]` ever appear again later in the string. That makes `i` the *earliest* safe place to cut—and cutting as early as possible keeps each piece as short as it can be, which maximizes the total number of parts.
- **3.4 Partition Sealing Flow (Mermaid):**

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    S["🔤 Read char s[i]"] --> E["📏 end = max(end, last[s[i]])"]
    E --> G{"i == end?"}
    G -->|"✅ Yes (All leashes end)"| C["✂️ Commit end - start + 1<br/>start = i + 1"]
    G -->|"➡️ No (Extend chunk)"| N["Advance to i + 1"]

    style S fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style E fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style G fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style C fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```
- **3.5 State Transition Triggers & Decision Gates:**
  - Leash Expansion: `end = Math.Max(end, lastOccurrence[s[i] - 'a']);`
  - Sealing Gate:
    ```csharp
    if (i == end)
    {
        result.Add(end - start + 1);
        start = i + 1;
    }
    ```
- **3.6 Concrete Step-by-Step State Trace:**
  - Input: `s = "ababcbacadefegdehijhklij"`
  - Last occurrences: `a: 8, b: 5, c: 7, d: 14, e: 15, f: 11, g: 13, h: 19, i: 22, j: 23, k: 20, l: 21`

  | Step `i` | Char `s[i]` | `last[s[i]]` | Active `end` Before | Updated `end` | `i == end`? | Partition Committed |
  | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
  | 0 | 'a' | 8 | 0 | max(0, 8) = 8 | 0 == 8 (No) | - |
  | 1 | 'b' | 5 | 8 | max(8, 5) = 8 | 1 == 8 (No) | - |
  | ... | ... | ... | 8 | 8 | ... | - |
  | 8 | 'a' | 8 | 8 | 8 | **8 == 8 (YES)** | Add 8 - 0 + 1 = 9; `start = 9` |
  | 9 | 'd' | 14 | 8 | max(8, 14) = 14 | 9 == 14 (No) | - |
  | 10 | 'e' | 15 | 14 | max(14, 15) = 15| 10 == 15 (No) | - |
  | ... | ... | ... | 15 | 15 | ... | - |
  | 15 | 'e' | 15 | 15 | 15 | **15 == 15 (YES)**| Add 15 - 9 + 1 = 7; `start = 16` |

  - *Edge-Case Dry Runs:*
    - **All-Identical Characters (`s = "aaaa"`):** `last['a'] = 3`. At `i = 0`, `end` jumps to `3`. At `i = 1` and `i = 2`, `i != end` so we keep walking. Only at `i = 3 == end` do we commit `3 - 0 + 1 = 4`, returning `[4]`.
    - **All-Unique Characters (`s = "abc"`):** Every character's last occurrence is its own index (`last['a'] = 0`, `last['b'] = 1`, `last['c'] = 2`). At each step, `i == end`, so we cut after every single character and return `[1, 1, 1]`.

- **3.7 How to Recognize This Pattern (Interview Trigger Cues):**
  - Look for problems that ask you to split a string or sequence into the *maximum* number of contiguous parts such that identical items (or coupled elements) never cross a partition boundary.
  - Precomputing the last index of each item turns the problem into a single boundary-stretching sweep where you cut whenever `i == end`.

- **3.8 What to Say Out Loud (Live Interview Talk Track):**
  - **Naive Baseline:** *"A naive approach would check at each index whether any character seen so far appears later in the string by scanning forward, which takes `O(N^2)` time."*
  - **Spotting the Bottleneck:** *"Repeatedly scanning the rest of the string to check if a character appears again is redundant—we can find every character's final index once upfront."*
  - **The Greedy Pivot:** *"I'll do a quick `O(N)` pass to record the last occurrence of each of the 26 letters. Then in a second pass, I'll track a partition's `start` and stretch `end = max(end, last[s[i]])`. Whenever `i == end`, every character in the current window ends at or before `i`, so I can greedily cut right there and maximize the number of parts in `O(N)` time and `O(1)` auxiliary space."*

### 4. Approach & Complexity Deconstruction
- **4.1 Anchor Points & Approach Selection Criteria:**
  - **Approach 1 (Last Occurrence Array + Two Pointers):** This is the optimal C# and Python approach. In C#, using `stackalloc int[26]` keeps the lookup table on the stack with zero GC heap allocations and great L1 CPU cache locality.
  - **Approach 2 (Interval Merging Formulation):** You can also record the `[first, last]` span for each character and merge overlapping intervals. It gives the exact same result, though it requires sorting up to 26 intervals.
- **4.2 Step-by-Step Natural Progression Flow:**
  - *Step 1:* Make a first pass over `s` to record the last index of each lowercase letter in a fixed 26-element array or map.
  - *Step 2:* Initialize `start = 0` and `end = 0` for the second pass.
  - *Step 3:* For each index `i`, stretch `end` to `max(end, last[s[i]])`.
  - *Step 4:* Whenever `i == end`, append `end - start + 1` to the result list and advance `start = i + 1`.
- **4.3 Alternative Approaches Analysis:**
  - Mapping each letter to its `[first, last]` span and running Merge Intervals is a great conceptual bridge if you already recognize interval problems, but it adds unnecessary sorting work compared to the direct two-pass sweep.
- **4.4 Multi-Dimensional Complexity & Trade-Off Matrix:**

Note that we explicitly separate **Auxiliary Space** (working memory used by the algorithm) from **Output Space** (the returned list of partition lengths, which grows to `O(N)` when every character in `s` is unique).

| Approach | Time Complexity | Auxiliary Space | Output Space | Heap Allocations |
| :--- | :--- | :--- | :--- | :--- |
| **Last Occurrence + Two Pointers** | O(N) | O(1) (26 ints via `stackalloc`) | O(N) worst-case (all unique chars) | Zero (excluding result list) |
| **Interval Merging** | O(N + 26 log 26) = O(N) | O(1) (at most 26 intervals) | O(N) worst-case (all unique chars) | Allocates interval array |

### 5. Production Implementations (C# & Python)

#### C# (.NET 8/9)

```csharp
// ============================================================================
// ARCHITECTURE ANCHOR: Partition Labels
// Primary: Last-Occurrence Map + Greedy Two-Pointer Sweep (O(N) Time, O(1) Space)
// Invariant: Partition is sealed at index i iff i == max(lastOccurrence of all seen chars)
// Memory: Uses stackalloc Span<int> to eliminate GC heap allocation overhead
// ============================================================================

public class Solution
{
    /// <summary>
    /// Partitions string into maximum valid parts using greedy horizon expansion.
    /// Employs stackalloc for high-throughput zero-GC execution.
    /// </summary>
    public IList<int> PartitionLabels(string s)
    {
        var result = new List<int>();
        if (string.IsNullOrEmpty(s)) return result;

        // Pass 1: Record the absolute last occurrence index of each of the 26 characters
        // stackalloc allocates 104 bytes on the execution thread stack, bypassing the GC entirely
        Span<int> lastOccurrence = stackalloc int[26];
        for (int i = 0; i < s.Length; i++)
        {
            lastOccurrence[s[i] - 'a'] = i;
        }

        // Pass 2: Greedily expand the current partition horizon to cover all occurrences
        int start = 0;
        int end = 0;

        for (int i = 0; i < s.Length; i++)
        {
            // Expand boundary to encompass the last appearance of current character
            end = Math.Max(end, lastOccurrence[s[i] - 'a']);

            // Sealing Invariant Gate: Cursor has caught up with the farthest character leash
            if (i == end)
            {
                // Commit partition length
                result.Add(end - start + 1);
                // Start a fresh partition immediately at the next character
                start = i + 1;
            }
        }

        return result;
    }
}
```

#### Python (3.11+)

```python
from typing import List


class Solution:
    def partition_labels(self, s: str) -> List[int]:
        """
        Partitions string into as many parts as possible so each letter appears in at most one part.
        Time: O(N) | Auxiliary Space: O(1) (at most 26 lowercase letters)
        """
        if not s:
            return []

        # Pass 1: Record the last index where each character appears
        last_occurrence = {ch: idx for idx, ch in enumerate(s)}

        result: List[int] = []
        start = 0
        end = 0

        # Pass 2: Stretch the active boundary to cover every seen character's last occurrence
        for i, ch in enumerate(s):
            end = max(end, last_occurrence[ch])

            # All characters in [start, i] end at or before i, so we can safely cut here
            if i == end:
                result.append(end - start + 1)
                start = i + 1

        return result
```

---

## 78. Jump Game II (LeetCode #45)

| Attribute | Specification |
| :--- | :--- |
| **Difficulty** | 🟡 Medium |
| **Priority** | ⭐ Core |
| **Pattern Tags** | `#greedy` `#bfs-layers` `#jump-horizons` `#minimum-jumps` |
| **LeetCode Link** | [Jump Game II](https://leetcode.com/problems/jump-game-ii/) |

### 1. Problem Detail & Constraints
- **Formal Statement:** Given a 0-indexed array of integers `nums` of length n, you are initially positioned at `nums[0]`. Each element `nums[i]` represents the maximum length of a forward jump from index i. Return the minimum number of jumps to reach `nums[n - 1]`. (It is guaranteed that you can reach the last index).
- **Key Constraints:**
  - 1 <= nums.Length <= 10^4.
  - 0 <= nums[i] <= 1000.
  - A solution is guaranteed to exist.
- **Senior Edge Cases to Defend:**
  - nums.Length == 1 => 0 jumps needed (already at destination).
  - First jump from index 0 covers the entire array => 1 jump.
  - Intermediate zeros that must be bypassed by earlier jumps.

### 2. Summary & Sample Input / Output
- **Conceptual Essence:** You simulate Breadth-First Search (BFS) layers without needing a queue. Each jump level covers a contiguous range `[currStart, currEnd]`, and while scanning through that range, you track the `farthest` index reachable for the next jump. The moment your cursor `i` reaches `currEnd`, you increment `jumps` and advance `currEnd` to `farthest`.
- **Sample 1:**
  - **Input:** `nums = [2, 3, 1, 1, 4]`
  - **Output:** `2` (jump 1 step from 0 to 1, then 3 steps from 1 to 4)
- **Sample 2:**
  - **Input:** `nums = [2, 3, 0, 1, 4]`
  - **Output:** `2`

### 3. Traversal Theory & Mental Model (State / Cursor Architecture)
- **3.1 The Intuitive Spark & Conceptual Metaphor:**
  - *Layered BFS Wavefronts without a Queue:* Minimum steps to reach a target in an unweighted graph is the textbook definition of Breadth-First Search. In a graph, you would use a FIFO queue. But notice the structure here: from any range of positions reachable in J jumps, all newly reachable positions form a contiguous forward interval!
    - Level 0 (0 jumps): [0, 0]
    - Level 1 (1 jump): [1, nums[0]]
    - Level 2 (2 jumps): [Level_1.end + 1, max_i in Level_1 (i + nums[i])]
  - Because each BFS generation is simply an interval on the 1D line, we can track the generation boundary with just two integers: `currEnd` (the end of the current jump horizon) and `farthest` (the farthest point discovered for the next jump horizon)!
- **3.2 The Naive Bottleneck & Redundant Computation:**
  - 1D Dynamic Programming: `dp[i]` represents min jumps to reach i. For each i, update all reachable forward neighbors => O(N^2) time.
  - An explicit BFS queue pushes overlapping intervals, requiring visited sets and O(N) queue memory.
  - Greedy horizon tracking runs in optimal O(N) time with O(1) auxiliary memory.
- **3.3 The Breakthrough Insight (Why It Works):**
  - **How Two Pointers Replace a BFS Queue:** Think of `currEnd` as the edge of the area you can reach using your current number of `jumps`, and `farthest` as the farthest spot you have scouted for your *next* jump. While your cursor `i` is still inside your current layer (`i <= currEnd`), you are just checking every stone in that layer and pushing `farthest` forward. The moment `i` hits `currEnd`, you have finished scanning the entire layer, so you commit one more jump (`jumps++`) and move your boundary out to `farthest` (`currEnd = farthest`). Notice that the loop stops at `N - 2` because once you land on `N - 1`, you have already arrived—you never need to spend another jump from the finish line.
- **3.4 Layered BFS Horizon Flow (Mermaid):**

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    S["🔍 Scan i in 0..N-2"] --> F["⚡ farthest = max(farthest, i + nums["i"])"]
    F --> G1{"i == currEnd?"}
    G1 -->|"➡️ No"| S
    G1 -->|"✅ Yes (Layer done)"| J["🦘 jumps++<br/>currEnd = farthest"]
    J --> G2{"currEnd &gt;= N - 1?"}
    G2 -->|"🎯 Yes"| B["🛑 Break & return jumps"]
    G2 -->|"➡️ No"| S

    style S fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style F fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style G1 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style J fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style B fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```
- **3.5 State Transition Triggers & Decision Gates:**
  - Exploration Gate: `farthest = Math.Max(farthest, i + nums[i]);`
  - Generation Exhaustion Gate:
    ```csharp
    if (i == currEnd)
    {
        jumps++;
        currEnd = farthest;
        if (currEnd >= nums.Length - 1) break; // Early exit
    }
    ```
- **3.6 Concrete Step-by-Step State Trace:**
  - Input: `nums = [2, 3, 1, 1, 4]` (n = 5, loop runs up to i = 3)

  | Step `i` | `nums[i]` | Reach (i + nums[i]) | `farthest` | `currEnd` | `i == currEnd`? | `jumps` |
  | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
  | Init | - | - | 0 | 0 | - | 0 |
  | 0 | 2 | 0 + 2 = 2 | max(0, 2) = 2 | 0 | **0 == 0 (YES)** | `jumps = 1`, `currEnd = 2` |
  | 1 | 3 | 1 + 3 = 4 | max(2, 4) = 4 | 2 | 1 == 2 (No) | 1 |
  | 2 | 1 | 2 + 1 = 3 | max(4, 3) = 4 | 2 | **2 == 2 (YES)** | `jumps = 2`, `currEnd = 4` => Early exit (4 >= 4) |

  *Result:* `jumps = 2`.

  - *Edge-Case Dry Runs:*
    - **Single-Element Array (`nums = [0]`):** Since `nums.Length <= 1`, you are already at the last index, so the guard clause returns `0` immediately.
    - **First Jump Covers Everything (`nums = [5, 1, 1, 1]`):** At `i = 0`, `farthest` becomes `0 + 5 = 5`. Since `i == currEnd` (`0 == 0`), `jumps` becomes `1` and `currEnd` becomes `5`. Because `currEnd >= 3`, the loop breaks early and returns `1`.

- **3.7 How to Recognize This Pattern (Interview Trigger Cues):**
  - Look for problems asking for the *minimum* number of jumps or steps to cross a 1D array where each position lets you reach a contiguous forward interval `[i + 1, i + nums[i]]`.
  - Because every BFS layer on a 1D line is a contiguous interval, you can replace an `O(N)` queue with two boundary pointers (`currEnd` and `farthest`).

- **3.8 What to Say Out Loud (Live Interview Talk Track):**
  - **Naive Baseline:** *"To find the minimum jumps, I could use 1D Dynamic Programming where `dp[i]` stores the fewest jumps to reach `i`, updating all forward neighbors in `O(N^2)` time, or run an explicit BFS queue in `O(N)` space."*
  - **Spotting the Bottleneck:** *"DP updates the same downstream indices over and over, and an explicit BFS queue allocates extra memory even though every BFS level here is just a contiguous range on the array."*
  - **The Greedy Pivot:** *"Instead of a queue, I can track two pointers: `currEnd` for the boundary of my current jump layer, and `farthest` for the farthest reach of the next layer. As I scan up to `n - 2`, I update `farthest = max(farthest, i + nums[i])`. Whenever `i == currEnd`, I've finished exploring the current layer, so I increment `jumps` and set `currEnd = farthest`. That gives us optimal `O(N)` time and `O(1)` space."*

### 4. Approach & Complexity Deconstruction
- **4.1 Anchor Points & Approach Selection Criteria:**
  - **Approach 1 (Greedy Horizon BFS):** This is the gold standard for Jump Game II, delivering optimal `O(N)` single-pass time and `O(1)` auxiliary space.
  - **Approach 2 (1D Dynamic Programming):** This classic tabulation approach is helpful as a baseline to explain in an interview before pivoting to the greedy layer optimization, though it takes `O(N^2)` time and `O(N)` space.
- **4.2 Step-by-Step Natural Progression Flow:**
  - *Step 1:* Handle arrays of length `<= 1` by returning `0`, and initialize `jumps = 0`, `currEnd = 0`, and `farthest = 0`.
  - *Step 2:* Loop `i` from `0` to `n - 2` (stopping before the last index because no jump is needed once you arrive there).
  - *Step 3:* Update `farthest = max(farthest, i + nums[i])`. Whenever `i == currEnd`, increment `jumps`, set `currEnd = farthest`, and break early if `currEnd >= n - 1`.
  - *Step 4:* Return `jumps`.
- **4.3 Alternative Approaches Analysis:**
  - A 1D DP solution (`dp[i + step] = min(dp[i + step], dp[i] + 1)`) is straightforward to write, but it repeatedly relaxes the same indices. An explicit BFS queue achieves `O(N)` time, yet still wastes `O(N)` space that two pointers eliminate.
- **4.4 Multi-Dimensional Complexity & Trade-Off Matrix:**

| Approach | Time Complexity | Auxiliary Space | Redundant Checks |
| :--- | :--- | :--- | :--- |
| **Greedy Horizon BFS** | O(N) | O(1) | Zero (Each index visited once) |
| **1D Dynamic Programming** | O(N^2) | O(N) | Heavy (Updates same indices repeatedly) |
| **Explicit Queue BFS** | O(N) with visited set | O(N) queue | Minor queue overhead |

### 5. Production Implementations (C# & Python)

#### C# (.NET 8/9)

```csharp
// ============================================================================
// ARCHITECTURE ANCHOR: Jump Game II
// Primary: Greedy Layered Horizon BFS (O(N) Time, O(1) Space)
// Secondary: 1D Dynamic Programming Tabulation (O(N^2) Time, O(N) Space)
// Invariant: currEnd marks the edge of jump level k; when i reaches currEnd, jump must increment
// ============================================================================

public class Solution
{
    /// <summary>
    /// Computes minimum jumps using implicit BFS horizon expansion in linear O(N) time and O(1) space.
    /// </summary>
    public int Jump(int[] nums)
    {
        // Boundary Gate: 0 or 1 elements require 0 jumps
        if (nums == null || nums.Length <= 1)
        {
            return 0;
        }

        int jumps = 0;
        int currEnd = 0;
        int farthest = 0;

        // Loop runs strictly up to nums.Length - 2:
        // Arriving at the final index does not require spending another jump!
        for (int i = 0; i < nums.Length - 1; i++)
        {
            // Expand the reach of the upcoming jump generation
            farthest = Math.Max(farthest, i + nums[i]);

            // Generation Exhaustion Gate: Reached the boundary of the current jump horizon
            if (i == currEnd)
            {
                jumps++;
                currEnd = farthest;

                // Early Exit Gate: If the destination is already encompassed, terminate immediately
                if (currEnd >= nums.Length - 1)
                {
                    break;
                }
            }
        }

        return jumps;
    }
}

public class SolutionDp
{
    /// <summary>
    /// Computes minimum jumps using 1D Dynamic Programming tabulation.
    /// Quadratic time O(N^2); provided as an instructional alternative.
    /// </summary>
    public int Jump(int[] nums)
    {
        int n = nums.Length;
        int[] dp = new int[n];
        Array.Fill(dp, int.MaxValue);
        dp[0] = 0;

        for (int i = 0; i < n; i++)
        {
            if (dp[i] == int.MaxValue) continue;

            int maxJump = nums[i];
            for (int step = 1; step <= maxJump && i + step < n; step++)
            {
                dp[i + step] = Math.Min(dp[i + step], dp[i] + 1);
            }
        }

        return dp[n - 1];
    }
}
```

#### Python (3.11+)

```python
from typing import List


class Solution:
    def jump(self, nums: List[int]) -> int:
        """
        Computes minimum jumps to reach the last index using implicit BFS layers.
        Time: O(N) | Auxiliary Space: O(1)
        """
        if not nums or len(nums) <= 1:
            return 0

        jumps = 0
        curr_end = 0
        farthest = 0

        # Stop at len(nums) - 2 because arriving at the last index requires no further jump
        for i in range(len(nums) - 1):
            farthest = max(farthest, i + nums[i])

            # Finished scanning the current jump layer; commit the next jump
            if i == curr_end:
                jumps += 1
                curr_end = farthest

                # Early exit once the final index falls within the new horizon
                if curr_end >= len(nums) - 1:
                    break

        return jumps


class SolutionDp:
    def jump(self, nums: List[int]) -> int:
        """
        1D Dynamic Programming alternative for comparison.
        Time: O(N^2) | Auxiliary Space: O(N)
        """
        n = len(nums)
        dp = [float("inf")] * n
        dp[0] = 0

        for i in range(n):
            if dp[i] == float("inf"):
                continue
            for step in range(1, nums[i] + 1):
                if i + step >= n:
                    break
                dp[i + step] = min(dp[i + step], dp[i] + 1)

        return int(dp[-1])
```
