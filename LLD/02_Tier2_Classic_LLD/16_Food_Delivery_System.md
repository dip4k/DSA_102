# 16. Food Delivery System (Swiggy / Zomato / DoorDash Lite)

> **Problem Scope:** Design an in-memory food delivery platform coordinating restaurant menus, user carts, coupon validation strategies, delivery partner dispatch, and real-time order lifecycle state transitions (`Placed -> AcceptedByRestaurant -> FoodPrepared -> OutForDelivery -> Delivered`).

---

## 🎯 Intuitive Hook & Analogy: The Kitchen Ticket Rail

Before diving into classes and locks, picture how a busy diner's kitchen ticket rail works in real life:

- **One linear rail (`FoodOrder` state machine):** Every order is a paper ticket clipped to a stainless-steel rail. It slides forward step by step from `Placed` to `AcceptedByRestaurant`, `FoodPrepared`, `OutForDelivery`, and finally `Delivered`—never jumping straight from the front counter to the customer's doorstep.
- **One clip per driver (`DeliveryPartner` lock):** A delivery driver can clip onto only one ready ticket at a time. When two hot tickets finish cooking at the exact same second, two waiters should not accidentally promise the same driver to both orders.
- **A service bell on each slide (`IOrderObserver`):** Every time a ticket slides to the next slot, the chef taps the service bell so the customer's app, the kitchen display, and the driver's phone all hear about the change without the ticket itself knowing how push notifications work.
- **Swappable coupon slips (`ICouponStrategy`):** Discount rules act like interchangeable voucher slips stapled to the bill at checkout, letting marketing invent new promotions without rewriting the register.

Keep that mental image handy—every interface, lock, and pattern in the design below maps directly to one piece of that rail.

---

## 🏛️ Phase 1: Requirements & Non-Functional Requirements (NFRs)

A good food delivery design starts by separating what users *can do* from the subtle concurrency and money bugs that break platforms in production. The functional rules below define the happy path, while the non-functional requirements protect you from double-charges, double-dispatched drivers, and stale prices.

### Functional Requirements
1. **Restaurant & Menu Catalog:** Each restaurant tracks its operating hours, location, and a menu of items with real-time stock availability so customers cannot order sold-out dishes.
2. **User Cart Rules (Single-Restaurant Invariant):** A user's cart can hold items from only one restaurant at a time. If a customer tries to add a dish from a second restaurant, the system rejects the addition and prompts them to clear or replace the cart so a single driver can pick up the entire order on one route.
3. **Coupon & Discount Engine (Strategy Pattern):** The checkout flow supports interchangeable promotion rules—such as flat discounts, percentage discounts with a maximum cap, and minimum order amount checks—without hard-coding promotion branches into the order class.
4. **Order Fulfillment Lifecycle:** Orders move through strict, one-way transitions:
   `Placed -> AcceptedByRestaurant -> FoodPrepared -> OutForDelivery -> Delivered` (or `Cancelled` before food is picked up).
5. **Real-Time Notifications (Observer Pattern):** Whenever an order changes state, decoupled observers notify the customer, the restaurant kitchen screen, and the assigned delivery driver.
6. **Delivery Dispatch:** Once the kitchen marks an order as `FoodPrepared`, the dispatch service assigns an available nearby delivery partner.

### Non-Functional Requirements
1. **Thread Safety & Idempotent Checkout:** The platform must never assign the same delivery partner to two orders at the same time. It also requires **idempotent checkout**—meaning that if a user double-clicks "Place Order" or retries after a flaky mobile network blip, the system charges their card and creates the order only once.
2. **Cart Protection Against Double-Taps:** A user rapidly tapping "Add Item" on a slow connection can trigger concurrent mutations on the same `Cart`. In production, requests are serialized per user cart (using a per-cart lock or optimistic version check) so item quantities never drift or bypass the single-restaurant check.
3. **Cart Price Drift Protection:** Because menu prices and stock can change while a user browses, checkout re-validates every item's price and availability against the live catalog before charging.
4. **Monetary Precision:** Financial math strictly uses 128-bit `decimal` in C# and `Decimal` in Python so floating-point rounding bugs never sneak into totals or discounts.

---

## 🏛️ Phase 2: Core Domain Contracts

Before writing concrete classes, we define thin interfaces so each concern can evolve independently. Separating `ICouponStrategy`, `IOrderObserver`, and `IDeliveryDispatchService` keeps the `FoodOrder` aggregate focused purely on order invariants and state transitions.

> [!NOTE]
> `IDeliveryDispatchService` is declared below to show the clean boundary between order state management and geo-matching logic, but its concrete implementation (radius lookup, ETA ranking, and retry loops) is intentionally omitted from Phase 5 so the code walkthrough stays focused on cart rules, coupon strategies, observer fan-out, and locking invariants.

```csharp
public enum OrderState { Placed, AcceptedByRestaurant, FoodPrepared, OutForDelivery, Delivered, Cancelled }

public record MenuItem(string Id, string Name, decimal Price, bool IsAvailable);

public interface ICouponStrategy
{
    string Code { get; }
    bool IsApplicable(Cart cart);
    decimal CalculateDiscount(Cart cart);
}

public interface IOrderObserver
{
    Task OnOrderStatusChangedAsync(FoodOrder order, OrderState previousState, OrderState newState);
}

public interface IDeliveryDispatchService
{
    Task<DeliveryPartner?> AssignNearestPartnerAsync(FoodOrder order);
}
```

---

## 🏛️ Phase 3: Class & State Modeling

With the contracts in place, the two diagrams below visualize *how* an order moves through time and *how* the core objects own or reference one another. Notice how `Cart` and `FoodOrder` share `CartItem` composition, while `DeliveryPartner` is only aggregated (`o--`) onto `FoodOrder` once the order is ready for pickup.

### Order Lifecycle State Machine
```mermaid
stateDiagram-v2
    [*] --> Placed: Customer checks out cart
    Placed --> AcceptedByRestaurant: Restaurant accepts
    Placed --> Cancelled: Restaurant rejects / Timeout
    AcceptedByRestaurant --> FoodPrepared: Kitchen finishes cooking
    FoodPrepared --> OutForDelivery: Driver picks up order
    OutForDelivery --> Delivered: Driver marks delivered
    Delivered --> [*]
    Cancelled --> [*]
```

### Domain Class Diagram
```mermaid
classDiagram
    direction TB

    class Restaurant {
        +string Id
        +string Name
        +Dictionary~string, MenuItem~ Menu
        +bool IsOpen
    }

    class CartItem {
        +MenuItem Item
        +int Quantity
        +UpdateQuantity(int delta)
    }

    class Cart {
        +string UserId
        +string RestaurantId
        +List~CartItem~ Items
        +decimal Subtotal
        +AddItem(string restaurantId, MenuItem item, int qty)
        +Clear()
    }

    class FoodOrder {
        +Guid Id
        +string UserId
        +string RestaurantId
        +List~CartItem~ Items
        +decimal Subtotal
        +decimal Discount
        +decimal FinalTotal
        +OrderState State
        +DeliveryPartner AssignedPartner
        +TransitionState(OrderState next)
    }

    class DeliveryPartner {
        +string Id
        +string Name
        +bool IsAvailable
    }

    class ICouponStrategy {
        <<interface>>
        +Code string
        +IsApplicable(Cart cart) bool
        +CalculateDiscount(Cart cart) decimal
    }

    Cart *-- CartItem
    FoodOrder *-- CartItem
    FoodOrder o-- DeliveryPartner
    FoodOrder o-- OrderState
    Restaurant *-- MenuItem
```

---

## 🏛️ Phase 4: Patterns & Concurrency Architecture

Each pattern in this system solves one specific failure mode, and together they keep the order lifecycle both extensible and race-free:

1. **Strategy Pattern (`ICouponStrategy`):** Marketing teams constantly launch new promotions. By encapsulating each discount algorithm (`FlatDiscountCoupon`, `PercentageDiscountCoupon`, or a future `FreeDeliveryCoupon`) behind `ICouponStrategy`, you can swap or add coupon rules without cluttering `FoodOrder` with growing `if/else` chains.
2. **Observer Pattern (`IOrderObserver`):** Once a coupon is applied and the order is placed, every state change must reach multiple downstream listeners—customer push notifications, restaurant kitchen monitors, and driver apps. Using `IOrderObserver` lets those listeners subscribe and evolve without coupling them to `FoodOrder`'s internal state logic.
3. **Tuple/Set State Guards:** Inside `FoodOrder`, allowed transitions are modeled as a single explicit table (C# tuple pattern matching in `switch`, and a `VALID_TRANSITIONS` tuple set in Python). This makes illegal jumps (such as `Placed -> Delivered`) impossible to miss during code review or accidentally introduce during refactoring.
4. **Lock Striping & AB-BA Deadlock Invariant:** When dozens of orders finish cooking simultaneously, locking the entire platform would destroy throughput. Instead, we stripe locks per `DeliveryPartner` instance (`partner.PartnerLock`) and per `FoodOrder` instance (`order._stateLock`). To prevent **AB-BA deadlocks** when two threads interact with both locks at once, every code path must obey one strict global lock order: **always acquire `partner.PartnerLock` (or `partner.lock`) *before* `order._stateLock` (or `order._lock`)**, and never acquire them in the reverse order.
5. **Observer Snapshot & Outside-Lock Notification:** Both observer registration and snapshotting happen inside `_stateLock`, but the actual `OnOrderStatusChangedAsync` callbacks run *after* releasing the lock. That way, a slow or re-entrant listener cannot stall other threads or deadlock if it reads or updates the order during notification.
6. **Cart Concurrency Note:** In the minimal in-memory snippet below, `Cart` is intentionally lock-free to stay readable. In a live multi-threaded API, guard `AddItem` and `Clear` with a per-cart lock (or serialize requests by `UserId`) so double-tap "Add Item" requests cannot corrupt quantities or bypass the single-restaurant invariant.

---

## 🏛️ Phase 5: Production-Ready Idiomatic Implementations

The implementations below mirror the exact same invariants across both C# and Python. Note that `IDeliveryDispatchService` from Phase 2 is left out of these excerpts so you can focus directly on the domain rules, strategy pricing, thread-safe observer fan-out, and partner assignment locking.

### C# (.NET 8 / 9) Primary Implementation

```csharp
using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Linq;
using System.Threading.Tasks;

namespace FoodDeliveryEngine;

public enum OrderState { Placed, AcceptedByRestaurant, FoodPrepared, OutForDelivery, Delivered, Cancelled }

public record MenuItem(string Id, string Name, decimal Price, bool IsAvailable);

public class CartItem
{
    public MenuItem Item { get; }
    public int Quantity { get; private set; }

    public CartItem(MenuItem item, int quantity)
    {
        Item = item ?? throw new ArgumentNullException(nameof(item));
        if (quantity <= 0) throw new ArgumentOutOfRangeException(nameof(quantity), "Quantity must be positive.");
        Quantity = quantity;
    }

    public void UpdateQuantity(int delta)
    {
        if (Quantity + delta <= 0)
            throw new InvalidOperationException("Quantity must remain greater than zero.");
        Quantity += delta;
    }
}

public class Cart
{
    public string UserId { get; }
    public string? RestaurantId { get; private set; }
    private readonly List<CartItem> _items = new();

    public IReadOnlyList<CartItem> Items => _items.AsReadOnly();
    public decimal Subtotal => _items.Sum(i => i.Item.Price * i.Quantity);

    public Cart(string userId)
    {
        UserId = userId ?? throw new ArgumentNullException(nameof(userId));
    }

    public void AddItem(string restaurantId, MenuItem item, int quantity)
    {
        if (!item.IsAvailable)
            throw new InvalidOperationException($"Item '{item.Name}' is out of stock.");

        // Enforce the single-restaurant invariant: one delivery driver picks up from one kitchen
        // on a single route, and mixing kitchens breaks pricing, ETA, and fulfillment guarantees.
        if (RestaurantId != null && RestaurantId != restaurantId)
            throw new InvalidOperationException("Cart contains items from another restaurant. Clear cart first.");

        RestaurantId = restaurantId;

        // Note: In a production API, serialize concurrent calls per UserId or wrap AddItem/Clear
        // in a per-cart lock so double-tap "Add Item" requests cannot race on quantities.

        var existing = _items.FirstOrDefault(i => i.Item.Id == item.Id);
        if (existing != null)
        {
            existing.UpdateQuantity(quantity);
        }
        else
        {
            _items.Add(new CartItem(item, quantity));
        }
    }

    public void Clear()
    {
        _items.Clear();
        RestaurantId = null;
    }
}

// -------------------- Strategy Pattern (Coupons) --------------------
public interface ICouponStrategy
{
    string Code { get; }
    bool IsApplicable(Cart cart);
    decimal CalculateDiscount(Cart cart);
}

public class FlatDiscountCoupon : ICouponStrategy
{
    public string Code { get; }
    private readonly decimal _discountAmount;
    private readonly decimal _minOrderAmount;

    public FlatDiscountCoupon(string code, decimal discountAmount, decimal minOrderAmount)
    {
        Code = code;
        _discountAmount = discountAmount;
        _minOrderAmount = minOrderAmount;
    }

    public bool IsApplicable(Cart cart) => cart.Subtotal >= _minOrderAmount;

    public decimal CalculateDiscount(Cart cart) =>
        IsApplicable(cart) ? Math.Min(_discountAmount, cart.Subtotal) : 0m;
}

public class PercentageDiscountCoupon : ICouponStrategy
{
    public string Code { get; }
    private readonly decimal _percent;
    private readonly decimal _maxCap;

    public PercentageDiscountCoupon(string code, decimal percent, decimal maxCap)
    {
        Code = code;
        _percent = percent;
        _maxCap = maxCap;
    }

    public bool IsApplicable(Cart cart) => cart.Subtotal > 0m;

    public decimal CalculateDiscount(Cart cart)
    {
        var discount = cart.Subtotal * (_percent / 100m);
        return Math.Round(Math.Min(discount, _maxCap), 2, MidpointRounding.AwayFromZero);
    }
}

// -------------------- Domain Aggregate: FoodOrder --------------------
public class DeliveryPartner
{
    public string Id { get; }
    public string Name { get; }
    public bool IsAvailable { get; set; } = true;
    public object PartnerLock { get; } = new();

    public DeliveryPartner(string id, string name)
    {
        Id = id ?? throw new ArgumentNullException(nameof(id));
        Name = name;
    }
}

public interface IOrderObserver
{
    Task OnOrderStatusChangedAsync(FoodOrder order, OrderState previousState, OrderState newState);
}

public class FoodOrder
{
    public Guid Id { get; } = Guid.NewGuid();
    public string UserId { get; }
    public string RestaurantId { get; }
    public IReadOnlyList<CartItem> Items { get; }
    public decimal Subtotal { get; }
    public decimal Discount { get; }
    public decimal FinalTotal => Math.Max(0m, Subtotal - Discount);
    public OrderState State { get; private set; } = OrderState.Placed;
    public DeliveryPartner? AssignedPartner { get; private set; }

    private readonly List<IOrderObserver> _observers = new();
    private readonly object _stateLock = new();

    public FoodOrder(string userId, string restaurantId, List<CartItem> items, decimal discount = 0m)
    {
        UserId = userId ?? throw new ArgumentNullException(nameof(userId));
        RestaurantId = restaurantId ?? throw new ArgumentNullException(nameof(restaurantId));
        Items = items ?? throw new ArgumentNullException(nameof(items));
        Subtotal = items.Sum(i => i.Item.Price * i.Quantity);
        Discount = discount;
    }

    public void RegisterObserver(IOrderObserver observer)
    {
        ArgumentNullException.ThrowIfNull(observer);
        // Synchronize writes to _observers with the same lock used to snapshot it during notification.
        lock (_stateLock)
        {
            _observers.Add(observer);
        }
    }

    public async Task TransitionStateAsync(OrderState nextState)
    {
        OrderState prev;
        List<IOrderObserver> observersSnapshot;

        lock (_stateLock)
        {
            // Tuple pattern matching keeps every allowed (current, next) transition in one
            // readable, auditable table instead of scattered if/else branches.
            var isValid = (State, nextState) switch
            {
                (OrderState.Placed, OrderState.AcceptedByRestaurant) => true,
                (OrderState.Placed, OrderState.Cancelled) => true,
                (OrderState.AcceptedByRestaurant, OrderState.FoodPrepared) => true,
                (OrderState.AcceptedByRestaurant, OrderState.Cancelled) => true,
                (OrderState.FoodPrepared, OrderState.OutForDelivery) => true,
                (OrderState.OutForDelivery, OrderState.Delivered) => true,
                _ => false
            };

            if (!isValid)
                throw new InvalidOperationException($"Invalid state transition from {State} to {nextState}.");

            prev = State;
            State = nextState;

            // Snapshot _observers while holding _stateLock so concurrent RegisterObserver calls
            // cannot throw InvalidOperationException ("Collection was modified") during iteration.
            observersSnapshot = _observers.ToList();
        }

        // Release _stateLock before awaiting observers:
        // 1. C# forbids `await` inside a `lock` block (compiler error CS1996) to prevent deadlocks.
        // 2. Running callbacks outside the critical section prevents slow or re-entrant observers
        //    from blocking other state transitions or deadlocking if they call back into FoodOrder.
        foreach (var observer in observersSnapshot)
        {
            await observer.OnOrderStatusChangedAsync(this, prev, nextState);
        }
    }

    public bool TryAssignPartner(DeliveryPartner partner)
    {
        // Deadlock-prevention invariant: ALWAYS acquire partner.PartnerLock BEFORE order._stateLock
        // everywhere in the codebase. Reversing this order on another thread causes an AB-BA deadlock.
        lock (partner.PartnerLock)
        {
            if (!partner.IsAvailable) return false;

            lock (_stateLock)
            {
                if (State != OrderState.FoodPrepared)
                    return false;

                partner.IsAvailable = false;
                AssignedPartner = partner;
                return true;
            }
        }
    }
}
```

---

### Python (3.11+) Secondary Implementation

```python
from __future__ import annotations
from abc import ABC, abstractmethod
import asyncio
from dataclasses import dataclass, field
from decimal import Decimal, ROUND_HALF_UP
from enum import Enum
import threading
from typing import Dict, List, Optional
import uuid

class OrderState(Enum):
    PLACED = "PLACED"
    ACCEPTED_BY_RESTAURANT = "ACCEPTED_BY_RESTAURANT"
    FOOD_PREPARED = "FOOD_PREPARED"
    OUT_FOR_DELIVERY = "OUT_FOR_DELIVERY"
    DELIVERED = "DELIVERED"
    CANCELLED = "CANCELLED"

@dataclass(frozen=True)
class MenuItem:
    id: str
    name: str
    price: Decimal
    is_available: bool

@dataclass
class CartItem:
    item: MenuItem
    quantity: int

    def __post_init__(self):
        if self.quantity <= 0:
            raise ValueError("Quantity must be positive.")

    def update_quantity(self, delta: int) -> None:
        if self.quantity + delta <= 0:
            raise ValueError("Quantity cannot drop to zero or negative.")
        self.quantity += delta

class Cart:
    def __init__(self, user_id: str):
        self.user_id = user_id
        self.restaurant_id: Optional[str] = None
        self._items: List[CartItem] = []

    @property
    def items(self) -> List[CartItem]:
        return list(self._items)

    @property
    def subtotal(self) -> Decimal:
        return sum((item.item.price * item.quantity for item in self._items), Decimal("0.00"))

    def add_item(self, restaurant_id: str, item: MenuItem, quantity: int) -> None:
        if not item.is_available:
            raise ValueError(f"Item '{item.name}' is currently unavailable.")

        # Enforce the single-restaurant invariant: one delivery driver picks up from one kitchen
        # on a single route, and mixing kitchens breaks pricing, ETA, and fulfillment guarantees.
        if self.restaurant_id and self.restaurant_id != restaurant_id:
            raise ValueError("Cart has items from another restaurant. Please clear cart first.")

        # Note: In a production API, serialize concurrent calls per user_id or wrap add_item/clear
        # in a per-cart lock so double-tap "Add Item" requests cannot race on quantities.
        self.restaurant_id = restaurant_id
        existing = next((ci for ci in self._items if ci.item.id == item.id), None)
        if existing:
            existing.update_quantity(quantity)
        else:
            self._items.append(CartItem(item=item, quantity=quantity))

    def clear(self) -> None:
        self._items.clear()
        self.restaurant_id = None

# -------------------- Strategy Pattern (Coupons) --------------------
class CouponStrategy(ABC):
    @property
    @abstractmethod
    def code(self) -> str:
        pass

    @abstractmethod
    def is_applicable(self, cart: Cart) -> bool:
        pass

    @abstractmethod
    def calculate_discount(self, cart: Cart) -> Decimal:
        pass

class FlatDiscountCoupon(CouponStrategy):
    def __init__(self, code: str, discount_amount: Decimal, min_order_amount: Decimal):
        self._code = code
        self._discount = discount_amount
        self._min_order = min_order_amount

    @property
    def code(self) -> str:
        return self._code

    def is_applicable(self, cart: Cart) -> bool:
        return cart.subtotal >= self._min_order

    def calculate_discount(self, cart: Cart) -> Decimal:
        return min(self._discount, cart.subtotal) if self.is_applicable(cart) else Decimal("0.00")

class PercentageDiscountCoupon(CouponStrategy):
    def __init__(self, code: str, percentage: Decimal, max_cap: Decimal):
        self._code = code
        self._percent = percentage
        self._max_cap = max_cap

    @property
    def code(self) -> str:
        return self._code

    def is_applicable(self, cart: Cart) -> bool:
        return cart.subtotal > Decimal("0.00")

    def calculate_discount(self, cart: Cart) -> Decimal:
        raw = (cart.subtotal * (self._percent / Decimal("100"))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        return min(raw, self._max_cap)

# -------------------- Order Aggregate & Observer --------------------
class DeliveryPartner:
    def __init__(self, partner_id: str, name: str):
        self.id = partner_id
        self.name = name
        self.is_available = True
        self.lock = threading.RLock()

class OrderObserver(ABC):
    @abstractmethod
    async def on_status_changed(self, order: FoodOrder, prev_state: OrderState, new_state: OrderState) -> None:
        pass

class FoodOrder:
    # A tuple set keeps every allowed (current, next) transition in one readable, auditable table
    # instead of scattering nested if/else checks across methods.
    VALID_TRANSITIONS = {
        (OrderState.PLACED, OrderState.ACCEPTED_BY_RESTAURANT),
        (OrderState.PLACED, OrderState.CANCELLED),
        (OrderState.ACCEPTED_BY_RESTAURANT, OrderState.FOOD_PREPARED),
        (OrderState.ACCEPTED_BY_RESTAURANT, OrderState.CANCELLED),
        (OrderState.FOOD_PREPARED, OrderState.OUT_FOR_DELIVERY),
        (OrderState.OUT_FOR_DELIVERY, OrderState.DELIVERED),
    }

    def __init__(self, user_id: str, restaurant_id: str, items: List[CartItem], discount: Decimal = Decimal("0.00")):
        self.id = uuid.uuid4()
        self.user_id = user_id
        self.restaurant_id = restaurant_id
        self.items = items
        self.subtotal = sum((ci.item.price * ci.quantity for ci in items), Decimal("0.00"))
        self.discount = discount
        self.final_total = max(Decimal("0.00"), self.subtotal - self.discount)
        self.state = OrderState.PLACED
        self.assigned_partner: Optional[DeliveryPartner] = None
        self._observers: List[OrderObserver] = []
        self._lock = threading.RLock()

    def register_observer(self, observer: OrderObserver) -> None:
        # Synchronize writes to _observers with the same lock used to snapshot it before notification.
        with self._lock:
            self._observers.append(observer)

    async def transition_state(self, next_state: OrderState) -> None:
        with self._lock:
            if (self.state, next_state) not in self.VALID_TRANSITIONS:
                raise ValueError(f"Invalid transition from {self.state.name} to {next_state.name}")
            prev = self.state
            self.state = next_state
            # Snapshot _observers inside the lock so concurrent registrations do not mutate the list mid-loop.
            observers_snapshot = list(self._observers)

        # Notify observers OUTSIDE the critical section so slow or re-entrant listeners cannot
        # block other state transitions or deadlock if they call back into FoodOrder.
        for obs in observers_snapshot:
            await obs.on_status_changed(self, prev, next_state)

    def try_assign_partner(self, partner: DeliveryPartner) -> bool:
        # Deadlock-prevention invariant: ALWAYS acquire partner.lock BEFORE order._lock
        # everywhere in the codebase. Reversing this order on another thread causes an AB-BA deadlock.
        with partner.lock:
            if not partner.is_available:
                return False
            with self._lock:
                if self.state != OrderState.FOOD_PREPARED:
                    return False
                partner.is_available = False
                self.assigned_partner = partner
                return True
```

---

## 🏛️ Phase 6: Extensibility Drill & Edge Cases

| Edge Case | Failure Mode / Trap | Production Solution |
| :--- | :--- | :--- |
| **Cross-Restaurant Cart Collision** | User attempts to add a drink from Restaurant B into a cart already holding pizza from Restaurant A. | Guard assertion throws domain error; UI prompts modal: "Replace cart with items from Restaurant B?". |
| **Price Drift at Checkout** | Item was \$10 when added to cart, but restaurant raised it to \$12 before user clicks Pay. | Fresh catalog price check during checkout; if mismatch detected, abort with explicit price change confirmation. |
| **Zero Available Delivery Drivers** | Order finishes cooking, but no drivers are in radius. | Transition to `FoodPrepared` and trigger exponential-backoff retry dispatch loop. Alert customer of delay. |
| **Restaurant Reject after Payment** | Restaurant kitchen is flooded and rejects order after card charged. | Initiate an automated compensating refund workflow (**Saga pattern**—a sequence of rollback steps that automatically refunds the customer's card when a downstream step fails after payment already succeeded). |
| **Coupon Stacking Abuse** | Malicious client applies 50% discount and \$20 flat discount together, making total negative. | Enforce single-coupon policy or priority-ranked non-stackable coupon evaluation pipeline. |

---

## 🎤 What to Say in the Interview: Synchronous Observer vs. Async Message Queues

When an interviewer pushes on how status notifications scale beyond a single server, frame the trade-off clearly:

> "In our in-memory LLD, the synchronous `IOrderObserver` pattern works cleanly because listeners are fast, local objects—and we snapshot `_observers` and release `_stateLock` before invoking them so slow listeners cannot stall transitions or cause deadlocks. In production across microservices, though, awaiting HTTP push notifications or SMS calls inside `TransitionStateAsync` ties order-update reliability to downstream availability: if the notification service is down, the whole call slows down or fails. At scale, I would swap the in-process observer call for the **transactional outbox pattern**: write the new `OrderState` and an `OrderStatusChanged` event row inside the same database transaction, then let a background relay publish that event to a durable message queue (such as Kafka, RabbitMQ, or Azure Service Bus). That gives us at-least-once delivery, independent retries for customer/kitchen/driver consumers, and zero lost notifications if a process crashes mid-transition."
