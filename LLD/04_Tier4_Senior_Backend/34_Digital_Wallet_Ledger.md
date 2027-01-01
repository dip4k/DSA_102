# 34. Digital Wallet & Double-Entry Ledger System (Stripe / Razorpay Lite)

> **Problem Scope:** Design a production-grade Digital Wallet and Double-Entry Ledger Engine supporting atomic money transfers, circular deadlock elimination via deterministic lock ordering, strict double-entry bookkeeping invariants, and idempotent API retries.

---

## 🏛️ Phase 1: Requirements & Non-Functional Requirements (NFRs)

Before writing a single line of code, think about how real payment engines like Stripe or Razorpay stay trustworthy when thousands of customers transfer money at the same second. A naive system simply runs `UPDATE accounts SET balance = balance - 50`, overwriting the old number in place. That shortcut breaks immediately in production: if a network timeout triggers a retry, or if a regulator asks where a missing dollar went six months later, an overwritten balance gives you zero history and no safe way to prove what happened. Instead, we design around an append-only ledger where every dollar leaving one account is paired with a dollar arriving in another, much like a **balanced seesaw** where weight leaving one side always lands on the other so the board never tilts out of balance.

### Functional Requirements
1. **Wallet Accounts:** Users own wallet accounts, each holding a balance in a specific currency (`USD`, `EUR`, `INR`, or `GBP`).
2. **Atomic Fund Transfers:** Moving money from a source account to a destination account must either finish completely or fail with no partial changes—never debiting the sender without crediting the receiver.
3. **Double-Entry Bookkeeping:** Every transfer creates two immutable ledger entries: one `Debit` (money leaving the source) and one `Credit` (money entering the destination) of identical size. Because we never update or erase past entries, corrections and refunds are recorded as brand-new reversal entries so the full audit trail remains intact and the net sum across the entire ledger always equals zero.
4. **Idempotency Guarantee:** Mobile apps and API gateways regularly retry timed-out requests. When a client resends the same `IdempotencyKey`, the service must recognize the original attempt—even if both requests arrive at the exact same millisecond—and return the original outcome without charging the sender twice.
5. **Balance Inspection:** Callers need a thread-safe way to read an account's current balance without observing a half-finished transfer.

### Non-Functional Requirements
1. **Deadlock-Free Concurrency:** Suppose User A sends money to User B at the exact same moment User B sends money to User A. If Thread 1 locks Account A and waits for Account B while Thread 2 locks Account B and waits for Account A, both threads freeze forever waiting on each other. We prevent this by always acquiring account locks in a fixed, ascending `AccountId` order.
2. **Monetary Precision:** All amounts must use exact base-10 types (`decimal` in C# and `Decimal` in Python). Standard floating-point types (`float`, `double`) are banned because of **IEEE-754 drift**—binary computers cannot represent fractions like `0.1` or `0.2` cleanly in base 2, so `0.1 + 0.2` quietly becomes `0.30000000000000004`, creating phantom fractional cents that break ledger reconciliation.
3. **Audit Immutability:** Historical ledger rows are strictly append-only. If a transfer must be undone, the system writes a compensating opposite pair rather than editing or deleting the original records.

---

## 🏛️ Phase 2: Core Domain Contracts

```csharp
public enum Currency { USD, EUR, INR, GBP }
public enum EntryType { Debit, Credit }
public enum TransactionStatus { Pending, Completed, Failed }

public interface IWalletService
{
    Task<Result<Guid>> TransferFundsAsync(
        string idempotencyKey,
        Guid sourceAccountId,
        Guid targetAccountId,
        decimal amount,
        CancellationToken ct = default
    );

    Task<decimal> GetBalanceAsync(Guid accountId, CancellationToken ct = default);
}
```

---

## 🏛️ Phase 3: Class & Sequence Modeling

### Atomic Transfer & Deadlock Prevention Sequence
```mermaid
sequenceDiagram
    autonumber
    actor Client
    participant Service as WalletService
    participant Idem as Idempotency Store
    participant Lock1 as First Acquired Lock
    participant Lock2 as Second Acquired Lock
    participant Ledger as Immutable Ledger

    Client->>Service: Transfer(Key: "tx_123", Source: A, Target: B, $50)
    Service->>Idem: Check "tx_123"
    alt Key already committed
        Service-->>Client: Replay cached result
    else First attempt
        Service->>Service: Sort Locks: Min(A.Id, B.Id) before Max(A.Id, B.Id)
        Service->>Lock1: Acquire First Lock
        Service->>Lock2: Acquire Second Lock
        Service->>Service: Verify Balance (A.Balance >= $50)
        Service->>Service: A.Debit($50) and B.Credit($50)
        Service->>Ledger: Append Debit(A, $50) & Credit(B, $50)
        Service->>Idem: Record "tx_123" = Completed
        Service->>Lock2: Release Second Lock
        Service->>Lock1: Release First Lock
        Service-->>Client: Return Success (TransactionId)
    end
```

### Domain Class Diagram
```mermaid
classDiagram
    direction TB

    class WalletAccount {
        +Guid Id
        +string OwnerId
        +Currency Currency
        +decimal Balance
        +SemaphoreSlim SyncLock
        +Debit(decimal amount)
        +Credit(decimal amount)
    }

    class LedgerEntry {
        +Guid Id
        +Guid TransactionId
        +Guid AccountId
        +EntryType Type
        +decimal Amount
        +DateTimeOffset CreatedAtUtc
    }

    class FinancialTransaction {
        +Guid Id
        +string IdempotencyKey
        +Guid SourceAccountId
        +Guid TargetAccountId
        +decimal Amount
        +TransactionStatus Status
        +MarkCompleted()
        +MarkFailed(string reason)
    }

    FinancialTransaction "1" *-- "2" LedgerEntry : creates
    WalletAccount "1" o-- "0..*" LedgerEntry : tracks
```

---

## 🏛️ Phase 4: Patterns & Concurrency Architecture

Designing a safe payment engine comes down to solving three real-world failure modes before they happen: opposite transfers freezing each other, money silently appearing or disappearing, and duplicate network retries charging a customer twice.

### 1. Coffman Deadlock Prevention (Deterministic Lock Ordering)
In plain English, **Coffman Deadlock Prevention** means breaking the "circular wait" trap so two threads can never sit frozen waiting for each other forever. Picture two diners sitting across from each other with two numbered chopsticks, `Chopstick 1` and `Chopstick 2`. If Diner A grabs `Chopstick 1` and waits for `Chopstick 2` while Diner B grabs `Chopstick 2` and waits for `Chopstick 1`, neither diner can ever eat. The fix is remarkably simple: establish a universal rule that everyone must always pick up the **lower-numbered chopstick first**. Now both diners reach for `Chopstick 1` first; one picks it up and finishes eating, while the other patiently waits and then eats next.

Our wallet applies that exact rule to account locks. Before acquiring any lock, we sort the two IDs so `firstLock = Min(SourceId, TargetId)` and `secondLock = Max(SourceId, TargetId)`. When two opposite transfers (`A -> B` and `B -> A`) arrive at the exact same instant, both threads compete for `Min(A, B)` first. One wins both locks, completes its transfer cleanly, and releases them in reverse order inside `finally` blocks so an unexpected error can never trap the other thread.

### 2. Double-Entry Bookkeeping (The Balanced Seesaw)
Think of double-entry accounting like a **balanced seesaw**: every dollar leaving the sender's side must land on the receiver's side, so the total change across the system is always zero (`-amount + amount == 0`). Instead of silently overwriting a balance column in place—which destroys auditability and hides bugs—every movement appends an immutable `Debit` and `Credit` pair. When a customer asks for a refund or a payment must be reversed, we never erase the past; we append a new opposite pair (`Debit(Target)` and `Credit(Source)`) so auditors can trace every cent from start to finish.

### 3. Atomic Idempotency Gate (Closing the Check-Then-Act Race)
A naive idempotency check calls `TryGetValue(idempotencyKey)` and only records the key *after* the transfer finishes. Under a burst of network retries, two identical requests can both call `TryGetValue`, both see "not found yet," and both debit the customer's account. To eliminate this race condition, we serialize concurrent callers sharing the same `idempotencyKey` behind a per-key gate (`SemaphoreSlim` in C# and `asyncio.Lock` in Python) and atomically claim the key with a `Pending` placeholder via `TryAdd` before touching any balance. Unrelated transfers continue to run in parallel at full speed, while duplicate retries for the same key wait briefly and replay the exact original outcome.

---

## 🏛️ Phase 5: Production-Ready Idiomatic Implementations

### C# (.NET 8 / 9) Primary Implementation

```csharp
using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Threading;
using System.Threading.Tasks;

namespace DigitalWalletEngine;

public enum Currency { USD, EUR, INR, GBP }
public enum EntryType { Debit, Credit }
public enum TransactionStatus { Pending, Completed, Failed }

public class WalletAccount
{
    public Guid Id { get; }
    public string OwnerId { get; }
    public Currency Currency { get; }
    public decimal Balance { get; private set; }
    public SemaphoreSlim SyncLock { get; } = new(1, 1);

    public WalletAccount(Guid id, string ownerId, Currency currency, decimal initialBalance = 0m)
    {
        if (initialBalance < 0m)
            throw new ArgumentOutOfRangeException(nameof(initialBalance), "Balance cannot be negative.");

        Id = id;
        OwnerId = ownerId ?? throw new ArgumentNullException(nameof(ownerId));
        Currency = currency;
        Balance = initialBalance;
    }

    public void Debit(decimal amount)
    {
        if (amount <= 0m) throw new ArgumentOutOfRangeException(nameof(amount), "Amount must be strictly positive.");
        if (Balance < amount) throw new InvalidOperationException($"Insufficient funds in account {Id}.");
        Balance -= amount;
    }

    public void Credit(decimal amount)
    {
        if (amount <= 0m) throw new ArgumentOutOfRangeException(nameof(amount), "Amount must be strictly positive.");
        Balance += amount;
    }
}

public record LedgerEntry(
    Guid Id,
    Guid TransactionId,
    Guid AccountId,
    EntryType Type,
    decimal Amount,
    DateTimeOffset CreatedAtUtc
);

public class FinancialTransaction
{
    public Guid Id { get; } = Guid.NewGuid();
    public string IdempotencyKey { get; }
    public Guid SourceAccountId { get; }
    public Guid TargetAccountId { get; }
    public decimal Amount { get; }
    public TransactionStatus Status { get; private set; } = TransactionStatus.Pending;
    public string? FailureReason { get; private set; }
    public DateTimeOffset CreatedAtUtc { get; } = DateTimeOffset.UtcNow;

    public FinancialTransaction(string idempotencyKey, Guid sourceAccountId, Guid targetAccountId, decimal amount)
    {
        if (sourceAccountId == targetAccountId)
            throw new ArgumentException("Source and target accounts must be distinct.");
        if (amount <= 0m)
            throw new ArgumentOutOfRangeException(nameof(amount), "Amount must be strictly positive.");

        IdempotencyKey = idempotencyKey ?? throw new ArgumentNullException(nameof(idempotencyKey));
        SourceAccountId = sourceAccountId;
        TargetAccountId = targetAccountId;
        Amount = amount;
    }

    public void MarkCompleted() => Status = TransactionStatus.Completed;
    public void MarkFailed(string reason)
    {
        Status = TransactionStatus.Failed;
        FailureReason = reason;
    }
}

// -------------------- Wallet Orchestration Service --------------------
public class WalletService
{
    private readonly ConcurrentDictionary<Guid, WalletAccount> _accounts = new();
    private readonly ConcurrentDictionary<string, FinancialTransaction> _processedTxns = new();
    // Per-key gates prevent two concurrent retries with the exact same idempotencyKey
    // from racing past the lookup check before the first attempt commits its result.
    private readonly ConcurrentDictionary<string, SemaphoreSlim> _idempotencyGates = new();
    private readonly List<LedgerEntry> _immutableLedger = new();
    private readonly object _ledgerLock = new();

    public void RegisterAccount(WalletAccount account) => _accounts[account.Id] = account;

    public async Task<(bool Success, Guid TransactionId, string? Error)> TransferFundsAsync(
        string idempotencyKey,
        Guid sourceAccountId,
        Guid targetAccountId,
        decimal amount,
        CancellationToken ct = default)
    {
        if (string.IsNullOrWhiteSpace(idempotencyKey))
            return (false, Guid.Empty, "Idempotency key is required.");

        // 1. Atomic Idempotency Gate:
        // Serialize only requests sharing the same idempotencyKey so unrelated transfers
        // remain fully parallel. Without this gate, a check-then-act race allows two
        // identical retries to both see "missing" and double-debit the sender.
        var keyGate = _idempotencyGates.GetOrAdd(idempotencyKey, _ => new SemaphoreSlim(1, 1));
        await keyGate.WaitAsync(ct);
        try
        {
            if (_processedTxns.TryGetValue(idempotencyKey, out var existing))
            {
                return existing.Status == TransactionStatus.Completed
                    ? (true, existing.Id, null)
                    : (false, existing.Id, existing.FailureReason);
            }

            if (!_accounts.TryGetValue(sourceAccountId, out var source) ||
                !_accounts.TryGetValue(targetAccountId, out var target))
            {
                return (false, Guid.Empty, "One or both accounts do not exist.");
            }

            if (source.Currency != target.Currency)
            {
                return (false, Guid.Empty, "Cross-currency transfers require foreign exchange conversion.");
            }

            // Atomically claim the key with a Pending placeholder as defense-in-depth
            // before acquiring account locks or mutating balances.
            var transaction = new FinancialTransaction(idempotencyKey, sourceAccountId, targetAccountId, amount);
            if (!_processedTxns.TryAdd(idempotencyKey, transaction))
            {
                var prior = _processedTxns[idempotencyKey];
                return prior.Status == TransactionStatus.Completed
                    ? (true, prior.Id, null)
                    : (false, prior.Id, prior.FailureReason);
            }

            // 2. Deadlock Prevention (Deterministic Lock Ordering):
            // Always lock the smaller Guid first (just like diners picking up the lower-numbered
            // chopstick first). Both A -> B and B -> A compete for Min(A, B), breaking circular wait.
            var (firstLock, secondLock) = sourceAccountId.CompareTo(targetAccountId) < 0
                ? (source.SyncLock, target.SyncLock)
                : (target.SyncLock, source.SyncLock);

            try
            {
                await firstLock.WaitAsync(ct);
                try
                {
                    await secondLock.WaitAsync(ct);
                    try
                    {
                        // 3. Balance Guard inside both account locks so reads cannot go stale.
                        if (source.Balance < amount)
                        {
                            transaction.MarkFailed("Insufficient balance.");
                            return (false, transaction.Id, "Insufficient balance.");
                        }

                        // 4. Double-Entry Execution (Balanced Seesaw):
                        // Create complementary Debit and Credit entries and verify the net sum is zero.
                        var now = DateTimeOffset.UtcNow;
                        var debit = new LedgerEntry(Guid.NewGuid(), transaction.Id, source.Id, EntryType.Debit, amount, now);
                        var credit = new LedgerEntry(Guid.NewGuid(), transaction.Id, target.Id, EntryType.Credit, amount, now);

                        decimal signedNet = (-debit.Amount) + credit.Amount;
                        if (signedNet != 0m)
                        {
                            throw new InvalidOperationException($"Double-entry invariant violated: Debit + Credit = {signedNet}.");
                        }

                        source.Debit(amount);
                        target.Credit(amount);

                        lock (_ledgerLock)
                        {
                            _immutableLedger.Add(debit);
                            _immutableLedger.Add(credit);
                        }

                        transaction.MarkCompleted();
                        return (true, transaction.Id, null);
                    }
                    finally
                    {
                        // Release inner (second) lock first inside finally so exceptions or
                        // cancellations never leave an account permanently locked.
                        secondLock.Release();
                    }
                }
                finally
                {
                    // Release outer (first) lock strictly after the inner lock is freed.
                    firstLock.Release();
                }
            }
            catch
            {
                // If cancellation or an unexpected fault occurred before completion, remove
                // the Pending placeholder so a subsequent retry can safely try again.
                if (transaction.Status == TransactionStatus.Pending)
                {
                    _processedTxns.TryRemove(idempotencyKey, out _);
                }
                throw;
            }
        }
        finally
        {
            // Always release the per-key idempotency gate regardless of outcome.
            keyGate.Release();
        }
    }

    public async Task<decimal> GetBalanceAsync(Guid accountId, CancellationToken ct = default)
    {
        if (!_accounts.TryGetValue(accountId, out var account))
            throw new KeyNotFoundException($"Account {accountId} not found.");

        await account.SyncLock.WaitAsync(ct);
        try
        {
            return account.Balance;
        }
        finally
        {
            account.SyncLock.Release();
        }
    }
}
```

---

### Python (3.11+) Secondary Implementation

```python
from __future__ import annotations
import asyncio
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum
import threading
from typing import Dict, List, Optional, Tuple
import uuid

class Currency(Enum):
    USD = "USD"
    EUR = "EUR"
    INR = "INR"
    GBP = "GBP"

class EntryType(Enum):
    DEBIT = "DEBIT"
    CREDIT = "CREDIT"

class TransactionStatus(Enum):
    PENDING = "PENDING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"

class WalletAccount:
    def __init__(self, account_id: uuid.UUID, owner_id: str, currency: Currency, initial_balance: Decimal = Decimal("0.00")):
        if initial_balance < Decimal("0.00"):
            raise ValueError("Initial balance cannot be negative.")
        self.id = account_id
        self.owner_id = owner_id
        self.currency = currency
        self.balance = initial_balance
        self.lock = asyncio.Lock()

    def debit(self, amount: Decimal) -> None:
        if amount <= Decimal("0.00"):
            raise ValueError("Amount must be positive.")
        if self.balance < amount:
            raise ValueError(f"Insufficient funds in account {self.id}.")
        self.balance -= amount

    def credit(self, amount: Decimal) -> None:
        if amount <= Decimal("0.00"):
            raise ValueError("Amount must be positive.")
        self.balance += amount

@dataclass(frozen=True)
class LedgerEntry:
    id: uuid.UUID
    transaction_id: uuid.UUID
    account_id: uuid.UUID
    entry_type: EntryType
    amount: Decimal
    created_at_utc: datetime

class FinancialTransaction:
    def __init__(self, idempotency_key: str, source_id: uuid.UUID, target_id: uuid.UUID, amount: Decimal):
        if source_id == target_id:
            raise ValueError("Source and target accounts must be distinct.")
        if amount <= Decimal("0.00"):
            raise ValueError("Amount must be positive.")

        self.id = uuid.uuid4()
        self.idempotency_key = idempotency_key
        self.source_id = source_id
        self.target_id = target_id
        self.amount = amount
        self.status = TransactionStatus.PENDING
        self.failure_reason: Optional[str] = None
        self.created_at = datetime.now(timezone.utc)

    def mark_completed(self) -> None:
        self.status = TransactionStatus.COMPLETED

    def mark_failed(self, reason: str) -> None:
        self.status = TransactionStatus.FAILED
        self.failure_reason = reason

# -------------------- Service Orchestrator --------------------
class WalletService:
    def __init__(self):
        self._accounts: Dict[uuid.UUID, WalletAccount] = {}
        self._processed_txns: Dict[str, FinancialTransaction] = {}
        # Per-key async gates serialize concurrent retries sharing the same idempotency_key
        # while allowing transfers with distinct keys to run in parallel.
        self._idempotency_gates: Dict[str, asyncio.Lock] = {}
        self._ledger: List[LedgerEntry] = []
        self._lock = threading.RLock()

    def register_account(self, account: WalletAccount) -> None:
        with self._lock:
            self._accounts[account.id] = account

    async def transfer_funds(
        self,
        idempotency_key: str,
        source_id: uuid.UUID,
        target_id: uuid.UUID,
        amount: Decimal
    ) -> Tuple[bool, uuid.UUID, Optional[str]]:
        if not idempotency_key or not idempotency_key.strip():
            return False, uuid.UUID(int=0), "Idempotency key is required."

        # 1. Atomic Idempotency Gate:
        # Retrieve or create a per-key lock under self._lock, then await that gate so two
        # simultaneous retries cannot both bypass the lookup check and double-debit.
        with self._lock:
            key_gate = self._idempotency_gates.setdefault(idempotency_key, asyncio.Lock())

        async with key_gate:
            with self._lock:
                existing = self._processed_txns.get(idempotency_key)
                if existing:
                    return (
                        existing.status == TransactionStatus.COMPLETED,
                        existing.id,
                        existing.failure_reason
                    )

                source = self._accounts.get(source_id)
                target = self._accounts.get(target_id)
                if not source or not target:
                    return False, uuid.UUID(int=0), "One or both accounts do not exist."

                if source.currency != target.currency:
                    return False, uuid.UUID(int=0), "Cross-currency transfer requires exchange conversion."

                # Claim the key immediately with a Pending placeholder before releasing self._lock.
                tx = FinancialTransaction(idempotency_key, source_id, target_id, amount)
                self._processed_txns[idempotency_key] = tx

            # 2. Deadlock Prevention (Deterministic Lock Ordering by UUID):
            # Always acquire the smaller UUID first (lower-numbered chopstick first).
            # Reverse concurrent transfers (A -> B and B -> A) both queue on Min(A, B),
            # preventing circular wait deadlocks.
            first, second = (source, target) if source.id < target.id else (target, source)

            try:
                await first.lock.acquire()
                try:
                    await second.lock.acquire()
                    try:
                        # 3. Balance check inside both account locks to avoid stale reads.
                        if source.balance < amount:
                            tx.mark_failed("Insufficient balance.")
                            return False, tx.id, "Insufficient balance."

                        # 4. Double-Entry Execution (Balanced Seesaw):
                        # Verify signed net change equals zero before mutating balances or ledger.
                        now = datetime.now(timezone.utc)
                        debit_entry = LedgerEntry(uuid.uuid4(), tx.id, source.id, EntryType.DEBIT, amount, now)
                        credit_entry = LedgerEntry(uuid.uuid4(), tx.id, target.id, EntryType.CREDIT, amount, now)

                        signed_net = (-debit_entry.amount) + credit_entry.amount
                        if signed_net != Decimal("0"):
                            raise RuntimeError(f"Double-entry invariant violated: Debit + Credit = {signed_net}.")

                        source.debit(amount)
                        target.credit(amount)

                        with self._lock:
                            self._ledger.append(debit_entry)
                            self._ledger.append(credit_entry)
                            tx.mark_completed()

                        return True, tx.id, None
                    finally:
                        # Release the second (inner) lock first inside finally so exceptions
                        # never leave an account stuck locked forever.
                        second.lock.release()
                finally:
                    # Release the first (outer) lock strictly after the inner lock is freed.
                    first.lock.release()
            except BaseException:
                # Roll back the Pending placeholder on cancellation or unexpected failure
                # so future retries are not blocked by an incomplete entry.
                if tx.status == TransactionStatus.PENDING:
                    with self._lock:
                        self._processed_txns.pop(idempotency_key, None)
                raise

    async def get_balance(self, account_id: uuid.UUID) -> Decimal:
        with self._lock:
            account = self._accounts.get(account_id)
        if not account:
            raise KeyError(f"Account {account_id} not found.")
        async with account.lock:
            return account.balance
```

---

## 🏛️ Phase 6: Extensibility Drill & Edge Cases

| Edge Case | Failure Mode / Trap | Production Solution |
| :--- | :--- | :--- |
| **Reverse Transfer Deadlock** | User 1 sends \$50 (A -> B); User 2 sends \$30 (B -> A) at the exact same millisecond. | Sort account IDs before acquiring locks: `Min(A, B)` is always acquired first by both threads, eliminating circular wait. |
| **Idempotency Key Reuse with Different Payload** | Client sends key `"tx_101"` for \$50, then mistakenly sends `"tx_101"` for \$500. | Check payload hash against original key registration; reject with HTTP 422 Unprocessable Entity if parameters mismatch. |
| **Floating-Point Cent Discrepancy** | Using `float` causes `0.1 + 0.2 = 0.30000000000000004`, generating unbalanced ledger sum. | Strictly enforce 128-bit `decimal` / Python `Decimal`. Sum of Debits minus Credits strictly equals zero. |
| **Transfer to Same Account (`Source == Target`)** | Account transfers money to itself, acquiring self-deadlock or artificial fees. | Guard assertion throws `ArgumentException` at domain entity creation. |
| **Distributed Multi-Service Split (Microservices)** | Source account is in EU Datacenter; Target account is in US Datacenter. | Execute **Saga Pattern** with asynchronous compensation events. Debit Source with `Pending` status; issue compensating credit if US transfer fails. |
