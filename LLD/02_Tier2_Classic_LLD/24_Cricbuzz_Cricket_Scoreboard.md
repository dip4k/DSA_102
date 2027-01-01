# LLD Problem #24: Cricbuzz / Live Cricket Scoreboard & Commentary System

**Tier:** 🟡 Tier 2 (Classic LLD — State & Strategy Mastery)  
**Problem Family:** 🟡 Family 3 — Stateful Workflow Engine / 🟣 Family 5 — Real-Time Pub-Sub & Observability  
**Primary Patterns:** Observer Pattern, State Pattern, Domain Service (Strike Rotator), Event Sourcing Pattern  
**Difficulty:** Hard (Flagship Machine Coding Round: 90 - 120 Mins)  
**Asked At:** Disney+ Hotstar, Flipkart, Swiggy, PhonePe, Dream11, Cricbuzz  

---

## 📌 Problem Context & Motivation

Think of a live cricket scoring engine like the **official stadium scorebook** resting on the scorer's desk. Only one certified scorer writes into that physical book in ink, one delivery at a time, making it the single source of truth for the entire match. Meanwhile, broadcast tickers, stadium jumbotrons, live commentary feeds, and millions of mobile push alerts all read copies derived from that single ink entry.

That physical picture explains why systems like **Cricbuzz, ESPNcricinfo, and Disney+ Hotstar** are far trickier than a simple scoreboard counter. Every delivery touches strict domain rules, state transitions, and extreme fan-out traffic:

1. **Asymmetric Delivery Accounting (Legal Balls vs. Extras):** In cricket, an over consists of exactly 6 *legal* deliveries. Extras like **Wides** (ball pitched too far from the batter) and **No-Balls** (illegal bowling action or overstepping) award penalty runs to the batting team, yet they do **not** advance the over counter and must be re-bowled. By contrast, **Byes** and **Leg Byes** (runs taken when the ball misses the bat or hits the batter's body) *are* legal deliveries that advance the over count without crediting the batter's personal run total or hurting the bowler's economy.
2. **The Strike-Rotation Invariant:** Two batters stand at opposite ends of the pitch, and the *striker* is the one facing the next ball. Whenever the batters physically cross ends an odd number of times (1, 3, or 5 runs), strike swaps so the partner faces next; even boundaries (0, 2, 4, or 6 runs) leave the same batter on strike. Independently, when the 6th legal ball completes an over, the fielding team switches ends, so strike swaps *again*—meaning an odd run on the 6th ball triggers two swaps and leaves the original striker facing the first ball of the new over.
3. **High Read-to-Write Fan-Out:** A single certified scorer emits roughly one ball event every 30 seconds, yet tens of millions of viewers refresh the scorecard, commentary feed, and wicket alerts at the same instant. Because reads outnumber writes by orders of magnitude, the architecture must cleanly separate the *write path* (strictly serialized scoring and rule validation) from the *read path* (asynchronous fan-out to commentary, UI displays, and push notifications).
4. **Resilience to Third-Umpire DRS Overturns:** The **Decision Review System (DRS)** lets teams challenge an on-field umpire's call using ball-tracking and video replay. When the third umpire overturns a wicket or flags a missed No-Ball, the scoring engine cannot simply subtract 1 from a mutable counter; it needs an immutable history of ball events so it can void or amend the disputed delivery and replay the over accurately.

---

## 🎯 CrackingWalnuts 6-Step Methodology & 6-Phase Architectural Arc

To keep our design both interview-ready and aligned with the repository's **6-Phase Architectural Arc**, each step of the classic CrackingWalnuts cricket walkthrough maps directly to one standard LLD interview phase. Following this progression prevents you from jumping straight into coding before locking down domain invariants, ownership boundaries, and concurrency guarantees.

| 6-Phase Architectural Arc | CrackingWalnuts Step | Focus in Cricbuzz LLD |
| :--- | :--- | :--- |
| **Phase 1: Scope & NFRs** | **1. Domain Rule Mining** | Legal balls vs. extras, odd/even strike shifts, target chase, all-out, and read/write fan-out constraints. |
| **Phase 2: Core Domain Contracts** | **2. Entity Modeling** | `Match`, `Innings`, `Over`, `Ball`, `Team`, `Player`, `BatsmanStats`, `BowlerStats`, and `IMatchObserver`. |
| **Phase 3: Class & State Modeling** | **3. Domain Services** | `StrikeRotator`, `MatchStatus` lifecycle, and consecutive-bowler guard rules. |
| **Phase 4: Patterns & Concurrency** | **4. Pattern Injection** | Observer for fan-out, Event Sourcing for DRS rewind, and single-writer locking on `Match`. |
| **Phase 5: Idiomatic Code** | **5. Edge Cases & Concurrency** | Wicket-on-over-end, non-striker run-out, wide re-bowls, and dual-language C# + Python code. |
| **Phase 6: Extensibility Drill** | **6. Production Defense** | Kafka/WebSocket fan-out, idempotent scorer APIs, DRS event replay, and DLS rain targets. |

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    P1["1. Rules & NFRs<br/>Legal vs Extras<br/>Strike & Target"] --> P2["2. Entities<br/>Match, Innings<br/>Over, Ball, Player"]
    P2 --> P3["3. Services<br/>StrikeRotator<br/>Bowler Rules"]
    P3 --> P4["4. Patterns<br/>Observer Pub-Sub<br/>Event Log & Lock"]
    P4 --> P5["5. Edge Cases<br/>Over-End Wicket<br/>Run-Out & Wides"]
    P5 --> P6["6. Scale & DRS<br/>Fan-Out Streams<br/>Replay & DLS"]

    style P1 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style P2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style P3 fill:#fff8e1,stroke:#f57f17,color:#e65100
    style P4 fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style P5 fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style P6 fill:#e0f7fa,stroke:#00838f,color:#006064
```

### 🎙️ Live Interview Opening Talk Track (First 3 Minutes)

> *"I'll model this like the official stadium scorebook: a single serialized write path owns every match rule and appends immutable ball events, while downstream consumers like commentary, scoreboard UI, and push alerts subscribe via the Observer pattern. Before writing classes, I want to lock down three invariants: only legal deliveries increment the over count, strike rotation depends on both odd running runs and over completion, and run-outs must support dismissing either the striker or non-striker without crediting the bowler. For edge cases, I'll explicitly trace a wide ball, a non-striker run-out, and a wicket on the final ball of an over, and I'll finish by explaining how DRS overturns work by replaying the append-only ball log."*

---

## 🏗️ Architectural Class Diagram

The class structure below separates **stateful aggregates** (`Match`, `Innings`, `Over`) from **stateless rule execution** (`StrikeRotator`) and **read-side subscribers** (`IMatchObserver`). Keeping these three layers distinct ensures that adding a new consumer—such as a mobile push service or a fantasy-points calculator—never requires touching the core scoring logic.

```mermaid
classDiagram
    direction TB

    class Match {
        +string Id
        +Team TeamA
        +Team TeamB
        +int MaxOvers
        +MatchStatus Status
        +Innings CurrentInnings
        +RegisterObserver(IMatchObserver observer)
        +StartMatch(Team battingFirst, Player bowler)
        +StartSecondInnings(Player bowler)
        +RecordBall(DeliveryInput input) DeliveryResult
    }

    class Innings {
        +Team BattingTeam
        +Team BowlingTeam
        +int TotalRuns
        +int TotalWickets
        +int TotalExtras
        +Player Striker
        +Player NonStriker
        +Player CurrentBowler
        +bool IsCompleted
        +ChangeBowler(Player newBowler)
        +RecordDelivery(DeliveryInput input) DeliveryResult
    }

    class Over {
        +int OverNumber
        +Player Bowler
        +List~Ball~ Deliveries
        +int LegalBallsCount
        +bool IsOverComplete
        +AddBall(Ball ball)
    }

    class Ball {
        +int BallNumber
        +BallType Type
        +int RunsOffBat
        +int ExtraRuns
        +bool IsWicket
        +WicketDetails? Wicket
    }

    class StrikeRotator {
        <<DomainService>>
        +SwapStrikerAndNonStriker(Innings innings)
        +RotateAfterDelivery(Innings innings, DeliveryInput input, bool isLegalOverEnd)
    }

    class IMatchObserver {
        <<interface>>
        +OnBallBowled(Match match, DeliveryResult result)
        +OnWicketFallen(Match match, WicketDetails wicket)
        +OnMilestoneReached(Match match, string milestone)
        +OnMatchCompleted(Match match, string summary)
    }

    class CommentaryLoggerObserver {
        +OnBallBowled()
        +OnWicketFallen()
        +OnMilestoneReached()
        +OnMatchCompleted()
    }

    class ConsoleScoreboardUIObserver {
        +OnBallBowled()
    }

    Match "1" *-- "2" Innings : owns
    Innings "1" *-- "many" Over : contains
    Over "1" *-- "many" Ball : records
    Innings --> StrikeRotator : delegates rotation
    Match --> IMatchObserver : notifies
    IMatchObserver <|.. CommentaryLoggerObserver : implements
    IMatchObserver <|.. ConsoleScoreboardUIObserver : implements
```

---

## 🔍 Critical Edge-Case Trace (Wides, Run-Outs & Over-End Wickets)

Before reading the code, trace how the pitch state evolves across five tricky deliveries in a single over. Paying attention to the exact *order of operations*—recording runs and stats first, handling any dismissal second, and rotating strike last—prevents almost every scoring bug in live interviews.

| Delivery | Event Description | Legal Ball? | Over Count After | Wicket & Replacement | Strike Swap(s) | Facing Next Ball |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | Batter hits 1 run (normal) | Yes | `0.1` | None | 1 swap (odd run) | Original Non-Striker |
| **2** | Wide ball (+1 extra) | **No** | `0.1` (re-bowled) | None | 0 swaps (ball not faced) | Same Striker |
| **3** | Non-striker Run-Out after 0 runs | Yes | `0.2` | Non-striker replaced by #3 (no bowler credit) | 0 swaps | Same Striker (Non-Striker is #3) |
| **4** | Bye for 1 run | Yes | `0.3` | None (not charged to batter or bowler) | 1 swap (odd running run) | #3 |
| **5 (6th legal)** | Caught out on final ball of over | Yes | `1.0` (over end) | Dismissed striker replaced by #4 (bowler credited) | 1 swap (over completion) | Partner faces Over 2 (`#4` at non-striker end) |

---

## 💻 Production-Ready C# Implementation (.NET 8 / C# 12)

The C# implementation treats `Match` as the thread-safe aggregate root and guards every state mutation with a single lock so concurrent scorer retries or accidental double-taps cannot corrupt the over count. Notice that `facingBatsman` is captured *before* wicket replacement and strike rotation so both the commentary text and milestone checks always credit the player who actually played the shot.

```csharp
using System;
using System.Collections.Generic;
using System.Collections.ObjectModel;
using System.Linq;
using System.Text;

namespace Cricbuzz.Design;

// ============================================================================
// 1. DOMAIN ENUMS & VALUE OBJECTS
// ============================================================================

public enum BallType
{
    Normal,
    Wide,
    NoBall,
    Bye,
    LegBye
}

public enum DismissalType
{
    None,
    Bowled,
    Caught,
    Lbw,
    RunOut,
    Stumped,
    HitWicket
}

public enum MatchStatus
{
    Scheduled,
    Innings1,
    InningsBreak,
    Innings2,
    Completed,
    Tied,
    Abandoned
}

public sealed record WicketDetails(
    DismissalType Type,
    Player DismissedPlayer,
    Player? BowlerCredit,
    Player? FielderCredit,
    string Description
);

public sealed record DeliveryInput(
    BallType Type,
    int RunsOffBat,
    int ExtraRuns,
    bool IsWicket,
    DismissalType Dismissal = DismissalType.None,
    bool IsStrikerDismissed = true,
    Player? Fielder = null
);

public sealed record DeliveryResult(
    int OverIndex,
    int LegalBallIndex,
    BallType Type,
    int TotalRunsOnBall,
    int RunsOffBat,
    int ExtraRuns,
    bool IsLegal,
    bool IsWicket,
    WicketDetails? Wicket,
    Player Bowler,
    Player FacingBatsman,
    Player Striker,
    Player NonStriker,
    string CommentaryText
);

// ============================================================================
// 2. PLAYER & PLAYER STATISTICS
// ============================================================================

public sealed class BatsmanStats
{
    public int Runs { get; private set; }
    public int BallsFaced { get; private set; }
    public int Fours { get; private set; }
    public int Sixes { get; private set; }
    public bool IsOut { get; private set; }
    public string DismissalSummary { get; private set; } = "Not Out";

    public double StrikeRate => BallsFaced == 0 ? 0.0 : Math.Round((double)Runs / BallsFaced * 100.0, 2);

    public void AddRuns(int runs, BallType ballType)
    {
        // Extras like Wides do not count as balls faced by batsman
        if (ballType != BallType.Wide)
        {
            BallsFaced++;
        }

        if (ballType == BallType.Normal || ballType == BallType.NoBall)
        {
            Runs += runs;
            if (runs == 4) Fours++;
            else if (runs == 6) Sixes++;
        }
    }

    public void MarkOut(string summary)
    {
        IsOut = true;
        DismissalSummary = summary;
    }
}

public sealed class BowlerStats
{
    public int LegalBallsBowled { get; private set; }
    public int RunsConceded { get; private set; }
    public int Wickets { get; private set; }
    public int MaidenOvers { get; private set; }

    public string OversString => $"{LegalBallsBowled / 6}.{LegalBallsBowled % 6}";
    public double OversExact => (LegalBallsBowled / 6) + (LegalBallsBowled % 6) / 6.0;
    public double Economy => OversExact == 0 ? 0.0 : Math.Round(RunsConceded / OversExact, 2);

    public void AddDelivery(DeliveryInput input, bool isLegal)
    {
        if (isLegal)
        {
            LegalBallsBowled++;
        }

        // Byes and Leg Byes do not count against the bowler's economy
        if (input.Type != BallType.Bye && input.Type != BallType.LegBye)
        {
            RunsConceded += (input.RunsOffBat + input.ExtraRuns);
        }

        if (input.IsWicket && input.Dismissal != DismissalType.RunOut)
        {
            Wickets++;
        }
    }
}

public sealed class Player
{
    public string Id { get; }
    public string Name { get; }
    public BatsmanStats BattingStats { get; } = new();
    public BowlerStats BowlingStats { get; } = new();

    public Player(string id, string name)
    {
        Id = id;
        Name = name;
    }

    public override string ToString() => Name;
}

public sealed class Team
{
    public string Id { get; }
    public string Name { get; }
    private readonly List<Player> _players;

    public IReadOnlyList<Player> Players => _players.AsReadOnly();

    public Team(string id, string name, IEnumerable<Player> players)
    {
        Id = id;
        Name = name;
        _players = players.ToList();
        if (_players.Count < 2)
            throw new ArgumentException("A team must have at least 2 players.");
    }
}

// ============================================================================
// 3. OVER & INNINGS DOMAIN ENTITIES
// ============================================================================

public sealed class Ball
{
    public int BallNumber { get; }
    public BallType Type { get; }
    public int RunsOffBat { get; }
    public int ExtraRuns { get; }
    public bool IsWicket { get; }
    public WicketDetails? Wicket { get; }

    public int TotalRuns => RunsOffBat + ExtraRuns;
    public bool IsLegal => Type != BallType.Wide && Type != BallType.NoBall;

    public Ball(int ballNumber, BallType type, int runsOffBat, int extraRuns, bool isWicket, WicketDetails? wicket)
    {
        BallNumber = ballNumber;
        Type = type;
        RunsOffBat = runsOffBat;
        ExtraRuns = extraRuns;
        IsWicket = isWicket;
        Wicket = wicket;
    }
}

public sealed class Over
{
    public int OverNumber { get; }
    public Player Bowler { get; }
    private readonly List<Ball> _deliveries = new();

    public IReadOnlyList<Ball> Deliveries => _deliveries.AsReadOnly();
    public int LegalBallsCount => _deliveries.Count(b => b.IsLegal);
    public bool IsOverComplete => LegalBallsCount >= 6;
    public int TotalRuns => _deliveries.Sum(b => b.TotalRuns);

    public Over(int overNumber, Player bowler)
    {
        OverNumber = overNumber;
        Bowler = bowler ?? throw new ArgumentNullException(nameof(bowler));
    }

    public void AddBall(Ball ball)
    {
        if (IsOverComplete)
            throw new InvalidOperationException($"Over {OverNumber} is already completed.");
        _deliveries.Add(ball);
    }
}

// ============================================================================
// 4. STRIKE ROTATOR DOMAIN SERVICE
// ============================================================================

public sealed class StrikeRotator
{
    public void SwapStrikerAndNonStriker(Innings innings)
    {
        var temp = innings.Striker;
        innings.SetStriker(innings.NonStriker);
        innings.SetNonStriker(temp);
    }

    public void RotateAfterDelivery(Innings innings, DeliveryInput input, bool isLegalOverEnd)
    {
        // 1. Runs off the bat or extras running between wickets:
        // Odd runs swap ends (1, 3, 5 runs)
        int runningRuns = input.RunsOffBat + (input.Type is BallType.Bye or BallType.LegBye ? input.ExtraRuns : 0);
        if (runningRuns % 2 != 0)
        {
            SwapStrikerAndNonStriker(innings);
        }

        // 2. End of over swap (over finishes on 6th legal delivery)
        if (isLegalOverEnd)
        {
            SwapStrikerAndNonStriker(innings);
        }
    }
}

// ============================================================================
// 5. INNINGS AGGREGATE ROOT
// ============================================================================

public sealed class Innings
{
    public Team BattingTeam { get; }
    public Team BowlingTeam { get; }
    public int MaxOvers { get; }
    public int? TargetRuns { get; }

    public int TotalRuns { get; private set; }
    public int TotalWickets { get; private set; }
    public int TotalExtras { get; private set; }
    public Player Striker { get; private set; }
    public Player NonStriker { get; private set; }
    public Player CurrentBowler { get; private set; }

    private int _nextBatsmanIndex;
    private readonly List<Over> _overs = new();
    private readonly StrikeRotator _strikeRotator = new();

    public IReadOnlyList<Over> Overs => _overs.AsReadOnly();
    public Over CurrentOver => _overs.Last();
    public int CompletedLegalBalls => _overs.Sum(o => o.LegalBallsCount);
    public string OversFormatted => $"{CompletedLegalBalls / 6}.{CompletedLegalBalls % 6}";
    public bool IsAllOut => TotalWickets >= BattingTeam.Players.Count - 1;
    public bool IsTargetChased => TargetRuns.HasValue && TotalRuns >= TargetRuns.Value;
    public bool IsCompleted => IsAllOut || IsTargetChased || CompletedLegalBalls >= MaxOvers * 6;

    public Innings(Team battingTeam, Team bowlingTeam, int maxOvers, Player bowler, int? targetRuns = null)
    {
        BattingTeam = battingTeam;
        BowlingTeam = bowlingTeam;
        MaxOvers = maxOvers;
        TargetRuns = targetRuns;

        Striker = battingTeam.Players[0];
        NonStriker = battingTeam.Players[1];
        _nextBatsmanIndex = 2;

        CurrentBowler = bowler;
        _overs.Add(new Over(1, CurrentBowler));
    }

    internal void SetStriker(Player player) => Striker = player;
    internal void SetNonStriker(Player player) => NonStriker = player;

    public void ChangeBowler(Player newBowler)
    {
        if (newBowler.Id == CurrentBowler.Id && CompletedLegalBalls > 0 && CompletedLegalBalls % 6 == 0)
        {
            throw new InvalidOperationException($"Bowler {newBowler.Name} cannot bowl two consecutive overs.");
        }
        CurrentBowler = newBowler;
        _overs.Add(new Over(_overs.Count + 1, CurrentBowler));
    }

    public DeliveryResult RecordDelivery(DeliveryInput input)
    {
        if (IsCompleted)
            throw new InvalidOperationException("Innings is already completed.");

        var currentOver = CurrentOver;
        if (currentOver.IsOverComplete)
            throw new InvalidOperationException("Current over is complete. Set next bowler first.");

        // 1. Capture who faced this delivery before wickets or strike swaps mutate pointers
        var facingBatsman = Striker;

        // 2. Calculate Score Increments
        int runsOnDelivery = input.RunsOffBat + input.ExtraRuns;
        TotalRuns += runsOnDelivery;
        TotalExtras += input.ExtraRuns;

        // 3. Update Stats (Wides never count as a ball faced; No-Balls do)
        facingBatsman.BattingStats.AddRuns(input.RunsOffBat, input.Type);
        bool isLegal = (input.Type != BallType.Wide && input.Type != BallType.NoBall);
        CurrentBowler.BowlingStats.AddDelivery(input, isLegal);

        // 4. Handle Wickets (supports both striker and non-striker run-outs)
        WicketDetails? wicket = null;
        if (input.IsWicket)
        {
            TotalWickets++;
            var dismissed = input.IsStrikerDismissed ? Striker : NonStriker;
            // Run-outs never credit the bowler with a wicket
            var creditedBowler = (input.Dismissal != DismissalType.RunOut) ? CurrentBowler : null;
            string summary = input.Dismissal switch
            {
                DismissalType.RunOut => input.Fielder != null
                    ? $"run out ({input.Fielder.Name})"
                    : "run out",
                DismissalType.Caught => input.Fielder != null
                    ? $"c {input.Fielder.Name} b {CurrentBowler.Name}"
                    : $"caught b {CurrentBowler.Name}",
                DismissalType.Stumped => input.Fielder != null
                    ? $"st {input.Fielder.Name} b {CurrentBowler.Name}"
                    : $"stumped b {CurrentBowler.Name}",
                _ => $"{input.Dismissal} b {CurrentBowler.Name}"
            };
            dismissed.BattingStats.MarkOut(summary);

            wicket = new WicketDetails(input.Dismissal, dismissed, creditedBowler, input.Fielder, summary);

            // Replace the dismissed batter *before* over-end rotation so that
            // on a wicket at the 6th legal ball, the partner swaps to face the next over
            if (!IsAllOut && _nextBatsmanIndex < BattingTeam.Players.Count)
            {
                var nextBatsman = BattingTeam.Players[_nextBatsmanIndex++];
                if (input.IsStrikerDismissed)
                {
                    Striker = nextBatsman;
                }
                else
                {
                    NonStriker = nextBatsman;
                }
            }
        }

        // 5. Record ball into over
        var ball = new Ball(currentOver.Deliveries.Count + 1, input.Type, input.RunsOffBat, input.ExtraRuns, input.IsWicket, wicket);
        currentOver.AddBall(ball);

        // 6. Strike Rotation (odd running runs, then end-of-over swap if 6th legal ball)
        bool overEndedNow = currentOver.IsOverComplete;
        _strikeRotator.RotateAfterDelivery(this, input, overEndedNow);

        // 7. Generate commentary snippet using the pre-rotation facing batsman
        string commentary = GenerateCommentary(currentOver, ball, input, facingBatsman);

        return new DeliveryResult(
            currentOver.OverNumber,
            currentOver.LegalBallsCount,
            input.Type,
            runsOnDelivery,
            input.RunsOffBat,
            input.ExtraRuns,
            isLegal,
            input.IsWicket,
            wicket,
            CurrentBowler,
            facingBatsman,
            Striker,
            NonStriker,
            commentary
        );
    }

    private string GenerateCommentary(Over over, Ball ball, DeliveryInput input, Player facingBatsman)
    {
        var sb = new StringBuilder();
        sb.Append($"{over.OverNumber - 1}.{over.LegalBallsCount} {CurrentBowler.Name} to {facingBatsman.Name}: ");

        if (input.Type == BallType.Wide) sb.Append("WIDE ball! ");
        if (input.Type == BallType.NoBall) sb.Append("NO BALL! Free hit coming up! ");

        if (input.IsWicket)
        {
            sb.Append($"OUT! {ball.Wicket!.Description}");
        }
        else if (input.RunsOffBat == 4)
        {
            sb.Append("FOUR! Beautifully timed through covers to the fence!");
        }
        else if (input.RunsOffBat == 6)
        {
            sb.Append("SIX! Towering shot into the top tier!");
        }
        else if (input.RunsOffBat == 0)
        {
            sb.Append("Dot ball. Defended back to the bowler.");
        }
        else
        {
            sb.Append($"{input.RunsOffBat} run(s) taken.");
        }

        return sb.ToString();
    }
}

// ============================================================================
// 6. OBSERVER PATTERN (Real-Time Pub/Sub)
// ============================================================================

public interface IMatchObserver
{
    void OnBallBowled(Match match, DeliveryResult result);
    void OnWicketFallen(Match match, WicketDetails wicket);
    void OnMilestoneReached(Match match, string milestone);
    void OnMatchCompleted(Match match, string summary);
}

public sealed class CommentaryLoggerObserver : IMatchObserver
{
    public void OnBallBowled(Match match, DeliveryResult result)
    {
        Console.WriteLine($"🎙️ [LIVE COMMENTARY] {result.CommentaryText}");
    }

    public void OnWicketFallen(Match match, WicketDetails wicket)
    {
        Console.WriteLine($"🚨 [WICKET FLASH] {wicket.DismissedPlayer.Name} OUT! ({wicket.Type})");
    }

    public void OnMilestoneReached(Match match, string milestone)
    {
        Console.WriteLine($"🎉 [MILESTONE] {milestone}");
    }

    public void OnMatchCompleted(Match match, string summary)
    {
        Console.WriteLine($"🏆 [MATCH FINISHED] {summary}");
    }
}

public sealed class ConsoleScoreboardUIObserver : IMatchObserver
{
    public void OnBallBowled(Match match, DeliveryResult result)
    {
        var innings = match.CurrentInnings;
        Console.WriteLine($"   📊 SCORE: {innings.BattingTeam.Name} {innings.TotalRuns}/{innings.TotalWickets} ({innings.OversFormatted}/{innings.MaxOvers} ov) | Striker: {innings.Striker.Name} {innings.Striker.BattingStats.Runs}*({innings.Striker.BattingStats.BallsFaced}) | Bowler: {innings.CurrentBowler.Name} {innings.CurrentBowler.BowlingStats.RunsConceded}/{innings.CurrentBowler.BowlingStats.Wickets}\n");
    }

    public void OnWicketFallen(Match match, WicketDetails wicket) { }
    public void OnMilestoneReached(Match match, string milestone) { }
    public void OnMatchCompleted(Match match, string summary) { }
}

// ============================================================================
// 7. MATCH AGGREGATE (Workflow Engine)
// ============================================================================

public sealed class Match
{
    public string Id { get; }
    public Team TeamA { get; }
    public Team TeamB { get; }
    public int MaxOvers { get; }
    public MatchStatus Status { get; private set; }

    public Innings? Innings1 { get; private set; }
    public Innings? Innings2 { get; private set; }
    public Innings CurrentInnings => Status == MatchStatus.Innings1 ? Innings1! : Innings2!;

    private readonly List<IMatchObserver> _observers = new();
    private readonly object _lock = new();

    public Match(string id, Team teamA, Team teamB, int maxOvers)
    {
        Id = id;
        TeamA = teamA;
        TeamB = teamB;
        MaxOvers = maxOvers;
        Status = MatchStatus.Scheduled;
    }

    public void RegisterObserver(IMatchObserver observer)
    {
        lock (_lock)
        {
            if (!_observers.Contains(observer))
                _observers.Add(observer);
        }
    }

    public void StartMatch(Team battingFirst, Player openingBowler)
    {
        var bowlingFirst = (battingFirst.Id == TeamA.Id) ? TeamB : TeamA;
        Innings1 = new Innings(battingFirst, bowlingFirst, MaxOvers, openingBowler);
        Status = MatchStatus.Innings1;
        Console.WriteLine($"\n🏏 MATCH STARTED: {TeamA.Name} vs {TeamB.Name} ({MaxOvers} Overs)");
        Console.WriteLine($"Toss won by {battingFirst.Name}, elected to bat first.\n");
    }

    public void StartSecondInnings(Player openingBowler)
    {
        if (Status != MatchStatus.InningsBreak)
            throw new InvalidOperationException("First innings must be completed before starting second innings.");

        int target = Innings1!.TotalRuns + 1;
        Innings2 = new Innings(Innings1.BowlingTeam, Innings1.BattingTeam, MaxOvers, openingBowler, targetRuns: target);
        Status = MatchStatus.Innings2;
        Console.WriteLine($"\n🏏 2ND INNINGS COMMENCED: Target is {target} runs from {MaxOvers} overs.\n");
    }

    public DeliveryResult RecordBall(DeliveryInput input)
    {
        lock (_lock)
        {
            var result = CurrentInnings.RecordDelivery(input);

            // Notify observers
            foreach (var obs in _observers)
            {
                obs.OnBallBowled(this, result);
                if (result.IsWicket && result.Wicket != null)
                {
                    obs.OnWicketFallen(this, result.Wicket);
                }
            }

            // Milestone Checks
            CheckMilestones(result);

            // Check Innings/Match Completion
            if (CurrentInnings.IsCompleted)
            {
                if (Status == MatchStatus.Innings1)
                {
                    Status = MatchStatus.InningsBreak;
                    Console.WriteLine($"⏸️ INNINGS BREAK! {CurrentInnings.BattingTeam.Name} finished with {CurrentInnings.TotalRuns}/{CurrentInnings.TotalWickets} in {CurrentInnings.OversFormatted} overs.");
                }
                else if (Status == MatchStatus.Innings2)
                {
                    EvaluateMatchOutcome();
                }
            }

            return result;
        }
    }

    private void CheckMilestones(DeliveryResult result)
    {
        // Check the batsman who actually played the ball, not the post-rotation striker
        var batsman = result.FacingBatsman.BattingStats;
        if (batsman.Runs >= 50 && batsman.Runs - result.RunsOffBat < 50)
        {
            foreach (var obs in _observers) obs.OnMilestoneReached(this, $"HALF-CENTURY! 50 up for {result.FacingBatsman.Name} off {batsman.BallsFaced} balls!");
        }
        else if (batsman.Runs >= 100 && batsman.Runs - result.RunsOffBat < 100)
        {
            foreach (var obs in _observers) obs.OnMilestoneReached(this, $"CENTURY! 100 up for {result.FacingBatsman.Name} in {batsman.BallsFaced} deliveries!");
        }
    }

    private void EvaluateMatchOutcome()
    {
        Status = MatchStatus.Completed;
        string resultStr;

        if (Innings2!.TotalRuns > Innings1!.TotalRuns)
        {
            int wicketsRemaining = (Innings2.BattingTeam.Players.Count - 1) - Innings2.TotalWickets;
            resultStr = $"{Innings2.BattingTeam.Name} won by {wicketsRemaining} wickets!";
        }
        else if (Innings1.TotalRuns > Innings2.TotalRuns)
        {
            int runDifference = Innings1.TotalRuns - Innings2.TotalRuns;
            resultStr = $"{Innings1.BattingTeam.Name} won by {runDifference} runs!";
        }
        else
        {
            Status = MatchStatus.Tied;
            resultStr = "Match TIED! Proceeding to Super Over!";
        }

        foreach (var obs in _observers)
        {
            obs.OnMatchCompleted(this, resultStr);
        }
    }
}

// ============================================================================
// 8. VERIFICATION DRIVER (Program.cs)
// ============================================================================

public static class Program
{
    public static void Main()
    {
        Console.WriteLine("==========================================================");
        Console.WriteLine("🏏 CRICBUZZ REAL-TIME SCOREBOARD & COMMENTARY ENGINE");
        Console.WriteLine("==========================================================\n");

        // 1. Create Teams & Players
        var teamIndPlayers = new List<Player>
        {
            new("IND-1", "Rohit Sharma"),
            new("IND-2", "Virat Kohli"),
            new("IND-3", "Suryakumar Yadav"),
            new("IND-4", "Hardik Pandya"),
            new("IND-5", "Jasprit Bumrah")
        };
        var teamIndia = new Team("IND", "India", teamIndPlayers);

        var teamAusPlayers = new List<Player>
        {
            new("AUS-1", "Travis Head"),
            new("AUS-2", "David Warner"),
            new("AUS-3", "Mitchell Marsh"),
            new("AUS-4", "Glenn Maxwell"),
            new("AUS-5", "Mitchell Starc")
        };
        var teamAustralia = new Team("AUS", "Australia", teamAusPlayers);

        // 2. Setup Match (Mini 1-Over / 2-Over Thriller)
        var match = new Match("M-2026-FINAL", teamIndia, teamAustralia, maxOvers: 1);

        // Register Observers (Commentary + Scoreboard)
        match.RegisterObserver(new CommentaryLoggerObserver());
        match.RegisterObserver(new ConsoleScoreboardUIObserver());

        // 3. Start 1st Innings: India Batting, Starc Bowling
        match.StartMatch(battingFirst: teamIndia, openingBowler: teamAusPlayers[4]); // Starc

        // Over 1 deliveries:
        // Ball 1: Rohit hits 4
        match.RecordBall(new DeliveryInput(BallType.Normal, RunsOffBat: 4, ExtraRuns: 0, IsWicket: false));

        // Ball 2: Rohit takes single (1 run -> strike swaps to Kohli)
        match.RecordBall(new DeliveryInput(BallType.Normal, RunsOffBat: 1, ExtraRuns: 0, IsWicket: false));

        // Ball 3: Wide ball! (+1 extra, ball is re-bowled, strike does not swap)
        match.RecordBall(new DeliveryInput(BallType.Wide, RunsOffBat: 0, ExtraRuns: 1, IsWicket: false));

        // Ball 3 (Legal re-bowl): Kohli hits towering SIX!
        match.RecordBall(new DeliveryInput(BallType.Normal, RunsOffBat: 6, ExtraRuns: 0, IsWicket: false));

        // Ball 4: Kohli takes 2 runs
        match.RecordBall(new DeliveryInput(BallType.Normal, RunsOffBat: 2, ExtraRuns: 0, IsWicket: false));

        // Ball 5: WICKET! Caught at mid-off! Kohli departs
        match.RecordBall(new DeliveryInput(BallType.Normal, RunsOffBat: 0, ExtraRuns: 0, IsWicket: true, Dismissal: DismissalType.Caught, Fielder: teamAusPlayers[3]));

        // Ball 6 (Legal): Suryakumar Yadav faces, takes 1 run
        match.RecordBall(new DeliveryInput(BallType.Normal, RunsOffBat: 1, ExtraRuns: 0, IsWicket: false));

        // 4. Start 2nd Innings (Australia chases 16 runs in 1 over!)
        // Bowler: Jasprit Bumrah
        match.StartSecondInnings(openingBowler: teamIndPlayers[4]);

        // Australia chase sequence:
        // Ball 1: Travis Head hits 6
        match.RecordBall(new DeliveryInput(BallType.Normal, RunsOffBat: 6, ExtraRuns: 0, IsWicket: false));

        // Ball 2: Travis Head hits 4
        match.RecordBall(new DeliveryInput(BallType.Normal, RunsOffBat: 4, ExtraRuns: 0, IsWicket: false));

        // Ball 3: Travis Head bowled by a yorker!
        match.RecordBall(new DeliveryInput(BallType.Normal, RunsOffBat: 0, ExtraRuns: 0, IsWicket: true, Dismissal: DismissalType.Bowled));

        // Ball 4: Mitchell Marsh takes 2 runs
        match.RecordBall(new DeliveryInput(BallType.Normal, RunsOffBat: 2, ExtraRuns: 0, IsWicket: false));

        // Ball 5: Mitchell Marsh hits 4! (Target 16 reached: Australia 16 runs -> Win!)
        match.RecordBall(new DeliveryInput(BallType.Normal, RunsOffBat: 4, ExtraRuns: 0, IsWicket: false));
    }
}
```

---

## 🐍 Production-Ready Python (3.11+) Secondary Implementation

The Python counterpart mirrors the same domain boundaries and thread-safety contract as C#, using `threading.RLock` around `Match` mutations and a dedicated `StrikeRotator` service. It explicitly handles wides, byes/leg-byes, non-striker run-outs (with no bowler wicket credit), and wicket-on-over-end rotation so both languages behave identically on tricky interview edge cases.

```python
from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
import threading
from typing import List, Optional


class BallType(Enum):
    NORMAL = "NORMAL"
    WIDE = "WIDE"
    NO_BALL = "NO_BALL"
    BYE = "BYE"
    LEG_BYE = "LEG_BYE"


class DismissalType(Enum):
    BOWLED = "BOWLED"
    CAUGHT = "CAUGHT"
    RUN_OUT = "RUN_OUT"
    LBW = "LBW"
    STUMPED = "STUMPED"
    HIT_WICKET = "HIT_WICKET"


class MatchStatus(Enum):
    SCHEDULED = "SCHEDULED"
    FIRST_INNINGS_IN_PROGRESS = "FIRST_INNINGS_IN_PROGRESS"
    INNINGS_BREAK = "INNINGS_BREAK"
    SECOND_INNINGS_IN_PROGRESS = "SECOND_INNINGS_IN_PROGRESS"
    COMPLETED = "COMPLETED"
    TIED = "TIED"


@dataclass
class BatsmanStats:
    runs: int = 0
    balls_faced: int = 0
    is_out: bool = False
    dismissal_summary: str = "Not Out"

    def add_runs(self, runs_off_bat: int, ball_type: BallType) -> None:
        # Wides never count as a ball faced; No-Balls do count
        if ball_type != BallType.WIDE:
            self.balls_faced += 1
        if ball_type in (BallType.NORMAL, BallType.NO_BALL):
            self.runs += runs_off_bat

    def mark_out(self, summary: str) -> None:
        self.is_out = True
        self.dismissal_summary = summary


@dataclass
class BowlerStats:
    legal_balls_bowled: int = 0
    runs_conceded: int = 0
    wickets: int = 0

    def add_delivery(self, delivery: DeliveryInput, is_legal: bool) -> None:
        if is_legal:
            self.legal_balls_bowled += 1
        # Byes and Leg Byes are fielding extras and do not hurt bowler economy
        if delivery.ball_type not in (BallType.BYE, BallType.LEG_BYE):
            self.runs_conceded += delivery.runs_off_bat + delivery.extra_runs
        # Run-outs are never credited to the bowler
        if delivery.is_wicket and delivery.dismissal != DismissalType.RUN_OUT:
            self.wickets += 1


@dataclass
class Player:
    id: str
    name: str
    batting_stats: BatsmanStats = field(default_factory=BatsmanStats)
    bowling_stats: BowlerStats = field(default_factory=BowlerStats)


@dataclass
class Team:
    code: str
    name: str
    players: List[Player]


@dataclass(frozen=True)
class DeliveryInput:
    ball_type: BallType
    runs_off_bat: int = 0
    extra_runs: int = 0
    is_wicket: bool = False
    dismissal: Optional[DismissalType] = None
    is_striker_dismissed: bool = True
    fielder: Optional[Player] = None


@dataclass(frozen=True)
class WicketDetails:
    dismissal_type: Optional[DismissalType]
    dismissed_player: Player
    bowler_credit: Optional[Player]
    fielder_credit: Optional[Player]
    summary: str


# -------------------- Strike Rotator Domain Service --------------------
class StrikeRotator:
    """Encapsulates cricket's strike-rotation invariant cleanly outside Innings."""

    def swap_ends(self, innings: Innings) -> None:
        innings.striker, innings.non_striker = innings.non_striker, innings.striker

    def rotate_after_delivery(
        self, innings: Innings, delivery: DeliveryInput, over_ended_now: bool
    ) -> None:
        # Only physical running runs (off the bat, byes, or leg-byes) swap ends
        running_runs = delivery.runs_off_bat + (
            delivery.extra_runs
            if delivery.ball_type in (BallType.BYE, BallType.LEG_BYE)
            else 0
        )
        if running_runs % 2 == 1:
            self.swap_ends(innings)

        # Completing the 6th legal ball always swaps ends for the new over
        if over_ended_now:
            self.swap_ends(innings)


# -------------------- Observer Pattern --------------------
class MatchObserver(ABC):
    @abstractmethod
    def on_ball_bowled(self, match: Match, ball_details: str) -> None:
        pass

    @abstractmethod
    def on_over_completed(self, match: Match, over_number: int) -> None:
        pass

    @abstractmethod
    def on_wicket_fallen(self, match: Match, wicket: WicketDetails) -> None:
        pass

    @abstractmethod
    def on_match_completed(self, match: Match, result_summary: str) -> None:
        pass


class ConsoleScoreboardObserver(MatchObserver):
    def on_ball_bowled(self, match: Match, ball_details: str) -> None:
        inn = match.active_innings
        assert inn is not None
        ov = inn.total_legal_balls // 6
        b = inn.total_legal_balls % 6
        print(
            f"[{inn.batting_team.code} {inn.total_runs}/{inn.total_wickets}] "
            f"({ov}.{b} ov) | {ball_details} | Next: {inn.striker.name}*"
        )

    def on_over_completed(self, match: Match, over_number: int) -> None:
        print(f"--- End of Over {over_number} ---")

    def on_wicket_fallen(self, match: Match, wicket: WicketDetails) -> None:
        print(f"🔴 WICKET! {wicket.dismissed_player.name} ({wicket.summary})")

    def on_match_completed(self, match: Match, result_summary: str) -> None:
        print(f"🏆 {result_summary}")


# -------------------- Innings Aggregate --------------------
class Innings:
    def __init__(
        self,
        innings_number: int,
        batting_team: Team,
        bowling_team: Team,
        max_overs: int,
        opening_bowler: Player,
        target_runs: Optional[int] = None,
    ):
        self.innings_number = innings_number
        self.batting_team = batting_team
        self.bowling_team = bowling_team
        self.max_overs = max_overs
        self.target_runs = target_runs
        self.max_legal_balls = max_overs * 6

        self.total_runs = 0
        self.total_wickets = 0
        self.total_extras = 0
        self.total_legal_balls = 0

        self.striker: Player = batting_team.players[0]
        self.non_striker: Player = batting_team.players[1]
        self.next_batting_index = 2
        self.current_bowler: Player = opening_bowler
        self._strike_rotator = StrikeRotator()

    @property
    def is_completed(self) -> bool:
        if self.total_wickets >= len(self.batting_team.players) - 1:
            return True
        if self.total_legal_balls >= self.max_legal_balls:
            return True
        if self.target_runs is not None and self.total_runs >= self.target_runs:
            return True
        return False

    def change_bowler(self, new_bowler: Player) -> None:
        if (
            new_bowler.id == self.current_bowler.id
            and self.total_legal_balls > 0
            and self.total_legal_balls % 6 == 0
        ):
            raise ValueError(f"{new_bowler.name} cannot bowl two consecutive overs.")
        self.current_bowler = new_bowler

    def record_delivery(self, delivery: DeliveryInput) -> tuple[str, Optional[WicketDetails]]:
        if self.is_completed:
            raise ValueError("Innings is already completed.")

        # 1. Capture facing batsman before any dismissal or strike swap
        facing_batsman = self.striker

        # 2. Asymmetric accounting: only Normal, Bye, and Leg Bye are legal balls
        is_legal = delivery.ball_type not in (BallType.WIDE, BallType.NO_BALL)
        runs_scored = delivery.runs_off_bat + delivery.extra_runs
        self.total_runs += runs_scored
        self.total_extras += delivery.extra_runs
        if is_legal:
            self.total_legal_balls += 1

        # 3. Update individual batting and bowling stats
        facing_batsman.batting_stats.add_runs(delivery.runs_off_bat, delivery.ball_type)
        self.current_bowler.bowling_stats.add_delivery(delivery, is_legal)

        # 4. Handle wickets (including non-striker run-outs)
        wicket: Optional[WicketDetails] = None
        if delivery.is_wicket:
            self.total_wickets += 1
            dismissed = self.striker if delivery.is_striker_dismissed else self.non_striker
            bowler_credit = (
                self.current_bowler if delivery.dismissal != DismissalType.RUN_OUT else None
            )
            if delivery.dismissal == DismissalType.RUN_OUT:
                summary = (
                    f"run out ({delivery.fielder.name})"
                    if delivery.fielder
                    else "run out"
                )
            elif delivery.dismissal == DismissalType.CAUGHT and delivery.fielder:
                summary = f"c {delivery.fielder.name} b {self.current_bowler.name}"
            else:
                label = delivery.dismissal.name if delivery.dismissal else "OUT"
                summary = f"{label} b {self.current_bowler.name}"

            dismissed.batting_stats.mark_out(summary)
            wicket = WicketDetails(
                delivery.dismissal, dismissed, bowler_credit, delivery.fielder, summary
            )

            # Bring in the replacement batter *before* over-end strike rotation so a
            # wicket on the 6th legal ball still puts the surviving partner on strike
            if (
                self.total_wickets < len(self.batting_team.players) - 1
                and self.next_batting_index < len(self.batting_team.players)
            ):
                replacement = self.batting_team.players[self.next_batting_index]
                self.next_batting_index += 1
                if delivery.is_striker_dismissed:
                    self.striker = replacement
                else:
                    self.non_striker = replacement

        # 5. Apply odd-run and end-of-over strike rotation
        over_ended_now = (
            is_legal and self.total_legal_balls > 0 and self.total_legal_balls % 6 == 0
        )
        self._strike_rotator.rotate_after_delivery(self, delivery, over_ended_now)

        details = f"{facing_batsman.name} - {runs_scored} run(s) ({delivery.ball_type.name})"
        if wicket is not None:
            details = f"OUT ({wicket.dismissed_player.name}: {wicket.summary})"
        return details, wicket


# -------------------- Match Aggregate Root --------------------
class Match:
    def __init__(self, match_id: str, team1: Team, team2: Team, max_overs: int):
        self.match_id = match_id
        self.team1 = team1
        self.team2 = team2
        self.max_overs = max_overs
        self.status = MatchStatus.SCHEDULED
        self.innings1: Optional[Innings] = None
        self.innings2: Optional[Innings] = None
        self._observers: List[MatchObserver] = []
        self._lock = threading.RLock()

    def register_observer(self, obs: MatchObserver) -> None:
        with self._lock:
            if obs not in self._observers:
                self._observers.append(obs)

    @property
    def active_innings(self) -> Optional[Innings]:
        if self.status == MatchStatus.FIRST_INNINGS_IN_PROGRESS:
            return self.innings1
        if self.status == MatchStatus.SECOND_INNINGS_IN_PROGRESS:
            return self.innings2
        return None

    def start_match(self, batting_first: Team, opening_bowler: Player) -> None:
        with self._lock:
            bowling_first = self.team2 if batting_first.code == self.team1.code else self.team1
            self.innings1 = Innings(1, batting_first, bowling_first, self.max_overs, opening_bowler)
            self.status = MatchStatus.FIRST_INNINGS_IN_PROGRESS

    def start_second_innings(self, opening_bowler: Player) -> None:
        with self._lock:
            if self.status != MatchStatus.INNINGS_BREAK or self.innings1 is None:
                raise ValueError("First innings must finish before starting the second.")
            target = self.innings1.total_runs + 1
            self.innings2 = Innings(
                2,
                self.innings1.bowling_team,
                self.innings1.batting_team,
                self.max_overs,
                opening_bowler,
                target_runs=target,
            )
            self.status = MatchStatus.SECOND_INNINGS_IN_PROGRESS

    def record_ball(self, delivery: DeliveryInput) -> None:
        with self._lock:
            inn = self.active_innings
            if not inn:
                raise ValueError("No active innings.")

            legal_before = inn.total_legal_balls
            details, wicket = inn.record_delivery(delivery)

            for obs in self._observers:
                obs.on_ball_bowled(self, details)
                if wicket is not None:
                    obs.on_wicket_fallen(self, wicket)

            if inn.total_legal_balls > legal_before and inn.total_legal_balls % 6 == 0:
                for obs in self._observers:
                    obs.on_over_completed(self, inn.total_legal_balls // 6)

            if inn.is_completed:
                self._handle_innings_completion()

    def _handle_innings_completion(self) -> None:
        if self.status == MatchStatus.FIRST_INNINGS_IN_PROGRESS:
            self.status = MatchStatus.INNINGS_BREAK
        elif self.status == MatchStatus.SECOND_INNINGS_IN_PROGRESS:
            self.status = MatchStatus.COMPLETED
            assert self.innings1 and self.innings2
            if self.innings2.total_runs >= (self.innings2.target_runs or 0):
                wickets_left = (
                    len(self.innings2.batting_team.players) - 1 - self.innings2.total_wickets
                )
                res = f"{self.innings2.batting_team.name} won by {wickets_left} wickets!"
            elif self.innings2.total_runs < self.innings1.total_runs:
                diff = self.innings1.total_runs - self.innings2.total_runs
                res = f"{self.innings1.batting_team.name} won by {diff} runs!"
            else:
                self.status = MatchStatus.TIED
                res = "Match TIED! Super Over needed!"

            for obs in self._observers:
                obs.on_match_completed(self, res)


if __name__ == "__main__":
    india = Team("IND", "India", [Player("I1", "Rohit"), Player("I2", "Kohli"), Player("I3", "SKY"), Player("I4", "Hardik"), Player("I5", "Bumrah")])
    aus = Team("AUS", "Australia", [Player("A1", "Head"), Player("A2", "Warner"), Player("A3", "Marsh"), Player("A4", "Maxwell"), Player("A5", "Starc")])

    match = Match("M-EDGE-TEST", india, aus, max_overs=1)
    match.register_observer(ConsoleScoreboardObserver())
    match.start_match(india, aus.players[4])

    # Trace: odd run, wide re-bowl, non-striker run-out, bye, dot, wicket on 6th legal ball
    match.record_ball(DeliveryInput(BallType.NORMAL, runs_off_bat=1))
    match.record_ball(DeliveryInput(BallType.WIDE, extra_runs=1))
    match.record_ball(DeliveryInput(BallType.NORMAL, is_wicket=True, dismissal=DismissalType.RUN_OUT, is_striker_dismissed=False, fielder=aus.players[3]))
    match.record_ball(DeliveryInput(BallType.BYE, extra_runs=1))
    match.record_ball(DeliveryInput(BallType.NORMAL, runs_off_bat=0))
    match.record_ball(DeliveryInput(BallType.NORMAL, runs_off_bat=0))
    match.record_ball(DeliveryInput(BallType.NORMAL, is_wicket=True, dismissal=DismissalType.CAUGHT, fielder=aus.players[3]))
```

---

## 🗣️ Senior Interviewer Discussion & Trade-offs (Staff Level)

In the final five minutes of an interview, shift from class mechanics to production defense. The table below pairs the most common Staff-level follow-up questions with concrete architectural answers tied back to our stadium scorebook analogy.

| Question / Follow-up | Senior / Staff Engineering Defense |
| :--- | :--- |
| **"How do you handle high-throughput live delivery broadcasts to 50M+ concurrent users?"** | The scoring engine acts as a single-writer event stream. When `RecordBall` succeeds, it publishes an immutable `BallBowledEvent` to an **Apache Kafka topic** partitioned by `MatchId`. A fleet of stateless WebSocket edge gateways (Node.js/Go/ASP.NET SignalR) consume from Kafka/Redis Pub-Sub and fan out updates over persistent WebSocket/SSE connections to mobile clients. The relational database is never in the live read path; the scoreboard state is cached in Redis with sub-millisecond TTL. |
| **"Why is Event Sourcing the ideal paradigm for a cricket scoring engine?"** | Cricket rules frequently require rollbacks (e.g. Third Umpire review confirms No-Ball after a batsman walked off for caught-behind; or DRS overturns LBW). In traditional CRUD mutation, undoing requires complex reverse-mutation logic. With **Event Sourcing**, every ball is an immutable event in an `Events` append-only log. To overturn a decision, we mark the event void or append a `DecisionOverturnedEvent`, and replay the over's events from the start of the over in `< 5ms`. |
| **"How does the system ensure strike rotation accuracy on short-runs or penalty runs?"** | In international cricket, short-runs (where a batsman does not cross the crease line) are deducted post-delivery by the umpire. Our `StrikeRotator` accepts an explicit compensation command `AdjustStrike(Innings)` if the umpire signals short-run, ensuring the scoreboard matches on-field match referee sheets. |
| **"How do you prevent duplicate deliveries if the scorer's tablet loses internet connection?"** | Every delivery submission includes a monotonic `BallSequenceId` (e.g. `M1_INN1_O1_B3`). The scoring service validates that incoming balls arrive in strict monotonically increasing sequence. Duplicate submissions with an already committed `BallSequenceId` return HTTP 200 with the existing cached state (Idempotent API design). |
| **"How would you model Duckworth-Lewis-Stern (DLS) rain interruption targets?"** | We extract target calculation into a `ITargetCalculationStrategy` (Standard Target, DLS Strategy, VJD Method). When rain reduces available overs, the `DlsStrategy` consumes resource percentage tables based on wickets in hand and overs remaining to dynamically recalibrate `Innings.TargetRuns`. |
