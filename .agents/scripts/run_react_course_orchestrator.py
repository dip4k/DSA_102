"""
ReAct Automatic Course & Wiki Workflow Orchestrator (DSA, LLD, HLD/System Design + Wiki).

Designed to be executed via `run_workflow`:
  Args={
    "mode": "orchestrate" | "analyze_only" | "verify_only",
    "track": "all" | "dsa" | "lld" | "hld",
    "paths": ["optional/explicit/file.md"],
    "limit": 10,
    "max_fix_rounds": 2,
    "rebuild_wiki": True,
    "min_learner_score": 85
  }

Implements the 4-stage ReAct cycle (Reason -> Act -> Observe -> Reflect):
  Phase 1: Analysis & Findings (syllabus, structure, depth, coverage, prose style, jargon, wiki).
  Phase 2: Improvement Blueprint (prioritized P0/P1/P2 plan for repo + wiki engagement).
  Phase 3: Enhancement & Update Execution (independent Refiner agents; never self-grade).
  Phase 4: 2-Step Verification & Auto-Fix Loop:
             Step 1 -> Deterministic Mechanical Gate (validate_repo_quality + analyze_course_react + wiki tests)
             Step 2 -> Independent Semantic Re-Audit (read-only track validator checking every planned enhancement)
             Loop   -> Fix any missing enhancements and re-run BOTH steps up to max_fix_rounds.
"""

import json
import subprocess

mode = args.get("mode", "orchestrate")
track = args.get("track", "all")
explicit_paths = args.get("paths", [])
limit = int(args.get("limit", 10))
max_fix_rounds = int(args.get("max_fix_rounds", 2))
rebuild_wiki = bool(args.get("rebuild_wiki", True))
min_learner_score = int(args.get("min_learner_score", 85))

VALIDATOR_SPEC_BY_TRACK = {
    "dsa": ".agents/agents/dsa_quality_validator.md",
    "lld": ".agents/agents/lld_quality_validator.md",
    "hld": ".agents/agents/hld_quality_validator.md",
}

ANALYSIS_SCHEMA = {
    "type": "object",
    "properties": {
        "executive_summary": {"type": "string"},
        "syllabus_and_coverage_findings": {"type": "array", "items": {"type": "string"}},
        "prose_and_jargon_findings": {"type": "array", "items": {"type": "string"}},
        "engagement_and_wiki_findings": {"type": "array", "items": {"type": "string"}},
        "top_risks": {"type": "array", "items": {"type": "string"}},
    },
    "required": [
        "executive_summary",
        "syllabus_and_coverage_findings",
        "prose_and_jargon_findings",
        "engagement_and_wiki_findings",
    ],
}

PLAN_SCHEMA = {
    "type": "object",
    "properties": {
        "course_level_improvements": {"type": "array", "items": {"type": "string"}},
        "wiki_ux_improvements": {"type": "array", "items": {"type": "string"}},
        "file_plans": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "priority": {"type": "string"},
                    "enhancements": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["path", "priority", "enhancements"],
            },
        },
    },
    "required": ["course_level_improvements", "wiki_ux_improvements", "file_plans"],
}

VERIFY_SCHEMA = {
    "type": "object",
    "properties": {
        "verdict": {"type": "string"},
        "prose_fluency_score": {"type": "integer"},
        "jargon_clarity_score": {"type": "integer"},
        "depth_and_coverage_score": {"type": "integer"},
        "engagement_score": {"type": "integer"},
        "missing_enhancements": {"type": "array", "items": {"type": "string"}},
        "notes": {"type": "string"},
    },
    "required": ["verdict", "missing_enhancements"],
}

FIX_SCHEMA = {"type": "string"}


def run_cmd(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True)


def run_analyzer(target_track: str, path: str | None = None, file_limit: int = 0) -> dict:
    cmd = ["py", ".agents/scripts/analyze_course_react.py", "--track", target_track, "--json", "--include-files"]
    if path:
        cmd.extend(["--path", path])
    if file_limit > 0:
        cmd.extend(["--limit", str(file_limit)])
    proc = run_cmd(cmd)
    if not proc.stdout.strip():
        raise RuntimeError(f"Analyzer produced no output: {proc.stderr}")
    return json.loads(proc.stdout)


def run_mechanical_validator(target_track: str, path: str | None = None) -> dict:
    cmd = ["py", ".agents/scripts/validate_repo_quality.py", "--track", target_track, "--json"]
    if path:
        cmd.extend(["--path", path])
    proc = run_cmd(cmd)
    if not proc.stdout.strip():
        raise RuntimeError(f"Mechanical validator produced no output: {proc.stderr}")
    return json.loads(proc.stdout)


def classify_track(rel_path: str) -> str:
    low = rel_path.lower()
    if low.startswith("system-design/"):
        return "hld"
    if low.startswith("lld/"):
        return "lld"
    return "dsa"


def rebuild_and_test_wiki() -> dict:
    build_proc = run_cmd(["py", "scripts/build_wiki_data.py"])
    test_proc = run_cmd(["py", "-m", "unittest", "tests/test_wiki_bundle.py"])
    return {
        "build_rc": build_proc.returncode,
        "test_rc": test_proc.returncode,
        "build_ok": build_proc.returncode == 0,
        "test_ok": test_proc.returncode == 0,
        "test_tail": (test_proc.stderr or test_proc.stdout)[-400:],
    }


phase("1. ReAct Analysis & Findings (Syllabus, Depth, Prose, Jargon & Wiki)")

if explicit_paths:
    target_reports = []
    for p in explicit_paths:
        res = run_analyzer("all", path=p)
        target_reports.extend(res.get("files", []))
    baseline_summary = run_analyzer(track, file_limit=0)["summary"]
else:
    data = run_analyzer(track, file_limit=limit)
    baseline_summary = data["summary"]
    target_reports = data.get("files", [])

log(
    f"Mode={mode} | Track={track} | TotalFiles={baseline_summary['total_files']} | "
    f"AvgScore={baseline_summary['avg_learner_score']}/100 | "
    f"AvgProse={baseline_summary['avg_prose_score']}/5 | TargetsSelected={len(target_reports)}"
)

analyst_prompt = f"""You are a Senior Curriculum Auditor running Phase 1 of a ReAct Course & Wiki Audit.
Do NOT edit any files.

Use this deterministic baseline snapshot from `analyze_course_react.py`:
{json.dumps(baseline_summary, indent=2)}

Selected target files for closer inspection (up to 10 shown):
{json.dumps([{"path": r["path"], "score": r["learner_score"], "words": r["words"], "prose": r["prose"], "jargon": r["academic_jargon_hits"], "findings": r["findings"]} for r in target_reports[:10]], indent=2)}

Follow a ReAct thought process:
1. Thought: What patterns stand out in syllabus coverage, content structure, depth, prose style, and jargon complexity?
2. Act: Read 2-3 of the lowest-scoring target files and `docs/index.html` (or `COMPLETE_SYLLABUS.md`) to verify real learner experience.
3. Observe: Note specific examples of incomplete/telegraphic sentences, intimidating jargon, missing analogies, or engagement gaps.
4. Reflect: Summarize actionable, evidence-backed findings in the required JSON schema via `finish`."""

analysis_findings = await agent(
    analyst_prompt,
    ANALYSIS_SCHEMA,
    role="ReAct Analyst: Course & Wiki",
    type_name="self",
)
log("Phase 1 Analyst completed:", analysis_findings["executive_summary"])


phase("2. Improvement Blueprint & Prioritization")

planner_prompt = f"""You are a Principal Curriculum Designer running Phase 2 of a ReAct Course & Wiki Workflow.
Do NOT edit any files.

Based on Phase 1 Findings:
{json.dumps(analysis_findings, indent=2)}

Target file metrics:
{json.dumps([{"path": r["path"], "track": r["track"], "score": r["learner_score"], "findings": r["findings"]} for r in target_reports], indent=2)}

Produce a concrete, prioritized improvement plan (P0 hygiene/ASCII/LaTeX -> P1 prose fluency, jargon decoding, depth, dual-language commented code -> P2 analogies, talk tracks, engagement & wiki UX).
Every item in `file_plans` MUST use an exact path from the target file list above.
Call `finish` with the JSON blueprint."""

improvement_plan = await agent(
    planner_prompt,
    PLAN_SCHEMA,
    role="ReAct Planner: Improvement Blueprint",
    type_name="self",
)
log(
    f"Phase 2 Plan ready: {len(improvement_plan['file_plans'])} file plans, "
    f"{len(improvement_plan['course_level_improvements'])} course-level ideas, "
    f"{len(improvement_plan['wiki_ux_improvements'])} wiki UX ideas."
)

if mode == "analyze_only":
    print(json.dumps({
        "mode": mode,
        "baseline_summary": baseline_summary,
        "analysis_findings": analysis_findings,
        "improvement_plan": improvement_plan,
    }, indent=2))
else:
    plan_by_path = {fp["path"]: fp["enhancements"] for fp in improvement_plan["file_plans"]}
    report_by_path = {r["path"]: r for r in target_reports}
    active_paths = [r["path"] for r in target_reports]

    if mode == "orchestrate":
        phase("3. ReAct Enhancement & Update Execution")

        async def enhance_file(rel_path: str) -> dict:
            r = report_by_path[rel_path]
            t = r.get("track") or classify_track(rel_path)
            planned = plan_by_path.get(rel_path, [f["issue"] for f in r.get("findings", [])])
            if not planned:
                return {"path": rel_path, "enhanced": False, "summary": "No enhancements required."}

            fix_prompt = f"""You are an independent Curriculum Refiner executing Phase 3 (ReAct Enhance).
Read `.agents/agents/content_refiner.md` and `{rel_path}` (Track: {t.upper()}).
Do NOT grade your own work as PASS/FAIL—an independent 2-step verifier runs in Phase 4.

Planned enhancements to apply in `{rel_path}`:
{json.dumps(planned, indent=2)}

Known mechanical/pedagogy findings:
{json.dumps(r.get("findings", []), indent=2)}

ReAct Execution Loop:
- Thought: Identify which sections need complete, meaningful human-learner sentences, jargon removal/decoding, stronger depth/structure, Mermaid visuals (zero box-drawing ASCII), or commented C# + Python code.
- Act: Edit `{rel_path}` cleanly using native edit tools. Preserve valid links and technical accuracy. Never use LaTeX or absolute local paths.
- Observe: Re-check the edited sections for fluency, completeness, and zero broken Markdown/Mermaid fences.
Call `finish` with a concise summary of exact enhancements made."""

            summary = await agent(
                fix_prompt,
                FIX_SCHEMA,
                role=f"Refiner: {rel_path}",
                type_name="self",
            )
            return {"path": rel_path, "enhanced": True, "summary": summary}

        enhancement_results = await parallel(active_paths, enhance_file)
        log(f"Phase 3 completed for {len(enhancement_results)} file(s).")
    else:
        enhancement_results = []

    phase("4. Mandatory 2-Step Verification & Auto-Fix Loop")

    async def verify_and_fix_file(rel_path: str) -> dict:
        t = classify_track(rel_path)
        val_spec = VALIDATOR_SPEC_BY_TRACK.get(t, ".agents/agents/dsa_quality_validator.md")
        planned = plan_by_path.get(rel_path, [])
        verified = False
        rounds_used = 0
        last_gaps: list[str] = []
        last_mech: dict = {}
        last_sem: dict = {}

        for round_idx in range(0, max_fix_rounds + 1):
            rounds_used = round_idx

            # Verification Step 1: Deterministic Mechanical Gate + ReAct Analyzer
            mech_res = run_mechanical_validator("all", path=rel_path)
            mech_item = mech_res["results"][0] if mech_res.get("results") else {"passed": False, "errors": ["Validator returned no result."]}
            ana_res = run_analyzer("all", path=rel_path)
            ana_item = ana_res["files"][0] if ana_res.get("files") else {"learner_score": 0, "findings": []}

            step1_gaps = list(mech_item.get("errors", []))
            if ana_item.get("learner_score", 0) < min_learner_score:
                step1_gaps.append(
                    f"Learner readiness score {ana_item.get('learner_score')}/100 is below threshold {min_learner_score}."
                )
            for f in ana_item.get("findings", []):
                if f["priority"] in {"P0", "P1"}:
                    step1_gaps.append(f"[{f['priority']} {f['category']}] {f['issue']}")
            last_mech = {
                "passed": mech_item.get("passed", False),
                "learner_score": ana_item.get("learner_score", 0),
                "prose_score": ana_item.get("prose", {}).get("prose_score", 0),
                "errors": step1_gaps,
            }

            # Verification Step 2: Independent Semantic Re-Audit (Read-Only)
            sem_prompt = f"""You are an independent read-only VERIFIER performing Verification Step 2 on `{rel_path}` (Track: {t.upper()}).
Read `{val_spec}` and `{rel_path}`. Do NOT edit any files.

Check BOTH:
A) Every track rubric pillar (prose fluency with complete meaningful sentences, jargon decoded/eliminated, long-term thinking depth, engagement, Mermaid visuals with zero box-drawing ASCII, complete commented C# + Python code where applicable).
B) Every planned enhancement below:
{json.dumps(planned, indent=2)}

Step 1 mechanical check findings:
{json.dumps(step1_gaps, indent=2)}

Return verdict "PASS" ONLY if Step 1 has zero blockers AND every meaningful enhancement is genuinely present. Otherwise return "FAIL" with exact `missing_enhancements`."""

            sem_res = await agent(
                sem_prompt,
                VERIFY_SCHEMA,
                role=f"Verifier (r{round_idx}): {rel_path}",
                type_name="self",
            )
            last_sem = sem_res
            sem_verdict = str(sem_res.get("verdict", "")).strip().upper()
            combined_gaps = step1_gaps + list(sem_res.get("missing_enhancements", []))

            if not step1_gaps and sem_verdict == "PASS" and not sem_res.get("missing_enhancements"):
                verified = True
                last_gaps = []
                log(f"[2-STEP PASS] {rel_path} (score={last_mech['learner_score']}, round={round_idx})")
                break

            last_gaps = combined_gaps
            log(f"[2-STEP FAIL] {rel_path} (round={round_idx}, gaps={len(combined_gaps)})")

            if round_idx >= max_fix_rounds:
                break

            # Auto-Fix missing enhancements before next 2-step verification round
            autofix_prompt = f"""You are an independent Curriculum Refiner executing Auto-Fix Round {round_idx + 1} on `{rel_path}` (Track: {t.upper()}).
Read `.agents/agents/content_refiner.md` and `{rel_path}`.
Fix every missing enhancement and verification failure listed below:
{json.dumps(combined_gaps, indent=2)}

Ensure fluent complete sentences, plain-English jargon explanations, zero box-drawing ASCII, zero LaTeX, and complete commented C# + Python code (for DSA/LLD).
Call `finish` with a concise summary of fixes applied."""

            await agent(
                autofix_prompt,
                FIX_SCHEMA,
                role=f"AutoFix ({round_idx + 1}): {rel_path}",
                type_name="self",
            )

        return {
            "path": rel_path,
            "verified": verified,
            "fix_rounds_used": rounds_used,
            "step1_mechanical": last_mech,
            "step2_semantic": last_sem,
            "remaining_gaps": last_gaps,
        }

    verification_results = await parallel(active_paths, verify_and_fix_file)

    wiki_result = None
    if rebuild_wiki and mode == "orchestrate":
        wiki_result = rebuild_and_test_wiki()
        log(f"Wiki rebuild ok={wiki_result['build_ok']}, wiki tests ok={wiki_result['test_ok']}")

    final_output = {
        "mode": mode,
        "track": track,
        "baseline_summary": baseline_summary,
        "analysis_findings": analysis_findings,
        "improvement_plan": improvement_plan,
        "enhancement_results": enhancement_results,
        "verification_results": verification_results,
        "wiki_result": wiki_result,
        "passed_count": sum(1 for v in verification_results if v["verified"]),
        "total_targets": len(verification_results),
    }
    print(json.dumps(final_output, indent=2))
