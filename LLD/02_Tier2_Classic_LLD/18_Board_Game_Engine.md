# 18. Extensible Board Game Engine: Command Pattern, O(1) Win Checking & Undo/Redo

> **Problem Scope:** Design an extensible board game engine (demonstrated with `N x N` Tic-Tac-Toe and scalable to Connect Four, Gomoku, or Chess) supporting reversible moves (Command Pattern with Undo/Redo), an `O(1)` score-tracking win detection algorithm, thread-safe turn execution, and turnkey lifecycle management.

---

## Intuitive Hook & Analogy

Imagine running a tournament board game with two simple desk tools: a **chess scorekeeper's ledger** and a set of **tug-of-war counters**. When a player makes a move, a naive engine would photocopy the entire board and stuff the snapshot into a folder so it can "undo" later. Instead, our scorekeeper writes down only a single line of ink—`(row, col, piece)`—in the ledger. To undo a turn, you simply read the last line in reverse and lift that one piece off the board.

For win checking, imagine attaching a tiny tug-of-war counter to every row, every column, and both diagonals. Player `X` pulls the counter one notch to the right (`+1`), and Player `O` pulls it one notch to the left (`-1`). As soon as a player places a piece, you only nudge the two to four counters that pass through that square. If any counter reaches `+N`, `X` owns the entire line; if it hits `-N`, `O` does. You never have to scan the board from corner to corner again.

---

## 🏛️ Phase 1: Requirements & Non-Functional Requirements (NFRs)

Before writing a single class, we lock in both what the game engine must do for players and how it should behave under real-world engineering constraints. In a 45-minute interview, explicitly stating board sizing, undo semantics, and concurrency boundaries up front prevents mid-design surprises and shows architectural maturity.

### Functional Requirements
1. **Dynamic Board Sizing:** Support arbitrary `N x N` boards (for example, standard 3x3, 4x4, or larger `N x N` grids) with strict bounds validation.
2. **Turn-Based Game Play:** Two players (`X` and `O`) alternate turns. Out-of-bounds moves, moves on occupied cells, or moves after the game concludes are rejected with clear domain exceptions.
3. **`O(1)` Win & Draw Evaluation:** Win conditions across any row, column, main diagonal, or anti-diagonal must be evaluated in `O(1)` time after each move, without scanning the `N x N` grid.
4. **Undo / Redo Moves (Command Pattern):** Support multi-step undo and redo operations. Undoing a move reverts the board cell, unwinds the win counters, and restores the turn to the player who made that move. Redoing replays the undone move without wiping out any remaining redo history.
5. **Game State Lifecycle:** Track explicit game states across `InProgress`, `PlayerXWon`, `PlayerOWon`, and `Draw`.

### Non-Functional Requirements
1. **Memory Efficiency (Delta Storage):** Store only the move delta (`O(1)` memory per move) rather than cloning full `N x N` board snapshots on every turn.
2. **Extensibility (Open-Closed Principle):** Isolate win-detection rules behind a pluggable `IWinStrategy` interface and move actions behind `IMoveCommand` so new games (Connect Four, Gomoku, Chess) can be added without rewriting the core engine loop.
3. **Thread Safety:** Guarantee atomic move, undo, and redo execution when the engine is shared across concurrent requests (such as a networked multiplayer room or web service).

---

## 🏛️ Phase 2: Core Domain Contracts

With the requirements locked in, we define the thin interfaces that separate *what the game does* from *how each rule is implemented*. Keeping these contracts small adheres to the Interface Segregation Principle (`SOLID 'I'`): the engine coordinates turns and stacks, `IWinStrategy` focuses solely on counting wins, and `IMoveCommand` knows how to apply and reverse a single move delta.

```csharp
public enum PieceType { X = 1, O = -1 }
public enum GameStatus { InProgress, PlayerXWon, PlayerOWon, Draw }

public interface IMoveCommand
{
    int Row { get; }
    int Col { get; }
    PieceType Piece { get; }
    void Execute();
    void Undo();
}

public interface IWinStrategy
{
    bool RecordMoveAndCheckWin(int row, int col, PieceType piece);
    void UndoMove(int row, int col, PieceType piece);
}

public interface IGameEngine
{
    GameStatus MakeMove(int row, int col);
    bool Undo();
    bool Redo();
}
```

---

## 🏛️ Phase 3: Class & State Modeling

The two diagrams below view our engine from complementary angles. First, the **lifecycle state machine** shows how a match moves from initialization to a terminal result (`PlayerXWon`, `PlayerOWon`, or `Draw`). Once you know the legal state transitions, the **domain class diagram** maps those responsibilities onto concrete classes—showing how `TicTacToeEngine` implements `IGameEngine`, owns the `Board` and `IWinStrategy`, and coordinates reversible `IMoveCommand` entries on its undo and redo stacks.

### Lifecycle State Machine
```mermaid
stateDiagram-v2
    [*] --> InProgress: Game Initialized (Player X Turn)
    InProgress --> InProgress: Move made (Turn alternates)
    InProgress --> InProgress: Undo / Redo move (Turn restored)
    InProgress --> PlayerXWon: Player X completes row/col/diag
    InProgress --> PlayerOWon: Player O completes row/col/diag
    InProgress --> Draw: N*N moves made with no winner
    PlayerXWon --> [*]
    PlayerOWon --> [*]
    Draw --> [*]
```

### Domain Class Diagram
```mermaid
classDiagram
    direction TB

    class Board {
        +int Size
        -PieceType?[,] _grid
        +IsCellEmpty(int r, int c) bool
        +PlacePiece(int r, int c, PieceType p)
        +RemovePiece(int r, int c)
    }

    class IMoveCommand {
        <<interface>>
        +int Row
        +int Col
        +PieceType Piece
        +Execute()
        +Undo()
    }

    class MoveCommand {
        -Board _board
        -IWinStrategy _winStrategy
        +Execute()
        +Undo()
    }

    class IWinStrategy {
        <<interface>>
        +RecordMoveAndCheckWin(int r, int c, PieceType p) bool
        +UndoMove(int r, int c, PieceType p)
    }

    class O1TicTacToeWinStrategy {
        -int[] _rows
        -int[] _cols
        -int _diag
        -int _antiDiag
        +RecordMoveAndCheckWin(...) bool
        +UndoMove(...)
    }

    class IGameEngine {
        <<interface>>
        +MakeMove(int r, int c) GameStatus
        +Undo() bool
        +Redo() bool
    }

    class TicTacToeEngine {
        -Board _board
        -IWinStrategy _winStrategy
        -Stack~IMoveCommand~ _undoStack
        -Stack~IMoveCommand~ _redoStack
        -object _syncRoot
        +MakeMove(int r, int c) GameStatus
        +Undo() bool
        +Redo() bool
    }

    IGameEngine <|.. TicTacToeEngine
    IMoveCommand <|.. MoveCommand
    IWinStrategy <|.. O1TicTacToeWinStrategy
    TicTacToeEngine *-- Board
    TicTacToeEngine *-- IWinStrategy
    TicTacToeEngine o-- IMoveCommand
```

---

## 🏛️ Phase 4: Patterns & Algorithmic Strategy

The core insight behind `O(1)` win checking is a simple tug-of-war cancellation trick. If we assign Player `X` the value `+1` and Player `O` the value `-1`, then a mixed row or column cancels itself out—one `X` and one `O` sum to `0`. The *only* way a line counter can reach `+N` is if all `N` squares belong to `X`, and the *only* way it can reach `-N` is if all `N` squares belong to `O`. That mathematical guarantee lets us replace a full `O(N^2)` board scan with four constant-time integer updates.

1. **`O(1)` Win-Checking Counters:**
   - Maintain integer arrays `_rows[N]` and `_cols[N]`, plus two scalars `_diag` (top-left to bottom-right) and `_antiDiag` (top-right to bottom-left).
   - When a piece with value `val` (`+1` or `-1`) is placed at `(r, c)`:
     - Update `_rows[r] += val` and `_cols[c] += val`.
     - If `r == c`, update `_diag += val` (main diagonal).
     - If `r + c == N - 1`, update `_antiDiag += val` (anti-diagonal).
   - **Win condition:** If any of those four counters equals `val * N` (`+N` for `X`, `-N` for `O`), the active player wins immediately in `O(1)` time.
   - **Complexity:** `O(1)` time per move and `O(N)` auxiliary space for the counters (plus `O(N^2)` for the board itself).

2. **Command Pattern (`IMoveCommand`) & Redo Preservation:**
   - Each command encapsulates only the tiny delta `(Row, Col, Piece)`.
   - `Execute()` places the piece on the board, and `Undo()` removes it *and* decrements the matching win-strategy counters so the board and counters never drift out of sync.
   - A **fresh** `MakeMove` clears `_redoStack` because the player has started a new timeline. By contrast, `Redo()` must call a shared `ApplyMove(command, clearRedo: false)` helper so remaining undone moves stay intact on `_redoStack`!

3. **Thread Safety & Undo Policy After Game End:**
   - We guard `MakeMove`, `Undo`, and `Redo` with an internal lock (`_syncRoot` in C#, `threading.Lock` in Python) so concurrent calls cannot interleave board placement with counter updates.
   - By default, `Undo()` blocks once `Status != InProgress` to prevent retroactively altering a finished match in live/competitive play. In an analysis or sandbox mode, you can allow post-game undo by removing that guard and resetting `Status = InProgress` when unwinding the final move.

### 3x3 Napkin Trace (Cancellation, Undo & Multi-Step Redo)

Let us trace a real 3x3 sequence (`N = 3`, `X = +1`, `O = -1`, win target `+3` or `-3`) to watch cancellation, center-cell dual diagonals, and our preserved multi-step `Redo()` in action.

| Step | Action | `rows` `[0,1,2]` | `cols` `[0,1,2]` | `diag` | `antiDiag` | Undo Stack (Top → Right) | Redo Stack (Top → Right) | Turn / Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 0 | Init | `[0, 0, 0]` | `[0, 0, 0]` | `0` | `0` | `[]` | `[]` | `X` / `InProgress` |
| 1 | `MakeMove(0, 0)` (X) | `[1, 0, 0]` | `[1, 0, 0]` | `1` | `0` | `[(0,0,X)]` | `[]` | `O` / `InProgress` |
| 2 | `MakeMove(0, 2)` (O) | `[0, 0, 0]` | `[1, 0, -1]` | `1` | `-1` | `[(0,0,X), (0,2,O)]` | `[]` | `X` / `InProgress` |
| 3 | `MakeMove(1, 1)` (X) | `[0, 1, 0]` | `[1, 1, -1]` | `2` | `0` | `[(0,0,X), (0,2,O), (1,1,X)]` | `[]` | `O` / `InProgress` |
| 4 | `Undo()` reverts `(1,1,X)` | `[0, 0, 0]` | `[1, 0, -1]` | `1` | `-1` | `[(0,0,X), (0,2,O)]` | `[(1,1,X)]` | `X` / `InProgress` |
| 5 | `Undo()` reverts `(0,2,O)` | `[1, 0, 0]` | `[1, 0, 0]` | `1` | `0` | `[(0,0,X)]` | `[(1,1,X), (0,2,O)]` | `O` / `InProgress` |
| 6 | `Redo()` replays `(0,2,O)` | `[0, 0, 0]` | `[1, 0, -1]` | `1` | `-1` | `[(0,0,X), (0,2,O)]` | `[(1,1,X)]` | `X` / `InProgress` |
| 7 | `Redo()` replays `(1,1,X)` | `[0, 1, 0]` | `[1, 1, -1]` | `2` | `0` | `[(0,0,X), (0,2,O), (1,1,X)]` | `[]` | `O` / `InProgress` |
| 8 | `MakeMove(1, 0)` (O) | `[0, 0, 0]` | `[0, 1, -1]` | `2` | `0` | `[..., (1,0,O)]` | `[]` | `X` / `InProgress` |
| 9 | `MakeMove(2, 2)` (X) | `[0, 0, 1]` | `[0, 1, 0]` | `3` | `0` | `[..., (2,2,X)]` | `[]` | `X` / **`PlayerXWon`** |

Notice Step 2, where `O` cancels `X` in `rows[0]` back to `0`, and Step 3, where the center cell `(1, 1)` belongs to *both* `diag` (`1 == 1`) and `antiDiag` (`1 + 1 == 2`). Most importantly, look at Step 6: because `Redo()` passes `clearRedo: false`, `(1, 1, X)` survives on the redo stack so Step 7 can replay it cleanly!

---

## 🏛️ Phase 5: Production-Ready Idiomatic Implementations

Both implementations below are complete, runnable, and thread-safe. Notice how `TicTacToeEngine` implements the `IGameEngine` contract explicitly, reuses a shared `ApplyMove` helper so `Redo()` never wipes out remaining undone moves, and keeps `Board` and `IWinStrategy` strictly synchronized during every undo and redo.

### C# (.NET 8 / 9) Primary Implementation

```csharp
using System;
using System.Collections.Generic;

namespace BoardGameEngine;

// Assigning X = +1 and O = -1 lets opposing moves cancel each other out.
// A line counter can reach +N or -N only if every cell in that line belongs to one player.
public enum PieceType { X = 1, O = -1 }
public enum GameStatus { InProgress, PlayerXWon, PlayerOWon, Draw }

public class Board
{
    public int Size { get; }
    private readonly PieceType?[,] _grid;

    public Board(int size)
    {
        if (size < 3)
            throw new ArgumentOutOfRangeException(nameof(size), "Board size must be at least 3.");

        Size = size;
        _grid = new PieceType?[size, size];
    }

    public bool IsCellEmpty(int row, int col)
    {
        ValidateCoordinates(row, col);
        return _grid[row, col] == null;
    }

    public void PlacePiece(int row, int col, PieceType piece)
    {
        ValidateCoordinates(row, col);
        if (_grid[row, col] != null)
            throw new InvalidOperationException($"Cell ({row}, {col}) is already occupied.");

        _grid[row, col] = piece;
    }

    public void RemovePiece(int row, int col)
    {
        ValidateCoordinates(row, col);
        _grid[row, col] = null;
    }

    private void ValidateCoordinates(int row, int col)
    {
        if (row < 0 || row >= Size || col < 0 || col >= Size)
            throw new ArgumentOutOfRangeException($"Coordinates ({row}, {col}) are outside the board boundaries.");
    }
}

// -------------------- O(1) Win Strategy --------------------
public interface IWinStrategy
{
    bool RecordMoveAndCheckWin(int row, int col, PieceType piece);
    void UndoMove(int row, int col, PieceType piece);
}

public class O1TicTacToeWinStrategy : IWinStrategy
{
    private readonly int _size;
    private readonly int[] _rows;
    private readonly int[] _cols;
    private int _diag;
    private int _antiDiag;

    public O1TicTacToeWinStrategy(int size)
    {
        _size = size;
        _rows = new int[size];
        _cols = new int[size];
    }

    public bool RecordMoveAndCheckWin(int row, int col, PieceType piece)
    {
        var val = (int)piece;

        _rows[row] += val;
        _cols[col] += val;

        // Main diagonal cells sit along top-left to bottom-right (0,0), (1,1), ..., (N-1,N-1).
        if (row == col)
            _diag += val;

        // Anti-diagonal cells move down one row while stepping left one column,
        // so row + col stays constant at (size - 1): e.g. (0,2), (1,1), (2,0) on a 3x3 board.
        if (row + col == _size - 1)
            _antiDiag += val;

        var target = val * _size;

        return _rows[row] == target ||
               _cols[col] == target ||
               _diag == target ||
               _antiDiag == target;
    }

    public void UndoMove(int row, int col, PieceType piece)
    {
        var val = (int)piece;

        // Subtracting val exactly reverses the contribution added during RecordMoveAndCheckWin.
        _rows[row] -= val;
        _cols[col] -= val;

        if (row == col)
            _diag -= val;

        if (row + col == _size - 1)
            _antiDiag -= val;
    }
}

// -------------------- Command Pattern --------------------
public interface IMoveCommand
{
    int Row { get; }
    int Col { get; }
    PieceType Piece { get; }
    void Execute();
    void Undo();
}

public class MoveCommand : IMoveCommand
{
    private readonly Board _board;
    private readonly IWinStrategy _winStrategy;

    public int Row { get; }
    public int Col { get; }
    public PieceType Piece { get; }

    public MoveCommand(Board board, IWinStrategy winStrategy, int row, int col, PieceType piece)
    {
        _board = board;
        _winStrategy = winStrategy;
        Row = row;
        Col = col;
        Piece = piece;
    }

    public void Execute() => _board.PlacePiece(Row, Col, Piece);

    public void Undo()
    {
        // Undo must unwind both Board and IWinStrategy together; otherwise the grid cell
        // becomes empty while the win counters still carry the phantom piece.
        _board.RemovePiece(Row, Col);
        _winStrategy.UndoMove(Row, Col, Piece);
    }
}

// -------------------- Game Engine --------------------
public interface IGameEngine
{
    GameStatus MakeMove(int row, int col);
    bool Undo();
    bool Redo();
}

public class TicTacToeEngine : IGameEngine
{
    private readonly Board _board;
    private readonly IWinStrategy _winStrategy;
    private readonly Stack<IMoveCommand> _undoStack = new();
    private readonly Stack<IMoveCommand> _redoStack = new();

    // Guards the entire move/undo/redo critical section so concurrent threads
    // cannot interleave board placement with win-counter updates (NFR #3).
    private readonly object _syncRoot = new();

    public PieceType CurrentTurn { get; private set; } = PieceType.X;
    public GameStatus Status { get; private set; } = GameStatus.InProgress;
    public int MovesPlayed
    {
        get
        {
            lock (_syncRoot)
            {
                return _undoStack.Count;
            }
        }
    }

    public TicTacToeEngine(int size = 3, IWinStrategy? winStrategy = null)
    {
        _board = new Board(size);
        _winStrategy = winStrategy ?? new O1TicTacToeWinStrategy(size);
    }

    public GameStatus MakeMove(int row, int col)
    {
        lock (_syncRoot)
        {
            if (Status != GameStatus.InProgress)
                throw new InvalidOperationException("Game has concluded. No further moves permitted.");

            if (!_board.IsCellEmpty(row, col))
                throw new InvalidOperationException($"Cell ({row}, {col}) is already occupied.");

            var command = new MoveCommand(_board, _winStrategy, row, col, CurrentTurn);

            // A brand-new move forks a new timeline, so any previously undone moves are invalidated.
            return ApplyMove(command, clearRedo: true);
        }
    }

    public bool Undo()
    {
        lock (_syncRoot)
        {
            // Competitive policy: lock concluded games so players cannot undo a win or loss.
            // For analysis/replay mode, remove the Status check and set Status = GameStatus.InProgress.
            if (_undoStack.Count == 0 || Status != GameStatus.InProgress)
                return false;

            var lastMove = _undoStack.Pop();
            lastMove.Undo();
            _redoStack.Push(lastMove);

            CurrentTurn = lastMove.Piece;
            return true;
        }
    }

    public bool Redo()
    {
        lock (_syncRoot)
        {
            if (_redoStack.Count == 0 || Status != GameStatus.InProgress)
                return false;

            var move = _redoStack.Pop();

            // Reuse the popped command and pass clearRedo: false so any remaining
            // undone moves stay on _redoStack instead of being silently discarded.
            ApplyMove(move, clearRedo: false);
            return true;
        }
    }

    private GameStatus ApplyMove(IMoveCommand command, bool clearRedo)
    {
        command.Execute();
        _undoStack.Push(command);

        if (clearRedo)
            _redoStack.Clear();

        if (_winStrategy.RecordMoveAndCheckWin(command.Row, command.Col, command.Piece))
        {
            Status = command.Piece == PieceType.X ? GameStatus.PlayerXWon : GameStatus.PlayerOWon;
            return Status;
        }

        if (_undoStack.Count == _board.Size * _board.Size)
        {
            Status = GameStatus.Draw;
            return Status;
        }

        CurrentTurn = command.Piece == PieceType.X ? PieceType.O : PieceType.X;
        return Status;
    }
}
```

---

### Python (3.11+) Secondary Implementation

```python
from __future__ import annotations
from abc import ABC, abstractmethod
from enum import Enum
import threading
from typing import List, Optional


class PieceType(Enum):
    # Assigning X = +1 and O = -1 lets opposing moves cancel each other out.
    # A line counter hits +N or -N only if one player owns every square on that line.
    X = 1
    O = -1


class GameStatus(Enum):
    IN_PROGRESS = "IN_PROGRESS"
    PLAYER_X_WON = "PLAYER_X_WON"
    PLAYER_O_WON = "PLAYER_O_WON"
    DRAW = "DRAW"


class Board:
    def __init__(self, size: int):
        if size < 3:
            raise ValueError("Board size must be at least 3.")
        self.size = size
        self._grid: List[List[Optional[PieceType]]] = [
            [None for _ in range(size)] for _ in range(size)
        ]

    def is_cell_empty(self, row: int, col: int) -> bool:
        self._validate_bounds(row, col)
        return self._grid[row][col] is None

    def place_piece(self, row: int, col: int, piece: PieceType) -> None:
        self._validate_bounds(row, col)
        if self._grid[row][col] is not None:
            raise ValueError(f"Cell ({row}, {col}) is already occupied.")
        self._grid[row][col] = piece

    def remove_piece(self, row: int, col: int) -> None:
        self._validate_bounds(row, col)
        self._grid[row][col] = None

    def _validate_bounds(self, row: int, col: int) -> None:
        if not (0 <= row < self.size and 0 <= col < self.size):
            raise IndexError(f"Cell ({row}, {col}) is out of board bounds.")


# -------------------- O(1) Win Strategy --------------------
class WinStrategy(ABC):
    @abstractmethod
    def record_move_and_check_win(self, row: int, col: int, piece: PieceType) -> bool:
        pass

    @abstractmethod
    def undo_move(self, row: int, col: int, piece: PieceType) -> None:
        pass


class O1TicTacToeWinStrategy(WinStrategy):
    def __init__(self, size: int):
        self._size = size
        self._rows = [0] * size
        self._cols = [0] * size
        self._diag = 0
        self._anti_diag = 0

    def record_move_and_check_win(self, row: int, col: int, piece: PieceType) -> bool:
        val = piece.value
        self._rows[row] += val
        self._cols[col] += val

        # Main diagonal cells sit along top-left to bottom-right: (0,0), (1,1), ..., (N-1,N-1).
        if row == col:
            self._diag += val

        # Anti-diagonal cells step down one row and left one column, so row + col
        # always equals (size - 1): e.g. (0,2), (1,1), (2,0) on a 3x3 board.
        if row + col == self._size - 1:
            self._anti_diag += val

        target = val * self._size
        return (
            self._rows[row] == target
            or self._cols[col] == target
            or self._diag == target
            or self._anti_diag == target
        )

    def undo_move(self, row: int, col: int, piece: PieceType) -> None:
        val = piece.value

        # Subtracting val exactly reverses the update made in record_move_and_check_win.
        self._rows[row] -= val
        self._cols[col] -= val

        if row == col:
            self._diag -= val
        if row + col == self._size - 1:
            self._anti_diag -= val


# -------------------- Command Pattern --------------------
class MoveCommand:
    def __init__(
        self,
        board: Board,
        win_strategy: WinStrategy,
        row: int,
        col: int,
        piece: PieceType,
    ):
        self._board = board
        self._win_strategy = win_strategy
        self.row = row
        self.col = col
        self.piece = piece

    def execute(self) -> None:
        self._board.place_piece(self.row, self.col, self.piece)

    def undo(self) -> None:
        # Unwind both Board and WinStrategy together so the grid and score counters stay in sync.
        self._board.remove_piece(self.row, self.col)
        self._win_strategy.undo_move(self.row, self.col, self.piece)


# -------------------- Game Engine --------------------
class GameEngine(ABC):
    @abstractmethod
    def make_move(self, row: int, col: int) -> GameStatus:
        pass

    @abstractmethod
    def undo(self) -> bool:
        pass

    @abstractmethod
    def redo(self) -> bool:
        pass


class TicTacToeEngine(GameEngine):
    def __init__(self, size: int = 3, win_strategy: Optional[WinStrategy] = None):
        self._board = Board(size)
        self._win_strategy = win_strategy or O1TicTacToeWinStrategy(size)
        self._undo_stack: List[MoveCommand] = []
        self._redo_stack: List[MoveCommand] = []

        # Mutex protects atomic move/undo/redo execution across concurrent callers (NFR #3).
        self._lock = threading.Lock()
        self.current_turn = PieceType.X
        self.status = GameStatus.IN_PROGRESS

    @property
    def moves_played(self) -> int:
        with self._lock:
            return len(self._undo_stack)

    def make_move(self, row: int, col: int) -> GameStatus:
        with self._lock:
            if self.status != GameStatus.IN_PROGRESS:
                raise ValueError("Game has ended.")
            if not self._board.is_cell_empty(row, col):
                raise ValueError(f"Cell ({row}, {col}) is occupied.")

            cmd = MoveCommand(
                self._board, self._win_strategy, row, col, self.current_turn
            )

            # A fresh move branches onto a new timeline, invalidating any undone future moves.
            return self._apply_move(cmd, clear_redo=True)

    def undo(self) -> bool:
        with self._lock:
            # Competitive policy: lock concluded games so players cannot undo a finished match.
            # For analysis/replay mode, drop the status check and restore GameStatus.IN_PROGRESS.
            if not self._undo_stack or self.status != GameStatus.IN_PROGRESS:
                return False

            last_move = self._undo_stack.pop()
            last_move.undo()
            self._redo_stack.append(last_move)

            self.current_turn = last_move.piece
            return True

    def redo(self) -> bool:
        with self._lock:
            if not self._redo_stack or self.status != GameStatus.IN_PROGRESS:
                return False

            move = self._redo_stack.pop()

            # Reuse the popped command with clear_redo=False so remaining undone moves
            # stay intact on _redo_stack instead of being wiped out after the first redo.
            self._apply_move(move, clear_redo=False)
            return True

    def _apply_move(self, cmd: MoveCommand, clear_redo: bool) -> GameStatus:
        cmd.execute()
        self._undo_stack.append(cmd)

        if clear_redo:
            self._redo_stack.clear()

        if self._win_strategy.record_move_and_check_win(cmd.row, cmd.col, cmd.piece):
            self.status = (
                GameStatus.PLAYER_X_WON
                if cmd.piece == PieceType.X
                else GameStatus.PLAYER_O_WON
            )
            return self.status

        if len(self._undo_stack) == self._board.size * self._board.size:
            self.status = GameStatus.DRAW
            return self.status

        self.current_turn = (
            PieceType.O if cmd.piece == PieceType.X else PieceType.X
        )
        return self.status
```

---

## 🏛️ Phase 6: Extensibility Drill, Edge Cases & Interview Talk Track

In the final five minutes of an interview, you will be probed on subtle edge cases and asked how your design holds up when requirements change. The table below summarizes the key traps and production fixes.

| Edge Case | Failure Mode / Trap | Production Solution |
| :--- | :--- | :--- |
| **Move After Game Concluded** | A player places a piece after `X` has already won. | Guard clause at the start of `MakeMove`: throws `InvalidOperationException` / `ValueError` if `Status != InProgress`. |
| **Redo Clearing Remaining History** | Calling `MakeMove` inside `Redo()` clears `_redoStack`, silently destroying all subsequent undone moves. | Route both `MakeMove` and `Redo` through a shared `ApplyMove(command, clearRedo)` helper (`true` for fresh moves, `false` for redo). |
| **Undo on a Finished Match** | Design ambiguity: should players be allowed to undo a winning or drawing move? | Competitive mode blocks `Undo()` when `Status != InProgress`; replay/analysis mode drops the guard and resets `Status = InProgress`. |
| **Undo from Empty Stack** | Calling `Undo()` at move 0 throws an empty-stack exception. | Check `_undoStack.Count == 0` and return `false` gracefully. |
| **Out-of-Bounds Empty Check** | `IsCellEmpty(-1, 0)` crashes with an unhandled index error before `PlacePiece` runs. | Call `ValidateCoordinates` inside `IsCellEmpty` as well as `PlacePiece` and `RemovePiece`. |
| **Full Board Draw Check** | A draw is declared prematurely or missed on the final square. | Trigger `Draw` only when `_undoStack.Count == N * N` *after* confirming the final move did not win. |

### What to Say in the Interview

- **Command (Delta Undo) vs. Memento (Snapshot Undo):** *"I chose the Command Pattern over Memento because a board game move is a tiny, deterministic delta `(row, col, piece)`—just `O(1)` memory per turn. Cloning the full `N x N` grid with Memento costs `O(M * N^2)` across `M` moves, which hurts badly on larger boards like 19x19 Go or high-frequency replay servers. The trade-off is that every command must implement an exact inverse (`Undo()` must unwind both `Board` and `IWinStrategy`)."*
- **Extending `IWinStrategy` to Connect Four or Gomoku:** *"Because `O1TicTacToeWinStrategy` requires filling the entire line of length `N`, switching to a 'K-in-a-row' game like Connect Four (`K = 4` with gravity) or Gomoku (`K = 5` on a 15x15 board) only requires dropping in a new `IWinStrategy` implementation. Starting from the last placed `(row, col)`, it walks at most `K - 1` steps in both directions along the four axes (horizontal, vertical, main diagonal, anti-diagonal) and checks if the contiguous count reaches `K`—which is `O(K)` per move, independent of board size `N`!"*
- **Scaling to Chess:** *"For Chess, I would replace the `PieceType` enum with an `IPiece` abstraction implementing `IsValidMove(from, to, board)`, and have `MoveCommand` record any captured piece, castling rook movement, or pawn promotion during `Execute()` so `Undo()` can restore them cleanly without touching the engine's undo/redo loop."*
