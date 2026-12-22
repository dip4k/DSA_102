import subprocess

problems = args.get("problems", [])
if not problems:
    raise ValueError("args['problems'] must be a non-empty list of problem specs.")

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

phase("1. Parallel Web Research")

async def research_problem(p):
    prompt = f"""Research Problem: {p['title']}
Read `.agents/agents/hld_researcher.md` first and follow its Research Protocol.
Use `search_web` on hellointerview.com and authoritative engineering sources for: "{p['title']}" (Category: {p['category']}, Difficulty: {p['difficulty']}, Patterns: {p['patterns']}).
Return a complete, structured Research Brief covering:
- Functional & Non-Functional Requirements + Back-of-the-envelope numbers
- Core Entities & Concrete SQL/NoSQL Schema + Indexes
- API Endpoints & status codes (including Idempotency-Key where relevant)
- 3-Stage HLD Evolution (V1 Simple -> V2 Better -> V3 Enhanced) and each block's role
- Top 3 Deep Dives with trade-off options
- Top 3 Failure Modes + Top 3 Interviewer Curveballs + Senior Signals vs. Red Flags
Call `finish` with the Research Brief string."""
    return await agent(prompt, RESEARCH_SCHEMA, role=f"Researcher: {p['title']}", type_name="self")

briefs = await parallel(problems, research_problem)
log(f"Completed parallel research for {len(briefs)} problem(s).")

phase("2. Sequential Generate -> Two-Stage Validate Loop")

results = []

for p, brief in zip(problems, briefs):
    target_path = f"system-design/problems/{p['category_dir']}/{p['filename']}"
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
        gen_prompt = f"""Generate/Refine: {p['title']} -> {target_path}
Read `.agents/rules/system-design-hld-methodology.md`, `.agents/agents/hld_material_generator.md`, and `system-design/problems/_TEMPLATE.md`.
Write the complete guide to `{target_path}` (overwrite if existing) using fluent, easy-to-understand full sentences, `Thinking Out Loud` blocks, 3-stage HLD (`Version 1: Simple`, `Version 2: Better`, `Version 3: Enhanced`) each with its own Mermaid diagram + Block Explanation, concrete schema, failure modes, curveballs, and zero LaTeX.

Metadata header:
> **Category:** {p['category']} | **Difficulty:** {p['difficulty']} | **Timebox:** 45 Minutes
> **Primary Patterns:** {p['patterns']}

RESEARCH BRIEF:
{brief}{defect_section}

Call `finish` with a brief confirmation once `{target_path}` is written."""
        await agent(gen_prompt, GEN_SCHEMA, role=f"Generator ({attempt}): {p['title']}", type_name="self")

        # Stage 1: Deterministic Mechanical Gate
        proc = subprocess.run(
            [
                "powershell",
                "-ExecutionPolicy",
                "Bypass",
                "-File",
                ".agents/scripts/validate-hld.ps1",
                "-Path",
                target_path,
            ],
            capture_output=True,
            text=True,
        )
        if proc.returncode != 0:
            defects = f"Stage 1 Mechanical Gate FAILED:\n{proc.stdout}\n{proc.stderr}"
            log(f"[Stage 1 FAIL] {p['filename']} (attempt {attempt})")
            continue

        log(f"[Stage 1 PASS] {p['filename']} (attempt {attempt})")

        # Stage 2: Semantic & Pedagogy Validator Agent
        val_prompt = f"""Validate: {target_path}
Read `.agents/agents/hld_quality_validator.md`, `.agents/rules/system-design-hld-methodology.md`, and `{target_path}`.
Audit the file for technical accuracy, Hello Interview framework alignment, genuine V1 -> V2 -> V3 progression, Mermaid label quoting, and fluent human prose.
Return JSON via `finish` with:
- "verdict": "PASS" or "FAIL"
- "defects": "" if PASS, or numbered list of exact fixes if FAIL."""
        val_res = await agent(val_prompt, VAL_SCHEMA, role=f"Validator ({attempt}): {p['title']}", type_name="self")
        verdict = str(val_res.get("verdict", "")).strip().upper()
        if verdict == "PASS":
            passed = True
            log(f"[Stage 2 PASS] {p['filename']} (attempt {attempt})")
            break
        defects = str(val_res.get("defects", "Unspecified semantic defects"))
        log(f"[Stage 2 FAIL] {p['filename']} (attempt {attempt}): {defects[:160]}")

    results.append({
        "title": p["title"],
        "path": target_path,
        "passed": passed,
        "attempts": attempts_used,
        "remaining_defects": "" if passed else defects,
    })

print(results)
