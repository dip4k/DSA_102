# 05. Resilient API Aggregator & Scatter-Gather (Family 6: Gateway & Resilience)

In modern distributed microservices and Backend-for-Frontend (BFF) architectures at companies like Netflix, Amazon, Meta, and Uber, a single user request often needs data from several internal services before the screen can render. Rather than making the browser juggle five separate network calls over a slow mobile connection, an **API Aggregator** stands at the edge, fans out requests internally over a fast datacenter network, and stitches the answers into one unified response. This interview problem tests whether you can balance speed, partial reliability, and resource safety using **Parallel Fanout (Scatter-Gather)**, **Timeout Budgets**, **Circuit Breakers**, **Graceful Degradation**, and **Connection Pooling**.

### The Everyday Analogy: The Restaurant Expeditor

Think of an API Aggregator as the **expeditor standing at the kitchen pass** of a busy restaurant. When a table places an order, the expeditor does not wait for the grill cook to finish the steak before handing the salad ticket to the cold station, and then wait for the salad before starting dessert. Instead, the expeditor fires all three tickets **simultaneously** and starts a strict **15-minute table timer**.

If the dessert oven breaks down and falls behind schedule, the expeditor does not throw away the hot steak and fresh salad and tell the guests to go home hungry. Instead, the expeditor sends out the main meal right on time with a polite note that dessert is temporarily unavailable, and stops sending new tickets to the broken oven until the chef signals it is working again. That kitchen routine mirrors every pattern in this guide: simultaneous tickets are **scatter-gather fanout**, the 15-minute clock is a **linked deadline budget**, serving the meal without dessert is **graceful degradation**, and pausing tickets to the broken oven is a **circuit breaker**.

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

    style P1 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style P2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style P3 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style P4 fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style P5 fill:#e0f7fa,stroke:#00838f,color:#006064
    style P6 fill:#fce4ec,stroke:#ad1457,color:#880e4f
```

---

## Phase 1: Scope & Non-Functional Requirements (NFRs)

Before writing a single line of code in an interview, lock down what the aggregator fetches, how long it is allowed to wait, and what happens when one dependency misbehaves. Clarity here prevents you from over-engineering features nobody asked for.

### Functional Requirements (In-Scope)

When a client calls `GetDashboardAsync(userId)`, the aggregator concurrently queries three downstream microservices. `UserService` holds the user's profile and membership tier, so it is fast and critical to rendering the page. `OrderService` returns recent transaction history at moderate speed. `RecommendationService` serves machine-learning product rankings, which are compute-heavy, noticeably slower, and occasionally flaky.

The entire aggregation call must respect a **strict global deadline of 1,500 milliseconds**. Even if one upstream service hangs silently, the aggregator cannot hold the client hostage past that budget.

When an optional or failing dependency times out, throws an error, or trips its circuit breaker, the system chooses **graceful partial degradation** over failing fast with an HTTP `500 Internal Server Error`. Think of what happens on a shopping homepage: if the user can still see their profile and track their recent orders while the "Recommended for You" carousel quietly hides or shows a fallback list, the product stays useful and conversion does not collapse. Returning `200 OK` with an explicit `IsDegraded = true` flag preserves availability for the customer while still letting downstream telemetry, logging, and front-end UI banners know the response is incomplete.

Finally, the aggregator wraps unreliable dependencies in a **Circuit Breaker** that trips open after **5 consecutive failures** (or equivalent failure threshold in production pipelines). Failing fast when a dependency is already down protects both your own thread pool and the struggling downstream service, giving it breathing room to recover instead of burying it under retry storms.

### Non-Functional Requirements (NFRs)

Because this gateway sits on the hot path for every page load, it must avoid **thread starvation** by using non-blocking asynchronous I/O (`await Task.WhenAll` in C# and `asyncio.gather` in Python) rather than blocking threads while waiting on network sockets. It must also defend against **socket exhaustion** by reusing pooled connections via `IHttpClientFactory` in .NET (or a shared async HTTP session in Python), preventing thousands of orphaned sockets from piling up in the operating system's `TIME_WAIT` state during traffic spikes.

---

## Phase 2: Core Domain Model & Interface Contracts

Good Low-Level Design separates what the aggregator *needs* from how each microservice happens to be called over HTTP. We keep our DTOs immutable using C# `record` types so concurrent tasks can safely share results without worrying about accidental mutation.

Notice one subtle contract detail that catches many senior engineers in interviews: **how does the aggregator know a response was degraded?** If a resilient client catches an exception internally and silently returns an empty list `[]`, the caller cannot tell the difference between "this brand-new user has zero recommendations" and "the recommendation service crashed and we returned a fallback." Wrapping optional client responses in a small generic `ServiceResult<T>` record solves this cleanly by carrying an explicit `IsFallback` flag and optional `ErrorReason` alongside the payload.

### Aggregator Contracts & DTOs (C#)

```csharp
namespace ResilientApiAggregator;

// Immutable domain DTOs returned by downstream services
public record UserProfileDto(Guid UserId, string FullName, string Tier);
public record OrderSummaryDto(Guid OrderId, decimal Amount, string Status);
public record RecommendationDto(string ProductId, string Title, double Score);

// Explicit wrapper so fallback responses are never mistaken for legitimate empty results
public record ServiceResult<T>(T Data, bool IsFallback = false, string? ErrorReason = null);

// Unified BFF payload returned to the client
public record DashboardResponse(
    UserProfileDto? User,
    IReadOnlyList<OrderSummaryDto> RecentOrders,
    IReadOnlyList<RecommendationDto> Recommendations,
    bool IsDegraded);

// Thin, ISP-compliant service contracts
public interface IDashboardAggregatorService
{
    Task<DashboardResponse> GetDashboardAsync(Guid userId, CancellationToken ct = default);
}

public interface IUserServiceClient
{
    Task<UserProfileDto?> GetProfileAsync(Guid userId, CancellationToken ct);
}

public interface IOrderServiceClient
{
    Task<IReadOnlyList<OrderSummaryDto>> GetOrdersAsync(Guid userId, CancellationToken ct);
}

public interface IRecommendationClient
{
    Task<ServiceResult<IReadOnlyList<RecommendationDto>>> GetRecommendationsAsync(Guid userId, CancellationToken ct);
}
```

---

## Phase 3: Class & Sequence Modeling

Visualizing the interaction over time makes the difference between sequential waiting and parallel fanout immediately obvious. In the sequence diagram below, all three downstream calls leave the aggregator at roughly the same moment. Even though `RecommendationService` fails with a timeout, the aggregator still returns a valid partial dashboard using the data it already gathered.

### Scatter-Gather Sequence Diagram

```mermaid
sequenceDiagram
    autonumber
    actor Client
    participant BFF as DashboardAggregator
    participant UserSvc as UserService (50ms)
    participant OrderSvc as OrderService (200ms)
    participant RecSvc as RecommendationSvc (Flaky)

    Client->>BFF: GET /dashboard/{userId} (Budget: 1500ms)

    par Concurrent Scatter
        BFF->>UserSvc: GetProfileAsync()
        BFF->>OrderSvc: GetOrdersAsync()
        BFF->>RecSvc: GetRecommendationsAsync()
    end

    UserSvc-->>BFF: 200 OK (UserProfileDto)
    OrderSvc-->>BFF: 200 OK (OrderSummary List)
    RecSvc--xBFF: 504 Gateway Timeout (Breaker records failure)

    Note over BFF: ServiceResult marks IsFallback = true<br/>Response sets IsDegraded = true
    BFF-->>Client: 200 OK (Partial DashboardResponse)
```

### Circuit Breaker State Transition

The circuit breaker protects the aggregator from repeatedly waiting on a known-broken dependency. Just like an electrical breaker in a house trips when a wire shorts out, this state machine shifts between three clear states: `Closed` (traffic flows normally), `Open` (requests fail immediately with fallback), and `HalfOpen` (a single probe request tests whether the service has recovered).

```mermaid
stateDiagram-v2
    [*] --> Closed : Normal Traffic
    Closed --> Open : 5 Consecutive Failures
    Open --> HalfOpen : Break Duration Elapsed (30s)
    HalfOpen --> Closed : Trial Request Succeeds
    HalfOpen --> Open : Trial Request Fails
```

### Scenario Trace Table: Circuit Breaker Lifecycle

Walking through a concrete sequence of events helps you explain the state machine clearly during a live interview without hand-waving edge cases.

| Step | Event / Request Outcome | Failure Count | State Transition | Aggregator Action |
| :--- | :--- | :---: | :--- | :--- |
| 1 | Calls 1–4 fail with `504 Timeout` | 1 -> 4 | `Closed` -> `Closed` | Records failures and returns fallback (`IsDegraded = true`). |
| 2 | Call 5 fails with `504 Timeout` | 5 | `Closed` -> `Open` | Threshold reached; circuit trips open and starts the 30s cooldown timer. |
| 3 | Call 6 arrives at `t = 5s` | 5 | `Open` -> `Open` | Short-circuits immediately with zero network I/O; returns fallback. |
| 4 | Call 7 arrives at `t = 31s` | 5 | `Open` -> `HalfOpen` | Cooldown expired; exactly one trial probe is sent upstream. |
| 5 | Call 8 arrives while Call 7 is in flight | 5 | `HalfOpen` -> `HalfOpen` | Blocked from probing to prevent a thundering herd; returns fallback. |
| 6 | Call 7 trial probe succeeds (`200 OK`) | 0 | `HalfOpen` -> `Closed` | Resets counter to 0; normal traffic resumes. |

*(If the trial probe at Step 6 had failed instead, the breaker would transition straight back from `HalfOpen` to `Open` and restart the 30-second break window.)*

---

## Phase 4: Patterns & Concurrency Strategy

### 1. Why Sequential Awaiting Stacks Tail Latency

When you `await` each service call one after another, total response time equals the **sum** of every dependency's latency. In our example, `50ms + 200ms + 1200ms = 1450ms`, which leaves barely 50ms of headroom before breaching the 1,500ms SLA. Worse, as you add more downstream services or hit occasional `p99` spikes, the probability of a slow response compounds dramatically because every single service sits on the critical path.

By switching to the **Scatter-Gather pattern**, you kick off all independent network calls *before* awaiting any of them. Total latency collapses from the **sum** to the **maximum** of the individual calls (`max(50, 200, 1200) = 1200ms`). While the slow recommendation service is crunching rankings, the fast profile and order lookups finish in the background and wait cleanly in memory.

```csharp
// Anti-pattern: sequential awaiting stacks latency (50ms + 200ms + 1200ms = 1450ms)
var user = await _userClient.GetProfileAsync(id, token);
var orders = await _orderClient.GetOrdersAsync(id, token);
var recs = await _recClient.GetRecommendationsAsync(id, token);

// Production pattern: parallel scatter-gather bounds latency to the slowest call (max = 1200ms)
var userTask = _userClient.GetProfileAsync(id, token);
var ordersTask = _orderClient.GetOrdersAsync(id, token);
var recsTask = _recClient.GetRecommendationsAsync(id, token);
await Task.WhenAll(userTask, ordersTask, recsTask);
```

### 2. Bounding the Total SLA with Linked Cancellation Tokens

Running tasks in parallel alone is not enough if one upstream socket hangs for 30 seconds. A **linked `CancellationTokenSource`** combines two stop signals into one token: the incoming HTTP request token (triggered if the user closes the browser tab or navigates away) and an internal deadline timer (`CancelAfter(TimeSpan.FromMilliseconds(1500))`).

```csharp
using var timeoutCts = CancellationTokenSource.CreateLinkedTokenSource(clientToken);
timeoutCts.CancelAfter(TimeSpan.FromMilliseconds(1500));
```

Because that single linked token is passed into every downstream client call, whichever event happens first—client disconnect or the 1.5-second SLA expiring—cancels every in-flight HTTP call simultaneously. This immediately frees sockets and stops downstream services from wasting CPU computing an answer nobody will ever read. Wrapping the `CancellationTokenSource` in `using` guarantees its internal timer handle is disposed right when the request finishes, preventing subtle memory leaks under high load.

### 3. Explicit Degradation Over Silent Fallbacks

A classic production bug happens when an inner client catches exceptions and returns an empty collection directly. From the aggregator's perspective, the returned task looks completely healthy (`IsCompletedSuccessfully == true`), so dashboards falsely report `0%` degradation while users quietly lose their recommendations. Returning a `ServiceResult<T>` wrapper (with `IsFallback = true`) keeps both worlds clean: the inner client still shields the aggregator from exception-handling clutter, and the aggregator always knows the exact truth when setting `DashboardResponse.IsDegraded`.

---

## Phase 5: Idiomatic Production Code

### C# (.NET 8/9 with Polly v8 Resilience Pipelines)

The implementation below directly uses the DTOs, `ServiceResult<T>`, and interfaces (`IDashboardAggregatorService`, `IUserServiceClient`, `IOrderServiceClient`, `IRecommendationClient`) defined in Phase 2 without duplicating them.

> [!NOTE]
> In Polly v8, `CircuitBreakerStrategyOptions` evaluates failures using a percentage ratio inside a rolling time window rather than a pure consecutive-failure counter. Setting `MinimumThroughput = 5` and `FailureRatio = 0.5` means the breaker only trips after observing at least 5 requests in 30 seconds with at least half failing—matching the 5-failure threshold concept while avoiding false trips on a single transient blip during low traffic.

```csharp
namespace ResilientApiAggregator;

using System.Net.Http.Json;
using Polly;
using Polly.CircuitBreaker;
using Polly.Retry;

// Resilient Recommendation Client using Polly v8 and explicit fallback metadata
public class ResilientRecommendationClient : IRecommendationClient
{
    private readonly HttpClient _httpClient;
    private readonly ResiliencePipeline _pipeline;

    public ResilientRecommendationClient(HttpClient httpClient)
    {
        _httpClient = httpClient;

        // Retry transient blips briefly before counting against the circuit breaker.
        // MinimumThroughput = 5 aligns with our 5-failure threshold before opening the circuit.
        _pipeline = new ResiliencePipelineBuilder()
            .AddRetry(new RetryStrategyOptions
            {
                MaxRetryAttempts = 2,
                BackoffType = DelayBackoffType.Exponential,
                Delay = TimeSpan.FromMilliseconds(100)
            })
            .AddCircuitBreaker(new CircuitBreakerStrategyOptions
            {
                FailureRatio = 0.5,
                SamplingDuration = TimeSpan.FromSeconds(30),
                MinimumThroughput = 5,
                BreakDuration = TimeSpan.FromSeconds(30)
            })
            .Build();
    }

    public async Task<ServiceResult<IReadOnlyList<RecommendationDto>>> GetRecommendationsAsync(
        Guid userId,
        CancellationToken ct)
    {
        try
        {
            var data = await _pipeline.ExecuteAsync(async token =>
            {
                var response = await _httpClient.GetFromJsonAsync<List<RecommendationDto>>(
                    $"/recommendations/{userId}", token);
                return (IReadOnlyList<RecommendationDto>)(response ?? new List<RecommendationDto>());
            }, ct);

            // Genuine success: IsFallback stays false even if the user truly has 0 recommendations
            return new ServiceResult<IReadOnlyList<RecommendationDto>>(data, IsFallback: false);
        }
        catch (BrokenCircuitException ex)
        {
            // Explicit fallback: aggregator will reliably mark IsDegraded = true
            return new ServiceResult<IReadOnlyList<RecommendationDto>>(
                Array.Empty<RecommendationDto>(),
                IsFallback: true,
                ErrorReason: $"Circuit open: {ex.Message}");
        }
        catch (Exception ex)
        {
            // Graceful degradation on timeout or upstream error without hiding the fault
            return new ServiceResult<IReadOnlyList<RecommendationDto>>(
                Array.Empty<RecommendationDto>(),
                IsFallback: true,
                ErrorReason: ex.Message);
        }
    }
}

// Scatter-Gather Aggregator Service implementing IDashboardAggregatorService from Phase 2
public class DashboardAggregatorService : IDashboardAggregatorService
{
    private readonly IUserServiceClient _userClient;
    private readonly IOrderServiceClient _orderClient;
    private readonly IRecommendationClient _recClient;

    public DashboardAggregatorService(
        IUserServiceClient userClient,
        IOrderServiceClient orderClient,
        IRecommendationClient recClient)
    {
        _userClient = userClient;
        _orderClient = orderClient;
        _recClient = recClient;
    }

    public async Task<DashboardResponse> GetDashboardAsync(Guid userId, CancellationToken ct = default)
    {
        // Enforce strict 1,500ms global SLA budget linked to caller cancellation
        using var timeoutCts = CancellationTokenSource.CreateLinkedTokenSource(ct);
        timeoutCts.CancelAfter(TimeSpan.FromMilliseconds(1500));
        var token = timeoutCts.Token;

        // Scatter: start all three independent network calls concurrently
        var userTask = _userClient.GetProfileAsync(userId, token);
        var ordersTask = _orderClient.GetOrdersAsync(userId, token);
        var recsTask = _recClient.GetRecommendationsAsync(userId, token);

        // Gather: await wrapped tasks so one fault never short-circuits the others
        await Task.WhenAll(
            SafeAwaitAsync(userTask),
            SafeAwaitAsync(ordersTask),
            SafeAwaitAsync(recsTask)
        );

        // Inspect both task completion AND explicit IsFallback metadata
        var user = userTask.IsCompletedSuccessfully ? userTask.Result : null;
        var orders = ordersTask.IsCompletedSuccessfully ? ordersTask.Result : Array.Empty<OrderSummaryDto>();

        var recsResult = recsTask.IsCompletedSuccessfully
            ? recsTask.Result
            : new ServiceResult<IReadOnlyList<RecommendationDto>>(
                Array.Empty<RecommendationDto>(),
                IsFallback: true,
                ErrorReason: recsTask.Exception?.GetBaseException().Message ?? "Task canceled");

        bool isDegraded = !userTask.IsCompletedSuccessfully ||
                          !ordersTask.IsCompletedSuccessfully ||
                          !recsTask.IsCompletedSuccessfully ||
                          recsResult.IsFallback;

        return new DashboardResponse(user, orders, recsResult.Data, isDegraded);
    }

    private static async Task SafeAwaitAsync(Task task)
    {
        // Swallow here only because the caller inspects IsCompletedSuccessfully and logs faults
        try { await task; } catch { }
    }
}
```

---

### Python (3.11+ Implementation)

Notice how the Python `CircuitBreaker` aligns with the **5-failure threshold** in our diagram and uses `asyncio.Lock` plus a single-probe flag (`_probe_in_flight`) to guard `HALF_OPEN` transitions. Even though `asyncio` runs coroutines on a single-threaded event loop, holding an explicit lock prevents subtle interleaving bugs if a coroutine ever yields inside a state check and guarantees only one trial request probes a recovering dependency at a time.

```python
import asyncio
from dataclasses import dataclass
import time
from typing import Generic, List, Optional, TypeVar

T = TypeVar("T")

# 1. Domain DTOs and Explicit Result Wrapper
@dataclass(frozen=True)
class UserProfileDto:
    user_id: str
    full_name: str
    tier: str

@dataclass(frozen=True)
class OrderSummaryDto:
    order_id: str
    amount: float
    status: str

@dataclass(frozen=True)
class RecommendationDto:
    product_id: str
    title: str
    score: float

@dataclass(frozen=True)
class ServiceResult(Generic[T]):
    data: T
    is_fallback: bool = False
    error_reason: Optional[str] = None

@dataclass(frozen=True)
class DashboardResponse:
    user: Optional[UserProfileDto]
    orders: List[OrderSummaryDto]
    recommendations: List[RecommendationDto]
    is_degraded: bool

# 2. Async-Safe Circuit Breaker (default threshold = 5 to match diagram and prose)
class CircuitBreaker:
    def __init__(self, failure_threshold: int = 5, recovery_time_sec: float = 30.0):
        self.failure_threshold = failure_threshold
        self.recovery_time_sec = recovery_time_sec
        self.failure_count = 0
        self.state = "CLOSED"
        self.last_failure_time = 0.0
        # Guards HALF_OPEN so only one trial request probes a recovering service at a time
        self._probe_in_flight = False
        # Even on a single-threaded asyncio loop, awaiting between check and mutation
        # could interleave two coroutines; asyncio.Lock keeps state transitions atomic.
        self._lock = asyncio.Lock()

    async def can_execute(self) -> bool:
        async with self._lock:
            if self.state == "CLOSED":
                return True
            if self.state == "OPEN":
                if time.monotonic() - self.last_failure_time >= self.recovery_time_sec:
                    self.state = "HALF_OPEN"
                    self._probe_in_flight = True
                    return True
                return False
            # HALF_OPEN: block extra concurrent callers to prevent a thundering-herd probe
            if self._probe_in_flight:
                return False
            self._probe_in_flight = True
            return True

    async def record_success(self) -> None:
        async with self._lock:
            self.failure_count = 0
            self.state = "CLOSED"
            self._probe_in_flight = False

    async def record_failure(self) -> None:
        async with self._lock:
            self.failure_count += 1
            self.last_failure_time = time.monotonic()
            self._probe_in_flight = False
            # Re-open immediately if a HALF_OPEN trial fails or threshold is reached
            if self.state == "HALF_OPEN" or self.failure_count >= self.failure_threshold:
                self.state = "OPEN"

# 3. Aggregator Service with Parallel Scatter-Gather
class DashboardAggregatorService:
    def __init__(self) -> None:
        self.rec_circuit = CircuitBreaker(failure_threshold=5, recovery_time_sec=30.0)

    async def fetch_user(self, user_id: str) -> UserProfileDto:
        await asyncio.sleep(0.05)  # Fast 50ms profile lookup
        return UserProfileDto(user_id, "Alice Smith", "VIP")

    async def fetch_orders(self, user_id: str) -> List[OrderSummaryDto]:
        await asyncio.sleep(0.15)  # Moderate 150ms order lookup
        return [OrderSummaryDto("ord_101", 149.99, "Completed")]

    async def fetch_recommendations(self, user_id: str) -> ServiceResult[List[RecommendationDto]]:
        if not await self.rec_circuit.can_execute():
            # Early fallback with explicit flag so degradation is never hidden
            return ServiceResult([], is_fallback=True, error_reason="Circuit is OPEN or probing")

        try:
            await asyncio.sleep(0.40)  # Simulating slower ML upstream delay
            await self.rec_circuit.record_success()
            return ServiceResult(
                [RecommendationDto("rec_99", "Noise Cancelling Headphones", 0.98)],
                is_fallback=False,
            )
        except Exception as exc:
            await self.rec_circuit.record_failure()
            return ServiceResult([], is_fallback=True, error_reason=str(exc))

    async def get_dashboard(self, user_id: str) -> DashboardResponse:
        try:
            # Enforce strict 1.5-second global timeout across all concurrent coroutines
            async with asyncio.timeout(1.5):
                user_res, orders_res, recs_res = await asyncio.gather(
                    self.fetch_user(user_id),
                    self.fetch_orders(user_id),
                    self.fetch_recommendations(user_id),
                    return_exceptions=True,
                )

            user = user_res if isinstance(user_res, UserProfileDto) else None
            orders = orders_res if isinstance(orders_res, list) else []

            if isinstance(recs_res, ServiceResult):
                recs = recs_res.data
                recs_degraded = recs_res.is_fallback
            else:
                recs = []
                recs_degraded = True

            is_degraded = (
                isinstance(user_res, Exception)
                or isinstance(orders_res, Exception)
                or recs_degraded
            )
            return DashboardResponse(user, orders, recs, is_degraded)

        except TimeoutError:
            # Global SLA expired: return degraded response instead of hanging
            return DashboardResponse(None, [], [], is_degraded=True)
```

---

## Phase 6: Extensibility Drill & Interview Defense

### Staff Curveball 1: "How does `Task.WhenAll` behave when multiple services fail at once?"

Standard `await Task.WhenAll(tasks)` only re-throws the **first** encountered exception, even if all three microservices faulted. The remaining exceptions are still stored inside the returned task's `Task.Exception.InnerExceptions` property, which means naive `try { await Task.WhenAll(...); } catch (Exception ex)` code silently loses valuable failure telemetry from the other two services.

- **Interview Talk Track:** *"I avoid letting `Task.WhenAll` swallow concurrent failures. Either I await the combined task inside a wrapper and iterate `whenAllTask.Exception.InnerExceptions`, or—as in my aggregator—I wrap each branch safely and inspect `task.IsFaulted` plus `task.Exception` individually. That way, if both `OrderService` and `RecommendationService` time out, our structured logs and alerts capture both root causes in a single trace."*

### Staff Curveball 2: "What is Socket Exhaustion and how do you defend against it in production?"

Instantiating `using var client = new HttpClient()` inside a request handler creates a brand-new TCP connection for every incoming request. When `Dispose()` runs at the end of the method, the operating system does not release the port immediately; it keeps the socket in the `TIME_WAIT` state for up to 240 seconds to catch stray delayed packets. Under a load of 5,000 requests per second, the server quickly runs out of ephemeral ports and crashes with a `SocketException`.

- **Interview Talk Track:** *"On the other extreme, keeping a single static `HttpClient` forever solves port exhaustion but breaks DNS rotation when backend pods move to new IP addresses. In .NET 8/9, I solve both problems by registering typed clients with `IHttpClientFactory`. It pools and reuses the underlying `HttpMessageHandler` instances to prevent `TIME_WAIT` exhaustion, while rotating handlers on a configurable lifetime (default 2 minutes) so DNS updates propagate automatically."*
