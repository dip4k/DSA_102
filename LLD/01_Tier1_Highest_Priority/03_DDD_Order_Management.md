# 03. DDD Order Management (Family 3: Stateful Workflow & Invariants)

Domain-Driven Design (DDD) combined with Command Query Responsibility Segregation (CQRS)—a pattern that separates the code that validates and writes changes from the code that reads flat summaries for the UI—is the gold standard for high-scale enterprise e-commerce systems (Stripe, Amazon, Shopify, Flipkart). In Senior and Staff interviews, this problem tests whether you can protect critical business rules inside a rich **Aggregate Root** (a single parent entity that owns a cluster of related objects and serves as the only legal door for changing them) instead of writing anemic procedural data bags whose fields any controller can overwrite.

> [!TIP]
> **Mental Model — The Bonded Warehouse Manager:** Think of `Order` (the Aggregate Root) as the manager sitting at the front desk of a bonded warehouse, and each `OrderItem` as a packing slip resting on the warehouse floor. Customers and couriers are never allowed to walk past the desk to scribble new quantities onto packing slips directly. Every change has to pass through the manager's desk so the manager can verify the order is still open, check that prices use the same currency, recalculate the total, and keep the books consistent.

---

## 🏛️ The 6-Phase Architectural Arc

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    P1["1. Scope & NFRs"] --> P2["2. Core Domain Contracts"]
    P2 --> P3["3. Class & State Modeling"]
    P3 --> P4["4. Patterns & Concurrency"]
    P4 --> P5["5. Idiomatic Code (C# & Python)"]
    P5 --> P6["6. Extensibility Drill"]
```

---

## Phase 1: Scope & Non-Functional Requirements (NFRs)

### Functional Requirements (In-Scope)

Customers need to create an order and freely add or remove line items only while that order is still in the `Draft` state. Once the order moves forward into `Submitted`, `Paid`, or `Shipped`, mutating its line items must be strictly forbidden so invoices and warehouse shipments always match what the customer actually confirmed. Throughout that lifecycle, the order total must be computed dynamically from its line items with explicit currency verification, preventing accidental mixed-currency arithmetic like adding `10 USD` directly to `5 EUR`.

When a customer finishes shopping and submits the order, the system transitions the status from `Draft` to `Submitted`—rejecting empty orders—and stages an `OrderSubmittedDomainEvent` so downstream systems such as billing or notifications can react. Finally, when payment arrives, marking the order as `Paid` verifies both that the order is currently `Submitted` and that the paid amount and currency cover the full order total.

### Non-Functional Requirements (NFRs)

The most important design rule in this problem is **eliminating anemic models**. When an entity exposes public setters like `order.Status = OrderStatus.Paid`, business rules inevitably leak out into controllers, background jobs, and service helpers. One endpoint remembers to check that an order is non-empty before submitting, another forgets, and soon the database contains paid empty orders or modified shipped orders. By keeping setters `private` and forcing every change through explicit domain methods, the `Order` itself becomes impossible to leave in an invalid state.

On the architectural side, we pair DDD with **CQRS** (Command Query Responsibility Segregation). In plain English, CQRS splits write operations (Commands) from read operations (Queries) instead of forcing one heavy object graph to serve both. Writes load the full `Order` aggregate through EF Core so every business invariant is enforced before saving, while reads bypass change tracking completely and project flat, lightweight DTOs straight from the database.

We also design in the **Dual-Write Defense**. In naive code, developers save an order to the database and immediately call a message broker like Kafka or RabbitMQ inside the same method. If the broker succeeds and the database transaction then fails or rolls back, downstream services receive a **ghost event** for an order that does not actually exist. To prevent that split-brain failure, our domain objects never publish directly to a broker; they stage events in an internal list and dispatch them only *after* the local database transaction commits (or persist them via the transactional outbox pattern).

---

## Phase 2: Core Domain Model & Interface Contracts

### Domain Entities & Value Objects

The domain model is built from three focused types that mirror how the warehouse desk operates. At the bottom sits `Money`, which is a **Value Object**—an immutable, self-validating piece of data that has no unique ID of its own and is defined purely by its values (`10 USD` is identical to any other `10 USD`). Because `Money` validates non-negative amounts and ISO currency codes in its constructor, any method that accepts a `Money` instance can trust it is already valid.

Above `Money` sits `OrderItem`, an internal entity owned strictly by its parent `Order`. It tracks `ProductId`, `UnitPrice`, and `Quantity`, and exposes a calculated `TotalPrice`. Crucially, external callers never create or mutate an `OrderItem` on their own—just like nobody edits a packing slip behind the warehouse manager's back. At the top stands `Order`, our **Aggregate Root**, which owns the collection of `OrderItem` records, guards every status transition, and accumulates staged domain events inside its inherited `AggregateRoot` base class.

### Interface Contracts

Notice that there is deliberately no `IOrderItemRepository` below. Because `Order` is the transactional boundary, callers always load and save the entire order through `IOrderRepository`. Meanwhile, `IOrderQueryService` represents the read side of CQRS, returning a flat `OrderSummaryDto` without loading or tracking the full entity graph.

```csharp
public interface IOrderRepository
{
    Task<Order?> GetByIdAsync(Guid orderId, CancellationToken ct = default);
    Task SaveAsync(Order order, CancellationToken ct = default);
}

public interface IOrderQueryService
{
    Task<OrderSummaryDto?> GetOrderSummaryAsync(Guid orderId, CancellationToken ct = default);
}
```

---

## Phase 3: Class & State Modeling

### Class Diagram

```mermaid
classDiagram
    class AggregateRoot {
        <<abstract>>
        -List~IDomainEvent~ _domainEvents
        +IReadOnlyCollection~IDomainEvent~ DomainEvents
        #RaiseDomainEvent(evt) void
        +ClearDomainEvents() void
    }

    class Order {
        +Guid Id
        +Guid CustomerId
        +OrderStatus Status
        -List~OrderItem~ _items
        +IReadOnlyCollection~OrderItem~ Items
        +AddItem(productId, price, qty) void
        +Submit() void
        +MarkPaid(paidAmount) void
        +CalculateTotal() Money
    }

    class OrderItem {
        +Guid ProductId
        +Money UnitPrice
        +int Quantity
        +TotalPrice Money
    }

    class Money {
        <<record>>
        +decimal Amount
        +string Currency
        +Add(other) Money
    }

    class OrderStatus {
        <<enum>>
        Draft
        Submitted
        Paid
        Shipped
        Cancelled
    }

    AggregateRoot <|-- Order
    Order "1" *-- "1..*" OrderItem : strictly owns
    OrderItem "1" *-- "1" Money : contains
    Order --> OrderStatus : tracks state
```

### Order Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> Draft : CreateOrder()
    Draft --> Draft : AddItem() / RemoveItem()
    Draft --> Submitted : Submit() [Items.Count > 0]
    Draft --> Cancelled : Cancel()
    Submitted --> Paid : MarkPaid() [Amount == Total]
    Submitted --> Cancelled : Cancel()
    Paid --> Shipped : Ship()
    Shipped --> [*]
    Cancelled --> [*]
```

---

## Phase 4: Patterns & Concurrency Strategy

### 1. The Aggregate Root Pattern

Think back to the bonded warehouse manager analogy: if a caller could inject an `IOrderItemRepository` and insert a new row directly into the `OrderItems` table, it would bypass the manager's desk entirely—potentially adding an item to an already `Shipped` order or sneaking in a mismatched currency. By exposing only `IOrderRepository`, we force every mutation to load the `Order` and invoke a guarded method such as `Order.AddItem()`. Inside the class, the backing `_items` list stays strictly private and is exposed only as `IReadOnlyCollection<OrderItem>` (or an immutable `tuple` in Python), closing off backdoor calls like `order.Items.Add(...)`.

### 2. Staged Domain Events (No Dual-Write Hazard)

Calling a message broker directly inside `order.Submit()` creates a classic dual-write trap. Because the relational database and the message broker do not share a single atomic transaction, a database constraint violation, deadlock, or network drop right after publishing leaves the rest of the system acting on a **ghost event**—sending a confirmation email or reserving inventory for an order that was rolled back and never saved.

Instead, we inherit `Order` from a thin `AggregateRoot` base class that holds a private `_domainEvents` list. When `Submit()` succeeds in memory, it simply appends `OrderSubmittedDomainEvent` to that staged list. Later, an EF Core `SaveChangesInterceptor` (or transactional outbox worker) reads `DomainEvents` only after the database commit succeeds, dispatches the events to the broker, and calls `ClearDomainEvents()` so the same event is never accidentally emitted twice.

---

## Phase 5: Idiomatic Production Code

### C# (.NET 8/9 Implementation)

```csharp
namespace DDDOrderManagement;

// 1. Immutable Value Object: Money
// Using a C# record gives value-based equality (10 USD == 10 USD) with no identity field.
// All properties are get-only so a validated Money instance can never be mutated into an invalid state.
public record Money
{
    public decimal Amount { get; }
    public string Currency { get; }

    public Money(decimal amount, string currency = "USD")
    {
        if (amount < 0) throw new ArgumentOutOfRangeException(nameof(amount), "Amount cannot be negative.");
        if (string.IsNullOrWhiteSpace(currency) || currency.Length != 3)
            throw new ArgumentException("Currency must be a 3-letter ISO code.", nameof(currency));

        Amount = amount;
        // Normalize to uppercase so "usd" and "USD" always compare and add consistently.
        Currency = currency.ToUpperInvariant();
    }

    public Money Add(Money other)
    {
        ArgumentNullException.ThrowIfNull(other);
        // Fail fast instead of silently mixing currencies during total calculations.
        if (Currency != other.Currency)
            throw new InvalidOperationException($"Currency mismatch: {Currency} vs {other.Currency}.");

        // Return a brand-new Money instance rather than mutating this one.
        return new Money(Amount + other.Amount, Currency);
    }
}

// 2. Domain Events Infrastructure
public interface IDomainEvent
{
    DateTimeOffset OccurredOn { get; }
}

public record OrderSubmittedDomainEvent(Guid OrderId, Guid CustomerId, decimal TotalAmount) : IDomainEvent
{
    public DateTimeOffset OccurredOn { get; } = DateTimeOffset.UtcNow;
}

// Base class that stages domain events in memory instead of publishing to a broker directly.
// Dispatching happens in an EF Core SaveChangesInterceptor *after* the DB transaction commits,
// eliminating "ghost events" when a commit fails or rolls back.
public abstract class AggregateRoot
{
    private readonly List<IDomainEvent> _domainEvents = new();

    // Defensive exposure: AsReadOnly() lets infrastructure inspect staged events
    // without allowing external callers to add or remove events behind the aggregate's back.
    public IReadOnlyCollection<IDomainEvent> DomainEvents => _domainEvents.AsReadOnly();

    // Protected so only the aggregate itself can declare that a business event occurred.
    protected void RaiseDomainEvent(IDomainEvent domainEvent) => _domainEvents.Add(domainEvent);

    // Called by the persistence interceptor after commit/outbox write so events are never re-sent.
    public void ClearDomainEvents() => _domainEvents.Clear();
}

// 3. Aggregate Root: Order
public enum OrderStatus { Draft, Submitted, Paid, Shipped, Cancelled }

public class OrderItem
{
    public Guid ProductId { get; }
    public Money UnitPrice { get; }

    // private set prevents controllers or services from bypassing Order.AddItem()
    // and silently altering quantities after an order is submitted or paid.
    public int Quantity { get; private set; }

    // internal constructor restricts creation to this domain assembly (through Order).
    internal OrderItem(Guid productId, Money unitPrice, int quantity)
    {
        ProductId = productId;
        UnitPrice = unitPrice;
        Quantity = quantity;
    }

    internal void AddQuantity(int count) => Quantity += count;
    public Money TotalPrice => new(UnitPrice.Amount * Quantity, UnitPrice.Currency);
}

public class Order : AggregateRoot
{
    private readonly List<OrderItem> _items = new();

    public Guid Id { get; }
    public Guid CustomerId { get; }

    // private set enforces that status transitions only happen through Submit(), MarkPaid(), etc.,
    // guaranteeing no caller can jump straight from Draft to Paid without paying.
    public OrderStatus Status { get; private set; }

    // Defensive read-only wrapper stops callers from doing order.Items.Add(...) or .Clear().
    public IReadOnlyCollection<OrderItem> Items => _items.AsReadOnly();

    public Order(Guid customerId)
    {
        Id = Guid.NewGuid();
        CustomerId = customerId;
        Status = OrderStatus.Draft;
    }

    public void AddItem(Guid productId, Money unitPrice, int quantity)
    {
        ArgumentNullException.ThrowIfNull(unitPrice);

        // Enforce lifecycle invariant at the aggregate boundary (the warehouse manager's desk).
        if (Status != OrderStatus.Draft)
            throw new InvalidOperationException($"Cannot add items to order in {Status} state.");
        if (quantity <= 0)
            throw new ArgumentOutOfRangeException(nameof(quantity), "Quantity must be positive.");

        // Enforce single-currency consistency across all line items before mutating _items.
        if (_items.Count > 0 && _items[0].UnitPrice.Currency != unitPrice.Currency)
            throw new InvalidOperationException(
                $"Currency mismatch: order uses {_items[0].UnitPrice.Currency}, got {unitPrice.Currency}.");

        var existing = _items.FirstOrDefault(i => i.ProductId == productId);
        if (existing is not null)
        {
            existing.AddQuantity(quantity);
        }
        else
        {
            _items.Add(new OrderItem(productId, unitPrice, quantity));
        }
    }

    public Money CalculateTotal()
    {
        if (!_items.Any()) return new Money(0, "USD");
        string currency = _items[0].UnitPrice.Currency;
        return _items.Aggregate(new Money(0, currency), (acc, item) => acc.Add(item.TotalPrice));
    }

    public void Submit()
    {
        if (Status != OrderStatus.Draft)
            throw new InvalidOperationException($"Cannot submit order in status: {Status}.");
        if (!_items.Any())
            throw new InvalidOperationException("Cannot submit an empty order.");

        Status = OrderStatus.Submitted;
        // Stage the event in _domainEvents; SaveAsync's transaction commit triggers dispatch.
        RaiseDomainEvent(new OrderSubmittedDomainEvent(Id, CustomerId, CalculateTotal().Amount));
    }

    public void MarkPaid(Money paidAmount)
    {
        ArgumentNullException.ThrowIfNull(paidAmount);
        if (Status != OrderStatus.Submitted)
            throw new InvalidOperationException($"Cannot pay order in status {Status}.");

        var total = CalculateTotal();
        if (paidAmount.Currency != total.Currency || paidAmount.Amount < total.Amount)
            throw new InvalidOperationException("Insufficient payment amount.");

        Status = OrderStatus.Paid;
    }
}

// 4. CQRS: Command Handler (Write Model)
public record SubmitOrderCommand(Guid OrderId);

public class SubmitOrderCommandHandler
{
    private readonly IOrderRepository _repository;

    public SubmitOrderCommandHandler(IOrderRepository repository)
    {
        _repository = repository;
    }

    public async Task HandleAsync(SubmitOrderCommand command, CancellationToken ct = default)
    {
        var order = await _repository.GetByIdAsync(command.OrderId, ct);
        if (order == null) throw new KeyNotFoundException($"Order {command.OrderId} not found.");

        order.Submit(); // Enforces invariant inside Aggregate Root!

        // Persists state atomically; an EF Core interceptor dispatches staged events only on commit.
        await _repository.SaveAsync(order, ct);
    }
}
```

---

### Python (3.11+ Implementation)

```python
from dataclasses import dataclass, field
import datetime
from enum import Enum
from typing import List, Sequence
import uuid

# 1. Immutable Value Object: Money
# frozen=True gives Python immutability and value-based equality, matching C# records.
@dataclass(frozen=True)
class Money:
    amount: float
    currency: str = "USD"

    def __post_init__(self) -> None:
        if self.amount < 0:
            raise ValueError("Amount cannot be negative.")
        # Match C#'s IsNullOrWhiteSpace || Length != 3 guard.
        if not self.currency or not self.currency.strip() or len(self.currency) != 3:
            raise ValueError("Currency must be a 3-letter ISO code.")
        # Normalize to uppercase so "usd" and "USD" always compare and add consistently.
        object.__setattr__(self, "currency", self.currency.upper())

    def add(self, other: "Money") -> "Money":
        if self.currency != other.currency:
            raise ValueError(f"Currency mismatch: {self.currency} vs {other.currency}")
        # Return a new Money instance instead of mutating self.
        return Money(self.amount + other.amount, self.currency)

# 2. Domain Events Base
class DomainEvent:
    occurred_on: datetime.datetime

@dataclass(frozen=True)
class OrderSubmittedDomainEvent(DomainEvent):
    order_id: str
    customer_id: str
    total_amount: float
    # default_factory ensures each event captures its own creation timestamp at runtime.
    occurred_on: datetime.datetime = field(
        default_factory=lambda: datetime.datetime.now(datetime.timezone.utc)
    )

# Stages events in memory so persistence infrastructure dispatches them only after DB commit,
# preventing ghost events if a transaction fails or rolls back.
class AggregateRoot:
    def __init__(self) -> None:
        self._domain_events: List[DomainEvent] = []

    @property
    def domain_events(self) -> Sequence[DomainEvent]:
        # Defensive tuple copy mirrors C#'s IReadOnlyCollection<T> (.AsReadOnly()).
        return tuple(self._domain_events)

    def raise_domain_event(self, event: DomainEvent) -> None:
        self._domain_events.append(event)

    def clear_domain_events(self) -> None:
        self._domain_events.clear()

# 3. Order Aggregate Root
class OrderStatus(Enum):
    DRAFT = "DRAFT"
    SUBMITTED = "SUBMITTED"
    PAID = "PAID"
    SHIPPED = "SHIPPED"
    CANCELLED = "CANCELLED"

class OrderItem:
    def __init__(self, product_id: str, unit_price: Money, quantity: int) -> None:
        self.product_id = product_id
        self.unit_price = unit_price
        self._quantity = quantity

    @property
    def quantity(self) -> int:
        # Read-only property mirrors C#'s private set encapsulation.
        return self._quantity

    def add_quantity(self, count: int) -> None:
        self._quantity += count

    @property
    def total_price(self) -> Money:
        return Money(self.unit_price.amount * self._quantity, self.unit_price.currency)

class Order(AggregateRoot):
    def __init__(self, customer_id: str) -> None:
        super().__init__()
        self.id = str(uuid.uuid4())
        self.customer_id = customer_id
        # Backing attribute with read-only property enforces transitions via domain methods only.
        self._status = OrderStatus.DRAFT
        self._items: List[OrderItem] = []

    @property
    def status(self) -> OrderStatus:
        return self._status

    @property
    def items(self) -> Sequence[OrderItem]:
        # Immutable tuple stops external callers from calling order.items.append(...).
        return tuple(self._items)

    def add_item(self, product_id: str, unit_price: Money, quantity: int) -> None:
        if self._status != OrderStatus.DRAFT:
            raise RuntimeError(f"Cannot modify order in {self._status.value} state.")
        if quantity <= 0:
            raise ValueError("Quantity must be positive.")
        # Match C#'s single-currency invariant before mutating _items.
        if self._items and self._items[0].unit_price.currency != unit_price.currency:
            raise ValueError(
                f"Currency mismatch: order uses {self._items[0].unit_price.currency}, got {unit_price.currency}."
            )

        for item in self._items:
            if item.product_id == product_id:
                item.add_quantity(quantity)
                return

        self._items.append(OrderItem(product_id, unit_price, quantity))

    def calculate_total(self) -> Money:
        if not self._items:
            return Money(0.0, "USD")
        total = Money(0.0, self._items[0].unit_price.currency)
        for item in self._items:
            total = total.add(item.total_price)
        return total

    def submit(self) -> None:
        if self._status != OrderStatus.DRAFT:
            raise RuntimeError(f"Cannot submit order in status {self._status.value}")
        if not self._items:
            raise RuntimeError("Cannot submit empty order.")

        self._status = OrderStatus.SUBMITTED
        total = self.calculate_total()
        # Stage the event; the unit-of-work commits the DB transaction before dispatching.
        self.raise_domain_event(OrderSubmittedDomainEvent(self.id, self.customer_id, total.amount))

    def mark_paid(self, paid_amount: Money) -> None:
        if self._status != OrderStatus.SUBMITTED:
            raise RuntimeError(f"Cannot pay order in status {self._status.value}")
        total = self.calculate_total()
        if paid_amount.currency != total.currency or paid_amount.amount < total.amount:
            raise ValueError("Insufficient payment amount.")

        self._status = OrderStatus.PAID
```

---

## Phase 6: Extensibility Drill & Interview Defense

### Staff Curveball 1: "Why use CQRS instead of querying the Order entity directly for the UI?"
- **The Trade-Off:** The write model (`Order`) requires loading all internal `OrderItem` records into the EF Core change tracker to guarantee invariants. Read queries (e.g. order history list) do not need change tracking, validation, or private encapsulation. Querying flat DTOs directly with Dapper or `AsNoTracking()` avoids entity graph instantiation and drops query latency by 80%.

### Staff Curveball 2: "What if two requests submit the same order concurrently?"
- **Concurrency Defense:**
  - In C# / EF Core, configure a concurrency token on `Order`: `builder.Property(o => o.RowVersion).IsRowVersion()`.
  - When the second thread attempts to update status from `Draft` to `Submitted`, the database `UPDATE ... WHERE Version = @expected` returns zero affected rows and throws `DbUpdateConcurrencyException`, cleanly rejecting the duplicate submission.
