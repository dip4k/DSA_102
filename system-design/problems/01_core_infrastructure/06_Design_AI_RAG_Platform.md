# 🏗️ System Design Practice Worksheet: Design an AI / LLM RAG & Semantic Search Platform

> **Category:** Core Infrastructure | **Difficulty:** Hard | **Timebox:** 45 Minutes
> **Primary Patterns:** Hybrid Search (BM25 + HNSW), Reciprocal Rank Fusion (RRF), Semantic Caching, SSE Streaming

> [!NOTE]
> **One-Minute Intuition**
> Think of an enterprise RAG platform like an **open-book research assistant** working inside a locked company library. When you ask a question, the assistant checks two tools in parallel: a **textbook back-of-book index** (`BM25`) that snaps straight to exact terms like `ERR-4092` or SKU numbers, and a **subject-matter tutor** (dense `HNSW` vectors) who understands conceptual synonyms even when the phrasing differs. Before handing you a single page—or reusing a sticky-note answer from an earlier visitor—the assistant performs a **security badge check** (`tenant_id` and `acl_groups`) so nobody ever reads a page they are not cleared to see.

---

## 1. Requirements (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Enterprise RAG is no longer just 'embed a PDF and call an LLM.' In production, pure vector search fails on exact error codes and product SKUs, naive post-retrieval ACL filtering leaks unauthorized documents, and LLM generation takes 2–8 seconds unless we stream tokens and cache semantically identical queries. Let's scope our ingestion, retrieval, security, and streaming contracts clearly."*

Before drawing any boxes, we need to lock down what the platform must do, what latency and security guarantees matter most, and how much memory the search index will demand. The table below turns vague production goals into concrete design drivers.

### Functional Requirements
1. **Document Ingestion & Incremental Sync:** Tenants can upload documents (PDF, Markdown, Docs) or connect live sources; the system chunks, embeds, and indexes them into both dense vector and lexical search stores.
2. **ACL-Aware Hybrid Retrieval:** Given a user query and their security groups, the system retrieves relevant chunks using both semantic vector similarity (HNSW) and exact keyword matching (BM25), fused via Reciprocal Rank Fusion (RRF).
3. **Grounded Streaming Generation:** The orchestrator assembles a prompt with retrieved citations and streams the LLM's response token-by-token over Server-Sent Events (SSE), emitting source citations first.
4. **Semantic Caching & Guardrails:** Semantically equivalent queries hit a fast vector cache to bypass LLM inference, while PII/prompt-injection guardrails protect inputs and outputs.
- **Out of Scope:** Pre-training or fine-tuning base foundation models, building custom GPU CUDA kernels, and front-end rich-text document editors.

### Non-Functional Requirements
| Requirement | Target / Expectation | Why It Matters for Design |
| :--- | :--- | :--- |
| **Scale** | `100M` indexed chunks across `10K` enterprise tenants; `5,000` query QPS; `1,000` docs/sec ingestion peak | `100M` vectors exceeds `pgvector` in-RAM comfort (`< 10M`), driving a dedicated Vector DB (Qdrant/Milvus/OpenSearch) + async Kafka ingestion. |
| **Consistency vs. Availability** | **Strict ACL Consistency** (revoked permissions take effect immediately); **Eventual Consistency** (`< 60s`) for new doc indexing | Never leak a restricted chunk due to stale cache or post-filtering; new docs appearing within 1 minute is acceptable. |
| **Latency** | Retrieval `p99 < 80 ms`; **Time-to-First-Token (TTFT) `< 500 ms`**; Semantic Cache hit `< 50 ms` | Users perceive streaming apps as fast if TTFT is under `500 ms`, even when full generation takes `4s`. |
| **Cost & Efficiency** | Minimize redundant LLM GPU tokens via Semantic Cache + Reranker top-N pruning | LLM inference is 10x–100x more expensive than retrieval; pruning 50 chunks down to 5 saves massive context tokens. |

### Back-of-the-Envelope Estimation (Only What Drives Design)
- **Vector Index RAM Sizing:** With `100M` chunks at `1,536` dimensions each, storing uncompressed `float32` vectors (`~6 KB` per vector) takes **`~600 GB` raw**, and adding `1.5x` HNSW graph overhead (`M=16`) pushes total RAM to **`~900 GB`**. Applying **`int8` scalar quantization** (`~1.5 KB` per vector) shrinks raw vectors 4x to **`~150 GB`**, so with `1.5x` HNSW overhead plus payload metadata it fits comfortably in **`~225–300 GB` of RAM** across a sharded cluster of `4–8` nodes with `64 GB` RAM each.
- **LLM Token Bandwidth:** `5,000` QPS * `2,000` prompt tokens + `300` output tokens = `11.5M` tokens/sec if uncached. A **Semantic Cache** hitting `25–35%` on repeated enterprise FAQs directly cuts GPU spend by a third.

---

## 2. Core Entities (~4 minutes)

> 💭 **Thinking Out Loud:**
> *"The key modeling insight in enterprise RAG is storing Access Control Lists (`acl_groups`) directly on every chunk payload so both the vector engine and BM25 engine enforce permissions *inside* the index scan (pre-filtering), not after top-K selection."*

A clean data model prevents security leaks later. By attaching tenant ownership and group permissions directly to every searchable chunk and every cached answer, we avoid expensive runtime joins and guarantee consistent authorization across storage engines.

| Entity | Key Fields | Storage & Notes |
| :--- | :--- | :--- |
| **`Document`** | `doc_id`, `tenant_id`, `source_uri`, `content_hash`, `acl_groups[]`, `status`, `version` | PostgreSQL + S3 (raw file). `content_hash` skips re-embedding unchanged docs. |
| **`Chunk`** | `chunk_id`, `doc_id`, `tenant_id`, `text`, `embedding_vec`, `acl_groups[]`, `metadata` | Vector DB (HNSW) + Search Engine (BM25 Inverted Index). |
| **`SemanticCacheEntry`** | `cache_id`, `tenant_id`, `acl_hash`, `query_vec`, `response_text`, `citations[]`, `ttl` | Redis Vector (`HNSW`) partitioned by `tenant_id` + `acl_hash` to prevent cross-user cache leaks! |
| **`QueryTrace`** | `trace_id`, `tenant_id`, `retrieved_chunk_ids`, `ttft_ms`, `tokens_used`, `feedback_score` | ClickHouse / Telemetry Store for RAG evaluation (faithfulness, recall) and billing. |

### Concrete Schema & Indexes
```sql
CREATE TABLE documents (
    doc_id        UUID PRIMARY KEY,
    tenant_id     UUID NOT NULL,
    title         VARCHAR(255) NOT NULL,
    source_uri    TEXT NOT NULL,
    content_hash  CHAR(64) NOT NULL,
    acl_groups    TEXT[] NOT NULL,
    status        VARCHAR(20) NOT NULL, -- PENDING, INDEXED, FAILED
    updated_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_docs_tenant_hash ON documents (tenant_id, content_hash);
```
- **Vector Index Payload (Qdrant / OpenSearch / Azure AI Search):** `{ "chunk_id": "uuid", "tenant_id": "t_42", "acl_groups": ["eng", "all-staff"], "vector": [0.012, ...] }` with an indexed keyword filter on `tenant_id` and `acl_groups`.

---

## 3. API / System Interface (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Because LLM responses take several seconds, `POST /v1/rag/query` returns an SSE stream (`text/event-stream`) rather than blocking for a single JSON blob. We emit citations in the very first event so the UI can render source cards immediately."*

Splitting the contract into a streaming query endpoint and an asynchronous ingestion endpoint keeps perceived latency low for readers while protecting backend workers during large document uploads.

### Endpoint 1: Query & Stream Grounded Answer (SSE)
```http
POST /v1/rag/query
Authorization: Bearer <jwt>
Accept: text/event-stream

{
  "query": "How do I fix ERR-4092 on the payment gateway?",
  "top_k": 5,
  "stream": true
}

-> 200 OK (Content-Type: text/event-stream)
event: citations
data: [{"doc_id":"d_12","title":"Gateway Runbook","snippet":"ERR-4092 indicates..."}]

event: token
data: {"delta": "To resolve "}

event: token
data: {"delta": "ERR-4092, verify..."}

event: done
data: {"trace_id": "tr_9981", "cached": false}
```

### Endpoint 2: Ingest Document
```http
POST /v1/rag/documents
Authorization: Bearer <jwt>
Idempotency-Key: 44112233-aaaa-bbbb-cccc-1234567890ab

{
  "title": "Q4 Architecture Runbook",
  "source_uri": "s3://tenant-docs/runbook.pdf",
  "acl_groups": ["eng-backend"]
}

-> 202 Accepted
{
  "doc_id": "d_99",
  "status": "PENDING"
}
```

---

## 4. High-Level Design & Data Flow (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Let's build this in three stages: V1 is a basic naive vector-only RAG pipeline, V2 adds async Kafka ingestion plus Hybrid Search (BM25 + HNSW with RRF) and pre-filtered ACLs, and V3 adds a tenant-scoped Semantic Cache, Cross-Encoder Reranking, and vLLM streaming."*

We evolve the architecture across three deliberate stages so each new component clearly maps to a concrete bottleneck discovered in the previous version.

### Version 1: Simple (Baseline Naive RAG)

Starting with the simplest working baseline gives us a fast mental anchor before introducing queues, dual indexes, or caching layers. A single API receives the question, embeds it, fetches nearby vector chunks, and waits for the full LLM response.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Client["📱 Client"] --> API["⚙️ RAG API"]
    API -->|"Embed + Top-K"| VecDB[("🧬 Vector DB<br/>(Dense Only)")]
    API -->|"Blocking Prompt"| LLM["🤖 External LLM"]

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style API fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style VecDB fill:#e0f7fa,stroke:#00838f,color:#006064
    style LLM fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
```

#### Block Explanation
- **RAG API (`API`):** Embeds the user's question, queries the Vector DB for top-5 chunks, and blocks waiting for the full LLM completion.
- **Where V1 Breaks:** Pure dense vectors miss exact error codes (`ERR-4092`), blocking HTTP requests time out after `3–8s` (`TTFT` feels terrible), and synchronous document uploads crash under batch ingestion.

### Version 2: Better (Async Ingestion + Hybrid BM25/HNSW + RRF)

Pure dense search in Version 1 misses exact error codes and product identifiers, while synchronous uploads overwhelm the API during traffic spikes. Moving ingestion onto Kafka and pairing HNSW vectors with a BM25 inverted index solves both recall gaps and write backpressure.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Ingest["📄 Upload API"] --> Kafka["📨 Kafka"]
    Kafka --> Workers["⚙️ Chunk & Embed<br/>Workers"]
    Workers --> VecDB[("🧬 Vector DB<br/>(HNSW + ACL)")]
    Workers --> BM25[("🔍 BM25 Engine<br/>(Inverted Index)")]
    Client["📱 Client"] -->|"SSE"| Orch["🧭 RAG Orchestrator"]
    Orch -->|"RRF Fusion"| VecDB
    Orch -->|"RRF Fusion"| BM25
    Orch --> LLM["🤖 LLM Gateway"]

    style Ingest fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Kafka fill:#eceff1,stroke:#455a64,color:#263238
    style Workers fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style VecDB fill:#e0f7fa,stroke:#00838f,color:#006064
    style BM25 fill:#fffde7,stroke:#f9a825,color:#f57f17
    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style Orch fill:#ede7f6,stroke:#4527a0,color:#311b92
    style LLM fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
```

#### Block Explanation
- **Async Ingestion (`Kafka` -> `Workers`):** Parses PDFs/Markdown using semantic/hierarchical chunking, computes embeddings in batches, and indexes chunks into both `VecDB` and `BM25` with `acl_groups`.
- **Hybrid Orchestrator (`Orch`):** Runs dense HNSW and sparse BM25 in parallel (with pre-filtered ACLs), merges the two ranked lists using **Reciprocal Rank Fusion (`1 / (60 + rank)`)**, and streams tokens via SSE.

### Version 3: Enhanced (Semantic Cache + Reranker + vLLM + Guardrails)

Even with fast hybrid retrieval in Version 2, repeated enterprise questions still burn expensive GPU inference tokens and passing 50 raw candidates straight into an LLM bloats prompt cost. Adding a tenant-and-ACL-scoped Semantic Cache, a Cross-Encoder Reranker, and a PagedAttention vLLM cluster cuts spend while lifting answer faithfulness.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 14}}}%%
flowchart LR
    Client["📱 Client (SSE)"] --> GW["🛡️ Gateway +<br/>PII Guardrails"]
    GW --> SCache[("⚡ Redis Semantic Cache<br/>(Tenant + ACL Scoped)")]
    SCache -->|"Miss"| Orch["🧭 RAG Orchestrator"]
    Orch --> Hybrid["🔍 Hybrid Search<br/>(BM25 + HNSW + RRF)"]
    Hybrid -->|"Top 50"| Rerank["🎯 Cross-Encoder<br/>Reranker (Top 5)"]
    Rerank --> vLLM["🤖 vLLM Cluster<br/>(PagedAttention)"]
    vLLM -->|"Token Stream"| Client

    style Client fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style GW fill:#ede7f6,stroke:#4527a0,color:#311b92
    style SCache fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style Orch fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style Hybrid fill:#e0f7fa,stroke:#00838f,color:#006064
    style Rerank fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style vLLM fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
```

#### Block Explanation
- **Redis Semantic Cache (`SCache`):** Checks if a semantically identical query (`cosine >= 0.95`) was already answered for the exact same `(tenant_id, acl_hash)`, returning in `< 50 ms` without touching GPUs.
- **Cross-Encoder Reranker (`Rerank`):** Scores the Top-50 RRF candidates jointly with the query to select the sharpest Top-5 chunks, boosting answer faithfulness while shrinking LLM context cost.
- **vLLM Cluster (`vLLM`):** Uses continuous batching and PagedAttention to maximize GPU throughput under concurrent SSE streams.

### HLD Evolution Comparison Table
| HLD Version | What Changed | Bottleneck Solved | Trade-Off Added |
| :--- | :--- | :--- | :--- |
| **Version 1: Simple** | Sync embed + Dense Vector DB + Blocking LLM | Baseline semantic Q&A | Fails on exact keywords; slow TTFT; sync upload crashes |
| **Version 2: Better** | Kafka ingestion + Hybrid BM25/HNSW + RRF + SSE | Exact-match recall + sub-second TTFT | Dual-index sync complexity; higher retrieval CPU |
| **Version 3: Enhanced** | ACL-scoped Semantic Cache + Reranker + vLLM | Cuts GPU cost `30%+`; higher precision | Risk of false cache hits if similarity threshold is too low |

### Step-by-Step Data Flow
1. User sends `POST /v1/rag/query`; Gateway runs PII/prompt-injection checks and embeds the query (`~15 ms`).
2. Orchestrator checks **Redis Semantic Cache** filtered by `tenant_id` and `acl_hash` (strictly isolated). On hit (`cosine >= 0.95`), it streams the cached response immediately.
3. On miss, Orchestrator fans out in parallel to **HNSW Vector DB** and **BM25 Search** with `acl_groups` pre-filtering, fusing Top-50 results via **RRF**.
4. The **Cross-Encoder Reranker** narrows Top-50 to Top-5 (`~35 ms`), emits the `citations` SSE event to the client, and streams tokens from **vLLM** (`TTFT < 500 ms`).

---

## 5. Deep Dives (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Interviewers will push on three things here: why hybrid search beats pure vector search, how we prevent ACL leaks in both retrieval and caching, and how we keep HNSW fast at 100M vectors."*

In a live architecture discussion, interviewers quickly move past the box diagram to probe the exact failure modes that break enterprise RAG in production. The three deep dives below address retrieval ranking, zero-leak authorization, and vector RAM sizing.

### Deep Dive 1: Hybrid Retrieval & Reciprocal Rank Fusion (RRF)

Combining BM25 lexical scores with dense cosine similarities directly fails because their numerical scales are incompatible and shift wildly across queries. Reciprocal Rank Fusion sidesteps score calibration by blending positions instead of raw numbers.

| Retrieval Mode | Exact Codes (`ERR-4092`) | Conceptual Synonyms | Score Normalization Needed? |
| :--- | :---: | :---: | :--- |
| **Dense Vector Only (HNSW)** | ❌ Poor | ✅ Excellent | N/A |
| **Sparse Lexical Only (BM25)** | ✅ Excellent | ❌ Poor | N/A |
| **Hybrid (BM25 + HNSW + RRF)** | ✅ **Excellent** | ✅ **Excellent** | ✅ **No** (rank-based `1 / (60 + rank)`) |

- **Why the RRF Constant `k = 60` Works:** Adding a smoothing constant like `60` in `1 / (k + rank)` prevents a single retriever's #1 outlier from dominating the fused list. With `k = 60`, rank 1 (`1 / 61 = 0.0164`) and rank 2 (`1 / 62 = 0.0161`) differ gently, so a chunk ranked moderately high by *both* BM25 and HNSW (for example, rank 5 in each -> `2 / 65 = 0.0308`) cleanly outscores a fluke result that ranked #1 in only one engine and missed the top 50 in the other (`0.0164`).

### Deep Dive 2: Zero-Leak ACL Enforcement (Pre-Filtering vs. Post-Filtering)

Authorization bugs are the single fastest way to fail an enterprise RAG design. Filtering results after Top-K selection starves recall for valid users and allows cached responses from privileged roles to bleed across boundaries.

- **Why Post-Filtering Fails:** Fetching Top-10 chunks globally and then dropping 9 unauthorized chunks leaves only 1 chunk (terrible recall) or `0` chunks—and a Semantic Cache keyed only by query embedding would leak CEO-only answers to interns!
- **The Fix:** Push `tenant_id` and `acl_groups` **inside** the HNSW/BM25 query predicate (pre-filtering or single-stage filtered HNSW traversal), and key the Semantic Cache on `(tenant_id, sha256(sorted(acl_groups)))`.
- **Concrete Cache-Leak Prevention Example:** Suppose an executive in tenant `t_42` belongs to `["all-staff", "exec-comp"]` and asks *"What is our Q4 bonus pool?"*. Sorting the groups and hashing produces `(t_42, sha256("all-staff,exec-comp"))`. When an engineer with `["all-staff", "eng"]` asks the exact same question—or if that executive is later demoted and loses `"exec-comp"`—their cache key becomes `(t_42, sha256("all-staff,eng"))` or `(t_42, sha256("all-staff"))`, guaranteeing an instant cache miss and fresh ACL-filtered retrieval on the very next request.

### Deep Dive 3: HNSW Memory & Quantization at 100M Vectors

Vector indexes must stay resident in RAM to hold retrieval `p99` under `80 ms`, which makes memory footprint the dominant hardware cost at `100M` chunks. Quantization trades a tiny drop in initial recall for a 4x reduction in cluster size, and a two-stage rescore wins that accuracy back.

- Keeping `100M` uncompressed `float32` vectors (`~600 GB` raw) plus `1.5x` HNSW graph overhead (`M=16`) in RAM costs **`~900 GB`**. Applying **`int8` Scalar Quantization** (or Product Quantization) shrinks raw vectors 4x to **`~150 GB`**, bringing total cluster RAM down to **`~225–300 GB`** (matching our Back-of-the-Envelope sizing). The minor `< 1–2%` recall loss is fully recovered by rescoring the Top-50 candidates with full `float32` vectors on NVMe SSD before passing them to the Cross-Encoder reranker.

---

## 6. Failure Modes & Graceful Degradation

| Component Failure | Impact on Users | Mitigation / Fallback |
| :--- | :--- | :--- |
| **Cross-Encoder Reranker Timeout (`> 100 ms`)** | Higher TTFT or failed query | Circuit breaker skips reranker and passes Top-5 RRF results directly to vLLM. |
| **Vector DB Shard Unavailable** | Missing semantic matches | Degrade gracefully to BM25 lexical results so users still get keyword-matched citations. |
| **Primary LLM Provider / vLLM Saturated** | `429` or stalled SSE stream | Route to fallback model tier (e.g., smaller/faster model) and enforce per-tenant token-bucket rate limits. |
| **Stale Semantic Cache After Doc Update** | Old answer served for updated policy | Include `index_epoch` or invalidate tenant cache keys via CDC when `documents.version` increments. |

---

## 7. Common Follow-Up Curveballs ("What If?" Q&A)

1. **What if a single enterprise tenant has 50M documents while 9,999 tenants have 1,000 documents each?**
   - *Answer:* Use **Tenant-Tiered Partitioning**: small tenants share multi-tenant shards (pre-filtered by `tenant_id`), while massive VIP tenants get dedicated HNSW collections/shards to prevent noisy-neighbor memory and IOPS contention.
2. **How do you prevent the LLM from hallucinating facts not in the retrieved chunks?**
   - *Answer:* Enforce strict system-prompt grounding (*"Answer only from provided context; say 'I don't know' if missing"*), emit inline `[1]` chunk citations, and run asynchronous RAGAS/TruLens faithfulness evaluators on sampled `QueryTrace` logs.
3. **What if a document permission is revoked right now—how fast must it take effect?**
   - *Answer:* Immediately. Rather than re-embedding `100,000` chunks, store `acl_groups` as mutable metadata or check a fast `Redis` user-permission epoch at query time so revoked users are blocked on the very next request.

> [!TIP]
> **Senior Signals vs. Red Flags**
> - **✅ Senior Signal:** Combining BM25 + HNSW with RRF (`k = 60`), enforcing ACLs via pre-filtering and `(tenant_id, acl_hash)`-scoped Semantic Caching, streaming citations + tokens via SSE (`TTFT < 500 ms`), and gracefully degrading when the reranker times out.
> - **❌ Red Flag:** Using pure vector search for exact-match queries, filtering permissions *after* Top-K retrieval, caching LLM answers globally across tenants, or blocking HTTP requests for 5+ seconds without SSE.
