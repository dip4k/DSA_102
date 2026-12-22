# 🏗️ System Design Practice Worksheet: [Problem Title]

> **Category:** [Category Name] | **Difficulty:** [Easy / Medium / Hard] | **Timebox:** 45 Minutes
> **Primary Patterns:** [e.g., Scaling Reads, Dealing with Contention, Handling Large Blobs]

---

## 1. Requirements (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Before jumping into boxes and databases, I want to narrow down the scope so we build the right system for the next 40 minutes. Let me confirm the core user actions and what scale or consistency guarantees matter most."*

### Functional Requirements
Write 3–4 clear, complete sentences describing what users can do.
1. 
2. 
3. 
- **Out of Scope:** Explicitly list features you will skip (e.g., user authentication, billing, admin dashboards).

### Non-Functional Requirements
| Requirement | Target / Expectation | Why It Matters for Design |
| :--- | :--- | :--- |
| **Scale** | | |
| **Consistency vs. Availability** | | |
| **Latency** | | |
| **Durability** | | |

### Back-of-the-Envelope Estimation (Only What Drives Design)
- **Write QPS:** 
- **Read QPS:** 
- **Storage:** 

---

## 2. Core Entities (~4 minutes)

> 💭 **Thinking Out Loud:**
> *"Now that we know what the system needs to do, let's identify the main data objects we need to store and how they relate to each other."*

| Entity | Key Fields | Notes / Relationships |
| :--- | :--- | :--- |
| **`Entity1`** | `id`, ... | |
| **`Entity2`** | `id`, ... | |

### Concrete Schema & Indexes
```sql
-- Example PostgreSQL DDL or DynamoDB Key Design
CREATE TABLE example_entity (
    id VARCHAR(32) PRIMARY KEY,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);
```

---

## 3. API / System Interface (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Next, I will define the API contract between our clients and backend services so every functional requirement maps cleanly to an endpoint."*

### Endpoint 1: [Action Name]
```http
POST /v1/...
Authorization: Bearer <token>
Idempotency-Key: <uuid>

{ ... }

-> 201 Created
{ ... }
```

### Endpoint 2: [Action Name]
```http
GET /v1/...

-> 200 OK
{ ... }
```

---

## 4. High-Level Design & Data Flow (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Let's build our architecture in three clear steps: a simple baseline that works end-to-end, a better version that solves the primary bottleneck, and an enhanced production version for extreme scale and resilience."*

### Version 1: Simple (Baseline MVP)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Client["📱 Client"] --> LB["⚖️ Load Balancer"]
    LB --> API["⚙️ API Service"]
    API --> DB[("🗄️ Primary DB")]
```
- **What Each Block Does:** Explain each block in 1 clear sentence, why it satisfies the functional requirements, and where it breaks under load.

### Version 2: Better (Scaled Core)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Client["📱 Client"] --> LB["⚖️ Load Balancer"]
    LB --> API["⚙️ API Service"]
    API --> Cache[("⚡ Redis Cache")]
    API --> DB[("🗄️ Primary DB")]
```
- **What Each Block Adds:** Explain the new block(s) added in V2 and how they solve Version 1's main bottleneck.

### Version 3: Enhanced (Production / Staff-Level)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 14}}}%%
flowchart LR
    Client["📱 Client"] --> CDN["🌐 CDN / Edge"]
    CDN --> LB["⚖️ Load Balancer"]
    LB --> API["⚙️ API Service"]
    API --> Cache[("⚡ Redis")]
    API --> DB[("🗄️ Primary DB")]
    API -.-> Queue["📨 Async Queue"]
```
- **What Each Block Adds:** Explain the resilience/scale upgrades in V3 (e.g., CDN, async queues, circuit breakers).

| HLD Version | What Changed | Bottleneck Solved | Trade-Off Added |
| :--- | :--- | :--- | :--- |
| **V1: Simple** | Single API + DB | None (baseline MVP) | Hits DB connection/IOPS limits under load |
| **V2: Better** | Added Cache / Specialized Store | | |
| **V3: Enhanced** | Added CDN / Async Queue / Multi-Layer | | |

### Step-by-Step Data Flow
1. **Write Flow:** Explain in full sentences what happens from the moment the client sends a request until the data is persisted.
2. **Read Flow:** Explain in full sentences how a read request is served and where data is fetched from.

---

## 5. Deep Dives (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Our baseline design handles the core features. Now let's look at where this system would break under real-world load and address the toughest bottlenecks."*

### Deep Dive 1: [Primary Bottleneck]
- **The Challenge:** Describe the bottleneck clearly.
- **Options Considered:**

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Option A** | | | |
| **Option B** | | | ✅ Chosen |

- **How It Works:** Explain the chosen solution in clear, fluent prose.

### Deep Dive 2: [Scaling / Failure Mode / Concurrency]
- **The Challenge:** 
- **How It Works:** 

---

## 6. Failure Modes & Graceful Degradation

| Component Failure | Impact on Users | Mitigation / Fallback |
| :--- | :--- | :--- |
| **Cache (Redis) Down** | | |
| **Primary DB Lag / Outage** | | |
| **Queue / Async Worker Lag** | | |

---

## 7. Common Follow-Up Curveballs ("What If?" Q&A)

1. **What if [edge case / new constraint]?**
   - *Answer:* Explain the trade-off and architectural adjustment in 2–3 clear sentences.
2. **What if [multi-region / scale 10x]?**
   - *Answer:* Explain how the design evolves without a full rewrite.

> [!TIP]
> **Senior Signals vs. Red Flags**
> - **✅ Senior Signal:** What distinguishes a strong candidate on this problem.
> - **❌ Red Flag:** The most common naive mistake to avoid.
