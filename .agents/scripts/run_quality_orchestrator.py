"""
Multi-Agent Repo Quality Orchestrator (DSA, LLD, HLD/System Design + Wiki).
"""

import json
import subprocess

track = args.get("track", "all")
mode = args.get("mode", "orchestrate")
explicit_paths = args.get("paths", [])
max_attempts = int(args.get("max_attempts", 3))
rebuild_wiki = bool(args.get("rebuild_wiki", True))

VAL_SCHEMA = {
    "type": "object",
    "properties": {
        "verdict": {"type": "string"},
        "prose_score": {"type": "integer"},
        "depth_score": {"type": "integer"},
        "visual_score": {"type": "integer"},
        "code_score": {"type": "integer"},
        "defects": {"type": "string"},
    },
    "required": ["verdict", "defects"],
}
FIX_SCHEMA = {"type": "string"}

VALIDATOR_AGENT_BY_TRACK = {
    "dsa": ".agents/agents/dsa_quality_validator.md",
    "lld": ".agents/agents/lld_quality_validator.md",
    "hld": ".agents/agents/hld_quality_validator.md",
}


def run_mechanical_gate(target_track: str, path: str | None = None) -> dict:
    cmd = ["py", ".agents/scripts/validate_repo_quality.py", "--track", target_track, "--json"]
    if path:
        cmd.extend(["--path", path])
    proc = subprocess.run(cmd, capture_output=True, text=True)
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


phase("1. Collect Target Files & Run Mechanical Gate")

if explicit_paths:
    targets = []
    for p in explicit_paths:
        res = run_mechanical_gate("all", p)
        targets.extend(res.get("results", []))
else:
    res = run_mechanical_gate(track)
    targets = [r for r in res.get("results", []) if not r.get("passed", True)]

log(f"Mode={mode}, Track={track}, Targets={len(targets)}")

results = []

if mode == "validate":
    phase("2. Independent Semantic Validation (Read-Only)")

    async def validate_item(item):
        p = item["path"]
        t = item.get("track") or classify_track(p)
        val_spec = VALIDATOR_AGENT_BY_TRACK.get(t, ".agents/agents/dsa_quality_validator.md")
        mech_errors = "\n".join(item.get("errors", []))
        prompt = f"""Validate `{p}` (Track: {t.upper()}).
Read `{val_spec}` and `{p}`.
You are an independent read-only VALIDATOR. Do NOT edit any files.
Mechanical gate findings:
{mech_errors or "None"}

Audit prose fluency, learner-friendly simplicity, long-term thinking depth, Mermaid visuals (zero box-drawing ASCII), and complete commented C# + Python code (for DSA/LLD).
Return JSON via `finish` with verdict ("PASS" or "FAIL"), scores (1-5), and exact defects."""
        return await agent(prompt, VAL_SCHEMA, role=f"Validator: {p}", type_name="self")

    val_reports = await parallel(targets, validate_item)
    for item, rep in zip(targets, val_reports):
        results.append({"path": item["path"], "mechanical_errors": item.get("errors", []), "semantic": rep})

elif mode == "fix":
    phase("2. Independent Content Refinement (Fix-Only)")

    async def fix_item(item):
        p = item["path"]
        t = item.get("track") or classify_track(p)
        mech_errors = "\n".join(item.get("errors", []))
        prompt = f"""Refine `{p}` (Track: {t.upper()}).
Read `.agents/agents/content_refiner.md` and `{p}`.
Fix all defects below and upgrade prose, long-term thinking depth, Mermaid diagrams (replacing all box-drawing ASCII with Mermaid, numbered steps, and trace tables), and complete commented C# + Python code:
{mech_errors or "Perform full quality polish per track rubric."}
Call `finish` with a brief summary of changes."""
        return await agent(prompt, FIX_SCHEMA, role=f"Refiner: {p}", type_name="self")

    fix_reports = await parallel(targets, fix_item)
    for item, rep in zip(targets, fix_reports):
        results.append({"path": item["path"], "fix_summary": rep})

else:
    phase("2. Closed-Loop Verify -> Fix -> Re-Verify")

    async def process_item(item):
        p = item["path"]
        t = item.get("track") or classify_track(p)
        val_spec = VALIDATOR_AGENT_BY_TRACK.get(t, ".agents/agents/dsa_quality_validator.md")
        defects = "\n".join(item.get("errors", []))
        passed = False
        attempts = 0

        for attempt in range(1, max_attempts + 1):
            attempts = attempt
            if defects:
                fix_prompt = f"""Refine `{p}` (Track: {t.upper()}, Attempt {attempt}).
Read `.agents/agents/content_refiner.md` and `{p}`.
Fix every defect listed below while preserving accurate links and tests:
{defects}
Call `finish` once `{p}` is updated."""
                await agent(fix_prompt, FIX_SCHEMA, role=f"Refiner ({attempt}): {p}", type_name="self")

            mech = run_mechanical_gate("all", p)
            mech_item = mech["results"][0]
            if not mech_item["passed"]:
                defects = "Mechanical Gate FAILED:\n" + "\n".join(mech_item["errors"])
                log(f"[Mech FAIL] {p} (attempt {attempt})")
                continue

            val_prompt = f"""Validate `{p}` (Track: {t.upper()}, Attempt {attempt}).
Read `{val_spec}` and `{p}`.
You are an independent read-only VALIDATOR. Do NOT edit `{p}`.
Return JSON via `finish` with verdict ("PASS" or "FAIL"), scores (1-5), and exact defects."""
            val_res = await agent(val_prompt, VAL_SCHEMA, role=f"Validator ({attempt}): {p}", type_name="self")
            if str(val_res.get("verdict", "")).strip().upper() == "PASS":
                passed = True
                defects = ""
                log(f"[PASS] {p} (attempt {attempt})")
                break
            defects = str(val_res.get("defects", "Semantic validation failed."))
            log(f"[Semantic FAIL] {p} (attempt {attempt})")

        return {"path": p, "passed": passed, "attempts": attempts, "remaining_defects": defects}

    results = await parallel(targets, process_item)

if mode in {"fix", "orchestrate"} and rebuild_wiki:
    phase("3. Rebuild Static Wiki & Verify Bundle")
    build_proc = subprocess.run(["py", "scripts/build_wiki_data.py"], capture_output=True, text=True)
    test_proc = subprocess.run(["py", "-m", "unittest", "tests/test_wiki_bundle.py"], capture_output=True, text=True)
    log(f"Wiki build rc={build_proc.returncode}, tests rc={test_proc.returncode}")

print(json.dumps(results, indent=2))
