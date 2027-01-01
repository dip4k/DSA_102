# 🏗️ System Design Practice Worksheet: Design a Notification System

> **Category:** Social & Feeds | **Difficulty:** Medium | **Timebox:** 45 Minutes
> **Primary Patterns:** Async Queues, Prioritization, Multi-Channel Delivery, Idempotency

---

## 1. Requirements (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Before jumping into queues and workers, I want to clarify what kinds of notifications we are sending and what latency or reliability guarantees each one needs. A two-factor OTP needs to arrive within seconds, whereas a promotional email blast to ten million users can take minutes or hours as long as it never delays critical traffic."*

### Functional Requirements
1. **Multi-Channel Delivery:** Internal microservices can trigger notifications to users across Mobile Push (APNs for iOS, FCM for Android), SMS (Twilio or AWS SNS), Email (SendGrid or AWS SES), and an In-App Notification Inbox.
2. **Template Management & Personalization:** Callers pass a `template_id` and JSON placeholder variables rather than raw message strings, allowing the system to resolve localized, channel-specific copy centrally.
3. **User Preferences, Opt-Outs & Quiet Hours:** The system must enforce per-channel opt-outs, category subscriptions (such as transactional versus marketing), timezone-aware quiet hours (no promotional alerts at 3:00 AM local time), and per-user frequency caps.
4. **Priority Tiers & Bulk Campaigns:** The platform must support immediate, critical transactional alerts (OTPs, 2FA codes, fraud warnings) alongside scheduled or bulk marketing campaigns targeting millions of users.
5. **Delivery Tracking & Audit Trail:** The system must record notification lifecycle states (`QUEUED`, `SENT`, `DELIVERED`, `FAILED`, `SUPPRESSED`) using provider webhooks and expose endpoints for users to read their in-app inbox.

**Out of Scope:** We are not building our own telecom SMS gateway or email SMTP server, because the platform integrates with third-party providers like Twilio, SES, APNs, and FCM. User authentication/IAM, billing/invoicing, and full-featured marketing analytics dashboards are also outside the scope of this design, though we will emit raw delivery events for downstream analytics.

### Non-Functional Requirements

Not all notifications carry the same urgency, and treating them identically is the fastest way to break a production messaging platform. A two-factor OTP that takes thirty seconds to arrive breaks the user's login flow, whereas a promotional newsletter sent to ten million subscribers can comfortably drain over an hour as long as it arrives reliably. These divergent latency tiers force us to decouple ingestion from delivery using asynchronous queues and to isolate critical traffic from bulk campaigns from the very beginning of our design.

| Requirement | Target / Expectation | Why It Matters for Design |
| :--- | :--- | :--- |
| **Scale** | `100M` DAU; `1B` notifications/day (`~11,600` avg QPS, `~58,000` peak ingestion QPS; `~87,000` peak delivery QPS after `1.5x` channel fan-out) | Synchronous provider calls would exhaust API threads immediately; ingestion must be decoupled via durable async queues. |
| **Consistency vs. Availability** | **High Availability (AP)** for ingestion and delivery; **Strong Consistency** for template definitions and user opt-out preferences | Dropping a critical OTP or blocking on a slow downstream vendor is unacceptable; opt-outs must be respected quickly to avoid spam compliance violations. |
| **Latency** | Ingestion API `< 50 ms` p99 (`202 Accepted`); Critical/OTP end-to-end delivery `< 5 seconds` p99; Bulk campaigns minutes to hours | Critical traffic must be strictly isolated from bulk campaigns so a 10M-user blast never starves 2FA alerts. |
| **Durability & Semantics** | **At-least-once** delivery to providers paired with **idempotency/deduplication** for an **effectively-once** user experience | Retries are required when networks or providers flake, but duplicate SMS or push notifications degrade user trust. |

### Back-of-the-Envelope Estimation (Only What Drives Design)

These quick numbers help us size our queue partitions, worker fleet, and storage engines before committing to specific technologies.

- **Channel Mix & Fan-Out:** With `100M` DAU receiving `10` notifications per day on average, the system ingests `1B` notification requests per day (`50%` Push = `500M`, `30%` Email = `300M`, `10%` SMS = `100M`, `10%` In-App = `100M`). Because an average event fans out to `1.5` channels, our workers execute roughly `1.5B` delivery attempts every day.
- **Ingestion & Delivery QPS:** Dividing `1B` requests by `86,400` seconds gives roughly `11,600` average ingestion QPS, and applying a `5x` peak-to-average multiplier pushes peak ingestion to `~58,000 QPS`. Downstream delivery after fan-out averages `~17,400 QPS` and peaks at `~87,000 QPS`.
- **Bandwidth & Worker Fleet:** At peak load, Push traffic (`~29,000 QPS * 1 KB` JSON) consumes `~29 MB/s` outbound, while Email traffic (`~17,500 QPS * 10 KB` HTML) consumes `~175 MB/s`. Assuming a single stateless worker handles `200 msg/sec` over pooled HTTP/2 connections, peak traffic requires roughly `87,000 / 200 = ~435` concurrent worker instances.
- **In-App Inbox Storage (NoSQL):** Storing `100M` in-app records per day at `500 bytes` each generates `50 GB/day`, which adds up to `~4.5 TB` over a 90-day active retention window.
- **Delivery Audit Log Storage (NoSQL / Object Storage):** Writing `1.5B` delivery lifecycle events per day at `200 bytes` each produces `300 GB/day`, requiring `~9 TB` of hot storage for 30 days before older logs are tiered to S3 or Glacier.
- **User Preferences & Device Tokens:** Maintaining metadata for `100M` users at roughly `2 KB` per user requires only `~200 GB` total, which fits comfortably on SSDs and lets us cache hot user preferences in Redis.

---

## 2. Core Entities (~4 minutes)

> 💭 **Thinking Out Loud:**
> *"Our access patterns split cleanly into three categories: relational metadata that changes infrequently (templates and preferences), massive append-heavy logs and inbox feeds (billions of rows per day), and ultra-fast ephemeral coordination state (idempotency keys and rate-limit buckets). I will match each entity to the storage engine built for that access pattern."*

Rather than forcing every table into a single monolithic database, this design uses a polyglot storage strategy where each engine handles the workload it excels at. PostgreSQL guards low-volume configuration data such as localized templates and user preferences where strict schemas and transactional updates prevent bad renders. DynamoDB absorbs billions of daily append-heavy writes for the in-app inbox, device tokens, and delivery audit logs without suffering relational index contention. Sitting in front of both stores, Redis provides sub-millisecond memory access for ephemeral coordination state such as idempotency keys, hot preference caches, and outbound vendor rate-limit buckets.

| Entity | Key Fields | Storage Location & Rationale |
| :--- | :--- | :--- |
| **`NotificationTemplate`** | `template_id`, `channel`, `locale`, `version`, `subject_template`, `body_template`, `is_critical` | **PostgreSQL:** Low write volume, requires strict schema validation and transactional versioning. |
| **`UserPreference`** | `user_id`, `timezone`, `quiet_hours_start`, `quiet_hours_end`, `push_enabled`, `email_enabled`, `sms_enabled`, `marketing_opt_in` | **PostgreSQL (or DynamoDB) + Redis Cache:** Infrequent updates, read at `58,000+` peak QPS via Redis cache. |
| **`UserDevice`** | `user_id` (PK), `device_id` (SK), `platform`, `push_token`, `is_active`, `last_seen_at` | **DynamoDB:** Key-value lookups by `user_id` plus a GSI on `push_token` to deactivate stale tokens. |
| **`InAppNotification`** | `user_id` (PK), `created_at_ulid` (SK), `notification_id`, `title`, `body`, `deep_link`, `is_read`, `ttl_epoch` | **DynamoDB:** High write throughput (`50 GB/day`), chronological cursor pagination, native 90-day TTL expiry. |
| **`NotificationDelivery`** | `notification_id` (PK), `channel#attempt` (SK), `user_id`, `idempotency_key`, `priority`, `status`, `provider`, `provider_msg_id` | **DynamoDB / Cassandra:** Absorbs `300 GB/day` of append/status updates without RDBMS index contention. |

### Concrete Schema & Indexes

#### PostgreSQL DDL (Templates & User Preferences)
```sql
CREATE TABLE notification_templates (
    template_id      VARCHAR(64) NOT NULL,
    channel          VARCHAR(16) NOT NULL, -- 'PUSH', 'EMAIL', 'SMS', 'IN_APP'
    locale           VARCHAR(10) NOT NULL DEFAULT 'en-US',
    version          INT NOT NULL DEFAULT 1,
    subject_template TEXT,
    body_template    TEXT NOT NULL,
    is_critical      BOOLEAN NOT NULL DEFAULT FALSE,
    created_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (template_id, channel, locale, version)
);

CREATE TABLE user_preferences (
    user_id            BIGINT PRIMARY KEY,
    timezone           VARCHAR(64) NOT NULL DEFAULT 'UTC',
    quiet_hours_start  SMALLINT, -- Minutes from midnight (e.g., 1320 = 22:00)
    quiet_hours_end    SMALLINT, -- Minutes from midnight (e.g., 420 = 07:00)
    push_enabled       BOOLEAN NOT NULL DEFAULT TRUE,
    email_enabled      BOOLEAN NOT NULL DEFAULT TRUE,
    sms_enabled        BOOLEAN NOT NULL DEFAULT TRUE,
    marketing_opt_in   BOOLEAN NOT NULL DEFAULT FALSE,
    updated_at         TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

#### DynamoDB Key & GSI Design (Device Tokens, In-App Inbox, Delivery Audit Log)
- **`user_devices` Table:** This table uses `user_id` as the partition key and `device_id` as the sort key so workers can fetch every active device for a user in a single query. A global secondary index (`idx_token_lookup`) keyed by `push_token` lets us perform an `O(1)` lookup and immediately set `is_active = false` whenever APNs or FCM returns an `Unregistered` error.
- **`in_app_notifications` Table:** This table uses `user_id` as the partition key and `created_at_ulid` as the sort key so mobile clients can paginate chronologically with cursor queries in single-digit milliseconds. It also configures a native `ttl_epoch` attribute to automatically purge notifications older than 90 days without running expensive batch deletes.
- **`notification_deliveries` Table:** This table uses `notification_id` as the partition key and `channel#attempt_number` as the sort key to record every retry attempt cleanly without overwriting history. A global secondary index (`idx_provider_msg`) keyed by `provider_msg_id` supports `O(1)` lookups when third-party delivery webhooks from Twilio or SES asynchronously report `DELIVERED` or `BOUNCED` statuses.

---

## 3. API / System Interface (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Because notification delivery depends on external providers that can be slow or temporarily unavailable, our ingestion API must never block waiting for delivery. It validates the payload, checks the `Idempotency-Key`, durably enqueues the work, and immediately returns `202 Accepted`."*

### Endpoint 1: Trigger Single / Transactional Notification
```http
POST /v1/notifications
Authorization: Bearer <internal-service-jwt>
Idempotency-Key: <uuid-or-deterministic-hash>

{
  "user_id": 9845123,
  "template_id": "otp_login_code",
  "priority": "CRITICAL",
  "channels": ["SMS", "PUSH"],
  "variables": {
    "code": "482910",
    "expires_minutes": 5
  },
  "scheduled_at": null
}

-> 202 Accepted
{
  "notification_id": "ntf_01JFK8X9Q2M4V",
  "status": "QUEUED"
}
```
- **Edge Status Codes:**
  - `200 OK` (or `409 Conflict`): Returned if the same `Idempotency-Key` is retried with the same payload (returns the cached `notification_id` without re-sending), or `409` if the key is reused with a mismatched payload.
  - `400 Bad Request`: Returned when `template_id` is unknown, required `variables` are missing, or `channels` is invalid.
  - `413 Payload Too Large`: Returned if template variables or inline recipient batches exceed the `64 KB` (or `1,000` recipients) synchronous limit.
  - `429 Too Many Requests`: Returned with a `Retry-After` header if the upstream caller or target user exceeds frequency caps.

### Endpoint 2: Trigger Bulk Campaign Broadcast
```http
POST /v1/campaigns
Authorization: Bearer <internal-service-jwt>
Idempotency-Key: <campaign-run-id>

{
  "campaign_id": "camp_black_friday_2026",
  "s3_audience_uri": "s3://notifications-audiences/bf_2026_us.parquet",
  "template_id": "promo_bf_sale",
  "channels": ["PUSH", "EMAIL"],
  "scheduled_at": "2026-11-27T14:00:00Z"
}

-> 202 Accepted
{
  "campaign_run_id": "run_01JFK92A7B1Z",
  "status": "CHUNKING_STARTED"
}
```
- **Edge Status Codes:** The endpoint returns `409 Conflict` if the same campaign run was already triggered, and it returns `413 Payload Too Large` if a caller tries to pass millions of user IDs inline instead of providing an `s3_audience_uri`.

### Endpoint 3: User In-App Inbox & Preferences
```http
GET /v1/users/{user_id}/notifications?cursor=<ulid>&limit=20
Authorization: Bearer <user-jwt>

-> 200 OK
{
  "items": [
    {
      "notification_id": "ntf_01JFK8X9Q2M4V",
      "title": "New Login Detected",
      "body": "A new sign-in occurred from Seattle, WA.",
      "is_read": false,
      "created_at": "2026-12-22T09:15:00Z"
    }
  ],
  "next_cursor": "01JFK8X9Q2M4V"
}
```
The API also supports `PATCH /v1/users/{user_id}/notifications/{notification_id}` (returning `200 OK` when marking an item read) and `PUT /v1/users/{user_id}/preferences` (returning `200 OK` when updating channel opt-outs and quiet hours).

### Endpoint 4: Provider Delivery Webhook
```http
POST /v1/webhooks/providers/{provider}
X-Provider-Signature: <hmac-sha256>

{
  "provider_msg_id": "SM9f82a1c4...",
  "status": "DELIVERED",
  "error_code": null,
  "timestamp": "2026-12-22T09:15:04Z"
}

-> 200 OK
```
- **Edge Status Codes:** Returns `401 Unauthorized` or `403 Forbidden` if HMAC signature verification fails.

---

## 4. High-Level Design & Data Flow (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Let's evolve this design in three clear stages. We will start with a synchronous baseline to see why it fails under real traffic, then introduce asynchronous priority queues and Redis idempotency to decouple ingestion from delivery, and finally add production-grade rate limiters, circuit breakers, campaign chunking, and token hygiene."*

Walking through the architecture in three incremental versions keeps every added component justified by a concrete failure mode. Version 1 proves why synchronous delivery collapses the moment a vendor slows down or a bulk campaign runs. Version 2 solves ingestion blocking and traffic starvation by placing Redis idempotency and physically isolated priority queues in between the API and workers. Finally, Version 3 layers in the operational guardrails—chunked campaign fan-out, delayed quiet-hour timers, distributed token buckets, and multi-provider circuit breakers—that keep the platform healthy during real-world traffic spikes and vendor outages.

### Version 1: Simple (Baseline MVP)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Caller["🔌 Internal Caller"] --> LB["⚖️ Load Balancer"]
    LB --> API["⚙️ Notification Service"]
    API --> PG[("🗄️ PostgreSQL")]
    API --> Vendors["📡 APNs / Twilio / SES"]

    style API fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style PG fill:#f3e5f5,stroke:#8e24aa,color:#4a148c
    style Vendors fill:#fff3e0,stroke:#f57c00,color:#e65100
```
#### Block Explanation (What Each Block Does)
- **Load Balancer & Notification Service:** The service accepts incoming HTTP requests, queries PostgreSQL for user preferences and localized templates, and renders the message body synchronously inside the request lifecycle.
- **PostgreSQL:** A single relational database stores templates, user preferences, device tokens, and delivery logs in one place to keep the initial baseline simple.
- **External Vendors (APNs / Twilio / SES):** The Notification Service calls third-party providers directly over HTTP before returning a response to the upstream caller.
- **Where It Breaks:** If Twilio or APNs slows down, API threads block and upstream callers time out. A 1M-user marketing campaign saturates database connections and worker threads, starving 2FA OTPs. Furthermore, process crashes mid-request leave no durable retry state, and caller retries cause duplicate messages.

### Version 2: Better (Async Decoupling + Priority Queues + Idempotency)

Think of priority queue isolation like a **hospital triage desk**. An ambulance carrying a cardiac patient never waits behind fifty people checking in for routine annual physicals—it goes straight down an express emergency lane with dedicated doctors standing by. In the same way, our critical transactional alerts (2FA OTPs, password resets, fraud warnings) travel through dedicated high-priority queues and warm worker pools, while bulk marketing newsletters sit in a completely separate scheduled waiting room so a sudden ten-million-user campaign can never delay a time-sensitive login code.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Caller["🔌 Internal Caller"] --> API["⚙️ Notification API"]
    API --> Redis[("⚡ Redis Dedup & Cache")]
    API --> Router["🔀 Preference Router"]
    Router --> CritQ["🚨 Critical Queues"]
    Router --> BulkQ["📦 Bulk Queues"]
    CritQ --> Workers["👷 Channel Workers"]
    BulkQ --> Workers
    Workers --> Vendors["📡 Push / SMS / Email"]
    Vendors -.-> Webhook["🪝 Webhook Handler"]
    Webhook --> DDB[("🗄️ DynamoDB Logs & Inbox")]

    style API fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Redis fill:#ffebee,stroke:#d32f2f,color:#b71c1c
    style CritQ fill:#fff8e1,stroke:#ffa000,color:#e65100
    style BulkQ fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
    style DDB fill:#f3e5f5,stroke:#8e24aa,color:#4a148c
```
#### Block Explanation (What Each Block Adds in V2)
- **Redis (Dedup & Hot Cache):** Redis atomically checks `Idempotency-Key` values via `SET NX EX` in under `1 ms` to block duplicate requests, while also caching hot `user_preferences` and per-user frequency counters.
- **Preference Router & Isolated Queues (Kafka / SQS):** The router evaluates opt-outs and places messages into physically separate priority and channel queues (`sms-critical`, `push-critical`, `push-bulk`, `email-bulk`), allowing the API to return `202 Accepted` immediately.
- **Dedicated Channel Workers & DLQs:** Separate worker pools consume from critical and bulk queues, render templates, apply exponential backoff with jitter on transient failures, and route permanently failed messages to Dead-Letter Queues (DLQs).
- **DynamoDB & Webhook Handler:** DynamoDB persists the in-app inbox and absorbs high-volume delivery status updates asynchronously as third-party providers emit webhook callbacks.

### Version 3: Enhanced (Production Resilience, Failover & Scale Fan-Out)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 14}}}%%
flowchart LR
    API["⚙️ Notification API"] --> Kafka["📨 Priority Topics"]
    Campaign["📣 Campaign Chunker"] --> S3[("🪣 S3 Audience")]
    Campaign --> Kafka
    Kafka --> Delay["⏳ Scheduled / Quiet Timer"]
    Delay --> Kafka
    Kafka --> Workers["👷 Isolated Worker Pools"]
    Workers <--> RL["🪣 Redis Token Bucket"]
    Workers --> CB["⚡ Circuit Breaker & Failover"]
    CB --> Vendors["📡 Primary / Secondary Vendors"]

    style Campaign fill:#e3f2fd,stroke:#1976d2,color:#0d47a1
    style RL fill:#ffebee,stroke:#d32f2f,color:#b71c1c
    style CB fill:#fff3e0,stroke:#f57c00,color:#e65100
    style Delay fill:#ede7f6,stroke:#5e35b1,color:#311b92
```
#### Block Explanation (What Each Block Adds in V3)
- **Campaign Fan-Out Service (Chunked Batching):** This service reads multi-million-user segments from S3/Parquet in `1,000`-user chunks and feeds throttled bulk topics without touching the real-time ingestion API.
- **Delayed / Scheduled Queue (Timer Wheel / EventBridge):** This component holds quiet-hours-deferred or scheduled notifications until the user's local wake time, applying randomized jitter to prevent a `09:00 AM` thundering herd.
- **Distributed Outbound Rate Limiter (Redis Token Bucket):** The rate limiter paces outbound calls per vendor (`APNs`, `Twilio`, `SES`) so scaled-out workers never trigger vendor `429` throttling or IP blacklisting.
- **Circuit Breakers & Multi-Provider Failover:** When a primary SMS vendor like Twilio trips its circuit breaker (`> 50%` errors or timeouts), workers automatically fail over critical traffic to a secondary vendor such as AWS SNS or MessageBird while pausing bulk traffic.
- **Token Hygiene & Async Analytics:** Workers and webhook handlers mark invalid push tokens (`Unregistered`) as inactive in `user_devices` and stream delivery or open events through Kafka into S3 and ClickHouse for analytics.

Moving from V1 through V3 illustrates a core distributed-systems principle: isolate failure domains before chasing raw throughput. By pairing physically separated priority queues with backpressure controls at both ingestion (campaign chunking) and egress (token buckets and circuit breakers), a single misbehaving campaign or slow third-party vendor is contained without degrading the user's core experience.

### HLD Evolution Comparison Table
| HLD Version | What Changed | Bottleneck Solved | Trade-Off Added |
| :--- | :--- | :--- | :--- |
| **V1: Simple** | Single API + PostgreSQL + sync vendor calls | None (baseline MVP) | Thread blocking, cascade failures, no traffic isolation |
| **V2: Better** | Added Redis dedup/cache, isolated priority queues, DynamoDB, webhooks | Eliminates blocking ingestion and OTP starvation by bulk blasts | Eventual consistency on delivery state; more queues to manage |
| **V3: Enhanced** | Added Campaign Chunker, Delay Queue, Token Bucket, Circuit Breakers, Token Hygiene | Prevents vendor `429`s, 9 AM quiet-hour spikes, and single-vendor outages | Higher operational complexity across multi-vendor templates and webhooks |

### Step-by-Step Data Flow
1. **Real-Time Write & Delivery Flow:** An internal service sends `POST /v1/notifications` with an `Idempotency-Key`. The Notification API checks Redis (`SET key NX EX 86400`) to reject duplicates, writes the initial outbox/delivery state, publishes the event to the matching priority+channel queue (e.g., `sms-critical`), and returns `202 Accepted` in under `50 ms`. A dedicated critical worker pulls the message, re-checks cached `user_preferences` and frequency caps, renders the localized template, acquires a vendor token from the Redis Token Bucket, and dispatches the payload to the provider (failing over to a backup vendor if the circuit breaker is open). Later, the provider's webhook updates `notification_deliveries` in DynamoDB to `DELIVERED` or deactivates stale push tokens.
2. **In-App Read Flow:** When a user opens the mobile app, the client calls `GET /v1/users/{user_id}/notifications?cursor=<ulid>&limit=20`. The API queries DynamoDB's `in_app_notifications` table directly by `user_id` (PK) and `created_at_ulid` (SK) in reverse order, returning the latest 20 items in single-digit milliseconds without touching PostgreSQL.

---

## 5. Deep Dives (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Now that the end-to-end architecture is solid, I want to zoom in on the three hardest failure points in production: keeping bulk marketing blasts from starving OTPs, guaranteeing users don't receive duplicate alerts on retries, and surviving third-party vendor outages or rate limits."*

### Deep Dive 1: Traffic Isolation (Preventing Bulk Campaigns from Starving Critical OTPs)
- **The Challenge:** A 20M-user marketing campaign drops millions of messages into the pipeline in seconds. If critical 2FA OTPs share the same queue or worker pool, OTPs get stuck behind millions of promotional messages and breach the `< 5 second` SLA.

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Option A: Single Priority Queue (RabbitMQ Priority / Redis ZSET)** | Fewer queues and deployments to manage | Poor horizontal partitioning at millions of queued items; head-of-line contention and consumer starvation | ❌ Rejected |
| **Option B: Physically Separate Queues + Dedicated Worker Pools per Priority & Channel** | Complete bulkhead isolation (`sms-critical` vs. `sms-bulk`); independent autoscaling and aggressive rate limiting on bulk | More Kafka topics/SQS queues and worker deployments to monitor | ✅ Chosen |

- **How It Works:** Every channel is split into isolated priority queues (`push-critical`, `push-normal`, `push-bulk`, `sms-critical`, `sms-bulk`). Critical worker pools run with warm headroom and autoscale aggressively on queue lag, while bulk worker pools are capped so they never exhaust shared database or vendor connection pools.

### Deep Dive 2: Idempotency & Effectively-Once User Experience
- **The Challenge:** Network timeouts between callers and the API, or worker crashes after calling Twilio but before acknowledging the queue offset, cause at-least-once retries that can send duplicate SMS or push notifications.

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Option A: Database Unique Constraint Only** | Strong durability in a single ACID store | High write/lock contention on RDBMS at `58,000` peak QPS | ❌ Rejected |
| **Option B: Two-Layer Idempotency (Redis Atomic Gate + Provider Dedup Headers)** | Sub-millisecond deduplication at ingestion (`< 1 ms`); catches both API retries and worker redeliveries | Small window if Redis crashes before DB state is persisted (mitigated by AOF/replication + DB check for critical OTPs) | ✅ Chosen |

- **How It Works:** At ingestion, the API runs `SET idemp:<key> "PROCESSING" NX EX 86400` in Redis. Duplicate caller retries immediately return the cached `notification_id`. At the worker layer, before calling a vendor, the worker checks `notification_deliveries` in DynamoDB to confirm the attempt hasn't already succeeded, and passes vendor-supported deduplication headers such as `apns-collapse-id` or custom provider message IDs.

### Deep Dive 3: Third-Party Provider Outages, Rate Limits & Thundering Herd
- **The Challenge:** External gateways (Twilio, APNs, SES) enforce strict TPS quotas and experience occasional 10–30 minute outages. Naive immediate retries hammer a struggling vendor and trigger cascading `429` errors.

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Option A: Simple Immediate Retries in Worker** | Minimal code to implement | Exhausts worker threads and triggers retry storms / IP blacklisting | ❌ Rejected |
| **Option B: Distributed Token Bucket + Circuit Breaker + Exponential Backoff with Jitter + Multi-Provider Failover** | Respects vendor TPS quotas; isolates outages; keeps critical OTPs flowing via secondary providers | Higher operational complexity (secondary vendor contracts, template sync, multiple webhook parsers) | ✅ Chosen |

- **How It Works:** Before dispatching, workers acquire a permit from a Redis Token Bucket keyed by `provider:channel`. Transient `429` or `5xx` responses push the message to a retry topic with exponential backoff plus randomized jitter (`2^attempt * base + random_jitter`). Sustained failures trip a per-provider Circuit Breaker, routing `CRITICAL` messages to a warm secondary provider (e.g., Twilio -> AWS SNS) while pausing `BULK` queues. Non-retryable `4xx` errors (`Unregistered` token, unsubscribed number) immediately abort retries and trigger token cleanup.

---

## 6. Failure Modes & Graceful Degradation

| Component Failure | Impact on Users | Mitigation / Fallback |
| :--- | :--- | :--- |
| **Poison Pill Message Loop** | A malformed payload or corrupt template crashes workers repeatedly, blocking a queue partition | Cap retries (3–5 attempts) and route immediately to a Dead-Letter Queue (DLQ) with automated alerting. |
| **Quiet Hours Thundering Herd (9:00 AM Spike)** | Millions of deferred alerts across a timezone become eligible at `09:00:00` local time simultaneously | Add randomized jitter (`0–15 min` spread) to quiet-hour release timestamps for bulk/marketing messages and pace via rate-limited queues. |
| **Stale / Invalid Device Tokens** | Sending pushes to millions of uninstalled app tokens wastes worker capacity and hurts sender reputation | Parse `Unregistered` / `InvalidRegistration` feedback from APNs/FCM and immediately set `is_active = false` in `user_devices` via the `push_token` GSI. |
| **Redis Cluster Partial Outage** | Rate-limit checks and idempotency cache temporarily unavailable | Fail open on non-critical preference caches (fall back to DB read replicas), use local in-memory token buckets as a safety cap, and enforce DynamoDB conditional writes for critical OTP dedup. |
| **Primary SMS / Email Provider Outage** | Critical OTPs and transactional emails fail to deliver | Circuit breaker trips on `> 50%` 5xx/timeouts and fails over `CRITICAL` traffic to a secondary vendor while pausing `BULK` traffic. |

---

## 7. Common Follow-Up Curveballs ("What If?" Q&A)

1. **What if a user opts out of marketing notifications right after a 10M-user campaign starts chunking?**
   - *Answer:* Never bake preference checks solely into the initial campaign chunker, because a 10M-user campaign can take 30–60 minutes to drain. Instead, re-check the Redis-cached `user_preferences` inside the delivery worker right before calling the third-party provider so opt-outs take effect within seconds.
2. **What if a major breaking news event triggers a 50M-user push notification in 10 seconds?**
   - *Answer:* The Campaign Service accepts `202 Accepted` immediately, streams audience IDs in `1,000`-user chunks from S3 into the `push-bulk` queue, and lets workers drain at the maximum sustainable rate permitted by APNs/FCM connection pools and outbound token buckets. The queue absorbs the 50M-message spike without impacting critical OTP latency.
3. **How do you guarantee a notification isn't lost if the API crashes right after returning `202 Accepted`, or between a database write and a queue publish?**
   - *Answer:* Use the **Transactional Outbox Pattern** (write the notification state and an outbox event in the same local database transaction, with a CDC/relay publishing to Kafka/SQS) or publish directly to a durable replicated log (`Kafka` with `acks=all`) before returning `202 Accepted` and let downstream consumers persist the audit state.

> [!TIP]
> **Senior Signals vs. Red Flags**
> - **✅ Senior Signal:** Proactively separates critical transactional traffic (OTPs) from bulk marketing using physically isolated queues and worker pools, designs for vendor unreliability (token buckets, circuit breakers, jittered retries, multi-provider failover, DLQs), and pairs at-least-once delivery with two-layer idempotency.
> - **❌ Red Flag:** Putting all channels and priorities into a single FIFO queue, calling APNs/Twilio/SES synchronously inside the HTTP request handler, using a single relational table for billions of audit logs, or retrying non-retryable `4xx` invalid-token errors forever.
