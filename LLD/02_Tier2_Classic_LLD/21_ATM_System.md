# 21. ATM System: State Pattern, Chain of Responsibility Cash Dispenser & Concurrency

> **Problem Scope:** Design an Automated Teller Machine (ATM) supporting secure card authentication, multi-state session transitions (`Idle -> HasCard -> Authenticated -> Dispensing`), and a Chain of Responsibility cash dispenser algorithm across currency denominations (\$100, \$50, \$20, \$10).

### Everyday Analogy: The Bulletproof Bank-Teller Window

Imagine a single bank teller working behind a bulletproof glass window. Only **one customer** can step up and hold a conversation at a time—if someone else shouts from behind the velvet rope while cash is being counted, the teller ignores them until the current transaction finishes. When a customer asks to withdraw money, the teller does **not** stamp the withdrawal slip and debit the ledger first. Instead, the teller quietly peeks inside the cash drawers and counts envelopes from the **largest bills down to the smallest** (`$100 -> $50 -> $20 -> $10`). Only after confirming that the exact amount can actually be handed over does the teller debit the account, lock the glass tray while pushing the cash through, and return the customer's card.

That physical discipline explains the three design choices at the heart of this system:
1. **Strict session lifecycle:** A customer progresses through `Idle -> HasCard -> Authenticated -> Dispensing -> Idle`, so actions like entering a PIN or withdrawing cash only succeed when the machine is actually ready for them.
2. **Pre-flight cash check before debiting:** Calling `CanDispense` before `TryDebit` guarantees we never charge a customer's bank account for bills the machine cannot physically hand over.
3. **Hard lockout during dispensing:** Transitioning into `DispensingState` while holding a monitor lock prevents a second button press, card-eject tap, or concurrent thread from corrupting the session or double-dispensing cash.

---

## 🏛️ Phase 1: Requirements & Non-Functional Requirements (NFRs)

In a real ATM interview, start by separating what the machine *must do for the customer* from the *safety guarantees* that protect both the bank and the cash cassettes. Notice how every functional requirement maps directly to a real-world failure mode: a stolen card, an out-of-order button press, an empty \$20 drawer, or a network timeout during withdrawal.

### Functional Requirements
1. **Card Insertion & Validation:** Accept bank cards, verify expiration dates, and enforce a 3-attempt PIN retry policy. Retain card on exceeding attempts.
2. **Session Lifecycle (State Pattern):** Transition through `Idle -> HasCard -> Authenticated -> Dispensing`. Operations (e.g. withdraw, check balance) are only legal in `Authenticated` state.
3. **Cash Dispenser (Chain of Responsibility):** Dispense requested withdrawal amount using available physical cassette bill denominations (\$100, \$50, \$20, \$10). If exact combination cannot be fulfilled, abort without debiting.
4. **Bank Account Debit Integration:** Atomic interaction with core banking system (`IBankService`) verifying sufficient account funds.
5. **Card Ejection & Audit Trail:** Eject card upon customer session exit, cancellation, or successful cash dispensing.

### Non-Functional Requirements
1. **Thread Safety & Physical Invariants:** Protect ATM cash cassette reserves from race conditions with internal locks. Prevent double-spending across multiple ATMs referencing the same account.
2. **Deterministic State Invariants:** Illegal method invocations in incorrect states throw deterministic domain exceptions or return explicit validation failures.
3. **Monetary Precision:** Strictly 128-bit `decimal` / Python `Decimal` so binary floating-point rounding bugs (like `0.1 + 0.2 != 0.3`) can never creep into ledger debits or balance checks.

---

## 🏛️ Phase 2: Core Domain Contracts

> 💭 **Thinking Out Loud:** "Before writing any state classes or cash math, I want to lock down the thin interfaces between the ATM host, the state objects, the remote bank, and the physical dispenser chain. Keeping `IBankService` behind an interface lets us swap in an idempotent network client later, and splitting `CanDispense` from `Dispense` enforces our look-before-you-debit safety rule."

Each contract below owns one narrow responsibility: `Card` is an immutable value object, `IAtmState` enforces lifecycle legality, `IBankService` isolates core-banking side effects, and `ICashDispenser` models a single currency cassette in the dispensing chain.

```csharp
public record Card(string CardNumber, DateOnly ExpiryDate);

public interface IAtmState
{
    void InsertCard(AtmContext context, Card card);
    void EjectCard(AtmContext context);
    void EnterPin(AtmContext context, string pin);
    void WithdrawCash(AtmContext context, decimal amount);
}

public interface IBankService
{
    bool ValidatePin(string cardNumber, string pin);
    decimal GetBalance(string cardNumber);
    bool TryDebit(string cardNumber, decimal amount);
}

public interface ICashDispenser
{
    void SetNext(ICashDispenser nextDispenser);
    bool CanDispense(int amount);
    void Dispense(int amount, Dictionary<int, int> dispensedBills);
}
```

---

## 🏛️ Phase 3: Class & State Modeling

> 💭 **Thinking Out Loud:** "Because the ATM behaves completely differently depending on where the customer is in their session, I will model the lifecycle explicitly as a state machine first, then translate those transitions into our `AtmContext` and `IAtmState` class hierarchy so illegal transitions become impossible to overlook."

The state diagram below traces every legal path from power-on to card ejection, including the security branch where three consecutive wrong PINs retain the card and reset the machine to `Idle`.

### ATM State Machine Diagram
```mermaid
stateDiagram-v2
    [*] --> Idle: Power On / Ready
    Idle --> HasCard: InsertCard(card) [Not expired]
    HasCard --> Authenticated: EnterPin(pin) [Correct PIN]
    HasCard --> HasCard: EnterPin(pin) [Wrong PIN, Attempts < 3]
    HasCard --> Idle: EnterPin(pin) [Attempts >= 3, Card Retained]
    HasCard --> Idle: EjectCard() [Customer cancels]

    Authenticated --> Dispensing: WithdrawCash(amount) [Funds & Cash Available]
    Authenticated --> Idle: EjectCard() [Customer ends session]

    Dispensing --> Idle: Dispense Complete & Card Ejected
```

### Domain Class Diagram
```mermaid
classDiagram
    direction TB

    class Card {
        +string CardNumber
        +DateOnly ExpiryDate
        +IsExpired() bool
    }

    class IAtmState {
        <<interface>>
        +InsertCard(AtmContext, Card)
        +EjectCard(AtmContext)
        +EnterPin(AtmContext, string)
        +WithdrawCash(AtmContext, decimal)
    }

    class AtmContext {
        -IAtmState _currentState
        -IBankService _bankService
        -ICashDispenser _dispenserChain
        -Card _currentCard
        +InsertCard(Card)
        +EnterPin(string)
        +WithdrawCash(decimal)
        +EjectCard()
        +TransitionTo(IAtmState)
    }

    class ICashDispenser {
        <<interface>>
        +SetNext(ICashDispenser)
        +CanDispense(int amount) bool
        +Dispense(int amount, Dictionary~int, int~)
    }

    class BillDispenser {
        -int _denomination
        -int _availableCount
        -ICashDispenser _next
    }

    ICashDispenser <|.. BillDispenser
    AtmContext *-- IAtmState
    AtmContext *-- ICashDispenser
    AtmContext o-- Card
```

---

## 🏛️ Phase 4: Patterns & Concurrency Architecture

> 💭 **Thinking Out Loud:** "If I cram every `if (state == ...)` check into one giant `AtmMachine` class, adding a new state like `MaintenanceState` means editing every single method. The State Pattern keeps each state's rules isolated, while Chain of Responsibility lets us add or remove bill denominations without touching the withdrawal workflow."

1. **State Pattern (`IAtmState`):** Distributes transition rules cleanly into `IdleState`, `HasCardState`, `AuthenticatedState`, and `DispensingState`. Adding a `MaintenanceState` requires zero edits to existing state classes.
2. **Chain of Responsibility (`ICashDispenser`):**
   - Cascades from highest denomination (\$100) down to lowest (\$10).
   - Each handler calculates `take = min(amount / denom, availableCount)` and forwards the remaining amount to the next handler.
   - A dry-run `CanDispense` step runs before mutating physical cassette counts or charging the bank account.
3. **Double-Spend Prevention:** Account debit runs *after* `CanDispense` confirms bills are available, and *before* physical cassette registers are decremented under the context's lock monitor.

### Two Real-World Production Nuances

- **Greedy Chain Failure on Non-Canonical Cassettes:** Taking the largest bill first works well when cassettes are fully stocked with standard currency denominations, but it can falsely fail when a cassette runs dry. For example, if a customer requests **\$60** when the ATM holds one **\$50** bill, three **\$20** bills, and zero **\$10** bills, a greedy chain grabs the \$50 bill, gets stuck with \$10 remaining, and aborts—even though `3 * $20 = $60` is a valid dispense! In a production cash engine where cassettes run unevenly dry, either fall back to backtracking/dynamic programming when greedy fails, or keep `$10` reserves monitored so alerts fire before a dry-out breaks greedy dispensing.
- **Rollback & Reconciliation After `TryDebit` Succeeds:** Even though `CanDispense` checked bill counts right before `TryDebit`, physical hardware can still jam, lose power, or fail to open the shutter *after* the bank has already debited the customer's account. Because you cannot wrap a remote bank HTTP call and a mechanical bill feeder inside one database transaction, production ATMs use a **compensating reversal strategy**: write a durable Two-Phase Transaction Log (`DEBIT_CONFIRMED -> DISPENSE_STARTED -> DISPENSE_CONFIRMED`) and, if `Dispense` throws or the shutter sensor fails to detect cash pickup within the timeout, trigger an idempotent reversal/refund credit (`TryRefund` / reconciliation job) so the customer is never out of pocket.

---

## 🏛️ Phase 5: Production-Ready Idiomatic Implementations

### C# (.NET 8 / 9) Primary Implementation

```csharp
using System;
using System.Collections.Generic;

namespace AtmEngine;

public record Card(string CardNumber, DateOnly ExpiryDate)
{
    public bool IsExpired => ExpiryDate < DateOnly.FromDateTime(DateTime.Today);
}

public interface IBankService
{
    bool ValidatePin(string cardNumber, string pin);
    decimal GetBalance(string cardNumber);
    bool TryDebit(string cardNumber, decimal amount);
}

// -------------------- Chain of Responsibility: Cash Dispenser --------------------
public interface ICashDispenser
{
    void SetNext(ICashDispenser next);
    bool CanDispense(int amount);
    void Dispense(int amount, Dictionary<int, int> dispensed);
}

public class BillDispenser : ICashDispenser
{
    private readonly int _denomination;
    private int _availableCount;
    private ICashDispenser? _next;

    public BillDispenser(int denomination, int count)
    {
        _denomination = denomination;
        _availableCount = count;
    }

    public void SetNext(ICashDispenser next) => _next = next;

    public bool CanDispense(int amount)
    {
        // Dry-run check: never mutate _availableCount before the bank debit succeeds.
        // Note: greedy matching can falsely return false on non-canonical combinations
        // when a cassette runs dry (e.g., $60 using 1x$50 + 3x$20 + 0x$10).
        // Use backtracking/DP if partial cassette exhaustion must still succeed.
        var needed = amount / _denomination;
        var take = Math.Min(needed, _availableCount);
        var remaining = amount - (take * _denomination);

        if (remaining == 0) return true;
        return _next != null && _next.CanDispense(remaining);
    }

    public void Dispense(int amount, Dictionary<int, int> dispensed)
    {
        var needed = amount / _denomination;
        var take = Math.Min(needed, _availableCount);
        var remaining = amount - (take * _denomination);

        if (take > 0)
        {
            // Commit physical cassette decrement only after CanDispense and TryDebit pass.
            _availableCount -= take;
            dispensed[_denomination] = take;
        }

        if (remaining > 0 && _next != null)
        {
            _next.Dispense(remaining, dispensed);
        }
    }
}

// -------------------- State Pattern --------------------
public interface IAtmState
{
    void InsertCard(AtmContext context, Card card);
    void EjectCard(AtmContext context);
    void EnterPin(AtmContext context, string pin);
    void WithdrawCash(AtmContext context, decimal amount);
}

public class IdleState : IAtmState
{
    public void InsertCard(AtmContext context, Card card)
    {
        if (card.IsExpired)
            throw new InvalidOperationException("Inserted card is expired.");

        context.CurrentCard = card;
        context.FailedPinAttempts = 0;
        context.TransitionTo(new HasCardState());
    }

    public void EjectCard(AtmContext context) =>
        throw new InvalidOperationException("No card in slot.");

    public void EnterPin(AtmContext context, string pin) =>
        throw new InvalidOperationException("Please insert your card first.");

    public void WithdrawCash(AtmContext context, decimal amount) =>
        throw new InvalidOperationException("Please insert your card first.");
}

public class HasCardState : IAtmState
{
    private const int MaxAttempts = 3;

    public void InsertCard(AtmContext context, Card card) =>
        throw new InvalidOperationException("Card slot is already occupied.");

    public void EjectCard(AtmContext context)
    {
        context.CurrentCard = null;
        context.TransitionTo(new IdleState());
    }

    public void EnterPin(AtmContext context, string pin)
    {
        if (context.BankService.ValidatePin(context.CurrentCard!.CardNumber, pin))
        {
            context.TransitionTo(new AuthenticatedState());
        }
        else
        {
            context.FailedPinAttempts++;
            if (context.FailedPinAttempts >= MaxAttempts)
            {
                context.CurrentCard = null; // Retain card for security
                context.TransitionTo(new IdleState());
                throw new InvalidOperationException("Card blocked due to 3 consecutive failed PIN attempts.");
            }
            throw new InvalidOperationException($"Incorrect PIN. Attempts remaining: {MaxAttempts - context.FailedPinAttempts}");
        }
    }

    public void WithdrawCash(AtmContext context, decimal amount) =>
        throw new InvalidOperationException("Please authenticate with PIN first.");
}

public class AuthenticatedState : IAtmState
{
    public void InsertCard(AtmContext context, Card card) =>
        throw new InvalidOperationException("Session active. Cannot insert another card.");

    public void EjectCard(AtmContext context)
    {
        context.CurrentCard = null;
        context.TransitionTo(new IdleState());
    }

    public void EnterPin(AtmContext context, string pin) =>
        throw new InvalidOperationException("Already authenticated.");

    public void WithdrawCash(AtmContext context, decimal amount)
    {
        // Guard against zero, negative, fractional cents, or amounts not divisible by
        // the smallest physical cassette ($10). Using decimal avoids float precision drift.
        if (amount <= 0 || amount % 10 != 0)
            throw new ArgumentException("Amount must be a positive multiple of 10.");

        // Safe cast to int now that we verified a positive whole multiple of 10.
        var intAmount = (int)amount;

        // Pre-flight check: verify physical bills BEFORE debiting the customer's account
        // so we avoid unnecessary bank round-trips and reversals when cash is unavailable.
        if (!context.DispenserChain.CanDispense(intAmount))
            throw new InvalidOperationException("ATM cannot fulfill exact denominations for this amount.");

        // Atomic debit at the core bank prevents double-spending across multiple ATMs.
        if (!context.BankService.TryDebit(context.CurrentCard!.CardNumber, amount))
            throw new InvalidOperationException("Bank declined: Insufficient account funds.");

        // Enter DispensingState to reject any concurrent button presses or card ejects
        // while the physical bill feeder is active.
        context.TransitionTo(new DispensingState());

        var dispensed = new Dictionary<int, int>();
        // Production note: wrap Dispense in a try/catch + durable transaction log.
        // If hardware jams or power drops after TryDebit succeeded, trigger an
        // idempotent compensating reversal credit against IBankService.
        context.DispenserChain.Dispense(intAmount, dispensed);

        // Auto-eject card and reset session state after cash is successfully handed over.
        context.CurrentCard = null;
        context.TransitionTo(new IdleState());
    }
}

public class DispensingState : IAtmState
{
    public void InsertCard(AtmContext context, Card card) => throw new InvalidOperationException("Hardware busy dispensing cash.");
    public void EjectCard(AtmContext context) => throw new InvalidOperationException("Hardware busy dispensing cash.");
    public void EnterPin(AtmContext context, string pin) => throw new InvalidOperationException("Hardware busy dispensing cash.");
    public void WithdrawCash(AtmContext context, decimal amount) => throw new InvalidOperationException("Hardware busy dispensing cash.");
}

// -------------------- ATM Context Host --------------------
public class AtmContext
{
    // Single reentrant monitor serializes all customer actions on this physical terminal,
    // protecting CurrentState, CurrentCard, FailedPinAttempts, and cassette counts together.
    private readonly object _syncLock = new();

    public IAtmState CurrentState { get; private set; } = new IdleState();
    public IBankService BankService { get; }
    public ICashDispenser DispenserChain { get; }
    public Card? CurrentCard { get; set; }
    public int FailedPinAttempts { get; set; }

    public AtmContext(IBankService bankService, ICashDispenser dispenserChain)
    {
        BankService = bankService ?? throw new ArgumentNullException(nameof(bankService));
        DispenserChain = dispenserChain ?? throw new ArgumentNullException(nameof(dispenserChain));
    }

    public void TransitionTo(IAtmState newState) => CurrentState = newState;

    // Each public entry point holds _syncLock for the entire state check + transition +
    // cassette mutation so two threads can never interleave mid-withdrawal.
    public void InsertCard(Card card) { lock (_syncLock) { CurrentState.InsertCard(this, card); } }
    public void EnterPin(string pin) { lock (_syncLock) { CurrentState.EnterPin(this, pin); } }
    public void WithdrawCash(decimal amount) { lock (_syncLock) { CurrentState.WithdrawCash(this, amount); } }
    public void EjectCard() { lock (_syncLock) { CurrentState.EjectCard(this); } }
}
```

---

### Python (3.11+) Secondary Implementation

```python
from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
import threading
from typing import Dict, Optional

@dataclass(frozen=True)
class Card:
    card_number: str
    expiry_date: date

    @property
    def is_expired(self) -> bool:
        return self.expiry_date < date.today()

class BankService(ABC):
    @abstractmethod
    def validate_pin(self, card_number: str, pin: str) -> bool:
        pass

    @abstractmethod
    def try_debit(self, card_number: str, amount: Decimal) -> bool:
        pass

# -------------------- Chain of Responsibility: Cash Dispenser --------------------
class CashDispenser(ABC):
    @abstractmethod
    def set_next(self, next_dispenser: CashDispenser) -> None:
        pass

    @abstractmethod
    def can_dispense(self, amount: int) -> bool:
        pass

    @abstractmethod
    def dispense(self, amount: int, dispensed: Dict[int, int]) -> None:
        pass

class BillDispenser(CashDispenser):
    def __init__(self, denomination: int, count: int):
        self.denomination = denomination
        self.available_count = count
        self._next: Optional[CashDispenser] = None

    def set_next(self, next_dispenser: CashDispenser) -> None:
        self._next = next_dispenser

    def can_dispense(self, amount: int) -> bool:
        # Dry-run check: inspect available bills without mutating cassette counts.
        # Caveat: greedy top-down matching can falsely fail on non-canonical cases
        # when a cassette runs dry (e.g., $60 with 1x$50 + 3x$20 + 0x$10).
        # Switch to backtracking/DP if you must handle partial cassette dry-outs.
        needed = amount // self.denomination
        take = min(needed, self.available_count)
        remaining = amount - (take * self.denomination)

        if remaining == 0:
            return True
        return self._next is not None and self._next.can_dispense(remaining)

    def dispense(self, amount: int, dispensed: Dict[int, int]) -> None:
        needed = amount // self.denomination
        take = min(needed, self.available_count)
        remaining = amount - (take * self.denomination)

        if take > 0:
            # Mutate physical bill count only after CanDispense and bank debit succeeded.
            self.available_count -= take
            dispensed[self.denomination] = take

        if remaining > 0 and self._next:
            self._next.dispense(remaining, dispensed)

# -------------------- State Pattern --------------------
class AtmState(ABC):
    @abstractmethod
    def insert_card(self, context: AtmContext, card: Card) -> None:
        pass

    @abstractmethod
    def eject_card(self, context: AtmContext) -> None:
        pass

    @abstractmethod
    def enter_pin(self, context: AtmContext, pin: str) -> None:
        pass

    @abstractmethod
    def withdraw_cash(self, context: AtmContext, amount: Decimal) -> None:
        pass

class IdleState(AtmState):
    def insert_card(self, context: AtmContext, card: Card) -> None:
        if card.is_expired:
            raise ValueError("Card is expired.")
        context.current_card = card
        context.failed_pin_attempts = 0
        context.transition_to(HasCardState())

    def eject_card(self, context: AtmContext) -> None:
        raise ValueError("No card in slot.")

    def enter_pin(self, context: AtmContext, pin: str) -> None:
        raise ValueError("Insert card first.")

    def withdraw_cash(self, context: AtmContext, amount: Decimal) -> None:
        raise ValueError("Insert card first.")

class HasCardState(AtmState):
    MAX_ATTEMPTS = 3

    def insert_card(self, context: AtmContext, card: Card) -> None:
        raise ValueError("Slot occupied.")

    def eject_card(self, context: AtmContext) -> None:
        context.current_card = None
        context.transition_to(IdleState())

    def enter_pin(self, context: AtmContext, pin: str) -> None:
        assert context.current_card is not None
        if context.bank_service.validate_pin(context.current_card.card_number, pin):
            context.transition_to(AuthenticatedState())
        else:
            context.failed_pin_attempts += 1
            if context.failed_pin_attempts >= self.MAX_ATTEMPTS:
                context.current_card = None  # Retain card
                context.transition_to(IdleState())
                raise ValueError("Card retained due to 3 failed attempts.")
            raise ValueError(f"Incorrect PIN. {self.MAX_ATTEMPTS - context.failed_pin_attempts} attempts left.")

    def withdraw_cash(self, context: AtmContext, amount: Decimal) -> None:
        raise ValueError("Authenticate with PIN first.")

class AuthenticatedState(AtmState):
    def insert_card(self, context: AtmContext, card: Card) -> None:
        raise ValueError("Session active.")

    def eject_card(self, context: AtmContext) -> None:
        context.current_card = None
        context.transition_to(IdleState())

    def enter_pin(self, context: AtmContext, pin: str) -> None:
        raise ValueError("Already authenticated.")

    def withdraw_cash(self, context: AtmContext, amount: Decimal) -> None:
        # Use exact Decimal arithmetic so cents/rounding drift cannot slip past the guard.
        if amount <= Decimal("0.00") or amount % Decimal("10") != Decimal("0"):
            raise ValueError("Amount must be a positive multiple of 10.")

        # Safe conversion now that amount is guaranteed to be a positive multiple of 10.
        int_amount = int(amount)

        # Pre-flight cash check BEFORE debiting the bank account avoids charging the
        # customer when the ATM lacks exact bill denominations.
        if not context.dispenser.can_dispense(int_amount):
            raise ValueError("ATM cannot dispense exact bill denominations.")

        assert context.current_card is not None
        # Atomic debit prevents double-spending across multiple ATMs.
        if not context.bank_service.try_debit(context.current_card.card_number, amount):
            raise ValueError("Bank declined: Insufficient funds.")

        # Lock out competing actions while physical dispensing is in progress.
        context.transition_to(DispensingState())
        dispensed: Dict[int, int] = {}
        # Production note: record a durable transaction log before dispensing and issue
        # an idempotent compensating refund if hardware jams after try_debit succeeded.
        context.dispenser.dispense(int_amount, dispensed)

        # Auto-eject card and return terminal to Idle for the next customer.
        context.current_card = None
        context.transition_to(IdleState())

class DispensingState(AtmState):
    def insert_card(self, context: AtmContext, card: Card) -> None: raise ValueError("Busy dispensing.")
    def eject_card(self, context: AtmContext) -> None: raise ValueError("Busy dispensing.")
    def enter_pin(self, context: AtmContext, pin: str) -> None: raise ValueError("Busy dispensing.")
    def withdraw_cash(self, context: AtmContext, amount: Decimal) -> None: raise ValueError("Busy dispensing.")

# -------------------- ATM Context Host --------------------
class AtmContext:
    def __init__(self, bank_service: BankService, dispenser: CashDispenser):
        self.bank_service = bank_service
        self.dispenser = dispenser
        self.current_state: AtmState = IdleState()
        self.current_card: Optional[Card] = None
        self.failed_pin_attempts = 0
        # Reentrant lock serializes all terminal actions so concurrent threads cannot
        # interleave state transitions, PIN counters, or cassette decrements.
        self._lock = threading.RLock()

    def transition_to(self, new_state: AtmState) -> None:
        self.current_state = new_state

    # Hold _lock across the entire state check, transition, and side effect so the
    # physical machine behaves like a single-customer teller window.
    def insert_card(self, card: Card) -> None:
        with self._lock:
            self.current_state.insert_card(self, card)

    def enter_pin(self, pin: str) -> None:
        with self._lock:
            self.current_state.enter_pin(self, pin)

    def withdraw_cash(self, amount: Decimal) -> None:
        with self._lock:
            self.current_state.withdraw_cash(self, amount)

    def eject_card(self) -> None:
        with self._lock:
            self.current_state.eject_card(self)
```

---

## 🏛️ Phase 6: Extensibility Drill & Edge Cases

| Edge Case | Failure Mode / Trap | Production Solution |
| :--- | :--- | :--- |
| **Insufficient Exact Bill Denominations** | User requests \$70, but ATM only has \$50 and \$100 bills. | `CanDispense(70)` returns `false` during pre-flight check; rejects transaction before debiting account. |
| **Power Failure Mid-Dispense** | Account is debited, but cash shutter fails to open. | Implement Two-Phase Transaction Log with hardware sensor confirmation. If sensor doesn't confirm pick up within 30s, dispatch automated reversal credit to bank. |
| **Card Skimming / Brute-Force PIN** | Attacker iterates PINs across multiple sessions. | Global failed counter tracks card number across all ATMs in network; permanently locks card on 3rd aggregate failure. |
| **Multiple Concurrent Cash Requests** | Two ATMs attempt withdrawal on the same joint account simultaneously. | Bank service enforces distributed locking or Optimistic Concurrency Control (`RowVersion`) on account balance. |
| **Deposit Functionality Extension** | Supporting cash and check deposits. | Add `Deposit(amount)` to `IAtmState`; implement only in `AuthenticatedState`, routing to an `ICashDepositValidator`. |
