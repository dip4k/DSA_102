---
name: system-design-material-generation
description: Orchestrate research, generation, and validation of System Design (HLD) interview practice guides in system-design/ using the Hello Interview 5-Phase Delivery Framework, 3-stage HLD evolution diagrams, and a quality-gated loop.
---

# System Design Material Generation Skill

## Use When
- Creating or upgrading System Design problem breakdowns in `system-design/problems/<category>/`.
- Building a category batch (e.g., Phase 2 Medium or Phase 3 Hard problems) using a multi-agent Research -> Generate -> Validate loop.
- Auditing existing HLD guides for Hello Interview framework alignment and interview readiness.

## Multi-Agent Orchestration Workflow (Per-Problem Harness Loop)
For each target problem in a category, execute the **Research -> Generate -> Validate** loop until the problem passes all gates before moving to the next problem in the category:

1. **Stage 1 — Research (`hld_researcher`):**
   - Use `search_web` against `hellointerview.com`, official engineering blogs, and FAANG system design guides to gather authentic requirements, realistic scale numbers, core patterns, deep-dive trade-offs, and common follow-up curveballs.
   - Output a structured **Research Brief** (do not write the final file yet).
2. **Stage 2 — Generation (`hld_material_generator`):**
   - Read `.agents/rules/system-design-hld-methodology.md` and `system-design/problems/_TEMPLATE.md`.
   - Transform the Research Brief into a complete, fluent markdown guide at `system-design/problems/<category>/<NN>_Design_<Name>.md`.
   - Ensure all 7 sections, `Thinking Out Loud` blocks, `V1 -> V2 -> V3` Mermaid diagrams with block explanations, concrete schemas, failure modes, and curveballs are present.
3. **Stage 3 — Automated + Agent Validation (`validate-hld.ps1` + `hld_quality_validator`):**
   - **Mechanical Gate:** Run `powershell -ExecutionPolicy Bypass -File .agents\scripts\validate-hld.ps1 -Path <file>` to verify zero LaTeX, all 7 sections, `>= 3` Mermaid diagrams, `Thinking Out Loud` blocks, and schema/signal blocks.
   - **Semantic Gate:** Invoke `hld_quality_validator` to check framework fidelity, technical accuracy, diagram clarity, and fluent human prose.
   - **Loop Condition:** If either gate returns `FAIL`, pass the exact defect list back to `hld_material_generator` to fix and re-validate (max `3` iterations). Once `PASS`, update `system-design/README.md` status and advance to the next problem in the category.

## Mandatory Quality Bar
- **3-Stage HLD Evolution:** Every problem must show `Version 1: Simple`, `Version 2: Better`, and `Version 3: Enhanced`, each with its own Mermaid diagram and block-by-block explanation.
- **Zero LaTeX:** All math, QPS, and Big-O bounds must use backticks or plain text.
- **Human-Ready Fluency:** Full sentences explaining *why* every architectural trade-off is chosen.
