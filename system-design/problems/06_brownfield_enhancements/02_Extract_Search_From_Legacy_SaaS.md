# 🔧 Brownfield Enhancement Practice Worksheet: Extract Full-Text Search from a Legacy SaaS Monolith

> **Category:** Brownfield Enhancements | **Difficulty:** Medium | **Timebox:** 45 Minutes
> **Primary Patterns:** Strangler Fig, CDC (Debezium), Elasticsearch, Shadow & Canary Traffic

---

## 1. Audit & Bottlenecks (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Before proposing a brand-new search cluster or rewriting the monolith, I want to map out how this multi-tenant SaaS platform handles its OLTP writes and search queries today, pinpoint exactly why PostgreSQL is degrading, and confirm our zero-downtime constraints."*

### Current-State Architecture

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Client["📱 B2B SaaS Tenants<br/>1,200 Writes/s | 1,500 Peak Search QPS"] --> GW["⚖️ Reverse Proxy / ALB<br/>NGINX / Envoy"]
    GW --> Mono["🏛️ Legacy SaaS Monolith<br/>.NET 8 / Rails / Django"]
    Mono -->|"OLTP Writes +<br/>RBAC Joins"| Primary[("🗄️ Primary PostgreSQL<br/>db.r6g.4xlarge (16 vCPU / 128 GB)")]
    Mono -->|"ILIKE + tsvector<br/>Search Queries"| Replicas[("🗄️ 2 Read Replicas<br/>CPU 85–95%")]
    Primary -.->|"WAL Replication<br/>(Lag Spikes)"| Replicas

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style GW fill:#ede7f6,stroke:#4527a0,color:#311b92
    style Mono fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Primary fill:#ffebee,stroke:#c62828,color:#b71c1c
    style Replicas fill:#fff8e1,stroke:#f57f17,color:#e65100
```

#### Block Explanation
- **B2B SaaS Tenants (`Client`):** Enterprise users of a project management, CRM, or ticketing platform. During business hours, they generate roughly 1,200 core OLTP writes per second (ticket edits, comments, status changes) alongside 450 average search QPS that peaks at 1,500 QPS for autocomplete, typeahead, and faceted filtering.
- **Reverse Proxy / ALB (`GW`):** Routes all incoming `/api/v1/*` HTTP traffic—both transactional CRUD mutations and heavy search queries—directly to the monolith without domain-level traffic splitting.
- **Legacy SaaS Monolith (`Mono`):** A modular or layered monolith (e.g., .NET 8 ASP.NET Core, Ruby on Rails, or Django) where search endpoints are tightly coupled to relational models, tenant isolation (`WHERE tenant_id = ?`), and multi-table RBAC permission joins.
- **Primary PostgreSQL (`Primary`):** A single-writer Amazon RDS PostgreSQL instance (`db.r6g.4xlarge`, 16 vCPU, 128 GB RAM) storing roughly 250 million rows (~1.8 TB) across `tickets`, `comments`, `documents`, and `attachments`. It maintains `tsvector` columns and `GIN` indexes alongside core transactional tables.
- **Read Replicas (`Replicas`):** Two asynchronous read replicas intended to absorb read and search traffic. Because complex search queries join permissions and sort by `updated_at`, replica CPU regularly hits 85–95% and replication lag forces fallback reads onto the primary.

### Bottleneck Diagnosis & Constraints

| Dimension | Current Observation / Constraint | Impact |
| :--- | :--- | :--- |
| **OLTP Contention & CPU Saturation** | Multi-table `ILIKE '%term%'` and `tsvector` queries with RBAC `JOIN`s and `ORDER BY updated_at` saturate read-replica CPU (`85–95%`) and spill to the primary during replica lag. | Core CRUD save latency (`p99`) spikes from `40 ms` to `1.8 s`, degrading everyday ticket and workflow saves for all tenants. |
| **GIN Index Write Amplification** | Every row update touching a large `tsvector` column triggers expensive `GIN` pending-list flushes and bloats Write-Ahead Log (WAL) generation. | Causes heavy disk I/O spikes and autovacuum wraparound pressure on the primary OLTP database. |
| **Relevance & Feature Ceiling** | PostgreSQL lacks native typo tolerance (fuzzy matching), BM25 field boosting, synonym expansion, and strong multi-language stemming. | Produces an `~18%` zero-result search rate, frustrating enterprise users and driving customer churn. |
| **Migration Constraints** | Zero-downtime required; write paths are scattered across dozens of monolith controllers and stored procedures; strict multi-tenant data isolation must hold at all times. | Rules out a big-bang rewrite or risky application-level dual-writes; demands an incremental, non-invasive extraction. |

---

## 2. Keep vs. Augment vs. Extract (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Full-text search is clearly hurting our primary database, but moving every query out of PostgreSQL would introduce unnecessary network hops and eventual consistency bugs. Let's classify each capability explicitly by its return on investment."*

| Component / Capability | Decision | Pattern / Action | Why (ROI & Engineering Reasoning) |
| :--- | :--- | :--- | :--- |
| **Full-Text Search, Autocomplete & Faceted Filtering** | **EXTRACT** | **Strangler Fig** + dedicated **Search Service** + **Elasticsearch / OpenSearch** | Highest CPU and I/O offender on PostgreSQL. Extracting it unlocks BM25 relevance, fuzzy matching, edge n-grams, and horizontal read scaling without touching OLTP tables. |
| **Exact-Match ID Lookups & Transactional Queries** | **KEEP** | Leave in **PostgreSQL** via existing B-tree indexes | Queries like `GET /tickets/{id}` or `WHERE tenant_id = ? AND status = 'OPEN'` run in `< 5 ms` on PostgreSQL and require strong read-your-writes consistency. Moving them adds latency and consistency risk for zero ROI. |
| **Tenant RBAC / Permission Filtering** | **AUGMENT** | Keep authoritative ACLs in Monolith/Auth; denormalize coarse `allowed_role_ids` / `project_id` filters into search docs | Replicating rapidly changing fine-grained ACL graphs into Elasticsearch creates heavy re-index storms. Coarse-grained filter tokens in the search index paired with lightweight post-filtering or JWT scope checks keep permissions accurate and fast. |
| **Postgres `tsvector`, `ILIKE` Code & `GIN` Indexes** | **KEEP (Temporarily) -> CONTRACT** | Keep warm during Shadow, Canary, and 72-hour Soak; drop via `DROP INDEX CONCURRENTLY` after cutover | Serves as an instant, zero-data-loss fallback while proving the new search path. Dropping the `GIN` indexes afterward reclaims `~30%` disk and WAL overhead. |

> [!NOTE]
> **Industry Counter-Check (When NOT to Extract):** As documented in Instacart's well-known search consolidation, if your dataset is small (`< 50M` rows), search QPS is modest, and relevance needs are basic, staying on PostgreSQL `GIN`/`tsvector` (or `pg_search`) avoids CDC pipeline operational cost and sync lag. Extraction is justified here specifically because **1,500 peak QPS faceted/fuzzy search across 250M rows** is actively starving OLTP writes and hitting a product relevance ceiling.

---

## 3. Target Design & Data Integration (~10 minutes)

> 💭 **Thinking Out Loud:**
> *"Now let's design the minimal invasive delta. We'll place an API Gateway Strangler Fig seam at the edge for `/api/v1/search*`, feed Elasticsearch asynchronously from PostgreSQL's WAL via Debezium and Kafka so the monolith write paths don't have to change, and partition Elasticsearch by `tenant_id`."*

### Target-State Architecture

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 14}}}%%
flowchart LR
    Client["📱 B2B SaaS Tenants"] --> GW["🛡️ API Gateway / Envoy<br/>Strangler Fig Seam"]
    GW -->|"/api/v1/* (CRUD)"| Mono["🏛️ Legacy Monolith"]
    GW -->|"/api/v1/search*"| SearchSvc["🔍 Search Service<br/>Stateless (.NET / Go)"]
    Mono -->|"OLTP Writes"| Primary[("🗄️ Primary PostgreSQL<br/>+ Read Replicas")]
    Primary -.->|"pgoutput WAL"| Debezium["🔌 Debezium CDC<br/>Kafka Connect"]
    Debezium --> Kafka["📨 Apache Kafka"]
    Kafka --> Indexer["⚙️ Search Indexer<br/>Idempotent Consumer"]
    Indexer -->|"Bulk API"| ES[("⚡ Elasticsearch<br/>3 Master + 6 Data Nodes")]
    SearchSvc -->|"routing=tenant_id"| ES

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style GW fill:#ede7f6,stroke:#4527a0,color:#311b92
    style Mono fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style SearchSvc fill:#e0f7fa,stroke:#00838f,color:#006064
    style Primary fill:#fffde7,stroke:#f9a825,color:#f57f17
    style Debezium fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style Kafka fill:#eceff1,stroke:#455a64,color:#263238
    style Indexer fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style ES fill:#e0f2f1,stroke:#00695c,color:#004d40
```

#### Block Explanation
- **API Gateway / Envoy (`GW`):** Acts as the Strangler Fig routing layer. It intercepts `/api/v1/search*` requests and routes them to the new Search Service (or mirrors them during shadow testing), while all transactional `/api/v1/*` routes continue hitting the Legacy Monolith untouched.
- **Search Service (`SearchSvc`):** A stateless service dedicated to query parsing, tenant-scoped RBAC filter injection, BM25 query construction, and facet aggregation. It never touches PostgreSQL directly.
- **Debezium CDC (`Debezium`):** Connects to PostgreSQL's native `pgoutput` logical replication slot to stream row-level `INSERT`, `UPDATE`, and `DELETE` events from `tickets`, `comments`, `documents`, and `attachments` into Kafka with zero changes to monolith application code.
- **Apache Kafka (`Kafka`):** Buffers CDC events durably (with 7+ days of retention) so indexing spikes or Elasticsearch maintenance windows never apply backpressure to PostgreSQL.
- **Search Indexer (`Indexer`):** An idempotent consumer group that reads CDC events, enriches or denormalizes related fields (such as combining ticket metadata with recent comment text and coarse RBAC role IDs), and batches updates to Elasticsearch using the Bulk API.
- **Elasticsearch Cluster (`ES`):** A dedicated cluster (3 dedicated master nodes and 6 data nodes) partitioned using `routing=tenant_id`. Routing by tenant keeps queries for a single customer on a single shard rather than fanning out across every shard, preventing noisy-neighbor scans.

### Data Integration Strategy

| Dimension | Direct Debezium CDC (WAL Tailing) | Transactional Outbox (+ Debezium Relay) | Anti-Corruption Layer (ACL) / Dual-Write API |
| :--- | :--- | :--- | :--- |
| **Monolith Code Changes** | **Zero** (reads PostgreSQL WAL directly). | **Medium** (app must insert into `outbox` table inside every SQL transaction). | **High** (monolith must call Search API or Kafka on every mutation). |
| **Dual-Write Consistency** | **Solved** (WAL is the single source of truth). | **Solved** (ACID local transaction guarantees atomicity). | **Broken** (network partition between DB commit and ES/Kafka causes silent drift). |
| **Denormalization / Coupling** | **Coupled to raw tables**; requires the Indexer or stream processor to join `tickets` + `comments` + `tags`. | **Clean domain contract**; monolith writes pre-flattened JSON into `outbox`. | **Clean contract**, but adds latency and thread-pool coupling on the write path. |
| **Postgres Operational Risk** | **High:** A stalled Debezium consumer holds the replication slot open, causing unbounded WAL disk growth. | **Medium:** `outbox` table bloat if partition cleanup lags. | **Low** on Postgres, **High** on application thread pools. |

- **Chosen Pattern — Direct Debezium CDC (`pgoutput`) + Idempotent Search Indexer:** Because legacy monolith write paths are scattered across dozens of controllers and stored procedures, modifying every mutation path for an Outbox table would delay extraction by months. Debezium CDC lets us extract search with **zero monolith write-path changes**.
- **Preventing Out-of-Order Overwrites:** The Search Indexer enforces monotonic versioning using Elasticsearch `version_type: external` keyed on the PostgreSQL Log Sequence Number (`LSN`) or `updated_at` epoch microseconds, ensuring an older event or backfill record can never overwrite a newer mutation.
- **Future Evolution:** Once search is stable, newly built monolith domains can adopt the **Transactional Outbox** pattern to emit cleaner, pre-joined domain contracts.

---

## 4. Zero-Downtime Migration & Rollout Plan (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"To migrate 250 million rows and 1,500 peak QPS without dropping requests or corrupting search results, we must start capturing live changes before we backfill historical data, verify relevance silently with shadow traffic, and keep our legacy GIN indexes warm until a full soak completes."*

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    S1["1. Expand &<br/>Start CDC"] --> S2["2. Chunked<br/>Backfill"]
    S2 --> S3["3. Idempotent Merge<br/>& Reconciliation"]
    S3 --> S4["4. Shadow Traffic<br/>(Dark Read)"]
    S4 --> S5["5. Canary Rollout<br/>1% -> 100%"]
    S5 --> S6["6. 72h Soak &<br/>Contract GIN"]

    style S1 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style S2 fill:#ede7f6,stroke:#4527a0,color:#311b92
    style S3 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style S4 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style S5 fill:#e0f7fa,stroke:#00838f,color:#006064
    style S6 fill:#fce4ec,stroke:#c2185b,color:#880e4f
```

1. **Traffic Migration (Shadow + Canary):**
   - **Shadow Traffic (Dark Read):** Deploy the Search Service in production (Dark Launch) and configure Envoy/API Gateway to asynchronously mirror 100% of live `/api/v1/search` requests to it. Discard the Search Service's response before returning the legacy PostgreSQL response to users. Log latency, error rates, and top-10 result overlap (NDCG and Jaccard similarity) between the two engines.
   - **Canary Rollout:** Once shadow parity reaches `>= 95%` (or intentionally improves zero-result queries) and Search Service `p99 < 80 ms`, use feature flags and tenant-cohort routing to shift live read traffic progressively: `1% (internal tenants) -> 5% -> 25% -> 50% -> 100%`.

2. **4-Step Data Migration (Zero-Drift Backfill):**
   - **Step 1 — Start CDC Stream First:** Create the `pgoutput` logical replication slot and start Debezium streaming live `INSERT`/`UPDATE`/`DELETE` events into Kafka *before* any backfill begins. Configure Kafka retention to at least 7 days so live mutations buffer safely.
   - **Step 2 — Snapshot / Chunked Backfill:** Run a throttled, keyset-paginated backfill worker (`WHERE id > last_id ORDER BY id LIMIT 1000`) against a PostgreSQL **read replica** (never the primary) during off-peak hours to bulk-index the ~250M historical rows into `search_docs_v1`.
   - **Step 3 — Idempotent Merge & Catch-Up:** Replay and drain the buffered Kafka CDC stream over the backfilled index. Because the Search Indexer sets `version_type: external` using PostgreSQL `LSN` (or `updated_at` epoch microseconds), stale historical rows from Step 2 can never overwrite newer CDC updates.
   - **Step 4 — Automated Reconciliation:** Run a continuous verification job comparing document counts per `tenant_id` and random sample document hashes between PostgreSQL and Elasticsearch, automatically publishing targeted re-index events for any missing or drifted IDs.

3. **Backward Compatibility (Expand & Contract):**
   - **Expand:** Provision `search_docs_v1` with explicit immutable mappings, custom language analyzers, and `tenant_id` routing behind atomic aliases (`search_read`, `search_write`). Add the non-blocking `pgoutput` replication slot and monitor `pg_replication_slots`.
   - **Migrate:** Execute Shadow Traffic, 4-Step Data Migration, and Canary Rollout while keeping PostgreSQL `tsvector` triggers and `GIN` indexes intact.
   - **Contract:** Maintain the legacy PostgreSQL search path warm during a **72-hour soak period** after reaching 100% traffic. Only after zero regressions are confirmed, remove legacy search endpoints from the monolith and drop the `GIN` indexes using `DROP INDEX CONCURRENTLY` to avoid `ACCESS EXCLUSIVE` table locks and reclaim ~30% disk and WAL overhead.

---

## 5. Rollback, Blast Radius & Observability (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"If latency spikes or relevance regresses at 25% canary, we need a sub-5-second recovery path that requires zero data restoration—and we must ensure a noisy enterprise tenant can never crash the search cluster or our primary database."*

- **Instant Rollback:**
  - **Traffic Rollback (`< 5 seconds`):** Flip the API Gateway / feature flag to route 100% of `/api/v1/search*` back to the legacy monolith endpoint. Because PostgreSQL remains the system of record and `GIN` indexes stay warm throughout the 72-hour soak, rollback requires zero data restoration.
  - **Index Schema Rollback:** Use Elasticsearch's atomic `_aliases` swap (`search_read` from `search_docs_v2` back to `search_docs_v1`) if a mapping or analyzer change degrades relevance.
- **Blast Radius Control (Circuit Breakers & Bulkheads):**
  - **Thread-Pool & Tenant Bulkheads:** Isolate **Search Read** connection/thread pools from **Bulk Indexing** pools in both the Search Service and Elasticsearch (`search` vs. `write` thread pools). Enforce per-tenant rate limits and query cost guards: reject leading wildcards (`*term`), cap `from + size <= 1000` (enforcing `search_after` cursor pagination for deep pages), and set a strict `timeout: 500ms` on Elasticsearch queries.
  - **Circuit Breakers & Graceful Degradation:** Wrap Search Service -> Elasticsearch calls in a Circuit Breaker (e.g., Polly or Resilience4j) that trips if error rates exceed 50% or `p99 > 500 ms` over a 10-second window. During migration, fall back to a rate-limited legacy PostgreSQL prefix query or cached recent results—never allow search failures to cascade into core monolith OLTP writes.
- **Observability (Golden Signals Comparison):**
  - **Latency:** Search API `p50`/`p95`/`p99` (target `p99 < 100 ms` vs. legacy `1.8 s`), plus **CDC End-to-End Replication Lag** from PostgreSQL commit to Elasticsearch visibility (target `< 2 s`).
  - **Traffic:** Search QPS per `tenant_id`, Shadow vs. Canary traffic split percentage, and Kafka CDC events/sec.
  - **Errors:** HTTP 5xx rate, Elasticsearch `EsRejectedExecutionException` (429 queue rejections), circuit breaker open events, and **Zero-Result Search Rate** (tracking drop from legacy `~18%`).
  - **Saturation:** Elasticsearch JVM Heap usage (alert `> 75%` sustained), GC pause duration, **PostgreSQL WAL / Replication Slot Lag in bytes** (critical alert before disk exhaustion), and Kafka consumer group lag.

---

## 6. Failure Modes & Graceful Degradation

| Failure Scenario | Impact on Legacy & New Path | Mitigation / Rollback |
| :--- | :--- | :--- |
| **PostgreSQL Replication Slot Disk Exhaustion** | If Debezium or Kafka Connect stalls for hours, PostgreSQL retains every WAL segment for the inactive slot, filling the primary disk and crashing the entire monolith OLTP database. | Configure `max_slot_wal_keep_size` in PostgreSQL to bound WAL retention, alert aggressively on slot lag bytes, and accept dropping/re-snapshotting the slot rather than taking down OLTP. |
| **Backfill vs. CDC Race Condition (Stale Overwrite)** | A slow backfill worker indexes a historical row from `t=0`, overwriting a newer `UPDATE` or `DELETE` that Debezium CDC already applied at `t=1`. | Enforce Elasticsearch `version_type: external` keyed on PostgreSQL `LSN` (`xmin` or monotonic `updated_at` epoch micros) so older versions are rejected automatically. |
| **Noisy-Neighbor Tenant & Deep Pagination OOM** | A single large enterprise tenant runs `from=50000&size=100` or heavy wildcard/aggregation queries, exhausting Elasticsearch coordinator heap and triggering cluster-wide circuit breakers. | Partition shards with `routing=tenant_id`, enforce `search_after` cursor pagination (`from + size <= 1000`), reject leading wildcards, apply `500 ms` query timeouts, and enforce per-tenant rate limits. |
| **RBAC Permission Drift** | A user's role or project access is revoked in PostgreSQL, but the search index has not yet reflected the change, briefly exposing a restricted ticket title in search results. | Keep fine-grained authorization checks in the Monolith/Auth layer, or pass active `allowed_role_ids` from the user's verified session/JWT as mandatory `filter` clauses in every Elasticsearch query, supplemented by lightweight ID post-filtering for ultra-sensitive objects. |

---

## 7. Common Follow-Up Curveballs ("What If?" Q&A)

1. **What if a user creates a ticket and immediately searches for it 200 ms later—why isn't it showing up, and how do you fix Read-Your-Own-Writes?**
   - *Answer:* Because Debezium CDC propagation plus Elasticsearch's default `refresh_interval` (`1 s`) introduces eventual consistency. For interactive UX flows, we mitigate this without hurting cluster throughput by: (a) applying optimistic UI updates or querying PostgreSQL directly for newly created IDs stored briefly in session state, (b) routing a "My Recent Items" widget to PostgreSQL, or (c) selectively using `?refresh=wait_for` only on high-priority user-initiated mutations (never globally, which causes expensive Lucene segment-merge storms).

2. **What if a product manager asks to add a searchable field from a joined `users` table (such as `author_name`) without modifying the monolith? How does Debezium handle cross-table joins?**
   - *Answer:* Raw Debezium CDC emits single-table row events, so it does not perform SQL joins automatically. We can handle this cleanly in three ways: (a) use a stateful stream join (Kafka Streams or Apache Flink) keyed by `author_id`, (b) perform an enrichment lookup in the Search Indexer against a Redis cache or PostgreSQL read replica (and re-index affected tickets when a user's display name changes), or (c) transition that specific domain to the **Transactional Outbox** pattern where the monolith emits a pre-joined payload.

3. **What if during the 25% Canary rollout, latency looks great, but customer support reports "wrong results" for non-English tenants?**
   - *Answer:* Immediately flip the feature flag to roll affected non-English tenant cohorts back to the warm PostgreSQL fallback (`< 5 seconds`). Next, inspect the shadow-traffic relevance logs (NDCG and zero-result rate segmented by locale) to identify missing language stemmers or tokenizers. Because Elasticsearch index mappings are immutable, create a new versioned index (`search_docs_v2`) with locale-specific analyzers, backfill/dual-write into it, validate parity, and perform an atomic `_aliases` swap on `search_read`.

> [!TIP]
> **Senior Signals vs. Red Flags**
> - **✅ Senior Signal:** Questioning whether extraction is justified by ROI first; protecting the PostgreSQL primary from replication slot WAL bloat (`max_slot_wal_keep_size`) and replica overload; using `external` monotonic versioning (`LSN`) to prevent backfill/CDC races; and designing for multi-tenant isolation (`routing=tenant_id`, `search_after`, bulkheads) with instant Strangler Fig rollback.
> - **❌ Red Flag:** Proposing a "big-bang microservices rewrite" or sharing the legacy database directly; using application-level dual-writes (`db.Save(); es.Index();`) without handling partial failures; dropping PostgreSQL `GIN` indexes before a soak period; or ignoring Elasticsearch mapping immutability and deep pagination (`from/size`) OOM risks.
