# 🏗️ System Design Practice Worksheet: Design a Rate Limiter

> **Category:** Core Infrastructure | **Difficulty:** Easy | **Timebox:** 45 Minutes
> **Primary Patterns:** Distributed Counters, Sliding Window, Atomic Redis Lua

> [!TIP]
> **Everyday Analogy:** Think of a rate limiter like a **theme-park turnstile with a refillable token tray**. Tokens trickle back into the tray at a steady pace so normal visitors walk straight through without waiting, a sudden burst of guests can cleanly drain the tray to absorb short spikes, and once the tray hits zero the turnstile lights up red with a `Retry-After` wait time so the next visitor knows exactly when to step back up.

---

## 1. Requirements (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Before jumping into boxes and databases, I want to narrow down the scope so we build the right system for the next 40 minutes. A rate limiter sits directly on the critical path of every incoming API request, so latency and failure isolation matter just as much as counting accuracy. Let me confirm the core functional capabilities, non-functional targets, and traffic scale."*

### Functional Requirements
To keep the 45-minute design focused on the highest-impact decisions, we lock in four core capabilities that protect downstream services while keeping configuration flexible for platform teams.

1. **Enforce Configurable Limits:** The system must throttle incoming requests whenever a client identifier (`user_id`, `api_key`, or `ip_address`) exceeds its configured threshold for a specific endpoint or subscription tier (for example, `100 req/min` or `10 req/sec` with a burst allowance of `50`).
2. **Dynamic Rule Management (Control Plane):** Platform administrators must be able to create, update, and delete rate-limit rules by endpoint, HTTP method, client tier, and algorithm without restarting API gateway nodes.
3. **Transparent Client Feedback:** When a request is throttled, the gateway must immediately return `429 Too Many Requests` along with standard rate-limit headers (`Retry-After`, `X-RateLimit-Limit`, `X-RateLimit-Remaining`, and `X-RateLimit-Reset`), and it should include the remaining quota headers on allowed responses as well.
4. **Shadow / Dark-Launch Mode:** Administrators should be able to deploy new or stricter rules in a `log_only` mode to observe simulated rejections against live production traffic before flipping enforcement on.

**Out of Scope:** Billing and subscription management UI, user authentication or OAuth token issuance, full Layer-3/Layer-4 volumetric DDoS scrubbing (handled upstream by cloud WAF/CDN), and custom per-tenant analytics dashboards are intentionally excluded so we can focus on the core rate-limiting pipeline.

### Non-Functional Requirements
| Requirement | Target / Expectation | Why It Matters for Design |
| :--- | :--- | :--- |
| **Scale** | `1,000,000 QPS` average (`3,000,000 QPS` peak) across `100M` active keys; ~99:1 data-plane checks to control-plane rule updates | Eliminates relational databases from the hot path and requires a horizontally sharded in-memory counter store. |
| **Consistency vs. Availability** | Favor **Availability & Low Latency (AP)** for general APIs (**fail-open**); **Consistency (CP)** selectively for auth/payment routes (**fail-closed**) | A rate limiter outage must never take down the entire product; slight over-admission during network partitions is acceptable for public routes. |
| **Latency** | `< 5 ms` p99 overhead (`1–2 ms` in-VPC target) | The rate-limit check executes synchronously on every API request before reaching downstream services. |
| **Durability** | Rule configurations must be strongly durable (PostgreSQL); counter state is ephemeral and TTL-bound (Redis) | Losing a few seconds of counter state during a cache failover is tolerable, whereas losing billing/tier rules is not. |

### Back-of-the-Envelope Estimation (Only What Drives Design)
Our system needs to sustain `1,000,000 QPS` on average and `3,000,000 QPS` at peak across `100M` active client keys (`user_id`, `api_key`, or `ip_address`). Because every incoming API call triggers a synchronous check, the memory layout of each counter directly determines our infrastructure cost and cluster size.

Choosing an `O(1)` memory representation keeps that footprint small: a Token Bucket hash (`tokens`, `last_refreshed`) or a Sliding Window Counter (two integer counters plus TTL) takes roughly `100 bytes` per active key including Redis overhead, so `100M` active keys fit in `100M * 100 bytes = ~10 GB` of RAM inside a modest sharded Redis Cluster. By contrast, a Sliding Window Log (`ZSET`) storing `100` timestamps per user at `16 bytes` each would consume `~1.6 KB/user`, exploding to `160 GB` of RAM at `100M` concurrent users alongside `O(log N + M)` CPU trimming overhead.

On the compute side, a single Redis shard sustains roughly `100,000 ops/sec` reliably. To absorb `1M–3M QPS` while keeping per-shard CPU below `50%` headroom for traffic spikes and Lua script execution, we should provision a **30–40 shard Redis Cluster** with primary-replica failover pairs.

---

## 2. Core Entities (~4 minutes)

> 💭 **Thinking Out Loud:**
> *"Now that we know the scale and latency targets, let's separate our data into two clear planes: a durable Control Plane for rate-limit rules that rarely change, and a high-speed Data Plane in Redis for ephemeral request counters."*

> **Mental Cue:** Think of the **Control Plane vs. Data Plane** split like a **restaurant rulebook vs. a bouncer's clicker**—the rulebook (PostgreSQL) changes rarely and must never be lost, while the bouncer's clicker (Redis) updates on every single guest at lightning speed.

| Entity | Key Fields | Notes / Relationships |
| :--- | :--- | :--- |
| **`RateLimitRule`** | `rule_id`, `domain`, `endpoint_pattern`, `http_method`, `key_type`, `client_tier`, `algorithm`, `max_limit`, `window_seconds`, `refill_rate`, `mode`, `fail_policy`, `version` | Stored in PostgreSQL (Control Plane) and cached in local RAM on every API gateway. |
| **`TokenBucketState`** | `tokens`, `last_refreshed` | Stored in Redis Cluster as a Hash keyed by `rl:tb:{<client_id>}:<rule_id>` with auto-expiring TTL. |
| **`SlidingWindowState`** | `window_epoch`, `request_count` | Alternative `O(1)` Redis counter keyed by `rl:swc:{<client_id>}:<rule_id>:<window_epoch>`. |

### Concrete Schema & Indexes

#### Control Plane: Rule Configuration Store (PostgreSQL)
PostgreSQL serves as the single source of truth for rate-limit policies managed by platform teams. Because rules change infrequently compared to request traffic, every API gateway caches the active rule set in local RAM and never queries PostgreSQL on the hot path. The composite unique constraint below prevents conflicting rules for the same route and tier, while the `(domain, updated_at DESC)` index lets gateways pull incremental policy updates quickly on startup or reconnect.

```sql
CREATE TABLE rate_limit_rules (
    rule_id          UUID PRIMARY KEY,
    domain           VARCHAR(64) NOT NULL,                 -- e.g., 'public_api', 'auth'
    endpoint_pattern VARCHAR(255) NOT NULL,                -- e.g., '/v1/payments/*'
    http_method      VARCHAR(10) NOT NULL DEFAULT '*',
    key_type         VARCHAR(32) NOT NULL,                 -- 'USER_ID', 'API_KEY', 'IP'
    client_tier      VARCHAR(32) NOT NULL DEFAULT 'free',
    algorithm        VARCHAR(32) NOT NULL,                 -- 'TOKEN_BUCKET', 'SLIDING_WINDOW_COUNTER'
    max_limit        INT NOT NULL CHECK (max_limit > 0),
    window_seconds   INT NOT NULL CHECK (window_seconds > 0),
    refill_rate      DOUBLE PRECISION,                     -- tokens/sec (for TOKEN_BUCKET)
    mode             VARCHAR(16) NOT NULL DEFAULT 'enforce',    -- 'enforce' | 'log_only'
    fail_policy      VARCHAR(16) NOT NULL DEFAULT 'fail_open',  -- 'fail_open' | 'fail_closed'
    version          BIGINT NOT NULL DEFAULT 1,
    updated_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (domain, endpoint_pattern, http_method, key_type, client_tier)
);

CREATE INDEX idx_rules_domain_updated ON rate_limit_rules (domain, updated_at DESC);
```

#### Data Plane: Distributed Counter Store (Redis Cluster)
Every counter key uses a Redis Cluster hash tag (`{<client_id>}`) so that all rate-limit keys belonging to the same client route deterministically to the same shard. Co-locating a client's keys on one shard is essential because Redis executes multi-key Lua scripts atomically only when every referenced key lives in the same hash slot, avoiding cross-slot errors and extra network hops.

Before picking a data structure, it helps to weigh the exact memory-versus-precision trade-off. **Options A and B** rely on `O(1)` memory approximations—storing just a pair of numbers per active key—which keeps `100M` concurrent users inside roughly `10 GB` of RAM at the cost of tiny rounding or boundary approximations. **Option C** stores an exact timestamp log in a Redis Sorted Set (`ZSET`), which eliminates boundary error completely but grows linearly at `O(N)` per user; at `100` requests per minute, that jumps from `~10 GB` to `160 GB` of RAM alongside `O(log N + M)` trimming overhead, so it is best reserved for strict, low-volume endpoints like OTP verification or password resets.

- **Option A — Token Bucket (Hash, `O(1)` space):** Keyed as `rl:tb:{<client_id>}:<rule_id>`, each hash stores two fields: `tokens` (float) and `last_refreshed` (epoch ms). Setting the TTL to `ceil(max_limit / refill_rate) * 2` seconds automatically evicts idle clients once their buckets would have refilled completely.
- **Option B — Sliding Window Counter (String/Integer, `O(1)` space):** Keyed as `rl:swc:{<client_id>}:<rule_id>:<window_epoch>`, each entry stores a single integer request count for that fixed time slice. A TTL of `2 * window_seconds` retains both the current and previous windows long enough to compute a weighted sliding average.
- **Option C — Sliding Window Log (Sorted Set, `O(N)` space — strict low-volume endpoints only):** Keyed as `rl:swl:{<client_id>}:<rule_id>`, each member uses `score = timestamp_ms` and `member = <timestamp_ms>:<uuid>` so concurrent requests in the same millisecond stay unique. A TTL of `window_seconds` clears out stale timestamps automatically once a client goes quiet.

---

## 3. API / System Interface (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Next, I will define both the internal Data Plane interface used by our API gateways and the Control Plane endpoints used by administrators to manage rules safely without duplicate writes or race conditions."*

### Endpoint 1: Internal Rate-Limit Check (Data Plane)
In production, this runs as an in-process gateway middleware or a local Envoy `ext_authz` gRPC filter calling Redis directly to avoid an extra network hop.

```http
POST /internal/v1/ratelimit/check
Authorization: Bearer <internal_service_token>
Content-Type: application/json

{
  "client_id": "usr_123",
  "endpoint": "/v1/orders",
  "method": "POST",
  "cost": 1
}

-> 200 OK
{
  "allowed": true,
  "limit": 100,
  "remaining": 42,
  "reset_at": 1734860460
}
```

### Client-Facing Proxied Responses (Gateway Edge)
Once the gateway evaluates the internal rate-limit decision, it translates the result into standard HTTP status codes and response headers for the external caller. Returning clear quota headers on every response lets well-behaved clients pace themselves proactively, while rejecting throttled or oversized traffic right at the edge protects downstream services from wasted compute and network saturation.

- **Allowed (`200 OK` or downstream status):** The gateway forwards the request and attaches `X-RateLimit-Limit: 100`, `X-RateLimit-Remaining: 42`, and `X-RateLimit-Reset: 1734860460` so the client can track its remaining budget in real time.
- **Throttled (`429 Too Many Requests`):** The gateway short-circuits the request immediately without touching downstream services, returning `Retry-After: 12` alongside `X-RateLimit-Remaining: 0` so callers know when to retry.
- **Oversized Request (`413 Payload Too Large`):** Requests exceeding the maximum allowed body size are rejected at the gateway before rate-limit evaluation or downstream forwarding to guard memory and bandwidth.

### Endpoint 2: Create Rate-Limit Rule (Control Plane)
Administrators use this Control Plane endpoint to register new rate-limit policies safely with an `Idempotency-Key`, ensuring network retries never create duplicate rules. If a request supplies invalid thresholds (`max_limit <= 0`) or an unknown algorithm, the API returns `400 Bad Request`; if a rule already exists for the same `(domain, endpoint_pattern, http_method, key_type, client_tier)` tuple, it returns `409 Conflict`.

```http
POST /admin/v1/rules
Authorization: Bearer <admin_jwt_token>
Idempotency-Key: 550e8400-e29b-41d4-a716-446655440000
Content-Type: application/json

{
  "domain": "public_api",
  "endpoint_pattern": "/v1/payments/*",
  "http_method": "POST",
  "key_type": "USER_ID",
  "client_tier": "free",
  "algorithm": "TOKEN_BUCKET",
  "max_limit": 100,
  "window_seconds": 60,
  "refill_rate": 1.67,
  "mode": "enforce",
  "fail_policy": "fail_open"
}

-> 201 Created
{
  "rule_id": "8f14e45f-ceea-467a-8b9f-1a2b3c4d5e6f",
  "version": 1,
  "updated_at": "2026-12-22T09:40:00Z"
}
```

### Endpoint 3: Update or List Rules (Control Plane)
Updates rely on optimistic locking via the `version` field: if the submitted `version` no longer matches the current row in PostgreSQL, the Control Plane returns `409 Conflict` to prevent silent overwrites when two operators edit the same rule concurrently. Gateways also call `GET /admin/v1/rules` during cold-start bootstrapping to populate their local L1 cache before accepting live traffic.

```http
PUT /admin/v1/rules/8f14e45f-ceea-467a-8b9f-1a2b3c4d5e6f
Authorization: Bearer <admin_jwt_token>
Idempotency-Key: 9a1b2c3d-4e5f-6789-abcd-ef0123456789
Content-Type: application/json

{
  "max_limit": 200,
  "mode": "log_only",
  "version": 1
}

-> 200 OK
{
  "rule_id": "8f14e45f-ceea-467a-8b9f-1a2b3c4d5e6f",
  "version": 2,
  "updated_at": "2026-12-22T09:45:00Z"
}
```

---

## 4. High-Level Design & Data Flow (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Let's build our architecture in three clear steps: a simple baseline that works for a single node, a better distributed design using a sharded Redis Cluster with atomic Lua scripts, and an enhanced production architecture that handles hot keys, regional latency, and Redis outages gracefully."*

### Version 1: Simple (Baseline MVP)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Client["📱 Client"] --> GW["🛡️ Single API Gateway<br/>(In-Memory Map)"]
    GW --> App["⚙️ Downstream Service"]
    style Client fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style GW fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style App fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
```
#### Block Explanation
- **Client:** Sends HTTP API requests containing an identity header, API key, or source IP address.
- **Single API Gateway (In-Memory Map):** Extracts the client identifier, checks a local in-memory hash map (`ConcurrentHashMap`) to enforce the request limit, and either returns `429 Too Many Requests` or forwards the request.
- **Downstream Service:** Processes valid requests that pass through the gateway without needing any rate-limiting logic of its own.
- **Why It Breaks:** As soon as we scale horizontally to `N` stateless gateway instances behind a load balancer, each gateway maintains its own isolated RAM, allowing a client to send `N * limit` requests. Conversely, moving counters into a single relational database creates severe row-lock contention (`UPDATE ... SET count = count + 1`) and adds `20–50 ms` of disk latency per request.

### Version 2: Better (Scaled Core)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Client["📱 Client"] --> LB["⚖️ Load Balancer"]
    LB --> GW["🛡️ API Gateway Fleet<br/>(L1 Rule Cache)"]
    GW -->|"EVALSHA Lua"| Redis[("⚡ Sharded Redis Cluster")]
    GW --> App["⚙️ Downstream Services"]
    Admin["👤 Admin"] --> CP["🛠️ Control Plane"]
    CP --> PG[("🗄️ PostgreSQL Rules")]
    CP -.->|"Pub/Sub Sync"| GW
    style Client fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style LB fill:#fff3e0,stroke:#f57c00,color:#e65100
    style GW fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Redis fill:#ffebee,stroke:#d32f2f,color:#b71c1c
    style App fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
    style CP fill:#ede7f6,stroke:#5e35b1,color:#311b92
    style PG fill:#e0f2f1,stroke:#00796b,color:#004d40
```
#### Block Explanation
- **Load Balancer & API Gateway Fleet (L1 Rule Cache):** Distributes traffic across `100+` stateless gateways; each gateway caches parsed rate-limit rules in local RAM (`0 ms` lookup) so the hot path never queries PostgreSQL.
- **Control Plane, PostgreSQL & Pub/Sub Sync:** Stores persistent rule definitions in PostgreSQL and broadcasts rule updates via Redis Pub/Sub (or Etcd watch) so every gateway refreshes its L1 rule cache within seconds without restarts.
- **Sharded Redis Cluster (`EVALSHA` Lua):** Consistent-hashes counters by `{client_id}` across `30–40` shards and executes an atomic Lua script (`read -> refill -> check -> write -> expire`) in a single Redis thread, eliminating read-modify-write race conditions.
- **Where It Breaks:** A single viral tenant or abusive IP generating `100K+ QPS` creates a hot key that saturates one Redis shard's single CPU thread, and users in distant continents suffer `80–150 ms` cross-ocean round-trip latency to a centralized Redis cluster.

### Version 3: Enhanced (Production / Staff-Level)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 14}}}%%
flowchart LR
    Client["📱 Client"] --> Edge["🌐 Anycast Edge / LB"]
    Edge --> GW["🛡️ Regional Gateway<br/>(L1 Buffer + Circuit Breaker)"]
    GW -->|"3-5ms Timeout"| Redis[("⚡ Regional Redis Cluster")]
    GW --> App["⚙️ Downstream Services"]
    GW -.->|"Async Events"| Kafka["📨 Kafka"]
    Kafka -.-> Analytics["📊 ClickHouse / Metrics"]
    style Client fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style Edge fill:#fff3e0,stroke:#f57c00,color:#e65100
    style GW fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Redis fill:#ffebee,stroke:#d32f2f,color:#b71c1c
    style App fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
    style Kafka fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style Analytics fill:#e8eaf6,stroke:#3949ab,color:#1a237e
```
#### Block Explanation
- **Anycast Edge & Regional Gateways:** Routes clients to their nearest geographic region so rate-limit checks stay local (`< 2 ms` RTT) instead of crossing oceans.
- **L1 Local Token Buffer & Circuit Breaker:** For hot keys, gateways reserve batches of tokens (for example, `50` tokens per Redis call) or sync counters asynchronously every `100–500 ms`, cutting Redis QPS by `10–50x`; meanwhile, a circuit breaker wraps Redis calls with a strict `3–5 ms` timeout and applies `fail_open` or `fail_closed` policies during outages.
- **Async Telemetry (`Kafka -> ClickHouse / Metrics`):** Emits `allowed`, `throttled`, and `log_only` shadow-mode events off the synchronous request path for real-time dashboards and safe rule validation.

### HLD Evolution Comparison
| HLD Version | What Changed | Bottleneck Solved | Trade-Off Added |
| :--- | :--- | :--- | :--- |
| **V1: Simple** | Single gateway with local in-memory map | None (baseline MVP) | Fails across multiple gateways (`N * limit` bypass) |
| **V2: Better** | Sharded Redis Cluster + Lua + L1 Rule Cache | Multi-node consistency & read-modify-write races | Vulnerable to single-shard hot keys & cross-region RTT |
| **V3: Enhanced** | Regional Redis + L1 Token Batching + Circuit Breaker + Kafka | Hot-key CPU saturation, WAN latency, & Redis outage blast radius | Slight eventual consistency during L1 batching or fail-open |

### Step-by-Step Data Flow
1. **Request Check Flow (Data Plane):** When a client sends an API request, the regional gateway extracts the client identifier (`user_id`, `api_key`, or IP) and matches the endpoint against its local L1 Rule Cache in `O(1)` time. The gateway then invokes a pre-loaded Redis Lua script via `EVALSHA` (with a `3–5 ms` circuit-breaker timeout) on the shard owning `{client_id}` to atomically refill tokens or advance the sliding window and evaluate the quota. If allowed (or if `mode = log_only`), the gateway attaches `X-RateLimit-*` headers and forwards the request to the downstream service; if exhausted, it immediately returns `429 Too Many Requests` with `Retry-After` and emits an asynchronous telemetry event to Kafka.
2. **Rule Update Flow (Control Plane):** When an administrator creates or updates a rule via `POST /admin/v1/rules` or `PUT /admin/v1/rules/{rule_id}`, the Control Plane validates the payload, checks the `Idempotency-Key` and optimistic-locking `version`, and persists the rule to PostgreSQL. It then publishes a lightweight invalidation event over Redis Pub/Sub (or Etcd), prompting all gateway nodes to reload the updated rule into their local L1 cache within a few seconds without dropping live traffic.

---

## 5. Deep Dives (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Our Version 3 architecture handles global scale, but an interviewer will naturally probe three critical areas: which rate-limiting algorithm we should pick, how we prevent race conditions under high concurrency, and how we survive hot keys and multi-region traffic."*

### Deep Dive 1: Rate-Limiting Algorithm Selection
- **The Challenge:** We must enforce limits across `100M` active keys with `O(1)` memory per key while avoiding boundary traffic spikes and supporting legitimate API bursts.
- **Options Considered:**

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Fixed Window Counter** | Uses `O(1)` memory (1 integer per window) and is trivial to implement with `INCR` + `EXPIRE`. | Allows a `2x` traffic burst right at the seam between two adjacent windows (e.g., 100 req at `00:59` and 100 req at `01:00`). | ❌ Avoid for public APIs |
| **Sliding Window Log (`ZSET`)** | Exact timestamp precision with zero boundary spikes. | Consumes `O(N)` memory (`~1.6 KB/user` at 100 req/min -> `160 GB` for `100M` users) and `O(log N + M)` CPU per trim. | ⚠️ Strict security/OTP only |
| **Sliding Window Counter** | Uses `O(1)` memory (2 integer counters) and eliminates boundary spikes (`< 0.003%` error per Cloudflare). | Does not natively model configurable burst allowances above the steady window rate. | ✅ Chosen for edge/WAF |
| **Token Bucket** | Uses `O(1)` memory (2 numbers: `tokens`, `last_refreshed`) and naturally supports controlled bursts via bucket capacity. | Requires careful handling of clock drift when calculating token refills. | ✅ Chosen for public APIs |

- **How It Works:** For public developer APIs (Stripe/AWS style), **Token Bucket** is ideal because each key stores just `tokens` and `last_refreshed`. On each request, we calculate elapsed time since `last_refreshed`, add `elapsed * refill_rate` tokens capped at `max_limit`, and deduct the request `cost` if enough tokens remain. For uniform edge throttling where burstiness is undesirable, **Sliding Window Counter** computes a weighted sum of the previous and current fixed windows in `O(1)` space.

### Deep Dive 2: Concurrency & Atomicity in Distributed State
- **The Challenge:** Under `1M+ QPS`, multiple stateless gateways frequently check and update the same `{client_id}` key within the same millisecond.
- **Options Considered:**

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **App-Level `GET` then `SET`** | Simple to read and write in application code. | Suffers classic read-modify-write race conditions; two gateways read `tokens = 1` and both allow the request. | ❌ Broken under concurrency |
| **Optimistic Locking (`WATCH`/`MULTI`)** | Prevents lost updates without server-side scripting. | Causes high retry/abort rates on busy keys, spiking p99 latency and network round-trips. | ⚠️ Too slow for hot keys |
| **Redis Lua Script (`EVALSHA`)** | Executes read, refill math, threshold check, write, and `EXPIRE` atomically in one RTT on Redis's single thread. | Requires pre-loading scripts (`SCRIPT LOAD`) and keeping script execution fast (`< 1 ms`) so Redis is not blocked. | ✅ Chosen |

- **How It Works:** Each gateway pre-loads the Lua script into Redis on startup using `SCRIPT LOAD` and invokes it via `EVALSHA` with the script's SHA1 hash. Because Redis executes Lua scripts atomically on its single event-loop thread, no other command can interleave between reading the bucket state and decrementing the token count, guaranteeing zero race conditions in a single network round-trip.

### Deep Dive 3: Scaling Hot Keys & Multi-Region Topology
- **The Challenge:** A single viral tenant sending `200K QPS` hashes to one Redis shard and saturates its single CPU core, while routing global traffic to one central Redis cluster violates our `< 5 ms` p99 latency SLA.
- **Options Considered:**

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Centralized Redis Cluster** | Globally consistent counters with zero cross-region sync complexity. | `80–150 ms` cross-ocean RTT breaks `< 5 ms` latency; single hot key melts one shard. | ❌ Violates latency SLA |
| **Key Salting (`{client}:0..K-1`)** | Spreads a hot tenant's limit `L` across `K` Redis shards (`L/K` per shard) with zero gateway state. | Slight unevenness if load balancer distribution across shards is imperfect. | ✅ Chosen for hot keys |
| **Regional Redis + L1 Token Batching** | Keeps checks `< 2 ms` locally and cuts Redis QPS by `10–50x` by leasing token batches (`e.g., 50` tokens at once). | Slight over-admission (`<= N_gateways * batch_size`) during rapid bursts or cross-region failover. | ✅ Chosen for global scale |

- **How It Works:** We deploy an independent Redis Cluster in each geographic region (US-East, EU-West, AP-South) and pin clients to their nearest region via Anycast/GeoDNS. For high-volume enterprise keys, gateways lease batches of tokens into local L1 memory (or salt the Redis key across `K` shards) so no single Redis core becomes a bottleneck. If a global quota must be enforced across regions, regional clusters asynchronously gossip usage deltas via Kafka every few seconds.

---

## 6. Failure Modes & Graceful Degradation

| Component Failure | Impact on Users | Mitigation / Fallback |
| :--- | :--- | :--- |
| **Redis Shard / Cluster Outage** | Gateways cannot check distributed counters; blocking threads would cascade into a total API outage. | Enforce a strict `3–5 ms` Redis client timeout and trip a circuit breaker. Default to **fail-open** (log alert, allow traffic) for public routes, and **fail-closed** (or fall back to conservative local L1 limits) for sensitive auth/payment endpoints. |
| **Thundering Herd on `429` Retries** | Throttled clients retry immediately in a tight loop, amplifying gateway CPU and Redis load. | Return `Retry-After` with randomized jitter, enforce client exponential backoff, and block repeat abusive IPs at the L4/CDN WAF before they reach the gateway. |
| **Clock Skew Across Gateways** | NTP drift between gateway hosts corrupts Token Bucket refill math and Sliding Window boundaries if gateways pass local timestamps. | Read the authoritative timestamp directly inside the Lua script using Redis's `TIME` command, and guard refill math with `math.max(0, now - last_refreshed)`. |
| **Control Plane / PostgreSQL Down** | Administrators cannot create or update rate-limit rules temporarily. | Data-plane enforcement continues uninterrupted because every gateway serves from its local L1 Rule Cache and persists a local snapshot on disk for cold restarts. |

---

## 7. Common Follow-Up Curveballs ("What If?" Q&A)

1. **What if a single enterprise customer sends 200K QPS and melts one Redis shard?**
   - *Answer:* We can split that tenant's quota `L` across `K` salted sub-keys (`rl:{tenant}:0..K-1`, each with limit `L/K`) so the load distributes across `K` Redis shards. Alternatively, we enable L1 local token batching on the gateways so each gateway fetches `50–100` tokens per Redis round-trip, reducing Redis ops by up to `100x`.
2. **What if different endpoints have different costs (e.g., `/search` costs 5 tokens, `/health` costs 1)?**
   - *Answer:* We parameterize `cost` as an input argument (`ARGV[4]`) to our Token Bucket Lua script and store endpoint weights in the rule configuration. The Lua script atomically checks `tokens >= cost` and deducts `cost` tokens instead of a hardcoded `1`.
3. **What if we need to roll out a stricter rate limit without accidentally blocking paying customers?**
   - *Answer:* We first deploy the new rule with `mode = 'log_only'` (shadow mode). The gateway evaluates the Redis Lua script as usual, emits simulated `429` events asynchronously to Kafka/ClickHouse, and lets the request pass; once we verify the false-positive rate is acceptable, we flip `mode = 'enforce'` via the Control Plane.

> [!TIP]
> **Senior Signals vs. Red Flags**
> - **✅ Senior Signal:** Places the rate limiter at the API Gateway/Edge before downstream services, explains why per-node in-memory counters fail across a fleet, chooses `O(1)` Token Bucket or Sliding Window Counter over `O(N)` Sliding Window Log, solves race conditions with atomic Redis Lua (`EVALSHA`), and designs explicit `3–5 ms` timeouts with `fail-open` vs. `fail-closed` policies.
> - **❌ Red Flag:** Storing request counters in PostgreSQL (`UPDATE counts SET c = c + 1`) on every API call, performing `GET` then `SET` in application code without atomic locking, picking Sliding Window Log (`ZSET`) for `100M` high-QPS users without noticing the `160 GB` RAM explosion, or letting a Redis outage crash the entire API.
