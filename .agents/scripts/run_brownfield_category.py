import subprocess

problems = args.get("problems", [])
if not problems:
    raise ValueError("args['problems'] must be a non-empty list of Brownfield scenario specs.")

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

phase("1. Parallel Web Research (Brownfield Case Studies & Patterns)")

async def research_brownfield(p):
    prompt = f"""Research Brownfield Enhancement Scenario: {p['title']}
Use `search_web` to find authoritative engineering case studies, migration patterns (Strangler Fig, Debezium CDC, Transactional Outbox, Expand & Contract, Shadow/Canary traffic, Bulkheads/Circuit Breakers), and real-world trade-offs for: "{p['title']}" (Patterns: {p['patterns']}).
Return a complete, structured Brownfield Research Brief covering:
- Realistic Legacy / Current-State System (exact stack, traffic/QPS, and where it is breaking)
- Keep vs. Augment vs. Extract decisions with ROI reasoning
- Target-State Delta & Data Integration Pattern (CDC vs. Outbox vs. ACL API)
- Zero-Downtime Migration Plan (Shadow + Canary traffic, 4-step Data Migration, Expand & Contract)
- Rollback, Blast Radius Control (Circuit Breakers/Bulkheads), and Golden Signals Observability
- Top 3 Failure Modes + Top 3 Interviewer Curveballs + Senior Signals vs. Red Flags
Call `finish` with the Research Brief string."""
    return await agent(prompt, RESEARCH_SCHEMA, role=f"Researcher: {p['title']}", type_name="self")

briefs = await parallel(problems, research_brownfield)
log(f"Completed parallel Brownfield research for {len(briefs)} scenario(s).")

phase("2. Sequential Generate -> Two-Stage Brownfield Validate Loop")

results = []

for p, brief in zip(problems, briefs):
    target_path = f"system-design/problems/06_brownfield_enhancements/{p['filename']}"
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
        gen_prompt = f"""Generate/Refine Brownfield Guide: {p['title']} -> {target_path}
Read `.agents/rules/brownfield-hld-methodology.md` and `system-design/problems/_BROWNFIELD_TEMPLATE.md`.
Write the complete Brownfield guide to `{target_path}` (overwrite if existing) using fluent, easy-to-understand full sentences, `Thinking Out Loud` blocks, Current-State + Target-State + Migration Flow Mermaid diagrams (with `Block Explanation` sections on Current-State and Target-State), concrete 4-step data cutover, Expand & Contract, failure modes, curveballs, and zero LaTeX.

Metadata header:
> **Category:** Brownfield Enhancements | **Difficulty:** {p['difficulty']} | **Timebox:** 45 Minutes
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
                ".agents/scripts/validate-brownfield.ps1",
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
        val_prompt = f"""Validate Brownfield Guide: {target_path}
Read `.agents/rules/brownfield-hld-methodology.md` and `{target_path}`.
Audit the file for:
1. Pragmatic Keep vs. Augment vs. Extract decisions (no big-bang rewrite).
2. Accurate Data Integration pattern (never sharing legacy DB directly across services).
3. Concrete Zero-Downtime Migration (Shadow/Canary + 4-Step Data Migration + Expand & Contract).
4. Mermaid diagram clarity, quoted labels, Block Explanations, and fluent human prose.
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
