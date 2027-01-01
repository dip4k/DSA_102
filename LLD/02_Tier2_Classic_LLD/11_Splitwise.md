# 11. Splitwise: Expense Sharing & Debt Settlement Engine

> **Problem Scope:** Design an in-memory expense-sharing system (like Splitwise) supporting multiple split strategies (`Equal`, `Exact`, `Percentage`), group ledgers, and a greedy debt simplification engine that reduces an `N`-person web of debts down to at most `N - 1` settlement payments.

---

## 💡 Intuitive Hook: The Shared Road-Trip Cash Box

Imagine four friends taking a weekend road trip with a single imaginary cash box sitting on the dashboard (just like a zero-sum poker pot). Every time someone pays for gas, lunch, or hotel parking out of their own pocket, it is as if they dropped that money into the shared box. Every time friends split a bill, each person effectively owes their share back to the box. Because the box itself never creates or destroys money, the sum of everyone's net balance must always equal exactly **\$0.00**—every dollar paid in equals a dollar consumed.

That single mental model unlocks the entire Splitwise design. Instead of tracking a tangled spiderweb of "Alice owes Bob for gas, Bob owes Charlie for lunch, Charlie owes Alice for coffee," you only need to know each person's net position relative to the cash box. Once you collapse the history into one number per person, simplifying debts becomes a clean matching problem between people owed money and people who owe money.

---

## 🏛️ Phase 1: Requirements & Non-Functional Requirements (NFRs)

In an interview, start by locking down what the system must do and which failure modes matter most—especially money precision and concurrent writes. Users need to group expenses cleanly, split bills flexibly without losing pennies, and settle up in as few bank transfers as possible.

### Functional Requirements
1. **User & Group Management:** Users can create groups and add friends, and expenses can be recorded either inside a group ledger or standalone between individuals.
2. **Flexible Split Strategies:**
   - **EQUAL:** Split the total evenly among participants. Any fractional remainder cents (for example, \$100 split among 3 users becomes \$33.34, \$33.33, and \$33.33) must be deterministically allocated so no penny disappears.
   - **EXACT:** Fixed exact amounts are specified per user, and the sum of those splits must match the total bill before the ledger is updated.
   - **PERCENTAGE:** Percentages are specified per user and must add up to 100.0% so the entire bill is accounted for.
3. **Ledger & Balance Sheet:** Track each participant's net balance inside a group so the system can immediately report who is owed money and who owes money.
4. **Debt Simplification (`SimplifyDebts`):** Transform a complex cyclic graph of cross-debts into a **minimal directed acyclic graph (DAG)**—a one-way payment chart with no circular debt loops—using a greedy Min-Cash-Flow algorithm.

### Non-Functional Requirements
1. **Monetary Precision:** Strictly use 128-bit `decimal` in C# and `Decimal` in Python. Reject binary floating-point types (`double`/`float`) everywhere to eliminate **IEEE-754 rounding drift**, where binary floats turn `0.1 + 0.2` into `0.30000000000000004` and silently leak pennies over hundreds of transactions.
2. **Thread Safety & Concurrency:** Multiple group members can record expenses at the same time. Ledgers are isolated per `GroupId` with reader-writer lock striping so concurrent writes in different groups never block one another and race conditions cannot corrupt balances.
3. **Data Integrity & Invariants:**
   - The sum of individual split amounts must match the total expense amount (enforced within a tight validation tolerance of `0.001m` to catch real input mistakes).
   - The net global balance across all users must sum to exactly \$0.00 at all times (conservation of money).
4. **Algorithmic Bounds:**
   - Expense addition runs in `O(M)` time, where `M` is the number of participants on that bill.
   - Balance lookup runs in `O(1)` time per user because net balances are maintained incrementally on write.
   - Debt simplification runs in `O(K log K)` time, where `K` is the number of users with non-zero balances.

---

## 🏛️ Phase 2: Core Domain Contracts

Before jumping into concrete classes, define the thin boundaries that keep business rules flexible and testable. Following Interface Segregation, each contract owns one clear responsibility: `ISplitStrategy` validates and computes how a bill is divided, `IExpenseRepository` abstracts persistence so you can swap in-memory storage for a database later, and `IDebtSimplifier` isolates the graph-settlement algorithm so you can test or upgrade it independently.

```csharp
public enum SplitType { Equal, Exact, Percentage }

public record Money(decimal Amount, string Currency = "USD");

public interface ISplitStrategy
{
    SplitType Type { get; }
    void ValidateAndComputeSplits(decimal totalAmount, List<Split> splits);
}

public interface IExpenseRepository
{
    void Save(Expense expense);
    IEnumerable<Expense> GetByGroup(string groupId);
}

public interface IDebtSimplifier
{
    IReadOnlyList<SettlementTransaction> Simplify(IReadOnlyDictionary<string, decimal> netBalances);
}
```

---

## 🏛️ Phase 3: Class & Flow Modeling

With the contracts in place, model both the static structure (who owns what) and the dynamic settlement flow (how tangled debts collapse into minimal payments).

### Domain Class Diagram

In the class diagram below, `Expense` composes a list of `Split` records (`EqualSplit`, `ExactSplit`, or `PercentageSplit`), while each `Group` aggregates its `User` members and owns a dedicated `ReaderWriterLockSlim` so concurrency stays isolated at the group level. Meanwhile, the three concrete strategy classes implement `ISplitStrategy`, keeping split math completely decoupled from the `Expense` entity itself.
```mermaid
classDiagram
    class User {
        +string Id
        +string Name
        +string Email
    }

    class Group {
        +string Id
        +string Name
        +List~string~ MemberIds
        +ReaderWriterLockSlim Lock
    }

    class Split {
        <<abstract>>
        +string UserId
        +decimal Amount
    }

    class EqualSplit {
        +EqualSplit(string userId)
    }

    class ExactSplit {
        +ExactSplit(string userId, decimal amount)
    }

    class PercentageSplit {
        +decimal Percentage
        +PercentageSplit(string userId, decimal percentage)
    }

    class ISplitStrategy {
        <<interface>>
        +SplitType Type
        +ValidateAndComputeSplits(decimal total, List~Split~ splits)
    }

    class EqualSplitStrategy {
        +ValidateAndComputeSplits(decimal total, List~Split~ splits)
    }

    class PercentageSplitStrategy {
        +ValidateAndComputeSplits(decimal total, List~Split~ splits)
    }

    class ExactSplitStrategy {
        +ValidateAndComputeSplits(decimal total, List~Split~ splits)
    }

    class Expense {
        +string Id
        +string Description
        +decimal TotalAmount
        +string PaidById
        +string GroupId
        +List~Split~ Splits
        +DateTime CreatedAt
    }

    Split <|-- EqualSplit
    Split <|-- ExactSplit
    Split <|-- PercentageSplit
    ISplitStrategy <|.. EqualSplitStrategy
    ISplitStrategy <|.. PercentageSplitStrategy
    ISplitStrategy <|.. ExactSplitStrategy
    Expense *-- Split
    Group o-- User
```

### 4-Person Napkin Trace: Collapsing Cyclic Debts

Before looking at the flowchart, trace a concrete 4-person trip by hand. Suppose four friends (`K = 4`) rack up four tangled, cyclic IOUs:

- Alice owes Bob \$50
- Bob owes Charlie \$35
- Charlie owes Alice \$20
- Dave owes Bob \$30

Instead of settling all four pairwise IOUs, compute each person's single net balance (`Total Owed to Them - Total They Owe`):

- **Alice:** `+\$20 - \$50 = -\$30.00` (Debtor)
- **Bob:** `+\$50 + \$30 - \$35 = +\$45.00` (Creditor)
- **Charlie:** `+\$35 - \$20 = +\$15.00` (Creditor)
- **Dave:** `-\$30.00` (Debtor)

Notice the cash-box invariant holds: `-\$30 + \$45 + \$15 - \$30 = \$0.00`. Now watch the greedy Min-Cash-Flow algorithm pair the largest creditor with the largest debtor at each step:

| Step | Creditors Heap (Max First) | Debtors Heap (Largest Debt First) | Payment Emitted | Remaining After Step |
| :--- | :--- | :--- | :--- | :--- |
| **1** | Bob (`+\$45`), Charlie (`+\$15`) | Alice (`-\$30`), Dave (`-\$30`) | **Alice pays Bob \$30.00** | Alice hits `\$0.00`; Bob drops to `+\$15.00` and is **reinserted** |
| **2** | Bob (`+\$15`), Charlie (`+\$15`) | Dave (`-\$30`) | **Dave pays Bob \$15.00** | Bob hits `\$0.00`; Dave moves to `-\$15.00` and is **reinserted** |
| **3** | Charlie (`+\$15`) | Dave (`-\$15`) | **Dave pays Charlie \$15.00** | Both hit `\$0.00`; heaps are empty (done) |

Four tangled cyclic IOUs collapse cleanly into **3 one-way payments** (`K - 1 = 3`), with zero circular loops. Every step completely zeroes out at least one person's balance, which guarantees the loop terminates in at most `K - 1` transactions.

### Debt Simplification: Greedy Min-Cash-Flow Flowchart

The flowchart below turns that napkin trace into executable logic. After partitioning non-zero users into two max-heaps—creditors (owed the most) and debtors (owing the most)—the loop repeatedly settles the smaller of the two magnitudes, updates both running totals, and reinserts whichever participant still has at least one full cent remaining (checked with `> 0.009` so sub-cent rounding dust never triggers a \$0.00 transfer).

```mermaid
flowchart TD
    Start["Calculate Net Balances for each User<br/>Net = Total Paid - Total Share"] --> Filter["Filter non-zero balances"]
    Filter --> Partition["Partition into Creditors (Net > 0)<br/>and Debtors (Net < 0)"]
    Partition --> Heaps["Build Max-Heap of Creditors (Owed most)<br/>Build Max-Heap of Debtors (Owes most)"]
    Heaps --> Check{"Are both heaps non-empty?"}
    Check -- No --> Done["Return Minimal Settlement Transactions<br/>(At most K - 1 payments)"]
    Check -- Yes --> Pop["Pop Max Creditor (C) and Max Debtor (D)"]
    Pop --> Settle["Settlement Amount = Min(|Debtor|, Creditor)<br/>Emit: D pays C this amount"]
    Settle --> Update["Update Remaining Balances:<br/>Creditor Remainder = Creditor - Amount<br/>Debtor Remainder = |Debtor| - Amount"]
    Update --> Reinsert{"Has remaining balance > 0.009<br/>(at least 1 cent)?"}
    Reinsert -- Creditor has leftover --> PushC["Reinsert Creditor into Creditors Heap"]
    Reinsert -- Debtor has leftover --> PushD["Reinsert Debtor into Debtors Heap"]
    Reinsert -- Neither --> Check
    PushC --> Check
    PushD --> Check
```

> **What to Say in the Interview:**
> "I chose to store incremental **net balances per user** rather than an `N x N` matrix of pairwise IOUs. Money is completely fungible inside a group—it does not matter *which* bill created the balance, only how much each person is up or down overall. Net balances keep expense writes at `O(M)` and balance queries at `O(1)`, cut memory from `O(N^2)` to `O(N)`, and feed directly into our `O(K log K)` greedy simplifier. If the interviewer later asks for an audit trail explaining *why* someone owes money, we already keep the immutable `Expense` history list per group."

---

## 🏛️ Phase 4: Patterns & Concurrency Architecture

Three deliberate architectural choices give this engine clean extensibility, predictable performance, and safe concurrency without over-engineering.

First, the **Strategy Pattern (`ISplitStrategy`)** separates arithmetic distribution rules (`Equal`, `Exact`, `Percentage`, or future types like `Shares`) from core expense recording and ledger updates. Because `ExpenseService` only talks to the `ISplitStrategy` interface, adding a brand-new split policy requires zero edits to existing service or storage code, satisfying the Open-Closed Principle (`OCP`).

Second, the **Greedy Min-Cash-Flow Algorithm (`IDebtSimplifier`)** trades theoretical optimality for predictable speed. Finding the *absolute* minimum number of transactions across arbitrary subsets is **NP-Hard**, meaning the exact search explodes combinatorially for large groups (checking exponentially many zero-sum subgroups), which makes greedy pairing the practical choice in production. By repeatedly matching the largest debtor with the largest creditor via two priority queues, the greedy approach guarantees termination in at most `K - 1` payments in `O(K log K)` time, where `K` is the number of users with non-zero balances.

Third, **Lock Striping (`ConcurrentDictionary<string, ReaderWriterLockSlim>`)** solves concurrency contention without serializing the entire application. Instead of one global mutex that forces unrelated trips to wait in line, each group gets its own `ReaderWriterLockSlim`. Recording an expense in Group A never blocks reads or writes in Group B. Inside a single group, multiple balance queries can run concurrently under the read lock, while writes acquire an exclusive write lock so the net-balance update remains atomic. Because `ReaderWriterLockSlim` wraps unmanaged synchronization resources, `ExpenseService` implements `IDisposable` to dispose every created lock during shutdown and prevent resource leaks.

### Tolerance Reconciliation: Why `0.001` vs. `0.009`?

You will notice two different tolerance thresholds in the code below, and interviewers often probe this detail:

- **Input validation (`0.001m` in `ExactSplitStrategy` and `PercentageSplitStrategy`):** A tight threshold ensures that real user mistakes—like entering \$40 + \$39 on an \$80 bill, or 33% + 33% + 33%—are rejected immediately before corrupting the ledger.
- **Settlement termination (`0.009m` in `GreedyDebtSimplifier`):** A slightly wider dust filter suppresses sub-cent leftovers strictly below one penny (`\$0.01`). Any balance of `\$0.01` or more still clears `> 0.009m` and gets settled, while `\$0.001` rounding residue cannot trigger a meaningless \$0.00 transfer.

In a high-scale production fintech system, you would go one step further and store **integer minor units** (for example, `long` cents for USD, or `long` fils for BHD), eliminating decimal tolerance checks altogether.

---

## 🏛️ Phase 5: Production-Ready Idiomatic Implementations

Below are complete, runnable implementations in both C# (.NET 8/9) and Python (3.11+). Pay close attention to the rounding mode, heap priority negation, currency minor-unit assumptions, and lock disposal comments.

### C# (.NET 8 / 9) Primary Implementation

```csharp
using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Linq;
using System.Threading;

namespace SplitwiseEngine;

public enum SplitType { Equal, Exact, Percentage }

public record User(string Id, string Name, string Email);

public abstract class Split
{
    public string UserId { get; }
    public decimal Amount { get; set; }

    protected Split(string userId, decimal amount = 0m)
    {
        UserId = userId ?? throw new ArgumentNullException(nameof(userId));
        Amount = amount;
    }
}

public class EqualSplit : Split
{
    public EqualSplit(string userId) : base(userId) { }
}

public class ExactSplit : Split
{
    public ExactSplit(string userId, decimal amount) : base(userId, amount) { }
}

public class PercentageSplit : Split
{
    public decimal Percentage { get; }
    public PercentageSplit(string userId, decimal percentage) : base(userId)
    {
        if (percentage <= 0m || percentage > 100m)
            throw new ArgumentOutOfRangeException(nameof(percentage), "Percentage must be between 0 and 100.");
        Percentage = percentage;
    }
}

// -------------------- Strategy Pattern --------------------
public interface ISplitStrategy
{
    SplitType Type { get; }
    void ValidateAndComputeSplits(decimal totalAmount, List<Split> splits);
}

public class EqualSplitStrategy : ISplitStrategy
{
    public SplitType Type => SplitType.Equal;

    public void ValidateAndComputeSplits(decimal totalAmount, List<Split> splits)
    {
        if (splits == null || splits.Count == 0)
            throw new ArgumentException("Participants list cannot be empty.", nameof(splits));

        var n = splits.Count;
        // Truncate toward zero (MidpointRounding.ToZero) so baseAmount * n never exceeds
        // totalAmount; rounding away from zero could over-allocate and create negative remainders.
        var baseAmount = Math.Round(totalAmount / n, 2, MidpointRounding.ToZero);
        var remainder = totalAmount - (baseAmount * n);

        // ASSUMPTION: 2-decimal minor-unit currency (e.g., USD/EUR/GBP where 1 unit = 100 cents).
        // Zero-decimal currencies (e.g., JPY) or 3-decimal currencies (e.g., BHD) require a
        // currency scale factor (10^minorUnits) or integer minor-unit storage instead of 100m.
        var extraCents = (int)(remainder * 100m);

        for (var i = 0; i < n; i++)
        {
            // Allocate leftover pennies deterministically to the first k users so the sum matches totalAmount exactly.
            var extraCent = (i < extraCents) ? 0.01m : 0.00m;
            splits[i].Amount = baseAmount + extraCent;
        }
    }
}

public class ExactSplitStrategy : ISplitStrategy
{
    public SplitType Type => SplitType.Exact;

    public void ValidateAndComputeSplits(decimal totalAmount, List<Split> splits)
    {
        if (splits == null || splits.Count == 0)
            throw new ArgumentException("Participants list cannot be empty.", nameof(splits));

        var totalSplit = splits.Sum(s => s.Amount);
        // Tight validation tolerance (0.001m) catches genuine input mistakes like missing cents
        // before any state is mutated.
        if (Math.Abs(totalAmount - totalSplit) > 0.001m)
            throw new InvalidOperationException($"Sum of exact splits ({totalSplit}) does not match total expense ({totalAmount}).");
    }
}

public class PercentageSplitStrategy : ISplitStrategy
{
    public SplitType Type => SplitType.Percentage;

    public void ValidateAndComputeSplits(decimal totalAmount, List<Split> splits)
    {
        if (splits == null || splits.Count == 0)
            throw new ArgumentException("Participants list cannot be empty.", nameof(splits));

        var percentSplits = splits.OfType<PercentageSplit>().ToList();
        if (percentSplits.Count != splits.Count)
            throw new InvalidOperationException("All splits must be PercentageSplit instances.");

        var totalPercent = percentSplits.Sum(s => s.Percentage);
        // Tight 0.001m tolerance rejects incomplete percentage totals such as 99% (33 + 33 + 33).
        if (Math.Abs(totalPercent - 100.0m) > 0.001m)
            throw new InvalidOperationException($"Total percentage ({totalPercent}%) must equal 100%.");

        decimal allocatedSum = 0m;
        for (var i = 0; i < percentSplits.Count; i++)
        {
            var share = Math.Round((totalAmount * percentSplits[i].Percentage) / 100m, 2, MidpointRounding.AwayFromZero);
            percentSplits[i].Amount = share;
            allocatedSum += share;
        }

        // Remainder adjustment for rounding
        var diff = totalAmount - allocatedSum;
        if (diff != 0m)
        {
            percentSplits[0].Amount += diff;
        }
    }
}

// -------------------- Models & Simplification --------------------
public record Expense(
    string Id,
    string Description,
    decimal TotalAmount,
    string PaidById,
    string GroupId,
    List<Split> Splits,
    DateTime CreatedAt
);

public record SettlementTransaction(string DebtorId, string CreditorId, decimal Amount);

public class GreedyDebtSimplifier : IDebtSimplifier
{
    public IReadOnlyList<SettlementTransaction> Simplify(IReadOnlyDictionary<string, decimal> netBalances)
    {
        // Max-Heap for creditors (most positive balance first)
        var creditors = new PriorityQueue<string, decimal>();
        // Max-Heap for debtors (most negative balance first: inverted priority)
        var debtors = new PriorityQueue<string, decimal>();

        var workingBalances = new Dictionary<string, decimal>();

        foreach (var (user, balance) in netBalances)
        {
            // Ignore sub-cent dust (<= 0.009m) so the simplifier never emits a meaningless $0.00 transfer.
            // Any real balance of at least $0.01 satisfies > 0.009m and enters the heaps.
            if (balance > 0.009m)
            {
                workingBalances[user] = balance;
                // .NET PriorityQueue is a min-heap (dequeues smallest priority first).
                // Negating positive credits turns it into a max-heap so the largest creditor pops first.
                creditors.Enqueue(user, -balance);
            }
            else if (balance < -0.009m)
            {
                workingBalances[user] = balance;
                // Debtor balances are already negative (e.g., -50 < -10), so the largest debt
                // naturally has the lowest priority and pops first from the min-heap without extra negation.
                debtors.Enqueue(user, balance);
            }
        }

        var settlements = new List<SettlementTransaction>();

        while (creditors.Count > 0 && debtors.Count > 0)
        {
            var creditor = creditors.Dequeue();
            var debtor = debtors.Dequeue();

            var credit = workingBalances[creditor];
            var debt = -workingBalances[debtor];

            var settled = Math.Min(credit, debt);
            settlements.Add(new SettlementTransaction(debtor, creditor, Math.Round(settled, 2)));

            workingBalances[creditor] -= settled;
            workingBalances[debtor] += settled;

            if (workingBalances[creditor] > 0.009m)
            {
                creditors.Enqueue(creditor, -workingBalances[creditor]);
            }

            if (workingBalances[debtor] < -0.009m)
            {
                debtors.Enqueue(debtor, workingBalances[debtor]);
            }
        }

        return settlements;
    }
}

// -------------------- Thread-Safe Expense Service --------------------
// Implements IDisposable because ReaderWriterLockSlim wraps unmanaged synchronization primitives
// that should be explicitly released when the service shuts down.
public class ExpenseService : IDisposable
{
    private readonly ConcurrentDictionary<string, User> _users = new();
    private readonly ConcurrentDictionary<string, ReaderWriterLockSlim> _groupLocks = new();
    private readonly Dictionary<string, List<Expense>> _groupExpenses = new();
    private readonly Dictionary<string, Dictionary<string, decimal>> _groupNetBalances = new();
    private readonly IDebtSimplifier _simplifier;
    private bool _disposed;

    public ExpenseService(IDebtSimplifier? simplifier = null)
    {
        _simplifier = simplifier ?? new GreedyDebtSimplifier();
    }

    public void RegisterUser(User user) => _users[user.Id] = user;

    public void AddExpense(
        string groupId,
        string description,
        decimal totalAmount,
        string paidById,
        List<Split> splits,
        ISplitStrategy strategy)
    {
        ObjectDisposedException.ThrowIf(_disposed, this);

        if (totalAmount <= 0m)
            throw new ArgumentOutOfRangeException(nameof(totalAmount), "Amount must be strictly positive.");
        if (!_users.ContainsKey(paidById))
            throw new KeyNotFoundException($"User {paidById} not found.");

        strategy.ValidateAndComputeSplits(totalAmount, splits);

        var groupLock = _groupLocks.GetOrAdd(groupId, _ => new ReaderWriterLockSlim());
        groupLock.EnterWriteLock();
        try
        {
            if (!_groupExpenses.ContainsKey(groupId))
            {
                _groupExpenses[groupId] = new List<Expense>();
                _groupNetBalances[groupId] = new Dictionary<string, decimal>();
            }

            var expense = new Expense(
                Guid.NewGuid().ToString("N"),
                description,
                totalAmount,
                paidById,
                groupId,
                splits,
                DateTime.UtcNow
            );

            _groupExpenses[groupId].Add(expense);

            // Conservation of money: crediting the payer (+totalAmount) and debiting every
            // participant (-split.Amount) guarantees the group's net balances always sum to 0.00m.
            var balances = _groupNetBalances[groupId];
            if (!balances.ContainsKey(paidById)) balances[paidById] = 0m;
            balances[paidById] += totalAmount;

            foreach (var split in splits)
            {
                if (!balances.ContainsKey(split.UserId)) balances[split.UserId] = 0m;
                balances[split.UserId] -= split.Amount;
            }
        }
        finally
        {
            groupLock.ExitWriteLock();
        }
    }

    public IReadOnlyList<SettlementTransaction> GetSimplifiedGroupSettlements(string groupId)
    {
        ObjectDisposedException.ThrowIf(_disposed, this);

        var groupLock = _groupLocks.GetOrAdd(groupId, _ => new ReaderWriterLockSlim());
        groupLock.EnterReadLock();
        try
        {
            if (!_groupNetBalances.TryGetValue(groupId, out var balances))
                return Array.Empty<SettlementTransaction>();

            return _simplifier.Simplify(balances);
        }
        finally
        {
            groupLock.ExitReadLock();
        }
    }

    public void Dispose()
    {
        if (_disposed) return;
        _disposed = true;

        // Dispose every striped ReaderWriterLockSlim so unmanaged kernel handles are freed cleanly.
        foreach (var groupLock in _groupLocks.Values)
        {
            groupLock.Dispose();
        }
        _groupLocks.Clear();
    }
}
```

---

### Python (3.11+) Secondary Implementation

```python
from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from decimal import Decimal, ROUND_HALF_UP, ROUND_DOWN
from enum import Enum
import heapq
import threading
from typing import Dict, List, Optional
import uuid

class SplitType(Enum):
    EQUAL = "EQUAL"
    EXACT = "EXACT"
    PERCENTAGE = "PERCENTAGE"

@dataclass(frozen=True)
class User:
    id: str
    name: str
    email: str

@dataclass
class Split:
    user_id: str
    amount: Decimal = field(default=Decimal("0.00"))

@dataclass
class EqualSplit(Split):
    pass

@dataclass
class ExactSplit(Split):
    def __post_init__(self):
        if self.amount < Decimal("0.00"):
            raise ValueError("Split amount cannot be negative.")

@dataclass
class PercentageSplit(Split):
    percentage: Decimal = Decimal("0.00")

# -------------------- Strategy Pattern --------------------
class SplitStrategy(ABC):
    @property
    @abstractmethod
    def split_type(self) -> SplitType:
        pass

    @abstractmethod
    def validate_and_compute(self, total_amount: Decimal, splits: List[Split]) -> None:
        pass

class EqualSplitStrategy(SplitStrategy):
    @property
    def split_type(self) -> SplitType:
        return SplitType.EQUAL

    def validate_and_compute(self, total_amount: Decimal, splits: List[Split]) -> None:
        if not splits:
            raise ValueError("Splits list cannot be empty.")
        n = len(splits)
        # ROUND_DOWN truncates toward zero (matching C# MidpointRounding.ToZero) so base * n
        # never exceeds total_amount; rounding up could over-allocate before remainder distribution.
        base = (total_amount / Decimal(n)).quantize(Decimal("0.01"), rounding=ROUND_DOWN)
        remainder = total_amount - (base * Decimal(n))

        # ASSUMPTION: 2-decimal minor-unit currency (e.g., USD/EUR/GBP where 1 unit = 100 cents).
        # For JPY (0 decimals) or BHD (3 decimals), replace Decimal("100") with 10 ** minor_units.
        cents_to_distribute = int(remainder * Decimal("100"))
        for i, split in enumerate(splits):
            extra = Decimal("0.01") if i < cents_to_distribute else Decimal("0.00")
            split.amount = base + extra

class ExactSplitStrategy(SplitStrategy):
    @property
    def split_type(self) -> SplitType:
        return SplitType.EXACT

    def validate_and_compute(self, total_amount: Decimal, splits: List[Split]) -> None:
        total_split = sum(s.amount for s in splits)
        if abs(total_amount - total_split) > Decimal("0.001"):
            raise ValueError(f"Sum of exact splits ({total_split}) does not match total amount ({total_amount}).")

class PercentageSplitStrategy(SplitStrategy):
    @property
    def split_type(self) -> SplitType:
        return SplitType.PERCENTAGE

    def validate_and_compute(self, total_amount: Decimal, splits: List[Split]) -> None:
        total_pct = sum(s.percentage for s in splits if isinstance(s, PercentageSplit))
        if abs(total_pct - Decimal("100.00")) > Decimal("0.001"):
            raise ValueError(f"Total percentage ({total_pct}%) must equal 100%.")

        allocated = Decimal("0.00")
        for s in splits:
            if isinstance(s, PercentageSplit):
                s.amount = (total_amount * s.percentage / Decimal("100")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                allocated += s.amount

        # Allocate rounding drift to the first user
        drift = total_amount - allocated
        if drift != Decimal("0.00") and splits:
            splits[0].amount += drift

# -------------------- Debt Simplifier (Min-Cash-Flow) --------------------
@dataclass(frozen=True)
class SettlementTransaction:
    debtor_id: str
    creditor_id: str
    amount: Decimal

class GreedyDebtSimplifier:
    def simplify(self, net_balances: Dict[str, Decimal]) -> List[SettlementTransaction]:
        # Python heapq is a min-heap. Store (-balance, user) to simulate max-heap.
        creditors: List[tuple[Decimal, str]] = []  # (-credit, user)
        debtors: List[tuple[Decimal, str]] = []    # (-debt, user) where debt > 0

        working_balances = net_balances.copy()

        for user, bal in net_balances.items():
            # Ignore sub-cent dust (<= 0.009) so we never emit a meaningless $0.00 transaction.
            # Any real balance of at least $0.01 passes > 0.009 and is included.
            if bal > Decimal("0.009"):
                # Negate positive credits because heapq is a min-heap; storing -bal pops the largest creditor first.
                heapq.heappush(creditors, (-bal, user))
            elif bal < Decimal("-0.009"):
                # Negative debtor balances already sort most-negative first (-50 < -10), so no negation is needed.
                heapq.heappush(debtors, (bal, user))

        settlements: List[SettlementTransaction] = []

        while creditors and debtors:
            neg_credit, creditor = heapq.heappop(creditors)
            debt_val, debtor = heapq.heappop(debtors)

            credit = -neg_credit
            debt = -debt_val  # positive owed magnitude

            settled = min(credit, debt).quantize(Decimal("0.01"))
            settlements.append(SettlementTransaction(debtor_id=debtor, creditor_id=creditor, amount=settled))

            working_balances[creditor] -= settled
            working_balances[debtor] += settled

            if working_balances[creditor] > Decimal("0.009"):
                heapq.heappush(creditors, (-working_balances[creditor], creditor))

            if working_balances[debtor] < Decimal("-0.009"):
                heapq.heappush(debtors, (working_balances[debtor], debtor))

        return settlements

# -------------------- Thread-Safe Expense Service --------------------
class ExpenseService:
    def __init__(self, simplifier: Optional[GreedyDebtSimplifier] = None):
        self._users: Dict[str, User] = {}
        self._group_balances: Dict[str, Dict[str, Decimal]] = {}
        self._group_locks: Dict[str, threading.RLock] = {}
        self._global_lock = threading.Lock()
        self._simplifier = simplifier or GreedyDebtSimplifier()

    def register_user(self, user: User) -> None:
        self._users[user.id] = user

    def _get_group_lock(self, group_id: str) -> threading.RLock:
        with self._global_lock:
            if group_id not in self._group_locks:
                self._group_locks[group_id] = threading.RLock()
            return self._group_locks[group_id]

    def add_expense(
        self,
        group_id: str,
        description: str,
        total_amount: Decimal,
        paid_by_id: str,
        splits: List[Split],
        strategy: SplitStrategy
    ) -> None:
        if total_amount <= Decimal("0.00"):
            raise ValueError("Amount must be positive.")
        if paid_by_id not in self._users:
            raise KeyError(f"Payer user {paid_by_id} not registered.")

        strategy.validate_and_compute(total_amount, splits)

        lock = self._get_group_lock(group_id)
        with lock:
            if group_id not in self._group_balances:
                self._group_balances[group_id] = {}

            # Conservation of money: adding +total_amount to the payer and subtracting each split.amount
            # ensures the sum of all net balances in the group remains strictly 0.00.
            balances = self._group_balances[group_id]
            balances[paid_by_id] = balances.get(paid_by_id, Decimal("0.00")) + total_amount

            for s in splits:
                balances[s.user_id] = balances.get(s.user_id, Decimal("0.00")) - s.amount

    def get_simplified_settlements(self, group_id: str) -> List[SettlementTransaction]:
        lock = self._get_group_lock(group_id)
        with lock:
            balances = self._group_balances.get(group_id, {})
            return self._simplifier.simplify(balances)
```

---

## 🏛️ Phase 6: Extensibility Drill & Edge Cases

Interviewers often spend the final five minutes probing what breaks when assumptions change—like non-USD currencies, rounding leftovers, or missing disposal hooks. Use the table below to anchor your answers crisply.

| Edge Case | Failure Mode / Trap | Production Solution |
| :--- | :--- | :--- |
| **Unequal Division Remainder** | \$100 divided 3 ways results in \$33.33 * 3 = \$99.99, losing \$0.01 into the void. | Remainder allocation loop: distribute leftover `total - sum(base)` cents one-by-one to the first `K` participants using truncation (`MidpointRounding.ToZero` / `ROUND_DOWN`). |
| **Floating Point Drift** | `0.1 + 0.2 = 0.30000000000000004` (IEEE-754 rounding drift) causes accounting discrepancies over time. | Strictly enforce 128-bit `decimal` in C# and `Decimal` in Python. Reject IEEE-754 binary float primitives. |
| **Sum of Exact Splits Mismatch** | User specifies \$40 + \$30 on an \$80 bill. | Guard assertion in `ExactSplitStrategy`: throws `InvalidOperationException` if delta exceeds `0.001m` (tight write-time check). |
| **Sum of Percentages != 100%** | User inputs 33% + 33% + 33% = 99%. | Guard assertion in `PercentageSplitStrategy`: throws error before mutating state. |
| **Non-2-Decimal Currencies (JPY, BHD)** | Hardcoding `(int)(remainder * 100m)` corrupts 0-decimal currencies like `JPY` or 3-decimal currencies like `BHD`. | Introduce a currency scale factor (`10 ^ minorUnits`) from ISO-4217 metadata, or store all balances as integer minor units (`long`). |
| **Circular Debt Cycles** | Alice owes Bob \$10, Bob owes Charlie \$10, Charlie owes Alice \$10. | Min-Cash-Flow Greedy collapses net balances to zero for all three: 0 transactions emitted. |
| **Multi-Currency Settlements** | Group expenses recorded in EUR, USD, and GBP. | Introduce a `CurrencyConverter` strategy. Convert all transactions into the group base currency before aggregating in `netBalances`. |
| **Lock Handle Leakage** | Striped `ReaderWriterLockSlim` instances held forever if a service is recycled or evicted. | Implement `IDisposable` on `ExpenseService` to dispose every lock on teardown; for unbounded group counts, store locks in a bounded LRU/evictable cache. |
