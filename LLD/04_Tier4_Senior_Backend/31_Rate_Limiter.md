# 31. Multi-Strategy Rate Limiter: Token Bucket, Sliding Window Log & Concurrency

> **Problem Scope:** Design a production-grade API Rate Limiter (Stripe / Cloudflare / LeetCode 359) supporting interchangeable algorithms (Token Bucket, Sliding Window Log, Fixed Window), lock-free or striped concurrency, HTTP 429 metadata (`X-RateLimit-Remaining`, `Retry-After`), and multi-tier client quotas.

> [!TIP]
> **Everyday Analogy — Arcade Coin Bucket vs. Nightclub Bouncer Clipboard:**
> - **Token Bucket** works like an arcade coin bucket that holds at most `N` coins and refills at a steady drip. If a player walks up to a full bucket, they can spend several coins in a quick burst right away; once it runs dry, they simply wait for the next coin to drip in.
> - **Sliding Window Log** works like a nightclub bouncer holding a rolling clipboard of exact entry timestamps. Every time a new guest arrives, the bouncer crosses off timestamps older than the last 60 seconds and only lets the guest in if the remaining tally is under capacity—eliminating midnight crowd surges at the top of the hour.

---

## 🏛️ Phase 1: Requirements & Non-Functional Requirements (NFRs)

Every API gateway sits directly on the hot path of incoming traffic, so the rate limiter has to make accurate allow-or-deny decisions before a request ever touches a backend service. Before jumping into classes or locks, lock in both the behaviors callers expect and the strict performance guardrails that keep the limiter from becoming a bottleneck itself.

### Functional Requirements

In a real production gateway, different customers and endpoints need different throttling rules, and callers need clear feedback whenever they are slowed down. The functional scope captures those four expectations:

1. **Configurable Client Quotas:** The limiter identifies and tracks each caller independently by API Key, User ID, or Client IP Address so one noisy tenant never eats into another tenant's quota.
2. **Multiple Rate-Limiting Strategies (Strategy Pattern):** Operators must be able to swap algorithms without rewriting gateway middleware:
   - **Token Bucket:** Allows short bursts up to the configured bucket capacity while refilling tokens continuously at a sustained steady rate.
   - **Sliding Window Log:** Enforces a strict rolling time boundary (for example, at most 100 requests in any rolling 60-second window) so callers cannot exploit clock-boundary resets for a `2x` spike.
   - **Fixed Window Counter:** Offers a lightweight baseline that resets its counter on fixed clock boundaries when occasional boundary bursts are acceptable.
3. **HTTP 429 Header Emitting:** Each evaluation returns a structured admission decision containing `IsAllowed`, `RemainingTokens` (how much quota is left right now), and `RetryAfter` (how long a throttled caller should wait before retrying).
4. **Pluggable Storage Backend:** The default implementation runs in memory for maximum speed, while keeping clean seams so you can swap in a distributed Redis store as soon as traffic spans multiple gateway pods.

### Non-Functional Requirements

Because the limiter runs in front of *every single* HTTP request, even small inefficiencies multiply fast at scale. Three non-functional requirements drive every design decision that follows:

1. **Ultra-Low Latency (`< 5 microseconds` in-memory):** A rate limiter must stay nearly invisible compared to the downstream database call or microservice hop it protects. Adding milliseconds of lock wait or garbage-collection churn inside the gateway directly hurts tail latency (`p99`) for every healthy caller on the platform.
2. **Concurrency & Lock Striping:** Under heavy parallel traffic, putting a single global lock around the whole rate limiter turns every CPU core into a queue. By striping locks per client, a burst of requests from Client A never blocks or slows down requests from Client B.
3. **Zero Boundary Spikes:** A naive fixed-window counter lets a client fire 100 requests at `11:59:59` and another 100 requests at `12:00:01`, dumping `200` requests onto your backend inside two seconds. Supporting rolling-window tracking protects downstream services from those sudden `2x` surges.

---

## 🏛️ Phase 2: Core Domain Contracts

With the functional and non-functional guardrails agreed on, the next step is to define thin, immutable contracts that separate *what* the gateway asks from *how* each algorithm tracks state. Keeping these interfaces minimal follows the Interface Segregation Principle (`SOLID 'I'`) and lets you test or swap strategies in isolation.

```csharp
public record RateLimitResult(bool IsAllowed, int RemainingTokens, TimeSpan RetryAfter);

public interface IRateLimitStrategy
{
    string StrategyName { get; }
    RateLimitResult ShouldAllow(string clientId, int cost = 1);
}

public interface IClientQuotaPolicy
{
    int GetCapacity(string clientId);
    int GetRefillRatePerSecond(string clientId);
}
```

Here, `RateLimitResult` acts as an immutable value object so callers can safely read and serialize HTTP headers without worrying about shared mutable state. `IRateLimitStrategy` exposes just the single decision method the gateway middleware needs, while `IClientQuotaPolicy` leaves room to plug in tiered customer plans (free, pro, enterprise) later without changing the core engine.

---

## 🏛️ Phase 3: Class & Flow Modeling

Those minimal contracts map directly onto the runtime decision flow below. When a request enters `RateLimiterService`, the service delegates to whichever `IRateLimitStrategy` is wired in, looks up that caller's isolated state object in a thread-safe dictionary, and returns a `RateLimitResult` describing whether the request proceeds or receives an HTTP `429`.

### Rate Limiter Decision Architecture
```mermaid
flowchart TD
    Req["📥 Incoming API Request<br/>(Client, Cost)"] --> Lookup["🔍 Lookup Client State<br/>ConcurrentDictionary"]
    Lookup --> Strat{"Strategy Selected"}

    Strat -->|"🪙 Token Bucket"| TB["Lazy Refill via Monotonic Clock<br/>Clamp to Max Capacity"]
    TB --> CheckTB{"Tokens >= Cost?"}
    CheckTB -->|"✅ Yes"| AllowTB["Deduct Cost Tokens<br/>Return IsAllowed = true"]
    CheckTB -->|"❌ No"| RejectTB["Return HTTP 429<br/>with Retry-After"]

    Strat -->|"📋 Sliding Window Log"| SW["Evict Timestamps Older Than<br/>Now - WindowDuration"]
    SW --> CheckSW{"Count + Cost <= Max?"}
    CheckSW -->|"✅ Yes"| AllowSW["Append Current Timestamp<br/>Return IsAllowed = true"]
    CheckSW -->|"❌ No"| RejectSW["Return HTTP 429<br/>with Retry-After"]

    style Req fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style AllowTB fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style AllowSW fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style RejectTB fill:#ffebee,stroke:#c62828,color:#b71c1c
    style RejectSW fill:#ffebee,stroke:#c62828,color:#b71c1c
```

The class diagram shows how those responsibilities stay loosely coupled in code. `RateLimiterService` depends only on the `IRateLimitStrategy` interface, so adding a new algorithm—such as a Sliding Window Counter or a Redis-backed implementation—never requires editing the service orchestrator.

### Domain Class Diagram
```mermaid
classDiagram
    direction TB

    class RateLimitResult {
        +bool IsAllowed
        +int RemainingTokens
        +TimeSpan RetryAfter
    }

    class IRateLimitStrategy {
        <<interface>>
        +StrategyName string
        +ShouldAllow(string clientId, int cost) RateLimitResult
    }

    class TokenBucketStrategy {
        -ConcurrentDictionary~string, ClientBucket~ _buckets
        -int _capacity
        -double _refillPerSecond
        +ShouldAllow(string, int) RateLimitResult
    }

    class SlidingWindowLogStrategy {
        -ConcurrentDictionary~string, ClientLog~ _logs
        -int _maxRequests
        -TimeSpan _windowDuration
        +ShouldAllow(string, int) RateLimitResult
    }

    class RateLimiterService {
        -IRateLimitStrategy _strategy
        +EvaluateRequest(string clientId, int cost) RateLimitResult
    }

    IRateLimitStrategy <|.. TokenBucketStrategy
    IRateLimitStrategy <|.. SlidingWindowLogStrategy
    RateLimiterService o-- IRateLimitStrategy
    RateLimiterService ..> RateLimitResult
```

---

## 🏛️ Phase 4: Patterns & Concurrency Architecture

Before writing production code, it helps to connect each requirement from Phase 1 directly to a deliberate pattern or concurrency choice. That way, you can explain *why* every lock and data structure exists instead of simply naming patterns.

1. **Strategy Pattern (`IRateLimitStrategy`):** By hiding Token Bucket and Sliding Window Log behind one interface, the API gateway middleware stays completely unaware of how quotas are counted. You can even run different strategies for different endpoints (for example, Token Bucket for general reads and Sliding Window Log for login attempts) with zero code duplication.
2. **Lock Striping per Client (`ConcurrentDictionary<string, ClientState>`):** Instead of locking the entire map while updating counters, each client gets its own tiny state object with its own private lock. Two concurrent requests from the same client serialize safely on that client's lock, while thousands of other clients proceed in parallel with zero contention.
3. **Lazy Continuous Refill:** Spawning a background timer thread to drip tokens into millions of idle buckets every millisecond wastes CPU and memory. Computing the refill lazily on request arrival—multiplying elapsed monotonic seconds by the refill rate—gives exact continuous refill precision with zero background overhead.
4. **Monotonic Clocks Over Wall-Clock Time:** Wall clocks can jump backward during NTP synchronization or leap seconds, which can accidentally produce negative elapsed times or stall a client's bucket. Measuring elapsed durations with monotonic tick counters (`Stopwatch.GetTimestamp()` in .NET and `time.monotonic()` in Python) guarantees time only ever moves forward inside a single host.
5. **Boundary Spike Elimination:** The Sliding Window Log stores exact arrival timestamps in an ordered queue (deque / linked list). On every request, it evicts expired entries older than `now - windowDuration` from the front, which guarantees that no rolling window ever exceeds the configured limit.

---

## 🏛️ Phase 5: Production-Ready Idiomatic Implementations

### C# (.NET 8 / 9) Primary Implementation

Both strategies below use monotonic timestamps via `Stopwatch.GetTimestamp()` and `Stopwatch.Frequency` so NTP clock adjustments never corrupt elapsed-time calculations.

```csharp
using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Diagnostics;

namespace RateLimiterEngine;

public record RateLimitResult(bool IsAllowed, int RemainingTokens, TimeSpan RetryAfter);

public interface IRateLimitStrategy
{
    string StrategyName { get; }
    RateLimitResult ShouldAllow(string clientId, int cost = 1);
}

// -------------------- 1. Token Bucket Strategy --------------------
public class TokenBucketStrategy : IRateLimitStrategy
{
    private readonly int _capacity;
    private readonly double _refillPerSecond;
    // Lock striping: ConcurrentDictionary isolates state lookup without a global lock.
    private readonly ConcurrentDictionary<string, ClientBucket> _buckets = new();

    public string StrategyName => "TokenBucket";

    public TokenBucketStrategy(int capacity, double refillPerSecond)
    {
        if (capacity <= 0)
            throw new ArgumentOutOfRangeException(nameof(capacity), "Capacity must be positive.");
        if (refillPerSecond <= 0)
            throw new ArgumentOutOfRangeException(nameof(refillPerSecond), "Refill rate must be positive.");

        _capacity = capacity;
        _refillPerSecond = refillPerSecond;
    }

    public RateLimitResult ShouldAllow(string clientId, int cost = 1)
    {
        if (string.IsNullOrWhiteSpace(clientId))
            throw new ArgumentException("Client ID cannot be empty.", nameof(clientId));
        if (cost <= 0)
            throw new ArgumentOutOfRangeException(nameof(cost), "Cost must be positive.");

        var bucket = _buckets.GetOrAdd(clientId, _ => new ClientBucket(_capacity));
        return bucket.TryConsume(cost, _capacity, _refillPerSecond);
    }

    private class ClientBucket
    {
        private double _tokens;
        private long _lastRefillTimestamp;
        // Per-client lock ensures Client A's burst never blocks Client B's requests.
        private readonly object _lock = new();

        public ClientBucket(int capacity)
        {
            _tokens = capacity;
            // Use monotonic ticks instead of wall-clock UtcNow to stay immune to NTP jumps.
            _lastRefillTimestamp = Stopwatch.GetTimestamp();
        }

        public RateLimitResult TryConsume(int cost, int capacity, double refillRate)
        {
            lock (_lock)
            {
                // Lazy refill: compute accrued tokens on arrival rather than running a background timer.
                var now = Stopwatch.GetTimestamp();
                var elapsedSec = (now - _lastRefillTimestamp) / (double)Stopwatch.Frequency;

                if (elapsedSec > 0)
                {
                    _tokens = Math.Min(capacity, _tokens + (elapsedSec * refillRate));
                    _lastRefillTimestamp = now;
                }

                if (_tokens >= cost)
                {
                    _tokens -= cost;
                    return new RateLimitResult(true, (int)_tokens, TimeSpan.Zero);
                }

                var tokensNeeded = cost - _tokens;
                var waitSeconds = tokensNeeded / refillRate;
                // Round up with Math.Ceiling so HTTP Retry-After (whole seconds) never tells
                // a client to retry a fraction of a second too early and immediately hit 429 again.
                return new RateLimitResult(false, (int)_tokens, TimeSpan.FromSeconds(Math.Ceiling(waitSeconds)));
            }
        }
    }
}

// -------------------- 2. Sliding Window Log Strategy --------------------
public class SlidingWindowLogStrategy : IRateLimitStrategy
{
    private readonly int _maxRequests;
    private readonly TimeSpan _windowDuration;
    // Lock striping: each client ID maps to its own isolated timestamp queue and lock.
    private readonly ConcurrentDictionary<string, ClientLog> _logs = new();

    public string StrategyName => "SlidingWindowLog";

    public SlidingWindowLogStrategy(int maxRequests, TimeSpan windowDuration)
    {
        if (maxRequests <= 0)
            throw new ArgumentOutOfRangeException(nameof(maxRequests), "Max requests must be positive.");
        if (windowDuration <= TimeSpan.Zero)
            throw new ArgumentOutOfRangeException(nameof(windowDuration), "Window duration must be positive.");

        _maxRequests = maxRequests;
        _windowDuration = windowDuration;
    }

    public RateLimitResult ShouldAllow(string clientId, int cost = 1)
    {
        if (string.IsNullOrWhiteSpace(clientId))
            throw new ArgumentException("Client ID cannot be empty.", nameof(clientId));
        if (cost <= 0)
            throw new ArgumentOutOfRangeException(nameof(cost), "Cost must be positive.");

        var clientLog = _logs.GetOrAdd(clientId, _ => new ClientLog());
        return clientLog.TryConsume(cost, _maxRequests, _windowDuration);
    }

    private class ClientLog
    {
        private readonly LinkedList<long> _timestamps = new();
        // Per-client lock keeps eviction and insertion atomic without blocking other clients.
        private readonly object _lock = new();

        public RateLimitResult TryConsume(int cost, int maxRequests, TimeSpan windowDuration)
        {
            lock (_lock)
            {
                // Guard against a weighted request whose cost exceeds the entire window quota.
                if (cost > maxRequests)
                    return new RateLimitResult(false, 0, TimeSpan.FromSeconds(Math.Ceiling(windowDuration.TotalSeconds)));

                // Use monotonic ticks so backward NTP clock adjustments cannot keep stale entries alive.
                var now = Stopwatch.GetTimestamp();
                var windowTicks = (long)(windowDuration.TotalSeconds * Stopwatch.Frequency);
                var cutoff = now - windowTicks;

                // Evict entries that have fallen outside the rolling window.
                while (_timestamps.Count > 0 && _timestamps.First!.Value < cutoff)
                {
                    _timestamps.RemoveFirst();
                }

                if (_timestamps.Count + cost <= maxRequests)
                {
                    for (var i = 0; i < cost; i++)
                    {
                        _timestamps.AddLast(now);
                    }
                    var remaining = maxRequests - _timestamps.Count;
                    return new RateLimitResult(true, remaining, TimeSpan.Zero);
                }

                // Compute wait time until the oldest entry expires; round up for HTTP Retry-After semantics.
                var oldest = _timestamps.First!.Value;
                var ticksUntilExpiry = (oldest + windowTicks) - now;
                var waitSeconds = ticksUntilExpiry > 0 ? ticksUntilExpiry / (double)Stopwatch.Frequency : 0.0;
                var retryAfter = TimeSpan.FromSeconds(Math.Ceiling(waitSeconds));

                return new RateLimitResult(false, 0, retryAfter);
            }
        }
    }
}

// -------------------- Orchestrator Service --------------------
public class RateLimiterService
{
    private readonly IRateLimitStrategy _strategy;

    public RateLimiterService(IRateLimitStrategy strategy)
    {
        _strategy = strategy ?? throw new ArgumentNullException(nameof(strategy));
    }

    public RateLimitResult EvaluateRequest(string clientId, int cost = 1) =>
        _strategy.ShouldAllow(clientId, cost);
}
```

---

### Python (3.11+) Secondary Implementation

The Python counterpart mirrors the exact same monotonic clock (`time.monotonic()`), per-client lock striping, lazy refill math, and whole-second `math.ceil` rounding for `Retry-After`.

```python
from __future__ import annotations
from abc import ABC, abstractmethod
from collections import deque
from dataclasses import dataclass
import math
import threading
import time
from typing import Dict


@dataclass(frozen=True)
class RateLimitResult:
    is_allowed: bool
    remaining_tokens: int
    retry_after_seconds: int


class RateLimitStrategy(ABC):
    @property
    @abstractmethod
    def strategy_name(self) -> str:
        pass

    @abstractmethod
    def should_allow(self, client_id: str, cost: int = 1) -> RateLimitResult:
        pass


# -------------------- Token Bucket Strategy --------------------
class TokenBucketStrategy(RateLimitStrategy):
    def __init__(self, capacity: int, refill_per_second: float):
        if capacity <= 0:
            raise ValueError("Capacity must be positive.")
        if refill_per_second <= 0:
            raise ValueError("Refill rate must be positive.")

        self.capacity = capacity
        self.refill_rate = refill_per_second
        self._buckets: Dict[str, TokenBucketStrategy._Bucket] = {}
        # Map-level lock is held only briefly to look up or create a client's bucket.
        self._map_lock = threading.RLock()

    @property
    def strategy_name(self) -> str:
        return "TokenBucket"

    class _Bucket:
        def __init__(self, capacity: int):
            self.tokens = float(capacity)
            # Use monotonic time so NTP wall-clock jumps never distort elapsed intervals.
            self.last_refill = time.monotonic()
            # Per-client lock striping: Client A's lock never blocks Client B.
            self.lock = threading.RLock()

        def try_consume(self, cost: int, capacity: int, refill_rate: float) -> RateLimitResult:
            with self.lock:
                # Lazy refill: calculate tokens earned since the previous request instead of using timers.
                now = time.monotonic()
                elapsed = now - self.last_refill

                if elapsed > 0:
                    self.tokens = min(float(capacity), self.tokens + (elapsed * refill_rate))
                    self.last_refill = now

                if self.tokens >= cost:
                    self.tokens -= cost
                    return RateLimitResult(
                        is_allowed=True,
                        remaining_tokens=int(self.tokens),
                        retry_after_seconds=0,
                    )

                needed = cost - self.tokens
                # Round up with math.ceil so HTTP Retry-After (integer seconds) avoids premature retries.
                wait_sec = math.ceil(needed / refill_rate)
                return RateLimitResult(
                    is_allowed=False,
                    remaining_tokens=int(self.tokens),
                    retry_after_seconds=wait_sec,
                )

    def should_allow(self, client_id: str, cost: int = 1) -> RateLimitResult:
        if not client_id or not client_id.strip():
            raise ValueError("Client ID cannot be empty.")
        if cost <= 0:
            raise ValueError("Cost must be positive.")

        with self._map_lock:
            if client_id not in self._buckets:
                self._buckets[client_id] = self._Bucket(self.capacity)
            bucket = self._buckets[client_id]

        # Acquire only the client's striped lock outside the map lock.
        return bucket.try_consume(cost, self.capacity, self.refill_rate)


# -------------------- Sliding Window Log Strategy --------------------
class SlidingWindowLogStrategy(RateLimitStrategy):
    def __init__(self, max_requests: int, window_duration_sec: float):
        if max_requests <= 0:
            raise ValueError("Max requests must be positive.")
        if window_duration_sec <= 0:
            raise ValueError("Window duration must be positive.")

        self.max_requests = max_requests
        self.window_duration_sec = window_duration_sec
        self._logs: Dict[str, SlidingWindowLogStrategy._Log] = {}
        # Map-level lock protects dictionary mutation only, not window pruning.
        self._map_lock = threading.RLock()

    @property
    def strategy_name(self) -> str:
        return "SlidingWindowLog"

    class _Log:
        def __init__(self):
            self.timestamps: deque[float] = deque()
            # Per-client lock keeps eviction and append atomic for this client alone.
            self.lock = threading.RLock()

        def try_consume(self, cost: int, max_reqs: int, window_sec: float) -> RateLimitResult:
            with self.lock:
                # Guard against a single weighted request exceeding the whole window limit.
                if cost > max_reqs:
                    return RateLimitResult(
                        is_allowed=False,
                        remaining_tokens=0,
                        retry_after_seconds=math.ceil(window_sec),
                    )

                # Use monotonic clock to match the C# implementation and avoid NTP drift bugs.
                now = time.monotonic()
                cutoff = now - window_sec

                # Evict expired timestamps from the front of the rolling window.
                while self.timestamps and self.timestamps[0] < cutoff:
                    self.timestamps.popleft()

                if len(self.timestamps) + cost <= max_reqs:
                    for _ in range(cost):
                        self.timestamps.append(now)
                    remaining = max_reqs - len(self.timestamps)
                    return RateLimitResult(
                        is_allowed=True,
                        remaining_tokens=remaining,
                        retry_after_seconds=0,
                    )

                oldest = self.timestamps[0]
                wait_sec = max(0.0, (oldest + window_sec) - now)
                # Round up with math.ceil so clients do not retry before the oldest slot actually expires.
                return RateLimitResult(
                    is_allowed=False,
                    remaining_tokens=0,
                    retry_after_seconds=math.ceil(wait_sec),
                )

    def should_allow(self, client_id: str, cost: int = 1) -> RateLimitResult:
        if not client_id or not client_id.strip():
            raise ValueError("Client ID cannot be empty.")
        if cost <= 0:
            raise ValueError("Cost must be positive.")

        with self._map_lock:
            if client_id not in self._logs:
                self._logs[client_id] = self._Log()
            client_log = self._logs[client_id]

        return client_log.try_consume(cost, self.max_requests, self.window_duration_sec)


# -------------------- Orchestrator Service --------------------
class RateLimiterService:
    def __init__(self, strategy: RateLimitStrategy):
        self._strategy = strategy

    def evaluate_request(self, client_id: str, cost: int = 1) -> RateLimitResult:
        return self._strategy.should_allow(client_id, cost)
```

---

## 🏛️ Phase 6: Extensibility Drill & Edge Cases

| Edge Case | Failure Mode / Trap | Production Solution |
| :--- | :--- | :--- |
| **Distributed Multi-Server Desynchronization** | Client hits 10 different web server pods, getting 10x the allowed rate limit. | Move state to **Redis** using an atomic Lua script executing Token Bucket logic on the centralized Redis node. |
| **Fixed Window Boundary Spike** | Client sends 100 requests at 11:59:59 and 100 requests at 12:00:01 (200 req in 2s). | Use `SlidingWindowLogStrategy` or `TokenBucketStrategy` which smooths consumption continuously. |
| **Memory Exhaustion on Inactive Clients** | Millions of one-time bots populate `_buckets` map without returning. | Background eviction worker sweeps buckets with `lastRefill` older than 1 hour; or wrap dictionary with an LRU cache eviction policy. |
| **Clock Skew / NTP Time Jumps** | Server time shifts backward by 2 seconds during leap second or NTP sync. | Use monotonic tick counters (`Stopwatch.GetTimestamp()` in .NET, `time.monotonic()` in Python) rather than wall-clock time for delta measurements. |
| **Costed Requests (Weighted Endpoints)** | Heavy search endpoint costs 5 tokens; lightweight health-check costs 1 token. | The `cost` parameter decrements multiple tokens atomically in `TryConsume(cost)`. |

---

## 🎙️ 45-Minute Narration Tip

In a live senior LLD interview, structure your explanation as a clear evolution rather than dumping every algorithm at once:

1. **Lead with Token Bucket:** Start by recommending Token Bucket as your default production strategy. Call out why it works well for real APIs—it uses constant `O(1)` memory per client, refills lazily with monotonic timestamps, and naturally absorbs short legitimate bursts up to bucket capacity.
2. **Pivot to Sliding Window Log on Boundary Bursts:** When the interviewer pushes back on strict rolling quotas or asks about a `2x` spike at a fixed-window boundary, swap in `SlidingWindowLogStrategy` behind the same `IRateLimitStrategy` interface. Acknowledge the trade-off explicitly: exact rolling accuracy costs `O(maxRequests)` memory per client to store timestamps.
3. **Close with Distributed Extensibility:** Wrap up the final few minutes by explaining how you scale beyond a single gateway pod. Keeping state behind `IRateLimitStrategy` lets you replace the in-memory `ConcurrentDictionary` with a centralized **Redis** script (Lua) so check-and-decrement stays atomic across dozens of stateless servers without cross-pod race conditions.
