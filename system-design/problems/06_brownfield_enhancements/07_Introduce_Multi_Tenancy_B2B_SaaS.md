# 🔧 Brownfield Enhancement Practice Worksheet: Add Enterprise Multi-Tenancy & Isolation to a Single-Tenant SaaS

> **Category:** Brownfield Enhancements | **Difficulty:** Hard | **Timebox:** 45 Minutes
> **Primary Patterns:** Tenant Isolation, Row-Level Security, VIP Silo Sharding, Noisy Neighbor Rate Limiting

---

## 1. Audit & Bottlenecks (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Before proposing any new infrastructure, I want to understand how our single-tenant fleet operates today, quantify where the unit economics and operational workflows are breaking, and confirm our zero-downtime constraints. With 420 live B2B customers generating 18,000 QPS, we cannot afford a maintenance-window migration or any cross-tenant data leak."*

### Current-State Architecture

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    C1["🏢 SMB Tenants (390)"] --> LB1["⚖️ Per-Tenant Ingress"]
    LB1 --> API1["🏛️ Dedicated K8s Pod<br/>(.NET 8 / Node.js)"]
    API1 --> DB1[("🗄️ Idle RDS Postgres<br/>< 8% CPU (x390)")]

    C2["🏦 Enterprise VIPs (30)"] --> LB2["⚖️ Per-Tenant Ingress"]
    LB2 --> API2["🏛️ Dedicated K8s Pod<br/>(.NET 8 / Node.js)"]
    API2 --> DB2[("🗄️ Heavy RDS Postgres<br/>60% Traffic (x30)")]

    style C1 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style DB1 fill:#ffebee,stroke:#c62828,color:#b71c1c
    style C2 fill:#ede7f6,stroke:#4527a0,color:#311b92
    style DB2 fill:#fff3e0,stroke:#ef6c00,color:#e65100
```

- **Block Explanation:**
  - **Per-Tenant Ingress & Dedicated Kubernetes Pods (`420` stacks):** Every customer—whether a 5-person startup or a Fortune 500 enterprise—receives an isolated Kubernetes namespace, a dedicated .NET 8 / Node.js API deployment, and a dedicated Redis instance for sessions and caching.
  - **Dedicated RDS PostgreSQL Instances (`db_tenant_<id>`):** Each customer owns a standalone PostgreSQL 15 instance behind a per-tenant connection pool. The application assumes single-tenancy everywhere, so tables have no `tenant_id` column and queries run without tenant scoping.
  - **Traffic Skew:** Aggregate fleet peak is `18,000 QPS` (`12,500 QPS` reads, `5,500 QPS` writes). Traffic follows a steep power-law curve: the top `5%` of Enterprise tenants generate `~60%` of total traffic and `~75%` of write volume, while the bottom `300` SMB tenants average `< 5 QPS` each.

### Bottleneck Diagnosis & Constraints

| Dimension | Current Observation / Constraint | Impact |
| :--- | :--- | :--- |
| **Unit Economics Collapse** | `390` SMB PostgreSQL instances sit at `< 8%` average CPU and memory utilization. | Burns `USD 180k+/month` in idle RDS, Redis, and Kubernetes control-plane overhead. |
| **Migration & Schema Drift** | Running a single `ALTER TABLE` sequentially across `420` databases takes `3.5+ hours`. | Routinely hits CI/CD timeouts, leaving `10–15%` of tenants in partial schema drift. |
| **Onboarding & Control-Plane Exhaustion** | Terraform state, telemetry, and connection pools scale linearly with tenant count. | Onboarding a new SMB customer takes `45 minutes` of infra provisioning instead of `< 500 ms`. |
| **Enterprise Compliance & Noisy Neighbors** | Larger Enterprise prospects demand regional residency, custom SLAs, and zero noisy-neighbor risk during webhook/batch spikes. | Ad-hoc single-tenant scripts cannot enforce uniform tier SLAs or fast tenant promotion. |
| **Downtime & Stack Constraint** | Zero-downtime migration required; keep core .NET 8 / Node.js domain logic and PostgreSQL 15 intact. | Rules out a "big-bang" `pg_dump` / `pg_restore` cutover or rewriting business workflows. |

---

## 2. Keep vs. Augment vs. Extract (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Rewriting our core business logic to support multi-tenancy from scratch would stall product delivery for months and introduce regressions. Following the AWS Well-Architected SaaS Lens (Pool / Bridge / Silo), we should keep our domain logic untouched, wrap it with tenant context and edge rate limiting, consolidate the 390 SMBs into a Row-Level Security pool, and preserve physical silos only for the 30 high-paying VIPs."*

| Component / Layer | Decision | Architectural Action | Why (ROI & Risk) |
| :--- | :--- | :--- | :--- |
| **Core Monolith / Domain Logic** | **KEEP** | Retain existing business workflows, billing rules, and domain entities; inject a scoped `ITenantContext` middleware at the request boundary. | Rewriting core domain logic risks silent regressions with zero customer-facing value. |
| **Identity, Auth & Edge Gateway** | **AUGMENT** | Upgrade the API Gateway (Envoy / Kong / YARP) to extract `tenant_id` and `tier` from JWT claims, enforce per-tenant token-bucket rate limits, and route dynamically to Pool vs. VIP Silo. | High ROI: centralizes authentication, tenant resolution, and noisy-neighbor throttling before requests hit compute or databases. |
| **PostgreSQL Data Layer** | **AUGMENT + SHARD** | Consolidate `390` SMBs into a **Shared Pool Cluster** enforced by PostgreSQL Row-Level Security (`FORCE ROW LEVEL SECURITY`) behind PgBouncer (Transaction Mode). Keep/migrate `30` Enterprise tenants onto **VIP Silo Shards / Cells**. | Cuts infrastructure spend by `70–90%` on the SMB long tail while preserving physical isolation and dedicated SLAs for Enterprise VIPs. |
| **Async Background Workers** | **AUGMENT** | Propagate `tenant_id` explicitly in every queue payload (Kafka / SQS / RabbitMQ) and partition worker queues by tier (`vip-high-prio`, `pool-standard`). | Prevents a single tenant's 100k-row CSV export or webhook storm from starving background jobs for other tenants. |
| **Tenant Routing & Provisioning Control Plane** | **EXTRACT** | Extract a dedicated **Tenant Directory & Routing Service** (backed by globally cached metadata) paired with a **Strangler Fig** edge router. | Decouples tenant placement (Pool vs. VIP Pod) from application code, enabling live tenant promotion and rebalancing without code deploys. |

---

## 3. Target Design & Data Integration (~10 minutes)

> 💭 **Thinking Out Loud:**
> *"Our target architecture is a Bridge / Hybrid model: every request enters through a single tenant-aware Edge Gateway, consults a fast cached Tenant Directory, and routes either to the shared Pooled Fleet (for SMBs) or an isolated VIP Cell (for Enterprise). Crucially, the new shared pool and VIP shards will never share a live database connection with the legacy silos—we will synchronize data asynchronously via CDC."*

### Target-State Architecture

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 14}}}%%
flowchart LR
    Client["📱 B2B Client"] --> GW["🛡️ Edge Gateway<br/>(JWT + Rate Limit)"]
    GW -.->|"Lookup Tier"| Dir["🧭 Tenant Directory<br/>(Cached Metadata)"]

    GW -->|"Tier = Standard"| PoolAPI["⚡ Pooled API Fleet<br/>(ITenantContext)"]
    PoolAPI --> PoolPgB["🔌 PgBouncer<br/>(Tx Mode)"]
    PoolPgB --> PoolDB[("🗄️ Shared Postgres Pool<br/>(FORCE RLS)")]

    GW -->|"Tier = VIP"| VIPAPI["🏰 VIP Cell / Pod N"]
    VIPAPI --> VIPPgB["🔌 Dedicated PgBouncer"]
    VIPPgB --> VIPDB[("🗄️ VIP Postgres Shard")]

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style GW fill:#fff8e1,stroke:#f57f17,color:#e65100
    style Dir fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style PoolDB fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style VIPDB fill:#ede7f6,stroke:#4527a0,color:#311b92
```

- **Block Explanation:**
  - **Edge Gateway (`Envoy / Kong / YARP`):** Validates the JWT, extracts `tenant_id` and `tier`, and checks a Redis-backed distributed Token Bucket rate limiter (`429 Too Many Requests` with `Retry-After` if exceeded) before forwarding traffic.
  - **Tenant Directory & Routing Service:** Stores the authoritative mapping of `tenant_id -> target_cell` (`pool-us-east` vs. `vip-cell-07`) and caches it locally in the gateway with short TTLs and pub/sub invalidation, enabling sub-5-second routing flips.
  - **Pooled API Fleet + PgBouncer (Transaction Mode) + Shared Pool DB:** Handles all `390` SMB tenants on shared stateless compute. Each request opens a database transaction, executes `SET LOCAL app.current_tenant = '<uuid>'`, and runs queries under `FORCE ROW LEVEL SECURITY` using a restricted `tenant_app` role.
  - **VIP Cells / Pods:** Dedicated compute workers, dedicated Redis, dedicated PgBouncer, and a dedicated PostgreSQL shard for each Enterprise tenant (or small regional Enterprise cohort). A failure in one VIP Cell is strictly contained to `1/N` tenants.

### Data Integration Strategy

To move `420` live customer databases into the new Pool and VIP Shards without touching legacy write paths or risking dual-write inconsistencies, we evaluate three integration patterns:

| Pattern | Mechanism | Pros in This Brownfield | Cons / Risks | Verdict |
| :--- | :--- | :--- | :--- | :--- |
| **Debezium CDC (WAL-based)** | Reads PostgreSQL Write-Ahead Log (WAL) from legacy `db_tenant_<id>` instances, streams to Kafka, and upserts into Target Pool/VIP Shard. | **Zero app code changes** on legacy write paths; handles continuous real-time sync after the initial snapshot; proven at scale. | Requires `wal_level = logical` (brief restart if disabled); adds Kafka/Debezium operational footprint. | **Primary Engine** for migrating historical and live data from legacy silos to Pool/VIP shards. |
| **Transactional Outbox** | App writes domain row and `outbox_events` row in the **same local DB transaction**; Debezium tails the outbox to publish domain events. | Solves the Dual-Write Problem atomically without distributed 2PC; clean event contracts for downstream billing and analytics. | Requires modifying legacy app write paths and adding outbox tables to `420` legacy DBs. | **Use for new cross-service events** (usage metering, audit logs, global search), not bulk table migration. |
| **Anti-Corruption Layer (ACL) API** | Translation facade between legacy single-tenant schema (no `tenant_id`) and target multi-tenant schema (`tenant_id` in PK/FK). | Shields target domain models from legacy schema quirks; enables **Strangler Fig** gradual cutover per tenant or endpoint. | Adds a network hop if used synchronously on hot read paths. | **Use inside CDC consumers & Strangler Fig proxy** to inject `tenant_id` and normalize legacy rows. |

---

## 4. Zero-Downtime Migration & Rollout Plan (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Drawing the target state is only half the job. We have 420 live databases, and we cannot migrate everyone at once. Let's use Expand & Contract on the target schema, stream data per tenant cohort with Debezium CDC, validate parity using Shadow Traffic, and cut over tenant-by-tenant via our Routing Directory."*

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    S1["1. Expand Schema<br/>& Enable FORCE RLS"] --> S2["2. Debezium Snapshot<br/>+ WAL Stream"]
    S2 --> S3["3. ACL Transform<br/>& Idempotent Upsert"]
    S3 --> S4["4. Shadow Traffic<br/>& Parity Check"]
    S4 --> S5["5. Canary Cutover<br/>1% to 100% + Contract"]

    style S1 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style S2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style S3 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style S4 fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style S5 fill:#ede7f6,stroke:#4527a0,color:#311b92
```

### 1. Backward Compatibility (Expand & Contract)
- **Expand (Additive Schema & RLS Setup):**
  - On the target Shared Pool Cluster, every table includes `tenant_id UUID NOT NULL` as the **leading column** in all composite primary keys, unique constraints, and secondary indexes so PostgreSQL can use index-only or index-range scans per tenant:
    ```sql
    CREATE INDEX CONCURRENTLY idx_orders_tenant_created
      ON orders (tenant_id, created_at DESC);
    ```
  - Enable and force Row-Level Security so even table owners cannot accidentally bypass isolation, and guard against empty session settings with `NULLIF`:
    ```sql
    ALTER TABLE orders ENABLE ROW LEVEL SECURITY;
    ALTER TABLE orders FORCE ROW LEVEL SECURITY;

    CREATE POLICY tenant_isolation ON orders
      USING (tenant_id = NULLIF(current_setting('app.current_tenant', true), '')::uuid)
      WITH CHECK (tenant_id = NULLIF(current_setting('app.current_tenant', true), '')::uuid);
    ```
  - Connect the application fleet using a restricted role `tenant_app` (`NOSUPERUSER`, `NOBYPASSRLS`, owns no tables).
- **Contract (Post-Cutover Cleanup):**
  - Keep legacy `db_tenant_<id>` instances warm for a `14-day` soak period after cutover. Once metrics are clean, revoke legacy DB credentials, archive final snapshots to cold object storage (S3), and decommission the idle RDS instances and Kubernetes namespaces.

### 2. Concrete 4-Step Data Migration (Per Tenant / Cohort)
1. **Step 1 — Snapshot + WAL Stream (Debezium CDC):** Attach a Debezium PostgreSQL connector to each legacy `db_tenant_<id>` instance. Debezium takes a consistent initial snapshot and continuously streams `INSERT`, `UPDATE`, and `DELETE` WAL events into Kafka.
2. **Step 2 — ACL Transform & Backfill:** A throttled Kafka consumer (running under a scoped migration role) passes each event through the **Anti-Corruption Layer**, injects the source `tenant_id`, normalizes any legacy schema differences, and performs idempotent `UPSERT` (`ON CONFLICT DO UPDATE`) writes into the target Pool Cluster (for SMBs) or VIP Pod (for Enterprise).
3. **Step 3 — Shadow Traffic & Parity Check:**
   - Enable **Shadow Traffic (Dark Launch)** at the Edge Gateway (Envoy traffic mirroring) for read and idempotent endpoints: live requests are cloned asynchronously to the new multi-tenant stack, responses are discarded before reaching the user, and a background verifier diffs payloads, HTTP status codes, and latencies.
   - Run automated row-count comparisons, financial-sum reconciliations, and Merkle/hash checksums between legacy `db_tenant_<id>` and the target shard until CDC lag is `< 100 ms` and diff count equals `0`.
4. **Step 4 — Canary Cutover:**
   - Flip the **Tenant Routing Directory** flag per `tenant_id` (never globally). Start with `1%` internal/test tenants, expand to `5%` low-risk SMBs, then `25%`, and finally `100%` of SMBs. Migrate the `30` Enterprise VIPs one-by-one into their dedicated Pods during agreed off-peak windows.
   - At the exact cutover moment for a tenant, apply a brief (`1–2 second`) write-freeze/drain—or a fenced routing version token—so in-flight legacy writes drain cleanly before the first target-shard write lands.

---

## 5. Rollback, Blast Radius & Observability (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"If a migrated tenant experiences elevated P99 latency or an unexpected error spike during the 5% canary, we need a sub-5-second escape hatch that does not lose any writes performed on the new stack."*

- **Instant Rollback (`< 5 seconds`):**
  - Keep **reverse CDC** running from the Target Pool/VIP Shard back to the legacy `db_tenant_<id>` instance for `48–72 hours` post-cutover for high-value tenants.
  - If an error budget alert fires, flip the `tenant_id` entry in the **Tenant Routing Directory** back to the legacy silo. Because reverse CDC kept the legacy database synchronized, no writes are lost.
  - No destructive DDL or instance termination occurs until the `14-day` soak period completes cleanly.
- **Blast Radius Control (Bulkheads, Rate Limiting & Circuit Breakers):**
  - **VIP Cell / Pod Bulkheads:** Enterprise VIPs run in physically isolated Cells (dedicated workers, Redis, PgBouncer, and PostgreSQL shard). A bad deployment or traffic spike in Cell-1 affects `1/N` tenants—never the SMB Pool or other VIPs.
  - **Pool Bulkheads:** Cap PgBouncer connection pool sizes per tier, isolate async worker queues (`vip-high-prio` vs. `pool-standard`), and enforce per-tenant in-flight request limits (`max_in_flight_requests` per `tenant_id`) so one noisy SMB cannot exhaust `tenant_app` connections.
  - **Tenant-Aware Rate Limiting:** Enforce a Redis-backed distributed **Token Bucket** at the Edge Gateway keyed by `tenant_id` and `tier` (e.g., Standard: `100 req/s` with burst `200`; VIP: `5,000 req/s` dedicated), returning `429 Too Many Requests` with `Retry-After`.
  - **Circuit Breakers:** Configure per-shard and per-cell circuit breakers at the gateway and worker layers so a degraded shard fails fast instead of exhausting gateway threads for healthy tenants.
- **Observability (Golden Signals Partitioned by `tenant_id` & `tier`):**
  - **Latency:** Track `P50 / P95 / P99` API and DB query duration segmented by `tier` (`pool` vs. `vip`) and `shard_id` to catch RLS `Seq Scan` regressions immediately.
  - **Traffic:** Monitor QPS, active concurrent connections, and Debezium CDC replication lag (`ms`) per tenant and per shard.
  - **Errors:** Alert on `5xx` rates, `429` throttling spikes (early noisy-neighbor detection), and **missing/mismatched RLS context errors** (which must page on-call as `SEV-1` immediately).
  - **Saturation:** Watch PgBouncer `cl_waiting` queue depth, PostgreSQL CPU/IOPS, worker queue depth per tier, and connection pool utilization (`%`).

---

## 6. Failure Modes & Graceful Degradation

| Failure Scenario | Impact on Legacy & New Path | Mitigation / Rollback |
| :--- | :--- | :--- |
| **PgBouncer Transaction-Mode State Leak (Cross-Tenant Breach)** | Using session-level `SET app.current_tenant = '...'` instead of transaction-scoped `SET LOCAL` leaves Tenant A's UUID on a pooled connection recycled to Tenant B, risking cross-tenant reads/writes. | Strictly enforce `SET LOCAL` (or `set_config('app.current_tenant', $1, true)`) inside an explicit `BEGIN ... COMMIT` block; configure PgBouncer `server_reset_query` and alert `SEV-1` on any missing-context query. |
| **RLS Query Planner `Seq Scan` Meltdown** | Indexes lacking `tenant_id` as the **leading column**, or generic query plans cached across skewed tenants, force PostgreSQL to evaluate the RLS predicate row-by-row across millions of pooled rows (`1 ms` -> `500+ ms`). | Create composite indexes with `tenant_id` first, use `NULLIF(current_setting(...), '')` guards, set `plan_cache_mode = force_custom_plan` for skewed tables, and watch `P99` per shard. |
| **Privilege Bypass & Background Job Context Loss** | Connecting via a `SUPERUSER`, table owner, or `BYPASSRLS` role silently disables RLS; forgetting to propagate `tenant_id` in async Kafka/SQS jobs causes empty reads or runtime UUID cast failures. | Enforce `FORCE ROW LEVEL SECURITY` with a restricted `tenant_app` role; require `tenant_id` in all message envelopes and fail-closed middleware that rejects jobs lacking a valid `tenant_id`. |

---

## 7. Common Follow-Up Curveballs ("What If?" Q&A)

1. **What if an SMB tenant suddenly goes viral (100x traffic spike) and wants to upgrade to a dedicated VIP Silo today without downtime?**
   - *Answer:* First, protect the shared Pool by letting the Edge Gateway's per-tenant Token Bucket throttle excess bursts (`429`). Next, provision a new VIP Cell/Pod and start a filtered Debezium CDC stream (or logical replication slot scoped to `WHERE tenant_id = '<id>'`) from the Shared Pool Cluster to the new VIP Shard. Once lag is `< 100 ms` and row checksums match, flip the Tenant Routing Directory for that `tenant_id` to the VIP Cell, and asynchronously purge/archive that tenant's rows from the Pool during off-peak hours.
2. **What if a developer runs a raw SQL migration or admin reporting query and accidentally sees zero rows—or leaks data across tenants?**
   - *Answer:* Because `FORCE ROW LEVEL SECURITY` applies even to table owners, a raw query without `app.current_tenant` set evaluates `NULLIF(..., '')::uuid` to `NULL` and safely returns zero rows instead of leaking data. Admin and reporting tools must never use `BYPASSRLS` credentials in application paths; instead, they should either assume a scoped `SET LOCAL` per tenant or query an audited, RBAC-protected analytics replica.
3. **What if product asks for a cross-tenant feature (such as global search, shared B2B channels like Slack Connect, or platform-wide analytics) after tenants are split across Pool and VIP Shards?**
   - *Answer:* Never execute scatter-gather SQL joins across Pool and VIP Shards on the hot request path. Instead, use the **Transactional Outbox** or **Debezium CDC** to stream domain events into a central, read-optimized index (such as Elasticsearch, ClickHouse, or a Cloud Data Warehouse) partitioned by `tenant_id` and explicit ACL permissions.

> [!TIP]
> **Senior Signals vs. Red Flags**
> - **✅ Senior Signal:** Immediately calls out `SET LOCAL` vs. `SET` under PgBouncer Transaction Mode, `FORCE ROW LEVEL SECURITY` with a non-owner `tenant_app` role, `(tenant_id, ...)` leading composite indexes, **Expand & Contract** + **Debezium CDC** per-tenant cutover, and **Tiered Bulkheads** (Edge Rate Limiting + VIP Cells + segregated worker queues).
> - **❌ Red Flag:** Proposing a "big-bang rewrite" or maintenance-window `pg_dump`/`pg_restore` across 420 DBs, relying solely on `WHERE tenant_id = ?` in application code for isolation, or assuming Kubernetes pod auto-scaling alone solves noisy-neighbor database pool exhaustion.
