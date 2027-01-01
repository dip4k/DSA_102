---
name: react-course-orchestrator
description: Run an automatic ReAct (Reason -> Act -> Observe -> Reflect) workflow orchestrator that analyzes syllabus, content structure, depth, coverage, human-learner prose fluency, and technical jargon complexity across the repo and wiki, builds an improvement blueprint, applies enhancements, and runs a mandatory 2-step verification and auto-fix loop.
---

# ReAct Course & Wiki Orchestrator Skill

## Purpose
This skill automates full-cycle curriculum improvement in a **ReAct** loop across **DSA**, **LLD**, **HLD / System Design**, and the **Static Wiki** (`docs/`).

## 4-Stage Pipeline
1. **Analysis & Findings** — Zero-token baseline scan (`.agents/scripts/analyze_course_react.py`) plus an independent read-only Analyst agent examining syllabus, structure, depth, coverage, complete meaningful sentences, jargon complexity, and wiki engagement.
2. **Improvement Blueprint** — Prioritized `P0` / `P1` / `P2` action plan targeting both curriculum Markdown files and wiki UX.
3. **Enhancement & Update** — Independent `content_refiner` agents apply targeted upgrades in parallel and optionally rebuild the static wiki (`scripts/build_wiki_data.py`).
4. **2-Step Verification & Auto-Fix Loop** —
   - **Step 1 (Mechanical Gate):** `validate_repo_quality.py` + `analyze_course_react.py` + `tests/test_wiki_bundle.py`.
   - **Step 2 (Independent Semantic Re-Audit):** Read-only track validator verifies every planned enhancement and rubric pillar.
   - Any missing enhancement triggers an automatic targeted fix pass followed by re-running both verification steps (up to `max_fix_rounds`, default `2`).

## How to Run

### Quick Zero-Token Analysis (CLI)
```powershell
powershell -ExecutionPolicy Bypass -File .agents\scripts\react-analyze.ps1 -Track all
```

### Full 4-Stage ReAct Orchestrator (`run_workflow`)
Call `run_workflow` with `ScriptPath` set to `.agents/scripts/run_react_course_orchestrator.py` and `Args`:
```json
{
  "mode": "orchestrate",
  "track": "all",
  "limit": 10,
  "max_fix_rounds": 2,
  "rebuild_wiki": true,
  "min_learner_score": 85
}
```

### Supported Modes
- `"analyze_only"`: Runs Stage 1 (Analysis & Findings) and Stage 2 (Improvement Blueprint) without modifying any files.
- `"verify_only"`: Runs Stage 4 (2-step verification) on target files (`paths` or worst `limit` files).
- `"orchestrate"`: Runs all 4 stages end-to-end with auto-fix loops and static wiki rebuild.
