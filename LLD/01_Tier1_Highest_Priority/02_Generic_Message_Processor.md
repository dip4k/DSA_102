# 02. Generic Message Processor — Advanced LLD (Azure + C# Generics & Python)

## 📌 Context & Problem Statement

This guide walks through the **full production-grade design** of a Generic Message Processor.
It is a classic senior-engineer interview problem—especially in .NET and cloud-native roles—because it
tests **multiple architectural skills simultaneously**.

> **Everyday Analogy — Airport Baggage & Postal Sorting Hub:**
> Think of a Generic Message Processor like an **automated airport baggage and customs hub** (or a regional postal sorting center). Every suitcase carries a uniform **tracking barcode** (`CorrelationId`) that ties all bags from the same passenger trip together, plus a **stamped sequence ticket** (`SequenceNumber`) showing which bag must clear inspection first. Instead of every customs officer inventing their own desk rules, every suitcase moves down the same **standardized inspection lanes** (the middleware pipeline: logging tagger -> sequence checkpoint -> customs stamp). Finally, before releasing a suitcase to the next carrier, the clerk records the handoff in a **signed receipt ledger** (the Outbox Pattern) inside the same logbook update so a power flicker never leaves a bag double-charged or silently lost.

| Concept | Covered Here |
|---|---|
| Generics + Interfaces | `BaseMessage<TBody>`, `IMessageHandler<in TMessage>` |
| Polymorphism | Multiple message types sharing a common envelope |
| Correlation & Tracing | End-to-end `CorrelationId` propagation across services |
| Ordered Processing | Status-driven state machine with idempotency |
| Pipeline Pattern | Pre/post-processing middleware per handler |
| Outbox Pattern | Guaranteed downstream integration calls on success |
| Open/Closed Principle | Zero-touch dispatcher when adding new message types |
| Resilience | Dead-letter queue (DLQ), deferral, retries, and poison-message protection |

> **Business scenario used throughout:** An **Order Management System** that receives different
> event types (`OrderPlaced`, `OrderConfirmed`, `OrderShipped`, `OrderCancelled`) sharing a common
> base envelope. The processor must handle them in the correct business-status order and invoke
> downstream integrations (payment gateway, notification service, warehouse API) **reliably**
> when processing succeeds.

### Scope & Non-Functional Requirements (Phase 1)

Before writing contracts, lock in the functional boundaries and system constraints so every design choice has a clear reason:

- **Core Functional Use Cases:**
  1. **Polymorphic Ingestion & Routing:** Deserialize and route strongly-typed order events (`OrderPlaced`, `OrderConfirmed`, `OrderShipped`, `OrderCancelled`) through a single generic dispatcher.
  2. **Ordered, Idempotent Processing:** Enforce per-`CorrelationId` state-machine ordering—process valid next steps, idempotently skip duplicates, defer out-of-order arrivals, and dead-letter illegal transitions from terminal states.
  3. **Transactional Outbox:** Record downstream integration calls (Payment, Warehouse, Notification) in the same database transaction as the order update so retries never cause duplicate side effects.
  4. **Extensible Pipeline:** Support cross-cutting middleware (correlation logging, ordering guard, outbox publishing) and zero-touch registration when new message types are added.
- **Non-Functional Requirements (NFRs):**
  - **Concurrency & Thread Safety:** Multiple worker replicas or threads may receive events for the same `CorrelationId` simultaneously. A per-correlation distributed lock (Redis `SET NX` with lease TTL in C#, `threading.RLock` in Python) prevents check-then-act race conditions.
  - **Throughput & Latency:** The hot-path ordering check must complete in under 5 ms (`O(1)` Redis lookup) to sustain 10,000+ messages/sec across scaled workers.
  - **Memory & TTL Bounds:** Ephemeral correlation state in Redis expires via a 7-day `AbsoluteExpirationRelativeToNow` TTL so finished flows self-evict. Out-of-order messages are parked via broker deferral rather than held in worker RAM.
  - **Reliability:** At-least-once broker delivery combined with idempotent handlers and the Outbox Pattern guarantees zero lost or duplicated downstream calls.

### Architecture Class Diagram (Phase 3)

The diagram below maps how the core contracts collaborate across the ingestion pipeline:

```mermaid
classDiagram
    class IMessage {
        <<interface>>
        +Guid MessageId
        +Guid CorrelationId
        +int SequenceNumber
        +string MessageType
        +DateTimeOffset CreatedAt
    }

    class BaseMessage~TBody~ {
        <<abstract>>
        +TBody Body
    }

    class IMessageHandler~in TMessage~ {
        <<interface>>
        +HandleAsync(TMessage message, CancellationToken ct) Task
    }

    class IMessageMiddleware {
        <<interface>>
        +InvokeAsync(IMessage message, MessageHandlerDelegate next, CancellationToken ct) Task
    }

    class IOrderGuard {
        <<interface>>
        +CanProcessAsync(IMessage message, CancellationToken ct) Task~OrderGuardDecision~
        +MarkProcessedAsync(IMessage message, CancellationToken ct) Task
    }

    class IOutboxService {
        <<interface>>
        +EnqueueAsync(Guid correlationId, OutboxEntry entry, CancellationToken ct) Task
        +PublishPendingAsync(Guid correlationId, CancellationToken ct) Task
    }

    class IMessageDispatcher {
        <<interface>>
        +DispatchAsync(string messageType, string jsonPayload, CancellationToken ct) Task
    }

    IMessage <|.. BaseMessage~TBody~ : implements
    IMessageDispatcher --> IMessageMiddleware : runs pipeline
    IMessageDispatcher --> IMessageHandler~in TMessage~ : invokes
    IMessageMiddleware --> IOrderGuard : OrderGuardMiddleware
    IMessageMiddleware --> IOutboxService : OutboxMiddleware
    IMessageHandler~in TMessage~ ..> BaseMessage~TBody~ : handles
    IMessageHandler~in TMessage~ --> IOutboxService : enqueues entries
```

---

## 1. Core Contracts — The Base Message Type

All messages share a **rich base interface** that carries correlation and ordering metadata.
Separating the routing envelope from the domain payload ensures infrastructure components
never need to inspect business-specific fields.

```csharp
using System;

// Base marker interface for all messages flowing through the processor
public interface IMessage
{
    /// <summary>Unique ID for THIS specific message envelope (used for deduplication).</summary>
    Guid MessageId { get; }

    /// <summary>
    /// Ties all messages in ONE business transaction together.
    /// For example, all events for Order #42 share the same CorrelationId.
    /// </summary>
    Guid CorrelationId { get; }

    /// <summary>
    /// Logical ordering token within the correlation group.
    /// Lower value means it must be processed first, detecting out-of-order delivery.
    /// </summary>
    int SequenceNumber { get; }

    /// <summary>Discriminator string used by the dispatcher registry.</summary>
    string MessageType { get; }

    DateTimeOffset CreatedAt { get; }
}

// Typed base record with a strongly-typed domain payload
public abstract record BaseMessage<TBody> : IMessage
{
    public Guid MessageId { get; init; } = Guid.NewGuid();
    public Guid CorrelationId { get; init; }
    public int SequenceNumber { get; init; }
    public DateTimeOffset CreatedAt { get; init; } = DateTimeOffset.UtcNow;
    public abstract string MessageType { get; }
    public TBody Body { get; init; } = default!;
}
```

### Why a generic `BaseMessage<TBody>`?

> **Interviewer:** *"Why not just put all fields directly on each concrete record?"*  
> **You:** "Using `BaseMessage<TBody>` gives us **three wins simultaneously**:
> 1. Every message is **guaranteed** to carry `CorrelationId` and `SequenceNumber`—no handler
>    author can accidentally omit them.
> 2. The `Body` is **strongly typed**—`OrderPlacedMessage.Body` is `OrderCorrelationContext`, so
>    handlers never cast or rely on `dynamic`.
> 3. The dispatcher operates on the `IMessage` abstraction for routing and middleware, avoiding
>    reflection on the payload."

---

## 2. Concrete Message Types (Same Base, Different Behavior)

All order events share `OrderCorrelationContext` as their body, enriched with event-specific
properties per status:

```csharp
// Shared context traveling with every order message
public record OrderCorrelationContext
{
    public Guid OrderId { get; init; }
    public string CustomerId { get; init; } = string.Empty;
    public decimal TotalAmount { get; init; }
    public string Currency { get; init; } = "INR";
}

// Concrete message types
public record OrderPlacedMessage : BaseMessage<OrderCorrelationContext>
{
    public override string MessageType => "order.placed";      // sequence: 10
}

public record OrderConfirmedMessage : BaseMessage<OrderCorrelationContext>
{
    public override string MessageType => "order.confirmed";   // sequence: 20
    public string ConfirmedBy { get; init; } = string.Empty;
}

public record OrderShippedMessage : BaseMessage<OrderCorrelationContext>
{
    public override string MessageType => "order.shipped";     // sequence: 30
    public string TrackingId { get; init; } = string.Empty;
    public string Carrier { get; init; } = string.Empty;
}

public record OrderCancelledMessage : BaseMessage<OrderCorrelationContext>
{
    public override string MessageType => "order.cancelled";   // sequence: 99 (terminal)
    public string Reason { get; init; } = string.Empty;
}
```

---

## 3. Message Ordering — Status-Driven Sequencing

### The Problem
Distributed queues such as Azure Service Bus **do not guarantee strict ordering** across consumers
unless you enable **Session-enabled queues with `SessionId = CorrelationId`**. Even with sessions,
upstream network retries or parallel producers can cause a message to arrive out of order.
We therefore need an application-level ordering guard.

### Order Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> Placed : "📦 order.placed (seq 10)"
    Placed --> Confirmed : "✅ order.confirmed (seq 20)"
    Placed --> Cancelled : "❌ order.cancelled (seq 99)"
    Confirmed --> Shipped : "🚚 order.shipped (seq 30)"
    Confirmed --> Cancelled : "❌ order.cancelled (seq 99)"
    Shipped --> [*] : "🏁 Terminal"
    Cancelled --> [*] : "🏁 Terminal"
```

### The Solution: `IOrderGuard`

```csharp
using System.Text.Json;
using Microsoft.Extensions.Caching.Distributed;
using Microsoft.Extensions.Logging;

// Persisted flow state per CorrelationId
public class MessageFlowState
{
    public Guid CorrelationId { get; set; }
    public string CurrentStatus { get; set; } = string.Empty; // last processed MessageType
    public int LastProcessedSequence { get; set; }
    public DateTimeOffset LastUpdated { get; set; }
}

// Allowed transitions (the state machine)
public static class OrderFlowTransitions
{
    // Key: current status -> Value: allowed next statuses
    private static readonly Dictionary<string, HashSet<string>> _allowed = new()
    {
        { "",                  new() { "order.placed" } },
        { "order.placed",      new() { "order.confirmed", "order.cancelled" } },
        { "order.confirmed",   new() { "order.shipped",   "order.cancelled" } },
        { "order.shipped",     new() { /* terminal */ } },
        { "order.cancelled",   new() { /* terminal */ } },
    };

    public static bool IsAllowed(string current, string next)
        => _allowed.TryGetValue(current, out var allowed) && allowed.Contains(next);

    public static bool IsTerminal(string status)
        => status is "order.shipped" or "order.cancelled";
}

// Guard decision separating valid processing, idempotent duplicates, and out-of-order arrivals
public enum OrderGuardDecision
{
    Process,
    SkipDuplicate,
    DeferOutOfOrder
}

// Distributed lock contract to prevent check-then-act races per CorrelationId
public interface IDistributedLockProvider
{
    /// <summary>
    /// Attempts to acquire an exclusive lease for the given key.
    /// Returns null if the lock is currently held by another worker.
    /// </summary>
    Task<IAsyncDisposable?> TryAcquireAsync(string resourceKey, TimeSpan leaseDuration, CancellationToken ct);
}

// Guard contract
public interface IOrderGuard
{
    /// <summary>
    /// Evaluates whether the message should be processed now, idempotently skipped as a duplicate,
    /// or deferred because an earlier sequence number has not completed yet.
    /// Throws InvalidOperationException for illegal transitions from a terminal state.
    /// </summary>
    Task<OrderGuardDecision> CanProcessAsync(IMessage message, CancellationToken ct);

    Task MarkProcessedAsync(IMessage message, CancellationToken ct);
}

public class RedisOrderGuard : IOrderGuard
{
    private readonly IDistributedCache _cache; // Redis-backed
    private readonly ILogger<RedisOrderGuard> _logger;

    public RedisOrderGuard(IDistributedCache cache, ILogger<RedisOrderGuard> logger)
    {
        _cache = cache;
        _logger = logger;
    }

    public async Task<OrderGuardDecision> CanProcessAsync(IMessage message, CancellationToken ct)
    {
        var key = $"flow:{message.CorrelationId}";
        var state = await GetStateAsync(key, ct)
                    ?? new MessageFlowState { CorrelationId = message.CorrelationId };

        // Guard 1: Duplicate or late-arriving message detection (idempotent skip, NOT deferral)
        if (state.LastProcessedSequence >= message.SequenceNumber)
        {
            _logger.LogInformation(
                "[{CorrelationId}] Duplicate/late message {MessageType} seq={Seq} (last={Last}). Skipping.",
                message.CorrelationId, message.MessageType,
                message.SequenceNumber, state.LastProcessedSequence);
            return OrderGuardDecision.SkipDuplicate;
        }

        // Guard 2: Illegal or out-of-order transition detection
        if (!OrderFlowTransitions.IsAllowed(state.CurrentStatus, message.MessageType))
        {
            if (OrderFlowTransitions.IsTerminal(state.CurrentStatus))
                throw new InvalidOperationException(
                    $"[{message.CorrelationId}] Flow is terminal at '{state.CurrentStatus}'. " +
                    $"Cannot accept '{message.MessageType}'.");

            // Out-of-order: park it so the caller can defer re-delivery
            _logger.LogWarning(
                "[{CorrelationId}] Out-of-order: got '{Next}' but current is '{Current}'.",
                message.CorrelationId, message.MessageType, state.CurrentStatus);
            return OrderGuardDecision.DeferOutOfOrder;
        }

        return OrderGuardDecision.Process;
    }

    public async Task MarkProcessedAsync(IMessage message, CancellationToken ct)
    {
        var key = $"flow:{message.CorrelationId}";
        var state = new MessageFlowState
        {
            CorrelationId = message.CorrelationId,
            CurrentStatus = message.MessageType,
            LastProcessedSequence = message.SequenceNumber,
            LastUpdated = DateTimeOffset.UtcNow
        };
        await SetStateAsync(key, state, ct);
    }

    private async Task<MessageFlowState?> GetStateAsync(string key, CancellationToken ct)
    {
        var json = await _cache.GetStringAsync(key, ct);
        return string.IsNullOrEmpty(json) ? null : JsonSerializer.Deserialize<MessageFlowState>(json);
    }

    private async Task SetStateAsync(string key, MessageFlowState state, CancellationToken ct)
    {
        var json = JsonSerializer.Serialize(state);
        var options = new DistributedCacheEntryOptions
        {
            AbsoluteExpirationRelativeToNow = TimeSpan.FromDays(7)
        };
        await _cache.SetStringAsync(key, json, options, ct);
    }
}
```

> **Interviewer:** *"Why Redis and not a relational database for the flow state?"*  
> **You:** "The order guard sits on the **hot path** of every incoming message, so it needs
> microsecond-to-millisecond latency. Redis gives us `O(1)` get/set operations, and the state
> is **ephemeral**—once an order reaches a terminal state and the TTL expires, it cleans itself up.
> Depending on the SLA, we can configure the guard to **fail-open** (allow processing and rely on
> DB idempotency) or **fail-closed** (retry later) if Redis is temporarily unreachable."

---

## 4. Handler Interface & Pipeline Middleware

### 4.1 Handler Contract

```csharp
public interface IMessageHandler<in TMessage> where TMessage : IMessage
{
    Task HandleAsync(TMessage message, CancellationToken ct);
}
```

### 4.2 Pipeline Middleware (Pre/Post Processing)

Each message passes through a **middleware pipeline** before reaching its concrete handler.
This mirrors the ASP.NET Core HTTP middleware model and keeps cross-cutting concerns out of
business handlers.

```csharp
// Middleware contract
public delegate Task MessageHandlerDelegate(IMessage message, CancellationToken ct);

public interface IMessageMiddleware
{
    Task InvokeAsync(IMessage message, MessageHandlerDelegate next, CancellationToken ct);
}

// Middleware 1: Structured logging with CorrelationId scope
public class CorrelationLoggingMiddleware : IMessageMiddleware
{
    private readonly ILogger<CorrelationLoggingMiddleware> _logger;

    public CorrelationLoggingMiddleware(ILogger<CorrelationLoggingMiddleware> logger)
        => _logger = logger;

    public async Task InvokeAsync(IMessage message, MessageHandlerDelegate next, CancellationToken ct)
    {
        using var scope = _logger.BeginScope(new Dictionary<string, object>
        {
            ["CorrelationId"]  = message.CorrelationId,
            ["MessageId"]      = message.MessageId,
            ["MessageType"]    = message.MessageType,
            ["SequenceNumber"] = message.SequenceNumber,
        });

        _logger.LogInformation("[START] Processing {MessageType}", message.MessageType);
        var sw = System.Diagnostics.Stopwatch.StartNew();
        try
        {
            await next(message, ct);
            _logger.LogInformation("[END] {MessageType} processed in {Ms}ms", message.MessageType, sw.ElapsedMilliseconds);
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "[FAIL] {MessageType} failed after {Ms}ms", message.MessageType, sw.ElapsedMilliseconds);
            throw;
        }
    }
}

// Middleware 2: Order Guard (distributed lock + ordering + duplicate skip + deferral)
public class OrderGuardMiddleware : IMessageMiddleware
{
    private readonly IOrderGuard _guard;
    private readonly IDistributedLockProvider _lockProvider;
    private readonly IMessageDeferralService _deferral;

    public OrderGuardMiddleware(
        IOrderGuard guard,
        IDistributedLockProvider lockProvider,
        IMessageDeferralService deferral)
    {
        _guard        = guard;
        _lockProvider = lockProvider;
        _deferral     = deferral;
    }

    public async Task InvokeAsync(IMessage message, MessageHandlerDelegate next, CancellationToken ct)
    {
        // Acquire a per-CorrelationId distributed lock (e.g., Redis SET NX) so concurrent
        // workers cannot race between CanProcessAsync and MarkProcessedAsync.
        await using var lockHandle = await _lockProvider.TryAcquireAsync(
            $"lock:flow:{message.CorrelationId}",
            TimeSpan.FromSeconds(30),
            ct);

        if (lockHandle is null)
        {
            // Another worker is actively processing this order; defer for brief retry
            await _deferral.DeferAsync(message, ct);
            return;
        }

        var decision = await _guard.CanProcessAsync(message, ct);
        switch (decision)
        {
            case OrderGuardDecision.SkipDuplicate:
                // Idempotently skip and complete without deferring
                return;

            case OrderGuardDecision.DeferOutOfOrder:
                // Park the message for later re-delivery instead of dead-lettering it
                await _deferral.DeferAsync(message, ct);
                return;

            case OrderGuardDecision.Process:
                await next(message, ct);
                // Only mark processed AFTER the handler succeeds (atomicity guarantee)
                await _guard.MarkProcessedAsync(message, ct);
                return;
        }
    }
}

// Middleware 3: Outbox trigger (fires integrations after handler success)
public class OutboxMiddleware : IMessageMiddleware
{
    private readonly IOutboxService _outbox;

    public OutboxMiddleware(IOutboxService outbox) => _outbox = outbox;

    public async Task InvokeAsync(IMessage message, MessageHandlerDelegate next, CancellationToken ct)
    {
        await next(message, ct); // handler runs first
        // Only reached on success: publish pending outbox entries
        await _outbox.PublishPendingAsync(message.CorrelationId, ct);
    }
}
```

---

## 5. Concrete Handlers — Multiple Types, Same Base

Each concrete event type gets its own focused handler that only knows how to update the order state and enqueue its specific outbox integrations. By injecting a shared `IUnitOfWork`, every handler guarantees that the order write and the outbox insert commit or roll back together in a single database transaction.

```csharp
// Shared transaction boundary ensuring order writes and outbox inserts commit atomically
public interface IUnitOfWork
{
    Task ExecuteInTransactionAsync(Func<CancellationToken, Task> operation, CancellationToken ct);
}

// Handler: OrderPlaced
public class OrderPlacedHandler : IMessageHandler<OrderPlacedMessage>
{
    private readonly IOrderRepository _repo;
    private readonly IOutboxService _outbox;
    private readonly IUnitOfWork _uow;

    public OrderPlacedHandler(IOrderRepository repo, IOutboxService outbox, IUnitOfWork uow)
    {
        _repo   = repo;
        _outbox = outbox;
        _uow    = uow;
    }

    public async Task HandleAsync(OrderPlacedMessage message, CancellationToken ct)
    {
        await _uow.ExecuteInTransactionAsync(async token =>
        {
            // 1. Persist the order (idempotent upsert)
            await _repo.UpsertAsync(message.Body.OrderId, "Placed", token);

            // 2. Enqueue outbox entries in the SAME DB transaction;
            //    OutboxMiddleware publishes them after the transaction commits.
            await _outbox.EnqueueAsync(message.CorrelationId, new OutboxEntry
            {
                IntegrationType = IntegrationType.PaymentGateway,
                Payload         = JsonSerializer.Serialize(new
                {
                    orderId    = message.Body.OrderId,
                    amount     = message.Body.TotalAmount,
                    currency   = message.Body.Currency,
                    customerId = message.Body.CustomerId,
                }),
            }, token);
        }, ct);
    }
}

// Handler: OrderConfirmed
public class OrderConfirmedHandler : IMessageHandler<OrderConfirmedMessage>
{
    private readonly IOrderRepository _repo;
    private readonly IOutboxService _outbox;
    private readonly IUnitOfWork _uow;

    public OrderConfirmedHandler(IOrderRepository repo, IOutboxService outbox, IUnitOfWork uow)
    {
        _repo   = repo;
        _outbox = outbox;
        _uow    = uow;
    }

    public async Task HandleAsync(OrderConfirmedMessage message, CancellationToken ct)
    {
        await _uow.ExecuteInTransactionAsync(async token =>
        {
            await _repo.UpsertAsync(message.Body.OrderId, "Confirmed", token);

            // Trigger warehouse reservation API via outbox
            await _outbox.EnqueueAsync(message.CorrelationId, new OutboxEntry
            {
                IntegrationType = IntegrationType.WarehouseApi,
                Payload         = JsonSerializer.Serialize(new
                {
                    orderId     = message.Body.OrderId,
                    confirmedBy = message.ConfirmedBy,
                }),
            }, token);

            // Also trigger customer notification in the same transaction
            await _outbox.EnqueueAsync(message.CorrelationId, new OutboxEntry
            {
                IntegrationType = IntegrationType.NotificationService,
                Payload         = JsonSerializer.Serialize(new
                {
                    customerId = message.Body.CustomerId,
                    template   = "order_confirmed",
                    orderId    = message.Body.OrderId,
                }),
            }, token);
        }, ct);
    }
}

// Handler: OrderShipped
public class OrderShippedHandler : IMessageHandler<OrderShippedMessage>
{
    private readonly IOrderRepository _repo;
    private readonly IOutboxService _outbox;
    private readonly IUnitOfWork _uow;

    public OrderShippedHandler(IOrderRepository repo, IOutboxService outbox, IUnitOfWork uow)
    {
        _repo   = repo;
        _outbox = outbox;
        _uow    = uow;
    }

    public async Task HandleAsync(OrderShippedMessage message, CancellationToken ct)
    {
        await _uow.ExecuteInTransactionAsync(async token =>
        {
            await _repo.UpsertAsync(message.Body.OrderId, "Shipped", token);

            await _outbox.EnqueueAsync(message.CorrelationId, new OutboxEntry
            {
                IntegrationType = IntegrationType.NotificationService,
                Payload         = JsonSerializer.Serialize(new
                {
                    customerId = message.Body.CustomerId,
                    template   = "order_shipped",
                    trackingId = message.TrackingId,
                    carrier    = message.Carrier,
                }),
            }, token);
        }, ct);
    }
}

// Handler: OrderCancelled
public class OrderCancelledHandler : IMessageHandler<OrderCancelledMessage>
{
    private readonly IOrderRepository _repo;
    private readonly IOutboxService _outbox;
    private readonly IUnitOfWork _uow;

    public OrderCancelledHandler(IOrderRepository repo, IOutboxService outbox, IUnitOfWork uow)
    {
        _repo   = repo;
        _outbox = outbox;
        _uow    = uow;
    }

    public async Task HandleAsync(OrderCancelledMessage message, CancellationToken ct)
    {
        await _uow.ExecuteInTransactionAsync(async token =>
        {
            await _repo.UpsertAsync(message.Body.OrderId, "Cancelled", token);

            // Trigger refund + cancellation notification atomically
            await _outbox.EnqueueAsync(message.CorrelationId, new OutboxEntry
            {
                IntegrationType = IntegrationType.PaymentGateway,
                Payload         = JsonSerializer.Serialize(new
                {
                    orderId = message.Body.OrderId,
                    action  = "refund",
                    reason  = message.Reason,
                }),
            }, token);

            await _outbox.EnqueueAsync(message.CorrelationId, new OutboxEntry
            {
                IntegrationType = IntegrationType.NotificationService,
                Payload         = JsonSerializer.Serialize(new
                {
                    customerId = message.Body.CustomerId,
                    template   = "order_cancelled",
                    reason     = message.Reason,
                }),
            }, token);
        }, ct);
    }
}
```

---

## 6. Outbox Pattern — Guaranteed Integration Calls

The **Outbox Pattern** eliminates the classic "dual-write" failure mode:
> Without an outbox: handler saves to DB -> calls Payment API (network timeout) ->
> message is retried -> **Payment is charged twice!**

```csharp
// Outbox contracts
public enum IntegrationType { PaymentGateway, WarehouseApi, NotificationService }

public class OutboxEntry
{
    public Guid EntryId { get; init; } = Guid.NewGuid();
    public IntegrationType IntegrationType { get; init; }
    public string Payload { get; init; } = string.Empty;
    public bool IsPublished { get; set; }
}

public interface IOutboxService
{
    /// <summary>Enqueues an integration call (written to DB in the same transaction as the handler).</summary>
    Task EnqueueAsync(Guid correlationId, OutboxEntry entry, CancellationToken ct);

    /// <summary>Called by OutboxMiddleware after handler success to fire all pending entries.</summary>
    Task PublishPendingAsync(Guid correlationId, CancellationToken ct);
}

// Outbox integration router
public interface IIntegrationCaller
{
    IntegrationType Type { get; }
    Task CallAsync(string payload, CancellationToken ct);
}

public class PaymentGatewayCaller : IIntegrationCaller
{
    public IntegrationType Type => IntegrationType.PaymentGateway;
    private readonly HttpClient _http;

    public PaymentGatewayCaller(HttpClient http) => _http = http;

    public async Task CallAsync(string payload, CancellationToken ct)
    {
        var response = await _http.PostAsync(
            "/api/payments",
            new StringContent(payload, System.Text.Encoding.UTF8, "application/json"),
            ct);
        response.EnsureSuccessStatusCode();
    }
}

// Outbox service implementation
public class OutboxService : IOutboxService
{
    private readonly IOutboxRepository _repo;
    private readonly Dictionary<IntegrationType, IIntegrationCaller> _callers;
    private readonly ILogger<OutboxService> _logger;

    public OutboxService(
        IOutboxRepository repo,
        IEnumerable<IIntegrationCaller> callers,
        ILogger<OutboxService> logger)
    {
        _repo    = repo;
        _logger  = logger;
        _callers = callers.ToDictionary(c => c.Type);
    }

    public async Task EnqueueAsync(Guid correlationId, OutboxEntry entry, CancellationToken ct)
        => await _repo.InsertAsync(correlationId, entry, ct);

    public async Task PublishPendingAsync(Guid correlationId, CancellationToken ct)
    {
        var pending = await _repo.GetUnpublishedAsync(correlationId, ct);

        foreach (var entry in pending)
        {
            if (!_callers.TryGetValue(entry.IntegrationType, out var caller))
            {
                _logger.LogError("No caller registered for {Type}", entry.IntegrationType);
                continue;
            }

            try
            {
                await caller.CallAsync(entry.Payload, ct);
                await _repo.MarkPublishedAsync(entry.EntryId, ct);
            }
            catch (Exception ex)
            {
                // Do not fail the whole batch; a background sweeper retries unpublished entries
                _logger.LogWarning(ex, "Integration call failed for {EntryId}. Will retry.", entry.EntryId);
            }
        }
    }
}
```

> **Interviewer:** *"What if `PublishPendingAsync` fails halfway—some entries published, some not?"*  
> **You:** "Each entry is individually marked `IsPublished = true` in the DB **after** its HTTP call
> succeeds. A separate background job (such as a recurring sweeper every 30 seconds) scans for
> unpublished entries older than a threshold and retries them. Because we pass `EntryId` as an
> `Idempotency-Key` HTTP header, retries are completely safe."

---

## 7. The Dispatcher — Pipeline + Registry

The dispatcher decouples transport-level message arrival from business execution by splitting type resolution (`IMessageTypeRegistry`), middleware composition (`MessagePipeline`), and scoped DI handler resolution into separate collaborators. Because it only depends on `IMessage` and the registry, adding a new event type never requires touching the dispatcher itself.

```csharp
// Message type registry (auto-populated via assembly scanning)
public interface IMessageTypeRegistry
{
    Type? Resolve(string messageType);
    void Register(string messageType, Type clrType);
}

public class MessageTypeRegistry : IMessageTypeRegistry
{
    private readonly Dictionary<string, Type> _map = new();

    public void Register(string messageType, Type clrType) => _map[messageType] = clrType;

    public Type? Resolve(string messageType)
        => _map.TryGetValue(messageType, out var t) ? t : null;
}

// Pipeline builder
public class MessagePipeline
{
    private readonly IEnumerable<IMessageMiddleware> _middlewares;

    public MessagePipeline(IEnumerable<IMessageMiddleware> middlewares)
        => _middlewares = middlewares;

    public MessageHandlerDelegate Build(MessageHandlerDelegate terminal)
    {
        // Build in reverse so the first registered middleware wraps outermost
        var pipeline = terminal;
        foreach (var middleware in _middlewares.Reverse())
        {
            var current = middleware;
            var next    = pipeline;
            pipeline    = (msg, ct) => current.InvokeAsync(msg, next, ct);
        }
        return pipeline;
    }
}

// Dispatcher
public interface IMessageDispatcher
{
    Task DispatchAsync(string messageType, string jsonPayload, CancellationToken ct);
}

public class MessageDispatcher : IMessageDispatcher
{
    private readonly IMessageTypeRegistry _registry;
    private readonly IServiceProvider _sp;
    private readonly MessagePipeline _pipeline;
    private readonly ILogger<MessageDispatcher> _logger;

    public MessageDispatcher(
        IMessageTypeRegistry registry,
        IServiceProvider sp,
        MessagePipeline pipeline,
        ILogger<MessageDispatcher> logger)
    {
        _registry = registry;
        _sp       = sp;
        _pipeline = pipeline;
        _logger   = logger;
    }

    public async Task DispatchAsync(string messageType, string jsonPayload, CancellationToken ct)
    {
        // Step 1: Resolve CLR type
        var clrType = _registry.Resolve(messageType);
        if (clrType is null)
        {
            _logger.LogWarning("Unknown message type: {MessageType}. Dead-lettering.", messageType);
            throw new InvalidOperationException($"Unregistered message type: {messageType}");
        }

        // Step 2: Deserialize
        var message = (IMessage)JsonSerializer.Deserialize(jsonPayload, clrType)!;

        // Step 3: Resolve scoped handler via DI
        using var scope = _sp.CreateScope();
        var handlerType = typeof(IMessageHandler<>).MakeGenericType(clrType);
        var handler     = scope.ServiceProvider.GetRequiredService(handlerType);

        // Step 4: Build terminal delegate (the actual handler call)
        MessageHandlerDelegate terminal = (msg, token) =>
        {
            var method = handlerType.GetMethod("HandleAsync")!;
            return (Task)method.Invoke(handler, new object[] { msg, token })!;
        };

        // Step 5: Wrap in pipeline and execute
        var executionPipeline = _pipeline.Build(terminal);
        await executionPipeline(message, ct);
    }
}
```

---

## 8. DI Registration & Assembly Scanning

Manual `switch` statements and hand-wired service registrations break down as the number of message types grows. Scanning assemblies at startup automatically discovers every `IMessage` and `IMessageHandler<T>`, enforcing the Open/Closed Principle and preventing developers from forgetting to register a new handler.

```csharp
using System.Reflection;
using Microsoft.Extensions.DependencyInjection;

public static class MessageProcessorExtensions
{
    public static IServiceCollection AddMessageProcessor(
        this IServiceCollection services,
        params Assembly[] assemblies)
    {
        // Registry: scan assemblies for all concrete IMessage implementations
        var registry = new MessageTypeRegistry();

        var messageTypes = assemblies
            .SelectMany(a => a.GetTypes())
            .Where(t => t is { IsAbstract: false, IsInterface: false }
                     && t.IsAssignableTo(typeof(IMessage)));

        foreach (var type in messageTypes)
        {
            if (Activator.CreateInstance(type) is IMessage sample)
                registry.Register(sample.MessageType, type);
        }

        services.AddSingleton<IMessageTypeRegistry>(registry);

        // Handlers: auto-register all IMessageHandler<T> implementations
        var handlerTypes = assemblies
            .SelectMany(a => a.GetTypes())
            .Where(t => t is { IsAbstract: false, IsInterface: false }
                     && t.GetInterfaces().Any(i =>
                            i.IsGenericType &&
                            i.GetGenericTypeDefinition() == typeof(IMessageHandler<>)));

        foreach (var handlerType in handlerTypes)
        {
            var iface = handlerType.GetInterfaces()
                .First(i => i.IsGenericType &&
                            i.GetGenericTypeDefinition() == typeof(IMessageHandler<>));
            services.AddScoped(iface, handlerType);
        }

        // Integration Callers
        services.AddScoped<IIntegrationCaller, PaymentGatewayCaller>();

        // Middleware Pipeline (order matters: Logging -> OrderGuard -> Outbox)
        services.AddScoped<IMessageMiddleware, CorrelationLoggingMiddleware>();
        services.AddScoped<IMessageMiddleware, OrderGuardMiddleware>();
        services.AddScoped<IMessageMiddleware, OutboxMiddleware>();
        services.AddScoped<MessagePipeline>();

        // Core Services
        services.AddScoped<IOutboxService, OutboxService>();
        services.AddScoped<IOrderGuard, RedisOrderGuard>();
        services.AddScoped<IMessageDispatcher, MessageDispatcher>();

        return services;
    }
}
```

---

## 9. Full Execution Flow

The end-to-end processing pipeline wraps every message in logging, ordering, and outbox
guarantees before committing the state transition.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    SB["☁️ Azure Service Bus<br/>(order.confirmed, seq 20)"] --> DISP["🔀 MessageDispatcher<br/>Resolve type &amp; deserialize"]
    DISP --> LOG["📝 CorrelationLogging MW<br/>Open CorrelationId scope"]
    LOG --> GUARD{"🛡️ OrderGuard MW<br/>Can process now?"}
    GUARD -->|"⏳ Out-of-order"| DEF["📦 Deferral Service<br/>Park for re-delivery"]
    GUARD -->|"🔁 Duplicate seq"| SKIP["⏭️ Skip &amp; Complete<br/>Idempotent no-op"]
    GUARD -->|"✅ In-order"| OUT["📤 Outbox MW<br/>Wrap handler"]
    OUT --> HAND["⚙️ OrderConfirmedHandler<br/>Upsert DB + Enqueue Outbox"]
    HAND --> PUB["🚀 OutboxService<br/>Call Warehouse &amp; Notify"]
    PUB --> COMMIT["💾 OrderGuard<br/>Mark seq 20 processed"]

    style SB fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style DISP fill:#ede7f6,stroke:#4527a0,color:#311b92
    style LOG fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style GUARD fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style DEF fill:#fce4ec,stroke:#c62828,color:#b71c1c
    style SKIP fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style OUT fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style HAND fill:#e0f7fa,stroke:#00838f,color:#006064
    style PUB fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style COMMIT fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

### Step-by-Step Walkthrough

1. **Step 1 — Trigger & Dispatch:** The Service Bus trigger extracts `MessageType` from message properties and calls `IMessageDispatcher.DispatchAsync`.
2. **Step 2 — Resolve & Deserialize:** `MessageTypeRegistry` maps `"order.confirmed"` to `OrderConfirmedMessage`, deserializes the JSON payload, and resolves `IMessageHandler<OrderConfirmedMessage>` from DI.
3. **Step 3 — Logging Scope:** `CorrelationLoggingMiddleware` opens a structured log scope with `CorrelationId`, `MessageId`, and `SequenceNumber`.
4. **Step 4 — Ordering Guard:** `OrderGuardMiddleware` acquires the per-`CorrelationId` distributed lock and checks Redis: if the sequence is a duplicate, it idempotently skips and completes; if `"order.placed"` has not completed yet, it defers the message and exits cleanly.
5. **Step 5 — Handler & Outbox:** `OrderConfirmedHandler` persists the `"Confirmed"` state and enqueues `WarehouseApi` and `NotificationService` entries in the same DB transaction.
6. **Step 6 — Publish & Commit:** Once the handler returns without error, `OutboxMiddleware` fires the HTTP integrations, and `OrderGuardMiddleware` updates Redis to `"order.confirmed"`.

### Adversarial Edge-Case Dry-Run Matrix

To prove the ordering guard and outbox hold up under chaotic network delivery, trace this adversarial sequence for a single `CorrelationId` (`corr-42`), starting from an empty Redis state (`CurrentStatus = ""`, `LastProcessedSequence = 0`):

| Step | Incoming Event | Lock (`lock:flow:corr-42`) | `OrderGuardDecision` | Handler & Outbox Write | Redis State After | Broker Action |
|---|---|---|---|---|---|---|
| 1 | `order.confirmed` (`seq=20`) | Acquired (released after defer) | `DeferOutOfOrder` (`""` cannot jump to `"order.confirmed"`) | None | `""`, `seq=0` (unchanged) | Defer for later re-delivery |
| 2 | `order.placed` (`seq=10`) | Acquired (released after commit) | `Process` (`""` -> `"order.placed"`) | DB upsert `"Placed"` + enqueue `PaymentGateway`, then publish | `"order.placed"`, `seq=10` | Complete |
| 3 | `order.placed` (`seq=10`, duplicate) | Acquired (released after skip) | `SkipDuplicate` (`lastSeq 10 >= 10`) | None (idempotent no-op) | `"order.placed"`, `seq=10` (unchanged) | Complete |
| 4 | `order.cancelled` (`seq=99`) | Acquired (released after commit) | `Process` (`"order.placed"` -> `"order.cancelled"`) | DB upsert `"Cancelled"` + enqueue `PaymentGateway` (refund) & `NotificationService`, then publish both | `"order.cancelled"`, `seq=99` | Complete |
| 5 | `order.shipped` (`seq=30`, late arrival) | Acquired (released after skip) | `SkipDuplicate` (`lastSeq 99 >= 30`) | None (stale event safely ignored) | `"order.cancelled"`, `seq=99` (unchanged) | Complete |

> **Subtle Code Check:** Notice Step 5 returns `SkipDuplicate` rather than throwing a terminal-state exception because Guard 1 checks `LastProcessedSequence >= SequenceNumber` (`99 >= 30`) first. If the sweeper later replays the deferred `order.confirmed (seq=20)` from Step 1, it is also safely skipped (`99 >= 20`). By contrast, if an illegal transition ever arrived with a *higher* sequence number (for example, `seq=105`), Guard 2 would catch `IsTerminal("order.cancelled") == true` and throw `InvalidOperationException` so the broker dead-letters it.

---

## 10. Deferral — Handling Out-of-Order Messages

Holding out-of-order messages in worker memory risks data loss on process crash and unbounded RAM growth under backpressure. Wrapping broker deferral behind `IMessageDeferralService` parks valid early arrivals safely in the broker queue until a sweeper re-schedules them.

```csharp
public interface IMessageDeferralService
{
    /// <summary>
    /// Parks the message for retry after a delay using broker deferral (not dead-lettering).
    /// </summary>
    Task DeferAsync(IMessage message, CancellationToken ct);
}

// Azure Service Bus implementation
public class ServiceBusDeferralService : IMessageDeferralService
{
    private readonly ServiceBusReceiver _receiver;
    private readonly ServiceBusReceivedMessage _rawMessage;
    private readonly ILogger<ServiceBusDeferralService> _logger;

    public ServiceBusDeferralService(
        ServiceBusReceiver receiver,
        ServiceBusReceivedMessage rawMessage,
        ILogger<ServiceBusDeferralService> logger)
    {
        _receiver   = receiver;
        _rawMessage = rawMessage;
        _logger     = logger;
    }

    public async Task DeferAsync(IMessage message, CancellationToken ct)
    {
        _logger.LogInformation(
            "[{CorrelationId}] Deferring {MessageType} seq={Seq} for later re-processing.",
            message.CorrelationId, message.MessageType, message.SequenceNumber);

        // Message remains in the main queue in a deferred state until a sweeper re-schedules it
        await _receiver.DeferMessageAsync(_rawMessage, cancellationToken: ct);
    }
}
```

> **Interviewer:** *"What is the difference between deferral and dead-lettering?"*  
> **You:** "**Dead-lettering** moves a poison or unprocessable message to a side queue where it will
> not be retried automatically. **Deferral** keeps a valid message in the main queue in a parked
> state so it can be re-received later by its sequence number. We defer out-of-order messages
> because they are completely valid—they simply arrived ahead of their predecessor."

---

## 11. Complete Python Implementation (Thread-Safe In-Memory Processor)

In a polyglot interview or rapid prototyping round, you can implement the exact same generic
envelope, middleware pipeline, thread-safe `OrderGuard`, and Outbox pattern in Python 3.11+
using `Generic[TBody]`, `abc.ABC`, and `threading.RLock`.

```python
from __future__ import annotations

import json
import threading
import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Callable, Dict, Generic, List, TypeVar

TBody = TypeVar("TBody")
TMessage = TypeVar("TMessage", bound="BaseMessage[Any]")


# 1. Core Message Contracts
@dataclass(frozen=True)
class OrderCorrelationContext:
    order_id: str
    customer_id: str
    total_amount: float
    currency: str = "INR"


@dataclass
class BaseMessage(ABC, Generic[TBody]):
    correlation_id: str
    sequence_number: int
    body: TBody
    message_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    @property
    @abstractmethod
    def message_type(self) -> str:
        """Discriminator string used by the dispatcher registry."""


@dataclass
class OrderPlacedMessage(BaseMessage[OrderCorrelationContext]):
    @property
    def message_type(self) -> str:
        return "order.placed"


@dataclass
class OrderConfirmedMessage(BaseMessage[OrderCorrelationContext]):
    confirmed_by: str = ""

    @property
    def message_type(self) -> str:
        return "order.confirmed"


@dataclass
class OrderShippedMessage(BaseMessage[OrderCorrelationContext]):
    tracking_id: str = ""
    carrier: str = ""

    @property
    def message_type(self) -> str:
        return "order.shipped"


@dataclass
class OrderCancelledMessage(BaseMessage[OrderCorrelationContext]):
    reason: str = ""

    @property
    def message_type(self) -> str:
        return "order.cancelled"


# 2. Ordering Guard & State Machine
class OrderFlowTransitions:
    _ALLOWED: Dict[str, set[str]] = {
        "": {"order.placed"},
        "order.placed": {"order.confirmed", "order.cancelled"},
        "order.confirmed": {"order.shipped", "order.cancelled"},
        "order.shipped": set(),
        "order.cancelled": set(),
    }
    _TERMINAL = {"order.shipped", "order.cancelled"}

    @classmethod
    def is_allowed(cls, current: str, nxt: str) -> bool:
        return nxt in cls._ALLOWED.get(current, set())

    @classmethod
    def is_terminal(cls, status: str) -> bool:
        return status in cls._TERMINAL


@dataclass
class MessageFlowState:
    correlation_id: str
    current_status: str = ""
    last_processed_sequence: int = 0


class OrderGuardDecision(Enum):
    PROCESS = "process"
    SKIP_DUPLICATE = "skip_duplicate"
    DEFER_OUT_OF_ORDER = "defer_out_of_order"


class InMemoryOrderGuard:
    """Thread-safe ordering guard simulating Redis flow state."""

    def __init__(self) -> None:
        self._states: Dict[str, MessageFlowState] = {}
        # RLock prevents race conditions when concurrent workers check/update the same order
        self._lock = threading.RLock()

    def can_process(self, message: BaseMessage[Any]) -> OrderGuardDecision:
        with self._lock:
            state = self._states.setdefault(
                message.correlation_id,
                MessageFlowState(correlation_id=message.correlation_id),
            )
            # Guard 1: Idempotent skip for duplicates or late arrivals (do NOT defer)
            if state.last_processed_sequence >= message.sequence_number:
                return OrderGuardDecision.SKIP_DUPLICATE

            # Guard 2: Validate state machine transition
            if not OrderFlowTransitions.is_allowed(state.current_status, message.message_type):
                if OrderFlowTransitions.is_terminal(state.current_status):
                    raise ValueError(
                        f"[{message.correlation_id}] Terminal state '{state.current_status}' "
                        f"cannot transition to '{message.message_type}'."
                    )
                # Out-of-order: caller should defer
                return OrderGuardDecision.DEFER_OUT_OF_ORDER
            return OrderGuardDecision.PROCESS

    def mark_processed(self, message: BaseMessage[Any]) -> None:
        with self._lock:
            self._states[message.correlation_id] = MessageFlowState(
                correlation_id=message.correlation_id,
                current_status=message.message_type,
                last_processed_sequence=message.sequence_number,
            )


# 3. Outbox Pattern
class IntegrationType(Enum):
    PAYMENT_GATEWAY = "PaymentGateway"
    WAREHOUSE_API = "WarehouseApi"
    NOTIFICATION_SERVICE = "NotificationService"


@dataclass
class OutboxEntry:
    integration_type: IntegrationType
    payload: str
    entry_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    is_published: bool = False


class OutboxService:
    def __init__(self) -> None:
        self._entries: Dict[str, List[OutboxEntry]] = {}
        self._lock = threading.RLock()

    def enqueue(self, correlation_id: str, entry: OutboxEntry) -> None:
        with self._lock:
            self._entries.setdefault(correlation_id, []).append(entry)

    def publish_pending(self, correlation_id: str) -> List[OutboxEntry]:
        with self._lock:
            pending = [e for e in self._entries.get(correlation_id, []) if not e.is_published]
            published: List[OutboxEntry] = []
            for entry in pending:
                # In production, call HTTP client with Idempotency-Key=entry.entry_id
                entry.is_published = True
                published.append(entry)
            return published


# 4. Middleware Pipeline
NextDelegate = Callable[[BaseMessage[Any]], None]


class IMessageMiddleware(ABC):
    @abstractmethod
    def invoke(self, message: BaseMessage[Any], nxt: NextDelegate) -> None:
        ...


class CorrelationLoggingMiddleware(IMessageMiddleware):
    def invoke(self, message: BaseMessage[Any], nxt: NextDelegate) -> None:
        print(f"[START] corr={message.correlation_id} type={message.message_type} seq={message.sequence_number}")
        nxt(message)
        print(f"[END]   corr={message.correlation_id} type={message.message_type}")


class OrderGuardMiddleware(IMessageMiddleware):
    def __init__(self, guard: InMemoryOrderGuard, deferred_queue: List[BaseMessage[Any]]) -> None:
        self._guard = guard
        self._deferred = deferred_queue

    def invoke(self, message: BaseMessage[Any], nxt: NextDelegate) -> None:
        decision = self._guard.can_process(message)
        if decision == OrderGuardDecision.SKIP_DUPLICATE:
            print(f"[SKIP]  corr={message.correlation_id} type={message.message_type} seq={message.sequence_number}")
            return
        if decision == OrderGuardDecision.DEFER_OUT_OF_ORDER:
            print(f"[DEFER] corr={message.correlation_id} type={message.message_type} seq={message.sequence_number}")
            self._deferred.append(message)
            return

        nxt(message)
        # Commit sequence only after handler succeeds
        self._guard.mark_processed(message)


class OutboxMiddleware(IMessageMiddleware):
    def __init__(self, outbox: OutboxService) -> None:
        self._outbox = outbox

    def invoke(self, message: BaseMessage[Any], nxt: NextDelegate) -> None:
        nxt(message)
        published = self._outbox.publish_pending(message.correlation_id)
        for entry in published:
            print(f"[OUTBOX] Published {entry.integration_type.value} key={entry.entry_id}")


# 5. Handlers & Dispatcher
class IMessageHandler(ABC, Generic[TMessage]):
    @abstractmethod
    def handle(self, message: TMessage) -> None:
        ...


class OrderPlacedHandler(IMessageHandler[OrderPlacedMessage]):
    def __init__(self, outbox: OutboxService) -> None:
        self._outbox = outbox

    def handle(self, message: OrderPlacedMessage) -> None:
        self._outbox.enqueue(
            message.correlation_id,
            OutboxEntry(
                integration_type=IntegrationType.PAYMENT_GATEWAY,
                payload=json.dumps({"order_id": message.body.order_id, "amount": message.body.total_amount}),
            ),
        )


class OrderConfirmedHandler(IMessageHandler[OrderConfirmedMessage]):
    def __init__(self, outbox: OutboxService) -> None:
        self._outbox = outbox

    def handle(self, message: OrderConfirmedMessage) -> None:
        self._outbox.enqueue(
            message.correlation_id,
            OutboxEntry(
                integration_type=IntegrationType.WAREHOUSE_API,
                payload=json.dumps({"order_id": message.body.order_id, "confirmed_by": message.confirmed_by}),
            ),
        )


class MessageDispatcher:
    def __init__(self, middlewares: List[IMessageMiddleware]) -> None:
        self._middlewares = middlewares
        self._handlers: Dict[str, IMessageHandler[Any]] = {}

    def register_handler(self, message_type: str, handler: IMessageHandler[Any]) -> None:
        self._handlers[message_type] = handler

    def dispatch(self, message: BaseMessage[Any]) -> None:
        handler = self._handlers.get(message.message_type)
        if handler is None:
            raise ValueError(f"Unregistered message type: {message.message_type}")

        pipeline: NextDelegate = handler.handle
        for mw in reversed(self._middlewares):
            current_mw = mw
            next_step = pipeline
            pipeline = lambda msg, m=current_mw, n=next_step: m.invoke(msg, n)

        pipeline(message)


if __name__ == "__main__":
    guard = InMemoryOrderGuard()
    outbox = OutboxService()
    deferred: List[BaseMessage[Any]] = []

    dispatcher = MessageDispatcher([
        CorrelationLoggingMiddleware(),
        OrderGuardMiddleware(guard, deferred),
        OutboxMiddleware(outbox),
    ])
    dispatcher.register_handler("order.placed", OrderPlacedHandler(outbox))
    dispatcher.register_handler("order.confirmed", OrderConfirmedHandler(outbox))

    ctx = OrderCorrelationContext(order_id="ORD-42", customer_id="CUST-7", total_amount=1499.0)
    corr_id = "corr-42"

    # Out-of-order arrival: confirmed arrives before placed -> deferred
    confirmed = OrderConfirmedMessage(correlation_id=corr_id, sequence_number=20, body=ctx, confirmed_by="agent-1")
    placed = OrderPlacedMessage(correlation_id=corr_id, sequence_number=10, body=ctx)

    dispatcher.dispatch(confirmed)  # Deferred
    dispatcher.dispatch(placed)     # Processed
    for msg in deferred:
        dispatcher.dispatch(msg)    # Re-processed in order
```

---

## 12. Complete Interviewer Q&A

### Q1: Why does `BaseMessage<TBody>` use a generic body instead of putting all fields flat?

**A:** Single Responsibility. The **envelope** (`BaseMessage`) carries routing and correlation
metadata belonging to the *infrastructure layer* (`MessageId`, `CorrelationId`, `SequenceNumber`).
The **body** (`TBody`) carries *domain data* belonging to the *business layer*. Keeping them
separate lets the dispatcher, middleware, and order guard operate on `IMessage` without coupling
to `OrderCorrelationContext`.

### Q2: How does the Outbox Pattern prevent duplicate payments?

**A:** Instead of calling the payment API directly inside the handler:
1. The handler writes an `OutboxEntry` to the **same database transaction** as the order update.
2. If the handler throws, the transaction rolls back—**no outbox entry, no duplicate call**.
3. If the broker redelivers the message, the handler is idempotent (`UpsertAsync`), and published
   outbox entries are already marked `IsPublished = true`.
4. Sending `EntryId` as an `Idempotency-Key` HTTP header lets the payment gateway deduplicate
   retried requests on its side as well.

### Q3: How does `CorrelationId` flow end-to-end across services?

**A:**
- The **producer** generates `CorrelationId` when the order is created and attaches it to both
  the Service Bus message properties and the JSON body.
- The **dispatcher** and `CorrelationLoggingMiddleware` push it into `ILogger.BeginScope`.
- Every log line emitted during processing automatically carries `CorrelationId`.
- When `OutboxService` fires downstream HTTP calls, it forwards `CorrelationId` in the
  `X-Correlation-ID` header so payment, warehouse, and notification logs share the same trace ID.

### Q4: What happens if two instances process messages for the same `CorrelationId` concurrently?

**A:** Azure Service Bus provides per-message locks (and session locks when sessions are enabled).
To protect against duplicate delivery or parallel producers without sessions, `OrderGuardMiddleware`
acquires a per-`CorrelationId` distributed lock via `IDistributedLockProvider` (implemented with
Redis `SET lock:flow:{CorrelationId} {token} NX PX 30000` and Lua compare-and-delete release)
before `CanProcessAsync` and releases it after `MarkProcessedAsync`, eliminating check-then-act races.

### Q5: How do you add a new message type like `OrderReturned`?

**A:** Zero changes to the dispatcher, pipeline, or registry loader:
1. Create `OrderReturnedMessage : BaseMessage<OrderCorrelationContext>` with `MessageType = "order.returned"`.
2. Create `OrderReturnedHandler : IMessageHandler<OrderReturnedMessage>`.
3. Add `"order.returned"` to `OrderFlowTransitions._allowed`.
4. Let assembly scanning register both automatically—demonstrating the **Open/Closed Principle**.

### 45-Minute Verbal Talk Track (6-Phase LLD Arc)

Use this pacing script in a live senior interview so you spend your minutes where the rubric scores highest:

| Minute Window | LLD Phase | What You Say & Draw on the Board |
|---|---|---|
| `0–6 min` | **1. Scope & NFRs** | Confirm the 4 event types, at-least-once broker delivery, per-`CorrelationId` ordering, sub-5 ms ordering guard (`O(1)` Redis), and atomic DB + outbox commits. |
| `6–13 min` | **2. Core Domain Contracts** | Separate the routing envelope (`IMessage` / `BaseMessage<TBody>`) from domain payloads, then define thin interfaces: `IMessageHandler<in T>`, `IMessageMiddleware`, `IOrderGuard`, and `IOutboxService`. |
| `13–22 min` | **3. Class & State Modeling** | Sketch the `classDiagram` showing how the dispatcher composes middleware around handlers, plus the `stateDiagram-v2` lifecycle showing `Shipped` and `Cancelled` as terminal states. |
| `22–29 min` | **4. Patterns & Concurrency** | Justify Chain of Responsibility (pipeline), Strategy (handlers & integration callers), and Transactional Outbox. Walk through the Redis `SET NX` lock lifecycle preventing check-then-act races. |
| `29–40 min` | **5. Idiomatic Code** | Implement `OrderGuardMiddleware`, `RedisOrderGuard` (highlighting `Process` vs `SkipDuplicate` vs `DeferOutOfOrder`), and one concrete handler (`OrderPlacedHandler`) wrapped in `IUnitOfWork`. |
| `40–45 min` | **6. Extensibility & Curveballs** | Show how `OrderReturned` plugs in via assembly scanning (OCP) and proactively mention fencing tokens, DLQ replay guardrails, and terminal-state races. |

### Senior Curveball Drills

#### Curveball A: Poison-Message Storm & DLQ Replay After Fixing a Bug
> **Interviewer:** *"A bad deployment caused 50,000 valid `OrderConfirmed` messages to land in the DLQ. You just shipped the fix—how do you replay them safely without triggering another outage?"*

**How to answer:**
1. **Verify the fix on a canary batch first:** Pull 5–10 messages from the DLQ (grouped by `DeadLetterReason` and error timestamp), inspect their payloads, and replay only those while watching error rate, DB latency, and downstream payment/warehouse health.
2. **Replay with rate limiting and original metadata intact:** Use a dedicated replay worker with a bounded concurrency/token bucket (e.g., 50 msg/sec) rather than dumping all 50,000 back into the main queue at once. Preserve `CorrelationId` and `SequenceNumber` so `OrderGuardMiddleware` naturally skips any orders that already moved past `seq=20` or reached a terminal state.
3. **Quarantine true poison payloads:** Keep malformed JSON or schema-violation messages out of the automated replay loop so they do not burn retries again; tag them with a remediation version so ops can tell old failures from new ones.

#### Curveball B: Redis Lock Lease Expiration Mid-Handler (Fencing Tokens)
> **Interviewer:** *"What if Worker A acquires the 30-second Redis lock, hits a long GC pause or slow DB call, and the lock expires while Worker A is still running? Now Worker B grabs the lock and processes the next event."*

**How to answer:**
- A pure TTL lock (`SET NX PX 30000`) provides **mutual exclusion only under normal latency**; it cannot stop a paused worker from waking up and writing stale state.
- **Fix with fencing tokens:** Have the lock provider return a monotonically increasing integer token (for example, via Redis `INCR fence:flow:{CorrelationId}` alongside the lock lease, or a lock-service epoch). Pass that token into the database transaction and enforce an optimistic conditional write:
  `UPDATE Orders SET Status = @status, LastFenceToken = @token WHERE OrderId = @id AND LastFenceToken < @token`.
- If Worker A wakes up after its lease expired and Worker B already committed with `token = 42`, Worker A's delayed write with `token = 41` updates **0 rows** and rolls back cleanly—no corrupted state, no duplicate outbox entries.
- As a secondary safeguard, Worker A can run a background **lease-renewal heartbeat** while healthy, and always release the lock with a Lua compare-and-delete script so it never accidentally deletes Worker B's lock.

#### Curveball C: `OrderCancelled` Arriving Concurrently with `OrderShipped` (Terminal-State Race)
> **Interviewer:** *"A customer hits Cancel at the exact millisecond the warehouse scans the package as Shipped. Both events hit different worker nodes simultaneously. What happens?"*

**How to answer:**
1. **Serialization at the gate:** `OrderGuardMiddleware` locks on `lock:flow:{CorrelationId}` so only one worker evaluates the transition at a time—preventing both from seeing `"order.confirmed"` and both committing.
2. **Defense in depth in the database:** Even if the distributed lock were bypassed during a Redis failover, the order repository enforces a conditional state update (`WHERE OrderId = @id AND Status NOT IN ('Shipped', 'Cancelled')`) plus a row-version/concurrency token. Exactly one terminal state wins the database commit.
3. **Explicit business compensation for the loser:**
   - **If `OrderCancelled` wins first:** `OrderShipped` sees `"order.cancelled"` as terminal. Do **not** silently drop it—alert the warehouse/fulfillment team (or publish a `ShipmentInterceptRequested` compensating event) because a physical box may already be on a truck.
   - **If `OrderShipped` wins first:** `OrderCancelled` loses the race. Emit a `CancellationRejectedOrConvertToReturn` workflow so the customer receives a clear message and automated return instructions rather than thinking their order was cancelled and refunded while it is still en route.

---

## 13. Decision & Failure-Handling Summary

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    IN["📨 Message Arrives"] --> TYPE{"🔍 Known Type &amp; Valid JSON?"}
    TYPE -->|"❌ No"| DLQ["☠️ Dead-Letter Queue"]
    TYPE -->|"✅ Yes"| SEQ{"🔢 Ordering Guard"}
    SEQ -->|"🔁 Duplicate seq"| SKIP["⏭️ Skip &amp; Complete"]
    SEQ -->|"⏳ Out-of-order"| PARK["📦 Defer Message"]
    SEQ -->|"🚫 Illegal from terminal"| DLQ
    SEQ -->|"✅ Valid next step"| EXEC["⚙️ Execute Handler"]
    EXEC -->|"💥 Exception"| RETRY["🔄 Rollback &amp; Broker Retry"]
    EXEC -->|"✅ Success"| OUTBOX["📤 Publish Outbox &amp; Commit Redis"]

    style IN fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style TYPE fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style SEQ fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style DLQ fill:#fce4ec,stroke:#c62828,color:#b71c1c
    style SKIP fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style PARK fill:#fff8e1,stroke:#f9a825,color:#f57f17
    style EXEC fill:#e0f7fa,stroke:#00838f,color:#006064
    style RETRY fill:#fce4ec,stroke:#c62828,color:#b71c1c
    style OUTBOX fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

| Outcome | Handler Executed? | Outbox Published? | Broker Action |
|---|---|---|---|
| Unknown type / bad JSON | No | No | Dead-letter after `MaxDeliveryCount` |
| Duplicate sequence number | No | No | Idempotent skip & complete |
| Out-of-order arrival | No | No | Defer for sweeper re-delivery |
| Illegal terminal transition | No | No | Throw & dead-letter |
| Handler throws exception | Partial (rolled back) | No | Abandon & retry |
| Handler succeeds | Yes | Yes (sweeper retries failures) | Update Redis & complete |
