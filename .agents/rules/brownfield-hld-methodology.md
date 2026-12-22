# Brownfield System Design (Enhancement & Migration) Methodology

## 1. Core Framework: 5-Phase System Enhancement Arc
Every Brownfield (re-engineering / enhancement) guide in `system-design/problems/06_brownfield_enhancements/` must strictly follow the 45-minute **5-Phase System Enhancement Framework**:

1. **Phase 1 — Audit & Bottlenecks (~5 min):**
   - Map the **Current-State Architecture** with a Mermaid diagram + **Block Explanation** of how the legacy system works today.
   - Pinpoint the exact bottleneck (Compute, Database locks/pool exhaustion, Network/Geography, or Synchronous Coupling) and clarify zero-downtime/stack constraints.
2. **Phase 2 — Keep vs. Augment vs. Extract (~5 min):**
   - Explicit decision table classifying every existing component into **KEEP**, **AUGMENT (Wrap)**, or **EXTRACT / REPLACE** with ROI justification.
3. **Phase 3 — Target Design & Data Integration (~10 min):**
   - Provide **Target-State Architecture** Mermaid diagram + **Block Explanation** showing the minimal invasive delta (e.g., Strangler Fig API Gateway, Redis/Read Replicas, CDC/Debezium, Outbox, or Queue).
   - Explain the **Data Integration Pattern** (never share a DB directly across services).
4. **Phase 4 — Zero-Downtime Migration & Rollout Plan (~15 min):**
   - Include a Mermaid **Migration / Cutover Sequence or Flow Diagram**.
   - Cover **Traffic Migration** (Shadow/Dark Launch -> Canary `1% -> 10% -> 50% -> 100%`), **4-Step Data Migration** (Dual-Write/CDC -> Throttled Backfill -> Parity Verification -> Cutover), and **Expand & Contract** for schema/API backward compatibility.
5. **Phase 5 — Rollback, Blast Radius & Observability (~5 min):**
   - Instant rollback trigger, Golden Signals comparison, Circuit Breakers & Bulkheads.
6. **Failure Modes & Graceful Degradation:**
   - Table mapping `Failure Scenario | Impact on Legacy & New Path | Mitigation / Rollback`.
7. **Common Follow-Up Curveballs ("What If?" Q&A) & Senior Signals:**
   - 2–3 realistic interviewer curveballs + `> [!TIP]` **✅ Senior Signals vs. ❌ Red Flags** (specifically calling out "Big-Bang Rewrite" as a Red Flag).

---

## 2. Writing & Formatting Standards
- **Thinking Out Loud Blocks:** Start Phases 1 through 5 with `> 💭 **Thinking Out Loud:**` modeling pragmatic Staff-level judgment.
- **Fluent, Human-Ready Prose:** Complete, conversational sentences explaining *why* we keep, wrap, or extract rather than rewriting.
- **Strictly GitHub Markdown (Zero LaTeX):** Never use `$...$`, `$$...$$`, `\(...\)`, `\[...\]`, `\frac`, `\to`, `\le`, or `\times`.
- **Relative Repository Links Only:** Inside repository `.md` files, ALWAYS use relative Markdown links (e.g., `./problems/...` or `../04_Brownfield_Enhancement_Framework.md`). NEVER write `file:///...` or local machine paths (`c:/Repos/...`) in committed files, as they break on GitHub/remote.
- **Mermaid Safety:** Wrap all node labels in double quotes (`id["Label"]`), keep diagrams under 10 nodes, and include `>= 3` Mermaid diagrams (Current State, Target State, Migration/Rollout Flow).
