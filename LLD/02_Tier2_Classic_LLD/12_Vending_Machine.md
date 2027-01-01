# 12. Vending Machine: State Pattern & Exact Change Algorithm

> **Problem Scope:** Design a production-grade automated Vending Machine supporting multi-currency/coin denominations, product inventory tracking, state transitions (`Idle`, `HasMoney`, `Dispensing`, `OutOfOrder`), and a safe change-dispensing algorithm.

---

## 💡 Intuitive Hook: The Escrow Coin Tray

Think of how a real vending machine handles your money before you hear the snack coil turn. When you drop quarters into the slot, those coins do not fall straight into the locked cash box inside the machine. Instead, they sit in a temporary **escrow tray**. While the coins are in that tray, pressing **Cancel** simply tips the tray back out to you, leaving the machine's locked revenue box completely untouched.

Only after the machine verifies that your chosen snack is in stock, confirms you have inserted enough money, and checks that it can make exact change does it drop the snack, return your change from the drawer, and sweep your escrowed coins into the locked box. Keeping that temporary holding tray separate from permanent state is the core mental model behind a safe, atomic Vending Machine design.

---

## 🏛️ Phase 1: Requirements & Non-Functional Requirements (NFRs)

In a live LLD interview, you want to start by locking down what the machine must do and where failure would hurt the most. A vending machine handles real money and physical inventory, so the most important requirements center on preventing silent inconsistencies—like taking a customer's coins without dropping a snack, or decrementing stock when the machine cannot return exact change.

### Functional Requirements
1. **Coin & Cash Acceptance:** Accept valid coin denominations (for example, 5c, 10c, 25c, and 100c / \$1). Maintain an internal cash drawer of available change denominations.
2. **Product Selection & Dispensation:** Display available inventory with shelf positions (for example, `"A1"`, `"B2"`). When the user has inserted enough balance for an available item, dispense the product and decrement inventory.
3. **Change Calculation:** Calculate and dispense exact change using the cash drawer's available coin counts. If exact change cannot be provided, reject the purchase cleanly without mutating inventory or keeping the user's coins.
4. **Refund / Cancel:** Allow the user to abort the transaction before dispensation and refund the exact coins currently sitting in escrow.
5. **Maintenance & Refill:** Allow maintenance operators to restock products, collect accumulated revenue, and refill change denominations.

### Non-Functional Requirements
1. **Thread Safety & Atomicity:** Inventory decrement, coin escrow commit, and cash drawer change deduction must behave as a single atomic unit. If a step fails (such as insufficient change), no partial state mutation may occur, and rapid concurrent inputs must never cause double-dispensing.
2. **State Machine Invariant Enforcement:** Only valid state transitions are permitted. Illegal operations (such as dispensing while in `IdleState` or inserting coins during `DispensingState`) must throw deterministic domain exceptions.
3. **Precision & Memory:** Represent all money as integer cents (`int` representing pennies/cents) rather than `double` or `float`, eliminating binary floating-point rounding bugs such as `0.1 + 0.2 == 0.30000000000000004`.

---

## 🏛️ Phase 2: Core Domain Contracts

Before wiring up concrete classes or lock logic, define the thin contracts that shape the rest of the system. Using immutable value types for `Product` and `ChangeResult` prevents callers from accidentally mutating catalog prices or audit results mid-transaction. Keeping `IVendingMachineState` focused on the four core user actions ensures every state implements the exact same behavioral surface.

```csharp
public enum Coin { Nickel = 5, Dime = 10, Quarter = 25, Dollar = 100 }

public record Product(string Code, string Name, int PriceCents);

public record ChangeResult(bool Success, IReadOnlyDictionary<Coin, int> DispensedCoins, string? ErrorMessage);

public interface IVendingMachineState
{
    void InsertCoin(VendingMachine machine, Coin coin);
    void SelectProduct(VendingMachine machine, string productCode);
    void Dispense(VendingMachine machine);
    IReadOnlyList<Coin> CancelAndRefund(VendingMachine machine);
}
```

---

## 🏛️ Phase 3: Class & State Modeling

A vending machine's behavior depends completely on *what phase of a transaction it is in*, so modeling the lifecycle explicitly before writing code prevents nasty corner-case bugs. In the state diagram below, the machine starts in `Idle` waiting for money. Dropping the first coin moves it into `HasMoney`, where the user can keep adding coins, cancel for a full escrow refund, or pick a product. Only when the selection passes every guard—in stock, enough balance, and exact change available—does the machine lock into `Dispensing`. Once the item drops and change is deducted, it sweeps the escrowed coins into the cash drawer and loops back to `Idle`.

### Lifecycle State Machine Diagram
```mermaid
stateDiagram-v2
    [*] --> Idle: Machine Ready

    Idle --> HasMoney: InsertCoin(coin)
    HasMoney --> HasMoney: InsertCoin(coin)
    HasMoney --> Idle: CancelAndRefund() [Returns escrowed coins]

    HasMoney --> Dispensing: SelectProduct(code) [Balance >= Price, In Stock, Change Available]
    HasMoney --> HasMoney: SelectProduct(code) [Insufficient Balance, Out of Stock, or No Exact Change]

    Dispensing --> Idle: Dispense() [Change deducted, Stock decremented, Escrow committed]

    Idle --> OutOfOrder: Service Failure / Hardware Fault
    OutOfOrder --> Idle: Maintainer Reset / Refill
```

### Compact State Transition Table

| Current State | Event | Guard | Next State | Side Effect |
| :--- | :--- | :--- | :--- | :--- |
| `Idle` | `InsertCoin(coin)` | Valid denomination | `HasMoney` | Adds coin to `_insertedCoins` escrow tray |
| `Idle` | `SelectProduct` / `Dispense` | — | `Idle` | Throws `InvalidOperationException` / `ValueError` |
| `Idle` | `CancelAndRefund()` | — | `Idle` | Returns empty list (no coins in escrow) |
| `HasMoney` | `InsertCoin(coin)` | Valid denomination | `HasMoney` | Appends coin to `_insertedCoins` escrow tray |
| `HasMoney` | `SelectProduct(code)` | In stock, balance >= price, exact change feasible | `Dispensing` | Stores `SelectedSlot`; locks selection |
| `HasMoney` | `SelectProduct(code)` | Missing, out of stock, low balance, or no exact change | `HasMoney` | Throws exception; escrow & inventory untouched |
| `HasMoney` | `CancelAndRefund()` | — | `Idle` | Clears and returns exact escrowed coins |
| `Dispensing` | `Dispense()` | Slot available & exact change computed | `Idle` | Deducts change, decrements slot, commits escrow to drawer |
| `Dispensing` | `InsertCoin` / `SelectProduct` / `CancelAndRefund` | — | `Dispensing` | Throws exception; prevents mid-dispense tampering |
| `OutOfOrder` | `InsertCoin` / `SelectProduct` / `Dispense` | — | `OutOfOrder` | Throws out-of-order exception |
| `OutOfOrder` | `CancelAndRefund()` | — | `OutOfOrder` | Refunds any lingering escrowed coins safely |

In the class diagram below, `VendingMachine` acts as the context object that owns the shared state (`_inventory`, `_cashDrawer`, `_insertedCoins`, and `_syncLock`) and delegates every user command to its current `IVendingMachineState`. Each concrete state class (`IdleState`, `HasMoneyState`, `DispensingState`, `OutOfOrderState`) is stateless, meaning a single instance per state can live on the machine and be reused across thousands of transactions without extra heap allocations.

### Domain Class Diagram
```mermaid
classDiagram
    class VendingMachine {
        -IVendingMachineState _currentState
        -List~Coin~ _insertedCoins
        -Dictionary~string, ProductSlot~ _inventory
        -Dictionary~Coin, int~ _cashDrawer
        -object _lock
        +InsertCoin(Coin coin)
        +SelectProduct(string code)
        +Dispense()
        +CancelAndRefund() List~Coin~
        +SetState(IVendingMachineState state)
    }

    class ProductSlot {
        +Product Product
        +int Quantity
        +IsAvailable bool
        +Decrement()
        +Restock(int count)
    }

    class IVendingMachineState {
        <<interface>>
        +InsertCoin(VendingMachine, Coin)
        +SelectProduct(VendingMachine, string)
        +Dispense(VendingMachine)
        +CancelAndRefund(VendingMachine) List~Coin~
    }

    class IdleState {
        +InsertCoin(VendingMachine, Coin)
    }

    class HasMoneyState {
        +InsertCoin(VendingMachine, Coin)
        +SelectProduct(VendingMachine, string)
        +CancelAndRefund(VendingMachine) List~Coin~
    }

    class DispensingState {
        +Dispense(VendingMachine)
    }

    class OutOfOrderState {
        +CancelAndRefund(VendingMachine) List~Coin~
    }

    IVendingMachineState <|.. IdleState
    IVendingMachineState <|.. HasMoneyState
    IVendingMachineState <|.. DispensingState
    IVendingMachineState <|.. OutOfOrderState
    VendingMachine *-- IVendingMachineState
    VendingMachine *-- ProductSlot
```

---

## 🏛️ Phase 4: Patterns & Concurrency Architecture

Once the state diagram is clear, the architectural choices fall neatly into place. Without the **State Pattern**, every public method on `VendingMachine` (`InsertCoin`, `SelectProduct`, `Dispense`, `CancelAndRefund`) ends up containing a sprawling `switch (_currentState)` block. Whenever you add a new state—such as `OutOfOrder` or `Maintenance`—you have to hunt down and edit every single method, which makes it easy to forget a guard and introduce an illegal transition. By encapsulating each state's rules in its own class, the compiler enforces that every new state explicitly defines how it handles every action.

1. **State Pattern (Flyweight State Reuse):** Encapsulates state-specific behavior across `IdleState`, `HasMoneyState`, `DispensingState`, and `OutOfOrderState`. Because these state classes hold no mutable fields, `VendingMachine` allocates each one once and reuses the same instances across its lifetime.
2. **Greedy Change-Dispensing Algorithm (and Its Constrained-Drawer Caveat):** To return change of `C` cents:
   - Sort available coin denominations descending (`Dollar (100)`, `Quarter (25)`, `Dime (10)`, `Nickel (5)`).
   - Greedily pick `min(needed / denomination, available_count)`.
   - If remainder `> 0` after testing all denominations, return failure (`false` / empty result) **without mutating the drawer or inventory**.

   > [!WARNING]
   > **Greedy Change Caveat:** Greedy descending selection is always optimal for standard US denominations (`100`, `25`, `10`, `5`) when coin supplies are **unlimited**. However, it can fail when drawer counts are **constrained**. For example, suppose you owe **30c** change and the drawer holds **1 Quarter (25c) and 3 Dimes (10c)** (zero Nickels). Greedy grabs the 25c quarter first, gets stuck with a 5c remainder, and falsely claims exact change is impossible—even though **3 Dimes = 30c** works. For a Staff-level follow-up, replace the greedy loop with **bounded dynamic programming (DP)** or **backtracking with memoization** over `(remaining_cents, denom_index)` to guarantee finding a valid combination whenever one exists.

3. **Atomic Ordering (Validate Before Mutating):** Never decrement `ProductSlot` inventory before confirming and calculating exact change. We validate change feasibility with a **pure dry-run** in `HasMoneyState.SelectProduct`, and inside `DispensingState.Dispense` we compute exact change and verify slot availability **before** mutating either the cash drawer or inventory.
4. **Synchronization & Concurrency:** Physical vending machines and network-connected IoT telemetry require serialized command processing. In-memory thread safety is enforced via an internal lock monitor (`lock (_syncLock)` in C# / `threading.RLock` in Python) wrapping every state transition, escrow update, inventory decrement, and cash drawer mutation.

---

## 🏛️ Phase 5: Production-Ready Idiomatic Implementations

Below are complete, runnable implementations in both C# (.NET 8/9) and Python (3.11+). Pay close attention to three design habits called out in the inline comments: keeping `_insertedCoins` isolated from `CashDrawer` until dispensation succeeds, computing change *before* mutating inventory, and storing all amounts in integer cents.

> [!NOTE]
> **Production Side-Effect Tip:** For readability in a console demo, the C# states call `Console.WriteLine`. In production code, keep domain state classes pure and free of I/O side effects—instead, return structured result objects or emit domain events / call an injected `INotifier` or `ILogger` so unit tests do not depend on console output.

### C# (.NET 8 / 9) Primary Implementation

```csharp
using System;
using System.Collections.Generic;
using System.Linq;

namespace VendingMachineArchitecture;

// Using integer cent values prevents floating-point rounding bugs
// (e.g., 0.1 + 0.2 = 0.30000000000000004 in IEEE 754 binary floats).
public enum Coin
{
    Nickel = 5,
    Dime = 10,
    Quarter = 25,
    Dollar = 100
}

public record Product(string Code, string Name, int PriceCents);

public class ProductSlot
{
    public Product Product { get; }
    public int Quantity { get; private set; }

    public ProductSlot(Product product, int quantity)
    {
        Product = product ?? throw new ArgumentNullException(nameof(product));
        Quantity = Math.Max(0, quantity);
    }

    public bool IsAvailable => Quantity > 0;

    public void Decrement()
    {
        if (Quantity <= 0)
            throw new InvalidOperationException($"Product {Product.Name} is out of stock.");
        Quantity--;
    }

    public void Restock(int count) => Quantity += count;
}

// -------------------- State Pattern Interface --------------------
public interface IVendingMachineState
{
    void InsertCoin(VendingMachine machine, Coin coin);
    void SelectProduct(VendingMachine machine, string productCode);
    void Dispense(VendingMachine machine);
    IReadOnlyList<Coin> CancelAndRefund(VendingMachine machine);
}

// -------------------- Concrete States --------------------
// Note: In production, inject a logger/event sink or return result objects
// instead of calling Console.WriteLine directly inside domain state classes.
public class IdleState : IVendingMachineState
{
    public void InsertCoin(VendingMachine machine, Coin coin)
    {
        machine.AddCoinToBalance(coin);
        Console.WriteLine($"Coin inserted: {coin} ({(int)coin}c). Current balance: {machine.CurrentBalance}c");
        machine.SetState(machine.HasMoneyState);
    }

    public void SelectProduct(VendingMachine machine, string productCode) =>
        throw new InvalidOperationException("Please insert coins before selecting a product.");

    public void Dispense(VendingMachine machine) =>
        throw new InvalidOperationException("No product selected. Insert coins first.");

    public IReadOnlyList<Coin> CancelAndRefund(VendingMachine machine) =>
        Array.Empty<Coin>();
}

public class HasMoneyState : IVendingMachineState
{
    public void InsertCoin(VendingMachine machine, Coin coin)
    {
        machine.AddCoinToBalance(coin);
        Console.WriteLine($"Additional coin inserted: {coin}. Total: {machine.CurrentBalance}c");
    }

    public void SelectProduct(VendingMachine machine, string productCode)
    {
        if (!machine.Inventory.TryGetValue(productCode, out var slot) || !slot.IsAvailable)
            throw new InvalidOperationException($"Product '{productCode}' is unavailable or out of stock.");

        if (machine.CurrentBalance < slot.Product.PriceCents)
            throw new InvalidOperationException($"Insufficient balance. Required: {slot.Product.PriceCents}c, Current: {machine.CurrentBalance}c");

        // Dry-run change calculation BEFORE transitioning to DispensingState.
        // If exact change is impossible, we stay in HasMoneyState so the user
        // can either insert exact change or cancel for a full escrow refund.
        var changeOwed = machine.CurrentBalance - slot.Product.PriceCents;
        if (!machine.TryComputeChange(changeOwed, out _))
            throw new InvalidOperationException($"Cannot provide exact change of {changeOwed}c. Insert exact change or cancel.");

        machine.SelectedSlot = slot;
        machine.SetState(machine.DispensingState);
        Console.WriteLine($"Selected {slot.Product.Name}. Proceeding to dispense...");
    }

    public void Dispense(VendingMachine machine) =>
        throw new InvalidOperationException("Product must be selected before dispensing.");

    public IReadOnlyList<Coin> CancelAndRefund(VendingMachine machine)
    {
        var refund = machine.RefundInsertedCoins();
        machine.SetState(machine.IdleState);
        Console.WriteLine($"Transaction aborted. Refunded {refund.Count} coins.");
        return refund;
    }
}

public class DispensingState : IVendingMachineState
{
    public void InsertCoin(VendingMachine machine, Coin coin) =>
        throw new InvalidOperationException("Currently dispensing. Please wait.");

    public void SelectProduct(VendingMachine machine, string productCode) =>
        throw new InvalidOperationException("Currently dispensing. Cannot change selection.");

    public void Dispense(VendingMachine machine)
    {
        var slot = machine.SelectedSlot ?? throw new InvalidOperationException("No product slot selected.");

        if (!slot.IsAvailable)
            throw new InvalidOperationException($"Product {slot.Product.Name} is out of stock.");

        // 1. Validate and compute change FIRST (pure dry-run) before mutating inventory
        //    or cash drawer, preventing partial state corruption if change fails.
        var changeOwed = machine.CurrentBalance - slot.Product.PriceCents;
        if (!machine.TryComputeChange(changeOwed, out var changeCoins))
            throw new InvalidOperationException($"Cannot provide exact change of {changeOwed}c with current cash drawer.");

        // 2. Commit mutations atomically only after every precondition succeeded.
        machine.DeductChange(changeCoins);
        slot.Decrement();

        Console.WriteLine($"Dispensed: {slot.Product.Name}. Price: {slot.Product.PriceCents}c. Change returned: {changeOwed}c");

        // 3. Sweep escrowed coins into the cash drawer and reset to IdleState.
        machine.ClearCurrentTransaction();
        machine.SetState(machine.IdleState);
    }

    public IReadOnlyList<Coin> CancelAndRefund(VendingMachine machine) =>
        throw new InvalidOperationException("Product is already being dispensed. Cancellation forbidden.");
}

public class OutOfOrderState : IVendingMachineState
{
    public void InsertCoin(VendingMachine machine, Coin coin) =>
        throw new InvalidOperationException("Vending machine is out of order.");

    public void SelectProduct(VendingMachine machine, string productCode) =>
        throw new InvalidOperationException("Vending machine is out of order.");

    public void Dispense(VendingMachine machine) =>
        throw new InvalidOperationException("Vending machine is out of order.");

    public IReadOnlyList<Coin> CancelAndRefund(VendingMachine machine) =>
        machine.RefundInsertedCoins();
}

// -------------------- Context (Vending Machine) --------------------
public class VendingMachine
{
    private readonly object _syncLock = new();

    // State instances are stateless and allocated once per machine (Flyweight pattern)
    // so transitions never incur repeated heap allocations.
    public IVendingMachineState IdleState { get; }
    public IVendingMachineState HasMoneyState { get; }
    public IVendingMachineState DispensingState { get; }
    public IVendingMachineState OutOfOrderState { get; }

    public IVendingMachineState CurrentState { get; private set; }
    public int CurrentBalance => _insertedCoins.Sum(c => (int)c);

    public Dictionary<string, ProductSlot> Inventory { get; } = new(StringComparer.OrdinalIgnoreCase);
    public Dictionary<Coin, int> CashDrawer { get; } = new();
    public ProductSlot? SelectedSlot { get; set; }

    // Escrow isolation: _insertedCoins stays strictly separate from CashDrawer
    // until Dispense() succeeds, so CancelAndRefund() returns the exact deposited
    // coins without mutating drawer revenue or change counts.
    private readonly List<Coin> _insertedCoins = new();

    public VendingMachine()
    {
        IdleState = new IdleState();
        HasMoneyState = new HasMoneyState();
        DispensingState = new DispensingState();
        OutOfOrderState = new OutOfOrderState();

        CurrentState = IdleState;

        // Seed drawer with default coins
        CashDrawer[Coin.Dollar] = 10;
        CashDrawer[Coin.Quarter] = 20;
        CashDrawer[Coin.Dime] = 30;
        CashDrawer[Coin.Nickel] = 40;
    }

    public void SetState(IVendingMachineState state) => CurrentState = state;

    public void AddProduct(string code, Product product, int initialQuantity)
    {
        lock (_syncLock)
        {
            Inventory[code] = new ProductSlot(product, initialQuantity);
        }
    }

    public void InsertCoin(Coin coin)
    {
        lock (_syncLock)
        {
            CurrentState.InsertCoin(this, coin);
        }
    }

    public void SelectProduct(string productCode)
    {
        lock (_syncLock)
        {
            CurrentState.SelectProduct(this, productCode);
        }
    }

    public void Dispense()
    {
        lock (_syncLock)
        {
            CurrentState.Dispense(this);
        }
    }

    public IReadOnlyList<Coin> CancelAndRefund()
    {
        lock (_syncLock)
        {
            return CurrentState.CancelAndRefund(this);
        }
    }

    internal void AddCoinToBalance(Coin coin) => _insertedCoins.Add(coin);

    internal IReadOnlyList<Coin> RefundInsertedCoins()
    {
        var coins = new List<Coin>(_insertedCoins);
        _insertedCoins.Clear();
        SelectedSlot = null;
        return coins;
    }

    internal void ClearCurrentTransaction()
    {
        // Only commit escrowed coins to the permanent cash drawer after dispensation succeeds.
        foreach (var coin in _insertedCoins)
        {
            CashDrawer[coin] = CashDrawer.GetValueOrDefault(coin) + 1;
        }
        _insertedCoins.Clear();
        SelectedSlot = null;
    }

    // Pure dry-run: computes greedy change without mutating CashDrawer.
    // Note: Greedy is optimal for unlimited standard US coins (100/25/10/5),
    // but can fail under constrained counts (e.g., 30c from 1x25c + 3x10c).
    // Use bounded DP or backtracking for guaranteed optimality on finite drawers.
    internal bool TryComputeChange(int changeOwedCents, out Dictionary<Coin, int> changeCoins)
    {
        changeCoins = new Dictionary<Coin, int>();
        if (changeOwedCents == 0) return true;

        var remaining = changeOwedCents;
        var denominations = new[] { Coin.Dollar, Coin.Quarter, Coin.Dime, Coin.Nickel };

        foreach (var coin in denominations)
        {
            var coinVal = (int)coin;
            if (remaining >= coinVal && CashDrawer.TryGetValue(coin, out var available) && available > 0)
            {
                var needed = remaining / coinVal;
                var take = Math.Min(needed, available);
                changeCoins[coin] = take;
                remaining -= take * coinVal;
            }
        }

        if (remaining > 0)
        {
            changeCoins.Clear();
            return false;
        }

        return true;
    }

    internal void DeductChange(IReadOnlyDictionary<Coin, int> changeCoins)
    {
        foreach (var (coin, count) in changeCoins)
        {
            CashDrawer[coin] -= count;
        }
    }
}
```

---

### Python (3.11+) Secondary Implementation

```python
from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import IntEnum
import threading
from typing import Dict, List, Optional


# Using integer cents prevents floating-point rounding bugs
# (e.g., 0.1 + 0.2 == 0.30000000000000004 in IEEE 754 binary floats).
class Coin(IntEnum):
    NICKEL = 5
    DIME = 10
    QUARTER = 25
    DOLLAR = 100


@dataclass(frozen=True)
class Product:
    code: str
    name: str
    price_cents: int


@dataclass
class ProductSlot:
    product: Product
    quantity: int

    @property
    def is_available(self) -> bool:
        return self.quantity > 0

    def decrement(self) -> None:
        if self.quantity <= 0:
            raise ValueError(f"Product '{self.product.name}' is out of stock.")
        self.quantity -= 1


# -------------------- State Pattern --------------------
# Keep domain state classes pure (no print/I/O side effects) so callers and
# unit tests control logging, UI feedback, and telemetry separately.
class VendingMachineState(ABC):
    @abstractmethod
    def insert_coin(self, machine: VendingMachine, coin: Coin) -> None:
        pass

    @abstractmethod
    def select_product(self, machine: VendingMachine, product_code: str) -> None:
        pass

    @abstractmethod
    def dispense(self, machine: VendingMachine) -> Dict[Coin, int]:
        pass

    @abstractmethod
    def cancel_and_refund(self, machine: VendingMachine) -> List[Coin]:
        pass


class IdleState(VendingMachineState):
    def insert_coin(self, machine: VendingMachine, coin: Coin) -> None:
        machine.add_inserted_coin(coin)
        machine.set_state(machine.has_money_state)

    def select_product(self, machine: VendingMachine, product_code: str) -> None:
        raise ValueError("Please insert coins before selecting a product.")

    def dispense(self, machine: VendingMachine) -> Dict[Coin, int]:
        raise ValueError("No product selected. Insert coins first.")

    def cancel_and_refund(self, machine: VendingMachine) -> List[Coin]:
        return []


class HasMoneyState(VendingMachineState):
    def insert_coin(self, machine: VendingMachine, coin: Coin) -> None:
        machine.add_inserted_coin(coin)

    def select_product(self, machine: VendingMachine, product_code: str) -> None:
        slot = machine.inventory.get(product_code)
        if not slot or not slot.is_available:
            raise ValueError(f"Product '{product_code}' is unavailable or out of stock.")

        if machine.current_balance < slot.product.price_cents:
            raise ValueError(
                f"Insufficient funds. Required: {slot.product.price_cents}c, "
                f"Balance: {machine.current_balance}c"
            )

        # Dry-run change feasibility BEFORE transitioning to DispensingState
        # so the customer stays in HasMoneyState and can cancel or add exact change.
        change_owed = machine.current_balance - slot.product.price_cents
        if machine.try_compute_change(change_owed) is None:
            raise ValueError(
                f"Cannot provide exact change of {change_owed} cents. "
                "Insert exact change or cancel."
            )

        machine.selected_slot = slot
        machine.set_state(machine.dispensing_state)

    def dispense(self, machine: VendingMachine) -> Dict[Coin, int]:
        raise ValueError("Product must be selected before dispensing.")

    def cancel_and_refund(self, machine: VendingMachine) -> List[Coin]:
        refunded = machine.refund_inserted_coins()
        machine.set_state(machine.idle_state)
        return refunded


class DispensingState(VendingMachineState):
    def insert_coin(self, machine: VendingMachine, coin: Coin) -> None:
        raise ValueError("Dispensing in progress. Cannot insert coins.")

    def select_product(self, machine: VendingMachine, product_code: str) -> None:
        raise ValueError("Dispensing in progress. Selection locked.")

    def dispense(self, machine: VendingMachine) -> Dict[Coin, int]:
        slot = machine.selected_slot
        if not slot:
            raise ValueError("No slot selected.")
        if not slot.is_available:
            raise ValueError(f"Product '{slot.product.name}' is out of stock.")

        # 1. Validate and compute change FIRST (pure dry-run) before mutating
        #    inventory or cash_drawer, ensuring zero partial mutations on failure.
        change_owed = machine.current_balance - slot.product.price_cents
        change = machine.try_compute_change(change_owed)
        if change is None:
            raise ValueError(f"Cannot provide exact change of {change_owed} cents.")

        # 2. Commit mutations only after all guards succeed.
        machine.deduct_change(change)
        slot.decrement()

        # 3. Sweep escrowed coins into cash_drawer and return to IdleState.
        machine.finalize_transaction()
        machine.set_state(machine.idle_state)
        return change

    def cancel_and_refund(self, machine: VendingMachine) -> List[Coin]:
        raise ValueError("Item already dispensing. Cannot cancel.")


class OutOfOrderState(VendingMachineState):
    def insert_coin(self, machine: VendingMachine, coin: Coin) -> None:
        raise ValueError("Machine is out of order.")

    def select_product(self, machine: VendingMachine, product_code: str) -> None:
        raise ValueError("Machine is out of order.")

    def dispense(self, machine: VendingMachine) -> Dict[Coin, int]:
        raise ValueError("Machine is out of order.")

    def cancel_and_refund(self, machine: VendingMachine) -> List[Coin]:
        return machine.refund_inserted_coins()


# -------------------- Context (Vending Machine) --------------------
class VendingMachine:
    def __init__(self) -> None:
        self._lock = threading.RLock()

        # Stateless state instances are allocated once and reused across all
        # transitions to avoid unnecessary object churn.
        self.idle_state = IdleState()
        self.has_money_state = HasMoneyState()
        self.dispensing_state = DispensingState()
        self.out_of_order_state = OutOfOrderState()

        self._state: VendingMachineState = self.idle_state
        self.inventory: Dict[str, ProductSlot] = {}
        self.cash_drawer: Dict[Coin, int] = {
            Coin.DOLLAR: 10,
            Coin.QUARTER: 20,
            Coin.DIME: 30,
            Coin.NICKEL: 40,
        }
        # Escrow isolation: _inserted_coins stays separate from cash_drawer
        # until finalize_transaction() runs after a successful dispense.
        self._inserted_coins: List[Coin] = []
        self.selected_slot: Optional[ProductSlot] = None

    @property
    def current_balance(self) -> int:
        return sum(coin.value for coin in self._inserted_coins)

    def set_state(self, state: VendingMachineState) -> None:
        self._state = state

    def add_product(self, code: str, product: Product, quantity: int) -> None:
        with self._lock:
            self.inventory[code] = ProductSlot(product, quantity)

    def insert_coin(self, coin: Coin) -> None:
        with self._lock:
            self._state.insert_coin(self, coin)

    def select_product(self, product_code: str) -> None:
        with self._lock:
            self._state.select_product(self, product_code)

    def dispense(self) -> Dict[Coin, int]:
        with self._lock:
            return self._state.dispense(self)

    def cancel_and_refund(self) -> List[Coin]:
        with self._lock:
            return self._state.cancel_and_refund(self)

    def add_inserted_coin(self, coin: Coin) -> None:
        self._inserted_coins.append(coin)

    def refund_inserted_coins(self) -> List[Coin]:
        refunded = list(self._inserted_coins)
        self._inserted_coins.clear()
        self.selected_slot = None
        return refunded

    def finalize_transaction(self) -> None:
        # Commit escrowed coins only after the product slot is decremented and change is deducted.
        for coin in self._inserted_coins:
            self.cash_drawer[coin] = self.cash_drawer.get(coin, 0) + 1
        self._inserted_coins.clear()
        self.selected_slot = None

    def try_compute_change(self, change_cents: int) -> Optional[Dict[Coin, int]]:
        """Pure dry-run returning exact change breakdown without mutating cash_drawer.

        Greedy descending order is optimal for unlimited standard US coins (100/25/10/5),
        but can fail when drawer counts are constrained (e.g., 30c from 1x25c + 3x10c).
        Upgrade to bounded DP or backtracking if finite-drawer optimality is required.
        """
        if change_cents == 0:
            return {}

        change: Dict[Coin, int] = {}
        remaining = change_cents
        denominations = [Coin.DOLLAR, Coin.QUARTER, Coin.DIME, Coin.NICKEL]

        for coin in denominations:
            val = coin.value
            available = self.cash_drawer.get(coin, 0)
            if remaining >= val and available > 0:
                take = min(remaining // val, available)
                change[coin] = take
                remaining -= take * val

        if remaining > 0:
            return None

        return change

    def deduct_change(self, change: Dict[Coin, int]) -> None:
        for coin, count in change.items():
            self.cash_drawer[coin] -= count
```

---

## 🏛️ Phase 6: Extensibility Drill & Edge Cases

Interviewers often finish the session by testing whether your design bends cleanly under real-world failures or new business rules. The table below highlights the highest-signal edge cases and how the current architecture handles them.

| Edge Case | Failure Mode / Trap | Production Solution |
| :--- | :--- | :--- |
| **Insufficient Drawer Change** | User inserts \$1.00 for a 65c soda, but the drawer lacks dimes or nickels to return 35c change. | Run `TryComputeChange(35)` as a pure dry-run in `HasMoneyState.SelectProduct` and re-check before mutating inventory in `DispensingState.Dispense`. |
| **Constrained-Drawer Greedy Failure** | Owing 30c when the drawer holds 1 quarter and 3 dimes causes greedy to fail even though 3 dimes = 30c works. | Swap the greedy loop behind an `IChangeStrategy` using bounded DP or memoized backtracking for finite coin inventories. |
| **Physical Jam during Dispense** | Motor jams mid-rotation; inventory decremented but customer receives nothing. | Two-phase physical sensor verification: an optical drop sensor confirms delivery before committing escrow and finalizing. |
| **Rapid Button Spam** | Customer spams the "Refund" and "Dispense" buttons concurrently. | Reentrant lock (`_syncLock` / `threading.RLock`) serializes commands; atomic state checks prevent double refunds. |
| **Out-of-Stock Selection** | Customer enters an empty slot code. | Throw a descriptive `InvalidOperationException` / `ValueError`, retain the escrowed balance, and remain in `HasMoneyState`. |
| **Adding New Payment Methods** | Supporting Credit Card, NFC, or QR Code payments. | Introduce `IPaymentStrategy` (`CashPaymentStrategy`, `ContactlessStrategy`) injected into the transaction context. |

---

### What to Say in the Interview

- **State Pattern vs. Enum `switch`:** *"For a tiny 2-state toggle, an enum `switch` is simpler and has less boilerplate. For a vending machine with four lifecycle states and strict illegal-operation guards, the State Pattern localizes each state's rules in one class so adding `MaintenanceState` or `ExactChangeOnlyState` doesn't force edits across every method. Because the state objects are stateless, I allocate each once on the machine and reuse them."*
- **Greedy vs. Bounded DP for Change-Making:** *"With standard US denominations and unlimited coins, greedy descending selection runs in `O(D)` time and is always optimal. Once the cash drawer is finite, greedy can miss valid solutions—for instance, making 30c from one quarter and three dimes. If exact-change optimality matters under tight drawer counts, I can isolate change selection behind an `IChangeStrategy` and swap in bounded DP or memoized backtracking without touching the state machine."*
- **Escrow & Atomic Ordering:** *"I treat `_insertedCoins` like a physical escrow tray separate from `CashDrawer`, and I always validate change with a pure dry-run before deducting change, decrementing inventory, and sweeping escrow into the drawer. That guarantees a failed change check never leaves the machine out of sync."*
