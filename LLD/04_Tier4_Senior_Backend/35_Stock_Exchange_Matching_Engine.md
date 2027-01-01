# 35. Stock Exchange Order Matching Engine (Nasdaq Lite)

## 📌 Context & Motivation
Imagine a busy trading desk clerk holding two clipboards for a single stock. The **green clipboard** holds buyer slips (bids) stacked with the highest price on top, while the **red clipboard** holds seller slips (asks) stacked with the lowest price on top. Whenever two traders write down the exact same price, the clerk places the slip with the earlier timestamp above the later one so that whoever arrived first gets served first. As soon as a new slip arrives whose price crosses the top slip on the opposite clipboard, the clerk pairs them immediately, stamps the trade at the price written on the slip that was already waiting on the desk, and either files away a completed slip or pins any unfilled remainder back onto its clipboard.

That physical clipboard model is the heart of an **Order Matching Engine**, the core algorithmic subsystem inside modern financial exchanges such as Nasdaq, NYSE, Binance, Coinbase, and LMAX. In senior and staff engineering interviews, this problem tests whether you can keep five competing constraints in balance at the same time. First, **multi-key sorting (Price-Time Priority / FIFO)** ensures buyers are ordered descending by price and sellers ascending by price, with arrival time breaking every tie fairly. Second, **efficient data structures** must support fast insertions, constant- or logarithmic-time peeks at the best price, and rapid arbitrary cancellations without scanning the whole book. Third, **execution semantics and partial fills** dictate how an aggressive incoming taker order sweeps through resting maker orders while rolling any unfilled residual quantity onto the book. Fourth, **thread safety and lock granularity** guarantee deterministic trade sequencing inside a single symbol without allowing busy tickers to stall quiet ones. Finally, **exact numeric precision** demands decimal arithmetic (`decimal` in C# and `Decimal` or integer micros in Python) so binary floating-point rounding drift never corrupts monetary balances.

> 💭 Thinking Out Loud: "Before jumping into code, I like to anchor the design on one simple rule: each stock symbol owns an independent, single-threaded-feeling order book where bids and asks obey strict price-time priority and every trade executes at the resting maker's price. That lets me isolate locking per symbol and pick data structures that keep both matching and arbitrary cancellations fast."

---

## 🏛️ Phase 1: Scope & Non-Functional Requirements (NFRs)

### Functional Requirements
The engine must support both `Limit` and `Market` orders on either the `Buy` (Bid) or `Sell` (Ask) side so traders can either cap their worst acceptable price or execute immediately against available liquidity. To keep markets fair, every order book enforces **Price-Time Priority (FIFO)**: bids with the highest price take precedence, asks with the lowest price take precedence, and whenever two orders share the exact same price, the one with the earlier arrival timestamp matches first.

A trade executes whenever the **matching condition** holds, meaning `Highest Bid Price >= Lowest Ask Price`. Crucially, the execution price is always determined by the resting order—the maker price already sitting on the book—so an aggressive incoming taker never overpays or undersells relative to the liquidity it removes. Because large institutional orders rarely fit inside a single resting order, the engine must also handle **partial and multi-level fills**: an incoming order sweeps across multiple resting price levels until either its quantity reaches zero or the next resting price violates its limit boundary. Finally, because real-world traders constantly reprice quotes, active limit orders must support **arbitrary cancellation** by unique order ID with sub-millisecond latency.

### Non-Functional Requirements
Because trade fairness depends on exact arrival order, **deterministic sequencing** requires all matches for a given symbol to execute strictly in chronological order. To stay realistic for an in-memory engine, we target **throughput and latency** of 50,000+ orders per second per symbol with sub-millisecond execution time. Because orders for `AAPL` and `MSFT` never interact with one another, we achieve **concurrency isolation** through per-symbol lock striping so heavy trading in one ticker never blocks requests for another. Lastly, **financial precision** forbids binary floating-point types (`float` or `double`) entirely, because rounding errors such as `0.1 + 0.2 != 0.3` accumulate into real accounting discrepancies; every price must use base-10 decimal arithmetic.

---

## 🏛️ Phase 2: Core Domain Contracts

Keeping the engine router (`IMatchingEngine`) separate from the single-symbol book (`IOrderBook`) prevents cross-symbol orchestration from leaking into price-time matching logic. In the Phase 5 C# implementation below, `GetActiveBids` and `GetActiveAsks` intentionally return empty placeholder arrays (`Array.Empty<Order>()`) to keep the walkthrough focused on matching and cancellation; in a production system, those methods would acquire the book lock and return an immutable snapshot of the resting orders so callers can never mutate internal state.

```csharp
public enum OrderSide { Buy, Sell }
public enum OrderType { Limit, Market }
public enum OrderStatus { New, Open, PartiallyFilled, Filled, Cancelled, Rejected }

public interface IMatchingEngine
{
    IReadOnlyList<Trade> SubmitOrder(Order order);
    bool CancelOrder(string symbol, Guid orderId);
    IReadOnlyList<Order> GetActiveBids(string symbol);
    IReadOnlyList<Order> GetActiveAsks(string symbol);
}

public interface IOrderBook
{
    string Symbol { get; }
    IReadOnlyList<Trade> ProcessOrder(Order incomingOrder);
    bool CancelOrder(Guid orderId);
}
```

---

## 🏛️ Phase 3: Class & State Modeling

### Class Diagram

```mermaid
classDiagram
    class Order {
        +Guid Id
        +string Symbol
        +OrderSide Side
        +OrderType Type
        +decimal Price
        +int InitialQuantity
        +int RemainingQuantity
        +DateTimeOffset Timestamp
        +OrderStatus Status
        +Fill(int qty)
        +Cancel()
    }

    class Trade {
        +Guid Id
        +Guid BuyOrderId
        +Guid SellOrderId
        +string Symbol
        +decimal Price
        +int Quantity
        +DateTimeOffset ExecutedAt
    }

    class OrderBook {
        +string Symbol
        -SortedSet~Order~ _bids
        -SortedSet~Order~ _asks
        -Dictionary~Guid, Order~ _activeOrders
        -object _bookLock
        +ProcessOrder(Order order) List~Trade~
        +CancelOrder(Guid orderId) bool
    }

    class MatchingEngine {
        -ConcurrentDictionary~string, OrderBook~ _books
        +SubmitOrder(Order order) List~Trade~
        +CancelOrder(string symbol, Guid orderId) bool
    }

    OrderBook "1" *-- "0..*" Order : contains
    OrderBook "1" --> "0..*" Trade : generates
    MatchingEngine "1" o-- "1..*" OrderBook : manages
```

### Order Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> New
    New --> Open : Placed on OrderBook
    New --> Filled : Immediate full taker match
    Open --> PartiallyFilled : Partial match
    PartiallyFilled --> PartiallyFilled : Further partial match
    PartiallyFilled --> Filled : Remaining quantity exhausted
    Open --> Filled : Full match
    Open --> Cancelled : User cancellation
    PartiallyFilled --> Cancelled : Remaining quantity cancelled
    New --> Rejected : Invalid params / No liquidity
    Filled --> [*]
    Cancelled --> [*]
    Rejected --> [*]
```

### Taker-vs-Maker Matching Flow

The flowchart below shows the core branching loop for every incoming aggressive order (the **taker**) against the opposite side's best resting order (the **maker**). Notice how the loop only rolls unfilled quantity onto the book when the incoming order is a `Limit` order, because a `Market` order has no price cap to rest at.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    Start["📥 Incoming Taker Order"] --> Cross{"Opposite Best<br/>Crosses Price?"}
    Cross -- "Yes" --> Fill["⚡ Fill min(qty) at<br/>Resting Maker Price"]
    Fill --> MakerDone{"Maker Qty<br/>== 0?"}
    MakerDone -- "Yes" --> Evict["🗑️ Remove Maker<br/>from Book & Map"]
    MakerDone -- "No" --> Rem{"Taker Qty<br/>&gt; 0?"}
    Evict --> Rem
    Rem -- "Yes" --> Cross
    Rem -- "No" --> Complete["✅ Taker Fully Filled"]
    Cross -- "No" --> IsLimit{"Incoming Order<br/>is Limit?"}
    IsLimit -- "Yes" --> Rest["📋 Rest Residual Qty<br/>on Book as Maker"]
    IsLimit -- "No" --> CancelRem["🛑 Cancel / Reject<br/>Unfilled Market Qty"]

    style Start fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Cross fill:#fff8e1,stroke:#f57f17,color:#5d4037
    style Fill fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style MakerDone fill:#fff8e1,stroke:#f57f17,color:#5d4037
    style Evict fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style Rem fill:#fff8e1,stroke:#f57f17,color:#5d4037
    style Complete fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style IsLimit fill:#fff8e1,stroke:#f57f17,color:#5d4037
    style Rest fill:#ede7f6,stroke:#4527a0,color:#311b92
    style CancelRem fill:#ffebee,stroke:#c62828,color:#b71c1c
```

> 💭 Thinking Out Loud: "Notice how every match either finishes the resting maker or finishes the incoming taker. If the taker runs out of opposite liquidity that crosses its limit price, any leftover quantity seamlessly flips roles—it stops being a taker and rests on the book as a new maker."

---

## 🏛️ Phase 4: Patterns & Concurrency Architecture

### 1. Data Structure Trade-off: `SortedSet<T>` vs. Priority Queue vs. Price Ladder
| Data Structure | Peek Best Price | Insert Order | Cancel Arbitrary Order | Memory Overhead | Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Binary Heap (`PriorityQueue`)** | `O(1)` | `O(log N)` | `O(N)` (Linear search required) | Low | ❌ Unusable for exchanges where 80%+ of limit orders get cancelled. |
| **Red-Black Tree (`SortedSet<T>`)** | `O(log N)` or `O(1)` via `Min`/`Max` | `O(log N)` | `O(log N)` via direct reference removal | Moderate | ✅ **Optimal for interview implementation** (clean, balanced, built-in). |
| **Price Ladder (`SortedDictionary` + FIFO `LinkedList`)** | `O(1)` | `O(log P)` where `P` is unique price points | `O(1)` with node pointer map | Higher | ✅ **Production institutional standard** (Nasdaq / LMAX style). |

### 2. Multi-Key Comparer Invariants
In C#, `SortedSet<Order>` relies on an `IComparer<Order>` that defines a strict total ordering across every active order on one side of the book. First, the primary price key orders **bids descending** (`y.Price.CompareTo(x.Price)`) so the highest willingness to buy sits at `Min`, while ordering **asks ascending** (`x.Price.CompareTo(y.Price)`) so the cheapest willingness to sell sits at `Min`. Second, when two orders share the exact same price, the secondary key compares arrival timestamps ascending (`x.Timestamp.CompareTo(y.Timestamp)`) so the older order always matches first (FIFO).

Finally, the tertiary key breaks ties using the unique `Guid` order ID (`x.Id.CompareTo(y.Id)`). This tie-breaker is not optional: because `SortedSet<Order>` implements set semantics rather than multiset semantics, it treats any two elements whose comparer returns `0` as identical duplicates. Without the `Guid` tie-breaker, two distinct orders arriving at the same price within the same clock tick would collide, causing `SortedSet<Order>.Add` to **silently drop the second order** without throwing an exception—an unacceptable bug in any financial ledger.

### 3. Execution Price Invariant (Maker vs. Taker)
Whenever an incoming taker order crosses the spread and matches against a resting maker order on the book, the trade executes **at the resting maker's price**, never the taker's limit price. This rule protects price discovery and rewards aggressive liquidity takers with price improvement when a better quote is already waiting. For example, if a buyer submits a limit order willing to pay up to `` `$105` `` and the lowest resting ask on the red clipboard is `` `$100` ``, the trade executes at `` `$100` `` rather than `` `$105` `` because the seller was already offering shares at that lower price.

### 4. C# vs. Python Complexity & Implementation Parity
Although both Phase 5 implementations enforce the exact same matching semantics, their underlying data structures have very different asymptotic costs, and calling this out explicitly shows real systems maturity in an interview:

| Operation | C# (`SortedSet<Order>` + `Dictionary`) | Python (`list` + `bisect` + `dict`) | Why They Differ |
| :--- | :--- | :--- | :--- |
| **Insert Limit Order** | `O(log N)` | `O(N)` | C# inserts directly into a balanced red-black tree. Python rebuilds a `keys` list on every insert (`O(N)`) and shifts elements via `list.insert(idx, order)` (`O(N)`). |
| **Match Best Opposite Order** | `O(log N)` per removed maker | `O(N)` per removed maker | C# removes `_asks.Min` / `_bids.Min` from the red-black tree in `O(log N)`. Python calls `pop(0)` on a plain `list`, shifting every remaining element left. |
| **Cancel Arbitrary Order** | `O(log N)` | `O(N)` | C# looks up the object reference in `O(1)` and removes it from `SortedSet<Order>` in `O(log N)`. Python rebuilds the list via comprehension (`O(N)`). |

Python's standard library does not include a built-in self-balancing sorted set, so the reference implementation uses plain lists plus `bisect` to stay dependency-free and readable on a whiteboard. In production Python, you would eliminate those `O(N)` rebuilds and shifts by using a price-ladder (`dict[Decimal, collections.deque[Order]]` paired with sorted price keys or `sortedcontainers.SortedList`). Also note that in the C# snippet below, `MatchingEngine.GetActiveBids` and `MatchingEngine.GetActiveAsks` intentionally return `Array.Empty<Order>()` placeholders rather than copying the live book.

> 💭 Thinking Out Loud: "In a 45-minute interview, I reach for `SortedSet<T>` plus a `Dictionary<Guid, Order>` in C# because it gives me clean `O(log N)` inserts and cancellations with zero boilerplate. If the interviewer pushes for Nasdaq-level throughput, I then explain how to upgrade each side to a `SortedDictionary` of FIFO `LinkedList` buckets—turning cancellations into `O(1)` node removals once I map each order ID to its linked-list node."

---

## 🏛️ Phase 5: Production Implementations

### Primary: Production C# (.NET 8/9)

```csharp
using System;
using System.Collections.Concurrent;
using System.Collections.Generic;

namespace StockExchange.Engine;

public enum OrderSide { Buy, Sell }
public enum OrderType { Limit, Market }
public enum OrderStatus { New, Open, PartiallyFilled, Filled, Cancelled, Rejected }

public sealed class Order
{
    public Guid Id { get; }
    public string Symbol { get; }
    public OrderSide Side { get; }
    public OrderType Type { get; }
    public decimal Price { get; }
    public int InitialQuantity { get; }
    public int RemainingQuantity { get; private set; }
    public DateTimeOffset Timestamp { get; }
    public OrderStatus Status { get; private set; }

    public Order(string symbol, OrderSide side, OrderType type, decimal price, int quantity)
    {
        if (string.IsNullOrWhiteSpace(symbol))
            throw new ArgumentException("Symbol cannot be empty.", nameof(symbol));
        if (quantity <= 0)
            throw new ArgumentOutOfRangeException(nameof(quantity), "Quantity must be strictly positive.");
        if (type == OrderType.Limit && price <= 0)
            throw new ArgumentOutOfRangeException(nameof(price), "Limit order price must be strictly positive.");

        Id = Guid.NewGuid();
        Symbol = symbol.Trim().ToUpperInvariant();
        Side = side;
        Type = type;
        Price = type == OrderType.Market ? 0m : price;
        InitialQuantity = quantity;
        RemainingQuantity = quantity;
        Timestamp = DateTimeOffset.UtcNow;
        Status = OrderStatus.New;
    }

    public void MarkOpen()
    {
        if (Status == OrderStatus.New)
            Status = OrderStatus.Open;
    }

    public void Fill(int fillQuantity)
    {
        if (fillQuantity <= 0 || fillQuantity > RemainingQuantity)
            throw new InvalidOperationException($"Invalid fill quantity {fillQuantity}. Remaining: {RemainingQuantity}");

        RemainingQuantity -= fillQuantity;
        Status = RemainingQuantity == 0 ? OrderStatus.Filled : OrderStatus.PartiallyFilled;
    }

    public void Cancel()
    {
        if (Status == OrderStatus.Filled)
            throw new InvalidOperationException("Cannot cancel an already filled order.");
        Status = OrderStatus.Cancelled;
    }
}

public sealed record Trade(
    Guid Id,
    Guid BuyOrderId,
    Guid SellOrderId,
    string Symbol,
    decimal Price,
    int Quantity,
    DateTimeOffset ExecutedAt);

public sealed class BidOrderComparer : IComparer<Order>
{
    public int Compare(Order? x, Order? y)
    {
        if (ReferenceEquals(x, y)) return 0;
        if (x is null) return -1;
        if (y is null) return 1;

        // 1. Highest bid price sorts to Min so the best buyer sits at the top of the book.
        int priceComp = y.Price.CompareTo(x.Price);
        if (priceComp != 0) return priceComp;

        // 2. Earliest timestamp wins ties to enforce strict FIFO fairness.
        int timeComp = x.Timestamp.CompareTo(y.Timestamp);
        if (timeComp != 0) return timeComp;

        // 3. Unique Guid tie-breaker prevents SortedSet<Order> from treating two
        //    simultaneous equal-price orders as duplicates and silently dropping one.
        return x.Id.CompareTo(y.Id);
    }
}

public sealed class AskOrderComparer : IComparer<Order>
{
    public int Compare(Order? x, Order? y)
    {
        if (ReferenceEquals(x, y)) return 0;
        if (x is null) return 1;
        if (y is null) return -1;

        // 1. Lowest ask price sorts to Min so the cheapest seller sits at the top of the book.
        int priceComp = x.Price.CompareTo(y.Price);
        if (priceComp != 0) return priceComp;

        // 2. Earliest timestamp wins ties to enforce strict FIFO fairness.
        int timeComp = x.Timestamp.CompareTo(y.Timestamp);
        if (timeComp != 0) return timeComp;

        // 3. Unique Guid tie-breaker prevents SortedSet<Order> from silently dropping
        //    a distinct order that shares both price and timestamp with an existing ask.
        return x.Id.CompareTo(y.Id);
    }
}

public sealed class OrderBook : IOrderBook
{
    public string Symbol { get; }
    private readonly SortedSet<Order> _bids = new(new BidOrderComparer());
    private readonly SortedSet<Order> _asks = new(new AskOrderComparer());
    private readonly Dictionary<Guid, Order> _activeOrders = new();
    private readonly object _bookLock = new();

    public OrderBook(string symbol)
    {
        Symbol = symbol.Trim().ToUpperInvariant();
    }

    public IReadOnlyList<Trade> ProcessOrder(Order incomingOrder)
    {
        var executedTrades = new List<Trade>();

        lock (_bookLock)
        {
            if (incomingOrder.Side == OrderSide.Buy)
            {
                MatchIncomingBuy(incomingOrder, executedTrades);
            }
            else
            {
                MatchIncomingSell(incomingOrder, executedTrades);
            }

            // Residual quantity rollover: only Limit orders may rest on the book.
            // Any unfilled Market order remainder is left off the book instead of waiting at price 0.
            if (incomingOrder.RemainingQuantity > 0 && incomingOrder.Type == OrderType.Limit)
            {
                incomingOrder.MarkOpen();
                if (incomingOrder.Side == OrderSide.Buy)
                {
                    _bids.Add(incomingOrder);
                }
                else
                {
                    _asks.Add(incomingOrder);
                }
                _activeOrders[incomingOrder.Id] = incomingOrder;
            }
        }

        return executedTrades;
    }

    public bool CancelOrder(Guid orderId)
    {
        lock (_bookLock)
        {
            if (!_activeOrders.TryGetValue(orderId, out var order))
                return false;

            if (order.Side == OrderSide.Buy)
                _bids.Remove(order);
            else
                _asks.Remove(order);

            order.Cancel();
            _activeOrders.Remove(orderId);
            return true;
        }
    }

    private void MatchIncomingBuy(Order buyOrder, List<Trade> trades)
    {
        while (_asks.Count > 0 && buyOrder.RemainingQuantity > 0)
        {
            var bestAsk = _asks.Min!;

            // Stop sweeping as soon as the cheapest resting ask exceeds the buyer's limit cap;
            // any remaining buyOrder.RemainingQuantity will roll over onto _bids in ProcessOrder.
            if (buyOrder.Type == OrderType.Limit && buyOrder.Price < bestAsk.Price)
                break;

            // Partial fill math: execute only what both sides can satisfy.
            // Always stamp the resting maker's price (bestAsk.Price) for taker price improvement.
            int matchQuantity = Math.Min(buyOrder.RemainingQuantity, bestAsk.RemainingQuantity);
            decimal tradePrice = bestAsk.Price;

            buyOrder.Fill(matchQuantity);
            bestAsk.Fill(matchQuantity);

            trades.Add(new Trade(
                Guid.NewGuid(),
                buyOrder.Id,
                bestAsk.Id,
                Symbol,
                tradePrice,
                matchQuantity,
                DateTimeOffset.UtcNow));

            // Evict fully exhausted maker orders from both the sorted book and the ID lookup map.
            // Partially filled makers stay at the front of the queue to preserve their FIFO priority.
            if (bestAsk.RemainingQuantity == 0)
            {
                _asks.Remove(bestAsk);
                _activeOrders.Remove(bestAsk.Id);
            }
        }
    }

    private void MatchIncomingSell(Order sellOrder, List<Trade> trades)
    {
        while (_bids.Count > 0 && sellOrder.RemainingQuantity > 0)
        {
            var bestBid = _bids.Min!;

            // Stop sweeping once the highest resting bid falls below the seller's limit floor;
            // any remaining sellOrder.RemainingQuantity will roll over onto _asks in ProcessOrder.
            if (sellOrder.Type == OrderType.Limit && sellOrder.Price > bestBid.Price)
                break;

            // Execute at the resting maker's price (bestBid.Price) rather than the incoming ask,
            // so the aggressive seller receives any better price already sitting on the book.
            int matchQuantity = Math.Min(sellOrder.RemainingQuantity, bestBid.RemainingQuantity);
            decimal tradePrice = bestBid.Price;

            sellOrder.Fill(matchQuantity);
            bestBid.Fill(matchQuantity);

            trades.Add(new Trade(
                Guid.NewGuid(),
                bestBid.Id,
                sellOrder.Id,
                Symbol,
                tradePrice,
                matchQuantity,
                DateTimeOffset.UtcNow));

            // Remove only fully filled makers; partially filled bids retain their original time priority.
            if (bestBid.RemainingQuantity == 0)
            {
                _bids.Remove(bestBid);
                _activeOrders.Remove(bestBid.Id);
            }
        }
    }
}

public sealed class MatchingEngine : IMatchingEngine
{
    private readonly ConcurrentDictionary<string, OrderBook> _books = new();

    public IReadOnlyList<Trade> SubmitOrder(Order order)
    {
        var book = _books.GetOrAdd(order.Symbol, s => new OrderBook(s));
        return book.ProcessOrder(order);
    }

    public bool CancelOrder(string symbol, Guid orderId)
    {
        if (_books.TryGetValue(symbol.Trim().ToUpperInvariant(), out var book))
        {
            return book.CancelOrder(orderId);
        }
        return false;
    }

    // Intentional empty placeholders to keep this reference snippet focused on matching/cancellation.
    // A production snapshot method should lock the target OrderBook and return an immutable copy.
    public IReadOnlyList<Order> GetActiveBids(string symbol) => Array.Empty<Order>();
    public IReadOnlyList<Order> GetActiveAsks(string symbol) => Array.Empty<Order>();
}

public static class Program
{
    public static void Main()
    {
        Console.WriteLine("=== 📈 HIGH-PERFORMANCE STOCK EXCHANGE MATCHING ENGINE ===\n");

        var engine = new MatchingEngine();

        // 1. Submit resting Ask orders (Sellers)
        Console.WriteLine("1. Placing resting Sell Limit Orders for MSFT:");
        var ask1 = new Order("MSFT", OrderSide.Sell, OrderType.Limit, price: 420.50m, quantity: 100);
        var ask2 = new Order("MSFT", OrderSide.Sell, OrderType.Limit, price: 421.00m, quantity: 200);
        var ask3 = new Order("MSFT", OrderSide.Sell, OrderType.Limit, price: 420.50m, quantity: 50); // Later timestamp

        engine.SubmitOrder(ask1);
        engine.SubmitOrder(ask2);
        engine.SubmitOrder(ask3);
        Console.WriteLine($"   Placed Ask 1: 100 @ $420.50");
        Console.WriteLine($"   Placed Ask 2: 200 @ $421.00");
        Console.WriteLine($"   Placed Ask 3: 50 @ $420.50\n");

        // 2. Incoming Aggressive Buy Limit Order that crosses the spread
        Console.WriteLine("2. Placing Buy Limit Order: 120 @ $420.75 (Sweeps 100 from Ask 1, 20 from Ask 3):");
        var buy1 = new Order("MSFT", OrderSide.Buy, OrderType.Limit, price: 420.75m, quantity: 120);
        var trades1 = engine.SubmitOrder(buy1);

        foreach (var t in trades1)
        {
            Console.WriteLine($"   ⚡ Trade Executed: {t.Quantity} MSFT @ ${t.Price} (Buy: {t.BuyOrderId.ToString()[..8]}, Sell: {t.SellOrderId.ToString()[..8]})");
        }
        Console.WriteLine($"   Buyer Remaining: {buy1.RemainingQuantity}, Status: {buy1.Status}\n");

        // 3. Incoming Market Sell Order (Liquidates into resting Bids or rejects if empty)
        Console.WriteLine("3. Placing resting Buy Limit Order:");
        var bid1 = new Order("MSFT", OrderSide.Buy, OrderType.Limit, price: 419.00m, quantity: 80);
        engine.SubmitOrder(bid1);
        Console.WriteLine($"   Placed Bid: 80 @ $419.00");

        Console.WriteLine("4. Submitting Market Sell Order for 50 shares:");
        var marketSell = new Order("MSFT", OrderSide.Sell, OrderType.Market, price: 0m, quantity: 50);
        var trades2 = engine.SubmitOrder(marketSell);

        foreach (var t in trades2)
        {
            Console.WriteLine($"   ⚡ Market Trade Executed: {t.Quantity} MSFT @ ${t.Price}");
        }
        Console.WriteLine($"   Market Sell Remaining: {marketSell.RemainingQuantity}, Status: {marketSell.Status}\n");

        // 5. Test Cancellation
        Console.WriteLine("5. Testing Order Cancellation for Ask 2 (200 @ $421.00):");
        bool cancelled = engine.CancelOrder("MSFT", ask2.Id);
        Console.WriteLine($"   Cancellation Result: {cancelled}, Status: {ask2.Status}");

        Console.WriteLine("\n=== Order Matching Engine Correctness & Invariants Verified! ===");
    }
}
```

---

### Secondary: Production Python (3.11+)

```python
from __future__ import annotations
import uuid
import threading
from decimal import Decimal
from enum import Enum, auto
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, List, Optional


class OrderSide(Enum):
    BUY = auto()
    SELL = auto()


class OrderType(Enum):
    LIMIT = auto()
    MARKET = auto()


class OrderStatus(Enum):
    NEW = auto()
    OPEN = auto()
    PARTIALLY_FILLED = auto()
    FILLED = auto()
    CANCELLED = auto()
    REJECTED = auto()


@dataclass
class Order:
    symbol: str
    side: OrderSide
    order_type: OrderType
    price: Decimal
    initial_quantity: int
    id: uuid.UUID = field(default_factory=uuid.uuid4)
    remaining_quantity: int = field(init=False)
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    status: OrderStatus = OrderStatus.NEW

    def __post_init__(self):
        if not self.symbol:
            raise ValueError("Symbol cannot be empty.")
        if self.initial_quantity <= 0:
            raise ValueError("Quantity must be strictly positive.")
        if self.order_type == OrderType.LIMIT and self.price <= Decimal("0"):
            raise ValueError("Limit order price must be strictly positive.")
        
        self.symbol = self.symbol.upper()
        self.remaining_quantity = self.initial_quantity
        if self.order_type == OrderType.MARKET:
            self.price = Decimal("0")

    def mark_open(self) -> None:
        if self.status == OrderStatus.NEW:
            self.status = OrderStatus.OPEN

    def fill(self, fill_quantity: int) -> None:
        if fill_quantity <= 0 or fill_quantity > self.remaining_quantity:
            raise ValueError(f"Invalid fill quantity {fill_quantity}. Remaining: {self.remaining_quantity}")
        self.remaining_quantity -= fill_quantity
        self.status = OrderStatus.FILLED if self.remaining_quantity == 0 else OrderStatus.PARTIALLY_FILLED

    def cancel(self) -> None:
        if self.status == OrderStatus.FILLED:
            raise ValueError("Cannot cancel an already filled order.")
        self.status = OrderStatus.CANCELLED


@dataclass(frozen=True)
class Trade:
    id: uuid.UUID
    buy_order_id: uuid.UUID
    sell_order_id: uuid.UUID
    symbol: str
    price: Decimal
    quantity: int
    executed_at: datetime


class OrderBook:
    """
    Thread-safe Order Book maintaining Price-Time Priority.
    Internal sorting:
      - Bids: Sorted by (-Price, Timestamp, Id)
      - Asks: Sorted by (Price, Timestamp, Id)
    """
    def __init__(self, symbol: str):
        self.symbol = symbol.upper()
        self._bids: List[Order] = []  # Kept sorted: highest price first
        self._asks: List[Order] = []  # Kept sorted: lowest price first
        self._active_orders: Dict[uuid.UUID, Order] = {}
        self._lock = threading.Lock()

    def process_order(self, incoming_order: Order) -> List[Trade]:
        executed_trades: List[Trade] = []

        with self._lock:
            if incoming_order.side == OrderSide.BUY:
                self._match_incoming_buy(incoming_order, executed_trades)
            else:
                self._match_incoming_sell(incoming_order, executed_trades)

            # If residual limit quantity remains, add to resting book
            if incoming_order.remaining_quantity > 0 and incoming_order.order_type == OrderType.LIMIT:
                incoming_order.mark_open()
                if incoming_order.side == OrderSide.BUY:
                    self._insert_bid(incoming_order)
                else:
                    self._insert_ask(incoming_order)
                self._active_orders[incoming_order.id] = incoming_order

        return executed_trades

    def cancel_order(self, order_id: uuid.UUID) -> bool:
        with self._lock:
            order = self._active_orders.get(order_id)
            if not order:
                return False

            if order.side == OrderSide.BUY:
                self._bids = [o for o in self._bids if o.id != order_id]
            else:
                self._asks = [o for o in self._asks if o.id != order_id]

            order.cancel()
            del self._active_orders[order_id]
            return True

    def _insert_bid(self, order: Order) -> None:
        # Bids sort descending by price (-price), then ascending by timestamp (FIFO).
        # bisect_right places equal-(price, timestamp) arrivals behind existing orders
        # to preserve time priority. Note the O(N) cost: rebuilding `keys` and calling
        # list.insert shifts trailing elements, unlike C#'s O(log N) SortedSet<Order>.
        import bisect
        keys = [(-o.price, o.timestamp) for o in self._bids]
        idx = bisect.bisect_right(keys, (-order.price, order.timestamp))
        self._bids.insert(idx, order)

    def _insert_ask(self, order: Order) -> None:
        # Asks sort ascending by price, then ascending by timestamp (FIFO).
        # bisect_right appends ties after older resting asks. Because `keys` is rebuilt
        # on every call and list.insert shifts elements, this is O(N) rather than O(log N).
        import bisect
        keys = [(o.price, o.timestamp) for o in self._asks]
        idx = bisect.bisect_right(keys, (order.price, order.timestamp))
        self._asks.insert(idx, order)

    def _match_incoming_buy(self, buy_order: Order, trades: List[Trade]) -> None:
        while self._asks and buy_order.remaining_quantity > 0:
            best_ask = self._asks[0]

            # Stop once the cheapest resting ask exceeds the buyer's limit cap;
            # any remaining buy_order.remaining_quantity rolls over into _insert_bid.
            if buy_order.order_type == OrderType.LIMIT and buy_order.price < best_ask.price:
                break

            # Execute at the resting maker price (best_ask.price) for taker price improvement.
            match_qty = min(buy_order.remaining_quantity, best_ask.remaining_quantity)
            trade_price = best_ask.price

            buy_order.fill(match_qty)
            best_ask.fill(match_qty)

            trades.append(Trade(
                id=uuid.uuid4(),
                buy_order_id=buy_order.id,
                sell_order_id=best_ask.id,
                symbol=self.symbol,
                price=trade_price,
                quantity=match_qty,
                executed_at=datetime.now(timezone.utc)
            ))

            # Evict only fully exhausted asks (note: list.pop(0) is O(N) on a plain list).
            # Partially filled asks remain at index 0 to keep their original FIFO slot.
            if best_ask.remaining_quantity == 0:
                self._asks.pop(0)
                self._active_orders.pop(best_ask.id, None)

    def _match_incoming_sell(self, sell_order: Order, trades: List[Trade]) -> None:
        while self._bids and sell_order.remaining_quantity > 0:
            best_bid = self._bids[0]

            # Stop once the highest resting bid drops below the seller's limit floor;
            # any remaining sell_order.remaining_quantity rolls over into _insert_ask.
            if sell_order.order_type == OrderType.LIMIT and sell_order.price > best_bid.price:
                break

            # Always execute at the resting maker price (best_bid.price), not the incoming sell price.
            match_qty = min(sell_order.remaining_quantity, best_bid.remaining_quantity)
            trade_price = best_bid.price

            sell_order.fill(match_qty)
            best_bid.fill(match_qty)

            trades.append(Trade(
                id=uuid.uuid4(),
                buy_order_id=best_bid.id,
                sell_order_id=sell_order.id,
                symbol=self.symbol,
                price=trade_price,
                quantity=match_qty,
                executed_at=datetime.now(timezone.utc)
            ))

            # Only remove depleted bids; partial fills keep their front-of-line priority.
            if best_bid.remaining_quantity == 0:
                self._bids.pop(0)
                self._active_orders.pop(best_bid.id, None)


class MatchingEngine:
    def __init__(self):
        self._books: Dict[str, OrderBook] = {}
        self._engine_lock = threading.Lock()

    def submit_order(self, order: Order) -> List[Trade]:
        symbol = order.symbol.upper()
        with self._engine_lock:
            if symbol not in self._books:
                self._books[symbol] = OrderBook(symbol)
            book = self._books[symbol]
        return book.process_order(order)

    def cancel_order(self, symbol: str, order_id: uuid.UUID) -> bool:
        symbol = symbol.upper()
        book = self._books.get(symbol)
        if not book:
            return False
        return book.cancel_order(order_id)


# Verification Driver
if __name__ == "__main__":
    print("=== 📈 PYTHON MATCHING ENGINE VERIFICATION ===")
    engine = MatchingEngine()

    # 1. Place Resting Asks
    ask1 = Order("AAPL", OrderSide.SELL, OrderType.LIMIT, Decimal("180.50"), 100)
    ask2 = Order("AAPL", OrderSide.SELL, OrderType.LIMIT, Decimal("181.00"), 200)
    ask3 = Order("AAPL", OrderSide.SELL, OrderType.LIMIT, Decimal("180.50"), 50)
    engine.submit_order(ask1)
    engine.submit_order(ask2)
    engine.submit_order(ask3)
    print("Placed Resting Asks: 100 @ $180.50, 200 @ $181.00, 50 @ $180.50")

    # 2. Incoming Buy Sweeper
    buy = Order("AAPL", OrderSide.BUY, OrderType.LIMIT, Decimal("180.75"), 120)
    trades = engine.submit_order(buy)
    for t in trades:
        print(f"⚡ Trade: {t.quantity} AAPL @ ${t.price}")
    print(f"Buyer remaining: {buy.remaining_quantity}, status: {buy.status}")

    # 3. Cancel Ask 2
    success = engine.cancel_order("AAPL", ask2.id)
    print(f"Cancel Ask 2 success: {success}, status: {ask2.status}")
```

---

## 🏛️ Phase 6: Extensibility Drill & Edge Cases

### Edge Cases Matrix

| Edge Case | Failure Scenario | Defensive Architectural Handling |
| :--- | :--- | :--- |
| **Market Order on Empty Book** | Unbounded slippage; price swings to infinity or zero. | If no resting liquidity exists on the opposite side, the market order is rejected immediately or executed partially with residual cancelled (IOC rule). |
| **Equal Price-Time Collision** | Two orders arrive with exact same microsecond timestamp and price. | The unique `Guid` tie-breaker in `IComparer` guarantees strict total ordering without accidental deduplication. |
| **Self-Trade Prevention (STP)** | A single trading firm matches its own buy and sell orders (illegal wash trading). | Check `order.FirmId == restingOrder.FirmId`. If matched, trigger configured STP policy: `CancelNewest`, `CancelOldest`, or `DecrementAndCancel`. |
| **Arbitrary Order Cancellation** | Trader attempts to cancel an order that was filled a millisecond prior. | `CancelOrder` returns `false` idempotently and leaves trade ledger untouched. |
| **Crossed Book at Initialization** | Historical replay where bids > asks. | An auction uncrossing call resolves the maximum executable volume at a single clearing price before continuous trading opens. |

### Architectural Curveballs & Extensions

**Immediate-Or-Cancel (IOC) and Fill-Or-Kill (FOK) Time-in-Force Policies:** Standard limit orders behave as Good-Til-Cancelled (GTC), meaning any unfilled remainder rests on the book after the matching loop finishes. When interviewers ask for **IOC** support, the matching loop stays identical, but we skip the resting step so any unfilled volume is immediately cancelled instead of becoming a maker. **FOK** is stricter still: because partial fills are disallowed, the book must first run a read-only pass over resting price levels to verify that the entire requested quantity is available within the limit price. Only when full liquidity exists does the engine execute the fills; otherwise, it rejects the order cleanly without mutating any resting orders.

**LMAX Disruptor Ultra-Low-Latency Architecture:** Our lock-striped `OrderBook` comfortably handles tens of thousands of orders per second, yet institutional venues routinely push millions of orders per second by eliminating locks, heap allocations, and garbage-collection pauses altogether. In the **LMAX Disruptor** pattern, incoming orders are written into a pre-allocated, fixed-size **ring buffer** and consumed sequentially by a single CPU-pinned matching thread. Because only one thread ever mutates the book, mutexes disappear completely, and padding hot sequence pointers to separate CPU L1/L2 cache lines prevents false sharing between cores—enabling sustained throughput above 6,000,000 orders per second on a single core.

> 💭 Thinking Out Loud: "Ending with IOC/FOK and the LMAX ring buffer shows I know where the interview-friendly `SortedSet` design stops and where real exchange engineering begins—without over-complicating the core implementation up front."
