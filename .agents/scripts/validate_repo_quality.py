#!/usr/bin/env python3
"""
Deterministic Repo Content Quality Validator for DSA, LLD, and HLD/System Design.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent.parent

EXCLUDED_PARTS = {
    ".git",
    ".github",
    ".agents",
    ".vscode",
    "Old",
    "docs",
    "scripts",
    "tests",
    "books",
    "support files",
    "final_prompts",
    "NotebookLLM_Packs",
    "dsa_problem_solving_path_v1",
    "problems_sol",
    "Legacy_Archive",
    "Coding_Practice",
    "learning_tracking",
}

BOX_DRAWING_RE = re.compile(r"[┌┐└┘├┤┬┴┼│─╔╗╚╝║═]")
LATEX_RE = re.compile(r"\$\$|\\\[|\\\(|\\frac|\\to|\\le|\\times")
ABS_LINK_RE = re.compile(r"file:///|c:/Repos|C:\\Repos", re.IGNORECASE)

JARGON_PHRASES = [
    "governing mathematical invariant",
    "discard-safety axiom",
    "discard-safety proof",
    "monotonic boundary convergence",
    "optimal substructure theorem",
    "upper triangular n x n matrix",
    "algebraic symmetry",
    "process address space / ram model",
]

INDEX_OR_SYLLABUS_NAMES = {
    "readme.md",
    "complete_syllabus.md",
    "complete_content_index.md",
    "senior_dsa_question_list.md",
    "start_here.md",
    "practice list.md",
    "top_10_company_high_roi_dsa_curriculum.md",
    "faang_hld_syllabus.md",
    "master_80_20_roadmap.md",
    "dotnet_senior_product_ready_syllabus.md",
    "top_30_product_companies_lld_interview_guide.md",
    "top_leetcode_lld_questions.md",
    "paradigms_learning_progression_plan.md",
}


def classify_file(rel_posix: str) -> str:
    low = rel_posix.lower()
    if low.startswith("system-design/"):
        return "hld"
    if low.startswith("lld/"):
        return "lld"
    if (
        low.startswith("senior_problem_solution/")
        or low.startswith("paradigms/")
        or low.startswith("week_")
        or low.startswith("traversal guides/")
    ):
        return "dsa"
    return "other"


def is_single_language_companion(name_lower: str) -> str | None:
    if "extended_csharp" in name_lower:
        return "csharp"
    if "extended_python" in name_lower:
        return "python"
    return None


def is_visual_only_or_index(rel_posix: str) -> bool:
    name_lower = Path(rel_posix).name.lower()
    if name_lower in INDEX_OR_SYLLABUS_NAMES or name_lower.startswith("_"):
        return True
    if "visual_concepts" in name_lower:
        return True
    if rel_posix.lower().startswith("system-design/hld_supplementary_"):
        return True
    if rel_posix.lower().startswith("lld/00_study_plans/"):
        return True
    if rel_posix.lower() in {
        "lld/00_core_concepts/06_interview_execution_framework.md",
        "lld/00_core_concepts/09_uml_class_diagrams.md",
    }:
        return True
    return False


def count_code_comments(code_blocks: list[str], comment_prefix: str) -> int:
    total = 0
    for block in code_blocks:
        for line in block.splitlines():
            stripped = line.strip()
            if stripped.startswith(comment_prefix) and len(stripped) > len(comment_prefix) + 2:
                total += 1
    return total


def validate_file(path: Path) -> dict[str, Any]:
    rel_posix = path.relative_to(REPO_ROOT).as_posix()
    track = classify_file(rel_posix)
    name_lower = path.name.lower()
    text = path.read_text(encoding="utf-8", errors="ignore")
    text_lower = text.lower()
    words = len(text.split())

    errors: list[str] = []
    warnings: list[str] = []

    latex_hits = len(LATEX_RE.findall(text))
    if latex_hits > 0:
        errors.append(f"Found {latex_hits} disallowed LaTeX directive(s). Use plain text or Markdown backticks.")

    if ABS_LINK_RE.search(text):
        errors.append("Found absolute local file:// or C:\\Repos path link. Use relative Markdown links.")

    box_hits = len(BOX_DRAWING_RE.findall(text))
    if box_hits > 0:
        errors.append(
            f"Found {box_hits} box-drawing ASCII character(s) (┌┐└┘│─ etc.). Replace with Mermaid diagrams, numbered steps, or Markdown tables."
        )

    found_jargon = [j for j in JARGON_PHRASES if j in text_lower]
    if found_jargon:
        errors.append(f"Academic jargon detected: {', '.join(found_jargon)}. Replace with plain, learner-friendly intuition.")

    mermaid_count = text.count("```mermaid")
    is_index = name_lower in INDEX_OR_SYLLABUS_NAMES or name_lower.startswith("_")
    single_lang = is_single_language_companion(name_lower)

    if not is_index and not single_lang:
        min_mermaid = 3 if (track == "hld" and "/problems/" in rel_posix.lower()) else 1
        if mermaid_count < min_mermaid:
            errors.append(f"Expected at least {min_mermaid} Mermaid diagram(s); found {mermaid_count}.")

    mermaid_blocks = re.findall(r"```mermaid\s*(.*?)```", text, flags=re.DOTALL)
    for mb in mermaid_blocks:
        non_empty = [l.strip() for l in mb.splitlines() if l.strip() and not l.strip().startswith("%%")]
        head = non_empty[0].split()[0] if non_empty else ""
        if head in {"flowchart", "graph"}:
            for ln in non_empty[1:]:
                if ln.startswith(("style ", "classDef ", "class ", "linkStyle ", "click ", "direction ")):
                    continue
                if re.search(r'(-->|-.->|==>|---)\|(?!")[^|\n]+\|', ln):
                    warnings.append("Mermaid edge label is unquoted; wrap edge text in double quotes.")
                    break
                if re.search(r'"[^"\n]*<(?!(?:br\s*/?>))[^"\n]*"', ln):
                    warnings.append("Mermaid HTML label contains raw '<'; escape as '&lt;' for safe rendering.")
                    break
        if re.search(r"\b[A-Za-z0-9_]+\[[^\"\]\n]*[()][^\"\]\n]*\]", mb):
            warnings.append("Mermaid node label contains unquoted parentheses; wrap label in double quotes for safe rendering.")
            break

    csharp_blocks = re.findall(r"```(?:csharp|cs)\s*(.*?)```", text, flags=re.DOTALL)
    python_blocks = re.findall(r"```(?:python|py)\s*(.*?)```", text, flags=re.DOTALL)

    if track in {"dsa", "lld"} and not is_visual_only_or_index(rel_posix):
        if single_lang == "csharp":
            if not csharp_blocks:
                errors.append("Missing C# code snippet.")
            elif count_code_comments(csharp_blocks, "//") < 2:
                warnings.append("C# code snippet has very few inline comments explaining why/how.")
        elif single_lang == "python":
            if not python_blocks:
                errors.append("Missing Python code snippet.")
            elif count_code_comments(python_blocks, "#") < 2:
                warnings.append("Python code snippet has very few inline comments explaining why/how.")
        else:
            if not csharp_blocks:
                errors.append("Missing complete C# code snippet.")
            elif count_code_comments(csharp_blocks, "//") < 2:
                warnings.append("C# code snippet needs clearer inline comments explaining the logic.")

            if not python_blocks:
                errors.append("Missing complete Python code snippet.")
            elif count_code_comments(python_blocks, "#") < 2:
                warnings.append("Python code snippet needs clearer inline comments explaining the logic.")

    if track == "dsa" and not is_index and not single_lang and "visual_concepts" not in name_lower:
        if words < 400:
            warnings.append(f"DSA guide is brief ({words} words); verify it has enough depth, intuition, and edge cases.")
        if not re.search(r"(complexit|time|space|big-o|o\()", text_lower):
            errors.append("Missing explicit Time/Space complexity analysis.")

    if track == "lld" and not is_index and not is_visual_only_or_index(rel_posix):
        if words < 500:
            warnings.append(f"LLD guide is brief ({words} words); verify domain modeling, patterns, and concurrency depth.")
        if not re.search(r"(concurren|thread|lock|semaphore|mutex|race)", text_lower):
            warnings.append("LLD guide may be missing concurrency / thread-safety discussion.")

    if track == "hld" and "/problems/" in rel_posix.lower() and not name_lower.startswith("_"):
        if "06_brownfield_enhancements" in rel_posix.lower() or "## 1. Audit & Bottlenecks" in text:
            required = [
                "## 1. Audit & Bottlenecks",
                "## 2. Keep vs. Augment vs. Extract",
                "## 3. Target Design & Data Integration",
                "## 4. Zero-Downtime Migration & Rollout Plan",
                "## 5. Rollback, Blast Radius & Observability",
                "## 6. Failure Modes & Graceful Degradation",
                "## 7. Common Follow-Up Curveballs",
            ]
        else:
            required = [
                "## 1. Requirements",
                "## 2. Core Entities",
                "## 3. API / System Interface",
                "## 4. High-Level Design & Data Flow",
                "## 5. Deep Dives",
                "## 6. Failure Modes & Graceful Degradation",
                "## 7. Common Follow-Up Curveballs",
            ]
        for sec in required:
            if sec not in text:
                errors.append(f"Missing required HLD section: {sec}")
        if "Thinking Out Loud:" not in text:
            errors.append("Missing 'Thinking Out Loud:' interview dialogue blocks.")
        if "Senior Signals vs. Red Flags" not in text:
            errors.append("Missing 'Senior Signals vs. Red Flags' callout.")

    return {
        "path": rel_posix,
        "track": track,
        "passed": len(errors) == 0,
        "words": words,
        "mermaid_count": mermaid_count,
        "csharp_blocks": len(csharp_blocks),
        "python_blocks": len(python_blocks),
        "box_drawing_chars": box_hits,
        "latex_hits": latex_hits,
        "errors": errors,
        "warnings": warnings,
    }


def collect_files(track_filter: str, single_path: str | None) -> list[Path]:
    if single_path:
        p = Path(single_path)
        if not p.is_absolute():
            p = REPO_ROOT / p
        if not p.exists():
            raise FileNotFoundError(f"Path not found: {single_path}")
        if p.is_file():
            return [p]
        candidates = sorted(p.rglob("*.md"))
    else:
        candidates = sorted(REPO_ROOT.rglob("*.md"))

    results: list[Path] = []
    for p in candidates:
        rel_parts = set(p.relative_to(REPO_ROOT).parts)
        if rel_parts & EXCLUDED_PARTS:
            continue
        rel_posix = p.relative_to(REPO_ROOT).as_posix()
        t = classify_file(rel_posix)
        if track_filter != "all" and t != track_filter:
            continue
        if t == "other" and not single_path:
            continue
        results.append(p)
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate DSA, LLD, and HLD markdown quality.")
    parser.add_argument("--track", choices=["all", "dsa", "lld", "hld"], default="all")
    parser.add_argument("--path", default=None, help="Optional single file or directory to validate.")
    parser.add_argument("--json", action="store_true", help="Output JSON report.")
    parser.add_argument("--failures-only", action="store_true", help="Only print failing files.")
    args = parser.parse_args()

    files = collect_files(args.track, args.path)
    reports = [validate_file(f) for f in files]
    failed = [r for r in reports if not r["passed"]]
    passed = [r for r in reports if r["passed"]]

    if args.json:
        payload = {
            "total": len(reports),
            "passed": len(passed),
            "failed": len(failed),
            "results": failed if args.failures_only else reports,
        }
        print(json.dumps(payload, indent=2))
    else:
        for r in (failed if args.failures_only else reports):
            status = "PASS" if r["passed"] else "FAIL"
            print(f"[{status}] [{r['track'].upper()}] {r['path']} (words={r['words']}, mermaid={r['mermaid_count']}, cs={r['csharp_blocks']}, py={r['python_blocks']})")
            for err in r["errors"]:
                print(f"    ERROR: {err}")
            for warn in r["warnings"]:
                print(f"    WARN:  {warn}")
        print(f"\nSummary: {len(passed)}/{len(reports)} passed, {len(failed)} failed.")

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
