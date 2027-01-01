# 28. Real-Time Transaction Fraud Detection Engine: Sliding Window & Rules Pipeline

> **Problem Scope:** Design a high-throughput financial transaction validation and fraud detection engine (LeetCode 1169 / Stripe & Visa Fraud Shield) supporting high-value anomaly detection, impossible-travel location hops within 60-minute sliding windows, and a pluggable rules specification pipeline.

> [!TIP]
> **One-Minute Intuition:** Picture a busy bank clerk sitting behind a counter checking paper receipts as they arrive. Instead of walking down to the basement archive to compare a new receipt against every purchase the customer ever made, the clerk keeps only the last 60 minutes of receipts laid out on the desk. When a new receipt lands, the clerk sweeps any slip older than 60 minutes into the trash, checks the few remaining slips on the desk for a different city, and immediately catches two purchases in London and New York made 30 minutes apart.

---

## 🏛️ Phase 1: Requirements & Non-Functional Requirements (NFRs)

At payment-gateway scale, comparing every incoming transaction against a customer's entire historical ledger breaks down fast. As a loyal user accumulates thousands of purchases over years, a naive `O(N^2)` scan turns every card swipe into a slow, CPU-heavy lookup that stalls checkout latency. Before writing code, we need to lock down the exact fraud checks the business cares about and define the performance, concurrency, and precision guardrails that keep the engine responsive under load.

### Functional Requirements
1. **Transaction Ingestion & Parsing:** The engine must ingest structured transaction payloads containing `Id`, `UserId`, `Amount`, `City`, and `TimestampUtc` so downstream rules have a consistent contract to inspect.
2. **Pluggable Fraud Rules (Strategy / Specification Pattern):** New fraud heuristics change frequently, so each check should plug in as an independent rule:
   - **High-Value Anomaly:** Flag any single transaction whose `Amount` strictly exceeds `1,000` so unusually large charges are routed for review immediately.
   - **Impossible Travel / Geographic Hop:** Flag transactions where the same user completes a purchase in a different city within a 60-minute window (`|T1 - T2| <= 60 minutes` and `City1 != City2`).
   - **Velocity Anomaly:** Support future rules that flag users who exceed `N` transactions inside a 5-minute tumbling window, catching automated card-testing bursts.
3. **Dual Flagging:** Whenever an impossible-travel violation occurs, both the incoming transaction and the earlier conflicting transaction must be flagged as suspicious, while avoiding duplicate alerts if a third transaction also conflicts with an already-flagged record.
4. **Audit Reporting:** The engine must return a queryable feed of flagged transactions paired with their matched rule codes, human-readable reasons, and detection timestamps so analysts can audit every decision.

### Non-Functional Requirements
1. **Latency & Algorithmic Complexity:** A naive full-history comparison requires `O(N^2)` work across a user's lifetime transactions, which degrades steadily over time. In production, we maintain a **sliding time window deque** per user and prune transactions older than 60 minutes on every arrival, achieving amortized `O(1)` eviction and `O(W)` evaluation time per incoming transaction (where `W` is the small number of active transactions inside the current window).
2. **Concurrency & Thread Safety:** Thousands of users transact simultaneously across distributed payment gateways. By sharding window state per `UserId` with lock striping, independent customers are evaluated in parallel without fighting over a single global lock.
3. **Financial Precision:** All monetary amounts must use 128-bit `decimal` in C# and `Decimal` in Python to prevent binary floating-point rounding bugs on boundary values like `1000.00`.

---

## 🏛️ Phase 2: Core Domain Contracts

Separating data shapes from evaluation logic keeps a fraud engine easy to test and safe to run concurrently. By modeling `Transaction` and `FraudAlert` as immutable records, multiple fraud rules can inspect the same transaction snapshot without accidentally mutating shared fields mid-flight. Meanwhile, the thin `IFraudRule` interface decouples fraud policy from sliding-window storage: the orchestrator owns thread-safe window pruning, while each rule focuses strictly on inspecting the current transaction against recent history.

```csharp
public record Transaction(
    string Id,
    string UserId,
    decimal Amount,
    string City,
    DateTimeOffset TimestampUtc
);

public record FraudAlert(string TransactionId, string RuleCode, string Reason, DateTimeOffset DetectedAt);

public interface IFraudRule
{
    string RuleCode { get; }
    IEnumerable<FraudAlert> Evaluate(Transaction current, IReadOnlyList<Transaction> userRecentHistory);
}

public interface IFraudDetectionEngine
{
    IReadOnlyList<FraudAlert> ProcessTransaction(Transaction transaction);
}
```

---

## 🏛️ Phase 3: Class & Pipeline Modeling

### Sliding Window Fraud Detection Flowchart
```mermaid
flowchart TD
    Txn["Incoming Transaction:<br/>Alice, New York, 10:15, 1,200 USD"] --> Shard["Lookup User Sliding Window<br/>(Locked by UserId)"]
    Shard --> Evict["Evict Transactions Older Than 09:15<br/>(10:15 minus 60m)"]
    Evict --> R1{"Rule 1: High Value?<br/>Amount exceeds 1,000 USD"}
    R1 -->|Yes| Flag1["Emit Alert: HighValueAnomaly"]
    R1 -->|No| R2
    Flag1 --> R2{"Rule 2: Impossible Travel?<br/>City differs and within 60m"}
    R2 -->|Found London at 09:45| Flag2["Emit Alert: ImpossibleTravelHop<br/>(Deduplicated Dual Flag)"]
    R2 -->|No| Append["Append Current Txn to Window"]
    Flag2 --> Append
    Append --> ReturnAlerts["Return Aggregated Fraud Alerts"]
```

### Domain Class Diagram
```mermaid
classDiagram
    direction TB

    class Transaction {
        +string Id
        +string UserId
        +decimal Amount
        +string City
        +DateTimeOffset TimestampUtc
    }

    class FraudAlert {
        +string TransactionId
        +string RuleCode
        +string Reason
        +DateTimeOffset DetectedAt
    }

    class IFraudRule {
        <<interface>>
        +string RuleCode
        +Evaluate(Transaction, List~Transaction~) List~FraudAlert~
    }

    class HighValueRule {
        -decimal _threshold
        -TimeProvider _timeProvider
        +Evaluate(Transaction, List~Transaction~) List~FraudAlert~
    }

    class ImpossibleTravelRule {
        -TimeSpan _windowDuration
        -TimeProvider _timeProvider
        -ConcurrentDictionary~string, byte~ _flaggedTransactionIds
        +Evaluate(Transaction, List~Transaction~) List~FraudAlert~
    }

    class UserTransactionWindow {
        -LinkedList~Transaction~ _window
        -ReaderWriterLockSlim _lock
        +PruneOlderThan(DateTimeOffset cutoff)
        +Add(Transaction txn)
        +GetRecentHistory() List~Transaction~
        +Dispose()
    }

    class FraudDetectionEngine {
        -ConcurrentDictionary~string, UserTransactionWindow~ _userWindows
        -List~IFraudRule~ _rules
        +ProcessTransaction(Transaction) List~FraudAlert~
        +Dispose()
    }

    IFraudRule <|.. HighValueRule
    IFraudRule <|.. ImpossibleTravelRule
    FraudDetectionEngine o-- IFraudRule
    FraudDetectionEngine o-- UserTransactionWindow
    UserTransactionWindow o-- Transaction
```

---

## 🏛️ Phase 4: Algorithmic & Concurrency Patterns

The main reason this design scales smoothly is that sliding-window deque eviction continuously shrinks the working set from `N` (every transaction a user has ever made) down to `W` (only the transactions still inside the active 60-minute window). Because entries enter in chronological order and expire from the front, eviction removes each transaction at most once over its entire lifetime, turning an expensive history scan into a lightweight, bounded check.

1. **Sliding Window Pruning (`O(W)` vs `O(N^2)`):** Each user's recent transactions sit chronologically inside a doubly linked list or deque so the oldest entries are always at the head. Whenever a new transaction arrives, the engine pops every expired entry where `Timestamp < Current - 60 minutes` in `O(1)` time per popped item. In real payment traffic, the remaining active window size `W` is typically fewer than 10 transactions per user instead of their entire multi-year account history.
2. **Strategy / Pipeline Pattern (`IFraudRule`):** Keeping every fraud check behind a shared `IFraudRule` contract satisfies the Open-Closed Principle (`OCP`). When the risk team requests a new heuristic such as an `MccVelocityRule` or a `CryptocurrencyExemptionRule`, you implement a new class and register it with the engine without editing the core ingestion loop.
3. **Lock Striping by `UserId`:** Storing a dedicated `UserTransactionWindow` per user inside a concurrent dictionary isolates synchronization to a single customer account. Thousands of users can be evaluated in parallel across CPU cores, and contention only ever occurs if the same user fires overlapping requests at the exact same millisecond.

> [!NOTE]
> **30-Second Interview Talk Track (Lock Striping vs. Global Locks):** "A single global lock protects shared memory, but it forces Alice's coffee purchase in London to wait behind Bob's flight booking in Tokyo—destroying throughput at payment-gateway scale. Because fraud rules here only compare a user against their own 60-minute history, we stripe locks by `UserId`. A `ConcurrentDictionary` hands out each user's dedicated window without blocking unrelated accounts, and a `ReaderWriterLockSlim` lets concurrent rule snapshots read safely while keeping pruning and appends serialized per user."

---

## 🏛️ Phase 5: Production-Ready Idiomatic Implementations

Before diving into the code, notice three production details that interviewers specifically look for in a senior-level submission:

1. **Deduplicated Dual Flagging:** If Alice swipes in London at 09:45, then New York at 10:00, and then Paris at 10:15, a naive loop flags the 09:45 London transaction twice. Both implementations below track already-flagged transaction IDs so each conflicting transaction emits its impossible-travel alert once.
2. **Deterministic Time via Clock Injection:** Calling `DateTimeOffset.UtcNow` (or `datetime.now`) directly makes unit tests flaky and prevents clean historical replay under clock skew. By injecting `TimeProvider` in C# and a `clock` callable in Python, production uses the system clock while tests inject a frozen fake clock.
3. **Out-of-Order Timestamps & Resource Cleanup:** Network retries can deliver an older mobile receipt a few seconds after a newer one. Using absolute time differences (`.Duration()` in C# and `abs(...)` in Python) catches conflicts regardless of arrival order, while `IDisposable` ensures every `ReaderWriterLockSlim` handle is released cleanly during shutdown.

### C# (.NET 8 / 9) Primary Implementation

```csharp
using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Linq;
using System.Threading;

namespace FraudDetectionEngine;

public record Transaction(
    string Id,
    string UserId,
    decimal Amount,
    string City,
    DateTimeOffset TimestampUtc
);

public record FraudAlert(string TransactionId, string RuleCode, string Reason, DateTimeOffset DetectedAt);

// -------------------- Strategy Pattern (Fraud Rules) --------------------
public interface IFraudRule
{
    string RuleCode { get; }
    IEnumerable<FraudAlert> Evaluate(Transaction current, IReadOnlyList<Transaction> userRecentHistory);
}

public class HighValueRule : IFraudRule
{
    private readonly decimal _threshold;
    private readonly TimeProvider _timeProvider;
    public string RuleCode => "HIGH_VALUE_ANOMALY";

    public HighValueRule(decimal threshold = 1000m, TimeProvider? timeProvider = null)
    {
        _threshold = threshold;
        // Inject TimeProvider so unit tests can assert deterministic DetectedAt timestamps.
        _timeProvider = timeProvider ?? TimeProvider.System;
    }

    public IEnumerable<FraudAlert> Evaluate(Transaction current, IReadOnlyList<Transaction> userRecentHistory)
    {
        if (current.Amount > _threshold)
        {
            yield return new FraudAlert(
                current.Id,
                RuleCode,
                $"Transaction amount {current.Amount:F2} exceeds threshold of {_threshold:F2}.",
                _timeProvider.GetUtcNow()
            );
        }
    }
}

public class ImpossibleTravelRule : IFraudRule
{
    private readonly TimeSpan _windowDuration;
    private readonly TimeProvider _timeProvider;
    // Tracks transaction IDs already alerted so repeated subsequent conflicts never emit duplicates.
    // In a long-running service, evict IDs on the same TTL as the sliding window or deduplicate downstream.
    private readonly ConcurrentDictionary<string, byte> _flaggedTransactionIds = new();
    public string RuleCode => "IMPOSSIBLE_TRAVEL_HOP";

    public ImpossibleTravelRule(TimeSpan? windowDuration = null, TimeProvider? timeProvider = null)
    {
        _windowDuration = windowDuration ?? TimeSpan.FromMinutes(60);
        _timeProvider = timeProvider ?? TimeProvider.System;
    }

    public IEnumerable<FraudAlert> Evaluate(Transaction current, IReadOnlyList<Transaction> userRecentHistory)
    {
        var currentAlreadyAlerted = false;

        foreach (var past in userRecentHistory)
        {
            if (past.Id == current.Id) continue;

            // Use Duration() so slightly out-of-order arrivals still compare absolute time distance.
            var timeDiff = (current.TimestampUtc - past.TimestampUtc).Duration();
            if (timeDiff <= _windowDuration && !string.Equals(past.City, current.City, StringComparison.OrdinalIgnoreCase))
            {
                var detectedAt = _timeProvider.GetUtcNow();

                // Emit the alert for the incoming transaction only once even if multiple past hits match.
                if (!currentAlreadyAlerted && _flaggedTransactionIds.TryAdd(current.Id, 0))
                {
                    currentAlreadyAlerted = true;
                    yield return new FraudAlert(
                        current.Id,
                        RuleCode,
                        $"Different city '{current.City}' within {timeDiff.TotalMinutes:F0}m of prior transaction in '{past.City}' (Txn: {past.Id}).",
                        detectedAt
                    );
                }

                // Dual-flag the historical transaction only if it has not already been alerted.
                if (_flaggedTransactionIds.TryAdd(past.Id, 0))
                {
                    yield return new FraudAlert(
                        past.Id,
                        RuleCode,
                        $"Conflicting geographic location with subsequent transaction '{current.Id}' in '{current.City}'.",
                        detectedAt
                    );
                }
            }
        }
    }
}

// -------------------- User Sliding Window Storage --------------------
public sealed class UserTransactionWindow : IDisposable
{
    private readonly LinkedList<Transaction> _window = new();
    private readonly ReaderWriterLockSlim _lock = new();
    private int _disposed;

    public void PruneOlderThan(DateTimeOffset cutoff)
    {
        ThrowIfDisposed();
        _lock.EnterWriteLock();
        try
        {
            while (_window.Count > 0 && _window.First!.Value.TimestampUtc < cutoff)
            {
                _window.RemoveFirst();
            }
        }
        finally
        {
            _lock.ExitWriteLock();
        }
    }

    public IReadOnlyList<Transaction> GetRecentHistory()
    {
        ThrowIfDisposed();
        _lock.EnterReadLock();
        try
        {
            return _window.ToList();
        }
        finally
        {
            _lock.ExitReadLock();
        }
    }

    public void Append(Transaction txn)
    {
        ThrowIfDisposed();
        _lock.EnterWriteLock();
        try
        {
            _window.AddLast(txn);
        }
        finally
        {
            _lock.ExitWriteLock();
        }
    }

    private void ThrowIfDisposed()
    {
        ObjectDisposedException.ThrowIf(Volatile.Read(ref _disposed) == 1, this);
    }

    public void Dispose()
    {
        // Ensure the underlying OS/runtime lock handle is released exactly once.
        if (Interlocked.Exchange(ref _disposed, 1) == 0)
        {
            _lock.Dispose();
        }
    }
}

// -------------------- Fraud Engine Orchestrator --------------------
public sealed class FraudDetectionEngine : IFraudDetectionEngine, IDisposable
{
    private readonly ConcurrentDictionary<string, UserTransactionWindow> _userWindows = new();
    private readonly IReadOnlyList<IFraudRule> _rules;
    private readonly TimeSpan _historyRetention;
    private int _disposed;

    public FraudDetectionEngine(
        IEnumerable<IFraudRule>? rules = null,
        TimeSpan? historyRetention = null,
        TimeProvider? timeProvider = null)
    {
        var clock = timeProvider ?? TimeProvider.System;
        var retention = historyRetention ?? TimeSpan.FromMinutes(60);

        _rules = rules?.ToList() ?? new List<IFraudRule>
        {
            new HighValueRule(1000m, clock),
            new ImpossibleTravelRule(retention, clock)
        };
        _historyRetention = retention;
    }

    public IReadOnlyList<FraudAlert> ProcessTransaction(Transaction transaction)
    {
        ObjectDisposedException.ThrowIf(Volatile.Read(ref _disposed) == 1, this);
        if (transaction == null) throw new ArgumentNullException(nameof(transaction));

        var userWindow = _userWindows.GetOrAdd(transaction.UserId, _ => new UserTransactionWindow());

        // 1. Evict entries older than cutoff
        var cutoff = transaction.TimestampUtc - _historyRetention;
        userWindow.PruneOlderThan(cutoff);

        // 2. Fetch active window snapshot
        var recentHistory = userWindow.GetRecentHistory();

        // 3. Evaluate rules pipeline
        var alerts = new List<FraudAlert>();
        foreach (var rule in _rules)
        {
            alerts.AddRange(rule.Evaluate(transaction, recentHistory));
        }

        // 4. Append current transaction to window
        userWindow.Append(transaction);

        return alerts;
    }

    public void Dispose()
    {
        if (Interlocked.Exchange(ref _disposed, 1) == 0)
        {
            foreach (var window in _userWindows.Values)
            {
                window.Dispose();
            }
            _userWindows.Clear();
        }
    }
}
```

---

### Python (3.11+) Secondary Implementation

```python
from __future__ import annotations
from abc import ABC, abstractmethod
from collections import deque
from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
from decimal import Decimal
import threading
from typing import Callable, Dict, List, Optional, Set

@dataclass(frozen=True)
class Transaction:
    id: str
    user_id: str
    amount: Decimal
    city: str
    timestamp_utc: datetime

@dataclass(frozen=True)
class FraudAlert:
    transaction_id: str
    rule_code: str
    reason: str
    detected_at: datetime

def _utc_now() -> datetime:
    return datetime.now(timezone.utc)

# -------------------- Strategy Pattern (Rules) --------------------
class FraudRule(ABC):
    @property
    @abstractmethod
    def rule_code(self) -> str:
        pass

    @abstractmethod
    def evaluate(self, current: Transaction, history: List[Transaction]) -> List[FraudAlert]:
        pass

class HighValueRule(FraudRule):
    def __init__(
        self,
        threshold: Decimal = Decimal("1000.00"),
        clock: Callable[[], datetime] = _utc_now,
    ):
        self.threshold = threshold
        # Inject clock callable so unit tests remain deterministic.
        self._clock = clock

    @property
    def rule_code(self) -> str:
        return "HIGH_VALUE_ANOMALY"

    def evaluate(self, current: Transaction, history: List[Transaction]) -> List[FraudAlert]:
        if current.amount > self.threshold:
            return [FraudAlert(
                transaction_id=current.id,
                rule_code=self.rule_code,
                reason=f"Transaction {current.amount} exceeds {self.threshold}",
                detected_at=self._clock()
            )]
        return []

class ImpossibleTravelRule(FraudRule):
    def __init__(
        self,
        window_duration: timedelta = timedelta(minutes=60),
        clock: Callable[[], datetime] = _utc_now,
    ):
        self.window_duration = window_duration
        self._clock = clock
        # Guard flagged IDs so concurrent evaluations never emit duplicate alerts.
        self._flagged_ids: Set[str] = set()
        self._lock = threading.Lock()

    @property
    def rule_code(self) -> str:
        return "IMPOSSIBLE_TRAVEL_HOP"

    def evaluate(self, current: Transaction, history: List[Transaction]) -> List[FraudAlert]:
        alerts: List[FraudAlert] = []
        current_alerted = False

        for past in history:
            if past.id == current.id:
                continue
            # Use abs() so slightly out-of-order arrivals compare absolute time distance.
            time_delta = abs(current.timestamp_utc - past.timestamp_utc)
            if time_delta <= self.window_duration and past.city.lower() != current.city.lower():
                detected_at = self._clock()
                with self._lock:
                    if not current_alerted and current.id not in self._flagged_ids:
                        self._flagged_ids.add(current.id)
                        current_alerted = True
                        alerts.append(FraudAlert(
                            transaction_id=current.id,
                            rule_code=self.rule_code,
                            reason=f"Location '{current.city}' within {time_delta.total_seconds() / 60:.0f}m of '{past.city}' (Txn: {past.id})",
                            detected_at=detected_at
                        ))
                    if past.id not in self._flagged_ids:
                        self._flagged_ids.add(past.id)
                        alerts.append(FraudAlert(
                            transaction_id=past.id,
                            rule_code=self.rule_code,
                            reason=f"Geographic conflict with later transaction '{current.id}' in '{current.city}'",
                            detected_at=detected_at
                        ))
        return alerts

# -------------------- User Window & Orchestrator --------------------
class UserTransactionWindow:
    def __init__(self):
        self._deque: deque[Transaction] = deque()
        self._lock = threading.RLock()

    def prune_older_than(self, cutoff: datetime) -> None:
        with self._lock:
            while self._deque and self._deque[0].timestamp_utc < cutoff:
                self._deque.popleft()

    def get_history(self) -> List[Transaction]:
        with self._lock:
            return list(self._deque)

    def append(self, txn: Transaction) -> None:
        with self._lock:
            self._deque.append(txn)

class FraudDetectionEngine:
    def __init__(
        self,
        rules: Optional[List[FraudRule]] = None,
        retention: timedelta = timedelta(minutes=60),
        clock: Callable[[], datetime] = _utc_now,
    ):
        self._rules = rules or [
            HighValueRule(clock=clock),
            ImpossibleTravelRule(window_duration=retention, clock=clock),
        ]
        self._retention = retention
        self._user_windows: Dict[str, UserTransactionWindow] = {}
        self._lock = threading.RLock()

    def process_transaction(self, transaction: Transaction) -> List[FraudAlert]:
        with self._lock:
            if transaction.user_id not in self._user_windows:
                self._user_windows[transaction.user_id] = UserTransactionWindow()
            user_window = self._user_windows[transaction.user_id]

        cutoff = transaction.timestamp_utc - self._retention
        user_window.prune_older_than(cutoff)
        history = user_window.get_history()

        alerts: List[FraudAlert] = []
        for rule in self._rules:
            alerts.extend(rule.evaluate(transaction, history))

        user_window.append(transaction)
        return alerts
```

---

## 🏛️ Phase 6: Extensibility Drill & Edge Cases

| Edge Case | Failure Mode / Trap | Production Solution |
| :--- | :--- | :--- |
| **Exact 60-Minute Boundary Collision** | Transaction at 10:00:00 and next at 11:00:00. | Use an inclusive comparison (`<= 60 minutes`) so exact boundary anomalies are consistently flagged. |
| **Out-of-Order Network Ingestion** | Mobile app retries send 10:00 txn after 10:05 txn already arrived. | Sort user deque chronologically upon insertion using binary search insertion or an event-time reordering buffer. |
| **Adjacent Metro Border Cities** | User buys coffee in Kansas City, KS and groceries in Kansas City, MO 5 minutes later. | Replace raw `City != City` check with geospatial coordinates: `HaversineDistance(loc1, loc2) / timeDiff > maxPlausibleFlightSpeed (800 km/h)`. |
| **High Frequency Trading / Rapid Micro-transactions** | 500 micro-purchases exhaust memory. | Sliding window strictly discards expired items and enforces a maximum memory capacity per user window. |
| **Distributed Multi-Node Scale** | Transactions stream into 100 Kubernetes worker pods. | Partition the stream by `UserId` (Kafka key hashing) so all transactions for Alice route to the same pod worker, preserving in-memory sliding window state without cross-network locks. |
