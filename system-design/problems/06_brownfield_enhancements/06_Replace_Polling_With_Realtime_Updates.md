# 🔧 Brownfield Enhancement Practice Worksheet: Upgrade a High-Traffic HTTP Polling Dashboard to Real-Time Updates

> **Category:** Brownfield Enhancements | **Difficulty:** Medium | **Timebox:** 45 Minutes
> **Primary Patterns:** SSE / WebSockets, Redis Pub/Sub, Connection Draining, Canary Rollout

> [!NOTE]
> **Industry Case-Study Anchors**
> - **Shopify (BFCM Live Map):** Migrated from periodic HTTP polling to **Server-Sent Events (SSE)** over a Go and NGINX stack, eliminating redundant idle-state polling load and achieving sub-second live telemetry during peak Black Friday / Cyber Monday traffic.
> - **Uber (RAMEN — Real-time Application Mobile Enterprise Network):** Migrated mobile and web clients from periodic REST polling to **SSE / push** while **reusing existing internal payload-building business logic** (triggering payload generation on state mutations rather than rewriting microservices from scratch), paired with sequence IDs and at-least-once delivery overlays.

---

## 1. Audit & Bottlenecks (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Before proposing any new services or protocols, I want to map the exact current topology, quantify how much of our database and compute capacity is wasted on unchanged polls, and confirm our zero-downtime constraints."*

Think of the difference between HTTP polling and Server-Sent Events (SSE) like waiting for a table at a busy restaurant. With HTTP polling, every guest walks up to the host stand every three seconds to ask, "Is my table ready?"—forcing the host to check the seating chart over and over even when nothing has changed. With SSE push, you hand each guest a buzzer pager that stays quiet until a table actually opens up, vibrating once with the update. Our goal is to replace the constant host-stand chatter with quiet, event-driven pushes without shutting down the dining room.

### Current-State Architecture
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Clients["📱 120k SPA Clients<br/>(3s setInterval Poll)"] -->|"40k - 75k+ RPS<br/>~60 MB/s Headers"| Edge["⚖️ AWS ALB -> NGINX<br/>(HTTP/1.1, 60s Timeout)"]
    Edge --> Mono["🏛️ 24x Monolith Pods<br/>(4 vCPU / 8 GB RAM)"]
    Mono -->|"JWT / Session"| RedisAuth[("⚡ Redis 7<br/>(Auth Cache Only)")]
    Mono -->|"Reads (85-95% CPU)"| Replicas[("🗄️ 3x Postgres 15 Replicas<br/>(max_conn=500)")]
    Mono -->|"Core Writes"| Primary[("🗄️ Postgres 15 Primary")]

    style Clients fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Edge fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Mono fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    style Replicas fill:#ffebee,stroke:#c62828,color:#b71c1c
```

#### Current Component Breakdown
- **120,000 Concurrent SPA Clients:** Browser dashboards (React/Angular) fire `GET /api/v1/dashboard/metrics?orgId={id}&since={ts}` every **3 seconds** using `setInterval` and `fetch`. This generates `40,000 RPS` at steady state (`120,000 / 3s`) and spikes above `75,000+ RPS` during market opens, flash sales, or active incidents when users open multiple tabs.
- **AWS ALB & NGINX Reverse Proxy:** This ingress tier terminates TLS and routes traffic over **HTTP/1.1** with default `60s` idle timeouts and response buffering enabled. Each poll carries ~1.5 KB of HTTP request headers (JWT, Cookies, User-Agent), burning `~60 MB/s` of pure inbound header bandwidth even though **92% of responses return unchanged data** (`304 Not Modified` or identical JSON).
- **24x Monolith REST Pods (`.NET 8` / `Node.js` / `Java Spring`):** These stateless instances (4 vCPU / 8 GB RAM each) spend most of their worker threads parsing JWTs, checking Redis for session validity, querying PostgreSQL, and serializing identical JSON payloads.
- **Redis 7 Cache:** The existing Redis cluster is currently used strictly for session authentication and JWT validation, so it performs no event pub/sub or stream caching today.
- **PostgreSQL 15 Primary + 3 Read Replicas (`db.r6g.2xlarge`):** Each replica is capped at `max_connections = 500`. Every 3-second poll triggers indexed `SELECT` aggregations across `metrics_events` and `orders`, pinning replica CPU at **85–95%**, backing up PgBouncer queues, and degrading p99 API latency from `45ms` to `3,200ms`.

### Bottleneck Diagnosis & Constraints
| Dimension | Current Observation / Constraint | Impact |
| :--- | :--- | :--- |
| **Primary Bottleneck** | **Read-Replica CPU & Connection Pool Saturation** driven by 40,000+ RPS of redundant polling queries (92% unchanged). | Replica CPU pins at 85–95%, PgBouncer queues saturate, and p99 latency degrades from `45ms` to `3,200ms`. |
| **Secondary Bottleneck** | **Compute Worker Starvation & Stale UX** on 24 monolith pods. | Over-provisioned compute burns budget on header parsing/serialization, while users see `6–8 seconds` stale data (`polling_interval + p99_latency`) and mobile battery/radio drain. |
| **Downtime Constraint** | **Zero-downtime migration required.** | Cannot take the dashboard offline or break core transactional writes (`orders`, `metrics`) in the monolith. |
| **Stack / Edge Constraint** | Existing AWS ALB + NGINX ingress, PostgreSQL 15, and corporate client firewalls. | Must work over standard HTTPS without breaking corporate proxies and must respect browser HTTP/1.1 connection limits. |

Once you see that 92% of the read-replica traffic is wasted repeating identical answers, the core problem becomes much smaller and clearer. We do not need to re-architect the entire monolith or touch its write path to fix this bottleneck. Instead, we can keep the reliable pieces where they are, tweak the edge proxy to support streaming, and carve out only the long-lived real-time fan-out slice into a dedicated service.

---

## 2. Keep vs. Augment vs. Extract (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"A full rewrite of the monolith is too risky and slow while 120,000 live users are connected. Let's isolate what stays untouched, what we wrap at the edge, and the exact real-time fan-out slice we will extract."*

The table below separates each existing component by risk and return on investment so we can deliver real-time updates quickly without destabilizing checkout or authentication flows.

| Component / Domain | Decision | Concrete Scope & Why (ROI & Risk) |
| :--- | :--- | :--- |
| **PostgreSQL Primary & Core Write Path** | **KEEP** | Leave all existing transactional writes (`INSERT`/`UPDATE` into `orders` and `metrics_events`) untouched inside the monolith. Rewriting core write transactions risks data corruption and delays delivery by months; zero-touch preserves transactional integrity. |
| **Auth / RBAC & Initial Snapshot REST API** | **KEEP** | Keep `GET /api/v1/dashboard/snapshot` and the existing JWT/session validation middleware. Real-time clients still need an initial full-state hydration on page load and auth verification on handshake; reusing battle-tested RBAC prevents security regressions. |
| **NGINX / ALB Edge & Client Transport** | **AUGMENT** | Enable **HTTP/2** end-to-end, disable proxy buffering (`proxy_buffering off;`, `X-Accel-Buffering: no`), extend idle timeouts (`> 60s`), and route `/api/v2/stream` via Strangler Fig. Browsers cap HTTP/1.1 at 6 concurrent connections per domain (breaking multi-tab dashboards), whereas HTTP/2 multiplexes streams over 1 TCP connection. Disabling buffering ensures SSE frames flush immediately. |
| **Legacy Polling Endpoint (`GET /metrics`)** | **AUGMENT (Deprecation)** | Add `Cache-Control`, `ETag`, and adaptive `Retry-After` / `X-Poll-Interval` backoff headers, keeping the endpoint alive as a **fallback path** during rollout and circuit-breaker trips. Provides an instant, zero-risk safety net if the real-time gateway degrades. |
| **Real-Time Push Gateway & Event Fan-Out** | **EXTRACT** | Extract a dedicated, stateless **Real-Time Gateway Service** (Go or .NET Kestrel async I/O) backed by **Redis Cluster Pub/Sub** (live fan-out) and **Redis Streams** (5-minute replay ring buffer). Long-lived connections (120k+ open sockets) have completely different memory, file-descriptor (`ulimit -n`), and scaling profiles than short-lived REST APIs; isolating them prevents socket exhaustion from crashing core APIs (Bulkhead). |

With those boundaries locked in, our next decision is how the new Real-Time Gateway should talk to browsers and receive fresh state changes without ever hammering PostgreSQL directly. For a read-heavy dashboard where data flows almost entirely from server to browser, **Server-Sent Events (SSE) over HTTP/2** gives us the simplest, most firewall-friendly push transport before we wire up the backend event pipeline.

---

## 3. Target Design & Data Integration (~10 minutes)

> 💭 **Thinking Out Loud:**
> *"Now let's design the minimal invasive target architecture. First, we need to justify SSE over WebSockets for a unidirectional dashboard, and ensure our new Real-Time Gateway never queries the legacy PostgreSQL database directly."*

### Protocol Choice: Server-Sent Events (SSE) vs. WebSockets
- **Primary Choice (Server-Sent Events over HTTP/2):** We choose SSE because dashboards are **unidirectional** (`Server -> Client` telemetry pushes, while occasional client filter changes use standard REST `POST`/`PATCH` calls). SSE runs over standard HTTP/HTTPS so it traverses strict corporate proxies and firewalls without `Upgrade: websocket` handshake failures, and the native browser `EventSource` API provides automatic reconnection and `Last-Event-ID` tracking out of the box.
- **When to Choose WebSockets Instead:** You should switch to WebSockets only if the dashboard evolves to require high-frequency bidirectional messaging, such as live multiplayer cursor collaboration or inline team chat.

### Target-State Architecture
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 14}}}%%
flowchart LR
    Clients["📱 120k SPA Clients<br/>(EventSource + HTTP/2)"] -->|"SSE /api/v2/stream"| Edge["🛡️ HTTP/2 ALB -> NGINX<br/>(No Buffering)"]
    Edge -->|"Initial Snapshot / Auth"| Mono["🏛️ Monolith API<br/>(Auth & Writes)"]
    Edge -->|"Long-Lived Sockets"| GW["⚡ Real-Time Gateway<br/>(Stateless SSE Pods)"]
    Mono --> Primary[("🗄️ Postgres 15 Primary")]
    Primary -.->|"WAL (Debezium CDC)"| Kafka["📨 Kafka"]
    Kafka --> Projector["🔄 Stream Projector<br/>(ACL + Coalescer)"]
    Projector -->|"Fan-Out + 5m Replay"| RedisRT[("⚡ Redis Pub/Sub<br/>+ Redis Streams")]
    RedisRT --> GW

    style Clients fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Edge fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style GW fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style RedisRT fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Projector fill:#ede7f6,stroke:#5e35b1,color:#311b92
```

#### Target Component Breakdown
- **HTTP/2 ALB & NGINX Edge:** This edge layer multiplexes multiple browser tabs and SSE streams over a single TCP connection per client. Proxy buffering is explicitly disabled (`proxy_buffering off;`) so every event frame flushes to the browser in sub-second time.
- **Monolith API (Preserved):** The monolith continues handling transactional writes to PostgreSQL Primary, JWT authentication, and `GET /api/v1/dashboard/snapshot` for initial page hydration. Polling traffic on `/api/v1/dashboard/metrics` drops by over 90% as clients move to SSE, immediately relieving the 3 read replicas.
- **Debezium CDC -> Kafka -> Stream Projector (ACL):** Debezium tails PostgreSQL's Write-Ahead Log (WAL) passively with zero code changes to the monolith. The **Stream Projector** acts as an Anti-Corruption Layer (ACL): it filters noise, coalesces rapid updates into clean `100ms–250ms` micro-batches, enriches canonical domain events with monotonic sequence IDs, and writes them downstream.
- **Redis Pub/Sub + Redis Streams (Dedicated Cluster):** Redis Pub/Sub handles ultra-low-latency live fan-out to subscribed Gateway pods, while a bounded **Redis Streams** ring buffer retains the last 5 minutes of events per `orgId` to serve `Last-Event-ID` replays on brief disconnects.
- **Stateless Real-Time Gateway Pods:** These pods are built with async I/O (Go or .NET Kestrel) tuned for high file-descriptor limits (`ulimit -n`). Each pod holds ~20–50 KB per open socket, sends `: ping\n\n` heartbeats every `15–30s` to keep NAT/ALB connections alive, and subscribes only to the `orgId` channels of its currently connected clients.

### Data Integration Strategy
| Dimension | Raw Debezium CDC (WAL/Binlog) | Transactional Outbox (+ Debezium Relay) | Anti-Corruption Layer (ACL) / Polling Adapter |
| :--- | :--- | :--- | :--- |
| **Legacy Code Touch** | **Zero** — reads PostgreSQL WAL passively. | **Medium** — requires adding `INSERT INTO outbox` inside legacy write transactions. | **Zero** — external adapter polls or intercepts legacy APIs. |
| **Schema Coupling** | **High** — emits raw row `BEFORE`/`AFTER` column deltas; DB refactors break consumers unless mapped via a Projector. | **Low** — emits versioned, semantic domain events (`MetricUpdated`, `OrderCompleted`). | **Low** — translates legacy DTOs into clean canonical events. |
| **Fan-Out Noise** | **High** — 5 row updates produce 5 noisy broker events. | **Low** — 1 business action produces 1 curated event. | **Medium** — bounded by adapter poll interval. |
| **End-to-End Latency** | `~10–30ms` | `~15–50ms` | `500ms–3,000ms` (defeats the real-time goal). |
| **Recommendation** | **Best Phase-1 Brownfield Choice** when you cannot modify monolith write code immediately; pair it with a **Stream Projector consumer** (acting as an ACL) before publishing to Redis. | **Best Long-Term Target** for high-fanout microservices needing strict domain contracts and zero schema leakage (requires an `outbox` purge/vacuum strategy). | **Avoid for the hot path**; only use as a temporary bridge for third-party SaaS data sources without database access. |

> [!TIP]
> **45-Minute Interview Framing:** Pitch **Phase-1 Debezium CDC + Stream Projector** as the lowest-risk way to ship real-time updates without touching monolith write transactions, then note the **Transactional Outbox** as the clean Phase-2 evolution once the team has time to version domain events.

Having a clean target diagram is only useful if we can move 120,000 live browser sessions onto it without dropping a single update or overloading the database during the transition. In the next section, we turn this architecture into a staged, zero-downtime rollout sequence backed by shadow parity checks and graceful connection draining.

---

## 4. Zero-Downtime Migration & Rollout Plan (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Drawing the target architecture is only half the job. We have 120,000 active sessions, so we need a shadow verification phase, a gated canary rollout, clean socket draining on deploys, and a safe 4-step data cutover."*

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    S1["1. Shadow CDC<br/>& Parity Check"] --> S2["2. Canary Flag<br/>1% to 100%"]
    S2 --> S3["3. Connection Drain<br/>(SIGTERM 30s)"]
    S3 --> S4["4. 7-14d Soak<br/>at 100% SSE"]
    S4 --> S5["5. Contract v1<br/>Polling Indexes"]

    style S1 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style S2 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style S3 fill:#ede7f6,stroke:#5e35b1,color:#311b92
    style S4 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style S5 fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
```

### 1. Traffic Migration (Shadow + Canary + Connection Draining)
1. **Dark Launch / Shadow Ingestion (0% User Impact):** Enable Debezium CDC -> Kafka -> Stream Projector -> Redis Pub/Sub in production. Run a **Parity Verifier** that compares projected real-time payloads against legacy `GET /api/v1/dashboard/metrics` responses and logs any schema or value diffs without serving users.
2. **Internal Dogfooding & Canary Rollout (`1% -> 5% -> 25% -> 50% -> 100%`):** Gate the frontend client switch (`useRealTimeStream` feature flag) by `orgId` or user cohort. Start with internal employees, then 1% of low-risk tenants. At each ring, verify gateway socket memory, file descriptors, Redis Pub/Sub CPU, and `Last-Event-ID` replay hit rates before advancing.
3. **Zero-Downtime Connection Draining on Deployments:** On `SIGTERM`, gateway pods immediately fail `/healthz` readiness checks so the ALB stops routing new SSE handshakes. Pods send a `: reconnect\n\n` hint or close streams cleanly, unsubscribe from Redis channels, and enforce a `30s` drain timeout before force-closing remaining sockets.

### 2. 4-Step Data Migration (Projection & Replay State Store)
Because the Real-Time Gateway needs both **current baseline state** (for snapshot hydration) and **ordered event deltas** (`Last-Event-ID` replay in Redis Streams):
1. **Step 1 — Schema & Store Prep (Expand):** Provision the Redis Streams replay ring buffer and materialized read-model cache with versioned event schemas (`event_version: 1`, `seq_id`).
2. **Step 2 — Dual-Write / CDC Stream Activation:** Turn on Debezium CDC (capturing the PostgreSQL WAL LSN offset `T0`) to continuously stream live mutations into Kafka and the new projection store.
3. **Step 3 — Historical Backfill + Catch-Up:** Run an idempotent, throttled batch backfill job snapshotting legacy PostgreSQL state as of `T0`, load it into the read store, and let the CDC consumer catch up from `T0` to `HEAD` using idempotent upserts (`seq_id` / `LSN` deduplication).
4. **Step 4 — Dual-Read Parity & Cutover:** Run shadow reads comparing the legacy SQL snapshot against the new read projection. Once parity hits `99.99%`, cut over snapshot reads and live SSE streams to the new path.

### 3. Backward Compatibility (Expand & Contract)
- **Expand:** Deploy `/api/v2/stream` alongside `/api/v1/dashboard/metrics`. The frontend supports both `EventSource` and legacy polling fallback. Event schemas carry both old and new fields (additive and nullable only).
- **Migrate:** Shift traffic `1% -> 100%` via feature flags and observe `7–14 days` of soak stability at 100% SSE.
- **Contract:** Remove shadow parity jobs, decommission polling-specific read-replica indexes and cron warmers, and retire deprecated v1 polling endpoints (keeping only a low-rate fallback if required by SLA).

Even a carefully staged rollout needs a fast escape hatch when real production traffic hits an unexpected proxy bug, Redis slowdown, or runaway tenant. Before ramping past internal dogfooding, we lock down how to roll back safely without triggering a polling stampede, isolate blast radius with bulkheads, and monitor the exact signals that matter.

---

## 5. Rollback, Blast Radius & Observability (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"If anything goes wrong at 25% or 100% traffic, we must be able to recover in under 30 seconds—without accidentally triggering a 120,000-client polling stampede that melts the legacy read replicas."*

### Instant Rollback Playbook
- **Client-Side Kill Switch (`< 30 seconds`):** We toggle `realtime_enabled = false` via the config service or CDN so clients close their `EventSource` and fall back to HTTP polling—**with mandatory randomized jitter (`5s–15s`)** so 120,000 clients do not simultaneously DDoS the legacy read replicas.
- **Gateway-Side Downgrade:** The gateway can return `HTTP 503` with `Retry-After: 10` and `X-Fallback-Mode: polling` on `/api/v2/stream` to shed load cleanly while protecting upstream services.

### Blast Radius Control (Bulkheads & Circuit Breakers)
- **Bulkheads:** We run **Real-Time Gateway node pools** separately from **Core REST API node pools** so socket or file-descriptor exhaustion cannot starve checkout or auth APIs. We also isolate the **Redis Pub/Sub + Streams cluster** from the **Redis Session/Auth cluster** so a Pub/Sub memory spike never evicts user auth sessions, and we cap outbound send buffers per socket (for example, max `100` queued events) so a slow client is disconnected for a snapshot re-sync rather than OOMing the pod.
- **Circuit Breakers:** We wrap Gateway-to-Redis and Projector-to-Kafka calls in circuit breakers. If Redis Pub/Sub latency exceeds `200ms` or the error rate exceeds `5%`, the breaker trips, rejects new SSE handshakes with `503`, and instructs clients to degrade to jittered polling.

### Observability (Golden Signals Comparison)
1. **Latency:** Track event propagation latency from Postgres `COMMIT` (WAL timestamp) through Kafka, Redis, and the Gateway socket flush (`Target: p99 < 250ms`), alongside SSE handshake latency (`Target: p99 < 150ms`).
2. **Traffic:** Compare active concurrent connections per gateway pod (~20–50 KB memory/connection) and events fanned out per second against legacy polling RPS to confirm polling load drops proportionally as SSE ramps.
3. **Errors:** Watch the unexpected disconnect rate (non-graceful TCP resets or `5xx` responses on `/stream`), slow-consumer evictions, and DLQ or CDC lag errors.
4. **Saturation:** Monitor gateway pod memory and file descriptors (`% of ulimit`), Redis Pub/Sub output buffer memory, and **Debezium WAL replication slot lag**, because an unconsumed Postgres WAL slot can fill the primary disk.

---

## 6. Failure Modes & Graceful Degradation

| Failure Scenario | Impact on Legacy & New Path | Mitigation / Rollback |
| :--- | :--- | :--- |
| **Reconnection Thundering Herd** | A gateway rolling deploy, 60s ALB idle timeout, or Redis failover drops 120,000 sockets at once, hammering auth and snapshot APIs. | Send `: ping\n\n` heartbeats every `15–30s` to prevent idle drops; enforce **client-side Exponential Backoff + Full Jitter** and server-side handshake rate limiting. |
| **Silent Proxy Buffering / HTTP/1.1 Limits** | NGINX, Cloudflare, or corporate proxies buffer chunked responses up to 4–32 KB (causing 30s+ frozen dashboards), or HTTP/1.1's 6-connection browser limit starves API calls across tabs. | Enforce **HTTP/2** end-to-end, set `proxy_buffering off;` and `X-Accel-Buffering: no`, and pad initial SSE handshake headers if needed to flush intermediaries. |
| **PostgreSQL WAL Disk Exhaustion (Debezium Failure)** | If the Debezium CDC connector crashes or lags while its replication slot stays open, PostgreSQL retains WAL segments indefinitely, filling primary disk and crashing the monolith. | Monitor replication slot lag and WAL disk usage with PagerDuty alerts; configure `max_slot_wal_keep_size` in Postgres 15 so a dead consumer drops its slot rather than crashing primary storage. |

---

## 7. Common Follow-Up Curveballs ("What If?" Q&A)

1. **What if a noisy enterprise tenant triggers 50,000 metric updates in 1 second—how do you stop them from lagging out every other tenant on the same gateway pod?**
   - *Answer:* Apply per-tenant rate limiting and micro-batching (debounce/coalesce updates into `100ms–250ms` windows) inside the Stream Projector layer, use isolated Redis channels per `orgId` rather than a global broadcast channel, and enforce per-socket outbound buffer caps (`100` events) that disconnect slow consumers before they cause pod-wide OOM.
2. **What if users complain they miss 2–3 seconds of updates whenever their laptop wakes from sleep or a gateway pod drains?**
   - *Answer:* Assign monotonically increasing `id:` values (sequence IDs) to every SSE frame. The browser's native `EventSource` automatically sends `Last-Event-ID` on reconnect. The gateway replays missed events from the bounded **Redis Streams** 5-minute ring buffer, and only falls back to a full REST snapshot if the client's `Last-Event-ID` is older than the 5-minute retention window.
3. **What if you need to roll back 100,000 SSE users to polling during an outage without melting the legacy read replicas you just relieved?**
   - *Answer:* Never perform an unjittered instant rollback. The kill-switch downgrades clients into **jittered, degraded-frequency polling** (for example, `15s–30s` with random jitter instead of the legacy `3s` interval), paired with edge caching (`Cache-Control: max-age=5`) and an API gateway rate limiter protecting PostgreSQL replicas.

> [!TIP]
> **Senior Signals vs. Red Flags**
> - **✅ Senior Signal:** Diagnosing read-replica saturation first, explicitly choosing **SSE over HTTP/2** for unidirectional dashboards (`proxy_buffering off` + `: ping` heartbeats), protecting against **Thundering Herd** on both reconnects and rollbacks, and accounting for **Postgres WAL slot retention** and **Redis Streams `Last-Event-ID` replay**.
> - **❌ Red Flag:** Proposing a "big-bang rewrite" of the monolith's write path before delivering real-time value, defaulting blindly to WebSockets without justifying bidirectional need, or treating Redis Pub/Sub as durable storage when clients disconnect mid-stream.
