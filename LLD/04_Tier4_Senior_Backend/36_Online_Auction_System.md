# 36. Online Auction & Real-Time Bidding System (eBay / Sotheby's Lite)

## 📌 Context & Motivation
Picture walking into a classic Sotheby's auction house. Before you are allowed to raise your paddle on the floor, you stop at the cashier's deposit desk, where a clerk locks your certified check in escrow so you cannot bid money you do not have. Then, as the bidding heats up in the final seconds, the auctioneer's "going once, going twice" cadence acts like a two-minute extension bell whenever a last-second hand shoots up, giving everyone else a fair chance to respond.

An **Online Real-Time Auction System** brings that exact choreography to high-throughput software, which is why it shows up frequently in Senior and Staff LLD interviews at eBay, Amazon, StockX, Uber, and financial auction platforms. What makes the problem intellectually demanding is that four real-world invariants must hold at the exact same time under heavy contention:

- **Financial Escrow & Double-Entry Integrity:** Every bidder must have their full bid amount pre-authorized and moved from available cash into an escrow hold before their bid is even evaluated. The moment they are outbid, that hold has to be released back to their available balance cleanly and without risking a deadlock with another thread.
- **Atomic High-Contention Bidding:** During the final seconds of a popular listing, dozens or hundreds of bidders can submit requests simultaneously. Each bid has to be validated atomically against the current highest bid plus the minimum increment so two competing threads can never both think they won the top spot.
- **Dynamic Soft-Close Time Extension ("Anti-Sniping"):** Automated sniping bots love submitting bids half a second before the clock hits zero so humans have no time to react. By extending the deadline by two minutes whenever a valid bid lands in the final 60 seconds, the system levels the playing field while still enforcing a hard ceiling so bots cannot keep the auction alive forever.
- **Strict Lifecycle State Machine:** An auction cannot accept bids after settlement or pay out a seller if the reserve price was never reached. Modeling explicit transitions across `Draft -> Active -> Extended -> Settled` or `ReserveNotMet` ensures every state change is predictable and auditable.

---

## 🏛️ Phase 1: Scope & Non-Functional Requirements (NFRs)

### Functional Requirements
Before jumping into classes or locks, lock down the exact user journeys the engine must support so you do not over-engineer features nobody asked for. Sellers need to list items with a starting price, a hidden reserve price (the minimum acceptable sale price), a minimum bid increment, and a scheduled closing time.

Once an auction is active, bidding must be atomic and strictly backed by escrow. Every incoming bid has to meet or exceed `CurrentHighestBid + MinimumIncrement` (or the `StartingPrice` if it is the very first bid), and the bidder must have enough available funds to place into an escrow hold beforehand. Whenever an existing high bidder is outbid by a higher offer, their escrow hold is released immediately so they can spend that money elsewhere.

To keep the closing moments fair, any valid bid arriving within 60 seconds of the current deadline triggers an anti-sniping soft close that pushes the deadline out by 2 minutes. We pair that rule with a hard cap (for example, 30 minutes of total extensions) so a malicious user cannot trap the listing in an infinite extension loop. Finally, when the clock runs out, the engine evaluates the outcome against the reserve price: if `HighestBid >= ReservePrice`, it settles the winning buyer's held funds straight into the seller's available balance; otherwise, it marks the listing as `ReserveNotMet`, releases the top bidder's escrow hold, and returns the item to the seller.

### Non-Functional Requirements
On the non-functional side, correctness under bursty traffic matters far more than raw feature count. The engine must absorb thousands of simultaneous bids per second during the final moments of a viral listing without allowing lost updates, double-spent balances, or circular deadlocks. Because this is a financial ledger, every monetary value must use exact `decimal` arithmetic paired with explicit currency checks—floating-point math is strictly off-limits.

Contention also has to stay isolated. Using a dedicated lock per auction listing ensures that a heated bidding war on a vintage watch never slows down bids arriving for a completely different painting. Finally, in a real production deployment, retried bid submissions carrying the same idempotency key (or transaction ID) must be deduplicated so a transient network blip never double-holds a bidder's funds.

---

## 🏛️ Phase 2: Core Domain Contracts

```csharp
public enum AuctionState
{
    Draft,
    Active,
    Extended,
    Settled,
    ReserveNotMet,
    Cancelled
}

public interface IEscrowService
{
    void Deposit(string bidderId, decimal amount);
    bool HoldFunds(string bidderId, decimal amount);
    void ReleaseHold(string bidderId, decimal amount);
    void SettleFunds(string buyerId, string sellerId, decimal amount);
    decimal GetAvailableBalance(string bidderId);
}

public interface IAuctionNotifier
{
    Task NotifyOutbidAsync(string bidderId, string auctionId, decimal newHighestBid);
    Task NotifyWinnerAsync(string bidderId, string auctionId, decimal winningBid);
}

public interface IAuctionEngine
{
    void RegisterAuction(AuctionListing auction);
    BidResult SubmitBid(string auctionId, string bidderId, decimal bidAmount, DateTimeOffset currentUtc);
    void ConcludeAuction(string auctionId, DateTimeOffset currentUtc);
}
```

---

## 🏛️ Phase 3: Class & State Modeling

### Class Diagram

```mermaid
classDiagram
    class Money {
        +decimal Amount
        +string Currency
        +Add(Money other) Money
        +Subtract(Money other) Money
        +IsGreaterThan(Money other) bool
    }

    class Bid {
        +Guid Id
        +string BidderId
        +Money Amount
        +DateTimeOffset Timestamp
    }

    class AuctionListing {
        +string Id
        +string SellerId
        +string ItemTitle
        +Money StartingPrice
        +Money ReservePrice
        +Money MinIncrement
        +DateTimeOffset EndTime
        +DateTimeOffset HardCeilingEndTime
        +AuctionState State
        +Bid HighestBid
        +object ListingLock
        +PlaceBid(string bidderId, Money amount, DateTimeOffset now) BidResult
        +EvaluateConclusion(DateTimeOffset now)
    }

    class EscrowLedger {
        +decimal AvailableBalance
        +decimal HeldBalance
        +Hold(decimal amount) bool
        +Release(decimal amount)
        +Settle(decimal amount)
    }

    class AuctionEngine {
        -ConcurrentDictionary~string, AuctionListing~ _auctions
        -IEscrowService _escrowService
        -IAuctionNotifier _notifier
        +SubmitBid(string auctionId, string bidderId, decimal amount, DateTimeOffset now) BidResult
        +ConcludeAuction(string auctionId, DateTimeOffset now)
    }

    AuctionListing "1" *-- "0..*" Bid : history
    AuctionListing "1" o-- "0..1" Bid : highestBid
    AuctionListing "1" *-- "3" Money : prices
    AuctionEngine "1" o-- "1..*" AuctionListing : coordinates
    AuctionEngine --> EscrowLedger : manages holds
```

### Auction Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Active : StartAuction(StartTime)
    Active --> Extended : Bid placed within 60s of EndTime
    Extended --> Extended : Another bid placed within 60s of new EndTime
    Active --> Settled : EndTime reached AND HighestBid >= ReservePrice
    Extended --> Settled : Extended EndTime reached AND HighestBid >= ReservePrice
    Active --> ReserveNotMet : EndTime reached AND HighestBid < ReservePrice
    Extended --> ReserveNotMet : Extended EndTime reached AND HighestBid < ReservePrice
    Active --> Cancelled : Seller cancels before bids placed
    Settled --> [*]
    ReserveNotMet --> [*]
    Cancelled --> [*]
```

---

> 💭 **Thinking Out Loud:** "Before I write a single line of locking code, I want to be sure two threads can never hold opposing locks and freeze the auction. Notice I never hold a bidder's escrow lock and an auction's `GateLock` at the same time during the normal path—I pre-authorize funds first, release the escrow lock, grab the `GateLock` purely for the fast in-memory bid comparison, drop it immediately, and only then release the previous bidder's hold and fire async notifications. That way, lock hold times stay in nanoseconds and network I/O can never stall other bidders."

## 🏛️ Phase 4: Patterns & Concurrency Architecture

### 1. Lock Hierarchy & Deadlock Prevention
Circular deadlocks happen when two threads acquire the same pair of resources in opposite orders—for example, Thread A locks the auction listing and then waits for a bidder's escrow account, while Thread B locks that bidder's escrow account and waits for the auction listing. The cleanest way to eliminate that entire class of bug is to never nest those two locks unnecessarily and to enforce a strict, one-way workflow across every bid attempt.

When a bid arrives, the engine first acts like the Sotheby's cashier desk: it calls `HoldFunds` to reserve the incoming bidder's cash inside their personal escrow lock, and that escrow lock is immediately released before the engine moves on. Next, the thread enters the listing's per-auction `GateLock`, where it performs only fast in-memory checks and swaps `HighestBid` if the offer is valid. If the bid is rejected (for instance, because another bidder beat it to the gate) or throws an unexpected exception, a `try / finally` rollback guarantees the incoming bidder's hold is released immediately. Once the `GateLock` exits, the thread releases the *previous* highest bidder's escrow hold and dispatches any asynchronous outbid notification strictly outside the lock so slow network I/O never blocks other bidders waiting at the gate.

```mermaid
sequenceDiagram
    actor Bidder as "👤 New Bidder"
    participant Engine as "⚙️ AuctionEngine"
    participant Escrow as "🏦 EscrowService"
    participant Listing as "🔨 AuctionListing (GateLock)"
    participant Notifier as "📢 Outbid Notifier"

    Bidder->>Engine: SubmitBidAsync(auctionId, bidderId, amount)
    Engine->>Escrow: HoldFunds(newBidder, amount)
    Note over Escrow: Acquires & releases NewBidder lock
    Escrow-->>Engine: Hold confirmed

    Engine->>Listing: lock(GateLock)
    Listing->>Listing: Validate state, deadline, min increment
    alt Bid Accepted
        Listing-->>Engine: Swap HighestBid & extend if <= 60s
        Note over Listing: unlock(GateLock)
        Engine->>Escrow: ReleaseHold(prevBidder, prevAmount)
        Engine-->>Notifier: NotifyOutbidAsync(prevBidder) [outside lock]
    else Bid Rejected or Exception
        Note over Listing: unlock(GateLock)
        Engine->>Escrow: ReleaseHold(newBidder, amount) [try/finally rollback]
    end
```

### 2. Anti-Sniping Soft-Close Extension Invariant
Last-second sniping bots exploit network latency by submitting bids at `T - 0.5s`, leaving human bidders zero opportunity to counter. Our soft-close rule handles this cleanly inside `GateLock`: whenever a valid bid arrives with 60 seconds or less remaining (`EndTime - now <= 60 seconds`), the engine computes a prospective deadline of `now + 120 seconds`, keeps whichever time is later, and transitions the listing state to `AuctionState.Extended`.

Left unchecked, however, that rule creates a new attack vector: two colluding bot accounts could ping-pong minimum-increment bids every 59 seconds to hold an auction open indefinitely and exhaust server resources. To prevent infinite extensions, every listing stores an immutable `HardCeilingEndTime = OriginalEndTime + MaxExtensionDuration` (defaulting to 30 minutes). Each extension is clamped to `HardCeilingEndTime`, guaranteeing that every auction terminates in bounded time even under adversarial bot activity.

---

## 🏛️ Phase 5: Idiomatic Production Implementations

### Primary: Production C# (.NET 8/9)

```csharp
using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Threading.Tasks;

namespace OnlineAuction.Engine;

public enum AuctionState
{
    Draft,
    Active,
    Extended,
    Settled,
    ReserveNotMet,
    Cancelled
}

public readonly record struct Money(decimal Amount, string Currency)
{
    public static Money Usd(decimal amount) => new(amount, "USD");

    public static Money operator +(Money a, Money b)
    {
        ValidateCurrency(a, b);
        return new Money(a.Amount + b.Amount, a.Currency);
    }

    public static Money operator -(Money a, Money b)
    {
        ValidateCurrency(a, b);
        return new Money(a.Amount - b.Amount, a.Currency);
    }

    public static bool operator >(Money a, Money b)
    {
        ValidateCurrency(a, b);
        return a.Amount > b.Amount;
    }

    public static bool operator <(Money a, Money b)
    {
        ValidateCurrency(a, b);
        return a.Amount < b.Amount;
    }

    public static bool operator >=(Money a, Money b)
    {
        ValidateCurrency(a, b);
        return a.Amount >= b.Amount;
    }

    public static bool operator <=(Money a, Money b)
    {
        ValidateCurrency(a, b);
        return a.Amount <= b.Amount;
    }

    private static void ValidateCurrency(Money a, Money b)
    {
        if (!string.Equals(a.Currency, b.Currency, StringComparison.OrdinalIgnoreCase))
            throw new InvalidOperationException($"Currency mismatch: {a.Currency} vs {b.Currency}");
    }
}

public sealed record Bid(
    Guid Id,
    string BidderId,
    Money Amount,
    DateTimeOffset Timestamp);

public sealed record BidResult(bool IsSuccess, string? Error, Bid? AcceptedBid);

public sealed class AuctionListing
{
    public string Id { get; }
    public string SellerId { get; }
    public string ItemTitle { get; }
    public Money StartingPrice { get; }
    public Money ReservePrice { get; }
    public Money MinIncrement { get; }
    public DateTimeOffset EndTime { get; private set; }
    public DateTimeOffset HardCeilingEndTime { get; }
    public AuctionState State { get; private set; }
    public Bid? HighestBid { get; private set; }
    public object GateLock { get; } = new();

    private static readonly TimeSpan AntiSnipeThreshold = TimeSpan.FromSeconds(60);
    private static readonly TimeSpan AntiSnipeExtension = TimeSpan.FromMinutes(2);

    public AuctionListing(
        string id,
        string sellerId,
        string itemTitle,
        Money startingPrice,
        Money reservePrice,
        Money minIncrement,
        DateTimeOffset endTime,
        TimeSpan? maxExtension = null)
    {
        Id = id;
        SellerId = sellerId;
        ItemTitle = itemTitle;
        StartingPrice = startingPrice;
        ReservePrice = reservePrice;
        MinIncrement = minIncrement;
        EndTime = endTime;
        HardCeilingEndTime = endTime + (maxExtension ?? TimeSpan.FromMinutes(30));
        State = AuctionState.Active;
    }

    public BidResult PlaceBid(string bidderId, Money amount, DateTimeOffset now)
    {
        if (State != AuctionState.Active && State != AuctionState.Extended)
            return new BidResult(false, $"Auction is not active. Current state: {State}", null);

        if (now >= EndTime)
        {
            EvaluateConclusion(now);
            return new BidResult(false, "Auction has already closed.", null);
        }

        // Determine minimum required bid
        Money requiredMinimum = HighestBid == null 
            ? StartingPrice 
            : HighestBid.Amount + MinIncrement;

        if (amount < requiredMinimum)
            return new BidResult(false, $"Bid of {amount.Amount} is below required minimum of {requiredMinimum.Amount}", null);

        if (HighestBid != null && HighestBid.BidderId == bidderId)
            return new BidResult(false, "You are already the highest bidder.", null);

        // Anti-Sniping soft-close dynamic extension
        if (EndTime - now <= AntiSnipeThreshold)
        {
            var prospectiveEnd = now + AntiSnipeExtension;
            EndTime = prospectiveEnd > HardCeilingEndTime ? HardCeilingEndTime : prospectiveEnd;
            State = AuctionState.Extended;
        }

        var newBid = new Bid(Guid.NewGuid(), bidderId, amount, now);
        HighestBid = newBid;
        return new BidResult(true, null, newBid);
    }

    public void EvaluateConclusion(DateTimeOffset now)
    {
        if (now < EndTime) return;

        if (HighestBid != null && HighestBid.Amount >= ReservePrice)
        {
            State = AuctionState.Settled;
        }
        else
        {
            State = AuctionState.ReserveNotMet;
        }
    }
}

public interface IEscrowService
{
    void Deposit(string bidderId, decimal amount);
    bool HoldFunds(string bidderId, decimal amount);
    void ReleaseHold(string bidderId, decimal amount);
    void SettleFunds(string buyerId, string sellerId, decimal amount);
    decimal GetAvailableBalance(string bidderId);
}

public sealed class InMemoryEscrowService : IEscrowService
{
    private class Account
    {
        public decimal Available;
        public decimal Held;
        public readonly object Lock = new();
    }

    private readonly ConcurrentDictionary<string, Account> _accounts = new();

    private Account GetAccount(string userId) =>
        _accounts.GetOrAdd(userId, _ => new Account());

    public void Deposit(string bidderId, decimal amount)
    {
        var acc = GetAccount(bidderId);
        lock (acc.Lock)
        {
            acc.Available += amount;
        }
    }

    public bool HoldFunds(string bidderId, decimal amount)
    {
        var acc = GetAccount(bidderId);
        lock (acc.Lock)
        {
            if (acc.Available < amount) return false;
            acc.Available -= amount;
            acc.Held += amount;
            return true;
        }
    }

    public void ReleaseHold(string bidderId, decimal amount)
    {
        var acc = GetAccount(bidderId);
        lock (acc.Lock)
        {
            acc.Held -= amount;
            acc.Available += amount;
        }
    }

    public void SettleFunds(string buyerId, string sellerId, decimal amount)
    {
        var buyer = GetAccount(buyerId);
        var seller = GetAccount(sellerId);

        // Acquire both account locks in deterministic ID order rather than
        // releasing buyer before locking seller. That keeps the debit + credit
        // strictly atomic (no transient window where total money dips) while
        // preventing circular deadlocks if two users settle opposite auctions at once.
        var firstLock = string.CompareOrdinal(buyerId, sellerId) <= 0 ? buyer.Lock : seller.Lock;
        var secondLock = ReferenceEquals(firstLock, buyer.Lock) ? seller.Lock : buyer.Lock;

        lock (firstLock)
        {
            lock (secondLock)
            {
                buyer.Held -= amount;
                seller.Available += amount;
            }
        }
    }

    public decimal GetAvailableBalance(string bidderId)
    {
        var acc = GetAccount(bidderId);
        lock (acc.Lock)
        {
            return acc.Available;
        }
    }
}

public interface IAuctionNotifier
{
    Task NotifyOutbidAsync(string bidderId, string auctionId, decimal newHighestBid);
    Task NotifyWinnerAsync(string bidderId, string auctionId, decimal winningBid);
}

public sealed class ConsoleAuctionNotifier : IAuctionNotifier
{
    public Task NotifyOutbidAsync(string bidderId, string auctionId, decimal newHighestBid)
    {
        Console.WriteLine($"   📢 [ALERT] Bidder '{bidderId}' outbid on Auction '{auctionId}'. New highest: ${newHighestBid}");
        return Task.CompletedTask;
    }

    public Task NotifyWinnerAsync(string bidderId, string auctionId, decimal winningBid)
    {
        Console.WriteLine($"   🏆 [WINNER] Bidder '{bidderId}' WON Auction '{auctionId}' at ${winningBid}!");
        return Task.CompletedTask;
    }
}

public sealed class AuctionEngine
{
    private readonly ConcurrentDictionary<string, AuctionListing> _auctions = new();
    private readonly IEscrowService _escrow;
    private readonly IAuctionNotifier _notifier;

    public AuctionEngine(IEscrowService escrow, IAuctionNotifier notifier)
    {
        _escrow = escrow;
        _notifier = notifier;
    }

    public void RegisterAuction(AuctionListing auction)
    {
        _auctions[auction.Id] = auction;
    }

    public async Task<BidResult> SubmitBidAsync(string auctionId, string bidderId, Money amount, DateTimeOffset now)
    {
        if (!_auctions.TryGetValue(auctionId, out var auction))
            return new BidResult(false, "Auction not found.", null);

        // 1. Pre-authorize funds in escrow
        if (!_escrow.HoldFunds(bidderId, amount.Amount))
            return new BidResult(false, $"Insufficient funds. Available balance: ${_escrow.GetAvailableBalance(bidderId)}", null);

        Bid? previousHighestBid = null;
        BidResult bidResult;
        bool bidCommitted = false;

        // 2. Acquire listing lock inside try/finally so any failure or unexpected
        // exception (such as a currency mismatch) guarantees escrow rollback.
        try
        {
            lock (auction.GateLock)
            {
                previousHighestBid = auction.HighestBid;
                bidResult = auction.PlaceBid(bidderId, amount, now);
                bidCommitted = bidResult.IsSuccess;
            }
        }
        finally
        {
            if (!bidCommitted)
            {
                // Always release the incoming bidder's hold if the bid did not commit.
                _escrow.ReleaseHold(bidderId, amount.Amount);
            }
        }

        if (!bidResult.IsSuccess)
            return bidResult;

        // 3. Post-bid: Release previous bidder's escrow and fire async notification
        // strictly outside GateLock. Holding a lock across network I/O (or awaiting
        // inside a lock) would stall every other concurrent bidder on this listing.
        if (previousHighestBid != null)
        {
            _escrow.ReleaseHold(previousHighestBid.BidderId, previousHighestBid.Amount.Amount);
            await _notifier.NotifyOutbidAsync(previousHighestBid.BidderId, auctionId, amount.Amount);
        }

        return bidResult;
    }

    public async Task ConcludeAuctionAsync(string auctionId, DateTimeOffset now)
    {
        if (!_auctions.TryGetValue(auctionId, out var auction)) return;

        lock (auction.GateLock)
        {
            auction.EvaluateConclusion(now);
        }

        if (auction.State == AuctionState.Settled && auction.HighestBid != null)
        {
            _escrow.SettleFunds(auction.HighestBid.BidderId, auction.SellerId, auction.HighestBid.Amount.Amount);
            await _notifier.NotifyWinnerAsync(auction.HighestBid.BidderId, auction.Id, auction.HighestBid.Amount.Amount);
        }
        else if (auction.State == AuctionState.ReserveNotMet && auction.HighestBid != null)
        {
            _escrow.ReleaseHold(auction.HighestBid.BidderId, auction.HighestBid.Amount.Amount);
            Console.WriteLine($"   ⚠️ Auction '{auction.Id}' closed. Reserve price was not met. Held funds returned.");
        }
    }
}

public static class Program
{
    public static async Task Main()
    {
        Console.WriteLine("=== 🔨 HIGH-PERFORMANCE REAL-TIME AUCTION SYSTEM ===\n");

        var escrow = new InMemoryEscrowService();
        var notifier = new ConsoleAuctionNotifier();
        var engine = new AuctionEngine(escrow, notifier);

        // Pre-fund bidder balances
        escrow.Deposit("alice", 5000m);
        escrow.Deposit("bob", 7000m);
        escrow.Deposit("carol", 10000m);

        var now = DateTimeOffset.UtcNow;
        var auction = new AuctionListing(
            id: "AUC-ROLEX-01",
            sellerId: "seller_john",
            itemTitle: "1968 Vintage Rolex Submariner",
            startingPrice: Money.Usd(1000m),
            reservePrice: Money.Usd(2500m),
            minIncrement: Money.Usd(100m),
            endTime: now.AddSeconds(30) // Closes in 30 seconds
        );
        engine.RegisterAuction(auction);

        // 1. Alice bids $1,200
        Console.WriteLine("1. Alice bids $1,200:");
        var r1 = await engine.SubmitBidAsync(auction.Id, "alice", Money.Usd(1200m), now.AddSeconds(5));
        Console.WriteLine($"   Success: {r1.IsSuccess}, Highest: ${auction.HighestBid?.Amount.Amount}\n");

        // 2. Bob outbids with $1,500 -> Alice outbid alert & escrow hold released
        Console.WriteLine("2. Bob outbids Alice with $1,500:");
        var r2 = await engine.SubmitBidAsync(auction.Id, "bob", Money.Usd(1500m), now.AddSeconds(10));
        Console.WriteLine($"   Success: {r2.IsSuccess}, Highest: ${auction.HighestBid?.Amount.Amount}\n");

        // 3. Sniper Bid: Carol bids $3,000 at T-10s -> Triggers Anti-Sniping 2-minute dynamic extension
        Console.WriteLine("3. Carol bids $3,000 at T-10 seconds (Anti-sniping trigger):");
        var r3 = await engine.SubmitBidAsync(auction.Id, "carol", Money.Usd(3000m), now.AddSeconds(20));
        Console.WriteLine($"   Success: {r3.IsSuccess}, New State: {auction.State}, New EndTime: {auction.EndTime:HH:mm:ss}\n");

        // 4. Invalid Bid: Alice tries to bid $3,050 (requires $3,100 minimum)
        Console.WriteLine("4. Alice attempts invalid bid of $3,050 (Below minimum increment):");
        var r4 = await engine.SubmitBidAsync(auction.Id, "alice", Money.Usd(3050m), now.AddSeconds(25));
        Console.WriteLine($"   Success: {r4.IsSuccess}, Error: '{r4.Error}'\n");

        // 5. Conclude auction and settle funds
        Console.WriteLine("5. Concluding auction after deadline...");
        await engine.ConcludeAuctionAsync(auction.Id, auction.EndTime.AddSeconds(1));

        Console.WriteLine($"\nFinal Balances:");
        Console.WriteLine($"   Alice Available: ${escrow.GetAvailableBalance("alice")}");
        Console.WriteLine($"   Bob Available:   ${escrow.GetAvailableBalance("bob")}");
        Console.WriteLine($"   Carol Available: ${escrow.GetAvailableBalance("carol")}");
        Console.WriteLine($"   Seller Available:${escrow.GetAvailableBalance("seller_john")}");

        Console.WriteLine("\n=== Auction System Execution & Financial Ledger Verified! ===");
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
from datetime import datetime, timezone, timedelta
from typing import Dict, Optional


class AuctionState(Enum):
    DRAFT = auto()
    ACTIVE = auto()
    EXTENDED = auto()
    SETTLED = auto()
    RESERVE_NOT_MET = auto()
    CANCELLED = auto()


@dataclass(frozen=True)
class Money:
    amount: Decimal
    currency: str = "USD"

    def __add__(self, other: Money) -> Money:
        self._validate_currency(other)
        return Money(self.amount + other.amount, self.currency)

    def __sub__(self, other: Money) -> Money:
        self._validate_currency(other)
        return Money(self.amount - other.amount, self.currency)

    def __lt__(self, other: Money) -> bool:
        self._validate_currency(other)
        return self.amount < other.amount

    def __ge__(self, other: Money) -> bool:
        self._validate_currency(other)
        return self.amount >= other.amount

    def _validate_currency(self, other: Money) -> None:
        if self.currency != other.currency:
            raise ValueError(f"Currency mismatch: {self.currency} vs {other.currency}")


@dataclass(frozen=True)
class Bid:
    id: uuid.UUID
    bidder_id: str
    amount: Money
    timestamp: datetime


@dataclass
class BidResult:
    is_success: bool
    error: Optional[str] = None
    accepted_bid: Optional[Bid] = None


class AuctionListing:
    ANTI_SNIPE_THRESHOLD = timedelta(seconds=60)
    ANTI_SNIPE_EXTENSION = timedelta(minutes=2)

    def __init__(
        self,
        listing_id: str,
        seller_id: str,
        item_title: str,
        starting_price: Money,
        reserve_price: Money,
        min_increment: Money,
        end_time: datetime,
        max_extension: timedelta = timedelta(minutes=30)
    ):
        self.id = listing_id
        self.seller_id = seller_id
        self.item_title = item_title
        self.starting_price = starting_price
        self.reserve_price = reserve_price
        self.min_increment = min_increment
        self.end_time = end_time
        self.hard_ceiling_end_time = end_time + max_extension
        self.state = AuctionState.ACTIVE
        self.highest_bid: Optional[Bid] = None
        self.lock = threading.Lock()

    def place_bid(self, bidder_id: str, amount: Money, now: datetime) -> BidResult:
        if self.state not in (AuctionState.ACTIVE, AuctionState.EXTENDED):
            return BidResult(False, f"Auction not active. State: {self.state}")

        if now >= self.end_time:
            self.evaluate_conclusion(now)
            return BidResult(False, "Auction has already closed.")

        required_minimum = (
            self.starting_price if self.highest_bid is None
            else self.highest_bid.amount + self.min_increment
        )

        if amount < required_minimum:
            return BidResult(False, f"Bid of {amount.amount} below minimum {required_minimum.amount}")

        if self.highest_bid and self.highest_bid.bidder_id == bidder_id:
            return BidResult(False, "Already the highest bidder.")

        # Anti-sniping dynamic extension check
        if self.end_time - now <= self.ANTI_SNIPE_THRESHOLD:
            prospective = now + self.ANTI_SNIPE_EXTENSION
            self.end_time = min(prospective, self.hard_ceiling_end_time)
            self.state = AuctionState.EXTENDED

        new_bid = Bid(uuid.uuid4(), bidder_id, amount, now)
        self.highest_bid = new_bid
        return BidResult(True, accepted_bid=new_bid)

    def evaluate_conclusion(self, now: datetime) -> None:
        if now < self.end_time:
            return

        if self.highest_bid and self.highest_bid.amount >= self.reserve_price:
            self.state = AuctionState.SETTLED
        else:
            self.state = AuctionState.RESERVE_NOT_MET


class EscrowService:
    def __init__(self):
        self._available: Dict[str, Decimal] = {}
        self._held: Dict[str, Decimal] = {}
        self._lock = threading.Lock()

    def deposit(self, user_id: str, amount: Decimal) -> None:
        with self._lock:
            self._available[user_id] = self._available.get(user_id, Decimal("0")) + amount

    def hold_funds(self, user_id: str, amount: Decimal) -> bool:
        with self._lock:
            avail = self._available.get(user_id, Decimal("0"))
            if avail < amount:
                return False
            self._available[user_id] = avail - amount
            self._held[user_id] = self._held.get(user_id, Decimal("0")) + amount
            return True

    def release_hold(self, user_id: str, amount: Decimal) -> None:
        with self._lock:
            self._held[user_id] = self._held.get(user_id, Decimal("0")) - amount
            self._available[user_id] = self._available.get(user_id, Decimal("0")) + amount

    def settle_funds(self, buyer_id: str, seller_id: str, amount: Decimal) -> None:
        # Single service lock keeps the buyer debit and seller credit atomic;
        # if split into per-account locks, acquire them in sorted user_id order
        # to preserve atomicity without risking circular deadlocks.
        with self._lock:
            self._held[buyer_id] = self._held.get(buyer_id, Decimal("0")) - amount
            self._available[seller_id] = self._available.get(seller_id, Decimal("0")) + amount

    def get_available(self, user_id: str) -> Decimal:
        with self._lock:
            return self._available.get(user_id, Decimal("0"))


class AuctionEngine:
    def __init__(self, escrow: EscrowService):
        self._escrow = escrow
        self._auctions: Dict[str, AuctionListing] = {}

    def register_auction(self, auction: AuctionListing) -> None:
        self._auctions[auction.id] = auction

    def submit_bid(self, auction_id: str, bidder_id: str, amount: Money, now: datetime) -> BidResult:
        auction = self._auctions.get(auction_id)
        if not auction:
            return BidResult(False, "Auction not found.")

        # 1. Escrow Pre-authorization
        if not self._escrow.hold_funds(bidder_id, amount.amount):
            return BidResult(False, f"Insufficient funds. Balance: {self._escrow.get_available(bidder_id)}")

        # 2. Per-auction lock guarded by try/finally so any failure or unexpected
        # exception (e.g., currency mismatch) always rolls back the escrow hold.
        bid_committed = False
        try:
            with auction.lock:
                prev_bid = auction.highest_bid
                result = auction.place_bid(bidder_id, amount, now)
                bid_committed = result.is_success
        finally:
            if not bid_committed:
                self._escrow.release_hold(bidder_id, amount.amount)

        if not result.is_success:
            return result

        # 3. Post-bid release and notification run strictly outside auction.lock
        # so slow downstream I/O never stalls other bidders competing at the gate.
        if prev_bid:
            self._escrow.release_hold(prev_bid.bidder_id, prev_bid.amount.amount)
            print(f"   📢 [ALERT] Bidder '{prev_bid.bidder_id}' outbid! New highest: ${amount.amount}")

        return result

    def conclude_auction(self, auction_id: str, now: datetime) -> None:
        auction = self._auctions.get(auction_id)
        if not auction:
            return

        with auction.lock:
            auction.evaluate_conclusion(now)

        if auction.state == AuctionState.SETTLED and auction.highest_bid:
            self._escrow.settle_funds(auction.highest_bid.bidder_id, auction.seller_id, auction.highest_bid.amount.amount)
            print(f"   🏆 [WINNER] '{auction.highest_bid.bidder_id}' won auction '{auction.id}' at ${auction.highest_bid.amount.amount}")
        elif auction.state == AuctionState.RESERVE_NOT_MET and auction.highest_bid:
            self._escrow.release_hold(auction.highest_bid.bidder_id, auction.highest_bid.amount.amount)
            print(f"   ⚠️ Reserve price not met. Escrow returned to '{auction.highest_bid.bidder_id}'.")


# Verification Driver
if __name__ == "__main__":
    print("=== 🔨 PYTHON AUCTION SYSTEM VERIFICATION ===")
    escrow = EscrowService()
    engine = AuctionEngine(escrow)

    escrow.deposit("alice", Decimal("5000"))
    escrow.deposit("bob", Decimal("7000"))

    now = datetime.now(timezone.utc)
    auction = AuctionListing(
        listing_id="AUC-ART-01",
        seller_id="gallery",
        item_title="Modern Art Canvas",
        starting_price=Money(Decimal("1000")),
        reserve_price=Money(Decimal("2000")),
        min_increment=Money(Decimal("100")),
        end_time=now + timedelta(seconds=30)
    )
    engine.register_auction(auction)

    # 1. Alice bids $1200
    res1 = engine.submit_bid(auction.id, "alice", Money(Decimal("1200")), now + timedelta(seconds=5))
    print(f"Alice Bid: {res1.is_success}, Current High: ${auction.highest_bid.amount.amount}")

    # 2. Bob bids $2200 (Meets reserve and triggers anti-sniping extension)
    res2 = engine.submit_bid(auction.id, "bob", Money(Decimal("2200")), now + timedelta(seconds=20))
    print(f"Bob Bid: {res2.is_success}, State: {auction.state}, Current High: ${auction.highest_bid.amount.amount}")

    # 3. Conclude after extended end time
    engine.conclude_auction(auction.id, auction.end_time + timedelta(seconds=1))
    print(f"Final Seller Balance: ${escrow.get_available('gallery')}")
    print(f"Final Alice Balance:  ${escrow.get_available('alice')}")
```

---

> 💭 **Thinking Out Loud:** "In the final five minutes of a Staff LLD interview, I want to prove that these domain contracts extend cleanly without cracking open `AuctionListing`. Because escrow holds, bid validation, and notifications are decoupled behind interfaces, we can layer eBay-style proxy bidding on top or replace in-memory locks with a single-threaded actor mailbox per listing as soon as traffic scales past one machine."

## 🏛️ Phase 6: Extensibility Drill & Edge Cases

### Edge Cases Matrix

| Edge Case | Failure Mode | Defensive Architectural Handling |
| :--- | :--- | :--- |
| **Simultaneous Last-Second Bids** | Race condition; both see the same highest bid and overwrite each other. | Lock acquisition ordering: Escrow hold -> `AuctionListing.GateLock`. Only the first thread through the gate succeeds; the second sees the newly updated `HighestBid` and fails gracefully. |
| **Anti-Sniping Infinite Extension Attack** | Two bot accounts collude to ping-pong bids every 59 seconds to keep auction open forever. | `HardCeilingEndTime = OriginalEndTime + MaxDuration` clamps the extension. Once the hard ceiling is reached, extensions are disabled. |
| **Bidder Funds Insufficient at Settlement** | Bidder spends money on another item before the auction concludes. | Escrow Pre-Authorization: The full bid amount is immediately transferred from `AvailableBalance` to `HeldBalance` upon placing the bid. |
| **Network Failure during Placement** | Failure occurs after escrow hold is reserved but before bid is committed. | Wrapped in `try / finally`: if `PlaceBid` returns failure or throws, `ReleaseHold` executes immediately. |
| **Auction Concluded during In-Flight Bid** | Bid arrives while `ConcludeAuction` is executing. | `GateLock` protects both `PlaceBid` and `EvaluateConclusion`. Once `EvaluateConclusion` sets state to `Settled`, subsequent bids reject with `Auction is not active`. |

### Architectural Extensions
1. **Proxy Bidding (eBay Style):** Instead of requiring buyers to watch the screen and click repeatedly, a proxy bidder registers a private maximum ceiling (for example, $5,000) backed by an escrow hold up to that limit. Whenever another participant submits a competing offer, the engine runs inside the same `GateLock` and automatically places the smallest valid counter-bid (`competitorBid + minIncrement`) on the proxy bidder's behalf until the competitor gives up or the ceiling is exhausted. Because the proxy bidder's ceiling stays hidden, sellers still receive fair market discovery while buyers never overpay.
2. **Distributed Redis RedLock & Actor Mailboxes:** A single-node `GateLock` works great up to a few thousand bids per second, but viral drops attracting 10,000+ concurrent requests across multiple API servers require distributed coordination. The cleanest evolution is to route every bid for a given `auctionId` into a dedicated single-threaded actor mailbox (using Akka.NET or Microsoft Orleans) or execute validation atomically inside a Redis Lua script. Both designs eliminate distributed lock contention by serializing all mutations for one listing in order, while keeping different auctions scaling horizontally across the cluster.
