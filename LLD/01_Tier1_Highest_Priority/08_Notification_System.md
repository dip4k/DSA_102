# 08. Multi-Channel Notification Engine (Family 6: Gateway & Multi-Channel Dispatch)

The Multi-Channel Notification Engine is a staple FAANG interview problem (Uber, Meta, Amazon, PhonePe, Twilio). It tests whether you can decouple notification types from transport channels (**Strategy Pattern**), resolve providers dynamically (**Factory Pattern**), compose cross-cutting operational concerns like retries, rate limiting, and metrics (**Decorator Pattern**), and handle failover routing without violating the **Open/Closed Principle**.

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

Before writing any code, let's lock down what the notification engine must do today and how it needs to behave under real production traffic. Clarifying these boundaries early keeps your design focused on the exact trade-offs interviewers care about.

### Functional Requirements (In-Scope)
1. **Multi-Channel Dispatch:** The system needs to deliver messages across distinct external providers, including Email (SendGrid), SMS (Twilio), and Mobile Push (Firebase Cloud Messaging). Each provider speaks a different API, so we want to hide those differences behind a single, uniform contract.
2. **Pluggable Strategies:** Product teams frequently ask for new channels such as WhatsApp or Slack. Adding a new provider should mean writing a new class and registering it, rather than reopening and editing our core dispatch logic.
3. **Layered Cross-Cutting Decorators:** Every outbound message needs operational safeguards before it leaves the building. Rather than baking those checks into each provider, we compose them as an onion-like pipeline around any channel:
   - **User Rate Limiter:** Enforces a ceiling of 5 notifications per user per minute so a runaway loop or retry bug never spams a customer.
   - **Exponential Backoff Retry:** Attempts up to 3 deliveries with increasing delays before giving up, giving flaky third-party APIs time to recover.
   - **Audit Telemetry:** Records dispatch latency and provider status codes so on-call engineers can trace delivery issues quickly.
4. **Channel Failover:** External providers inevitably suffer outages or exhaust account credits. If the primary SMS channel fails, the orchestrator should automatically fall back to a secondary channel like Push or Email.

### Non-Functional Requirements (NFRs)
- **High Throughput & Non-Blocking I/O:** Calling third-party APIs like SendGrid or Twilio over the network takes tens to hundreds of milliseconds. If a web server waits synchronously on those calls, each slow provider response ties up a request thread, starving incoming user traffic and causing cascading timeouts. Using asynchronous, non-blocking I/O lets the server release threads while waiting on the network so a small thread pool can serve thousands of concurrent requests.
- **Backpressure Protection:** Even with async I/O, a sudden traffic spike—such as a flash-sale announcement or breaking-news alert—can overwhelm downstream providers and exhaust server memory if we accept unlimited work at once. Placing a bounded in-memory queue (`System.Threading.Channels` in C# or `asyncio.Queue` in Python) between callers and dispatch workers absorbs short bursts gracefully while applying backpressure before memory runs out.

---

## Phase 2: Core Domain Model & Interface Contracts

With the scope settled, the next step is to define the tiny, immutable data shapes that flow through the system and the narrow interfaces that keep every layer decoupled. Immutability is especially valuable here because a notification payload may pass through multiple decorators, retry loops, and failover channels without anyone accidentally mutating it mid-flight.

### Domain Entities & Value Objects
- **`NotificationPayload` (Value Object):** This immutable record bundles everything a provider needs to deliver a message—the recipient identity, subject line, body content, and an optional metadata dictionary for channel-specific extras such as template IDs or deep links.
- **`DeliveryResult` (Value Object):** Rather than forcing callers to rely on exceptions for expected business failures (like a rate limit rejection), every send call returns this structured outcome containing the success flag, provider transaction ID, total attempt count, and an optional error message.

### Interface Contracts

Notice how each interface has a single, crisp responsibility: `INotificationChannel` sends one message through one transport, `INotificationFactory` resolves the right channel at runtime, and `INotificationOrchestrator` coordinates high-level delivery policies such as failover.

```csharp
public interface INotificationChannel
{
    ChannelType Channel { get; }
    Task<DeliveryResult> SendAsync(NotificationPayload payload, CancellationToken ct = default);
}

public interface INotificationFactory
{
    INotificationChannel GetChannel(ChannelType channel);
}

public interface INotificationOrchestrator
{
    Task<DeliveryResult> DispatchAsync(NotificationPayload payload, ChannelType preferredChannel, CancellationToken ct = default);
}
```

---

## Phase 3: Class & Sequence Modeling

### Class Diagram

```mermaid
classDiagram
    class INotificationChannel {
        <<interface>>
        +Channel ChannelType
        +SendAsync(payload) Task~DeliveryResult~
    }

    class EmailNotificationChannel {
        +SendAsync(payload) Task~DeliveryResult~
    }

    class SmsNotificationChannel {
        +SendAsync(payload) Task~DeliveryResult~
    }

    class PushNotificationChannel {
        +SendAsync(payload) Task~DeliveryResult~
    }

    class RetryNotificationDecorator {
        -INotificationChannel _inner
        -int _maxRetries
        +SendAsync(payload) Task~DeliveryResult~
    }

    class RateLimitingNotificationDecorator {
        -INotificationChannel _inner
        -IRateLimiter _limiter
        +SendAsync(payload) Task~DeliveryResult~
    }

    class NotificationOrchestrator {
        -INotificationFactory _factory
        +DispatchAsync(payload, channel) Task~DeliveryResult~
    }

    INotificationChannel <|.. EmailNotificationChannel : implements
    INotificationChannel <|.. SmsNotificationChannel : implements
    INotificationChannel <|.. PushNotificationChannel : implements
    INotificationChannel <|.. RetryNotificationDecorator : wraps
    INotificationChannel <|.. RateLimitingNotificationDecorator : wraps
    RetryNotificationDecorator o-- INotificationChannel : decorates
    RateLimitingNotificationDecorator o-- INotificationChannel : decorates
    NotificationOrchestrator --> INotificationChannel : dispatches through
```

### Onion Decorator Pipeline Execution Flow

```mermaid
sequenceDiagram
    autonumber
    participant Client
    participant Orchestrator as NotificationOrchestrator
    participant Limiter as RateLimitingDecorator
    participant Retry as RetryDecorator
    participant Provider as EmailChannel (SendGrid)

    Client->>Orchestrator: Dispatch(Payload, Email)
    Orchestrator->>Limiter: SendAsync(Payload)
    Limiter->>Limiter: Check user rate limit (<= 5 / min)
    Limiter->>Retry: SendAsync(Payload)
    Retry->>Provider: SendAsync(Payload) [Attempt 1]
    Provider--xRetry: 503 Service Unavailable
    Note over Retry: Delay 200ms exponential backoff
    Retry->>Provider: SendAsync(Payload) [Attempt 2]
    Provider-->>Retry: 200 OK (TxId: "SG_123")
    Retry-->>Limiter: DeliveryResult(Success = true)
    Limiter-->>Orchestrator: DeliveryResult(Success = true)
    Orchestrator-->>Client: 200 OK
```

---

## Phase 4: Patterns & Concurrency Strategy

### 1. The Strategy & Factory Synergy
Think of each concrete provider—such as `EmailNotificationChannel` or `SmsNotificationChannel`—as an interchangeable **Strategy** that encapsulates the quirks of one external vendor. Rather than scattering `switch` statements across the codebase to decide which strategy to build, the **Factory** accepts `IEnumerable<INotificationChannel>` from dependency injection and indexes them by `ChannelType`. This lets you plug in a new provider at startup without touching the orchestrator, keeping the system faithful to the **Open/Closed Principle**.

### 2. The Decorator Onion Pipeline (The Corporate Mailroom Analogy)
Imagine a busy corporate mailroom with security and quality-control checkpoints lined up before the loading dock. Every outgoing letter (a notification) first stops at the **rate-limit stamp desk** to confirm the recipient has not exceeded their quota, then moves to the **retry desk** which holds onto bounced mail and tries again later, and finally reaches the **courier** (SendGrid or Twilio) who actually puts it on a truck. Because every desk accepts and hands off the exact same letter format (`INotificationChannel`), you can add, remove, or reorder desks—say, `RateLimiter(Retryer(EmailChannel))`—without ever retraining the couriers or duplicating policy code inside each channel.

### 3. Concurrency & Backpressure Strategy
In production, dozens of threads or async tasks can send notifications to the same user at the exact same millisecond. If a rate limiter checks the queue count and then enqueues a timestamp without holding a lock, two threads can both see room for one more message and sneak past the limit together. We avoid this race condition by synchronizing the eviction, count check, and enqueue steps per recipient in C# (using a per-key lock object inside a `ConcurrentDictionary`) and per event-loop critical section in Python (using `asyncio.Lock`), while always calling the slow downstream network send *outside* the lock. At the system boundary, placing a bounded queue such as `System.Threading.Channels` (C#) or `asyncio.Queue` (Python) in front of the orchestrator absorbs traffic bursts without blocking web request threads.

> [!TIP]
> **Interview Talk Track:** When an interviewer asks why all three patterns belong here, summarize each one in a single question:
> - **Strategy** answers *"Which courier sends this message?"* (Email vs. SMS vs. Push).
> - **Factory** answers *"How do we look up and instantiate the right courier at runtime?"* (DI-backed registry keyed by `ChannelType`).
> - **Decorator** answers *"What cross-cutting checks wrap every send without modifying the courier?"* (rate limiting, retries, telemetry).

---

## Phase 5: Idiomatic Production Code

### C# (.NET 8/9 Implementation)

```csharp
namespace NotificationSystem;

using System.Collections.Concurrent;

// 1. Domain Enums & Value Objects
public enum ChannelType { Email, Sms, Push }

public record NotificationPayload(
    string RecipientId,
    string Subject,
    string Body,
    Dictionary<string, string>? Metadata = null);

public record DeliveryResult(
    bool IsSuccess,
    string? TransactionId,
    int Attempts,
    string? ErrorMessage = null);

// 2. The Strategy Interface
public interface INotificationChannel
{
    ChannelType Channel { get; }
    Task<DeliveryResult> SendAsync(NotificationPayload payload, CancellationToken ct = default);
}

// 3. Concrete Strategy: Email Channel
public class EmailNotificationChannel : INotificationChannel
{
    public ChannelType Channel => ChannelType.Email;

    public async Task<DeliveryResult> SendAsync(NotificationPayload payload, CancellationToken ct = default)
    {
        await Task.Delay(50, ct); // Simulate SendGrid API I/O
        return new DeliveryResult(true, $"EMAIL_{Guid.NewGuid():N}", 1);
    }
}

// Concrete Strategy: SMS Channel
public class SmsNotificationChannel : INotificationChannel
{
    public ChannelType Channel => ChannelType.Sms;

    public async Task<DeliveryResult> SendAsync(NotificationPayload payload, CancellationToken ct = default)
    {
        await Task.Delay(30, ct); // Simulate Twilio API I/O
        return new DeliveryResult(true, $"SMS_{Guid.NewGuid():N}", 1);
    }
}

// 4. Decorator 1: Exponential Backoff Retry Decorator
public class RetryNotificationDecorator : INotificationChannel
{
    private readonly INotificationChannel _inner;
    private readonly int _maxRetries;

    public RetryNotificationDecorator(INotificationChannel inner, int maxRetries = 3)
    {
        _inner = inner;
        _maxRetries = maxRetries;
    }

    public ChannelType Channel => _inner.Channel;

    public async Task<DeliveryResult> SendAsync(NotificationPayload payload, CancellationToken ct = default)
    {
        int attempt = 0;
        while (attempt < _maxRetries)
        {
            attempt++;
            try
            {
                var result = await _inner.SendAsync(payload, ct);
                if (result.IsSuccess)
                    return result with { Attempts = attempt };
            }
            catch (Exception) when (attempt < _maxRetries)
            {
                // Exponential backoff: 200ms after attempt 1, 400ms after attempt 2, doubling each time.
                // In production, add random jitter (e.g., +/- 25% via Random.Shared) to spread out
                // retries across clients and prevent synchronized "retry storms" when a provider recovers.
                await Task.Delay(TimeSpan.FromMilliseconds(100 * Math.Pow(2, attempt)), ct);
            }
        }

        return new DeliveryResult(false, null, attempt, "Exhausted all retry attempts.");
    }
}

// 5. Decorator 2: Thread-Safe In-Memory Sliding Window Rate Limiter
public class RateLimitingNotificationDecorator : INotificationChannel
{
    // Bundles a per-recipient timestamp queue with a dedicated lock object so concurrent
    // sends for *different* recipients never block each other, while same-recipient sends
    // execute check-and-enqueue atomically.
    private sealed class UserWindow
    {
        public object SyncRoot { get; } = new();
        public Queue<DateTimeOffset> Timestamps { get; } = new();
    }

    private readonly INotificationChannel _inner;
    private readonly int _maxPerMinute;
    private readonly ConcurrentDictionary<string, UserWindow> _userWindows = new();

    public RateLimitingNotificationDecorator(INotificationChannel inner, int maxPerMinute = 5)
    {
        _inner = inner;
        _maxPerMinute = maxPerMinute;
    }

    public ChannelType Channel => _inner.Channel;

    public async Task<DeliveryResult> SendAsync(NotificationPayload payload, CancellationToken ct = default)
    {
        var window = _userWindows.GetOrAdd(payload.RecipientId, _ => new UserWindow());

        // Without this per-recipient lock, a burst of concurrent threads could all observe
        // Count == _maxPerMinute - 1 before any of them calls Enqueue (a classic TOCTOU race),
        // allowing more than _maxPerMinute notifications to slip through.
        lock (window.SyncRoot)
        {
            var now = DateTimeOffset.UtcNow;

            // Evict timestamps older than the 60-second sliding window
            while (window.Timestamps.TryPeek(out var oldest) && (now - oldest).TotalSeconds > 60)
            {
                window.Timestamps.Dequeue();
            }

            if (window.Timestamps.Count >= _maxPerMinute)
            {
                return new DeliveryResult(false, null, 0, $"Rate limit exceeded. Max {_maxPerMinute} per minute.");
            }

            window.Timestamps.Enqueue(now);
        }

        // Release the lock before awaiting network I/O so slow provider calls never stall other threads.
        return await _inner.SendAsync(payload, ct);
    }
}

// 6. Channel Factory
public interface INotificationFactory
{
    INotificationChannel GetChannel(ChannelType channel);
}

public class NotificationFactory : INotificationFactory
{
    private readonly Dictionary<ChannelType, INotificationChannel> _channels;

    public NotificationFactory(IEnumerable<INotificationChannel> channels)
    {
        _channels = channels.ToDictionary(c => c.Channel);
    }

    public INotificationChannel GetChannel(ChannelType channel)
    {
        if (!_channels.TryGetValue(channel, out var strategy))
            throw new NotSupportedException($"Channel {channel} is not registered.");

        return strategy;
    }
}

// 7. Notification Orchestrator with Failover
public class NotificationOrchestrator
{
    private readonly INotificationFactory _factory;

    public NotificationOrchestrator(INotificationFactory factory)
    {
        _factory = factory;
    }

    public async Task<DeliveryResult> DispatchWithFailoverAsync(
        NotificationPayload payload,
        ChannelType preferredChannel,
        ChannelType fallbackChannel,
        CancellationToken ct = default)
    {
        var primaryChannel = _factory.GetChannel(preferredChannel);
        var result = await primaryChannel.SendAsync(payload, ct);

        if (result.IsSuccess) return result;

        // Failover triggered
        var backupChannel = _factory.GetChannel(fallbackChannel);
        return await backupChannel.SendAsync(payload, ct);
    }
}
```

---

### Python (3.11+ Implementation)

```python
import asyncio
from dataclasses import dataclass
from enum import Enum
import time
from typing import Dict, List, Optional, Protocol
import uuid

# 1. Enums & DTOs
class ChannelType(Enum):
    EMAIL = "EMAIL"
    SMS = "SMS"
    PUSH = "PUSH"

@dataclass(frozen=True)
class NotificationPayload:
    recipient_id: str
    subject: str
    body: str

@dataclass(frozen=True)
class DeliveryResult:
    is_success: bool
    transaction_id: Optional[str]
    attempts: int
    error_message: Optional[str] = None

# 2. Strategy Protocol
class NotificationChannel(Protocol):
    @property
    def channel_type(self) -> ChannelType: ...
    async def send(self, payload: NotificationPayload) -> DeliveryResult: ...

# 3. Concrete Channels
class EmailNotificationChannel:
    @property
    def channel_type(self) -> ChannelType:
        return ChannelType.EMAIL

    async def send(self, payload: NotificationPayload) -> DeliveryResult:
        await asyncio.sleep(0.05)
        return DeliveryResult(True, f"EMAIL_{uuid.uuid4().hex[:8]}", 1)

class SmsNotificationChannel:
    @property
    def channel_type(self) -> ChannelType:
        return ChannelType.SMS

    async def send(self, payload: NotificationPayload) -> DeliveryResult:
        await asyncio.sleep(0.03)
        return DeliveryResult(True, f"SMS_{uuid.uuid4().hex[:8]}", 1)

# 4. Decorator: Retries with Backoff
class RetryNotificationDecorator:
    def __init__(self, inner: NotificationChannel, max_retries: int = 3):
        self._inner = inner
        self._max_retries = max_retries

    @property
    def channel_type(self) -> ChannelType:
        return self._inner.channel_type

    async def send(self, payload: NotificationPayload) -> DeliveryResult:
        for attempt in range(1, self._max_retries + 1):
            try:
                res = await self._inner.send(payload)
                if res.is_success:
                    return DeliveryResult(True, res.transaction_id, attempt)
            except Exception:
                if attempt < self._max_retries:
                    # Exponential backoff: 0.2s after attempt 1, 0.4s after attempt 2, doubling each time.
                    # In production, add random jitter (e.g., random.uniform(0.75, 1.25)) so concurrent
                    # callers do not wake up simultaneously and trigger a retry storm against the provider.
                    await asyncio.sleep(0.1 * (2 ** attempt))

        return DeliveryResult(False, None, self._max_retries, "Exhausted retries.")

# 5. Decorator: Rate Limiting
class RateLimitingNotificationDecorator:
    def __init__(self, inner: NotificationChannel, max_per_minute: int = 5):
        self._inner = inner
        self._max_per_minute = max_per_minute
        self._user_timestamps: Dict[str, List[float]] = {}
        # asyncio.Lock serializes check-then-append across concurrent coroutines on the event loop.
        self._lock = asyncio.Lock()

    @property
    def channel_type(self) -> ChannelType:
        return self._inner.channel_type

    async def send(self, payload: NotificationPayload) -> DeliveryResult:
        async with self._lock:
            now = time.time()
            timestamps = self._user_timestamps.setdefault(payload.recipient_id, [])
            # Evict timestamps older than the 60-second sliding window
            self._user_timestamps[payload.recipient_id] = [t for t in timestamps if now - t <= 60]

            if len(self._user_timestamps[payload.recipient_id]) >= self._max_per_minute:
                return DeliveryResult(False, None, 0, "Rate limit exceeded.")

            self._user_timestamps[payload.recipient_id].append(now)

        # Await downstream network I/O outside the lock so other coroutines are never blocked.
        return await self._inner.send(payload)

# 6. Factory & Orchestrator
class NotificationOrchestrator:
    def __init__(self, channels: List[NotificationChannel]):
        self._channels: Dict[ChannelType, NotificationChannel] = {
            c.channel_type: c for c in channels
        }

    async def dispatch_with_failover(
        self, payload: NotificationPayload, primary: ChannelType, fallback: ChannelType
    ) -> DeliveryResult:
        channel = self._channels.get(primary)
        if not channel:
            raise ValueError(f"Primary channel {primary} not registered.")

        result = await channel.send(payload)
        if result.is_success:
            return result

        # Failover
        fallback_chan = self._channels.get(fallback)
        if not fallback_chan:
            raise ValueError(f"Fallback channel {fallback} not registered.")
        return await fallback_chan.send(payload)
```

---

## Phase 6: Extensibility Drill & Interview Defense

### Staff Curveball 1: "How do we add WhatsApp support tomorrow without touching existing classes?"
- **The Defense (Open/Closed Principle):**
  1. Implement a new strategy `class WhatsAppNotificationChannel : INotificationChannel`.
  2. In dependency injection configuration (`Program.cs`), register:
     `services.AddTransient<INotificationChannel, WhatsAppNotificationChannel>();`
  3. Wrap it in the existing decorators: `RateLimiting(Retry(WhatsAppChannel))`.
  4. The `NotificationFactory` and `NotificationOrchestrator` automatically pick it up via the `ChannelType.WhatsApp` enum without a single line of existing code being modified.

### Staff Curveball 2: "What if SendGrid returns 429 Too Many Requests due to global IP throttling?"
- **The Defense:** Introduce a **Leaky Bucket Rate Limiter** or **Circuit Breaker** specifically on the SendGrid outbound client. When 429 responses exceed a 10% threshold, the circuit breaker opens, automatically shifting outbound email volume to a secondary provider (e.g. AWS SES or Mailgun) before any customer notifications are dropped.
