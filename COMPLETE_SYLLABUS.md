# 📘 DATA STRUCTURES & ALGORITHMS COMPLETE CURRICULUM
## Comprehensive Professional Syllabus & Master Roadmap

> 🧭 **Quick Phase Navigation:**  
> [Phase A: Foundations (W1–3)](#-phase-a-foundations--computational-thinking) • [Phase B: Core Patterns (W4–6)](#-phase-b-core-patterns--string-manipulation) • [Phase C: Trees, Graphs & DP (W7–11)](#-phase-c-trees-graphs--dynamic-programming) • [Phase D: Paradigms (W12–13)](#-phase-d-algorithm-paradigms) • [Phase E: Integration (W14–15)](#-phase-e-integration--extensions) • [Phase F: Deep Dives (W16–18)](#-phase-f-advanced-deep-dives-optional) • [Phase G: Mocks (W19)](#-phase-g-mock-interviews--final-review)

---

> 💡 **Instructor Guidance Note:**  
> *Not all sections or topics are mandatory. As a learner, you can adapt your pace freely. If you are preparing on an accelerated interview timeline or already feel confident with specific foundational concepts, feel free to skip or skim optional topics and prioritize high-yield patterns based on your personal interview goals.*

---

# 🎓 CURRICULUM OVERVIEW & DUAL LEARNING TRACKS

### Core Philosophy: Intuition & Patterns Over Memorization

Learning Data Structures & Algorithms should feel like building with Lego blocks, not reciting an encyclopedic catalog. Every concept in this syllabus is taught through the **3-Pillar Clear Educator Framework**:
1. **The Intuitive Hook:** Start with an everyday engineering problem. Why do linear arrays choke on large inserts? Why do we need heaps for streaming medians?
2. **The Visual Blueprint:** Build the visual trace before writing code. If you can draw the pointers moving on a napkin, the code writes itself.
3. **The Invariant:** Identify the single rule that the algorithm preserves at every iteration.

---

### Dual Learning Tracks

We provide two distinct paths through this syllabus to fit your background and timeline:

| Dimension | Track 1: Longitudinal Foundations (19 Weeks) | Track 2: Accelerated Interview Track (12 Weeks) |
| :--- | :--- | :--- |
| **Pace** | 8–12 hours / week (deep, comprehensive) | 15–20 hours / week (high velocity) |
| **Best For** | University students, career switchers, staff-level depth | Engineers with interviews scheduled in 2–3 months |
| **Coverage** | Full 19 Weeks (Architecture, Memory, CP deep dives) | High-yield 12 Weeks (Core Patterns, Trees, DP, Graphs, Mocks) |
| **Cognitive Sequencing** | Modular progression with foundational grounding | **Optimized Cognitive Flow:**<br/>1. Arrays, Two Pointers & Sliding Window (W1–4)<br/>2. Stacks, Queues & Linked Lists (W2, W5)<br/>3. Trees & Binary Search Trees (W7)<br/>4. **Backtracking & Decision Trees (W13)** *(Bridging step)*<br/>5. **Dynamic Programming I & II (W10–11)** *(Memoized Backtracking)*<br/>6. Graphs & Traversals (W8)<br/>7. **Union-Find before Kruskal's MST (W9)**<br/>8. Shortest Paths & Intervals (W9, W5, W12)<br/>9. Full Mock Simulation (W19) |

---

### 🗺️ Cognitive Sequencing & Pedagogical Bridge

Why teach **Backtracking & Decision Trees before Dynamic Programming**?

Dynamic Programming is simply **Backtracking with Memoization**:
1. In **Backtracking**, you explore an implicit combinatorial decision tree using recursive DFS.
2. In **Dynamic Programming**, you recognize that the exact same sub-trees are visited multiple times; you memoize state results to collapse exponential time `O(2^N)` down to polynomial time `O(N)`.
3. Mastering decision trees first gives learners an intuitive mental model for what a **state** is and why transitions work.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    classDef foundation fill:#e1f5fe,stroke:#0288d1,color:#01579b,stroke-width:2px
    classDef core fill:#e8f5e9,stroke:#388e3c,color:#1b5e20,stroke-width:2px
    classDef bridge fill:#fff3e0,stroke:#f57c00,color:#e65100,stroke-width:2px
    classDef dp fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c,stroke-width:2px
    classDef graphTopic fill:#ede7f6,stroke:#5e35b1,color:#311b92,stroke-width:2px
    classDef elective fill:#f5f5f5,stroke:#9e9e9e,color:#616161,stroke-width:1.5px,stroke-dasharray: 5 5

    subgraph Tier1["⭐ FAANG Core Curriculum (Weeks 1–14 & 19)"]
        F["1️⃣ Foundations &<br/>Memory<br/>(W1–3)<br/>RAM Model,<br/>Pointers,<br/>Arrays, Stacks,<br/>Queues"]:::foundation
        P["2️⃣ Core Patterns<br/>(W4–6)<br/>Two Pointers,<br/>Sliding<br/>Window, Monotonic<br/>Deque,<br/>Strings"]:::core
        T["3️⃣ Trees &<br/>Traversals<br/>(W7)<br/>Binary Trees,<br/>BSTs,<br/>Invariants,<br/>DFS/BFS"]:::core
        BT["4️⃣ Backtracking &<br/>Decision Trees<br/>(W13)<br/>Combinatorial<br/>Choices,<br/>Pruning, State<br/>Tree<br/>Exploration"]:::bridge
        DP["5️⃣ Dynamic<br/>Programming I<br/>& II (W10–11)<br/>Memoized Decision<br/>Trees,<br/>Tabulation,<br/>Rolling<br/>Variables"]:::dp
        G["6️⃣ Graphs &<br/>Greedy<br/>(W8–9, W12)<br/>DFS/BFS, DSU,<br/>Dijkstra,<br/>MST, Greedy<br/>Intervals"]:::graphTopic
        M["7️⃣ Bitmasks &<br/>Matrix<br/>Patterns (W14)<br/>State Compression,<br/>Grid<br/>Traversals"]:::core
        Mock["8️⃣ Full Mock<br/>Interviews<br/>& Review (W19)<br/>Timed Live<br/>Simulations,<br/>Architecture<br/>Defense"]:::foundation

        F --> P --> T --> BT
        BT -->|Intuitive Bridge: Memoize the Decision Tree| DP
        T --> G
        DP --> M
        G --> M
        M --> Mock
    end

    subgraph Tier2["🧪 Competitive Programming & Specialist Electives (Weeks 15–18)"]
        E["Weeks 15–18:<br/>Optional<br/>Advanced<br/>Extensions<br/>• Network Flow<br/>(Ford-Fulkerson,<br/>Dinic's)<br/>• Heavy Range<br/>Structures<br/>(Segment Trees,<br/>Treaps,<br/>Link-Cut Trees)<br/>• Suffix Automata & String Kernels<br/>• Fast Fourier<br/>Transform<br/>(FFT) & Math<br/>Geometry"]:::elective
    end

    Mock -.->|Optional Post-Mastery Elective| E
```

---

### 🧭 Pattern Recognition Cheat Sheet ("When to Reach for What")

Use this reference table to immediately decode interview problem descriptions:

| Problem Signal | Optimal Pattern | Core Mental Model |
| :--- | :--- | :--- |
| Sorted array; target pair sum or condition | **Two Pointers (Opposing)** | Converge inward; discard half the search space |
| Contiguous subarray with min/max length or sum | **Sliding Window** | Expand right to satisfy; shrink left to optimize |
| Next greater / smaller element in an array | **Monotonic Stack** | Maintain strict ascending or descending order |
| Overlapping intervals, meeting rooms, scheduling | **Interval Sorting / Greedy** | Sort by boundary (start or end); resolve collisions |
| Find cycle or midpoint in a linked list | **Fast & Slow Pointers** | Relative speed gap closes; cycle detection |
| Explore all combinations, subsets, permutations | **Backtracking** | Build candidate step-by-step; undo choice on return |
| Optimization (min/max/count) with overlapping states | **Dynamic Programming** | Remember past solutions so you never recompute |
| Shortest path on unweighted grid or graph | **Breadth-First Search (BFS)** | Level-by-level outward wave expansion |
| Shortest path on weighted non-negative graph | **Dijkstra's Algorithm** | Greedily expand shortest unvisited distance |
| Dynamic connectivity / cycle in undirected graph | **Union-Find (DSU)** | Disjoint sets with path compression and rank union |
| Running median or top K frequent elements | **Min/Max Heaps** | Maintain balance between upper and lower halves |

---

## Phase Structure & Duration

| Phase | Name | Weeks | Duration | Focus Area | Tier |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **A** | 🟦 Foundations & Computational Thinking | 1-3 | 40-45 hrs | Fundamentals, Memory, Complexity | ⭐ Must (FAANG Core) |
| **B** | 🟩 Core Patterns & String Manipulation | 4-6 | 40-45 hrs | Problem-Solving Patterns | ⭐ Must (FAANG Core) |
| **C** | 🟨 Trees & Graph Traversals | 7-9 | 40-45 hrs | Binary Trees, BSTs, Graph BFS/DFS, DSU, Shortest Paths | ⭐ Must (FAANG Core) |
| **D** | 🟧 Decision Trees & Dynamic Programming | 10-11, 13 | 40-45 hrs | Backtracking Decision Trees, Memoization, 1D/2D DP | ⭐ Must (FAANG Core) |
| **E** | 🟪 Greedy Paradigms & Bitmask Integration | 12, 14 | 25-30 hrs | Greedy Intervals, Bitwise Manipulation, Matrices | ⭐ Must (FAANG Core) |
| **F** | 🟫 Advanced Deep Dives (Specialist Elective) | 15-18 | 40-50 hrs | Network Flow, Segment Trees, Suffix Automata, Treaps | 🧪 Optional (Elective / CP) |
| **G** | 🔴 Mock Interviews & Final Review | 19 | 10-12 hrs | Live Interview Simulations & Communication Defense | ⭐ Must (FAANG Core) |
| **TOTAL** | Complete DSA Mastery | 19 weeks | 235-270 hrs | Professional Competency | High-Yield FAANG Readiness |

---

## 🎯 HIGH-ROI EXECUTION GUIDANCE (STUDENT MODE)

### Topic Priority Tags

Use these tags mentally while studying each day:
- `Must`: high-frequency FAANG/MAANG Tier-1 interview topics that should be mastered end-to-end (Phases A–E, Weeks 1–14 + Week 19).
- `Should`: important extensions that improve depth and variant handling.
- `Optional`: advanced competitive programming / specialist material (Phase F, Weeks 15–18).

Recommended mapping by phase:
- Phases A-E (Weeks 1-14): treat all core day topics as `Must`.
- Phase F (Weeks 15-18): treat as `Optional Elective` for FAANG General SWE roles; recommended for Trading Firms (Citadel, Jane Street) or Staff-level deep systems.
- Phase G (Week 19): treat as `Must` for timed interview simulation and verbal defense.

### Interview Execution Objectives (High ROI)

Prioritize explicit interview execution in these week ranges:
- Weeks 4-6: fast pattern identification, template choice, boundary-condition communication.
- Weeks 7-11: tree/graph/DP state narration, trade-off defense, complexity articulation.
- Week 19: full mock rounds with constraints clarification, solution narration, and follow-up handling.

### Required Per-Day Self-Check

For each day, verify:
- Topic and subtopic coverage completed.
- At least one verbal explanation of time and space complexity.
- At least one variant solved beyond the base pattern.

---

# 🟦 PHASE A: FOUNDATIONS & COMPUTATIONAL THINKING
## Weeks 1-3 | 40-45 hours | Building Mental Models

### Phase Goals & Outcomes
**Goals:** Establish foundational understanding of how algorithms execute, scale, and use resources.

**Learning Outcomes:**
- Understand memory hierarchy, pointers, and address spaces
- Classify algorithms by time/space complexity using formal notation
- Design and analyze recursive algorithms with confidence
- Master fundamental data structures (arrays, lists, stacks, queues, heaps)
- Implement and compare sorting algorithms and hash tables

---

## 📌 WEEK 1: COMPUTATIONAL FUNDAMENTALS, PEAK FINDING & ASYMPTOTICS

### Weekly Goal
Build rock-solid mental models of program execution, memory hierarchy, complexity frameworks, and recursion mechanics.

### Weekly Outcomes
- Understand RAM model assumptions and where they break
- Classify algorithms using Big-O, Big-Ω, Big-Θ notation
- Design recursive algorithms and analyze recursion trees
- Experience algorithmic thinking through peak finding

### Summary
This week establishes the theoretical foundation for all subsequent work. Students learn how programs actually execute on real machines, understand the mathematical tools for analyzing algorithms, and experience the power of algorithmic design through the canonical peak finding problem.

---

### 📅 DAY 1: RAM MODEL, VIRTUAL MEMORY & POINTERS | 90 min

> 💡 **One-Minute Intuition:** *Computers aren't magic; memory is just a giant numbered street of byte addresses. Knowing how hardware reads memory blocks (cache lines) explains why contiguous arrays run 10x faster than pointer-heavy node chains.*
> 🎯 **Governing Invariant:** *Contiguous sequential reads maximize hardware cache hits; jumping randomly across memory incurs high page and cache-miss penalties.*

**Topics:**
- **Memory Models**
  - RAM model: addressable cells with O(1) random access
  - Real systems: cache hierarchy (L1/L2/L3/DRAM/disk), virtual memory
  - Address space layout: code segment, data segment, heap, stack, kernel space
  - Process isolation and protection via virtual memory

- **Pointers & References**
  - Pointer as address stored in variable
  - Dereferencing: following pointers through memory
  - Address arithmetic and scaling (stride = element size)
  - Null pointers and dangling references

- **Memory Hierarchy & Locality**
  - Cache lines (~64 bytes) and prefetching
  - Temporal locality: repeated access fast
  - Spatial locality: nearby access efficient
  - False sharing on multi-core systems

- **Virtual Memory & TLB**
  - Virtual→physical address translation
  - Translation Lookaside Buffer (TLB) as cache
  - Page faults: expensive (100s-1000s cycles)
  - Impact on algorithm performance

- **Stack & Heap**
  - Stack frames: function parameters, local variables, return addresses
  - Stack overflow from deep recursion
  - Heap allocation, fragmentation, allocator overhead
  - Lifetime management (automatic vs manual)

---

### 📅 DAY 2: ASYMPTOTIC ANALYSIS - BIG-O, BIG-Ω, BIG-Θ | 90 min

> 💡 **One-Minute Intuition:** *Big-O isn't about counting processor clock cycles; it's about predicting how your algorithm's runtime scales as input size N explodes to millions.*
> 🎯 **Governing Invariant:** *Focus strictly on the highest-order growth term and drop constant multipliers as N approaches infinity.*

**Topics:**
- **Complexity Notation**
  - Big-O (upper bound): f(n) ≤ c·g(n) for large n
  - Big-Ω (lower bound): f(n) ≥ c·g(n) for large n
  - Big-Θ (tight bound): f(n) = both O(g(n)) and Ω(g(n))
  - Intuition and practical interpretation

- **Complexity Classes Hierarchy**
  - O(1): constant time (array access, hash lookup)
  - O(log n): logarithmic (binary search)
  - O(n): linear (array traversal)
  - O(n log n): linearithmic (merge sort, quick sort average)
  - O(n²): quadratic (bubble sort, nested loops)
  - O(n³): cubic (matrix multiplication naive)
  - O(2ⁿ): exponential (subsets, exhaustive search)
  - O(n!): factorial (permutations)

- **Comparing Functions at Scale**
  - Growth rates: 1 < log n < n < n log n < n² < n³ < 2ⁿ < n!
  - Crossover points: when complexity matters (n=10⁶, n=10⁹)
  - Constants matter on small inputs; asymptotic on large

- **Properties & Rules**
  - Constant factors ignored: O(2n) = O(n)
  - Transitivity: O(f)=O(g) and g=O(h) → f=O(h)
  - Sum rule: O(f) + O(g) = O(max(f,g))
  - Product rule: O(f) × O(g) = O(f·g)

- **Simple Recurrences**
  - T(n) = T(n/2) + O(1) → O(log n) (binary search)
  - T(n) = 2T(n/2) + O(n) → O(n log n) (merge sort)
  - T(n) = T(n-1) + O(1) → O(n) (linear scan)
  - Recurrence trees for visualization

- **Master Theorem (Intuitive)**
  - Pattern: T(n) = a·T(n/b) + O(n^d)
  - Result depends on comparing a vs b^d
  - Dominance of recursion tree work

- **Correctness & Proof Toolkit**
  - Loop invariants: prove iterative algorithms preserve the right state
  - Induction: prove recursive algorithms and recurrences formally
  - Exchange arguments: justify greedy choices when local decisions seem risky
  - Counterexamples: disprove wrong heuristics quickly before coding

---

### 📅 DAY 3: SPACE COMPLEXITY & MEMORY USAGE | 90 min

> 💡 **One-Minute Intuition:** *Memory isn't free. We analyze auxiliary memory—the temporary scratchpad space our code demands on the stack and heap, separate from the input itself.*
> 🎯 **Governing Invariant:** *In-place algorithms preserve O(1) auxiliary space by mutating existing memory rather than allocating fresh buffers.*

**Topics:**
- **Space Analysis**
  - Total space = input + output + auxiliary
  - Input space usually excluded (given, read-only)
  - Focus on auxiliary/working space
  - In-place algorithms: O(1) auxiliary space

- **Stack vs Heap Space**
  - Stack: automatic deallocation, size limited, fast access
  - Heap: manual management (or GC), larger, slower
  - Recursion depth limited by stack (typically ~10^4)
  - Stack overflow from deep or unbounded recursion

- **Space Patterns**
  - O(1): in-place rearrangement (swaps only)
  - O(log n): recursion depth (binary search)
  - O(n): new array/list allocation
  - O(n²): 2D grid, matrix storage

- **Overheads**
  - Pointer size: 8 bytes (64-bit systems)
  - Object headers: type information, GC marks
  - Allocator metadata: block size, free lists
  - Padding/alignment: performance optimization

- **Time-Space Tradeoffs**
  - Memoization: use space to save time (DP)
  - Precomputation: build table once, query fast
  - Caching: store expensive operation results
  - When is space worth trading for time?

- **Memory Hierarchy Impact**
  - Cache hits vs misses: 1-2 cycles vs 100+ cycles
  - Locality trumps asymptotic complexity at small scales
  - Prefetching and sequential access patterns
  - Algorithm choice influenced by memory reality

---

### 📅 DAY 4: RECURSION I - CALL STACK & PATTERNS | 90 min

> 💡 **One-Minute Intuition:** *Recursion is simply delegating a smaller slice of work to an identical function clone, trusting it to finish, and combining the results.*
> 🎯 **Governing Invariant:** *Every recursive call must strictly make progress toward a non-recursive base case to prevent stack overflow.*

**Topics:**
- **Call Stack Mechanics**
  - Activation records: parameters, locals, return address
  - Frame management: pushing on call, popping on return
  - Recursion depth: function call nesting level
  - Stack overflow: exceeding system stack limit

- **Recursive Structure**
  - Base case: termination condition (stopping point)
  - Recursive case: problem reduction (smaller subproblem)
  - Progress guarantee: must approach base case
  - Proof by induction connection

- **Simple Examples**
  - Factorial: n! = n × (n-1)!
  - Sum of array: sum[0..n] = arr[n] + sum[0..n-1]
  - Fibonacci: fib(n) = fib(n-1) + fib(n-2)
  - Power: x^n = x × x^(n-1)

- **Recursion Trees**
  - Tree structure: nodes represent function calls, edges are calls
  - Depth: height of tree (max recursion depth)
  - Breadth: branching factor (calls per call)
  - Total nodes: sum of all operations

- **Identifying Complexity from Trees**
  - Linear recursion: single chain, O(depth)
  - Binary recursion: two branches, O(2^depth)
  - Balanced recursion: split equally, O(depth × breadth^depth)
  - Exponential blowup: naive Fibonacci O(2^n)

- **Common Failure Modes**
  - Missing base case → infinite recursion
  - Wrong reduction → no progress toward base
  - Stack overflow → too deep recursion
  - Off-by-one errors in base case

---

### 📅 DAY 5: RECURSION II - ADVANCED PATTERNS & MEMOIZATION | 120 min

> 💡 **One-Minute Intuition:** *When a recursive function solves the exact same subproblem hundreds of times, storing the answer in a lookup table (memoization) turns exponential O(2^N) disaster into lightning-fast linear O(N).*
> 🎯 **Governing Invariant:** *Subproblems with identical parameter states must always yield identical deterministic results.*

**Topics:**
- **Recursion Patterns**
  - Linear recursion: f(n-1) only (one call per level)
  - Tree recursion: f(n-1) + f(n-2) (multiple calls per level)
  - Divide-and-conquer: f(n/2) splits (balanced reduction)
  - Mutual recursion: A calls B calls A

- **Tail Recursion**
  - Tail call: recursive call is last operation
  - Compiler optimization: TCO converts to loop
  - Performance: avoids extra stack frames
  - Examples and when it applies

- **Overlapping Subproblems**
  - Same subproblem computed repeatedly
  - Naive Fibonacci: fib(5) calls fib(3) twice
  - Visualization: overlapping portions in recursion tree
  - Signal for optimization via memoization

- **Memoization (Top-Down DP)**
  - Cache/memo table: stores computed results
  - Lookup before computing: return immediately if cached
  - Store after computing: save for future lookups
  - Converts exponential to polynomial time

- **Memoization Example**
  - Fibonacci without: fib(40) takes seconds (2^40 ≈ 10^12)
  - Fibonacci with memo: fib(40) instant (40 unique calls)
  - Space: O(n) for memo table
  - Time: O(n) instead of O(2^n)

- **Recursion Depth Limits**
  - Default stack limit: ~1-10 MB (system dependent)
  - Typical max depth: 1000-10000
  - Exceeding causes stack overflow (crash)
  - Solutions: iterative approach or explicit stack

- **Converting to Iteration**
  - Use explicit stack instead of call stack
  - Maintain state variables
  - Loop until stack empty
  - Reduces recursion depth risk

---

### 📅 DAY 6 (OPTIONAL): PEAK FINDING & ALGORITHMIC THINKING | 120 min

> 💡 **One-Minute Intuition:** *You don't need to look at every element to find a peak. If your neighbor is taller than you, walk uphill—a peak is guaranteed to exist in that direction.*
> 🎯 **Governing Invariant:** *Bisection into the strictly uphill neighbor guarantees that at least one local maximum resides in the chosen half.*

**Topics:**
- **1D Peak Finding**
  - Definition: element ≥ both neighbors (or ≥ one if at edge)
  - Naive solution: linear scan O(n)
  - Better insight: can we do faster?

- **1D Divide & Conquer Solution**
  - Examine middle element and its neighbor
  - Compare with neighbor: if smaller, peak on that side
  - If larger, could be peak or peak to the other side
  - Recurse on promising side: O(log n) or O(n) depending on careful analysis

- **2D Peaks**
  - Definition: element ≥ all 4 neighbors
  - Strategy 1: find column maximum, check left/right, recurse
  - Column-max greedy: O(n) to find, compare neighbors O(1)
  - Recurrence: T(n,m) = T(n, m/2) + O(n) → O(n log m)
  - Trade-off with O(m log n) row-based approach

- **Algorithmic Meta-Lessons**
  - Exploiting structure leads to faster algorithms
  - Brute force (O(n)) → smarter structure (O(log n))
  - Information-theoretic lower bounds
  - Algorithm design iterative process

- **Proof Techniques**
  - Correctness by exhaustion: covers all cases
  - Recursion proof: solved subproblem implies solved original
  - Exchange argument: why greedy choice valid

---

## 📌 WEEK 2: LINEAR DATA STRUCTURES & BINARY SEARCH

### Weekly Goal
Master arrays, linked lists, stacks, queues, and binary search. Understand memory layouts, performance tradeoffs, and when to use each structure.

### Weekly Outcomes
- Understand array indexing and cache locality implications
- Build dynamic arrays with amortized O(1) insertion
- Implement linked structures and analyze pointer operations
- Master binary search and extend beyond sorted arrays
- Understand LIFO/FIFO semantics and real-world applications

### Summary
This week covers fundamental data structures and the most important search algorithm. Students learn how memory layout affects performance, build data structures from scratch, and master binary search as both algorithm and pattern for optimization problems.

---

### 📅 DAY 1: ARRAYS & MEMORY LAYOUT | 90 min

> 💡 **One-Minute Intuition:** *An array is a continuous slab of memory. Finding arr[i] is instantaneous pointer arithmetic: base_address + i * element_size.*
> 🎯 **Governing Invariant:** *Element positions map deterministically to memory offsets, delivering true O(1) random access.*

**Topics:**
- **Static Arrays**
  - Contiguous memory: elements stored sequentially
  - Index to address: address = base + i × stride (stride = element size)
  - Constant-time access: O(1) lookup
  - Fixed size: cannot resize without allocation

- **Memory Layout & Performance**
  - Row-major (C/C++): [i][j] = base + i×cols + j
  - Column-major (Fortran): [i][j] = base + j×rows + i
  - Cache line alignment: typically 64 bytes
  - Prefetching: sequential access detected and optimized

- **Cache Implications**
  - Sequential access: highly cache-friendly
  - Random access: defeats prefetching, poor cache
  - SIMD vectorization: works with tight loops on arrays
  - False sharing: multiple threads on same cache line

- **Pros of Arrays**
  - Excellent cache locality
  - O(1) random access
  - SIMD-friendly
  - Minimal memory overhead

- **Cons of Arrays**
  - Fixed size; resizing expensive
  - Insert/delete in middle: O(n) shifts
  - Waste space if under-utilized

- **Multi-Dimensional Arrays**
  - Conceptually 2D/3D; physically linear in memory
  - Memory layout choice affects iteration performance
  - Row-major more cache-friendly for row iterations
  - Nesting implications

---

### 📅 DAY 2: DYNAMIC ARRAYS & AMORTIZED GROWTH | 90 min

> 💡 **One-Minute Intuition:** *When an array fills up, double its capacity and copy everything over. Paying an occasional expensive resize makes almost every append operation a cheap O(1).*
> 🎯 **Governing Invariant:** *Doubling capacity ensures each element pays for its own future reallocation credit, guaranteeing amortized O(1) appends.*

**Topics:**
- **Dynamic Array Model**
  - Logical size: actual elements
  - Capacity: allocated space
  - Growth strategy: when full, allocate more

- **Doubling Strategy**
  - When size == capacity, allocate 2× capacity
  - Copy existing elements to new location
  - Allow 2n operations before next resize
  - Amortized O(1) append

- **Amortized Analysis**
  - Amortized cost = total cost / operations
  - Total cost: n operations + 1+2+4+...+n copies = 2n
  - Average: 2n/n = O(1) per operation
  - Occasional expensive operation, many cheap ones

- **Reallocation Effects**
  - Pointer invalidation: all pointers to old array become invalid (critical bug source)
  - Temporary memory spike: may need 2× memory during copy
  - Performance spikes: allocation/copy can stall program

- **Resizing Dynamics**
  - Each resize copies all elements: O(n) operation
  - But happens infrequently: log n resizes total
  - Doubling vs linear growth (e.g., 1.5×): different constants
  - Load factor: elements / capacity

- **Shrinking**
  - Rarely shrink to avoid thrashing (resize up, down, up, ...)
  - Reserve: pre-allocate capacity for known growth
  - Shrink-to-fit: explicitly compact (trade space for time)

- **Real-World Implications**
  - Vector capacity increases: not always predictable
  - GC pressure from allocation
  - Virtual memory effects: allocation size crosses page boundaries
  - Performance profiling shows latency spikes

---

### 📅 DAY 3: LINKED LISTS | 90 min

> 💡 **One-Minute Intuition:** *Unlike arrays, linked lists scatter nodes across memory, connected by pointers. They shine at cheap insertions and deletions once a pointer is in hand, but sacrifice instant random indexing.*
> 🎯 **Governing Invariant:** *Every pointer reassignment must secure the reference to the downstream list before severing the upstream link.*

**Topics:**
- **Singly Linked Lists**
  - Node: value + next pointer
  - Head pointer: entry point
  - Traversal: follow pointers from head to tail
  - Null terminator: end of list

- **Doubly Linked Lists**
  - Node: value + next + prev pointers
  - Bidirectional traversal
  - Delete easier: have previous pointer already

- **Operations & Complexity**
  - Insert/delete at head: O(1) (have pointer)
  - Insert/delete at tail: O(1) with tail pointer, O(n) without
  - Insert/delete at arbitrary: O(n) to find position
  - Search: O(n) linear scan
  - Access by index: O(n) traversal

- **Pros**
  - O(1) insert/delete once positioned
  - Dynamic size; no capacity issues
  - Flexible structure; can interleave with other data

- **Cons**
  - No O(1) random access (must traverse)
  - Poor cache locality: pointers scattered in memory
  - Extra memory per node: pointers + padding
  - GC overhead: tracking live nodes

- **Cache Reality Check**
  - Array of n integers: likely in L3 cache
  - Linked list of n nodes: scattered across memory
  - Linked list traversal: cache miss nearly every access (~3000 cycles each)
  - Array traversal: one miss per 8 elements (~240 cycles total)
  - Asymptotics misleading: O(n) array faster than O(1) linked list in practice

- **Specific Use Cases**
  - LRU cache: doubly-linked for efficient eviction
  - Polynomial representation: easy insertion at arbitrary position
  - Graph adjacency (in some implementations)
  - When truly need O(1) insert/delete (and not arrays with reserve)

- **Variants**
  - Circular linked list: tail→head, useful for queues
  - Sentinel nodes: dummy nodes simplify edge cases
  - Intrusive lists: embedding node structure in data
  - Skip lists: probabilistic structure with O(log n) operations

---

### 📅 DAY 4: STACKS, QUEUES & DEQUES | 90 min

> 💡 **One-Minute Intuition:** *A stack is a stack of plates (Last In, First Out); a queue is a line at the grocery checkout (First In, First Out); a deque allows adding and removing at both ends.*
> 🎯 **Governing Invariant:** *Access is strictly restricted to designated boundaries, guaranteeing O(1) insertions and removals without shifting elements.*

**Topics:**
- **Stacks (LIFO)**
  - Push: add to top
  - Pop: remove from top
  - Connection to call stack (real implementation of recursion)
  - Stack frames: function parameters, locals, return address

- **Stack Use Cases**
  - Recursion: call stack tracks execution
  - Expression evaluation: operator precedence, postfix conversion
  - Backtracking: push state, pop to undo
  - DFS: explicit stack instead of recursion
  - Browser back button: history stack

- **Queues (FIFO)**
  - Enqueue: add to back
  - Dequeue: remove from front
  - Real queue semantics: fairness, scheduling

- **Queue Use Cases**
  - BFS: frontier of nodes to explore
  - Job scheduling: FIFO fairness
  - Producer-consumer: buffer between systems
  - Breadth-first algorithms

- **Deques (Double-Ended Queue)**
  - Add/remove from both ends
  - Generalization of stack and queue
  - Bidirectional traversal possible

- **Deque Use Cases**
  - Sliding window maximum/minimum: monotonic deque
  - LRU cache with time tracking
  - Undo/redo: forward and backward history
  - Rotation: element moves to end after processing

- **Implementations**
  - Array-based stack: O(1) push/pop, amortized with growth
  - Array-based queue: circular buffer to avoid shifts
  - List-based: O(1) all operations but cache unfriendly
  - Circular buffer: pointer wraps at end (mod for wraparound)

- **Monotonic Deque Pattern**
  - Maintain deque in increasing/decreasing order
  - Remove elements from front violating monotonicity
  - Each element processed once: O(n) total
  - Application: sliding window max/min

- **Performance**
  - Stack/queue operations: O(1) all cases
  - Monotonic deque: O(1) amortized per element
  - Space: O(n) for stored elements

---

### 📅 DAY 5: BINARY SEARCH & INVARIANTS | 120 min

> 💡 **One-Minute Intuition:** *In a sorted space, comparing against the midpoint lets you discard half the remaining candidates in a single check.*
> 🎯 **Governing Invariant:** *The target value (or optimal boundary) is strictly guaranteed to lie within the active range [low, high] at each step.*

**Topics:**
- **Binary Search Precondition**
  - Sorted array: ascending or descending
  - Invariant: target in [low, high] throughout
  - Proof by induction: each step narrows range correctly

- **Implementation**
  - mid = low + (high - low) / 2 (prevents overflow)
  - Compare arr[mid] to target
  - If equal: found, return mid
  - If arr[mid] < target: recurse right half
  - If arr[mid] > target: recurse left half
  - Terminates when low > high: not found

- **Termination & Correctness**
  - Loop invariant: if target exists, it's in [low, high]
  - Each iteration: range halves
  - Terminates: low eventually > high
  - Correctness: by loop invariant, either found or not exists

- **Binary Search Variants**
  - First occurrence: find leftmost index where arr[i] == target
  - Last occurrence: find rightmost index where arr[i] == target
  - Lower bound: first element ≥ target
  - Upper bound: first element > target
  - Each requires subtle condition changes

- **Off-by-One Error Prevention**
  - Mid calculation: mid = low + (high - low) / 2 safe
  - Termination: when low > high, search complete
  - Boundary conditions: care with first/last element

- **Binary Search on Answer Space**
  - Reframe problem: "Find X such that condition(X)"
  - Condition is monotone: false up to threshold, true after
  - Example: "Minimize capacity to complete all jobs in K hours?"
    - Too small capacity: impossible
    - Large capacity: feasible
    - Find minimum feasible capacity

- **Feasibility Checks**
  - Must be deterministic: yes/no answer
  - Must be efficient: faster than linear search
  - Example: check if N jobs fit in capacity C (greedy packing)

- **Binary Search Optimization Examples**
  - Capacity planning: find min capacity such that feasible
  - Distance placement: find max min-distance between N points
  - Time allocation: find min time to complete all tasks
  - Load balancing: minimize maximum load

- **Floating-Point Binary Search**
  - For real-valued targets (e.g., square root)
  - Epsilon tolerance for convergence
  - Fixed iterations (typically 20-30 for 10^-6 precision)
  - Compare with precision requirement

- **Systems Perspective**
  - Binary search in STL: std::binary_search, lower_bound, upper_bound
  - Using BS to auto-tune parameters
  - Online vs offline versions
  - Adaptive binary search (knows array partially)

---

### 📅 DAY 6: STRINGS & NUMBERS - REPRESENTATION & CONVERSIONS | 120 min

> 💡 **One-Minute Intuition:** *Characters are integers under the hood (ASCII/UTF-8). String mutations create new memory allocations in most modern languages unless using specialized builders.*
> 🎯 **Governing Invariant:** *Character arithmetic (c - 'a') maps alphabets directly to zero-indexed frequency arrays in O(1) space.*

**Topics:**
- **Why representations matter (engineering motivation)**
  - Real failures and costs: overflow bugs, encoding corruption, performance traps (concat-in-loop)
  - Bridge concept: how low-level representation affects correctness + speed in later weeks (sorting/string algorithms)

- **Strings: representation, encoding, immutability**
  - String as a character sequence; common implementations store metadata (length/hash) + character buffer
  - Encoding basics: ASCII vs Unicode; UTF-8 (1–4 bytes) vs UTF-16 (commonly used by C#/Java) and implications
  - Immutability: why it exists (thread-safety, hashing/interning), and what it costs (allocations/copies)

- **String operations: cost model + performance traps**
  - Indexing is O(1) address math; comparison is O(n) (often early-exit)
  - Concatenation allocates and copies; repeated `+=` in loops leads to O(n²) behavior
  - Fix: use `StringBuilder`/buffering patterns for efficient building (amortized behavior)

- **Numbers: bases, integer storage, overflow**
  - Base systems: binary and hexadecimal; conversion patterns via repeated division/remainders
  - Signed integers via two’s complement (bit-level negation + add 1) and range intuition
  - Overflow/underflow: fixed bit-width wraparound behavior; practical need for bounds checks

- **String ↔ number conversions (core algorithms)**
  - `atoi`: trim whitespace, sign handling, digit accumulation (`res = res*10 + digit`), stop on non-digit, overflow detection strategy
  - `itoa`: handle 0 and sign, extract digits with `% 10` and `/ 10`, reverse/build output
  - Base conversions: generalize digit extraction and digit-to-char mapping (0–9, A–F for hex)

- **Floating point (awareness-level)**
  - IEEE-754 idea: sign/exponent/mantissa; precision limits imply `0.1 + 0.2 != 0.3` in binary floating point
  - Use epsilon-based comparisons when equality is unsafe

---

## 📌 WEEK 3: SORTING, HEAPS & HASHING

### Weekly Goal
Understand sorting algorithm trade-offs, heap structures, and hash table implementations. Master core primitives used throughout DSA.

### Weekly Outcomes
- Know when each sort is appropriate (O(n²) vs O(n log n))
- Build and operate heaps
- Implement hash tables with collision resolution
- Understand rolling hash for string pattern matching
- Analyze real-world performance vs asymptotic complexity

### Summary
This week covers three fundamental primitives used across countless algorithms. Students learn sorting algorithms from theory to practice, understand heap structure and operations, and master hash tables both for explicit use and as internal tools.

---

### 📅 DAY 1: ELEMENTARY SORTS - BUBBLE, SELECTION, INSERTION | 90 min

> 💡 **One-Minute Intuition:** *Elementary sorts show fundamental boundary maintenance: growing a sorted partition one element at a time.*
> 🎯 **Governing Invariant:** *After iteration k, the boundary prefix (or suffix) of size k is guaranteed to be in its final sorted order.*

**Topics:**
- **Bubble Sort**
  - Adjacent swaps: compare neighbors, swap if out of order
  - Larger elements "bubble" up each pass
  - Best case: O(n) if already sorted (with early termination)
  - Worst case: O(n²)
  - Stable: equal elements maintain order

- **Selection Sort**
  - Partition array: sorted (left) | unsorted (right)
  - Find minimum in unsorted, swap to sorted partition
  - Exactly n-1 swaps total
  - O(n²) always (no best case improvement)
  - Not stable: swapping breaks relative order

- **Insertion Sort**
  - Grow sorted prefix by inserting next element
  - Shift elements to make space
  - Insert element at correct position
  - Best case: O(n) if sorted
  - Worst case: O(n²) if reverse sorted
  - Stable and in-place
  - Small constant factors

- **Comparison**
  - Bubble sort: worst of the three, avoid
  - Selection sort: minimal swaps, not adaptive
  - Insertion sort: adaptive, small constants, stable
  - All have O(n²) worst case

- **Adaptive Behavior**
  - "Nearly sorted" input: few elements out of place
  - Insertion sort: O(n) + O(inversions) effectively
  - Bubble/selection: still O(n²) always

- **When Elementary Sorts Win**
  - Small arrays: n < 50, constants dominate
  - Nearly sorted: insertion sort O(n)
  - Hybrid: use insertion on small subarrays in quicksort
  - Hardware limitations: predictable, cache-friendly

- **Stability & In-Place**
  - Stability: equal elements maintain relative order (matters for multi-key sort)
  - In-place: O(1) extra space (or O(log n) with recursion)
  - Trade-offs: stability sometimes requires extra space

---

### 📅 DAY 2: MERGE SORT & QUICKSORT | 120 min

> 💡 **One-Minute Intuition:** *Divide and conquer. Merge sort splits in half and stitches sorted arrays back together; Quicksort picks a pivot and partitions elements around it.*
> 🎯 **Governing Invariant:** *Merge sort guarantees O(N log N) worst-case time by balanced splitting; Quicksort places the pivot at its exact final sorted index in linear time.*

**Topics:**
- **Merge Sort**
  - Divide array in half recursively
  - Recursively sort both halves
  - Merge two sorted halves in O(n) time
  - Recurrence: T(n) = 2T(n/2) + O(n) → O(n log n)

- **Merge Operation**
  - Two pointers on sorted arrays
  - Compare elements, take smaller, advance pointer
  - Merge time: O(m+n) where m, n are half sizes
  - Preserves stability: equal elements from left processed first

- **Merge Sort Characteristics**
  - Guaranteed O(n log n) worst-case (predictable for real-time)
  - Stable: maintains relative order of equal elements
  - Requires O(n) extra space for merge buffers
  - Not in-place; external sorts (disk-based) use merge
  - Top-down (recursive) or bottom-up (iterative) implementation

- **Quicksort**
  - Partition around pivot: smaller left, larger right
  - Recursively sort halves
  - In-place with careful partition
  - Expected O(n log n); worst-case O(n²)

- **Partitioning**
  - Move pivot to correct position (partition position)
  - Rearrange so smaller on left, larger on right
  - Multiple strategies:
    - Hoare partition: two pointers from ends
    - Lomuto partition: one pointer, simpler
  - All O(n) but different constant factors

- **Pivot Selection**
  - Poor pivot choice: leads to O(n²) (sorted input with first element pivot)
  - Randomized pivot: expected O(n log n)
  - Median-of-three: first, middle, last element
  - Better pivot: reduces worst case likelihood

- **Quicksort Characteristics**
  - Not stable: partition breaks relative order
  - In-place: O(log n) extra space for recursion
  - Fast in practice: better cache, fewer data movements
  - Worst-case O(n²) but rare with good pivot strategy

- **3-Way Partition**
  - Handles duplicates efficiently
  - Partition into: < pivot, = pivot, > pivot
  - Don't recurse on middle section
  - Improves performance on many duplicate elements

- **Hybrid Algorithms**
  - Introsort: quicksort → switches to heapsort if depth too deep
  - Prevents worst-case O(n²)
  - Used in C++ std::sort
  - TimSort (Python and Java object arrays): stable merge/insertion hybrid optimized for natural runs

- **Memory Effects**
  - Merge sort: sequential access, good prefetching, predictable
  - Quicksort: more random access, but in-place
  - Cache efficiency: quicksort often faster despite asymptotics
  - Modern CPUs: quicksort frequently beats merge sort

- **Practical Considerations**
  - Quicksort: faster average case, standard choice
  - Merge sort: stable, guaranteed O(n log n)
  - Introsort: best of both (C++ standard)
  - Timsort: optimized for real data patterns

---

### 📅 DAY 3: HEAPS, HEAPIFY & HEAP SORT | 90 min

> 💡 **One-Minute Intuition:** *A heap is a complete binary tree packed into an array where every parent dominates its children. It gives you instant O(1) access to the minimum or maximum element.*
> 🎯 **Governing Invariant:** *Heap-order property: for any node i, val(parent(i)) <= val(i) (min-heap), maintained via logarithmic bubbling.*

**Topics:**
- **Binary Heap Structure**
  - Complete binary tree in array
  - Parent of index i: (i-1)/2
  - Left child: 2i+1; right child: 2i+2
  - Min-heap: parent ≤ children
  - Max-heap: parent ≥ children

- **Heap Operations**
  - Insert: add to end, bubble up (sift-up)
    - Compare with parent, swap if violates heap property, recurse up
    - Time: O(log n)
  - Extract-min/max: remove root, move last to root, bubble down (sift-down)
    - Compare with children, swap with smaller/larger, recurse down
    - Time: O(log n)
  - Find-min/max: root element, O(1)

- **Heapify (Build Heap)**
  - Bottom-up approach: start from last non-leaf
  - For each node: sift down if needed
  - Process all internal nodes: O(n) total time
  - Surprising result: O(n) not n×O(log n)
  - Why: most nodes near leaves (sift-down trivial)

- **Heap Sort**
  - Build heap: O(n)
  - Extract-min repeatedly n times: n×O(log n) = O(n log n)
  - In-place variant: swap root with last, contract array, sift-down
  - Total: O(n log n) worst-case
  - Not stable: extraction order differs from insertion order

- **Priority Queue**
  - Heap-based implementation
  - Operations: insert (enqueue), extract-min/max (dequeue), peek
  - All O(log n) except peek O(1)
  - Applications: Dijkstra, event simulation, task scheduling

- **Min-Heap vs Max-Heap**
  - Min-heap: smallest at root (priority = smallest)
  - Max-heap: largest at root (priority = largest)
  - Convert: negate values or use different comparator
  - Both useful depending on problem

- **Decrease-Key & Delete**
  - Decrease-key: sift element up
  - Delete: decrease to -∞, extract-min
  - Fibonacci heaps: O(1) amortized decrease-key (complex)

- **Practical Variants**
  - D-ary heaps: each node has d children
  - Better cache locality than binary
  - Used in some systems (d=4)
  - Leftist heaps: mergeable heaps
  - Skew heaps: amortized version of leftist

---

### 📅 DAY 4: HASH TABLES I - SEPARATE CHAINING | 90 min

> 💡 **One-Minute Intuition:** *A hash function maps arbitrary keys into bucket indices. When keys collide, store them in a bucket chain.*
> 🎯 **Governing Invariant:** *Equal keys produce identical hash codes; bucket lookup preserves average O(1) access under uniform hashing.*

**Topics:**
- **Hash Function Basics**
  - Map key → bucket index [0, m-1]
  - Desiderata: uniformity, fast computation, deterministic
  - Integer hash: h(key) = key % m
  - String hash: (a₀×b⁰ + a₁×b¹ + ...) % m

- **Hash Function Quality**
  - Uniformity: collisions minimized, even distribution
  - Fast: O(1) computation
  - Deterministic: same input always same output
  - Avalanche effect: small input change → big hash change

- **Separate Chaining**
  - Buckets as linked lists (or vectors)
  - Collision: multiple keys hash to same bucket
  - Search: hash key, scan chain for key
  - Expected O(1) operations given good hash and load factor

- **Hash Table Operations**
  - Insert: hash key, append to chain
    - Expected O(1) if hash uniform and load factor reasonable
  - Delete: hash key, remove from chain
    - Expected O(1)
  - Search/lookup: hash key, scan chain
    - Expected O(1), worst-case O(n)

- **Load Factor & Resizing**
  - Load factor: α = n/m (elements / buckets)
  - As α increases, chains get longer
  - Typical: keep α < 1 (less than one element per bucket on average)
  - Too small: waste space
  - Too large: long chains, slow operations

- **Dynamic Resizing**
  - When α exceeds threshold (e.g., α > 2), resize
  - Double number of buckets typically
  - Rehash all elements (may go to different bucket)
  - Amortized O(1) insertion with doubling strategy

- **Collision Frequency**
  - Birthday paradox: collisions occur faster than intuition
  - With m buckets and n elements, expect Θ(n²/m) collisions
  - At α=1: expect ~1 collision pair
  - Managing collisions critical for performance

- **Chaining Trade-offs**
  - Simple implementation
  - Expected O(1) operations
  - Worst-case O(n) if all hash to one bucket (unlikely)
  - Space: n + m (elements + buckets)

- **Real-World Implementations**
  - Python dict: compact hash table with open addressing and probing
  - C++ unordered_map: average O(1) hash table; exact collision strategy is implementation-dependent
  - Java HashMap: bucketed hash table with chaining and tree bins in heavy-collision cases

---

### 📅 DAY 5: HASH TABLES II - OPEN ADDRESSING & ROLLING HASH | 120 min

> 💡 **One-Minute Intuition:** *If a bucket is occupied, probe the next slot. Rolling hash allows updating a substring hash in O(1) by subtracting the departing character and adding the arriving character.*
> 🎯 **Governing Invariant:** *Probe sequences must deterministically revisit valid occupied elements until an empty sentinel slot is encountered.*

**Topics:**
- **Open Addressing Overview**
  - No separate chains; all elements in single table
  - Collision: probe for empty slot
  - Probe sequence: h(key), h(key)+1, h(key)+2, ...
  - Find empty slot; insert there

- **Linear Probing**
  - h_i(key) = (h(key) + i) mod m
  - Simple but suffers primary clustering
  - Cluster: contiguous occupied slots attract more collisions
  - Long probes increase search time

- **Quadratic Probing**
  - h_i(key) = (h(key) + i²) mod m
  - Reduces clustering
  - May not probe all slots if m not prime
  - Secondary clustering still possible

- **Double Hashing**
  - h_i(key) = (h₁(key) + i×h₂(key)) mod m
  - Two independent hash functions
  - Probes entire table (if h₂ coprime to m)
  - Reduces clustering significantly
  - Better distribution than linear/quadratic

- **Load Factor Constraints**
  - Open addressing: typically keep α < 0.5 (half-full)
  - As α → 1, expected probes → ∞
  - Higher space usage than chaining
  - Better cache locality than chaining

- **Deletion in Open Addressing**
  - Can't just remove (breaks probe chains)
  - Tombstones: mark deleted slots
  - Tombstones accumulate: need rehashing periodically
  - Search skips tombstones; insert reuses them

- **Hash Security**
  - Hash flooding: adversary chooses keys hashing same
  - DoS attack: degrades to O(n) operations
  - Mitigation: randomized hash seed per table
  - SipHash: cryptographic hash (Python 3.3+, Ruby)

- **Universal Hashing**
  - Family of hash functions with property:
    - For any two distinct keys, P[h(k₁) = h(k₂)] ≤ 1/m
  - Randomized seed: prevents adversarial collisions
  - Guarantees good performance against adversarial input

- **Rolling Hash / Polynomial Hash**
  - Hash string s = (s[0]×b^(n-1) + s[1]×b^(n-2) + ... + s[n-1]) mod p
  - Sliding window: hash of substring [i, i+k)
  - Update: remove s[i]×b^(n-1), multiply by b, add s[i+k]
  - All in O(1) time per slide

- **Rolling Hash Implementation**
  - Modular arithmetic: mod large prime to prevent overflow
  - Precompute powers of b mod p
  - Handle collision: verify full strings match
  - Choose b (typically 256 or 31) and p (typically large prime)

- **Rabin-Karp Algorithm**
  - String matching using rolling hash
  - Hash pattern P and each substring of text T
  - If hashes match: verify (check for collision)
  - Time: O(n+m) expected; O(nm) worst-case (but rare)
  - Applications: substring search, plagiarism detection, DNA sequences

- **Rabin-Karp Multi-Pattern**
  - Hash multiple patterns simultaneously
  - Search for any pattern match
  - O(n + m + k×log k) where k = number of patterns
  - Better than KMP for multiple patterns

---

# 🟩 PHASE B: CORE PATTERNS & STRING MANIPULATION
## Weeks 4-6 | 40-45 hours | Problem-Solving Patterns

### Phase Goals & Outcomes
**Goals:** Master high-frequency problem-solving patterns that apply to hundreds of interview questions.

**Learning Outcomes:**
- Apply two-pointer techniques to array and list problems
- Master sliding window for substring and subarray problems
- Recognize and solve via hash maps and monotonic stacks
- Handle string problems: palindromes, substrings, brackets
- Choose patterns systematically based on problem structure

---

## 📌 WEEK 4: CORE PROBLEM-SOLVING PATTERNS I

### Weekly Goal
Master array/sequence patterns: two pointers, sliding windows, divide & conquer, binary search as pattern.

### Weekly Outcomes
- Understand two-pointer mechanics and when to use same vs opposite direction
- Apply sliding window to fixed and variable-size problems
- Use divide & conquer systematically
- Extend binary search to optimization problems

### Summary
This week teaches the most fundamental patterns in array and sequence problems. Students learn how to manipulate pointers and windows, decompose problems via divide & conquer, and frame optimization as binary search. These patterns apply to hundreds of problems.

---

### 📅 DAY 1: TWO-POINTER PATTERNS | 90 min

> 💡 **One-Minute Intuition:** *Instead of a nested loop testing every pair, two pointers walk toward each other or slide in tandem, pruning hopeless candidates with each step.*
> 🎯 **Governing Invariant:** *Moving a pointer never discards a candidate that could form a valid optimal pair.*

**Topics:**
- **Same-Direction Pointers**
  - Both start at beginning, move in same direction
  - Example: removing duplicates in-place
    - Slow pointer: write position for unique elements
    - Fast pointer: scan for new values
    - Invariant: [0, slow) = unique elements
  - Example: merging two sorted arrays
    - Merge result while pointers advance
  - Time: O(n), Space: O(1)

- **Opposite-Direction Pointers (Convergent)**
  - One at start, one at end, converge toward middle
  - Example: container with most water
    - Two lines at indices i and j
    - Area = (j-i) × min(h[i], h[j])
    - Greedy: move inward from shorter line
    - Why: moving from longer never improves (width decreases, height doesn't improve)
  - Example: two-sum in sorted array
    - Sum too small: advance left pointer
    - Sum too large: retreat right pointer
  - Time: O(n), Space: O(1)

- **Divergent Approach (Start Middle, Expand)**
  - Start at center, expand outward
  - Example: palindrome expansion
    - Center at each position
    - Expand while characters match
    - Odd-length and even-length centers
  - Example: trapping rain water (advanced)
    - Combine with other techniques

- **Invariants & Correctness**
  - Maintain clear invariant as pointers move
  - Example: "elements before slow are sorted and final"
  - Example: "answer is within current pointers or won't appear"
  - Invariant proves correctness

- **Pattern Recognition**
  - In-place modification: signal for two-pointers
  - No extra space required: typical application
  - Partitioning problems: two-pointers natural
  - Array manipulation: two-pointers often best

---

### 📅 DAY 2: SLIDING WINDOW (FIXED SIZE) | 90 min

> 💡 **One-Minute Intuition:** *Slide a magnifying glass of size K across an array: add the new incoming element on the right, drop the outgoing element on the left.*
> 🎯 **Governing Invariant:** *The window length strictly equals K at every step, updating rolling state in O(1) per shift.*

**Topics:**
- **Fixed-Length Windows**
  - Window of size k slides over array
  - At each step: add new element, remove old element
  - Maintain aggregate (sum, min, max, frequency)
  - O(n) time for computing all k-windows

- **Running Sum / Average**
  - Compute sum of all k-length subarrays
  - First window: sum array[0..k-1] in O(k)
  - Each subsequent: sum += arr[i+k] - arr[i] in O(1)
  - Total: O(n) instead of O(nk)

- **Maximum/Minimum in Window**
  - Naive: O(n) for each window → O(nk) total
  - Monotonic deque approach: O(n) total
    - Maintain deque of indices in decreasing order of values
    - Add: remove from back while new element larger
    - Remove: pop from front if outside window
    - Front of deque is max at each step

- **Deque Details**
  - Store indices, not values (need to know if outside window)
  - Add: while queue not empty and queue.back() ≤ current, pop back
  - Remove: if queue.front() <= i-k, pop front
  - Front is always max/min for current window

- **Frequency-Based Windows**
  - Fixed window size, track character frequencies
  - Example: "permutation in string"
    - Check if pattern is permutation of any substring
    - Compare frequency maps at each window
    - Perfect match: return true
  - Example: "all anagrams of substring"
    - Find all anagrams in text
    - Slide window and compare frequency maps
    - Track starting indices

- **Frequency Comparison**
  - Need both frequency maps match
  - Track frequency of each character
  - Optimize: count distinct characters matched
  - When all distinct characters have correct count, found

- **Edge Cases**
  - Window larger than array: return empty or handle
  - All elements same: window comparison still works
  - Very small arrays: handle boundaries carefully
  - Empty string: handle gracefully

---

### 📅 DAY 3: SLIDING WINDOW (VARIABLE SIZE) | 120 min

> 💡 **One-Minute Intuition:** *Expand the right boundary to satisfy a condition; contract the left boundary to find the shortest or optimal valid window.*
> 🎯 **Governing Invariant:** *The window state [left, right] remains valid, contracting greedily whenever the constraint is violated.*

**Topics:**
- **Variable-Size Window Mechanics**
  - Expand right pointer to include more
  - Shrink left pointer when constraint violated
  - Goal: find optimal window (min/max length, best sum, etc.)
  - Time: O(n) if shrink total O(n)

- **Constraint-Based Windows**
  - Invariant: [left, right] maintains property
  - Expand right: try including next element
  - Check constraint: if violated, shrink left
  - Continue until valid, record best

- **Two-Pointer Management**
  - Left pointer: shrink side
  - Right pointer: expand side
  - Both move only forward (never backward)
  - Each position visited once: O(n) total

- **Longest Substring Without Repeating Characters**
  - Track character positions in map
  - Expand right: add character
  - If character seen: update left to after previous occurrence
  - Remove old character from map
  - Length: right - left + 1
  - Time: O(n)

- **At Most k Distinct Characters**
  - Maintain frequency map of current window
  - Count distinct characters
  - If more than k distinct: shrink left until ≤ k
  - Track max length seen
  - Time: O(n)

- **At Exactly k Distinct**
  - Compute at-most-k minus at-most-(k-1)
  - Or: track distinct count, expand/shrink appropriately
  - Common interview trick: reduce to simpler problem

- **Minimum Window Substring**
  - Find smallest window containing all pattern characters
  - Expand right until complete
  - Shrink left while complete
  - Track best window found
  - Time: O(n)

- **Window Validity Checking**
  - Clear condition for window validity
  - Efficient checking: frequency maps, counters
  - Early termination: once found, can sometimes stop
  - Optimization: track how many chars have enough count

- **Frequency Map Optimization**
  - Instead of checking full match each step
  - Track count of characters with sufficient frequency
  - When count equals required characters, window valid
  - Faster than full comparison each step

---

### 📅 DAY 4: DIVIDE & CONQUER PATTERN | 90 min

> 💡 **One-Minute Intuition:** *Break a monolithic problem into independent subproblems, solve each recursively, and combine their solutions.*
> 🎯 **Governing Invariant:** *Subproblems do not overlap; combining subproblem solutions takes polynomial time.*

**Topics:**
- **Divide & Conquer Template**
  - Divide: split problem into subproblems (usually 2, can be more)
  - Conquer: recursively solve subproblems
  - Combine: merge solutions into final answer
  - Complexity: typically O(n log n) for balanced splits

- **General Recurrence**
  - T(n) = a×T(n/b) + O(n^d)
  - a subproblems of size n/b
  - O(n^d) combine cost per level
  - Result depends on comparing a vs b^d (Master theorem)

- **Merge Sort as Canonical Example**
  - Divide: split into two halves
  - Conquer: recursively sort halves
  - Combine: merge two sorted halves in O(n)
  - Recurrence: T(n) = 2T(n/2) + O(n) = O(n log n)
  - Worst-case guaranteed (unlike quicksort)

- **Counting Inversions**
  - Problem: how many pairs (i, j) where i < j but arr[i] > arr[j]
  - Naive: O(n²) nested loops
  - Divide & conquer:
    - Count inversions in left half
    - Count inversions in right half
    - Count inversions across halves (pairs from left > pairs from right)
    - Merge sort modified to track cross-half inversions
  - Time: O(n log n)

- **Majority Element**
  - Find element appearing > n/2 times
  - Divide & conquer approach:
    - Recursively find majority in left/right
    - Combine: check if left or right majority is overall majority
  - Time: O(n log n)
  - Better: O(n) with voting algorithm or frequency count

- **Closest Pair of Points**
  - 2D problem: find nearest pair distance
  - Naive: O(n²) all pairs
  - Divide & conquer:
    - Sort by x-coordinate once
    - Recursively find closest in left half
    - Recursively find closest in right half
    - Check pairs spanning the dividing line
    - Optimization: only check O(n) pairs near dividing line
  - Complexity: O(n log n)

- **When D&C Works Well**
  - Optimal substructure: problem has independent subproblems
  - Can combine efficiently: combine cost reasonable
  - Balanced splits: nearly equal-sized subproblems
  - Recursive structure natural: problem naturally decomposes

- **When D&C Doesn't Work**
  - Unbalanced splits: leads to O(n²) (like quicksort on sorted)
  - High combining cost: can dominate
  - Better addressed by iteration or DP
  - Unnecessary overhead: simple iteration faster

- **Hybrid Approaches**
  - Combine D&C with other techniques
  - Example: quicksort with median-of-three pivot
  - Example: merge sort switching to insertion for small arrays
  - Example: counting inversions during merge step

---

### 📅 DAY 5: BINARY SEARCH AS A PATTERN | 120 min

> 💡 **One-Minute Intuition:** *When you cannot sort the input, check if the answer space has a monotonic property: 'If X is feasible, any value > X is also feasible.'*
> 🎯 **Governing Invariant:** *Predicate isFeasible(X) produces a monotonic boolean sequence [False, ..., False, True, ..., True].*

**Topics:**
- **Framing as Binary Search**
  - Reframe problem: "Find X such that condition(X)"
  - Condition must be monotone: false up to threshold, true after
  - Binary search finds the boundary
  - Not limited to sorted arrays

- **Monotonicity Requirement**
  - Condition must split decision space into two regions
  - If feasible(X), then typically feasible(X+1)
  - Or: if infeasible(X), then typically infeasible(X-1)
  - Must be consistent; can't oscillate

- **Capacity Planning Pattern**
  - Problem: minimize maximum load across K machines
  - Search space: [max_task, sum_all_tasks]
  - Condition: "Can we distribute tasks with capacity C?"
  - Check: greedy packing, see if all fit in C
  - Binary search on C to find minimum

- **Distance Maximization Pattern**
  - Problem: "Aggressive cows" - place N cows maximizing minimum distance
  - Search space: [1, max_distance]
  - Condition: "Can we place N cows with minimum distance D?"
  - Check: greedy placement, count if ≥ N cows fit
  - Binary search on D to find maximum

- **Time Allocation Pattern**
  - Problem: minimize time to deliver all packages with two people
  - Search space: [max_single_time, sum_all_times]
  - Condition: "Can person 1 deliver K packages in time X?"
  - Check: greedily assign packages to person 1
  - Binary search on time X

- **Feasibility Check Implementation**
  - Must be deterministic: true/false answer
  - Must be efficient: faster than linear search
  - Example: greedy packing in O(n)
  - Example: greedy counting in O(n)

- **Binary Search Bounds**
  - Left bound: usually minimum possible value
  - Right bound: usually maximum possible value (or infinity)
  - Ensure answer exists in [left, right]
  - Typical: [1, 10^9] or [0, sum]

- **Floating-Point Binary Search**
  - For real-valued targets (e.g., find sqrt)
  - Use epsilon for convergence: |left - right| < epsilon
  - Fixed iterations: ~20-30 for 10^-6 precision
  - No integer division truncation issues

- **Precision Considerations**
  - Integer: iterate until left+1 ≥ right
  - Floating: iterate until epsilon precision
  - Off-by-one errors: be careful with boundaries
  - Answer verification: confirm feasibility

- **Combining Multiple Feasibilities**
  - Sometimes multiple conditions to check
  - Example: "Can we fit items in knapsack?" AND "deliver in time T?"
  - Check both, binary search on constraining parameter

---

## 📌 WEEK 5: TIER 1 CRITICAL PATTERNS

### Weekly Goal
Master high-frequency patterns used in large fraction of interview problems.

### Weekly Outcomes
- Recognize when hash maps/sets apply and implement efficiently
- Use monotonic stacks for range problems
- Handle interval merging and scheduling
- Apply partitioning and Kadane's algorithm
- Use fast/slow pointers for cycle detection

### Summary
This week covers patterns that appear in 50%+ of interview problems. Each pattern addresses a family of problems with similar structure. Mastering these dramatically improves problem-solving speed and accuracy.

---

### 📅 DAY 1: HASH MAP / HASH SET PATTERNS | 90 min

> 💡 **One-Minute Intuition:** *Trade memory for speed: store complements (target - x) or frequency tallies to resolve searches in O(1) time.*
> 🎯 **Governing Invariant:** *At index i, the hash map contains a verified summary of all historical elements [0 ... i - 1].*

**Topics:**
- **Two-Sum & Complement Patterns**
  - Problem: find two numbers summing to target
  - Hash approach:
    - Build hash set on first pass
    - Check if (target - num) in set on second pass
  - Time: O(n), Space: O(n)
  - Works for sorted, unsorted arrays

- **Variations**
  - Two-Sum II (sorted): use two pointers instead
  - Three-Sum: sort, fix one element, use two-sum for rest
  - K-Sum: recursive reduction to 2-sum

- **Frequency Counting**
  - Anagrams: two strings are anagrams iff same character frequencies
    - Map each string to frequency
    - Check equality
  - Top K Frequent: count frequencies, use heap/bucket sort
  - Majority Element: count, return element with count > n/2

- **Valid Anagram**
  - Build frequency map for both strings
  - Compare maps (or sort strings and compare)
  - Time: O(n), Space: O(alphabet_size)

- **Anagrams in List**
  - Group anagrams together
  - Normalize each string (e.g., sort characters)
  - Use map: normalized → list of original strings
  - Time: O(n × k log k) where k = word length

- **Top K Frequent Elements**
  - Count frequencies: O(n)
  - Find top K: use min-heap (K-freq pairs) or bucket sort
  - Heap: O(n log K)
  - Bucket: O(n) if frequencies [1, n]

- **Membership & Deduplication**
  - Remove duplicates: convert to set, size gives count
  - Contains duplicate: iterate and check set membership
  - Unique elements: return set size

- **Intersection of Sets**
  - Two arrays: iterate one, check if in other's set
  - Multiple arrays: intersect iteratively
  - Time: O(min_array_size × other_array_size)

- **Word Ladder Pattern**
  - Find neighbors by changing one character
  - Use set to track visited words
  - BFS to find shortest path

---

### 📅 DAY 2: MONOTONIC STACK | 120 min

> 💡 **One-Minute Intuition:** *Maintain elements in strictly increasing or decreasing order. When an incoming element breaks the order, pop until order is restored—the arriving element is the 'next greater' for all popped items.*
> 🎯 **Governing Invariant:** *Stack elements are maintained in strict monotonic order; each element is pushed and popped at most once (amortized O(1)).*

**Topics:**
- **Monotonic Stack Concept**
  - Stack maintaining elements in increasing or decreasing order
  - When adding new element: pop larger/smaller elements
  - Top of stack is always closest qualifying element
  - O(n) total (each element added/removed once)

- **Next Greater Element**
  - Problem: for each element, find next element larger than it
  - Naive: O(n²) nested loops
  - Monotonic decreasing stack:
    - Iterate right to left
    - Pop smaller elements (found next greater for them)
    - Top of stack is next greater for current
  - Time: O(n)

- **Next Smaller Element**
  - Similar: use increasing stack
  - Pop larger elements when adding new

- **Previous Greater / Previous Smaller**
  - Iterate left to right
  - Stack tracks elements processed so far

- **Stock Span Problem**
  - For each day: how many consecutive previous days had price ≤ current?
  - Monotonic decreasing stack with (price, span) pairs
  - Accumulate spans of popped elements
  - Time: O(n)

- **Largest Rectangle in Histogram**
  - Heights array; find largest rectangle area
  - For each bar: find left and right boundaries
  - Monotonic stack approach:
    - Maintain indices in increasing height order
    - Pop taller bars (calculate rectangles for them)
  - Time: O(n)

- **Trapping Rain Water**
  - Water trapped = min(max_left, max_right) - current_height
  - Monotonic stack or precomputed max left/right
  - For each position, track max heights around it

- **Remove K Digits to Get Smallest Number**
  - Greedy with monotonic stack:
    - Maintain increasing stack
    - Pop if can remove and current smaller
    - Limit removals to K
  - Append remaining digits
  - Remove leading zeros
  - Time: O(n)

- **Implementation Details**
  - Store indices in stack (enables boundary calculations)
  - Careful about off-by-one errors
  - Handle remaining elements after main loop

- **When to Use**
  - Need next/previous qualifying element: natural fit
  - Range problems: consider monotonic stack
  - Efficiency boost from O(n²) to O(n)

---

### 📅 DAY 3: MERGE OPERATIONS & INTERVAL PATTERNS | 120 min

> 💡 **One-Minute Intuition:** *Sort intervals by start time. If the next interval starts before the current one ends, they overlap—merge them into one.*
> 🎯 **Governing Invariant:** *Processing intervals in sorted order guarantees that any new interval can only overlap with the immediately preceding active interval.*

**Topics:**
- **Merging Sorted Arrays**
  - Two sorted arrays: merge in O(m+n)
  - Two pointers at start of each
  - Compare and take smaller, advance pointer
  - Combine into new array or in-place

- **Merge Sorted Lists**
  - Linked lists: similar approach
  - Create new list with pointers to both
  - Traverse and link nodes

- **Merge K Sorted Lists**
  - Naive: pairwise merging O(n²k) time
  - Heap approach: maintain min-heap of heads
    - Extract min, add to result
    - Add next element from same list to heap
    - Time: O(nk log k)
  - Divide & conquer: merge recursively
    - Merge pairs, then pairs of results
    - Time: O(nk log k)

- **Merge Intervals**
  - Given overlapping intervals, merge overlaps
  - Sort by start time: O(n log n)
  - Iterate and merge if overlaps: O(n)
  - Overlap condition: new_start ≤ current_end

- **Insert Interval**
  - Add new interval to list of non-overlapping intervals
  - Collect non-overlapping intervals before new
  - Find overlapping intervals and merge with new
  - Collect non-overlapping intervals after merged
  - Time: O(n)

- **Meeting Rooms Problems**
  - Problem 1: can one person attend all meetings?
    - Check if meetings overlap
    - Sort, then check adjacent meetings
  - Problem 2: minimum rooms needed?
    - Sweep line algorithm: sort start/end times
    - Track concurrent meetings at each time point
    - Max concurrent = min rooms needed

- **Sweep Line Algorithm Details**
  - Create events: (time, type) where type = start/end
  - Sort events by time (ends before starts if tie)
  - Process events: +1 for start, -1 for end
  - Track current and maximum concurrent

- **Coordinate Compression & Event Modeling**
  - Replace sparse coordinates (for example up to 10^9) with dense ranks while preserving order
  - Enables Fenwick tree, segment tree, or difference-array techniques on large numeric domains
  - Common pairing: sweep line + compressed coordinates for coverage and overlap queries
  - Signal: use when values are huge but the number of distinct endpoints is only O(n)

- **Applications**
  - Calendar consolidation
  - Room scheduling
  - Resource allocation
  - Time slot management

---

### 📅 DAY 4A: PARTITION & CYCLIC SORT | 120 min

> 💡 **One-Minute Intuition:** *When numbers are in the range 1 to N, each number belongs at index num - 1. Swap numbers to their home indices until everyone is in place.*
> 🎯 **Governing Invariant:** *Array elements cycle deterministically into their designated indices in at most N swaps.*

**Topics:**
- **Dutch National Flag Problem**
  - Partition array into three regions: 0s, 1s, 2s
  - In-place partitioning in O(n)
  - Three pointers: low (0s boundary), mid (current), high (2s boundary)
  - Invariant: [0, low) = 0s, [low, mid) = 1s, [high+1, n) = 2s

- **Partitioning Around Pivot**
  - Quicksort partition: elements < pivot on left, ≥ pivot on right
  - Two-pointer approach
  - Randomized pivot prevents worst-case

- **Move Zeroes to End**
  - In-place moving zeros to end
  - Slow pointer: next position for non-zero
  - Fast pointer: scan for non-zeros
  - Swap when found
  - Time: O(n), Space: O(1)

- **Cyclic Sort Pattern**
  - For arrays containing 1..n or 0..n-1
  - If element i belongs at position i:
    - Swap to correct position
    - Repeat until element at position i is correct
  - Time: O(n), Space: O(1)

- **Finding Missing Number Using Cyclic Sort**
  - Array [0, n] with one missing
  - Cyclic sort: place each number at index equal to value
  - Scan: first index where element ≠ index is missing
  - Time: O(n), Space: O(1)

- **Finding Duplicate Using Cyclic Sort**
  - One number repeated
  - Cyclic sort detects: when trying to place num, position already has num
  - Return when duplicate detected
  - Time: O(n), Space: O(1)

- **First Missing Positive**
  - Array with positive/negative numbers
  - Cyclic sort on positive numbers in [1, n] range
  - Scan for first missing
  - Time: O(n), Space: O(1)

- **Applications**
  - Stock trading: maximum profit on one transaction
  - Financial: peak revenue period analysis
  - Network: max throughput finding

---

### 📅 DAY 4B: KADANE'S ALGORITHM | 120 min

> 💡 **One-Minute Intuition:** *Kadane asks at each step: 'Should I extend the existing subarray sum, or start fresh from the current number?'*
> 🎯 **Governing Invariant:** *Kadane preserves the maximum contiguous subarray ending at index i: maxEndingHere = max(num, maxEndingHere + num).*

**Topics:**
- **Kadane's Algorithm - Maximum Subarray Sum**
  - Find contiguous subarray with largest sum
  - At each position: decide continue or start new
  - max_ending_here = max(arr[i], max_ending_here + arr[i])
  - max_global = max(max_global, max_ending_here)
  - Time: O(n), Space: O(1)

- **Kadane Example**
  - Array: [-2, 1, -3, 4, -1, 2, 1, -5, 4]
  - Trace: max subarray [4, -1, 2, 1] = 6

- **Maximum Product Subarray**
  - Similar to max sum but with multiplication
  - Complication: negative × negative = positive
  - Track both max and min ending at each position
  - max_here = max(arr[i], arr[i] × max_prev, arr[i] × min_prev)
  - min_here = min(arr[i], arr[i] × max_prev, arr[i] × min_prev)

- **Circular Array Variant**
  - Array is circular: last connects to first
  - Two cases:
    - Normal: max subarray doesn't wrap
    - Wrapping: max subarray wraps around
  - Wrap case: total_sum - min_subarray
  - Return max of both cases

- **Variants with Constraints**
  - Subarray of exactly size K: O(n) sliding window
  - Subarray of at most K: DP or greedy approaches
  - Maximum average subarray: binary search on answer

- **Applications**
  - Stock trading: maximum profit on one transaction
  - Financial: peak revenue period analysis
  - Network: max throughput finding

---

### 📅 DAY 5: FAST & SLOW POINTERS | 120 min

> 💡 **One-Minute Intuition:** *Two runners on a circular track will eventually meet. If the fast runner moves twice as fast as the slow runner, they must collide if a cycle exists.*
> 🎯 **Governing Invariant:** *The distance between fast and slow pointers decreases by 1 step per cycle iteration until convergence.*

**Topics:**
- **Floyd's Cycle Detection (Tortoise & Hare)**
  - Problem: detect if linked list has cycle
  - Slow pointer: moves 1 step
  - Fast pointer: moves 2 steps
  - If cycle exists: they meet eventually
  - If no cycle: fast reaches end
  - Time: O(n), Space: O(1)

- **Why It Works**
  - In cycle: fast gains 1 step per iteration
  - Eventually fast catches slow
  - Not in cycle: fast reaches null first

- **Finding Cycle Start**
  - After detecting cycle, reset one pointer to head
  - Move both one step at a time
  - They meet at cycle start
  - Mathematical proof: distances work out

- **Cycle Length Calculation**
  - When pointers meet in cycle, count steps
  - Or: distance from head to cycle start + cycle length

- **Finding Middle of Linked List**
  - Slow moves 1 step, fast moves 2 steps
  - When fast reaches end, slow is at middle
  - Handle even/odd length lists

- **Splitting Linked List at Middle**
  - Find middle using fast/slow
  - Split into two lists at middle
  - Useful for merge sort on linked lists

- **Happy Number Problem**
  - Number is happy if repeatedly summing digit squares reaches 1
  - Unhappy if cycles infinitely
  - Use fast/slow to detect cycle
  - If cycle is [1], happy; otherwise unhappy

- **Palindrome Linked List**
  - Find middle using fast/slow
  - Reverse second half
  - Compare first and second halves
  - Time: O(n), Space: O(1)

- **Remove Nth Node from End**
  - Use two pointers with gap
  - Lead pointer moves N steps ahead
  - Then both move until lead reaches end
  - Trailer now before node to remove
  - Handle edge cases: removing head, single node

- **Reorder Linked List (L1→Ln→L2→Ln-1→...)**
  - Find middle using fast/slow
  - Reverse second half
  - Merge two halves interleaving
  - Time: O(n), Space: O(1)

- **When to Use**
  - Cycle detection: first thought
  - Finding structure: middle, kth element
  - In-place operations on linked lists
  - Space optimization: O(1) vs O(n) with extra pointers

---

## 📌 WEEK 6: TIER 1.5 STRING MANIPULATION PATTERNS

### Weekly Goal
Master string-specific patterns: palindromes, substrings, brackets, transformations, matching.

### Weekly Outcomes
- Solve all palindrome problems efficiently
- Master substring problems with sliding window
- Handle bracket matching and generation
- Perform string transformations and conversions
- Apply string matching algorithms

### Summary
This week applies pattern knowledge to strings. Strings are arrays of characters, so earlier patterns apply. Additionally, strings have unique patterns like palindromes and bracket matching that require specialized techniques.

---

### 📅 DAY 1: PALINDROME PATTERNS | 90 min

> 💡 **One-Minute Intuition:** *A palindrome reads the same backwards and forwards. Expand outwards from every single character and every character pair to find all palindromes.*
> 🎯 **Governing Invariant:** *Symmetry around center [c - k ... c + k] holds until mismatched characters are encountered.*

**Topics:**
- **Simple Palindrome Check**
  - Two pointers from ends converging
  - Compare characters
  - If any mismatch: not palindrome
  - Time: O(n), Space: O(1)

- **Longest Palindromic Substring**
  - Naive: O(n³) check all substrings
  - Expand around center: O(n²)
    - For each center (odd and even length)
    - Expand while characters match
    - Track longest found
  - Manacher's algorithm: O(n) (advanced, optional)

- **Center Expansion Details**
  - Odd-length: single character center
  - Even-length: between two characters center
  - For each center: expand left and right simultaneously
  - Stop when mismatch or boundary

- **Valid Palindrome with Non-Alphanumeric**
  - Ignore non-alphanumeric characters
  - Two pointers skip non-letters/digits
  - Compare letters (case-insensitive)
  - Time: O(n)

- **Valid Palindrome II (Remove at Most One)**
  - Two pointers from ends
  - When mismatch: try removing left or right
  - Check if either results in palindrome
  - Recursive or iterative

- **Palindrome Partitioning**
  - Partition string into palindromic substrings
  - Backtracking: at each position, try all palindromic prefixes
  - Memoization: cache (start, end) → is_palindrome
  - Time: O(n × 2^n) worst case

- **Shortest Palindrome by Adding Characters**
  - Find longest palindrome from start
  - Add reverse of suffix to start
  - KMP for efficiency

- **Count Palindromic Substrings**
  - Expand around center for each center
  - Count palindromes found
  - Time: O(n²)

- **Memoization for Efficiency**
  - Cache palindrome checks
  - Table: dp[i][j] = is_palindrome(i, j)
  - Fill diagonally
  - Use in partitioning for efficiency

---

### 📅 DAY 2: SUBSTRING & SLIDING WINDOW ON STRINGS | 120 min

> 💡 **One-Minute Intuition:** *Track character frequencies in a dynamic window to find minimum substrings containing target alphabets or distinct character counts.*
> 🎯 **Governing Invariant:** *Frequency map accurately reflects counts within [left, right]; left pointer only advances when all constraints are met.*

**Topics:**
- **Longest Substring Without Repeating Characters**
  - Variable sliding window with character map
  - Expand right: add character
  - If character repeats: shrink left until no repeat
  - Time: O(n), Space: O(alphabet_size)

- **Character Map Tracking**
  - Map character → last seen index
  - On repeat: move left pointer to after previous occurrence
  - Or use frequency counts

- **Longest Substring with At Most K Distinct Characters**
  - Similar approach: maintain at most K distinct
  - When K+1 distinct: shrink until K again
  - Variation: exactly K (use at-most-k minus at-most-(k-1))

- **Permutation in String (Pattern Matching)**
  - Fixed window size = pattern length
  - Check if frequency map matches pattern frequency
  - Slide window, update frequency
  - Time: O(n)

- **Frequency Matching Optimization**
  - Instead of full comparison each step
  - Track count of characters with correct frequency
  - When count equals required characters, match found

- **Find All Anagrams of Substring**
  - Similar: fixed window size
  - For each window: check if anagram of pattern
  - Collect starting indices
  - Time: O(n)

- **Minimum Window Substring**
  - Find smallest window containing all pattern characters
  - Expand right until complete
  - Shrink left while complete
  - Track best window found
  - Time: O(n)

- **Character Count Tracking**
  - Map character → count needed
  - Update counts as slide window
  - Check if all characters have enough count

- **Substring with Concatenation of All Words**
  - Fixed window size = sum of word lengths
  - Check if window contains exactly all words
  - Use frequency map for words
  - Time: O(n × m²) where m = number of words

- **Repeated DNA Sequences (Rolling Hash)**
  - Find 10-character sequences appearing more than once
  - Rolling hash for efficiency
  - Hash to set, check for duplicates
  - Time: O(n)

---

### 📅 DAY 3: PARENTHESES & BRACKET MATCHING | 90 min

> 💡 **One-Minute Intuition:** *Every opening bracket waits for its matching closing partner. Use a stack to track open brackets; closing brackets must match the stack's top.*
> 🎯 **Governing Invariant:** *At any point, the number of open brackets must be greater than or equal to closing brackets; the stack must be empty at the end.*

**Topics:**
- **Valid Parentheses via Stack**
  - Push opening brackets: (, [, {
  - On closing: pop and check if matching
  - Mismatch: invalid
  - Stack not empty at end: invalid
  - Time: O(n), Space: O(n)

- **Stack Processing**
  - Push: (→'(', [→'[', {→'{'
  - Pop and compare:
    - ')' with '(', ']' with '[', '}' with '{'
  - Mismatch or empty stack: invalid

- **Generate All Valid Parentheses**
  - N pairs: generate all valid combinations
  - Backtracking: track open count and close count
  - Only add:
    - Opening: if less than n used
    - Closing: if less than opening used
  - Time: O(Catalan number) = O(4^n / sqrt(n))

- **Catalan Number**
  - nth Catalan number: (2n)! / ((n+1)! × n!)
  - Grows roughly 4^n / (n^1.5)
  - Used in many combinatorial problems

- **Longest Valid Parentheses**
  - Find longest valid substring
  - Stack approach: store indices
    - Push -1 initially
    - On '(': push index
    - On ')': pop index
      - If empty: push current (start of new potential)
      - Else: length = current - top of stack
  - Time: O(n)

- **Minimum Remove to Make Valid Parentheses**
  - Remove minimum characters to make valid
  - Two-pass:
    - First pass: mark invalid ones
    - Second pass: build result without marked
  - Or use stack to track invalid indices

- **Balanced Parentheses with Limits**
  - Maximum depth K
  - Track current depth
  - Reject if exceed K
  - Validate as building

- **Score of Parentheses**
  - Each pair contributes: inner score × 2
  - Nested pairs multiply contributions
  - Use stack to track scores
  - Time: O(n)

---

### 📅 DAY 4: STRING TRANSFORMATIONS & BUILDING | 120 min

> 💡 **One-Minute Intuition:** *Strings are immutable in many languages. Repeated string concatenations in a loop produce O(N^2) allocations; use buffers or array mutations for O(N).*
> 🎯 **Governing Invariant:** *Character buffers append in amortized O(1) time without triggering garbage collection reallocation churn.*

**Topics:**
- **String to Integer (atoi)**
  - Parse string to integer
  - Handle whitespace: trim leading
  - Handle sign: +/-
  - Handle non-digit characters: stop
  - Handle overflow: check bounds
  - Time: O(n)

- **Whitespace Trimming**
  - Skip leading spaces
  - Read optional sign: + or -
  - Read digits
  - Stop on non-digit

- **Integer to String**
  - Reverse digits and build
  - Handle negative numbers (sign separately)
  - Handle zero
  - Time: O(log n) for n bits

- **Integer ↔ Roman Numerals**
  - Mapping: {1000: 'M', 900: 'CM', 500: 'D', ...}
  - Integer to Roman: greedily use largest symbols
  - Roman to Integer: sum values (handle subtractive cases)
  - Time: O(1) for fixed range

- **Subtractive Notation**
  - IV = 4, IX = 9, XL = 40, XC = 90, CD = 400, CM = 900
  - When smaller precedes larger: subtract
  - Otherwise: add

- **Zigzag Conversion**
  - Read string in zigzag pattern, output row by row
  - Simulate zigzag or use index formula
  - Character at row depends on k (number of rows) and position

- **Reverse String / Reverse Words**
  - Reverse entire string: O(1) space using two pointers
  - Reverse words: reverse entire, then reverse each word
  - In-place operations possible

- **String Compression (RLE)**
  - Replace runs with character + count
  - Example: "aabbbccc" → "a2b3c3"
  - Track when character changes
  - Time: O(n)

- **Decode String**
  - Pattern: "3[a2[c]]" → "accaccacc"
  - Use stack to handle nesting
  - Push: characters and counts
  - On ']': pop and decode
  - Time: O(output length)

- **StringBuilder for Efficiency**
  - String immutability in many languages
  - Use StringBuilder instead of concatenation
  - Concatenation in loop: O(n²) → builder: O(n)
  - Avoid repeated copies

---

### 📅 DAY 5 (OPTIONAL): STRING MATCHING & ROLLING HASH | 90 min

> 💡 **One-Minute Intuition:** *Treat substrings as numbers in base B modulo M. Sliding the window updates the hash value in O(1) via modular arithmetic.*
> 🎯 **Governing Invariant:** *Matching hash values identify candidate positions; verify character-by-character to avoid false positive collisions.*

**Topics:**
- **Rabin-Karp Algorithm**
  - Rolling hash for pattern matching
  - Compute hash of pattern and first window
  - Slide window, update hash in O(1)
  - On match: verify full string (avoid false positives)
  - Time: O(n + m) average, O((n-m) × m) worst case

- **Rolling Hash Formula**
  - Hash = (s[0] × b^(m-1) + s[1] × b^(m-2) + ... + s[m-1]) mod p
  - Update: (hash - s[i] × b^(m-1)) × b + s[i+m] mod p
  - Choose: b = 256 (alphabet size), p = large prime

- **Collision Handling**
  - On hash match: verify actual string (Rabin-Karp feature)
  - Reduces false positives
  - Handles hash collisions transparently

- **Repeated Substring Pattern**
  - Find if string is repetition of smaller string
  - Rolling hash: efficient checking
  - Or use string matching: pattern appears in (s+s) without boundaries

- **Find Repeated DNA Sequences**
  - 10-character sequences in DNA string
  - Rolling hash to find all 10-mers
  - Store in set, find duplicates
  - Alphabet = 4 (A, C, G, T)

- **Comparing Pattern Matching Algorithms**
  - KMP: O(n+m), no extra space
  - Boyer-Moore: O(n/m) average, slow on short patterns
  - Rabin-Karp: O(n+m) average, simple hash computation
  - Choice depends on application and alphabet size

---

# 🟨 PHASE C: TREES, GRAPHS & DYNAMIC PROGRAMMING
## Weeks 7-11 | 60-70 hours | Advanced Data Structures & Algorithms

### Phase Goals & Outcomes
**Goals:** Master tree structures, graph algorithms, and dynamic programming techniques.

**Learning Outcomes:**
- Implement and traverse binary trees and graphs
- Build and operate balanced search trees
- Solve shortest path and minimum spanning tree problems
- Master dynamic programming from fundamentals to advanced patterns
- Apply DP to trees, DAGs, and subset problems

---

## 📌 WEEK 7: TREES & BALANCED SEARCH TREES

### Weekly Goal
Understand tree structures, traversals, BSTs, and balance mechanisms for O(log n) operations.

### Weekly Outcomes
- Perform all tree traversals (preorder, inorder, postorder, level-order)
- Implement BST operations (search, insert, delete)
- Understand balance requirements for performance
- Solve tree pattern problems efficiently
- Apply augmented trees to advanced queries

### Summary
This week introduces hierarchical data structures. Trees are fundamental for organizing data and enabling efficient search. Balanced trees guarantee logarithmic operations by maintaining height bound. Students learn when and how to use different tree types.

---

### 📅 DAY 1: BINARY TREES & TRAVERSALS | 120 min

> 💡 **One-Minute Intuition:** *Trees represent hierarchical relationships. DFS explores deep paths first (Pre/In/Post order); BFS explores level by level using a queue.*
> 🎯 **Governing Invariant:** *In-order traversal of a binary search tree visits nodes in strictly ascending sorted order.*

**Topics:**
- **Tree Terminology**
  - Root: topmost node, entry point
  - Leaf: node with no children
  - Parent, child, sibling: relationships
  - Depth: distance from root
  - Height: distance to farthest leaf
  - Ancestor, descendant: relationships

- **Tree Types**
  - Full tree: every internal node has exactly 2 children
  - Complete tree: filled left-to-right, bottom level may be partial
  - Balanced tree: height O(log n)

- **Preorder Traversal (Root, Left, Right)**
  - Visit node, then left subtree, then right subtree
  - Use case: copying tree, serialization
  - Recursive: visit(), recurse_left(), recurse_right()
  - Iterative: use stack, pop and process, push right then left

- **Inorder Traversal (Left, Root, Right)**
  - Left subtree, visit node, right subtree
  - For BSTs: produces sorted sequence
  - Key for BST applications
  - Recursive or iterative with stack

- **Postorder Traversal (Left, Right, Root)**
  - Left subtree, right subtree, visit node
  - Use case: deleting tree (delete children before parent)
  - Computing heights, sizes bottom-up
  - Use stack or recursion

- **Level-Order Traversal (BFS)**
  - Visit level by level from top to bottom
  - Use queue instead of stack
  - Essential for finding path lengths, siblings
  - Tree serialization level-by-level

- **Iterative Traversals via Stack**
  - Preorder: push node, pop-process-push(right, left)
  - Inorder: push all left, pop-process-push-right
  - Postorder: more complex, two stacks or careful ordering

- **Spiral Traversal (Zigzag)**
  - Alternate direction each level
  - Use queue and direction flag
  - Collect results in lists per level

- **Boundary Traversal**
  - Left boundary (without leaves), bottom leaves, right boundary (reversed, without leaves)
  - Combination of different traversals

---

### 📅 DAY 2: BINARY SEARCH TREES (BSTs) | 120 min

> 💡 **One-Minute Intuition:** *Every node acts as a partition: smaller values go left, larger values go right. Searching takes O(height) time.*
> 🎯 **Governing Invariant:** *For any node X, all keys in X.left < X.key and all keys in X.right > X.key.*

**Topics:**
- **BST Property & Definition**
  - For each node: all left descendants < node < all right descendants
  - Enables efficient search, insert, delete
  - Inorder traversal produces sorted sequence

- **Search in BST**
  - Recursive: compare, recurse left or right
  - Time: O(h) where h = height
  - Best: O(log n) for balanced tree
  - Worst: O(n) if tree is degenerate (linked list-like)

- **Insert in BST**
  - Find correct position: follow comparisons
  - Create new node and link
  - Time: O(h)
  - No duplicates (usually) or allow with convention

- **Delete from BST**
  - Case 1: Leaf node - simply remove
  - Case 2: One child - replace with child
  - Case 3: Two children:
    - Find in-order successor (smallest in right subtree)
    - Replace node value with successor value
    - Delete successor (now has ≤ 1 child)
  - Time: O(h)

- **In-Order Successor/Predecessor**
  - Successor: smallest element in right subtree
  - Predecessor: largest element in left subtree
  - Or: traverse to find in in-order sequence

- **Verification of BST**
  - Simple check: left < node < right (incorrect for nested)
  - Correct: maintain min/max bounds as traverse
  - Each left subtree: must be < current node
  - Each right subtree: must be > current node

- **Building BST from Sorted Array**
  - Insert middle element, recursively build left and right
  - Ensures balanced tree
  - Time: O(n)

- **Degenerate BST Problem**
  - Sorted input creates linear tree (height n)
  - Random insertion prevents this
  - Motivation for balanced BSTs

- **Balanced BST Search**
  - O(log n) guarantee: height bounded by log(n)
  - Most operations: O(log n)
  - Examples: AVL, Red-Black, B-trees

---

### 📅 DAY 3: BALANCED BSTS - AVL & RED-BLACK (OVERVIEW) | 120 min

> 💡 **One-Minute Intuition:** *An unbalanced BST can degenerate into a linked list with O(N) lookup. Tree rotations rebalance heights to guarantee O(log N) operations.*
> 🎯 **Governing Invariant:** *Balance factor between left and right subtree heights never exceeds 1 (AVL) or color balance invariants (Red-Black).*

**Topics:**
- **Why Balance Matters**
  - Unbalanced BST: degenerates to O(n)
  - Balanced BST: guarantees O(log n)
  - Self-balancing: maintain balance during insert/delete

- **AVL Trees**
  - Balance factor: height(left) - height(right)
  - Invariant: balance factor ∈ {-1, 0, 1}
  - Four rotation cases:
    - Left-left (LL): single right rotation
    - Right-right (RR): single left rotation
    - Left-right (LR): left rotation then right rotation
    - Right-left (RL): right rotation then left rotation
  - After insertion: check all ancestors, rebalance if needed
  - After deletion: similar process

- **Rotations**
  - Left rotation: move right child up, left child of right becomes right child
  - Right rotation: symmetric
  - Preserve BST property during rotation
  - Update heights/balances

- **Red-Black Trees**
  - Color each node red or black
  - Invariants:
    - Root is black
    - Red node has black children
    - All root-to-leaf paths have same number of black nodes
  - Guarantees: height ≤ 2 log(n+1)
  - Fewer rotations than AVL on average
  - More relaxed balance than AVL

- **Complexity Summary**
  - All balanced BSTs: O(log n) search, insert, delete
  - Space: O(n)
  - Practical differences: constants and rotation frequency

- **When to Use Which**
  - AVL: more rigid balance, faster search, slower insert/delete
  - Red-Black: more relaxed balance, faster insert/delete, comparable search
  - For interviews: understand concept, implement basic, use library

- **Real-World Implementations**
  - C++ std::map: red-black trees
  - Java TreeMap: red-black trees
  - Python: collections.OrderedDict (insertion order, not balance)

- **Self-Balancing Not Required**
  - Usually don't implement balance mechanisms in interviews
  - Use library implementations (TreeMap, TreeSet)
  - Understand trade-offs and when to use

---

### 📅 DAY 4: TREE PATTERNS | 120 min

> 💡 **One-Minute Intuition:** *Bottom-up post-order traversal allows children to return height, path sums, or target presence to parents to compute global tree properties.*
> 🎯 **Governing Invariant:** *At any node, the maximum path passing through it is left_gain + right_gain + node.val.*

**Topics:**
- **Path Sum Problems**
  - Root to leaf sum: DFS from root, accumulate sum, check at leaves
  - Path sum with target: recursively check left and right
  - General path sum: any node to any descendant

- **Root-to-Leaf Paths**
  - Find all paths from root to leaves
  - Backtracking: build path as go down
  - At leaf: record path
  - Backtrack: remove node from path

- **Tree Diameter**
  - Longest path in tree (not necessarily through root)
  - For each node: compute height of left and right subtrees
  - Diameter through this node: left_height + right_height + 1
  - Recurrence: diameter = max(left_diameter, right_diameter, left_height + right_height + 1)
  - Time: O(n)

- **Lowest Common Ancestor (LCA)**
  - Simplest approach: find paths to both nodes, compare
  - For general trees: DFS and find common ancestor
  - Binary lifting: preprocess for O(log n) queries

- **Height vs Depth**
  - Depth: distance from root (BFS)
  - Height: distance to farthest leaf (DFS from each node)
  - Often computed together in single DFS

- **Subtree Problems**
  - Identical subtrees: compare structures recursively
  - Subtree matching: check if one tree is subtree of another
  - Serialize subtrees for efficient comparison

- **Serialization & Deserialization**
  - Level-order based: store structure info (null nodes)
  - Preorder/postorder based: encode in specific order
  - Deserialization: reconstruct from encoding
  - Applications: persistence, transmission

- **Balanced Tree Check**
  - For each node: check balance factor (difference of heights)
  - Recursive check: efficient O(n) vs naive O(n²)
  - Prune early if imbalanced subtree found

- **Lowest Common Ancestor Variants**
  - With parent pointers: climb up from both nodes
  - Without parent: DFS and find common ancestor
  - Binary lifting: precompute ancestors at powers of 2

---

### 📅 DAY 5 (OPTIONAL): AUGMENTED TREES & ORDER-STATISTICS | 90 min

> 💡 **One-Minute Intuition:** *Store subtree sizes in each node. This allows finding the k-th smallest element or the rank of a value in O(log N) time.*
> 🎯 **Governing Invariant:** *node.subtreeSize = 1 + size(node.left) + size(node.right).*

**Topics:**
- **Augmenting Trees with Metadata**
  - Store additional info at each node
  - Example: subtree size at each node
  - Use in recursive calculations

- **Order-Statistics Trees**
  - Store size of each subtree
  - kth smallest element: compare k with left subtree size
  - Rank queries: find how many elements ≤ x
  - Time: O(log n) with balanced tree

- **Building Order-Statistics Tree**
  - Start with BST with sizes
  - On insert: update sizes of all ancestors
  - On delete: similar update
  - Maintain balance for O(log n) operations

- **Range Count Queries**
  - Count elements in [L, R] efficiently
  - Use augmented BST to prune subtrees
  - Time: O(log n)

- **Applications in Systems**
  - Database indexes: find kth record efficiently
  - Statistical calculations: percentiles
  - Range searching: spatial databases

- **Other Augmentations**
  - Sum of subtree: compute range sum queries
  - Min/max of subtree: range min/max queries
  - Segment trees: more complex augmentation

---

## 📌 WEEK 8: GRAPH FUNDAMENTALS

### Weekly Goal
Master graph models and core traversal algorithms. Build intuition for graph structures and basic exploration.

### Weekly Outcomes
- Represent graphs using appropriate data structures
- Perform BFS for shortest paths and connectivity
- Perform DFS for exploration and topological sorting
- Detect cycles and find connected components
- Apply BFS/DFS to solve diverse graph problems

### Summary
Graphs model relationships and enable powerful algorithms. This week covers fundamental concepts and traversals used in most graph problems. Students learn representations, traversals, and how to apply them systematically.

---

### 📅 DAY 1: GRAPH MODELS & REPRESENTATIONS | 90 min

> 💡 **One-Minute Intuition:** *Graphs model arbitrary connections (networks, cities, dependencies). Use adjacency lists for sparse graphs and adjacency matrices for dense graphs.*
> 🎯 **Governing Invariant:** *Adjacency list requires O(V + E) memory; each edge is stored once (directed) or twice (undirected).*

**Topics:**
- **Graph Types**
  - Directed vs undirected: edges have direction or not
  - Weighted vs unweighted: edges have costs or not
  - Sparse vs dense: few vs many edges relative to vertices

- **Adjacency Matrix Representation**
  - 2D array: matrix[i][j] = weight (or 1 if present)
  - Space: O(V²)
  - Time: O(1) edge lookup, O(V) to list neighbors
  - Best for: dense graphs, small graphs
  - Worst for: sparse graphs (wasteful space)

- **Adjacency List Representation**
  - Array of lists: list[i] = neighbors of i
  - Space: O(V + E)
  - Time: O(degree) to list neighbors, O(degree) edge lookup
  - Best for: sparse graphs, large graphs
  - Most common in interviews

- **Edge List Representation**
  - List of edges: [(u, v, weight), ...]
  - Space: O(E)
  - Time: O(E) to find neighbors (linear scan)
  - Use case: some algorithms like Kruskal MST

- **Choosing Representation**
  - Sparse (E << V²): adjacency list
  - Dense (E ≈ V²): adjacency matrix
  - Space-time tradeoff important

- **Implicit Graphs**
  - Graph defined by rules, not explicit storage
  - Example: grids (2D arrays with neighbors defined by adjacency)
  - Example: game states (each state is node, moves are edges)
  - Explore via DFS/BFS without building graph

- **Graph Modeling from Problems**
  - Identify nodes: elements, states, positions
  - Identify edges: relationships, transitions, adjacencies
  - Identify weights: costs, distances, probabilities
  - Example: social network → nodes=people, edges=friendships

- **Building Graphs from Input**
  - Parse input to build adjacency list
  - Handle directed vs undirected (add reverse edge?)
  - Handle weights (store with edges)
  - Directed: add edge u→v only
  - Undirected: add edges u↔v

---

### 📅 DAY 2: BREADTH-FIRST SEARCH (BFS) | 120 min

> 💡 **One-Minute Intuition:** *Ripple in a pond. BFS visits nodes in order of their hop distance from the start, guaranteeing the shortest path in unweighted graphs.*
> 🎯 **Governing Invariant:** *Queue contains nodes at distance d followed by distance d + 1; first visit to a node marks its shortest distance.*

**Topics:**
- **BFS Algorithm Template**
  - Queue-based frontier expansion
  - Visited set to avoid revisiting
  - Process nodes layer by layer
  - Time: O(V + E)

- **BFS from Single Source**
  - Start from source node
  - Add to queue and mark visited
  - While queue not empty:
    - Dequeue node
    - Process node
    - Enqueue unvisited neighbors
  - Guarantees shortest path in unweighted graphs

- **Shortest Path (Unweighted)**
  - Distance[node] = layer at which node discovered
  - Parent tracking enables path reconstruction
  - Distance[source] = 0, distance[neighbors] = 1, etc.
  - Time: O(V + E)

- **Connected Components**
  - For undirected graphs: run BFS from each unvisited node
  - Each BFS traversal = one component
  - Count components: number of times BFS initiated

- **Bipartite Graph Check**
  - Color nodes with two colors
  - For each node: neighbors must have different color
  - BFS: assign colors, check conflicts
  - Bipartite iff no conflicts
  - Time: O(V + E)

- **Level-Order Tree Traversal**
  - BFS on tree structure
  - Layer-wise processing
  - Same template as graph BFS

- **Shortest Path Applications**
  - Social networks: degrees of separation
  - Route finding: quickest path on unweighted network
  - Puzzle solving: minimum moves

- **BFS Optimizations**
  - Bidirectional BFS: search from both ends (faster for large graphs)
  - Early termination: if goal found, stop
  - Queue optimization: use deque for efficiency

---

### 📅 DAY 3: DEPTH-FIRST SEARCH & TOPOLOGICAL SORT | 120 min

> 💡 **One-Minute Intuition:** *Mazes and labyrinths. Follow a path until you hit a dead end, then backtrack and try the next unexplored branch.*
> 🎯 **Governing Invariant:** *Recursion or explicit stack maintains the active path; visited set prevents infinite loops.*

**Topics:**
- **DFS Algorithm Template**
  - Recursive exploration (or stack-based)
  - Visit node, explore all descendants, backtrack
  - Time: O(V + E)

- **Recursive DFS**
  - Mark visited, process node
  - Recursively visit unvisited neighbors
  - Implicit stack (function call stack)

- **Iterative DFS (Stack-Based)**
  - Explicit stack instead of recursion
  - Push start node
  - While stack not empty:
    - Pop node
    - Process if not visited
    - Push unvisited neighbors

- **DFS Tree & Edge Types**
  - Tree edges: edges to unvisited nodes
  - Back edges: edges to ancestor (indicates cycle in directed graph)
  - Forward edges: edges to descendant (only in directed)
  - Cross edges: edges to already-finished node (only in directed)
  - Classification depends on DFS order

- **Cycle Detection in Directed Graphs**
  - Use DFS with states: unvisited, visiting, visited
  - Back edge indicates cycle
  - White-gray-black coloring: unvisited=white, visiting=gray, visited=black
  - Back edge appears when visiting node with gray neighbor

- **Topological Sort - DFS Approach**
  - DFS post-order: nodes finished later come first
  - Reverse post-order: topological sort for DAG
  - Time: O(V + E)

- **Topological Sort - Kahn's Algorithm (BFS)**
  - In-degree based approach
  - Process nodes with in-degree 0
  - Decrease in-degree of neighbors
  - Add to sort when in-degree becomes 0
  - Time: O(V + E)

- **Applications of DFS**
  - Path existence: can reach B from A?
  - Connected components: similar to BFS
  - Topological sorting: dependency ordering
  - Strongly connected components: advanced

- **DFS vs BFS**
  - DFS: uses stack, explores depth first
  - BFS: uses queue, explores breadth first
  - Choose based on problem needs

---

### 📅 DAY 4: CONNECTIVITY & BIPARTITE GRAPHS | 90 min

> 💡 **One-Minute Intuition:** *2-coloring checks if a graph can be partitioned into two sets where no neighbors share a color.*
> 🎯 **Governing Invariant:** *A graph is bipartite if and only if it contains no odd-length cycles.*

**Topics:**
- **Connected Components (Undirected)**
  - Nodes are grouped if reachable from each other
  - DFS/BFS from each unvisited node finds one component
  - Count components
  - Label each component

- **Strongly Connected Components (Directed)**
  - Nodes in SCC can reach each other (cycle exists)
  - Kosaraju algorithm: two-pass DFS
  - Tarjan algorithm: single-pass DFS
  - (High-level only for interviews)

- **Bipartite Graph Check**
  - Graph is bipartite iff 2-colorable
  - No odd-length cycles
  - Use BFS or DFS to color
  - Time: O(V + E)

- **2-Coloring Problem**
  - Assign 0/1 to nodes such that adjacent nodes differ
  - BFS/DFS and color checking
  - Detect conflict on neighbor already colored

- **Bridges & Articulation Points**
  - Bridge: edge whose removal disconnects graph
  - Articulation point: node whose removal disconnects graph
  - Applications: network reliability, road networks
  - (High-level, detailed algorithms optional)

- **Weakly Connected Components (Directed)**
  - Nodes in same component if connected when ignoring direction
  - DFS treating graph as undirected

- **Applications**
  - Grouping objects with relations
  - Clustering in networks
  - Checking bipartiteness in matching problems

---

### 📅 DAY 5 (OPTIONAL): STRONGLY CONNECTED COMPONENTS | 90 min

> 💡 **One-Minute Intuition:** *SCCs identify maximal subgraphs where every vertex is reachable from every other vertex in a directed graph.*
> 🎯 **Governing Invariant:** *Reversing all edges in a directed graph preserves internal SCC reachability while reversing DAG component flow.*

**Topics:**
- **SCC Definition**
  - Set of nodes where each can reach each other
  - Graph of SCCs: collapsing each SCC to one node creates DAG

- **Kosaraju Algorithm**
  - First DFS: compute finish times (post-order)
  - Transpose graph: reverse all edges
  - Second DFS on transposed: visit in decreasing finish time order
  - Each DFS tree in second pass is one SCC
  - Time: O(V + E)

- **Kosaraju Details**
  - Stack of finished nodes from first pass
  - Process stack in second DFS
  - Each DFS tree is one SCC

- **Tarjan Algorithm (Conceptual)**
  - Single-pass DFS with low-link values
  - Uses stack to track SCC candidate nodes
  - Identifies SCC complete during DFS
  - Time: O(V + E)

- **Applications**
  - Deadlock detection: processes in cycle = deadlock
  - Condensation graph: collapse SCC to analyze overall flow
  - Schedule problems: dependencies

- **Component DAG**
  - After finding SCCs, build DAG of components
  - Topological sort on component DAG

---

## 📌 WEEK 9: SHORTEST PATHS, MST & UNION-FIND

### Weekly Goal
Learn fundamental optimization algorithms on graphs. Master shortest path and minimum spanning tree.

### Weekly Outcomes
- Implement Dijkstra's algorithm for single-source shortest paths
- Handle negative weights with Bellman-Ford
- Compute all-pairs shortest paths
- Build minimum spanning trees efficiently
- Use Union-Find for connectivity and MST

### Summary
This week covers two major graph optimization problems: finding shortest paths and building minimum spanning trees. Dijkstra's is essential for many applications; Bellman-Ford handles negative weights; Floyd-Warshall solves all-pairs; Kruskal and Prim build MSTs; Union-Find enables efficient MST and connectivity queries.

---

### 📅 DAY 1: DIJKSTRA'S ALGORITHM | 120 min

> 💡 **One-Minute Intuition:** *Greedily expand the closest unvisited node using a min-heap. Because edge weights are non-negative, the shortest distance to the popped node is finalized.*
> 🎯 **Governing Invariant:** *When node u is popped from the priority queue, dist[u] is strictly the shortest path from the source.*

**Topics:**
- **Single-Source Shortest Path Problem**
  - Given: source node, weighted graph
  - Find: shortest path to all nodes from source
  - Constraint: non-negative weights

- **Dijkstra Algorithm Overview**
  - Greedy algorithm: always expand nearest unvisited node
  - Use priority queue for efficiency
  - Time: O((V + E) log V) with binary heap

- **Dijkstra Details**
  - Distance[source] = 0, others = infinity
  - Priority queue: (distance, node)
  - While queue not empty:
    - Extract min distance node
    - For each neighbor: relax edge
    - Relaxation: if distance[u] + weight < distance[v], update
  - Extract ensures smallest distance processed

- **Relaxation Operation**
  - Core operation: try to improve distance via current edge
  - If new path shorter: update distance and add to queue
  - Edge weight must be non-negative for correctness

- **Why Non-Negative?**
  - Greedy choice assumes explored nodes won't improve
  - Negative weights violate this assumption
  - Negative cycles are undefined (infinite improvement)

- **Complexity Analysis**
  - Extract min: O(log V) × V times = O(V log V)
  - Relaxation: O(1) × E times = O(E)
  - Total: O(V log V + E log V) = O((V + E) log V)
  - With Fibonacci heap: O(V log V + E)

- **Path Reconstruction**
  - Store parent[node] when updating distance
  - Trace back from destination to source

- **Applications**
  - GPS navigation: shortest route
  - Network routing: minimum latency path
  - Social networks: degrees of separation (unweighted)

- **Variants**
  - Single-target: can run backward from target
  - Multiple sources: modify initialization
  - With constraints: time windows, capacity limits

---

### 📅 DAY 2: BELLMAN-FORD & NEGATIVE WEIGHTS | 120 min

> 💡 **One-Minute Intuition:** *Relax all E edges V - 1 times. If distances still decrease on the V-th pass, a negative weight cycle exists.*
> 🎯 **Governing Invariant:** *After iteration k, dist[v] represents the shortest path from source using at most k edges.*

**Topics:**
- **Problem: Negative Weights**
  - Dijkstra fails with negative weights
  - Need algorithm handling negatives but not negative cycles

- **Bellman-Ford Algorithm**
  - Relax all edges repeatedly: V-1 times
  - Each iteration: process all edges, improve distances
  - After V-1 iterations: shortest paths found (if no negative cycle)

- **Bellman-Ford Details**
  - Distance[source] = 0, others = infinity
  - For i = 1 to V-1:
    - For each edge (u, v):
      - Relax: if distance[u] + weight < distance[v], update
  - Time: O(V × E)

- **Negative Cycle Detection**
  - Extra iteration: if distances improve, negative cycle exists
  - May not be reachable from source

- **Why It Works**
  - Shortest path has at most V-1 edges
  - Each iteration finds paths with one more edge
  - After V-1 iterations: optimal found

- **Complexity**
  - Time: O(V × E) vs O((V + E) log V) for Dijkstra
  - Slower but handles negatives
  - Dense graphs: similar (E ≈ V²)
  - Sparse graphs: Bellman-Ford worse

- **Applications**
  - Currency exchange arbitrage detection
  - Finance: detecting profit opportunities
  - Networks with negative costs (rarely)

- **SPFA Optimization**
  - Shortest Path Faster Algorithm: queue-based
  - Process only edges from updated nodes
  - Average case O(E), worst case O(V × E)

---

### 📅 DAY 3: FLOYD-WARSHALL (ALL-PAIRS SHORTEST PATHS) | 120 min

> 💡 **One-Minute Intuition:** *Dynamic programming over intermediate vertices. Check if path i -> k -> j is shorter than direct path i -> j.*
> 🎯 **Governing Invariant:** *dp[i][j] holds shortest path between i and j using only intermediate nodes from {1 ... k}.*

**Topics:**
- **Problem: All-Pairs Shortest Paths**
  - Find shortest paths between all pairs of nodes
  - Different from running Dijkstra V times

- **Floyd-Warshall Algorithm**
  - DP formulation: intermediate vertices up to k
  - dist[i][j][k] = shortest path from i to j using vertices 0..k
  - Base: dist[i][j][0] = direct edge weight or infinity
  - Recurrence: dist[i][j][k] = min(dist[i][j][k-1], dist[i][k][k-1] + dist[k][j][k-1])
  - Optimize: can use 2D array and update in-place

- **Floyd-Warshall Implementation**
  - Initialize: copy adjacency matrix
  - Three nested loops: for k, i, j (order matters!)
  - Update: dist[i][j] = min(dist[i][j], dist[i][k] + dist[k][j])
  - Time: O(V³)

- **Complexity Analysis**
  - Time: O(V³) - triple nested loops
  - Space: O(V²) - distance matrix
  - Works for negative weights (but not negative cycles)
  - Detectable: if dist[i][i] < 0 after algorithm

- **When to Use**
  - Small graphs: V ≤ 500
  - Need all pairs distances
  - Dense graphs
  - Simple implementation preferred

- **Path Reconstruction**
  - Store next[i][j]: next node on shortest path from i to j
  - On update: set next[i][j] = k (intermediate node)
  - Trace path using next matrix

- **Applications**
  - Transitive closure: which pairs are connected
  - Network reliability: min latency between all pairs
  - Game analysis: all distances in game state graph

---

### 📅 DAY 4: MINIMUM SPANNING TREES - KRUSKAL & PRIM | 120 min

> 💡 **One-Minute Intuition:** *Connect all nodes with minimum total edge weight without cycles. Kruskal sorts edges and picks non-cyclic ones; Prim grows a tree from a starting node.*
> 🎯 **Governing Invariant:** *Cut property: the minimum weight edge crossing any cut between two subsets of vertices must belong to the MST.*

**Topics:**
- **MST Problem**
  - Spanning tree: connects all V vertices with V-1 edges, no cycles
  - Minimum spanning tree: spanning tree with minimum total weight
  - May not be unique if edge weights repeat

- **Kruskal Algorithm (Edge-Based)**
  - Sort edges by weight ascending
  - Iterate edges: add if doesn't create cycle
  - Use DSU (Disjoint Set Union) to detect cycles
  - Time: O(E log E) for sorting + O(E α(V)) for DSU

- **Kruskal Details**
  - Sort edges: O(E log E)
  - For each edge:
    - Find components of endpoints
    - If different: add edge, union components
  - Continue until V-1 edges added or edges exhausted

- **Prim Algorithm (Vertex-Based)**
  - Start with one vertex
  - Grow tree by always adding minimum weight edge to new vertex
  - Use priority queue
  - Time: O((V + E) log V) with binary heap

- **Prim Details**
  - Start: add source to tree
  - While tree not complete:
    - Find minimum weight edge from tree to non-tree vertex
    - Add to tree
  - Priority queue helps find minimum edge

- **Cut Property & Correctness**
  - Cut: partition vertices into two sets
  - Minimum edge crossing cut is in some MST
  - Exchange argument: if used different edge, can swap for minimum

- **Kruskal vs Prim**
  - Kruskal: works on disconnected graphs (produces forest)
  - Prim: requires connected component
  - Kruskal: good for sparse graphs (E small)
  - Prim: good for dense graphs (E large)
  - Both O((V + E) log V) or better with optimization

- **Applications**
  - Network design: minimum cost to connect all nodes
  - Clustering: build hierarchy of clusters
  - Traveling salesman: MST approximation

---

### 📅 DAY 5: UNION-FIND (DISJOINT SET UNION) | 90 min

> 💡 **One-Minute Intuition:** *Track connected components efficiently. Near O(1) operations by flattening tree paths (path compression) and attaching smaller trees to larger trees (union by rank).*
> 🎯 **Governing Invariant:** *Every element points to a representative root; two elements are connected if and only if find(u) == find(v).*

**Topics:**
- **Disjoint Set Problem**
  - Maintain partitions of elements
  - Operations: find (which set?), union (merge sets)
  - Applications: connectivity, cycle detection, MST

- **Union-Find Data Structure**
  - Array parent[i]: parent of i in forest
  - Find: follow parent pointers to root
  - Union: merge two trees

- **Path Compression Optimization**
  - During find: point all nodes directly to root
  - Flatten tree structure
  - Amortized O(α(n)) per operation (inverse Ackermann)
  - Practical: essentially O(1)

- **Union by Rank Optimization**
  - Track tree rank (height)
  - Union: attach smaller tree to larger
  - Prevents degeneration into linked list
  - Combined with path compression: O(α(n))

- **Implementation**
  - Find with path compression:
    ```
    def find(x):
      if parent[x] != x:
        parent[x] = find(parent[x])  # compress path
      return parent[x]
    ```
  - Union by rank:
    ```
    def union(x, y):
      rx, ry = find(x), find(y)
      if rank[rx] < rank[ry]: rx, ry = ry, rx
      parent[ry] = rx
      if rank[rx] == rank[ry]: rank[rx] += 1
    ```

- **Complexity Analysis**
  - Without optimization: O(n) worst case
  - With path compression: O(n log n)
  - With union by rank: O(n log n)
  - With both: O(n α(n)) ≈ O(n)

- **Applications**
  - Kruskel MST: detect cycles
  - Network connectivity queries
  - Finding connected components
  - Offline dynamic connectivity

---

# 🟨 PHASE C (continued): DYNAMIC PROGRAMMING
## Weeks 10-11 | 30-35 hours | Mastering Optimization via DP

### Phase Goals (DP Focus)

**Learning Outcomes:**
- Recognize overlapping subproblems and optimal substructure
- Master top-down (memoization) and bottom-up (tabulation) approaches
- Solve 1D, 2D, and sequence-based DP problems
- Apply DP to trees, DAGs, and subsets
- Optimize DP using space and time reduction techniques

---

## 📌 WEEK 10: DYNAMIC PROGRAMMING I - FUNDAMENTALS

### Weekly Goal
Master DP fundamentals from recursion + memoization to tabulation, solving 1D, 2D, and sequence problems.

### Weekly Outcomes
- Identify overlapping subproblems and optimal substructure
- Implement top-down and bottom-up DP
- Solve knapsack family problems
- Master grid and edit distance problems
- Apply DP to sequences

### Summary
Dynamic programming is a powerful optimization technique. This week teaches the mindset: break into subproblems, cache results, build up solution. Students learn the fundamental patterns that apply across hundreds of problems.

---

### 📅 DAY 1: DP AS RECURSION + MEMOIZATION | 90 min

> 💡 **One-Minute Intuition:** *Dynamic programming is remembering the past so you don't repeat work. Memoization is top-down (recursive with cache); Tabulation is bottom-up (filling an array iteratively).*
> 🎯 **Governing Invariant:** *Optimal substructure: the optimal solution to the problem contains optimal solutions to its subproblems.*

**Topics:**
- **Overlapping Subproblems Concept**
  - Same subproblem solved repeatedly in recursion
  - Example: Fibonacci
    - fib(5) = fib(4) + fib(3)
    - fib(4) = fib(3) + fib(2)
    - fib(3) computed multiple times
  - Exponential time without caching

- **Optimal Substructure**
  - Optimal solution contains optimal solutions to subproblems
  - Example: max subarray = max of subarrays ending at each position
  - Allows recursive formulation

- **Memoization (Top-Down DP)**
  - Check cache first before computing
  - If cached: return immediately
  - Else: compute, store in cache, return
  - Dramatically reduces time (exponential to polynomial)

- **Fibonacci with Memoization**
  - memo[n] = fib(n) result
  - Base: memo[0]=0, memo[1]=1
  - Recursive: if n in memo return memo[n], else compute
  - Time: O(n) instead of O(2^n)

- **Top-Down DP (Memoization)**
  - Start with full problem
  - Recurse on subproblems
  - Cache results
  - Natural from problem structure
  - Can be inefficient if not all subproblems needed

- **Bottom-Up DP (Tabulation)**
  - Solve small problems first
  - Build up to full problem
  - No recursion, just iteration
  - More efficient (fewer function calls)
  - Need to identify order of computation

- **Recursive vs Iterative**
  - Recursive: cleaner code, intuitive
  - Iterative: faster (less overhead)
  - Choose based on problem and preference

- **DP Table & State Definition**
  - State: what does each cell represent?
  - Transitions: how to compute from other cells?
  - Base case: what are simplest subproblems?
  - Answer: which cell contains solution?

- **Example: Climbing Stairs**
  - Problem: climb n stairs, can take 1 or 2 steps per move
  - State: ways[i] = number of ways to reach stair i
  - Base: ways[0]=1, ways[1]=1
  - Transition: ways[i] = ways[i-1] + ways[i-2]
  - Answer: ways[n]

---

### 📅 DAY 2: 1D DP & KNAPSACK FAMILY | 120 min

> 💡 **One-Minute Intuition:** *Transitions depend only on the last few states. Optimize space from O(N) to O(1) by storing only the previous two variables.*
> 🎯 **Governing Invariant:** *dp[i] contains the optimal answer for prefix [0 ... i], computed once and never altered.*

**Topics:**
- **1D DP Patterns**
  - Array dp[i] representing answer for problem of size i
  - Transition: dp[i] depends on dp[j] for j < i
  - Time: O(n), Space: O(n) or O(1) if optimizable

- **Climbing Stairs Variants**
  - Basic: ways to reach stair n taking 1 or 2 steps
  - With cost: minimum cost to reach stair n
  - With constraints: can't take consecutive 2-step moves
  - General: given step sizes, compute answer

- **House Robber (Non-Adjacent Sum)**
  - Given array of house values, rob non-adjacent houses
  - Maximize: rob[i] = max(rob[i-1], rob[i-2] + arr[i])
  - Intuition: at each house, either rob it or skip
  - Time: O(n), Space: O(1) optimized

- **House Robber II (Circular)**
  - Houses in circle: can't rob first and last together
  - Solution: max(rob excluding first, rob excluding last)

- **Coin Change**
  - Problem: minimum coins to make amount
  - State: dp[i] = min coins for amount i
  - Transition: dp[i] = min(dp[i-coin] + 1 for each coin)
  - Time: O(amount × coins)

- **Coin Change II (Number of Ways)**
  - Count ways to make amount
  - Different DP: dp[i] = number of ways for amount i
  - Transition: dp[i] += dp[i-coin] for each coin
  - Careful: order matters (different from permutations)

- **0/1 Knapsack (Single Item)**
  - Given items with weight and value, capacity W
  - Maximize value without exceeding weight
  - Classic DP problem
  - dp[i][w] = max value with first i items and weight w
  - Transition: take or skip item
  - Time: O(n × W), Space: O(W) optimized

- **Unbounded Knapsack (Infinite Items)**
  - Each item available unlimited times
  - dp[i] = max value with capacity i
  - Transition: dp[i] = max(dp[i-weight[j]] + value[j] for all items j)
  - Time: O(W × items)

---

### 📅 DAY 3: 2D DP - GRIDS & EDIT DISTANCE | 120 min

> 💡 **One-Minute Intuition:** *Decisions depend on moving right/down or inserting/deleting/replacing characters. The table stores answers to sub-grid or prefix pairs.*
> 🎯 **Governing Invariant:** *dp[i][j] represents optimal cost for substrings word1[0...i-1] and word2[0...j-1].*

**Topics:**
- **2D Grid DP**
  - State: dp[i][j] = answer for cell (i, j)
  - Often: number of ways or minimum cost
  - Transition: combine from previous cells

- **Unique Paths in Grid**
  - Given grid with obstacles, count unique paths from top-left to bottom-right
  - Can move right or down
  - State: dp[i][j] = ways to reach (i, j)
  - Base: dp[0][0] = 1 if no obstacle
  - Transition: dp[i][j] = dp[i-1][j] + dp[i][j-1] if no obstacle
  - Time: O(m × n), Space: O(n) optimized

- **Minimum Path Sum**
  - Given grid with costs, find minimum cost path
  - dp[i][j] = minimum cost to reach (i, j)
  - Transition: dp[i][j] = cost[i][j] + min(dp[i-1][j], dp[i][j-1])

- **Edit Distance (Levenshtein)**
  - Transform word1 to word2 with insert/delete/replace
  - State: dp[i][j] = min edits to transform word1[0..i-1] to word2[0..j-1]
  - Transitions:
    - If characters match: dp[i][j] = dp[i-1][j-1]
    - Else: min(dp[i-1][j], dp[i][j-1], dp[i-1][j-1]) + 1
  - Time: O(m × n)

- **Longest Common Subsequence (LCS)**
  - Longest sequence present in both strings
  - State: dp[i][j] = length of LCS of word1[0..i-1] and word2[0..j-1]
  - Transitions:
    - If match: dp[i][j] = dp[i-1][j-1] + 1
    - Else: dp[i][j] = max(dp[i-1][j], dp[i][j-1])
  - Time: O(m × n)

- **Matrix Chain Multiplication**
  - Given matrices, find optimal order to multiply
  - State: dp[i][j] = min operations to multiply matrices i to j
  - Transition: try all split points
  - Time: O(n³)

- **Space Optimization**
  - 2D DP often reducible to 1D if only previous row needed
  - Save space from O(m × n) to O(n)

---

### 📅 DAY 4: DP ON SEQUENCES | 120 min

> 💡 **One-Minute Intuition:** *Compare characters or numbers along sequences. Longest Increasing Subsequence can be accelerated to O(N log N) using binary search (patience sorting).*
> 🎯 **Governing Invariant:** *tails[k] stores the smallest tail element of all increasing subsequences of length k + 1.*

**Topics:**
- **Longest Increasing Subsequence (LIS)**
  - Find longest subsequence with increasing values
  - O(n²) DP: dp[i] = longest ending at i
    - Transition: dp[i] = max(dp[j] + 1 for all j < i where arr[j] < arr[i])
  - O(n log n) binary search: maintain tail array
  - Time: O(n²) or O(n log n)

- **Longest Decreasing Subsequence**
  - Symmetric to LIS
  - Same approaches apply

- **Maximum Subarray Sum (Kadane)**
  - dp[i] = max sum ending at i
  - Transition: dp[i] = max(arr[i], dp[i-1] + arr[i])
  - Answer: max(dp[i])

- **Weighted Interval Scheduling**
  - Intervals with weights, select non-overlapping to maximize weight
  - Sort by end time
  - dp[i] = max weight using intervals up to i
  - Transition: include i or exclude i
  - Find previous compatible interval via binary search
  - Time: O(n log n)

- **Distinct Subsequences**
  - Count number of distinct subsequences
  - State: dp[i][j] = distinct subsequences of str1[0..i] using str2[0..j]

- **Delete Minimum Characters to Make Palindrome**
  - Make string palindrome by deleting minimum characters
  - Related to LCS with reverse string
- Shortest supersequence containing two strings

---

### 📅 DAY 5 (OPTIONAL): STORY-DRIVEN DP | 90 min

> 💡 **One-Minute Intuition:** *Translate word problems (stocks, house robber variants, job scheduling) into clear state machines with finite states and allowed transitions.*
> 🎯 **Governing Invariant:** *State machine transitions exhaustively cover all mutually exclusive choices at time step t.*

**Topics:**
- **Problem Interpretation**
  - Complex DP problems often have story/real-world context
  - Key: translate story into state and transitions
  - Example: text justification, blackjack, etc.

- **Text Justification**
  - Format text with width constraint
  - Minimize "badness" (wasted space penalty)
  - DP: dp[i] = min badness for words 0..i
  - Transition: try all ending positions for current line

- **State Design Principles**
  - State should capture: what matters for future decisions?
  - Example: in activity scheduling, only finish time matters
  - Example: in coin change, only remaining amount matters
  - Careful: too specific → huge state space; too general → can't recover answer

---

## 📌 WEEK 11: DYNAMIC PROGRAMMING II - TREES, DAGS & ADVANCED

### Weekly Goal
Extend DP to more complex structures. Master tree DP, DAG DP, bitmask DP, and advanced patterns.

### Weekly Outcomes
- Solve tree DP problems (diameter, maximum independent set)
- Apply DP to DAGs (longest path)
- Solve bitmask DP problems (TSP, subset selection)
- Optimize DP using state compression

### Summary
DP is incredibly powerful. This week extends basic patterns to more complex structures. Students learn when to apply DP, how to design states for different problems, and when to combine DP with other techniques.

---

### 📅 DAY 1: DP ON TREES | 120 min

> 💡 **One-Minute Intuition:** *Compute DP values bottom-up from leaf nodes to root. Each subtree reports its best outcome to its parent node.*
> 🎯 **Governing Invariant:** *When processing node u, DP values for all children in its subtree are completely evaluated.*

**Topics:**
- **Tree DP Framework**
  - Solve for each subtree, combine into parent
  - Post-order traversal (solve children before parent)
  - State: what's the answer for this subtree?

- **Maximum Independent Set**
  - Select nodes with no edges between them
  - Maximize value of selected nodes
  - dp[node][0] = max value excluding node
  - dp[node][1] = max value including node
  - Transition: combine children's answers

- **Tree Diameter via DP**
  - Longest path in tree
  - dp[node] = max distance down from node
  - Answer: max(left_depth + right_depth + 1)
  - Time: O(n)

- **Subtree Computation**
  - Simple: sum all nodes in subtree
  - Post-order: solve children, add to node

- **Tree Coloring (K Colors)**
  - Color nodes with K colors, adjacent different
  - dp[node][color] = count of ways
  - Transition: children must use different colors

- **Tree Rerooting (Change Root)**
  - Compute answer when root changes
  - First pass: DP from original root
  - Second pass: reroot and combine

- **Practical Considerations**
  - Space: often work with adjacency list (no explicit table)
  - Time: often O(n) if each node processed once
  - Recursion depth: can hit stack limits for very deep trees

---

### 📅 DAY 2: DP ON DAGS | 120 min

> 💡 **One-Minute Intuition:** *Process vertices in topological order. Because edges are acyclic, states flow in one direction without recursive cycles.*
> 🎯 **Governing Invariant:** *Any state dp[v] is finalized once all predecessor nodes u in u -> v have been evaluated.*

**Topics:**
- **DAG (Directed Acyclic Graph)**
  - Directed graph with no cycles
  - Enables topological ordering
  - DP naturally applies to DAG

- **Longest Path in DAG**
  - No cycles → DP works
  - Topological sort order → compute in order
  - dp[node] = longest path starting at node
  - Transition: max(1 + dp[neighbor] for all neighbors)
  - Time: O(V + E)

- **Shortest Path in DAG with Negative Weights**
  - Bellman-Ford O(VE) needed for general graphs
  - DAG allows O(V + E) via topo sort
  - Process nodes in topo order, relax edges

- **Vertex Weight Sum Paths**
  - Path value = sum of vertex weights (not edge weights)
  - Similar DP but sum vertices instead of edges

- **All Paths in DAG**
  - Count or enumerate paths from s to t
  - DP: dp[node] = number of paths from node to t
  - Transition: sum paths through neighbors

- **Topo Sort Ordering**
  - Critical: must process nodes where all predecessors processed
  - Failure to respect order → wrong answer

- **Longest Path in DAG Applications**
  - Project scheduling: find critical path
  - Game theory: minimax with DAG game state
  - Dependency resolution: find longest dependency chain

---

### 📅 DAY 3: BITMASK & SUBSET DP | 120 min

> 💡 **One-Minute Intuition:** *Represent small sets (size <= 20) as binary integers. Bit 1 << i denotes element i is visited or selected.*
> 🎯 **Governing Invariant:** *Subsets strictly contain fewer set bits than supersets, providing a natural topological evaluation order.*

**Topics:**
- **Bitmask Representation**
  - Set of n elements → bitmask of 2^n states
  - Bit i = 1 if element i in subset
  - Iterate over subsets: 0 to 2^n - 1

- **Subset Enumeration**
  - For each mask: iterate elements to see which included
  - Iterate submasks: clever bit manipulation

- **TSP with DP (Traveling Salesman)**
  - Visit n cities exactly once, minimum cost
  - Naive: O(n!) permutations
  - DP: state = (visited_cities, current_city)
  - dp[mask][last] = min cost visiting cities in mask, ending at last
  - Transition: visit next unvisited city
  - Time: O(2^n × n²)

- **Subset Sum Problems**
  - Count/find subsets with specific sum
  - dp[i] = ways to make sum i
  - Transition: include/exclude elements

- **Maximum Weight Independent Set (Small Graph)**
  - Can use bitmask if vertices few (≤ 20)
  - dp[mask] = max weight with vertices in mask, no edges between
  - Enumerate all masks, check if valid independent set

- **Complexity Analysis**
  - Time: O(2^n × f(n)) where f(n) is work per state
  - Space: O(2^n) for DP table
  - Feasible: n ≤ 20, marginal for n ≤ 25

- **Bitmask Optimization Techniques**
  - Precompute which masks are valid (no edges)
  - Use bit manipulation tricks (popcount, lowbit, etc.)
  - Prune search space early

---

### 📅 DAY 4 (OPTIONAL): STATE COMPRESSION & OPTIMIZATIONS | 90 min

> 💡 **One-Minute Intuition:** *If dp[i][j] only needs row i - 1, discard older rows and alternate between two rows to reduce O(N^2) space to O(N).*
> 🎯 **Governing Invariant:** *Memory buffer stores only the minimal active working state required for the current transition.*

**Topics:**
- **Space Optimization**
  - Sliding window: keep only current and previous states
  - Example: 2D → 1D if only need previous row
  - Saves from O(m × n) to O(n)

- **Dimension Reduction**
  - 3D DP → 2D by observing what matters
  - Example: coin change with denominations → doesn't need 3D

- **Memoization vs Tabulation Trade-off**
  - Memoization: compute only needed states
  - Tabulation: compute all, more cache-friendly
  - Choose based on state space sparsity

- **Pruning in DP**
  - Skip invalid states
  - Early termination if answer found
  - Example: if current cost exceeds best known, prune

---

### 📅 DAY 5 (OPTIONAL): MIXED DP PROBLEMS | 90 min

> 💡 **One-Minute Intuition:** *Combine multiple dimensions (capacities, remaining transactions, cooldowns) into compact state tuples.*
> 🎯 **Governing Invariant:** *Every state tuple (index, capacity, state) maps deterministically to a memoized subproblem result.*

**Topics:**
- **Multi-Concept Problems**
  - Combining DP with other algorithms
  - Example: DP on graph shortest paths
  - Example: DP with greedy choices

- **Recognition & Intuition**
  - Overlapping subproblems → DP candidate
  - Optimal substructure → DP candidate
  - Practice: solve many problems builds intuition

- **Problem Solving Strategy**
  - 1. Define state clearly
  - 2. Identify transitions
  - 3. Determine base cases
  - 4. Implement (bottom-up preferred for efficiency)
  - 5. Optimize space if needed

---

# 🟧 PHASE D: ALGORITHM PARADIGMS
## Weeks 12-13 | 25-30 hours | Greedy, Backtracking, B&B, Analysis

### Phase Goals & Outcomes

**Goals:** Master different algorithm design paradigms and learn when to apply each.

**Learning Outcomes:**
- Design greedy algorithms and prove correctness
- Solve backtracking problems systematically
- Apply branch & bound for optimization
- Analyze amortized complexity
- Choose paradigm appropriate for problem

---

## 📌 WEEK 12: GREEDY ALGORITHMS & PROOFS

### Weekly Goal
Learn greedy algorithm design and when greedy is guaranteed optimal.

### Weekly Outcomes
- Identify when greedy choice property is valid vs when DP/backtracking is required
- Prove correctness using exchange arguments or stays-ahead reasoning
- Solve core interval, scheduling, and coding-compression style greedy problems
- Communicate trade-offs between greedy simplicity and optimality guarantees

### Weekly Topics
- Greedy algorithm template and correctness proofs
- Activity selection and interval problems
- Huffman coding and optimal prefix trees
- Fractional knapsack and scheduling
- Independence-system rules for greedy optimality (optional: the general rulebook explaining why greedy sorting works reliably on problems like scheduling and minimum spanning trees—not required for standard FAANG interviews)

---

### 📅 DAY 1: GREEDY FUNDAMENTALS | 90 min

> 💡 **One-Minute Intuition:** *Make the locally best choice right now and never look back. Works when local choices guarantee global optimality.*
> 🎯 **Governing Invariant:** *Greedy-choice property: a globally optimal solution can always be reached by making a locally optimal choice.*

**Topics:**
- **Greedy Algorithm Concept**
  - Make locally optimal choice at each step
  - Hope it leads to globally optimal solution
  - NOT always optimal (must prove for each problem)

- **When Greedy Works**
  - Problem has optimal substructure
  - Greedy choice property: greedy choice → optimal solution
  - No need to solve subproblems before choosing

- **Greedy Algorithm Template**
  - Sort by some criterion
  - Iterate and greedily select
  - Verify correctness with exchange argument or induction

- **Exchange Argument**
  - Start with optimal solution
  - Replace one element with greedy choice
  - Show result is at least as good
  - Recursively replace all

- **Correctness Proof Strategy**
  - Show problem has greedy choice property
  - Show problem has optimal substructure
  - Prove greedy leaves subproblems of same type
  - Induction completes proof

---

### 📅 DAY 2: ACTIVITY SELECTION & INTERVAL PROBLEMS | 90 min

> 💡 **One-Minute Intuition:** *To schedule the most events in one room, always pick the event that finishes earliest to leave maximum room for future events.*
> 🎯 **Governing Invariant:** *Sorting by earliest end time maximizes the remaining idle time window for subsequent compatible activities.*

**Topics:**
- **Activity Selection**
  - Given activities with start/end times
  - Select maximum number of non-overlapping activities
  - Greedy: sort by finish time, greedily select
  - Exchange argument: if swap, still get same or fewer activities

- **Interval Scheduling Variations**
  - Maximize number of activities: greedy by finish time
  - Maximize weight: different (DP better)
  - Minimize rooms needed: sweep line algorithm

- **Greedy Stays Ahead**
  - Greedy solution finishes before/at optimal
  - So greedy can always accommodate what optimal accommodates
  - Plus potentially more

---

### 📅 DAY 3: HUFFMAN CODING & OPTIMAL TREES | 90 min

> 💡 **One-Minute Intuition:** *Assign shorter bit-codes to frequent characters and longer codes to rare characters. Merging the two lowest-frequency trees repeatedly builds the optimal code.*
> 🎯 **Governing Invariant:** *Greedy merge tree guarantees no code word is a prefix of another (prefix-free property).*

**Topics:**
- **Huffman Coding**
  - Optimal prefix code for character frequencies
  - Greedy: combine two smallest-frequency nodes
  - Build bottom-up tree
  - Assign 0/1 to branches

- **Correctness of Huffman**
  - Exchange argument: swapping subtrees doesn't improve
  - Greedy choice (smallest frequencies) is always safe

---

### 📅 DAY 4: FRACTIONAL KNAPSACK & SCHEDULING | 90 min

> 💡 **One-Minute Intuition:** *Sort items by value-to-weight ratio. Greedily take as much of the highest-density item as possible.*
> 🎯 **Governing Invariant:** *Density ordering guarantees maximum value accumulation per unit capacity consumed.*

**Topics:**
- **Fractional Knapsack**
  - Can take fractions of items
  - Greedy: sort by value/weight ratio
  - Take items in order by ratio
  - Time: O(n log n)

- **Difference from 0/1 Knapsack**
  - 0/1: must take entire item (DP needed)
  - Fractional: can take partial (greedy works)

- **Job Sequencing with Deadlines**
  - Jobs have deadlines and profits
  - Schedule to maximize profit
  - Greedy: sort by profit descending
  - Place each job at latest available slot before deadline

---

### 📅 DAY 5 (OPTIONAL): GREEDY IN SYSTEMS | 90 min

> 💡 **One-Minute Intuition:** *Real-world systems use greedy heuristics for load balancing, cache eviction (LRU/LFU), and packet routing.*
> 🎯 **Governing Invariant:** *Heuristic rules prioritize high-yield local metrics to achieve bounded near-optimal throughput.*

**Topics:**
- **Greedy in Networks**
  - Minimum spanning tree: Kruskal and Prim are greedy
  - Routing protocols: greedy hops

- **Cache Replacement**
  - LRU cache: evict least recently used (greedy temporal heuristic)
  - Not always optimal but good in practice

- **Approximation Algorithms**
  - When optimal is NP-hard, greedy gives approximation
  - Example: set cover (O(log n) approximation)

---

## 📌 WEEK 13: BACKTRACKING & BRANCH & BOUND

### Weekly Goal
Master backtracking for combinatorial problems and branch & bound for optimization.

### Weekly Outcomes
- Build reusable backtracking templates with pruning checkpoints
- Solve canonical search-space problems (N-Queens, Sudoku, permutations/combinations)
- Apply branch-and-bound to optimization variants with clear bounds
- Explain time-space behavior and pruning impact during interviews

### Weekly Topics
- Backtracking template and pruning
- N-queens, sudoku, permutations
- Branch & bound for optimization
- Amortized analysis

---

### 📅 DAY 1: BACKTRACKING FUNDAMENTALS | 90 min

> 💡 **One-Minute Intuition:** *Choose, explore, un-choose. Walk down a decision tree; if you hit a dead end, backtrack by undoing the last choice and trying the next branch.*
> 🎯 **Governing Invariant:** *The mutable state variable is strictly restored to its exact previous state after each recursive exploration branch returns.*

**Topics:**
- **Backtracking Concept**
  - Build solution incrementally
  - At each step: try all valid choices
  - If choice doesn't lead to solution: backtrack
  - Equivalent to DFS on solution tree

- **Backtracking Template**
  - State: current partial solution
  - Choices: next decisions to try
  - Constraints: which choices valid
  - DFS: recursively explore
  - Prune: skip invalid branches

- **State Space Tree**
  - Root: empty solution
  - Internal node: partial solution
  - Leaf: complete solution or pruned node
  - DFS traversal explores tree

---

### 📅 DAY 2: BACKTRACKING PROBLEMS | 120 min

> 💡 **One-Minute Intuition:** *Systematically enumerate combinations or permutations by controlling candidate choices and tracking visited elements.*
> 🎯 **Governing Invariant:** *Candidate generator strictly enforces problem constraints (e.g. no two queens on the same row, column, or diagonal).*

**Topics:**
- **N-Queens Problem**
  - Place n queens on n×n board, no attacks
  - DFS with pruning: place queens column by column
  - Check diagonals and rows

- **Sudoku Solver**
  - Fill grid with digits 1-9
  - Constraints: rows, columns, 3×3 boxes
  - Backtracking: try digits, backtrack if conflict

- **Permutations & Combinations**
  - Generate all permutations: backtracking
  - Generate all combinations: backtracking with skip

- **Word Search**
  - Find word in grid (adjacent cells)
  - DFS with backtracking
  - Mark visited to avoid cycles

- **Maze Solving**
  - Find path from start to exit
  - DFS with backtracking
  - Mark visited cells

---

### 📅 DAY 3: BRANCH & BOUND | 120 min

> 💡 **One-Minute Intuition:** *Estimate the best possible outcome of an entire branch using a heuristic bound. If the best potential outcome is worse than our current best answer, prune the entire branch immediately.*
> 🎯 **Governing Invariant:** *Pruned branches are mathematically guaranteed not to contain a solution better than the best-known candidate.*

**Topics:**
- **Branch & Bound Concept**
  - Systematic search for optimization
  - Branch: explore sub-problem spaces
  - Bound: compute upper/lower bounds
  - Prune: skip branches that can't improve best

- **Best-First Search**
  - Priority queue ordered by bound
  - Process most promising nodes first
  - Often finds good solution early

- **TSP with Branch & Bound**
  - Lower bound: minimum spanning tree
  - Branch: expand tour by adding cities
  - Prune: if partial tour + bound > best, skip

- **Knapsack with Branch & Bound**
  - Upper bound: fractional knapsack value
  - Branch: include/exclude items
  - Prune: if partial + bound ≤ best, skip

---

### 📅 DAY 4: AMORTIZED ANALYSIS | 120 min

> 💡 **One-Minute Intuition:** *An operation might be slow occasionally (like dynamic array resizing), but the average cost per operation across a long sequence of operations is low.*
> 🎯 **Governing Invariant:** *Aggregate total cost of N operations divided by N yields the true amortized bound O(1).*

**Topics:**
- **Amortized Complexity Concept**
  - Average cost over sequence of operations
  - Some operations expensive, many cheap
  - Amortized = total cost / operations

- **Aggregate Analysis**
  - Total cost for n operations
  - Divide by n for amortized cost

- **Accounting Method**
  - Assign cost to operations
  - "Bank account" of future work
  - Show account never goes negative

- **Potential Method**
  - Define potential function on data structure
  - Amortized cost = actual + change in potential
  - Sum amortized costs bounds total actual

- **Dynamic Arrays**
  - Doubling strategy: O(1) amortized append
  - Prove using accounting or potential

- **Self-Adjusting Structures**
  - Splay trees: O(log n) amortized
  - Fibonacci heaps: complex amortized bounds

---

### 📅 DAY 5 (OPTIONAL): MIXED PARADIGM PROBLEMS | 90 min

> 💡 **One-Minute Intuition:** *Blend paradigms: use greedy heuristics to prune backtracking search trees, or dynamic programming to evaluate branch bounds.*
> 🎯 **Governing Invariant:** *Composite algorithms maintain safety invariants from both contributing paradigms.*

**Topics:**
- **Combining Paradigms**
  - Backtracking with pruning (greedy heuristics)
  - Branch & bound with greedy estimates
  - DP for subproblem optimization

---

# 🟪 PHASE E: INTEGRATION & EXTENSIONS
## Weeks 14-15 | 25-30 hours | Specialized Techniques

### Phase Goals & Outcomes

**Goals:** Master specialized techniques and integrate learned concepts.

**Learning Outcomes:**
- Handle matrix and 2D array problems efficiently
- Solve bitwise operation problems
- Apply number theory (GCD, primes, modular arithmetic)
- Solve advanced string problems
- Understand range-query data structures and when they justify extra implementation cost
- Bridge from standalone algorithms to practical interview design problems
- Understand network flow basics

---

## 📌 WEEK 14: MATRICES, BITMASKS & NUMBER THEORY

### Weekly Goal
Master specialized problem domains: matrices, bitwise operations, and number theory.

### Weekly Outcomes
- Solve matrix traversal/transformation problems with boundary-safe logic
- Use bit tricks and bitmasking for subset/state problems efficiently
- Apply GCD, modular arithmetic, and prime-based reasoning in coding tasks
- Choose the right specialized technique under time pressure

### Weekly Topics
- Matrix operations and patterns
- Bitwise operations and tricks
- Number theory: GCD, primes, modular arithmetic
- Applications in competitive programming

---

### 📅 DAY 1: MATRIX OPERATIONS | 90 min

> 💡 **One-Minute Intuition:** *Treat 2D grids as graphs where adjacent cells (r +- 1, c +- 1) are neighbors. Traverse spirally, rotate in-place, or binary search on sorted matrices.*
> 🎯 **Governing Invariant:** *Boundary guards 0 <= r < M and 0 <= c < N prevent index-out-of-bounds exceptions.*

**Topics:**
- **Matrix Rotation (90 degrees)**
  - Clockwise: transpose then reverse each row
  - Counter-clockwise: reverse each row then transpose

- **Matrix Transpose**
  - Swap elements at [i][j] and [j][i]

- **Spiral Traversal**
  - Layer by layer from outside in
  - Track boundaries: top, bottom, left, right

- **Matrix Multiplication**
  - DP for optimal order of matrix products
  - Strassen algorithm for faster multiplication

- **Determinant & Inverse**
  - Gaussian elimination
  - Applications: solving systems of equations

---

### 📅 DAY 2: BITWISE OPERATIONS | 120 min

> 💡 **One-Minute Intuition:** *Computer processors operate directly on 32-bit and 64-bit binary words. Bitwise AND, OR, XOR, and shifts run at single-cycle hardware speed.*
> 🎯 **Governing Invariant:** *x ^ x = 0 (cancellation) and x & (x - 1) clears lowest set bit.*

**Topics:**
- **Basic Operations**
  - AND, OR, XOR, NOT
  - Bit shifts: left (multiply by 2), right (divide by 2)

- **Common Tricks**
  - Check if power of 2: n & (n-1) == 0
  - Check i-th bit: (n >> i) & 1
  - Set i-th bit: n |= (1 << i)
  - Clear i-th bit: n &= ~(1 << i)
  - Toggle i-th bit: n ^= (1 << i)
  - Lowest set bit: n & -n

- **Subset Enumeration**
  - For each submask: mask = (mask - 1) & original_mask

- **Gray Code**
  - Binary representation with single bit difference
  - Gray = n ^ (n >> 1)

- **Popcount (Count Bits)**
  - Number of 1s in binary representation
  - O(log n) or O(1) with instruction

---

### 📅 DAY 3: NUMBER THEORY BASICS | 90 min

> 💡 **One-Minute Intuition:** *Modular arithmetic acts like clock math. Sieve of Eratosthenes finds all primes up to N in O(N log log N) by crossing out multiples.*
> 🎯 **Governing Invariant:** *(A + B) % M = ((A % M) + (B % M)) % M; every composite number n has a prime factor <= sqrt(n).*

**Topics:**
- **GCD & LCM**
  - Euclidean algorithm: O(log min(a,b))
  - LCM = a×b / GCD(a,b)

- **Prime Numbers**
  - Sieve of Eratosthenes: find all primes up to n in O(n log log n)
  - Prime checking: trial division up to sqrt(n)

- **Modular Arithmetic**
  - (a + b) mod m = ((a mod m) + (b mod m)) mod m
  - (a × b) mod m = ((a mod m) × (b mod m)) mod m
  - Modular inverse: find x such that (a × x) ≡ 1 (mod m)

- **Fermat's Little Theorem**
  - If p prime and gcd(a,p)=1, then a^(p-1) ≡ 1 (mod p)
  - Application: modular exponentiation

- **Applications**
  - Hashing (mod large prime)
  - Random number generation
  - Cryptography

---

### 📅 DAY 4: ADVANCED STRING PROBLEMS | 120 min

> 💡 **One-Minute Intuition:** *A Trie shares common prefixes across thousands of strings; Rolling Hash evaluates substring equality in O(1) average time.*
> 🎯 **Governing Invariant:** *Trie depth equals string length; each node path represents a unique prefix.*

**Topics:**
- **KMP (Knuth-Morris-Pratt)**
  - Pattern matching in O(n + m)
  - Build failure function
  - Applications: string matching, period detection

- **Suffix Arrays & Trees**
  - Build in O(n log^2 n) or O(n) with DC3
  - Answer range min queries for LCP
  - Applications: longest repeated substring, multiple pattern search

- **Trie (Prefix Tree)**
  - Build in O(n × m) where m = word length
  - Auto-complete, spell checking
  - Compressed trie (radix tree) for space efficiency

- **Radix Sorting for Strings & Integers**
  - LSD radix sort for fixed-length keys
  - MSD radix sort / 3-way string quicksort for variable-length strings
  - Beats comparison-sorting lower bounds when key structure is exploitable
  - Trade-offs: alphabet size, stability, auxiliary memory, and implementation complexity

- **Aho-Corasick Algorithm**
  - Multi-pattern matching
  - Combine AC automaton with failure functions
  - Time: O(n + m + z) where z = matches

---

### 📅 DAY 5 (OPTIONAL): NUMBER THEORY DEPTH & ADVANCED | 90 min

> 💡 **One-Minute Intuition:** *Compute modular inverse via Fermat's Little Theorem: A^(M-2) % M when M is prime. Enables fast combinations nCr % M.*
> 🎯 **Governing Invariant:** *Precomputed factorials allow O(1) combinatorial queries modulo prime M.*

**Topics:**
- **Euler's Totient Function**
  - Count numbers coprime to n
  - φ(n) = n × ∏(1 - 1/p) for all prime p dividing n

- **Chinese Remainder Theorem**
  - Solve system of congruences
  - Applications: combining results modulo different primes

---

## 📌 WEEK 15: ADVANCED STRINGS, RANGE QUERIES & NETWORK FLOW

### Weekly Goal
Master advanced string algorithms, range-query data structures, and core flow concepts that round out upper-tier interview preparation.

### Weekly Outcomes
- Apply Z/KMP/suffix-based ideas for advanced string matching problems
- Solve range query/update tasks with segment tree or Fenwick tree
- Understand max-flow foundations and map flow to matching/cut formulations
- Recognize when design-heavy data-structure questions require combining multiple primitives
- Explain where advanced strings and flow appear in interview-style variants

### Weekly Topics
- Z-algorithm and string matching
- Segment trees and range queries
- Network flow basics and algorithms
- Design patterns and real-world applications

---

### 📅 DAY 1: Z-ALGORITHM & ADVANCED STRING MATCHING | 120 min

> 💡 **One-Minute Intuition:** *Compute the longest common prefix between string S and all its suffixes in linear time using a sliding match window.*
> 🎯 **Governing Invariant:** *Active segment [L, R] maintains the rightmost substring matching a prefix of S.*

**Topics:**
- **Z-Algorithm**
  - Compute Z-array: longest substring matching prefix
  - O(n) string matching
  - Find all pattern occurrences in O(n + m)

- **Z-Array Construction**
  - Use "window" of known matches
  - Avoid recomputing matches already known

- **Applications**
  - String matching
  - Periodic string detection
  - Longest repeating substring

- **Comparison with KMP**
  - Z-algorithm: forward direction
  - KMP: failure function approach
  - Both O(n) but different philosophy

---

### 📅 DAY 2: SEGMENT TREES & RANGE QUERIES | 120 min

> 💡 **One-Minute Intuition:** *A binary tree where each node stores an aggregate (sum, min, max) of an array interval. Point updates and range queries execute in O(log N).*
> 🎯 **Governing Invariant:** *Tree node represents interval [l, r]; left child covers [l, mid] and right child covers [mid + 1, r].*

**Topics:**
- **Segment Tree Concept**
  - Binary tree for range queries
  - Build in O(n)
  - Query/update in O(log n)

- **Range Sum Query**
  - Query: sum of range [L, R] in O(log n)
  - Update: change element in O(log n)

- **Range Minimum Query**
  - Similar structure for min/max

- **Lazy Propagation**
  - Range updates in O(log n)
  - Defer updates until needed
  - Complex but powerful

- **Fenwick Tree (Binary Indexed Tree)**
  - Alternative to segment tree
  - Simpler implementation
  - Same O(log n) operations

- **When Range Structures Are Worth It**
  - Prefer prefix sums when data is static and only range-sum queries matter
  - Prefer Fenwick tree for simpler point-update + prefix/range-sum workflows
  - Prefer segment tree when combining different range queries or lazy range updates
  - Interview guidance: understand trade-offs even if full lazy propagation is treated as stretch material

---

### 📅 DAY 3: NETWORK FLOW BASICS | 120 min

> 💡 **One-Minute Intuition:** *Water flowing through pipes with capacities. Edmonds-Karp repeatedly pushes flow along the shortest augmenting path found by BFS.*
> 🎯 **Governing Invariant:** *Capacity constraint: flow on edge <= capacity; Conservation: incoming flow equals outgoing flow for all non-terminal nodes.*

**Topics:**
- **Flow Network Concept**
  - Directed graph with capacities
  - Source and sink nodes
  - Conservation of flow (flow in = flow out)

- **Maximum Flow Problem**
  - Find maximum total flow from source to sink
  - Subject to capacity constraints

- **Ford-Fulkerson Algorithm**
  - Augmenting path: path with available capacity
  - While augmenting path exists: send flow, update residual capacities
  - Time: O(E × |maximum flow|) - can be slow

- **Edmonds-Karp Algorithm**
  - Use BFS for augmenting path (shortest path)
  - Time: O(V × E²)

- **Dinic's Algorithm**
  - Level graph and blocking flow
  - Time: O(V² × E)

- **Min-Cost Max-Flow**
  - Find flow that minimizes cost
  - Applications: transportation, scheduling

---

### 📅 DAY 4: NETWORK FLOW APPLICATIONS | 90 min

> 💡 **One-Minute Intuition:** *Max-Flow Min-Cut theorem: the maximum flow passing through a network equals the minimum capacity of edges whose removal disconnects source from sink.*
> 🎯 **Governing Invariant:** *Minimum cut partitions vertices into S and T, identifying bottlenecks in bipartite matching or project selection.*

**Topics:**
- **Bipartite Matching**
  - Maximum matching in bipartite graph
  - Reduce to max flow (source → left nodes → right nodes → sink)

- **Assignment Problem**
  - Assign workers to jobs optimally
  - Min-cost max-flow

- **Circulation Problems**
  - Flow with lower and upper bounds on edges

---

### 📅 DAY 5 (OPTIONAL): DESIGN PATTERNS & COMPANY-SPECIFIC EXTENSIONS | 90 min

> 💡 **One-Minute Intuition:** *Connect algorithmic concepts to real-world architectures: rate limiters, token buckets, and distributed task schedulers.*
> 🎯 **Governing Invariant:** *Algorithmic primitives enforce throughput caps and state consistency under high concurrency.*

**Topics:**
- **Data Structure Design Patterns**
  - LRU cache: hash map + doubly linked list for O(1) get/put
  - LFU cache: frequency buckets + hash map trade-offs
  - Median maintenance: two heaps for online statistics
  - Time-based key-value store and other "combine two primitives" interview patterns

- **Company-Specific Extensions**
  - Coordinate compression revisited for sweep-line and range-query problems
  - Geometry algorithms: convex hull, line intersection, point in polygon
  - Randomized algorithms: Monte Carlo vs Las Vegas, fingerprinting, randomized pivoting
  - Guidance: treat these as role-dependent extensions after Weeks 1-15 core mastery

---

# 🟫 PHASE F: ADVANCED DEEP DIVES (Optional)
## Weeks 16-18 | 35-40 hours | Competitive Programming

### Phase Goals

**Goals:** Deep mastery in competitive programming and advanced algorithms.

**Learning Outcomes:**
- Master advanced data structures (skip lists, treaps, link-cut trees)
- Solve geometry and computational problems
- Advanced DP patterns
- Competitive programming techniques

---

## 📌 WEEK 16: ADVANCED DATA STRUCTURES

### Weekly Goal
Study data structures beyond standard libraries.

### Weekly Outcomes
- Understand when advanced structures outperform standard library choices
- Implement or reason about randomized/persistent/dynamic-tree structures
- Evaluate operational complexity and practical implementation risk
- Decide if a problem truly needs advanced DS or simpler alternatives

### Weekly Topics
- Skip lists and treaps
- Link-cut trees for dynamic trees
- Persistent data structures
- Cache-oblivious algorithms

---

### 📅 DAY 1: SKIP LISTS & TREAPS | 120 min

> 💡 **One-Minute Intuition:** *Probabilistic balance. Skip lists use randomized tower heights; Treaps assign random heap priorities to BST nodes so rotations maintain logarithmic balance.*
> 🎯 **Governing Invariant:** *Binary search tree invariant on keys + min-heap invariant on random priorities guarantees expected O(log N) depth.*

**Topics:**
- **Skip Lists**
  - Probabilistic balanced search structure
  - O(log n) expected time for all operations
  - Simpler than red-black trees
  - Good cache locality

- **Treap (Tree + Heap)**
  - Binary search tree ordered by key
  - Heap property on random priority
  - Maintains balance via randomization
  - Rotation-based operations

- **Comparison with RB-Trees**
  - Simpler randomized structures
  - Competitive performance
  - Some problems prefer one or other

---

### 📅 DAY 2: LINK-CUT TREES | 120 min

> 💡 **One-Minute Intuition:** *Maintain a forest of trees undergoing dynamic edge additions and deletions. Splay trees represent preferred paths to enable O(log N) operations.*
> 🎯 **Governing Invariant:** *Access(v) brings node v into the root of an auxiliary splay tree representing the path from root to v.*

**Topics:**
- **Dynamic Tree Problem**
  - Trees that change structure
  - Queries on tree paths
  - Link and cut operations

- **Splay Trees in Link-Cut Trees**
  - Use splay tree internally
  - O(log n) amortized for link/cut/query

- **Applications**
  - Network dynamic connectivity
  - Graph connectivity queries

---

### 📅 DAY 3: PERSISTENT DATA STRUCTURES | 90 min

> 💡 **One-Minute Intuition:** *Never overwrite old nodes. When updating a tree, copy only the path from root to the modified leaf, sharing all untouched branches.*
> 🎯 **Governing Invariant:** *Path copying creates at most O(log N) new nodes per version, preserving full historical queryability.*

**Topics:**
- **Persistent vs Ephemeral**
  - Ephemeral: old version lost on update
  - Persistent: old versions preserved

- **Path Copying**
  - Copy affected nodes on update
  - O(log n) space per update
  - O(log n) time per query

- **Persistent Segment Trees**
  - Query over any historical version in O(log n)

---

### 📅 DAY 4-5: ADVANCED TOPICS | 180 min

> 💡 **One-Minute Intuition:** *Cache-oblivious divide-and-conquer algorithms optimize for unknown L1/L2/L3 cache line sizes without tuning machine-specific parameters.*
> 🎯 **Governing Invariant:** *Recursive subproblem bisection down to cache line thresholds minimizes memory transfer stalls.*

**Topics:**
- **Cache-Oblivious Algorithms**
  - Design without knowing cache parameters
  - Still achieve optimal cache behavior
  - B-trees, transpose algorithms

- **Randomized Data Structures**
  - Hash tables with good worst-case
  - Cuckoo hashing
  - Perfect hashing

---

## 📌 WEEK 17: ADVANCED ALGORITHMS & DP

### Weekly Goal
Master advanced algorithmic techniques used in competitive programming.

### Weekly Outcomes
- Apply advanced DP optimizations where recurrence structure allows
- Solve impartial game setups using Grundy/nimber reasoning
- Use combinatorics tools for counting-heavy interview variants
- Explain optimization validity and constraints clearly

### Weekly Topics
- Advanced DP (convex hull trick, slope optimization)
- Game theory and nimbers
- Combinatorics and counting

---

### 📅 DAY 1: CONVEX HULL TRICK & CHT | 120 min

> 💡 **One-Minute Intuition:** *Optimize 1D dynamic programming transitions of the form dp[i] = min(m_j * x_i + b_j). Maintain the lower envelope of linear functions.*
> 🎯 **Governing Invariant:** *Lines in envelope maintain strictly decreasing slopes and increasing x-intersection coordinates.*

**Topics:**
- **Linear DP Optimization**
  - Some DP recurrences have special structure
  - Naive: O(n²) for computing dp[i] = min(dp[j] + a[i]*b[j])

- **Convex Hull Trick**
  - Geometric interpretation: lines and queries
  - Monotone queries: CHT in O(n)
  - General: CHT with persistent structure

- **Applications**
  - Knapsack optimizations
  - Distance problems
  - Minimize cost problems

---

### 📅 DAY 2: SLOPE TRICK | 120 min

> 💡 **One-Minute Intuition:** *Maintain the inflection points of convex piece-wise linear functions in two priority queues for fast slope-change shifts.*
> 🎯 **Governing Invariant:** *Convexity ensures minimum occurs where the derivative transitions from negative to non-negative.*

**Topics:**
- **Slope Trick Concept**
  - Piecewise linear function minimization
  - Maintain slope changes
  - Efficient DP on weighted trees

---

### 📅 DAY 3: GAME THEORY & NIMBERS | 90 min

> 💡 **One-Minute Intuition:** *Impartial games evaluate to winning or losing positions via the Sprague-Grundy theorem. The combined game state is winning if XOR sum of Grundy values > 0.*
> 🎯 **Governing Invariant:** *A state is losing (P-position) iff its Grundy value equals 0; every move from a P-position leads to an N-position (Grundy > 0).*

**Topics:**
- **Impartial Games**
  - Nim: take stones, last player wins
  - Nim-value (Grundy number) characterizes position
  - XOR of Grundy numbers for multiple games

- **Nimber Arithmetic**
  - Compute Grundy numbers for game states
  - Strategy: move to losing position for opponent

---

### 📅 DAY 4-5: COMBINATORICS & COUNTING | 180 min

> 💡 **One-Minute Intuition:** *Count permutations, combinations, and Catalan sequences modulo 10^9 + 7 using precomputed factorials and modular inverse.*
> 🎯 **Governing Invariant:** *Fermat's Little Theorem inv(A) = A^(MOD - 2) mod MOD provides O(log MOD) modular inverse for prime moduli.*

**Topics:**
- **Counting Techniques**
  - Inclusion-exclusion
  - Burnside's lemma for symmetries
  - Stars and bars

- **Catalan Numbers**
  - Appear in many combinatorial problems
  - C(n) = C(2n, n) / (n+1)
  - Applications: binary trees, parentheses, paths

---

## 📌 WEEK 18: COMPETITIVE PROGRAMMING DEEP DIVE

### Weekly Goal
Master techniques and patterns from competitive programming.

### Weekly Outcomes
- Use meet-in-the-middle and decomposition techniques for hard constraints
- Apply HLD/sqrt decomposition where path/range query patterns demand it
- Recognize when advanced tricks are beneficial vs overengineering
- Build speed and precision under contest-like pressure

### Weekly Topics
- Meet-in-the-middle
- Heavy-light decomposition
- Square root decomposition
- Additional advanced patterns

---

### 📅 DAY 1: MEET-IN-THE-MIDDLE | 120 min

> 💡 **One-Minute Intuition:** *When N is around 40, O(2^N) is too slow but O(2^(N/2)) is fast. Split elements into two equal halves, generate subsets for both, and reconcile with binary search.*
> 🎯 **Governing Invariant:** *Splitting search space in half reduces complexity from 2^40 (~10^12) to 2 * 2^20 (~2 * 10^6).*

**Topics:**
- **Concept**
  - Split problem in half
  - Solve each half
  - Combine results efficiently

- **Subset Sum in O(2^(n/2))**
  - Split n elements into two halves
  - Generate all subset sums for each half
  - Meet in middle to find target sum

- **Applications**
  - Subset matching problems
  - 4-sum and related problems (with hashing)

---

### 📅 DAY 2: SQUARE ROOT DECOMPOSITION | 120 min

> 💡 **One-Minute Intuition:** *Divide an array of size N into blocks of size sqrt(N). Update single elements in O(1) and query ranges across whole blocks in O(sqrt(N)).*
> 🎯 **Governing Invariant:** *Range queries decompose into at most two partial blocks and O(sqrt(N)) full blocks.*

**Topics:**
- **Sqrt Decomposition**
  - Divide array into sqrt(n) blocks
  - Precompute aggregate for each block
  - Query: combine full blocks and partial edges

- **Range Updates**
  - Mark block as needing update
  - Lazy update on individual elements as needed

---

### 📅 DAY 3: HEAVY-LIGHT DECOMPOSITION | 90 min

> 💡 **One-Minute Intuition:** *Decompose a tree into heavy paths based on subtree sizes. Flattening the paths into a continuous array allows Segment Tree queries along tree paths in O(log^2 N).*
> 🎯 **Governing Invariant:** *Any path from a node to the root crosses at most O(log N) light edges.*

**Topics:**
- **Tree Decomposition**
  - Decompose tree into paths
  - Handle queries/updates on tree paths efficiently

- **Applications**
  - Path queries in trees
  - Tree DP on paths

---

### 📅 DAY 4-5: FINAL COMPETITIVE TECHNIQUES | 180 min

> 💡 **One-Minute Intuition:** *Probabilistic filters (Bloom Filters) trade exactness for massive memory savings. Consistent hashing distributes keys evenly across dynamic server clusters.*
> 🎯 **Governing Invariant:** *Bloom filters guarantee zero false negatives; virtual nodes on hash rings prevent server hotspotting.*

**Topics:**
- **Two Pointers on Multiple Dimensions**
- **Monotone Deque Optimization**
- **Math-Based Optimizations**
- **Specialized Data Structures for Specific Problems**

---

# 🔴 PHASE G: MOCK INTERVIEWS & FINAL REVIEW
## Week 19 | 10-12 hours | Interview Preparation

### Phase Goals

**Goals:** Prepare for technical interviews with realistic practice and assessment.

**Learning Outcomes:**
- Perform well under interview conditions
- Communicate solutions clearly
- Handle edge cases and debug
- Improve weak areas

---

## 📌 WEEK 19: MOCK INTERVIEWS & FINAL REVIEW

### Weekly Goal
Conduct mock interviews and identify remaining weak areas.

### Weekly Outcomes
- Complete full mock rounds with clear solution communication
- Diagnose weakness patterns and close high-impact gaps quickly
- Demonstrate reliable complexity explanation and edge-case handling
- Build final interview confidence with repeatable execution routines

### Weekly Topics
- Mock interview sessions
- Weak area diagnosis and targeted practice
- Meta-skills (communication, thinking aloud)
- Final assessment

---

### 📅 DAY 1: MOCK INTERVIEW SESSION A - ARRAYS & STRINGS

> 💡 **One-Minute Intuition:** *Two-pointer opposing convergence and frequency sliding windows under live interview pressure (Trapping Rain Water, Min Window Substring).*
> 🎯 **Governing Invariant:** *Clarify bounds, state brute force baseline, name invariant, trace edge cases before coding.*

**Duration:** 120 minutes

**Problems:**
1. Two-pointer or sliding window variant
   - Example: "Trapping Rain Water II" or "Substring with K Distinct"
   - Tests pattern recognition and implementation

2. Sorting/searching optimization
   - Example: "Merge K Sorted Lists" or "Search in Rotated Sorted Array II"
   - Tests algorithm choice and complexity analysis

3. String manipulation
   - Example: "Valid Parentheses" or "Regular Expression Matching"
   - Tests pattern matching and state machines

**Interview Format:**
- Read and clarify (5 min)
- Discuss approach (5 min)
- Implement (40 min)
- Test and debug (20 min)
- Optimize (20 min)
- Discuss alternatives (10 min)

**Key Skills Tested:**
- Pattern recognition
- Complexity analysis
- Clean implementation
- Communication

---

### 📅 DAY 2: MOCK INTERVIEW SESSION B - TREES & GRAPHS

> 💡 **One-Minute Intuition:** *Tree paths, Lowest Common Ancestor via Binary Lifting, and graph connectivity under time constraints.*
> 🎯 **Governing Invariant:** *Separate tree traversal logic from state accumulation; verify cycle guards on directed graphs.*

**Duration:** 120 minutes

**Problems:**
1. Tree DP + traversal
   - Example: "Diameter of Binary Tree" or "Maximum Path Sum"
   - Combines DFS, DP state, aggregate computation

2. Graph algorithm choice
   - Example: "Number of Islands II" with Union-Find
   - Combines dynamic connectivity, coordinate system

3. BFS/DFS application
   - Example: "Minimum Knight Moves" or "Word Ladder"
   - Combines BFS, state representation, shortest path

---

### 📅 DAY 3: MOCK INTERVIEW SESSION C - DYNAMIC PROGRAMMING & OPTIMIZATION

> 💡 **One-Minute Intuition:** *Dynamic programming state definition, transition formulation, and space optimization under evaluation.*
> 🎯 **Governing Invariant:** *State space must be mutually exclusive and collectively exhaustive; confirm base cases handle empty inputs.*

**Duration:** 120 minutes

**Problems:**
1. DP + greedy choice
   - Example: "Jump Game II" (greedy within DP context)
   - Combines DP formulation, greedy optimization insight

2. DP on graph/grid
   - Example: "Cherry Pickup" or "Maximum Path Sum in Matrix"
   - Combines grid traversal, DP state design, constraint handling

3. DP with constraints
   - Example: "Burst Balloons" or "Remove Boxes"
   - Combines DP decomposition, interval DP, state definition

---

### 📅 DAY 4: MIXED PROBLEM SOLVING

> 💡 **One-Minute Intuition:** *Composite system structures: Monotonic deques for sliding window maximums and doubly-linked hash tables for O(1) LRU caches.*
> 🎯 **Governing Invariant:** *Evict stale nodes before checking capacity; maintain strict node link pointers during structural reordering.*

**Duration:** 90 minutes

**Problems:**
1. Combining multiple patterns
   - Example: "Median of Two Sorted Arrays"
   - Combines binary search, array handling, edge cases

2. System design / algorithmic
   - Example: "Design LRU Cache"
   - Combines data structure choice, efficiency requirements, implementation

---

### 📅 DAY 5: FINAL ASSESSMENT & WEAK AREA DIAGNOSIS

> 💡 **One-Minute Intuition:** *Diagnostic review of personal pattern blind spots, time management, defensive coding assertions, and follow-up communication.*
> 🎯 **Governing Invariant:** *Defensive guard clauses, verified edge dry runs, and active interviewer alignment ensure interview success.*

**Duration:** 90 minutes

**Activities:**
1. Review of previous mock sessions
   - Identify patterns of mistakes
   - Categorize: conceptual gaps, implementation bugs, time pressure

2. Targeted practice
   - Focus on weak areas identified
   - 2-3 problems in specific category
   - Build confidence

3. Personal review plan
   - Map remaining weak spots to weeks/topics
   - Design targeted practice schedule
   - Set goals for continued improvement
  - Classify remaining topics into Must (Weeks 1-15 core), Should (selected Week 15 topics), and Optional (Weeks 16-18 company-specific)

4. Meta-skills practice
   - Asking clarifying questions
   - Thinking aloud effectively
   - Handling "I don't know"
   - Graceful pivot on wrong approach

---

### 📅 DAY 6 (OPTIONAL): INTERVIEW SPECIFIC TIPS & FINAL DRILLS

> 💡 **One-Minute Intuition:** *Polishing communication, verbalizing trade-offs, handling hints gracefully, and negotiating system scale requirements.*
> 🎯 **Governing Invariant:** *Think out loud continuously; validate assumptions before touching the keyboard.*

**Duration:** 90 minutes

**Topics:**
- Handling unknowns gracefully
- Time management in interviews
- Choosing between multiple approaches
- Communicating trade-offs
- Real interview walkthrough

---

## 🎓 CURRICULUM COMPLETE

**Total Content:**
- 19 weeks
- 95+ study days
- 500+ unique topic subtopics
- 235-270 hours of learning
- 20+ data structures
- 15+ algorithm paradigms
- 50+ techniques

**You're Now Ready For:**
- Technical interviews at top companies
- Systems design discussions
- Algorithm competition
- Real-world problem-solving
- Advanced CS courses

**Next Steps:**
1. Complete all daily deliverables
2. Practice problems on LeetCode/HackerRank
3. Review weak areas
4. Do mock interviews
5. Continuous practice and refinement

---

## 📊 CURRICULUM STATISTICS

### Coverage by Phase
| Phase | Weeks | Data Structures | Algorithms | Paradigms | Patterns |
|-------|-------|-----------------|-----------|-----------|----------|
| A | 1-3 | Arrays, Lists, Stacks, Queues, Heaps, Hash Tables | Search, Sort, Hash | Recursion | Fundamentals |
| B | 4-6 | Arrays, Strings | Two-Pointer, Sliding Window, Hashing | Greedy, BS | 50+ Patterns |
| C | 7-11 | Trees, Graphs | DFS/BFS, Shortest Path, MST, DP | Graph, DP | 100+ Patterns |
| D | 12-13 | Trees, Graphs | MST, Greedy, Backtracking, B&B | Greedy, Backtrack, B&B | Analysis |
| E | 14-15 | Specialized Structures, Strings, Flow | Advanced String, Range Query, Network Flow | Integration | Specialized |
| F | 16-18 | Advanced DS, Geometry | Advanced Graph, DP Optimizations, Geometry | Competitive | Advanced |
| G | 19 | - | Interview Problems | Mixed | Problem-Solving |

### Topics Count
- **Data Structures:** 20+ types
- **Algorithm Paradigms:** 15+ paradigms
- **Techniques:** 50+ techniques
- **Problems:** 200+ problem types

---

## 🎓 LEARNING FRAMEWORK

### By Difficulty Level
- ⭐⭐ Easy: 30 days (~Weeks 1-2, select weeks)
- ⭐⭐⭐ Medium: 45 days (~Weeks 3-6, 8-10)
- ⭐⭐⭐⭐ Hard: 25 days (~Weeks 7, 9, 11-13)
- ⭐⭐⭐⭐⭐ Expert: 15 days (~Weeks 14-18)

### Study Methodology
1. **Daily:** 90-120 minute sessions with topics and practice
2. **Weekly:** Integrate topics, solve week-long problems
3. **Monthly:** Mock interviews, comprehensive assessment
4. **Continuous:** Reinforce weak areas, expand practice

### Success Indicators
- [ ] Master all core data structures
- [ ] Recognize patterns within seconds
- [ ] Implement solutions efficiently
- [ ] Explain reasoning clearly
- [ ] Solve novel problems independently

---