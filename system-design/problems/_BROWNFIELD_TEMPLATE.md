# 🔧 Brownfield Enhancement Practice Worksheet: [Scenario Title]

> **Category:** Brownfield Enhancements | **Difficulty:** [Medium / Hard] | **Timebox:** 45 Minutes
> **Primary Patterns:** [e.g., Strangler Fig, CDC / Outbox, Cache-Aside, Expand & Contract]

---

## 1. Audit & Bottlenecks (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Before proposing any new services, I want to understand the existing system end-to-end, pinpoint the exact bottleneck, and confirm whether we need zero-downtime migration."*

### Current-State Architecture
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Client["📱 Client"] --> LB["⚖️ Load Balancer"]
    LB --> Mono["🏛️ Legacy Monolith"]
    Mono --> DB[("🗄️ Single Primary DB")]
```
- **Block Explanation:** Describe what each existing block does today and where requests block or fail.

### Bottleneck Diagnosis & Constraints
| Dimension | Current Observation / Constraint | Impact |
| :--- | :--- | :--- |
| **Primary Bottleneck** | | |
| **Downtime Constraint** | Zero-downtime required | |
| **Stack / Budget Constraint** | | |

---

## 2. Keep vs. Augment vs. Extract (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"A full rewrite is too risky while live traffic is flowing. Let's decide explicitly what we will leave untouched, what we will wrap, and what small piece we will extract."*

| Component / Domain | Decision | Why (ROI & Risk) |
| :--- | :--- | :--- |
| | **KEEP** | |
| | **AUGMENT** | |
| | **EXTRACT** | |

---

## 3. Target Design & Data Integration (~10 minutes)

> 💭 **Thinking Out Loud:**
> *"Now let's design the minimal invasive target architecture and make sure the new component never shares the legacy database directly."*

### Target-State Architecture
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 14}}}%%
flowchart LR
    Client["📱 Client"] --> GW["🛡️ API Gateway"]
    GW --> Mono["🏛️ Legacy Monolith"]
    GW --> NewSvc["⚡ New / Extracted Service"]
    Mono --> DB[("🗄️ Legacy DB")]
    DB -.->|"CDC / Outbox"| Kafka["📨 Kafka"]
    Kafka --> NewSvc
```
- **Block Explanation:** Explain each new/modified block and how it relieves the bottleneck.

### Data Integration Strategy
Explain whether you chose **CDC (Debezium)**, **Transactional Outbox**, or an **Anti-Corruption Layer API**, and why.

---

## 4. Zero-Downtime Migration & Rollout Plan (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Drawing the target state is only half the job. Let's map out the exact step-by-step migration so we never drop live requests or corrupt data."*

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    S1["1. Dual-Write / CDC"] --> S2["2. Throttled Backfill"]
    S2 --> S3["3. Parity Verification"]
    S3 --> S4["4. Shadow -> Canary<br/>1% to 100%"]
    S4 --> S5["5. Contract Legacy"]
```

1. **Traffic Migration (Shadow + Canary):**
2. **4-Step Data Migration (Sync -> Backfill -> Verify -> Cutover):**
3. **Backward Compatibility (Expand & Contract):**

---

## 5. Rollback, Blast Radius & Observability (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"If anything goes wrong during the 10% canary, how fast can we recover without losing data?"*

- **Instant Rollback:**
- **Blast Radius Control (Circuit Breakers & Bulkheads):**
- **Observability (Golden Signals Comparison):**

---

## 6. Failure Modes & Graceful Degradation

| Failure Scenario | Impact on Legacy & New Path | Mitigation / Rollback |
| :--- | :--- | :--- |
| | | |
| | | |

---

## 7. Common Follow-Up Curveballs ("What If?" Q&A)

1. **What if [edge case / migration failure]?**
   - *Answer:*
2. **What if [scale or stakeholder constraint]?**
   - *Answer:*

> [!TIP]
> **Senior Signals vs. Red Flags**
> - **✅ Senior Signal:** Diagnosing the exact bottleneck first, keeping low-ROI monolith modules untouched, and detailing a 4-step zero-downtime data + traffic cutover.
> - **❌ Red Flag:** Proposing a "big-bang microservices rewrite" from scratch or sharing the legacy database directly across new services.
