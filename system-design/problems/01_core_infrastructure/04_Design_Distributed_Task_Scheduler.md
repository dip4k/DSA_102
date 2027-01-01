# 🏗️ System Design Practice Worksheet: Design a Distributed Task Scheduler / Delayed Job Queue

> **Category:** Core Infrastructure | **Difficulty:** Hard | **Timebox:** 45 Minutes
> **Primary Patterns:** Time-Bucketed Partitioning, Leases & Fencing Tokens, Hierarchical Timing Wheels, DLQ

---

## 1. Requirements (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"A distributed task scheduler sounds like a simple cron job until you hit millions of delayed tasks, midnight thundering herds, and worker crashes mid-execution. The hardest part isn't running the job—it's finding due jobs without scanning billions of database rows and ensuring a paused or 'zombie' worker never corrupts state after its lease expires."*

### Functional Requirements
1. **Schedule One-Off & Recurring Jobs:** Clients can submit one-off delayed jobs (`run_at`) or recurring cron jobs (`cron_expr`) with a target webhook/queue payload, priority, and retry policy.
2. **Reliable Triggering at Due Time:** When `NOW() >= run_at`, the scheduler dispatches the job to an execution worker with **at-least-once** delivery guarantees.
3. **Lease, Heartbeat & Retry Management:** Workers lease jobs for a bounded TTL, send heartbeats for long-running tasks, and automatically retry failed jobs using exponential backoff before routing poison pills to a Dead-Letter Queue (DLQ).
4. **Cancel & Status Inspection:** Clients can cancel pending jobs or inspect execution history and current job status (`PENDING`, `RUNNING`, `SUCCEEDED`, `FAILED`, `CANCELLED`).
- **Out of Scope:** Arbitrary code sandboxing (like AWS Lambda container orchestration), complex multi-step DAG workflow UIs (Airflow/Temporal), and user authentication.

### Non-Functional Requirements
| Requirement | Target / Expectation | Why It Matters for Design |
| :--- | :--- | :--- |
| **Scale** | `100M` active scheduled jobs; `10,000` avg jobs/sec, spiking to `100,000+` jobs/sec at `:00` minute/midnight boundaries | A naive `SELECT * FROM jobs WHERE run_at <= NOW()` query melts the database; we need time-bucketed partitioning and cron jitter. |
| **Consistency vs. Availability** | **High Availability (AP)** for job submission; **Lease-based Mutual Exclusion (CP)** per execution | Submissions must never fail; two workers must not execute or commit the same job attempt simultaneously without fencing. |
| **Trigger Accuracy** | `< 1–2 seconds` drift from `run_at` for normal jobs | Sub-second precision requires in-memory timing wheels or Redis `ZSET`s for the near-term (`next 60s`) window. |
| **Durability** | Zero lost scheduled jobs once acknowledged (`201 Created`) | Job definitions must be persisted to durable storage (PostgreSQL/Cassandra/DynamoDB) before returning `201`. |

### Back-of-the-Envelope Estimation (Only What Drives Design)
- **Write & Trigger QPS:** `10,000` avg jobs/sec = `~864M` jobs/day. At `:00` UTC midnight, cron jobs can spike `10x` to **`100,000+` jobs/sec**, requiring **partitioned time buckets** and **cron jitter**.
- **Storage Sizing:** `100M` active jobs * `1 KB` average payload/metadata = `100 GB` active working set. Over 30 days of execution history (`864M/day * 30 * 500 B`), history reaches `~13 TB`, driving **time-partitioned tables** with automated TTL/archival.
- **Hot Window RAM Fit:** Jobs due in the next `60 seconds` at `10,000/s` = `600,000` job IDs * `64 bytes` = `~38 MB`! The entire near-term execution wheel easily fits in RAM across a small dispatcher fleet.

Those numbers reveal the central design insight for this entire problem. When you have `100M` active jobs scheduled across weeks, months, or years, running a traditional `SELECT * FROM jobs WHERE run_at <= NOW()` forces the database to constantly wade through a massive index dominated by rows that are not due yet. Time-bucketed partitioning flips that equation around by grouping rows into narrow 1-minute buckets based on `floor(next_run_at / 60)`. Instead of scanning the haystack every second, dispatchers simply open the single bucket representing the current minute, read a tiny sequential slice of due jobs, and ignore the remaining 99.9% of future work until its minute arrives.

---

## 2. Core Entities (~4 minutes)

> 💭 **Thinking Out Loud:**
> *"Let's separate the durable job definition from individual execution attempts. That way, recurring cron schedules stay clean while every retry gets its own monotonically increasing `fencing_token` (attempt number) to block zombie workers."*

Separating the durable schedule from its individual run attempts prevents two very different lifecycles from colliding in the same row. The `Job` entity captures *what* should run and *when*, staying intact across retries and recurring cron cycles, while `JobExecution` records *each concrete attempt* by a worker to deliver it. This separation also gives you a clean audit trail for debugging failed webhooks and provides a natural home for the monotonically increasing `fencing_token` that guards against duplicate state updates.

| Entity | Key Fields | Storage & Notes |
| :--- | :--- | :--- |
| **`Job`** | `job_id`, `tenant_id`, `idempotency_key`, `cron_expr`, `next_run_at`, `bucket_id`, `payload`, `status`, `max_retries` | Durable DB (PostgreSQL / Cassandra). Partitioned by `time_bucket` (`YYYYMMDDHHMM`) + `shard_id`. |
| **`JobExecution`** | `execution_id`, `job_id`, `attempt`, `fencing_token`, `worker_id`, `lease_expires_at`, `status`, `error_msg` | Durable DB. Tracks each lease attempt; `fencing_token` prevents stale zombie writes. |
| **`NearTermWheel`** | `bucket_ts_sec`, `job_id`, `priority` | In-memory Hierarchical Timing Wheel or sharded Redis `ZSET` holding jobs due in the next `60s`. |

### Concrete Schema & Indexes
```sql
CREATE TABLE jobs (
    job_id           UUID NOT NULL,
    tenant_id        UUID NOT NULL,
    time_bucket      BIGINT NOT NULL, -- e.g., epoch_minute = floor(next_run_at / 60)
    idempotency_key  VARCHAR(128) NOT NULL,
    cron_expr        VARCHAR(64),
    next_run_at      TIMESTAMPTZ NOT NULL,
    payload          JSONB NOT NULL,
    status           VARCHAR(16) NOT NULL, -- PENDING, QUEUED, RUNNING, SUCCEEDED, DLQ, CANCELLED
    max_retries      INT NOT NULL DEFAULT 3,
    fencing_token    BIGINT NOT NULL DEFAULT 0,
    PRIMARY KEY (time_bucket, job_id)
) PARTITION BY RANGE (time_bucket);

CREATE UNIQUE INDEX uq_jobs_tenant_idem ON jobs (tenant_id, idempotency_key, time_bucket);

-- Fast minute-bucket scan for dispatcher nodes
CREATE INDEX idx_jobs_bucket_status ON jobs (time_bucket, next_run_at)
    WHERE status = 'PENDING';

CREATE TABLE job_executions (
    execution_id     UUID PRIMARY KEY,
    job_id           UUID NOT NULL,
    fencing_token    BIGINT NOT NULL,
    worker_id        VARCHAR(64) NOT NULL,
    lease_expires_at TIMESTAMPTZ NOT NULL,
    status           VARCHAR(16) NOT NULL, -- LEASED, SUCCEEDED, FAILED, EXPIRED
    created_at       TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

---

## 3. API / System Interface (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Clients need a simple contract to schedule, inspect, and cancel jobs. Notice we require `Idempotency-Key` on `POST /v1/jobs` so network retries never schedule duplicate tasks, and we return `429 Too Many Requests` if a noisy tenant exceeds their quota."*

### Endpoint 1: Schedule a Job
```http
POST /v1/jobs
Authorization: Bearer <jwt>
Idempotency-Key: 9f8e7d6c-1122-3344-5566-778899aabbcc

{
  "run_at": "2026-12-24T00:00:00Z",
  "cron_expr": "0 * * * *",
  "payload": { "webhook_url": "https://api.example.com/billing/close", "account_id": "acc_42" },
  "max_retries": 5
}

-> 201 Created
{
  "job_id": "j-10293847",
  "status": "PENDING",
  "next_run_at": "2026-12-24T00:00:00Z"
}
```

### Endpoint 2: Cancel a Pending Job
```http
DELETE /v1/jobs/{job_id}
Authorization: Bearer <jwt>

-> 200 OK
{
  "job_id": "j-10293847",
  "status": "CANCELLED"
}
```

---

## 4. High-Level Design & Data Flow (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Let's evolve the architecture in three clear steps: a simple single-DB poller, a better version that decouples scheduling from execution via Kafka and time-bucketed shards, and an enhanced production version with Hierarchical Timing Wheels, fencing tokens, and per-tenant shuffle sharding."*

In a 45-minute interview, jumping straight to Kafka, `etcd`, and Timing Wheels can feel like over-engineering unless you show *which bottleneck forces each upgrade*. Version 1 proves the core durability contract with a single database poller, which works well at small scale but quickly collapses under lock contention and slow downstream webhooks. Version 2 fixes both bottlenecks by introducing time-bucketed partitions and inserting Kafka between dispatchers and workers, decoupling *when a job becomes due* from *how long it takes to run*. Finally, Version 3 eliminates repeated per-second database polling by loading the upcoming minute into an in-memory Timing Wheel while adding fencing tokens, cron jitter, and shuffle sharding to survive real-world failures and midnight spikes.

### Version 1: Simple (Baseline MVP)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Client["📱 Client"] --> API["⚙️ Scheduler API"]
    API --> DB[("🗄️ Single PostgreSQL")]
    Poller["⏱️ Cron Poller<br/>(SKIP LOCKED)"] -->|"Poll every 1s"| DB
    Poller -->|"Execute"| Target["🎯 Target Webhook"]

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style API fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style DB fill:#fffde7,stroke:#f9a825,color:#f57f17
    style Poller fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Target fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
```

#### Block Explanation
- **Scheduler API (`API`):** Persists incoming jobs into a single PostgreSQL table.
- **Cron Poller (`Poller`):** Runs `SELECT ... WHERE next_run_at <= NOW() FOR UPDATE SKIP LOCKED` every second and executes the target webhook directly.
- **Where V1 Breaks:** At `10,000+` jobs/sec, polling a single unpartitioned table creates massive index/WAL contention, and running webhooks inside the poller ties up scheduler threads on slow targets.

### Version 2: Better (Time-Bucketed Shards + Kafka + Worker Pool)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Client["📱 Client"] --> API["⚙️ Scheduler API"]
    API -->|"Hash(bucket, shard)"| DB[("🗄️ Time-Partitioned DB")]
    Disp["🧭 Shard Dispatchers<br/>(etcd Leases)"] -->|"Scan Current Minute"| DB
    Disp -->|"Publish Due Jobs"| Kafka["📨 Kafka<br/>(Priority Topics)"]
    Kafka --> Workers["⚡ Worker Pool<br/>(Lease + Heartbeat)"]
    Workers --> Target["🎯 Target / DLQ"]

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style API fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style DB fill:#fffde7,stroke:#f9a825,color:#f57f17
    style Disp fill:#ede7f6,stroke:#4527a0,color:#311b92
    style Kafka fill:#eceff1,stroke:#455a64,color:#263238
    style Workers fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style Target fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
```

#### Block Explanation
- **Time-Partitioned DB (`DB`):** Partitions jobs by `time_bucket` (1-minute or 5-minute buckets) + `shard_id`, so dispatchers only scan the tiny active minute partition instead of `100M` future rows.
- **Shard Dispatchers (`Disp`):** Each dispatcher owns a subset of shards via `etcd` leases, reads the current minute's bucket once, and pushes due jobs into Kafka.
- **Worker Pool (`Workers`):** Pulls from Kafka, acquires a `30s` lease with a monotonically increasing `fencing_token`, and executes the task asynchronously.

### Version 3: Enhanced (Timing Wheels + Fencing + Shuffle Sharding)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 14}}}%%
flowchart LR
    Client["📱 Client"] --> API["⚙️ API + Cron Jitter"]
    API --> DB[("🗄️ Sharded Store<br/>(Fencing Check)")]
    Disp["🧭 Dispatcher +<br/>⏱️ Timing Wheel (60s)"] -->|"Prefetch 60s"| DB
    Disp -->|"Push at Exact Sec"| Kafka["📨 Kafka<br/>(Shuffle-Sharded)"]
    Kafka --> Workers["⚡ Isolated Workers"]
    Workers -->|"Fenced Commit"| DB
    Workers -->|"Max Retries"| DLQ["🚨 Dead-Letter Queue"]

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style API fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style DB fill:#fffde7,stroke:#f9a825,color:#f57f17
    style Disp fill:#ede7f6,stroke:#4527a0,color:#311b92
    style Kafka fill:#eceff1,stroke:#455a64,color:#263238
    style Workers fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style DLQ fill:#ffebee,stroke:#c62828,color:#b71c1c
```

#### Block Explanation
- **Hierarchical Timing Wheel (`Disp`):** Dispatchers prefetch the next `60 seconds` of jobs from the database once per minute into an in-memory Timing Wheel (`O(1)` insert/tick), firing jobs into Kafka at the exact second without repeated DB polling.
- **Cron Jitter (`API`):** Automatically spreads `:00` midnight cron bursts across a configurable `+-5s` or `+-30s` window unless `exact_timing = true`.
- **Fenced Commit & Shuffle Sharding (`Workers` -> `DB`):** Workers commit completion with `WHERE fencing_token = :token`, rejecting stale zombie workers. Kafka topics/worker pools are shuffle-sharded so one tenant's slow webhook never starves others.

### HLD Evolution Comparison Table
| HLD Version | What Changed | Bottleneck Solved | Trade-Off Added |
| :--- | :--- | :--- | :--- |
| **Version 1: Simple** | Single DB + `SKIP LOCKED` poller | Baseline delayed execution | Table/index contention; coupled execution |
| **Version 2: Better** | Minute-bucketed partitions + Kafka + Workers | Eliminates full-table scans & decouples execution | Slight `1–5s` polling drift; requires `etcd` shard coordination |
| **Version 3: Enhanced** | 60s in-memory Timing Wheel + Fencing + Jitter | Sub-second precision, zero zombie corruption, spike smoothing | Prefetch recovery needed if a dispatcher crashes mid-minute |

### Step-by-Step Data Flow
1. Client submits `POST /v1/jobs` with `run_at` and `Idempotency-Key`; the API computes `time_bucket = floor(run_at / 60)` (adding optional jitter for `:00` crons) and persists the row in the matching partition.
2. At `T - 5s` before each minute boundary, the shard's Dispatcher prefetches all `PENDING` jobs for that `time_bucket` into its in-memory **Timing Wheel** and marks them `QUEUED`.
3. As the wheel ticks each second, due jobs are published to Kafka.
4. A Worker consumes the job, atomically increments `fencing_token` in `DB` (`UPDATE jobs SET fencing_token = fencing_token + 1, status = 'RUNNING'`), and executes the target webhook while sending `10s` heartbeats.
5. On completion, the worker commits `SUCCEEDED` guarded by `AND fencing_token = :my_token`; if recurring, it inserts the next `next_run_at` occurrence in the same transaction.

---

## 5. Deep Dives (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Let's tackle the three classic Staff-level curveballs for a task scheduler: how we index due jobs without burning the database, how we stop zombie workers from corrupting state, and how we survive midnight thundering herds."*

### Deep Dive 1: Due-Time Indexing — SQL vs. Redis ZSET vs. Timing Wheel

Think of the 60-second **Hierarchical Timing Wheel** like a revolving kitchen timer mounted on top of a circular pigeonhole rack with 60 labeled slots—one slot for each second of the upcoming minute. When a dispatcher prefetches the next minute's jobs from its time-bucketed database partition, it simply drops each job ID into the slot matching its target second (`run_at % 60`), which takes constant `O(1)` time without any sorting or tree rebalancing. A single background pointer then clicks forward once per second, emptying only the current slot into Kafka and immediately returning to sleep. Because the rack only holds the hot 60-second window (roughly `38 MB` of job IDs at `10,000` jobs/sec), it fits effortlessly in RAM while the durable database stays completely quiet until the next minute boundary.

| Approach | Lookup Complexity | Durability | Best Use Case |
| :--- | :--- | :--- | :--- |
| **Unpartitioned SQL `WHERE run_at <= NOW()`** | `O(log N)` + heavy lock/index thrash | ✅ Full ACID | `< 100` jobs/sec only |
| **Redis `ZSET` (`ZRANGEBYSCORE`)** | `O(log N + M)` in RAM | ⚠️ Needs AOF/DB backup | Moderate scale (`< 10M` active jobs) |
| **Time-Bucketed DB + 60s Timing Wheel** | `O(1)` per tick in RAM; sequential DB batch read | ✅ Full ACID + `O(1)` trigger | ✅ **100M+ jobs & 100K/s triggers** |

### Deep Dive 2: Preventing Duplicate / Zombie Execution with Fencing Tokens

Distributed leases alone cannot stop a slow or paused worker from corrupting state once it wakes back up—this is the classic **zombie-worker gap**. Picture a **sequentially numbered wristband or boarding-pass stamp** checked at the gate every time a worker tries to commit a result. When Worker A receives the job, it gets stamped with token `1`. If Worker A freezes during a `40s` GC pause, the Lease Sweeper expires its lease and hands the job to Worker B with a higher stamp, token `2`. When Worker A finally wakes up and tries to present stamp `1` to the database, the storage layer sees that the job already expects token `2` and immediately turns Worker A away at the door.

- **The Zombie Scenario:** Worker A acquires a `30s` lease (`fencing_token = 1`), then hits a `40s` JVM/CLR GC pause. The Lease Sweeper assumes Worker A died, expires the lease, and assigns the job to Worker B with `fencing_token = 2`. Worker A wakes up and tries to mark the job `SUCCEEDED` (or write to the target state).
- **The Fix:** Every state mutation in `DB` checks `WHERE job_id = :id AND fencing_token = :token` (or `token >= current_token` on downstream sinks). Worker A's stale `token = 1` write is rejected with `0 rows updated`.

### Deep Dive 3: Midnight Thundering Herd & Noisy Neighbors

Traffic to a distributed scheduler is rarely smooth, because humans and frameworks overwhelmingly default recurring jobs to round boundaries like top-of-the-hour or UTC midnight. Without proactive smoothing and tenant isolation, a single noisy customer or midnight cron wave can starve healthy latency-sensitive jobs across the entire cluster.

- **Cron Jitter:** Millions of daily billing/report jobs default to `0 0 * * *`. Spreading non-strict crons by `hash(job_id) % 300` seconds flattens a `100K/s` spike into a `333/s` trickle.
- **Per-Tenant Shuffle Sharding:** Assign each tenant `K = 2` virtual queues out of `N = 16` worker pools (`C(16,2) = 120` combinations). One tenant scheduling `1M` failing webhooks cannot exhaust worker threads for all other tenants.

---

## 6. Failure Modes & Graceful Degradation

| Component Failure | Impact on Users | Mitigation / Fallback |
| :--- | :--- | :--- |
| **Dispatcher Crashes Mid-Minute** | Unfired jobs in its 60s Timing Wheel stall | `etcd` lease expires (`10s`); standby dispatcher re-reads `QUEUED` jobs with `next_run_at <= NOW()` from the active minute bucket and replays them. |
| **Worker Crashes Mid-Execution** | Job stops progressing | Lease TTL (`30s`) expires; sweeper re-queues job with `fencing_token + 1` and exponential backoff. |
| **Target Webhook Down (Poison Pill)** | Retries waste worker capacity | After `max_retries` with exponential backoff + jitter, move job to DLQ and alert tenant. |
| **Clock Skew Across Nodes** | Jobs fire slightly early/late | Run NTP/chrony; use monotonic clocks for Timing Wheel ticks and DB `NOW()` for lease checks. |

---

## 7. Common Follow-Up Curveballs ("What If?" Q&A)

Once your core architecture is on the whiteboard, interviewers love probing edge cases that separate theoretical diagrams from production-hardened systems. Walk through these follow-ups calmly by tying each answer back to the core primitives you already introduced.

1. **What if a client schedules a job 5 years in the future?**
   - *Answer:* Partitioning by `time_bucket` means a 5-year-future job sits in a cold future partition (or a single `far_future` overflow partition) and is **never** scanned by today's dispatchers or loaded into RAM.
2. **What if a job needs to run for 2 hours instead of 5 seconds?**
   - *Answer:* Don't set a 2-hour lease (otherwise a crash takes 2 hours to detect). Keep the lease short (`30s`) and have the worker send an async heartbeat every `10s` to extend `lease_expires_at = NOW() + 30s`.
3. **What if a user cancels a job 100 ms before it is supposed to fire (when it's already in Kafka)?**
   - *Answer:* `DELETE /v1/jobs/{id}` marks the row `CANCELLED` in the DB and writes `job_id` to a short-lived Redis cancellation set (`cancel:{job_id}`, TTL `5m`). Workers check Redis before executing and abort cleanly.
4. **What if the scheduler suffers 20 minutes of downtime and a recurring hourly or every-minute cron job misses multiple ticks?**
   - *Answer:* Never blindly replay a backlog of missed cron ticks all at once, or you will trigger a self-inflicted recovery storm. Attach an explicit `misfire_policy` to each job: `FIRE_ONCE` (coalesce missed runs into a single catch-up execution for idempotent syncs), `SKIP` (jump straight to the next future cron slot for real-time health pings), or `RUN_ALL` (rate-limited replay reserved only for strict billing/ledger pipelines).
5. **What if a worker finishes calling a downstream webhook, crashes right before committing `SUCCEEDED`, and the retry fires the webhook a second time?**
   - *Answer:* Because network failures sit outside the scheduler's database transaction, a distributed scheduler provides **at-least-once** delivery, not magic "exactly-once" HTTP calls. Pass a deterministic `execution_idempotency_key` (for example, `hash(job_id, scheduled_run_at)`) in the webhook header and sign requests with an HMAC so downstream receivers can safely deduplicate retries without charging a customer twice.

> [!TIP]
> **Senior Signals vs. Red Flags**
> - **✅ Senior Signal:** Clearly narrating the V1 -> V2 -> V3 evolution, replacing `SELECT * WHERE run_at <= NOW()` with time-bucketed partitions + a 60s in-memory Timing Wheel, closing the zombie-worker gap with monotonically increasing Fencing Tokens, defining `misfire_policy` for downtime catch-up, and applying cron jitter + shuffle sharding for midnight bursts.
> - **❌ Red Flag:** Polling a single unpartitioned SQL table every second, relying on `Thread.sleep()` or in-memory timers without durable storage, or claiming a distributed scheduler can guarantee "exactly-once" webhook execution without downstream idempotency keys.
