# System Design (HLD) Interview & Generation Methodology

## 1. Core Framework: Hello Interview 5-Phase Delivery Arc
Every System Design (HLD) solution guide and mock interview in `system-design/` must strictly follow the 45-minute **Hello Interview — System Design in a Hurry** delivery framework:

1. **Requirements (~5 min):**
   - **Functional Requirements:** 3–4 clear, complete sentences defining core user actions and explicit **Out of Scope** items.
   - **Non-Functional Requirements:** Table covering Scale (DAU/QPS/Read-Write ratio), Consistency vs. Availability (CAP/PACELC), Latency (p99), and Durability.
   - **Back-of-the-Envelope Estimation:** Only calculations that directly drive architectural choices (RAM fit, storage over 5 years, bandwidth).
2. **Core Entities (~4 min):**
   - Summary table of primary domain objects, key fields, and storage location.
   - **Concrete Schema & Indexes:** Actual PostgreSQL DDL or DynamoDB Partition/Sort Key + GSI definitions.
3. **API / System Interface (~5 min):**
   - Clean REST/gRPC/WebSocket contracts mapped 1-to-1 to Functional Requirements.
   - Include auth headers (`Authorization: Bearer <token>`), `Idempotency-Key` on mutating calls, and error codes (`409`, `429`, `413`).
4. **High-Level Design & Data Flow (~15 min):**
   - Must progress through **3 explicit versions**, each with its own **Mermaid diagram** and **Block Explanation**:
     - **Version 1 (Simple):** Baseline MVP (`Client -> LB -> API -> DB`), explaining why it works and exact limits where it breaks.
     - **Version 2 (Better):** Scaled core adding the primary pattern (e.g., Redis cache, S3 blob storage, Read/Write split, `ZSET`).
     - **Version 3 (Enhanced):** Production/Staff-level resilience (CDN, L1 local cache, async Kafka/SQS, circuit breakers).
   - Include an **HLD Evolution Comparison Table** (`HLD Version | What Changed | Bottleneck Solved | Trade-Off Added`) and **Step-by-Step Data Flow** in fluent prose.
5. **Deep Dives (~15 min):**
   - 2–3 focused deep dives on the hardest bottlenecks, using comparison tables (`Option | Pros | Cons | Verdict`) and clear explanations.
6. **Failure Modes & Graceful Degradation:**
   - Table mapping `Component Failure | Impact on Users | Mitigation / Fallback`.
7. **Common Follow-Up Curveballs ("What If?" Q&A) & Senior Signals:**
   - 2–3 realistic interviewer curveballs with concise, trade-off-driven answers.
   - `> [!TIP]` callout contrasting **✅ Senior Signals** vs. **❌ Red Flags**.

---

## 2. Writing, Pedagogy & Formatting Standards
- **Thinking Out Loud Blocks:** Start each major section (1 through 5) with a `> 💭 **Thinking Out Loud:**` block modeling how a Senior Engineer reasons through decisions out loud.
- **Fluent, Human-Ready Prose & Long-Term Thinking:** Write complete, conversational sentences that explain *why* each decision is made from first principles (so the learner builds transferable architectural intuition, not rote memorization). Avoid terse bullet fragments, box-drawing ASCII art (`┌┐└┘│─`), or academic jargon.
- **Strictly GitHub Markdown (Zero LaTeX):** Never use `$...$`, `$$...$$`, `\(...\)`, `\[...\]`, `\frac`, `\to`, `\le`, or `\times`. Use backticks or plain text (`O(log N)`, `10^5`, `->`, `<=`).
- **Relative Repository Links Only:** Inside repository `.md` files, ALWAYS use relative Markdown links (e.g., `./problems/...` or `../02_Core_Concepts_and_Technologies.md`). NEVER write `file:///...` or local machine paths (`c:/Repos/...`) in committed files, as they break on GitHub/remote.
- **Mermaid Safety:** Wrap all node labels in double quotes (`id["Label"]`), keep diagrams under 10 nodes, and use high-contrast styling.
