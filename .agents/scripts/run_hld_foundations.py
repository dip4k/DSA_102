import subprocess

guides = args.get("guides", [])
if not guides:
    raise ValueError("args['guides'] must be a non-empty list of foundation guide specs.")

RESEARCH_SCHEMA = {"type": "string"}
GEN_SCHEMA = {"type": "string"}
VAL_SCHEMA = {
    "type": "object",
    "properties": {
        "verdict": {"type": "string"},
        "defects": {"type": "string"},
    },
    "required": ["verdict", "defects"],
}

phase("1. Parallel Web Research (In-Depth Concepts, Patterns & Staff Techniques)")

async def research_guide(g):
    prompt = f"""Research In-Depth System Design Foundation Guide: {g['title']}
Use `search_web` against `hellointerview.com` (`hellointerview.com/learn/system-design/in-a-hurry/...`), DDIA / MIT 6.824 / AWS/Azure architecture references to gather deep, production-grade technical details for:
Scope: {g['scope']}

Return a thorough Research Brief covering:
- Exact internal mechanics (not surface definitions)
- Quantitative thresholds & inflection points (QPS, RAM, latency, storage)
- Trade-off comparison tables
- Concrete "Say This in an Interview" / Senior Signal phrasing
- Common pitfalls & failure modes
Call `finish` with the Research Brief string."""
    return await agent(prompt, RESEARCH_SCHEMA, role=f"Researcher: {g['title']}", type_name="self")

briefs = await parallel(guides, research_guide)
log(f"Completed parallel research for {len(briefs)} foundation guide(s).")

phase("2. Sequential Generate -> Two-Stage Validate Loop")

results = []

for g, brief in zip(guides, briefs):
    target_path = g["path"]
    passed = False
    defects = ""
    attempts_used = 0

    for attempt in range(1, 4):
        attempts_used = attempt
        defect_section = (
            f"\n\nPREVIOUS VALIDATION DEFECTS TO FIX:\n{defects}\nFix every defect listed above."
            if defects
            else ""
        )
        gen_prompt = f"""Generate/Upgrade In-Depth System Design Guide: {g['title']} -> {target_path}
Write a comprehensive, Senior/Staff-level, interview-ready reference guide at `{target_path}` (overwrite existing).

Requirements:
- Fluent, clear, human-ready full sentences—no shallow one-liners or hand-waving.
- Deep technical mechanics (e.g., B-Tree vs LSM-Tree, MVCC, Raft/Fencing Tokens, Quorum W+R>N, Singleflight, Saga/Outbox, Snowflakes, Bloom Filters/HLL, Shuffle Sharding, Tail Latency).
- At least 3 clean Mermaid diagrams (node labels wrapped in double quotes, < 10 nodes each, high-contrast styling).
- At least 3 structured Markdown comparison/trade-off tables (`| :--- |`).
- Explicit "Interview Script / Senior Signal" callouts (`> [!TIP]`) showing what to say out loud in a 45-minute interview.
- Substantial depth (>= 1,800 words).
- Strictly GitHub Markdown (ZERO LaTeX: never use `$...$`, `$$...$$`, `\\(...\\)`, `\\[...\\]`, `\\frac`, `\\to`, `\\le`, `\\times`).

SCOPE:
{g['scope']}

RESEARCH BRIEF:
{brief}{defect_section}

Call `finish` with a brief confirmation once `{target_path}` is written."""
        await agent(gen_prompt, GEN_SCHEMA, role=f"Generator ({attempt}): {g['title']}", type_name="self")

        proc = subprocess.run(
            [
                "powershell",
                "-ExecutionPolicy",
                "Bypass",
                "-File",
                ".agents/scripts/validate-foundations.ps1",
                "-Path",
                target_path,
            ],
            capture_output=True,
            text=True,
        )
        if proc.returncode != 0:
            defects = f"Stage 1 Mechanical Gate FAILED:\n{proc.stdout}\n{proc.stderr}"
            log(f"[Stage 1 FAIL] {target_path} (attempt {attempt})")
            continue

        log(f"[Stage 1 PASS] {target_path} (attempt {attempt})")

        val_prompt = f"""Validate In-Depth Guide: {target_path}
Read `{target_path}` completely and audit it for Staff-level technical accuracy, depth (no shallow summaries), Mermaid syntax safety (quoted labels), clear trade-off tables, and interview-ready phrasing.
Return JSON via `finish` with:
- "verdict": "PASS" or "FAIL"
- "defects": "" if PASS, or numbered list of exact fixes if FAIL."""
        val_res = await agent(val_prompt, VAL_SCHEMA, role=f"Validator ({attempt}): {g['title']}", type_name="self")
        verdict = str(val_res.get("verdict", "")).strip().upper()
        if verdict == "PASS":
            passed = True
            log(f"[Stage 2 PASS] {target_path} (attempt {attempt})")
            break
        defects = str(val_res.get("defects", "Unspecified semantic defects"))
        log(f"[Stage 2 FAIL] {target_path} (attempt {attempt}): {defects[:160]}")

    results.append({
        "title": g["title"],
        "path": target_path,
        "passed": passed,
        "attempts": attempts_used,
        "remaining_defects": "" if passed else defects,
    })

print(results)
