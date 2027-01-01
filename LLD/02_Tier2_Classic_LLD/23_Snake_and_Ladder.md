# LLD Problem #23: Snake and Ladder Game (Extensible Board Game Engine)

**Tier:** 🟡 Tier 2 (Classic LLD — State & Strategy Mastery)  
**Problem Family:** 🟡 Family 3 — Stateful Workflow Engine / 🟢 Family 2 — Strategy & Extensible Rules  
**Primary Patterns:** Strategy Pattern, Composite/Visitor Pattern, Factory Method, State Pattern  
**Difficulty:** Medium (Standard Machine Coding Round: 90 - 120 Mins)  
**Asked At:** Flipkart, Amazon, Swiggy, Zepto, Razorpay, Microsoft  

---

## 📌 Problem Statement & Requirements

Your goal is to design a modular, extensible, and thread-safe **Snake and Ladder Game** that supports multiple players, configurable board sizes, pluggable special tiles (both obstacles and boosters), swappable dice strategies, and customizable winning rules.

### 💡 Everyday Analogy: Magnetic Rule Tiles & a Tabletop Referee
Picture a classic wooden board-game track where every square from `1` to `N^2` is numbered sequentially, and players place their tokens just off the starting line at position `0`. Instead of painting snakes and ladders permanently onto the cardboard, you snap **detachable magnetic rule tiles** (`ISpecialCell`) onto specific squares—a snake tile pulls you backward, a ladder or elevator boosts you forward, and a mine knocks you back a fixed number of steps. A **tabletop referee** (`SnakeLadderGameController`) enforces the turn queue, validates the three-sixes penalty, applies the exact-landing rule, and keeps an official podium leaderboard. Meanwhile, the dice cup (`IDiceStrategy`) can hold a fair six-sided die, a crooked die that only shows even numbers, or a rigged test deck during verification.

### Sample Board Configuration Summary (`10 x 10 = 100` Cells)

| Board Zone / Feature | Position / Rule | Effect During a Turn |
| :--- | :--- | :--- |
| **Start Staging Area** | Position `0` (outside grid) | All players begin here before their first roll. |
| **Winning Finish Cell** | Cell `100` (`N^2`) | Requires an **exact landing**; overshooting rolls are ignored and the player stays put. |
| **Snake** (Obstacle) | Head `99` -> Tail `12` | Pulls the player backward to a strictly lower square (`H > T`). |
| **Ladder** (Booster) | Foot `14` -> Top `48` | Lifts the player forward to a strictly higher square (`F < E`). |
| **Elevator / Portal** (Booster) | Start `25` -> Top `85` | Express upward jump across multiple rows of the board. |
| **Mine / Trap** (Obstacle) | Cell `45` (penalty `-10` to `-15`) | Blasts the player backward by a fixed step count, clamped to at least cell `1`. |

### Per-Turn Cell-Effect Resolution Flow

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    Start["🎲 Roll Dice<br/>(Bonus on 6)"] --> SixCheck{"3 Sixes<br/>in a Row?"}
    SixCheck -->|"Yes"| Cancel["🚨 Cancel Turn<br/>Reset to Start"]
    SixCheck -->|"No"| Bounds{"pos + roll<br/><= N^2?"}
    Bounds -->|"No"| Stay["⏸️ Overshoot<br/>Stay in Place"]
    Bounds -->|"Yes"| Move["🚶 Move to<br/>Target Cell"]
    Move --> Special{"Has Special<br/>Tile?"}
    Special -->|"No"| Finish{"At Cell N^2?"}
    Special -->|"Yes"| Apply["⚡ Apply Tile<br/>(ISpecialCell)"]
    Apply --> Finish
    Finish -->|"Yes"| Win["🏆 Record Rank<br/>on Leaderboard"]
    Finish -->|"No"| Queue["🔁 Re-enqueue<br/>Player"]

    style Cancel fill:#ffebee,stroke:#c62828,color:#b71c1c
    style Win fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Apply fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Start fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
```

### Core Requirements

The board must support any configurable `N x N` grid dimension (defaulting to `10 x 10 = 100` cells numbered from `1` to `N^2`). Every player starts outside the board at position `0` and advances toward cell `N^2`, where an exact landing is required to finish.

Special tiles act as either obstacles or boosters attached to individual squares. A **Snake** connects a higher head cell `H` to a lower tail cell `T` (`H > T`), pulling the player downward, while a **Ladder** connects a lower foot `F` to a higher top `E` (`F < E`), carrying the player upward. Beyond the classics, the design accommodates **Elevators** (express upward jumps across several tiers) and **Mines** (fixed backward penalties that clamp at cell `1`). Crucially, each square may host at most one special tile, and the board configuration must reject any combination of tiles that forms an infinite loop or cycle.

Dice rolling is fully pluggable behind a single strategy contract so gameplay rules never care how random numbers are generated. Out of the box, the system should handle a **Standard Fair Die** rolling uniformly in `[1, 6]` (or `[1, D]`), a **Crooked / Biased Die** producing only even values `{2, 4, 6}`, and a **Deterministic Test Die** for repeatable unit testing, while leaving room to add multi-dice combinations later.

Turn execution runs through a round-robin queue for `P` players (`P >= 2`). If a roll would carry a player past `N^2`, the move is ignored under the **Exact Landing Rule** so the player stays on their current square. Rolling a `6` grants a consecutive bonus roll, but rolling **three consecutive sixes** cancels every roll in that turn as an anti-spam penalty and leaves the player back where the turn began. When a player lands on `N^2`, they claim their podium rank (1st, 2nd, 3rd, and so on) on the leaderboard, and the match continues until only one player remains active.

---

## 🎯 6-Phase Architectural Arc

We structure this Low-Level Design using the repository's standardized **6-Phase Architectural Arc**, moving systematically from requirements to production-ready code and extensibility trade-offs.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 18}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    P1["1. Scope & NFRs<br/>N x N, P >= 2,<br/>cycle safety,<br/>thread safety"] --> P2["2. Core Domain<br/>Contracts<br/>ISpecialCell,<br/>IDiceStrategy,<br/>IGameObserver"]
    P2 --> P3["3. Class & State<br/>Modeling<br/>Board, Cell,<br/>Player, Turn<br/>lifecycle"]
    P3 --> P4["4. Patterns &<br/>Concurrency<br/>Strategy, Observer,<br/>Polymorphism,<br/>turn lock"]
    P4 --> P5["5. Idiomatic Code<br/>Commented C#<br/>(.NET 8) & Python<br/>(3.11+)"]
    P5 --> P6["6. Extensibility<br/>Drill<br/>Scale, replays,<br/>idempotency,<br/>moving traps"]

    style P1 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style P2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style P3 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style P4 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style P5 fill:#e0f7fa,stroke:#00838f,color:#006064
    style P6 fill:#fce4ec,stroke:#c2185b,color:#880e4f
```

---

## 🏛️ Architecture & Core Design Patterns

Three core design decisions keep this game engine easy to read, test, and extend under interview follow-ups. First, the **Strategy Pattern** (`IDiceStrategy`) isolates dice-rolling mechanics from the turn loop inside `SnakeLadderGameController`. Because the controller only calls `Roll()`, you can swap a fair six-sided die for a crooked die, a weighted die, or a deterministic queue of pre-recorded rolls in unit tests without changing a single line of gameplay logic.

Second, **polymorphic special cells** (`ISpecialCell`) enforce the Open-Closed Principle (`OCP`). Rather than scattering brittle `switch (cell.Type)` statements across `Board` or the turn engine, every obstacle or booster implements `Apply(int currentPos)` to compute its own destination. When an interviewer asks you to add an `Elevator`, a `Mine`, or a `Wormhole`, you simply write a new class implementing `ISpecialCell` and attach it to a `Cell`—neither `Board` nor `SnakeLadderGameController` needs to be modified.

Third, **Turn Result Encapsulation and the Observer Pattern** (`TurnEvent` and `IGameObserver`) decouple game rules from console output, UI animations, and audit logs. Each turn emits a rich record containing the starting cell, every dice roll, whether the three-sixes penalty fired, the special tile encountered, and the final landing square. That snapshot makes live rendering, replay logs, and automated assertions straightforward.

Finally, because special tiles form a directed graph where a square points to its destination, a bad board configuration such as a snake from `50 -> 20` paired with a ladder from `20 -> 50` would trap players forever in a cascading engine. Running a **3-color Depth-First Search (DFS) cycle check** during board validation guarantees termination: every node is classified as unvisited, currently on the active recursion stack (visiting), or completely explored (visited). Reaching any node already on the active recursion stack proves a directed cycle exists, so the board rejects the invalid layout immediately before a game can start.

> 💭 Thinking Out Loud: "Before I write code, I want to sketch the class boundaries so you can see where change is isolated. `Board` owns the cells and validates that special tiles never form a cycle. `ISpecialCell` lets us add new tiles like mines or elevators without touching `Board` or `GameController`. And `IDiceStrategy` keeps randomness completely replaceable so we can deterministically test tricky cases like three consecutive sixes."

```mermaid
classDiagram
    direction TB

    class GameController {
        -Board _board
        -IDiceStrategy _dice
        -Queue~Player~ _activePlayers
        -List~Player~ _leaderboard
        -IGameObserver _observer
        +PlayTurn() TurnResult
        +IsGameOver() bool
        +GetLeaderboard() IReadOnlyList~Player~
    }

    class Board {
        +int Size
        -Dictionary~int, Cell~ _cells
        +GetCell(int pos) Cell
        +AddSpecialCell(ISpecialCell special) void
        +ValidateNoCycles() void
    }

    class Cell {
        +int Position
        +ISpecialCell? SpecialEffect
        +HasSpecialEffect bool
    }

    class ISpecialCell {
        <<interface>>
        +string Name
        +int Source
        +int Destination
        +Apply(int currentPos) int
    }

    class Snake {
        +int Source
        +int Destination
        +Apply(int currentPos) int
    }

    class Ladder {
        +int Source
        +int Destination
        +Apply(int currentPos) int
    }

    class Mine {
        +int Penalty
        +Apply(int currentPos) int
    }

    class IDiceStrategy {
        <<interface>>
        +Roll() int
        +MaxRoll int
    }

    class StandardFairDice {
        +int Sides
        +Roll() int
    }

    class CrookedDice {
        +Roll() int
    }

    class Player {
        +string Id
        +string Name
        +int Position
        +bool HasFinished
        +UpdatePosition(int newPos) void
    }

    GameController --> Board : manages
    GameController --> IDiceStrategy : rolls
    GameController --> Player : rotates
    Board "1" *-- "many" Cell : contains
    Cell o-- ISpecialCell : optional effect
    ISpecialCell <|.. Snake : implements
    ISpecialCell <|.. Ladder : implements
    ISpecialCell <|.. Mine : implements
    IDiceStrategy <|.. StandardFairDice : implements
    IDiceStrategy <|.. CrookedDice : implements
```

---

## ⚖️ Dual-Language Implementation Parity Notes

Both implementations below are complete and runnable, and they model the same core architecture (`ISpecialCell` / `SpecialCell`, `IDiceStrategy` / `DiceStrategy`, `Board`, `Player`, and `SnakeLadderGameController`). However, there are a few intentional behavioral differences worth noting before you study the code side by side:

| Aspect | C# Implementation (.NET 8 / C# 12) | Python Implementation (Python 3.11+) |
| :--- | :--- | :--- |
| **Special-Cell Resolution** | **Single hop per turn**: `PlayNextTurn` evaluates at most one special tile after the dice roll finishes. | **Cascading `while` loop**: `get_destination` repeatedly follows chained special tiles (with a `visited` guard) until landing on a plain cell. |
| **Controller Concurrency** | **Lock-protected**: wraps `PlayNextTurn()` in `lock (_lock)` so concurrent callers serialize turns safely. | **Single-threaded**: omits a controller lock for concise prototyping; add `threading.Lock` before concurrent use. |
| **Dice Strategies Included** | Includes `StandardFairDice`, **`CrookedDice`**, and `DeterministicTestDice`. | Includes `StandardFairDice` and `DeterministicTestDice` (omits `CrookedDice`). |
| **Cycle-Check Timing** | Deferred check: `ValidateNoCycles()` runs once when `SnakeLadderGameController` is constructed. | Eager check: `_validate_no_cycles()` runs inside `add_special_cell()` and rolls back the offending tile on failure. |
| **Observer & Event Log** | Full `IGameObserver` + immutable `TurnEvent` record (`ConsoleGameLogger`). | Direct `print()` logging inside `play_next_turn()` for rapid whiteboard readability. |
| **Boundary Check (Cell `1`)** | `AddSpecialCell` allows `Source >= 1` (`1 .. TotalCells - 1`). | `add_special_cell` requires `start > 1` (`2 .. total_cells - 1`), keeping cell `1` strictly clear. |

---

## 💻 Production-Ready C# Implementation (.NET 8 / C# 12)

> 💭 Thinking Out Loud: "Before diving into the `Board` and cycle-detection code below, here is why I am using a 3-color DFS (`visited` plus `recursionStack`) instead of a single `visited` set: a single set cannot tell the difference between reaching a safe, already-explored destination from two different ladders (a harmless diamond) versus looping back to an ancestor on the current path (a true cycle). Tracking the active call stack catches real loops in `O(V + E)` time and guarantees the board can never hang a game."

```csharp
using System;
using System.Collections.Generic;
using System.Linq;
using System.Security.Cryptography;
using System.Text;

namespace SnakeAndLadder.Design;

// ============================================================================
// 1. DOMAIN MODELS & ENUMS
// ============================================================================

public enum SpecialCellType
{
    Snake,
    Ladder,
    Elevator,
    Mine
}

public sealed class Player
{
    public string Id { get; }
    public string Name { get; }
    public int Position { get; private set; }
    public bool HasFinished { get; private set; }
    public int Rank { get; private set; }

    public Player(string id, string name)
    {
        Id = id ?? throw new ArgumentNullException(nameof(id));
        Name = name ?? throw new ArgumentNullException(nameof(name));
        Position = 0; // Starts outside the board
        HasFinished = false;
        Rank = 0;
    }

    public void MoveTo(int newPosition)
    {
        Position = newPosition;
    }

    public void MarkFinished(int rank)
    {
        HasFinished = true;
        Rank = rank;
    }

    public override string ToString() => $"{Name} (Pos: {Position})";
}

// ============================================================================
// 2. SPECIAL CELLS (Open-Closed Polymorphism)
// ============================================================================

public interface ISpecialCell
{
    SpecialCellType Type { get; }
    string Description { get; }
    int Source { get; }
    int Destination { get; }
    int Apply(int currentPos);
}

public sealed class Snake : ISpecialCell
{
    public SpecialCellType Type => SpecialCellType.Snake;
    public string Description => $"Snake bitten at {Source} -> slides down to {Destination}";
    public int Source { get; }
    public int Destination { get; }

    public Snake(int head, int tail)
    {
        if (head <= tail)
            throw new ArgumentException($"Snake head ({head}) must be strictly higher than tail ({tail}).");
        Source = head;
        Destination = tail;
    }

    public int Apply(int currentPos) => Destination;
}

public sealed class Ladder : ISpecialCell
{
    public SpecialCellType Type => SpecialCellType.Ladder;
    public string Description => $"Ladder climbed from {Source} -> climbs up to {Destination}";
    public int Source { get; }
    public int Destination { get; }

    public Ladder(int foot, int top)
    {
        if (foot >= top)
            throw new ArgumentException($"Ladder foot ({foot}) must be strictly lower than top ({top}).");
        Source = foot;
        Destination = top;
    }

    public int Apply(int currentPos) => Destination;
}

public sealed class Elevator : ISpecialCell
{
    public SpecialCellType Type => SpecialCellType.Elevator;
    public string Description => $"Elevator express ride from {Source} -> boosts up to {Destination}";
    public int Source { get; }
    public int Destination { get; }

    public Elevator(int source, int destination)
    {
        if (source >= destination)
            throw new ArgumentException("Elevator must transport player upward.");
        Source = source;
        Destination = destination;
    }

    public int Apply(int currentPos) => Destination;
}

public sealed class Mine : ISpecialCell
{
    public SpecialCellType Type => SpecialCellType.Mine;
    public string Description => $"Landmine triggered at {Source} -> blasts back {Penalty} spaces to {Destination}";
    public int Source { get; }
    public int Destination => Math.Max(1, Source - Penalty);
    public int Penalty { get; }

    public Mine(int position, int penalty)
    {
        if (penalty <= 0)
            throw new ArgumentException("Mine penalty must be positive.");
        Source = position;
        Penalty = penalty;
    }

    public int Apply(int currentPos) => Destination;
}

// ============================================================================
// 3. BOARD & CELL ABSTRACTION
// ============================================================================

public sealed class Cell
{
    public int Number { get; }
    public ISpecialCell? SpecialEffect { get; private set; }

    public bool HasSpecialEffect => SpecialEffect != null;

    public Cell(int number)
    {
        Number = number;
    }

    public void SetSpecialEffect(ISpecialCell effect)
    {
        if (effect.Source != Number)
            throw new InvalidOperationException($"Cannot attach special effect from cell {effect.Source} to cell {Number}.");
        SpecialEffect = effect;
    }
}

public sealed class Board
{
    public int TotalCells { get; }
    private readonly Dictionary<int, Cell> _cells = new();

    public Board(int dimension = 10)
    {
        if (dimension < 3)
            throw new ArgumentException("Board dimension must be at least 3x3.");

        TotalCells = dimension * dimension;
        for (int i = 1; i <= TotalCells; i++)
        {
            _cells[i] = new Cell(i);
        }
    }

    public Cell GetCell(int position)
    {
        if (position < 1 || position > TotalCells)
            throw new ArgumentOutOfRangeException(nameof(position), $"Position {position} is outside board boundaries [1, {TotalCells}].");
        return _cells[position];
    }

    public void AddSpecialCell(ISpecialCell effect)
    {
        // Guardrail: special tiles cannot sit on the winning square (would prevent finishing)
        // or outside the board boundaries. Note: C# allows cell 1; Python restricts to > 1.
        if (effect.Source < 1 || effect.Source >= TotalCells)
            throw new ArgumentOutOfRangeException(nameof(effect), "Special cell source cannot be outside board or on the final winning cell.");
        if (effect.Destination < 1 || effect.Destination > TotalCells)
            throw new ArgumentOutOfRangeException(nameof(effect), "Special cell destination must be inside the board.");

        var cell = GetCell(effect.Source);
        // Invariant: at most one special effect may occupy a single cell.
        if (cell.HasSpecialEffect)
            throw new InvalidOperationException($"Cell {effect.Source} already has an obstacle/booster attached.");

        cell.SetSpecialEffect(effect);
    }

    /// <summary>
    /// Validates that no directed cycle exists between special cells (e.g., Snake 50->20 and Ladder 20->50).
    /// Runs in O(V + E) using 3-color DFS: unvisited, in current recursionStack (gray), fully explored (black).
    /// </summary>
    public void ValidateNoCycles()
    {
        var visited = new HashSet<int>();        // Black + Gray: nodes we have already entered
        var recursionStack = new HashSet<int>(); // Gray: nodes strictly on the active DFS path

        foreach (var (pos, cell) in _cells)
        {
            if (cell.HasSpecialEffect && !visited.Contains(pos))
            {
                if (HasCycleDfs(pos, visited, recursionStack))
                {
                    throw new InvalidOperationException($"Detected infinite loop / cycle in board configuration originating from cell {pos}!");
                }
            }
        }
    }

    private bool HasCycleDfs(int current, HashSet<int> visited, HashSet<int> stack)
    {
        visited.Add(current);
        stack.Add(current); // Mark node as active ("gray") on the current path

        if (_cells.TryGetValue(current, out var cell) && cell.HasSpecialEffect)
        {
            int next = cell.SpecialEffect!.Destination;
            if (!visited.Contains(next))
            {
                if (HasCycleDfs(next, visited, stack)) return true;
            }
            else if (stack.Contains(next))
            {
                // Back-edge to an ancestor on the active recursion stack proves a cycle exists.
                return true;
            }
        }

        // Done exploring all outgoing edges: demote node from active stack ("gray") to finished ("black").
        stack.Remove(current);
        return false;
    }
}

// ============================================================================
// 4. DICE STRATEGIES (Strategy Pattern)
// ============================================================================

public interface IDiceStrategy
{
    int Roll();
    int MaxRoll { get; }
    string Name { get; }
}

public sealed class StandardFairDice : IDiceStrategy
{
    private readonly int _sides;
    public int MaxRoll => _sides;
    public string Name => $"Standard Fair Dice (1-{_sides})";

    public StandardFairDice(int sides = 6)
    {
        if (sides < 2) throw new ArgumentException("Dice must have at least 2 sides.");
        _sides = sides;
    }

    public int Roll() => RandomNumberGenerator.GetInt32(1, _sides + 1);
}

public sealed class CrookedDice : IDiceStrategy
{
    public int MaxRoll => 6;
    public string Name => "Crooked Dice (Even numbers only: 2, 4, 6)";

    public int Roll()
    {
        int[] evens = [2, 4, 6];
        return evens[RandomNumberGenerator.GetInt32(0, evens.Length)];
    }
}

public sealed class DeterministicTestDice : IDiceStrategy
{
    private readonly Queue<int> _predefinedRolls;
    public int MaxRoll => 6;
    public string Name => "Deterministic Test Rig Dice";

    public DeterministicTestDice(IEnumerable<int> rolls)
    {
        _predefinedRolls = new Queue<int>(rolls);
    }

    public int Roll()
    {
        if (_predefinedRolls.Count == 0) return 1;
        return _predefinedRolls.Dequeue();
    }
}

// ============================================================================
// 5. TURN AUDIT & OBSERVABILITY
// ============================================================================

public sealed record TurnEvent(
    string PlayerName,
    int StartPosition,
    IReadOnlyList<int> Rolls,
    bool ThreeSixesCancelled,
    int IntermediatePosition,
    ISpecialCell? SpecialEncountered,
    int FinalPosition,
    bool Won
);

public interface IGameObserver
{
    void OnTurnExecuted(TurnEvent turnEvent);
    void OnPlayerFinished(Player player, int rank);
    void OnGameCompleted(IReadOnlyList<Player> leaderboard);
}

public sealed class ConsoleGameLogger : IGameObserver
{
    public void OnTurnExecuted(TurnEvent evt)
    {
        var sb = new StringBuilder();
        sb.Append($"🎲 [{evt.PlayerName}] Rolls: [{string.Join(", ", evt.Rolls)}]");

        if (evt.ThreeSixesCancelled)
        {
            sb.Append(" 🚨 3 CONSECUTIVE 6s! Turn cancelled & reset to start position.");
            Console.WriteLine(sb.ToString());
            return;
        }

        sb.Append($" | Moved {evt.StartPosition} -> {evt.IntermediatePosition}");

        if (evt.SpecialEncountered != null)
        {
            sb.Append($" | ⚡ {evt.SpecialEncountered.Description}");
        }

        sb.Append($" | Final: Cell {evt.FinalPosition}");

        if (evt.Won)
        {
            sb.Append(" 🏆 FINISHED!");
        }

        Console.WriteLine(sb.ToString());
    }

    public void OnPlayerFinished(Player player, int rank)
    {
        Console.WriteLine($"🏅 Player '{player.Name}' secured Rank #{rank}!");
    }

    public void OnGameCompleted(IReadOnlyList<Player> leaderboard)
    {
        Console.WriteLine("\n==========================================");
        Console.WriteLine("🏁 GAME OVER! FINAL LEADERBOARD:");
        Console.WriteLine("==========================================");
        for (int i = 0; i < leaderboard.Count; i++)
        {
            Console.WriteLine($"  Rank {i + 1}: {leaderboard[i].Name}");
        }
        Console.WriteLine("==========================================\n");
    }
}

// ============================================================================
// 6. GAME CONTROLLER (Workflow Engine)
// ============================================================================

public sealed class SnakeLadderGameController
{
    private readonly Board _board;
    private readonly IDiceStrategy _dice;
    private readonly Queue<Player> _activeTurnQueue;
    private readonly List<Player> _leaderboard = new();
    private readonly IGameObserver _observer;
    private readonly object _lock = new();

    public int TotalCells => _board.TotalCells;
    public bool IsGameOver => _activeTurnQueue.Count <= 1; // Ends when at most 1 player left
    public IReadOnlyList<Player> Leaderboard => _leaderboard.AsReadOnly();

    public SnakeLadderGameController(
        Board board,
        IEnumerable<Player> players,
        IDiceStrategy dice,
        IGameObserver observer)
    {
        _board = board ?? throw new ArgumentNullException(nameof(board));
        _dice = dice ?? throw new ArgumentNullException(nameof(dice));
        _observer = observer ?? throw new ArgumentNullException(nameof(observer));

        var playerList = players?.ToList() ?? throw new ArgumentNullException(nameof(players));
        if (playerList.Count < 2)
            throw new ArgumentException("At least 2 players are required to play Snake and Ladder.");

        _activeTurnQueue = new Queue<Player>(playerList);
        _board.ValidateNoCycles();
    }

    /// <summary>
    /// Executes a single atomic player turn with support for 6s bonus, 3-consecutive-6s penalty,
    /// overshoot rules, and special cell resolution.
    /// </summary>
    public TurnEvent? PlayNextTurn()
    {
        // Concurrency invariant: serialize turn execution so queue order, dice rolls,
        // player positions, and leaderboard ranks stay atomic under multi-threaded callers.
        lock (_lock)
        {
            if (IsGameOver)
            {
                if (_activeTurnQueue.Count == 1)
                {
                    var lastPlayer = _activeTurnQueue.Dequeue();
                    lastPlayer.MarkFinished(_leaderboard.Count + 1);
                    _leaderboard.Add(lastPlayer);
                    _observer.OnPlayerFinished(lastPlayer, lastPlayer.Rank);
                }
                _observer.OnGameCompleted(_leaderboard);
                return null;
            }

            var player = _activeTurnQueue.Dequeue();
            int startPos = player.Position;
            var rolls = new List<int>();
            int consecutiveSixes = 0;
            int currentPos = startPos;
            ISpecialCell? triggeredSpecial = null;
            bool cancelledDueToThreeSixes = false;

            while (true)
            {
                int roll = _dice.Roll();
                rolls.Add(roll);

                if (roll == 6)
                {
                    consecutiveSixes++;
                    if (consecutiveSixes == 3)
                    {
                        // Anti-spam invariant: three consecutive 6s cancel the entire turn
                        // and restore the player to startPos.
                        cancelledDueToThreeSixes = true;
                        currentPos = startPos;
                        break;
                    }
                }
                else
                {
                    consecutiveSixes = 0;
                }

                // Exact-landing invariant: only advance if the roll stays within [1, TotalCells].
                if (currentPos + roll <= _board.TotalCells)
                {
                    currentPos += roll;
                }
                else
                {
                    // Overshoot rule: move is invalid, player stays in place.
                }

                // Bonus roll only applies when rolling a 6 and not yet at the winning cell.
                if (roll == 6 && currentPos < _board.TotalCells)
                {
                    continue; // Roll again!
                }

                break;
            }

            int intermediatePos = currentPos;

            // Behavioral note (C# vs Python): C# resolves at most a SINGLE special-cell hop per turn.
            // The Python counterpart below loops with a `while` to cascade chained special cells.
            if (!cancelledDueToThreeSixes && currentPos > 0 && currentPos < _board.TotalCells)
            {
                var cell = _board.GetCell(currentPos);
                if (cell.HasSpecialEffect)
                {
                    triggeredSpecial = cell.SpecialEffect;
                    currentPos = triggeredSpecial!.Apply(currentPos);
                }
            }

            player.MoveTo(currentPos);
            bool won = (currentPos == _board.TotalCells);

            if (won)
            {
                int rank = _leaderboard.Count + 1;
                player.MarkFinished(rank);
                _leaderboard.Add(player);
                _observer.OnPlayerFinished(player, rank);
            }
            else
            {
                // Re-enqueue player for next rounds
                _activeTurnQueue.Enqueue(player);
            }

            var turnEvent = new TurnEvent(
                player.Name,
                startPos,
                rolls,
                cancelledDueToThreeSixes,
                intermediatePos,
                triggeredSpecial,
                currentPos,
                won
            );

            _observer.OnTurnExecuted(turnEvent);

            if (IsGameOver)
            {
                if (_activeTurnQueue.Count == 1)
                {
                    var last = _activeTurnQueue.Dequeue();
                    last.MarkFinished(_leaderboard.Count + 1);
                    _leaderboard.Add(last);
                    _observer.OnPlayerFinished(last, last.Rank);
                }
                _observer.OnGameCompleted(_leaderboard);
            }

            return turnEvent;
        }
    }

    public void RunUntilFinished(int maxRounds = 500)
    {
        int round = 0;
        while (!IsGameOver && round < maxRounds)
        {
            PlayNextTurn();
            round++;
        }
    }
}

// ============================================================================
// 7. VERIFICATION DRIVER & SCENARIOS (Program.cs)
// ============================================================================

public static class Program
{
    public static void Main()
    {
        Console.WriteLine("==========================================================");
        Console.WriteLine("🎲 SNAKE & LADDER PRODUCTION ENGINE (C# 12 / .NET 8)");
        Console.WriteLine("==========================================================\n");

        // 1. Setup Board (10x10 = 100 cells)
        var board = new Board(10);

        // Standard Snakes
        board.AddSpecialCell(new Snake(99, 12));
        board.AddSpecialCell(new Snake(95, 56));
        board.AddSpecialCell(new Snake(88, 34));
        board.AddSpecialCell(new Snake(62, 19));
        board.AddSpecialCell(new Snake(36, 6));

        // Standard Ladders
        board.AddSpecialCell(new Ladder(4, 25));
        board.AddSpecialCell(new Ladder(14, 55));
        board.AddSpecialCell(new Ladder(28, 77));
        board.AddSpecialCell(new Ladder(51, 91));
        board.AddSpecialCell(new Ladder(72, 94));

        // Modern Extensibility: Elevator and Landmine
        board.AddSpecialCell(new Elevator(8, 40));
        board.AddSpecialCell(new Mine(45, penalty: 15)); // blasts 45 -> 30

        // 2. Setup Players
        var players = new List<Player>
        {
            new("P1", "Alice"),
            new("P2", "Bob"),
            new("P3", "Charlie"),
            new("P4", "Diana")
        };

        // 3. Setup Strategy & Observer
        var dice = new StandardFairDice(6);
        var logger = new ConsoleGameLogger();
        var game = new SnakeLadderGameController(board, players, dice, logger);

        Console.WriteLine($"Game started with {players.Count} players on {board.TotalCells}-cell board using {dice.Name}.\n");

        // 4. Run Game Loop
        game.RunUntilFinished(maxRounds: 200);

        // 5. Verification of Deterministic Edge Case (3 Consecutive Sixes & Exact Win Overshoot)
        Console.WriteLine("\n--- 🧪 Verifying Edge Cases: 3 Consecutive 6s Penalty ---");
        var testBoard = new Board(5); // 25 cells
        var testPlayers = new List<Player> { new("T1", "Tester1"), new("T2", "Tester2") };
        
        // Feed: 6, 6, 6 (Should cancel!) then Tester2 rolls 4
        var rigDice = new DeterministicTestDice(new[] { 6, 6, 6, 4 });
        var testGame = new SnakeLadderGameController(testBoard, testPlayers, rigDice, logger);

        testGame.PlayNextTurn(); // Tester1 rolls 6, 6, 6 -> cancelled
        testGame.PlayNextTurn(); // Tester2 rolls 4 -> moves 0 -> 4
    }
}
```

---

## 🐍 Production-Ready Python (3.11+) Secondary Implementation

```python
from __future__ import annotations
from abc import ABC, abstractmethod
from collections import deque
from dataclasses import dataclass, field
import random
from typing import Dict, List, Optional, Sequence

# -------------------- Special Cell Abstraction --------------------
class SpecialCell(ABC):
    @property
    @abstractmethod
    def start_cell(self) -> int:
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    def apply(self, current_pos: int) -> tuple[int, str]:
        pass

class Snake(SpecialCell):
    def __init__(self, head: int, tail: int):
        if head <= tail:
            raise ValueError(f"Snake head ({head}) must be strictly higher than tail ({tail}).")
        self._head = head
        self._tail = tail

    @property
    def start_cell(self) -> int:
        return self._head

    @property
    def name(self) -> str:
        return f"Snake [{self._head} -> {self._tail}]"

    def apply(self, current_pos: int) -> tuple[int, str]:
        return self._tail, f"Bitten by Snake! Sliding down to {self._tail}."

class Ladder(SpecialCell):
    def __init__(self, foot: int, top: int):
        if foot >= top:
            raise ValueError(f"Ladder foot ({foot}) must be strictly lower than top ({top}).")
        self._foot = foot
        self._top = top

    @property
    def start_cell(self) -> int:
        return self._foot

    @property
    def name(self) -> str:
        return f"Ladder [{self._foot} -> {self._top}]"

    def apply(self, current_pos: int) -> tuple[int, str]:
        return self._top, f"Climbing Ladder up to {self._top}!"

class Elevator(SpecialCell):
    def __init__(self, start: int, destination: int):
        self._start = start
        self._dest = destination

    @property
    def start_cell(self) -> int:
        return self._start

    @property
    def name(self) -> str:
        return f"Elevator [{self._start} -> {self._dest}]"

    def apply(self, current_pos: int) -> tuple[int, str]:
        return self._dest, f"Riding Elevator to {self._dest}!"

class Mine(SpecialCell):
    def __init__(self, location: int, penalty: int = 10):
        self._location = location
        self._penalty = penalty

    @property
    def start_cell(self) -> int:
        return self._location

    @property
    def name(self) -> str:
        return f"Landmine [{self._location} penalty -{self._penalty}]"

    def apply(self, current_pos: int) -> tuple[int, str]:
        new_pos = max(1, current_pos - self._penalty)
        return new_pos, f"Mine detonated! Blasted back to {new_pos}."

# -------------------- Board & Cycle Detection --------------------
class Board:
    def __init__(self, size: int = 10):
        if size < 3:
            raise ValueError("Board size must be at least 3x3.")
        self.size = size
        self.total_cells = size * size
        self.special_cells: Dict[int, SpecialCell] = {}

    def add_special_cell(self, special: SpecialCell) -> None:
        start = special.start_cell
        # Invariant: keep cell 1 and the winning cell clear of special tiles.
        # Note: C# allows attaching a special tile at cell 1; Python restricts to > 1.
        if start <= 1 or start >= self.total_cells:
            raise ValueError(f"Special cell cannot start at cell 1 or win cell {self.total_cells}.")
        if start in self.special_cells:
            raise ValueError(f"Cell {start} already has a special obstacle.")

        self.special_cells[start] = special
        # Eager validation: immediately detect and roll back any cycle introduced by this tile.
        self._validate_no_cycles()

    def get_destination(self, pos: int) -> tuple[int, List[str]]:
        logs: List[str] = []
        curr = pos
        visited = set()

        # Behavioral note (Python vs C#): unlike C#'s single special-cell hop per turn,
        # Python cascades through chained special tiles via this while-loop.
        # The `visited` set is a defensive guard even though cycle checks run on insertion.
        while curr in self.special_cells:
            if curr in visited:
                break
            visited.add(curr)
            special = self.special_cells[curr]
            next_pos, msg = special.apply(curr)
            logs.append(f"{special.name}: {msg}")
            curr = next_pos

        return curr, logs

    def _validate_no_cycles(self) -> None:
        # 3-color DFS Cycle Check: `visiting` = active recursion stack (gray),
        # `visited` = fully explored safe nodes (black).
        visiting = set()
        visited = set()

        def dfs(node: int) -> bool:
            visiting.add(node)
            if node in self.special_cells:
                nxt, _ = self.special_cells[node].apply(node)
                if nxt in visiting:
                    return True  # Back-edge to an active ancestor proves a cycle!
                if nxt not in visited and dfs(nxt):
                    return True
            visiting.remove(node)
            visited.add(node)
            return False

        for cell in self.special_cells:
            if cell not in visited and dfs(cell):
                # Roll back the offending cell so the board stays in a valid acyclic state.
                del self.special_cells[cell]
                raise ValueError("Adding this special cell creates an infinite loop cycle!")

# -------------------- Dice Strategy Pattern --------------------
# Note: Python omits CrookedDice (present in C#) to keep the prototype concise;
# adding one only requires subclassing DiceStrategy.
class DiceStrategy(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    def roll(self) -> int:
        pass

class StandardFairDice(DiceStrategy):
    def __init__(self, sides: int = 6):
        self.sides = sides

    @property
    def name(self) -> str:
        return f"Fair {self.sides}-Sided Dice"

    def roll(self) -> int:
        return random.randint(1, self.sides)

class DeterministicTestDice(DiceStrategy):
    def __init__(self, sequence: Sequence[int]):
        self._seq = deque(sequence)

    @property
    def name(self) -> str:
        return "Deterministic Test Dice"

    def roll(self) -> int:
        return self._seq.popleft() if self._seq else 1

# -------------------- Player & Game Controller --------------------
class Player:
    def __init__(self, player_id: str, name: str):
        self.id = player_id
        self.name = name
        self.position = 0
        self.has_won = False
        self.rank = 0

class SnakeLadderGameController:
    # Concurrency note: unlike C# (which guards PlayNextTurn with `lock (_lock)`),
    # this Python controller assumes single-threaded execution for simplicity.
    # Wrap play_next_turn in a threading.Lock if calling from multiple threads.
    def __init__(self, board: Board, players: List[Player], dice: DiceStrategy):
        self.board = board
        self.players_queue: deque[Player] = deque(players)
        self.dice = dice
        self.leaderboard: List[Player] = []

    @property
    def is_game_over(self) -> bool:
        return len(self.players_queue) <= 1

    def play_next_turn(self) -> Optional[Player]:
        if self.is_game_over:
            return None

        player = self.players_queue.popleft()
        rolls: List[int] = []

        while True:
            roll = self.dice.roll()
            rolls.append(roll)
            print(f"[{player.name}] Rolled: {roll}")

            if len(rolls) == 3 and all(r == 6 for r in rolls):
                print(f"[{player.name}] 3 consecutive sixes! Turn invalidated.")
                self.players_queue.append(player)
                return player

            if roll != 6 or len(rolls) == 3:
                break

        total_move = sum(rolls)
        target = player.position + total_move

        if target > self.board.total_cells:
            print(f"[{player.name}] Overshot! Needed {self.board.total_cells - player.position}, rolled {total_move}. Turn skipped.")
            self.players_queue.append(player)
            return player

        final_pos, logs = self.board.get_destination(target)
        for log in logs:
            print(f"  {log}")

        player.position = final_pos
        print(f"[{player.name}] Position updated: {player.position}/{self.board.total_cells}")

        if player.position == self.board.total_cells:
            player.has_won = True
            player.rank = len(self.leaderboard) + 1
            self.leaderboard.append(player)
            print(f"🎉 [{player.name}] FINISHED! Rank: #{player.rank}")
        else:
            self.players_queue.append(player)

        return player
```

---

## 🗣️ Senior Interviewer Discussion & Trade-offs (Staff Level)

In a Senior or Staff interview, finishing the working game loop is only half the evaluation. Interviewers next probe how your design holds up under graph cycles, high concurrency, flaky mobile networks, and changing rules. Below is how to reason through each follow-up clearly and concisely.

### 1. Guaranteeing Acyclic Boards (Why 3-Color DFS Works)
Think of the board as a directed graph where every special tile draws a one-way arrow from its starting square to its destination. If a snake sends you from `50 -> 20` and a ladder sends you right back from `20 -> 50`, a cascading turn engine would bounce forever. To prevent that, we run a **3-color Depth-First Search (DFS)** during board validation (`O(V + E)` time and space). Each square is either unvisited, currently sitting on the active recursion stack (gray), or completely explored and proven safe (black). Whenever the search follows an arrow to a gray square already on the current path, we have found a loop and immediately reject the configuration before play begins. Combined with the invariants that cell `N^2` has no obstacle and each square holds at most one special tile, termination of every tile hop is guaranteed.

### 2. Scaling to 100,000 Concurrent Online Rooms
When a product team runs a gamification campaign with tens of thousands of simultaneous matches, holding row locks inside a relational database creates severe contention. Instead, each game session maps cleanly to an **Actor** (such as a Microsoft Orleans Grain or Akka.NET actor). Because an actor processes messages one at a time inside its single-threaded mailbox, every player's turn executes strictly in order with zero cross-thread locks. For crash recovery and multi-node persistence, you can checkpoint the compact turn state into **Redis** using optimistic concurrency (`WATCH` or Lua scripts).

### 3. Handling Duplicate Roll Requests (Idempotency)
Mobile networks routinely retry timed-out HTTP calls. If a player's phone submits a roll twice, the server must not roll the dice a second time. The standard fix is to attach a monotonically increasing `TurnId` (or move sequence number) to every request. When the controller receives a `TurnId` it has already processed, it simply returns the cached `TurnEvent` instead of advancing the game state again.

### 4. Exact-Landing Overshoot & Termination Probability
Interviewers sometimes ask whether requiring an exact landing on cell `100` can deadlock a player sitting at cell `99`. With a fair six-sided die, only a roll of `1` wins from `99`, which has probability `p = 1/6` on each turn. Because the rolls are independent, the number of turns needed follows a geometric distribution with an expected wait of `6` turns (`1 / p`). A player is therefore guaranteed to finish eventually with probability `1`.

### 5. Supporting Moving Obstacles & Dynamic Rules
Suppose the interviewer throws an extensibility curveball: snakes should relocate every five turns. Because our `Board` delegates behavior through `ISpecialCell` on each `Cell` at turn time—rather than pre-computing a static jump table—you can introduce a `BoardModifierService` that swaps `SpecialEffect` references between rounds (and re-runs cycle validation) without modifying the core turn loop in `SnakeLadderGameController`.
