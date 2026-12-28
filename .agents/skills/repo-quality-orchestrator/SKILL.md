---
name: repo-quality-orchestrator
description: Orchestrate independent multi-agent quality verification and refinement across DSA, LLD, and HLD/System Design guides, enforcing prose fluency, long-term thinking depth, Mermaid visuals (zero box-drawing ASCII), complete commented C# + Python code, and static wiki bundle updates.
---

# Repo Quality Orchestrator Skill

## Architecture: Independent Generator & Validator
This skill enforces strict separation of concerns:
- **Validators** (`dsa_quality_validator`, `lld_quality_validator`, `hld_quality_validator`) are read-only auditors. They can run **independently** without modifying any file.
- **Refiners / Generators** (`content_refiner`, `hld_material_generator`) are write-capable editors. They can run **independently** on a target file or defect list, and **never** self-grade their own work.
- **Deterministic Mechanical Gate** (`.agents/scripts/validate_repo_quality.py` / `.agents/scripts/validate-repo.ps1`) runs zero-token checks for LaTeX, box-drawing ASCII (`┌┐└┘│─`), academic jargon, Mermaid presence, and dual-language commented C# + Python code.

## Execution Modes

### 1. Validator-Only Mode (Standalone Audit)
Run the mechanical gate and/or independent semantic validators without editing files:
```powershell
powershell -ExecutionPolicy Bypass -File .agents\scripts\validate-repo.ps1 -Track all -FailuresOnly
```
Or run `.agents/scripts/run_quality_orchestrator.py` via `run_workflow` with `Args={"mode": "validate", "track": "dsa"}`.

### 2. Refiner-Only Mode (Standalone Fix)
Invoke `content_refiner` on a specific file or run `run_quality_orchestrator.py` with `Args={"mode": "fix", "paths": ["..."]}`.

### 3. Closed-Loop Orchestrator Mode (`Validate -> Fix -> Re-Validate`)
Run `run_quality_orchestrator.py` via `run_workflow` with `Args={"mode": "orchestrate", "track": "all", "rebuild_wiki": True}`:
1. Run deterministic mechanical gate (`validate_repo_quality.py`).
2. For each file (up to 3 iterations):
   - Run mechanical gate + independent track validator (`dsa_quality_validator` / `lld_quality_validator` / `hld_quality_validator`).
   - If `PASS`, advance to next file.
   - If `FAIL`, pass exact defects to independent `content_refiner` and loop back to validation.
3. Rebuild static wiki (`py scripts/build_wiki_data.py`) and verify bundle tests (`py -m unittest tests/test_wiki_bundle.py`).
